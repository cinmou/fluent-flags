<p align="center">
  <img src="userscript/icons/256.png" width="120" alt="">
</p>

<div align="center">

# Fluent Flags

**English** · [简体中文](README.zh-Hans.md)

*A Microsoft Fluent style flag emoji set.*

<img src="dist/png_3d/cn.png" width="52" alt="China"><img src="dist/png_3d/gb.png" width="52" alt="United Kingdom"><img src="dist/png_3d/de.png" width="52" alt="Germany"><img src="dist/png_3d/br.png" width="52" alt="Brazil"><img src="dist/png_3d/us.png" width="52" alt="United States"><img src="dist/png_3d/fr.png" width="52" alt="France"><img src="dist/png_3d/in.png" width="52" alt="India"><img src="dist/png_3d/kr.png" width="52" alt="South Korea"><img src="dist/png_3d/ca.png" width="52" alt="Canada"><img src="dist/png_3d/se.png" width="52" alt="Sweden"><img src="dist/png_3d/jp.png" width="52" alt="Japan"><img src="dist/png_3d/za.png" width="52" alt="South Africa"><img src="dist/png_3d/es.png" width="52" alt="Spain"><img src="dist/png_3d/au.png" width="52" alt="Australia">

</div>

---

## Overview

Fluent Flags is a set of 262 Unicode flag emoji drawn in the style of Microsoft Fluent Emoji. Each flag is available as a colour SVG, a transparent 3D PNG and a glyph in a standalone colour font.

The [userscript](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) uses the font to display flags in Chrome and Firefox.

## Supported Flags

The [flag mapping](mapping.json) covers 259 regional indicator pairs and three subdivision tag sequences for England, Scotland and Wales. You can [preview all 262 flags](dist/PREVIEW.md) in both styles.

On web pages, the renderer matches complete sequences in a single text node, including text added after the page loads. It skips code blocks, SVG, canvas and shadow DOM. In text fields, only regional indicator pairs use the flag font.

## Quick Start

1. Install [Tampermonkey](https://www.tampermonkey.net/) in Chrome or Firefox. In Chrome, [allow user scripts](https://www.tampermonkey.net/faq.php?q=Q209).
2. Open [FluentFlags.user.js](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) and select **Install**.
3. Reload the page. The userscript displays plain-text flags by default.

The [userscript menu](userscript/README.md#controls) lets you switch between 3D and flat flags, or turn flags on or off globally or for one hostname. Marked site emoji and input fields keep their original appearance by default.

## Using the Assets

Filenames use lowercase region codes. For example, the flag of China is available as [`cn.svg`](dist/svg_color/cn.svg) and [`cn.png`](dist/png_3d/cn.png).

- [`dist/svg_color/`](dist/svg_color/) contains SVGs with a 32 × 32 viewBox.
- [`dist/png_3d/`](dist/png_3d/) contains 256 × 256 PNGs with transparent backgrounds.
- [`dist/fonts/`](dist/fonts/) contains the standalone [TTF](dist/fonts/FluentFlags.ttf) and [WOFF2](dist/fonts/FluentFlags.woff2) fonts.

To display a flag as text on your own site, copy `FluentFlags.woff2` into the same directory as your HTML file and apply the font to the flag sequence.

```html
<style>
  @font-face {
    font-family: FluentFlags;
    src: url("./FluentFlags.woff2") format("woff2");
  }
  .flag { font-family: FluentFlags; }
</style>

<span class="flag" role="img" aria-label="China">🇨🇳</span>
<span class="flag" role="img" aria-label="France">🇫🇷</span>
<span class="flag" role="img" aria-label="Russia">🇷🇺</span>
<span class="flag" role="img" aria-label="United Kingdom">🇬🇧</span>
<span class="flag" role="img" aria-label="United States">🇺🇸</span>
```

## Building and Testing

The [build guide](BUILDING.md) covers the artwork and standalone font. To rebuild the userscript from the checked-in WOFF2 file, run the following commands from the repository root with Node.js 18 or later.

```sh
node userscript/build.cjs
node userscript/test.cjs
```

The tests require [Playwright with Chromium and Firefox](userscript/README.md#development). They simulate the Tampermonkey APIs and check all 262 sequences, dynamic text and menu controls.

## Licence

Code is licensed under [MIT](LICENSE).

The artwork is adapted from [Twemoji](https://github.com/jdecked/twemoji/tree/b6b55fef1e8636b540a6d016a4729ca8cdf2e60b/assets/svg) by Twitter, Inc. and other contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include the palette, corners, proportions, stripes, emblem placement, highlights and shading.

When redistributing the artwork, credit the original artists, link to the source and [licence](vendor/twemoji/LICENSE-GRAPHICS), and describe any further changes.
