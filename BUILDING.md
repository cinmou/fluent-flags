# Building FluentFlags

[Project home](README.md) · [Windows font guide](WINDOWS.md)

## Artwork

The rendered assets are ready to use. To rebuild, install Python 3.12 and `rsvg-convert` from librsvg. On macOS, run these commands from the project root.

```sh
brew install python@3.12 librsvg
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_flags.py --mode all
open dist/preview.html
```

The first build downloads the 262 source SVGs from a pinned Twemoji revision into the ignored `vendor/twemoji/assets/svg/` cache. Subsequent builds reuse these files. Use `--mode color` or `--mode 3d` to rebuild one style and preview it. Run `--mode all` to restore the two-column preview.

## Standalone font

Build the standalone font on a machine with Python and librsvg.

```sh
.venv/bin/python build_font.py --output dist/FluentFlags.ttf
```

The font shapes the 262 Unicode flag sequences with GSUB `ccmp`. COLR v1 renders crisp vector flag contours with analytical 3D clay lighting gradients and exact lossless CPAL colors, while COLR v0 (in Segoe builds) and TrueType `glyf` contours provide flat-color and monochrome outline fallbacks.

To build the dual-style (3D + flat `ss01`) TTF and WOFF2 fonts used by the userscript (requires `brotli`):

```sh
.venv/bin/python build_font.py --browser --output dist/fonts/FluentFlags.ttf --woff2 dist/fonts/FluentFlags.woff2
```
