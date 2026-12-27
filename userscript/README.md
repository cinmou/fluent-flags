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
4. Open the Tampermonkey menu and choose **[Site · OFF] Flags**.

## Controls

**Global** sets the defaults for all sites. **Site** overrides them for the
current hostname. Site preferences from 1.1 take priority.

Each menu item shows its scope and current value. **Reset site to global**
clears all three overrides for the current hostname.

- **Flags** starts off. Disabled pages load no font and have no DOM observer.
- **Keep site emoji** starts on. Turning it off also handles marked emoji and
  images whose alt text is a supported flag.
- **Text fields** starts off. It applies to supported regional pairs in text
  and search inputs and textareas. Passwords and rich-text editors are skipped.

Only the top-level page is processed. Plain Unicode flags have no reliable
marker for the site's preferred font. To preserve every flag, leave the site
disabled. If an app manages its own text nodes, disable FluentFlags there and
reload the page.

Tampermonkey synchronizes changes across open tabs.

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
