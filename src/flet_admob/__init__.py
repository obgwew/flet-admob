"""Compatibility wrapper for Flet Ads 0.80.0–0.86.5.

Importing this package never imports ``flet_ads``. Public upstream names are
resolved on first attribute access; BannerAd, InterstitialAd and ConsentManager
are small factories which return the official objects or desktop simulations.
"""
from __future__ import annotations

import importlib
from typing import Any

from flet_admob._runtime import check_runtime_versions

__version__ = "0.2.1"

# Union of names exported by official flet-ads stable releases in the range.
_UPSTREAM_NAMES = frozenset(
    {
        "AdRequest",
        "BannerAd",
        "BaseAd",
        "ConsentDebugSettings",
        "ConsentManager",
        "ConsentRequestParameters",
        "ConsentStatus",
        "DebugGeography",
        "InterstitialAd",
        "PaidAdEvent",
        "PrecisionType",
        "PrivacyOptionsRequirementStatus",
    }
)
_FACTORY_NAMES = {"BannerAd", "InterstitialAd", "ConsentManager"}
_OWN_NAMES = {"enable_test_mode", "banner_for", "interstitial_for"}
__all__ = sorted(_UPSTREAM_NAMES | _OWN_NAMES)

_TEST_MODE = False
_TEST_OPTIONS: dict[str, Any] = {
    "fail_load": False,
    "paid_value_micros": None,
    "paid_currency_code": "USD",
    "paid_precision": None,
}


def _upstream(name: str):
    check_runtime_versions()
    module = importlib.import_module("flet_ads")
    try:
        return getattr(module, name)
    except AttributeError as exc:
        if name == "ConsentManager":
            raise RuntimeError(
                "flet-admob: ConsentManager requires flet-ads>=0.86.0."
            ) from exc
        raise ImportError(f"flet-ads does not export the public name {name!r}.") from exc


def _factory(name: str, args: tuple[Any, ...], kwargs: dict[str, Any], page=None):
    check_runtime_versions()
    from flet_admob._simulation import make_simulated

    if page is None:
        try:
            import flet as ft

            page = getattr(getattr(ft, "context", None), "page", None)
        except Exception:
            page = None

    platform = "unknown"
    if page is not None:
        if bool(getattr(page, "web", False)):
            import flet as ft

            raise ft.FletUnsupportedPlatformException("flet-admob does not support the web platform.")
        raw_platform = getattr(page, "platform", None)
        platform = str(getattr(raw_platform, "value", raw_platform)).lower()
        is_mobile = getattr(raw_platform, "is_mobile", None)
        try:
            if callable(is_mobile) and is_mobile():
                platform = "mobile"
        except Exception:
            pass

    if platform in {"android", "ios", "mobile"} or "android" in platform or "ios" in platform:
        return _upstream(name)(*args, **kwargs)

    is_desktop = any(item in platform for item in ("windows", "macos", "linux"))
    if is_desktop and _TEST_MODE:
        if name == "ConsentManager" and not _supports_consent():
            raise RuntimeError("flet-admob: ConsentManager requires flet-ads>=0.86.0.")
        return make_simulated(
            name=name,
            args=args,
            kwargs=kwargs,
            page=page,
            options=dict(_TEST_OPTIONS),
            interstitial_service=_interstitial_is_service() if name == "InterstitialAd" else False,
        )

    return _upstream(name)(*args, **kwargs)


def _interstitial_is_service() -> bool:
    import flet as ft

    native = _upstream("InterstitialAd")
    service = getattr(ft, "Service", None)
    return service is not None and isinstance(native, type) and issubclass(native, service)


def _supports_consent() -> bool:
    module = importlib.import_module("flet_ads")
    return hasattr(module, "ConsentManager")


def __getattr__(name: str):
    global _TEST_MODE
    if name == "enable_test_mode":
        check_runtime_versions()

        def enable_test_mode(
            *,
            fail_load: bool = False,
            paid_value_micros: float | None = None,
            paid_currency_code: str = "USD",
            paid_precision=None,
        ) -> None:
            """Enable local desktop simulation; disabled by default."""
            global _TEST_MODE
            check_runtime_versions()
            _TEST_MODE = True
            _TEST_OPTIONS.update(
                fail_load=fail_load,
                paid_value_micros=paid_value_micros,
                paid_currency_code=paid_currency_code,
                paid_precision=paid_precision,
            )

        globals()[name] = enable_test_mode
        return enable_test_mode

    if name in _FACTORY_NAMES:
        check_runtime_versions()

        def factory(*args, **kwargs):
            return _factory(name, args, kwargs)

        factory.__name__ = name
        factory.__qualname__ = name
        globals()[name] = factory
        return factory

    if name == "banner_for":
        check_runtime_versions()

        def banner_for(page, *args, **kwargs):
            return _factory("BannerAd", args, kwargs, page=page)

        globals()[name] = banner_for
        return banner_for

    if name == "interstitial_for":
        check_runtime_versions()

        def interstitial_for(page, *args, **kwargs):
            return _factory("InterstitialAd", args, kwargs, page=page)

        globals()[name] = interstitial_for
        return interstitial_for

    if name in _UPSTREAM_NAMES:
        check_runtime_versions()
        resolved = _upstream(name)
        globals()[name] = resolved
        return resolved
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | set(__all__))
