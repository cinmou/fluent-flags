# FluentFlags

262 flag emoji in a Fluent-inspired style, available as Color SVGs and transparent 3D PNGs.

![United Kingdom](dist/png_3d/gb.png) ![European Union](dist/png_3d/eu.png)

**[Preview All 262 Flags →](dist/PREVIEW.md)**

## Assets

[Color SVG](dist/svg_color/) uses a 32 × 32 viewBox. [3D PNG](dist/png_3d/) uses a 256 × 256 transparent canvas. Both styles share the same artwork and proportions. Switzerland and Vatican City keep their square flags, and Nepal keeps its double-pennant outline.

The collection covers 259 regional indicator pairs and the three subdivision tag sequences for England, Scotland and Wales. [mapping.json](mapping.json) lists the emoji, code points and Unicode filename stem for each flag. The sequences match the flag and tag entries in [Unicode Emoji 18.0](https://www.unicode.org/Public/emoji/latest/emoji-sequences.txt).

Use lowercase codes such as `cn.svg`, `cn.png` or `gb-wls.svg`. Each SVG also has a Unicode filename alias, such as `emoji_u1f1e8_1f1f3.svg`. Browse the [full Markdown preview](dist/PREVIEW.md) directly on GitHub (or open [dist/preview.html](dist/preview.html) locally) to compare both styles at 24, 32 and 128 px.

## Build

The rendered assets are ready to use. To rebuild, install Python 3.12 and `rsvg-convert` from librsvg. On macOS, run these commands from the project root.

```sh
brew install python@3.12 librsvg
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_flags.py --mode all
open dist/preview.html
```

The first build downloads the 262 source SVGs from a pinned Twemoji revision into the ignored `vendor/twemoji/assets/svg/` cache. Subsequent builds reuse these files. Use `--mode color` or `--mode 3d` to rebuild one style and preview it. Run `--mode all` to restore the two-column preview.

## Artwork and attribution

Flag artwork by **Twitter, Inc. and other Twemoji contributors**, maintained by [jdecked/twemoji](https://github.com/jdecked/twemoji). The [source graphics](https://github.com/jdecked/twemoji/tree/b6b55fef1e8636b540a6d016a4729ca8cdf2e60b/assets/svg) and the adapted flag artwork in this repository are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). A [copy of the graphics license](vendor/twemoji/LICENSE-GRAPHICS) is included.

FluentFlags adapts the palette, corners, proportions, stripes and emblem placement, and adds vector highlights and 3D edge shading. The designs follow the pinned source artwork, including simplified details such as the 18 decorative stars on the US flag. [Microsoft Fluent Emoji](https://github.com/microsoft/fluentui-emoji) provided the visual reference.

When sharing the artwork, retain the credit, source and license links, and indicate any further changes. Build scripts and code in this repository are licensed under the [MIT License](LICENSE).

## Fonts

### Userscript · 油猴脚本

**[Install FluentFlags / 点击安装](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js)** · [Setup and updates / 使用说明](userscript/README.md)

Use one [Tampermonkey](https://www.tampermonkey.net/) script for Chrome and Firefox.
All 262 flags are embedded in the script. GitHub updates include the font.

### Browser extensions

Use the standalone flag font directly in **Chrome or Firefox**, without replacing
your system font. Download the ready-to-use ZIP packages from
[`dist/browser-extensions/`](dist/browser-extensions/) and follow the
[installation and build guide](browser-extension/README.md). The extensions
replace all 262 supported flag sequences, preserve ordinary text and other emoji,
and include global/per-site switches. No store submission is required for local
testing; unsigned Firefox packages use temporary installation and are removed
when Firefox restarts.

Build the standalone font on a machine with Python and librsvg.

```sh
.venv/bin/python build_font.py --output dist/FluentFlags.ttf
```

The font shapes the 262 Unicode flag sequences with GSUB `ccmp`. COLR v1 renders crisp vector flag contours with analytical 3D clay lighting gradients and exact lossless CPAL colors, while COLR v0 (in Segoe builds) and TrueType `glyf` contours provide flat-color and monochrome outline fallbacks.

To build a ready-to-install Windows `Segoe UI Emoji` font directly on macOS, Linux, or Windows using the pre-built release from [Chasmical/flag-emojis-for-windows](https://github.com/Chasmical/flag-emojis-for-windows) (cached in the ignored `vendor/` directory and verified by SHA-256), run:

```sh
.venv/bin/python build_font.py --chasmical --output dist/Segoe.UI.Emoji.with.FluentFlags.ttf
```

You can also supply a local Windows 11 `seguiemj.ttf` (either an untouched original or a Chasmical-patched copy) with `--segoe`:

```powershell
Copy-Item C:\Windows\Fonts\seguiemj.ttf .\seguiemj.ttf
python build_font.py --segoe seguiemj.ttf --output SegoeUIEmoji-FluentFlags.ttf
```

The build keeps the source file intact and verifies all 262 flag ligatures before saving the output. Rendering in Excel also depends on whether the installed Office version shapes the sequence with the selected font. Microsoft documents the [terms for modifying and redistributing Windows fonts](https://learn.microsoft.com/en-us/typography/fonts/font-faq#redistribution-and-extended-rights).

### Windows Installation

1. Copy `Segoe.UI.Emoji.with.FluentFlags.ttf` (or `SegoeUIEmoji-FluentFlags.ttf`) to your Windows 10/11 PC.
2. Right-click the `.ttf` file and select **Install for all users** *(important: regular **Install** only applies to the current user and may only take effect in Chromium browsers/Electron apps rather than system-wide UI)*. Confirm replacement if prompted.
3. **Restart Windows** so DirectWrite and system apps reload the font cache.

Alternatively, install and map `Segoe UI Emoji` non-destructively from an **Administrator PowerShell** prompt (keeping the original `C:\Windows\Fonts\seguiemj.ttf` untouched on disk):

```powershell
Copy-Item .\Segoe.UI.Emoji.with.FluentFlags.ttf "$env:WINDIR\Fonts\Segoe.UI.Emoji.with.FluentFlags.ttf" -Force
Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" -Name "Segoe UI Emoji (TrueType)" -Value "Segoe.UI.Emoji.with.FluentFlags.ttf"
```

To revert to the built-in Windows font at any time, point the registry entry back to `seguiemj.ttf` in Administrator PowerShell and restart:

```powershell
Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" -Name "Segoe UI Emoji (TrueType)" -Value "seguiemj.ttf"
```

[Chasmical's flag-emojis-for-windows](https://github.com/Chasmical/flag-emojis-for-windows) informed the approach of placing color paints and monochrome outlines on the same ligature glyph.
