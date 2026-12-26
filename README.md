# flet-admob 0.2.2 (unpublished test version)

Google Mobile Ads for Flet 0.80 to 1.2, with its own Flutter code (it does not
depend on `flet-ads`) and an opt-in desktop simulation.

- Android and iOS: banner, native, interstitial, rewarded, rewarded interstitial,
  app open, Ad Manager ads, preloading, consent (UMP) and SDK settings.
- Windows, macOS and Linux: simulation only.
- Web: not supported.

Set your AdMob app ID in the app's `pyproject.toml`, or the app closes on start.
See the Google documentation for the Android manifest and iOS `Info.plist` keys.

## Desktop simulation

Off by default. The `*_for(page, ...)` functions return the real ad on a phone
and a simulation on desktop:

```python
if not page.platform.is_mobile():
    fta.enable_test_mode(ad_seconds=5)

ad = fta.rewarded_for(page, unit_id="...", on_reward=give_reward)
```

`examples/demo/main.py` is a complete app.

Limits: a simulation checks your app's flow, not real ads. `app_open_for` shows
only on `show()`, and clicks on a full-screen ad come from a "Test click" button.

## Known limitation

In `NativeAdTemplateStyle`, use hex or named colors (`#ff0000`, `red,0.5`).
Theme colors such as `primary` are ignored.
