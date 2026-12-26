# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## 0.2.1

### Changed

- All simulator texts, errors and warnings are now in English.

## Unreleased

### Changed

- Require `google_mobile_ads` 9.1.0 or newer for Google's `AgeRestrictedTreatment` API.

### Added

- Add the desktop test-ad simulation (by obgwew): on Windows, macOS and Linux every ad class (`BannerAd`, `NativeAd`, `InterstitialAd`, `RewardedAd`, `RewardedInterstitialAd`, `AppOpenAd`, the Ad Manager ads and `AdPreloader`) now runs through a pure-Python simulator with the same API, so ad flows and reward callbacks can be tested on a PC. `ConsentManager`, `MobileAds` and `RequestConfiguration` answer with safe test values. Ads show one of three built-in pixel-art test images at random (or your own images, or a gray "Test ads for PC" placeholder), optionally auto-closing after a configurable time, and always with a close (X) button. Configure with `DesktopTestMode.configure(...)`; set `FLET_ADMOB_DESKTOP_TEST=0` to disable. Mobile behavior is unchanged.
- Add `RewardedAd` and `RewardedInterstitialAd` services with typed reward events and Google's official test unit IDs.
- Add an explicitly applied global `RequestConfiguration` service for test devices, maximum content rating, and current age-restricted treatment settings.
- Add opt-in anchored adaptive banners via `BannerAd(adaptive=True)`; the standard fixed banner remains the default.
- Add `AppOpenAd` with foreground transition notifications, four-hour cache expiry, and automatic display only after a background-to-foreground transition.
- Export and complete `NativeAd` template support; fix template enum/color parsing and manage native ad instances in the widget lifecycle.
- Register `NativeAdControl` with the Flet extension and pass through `factory_id`; custom factories still require app-specific Android/iOS native layout and registration code.

### Fixed

- Manage banner ads in the widget lifecycle, reload when the ad unit or request changes, and ignore callbacks from disposed ads.
- Keep interstitial ads instance-local, report an error when `show()` is called before loading, and guard callbacks after disposal.
- Use Google’s official banner test IDs for banner fallbacks and serialize paid-event precision by enum name.
- Convert paid-event values from micros to currency units and document the Python event value unit.

## 0.86.0

### Added

- New `ConsentManager` service for gathering and managing user consent for ads (e.g. GDPR/EEA) via Google's User Messaging Platform (UMP): request consent updates, present the consent and privacy options forms, and read the consent status before requesting ads ([#6569](https://github.com/flet-dev/flet/issues/6569), [#6615](https://github.com/flet-dev/flet/pull/6615)) by @ndonkoHenri.

## 0.82.0

### Changed

- Refactored ads controls: `BaseAd` is now based on `flet.BaseControl`, `InterstitialAd` is now a `flet.Service`, `BannerAd` is now a `flet.LayoutControl`, and examples were updated ([#6194](https://github.com/flet-dev/flet/issues/6194), [#6235](https://github.com/flet-dev/flet/pull/6235)).

## 0.80.0

### Added

- Deployed online documentation: https://flet-dev.github.io/flet-admob/

### Changed

- Refactored all controls to use `@flet.control` dataclass-style definition.

## 0.1.0

Initial release.

### Added (SDK features, not yet device-tested)

- `MobileAds` service, paid events and immersive mode for full-screen ads, server-side verification, fixed and inline adaptive banner sizes, native ad options, response info in `on_load` data.
- Ad Manager banner (including fluid) and interstitial, ad preloading, mediation extras and collapsible banners.
