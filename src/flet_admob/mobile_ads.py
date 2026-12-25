from typing import Any

import flet as ft

__all__ = ["MobileAds"]


@ft.control("MobileAds")
class MobileAds(ft.Service):
    """Global Google Mobile Ads SDK settings and diagnostics. Android and iOS only."""

    async def get_initialization_status(self) -> dict[str, Any]:
        """Return the state, description and latency of each mediation adapter."""
        return await self._invoke_method("get_initialization_status")

    async def get_version(self) -> str:
        """Return the native SDK version."""
        return await self._invoke_method("get_version")

    async def get_request_configuration(self) -> dict[str, Any]:
        """Return the current global request configuration."""
        return await self._invoke_method("get_request_configuration")

    async def set_app_muted(self, muted: bool):
        """Mute or unmute video ads."""
        await self._invoke_method("set_app_muted", {"muted": muted})

    async def set_app_volume(self, volume: float):
        """Set video ad volume, from 0.0 to 1.0."""
        if not 0.0 <= volume <= 1.0:
            raise ValueError("volume must be between 0.0 and 1.0")
        await self._invoke_method("set_app_volume", {"volume": volume})

    async def set_same_app_key_enabled(self, enabled: bool):
        """Enable or disable the same app key (iOS)."""
        await self._invoke_method("set_same_app_key_enabled", {"enabled": enabled})

    async def disable_sdk_crash_reporting(self):
        """Disable SDK crash reporting (iOS)."""
        await self._invoke_method("disable_sdk_crash_reporting")

    async def disable_mediation_initialization(self):
        """Disable mediation adapter initialization; call before loading ads."""
        await self._invoke_method("disable_mediation_initialization")

    async def open_ad_inspector(self):
        """Open Ad Inspector (registered test devices only)."""
        await self._invoke_method("open_ad_inspector", timeout=3600)

    async def open_debug_menu(self, unit_id: str):
        """Open the debug menu for an ad unit."""
        await self._invoke_method("open_debug_menu", {"unit_id": unit_id})
