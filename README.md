# flet-admob

[![python](https://img.shields.io/badge/python-%3E%3D3.11-%2334D058)](https://www.python.org)
[![license](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)

Display Google Ads in [Flet](https://flet.dev) apps, and test your ad flow on a computer.

It is a small wrapper around [flet-ads](https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-ads) by the Flet team, with a desktop test mode added by obgwew. See [NOTICE](NOTICE).

## Platform Support

| Platform | Windows | macOS | Linux | iOS | Android | Web |
|----------|---------|-------|-------|-----|---------|-----|
| Supported|   🧪    |  🧪   |  🧪   | ✅  |   ✅    | ❌  |

✅ real ads through `flet-ads` · 🧪 local test simulation, no real ads · ❌ not supported

## Usage

### Installation

Works with Flet `0.80.0` to `0.86.5`. `flet` and `flet-ads` must have the **same version**, and this package does not install them for you. From the project folder:

```bash
pip install "flet==0.86.5" "flet-ads==0.86.5" .
```

### Example

```python
import flet as ft
import flet_admob as fta


def main(page: ft.Page):
    fta.enable_test_mode()  # desktop only; phones still use flet-ads

    banner = fta.BannerAd(
        unit_id="ca-app-pub-3940256099942544/9214589741",  # Android test ID
        width=320,
        height=50,
    )
    interstitial = fta.InterstitialAd(
        unit_id="ca-app-pub-3940256099942544/1033173712",  # Android test ID
        on_close=lambda e: print("closed"),
    )

    async def show(e):
        await interstitial.show()

    page.add(banner, ft.Button("Show interstitial", on_click=show))


ft.run(main)
```

This example is for Flet `0.82.0` and newer. On `0.80.x` and `0.81.x`, also add `page.overlay.append(interstitial)`.

### App IDs for mobile builds

Add your AdMob app IDs to `pyproject.toml` (the values below are Google's test IDs):

```toml
[tool.flet.android.meta_data]
"com.google.android.gms.ads.APPLICATION_ID" = "ca-app-pub-3940256099942544~3347511713"

[tool.flet.ios.info]
GADApplicationIdentifier = "ca-app-pub-3940256099942544~1458002511"
```

## Good to know

- Test mode is **off** by default. Without it, ads raise an error on desktop, as `flet-ads` does.
- Supported: `BannerAd`, `InterstitialAd`, and `ConsentManager` (Flet `0.86.0` and newer).
- Create ads inside `main` or an event handler.
- An interstitial can be shown only once. Create a new one for the next ad.
- To test errors use `fta.enable_test_mode(fail_load=True)`. To test `on_paid` on a banner use `fta.enable_test_mode(paid_value_micros=1000)`.
- The simulator has been tried on Linux only, not yet on Windows or macOS.
- Replace the test IDs with your own before publishing your app.
