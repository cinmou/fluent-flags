# FluentFlags browser extensions

Use the repository's **standalone flag font** on websites. The extension overrides
the font on supported flag sequences instead of relying on the browser's emoji
fallback order. It includes all 262 sequences from `mapping.json`; ordinary text,
icons and other emoji keep their existing fonts.

## Download / 下载

Ready-to-use packages and unpacked directories are in
[`dist/browser-extensions/`](../dist/browser-extensions/):

- **Chrome / Chromium / Edge:** `fluentflags-chrome-1.0.0.zip`
- **Firefox:** `fluentflags-firefox-1.0.0.zip`
- **Standalone fonts:** `FluentFlags.ttf` and `FluentFlags.woff2`

These are local development packages, **not store submissions**. The Windows
Segoe UI Emoji font is **not** included or needed.

### Chrome

1. Extract the Chrome ZIP to a permanent folder.
2. Open `chrome://extensions`, enable **Developer mode**, and choose **Load unpacked**.
3. Select the extracted folder containing `manifest.json`.
4. Refresh already-open pages. Pin the extension to access its switches.

Chrome：解压 Chrome 包，在 `chrome://extensions` 打开「开发者模式」，点击
「加载已解压的扩展程序」，选择包含 `manifest.json` 的文件夹。安装后刷新网页。
保持此文件夹在原位置，扩展即可在浏览器重启后继续加载。

### Firefox

1. Open `about:debugging#/runtime/this-firefox`.
2. Choose **Load Temporary Add-on** and select the Firefox ZIP (or an extracted `manifest.json`).
3. Refresh already-open pages. If Firefox requests site access, grant it for the sites you want to customize.

Firefox：打开 `about:debugging#/runtime/this-firefox`，点击「临时载入附加组件」，
选择 Firefox ZIP 或解压后的 `manifest.json`，然后刷新网页。

**Firefox removes temporary add-ons when it restarts.** Standard Firefox requires
Mozilla signing for permanent installation, including private/self-distributed
extensions. These packages are deliberately unsigned because they have not been
submitted anywhere. This project does not change Firefox's signature settings.
See [Mozilla's temporary installation guide](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/).

Firefox 临时扩展重启后会移除；正式版永久安装需要 Mozilla 签名，即使不上架也是如此。
本仓库提供可测试的成品与完整源码，不上传、不签名，也不修改浏览器的签名校验设置。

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

Code: MIT. Adapted flag artwork/font: CC BY 4.0, with Twitter/Twemoji contributors
credited in every package. See `ATTRIBUTION.txt` and the packaged license files.
