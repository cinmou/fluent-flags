<div align="center">

<img src="dist/png_3d/un.png" width="88" alt="United Nations flag">

# FluentFlags

**262 Unicode flag emoji in the style of Fluent Emoji.**

[![Flags](https://img.shields.io/badge/flags-262-0078D4)](dist/PREVIEW.md)
[![Code](https://img.shields.io/badge/code-MIT-238636)](LICENSE)
[![Artwork](https://img.shields.io/badge/artwork-CC_BY_4.0-7957D5)](vendor/twemoji/LICENSE-GRAPHICS)

[**Install the userscript**](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) · [Browse all flags](dist/PREVIEW.md) · [Build from source](BUILDING.md)

</div>

## Why FluentFlags

The same flag can appear as two letters on Windows, a flat emoji in a browser,
or a custom image on a website. FluentFlags gives you a consistent set of flags
for web pages, apps, and design work.

<div align="center">

<img src="dist/svg_color/gb.svg" width="48" alt="United Kingdom">
<img src="dist/svg_color/jp.svg" width="48" alt="Japan">
<img src="dist/svg_color/br.svg" width="48" alt="Brazil">
<img src="dist/svg_color/ch.svg" width="48" alt="Switzerland">
<img src="dist/svg_color/np.svg" width="48" alt="Nepal">
<img src="dist/svg_color/gb-wls.svg" width="48" alt="Wales">
<img src="dist/svg_color/eu.svg" width="48" alt="European Union">
<br>
<img src="dist/png_3d/gb.png" width="48" alt="United Kingdom">
<img src="dist/png_3d/jp.png" width="48" alt="Japan">
<img src="dist/png_3d/br.png" width="48" alt="Brazil">
<img src="dist/png_3d/ch.png" width="48" alt="Switzerland">
<img src="dist/png_3d/np.png" width="48" alt="Nepal">
<img src="dist/png_3d/gb-wls.png" width="48" alt="Wales">
<img src="dist/png_3d/eu.png" width="48" alt="European Union">

</div>

| Use case | Format | Get started |
| --- | --- | --- |
| Display flags in Chrome or Firefox | Tampermonkey userscript | [Install and configure](userscript/README.md) |
| Load a browser extension locally | Chrome or Firefox ZIP | [Extension guide](browser-extension/README.md) |
| Add flags to a site or design | 32 × 32 SVG or 256 × 256 transparent PNG | [Color SVGs](dist/svg_color/) · [3D PNGs](dist/png_3d/) |
| Render Unicode flags in an app | Standalone color font | [TTF](dist/browser-extensions/FluentFlags.ttf) · [WOFF2](dist/browser-extensions/FluentFlags.woff2) |
| Add flags to Segoe UI Emoji on Windows | Custom font build | [Windows guide](WINDOWS.md) |

## Quick start

1. Install [Tampermonkey](https://www.tampermonkey.net/) in Chrome or Firefox.
   In Chrome, [allow user scripts](https://www.tampermonkey.net/faq.php?q=Q209).
2. [Install FluentFlags](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) and confirm in Tampermonkey.
3. Reload this page and check the flags below. Try copying one into a text editor.

🇺🇳 🇯🇵 🇧🇷 🇨🇭 🇳🇵 🇪🇺

The script embeds the font and keeps the original Unicode text available for
copying. It also handles text added after the page loads. See the
[userscript guide](userscript/README.md) for site controls and automatic updates.

## Flag assets

Use lowercase region codes for filenames. For example, the Welsh flag is
[`gb-wls.svg`](dist/svg_color/gb-wls.svg) or [`gb-wls.png`](dist/png_3d/gb-wls.png).
Each SVG also has a Unicode filename such as
[`emoji_u1f1e8_1f1f3.svg`](dist/svg_color/emoji_u1f1e8_1f1f3.svg).

The [mapping](mapping.json) lists all 259 regional indicator pairs and the three
tag sequences for England, Scotland, and Wales. [Compare both styles](dist/PREVIEW.md)
at 24, 32, and 128 px, or open [the HTML preview](dist/preview.html) locally.

## Development

[Build the artwork and fonts](BUILDING.md) · [Package the extensions](browser-extension/README.md#build) · [Build the userscript](userscript/README.md#development)

## License

Code is licensed under [MIT](LICENSE).

Flag artwork is adapted from [Twemoji](https://github.com/jdecked/twemoji/tree/b6b55fef1e8636b540a6d016a4729ca8cdf2e60b/assets/svg)
by Twitter, Inc. and other contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
FluentFlags changes the palette, corners, proportions, stripes, and emblem placement
and adds highlights and edge shading. [Microsoft Fluent Emoji](https://github.com/microsoft/fluentui-emoji)
inspired the visual style.

When redistributing the artwork, credit the original artists, link to the source
and [license](vendor/twemoji/LICENSE-GRAPHICS), and describe any further changes.
