# flet-admob

> **Note:** This project is based on [flet-admob](https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-admob) by the Flet team (Apache-2.0), with modifications and additions by obgwew. See [NOTICE](NOTICE).

[![pypi](https://img.shields.io/pypi/v/flet-admob.svg)](https://pypi.python.org/pypi/flet-admob)
[![downloads](https://static.pepy.tech/badge/flet-admob/month)](https://pepy.tech/project/flet-admob)
[![python](https://img.shields.io/badge/python-%3E%3D3.10-%2334D058)](https://pypi.org/project/flet-admob)
[![docstring coverage](https://flet.dev/docs/assets/badges/docs-coverage/flet-admob.svg)](https://flet.dev/docs/assets/badges/docs-coverage/flet-admob.svg)
[![license](https://img.shields.io/badge/License-Apache_2.0-green.svg)](https://github.com/flet-dev/flet/blob/main/sdk/python/packages/flet-admob/LICENSE) 

Display Google Ads in [Flet](https://flet.dev) apps.

> **[Try Flet online in Flet Studio](https://studio.flet.dev/?utm_source=pypi&utm_medium=readme&utm_campaign=flet-admob)**
>
> Prototype your Flet app interface in the browser, then add mobile ads in your local project. Write your own Python code or get help from the AI agent.

It is based on the [google_mobile_ads](https://pub.dev/packages/google_mobile_ads) Flutter package.

## Documentation

Detailed documentation to this package can be found [here](https://flet.dev/docs/controls/ads/).

## Platform Support

| Platform | Windows | macOS | Linux | iOS | Android | Web |
|----------|---------|-------|-------|-----|---------|-----|
| Supported|   🧪    |  🧪   |  🧪   |  ✅  |    ✅    |  ❌  |

✅ real ads · 🧪 desktop test simulation (no real ads, see below) · ❌ not supported

## Desktop test mode (Windows / macOS / Linux)

Google Mobile Ads only runs on phones, but you can test your ad flow on a
computer with the **same code**. When the app runs on a desktop, flet-admob
automatically replaces the native SDK with a small Python simulator:

- Banner / native ads become a test banner of the requested size.
- Interstitial, rewarded, rewarded-interstitial and app-open ads appear as a
  full-window overlay; `AdPreloader` works too.
- The creative is one of 3 built-in pixel-art test images chosen at random, your
  own images, or a gray box with the small text *Test ads for PC*.
- A close (**X**) button is always there. In **timed** mode a countdown is shown
  and the ad closes itself after `duration` seconds.
- All callbacks fire: `on_load`, `on_open`, `on_impression`, `on_paid`,
  `on_reward`, `on_close`, ... A reward is granted when the timer ends (timed
  mode) or when X is pressed (untimed mode). Clicks are not simulated.
- `ConsentManager`, `MobileAds` and `RequestConfiguration` return safe values.

```python
import flet_admob as fta

# optional - the defaults already work
fta.DesktopTestMode.configure(
    timed=True,        # auto-close after `duration` seconds
    duration=5,
    use_images=True,   # False -> gray "Test ads for PC" box
    # images=["my_ad.png"],   # your own creatives
)
```

Set the environment variable `FLET_ADMOB_DESKTOP_TEST=0` (or call
`fta.DesktopTestMode.disable()`) to get the original "mobile only" behavior.
Tip: unit ids are ignored by the simulator, so use
`ids.get(page.platform, "test")` instead of `ids[page.platform]`.
See `examples/desktop_test`.

## Usage

### Installation

To install the `flet-admob` package and add it to your project dependencies:

- Using `uv`:
    ```bash
    uv add flet-admob
    ```

- Using `pip`:
    ```bash
    pip install flet-admob
    ```
    After this, you will have to manually add this package to your `requirements.txt` or `pyproject.toml`.

### Examples

For examples, see [these](https://github.com/flet-dev/flet/tree/main/sdk/python/examples/extensions/ads).
