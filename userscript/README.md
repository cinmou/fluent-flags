<div align="center">

<img src="../dist/png_3d/un.png" width="72" alt="United Nations flag">

# FluentFlags for Tampermonkey

**All 262 flags in one script for Chrome and Firefox.**

[**Install FluentFlags**](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) · [Preview flags](../dist/PREVIEW.md) · [Project home](../README.md)

</div>

## Quick start

1. Install [Tampermonkey](https://www.tampermonkey.net/). Chrome users should
   [allow user scripts](https://www.tampermonkey.net/faq.php?q=Q209).
2. If you already use the FluentFlags browser extension, disable it to avoid
   processing flags twice.
3. [Open the script](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js), choose **Install**, and reload your tabs.

The WOFF2 font is bundled with the script. Pages use it locally, so there is
no system font to install or separate font request on each visit.

## Controls

Open the Tampermonkey menu on a page to change these settings.

| Menu command | Default | Scope |
| --- | --- | --- |
| Toggle flags on this host | On | Current hostname |
| Toggle input flags | On | All sites |
| Toggle emoji images | Off | All sites |

Changes apply immediately to the current page. Reload other tabs to pick them up.

## How it works

FluentFlags applies the font to supported Unicode sequences on HTTP and HTTPS
pages, including text added dynamically. The original characters stay selectable
and copyable. The script stores your preferences in Tampermonkey.

- **Text fields** use the font for regional indicator pairs. England, Scotland,
  and Wales keep the original input font. Password fields are skipped.
- **Image replacement** recognizes `img.emoji`, `img.twemoji`, and `img[data-emoji]`
  only when the entire trimmed `alt` value is a supported flag.
- **Limitations** include code blocks, SVG, canvas, shadow DOM, browser pages,
  and sequences split across multiple text nodes.

## Updates

With automatic updates enabled, Tampermonkey checks the [version metadata](FluentFlags.meta.js)
on GitHub at its configured interval. A newer version downloads the script and
font together. You can also check for updates in the Tampermonkey dashboard.

## Development

Run these commands from the repository root with Node.js 18 or later.
The tests require [Playwright and its Chromium and Firefox runtimes](../browser-extension/README.md#tests).

```sh
node userscript/build.cjs
node userscript/test.cjs
```

The build combines the [renderer](../browser-extension/src/content.js),
[menu](menu.js), [flag mapping](../mapping.json), and [font](../dist/browser-extensions/FluentFlags.woff2).
Tests simulate the Tampermonkey APIs in both engines.

For a release, increment `@version` in [header.txt](header.txt) before building.
Commit both generated files together and keep the update and download URLs stable.

[License and artwork credits](../README.md#license)
