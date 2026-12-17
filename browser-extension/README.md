# FluentFlags browser extensions

Load FluentFlags locally in Chrome, Edge, or Firefox. The bundled font covers all 262 flags and leaves ordinary text and other emoji alone.

## Download

| Browser | Package | Installation |
| --- | --- | --- |
| Chrome, Chromium, Edge | [Chrome ZIP](../dist/browser-extensions/fluentflags-chrome-1.0.0.zip) | [Load unpacked](#chrome) |
| Firefox | [Firefox ZIP](../dist/browser-extensions/fluentflags-firefox-1.0.0.zip) | [Temporary add-on](#firefox) |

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

- Enable/disable globally or for the current hostname; changes apply to open pages.
- Country flags in plain text/search inputs: use a regional-indicator-only font
  face without changing values, selections, ordinary text or password fields.
- Optional image replacement recognizes only `img.emoji`, `img.twemoji` or
  `img[data-emoji]` whose entire `alt` is one supported Unicode flag sequence.
  It does not guess from filenames, country names or arbitrary search images.
- Disabling the extension's switch restores wrapped text, replaced image nodes
  and the previous inline font family of input fields.

## Scope and limitations

- Works on ordinary HTTP/HTTPS pages, including accessible iframes and text
  added dynamically. Browser-internal pages and protected extension-store pages
  cannot be modified by an extension.
- Does not modify browser chrome (tabs/address bar), canvas text, CSS-generated
  content, closed/open shadow DOM, arbitrary images, or code/preformatted blocks.
- Country flag pairs are supported inside text inputs. Subdivision tag flags
  (England, Scotland, Wales) are supported in page text, but input fields keep
  using the page's original font for these sequences to avoid breaking black-flag
  and pirate-flag emoji. Rich-text editors may have their own per-run fonts.
- Only complete supported sequences inside a single DOM text node are wrapped.
- If another add-on also rewrites emoji, disable one of them on that site.
- Does not require the earlier `about:config` changes. Loading its own font under
  a unique family name works independently of system emoji font installation.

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
