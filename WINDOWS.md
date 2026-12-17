# FluentFlags for Windows

Use this guide to build a custom copy of Segoe UI Emoji. For browser use alone, try the [userscript](userscript/README.md).

## Build the font

Follow the [build setup](BUILDING.md#artwork) to install the dependencies. Run commands from the repository root.

On macOS or Linux, build from the prebuilt release by [Chasmical/flag-emojis-for-windows](https://github.com/Chasmical/flag-emojis-for-windows) (cached in the ignored `vendor/` directory and verified by SHA-256).

```sh
.venv/bin/python build_font.py --chasmical --output dist/Segoe.UI.Emoji.with.FluentFlags.ttf
```

You can also supply a local Windows 11 `seguiemj.ttf` (either an untouched original or a Chasmical-patched copy) with `--segoe`. Run the following in PowerShell with the Python dependencies installed.

```powershell
Copy-Item C:\Windows\Fonts\seguiemj.ttf .\seguiemj.ttf
python build_font.py --segoe seguiemj.ttf --output SegoeUIEmoji-FluentFlags.ttf
```

The build keeps the source file intact and verifies all 262 flag ligatures before saving the output. Rendering in Excel also depends on whether the installed Office version shapes the sequence with the selected font. Microsoft documents the [terms for modifying and redistributing Windows fonts](https://learn.microsoft.com/en-us/typography/fonts/font-faq#redistribution-and-extended-rights).

## Install

1. Copy `Segoe.UI.Emoji.with.FluentFlags.ttf` (or `SegoeUIEmoji-FluentFlags.ttf`) to your Windows 10/11 PC.
2. Right-click the `.ttf` file and select **Install for all users** *(important: regular **Install** only applies to the current user and may only take effect in Chromium browsers/Electron apps rather than system-wide UI)*. Confirm replacement if prompted.
3. **Restart Windows** so DirectWrite and system apps reload the font cache.

## Manual installation

Alternatively, install and map `Segoe UI Emoji` non-destructively from an **Administrator PowerShell** prompt (keeping the original `C:\Windows\Fonts\seguiemj.ttf` untouched on disk):

```powershell
Copy-Item .\Segoe.UI.Emoji.with.FluentFlags.ttf "$env:WINDIR\Fonts\Segoe.UI.Emoji.with.FluentFlags.ttf" -Force
Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" -Name "Segoe UI Emoji (TrueType)" -Value "Segoe.UI.Emoji.with.FluentFlags.ttf"
```

## Restore the original font

To revert to the built-in Windows font at any time, point the registry entry back to `seguiemj.ttf` in Administrator PowerShell and restart:

```powershell
Set-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" -Name "Segoe UI Emoji (TrueType)" -Value "seguiemj.ttf"
```

## Credits

[Chasmical's flag-emojis-for-windows](https://github.com/Chasmical/flag-emojis-for-windows) informed the approach of placing color paints and monochrome outlines on the same ligature glyph.
