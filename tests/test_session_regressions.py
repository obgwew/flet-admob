from __future__ import annotations

import asyncio
import importlib.metadata

import flet as ft
import msgpack
import pytest
from flet.controls.base_control import BaseControl
from flet.messaging.connection import Connection
from flet.messaging.protocol import configure_encode_object_for_msgpack
from flet.messaging.session import Session
from flet.pubsub.pubsub_hub import PubSubHub

import flet_admob as fta
from flet_admob import _runtime
from flet_admob._simulation import make_simulated


class SerializedConnection(Connection):
    """A transport recorder; Session and Page remain the real Flet classes."""

    def __init__(self, loop):
        super().__init__()
        self.loop = loop
        self.pubsubhub = PubSubHub(loop=loop)
        self.frames: list[bytes] = []

    def send_message(self, message):
        self.frames.append(
            msgpack.packb(
                [message.action, message.body],
                default=configure_encode_object_for_msgpack(BaseControl),
            )
        )

    def get_upload_url(self, file_name, expires):
        return f"memory://{file_name}?expires={expires}"

    def oauth_authorize(self, attrs):
        return None


async def _real_page():
    loop = asyncio.get_running_loop()
    connection = SerializedConnection(loop)
    session = Session(connection)
    attach_connection = getattr(session, "attach_connection", None)
    if callable(attach_connection):
        attach_connection(connection)
    else:
        await session.connect(connection)
    page = session.page
    page.platform = ft.PagePlatform.LINUX
    return session, page, connection


def _register_page(session, page):
    # Flet's register-client path computes the initial page tree and invokes
    # did_mount() on attached controls/services. Serialize that real Page payload
    # as the initial transport frame; subsequent updates use Connection.send_message.
    page.update()
    page_payload = session.get_page_patch()
    connection = session.connection
    connection.frames.append(
        msgpack.packb(
            ["register_page", page_payload],
            default=configure_encode_object_for_msgpack(BaseControl),
        )
    )
    page.update()


async def _wait_mounted_task(control):
    task = getattr(control, "_simulation_task", None)
    if task is not None:
        await asyncio.wrap_future(task)


def _installed_interstitial_service():
    try:
        return fta._interstitial_is_service()
    except ModuleNotFoundError:
        return False


@pytest.fixture(autouse=True)
def simulation_mode(monkeypatch):
    monkeypatch.setattr(_runtime, "check_runtime_versions", lambda **_kwargs: None)
    monkeypatch.setattr(fta, "_TEST_MODE", True)
    monkeypatch.setattr(
        fta,
        "_TEST_OPTIONS",
        {
            "fail_load": False,
            "paid_value_micros": None,
            "paid_currency_code": "USD",
            "paid_precision": None,
        },
    )


def test_installed_modern_interstitial_is_an_unregistered_service_without_append():
    try:
        installed = importlib.metadata.version("flet-ads")
    except importlib.metadata.PackageNotFoundError:
        pytest.skip("flet-ads is installed in scripts/test_python_matrix.sh environments")
    if tuple(map(int, installed.split(".")[:3])) < (0, 82, 0):
        pytest.skip("0.80–0.81 are covered by the legacy Control test")

    async def scenario():
        session, page, connection = await _real_page()
        ad = fta.InterstitialAd(unit_id="test-unit")
        assert isinstance(ad, ft.Service)
        assert ad not in page._services._services
        assert ad not in page.overlay
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert connection.frames
        assert all(isinstance(frame, bytes) for frame in connection.frames)
        for frame in connection.frames:
            msgpack.unpackb(frame, raw=False)

    asyncio.run(scenario())


def test_legacy_interstitial_is_control_and_requires_overlay_registration():
    async def scenario():
        session, page, connection = await _real_page()
        ad = make_simulated(
            name="InterstitialAd",
            args=(),
            kwargs={"unit_id": "test-unit"},
            page=page,
            options={"fail_load": False},
            interstitial_service=False,
        )
        assert isinstance(ad, ft.Control)
        assert not isinstance(ad, ft.Service)
        assert ad not in page.overlay
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert ad._simulation_loaded
        assert connection.frames

    asyncio.run(scenario())


def test_banner_dispatches_on_click_through_the_real_session():
    async def scenario():
        session, page, connection = await _real_page()
        clicked = []
        ad = fta.BannerAd(unit_id="test-unit", on_click=lambda event: clicked.append(event.name))
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        await session.dispatch_event(ad._i, "click", None)
        assert clicked == ["click"]
        assert connection.frames

    asyncio.run(scenario())


def test_banner_emits_impression_after_loading():
    async def scenario():
        session, page, _connection = await _real_page()
        seen = []
        ad = fta.BannerAd(unit_id="test-unit", on_impression=lambda event: seen.append(event.name))
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert seen == ["impression"]

    asyncio.run(scenario())


def test_banner_paid_event_uses_explicit_value_micros_and_currency():
    flet_ads = pytest.importorskip("flet_ads")
    paid_type = flet_ads.PaidAdEvent
    precision_type = flet_ads.PrecisionType

    async def scenario():
        session, page, _connection = await _real_page()
        events = []
        fta.enable_test_mode(paid_value_micros=12345, paid_currency_code="CAD")
        ad = fta.BannerAd(unit_id="test-unit", on_paid=events.append)
        page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        assert len(events) == 1
        event = events[0]
        assert isinstance(event, paid_type)
        assert event.name == "paid"
        assert event.control is ad
        assert event.value == 12345
        assert event.currency_code == "CAD"
        assert event.precision == precision_type.ESTIMATED

    asyncio.run(scenario())


def test_interstitial_close_is_idempotent():
    async def scenario():
        session, page, _connection = await _real_page()
        closed = []
        service = _installed_interstitial_service()
        ad = make_simulated(
            name="InterstitialAd",
            args=(),
            kwargs={"unit_id": "test-unit", "on_close": lambda event: closed.append(event.name)},
            page=page,
            options={"fail_load": False},
            interstitial_service=service,
        )
        assert isinstance(ad, ft.Service) is service
        if service:
            assert ad not in page._services._services
        else:
            page.overlay.append(ad)
        _register_page(session, page)
        await _wait_mounted_task(ad)
        await ad.show()
        await ad._close_test_dialog()
        await ad._close_test_dialog()
        assert closed == ["close"]

    asyncio.run(scenario())


def test_interstitial_show_before_load_is_a_noop_not_an_exception():
    async def scenario():
        session, page, _connection = await _real_page()
        service = _installed_interstitial_service()
        ad = make_simulated(
            name="InterstitialAd",
            args=(),
            kwargs={"unit_id": "test-unit"},
            page=page,
            options={"fail_load": False},
            interstitial_service=service,
        )
        if not service:
            page.overlay.append(ad)
        _register_page(session, page)
        assert not ad._simulation_loaded
        await ad.show()  # must be harmless while the scheduled load is pending
        await _wait_mounted_task(ad)
        assert ad._simulation_loaded is True

    asyncio.run(scenario())
