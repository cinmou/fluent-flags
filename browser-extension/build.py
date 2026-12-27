"""Build standalone flag font and unpacked/ZIP Chrome + Firefox extensions."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from xml.etree import ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "browser-extension" / "src"
DIST = ROOT / "dist" / "browser-extensions"
VERSION = "1.3.0"


def build_icons():
    sys.path.insert(0, str(ROOT))
    from build_flags import lighting_overlay, render_3d, rounded_mask
    from PIL import Image

    svg = (SOURCE.parent / "icon.svg").read_text(encoding="utf-8")
    artwork = "".join(ET.tostring(node, encoding="unicode") for node in ET.fromstring(svg))
    mask = rounded_mask()
    icon = render_3d(artwork, lighting_overlay(mask), mask)
    return {size: icon.resize((size, size), Image.Resampling.LANCZOS)
            for size in (16, 20, 24, 32, 48, 64, 96, 128, 256)}


def build(font_path=None):
    DIST.mkdir(parents=True, exist_ok=True)
    build_font = font_path is None
    font_path = Path(font_path) if font_path is not None else DIST / "FluentFlags.ttf"
    if build_font:
        subprocess.run([sys.executable, str(ROOT / "build_font.py"), "--browser", "--output", str(font_path)], check=True, cwd=ROOT)
    elif not font_path.is_file():
        raise FileNotFoundError(font_path)
    from fontTools.ttLib import TTFont
    font = TTFont(font_path)
    if font["name"].getDebugName(1) == "Segoe UI Emoji":
        raise ValueError("Use the standalone FluentFlags font, not a merged Windows font")
    if "GSUB" not in font or not any(
        record.FeatureTag == "ss01" for record in font["GSUB"].table.FeatureList.FeatureRecord
    ):
        raise ValueError("Build the dual-style font with build_font.py --browser")
    font.recalcTimestamp = False
    font.flavor = "woff2"
    woff = DIST / "FluentFlags.woff2"
    font.save(woff)
    mapping = json.loads((ROOT / "mapping.json").read_text(encoding="utf-8"))
    flag_data = [entry["sequence"] for entry in mapping.values()]
    icons = build_icons()
    paths = {str(size): f"icons/{size}.png" for size in icons}
    common = {
        "manifest_version": 3, "name": "FluentFlags", "version": VERSION,
        "description": "Use Fluent-style artwork for 262 flag emoji without replacing ordinary text or other emoji.",
        "permissions": ["storage"],
        "icons": paths,
        "action": {"default_icon": paths, "default_title": "FluentFlags", "default_popup": "popup.html"},
        "content_scripts": [{"matches": ["http://*/*", "https://*/*"], "js": ["flag-data.js", "renderer.js", "content.js"], "all_frames": False, "run_at": "document_idle"}],
        "web_accessible_resources": [{"resources": ["fonts/FluentFlags.woff2"], "matches": ["http://*/*", "https://*/*"]}],
    }
    checksums = {}
    for browser in ("chrome", "firefox"):
        target = DIST / f"fluentflags-{browser}"
        target.mkdir(exist_ok=True)
        (target / "icons").mkdir(exist_ok=True)
        for size, image in icons.items():
            image.save(target / paths[str(size)])
        for source in SOURCE.iterdir():
            if source.is_file(): shutil.copy2(source, target / source.name)
        (target / "fonts").mkdir(exist_ok=True)
        shutil.copy2(woff, target / "fonts" / woff.name)
        (target / "flag-data.js").write_text("globalThis.FLUENT_FLAGS = " + json.dumps(flag_data, ensure_ascii=False) + ";\n", encoding="utf-8")
        manifest = dict(common)
        if browser == "firefox":
            manifest["browser_specific_settings"] = {"gecko": {"id": "fluentflags@cinmou.github.io", "strict_min_version": "140.0", "data_collection_permissions": {"required": ["none"]}}}
        (target / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        shutil.copy2(ROOT / "LICENSE", target / "LICENSE-CODE.txt")
        artwork_license = (ROOT / "vendor" / "twemoji" / "LICENSE-GRAPHICS").read_text(encoding="utf-8")
        (target / "LICENSE-ARTWORK.txt").write_text("\n".join(line.rstrip() for line in artwork_license.splitlines()) + "\n", encoding="utf-8")
        (target / "ATTRIBUTION.txt").write_text("FluentFlags artwork adapts Twitter/Twemoji contributors' flag artwork.\nSource: https://github.com/jdecked/twemoji/tree/b6b55fef1e8636b540a6d016a4729ca8cdf2e60b/assets/svg\nAdaptations: https://github.com/cinmou/fluent-flags\nArtwork: CC BY 4.0 https://creativecommons.org/licenses/by/4.0/\nCode: MIT. The standalone font contains only FluentFlags artwork, not Segoe UI Emoji.\n", encoding="utf-8")
        package = DIST / f"fluentflags-{browser}-{VERSION}.zip"
        with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(target.rglob("*")):
                if path.is_file(): archive.write(path, path.relative_to(target).as_posix())
        checksums[package.name] = hashlib.sha256(package.read_bytes()).hexdigest()
        print(f"Built {package} ({package.stat().st_size:,} bytes)")
    (DIST / "SHA256SUMS.txt").write_text("".join(f"{digest}  {name}\n" for name, digest in checksums.items()), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, help="Existing standalone font; omit to build from SVG artwork")
    build(parser.parse_args().font)
