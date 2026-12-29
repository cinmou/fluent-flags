"""Build Fluent Flags or merge/replace its glyphs in a Segoe UI Emoji font."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import re
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.request import urlopen
from xml.etree import ElementTree as ET

import numpy as np
import uharfbuzz as hb
from fontTools.colorLib.builder import (
    LayerListBuilder,
    buildBaseGlyphPaintRecord,
    buildClipBox,
    buildClipList,
    buildCOLR,
    buildCPAL,
    populateCOLRv0,
)
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.transform import Transform
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import SVGPath
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import C_P_A_L_
from fontTools.ttLib.tables import otTables as ot

from build_flags import DIST, ROOT, SVG_NS, rasterize

CHASMICAL_RELEASE = "v2.3.0"
CHASMICAL_URL = (
    f"https://github.com/Chasmical/flag-emojis-for-windows/releases/download/"
    f"{CHASMICAL_RELEASE}/Segoe.UI.Emoji.with.Twemoji.Flags.ttf"
)
CHASMICAL_SHA256 = "83d29681ba6cb661500dbd1282f976cd4c498dc64479ba5d7a49877f40cabd19"
CHASMICAL_CACHE = ROOT / "vendor/Segoe.UI.Emoji.with.Twemoji.Flags.ttf"

MONO_GRID = 64
SVG_TAG = f"{{{SVG_NS}}}"


def chasmical_font():
    """Return cached Chasmical Segoe UI Emoji font, downloading and verifying if absent."""
    CHASMICAL_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if CHASMICAL_CACHE.exists():
        digest = hashlib.sha256(CHASMICAL_CACHE.read_bytes()).hexdigest()
        if digest == CHASMICAL_SHA256:
            return CHASMICAL_CACHE
        CHASMICAL_CACHE.unlink()
    with urlopen(CHASMICAL_URL, timeout=60) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != CHASMICAL_SHA256:
        raise ValueError(f"SHA-256 mismatch for downloaded Chasmical font: {digest}")
    with NamedTemporaryFile(dir=CHASMICAL_CACHE.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    temporary.replace(CHASMICAL_CACHE)
    return CHASMICAL_CACHE


def rectangles(grid, skip):
    """Coalesce identical horizontal runs across adjacent rows."""
    active = {}
    for y, row in enumerate(grid):
        edges = np.r_[0, np.flatnonzero(row[1:] != row[:-1]) + 1, len(row)]
        current = {
            (int(a), int(b), int(row[a]))
            for a, b in zip(edges[:-1], edges[1:])
            if row[a] != skip
        }
        for key in sorted(active.keys() - current):
            a, b, value = key
            yield a, active.pop(key), b, y, value
        for key in sorted(current):
            active.setdefault(key, y)
    for (a, b, value), start in active.items():
        yield a, start, b, len(grid), value


def draw_rect(pen, x, y, width, height):
    pen.moveTo((x, y))
    pen.lineTo((x, y + height))
    pen.lineTo((x + width, y + height))
    pen.lineTo((x + width, y))
    pen.closePath()


def monochrome(code):
    root = ET.parse(DIST / "svg_color" / f"{code.lower()}.svg").getroot()
    group = root.find("{*}g")
    for child in list(group)[1:]:
        group.remove(child)
    for child in root.findall("{*}rect"):
        root.remove(child)
    image = np.asarray(
        rasterize(ET.tostring(root, encoding="unicode"), MONO_GRID, MONO_GRID),
        dtype=np.int16,
    )
    filled = image[:, :, 3] >= 128
    edge = np.zeros_like(filled)
    for axis in (0, 1):
        for shift in (-1, 1):
            neighbor = np.roll(image, shift, axis=axis)
            edge |= (neighbor[:, :, 3] < 128) | (
                np.max(abs(image[:, :, :3] - neighbor[:, :, :3]), axis=2) >= 110
            )
    return (filled & edge).astype(np.uint8)


def parse_svg_transform(spec):
    transform = Transform()
    if not spec:
        return transform
    for name, raw in re.findall(r"(\w+)\s*\(([^)]*)\)", spec):
        values = [float(v) for v in re.split(r"[\s,]+", raw.strip()) if v]
        if name == "translate":
            transform = transform.translate(values[0], values[1] if len(values) > 1 else 0.0)
        elif name == "scale":
            transform = transform.scale(values[0], values[1] if len(values) > 1 else values[0])
        elif name == "matrix":
            transform = transform.transform(tuple(values))
        elif name == "rotate":
            angle = math.radians(values[0])
            if len(values) == 3:
                transform = (
                    transform.translate(values[1], values[2])
                    .rotate(angle)
                    .translate(-values[1], -values[2])
                )
            else:
                transform = transform.rotate(angle)
        else:
            raise ValueError(f"Unsupported SVG transform: {name}")
    return transform


def parse_hex_color(value):
    text = value.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(ch * 2 for ch in text)
    if len(text) != 6:
        raise ValueError(f"Unsupported SVG color: {value}")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16), 255)


def split_contours(recording):
    contours = []
    current = []
    for op, args in recording:
        if op == "moveTo":
            if current:
                contours.append(current)
            current = [(op, args)]
        elif op in ("closePath", "endPath"):
            if current:
                current.append(("closePath", ()))
                contours.append(current)
                current = []
        else:
            current.append((op, args))
    if current:
        current.append(("closePath", ()))
        contours.append(current)
    return contours


def contour_polyline(contour):
    pts = []
    cur = (0.0, 0.0)
    for op, args in contour:
        if op == "moveTo":
            cur = args[0]
            pts.append(cur)
        elif op == "lineTo":
            cur = args[0]
            pts.append(cur)
        elif op == "qCurveTo":
            # Sample quadratic chain including implied on-curve midpoints
            controls = list(args[:-1])
            end = args[-1]
            if controls and end is not None:
                p0 = cur
                for idx, ctrl in enumerate(controls):
                    p2 = (
                        end
                        if idx == len(controls) - 1
                        else (
                            0.5 * (ctrl[0] + controls[idx + 1][0]),
                            0.5 * (ctrl[1] + controls[idx + 1][1]),
                        )
                    )
                    for step in (0.25, 0.5, 0.75, 1.0):
                        u = 1.0 - step
                        pts.append((
                            u * u * p0[0] + 2 * u * step * ctrl[0] + step * step * p2[0],
                            u * u * p0[1] + 2 * u * step * ctrl[1] + step * step * p2[1],
                        ))
                    p0 = p2
                cur = end
    return pts


def point_in_poly(point, poly):
    px, py = point
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            x_hit = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < x_hit:
                inside = not inside
    return inside


def svg_snippet_to_glyph(svg_xml, transform, evenodd=False):
    rec = RecordingPen()
    cu_pen = Cu2QuPen(rec, max_err=0.6, reverse_direction=False)
    SVGPath.fromstring(svg_xml).draw(TransformPen(cu_pen, transform))
    contours = split_contours(rec.value)
    if not contours:
        return TTGlyphPen(None).glyph()

    areas = []
    polys = []
    for contour in contours:
        area_pen = AreaPen()
        for op, args in contour:
            getattr(area_pen, op)(*args)
        areas.append(area_pen.value)
        polys.append(contour_polyline(contour))

    tt_pen = TTGlyphPen(None)
    if evenodd and len(contours) > 1:
        for idx, contour in enumerate(contours):
            if not polys[idx]:
                continue
            sample = polys[idx][0]
            depth = sum(
                1
                for j, other in enumerate(polys)
                if j != idx and abs(areas[j]) > abs(areas[idx]) and point_in_poly(sample, other)
            )
            want_clockwise = (depth % 2) == 0
            is_clockwise = areas[idx] < 0
            target = ReverseContourPen(tt_pen) if (want_clockwise != is_clockwise) else tt_pen
            for op, args in contour:
                getattr(target, op)(*args)
    else:
        # Ensure primary outer contour follows TrueType clockwise convention (area < 0 in Y-up)
        largest = max(range(len(contours)), key=lambda i: abs(areas[i]))
        flip_all = areas[largest] > 0
        target = ReverseContourPen(tt_pen) if flip_all else tt_pen
        for contour in contours:
            for op, args in contour:
                getattr(target, op)(*args)
    glyph = tt_pen.glyph()
    if glyph.numberOfContours > 0:
        glyph.recalcBounds(None)
    return glyph


def glyph_signature(glyph):
    if glyph.numberOfContours <= 0:
        return (0,)
    return (
        glyph.numberOfContours,
        tuple(glyph.endPtsOfContours),
        bytes(glyph.flags),
        tuple(glyph.coordinates),
    )


def extract_flag_artwork(code, base_xform, clip_glyphs, register_glyph):
    """Parse vector layers of dist/svg_color/<code>.svg into (glyph_name, rgba) pairs."""
    root = ET.parse(DIST / "svg_color" / f"{code.lower()}.svg").getroot()
    inner = root.find(f".//{SVG_TAG}g/{SVG_TAG}svg")
    vx, vy, vw, vh = [float(v) for v in inner.attrib["viewBox"].split()]
    ix, iy = float(inner.attrib["x"]), float(inner.attrib["y"])
    iw, ih = float(inner.attrib["width"]), float(inner.attrib["height"])
    svg_xform = base_xform.translate(ix, iy).scale(iw / vw, ih / vh).translate(-vx, -vy)

    kind = "np" if code == "NP" else ("square" if vw == vh else "rect")
    clip_glyph = clip_glyphs[kind]
    raw_items = []

    def visit(elem, cur_xform, cur_fill, cur_eo):
        fill = elem.attrib.get("fill", cur_fill)
        eo = cur_eo or (
            elem.attrib.get("fill-rule") == "evenodd"
            or elem.attrib.get("clip-rule") == "evenodd"
        )
        xf = cur_xform.transform(parse_svg_transform(elem.attrib.get("transform", "")))
        tag = elem.tag.split("}")[-1]
        if tag in ("svg", "g"):
            for child in elem:
                visit(child, xf, fill, eo)
        elif tag in ("path", "rect", "circle", "ellipse"):
            if not fill or fill == "none":
                return
            rgba = parse_hex_color(fill)
            if (
                tag == "rect"
                and kind in ("rect", "square")
                and float(elem.attrib.get("x", 0)) <= vx
                and float(elem.attrib.get("y", 0)) <= vy
                and float(elem.attrib.get("x", 0)) + float(elem.attrib.get("width", 0)) >= vx + vw
                and float(elem.attrib.get("y", 0)) + float(elem.attrib.get("height", 0)) >= vy + vh
            ):
                raw_items.append(("full_bg", clip_glyph, rgba))
                return
            if (
                tag == "path"
                and raw_items
                and raw_items[-1][0] == "full_bg"
                and raw_items[-1][2] == rgba
                and elem.attrib.get("d", "").startswith(("M36 27", "M32 5", "M31.992", "M31 27"))
            ):
                return
            clean_attrib = {
                k: v
                for k, v in elem.attrib.items()
                if k not in ("transform", "fill", "fill-rule", "clip-rule")
            }
            el_copy = ET.Element(tag, clean_attrib)
            snippet = f'<svg xmlns="{SVG_NS}">{ET.tostring(el_copy, encoding="unicode")}</svg>'
            glyph = svg_snippet_to_glyph(snippet, xf, evenodd=eo)
            if glyph.numberOfContours > 0:
                raw_items.append(("shape", register_glyph(glyph), rgba))

    visit(inner, svg_xform, inner.attrib.get("fill", "#30283B"), False)
    return kind, clip_glyph, [(gname, rgba) for _, gname, rgba in raw_items]


def linear_gradient_paint(x0, y0, x1, y1, palette_idx, stops):
    ix0, iy0, ix1, iy1 = round(x0), round(y0), round(x1), round(y1)
    ix2 = ix0 + (iy1 - iy0)
    iy2 = iy0 - (ix1 - ix0)
    return {
        "Format": ot.PaintFormat.PaintLinearGradient,
        "ColorLine": {
            "Extend": ot.ExtendMode.PAD,
            "ColorStop": [
                {"StopOffset": float(t), "PaletteIndex": palette_idx, "Alpha": round(float(a), 4)}
                for t, a in stops
            ],
        },
        "x0": ix0,
        "y0": iy0,
        "x1": ix1,
        "y1": iy1,
        "x2": ix2,
        "y2": iy2,
    }


def clay_overlay_layers(clip_glyph, box, px, white_idx, black_idx):
    """Build COLR v1 vector clay 3D lighting layers matching build_flags.lighting_overlay."""
    x0, y0, x1, y1 = box
    width = x1 - x0
    w_px = width / px

    top_span = 20.0 * px
    top_ts = [0.0, 0.05, 0.10, 0.16, 0.24, 0.34, 0.48, 0.68, 1.0]
    top_stops = [
        (
            t,
            0.0
            if t == 1.0
            else min(1.0, 0.36 * math.exp(-(20.0 * t) / 2.4) + 0.12 * math.exp(-(((20.0 * t) - 4.0) / 4.0) ** 2)),
        )
        for t in top_ts
    ]

    right_ts = [0.0, 0.008, 0.018, 0.032, 0.055, 0.09, 0.16, 0.45, 1.0]
    right_stops = [
        (
            t,
            0.0
            if t == 1.0
            else min(1.0, 0.33 * math.exp(-(w_px * t) / 3.4) + 0.055 * (1.0 - t)),
        )
        for t in right_ts
    ]

    glow_cx = x0 + (153.0 / 224.0) * width
    glow_cy = y1
    glow_rx = 2.0 * (126.0 / 224.0) * width
    glow_ry = 2.0 * 61.0 * px
    glow_ts = [0.0, 0.22, 0.45, 0.70, 1.0]
    glow_stops = [
        (t, 0.0 if t == 1.0 else 0.13 * math.exp(-((2.0 * t) ** 2)))
        for t in glow_ts
    ]
    glow_paint = {
        "Format": ot.PaintFormat.PaintTransform,
        "Transform": {
            "xx": glow_rx / 1000.0,
            "yx": 0.0,
            "xy": 0.0,
            "yy": glow_ry / 1000.0,
            "dx": glow_cx,
            "dy": glow_cy,
        },
        "Paint": {
            "Format": ot.PaintFormat.PaintRadialGradient,
            "ColorLine": {
                "Extend": ot.ExtendMode.PAD,
                "ColorStop": [
                    {"StopOffset": float(t), "PaletteIndex": white_idx, "Alpha": round(float(a), 4)}
                    for t, a in glow_stops
                ],
            },
            "x0": 0,
            "y0": 0,
            "r0": 0,
            "x1": 0,
            "y1": 0,
            "r1": 1000,
        },
    }

    bot_span = 44.0 * px
    bot_ts = [0.0, 0.03, 0.07, 0.13, 0.22, 0.35, 0.55, 0.78, 1.0]
    bot_stops = [
        (
            t,
            0.0
            if t == 1.0
            else min(1.0, 0.33 * math.exp(-(44.0 * t) / 3.4) + 0.14 * math.exp(-(44.0 * t) / 11.0)),
        )
        for t in bot_ts
    ]

    left_ts = [0.0, 0.008, 0.018, 0.035, 0.065, 0.12, 0.25, 0.60, 1.0]
    left_stops = [
        (
            t,
            0.0
            if t == 1.0
            else min(
                1.0,
                0.30 * math.exp(-(w_px * t) / 3.7)
                + 0.06 * math.exp(-(w_px * t) / 13.0)
                + 0.05 * (1.0 - t),
            ),
        )
        for t in left_ts
    ]

    paints = [
        linear_gradient_paint(x0, y1, x0, y1 - top_span, white_idx, top_stops),
        linear_gradient_paint(x1, y0, x0, y0, white_idx, right_stops),
        glow_paint,
        linear_gradient_paint(x0, y0, x0, y0 + bot_span, black_idx, bot_stops),
        linear_gradient_paint(x0, y0, x1, y0, black_idx, left_stops),
    ]
    return [
        {"Format": ot.PaintFormat.PaintGlyph, "Glyph": clip_glyph, "Paint": paint}
        for paint in paints
    ]


def nepal_clay_overlay_layers(np_clip_glyph, px, white_idx, black_idx):
    """Build 3-step top-right highlight and bottom-left shadow clay rim bevel for Nepal."""
    layers = []
    solid_opaque = {
        "Format": ot.PaintFormat.PaintGlyph,
        "Glyph": np_clip_glyph,
        "Paint": {"Format": ot.PaintFormat.PaintSolid, "PaletteIndex": white_idx, "Alpha": 1.0},
    }
    for step_px, alpha in ((1.6, 0.16), (3.4, 0.11), (5.6, 0.06)):
        delta = round(step_px * px)
        # Top-right white bevel (backdrop shifted down-left)
        layers.append({
            "Format": ot.PaintFormat.PaintComposite,
            "SourcePaint": {
                "Format": ot.PaintFormat.PaintGlyph,
                "Glyph": np_clip_glyph,
                "Paint": {"Format": ot.PaintFormat.PaintSolid, "PaletteIndex": white_idx, "Alpha": alpha},
            },
            "CompositeMode": ot.CompositeMode.SRC_OUT,
            "BackdropPaint": {
                "Format": ot.PaintFormat.PaintTranslate,
                "dx": -delta,
                "dy": -delta,
                "Paint": solid_opaque,
            },
        })
        # Bottom-left dark bevel (backdrop shifted up-right)
        layers.append({
            "Format": ot.PaintFormat.PaintComposite,
            "SourcePaint": {
                "Format": ot.PaintFormat.PaintGlyph,
                "Glyph": np_clip_glyph,
                "Paint": {"Format": ot.PaintFormat.PaintSolid, "PaletteIndex": black_idx, "Alpha": alpha},
            },
            "CompositeMode": ot.CompositeMode.SRC_OUT,
            "BackdropPaint": {
                "Format": ot.PaintFormat.PaintTranslate,
                "dx": delta,
                "dy": delta,
                "Paint": solid_opaque,
            },
        })
    return layers


def standalone(points):
    names = {point: f"u{point:X}" for point in points}
    order = [".notdef", *names.values()]
    builder = FontBuilder(2048, isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap(names)
    builder.setupGlyf({name: TTGlyphPen(None).glyph() for name in order})
    builder.setupHorizontalMetrics({name: (2048 if name == ".notdef" else 0, 0) for name in order})
    builder.setupHorizontalHeader(ascent=1740, descent=-308)
    builder.setupNameTable({
        "familyName": "Fluent Flags",
        "styleName": "Regular",
        "uniqueFontIdentifier": "FluentFlags-Regular",
        "fullName": "Fluent Flags",
        "psName": "FluentFlags-Regular",
        "version": "Version 1.0",
        "copyright": "Flag artwork adapted from Twemoji by Twitter, Inc. and contributors",
        "licenseDescription": "Flag artwork: Creative Commons Attribution 4.0 International",
        "licenseInfoURL": "https://creativecommons.org/licenses/by/4.0/",
    })
    builder.setupOS2(sTypoAscender=1740, sTypoDescender=-308, usWinAscent=1740, usWinDescent=308)
    builder.setupPost()
    return builder.font


def add_ligatures(font, rules, alternates=None):
    if not rules:
        return
    if "GSUB" not in font:
        from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

        substitutions = "\n".join(f"sub {' '.join(parts)} by {glyph};" for parts, glyph in rules.items())
        # Apply the style substitution after flag sequences become ligatures.
        style = ""
        if alternates:
            swaps = " ".join(f"sub {a} by {b};" for a, b in alternates.items())
            style = f"feature ss01 {{ {swaps} }} ss01;"
        addOpenTypeFeaturesFromString(
            font,
            f"languagesystem DFLT dflt; languagesystem latn dflt; feature ccmp {{ {substitutions} }} ccmp; {style}",
        )
        return

    table = font["GSUB"].table
    index = len(table.LookupList.Lookup)
    table.LookupList.Lookup.append(buildLookup([buildLigatureSubstSubtable(rules)]))
    table.LookupList.LookupCount += 1
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == "ccmp":
            record.Feature.LookupListIndex.insert(0, index)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)


def detect_existing_flag_state(source_path, font, mapping):
    """Detect already-shaped flag base glyphs, exclusive old layer glyphs, and unused CPAL slots."""
    if not source_path:
        return {}, [], [], set()

    order = font.getGlyphOrder()
    face = hb.Face(Path(source_path).read_bytes())
    shaped = hb.Font(face)
    existing_base = {}
    for code, entry in mapping.items():
        buf = hb.Buffer()
        buf.add_str(entry["sequence"])
        buf.guess_segment_properties()
        hb.shape(shaped, buf)
        gids = [g.codepoint for g in buf.glyph_infos]
        if len(gids) == 1 and gids[0] != 0:
            existing_base[code] = order[gids[0]]

    target_set = set(existing_base.values())
    if "COLR" not in font:
        return existing_base, [], [], set()

    colr = font["COLR"].table
    flag_layers = set()
    other_layers = set()
    other_cpal = set()

    if colr.BaseGlyphRecordArray and colr.LayerRecordArray:
        for rec in colr.BaseGlyphRecordArray.BaseGlyphRecord:
            is_flag = rec.BaseGlyph in target_set
            for idx in range(rec.FirstLayerIndex, rec.FirstLayerIndex + rec.NumLayers):
                lr = colr.LayerRecordArray.LayerRecord[idx]
                if is_flag:
                    flag_layers.add(lr.LayerGlyph)
                else:
                    other_layers.add(lr.LayerGlyph)
                    other_cpal.add(lr.PaletteIndex)

    visited = set()

    def walk_v1(paint, is_flag):
        if paint is None:
            return
        key = (id(paint), is_flag)
        if key in visited:
            return
        visited.add(key)
        if hasattr(paint, "Glyph"):
            (flag_layers if is_flag else other_layers).add(paint.Glyph)
        if not is_flag:
            if hasattr(paint, "PaletteIndex"):
                other_cpal.add(paint.PaletteIndex)
            if hasattr(paint, "ColorLine") and paint.ColorLine is not None:
                for stop in paint.ColorLine.ColorStop:
                    other_cpal.add(stop.PaletteIndex)
        if paint.Format == ot.PaintFormat.PaintComposite:
            walk_v1(paint.SourcePaint, is_flag)
            walk_v1(paint.BackdropPaint, is_flag)
        elif paint.Format == ot.PaintFormat.PaintColrLayers and colr.LayerList:
            for idx in range(paint.FirstLayerIndex, paint.FirstLayerIndex + paint.NumLayers):
                walk_v1(colr.LayerList.Paint[idx], is_flag)
        elif hasattr(paint, "Paint") and paint.Paint is not None:
            walk_v1(paint.Paint, is_flag)

    if colr.BaseGlyphList:
        for rec in colr.BaseGlyphList.BaseGlyphPaintRecord:
            walk_v1(rec.Paint, rec.BaseGlyph in target_set)
    if not target_set and colr.LayerList:
        for paint in colr.LayerList.Paint:
            walk_v1(paint, False)

    cmap_glyphs = set(font.getBestCmap().values())
    gsub_glyphs = set()
    if "GSUB" in font:
        for lookup in font["GSUB"].table.LookupList.Lookup:
            for sub in lookup.SubTable:
                target = sub.ExtSubTable if lookup.LookupType == 7 else sub
                if hasattr(target, "ligatures"):
                    for first, ligs in target.ligatures.items():
                        gsub_glyphs.add(first)
                        for lig in ligs:
                            gsub_glyphs.add(lig.LigGlyph)
                            gsub_glyphs.update(lig.Component)
                elif hasattr(target, "mapping"):
                    gsub_glyphs.update(target.mapping.keys())
                    for val in target.mapping.values():
                        if isinstance(val, str):
                            gsub_glyphs.add(val)
                        else:
                            gsub_glyphs.update(val)

    reusable_glyphs = sorted(
        flag_layers - other_layers - cmap_glyphs - gsub_glyphs - target_set,
        key=font.getGlyphID,
    )
    reusable_cpal = []
    if "CPAL" in font:
        reusable_cpal = [
            idx
            for idx in range(font["CPAL"].numPaletteEntries)
            if idx not in other_cpal and idx != 0xFFFF
        ]
    return existing_base, reusable_glyphs, reusable_cpal, other_cpal


def collect_glyph_references(value, glyph_names, protected, visited):
    """Protect glyph names in the decoded cmap and OpenType layout tables."""
    if isinstance(value, str):
        if value in glyph_names:
            protected.add(value)
        return
    if id(value) in visited:
        return
    visited.add(id(value))
    if isinstance(value, dict):
        for key, item in value.items():
            collect_glyph_references(key, glyph_names, protected, visited)
            collect_glyph_references(item, glyph_names, protected, visited)
    elif isinstance(value, (list, tuple)):
        for item in value:
            collect_glyph_references(item, glyph_names, protected, visited)
    elif hasattr(value, "__dict__") and not isinstance(value, TTFont):
        for key, item in vars(value).items():
            if key not in {"reader", "font", "ttFont"}:
                collect_glyph_references(item, glyph_names, protected, visited)


def reclaim_duplicate_color_layers(font, needed, reserved):
    """Redirect color-only references to equivalent outlines and free their old slots."""
    # Unknown tables may contain glyph IDs that this pass cannot track.
    supported_tables = {
        "GlyphOrder", "head", "hhea", "maxp", "OS/2", "hmtx", "cmap", "fpgm",
        "prep", "cvt ", "loca", "glyf", "kern", "name", "post", "gasp",
        "COLR", "CPAL", "GDEF", "GPOS", "GSUB", "meta", "DSIG",
    }
    untracked = set(font.keys()) - supported_tables
    if untracked:
        raise ValueError(f"Cannot reclaim glyph slots with untracked tables: {', '.join(sorted(untracked))}")

    order = font.getGlyphOrder()
    glyph_names = set(order)
    protected = set(order[:4])
    visited = set()
    for tag in ("cmap", "kern", "GDEF", "GPOS", "GSUB"):
        if tag not in font:
            continue
        table = font[tag]
        if tag in {"GDEF", "GPOS", "GSUB"}:
            table.table.ensureDecompiled(recurse=True)
        elif tag == "cmap":
            table.ensureDecompiled(recurse=True)
        collect_glyph_references(table, glyph_names, protected, visited)
    # PostScript glyph names can be used independently of the character map.
    protected.update(getattr(font["post"], "extraNames", ()))

    glyf = font["glyf"]
    for name in order:
        glyph = glyf[name]
        if glyph.isComposite():
            protected.update(glyph.getComponentNames(glyf))

    colr = font["COLR"].table
    v0_layers = colr.LayerRecordArray.LayerRecord if colr.LayerRecordArray else []
    if colr.BaseGlyphRecordArray:
        protected.update(record.BaseGlyph for record in colr.BaseGlyphRecordArray.BaseGlyphRecord)
    if colr.ClipList:
        protected.update(colr.ClipList.clips)
    pending = list(colr.LayerList.Paint) if colr.LayerList else []
    if colr.BaseGlyphList:
        for record in colr.BaseGlyphList.BaseGlyphPaintRecord:
            protected.add(record.BaseGlyph)
            pending.append(record.Paint)

    layer_paints = []
    visited.clear()
    while pending:
        paint = pending.pop()
        if id(paint) in visited:
            continue
        visited.add(id(paint))
        if paint.Format == ot.PaintFormat.PaintColrGlyph:
            protected.add(paint.Glyph)
            continue
        if paint.Format == ot.PaintFormat.PaintGlyph:
            layer_paints.append(paint)
        pending.extend(paint.getChildren(colr))

    groups = {}
    layers = {paint.Glyph for paint in layer_paints}
    layers.update(layer.LayerGlyph for layer in v0_layers)
    for name in sorted(layers - reserved, key=font.getGlyphID):
        glyph = glyf[name]
        if glyph.numberOfContours > 0:
            bounds = (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)
            key = (glyph_signature(glyph), bytes(glyph.program.getBytecode()), font["hmtx"][name], bounds)
            groups.setdefault(key, []).append(name)

    aliases = {}
    for names in groups.values():
        keep = next((name for name in names if name in protected), names[0])
        for name in names:
            if name != keep and name not in protected:
                aliases[name] = keep
                if len(aliases) == needed:
                    break
        if len(aliases) == needed:
            break
    if len(aliases) < needed:
        raise ValueError(f"Insufficient glyph IDs: need {needed} more, found {len(aliases)} reusable layer slots")

    for paint in layer_paints:
        paint.Glyph = aliases.get(paint.Glyph, paint.Glyph)
    for layer in v0_layers:
        layer.LayerGlyph = aliases.get(layer.LayerGlyph, layer.LayerGlyph)
    return list(aliases)


def fit_palette_colors(required, color_map, available):
    """Keep the clay highlights exact and spend free slots on the largest color errors."""
    missing = sorted(required - color_map.keys())
    if len(missing) <= available:
        return missing, {}
    if not color_map:
        raise ValueError("Insufficient CPAL entries to build the flag palette")

    candidates = list(color_map)
    existing = np.asarray(candidates, dtype=np.int32)
    wanted = np.asarray(missing, dtype=np.int32)
    errors = np.empty(len(missing), dtype=np.int64)
    closest = []
    for i, color in enumerate(wanted):
        distance = ((existing - color) ** 2).sum(axis=1)
        nearest = int(distance.argmin())
        closest.append(candidates[nearest])
        errors[i] = distance[nearest]

    lighting = [i for i, rgba in enumerate(missing) if rgba in {(0, 0, 0, 255), (255, 255, 255, 255)}]
    if len(lighting) > available:
        raise ValueError("Insufficient CPAL entries for the clay lighting colors")
    allocated = []
    for slot in range(available):
        index = lighting[slot] if slot < len(lighting) else int(errors.argmax())
        rgba = missing[index]
        allocated.append(rgba)
        distance = ((wanted - wanted[index]) ** 2).sum(axis=1)
        improved = distance < errors
        for i in np.flatnonzero(improved):
            closest[i] = rgba
        errors[improved] = distance[improved]
    approximations = {rgba: substitute for rgba, substitute in zip(missing, closest) if rgba != substitute}
    return allocated, approximations


def allocate_palette(font, required_rgbas, reusable_cpal, protected_cpal):
    """Map flag colors to CPAL entries while keeping the source emoji palette intact."""
    if "CPAL" not in font:
        ordered = sorted(required_rgbas)
        entries = [(r / 255.0, g / 255.0, b / 255.0, a / 255.0) for r, g, b, a in ordered]
        font["CPAL"] = buildCPAL([entries])
        return {rgba: idx for idx, rgba in enumerate(ordered)}, {}

    cpal = font["CPAL"]
    primary = cpal.palettes[0]
    color_map = {}
    for idx in sorted(protected_cpal):
        if 0 <= idx < len(primary):
            c = primary[idx]
            color_map.setdefault((c.red, c.green, c.blue, c.alpha), idx)

    # Use nearby colors only when palette indices mean the same thing in every theme.
    available = len(reusable_cpal) + 65535 - cpal.numPaletteEntries
    if len(cpal.palettes) == 1:
        new_colors, approximations = fit_palette_colors(required_rgbas, color_map, available)
    else:
        new_colors, approximations = sorted(required_rgbas - color_map.keys()), {}
    free_slots = iter(reusable_cpal)
    for rgba in new_colors:
        r, g, b, a = rgba
        entry = C_P_A_L_.Color(red=r, green=g, blue=b, alpha=a)
        slot = next(free_slots, None)
        if slot is not None:
            for pal in cpal.palettes:
                pal[slot] = entry
            color_map[rgba] = slot
        else:
            slot = cpal.numPaletteEntries
            if slot >= 65535:
                raise ValueError("Insufficient free CPAL palette entries")
            for pal in cpal.palettes:
                pal.append(entry)
            cpal.numPaletteEntries += 1
            if cpal.paletteEntryLabels:
                cpal.paletteEntryLabels.append(0xFFFF)
            color_map[rgba] = slot
    color_map.update({rgba: color_map[substitute] for rgba, substitute in approximations.items()})
    return color_map, approximations


def build(output, source=None, browser=False):
    mapping = json.loads((ROOT / "mapping.json").read_text(encoding="utf-8"))
    points = sorted({ord(char) for entry in mapping.values() for char in entry["sequence"]})
    font = TTFont(source) if source else standalone(points)
    if source and (
        font["name"].getDebugName(1) != "Segoe UI Emoji"
        or "glyf" not in font
        or "COLR" not in font
        or font["COLR"].version != 1
    ):
        raise ValueError("Expected a Windows 11 Segoe UI Emoji COLR v1 TrueType font")

    existing_base, reusable_glyphs, reusable_cpal, protected_cpal = detect_existing_flag_state(
        source, font, mapping
    )

    cmap = font.getBestCmap()
    missing_points = {point: f"ff.component.{point:X}" for point in points if point not in cmap}
    base_names = {
        code: existing_base.get(code, f"ff.flag.{code.lower()}")
        for code in mapping
    }
    new_base_names = [name for code, name in base_names.items() if code not in existing_base]

    flat = {name: name + ".flat" for name in new_base_names} if browser else {}
    new_base_names.extend(flat.values())

    span = font["head"].unitsPerEm
    advance = font["hmtx"][cmap[0x1F3F4]][0] if (source and 0x1F3F4 in cmap) else span
    # Match our Windows build's spacing without copying any system glyphs.
    if browser:
        advance = 2812
        hhea, os2 = font["hhea"], font["OS/2"]
        hhea.ascent = os2.sTypoAscender = 1491
        hhea.descent = os2.sTypoDescender = -431
        hhea.lineGap = os2.sTypoLineGap = 269
        os2.usWinAscent, os2.usWinDescent = 2210, 514
    unit_svg = 72.0 if source or browser else 64.0
    center_x = advance / 2.0
    center_y = 725.0 if source or browser else 716.0
    base_xform = Transform(
        unit_svg, 0.0, 0.0, -unit_svg, center_x - 16.0 * unit_svg, center_y + 16.0 * unit_svg
    )
    px = unit_svg / 8.0

    # Prepare vector contours and deduplicate across all 262 flags
    unique_layer_glyphs = {}
    layer_glyph_objects = {}

    def register_glyph(glyph):
        sig = glyph_signature(glyph)
        if sig in unique_layer_glyphs:
            return unique_layer_glyphs[sig]
        gname = f"ff.layer.{len(unique_layer_glyphs)}"
        unique_layer_glyphs[sig] = gname
        layer_glyph_objects[gname] = glyph
        return gname

    rect_clip_glyph = register_glyph(
        svg_snippet_to_glyph(
            f'<svg xmlns="{SVG_NS}"><rect x="2" y="6" width="28" height="20" rx="0.75" ry="0.75"/></svg>',
            base_xform,
        )
    )
    square_clip_glyph = register_glyph(
        svg_snippet_to_glyph(
            f'<svg xmlns="{SVG_NS}"><rect x="6" y="6" width="20" height="20" rx="0.75" ry="0.75"/></svg>',
            base_xform,
        )
    )
    np_root = ET.parse(DIST / "svg_color/np.svg").getroot()
    np_clip_el = np_root.find(f".//{SVG_TAG}clipPath/{SVG_TAG}path")
    np_clip_xf = base_xform.transform(parse_svg_transform(np_clip_el.attrib.get("transform", "")))
    np_clip_glyph = register_glyph(
        svg_snippet_to_glyph(
            f'<svg xmlns="{SVG_NS}"><path d="{np_clip_el.attrib["d"]}"/></svg>',
            np_clip_xf,
        )
    )
    clip_glyphs = {"rect": rect_clip_glyph, "square": square_clip_glyph, "np": np_clip_glyph}

    WHITE_RGBA = (255, 255, 255, 255)
    BLACK_RGBA = (0, 0, 0, 255)
    required_colors = {WHITE_RGBA, BLACK_RGBA}
    flag_specs = {}
    for code in mapping:
        kind, clip_g, layers = extract_flag_artwork(code, base_xform, clip_glyphs, register_glyph)
        flag_specs[code] = (kind, clip_g, layers)
        for _, rgba in layers:
            required_colors.add(rgba)

    # Assign temporary layer names to reusable slots before extending the font.
    order = font.getGlyphOrder()
    new_components_and_flags = list(missing_points.values()) + new_base_names
    extra_layers = max(0, len(layer_glyph_objects) - len(reusable_glyphs))
    shortage = len(order) + len(new_components_and_flags) + extra_layers - 65535
    reclaimed = []
    if shortage > 0 and source:
        if shortage > extra_layers:
            raise ValueError("Insufficient glyph IDs for the new flag ligatures and components")
        reclaimed = reclaim_duplicate_color_layers(font, shortage, {*reusable_glyphs, *base_names.values()})

    slots = reusable_glyphs + reclaimed
    replacements = dict(zip(layer_glyph_objects, slots))
    added_glyphs = new_components_and_flags + [name for name in layer_glyph_objects if name not in replacements]
    unused_glyphs = reusable_glyphs[len(replacements):]
    if replacements:
        layer_glyph_objects = {replacements.get(name, name): glyph for name, glyph in layer_glyph_objects.items()}
        clip_glyphs = {kind: replacements.get(name, name) for kind, name in clip_glyphs.items()}
        flag_specs = {
            code: (kind, clip_glyphs[kind], [(replacements.get(name, name), rgba) for name, rgba in layers])
            for code, (kind, _, layers) in flag_specs.items()
        }

    if added_glyphs:
        order = order + added_glyphs
        if len(order) > 65535 or len(set(order)) != len(order):
            raise ValueError(f"Insufficient glyph IDs ({len(order)} > 65535) or duplicate glyph names")
        font.setGlyphOrder(order)

    if missing_points:
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format == 12:
                table.cmap.update(missing_points)
        cmap = cmap | missing_points
        for gname in missing_points.values():
            font["glyf"][gname] = TTGlyphPen(None).glyph()
            font["hmtx"][gname] = (0, 0)

    # Ensure regional indicator symbols have half-flag advance width for VS Code xterm.js
    if source:
        for cp in range(0x1F1E6, 0x1F200):
            if cp in cmap:
                _, lsb = font["hmtx"][cmap[cp]]
                font["hmtx"][cmap[cp]] = (advance // 2, lsb)

    # Populate layer glyphs and clear any unused reclaimed slots
    for gname, glyph in layer_glyph_objects.items():
        font["glyf"][gname] = glyph
        font["hmtx"][gname] = (0, glyph.xMin if glyph.numberOfContours > 0 else 0)
    for unused_gname in unused_glyphs:
        font["glyf"][unused_gname] = TTGlyphPen(None).glyph()
        font["hmtx"][unused_gname] = (0, 0)

    # Build monochrome outline contours in parallel for all 262 base flag glyphs
    mono_cell = round(unit_svg / 2.0)
    mono_left = round(center_x - (MONO_GRID // 2) * mono_cell)
    mono_top = round(center_y + (MONO_GRID // 2) * mono_cell)
    codes_list = list(mapping.keys())
    with ThreadPoolExecutor(max_workers=8) as pool:
        mono_grids = dict(zip(codes_list, pool.map(monochrome, codes_list)))

    new_ligature_rules = {}
    for code, entry in mapping.items():
        bname = base_names[code]
        pen = TTGlyphPen(None)
        ink = list(rectangles(mono_grids[code], 0))
        for x, y, right, bottom, _ in ink:
            draw_rect(
                pen,
                mono_left + x * mono_cell,
                mono_top - bottom * mono_cell,
                (right - x) * mono_cell,
                (bottom - y) * mono_cell,
            )
        bglyph = pen.glyph()
        bglyph.recalcBounds(None)
        font["glyf"][bname] = bglyph
        lsb = bglyph.xMin if bglyph.numberOfContours > 0 else 0
        font["hmtx"][bname] = (advance, lsb)
        if code not in existing_base:
            new_ligature_rules[tuple(cmap[ord(ch)] for ch in entry["sequence"])] = bname

    for base, alt in flat.items():
        font["glyf"][alt] = font["glyf"][base]
        font["hmtx"][alt] = font["hmtx"][base]
    add_ligatures(font, new_ligature_rules, flat)

    if "GDEF" in font and font["GDEF"].table.GlyphClassDef:
        class_defs = font["GDEF"].table.GlyphClassDef.classDefs
        for gname in [*base_names.values(), *layer_glyph_objects.keys()]:
            class_defs.setdefault(gname, 2)
        for unused_gname in unused_glyphs:
            class_defs.pop(unused_gname, None)

    palette_map, approximations = allocate_palette(font, required_colors, reusable_cpal, protected_cpal)
    white_idx = palette_map[WHITE_RGBA]
    black_idx = palette_map[BLACK_RGBA]

    # Precompute clay lighting overlays for rect, square, and Nepal
    rect_box = (
        center_x - 14.0 * unit_svg,
        center_y - 10.0 * unit_svg,
        center_x + 14.0 * unit_svg,
        center_y + 10.0 * unit_svg,
    )
    square_box = (
        center_x - 10.0 * unit_svg,
        center_y - 10.0 * unit_svg,
        center_x + 10.0 * unit_svg,
        center_y + 10.0 * unit_svg,
    )
    clay_overlays = {
        "rect": clay_overlay_layers(clip_glyphs["rect"], rect_box, px, white_idx, black_idx),
        "square": clay_overlay_layers(clip_glyphs["square"], square_box, px, white_idx, black_idx),
        "np": nepal_clay_overlay_layers(clip_glyphs["np"], px, white_idx, black_idx),
    }

    glyph_map = font.getReverseGlyphMap()
    target_base_set = set(base_names.values())

    # Update COLR v0 (when present in Segoe UI Emoji) + COLR v1
    if "COLR" not in font:
        font["COLR"] = buildCOLR({}, version=1, glyphMap=glyph_map)
    colr = font["COLR"].table

    if source:
        v0_dict = {}
        if colr.BaseGlyphRecordArray and colr.LayerRecordArray:
            for rec in colr.BaseGlyphRecordArray.BaseGlyphRecord:
                if rec.BaseGlyph not in target_base_set:
                    v0_dict[rec.BaseGlyph] = [
                        (
                            colr.LayerRecordArray.LayerRecord[i].LayerGlyph,
                            colr.LayerRecordArray.LayerRecord[i].PaletteIndex,
                        )
                        for i in range(rec.FirstLayerIndex, rec.FirstLayerIndex + rec.NumLayers)
                    ]
        for code, bname in base_names.items():
            _, _, layers = flag_specs[code]
            v0_dict[bname] = [(gname, palette_map[rgba]) for gname, rgba in layers]
        populateCOLRv0(colr, v0_dict, glyphMap=glyph_map)

    builder = LayerListBuilder(glyphMap=glyph_map, allowLayerReuse=True)
    if colr.LayerList is not None:
        builder.layers.extend(colr.LayerList.Paint)

    kept_v1 = []
    if colr.BaseGlyphList is not None:
        kept_v1 = [
            rec
            for rec in colr.BaseGlyphList.BaseGlyphPaintRecord
            if rec.BaseGlyph not in target_base_set
        ]

    new_v1 = []
    for code in sorted(mapping, key=lambda c: glyph_map[base_names[c]]):
        bname = base_names[code]
        kind, clip_g, layers = flag_specs[code]
        artwork_paints = [
            {
                "Format": ot.PaintFormat.PaintGlyph,
                "Glyph": gname,
                "Paint": {
                    "Format": ot.PaintFormat.PaintSolid,
                    "PaletteIndex": palette_map[rgba],
                    "Alpha": 1.0,
                },
            }
            for gname, rgba in layers
        ]
        artwork_root = (
            artwork_paints[0]
            if len(artwork_paints) == 1
            else {"Format": ot.PaintFormat.PaintColrLayers, "Layers": artwork_paints}
        )
        clipped_artwork = {
            "Format": ot.PaintFormat.PaintComposite,
            "SourcePaint": artwork_root,
            "CompositeMode": ot.CompositeMode.SRC_IN,
            "BackdropPaint": {
                "Format": ot.PaintFormat.PaintGlyph,
                "Glyph": clip_g,
                "Paint": {
                    "Format": ot.PaintFormat.PaintSolid,
                    "PaletteIndex": white_idx,
                    "Alpha": 1.0,
                },
            },
        }
        # Share the color artwork. Only the 3D version adds lighting.
        if browser:
            new_v1.append(buildBaseGlyphPaintRecord(flat[bname], builder, clipped_artwork))
            clipped_artwork = {"Format": ot.PaintFormat.PaintColrGlyph, "Glyph": flat[bname]}
        full_paint = {
            "Format": ot.PaintFormat.PaintColrLayers,
            "Layers": [clipped_artwork, *clay_overlays[kind]],
        }
        new_v1.append(buildBaseGlyphPaintRecord(bname, builder, full_paint))

    merged_v1 = sorted(kept_v1 + new_v1, key=lambda rec: glyph_map[rec.BaseGlyph])
    if colr.BaseGlyphList is None:
        colr.BaseGlyphList = ot.BaseGlyphList()
    colr.BaseGlyphList.BaseGlyphPaintRecord = merged_v1
    colr.BaseGlyphList.BaseGlyphCount = len(merged_v1)
    colr.LayerList = builder.build()

    clip_box = (
        math.floor(rect_box[0]) - 16,
        math.floor(rect_box[1]) - 16,
        math.ceil(rect_box[2]) + 16,
        math.ceil(rect_box[3]) + 16,
    )
    if colr.ClipList is not None:
        box_obj = buildClipBox(clip_box)
        for bname in base_names.values():
            colr.ClipList.clips[bname] = box_obj
    elif not source:
        colr.ClipList = buildClipList({name: clip_box for name in [*base_names.values(), *flat.values()]})

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        temp = Path(directory) / output.name
        font.save(temp)
        face = hb.Face(temp.read_bytes())
        shaped = hb.Font(face)
        for code, entry in mapping.items():
            bname = base_names[code]
            buf = hb.Buffer()
            buf.add_str(entry["sequence"])
            buf.guess_segment_properties()
            hb.shape(shaped, buf)
            if [glyph.codepoint for glyph in buf.glyph_infos] != [font.getGlyphID(bname)]:
                raise ValueError(f"Cannot shape {bname} using the selected source")
            if browser:
                width = buf.glyph_positions[0].x_advance
                buf = hb.Buffer()
                buf.add_str(entry["sequence"])
                buf.guess_segment_properties()
                hb.shape(shaped, buf, {"ss01": True})
                if ([g.codepoint for g in buf.glyph_infos] != [font.getGlyphID(flat[bname])]
                        or buf.glyph_positions[0].x_advance != width):
                    raise ValueError(f"Flat flag mismatch for {code}")
        temp.replace(output)
    print(
        f"{output} · {len(base_names)} clay flag ligatures · "
        f"{len(layer_glyph_objects)} vector shapes · {len(required_colors)} requested colors"
    )
    if reclaimed:
        print(f"Reclaimed {len(reclaimed)} glyph slots from equivalent color layers")
    if approximations:
        max_error = max(
            abs(a - b) for rgba, substitute in approximations.items() for a, b in zip(rgba, substitute)
        )
        print(f"Approximated {len(approximations)} flag colors (largest channel difference: {max_error}/255)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument(
        "--segoe",
        type=Path,
        help="Path to a Windows 11 seguiemj.ttf (original or Chasmical patched)",
    )
    source_group.add_argument(
        "--chasmical",
        action="store_true",
        help="Fetch and patch Chasmical/flag-emojis-for-windows release font",
    )
    source_group.add_argument("--browser", action="store_true", help="Match the Windows flag layout")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--woff2", type=Path, help="Also save a WOFF2 copy (requires brotli)")
    args = parser.parse_args()
    source = chasmical_font() if args.chasmical else args.segoe
    if source and source.resolve() == args.output.resolve():
        parser.error("Choose an output path separate from the source")
    if any(part.casefold() == "windows" for part in args.output.resolve().parts):
        parser.error("Choose an output path outside the Windows system directory")
    try:
        build(args.output, source, args.browser)
        if args.woff2:
            woff = TTFont(args.output)
            woff.recalcTimestamp = False
            woff.flavor = "woff2"
            args.woff2.parent.mkdir(parents=True, exist_ok=True)
            woff.save(args.woff2)
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
