# Validation for 1.0.0

Validated on Windows using isolated Playwright browser profiles:

- Chromium 151.0.7922.34
- Firefox 153.0 (Gecko engine test with an extension API fixture)
- Real unpacked Chrome MV3 extension, including its packaged font, storage and popup

Passing checks:

- Standalone font builds from repository SVG artwork; HarfBuzz validates all 262 flag ligatures.
- All 262 country/subdivision sequences receive the extension font in both engines.
- COLR color glyphs paint real colored canvas pixels in both engines.
- Ordinary text, numbers, non-flag emoji and the surrounding paragraph font remain unchanged.
- Search/textarea values remain unchanged; regional-indicator font is applied to the input, not to password fields.
- Dynamic text insertion is processed, and frameworks reusing a wrapper for ordinary text are handled.
- Image replacement is opt-in and limited to explicitly marked emoji images with a supported flag as their full alt text.
- Global disable restores text, original image nodes and input font declarations.
- Hostname exclusions and the input-field switch apply correctly.
- A separately loaded real Chrome extension responds to popup changes through extension storage.
- Package SHA-256 values are recorded in `dist/browser-extensions/SHA256SUMS.txt`.

The Firefox package has not been Mozilla-signed or installed into an everyday user
profile. Its content code and color-font rendering are engine-tested; Firefox's
temporary installation flow is documented separately. Neither package is uploaded
to an extension store.
