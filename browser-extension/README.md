# FluentFlags browser extensions

Load FluentFlags locally in Chrome, Edge, or Firefox. The bundled font covers all 262 flags and leaves ordinary text and other emoji alone.

## Download

| Browser | Package | Installation |
| --- | --- | --- |
| Chrome, Chromium, Edge | [Chrome ZIP](../dist/browser-extensions/fluentflags-chrome-1.1.0.zip) | [Load unpacked](#chrome) |
| Firefox | [Firefox ZIP](../dist/browser-extensions/fluentflags-firefox-1.1.0.zip) | [Temporary add-on](#firefox) |

[Unpacked folders and fonts](../dist/browser-extensions/) · [Userscript with automatic updates](../userscript/README.md)

### Chrome

1. Extract the Chrome ZIP to a permanent folder.
2. Open `chrome://extensions`, enable **Developer mode**, and choose **Load unpacked**.
3. Select the extracted folder containing `manifest.json`.
4. Refresh already-open pages. Pin the extension to access its switches.

### Firefox

1. Open `about:debugging#/runtime/this-firefox`.
2. Choose **Load Temporary Add-on** and select the Firefox ZIP (or an extracted `manifest.json`).
3. Refresh already-open pages. If Firefox requests site access, grant it for the sites you want to customize.

**Firefox removes temporary add-ons when it restarts.** For persistent use, install the [userscript](../userscript/README.md).
See [Mozilla's temporary installation guide](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/).

## Controls

Open the toolbar popup and enable FluentFlags for the current site.

All settings apply to the current hostname. Version 1.1 starts with every site off,
including on upgrade. Old global preferences are ignored.

- **Enable on this site** is off by default. Until enabled, the script reads the
  site preference without loading a font, scanning page text, or observing changes.
- **Keep site emoji** is on by default. It skips elements marked with `.emoji`,
  `.twemoji`, `[data-emoji]`, or `role="img"`. Turn it off to include these
  sequences and recognized flag images with an exact flag as their alt text.
- **Style text fields** is off by default. When enabled, it handles supported
  regional pairs in text and search inputs and textareas. Password fields and
  rich-text editors are skipped.

Only the top-level page is processed. Plain Unicode flags have no reliable
marker for the site's preferred font. To preserve every flag, leave the site
disabled. If an app manages its own text nodes, disable FluentFlags there and
reload the page.

Changes apply to open tabs on the same host. The extension uses local storage
and content scripts on HTTP and HTTPS pages. It has no background worker.
Restricted browser pages and extension stores may block content scripts.

## Build

From the repository root with Python 3.12+:

```sh
python -m pip install -r requirements.txt -r browser-extension/requirements.txt
python browser-extension/build.py
```

The standalone font is generated from the checked-in SVG artwork using the
existing `build_font.py`. Its build validates all 262 GSUB flag ligatures with
HarfBuzz. `rsvg-convert` is used if installed; otherwise the optional `resvg-py`
renderer handles the monochrome outline pass, including on Windows. The font is
then compressed to WOFF2 and copied into both browser packages with code/artwork
license notices and attribution.

To package an existing standalone build:

```sh
python build_font.py --browser --output dist/FluentFlags.ttf
python browser-extension/build.py --font dist/FluentFlags.ttf
```

## Tests

Use Node 22+ and Playwright, with its Chromium and Firefox runtimes installed:

```sh
npm install --no-save --prefix /tmp/fluentflags-tests playwright
export NODE_PATH=/tmp/fluentflags-tests/node_modules
npx --prefix /tmp/fluentflags-tests playwright install chromium firefox
node browser-extension/test.cjs
```

The test runs the content script in both rendering engines with an extension API
fixture. It checks font loading/rendering, all 262 sequences, ordinary text,
editable values, dynamic updates, image opt-in and reversible switches. It also
loads the real unpacked Chrome extension in a separate test profile. It does not
control or change the user's everyday browser profile.

## Privacy and licenses

No remote requests, analytics, accounts or uploaded browsing data. The extension
reads page text to recognize flags and stores only its switches and disabled
hostnames locally. Font fetches use the packaged extension resource.

[License and artwork credits](../README.md#license)
