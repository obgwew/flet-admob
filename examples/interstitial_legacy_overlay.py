"""Example for flet-ads 0.80.x–0.81.x (InterstitialAd is a Control)."""
import flet as ft
import flet_admob as fta


def main(page: ft.Page):
    fta.enable_test_mode()  # desktop only; real native ads remain native on mobile

    async def on_load(_event):
        print("Interstitial loaded")

    ad = fta.InterstitialAd(
        unit_id="ca-app-pub-3940256099942544/1033173712",
        on_load=on_load,
        on_close=lambda _event: print("Interstitial closed"),
    )
    # Required for 0.80.x–0.81.x. flet-admob never inserts the control itself.
    page.overlay.append(ad)
    page.update()

    async def show(_event):
        await ad.show()

    page.add(ft.Button("Show interstitial", on_click=show))


ft.run(main)
