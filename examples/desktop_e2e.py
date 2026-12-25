import flet as ft
import flet_admob as fta

def main(page: ft.Page):
    fta.enable_test_mode(paid_value_micros=12345)
    say = lambda tag: (lambda e: print(tag, e.name, flush=True))
    banner = fta.BannerAd(unit_id="t", on_load=say("banner"), on_click=say("banner"),
                          on_impression=say("banner"), on_paid=say("banner"))
    ad = fta.InterstitialAd(unit_id="t", **{f"on_{n}": say("inter") for n in ("load", "open", "impression", "click", "close")})
    if not isinstance(ad, ft.Service):
        page.overlay.append(ad)  # 0.80-0.81 only: InterstitialAd is a Control

    async def show(e):
        await ad.show()

    buttons = [ft.Button("show", on_click=show)]
    if hasattr(__import__("flet_ads"), "ConsentManager"):
        manager = fta.ConsentManager()

        async def consent(e):
            await manager.request_consent_info_update()
            await manager.load_and_show_consent_form_if_required()
            print("consent returned", await manager.get_consent_status(), await manager.can_request_ads(), flush=True)

        async def privacy(e):
            await manager.show_privacy_options_form()
            print("privacy returned", await manager.get_privacy_options_requirement_status(), flush=True)

        buttons += [ft.Button("consent", on_click=consent), ft.Button("privacy", on_click=privacy)]
    page.add(banner, *buttons)

ft.run(main)
