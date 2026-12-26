# Changelog

## 0.2.2 (not published)

### Changed

- Full package with its own Flutter code again, instead of the 0.2.1 wrapper
  around `flet-ads`.
- Flet 0.80 to 1.2.
- `google_mobile_ads` 9.2.0 or newer.
- The desktop simulation is off by default: call `enable_test_mode()`.
- `enable_test_mode(paid_value=...)` replaces `paid_value_micros`; the value is
  in units of the currency.

### Added

- Desktop simulation of every ad format, `ConsentManager` and `MobileAds`.

### Removed

- `DesktopTestMode` and the `FLET_ADS_DESKTOP_TEST` environment variable.

### Known limitation

- Theme color names are ignored in native ad templates.
