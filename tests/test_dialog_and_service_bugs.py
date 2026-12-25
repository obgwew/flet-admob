from __future__ import annotations

import asyncio
import gc
import weakref

import pytest

from flet_admob._simulation import SimulatedConsentManager, make_simulated
from test_session_regressions import _real_page, _register_page, _wait_mounted_task

_PREFIX = b"FletAdmobLocal"


def _interstitial(page, **handlers):
    return make_simulated(
        name="InterstitialAd",
        args=(),
        kwargs={"unit_id": "test-unit", **handlers},
        page=page,
        options={"fail_load": False},
        interstitial_service=True,
    )


def test_second_dialog_on_same_object_can_be_closed_once(monkeypatch):
    async def scenario():
        session, page, _connection = await _real_page()
        manager = SimulatedConsentManager(page=page)
        closed = []
        manager._simulation_handlers["on_close"] = lambda e: closed.append(e.name)
        _register_page(session, page)
        await manager.request_consent_info_update()

        for opener in (
            manager.load_and_show_consent_form_if_required,
            manager.show_privacy_options_form,
        ):
            task = asyncio.create_task(opener())
            await asyncio.sleep(0.01)
            dialog = manager._simulation_dialog
            button = dialog.actions[0]
            await session.dispatch_event(button._i, "click", None)
            assert dialog.open is False
            await asyncio.wait_for(task, 1)
            await manager._close_test_dialog()  # double close stays harmless

        assert closed == ["close", "close"]

    asyncio.run(scenario())


def test_interstitial_type_is_never_serialized_and_loads_without_append():
    async def scenario():
        session, page, connection = await _real_page()
        loaded = []
        ad = _interstitial(page, on_load=lambda e: loaded.append(e.name))
        assert loaded == []  # never from the constructor
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert loaded == ["load"]
        await ad.show()
        assert connection.frames
        assert not any(_PREFIX in frame for frame in connection.frames)
        assert ad not in page._services._services

    asyncio.run(scenario())


def test_consent_manager_type_is_never_serialized():
    async def scenario():
        session, page, connection = await _real_page()
        manager = SimulatedConsentManager(page=page)
        _register_page(session, page)
        await manager.request_consent_info_update()
        task = asyncio.create_task(manager.load_and_show_consent_form_if_required())
        await asyncio.sleep(0.01)
        await manager._close_test_dialog()
        await task
        assert connection.frames
        assert not any(_PREFIX in frame for frame in connection.frames)
        assert manager not in page._services._services

    asyncio.run(scenario())


def test_unreferenced_interstitial_is_kept_alive_by_the_page():
    async def scenario():
        session, page, _connection = await _real_page()
        ad = _interstitial(page)
        ref = weakref.ref(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        del ad
        gc.collect()
        assert ref() is not None
        assert ref() not in page._services._services  # not via Flet's registry

    asyncio.run(scenario())
