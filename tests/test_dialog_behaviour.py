"""Simulator behaviour checked against flet-ads (interstitial.dart, consent_manager.dart)."""
from __future__ import annotations

import asyncio

import flet as ft
import pytest

import flet_admob as fta
from flet_admob import _runtime
from flet_admob._simulation import SimulatedConsentManager, make_simulated
from test_session_regressions import _real_page, _register_page, _wait_mounted_task


@pytest.fixture(autouse=True)
def no_version_check(monkeypatch):
    monkeypatch.setattr(_runtime, "check_runtime_versions", lambda **_kw: None)


async def _settle():
    for _ in range(10):
        await asyncio.sleep(0)


async def _interstitial(**handlers):
    session, page, connection = await _real_page()
    _register_page(session, page)
    ad = make_simulated(
        name="InterstitialAd", args=(), kwargs={"unit_id": "t", **handlers},
        page=page, options={}, interstitial_service=True,
    )
    await _wait_mounted_task(ad)
    return session, page, ad


async def _consent():
    session, page, connection = await _real_page()
    _register_page(session, page)
    manager = SimulatedConsentManager(page=page)
    await manager.request_consent_info_update()
    return session, page, manager


async def _click(session, control):
    await session.dispatch_event(control._i, "click", None)
    await _settle()


async def _dismiss(session, dialog):
    await session.dispatch_event(dialog._i, "dismiss", None)
    await _settle()


def test_close_keeps_the_dialog_mounted_until_the_client_dismisses_it():
    async def scenario():
        session, page, ad = await _interstitial()
        await ad.show()
        dialog = ad._simulation_dialog
        await _click(session, dialog.actions[0])
        assert dialog.open is False
        # Removing it in the same update leaves it on screen in the real client.
        assert dialog in page._dialogs.controls
        await _dismiss(session, dialog)
        assert dialog not in page._dialogs.controls

    asyncio.run(scenario())


def test_clicking_the_interstitial_ad_fires_on_click():
    async def scenario():
        seen = []
        session, _page, ad = await _interstitial(on_click=lambda e: seen.append(e.name))
        await ad.show()
        await _click(session, ad._simulation_dialog.content)
        assert seen == ["click"]

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["load_and_show_consent_form_if_required", "show_privacy_options_form"])
def test_consent_forms_return_only_after_dismissal(method):
    async def scenario():
        session, _page, manager = await _consent()
        task = asyncio.create_task(getattr(manager, method)())
        await _settle()
        assert not task.done()
        await _click(session, manager._simulation_dialog.actions[0])
        await asyncio.wait_for(task, 1)

    asyncio.run(scenario())


def test_second_call_while_open_does_not_stack_a_second_dialog():
    async def scenario():
        session, page, manager = await _consent()
        first = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        second = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        await _settle()
        assert len(page._dialogs.controls) == 1
        await _click(session, manager._simulation_dialog.actions[0])
        await asyncio.wait_for(asyncio.gather(first, second), 1)

    asyncio.run(scenario())


def test_late_dismiss_of_an_old_dialog_does_not_close_the_new_one():
    async def scenario():
        session, _page, manager = await _consent()
        first = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        await _settle()
        old = manager._simulation_dialog
        await _click(session, old.actions[0])
        second = asyncio.create_task(manager.show_privacy_options_form())
        await _settle()
        await _dismiss(session, old)
        assert manager._simulation_dialog.open is True
        assert not second.done()
        await _click(session, manager._simulation_dialog.actions[0])
        await asyncio.wait_for(asyncio.gather(first, second), 1)

    asyncio.run(scenario())


def test_dismissal_by_the_app_fires_on_close_once():
    async def scenario():
        closed = []
        session, page, ad = await _interstitial(on_close=lambda e: closed.append(e.name))
        await ad.show()
        dialog = page.pop_dialog()
        await _dismiss(session, dialog)
        assert closed == ["close"]

    asyncio.run(scenario())


def test_repeated_consent_update_keeps_obtained_consent():
    async def scenario():
        session, _page, manager = await _consent()
        task = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        await _settle()
        await _click(session, manager._simulation_dialog.actions[0])
        await asyncio.wait_for(task, 1)
        await manager.request_consent_info_update()
        assert await manager.can_request_ads() is True

    asyncio.run(scenario())


def test_web_raises_the_flet_platform_exception(monkeypatch):
    async def scenario():
        _session, page, _connection = await _real_page()
        page.web = True
        with pytest.raises(ft.FletUnsupportedPlatformException):
            fta.banner_for(page, unit_id="t")

    asyncio.run(scenario())
