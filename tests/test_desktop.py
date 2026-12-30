import asyncio

import flet as ft
import pytest

import flet_admob as fta


class Page:
    web = False

    def __init__(self, platform=ft.PagePlatform.LINUX):
        self.platform = platform
        self.dialogs = []
        self.tasks = []

    def run_task(self, handler):
        task = asyncio.get_running_loop().create_task(handler())
        self.tasks.append(task)
        return task

    def show_dialog(self, dialog):
        dialog.open = True
        self.dialogs.append(dialog)


@pytest.fixture(autouse=True)
def test_mode(monkeypatch):
    # The fake page has no client to update.
    for control in (ft.Container, ft.Text, ft.AlertDialog):
        monkeypatch.setattr(control, "update", lambda self: None)
    fta.enable_test_mode(load_delay=0, ad_seconds=0, paid_value=0.5)
    yield
    fta.disable_test_mode()


async def settle(page):
    while pending := [t for t in page.tasks if not t.done()]:
        await asyncio.gather(*pending)


def click(dialog, index):
    return dialog.actions[index].on_click(None)


FULL_SCREEN = [
    fta.interstitial_for,
    fta.ad_manager_interstitial_for,
    fta.rewarded_for,
    fta.rewarded_interstitial_for,
    fta.app_open_for,
]


@pytest.mark.parametrize("factory", FULL_SCREEN)
def test_full_screen_flow(factory):
    async def run():
        page, events = Page(), []
        names = ["load", "open", "impression", "close", "paid"]
        handlers = {f"on_{n}": lambda e: events.append(e.name) for n in names}
        ad = factory(page, unit_id="test", **handlers)
        with pytest.raises(RuntimeError):
            await ad.show()
        await settle(page)
        await ad.show()
        await settle(page)
        await click(page.dialogs[0], 1)
        with pytest.raises(RuntimeError):
            await ad.show()
        assert events == ["load", "open", "impression", "paid", "close"]

    asyncio.run(run())


def test_reward_event():
    async def run():
        page, rewards = Page(), []
        ad = fta.rewarded_for(page, unit_id="test", on_reward=rewards.append)
        await settle(page)
        await ad.show()
        await settle(page)
        assert [(r.amount, r.type) for r in rewards] == [(10, "coins")]

    asyncio.run(run())


def test_load_failure():
    async def run():
        fta.enable_test_mode(load_delay=0, fail_load=True)
        page, errors = Page(), []
        fta.interstitial_for(page, unit_id="test", on_error=errors.append)
        fta.banner_for(page, unit_id="test", on_error=errors.append)
        await settle(page)
        assert [e.code for e in errors] == [3, 3]

    asyncio.run(run())


def test_inline_ads():
    async def run():
        page, loaded = Page(), []
        boxes = [
            factory(page, unit_id="test", on_load=loaded.append)
            for factory in (fta.banner_for, fta.ad_manager_banner_for, fta.native_for)
        ]
        await settle(page)
        assert len(loaded) == 3
        assert (boxes[0].width, boxes[0].height) == (320, 50)

    asyncio.run(run())


def test_preloader():
    async def run():
        page = Page()
        ad = fta.preloader_for(
            page, unit_id="test", ad_format=fta.PreloadAdFormat.INTERSTITIAL
        )
        await settle(page)
        assert await ad.get_available_count() == 2
        await ad.show()
        assert await ad.get_available_count() == 1

    asyncio.run(run())


def test_consent_and_settings():
    async def run():
        page = Page()
        consent = fta.consent_manager_for(page)
        await consent.request_consent_info_update()
        assert not await consent.can_request_ads()
        form = asyncio.create_task(consent.load_and_show_consent_form_if_required())
        await asyncio.sleep(0)
        await click(page.dialogs[0], 0)
        await form
        assert await consent.can_request_ads()
        assert await fta.mobile_ads_for(page).get_version() == "desktop-simulation"

    asyncio.run(run())


def test_typos_fail_like_the_real_class():
    with pytest.raises(TypeError):
        fta.interstitial_for(Page(), unit_id="test", on_lod=print)


def test_off_by_default():
    fta.disable_test_mode()
    with pytest.raises(ft.FletUnsupportedPlatformException):
        fta.banner_for(Page(), unit_id="test")


def test_mobile_gets_real_controls():
    page = Page(ft.PagePlatform.ANDROID)
    assert isinstance(fta.banner_for(page, unit_id="test"), fta.BannerAd)
    assert isinstance(fta.interstitial_for(page, unit_id="test"), fta.InterstitialAd)
