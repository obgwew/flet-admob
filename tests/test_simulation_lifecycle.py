from __future__ import annotations

import asyncio

import flet as ft
import pytest

import flet_admob
from flet_admob import _runtime
from flet_admob._simulation import SimulatedConsentManager, make_simulated
from test_session_regressions import _real_page, _register_page, _wait_mounted_task


@pytest.fixture(autouse=True)
def clean_module_state(monkeypatch):
    monkeypatch.setattr(_runtime, "check_runtime_versions", lambda **_kw: None)
    monkeypatch.setattr(flet_admob, "_TEST_MODE", True)
    monkeypatch.setattr(
        flet_admob,
        "_TEST_OPTIONS",
        {"fail_load": False, "paid_value_micros": None, "paid_currency_code": "USD", "paid_precision": None},
    )


def test_async_on_load_can_await_show_after_constructor_and_mount():
    async def scenario():
        session, page, connection = await _real_page()
        returned = False
        seen = []
        ad = None

        async def on_load(event):
            assert returned is True
            assert event.name == "load"
            assert event.data is None
            assert event.control is ad
            assert event.page is page
            seen.append("load-start")
            await ad.show()
            seen.append("show-finished")

        ad = make_simulated(
            name="InterstitialAd",
            args=(),
            kwargs={
                "unit_id": "test",
                "on_load": on_load,
                "on_open": lambda event: seen.append(event.name),
                "on_impression": lambda event: seen.append(event.name),
            },
            page=page,
            options={"fail_load": False},
            interstitial_service=False,
        )
        returned = True
        assert seen == []  # nothing is emitted from __init__
        assert isinstance(ad, ft.Control) and not isinstance(ad, ft.Service)
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert seen == ["load-start", "open", "impression", "show-finished"]
        assert len(connection.frames) > 0
        assert ad in page.overlay  # the interstitial remains attached

    asyncio.run(scenario())


def test_load_error_is_deferred_until_object_is_attached():
    async def scenario():
        session, page, _connection = await _real_page()
        returned = False
        received = []

        async def on_error(event):
            assert returned is True
            assert event.name == "error"
            assert isinstance(event.data, str)
            assert event.control._simulation_mounted
            received.append(event.data)

        ad = make_simulated(
            name="BannerAd",
            args=(),
            kwargs={"unit_id": "test", "on_error": on_error},
            page=page,
            options={"fail_load": True},
        )
        returned = True
        assert received == []
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert len(received) == 1

    asyncio.run(scenario())


def test_consent_dialog_uses_session_events_and_never_registers_a_service():
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr("flet_admob._simulation._enum_value", lambda _name, member: member)

    async def scenario():
        session, page, connection = await _real_page()
        manager = SimulatedConsentManager(page=page)
        assert manager not in page.services
        await manager.request_consent_info_update()
        assert await manager.is_consent_form_available() is True
        assert await manager.can_request_ads() is False
        assert await manager.get_privacy_options_requirement_status() == "REQUIRED"

        _register_page(session, page)
        task = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        await asyncio.sleep(0.01)
        assert len(page._dialogs.controls) == 1
        dialog = page._dialogs.controls[0]
        assert manager._consent_status == "REQUIRED"  # opening alone is not consent
        button = dialog.actions[0]
        await session.dispatch_event(button._i, "click", None)
        await asyncio.wait_for(task, 1)
        assert manager._consent_status == "OBTAINED"
        assert await manager.can_request_ads() is True
        assert connection.frames

        await manager.reset()
        assert await manager.can_request_ads() is False
        assert await manager.is_consent_form_available() is False

    try:
        asyncio.run(scenario())
    finally:
        monkeypatch.undo()
