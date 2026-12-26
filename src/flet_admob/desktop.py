"""Opt-in desktop simulation of every ad format.

Call :func:`enable_test_mode`, then create ads with the ``*_for(page, ...)``
functions. On Android and iOS they return the real controls and services; on
Windows, macOS and Linux they return local simulations with the same names,
methods and events. No ad SDK or network is used, so a simulation checks the
flow of your app, not the real ads: test those on a phone too.
"""
from __future__ import annotations

import asyncio
import contextlib
import dataclasses
import inspect
from typing import Any

import flet as ft

from flet_admob.ad_manager_banner_ad import AdManagerBannerAd
from flet_admob.ad_manager_interstitial_ad import AdManagerInterstitialAd
from flet_admob.ad_preloader import AdPreloader
from flet_admob.app_open_ad import AppOpenAd
from flet_admob.banner_ad import BannerAd
from flet_admob.consent_manager import ConsentManager
from flet_admob.interstitial_ad import InterstitialAd
from flet_admob.mobile_ads import MobileAds
from flet_admob.native_ad import NativeAd
from flet_admob.rewarded_ad import RewardedAd
from flet_admob.rewarded_interstitial_ad import RewardedInterstitialAd
from flet_admob.types import (
    AdapterState,
    AdapterStatus,
    AdErrorEvent,
    AdLoadEvent,
    AdRewardEvent,
    BannerAdSize,
    ConsentStatus,
    NativeAdTemplateType,
    PaidAdEvent,
    PrecisionType,
    PreloadAdFormat,
    PrivacyOptionsRequirementStatus,
    RequestConfiguration,
)

__all__ = [
    "ad_manager_banner_for",
    "ad_manager_interstitial_for",
    "app_open_for",
    "banner_for",
    "consent_manager_for",
    "disable_test_mode",
    "enable_test_mode",
    "interstitial_for",
    "mobile_ads_for",
    "native_for",
    "preloader_for",
    "rewarded_for",
    "rewarded_interstitial_for",
]


@dataclasses.dataclass
class _Settings:
    enabled: bool = False
    fail_load: bool = False
    load_delay: float = 0.3
    ad_seconds: int = 5
    reward_amount: float = 10
    reward_type: str = "coins"
    paid_value: float | None = None
    paid_currency_code: str = "USD"
    paid_precision: PrecisionType = PrecisionType.ESTIMATED


_settings = _Settings()


def enable_test_mode(**options: Any) -> None:
    """Turn the desktop simulation on. It is off by default.

    Args:
        fail_load: Report ``on_error`` instead of loading.
        load_delay: Seconds before an ad is loaded.
        ad_seconds: Seconds a rewarded ad must stay open to give its reward.
        reward_amount: Amount of the simulated reward.
        reward_type: Type of the simulated reward.
        paid_value: If set, ``on_paid`` is called with this value, in units of
            the currency (not micros).
        paid_currency_code: Currency of ``paid_value``.
        paid_precision: Precision of ``paid_value``.
    """
    global _settings
    _settings = _Settings(enabled=True, **options)


def disable_test_mode() -> None:
    """Turn the desktop simulation off."""
    global _settings
    _settings = _Settings()


def _is_mobile(page: Any) -> bool:
    if page.web:
        raise ft.FletUnsupportedPlatformException("flet-admob does not support the web")
    return page.platform.is_mobile()


def _create(page: Any, real: type, simulation: Any, kwargs: dict):
    if _is_mobile(page):
        return real(**kwargs)
    if not _settings.enabled:
        raise ft.FletUnsupportedPlatformException(
            f"{real.__name__} is only supported on Android and iOS. "
            "Call enable_test_mode() to simulate it on desktop."
        )
    # Reject what the real class would reject, so that typos fail on desktop too.
    inspect.signature(real).bind(**kwargs)
    return simulation(page, real, kwargs)


async def _call(handler: Any, event: Any) -> None:
    if handler is None:
        return
    try:
        inspect.signature(handler).bind(event)
    except TypeError:
        result = handler()
    else:
        result = handler(event)
    if inspect.isawaitable(result):
        await result


class _Simulation:
    def __init__(self, page: Any, real: type, kwargs: dict):
        self.page = page
        self.kind = real.__name__
        self._props = kwargs

    def __getattr__(self, name: str) -> Any:
        props = self.__dict__.get("_props", {})
        if name in props:
            return props[name]
        if name.startswith("on_"):
            return None
        raise AttributeError(name)

    async def _emit(self, name: str, event: type = ft.Event, **fields: Any) -> None:
        handler = self._props.get(f"on_{name}")
        if handler is not None:
            await _call(handler, event(name=name, data=None, control=self, **fields))

    async def _emit_load(self) -> None:
        await self._emit("load", AdLoadEvent, response_id="desktop", adapter="desktop")

    async def _emit_error(self, message: str = "Simulated load failure.") -> None:
        await self._emit(
            "error", AdErrorEvent, message=message, code=3, domain="flet_admob.desktop"
        )

    async def _emit_paid(self) -> None:
        if _settings.paid_value is not None:
            await self._emit(
                "paid",
                PaidAdEvent,
                value=_settings.paid_value,
                precision=_settings.paid_precision,
                currency_code=_settings.paid_currency_code,
            )


def _refresh(control: ft.Control) -> None:
    # A control that is not on the page yet raises; it is sent when it is added.
    with contextlib.suppress(RuntimeError):
        control.update()


def _dialog(title: str, lines: list, actions: list, on_dismiss=None) -> ft.AlertDialog:
    return ft.AlertDialog(
        modal=True,
        title=ft.Text(title),
        content=ft.Column(tight=True, width=360, controls=lines),
        actions=[ft.TextButton(text, on_click=click) for text, click in actions],
        on_dismiss=on_dismiss,
    )


def _close_dialog(dialog: ft.AlertDialog) -> None:
    if dialog.open:
        dialog.open = False
        _refresh(dialog)


async def _present(ad: _Simulation, rewarded: bool) -> None:
    """Show a simulated full-screen ad. Returns once it is presented."""
    page = ad.page
    if getattr(page, "_flet_admob_showing", False):
        raise RuntimeError("Another full-screen ad is being shown.")
    page._flet_admob_showing = True
    closed = False
    status = ft.Text("")

    async def close(_=None):
        nonlocal closed
        if closed:
            return
        closed = True
        page._flet_admob_showing = False
        _close_dialog(dialog)
        await ad._emit("close")

    async def click(_=None):
        await ad._emit("click")

    async def countdown():
        for left in range(_settings.ad_seconds, 0, -1):
            if closed:
                return
            status.value = f"Reward in {left} s. Closing now gives no reward."
            _refresh(status)
            await asyncio.sleep(1)
        if not closed:
            status.value = "Reward earned."
            _refresh(status)
            await ad._emit(
                "reward",
                AdRewardEvent,
                amount=_settings.reward_amount,
                type=_settings.reward_type,
            )

    dialog = _dialog(
        f"Test {ad.kind} · desktop simulation",
        [ft.Text("No real ad is requested or shown."), status],
        [("Test click", click), ("Close", close)],
        on_dismiss=close,
    )
    page.show_dialog(dialog)
    await ad._emit("open")
    await ad._emit("impression")
    await ad._emit_paid()
    if rewarded:
        page.run_task(countdown)


class _FullScreen(_Simulation):
    def __init__(self, page, real, kwargs):
        super().__init__(page, real, kwargs)
        self._ready = False
        self._loading = False
        self._start_load()

    def _start_load(self) -> None:
        if not (self._ready or self._loading):
            self._loading = True
            self.page.run_task(self._load)

    async def _load(self) -> None:
        await asyncio.sleep(_settings.load_delay)
        self._loading = False
        if _settings.fail_load:
            await self._emit_error()
        else:
            self._ready = True
            await self._emit_load()

    async def load(self) -> None:
        self._start_load()

    async def show(self) -> None:
        if not self._ready:
            raise RuntimeError("No ad is loaded. Wait for on_load before calling show().")
        await _present(self, self.kind.startswith("Rewarded"))
        self._ready = False


class _Preloader(_Simulation):
    def __init__(self, page, real, kwargs):
        super().__init__(page, real, kwargs)
        self._size = kwargs.get("buffer_size", 2)
        if self._size < 1:
            raise ValueError("buffer_size must be greater than or equal to 1")
        self._count = 0
        page.run_task(self._fill)

    async def _fill(self) -> None:
        while self._count < self._size:
            await asyncio.sleep(_settings.load_delay)
            if _settings.fail_load:
                await self._emit_error()
                return
            if self._count < self._size:
                self._count += 1
                await self._emit_load()

    async def get_available_count(self) -> int:
        return self._count

    async def show(self) -> None:
        if not self._count:
            raise RuntimeError("No ad is loaded. Wait for on_load before show().")
        await _present(self, self.ad_format == PreloadAdFormat.REWARDED)
        self._count -= 1
        if not self._count:
            await self._emit("exhausted")
        self.page.run_task(self._fill)


_FIXED_SIZES = {
    BannerAdSize.BANNER: (320, 50),
    BannerAdSize.LARGE_BANNER: (320, 100),
    BannerAdSize.MEDIUM_RECTANGLE: (300, 250),
    BannerAdSize.FULL_BANNER: (468, 60),
    BannerAdSize.LEADERBOARD: (728, 90),
}


def _banner_size(props: dict) -> tuple | None:
    """The simulated ad's size, or None if no size fits the limits."""
    sizes = props.get("sizes") or [props.get("size", BannerAdSize.BANNER)]
    max_width, max_height = props.get("max_width"), props.get("max_height")
    width = min(props.get("width") or 360, max_width or float("inf"))
    for size in sizes:
        if size == BannerAdSize.ANCHORED_ADAPTIVE:
            return width, 60
        if size == BannerAdSize.INLINE_ADAPTIVE:
            if max_height is not None and max_height < 32:
                continue
            return width, min(100, max_height or 100)
        w, h = _FIXED_SIZES.get(size) or (size.width, size.height)
        if w <= (max_width or w) and h <= (max_height or h):
            return w, h
    return None


def _inline(page: Any, real: type, kwargs: dict) -> ft.Container:
    ad = _Simulation(page, real, kwargs)
    if real is NativeAd:
        style = kwargs.get("template_style")
        small = style and style.template_type == NativeAdTemplateType.SMALL
        size = (kwargs.get("width") or 400, kwargs.get("height") or (100 if small else 350))
    else:
        size = _banner_size(kwargs)

    async def click(_=None):
        await ad._emit("click")

    layout = {
        key: kwargs[key]
        for key in ("expand", "visible", "margin", "tooltip", "key", "data")
        if key in kwargs
    }
    box = ft.Container(**layout)
    if size:
        box.width, box.height = size
        box.bgcolor = "#263238"
        box.alignment = ft.Alignment(0, 0)
        box.on_click = click
    ad.page = page

    async def load():
        await asyncio.sleep(_settings.load_delay)
        if not size or _settings.fail_load:
            box.width = box.height = 0
            box.content = None
            _refresh(box)
            await ad._emit_error(
                "Simulated load failure." if size else "No ad size fits the limits."
            )
            return
        box.content = ft.Text(
            f"TEST {ad.kind} · {int(size[0])} × {int(size[1])}", color="#FFFFFF", size=12
        )
        _refresh(box)
        await ad._emit_load()
        await ad._emit("impression")
        await ad._emit_paid()

    page.run_task(load)
    return box


class _ConsentManager(_Simulation):
    """Behaves like a user in a region that requires consent."""

    def __init__(self, page, real, kwargs):
        super().__init__(page, real, kwargs)
        self._status = ConsentStatus.UNKNOWN
        self._updated = False

    async def request_consent_info_update(self, params=None) -> None:
        self._updated = True
        if self._status == ConsentStatus.UNKNOWN:
            self._status = ConsentStatus.REQUIRED

    async def is_consent_form_available(self) -> bool:
        return self._updated

    async def get_consent_status(self) -> ConsentStatus:
        return self._status

    async def can_request_ads(self) -> bool:
        return self._status == ConsentStatus.OBTAINED

    async def get_privacy_options_requirement_status(self):
        if self._updated:
            return PrivacyOptionsRequirementStatus.REQUIRED
        return PrivacyOptionsRequirementStatus.UNKNOWN

    async def load_and_show_consent_form_if_required(self) -> None:
        if self._status == ConsentStatus.REQUIRED:
            await self._form("Test consent form")

    async def show_privacy_options_form(self) -> None:
        await self._form("Test privacy options form")

    async def _form(self, title: str) -> None:
        done = asyncio.get_running_loop().create_future()

        async def finish(_=None):
            if not done.done():
                self._status = ConsentStatus.OBTAINED
                _close_dialog(dialog)
                done.set_result(None)

        dialog = _dialog(
            title, [ft.Text("This is not a real consent form.")], [("Accept", finish)]
        )
        self.page.show_dialog(dialog)
        await done

    async def reset(self) -> None:
        self._status = ConsentStatus.UNKNOWN
        self._updated = False


class _MobileAds(_Simulation):
    def __init__(self, page, real, kwargs):
        super().__init__(page, real, kwargs)
        self._configuration = RequestConfiguration()

    async def update_request_configuration(self, configuration) -> None:
        self._configuration = configuration

    async def get_request_configuration(self):
        return self._configuration

    async def get_adapter_statuses(self):
        status = AdapterStatus(
            state=AdapterState.READY, description="Desktop simulation", latency=0
        )
        return {"flet_admob.desktop": status}

    async def get_version(self) -> str:
        return "desktop-simulation"

    async def set_muted(self, muted: bool) -> None:
        pass

    async def set_volume(self, volume) -> None:
        if not 0.0 <= volume <= 1.0:
            raise ValueError("volume must be between 0.0 and 1.0, inclusive")

    async def open_ad_inspector(self) -> None:
        pass

    async def open_debug_menu(self, unit_id: str) -> None:
        pass


def banner_for(page, **kwargs):
    return _create(page, BannerAd, _inline, kwargs)


def ad_manager_banner_for(page, **kwargs):
    return _create(page, AdManagerBannerAd, _inline, kwargs)


def native_for(page, **kwargs):
    return _create(page, NativeAd, _inline, kwargs)


def interstitial_for(page, **kwargs):
    return _create(page, InterstitialAd, _FullScreen, kwargs)


def ad_manager_interstitial_for(page, **kwargs):
    return _create(page, AdManagerInterstitialAd, _FullScreen, kwargs)


def rewarded_for(page, **kwargs):
    return _create(page, RewardedAd, _FullScreen, kwargs)


def rewarded_interstitial_for(page, **kwargs):
    return _create(page, RewardedInterstitialAd, _FullScreen, kwargs)


def app_open_for(page, **kwargs):
    """The simulation is shown only by ``show()``, not when the app resumes."""
    return _create(page, AppOpenAd, _FullScreen, kwargs)


def preloader_for(page, **kwargs):
    return _create(page, AdPreloader, _Preloader, kwargs)


def consent_manager_for(page, **kwargs):
    return _create(page, ConsentManager, _ConsentManager, kwargs)


def mobile_ads_for(page, **kwargs):
    return _create(page, MobileAds, _MobileAds, kwargs)
