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
4. Open the Tampermonkey menu and choose **FluentFlags on this site**.

## Controls

All settings apply to the current hostname. Version 1.1 starts with every site off,
including on upgrade. Old global preferences are ignored.

- **FluentFlags on this site** is off by default. Until enabled, the script reads the
  site preference without loading a font, scanning page text, or observing changes.
- **Keep site emoji** is on by default. It skips elements marked with `.emoji`,
  `.twemoji`, `[data-emoji]`, or `role="img"`. Turn it off to include these
  sequences and recognized flag images with an exact flag as their alt text.
- **Flags in text fields** is off by default. When enabled, it handles supported
  regional pairs in text and search inputs and textareas. Password fields and
  rich-text editors are skipped.

Only the top-level page is processed. Plain Unicode flags have no reliable
marker for the site's preferred font. To preserve every flag, leave the site
disabled. If an app manages its own text nodes, disable FluentFlags there and
reload the page.

Changes apply immediately to this tab. Reload other tabs to pick them up.

## How it works

The bundled WOFF2 font needs no separate network request. On enabled sites,
the script wraps complete flag sequences in a single text node and scans
new content. It skips code blocks, SVG, canvas, and shadow DOM.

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

The build combines the [renderer](../browser-extension/src/renderer.js),
[menu](menu.js), [flag mapping](../mapping.json), and [font](../dist/browser-extensions/FluentFlags.woff2).
Tests simulate the Tampermonkey APIs in both engines.

For a release, increment `@version` in [header.txt](header.txt) before building.
Commit both generated files together and keep the update and download URLs stable.

[License and artwork credits](../README.md#license)
