"""Example for flet-ads 0.82.0–0.86.5; InterstitialAd is a Service."""
import flet as ft
import flet_admob as fta


def main(page: ft.Page):
    fta.enable_test_mode()  # no network request on desktop; mobile uses upstream

    # No append on 0.82+: the official service registers itself, and the local
    # simulator loads without being registered or sent to the client.
    ad = fta.InterstitialAd(
        unit_id="ca-app-pub-3940256099942544/1033173712",
        on_load=lambda _event: print("Interstitial loaded"),
        on_close=lambda _event: print("Interstitial closed"),
    )
    page.update()

    async def show(_event):
        await ad.show()

    page.add(ft.Button("Show interstitial", on_click=show))


ft.run(main)
