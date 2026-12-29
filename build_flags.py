"""Build Fluent-style flags and their offline preview."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import io
import json
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import twemoji_flags
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
TEMPLATES = ROOT / "templates"
FLAGS = twemoji_flags.NAMES | twemoji_flags.SUBDIVISIONS
VERSIONS = {
    "color": ("Color", "Color"),
    "3d": ("3D", "3D"),
}
SIZE = 256
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def flag_codepoints(code):
    code = code.upper()
    if code in twemoji_flags.SUBDIVISIONS:
        tag = code.replace("-", "").lower()
        return [0x1F3F4, *(0xE0000 + ord(letter) for letter in tag), 0xE007F]
    return [ord(letter) - ord("A") + 0x1F1E6 for letter in code]


def flag_mapping():
    result = {}
    for code, (name, _) in FLAGS.items():
        points = flag_codepoints(code)
        result[code] = {
            "name": name,
            "sequence": "".join(map(chr, points)),
            "codepoints": [f"U+{point:X}" for point in points],
            "filename": "emoji_u" + "_".join(f"{point:x}" for point in points),
        }
    return result


TWEMOJI_REVISION = "b6b55fef1e8636b540a6d016a4729ca8cdf2e60b"
SOURCE = ROOT / "vendor/twemoji/assets/svg"


def source_svg(code):
    filename = "-".join(f"{point:x}" for point in flag_codepoints(code)) + ".svg"
    target = SOURCE / filename
    if target.exists():
        return target
    url = f"https://raw.githubusercontent.com/jdecked/twemoji/{TWEMOJI_REVISION}/assets/svg/{filename}"
    with urlopen(url, timeout=30) as response:
        data = response.read()
    if ET.fromstring(data).tag != f"{{{SVG_NS}}}svg":
        raise ValueError(f"Invalid SVG for {code}")
    with NamedTemporaryFile(dir=SOURCE, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    temporary.replace(target)
    return target


def rasterize(svg, width, height):
    command = ["rsvg-convert", "--width", str(width), "--height", str(height)]
    data = svg.read_bytes() if isinstance(svg, Path) else svg.encode()
    if shutil.which("rsvg-convert"):
        result = subprocess.run(command, input=data, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace").strip())
        rendered = result.stdout
    else:
        try:
            from resvg_py import svg_to_bytes
        except ImportError as error:
            raise RuntimeError("Install librsvg (rsvg-convert) or pip install resvg-py") from error
        rendered = svg_to_bytes(svg_string=data.decode("utf-8"), width=width, height=height)
    with Image.open(io.BytesIO(rendered)) as image:
        return image.convert("RGBA")


def square_template(template):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.fromstring(template, parser)
    for rect in root.iter(f"{{{SVG_NS}}}rect"):
        # Move both sides inward equally, including the inset stroke.
        rect.set("x", rect.get("y"))
        rect.set("width", rect.get("height"))
    return ET.tostring(root, encoding="unicode")


def nepal_template(template, flag):
    # Reuse the actual outer contour for the gradient clip and inset outline.
    contour = ET.fromstring(flag)[0].get("d")
    transform = "translate(2 6) scale(.777777778 .769230769) translate(0 -5)"
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.fromstring(template, parser)
    clip = root.find(f".//{{{SVG_NS}}}clipPath")
    clip[0] = ET.Element("path", d=contour, transform=transform)
    outline = root[-1]
    outline.tag = "path"
    outline.attrib = {"d": contour, "transform": transform, "fill": "none",
                      "stroke": "#000", "stroke-width": "1.29", "stroke-opacity": ".12"}
    root.remove(outline)
    root.find(f"{{{SVG_NS}}}g").append(outline)
    return ET.tostring(root, encoding="unicode")


def rounded_mask(width=224):
    supersample = 4
    mask = Image.new("L", (SIZE * supersample,) * 2)
    box = ((SIZE - width) // 2, 48, (SIZE + width) // 2, 208)
    ImageDraw.Draw(mask).rounded_rectangle(
        (box[0] * supersample, box[1] * supersample,
         box[2] * supersample - 1, box[3] * supersample - 1),
        radius=6 * supersample, fill=255,
    )
    return mask.resize((SIZE, SIZE), Image.Resampling.BOX)


def lighting_overlay(mask):
    y, x = np.mgrid[:SIZE, :SIZE] + 0.5
    top, bottom = np.maximum(y - 48, 0), np.maximum(208 - y, 0)
    start, _, end, _ = mask.getbbox()
    width = end - start
    left, right = np.maximum(x - start, 0), np.maximum(end - x, 0)
    # Rounded rim distance, projected separately along the light directions.
    qx = np.abs(x - 128) - (width / 2 - 6)
    qy = np.abs(y - 128) - (80 - 6)
    edge = np.maximum(
        6 - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
        - np.minimum(np.maximum(qx, qy), 0), 0,
    )
    soft_light = .055 * left.clip(0, width) / width
    highlight = (
        .32 * np.exp(-top / 2.4) + .29 * np.exp(-right / 3.4)
        + .065 * np.exp(-edge / 1.4) + soft_light
    )
    shadow = (
        .31 * np.exp(-bottom / 3.4) + .28 * np.exp(-left / 3.7)
        + .05 * right.clip(0, width) / width
    )
    # Diffuse reflection across the face and a soft roll-off at the rim.
    face_x = (x - 128) * (224 / width) + 128
    highlight += .13 * np.exp(-((face_x - 169) / 126)**2 - ((y - 48) / 61)**2)
    highlight += .12 * np.exp(-((top - 4) / 4)**2)
    shadow += .14 * np.exp(-bottom / 11) + .06 * np.exp(-left / 13)
    # Encode the combined black and white passes as a single RGBA overlay.
    alpha = highlight + shadow * (1 - highlight)
    light = np.rint(255 * highlight / alpha).astype(np.uint8)
    opacity = np.rint(255 * alpha).astype(np.uint8)
    opacity[np.asarray(mask) == 0] = 0
    return Image.fromarray(np.stack((light, light, light, opacity), axis=-1))


def render_3d(flag, overlay, mask):
    svg = f'<svg xmlns="{SVG_NS}" width="32" height="32" viewBox="0 0 32 32">{flag}</svg>'
    base = rasterize(svg, SIZE, SIZE)
    if mask is None:
        mask = base.getchannel("A")
        blurred = np.asarray(mask.filter(ImageFilter.GaussianBlur(3)), dtype=float) / 255
        dy, dx = np.gradient(blurred)
        rim = np.clip(2.6 * (dy - dx), -.35, .35)
        reflection = np.where(rim > 0, 255, 0).astype(np.uint8)
        edge = Image.fromarray(np.stack([reflection] * 3 + [(255 * abs(rim)).astype(np.uint8)], axis=-1))
        overlay = Image.alpha_composite(overlay, edge)
    shaded = Image.alpha_composite(base, overlay)
    shaded.putalpha(mask)
    return shaded


def render_preview_html(versions):
    headings = "".join(
        f"<th scope='col'>{VERSIONS[version][0]}</th>" for version in versions
    )
    rows = []
    for index, (code, (name, _)) in enumerate(FLAGS.items()):
        lazy = ' loading="lazy" decoding="async"' if index >= 6 else ' decoding="async"'
        cells = []
        for version, src in versions.items():
            figures = "".join(
                f'<figure><span class="size" style="--size:{size}px"><img src="{src(code.lower())}" '
                f'alt="{name} {VERSIONS[version][0]}" width="{size}" height="{size}"{lazy}></span>'
                f'<figcaption>{size}&nbsp;px</figcaption></figure>'
                for size in (128, 32, 24)
            )
            cells.append(f"<td><div class='samples'>{figures}</div></td>")
        rows.append(f"<tr><th scope='row'>{name}<small>{code}</small></th>{''.join(cells)}</tr>")
    (DIST / "preview.html").write_text(f"""<!doctype html>
<html lang="zh-Hans"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FluentFlags</title>
<style>
  :root {{ color-scheme: light dark; font: 15px/1.4 system-ui, sans-serif; }}
  body {{ margin: 32px auto; padding: 0 20px; max-width: 1030px; }}
  h1 {{ font-size: 24px; }}
  .comparison {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; text-align: left; }}
  td, th {{ border-bottom: 1px solid color-mix(in srgb, currentColor 18%, transparent);
             padding: 8px 16px; white-space: nowrap; }}
  small {{ opacity: .65; display: block; font-weight: normal; }}
  .samples {{ display: flex; gap: 10px; align-items: end; }}
  tbody tr {{ content-visibility: auto; contain-intrinsic-size: auto 165px; }}
  figure {{ margin: 0; text-align: center; }}
  figcaption {{ opacity: .7; font-size: 11px; font-variant-numeric: tabular-nums; }}
  .size {{ display: grid; place-items: center; width: var(--size); height: var(--size); }}
</style>
<h1>FluentFlags</h1>
<div class="comparison"><table>
<thead><tr><th scope="col">旗帜</th>{headings}</tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>旗帜图案改编自 <a href="https://github.com/jdecked/twemoji">Twemoji</a> · Twitter and contributors ·
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · 调整配色、轮廓、比例和光影。AF 沿用原图的黑红绿三色旗。</p>
""", encoding="utf-8")
    render_preview_markdown(versions)


def render_preview_markdown(versions):
    headings = " | ".join(f"{VERSIONS[version][0]} (128 / 32 / 24 px)" for version in versions)
    align = " | ".join(":---" for _ in range(len(versions) + 1))
    rows = []
    for code, (name, _) in FLAGS.items():
        cells = []
        for src in versions.values():
            path = src(code.lower())
            imgs = " ".join(f'<img src="{path}" width="{size}">' for size in (128, 32, 24))
            cells.append(imgs)
        rows.append(f"| {name} `{code}` | {' | '.join(cells)} |")
    lines = [
        "# FluentFlags Preview",
        "",
        "[← Back to README](../README.md)",
        "",
        f"| 旗帜 | {headings} |",
        f"| {align} |",
        *rows,
        "",
        "旗帜图案改编自 [Twemoji](https://github.com/jdecked/twemoji) · Twitter and contributors · "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 调整配色、轮廓、比例和光影。AF 沿用原图的黑红绿三色旗。",
        "",
    ]
    (DIST / "PREVIEW.md").write_text("\n".join(lines), encoding="utf-8")


def build(mode):
    DIST.mkdir(exist_ok=True)
    mapping = flag_mapping()
    (ROOT / "mapping.json").write_text(
        json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    SOURCE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        sources = dict(zip(mapping, pool.map(source_svg, mapping)))
    versions = {}
    if mode in ("color", "all"):
        versions["color"] = lambda code: f"svg_color/{code}.svg"
        (DIST / "svg_color").mkdir(exist_ok=True)
        template = (TEMPLATES / "fluent_color_template.svg").read_text(encoding="utf-8")
    if mode in ("3d", "all"):
        versions["3d"] = lambda code: f"png_3d/{code}.png"
        (DIST / "png_3d").mkdir(exist_ok=True)
        mask = rounded_mask()
        clay = lighting_overlay(mask)
        clay.save(TEMPLATES / "fluent_3d_clay_overlay.png")
    for code, entry in mapping.items():
        filename = code.lower()
        flag = twemoji_flags.artwork(code, sources[code])
        if "color" in versions:
            face = square_template(template) if code in twemoji_flags.SQUARE_FLAGS else template
            if code == "NP":
                face = nepal_template(template, flag)
            svg = face.replace("<!-- FLAG_ARTWORK -->", flag)
            (DIST / versions["color"](filename)).write_text(svg, encoding="utf-8")
            (DIST / "svg_color" / f'{entry["filename"]}.svg').write_text(svg, encoding="utf-8")
        if "3d" in versions:
            lighting = clay
            face_mask = mask
            if code in twemoji_flags.SQUARE_FLAGS:
                face_mask = rounded_mask(width=160)
                lighting = lighting_overlay(face_mask)
            if code == "NP":
                face_mask = None
            render_3d(flag, lighting, face_mask).save(DIST / versions["3d"](filename))
    render_preview_html(versions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("color", "3d", "all"), default="all")
    args = parser.parse_args()
    try:
        build(args.mode)
    except (OSError, RuntimeError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
