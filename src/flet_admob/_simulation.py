"""Desktop-only Flet controls used by explicit test mode."""
from __future__ import annotations

import asyncio
import importlib
import inspect
from typing import Any

import flet as ft


def _event(control, name: str, data: Any = None):
    event_type = getattr(ft, "ControlEvent", None)
    if event_type is None:
        from flet.controls.control_event import ControlEvent as event_type
    return event_type(name=name, data=data, control=control)


async def _call_handler(handler, event):
    if not callable(handler):
        return
    try:
        signature = inspect.signature(handler)
    except (TypeError, ValueError):
        result = handler(event)
    else:
        try:
            signature.bind(event)
        except TypeError:
            signature.bind()
            result = handler()
        else:
            result = handler(event)
    if inspect.isawaitable(result):
        await result


def _keep_alive(page, ad) -> None:
    """Hold a Python reference for as long as the page lives.

    The attribute is not a dataclass field, so Flet never serializes it.
    """
    refs = getattr(page, "_flet_admob_refs", None)
    if refs is None:
        refs = []
        object.__setattr__(page, "_flet_admob_refs", refs)
    refs.append(ad)


def _enum_value(enum_name: str, member: str):
    upstream = importlib.import_module("flet_ads")
    return getattr(getattr(upstream, enum_name), member)


class _SimulationLifecycle:
    """Mixin that starts ad callbacks only after the control is mounted."""

    def _simulation_init(self, *, page=None, options=None, handlers=None):
        object.__setattr__(self, "_simulation_test_page", page)
        object.__setattr__(self, "_simulation_options", dict(options or {}))
        object.__setattr__(self, "_simulation_handlers", dict(handlers or {}))
        object.__setattr__(self, "_simulation_mounted", False)
        object.__setattr__(self, "_simulation_loaded", False)
        object.__setattr__(self, "_simulation_shown", False)
        object.__setattr__(self, "_simulation_closed", False)
        object.__setattr__(self, "_simulation_task", None)
        object.__setattr__(self, "_simulation_dialog", None)
        object.__setattr__(self, "_simulation_dismissed", None)

    @property
    def page(self):
        test_page = getattr(self, "_simulation_test_page", None)
        if test_page is not None:
            return test_page
        try:
            return super().page
        except (AttributeError, RuntimeError):
            return None

    def did_mount(self):
        parent_hook = getattr(super(), "did_mount", None)
        if callable(parent_hook):
            parent_hook()
        if self._simulation_mounted:
            return
        if self.page is None:
            raise RuntimeError("The simulation cannot start before the control is attached to a page.")
        self._simulation_mounted = True
        self._schedule(self._simulation_complete_load)

    def will_unmount(self):
        self._simulation_mounted = False
        task = self._simulation_task
        if task is not None and hasattr(task, "cancel"):
            task.cancel()
        parent_hook = getattr(super(), "will_unmount", None)
        if callable(parent_hook):
            parent_hook()

    def _schedule(self, coroutine_function):
        page = self.page
        run_task = getattr(page, "run_task", None) if page is not None else None
        if callable(run_task):
            self._simulation_task = run_task(coroutine_function)
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError as exc:
            raise RuntimeError("The ad simulation needs the Flet event loop, available after mount.") from exc
        self._simulation_task = loop.create_task(coroutine_function())

    async def _simulation_complete_load(self):
        # did_mount follows construction and page attachment; a separate turn
        # prevents user callbacks from re-entering an unfinished setup path.
        await asyncio.sleep(0)
        if not self._simulation_mounted:
            return
        if self._simulation_options.get("fail_load", False):
            await self._dispatch("error", "Simulated load failure (local test mode).")
            return
        self._simulation_loaded = True
        await self._dispatch("load", None)
        if isinstance(self, SimulatedBannerAd):
            await self._dispatch("impression", None)
            await self._dispatch_paid_event()

    async def _on_ad_click(self, _event=None):
        await self._dispatch("click")

    async def _dispatch(self, name: str, data: Any = None):
        handler = self._simulation_handlers.get(f"on_{name}")
        if handler is not None:
            await _call_handler(handler, _event(self, name, data))

    async def _dispatch_paid_event(self):
        options = self._simulation_options
        value = options.get("paid_value_micros")
        handler = self._simulation_handlers.get("on_paid")
        if value is None or handler is None:
            return
        upstream = importlib.import_module("flet_ads")
        precision = options.get("paid_precision")
        if precision is None:
            precision = upstream.PrecisionType.ESTIMATED
        await _call_handler(
            handler,
            upstream.PaidAdEvent(
                name="paid",
                control=self,
                data=None,
                value=value,
                precision=precision,
                currency_code=options.get("paid_currency_code", "USD"),
            ),
        )

    def _require_mounted(self):
        if not self._simulation_mounted or self.page is None:
            raise RuntimeError(
                "Add the ad to page.overlay first, then call page.update(). "
                "The package does not add it automatically."
            )

    async def _open_test_dialog(
        self,
        title: str,
        *,
        require_mounted: bool = True,
        action_label: str = "Close",
        subject: str = "ad",
        action=None,
        on_ad_click=None,
    ) -> asyncio.Future:
        """Show one dialog; return a future that completes when it closes."""
        if require_mounted:
            self._require_mounted()
        page = self.page
        if page is None:
            raise RuntimeError("The consent simulation needs a Flet page to show its local dialog.")
        if self._simulation_dialog is not None and not self._simulation_closed:
            return self._simulation_dismissed  # one dialog per object at a time

        # Handlers are bound to this dialog, so late events from an older one
        # cannot close a newer one.
        async def pressed(event=None):
            if self._simulation_dialog is dialog and not self._simulation_closed:
                if action is not None:
                    action()
                await self._close_test_dialog()

        async def dismissed(_event=None):
            if self._simulation_dialog is dialog:
                await self._close_test_dialog()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Container(
                width=360,
                height=150,
                on_click=on_ad_click,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(f"Test {subject}: no network or SDK connection."),
                        ft.Text(f"This is a local preview, not a real {subject}."),
                    ],
                ),
            ),
            actions=[ft.TextButton(action_label, on_click=pressed)],
            on_dismiss=dismissed,
        )
        done = asyncio.get_running_loop().create_future()
        self._simulation_dialog = dialog
        self._simulation_dismissed = done
        self._simulation_closed = False  # each new dialog can be closed once
        page.show_dialog(dialog)
        await self._dispatch("open")
        await self._dispatch("impression")
        return done

    async def _close_test_dialog(self, _event=None):
        if self._simulation_closed:
            return
        self._simulation_closed = True
        dialog = self._simulation_dialog
        if dialog is not None and dialog.open:
            # Only mark it closed. Flet removes it after the client dismisses it.
            dialog.open = False
            dialog.update()
        await self._dispatch("close")
        done = self._simulation_dismissed
        if done is not None and not done.done():
            done.set_result(None)


class SimulatedBannerAd(_SimulationLifecycle, ft.Container):
    """A real Flet Container; load events begin in did_mount()."""

    def __init__(self, *args, page=None, options=None, **kwargs):
        handlers = {}
        for key in (
            "on_load", "on_error", "on_open", "on_close", "on_impression",
            "on_click", "on_will_dismiss", "on_paid",
        ):
            handlers[key] = kwargs.pop(key, None)
        self._unit_id = kwargs.pop("unit_id", None)
        self._request = kwargs.pop("request", None)
        self._size = kwargs.pop("size", None)
        width = kwargs.pop("width", 320)
        height = kwargs.pop("height", 50)
        kwargs.setdefault("bgcolor", "#263238")
        kwargs.setdefault("border_radius", 6)
        kwargs.setdefault(
            "content",
            ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
                controls=[
                    ft.Text("TEST AD · DESKTOP SIMULATION", size=10, color="#FFC107"),
                    ft.Text(f"Banner preview · {int(width)} × {int(height)}", size=12, color="#FFFFFF"),
                    ft.Text("No ad request is made", size=9, color="#B3FFFFFF"),
                ],
            ),
        )
        self._simulation_init(page=page, options=options, handlers=handlers)
        kwargs["on_click"] = self._on_banner_click
        super().__init__(*args, width=width, height=height, **kwargs)

    async def _on_banner_click(self, _event=None):
        await self._dispatch("click")

    @property
    def unit_id(self):
        return self._unit_id

    @property
    def request(self):
        return self._request

    @property
    def size(self):
        return self._size


class SimulatedInterstitialControl(_SimulationLifecycle, ft.Container):
    """Desktop simulator for legacy InterstitialAd Controls (0.80–0.81)."""

    def __init__(self, *args, page=None, options=None, **kwargs):
        handlers = {}
        for key in ("on_load", "on_error", "on_open", "on_close", "on_impression", "on_click"):
            handlers[key] = kwargs.pop(key, None)
        self._unit_id = kwargs.pop("unit_id", None)
        self._request = kwargs.pop("request", None)
        self._simulation_init(page=page, options=options, handlers=handlers)
        super().__init__(
            *args,
            width=0,
            height=0,
            opacity=0,
            visible=True,
            ignore_interactions=True,
            content=ft.Container(width=0, height=0),
            **kwargs,
        )

    @property
    def unit_id(self):
        return self._unit_id

    @property
    def request(self):
        return self._request

    async def show(self):
        if not self._simulation_loaded:
            return
        self._require_mounted()
        if self._simulation_shown:
            return
        self._simulation_shown = True
        await self._open_test_dialog(
            "Interstitial test simulation", on_ad_click=self._on_ad_click
        )


if hasattr(ft, "Service"):
    @ft.control("FletAdmobLocalInterstitialService")
    class SimulatedInterstitialService(_SimulationLifecycle, ft.Service):
        """Python-only interstitial simulator; never sent to the client."""

        # Flet 0.80-0.86.5 does not read this flag; init() below is what
        # prevents registration.
        _auto_register = False

        def init(self):
            # Skip ft.Service.init(), which registers the service with the page.
            ft.BaseControl.init(self)

        def __init__(self, *args, page=None, options=None, **kwargs):
            handlers = {}
            for key in ("on_load", "on_error", "on_open", "on_close", "on_impression", "on_click"):
                handlers[key] = kwargs.pop(key, None)
            self._unit_id = kwargs.pop("unit_id", None)
            self._request = kwargs.pop("request", None)
            self._simulation_init(page=page, options=options, handlers=handlers)
            super().__init__(*args, **kwargs)
            # Without registration Flet never calls did_mount(), so start the
            # deferred load here. It runs as a task, after construction.
            if self.page is not None:
                _keep_alive(self.page, self)
                self.did_mount()

        @property
        def unit_id(self):
            return self._unit_id

        @property
        def request(self):
            return self._request

        async def show(self):
            if not self._simulation_loaded:
                return
            self._require_mounted()
            if self._simulation_shown:
                return
            self._simulation_shown = True
            await self._open_test_dialog(
                "Interstitial test simulation", on_ad_click=self._on_ad_click
            )
else:
    SimulatedInterstitialService = None


if hasattr(ft, "Service"):
    @ft.control("FletAdmobLocalConsentManager")
    class SimulatedConsentManager(_SimulationLifecycle, ft.Service):
        """Local-only ConsentManager service; it is never registered with Dart."""

        _auto_register = False

        def init(self):
            # Skip ft.Service.init(), which registers the service with the page.
            ft.BaseControl.init(self)

        def __init__(self, *args, page=None, options=None, **kwargs):
            self._consent_status = "UNKNOWN"
            self._privacy_status = "UNKNOWN"
            self._form_available = False
            self._can_request = False
            self._simulation_init(page=page, options=options, handlers={})
            super().__init__(*args, **kwargs)

        async def request_consent_info_update(self, params=None):
            self._privacy_status = "REQUIRED"
            self._form_available = True
            if self._consent_status == "UNKNOWN":
                self._consent_status = "REQUIRED"
                self._can_request = False

        async def is_consent_form_available(self) -> bool:
            return self._form_available

        async def get_consent_status(self):
            return _enum_value("ConsentStatus", self._consent_status)

        async def can_request_ads(self) -> bool:
            return self._can_request

        async def get_privacy_options_requirement_status(self):
            return _enum_value("PrivacyOptionsRequirementStatus", self._privacy_status)

        async def load_and_show_consent_form_if_required(self):
            if self._consent_status == "REQUIRED":
                done = await self._open_test_dialog(
                    "Local consent simulation — not a real form",
                    require_mounted=False,
                    subject="form",
                    action_label="Complete simulation",
                    action=self._complete_consent_simulation,
                )
                await done  # upstream returns once the form is dismissed

        def _complete_consent_simulation(self):
            self._consent_status = "OBTAINED"
            self._can_request = True

        async def show_privacy_options_form(self):
            done = await self._open_test_dialog(
                "Local privacy-options simulation", require_mounted=False, subject="form"
            )
            await done

        async def reset(self):
            self._consent_status = "UNKNOWN"
            self._privacy_status = "UNKNOWN"
            self._form_available = False
            self._can_request = False
else:
    SimulatedConsentManager = None


def make_simulated(*, name, args, kwargs, page, options, interstitial_service=False):
    if name == "BannerAd":
        return SimulatedBannerAd(*args, page=page, options=options, **kwargs)
    if name == "InterstitialAd":
        if interstitial_service:
            if SimulatedInterstitialService is None:
                raise RuntimeError("flet-admob: this Flet version has no Service support.")
            return SimulatedInterstitialService(*args, page=page, options=options, **kwargs)
        return SimulatedInterstitialControl(*args, page=page, options=options, **kwargs)
    if name == "ConsentManager":
        if SimulatedConsentManager is None:
            raise RuntimeError("flet-admob: ConsentManager requires flet-ads>=0.86.0.")
        return SimulatedConsentManager(*args, page=page, options=options, **kwargs)
    raise ValueError(f"Unsupported simulated ad type: {name}")
