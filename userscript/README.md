<div align="center">

<img src="../dist/browser-extensions/fluentflags-chrome/icons/256.png" width="72" alt="FluentFlags">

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

## Controls

- **✅ Enable globally** displays plain-text flags by default.
- **🎨 Flag style** switches between 3D (default) and Flat.
- **✅ Keep site emoji** preserves marked emoji and flag images.
- **❌ Flags in text fields** leaves inputs and textareas alone by default.
- **🌐 Site: follow global** cycles through **follow global → always on → always off → follow global** for the current hostname.

The site override controls flag replacement only. It takes priority over the
global switch. The other two settings apply to every enabled site. Changes
sync across open tabs. Disabled sites load no font and start no DOM observer.

Version 1.3 honors saved global switches and explicit site on/off choices.
If you never set the global switch, it now defaults to on. Older per-site
image and input preferences no longer apply.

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
