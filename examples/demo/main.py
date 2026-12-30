import flet as ft

import flet_admob as fta

# Google's Android test unit IDs.
BANNER = "ca-app-pub-3940256099942544/9214589741"
INTERSTITIAL = "ca-app-pub-3940256099942544/1033173712"
REWARDED = "ca-app-pub-3940256099942544/5224354917"


def main(page: ft.Page):
    if not page.platform.is_mobile():
        fta.enable_test_mode()

    log = ft.Column()

    def say(text):
        log.controls.append(ft.Text(text))
        page.update()

    def button(label, factory, unit_id, **handlers):
        ad = factory(
            page,
            unit_id=unit_id,
            on_load=lambda e: say(f"{label}: loaded"),
            on_error=lambda e: say(f"{label}: {e.message}"),
            **handlers,
        )

        async def show(e):
            try:
                await ad.show()
            except RuntimeError as error:
                say(str(error))
                await ad.load()

        return ft.Button(f"Show {label}", on_click=show), ad

    interstitial, keep1 = button("interstitial", fta.interstitial_for, INTERSTITIAL)
    rewarded, keep2 = button(
        "rewarded",
        fta.rewarded_for,
        REWARDED,
        on_reward=lambda e: say(f"reward: {e.amount} {e.type}"),
    )
    # Services must stay referenced, or Flet removes them.
    page.data = [keep1, keep2]

    page.scroll = ft.ScrollMode.AUTO
    page.add(
        ft.SafeArea(
            ft.Column(
                [fta.banner_for(page, unit_id=BANNER), interstitial, rewarded, log]
            )
        )
    )


ft.run(main)
