# Validation for 1.1.0

Tests ran on Windows in isolated Chromium and Firefox profiles.

- HarfBuzz shaped all 262 sequences as single glyphs.
- Both engines loaded the WOFF2 font, rendered color pixels and matched the 262 flags.
- With old global preferences present, pages started with no registered font or replacements.
- The tests cover marked emoji, unsupported pairs, dynamic text, input values, password fields, image restoration and disabling during font loading.
- An unpacked Chrome extension test used the packaged popup and real extension storage. Enabling 127.0.0.1 left localhost unchanged.
- Firefox extension APIs and Tampermonkey menu and storage APIs were simulated. Firefox installation and the Tampermonkey update flow were not tested live.

## Alignment

The reference was the Windows Segoe UI Emoji 1.70 build with FluentFlags.
All 262 advances and vertical outline bounds matched. Nepal's monochrome
outline was 36 units narrower on each side at 2048 units per em, with the
same center. The standalone browser font contains only the project artwork.

At 16, 24, 32 and 64 CSS pixels, the CN flag had the same advance as the reference
in both engines. At 64 pixels a horizontal edge differed by one pixel.
Other system fonts and website styles can produce different results.

## Reproduce the browser tests

Follow the [test setup](README.md#tests), then run both suites from the repository root.

```sh
node browser-extension/test.cjs
node userscript/test.cjs
```

[Package checksums](../dist/browser-extensions/SHA256SUMS.txt)
