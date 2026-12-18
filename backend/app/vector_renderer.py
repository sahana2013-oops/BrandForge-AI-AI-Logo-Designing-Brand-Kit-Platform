"""True SVG Vector Compositor (resvg-py), Bounding-Box Normalizer, Monochrome Export & Design Audit."""

from __future__ import annotations

import io
import math
import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from typing import Any

import resvg_py
from PIL import Image

from .semantic_engine import SymbolAsset, semantic_engine

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ALLOWED_SVG_TAGS = {
    "svg", "g", "path", "circle", "ellipse", "rect", "polygon", "polyline",
    "line", "defs", "linearGradient", "radialGradient", "stop", "mask", "clipPath",
    "text", "tspan",
}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = (hex_color or "#1A1917").lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        return (26, 25, 23)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    def _chan(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def wcag_contrast_ratio(hex1: str, hex2: str) -> float:
    l1 = _relative_luminance(_hex_to_rgb(hex1))
    l2 = _relative_luminance(_hex_to_rgb(hex2))
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _is_light_hex(hex_color: str) -> bool:
    r, g, b = _hex_to_rgb(hex_color)
    return (0.299 * r + 0.587 * g + 0.114 * b) > 160


def _regular_polygon_pts(cx: float, cy: float, radius: float, sides: int, angle_deg: float = -90.0) -> str:
    pts = []
    for i in range(sides):
        rad = math.radians(angle_deg + (360.0 / sides) * i)
        pts.append(f"{cx + radius * math.cos(rad):.1f},{cy + radius * math.sin(rad):.1f}")
    return " ".join(pts)


def _star_polygon_pts(cx: float, cy: float, outer_r: float, inner_r: float, points: int, angle_deg: float = -90.0) -> str:
    pts = []
    for i in range(points * 2):
        r = outer_r if i % 2 == 0 else inner_r
        rad = math.radians(angle_deg + (180.0 / points) * i)
        pts.append(f"{cx + r * math.cos(rad):.1f},{cy + r * math.sin(rad):.1f}")
    return " ".join(pts)


def _style_monoline_body(body: str, view_w: int, stroke_scale: float, target_px: float, color_hex: str) -> str:
    """Adjust stroke-width so hairline 24px icons maintain crisp corporate logo weight."""
    ratio = max(1.0, target_px / max(1.0, float(view_w)))
    desired_screen_stroke = max(14.0, min(42.0, 26.0 * stroke_scale))
    user_sw = max(0.8, min(4.2, desired_screen_stroke / ratio))
    rewritten = re.sub(r'stroke-width="[^"]+"', f'stroke-width="{user_sw:.2f}"', body)
    if "stroke-width=" not in rewritten and "stroke=" in rewritten:
        rewritten = f'<g stroke-width="{user_sw:.2f}" stroke="{color_hex}">{rewritten}</g>'
    return rewritten.replace("currentColor", color_hex)


def _apply_asset_palette(
    asset: SymbolAsset,
    primary_fill: str,
    secondary: str,
    accent: str,
    highlight: str,
    stroke_scale: float = 1.0,
    target_px: float = 600.0,
    force_outline: bool = False,
    for_mask: bool = False,
) -> str:
    body = asset.body

    if asset.render_kind == "bespoke":
        if for_mask:
            # White punches out foreground silhouette; Black keeps internal eye/ear notches intact!
            body = (
                body.replace("{{GRAD_PRIMARY}}", "#FFFFFF")
                .replace("{{PRIMARY}}", "#FFFFFF")
                .replace("{{SECONDARY}}", "#D4D4D4")
                .replace("{{ACCENT}}", "#FFFFFF")
                .replace("{{HIGHLIGHT}}", "#000000")
            )
            return body
        flat_hex = secondary if primary_fill.startswith("url(") else primary_fill
        body = (
            body.replace("{{GRAD_PRIMARY}}", primary_fill)
            .replace("{{PRIMARY}}", flat_hex if force_outline else (primary_fill if not primary_fill.startswith("url(") else accent))
            .replace("{{SECONDARY}}", secondary)
            .replace("{{ACCENT}}", accent)
            .replace("{{HIGHLIGHT}}", highlight)
        )
        if force_outline:
            # Hollow outline treatment preserving inner shapes as clean vector stroke
            stroke_hex = flat_hex if not primary_fill.startswith("url(") else accent
            sw = max(12, int(22 * stroke_scale))
            return f'<g fill="none" stroke="{stroke_hex}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round">{body}</g>'
        return body

    if asset.render_kind == "monoline":
        ink = "#FFFFFF" if for_mask else (accent if primary_fill.startswith("url(") and not _is_light_hex(accent) else primary_fill)
        return _style_monoline_body(body, asset.view_w, stroke_scale, target_px, ink)

    # Filled vector silhouette (game-icons / tabler-filled)
    if for_mask:
        return body.replace("currentColor", "#FFFFFF")
    if force_outline:
        ratio = max(1.0, target_px / max(1.0, float(asset.view_w)))
        sw = max(4.0, (24.0 * stroke_scale) / ratio)
        clean = body.replace('fill="currentColor"', "").replace("currentColor", accent)
        return f'<g fill="none" stroke="{primary_fill}" stroke-width="{sw:.2f}" stroke-linejoin="round" stroke-linecap="round">{clean}</g>'
    return body.replace("currentColor", primary_fill)


@lru_cache(maxsize=512)
def _probe_asset_bbox(asset_id: str, render_kind: str, view_w: int, view_h: int, body: str) -> tuple[float, float, float, float]:
    """Render SVG asset cleanly to a probe buffer and measure exact visible pixel bounding box."""
    probe_body = (
        body.replace("{{GRAD_PRIMARY}}", "#111111")
        .replace("{{PRIMARY}}", "#111111")
        .replace("{{SECONDARY}}", "#444444")
        .replace("{{ACCENT}}", "#777777")
        .replace("{{HIGHLIGHT}}", "#111111")
        .replace("currentColor", "#111111")
    )
    svg = f'<svg xmlns="{SVG_NS}" viewBox="0 0 {view_w} {view_h}" color="#111111">{probe_body}</svg>'
    try:
        png = resvg_py.svg_to_bytes(svg_string=svg, width=192, height=192, shape_rendering="geometric_precision")
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            x0, y0, x1, y1 = bbox
            sx = view_w / 192.0
            sy = view_h / 192.0
            return (x0 * sx, y0 * sy, max(x0 * sx + 1.0, x1 * sx), max(y0 * sy + 1.0, y1 * sy))
    except Exception:
        pass
    return (0.0, 0.0, float(view_w), float(view_h))


def _place_asset_centered(
    asset: SymbolAsset,
    cx: float,
    cy: float,
    target_span: float,
    primary_fill: str,
    secondary: str,
    accent: str,
    highlight: str,
    stroke_scale: float = 1.0,
    force_outline: bool = False,
    for_mask: bool = False,
    rotation_deg: int = 0,
    opacity: float = 1.0,
) -> str:
    x0, y0, x1, y1 = _probe_asset_bbox(asset.asset_id, asset.render_kind, asset.view_w, asset.view_h, asset.body)
    bw = max(1.0, x1 - x0)
    bh = max(1.0, y1 - y0)
    bcx = (x0 + x1) / 2.0
    bcy = (y0 + y1) / 2.0
    scale = target_span / max(bw, bh)

    styled_body = _apply_asset_palette(
        asset,
        primary_fill=primary_fill,
        secondary=secondary,
        accent=accent,
        highlight=highlight,
        stroke_scale=stroke_scale,
        target_px=target_span,
        force_outline=force_outline,
        for_mask=for_mask,
    )
    rot_str = f" rotate({rotation_deg})" if rotation_deg else ""
    op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.99 else ""
    return (
        f'<g{op_attr} transform="translate({cx:.2f}, {cy:.2f}){rot_str} '
        f'scale({scale:.5f}) translate({-bcx:.2f}, {-bcy:.2f})">{styled_body}</g>'
    )


def _frame_plate_shape(frame_shape: str, fill: str, stroke: str = "none", stroke_w: int = 0, cx: float = 512.0, cy: float = 512.0, radius: float = 395.0) -> str:
    st_attrs = f'stroke="{stroke}" stroke-width="{stroke_w}"' if stroke != "none" and stroke_w > 0 else 'stroke="none"'
    if frame_shape == "squircle":
        side = radius * 1.94
        x0 = cx - side / 2.0
        rx = side * 0.24
        return f'<rect x="{x0:.1f}" y="{x0:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{rx:.1f}" fill="{fill}" {st_attrs}/>'
    if frame_shape == "hexagon":
        pts = _regular_polygon_pts(cx, cy, radius * 1.06, 6, -90)
        return f'<polygon points="{pts}" fill="{fill}" {st_attrs} stroke-linejoin="round"/>'
    if frame_shape == "diamond":
        pts = _regular_polygon_pts(cx, cy, radius * 1.08, 4, -90)
        return f'<polygon points="{pts}" fill="{fill}" {st_attrs} stroke-linejoin="round"/>'
    if frame_shape == "shield":
        r = radius * 1.05
        d = (
            f"M {cx:.1f} {cy - r:.1f} "
            f"L {cx + r * 0.86:.1f} {cy - r * 0.70:.1f} "
            f"V {cy + r * 0.16:.1f} "
            f"C {cx + r * 0.86:.1f} {cy + r * 0.65:.1f} {cx + r * 0.42:.1f} {cy + r * 0.88:.1f} {cx:.1f} {cy + r * 1.02:.1f} "
            f"C {cx - r * 0.42:.1f} {cy + r * 0.88:.1f} {cx - r * 0.86:.1f} {cy + r * 0.65:.1f} {cx - r * 0.86:.1f} {cy + r * 0.16:.1f} "
            f"V {cy - r * 0.70:.1f} Z"
        )
        return f'<path d="{d}" fill="{fill}" {st_attrs} stroke-linejoin="round"/>'
    # default circle
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="{fill}" {st_attrs}/>'


def _xml_escape(text: str) -> str:
    return (
        (text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def sanitize_custom_svg(raw_svg: str, fallback_palette: tuple[str, str, str]) -> str | None:
    """Validate and center an LLM-authored bespoke SVG into canonical 1024x1024 studio markup."""
    text = (raw_svg or "").strip()
    if "<svg" not in text.lower():
        return None
    m = re.search(r"<svg[\s\S]*?</svg>", text, re.IGNORECASE)
    if not m:
        return None
    svg_str = m.group(0)
    try:
        root = ET.fromstring(svg_str)
    except ET.ParseError:
        return None

    def _clean_elem(elem: ET.Element) -> ET.Element | None:
        tag = elem.tag.split("}", 1)[-1]
        if tag not in ALLOWED_SVG_TAGS:
            return None
        clean = ET.Element(tag)
        for k, v in elem.attrib.items():
            attr_name = k.split("}", 1)[-1]
            if attr_name.lower().startswith("on") or "javascript:" in v.lower() or "http" in v.lower():
                continue
            clean.set(attr_name, v)
        clean.text = elem.text
        for child in elem:
            c = _clean_elem(child)
            if c is not None:
                clean.append(c)
        return clean

    cleaned_root = _clean_elem(root)
    if cleaned_root is None:
        return None

    # Ensure root has valid viewBox and size
    vb = cleaned_root.get("viewBox", "0 0 1024 1024")
    parts = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", vb)]
    vx, vy, vw, vh = (parts[0], parts[1], parts[2], parts[3]) if len(parts) == 4 else (0.0, 0.0, 1024.0, 1024.0)
    cleaned_root.set("xmlns", SVG_NS)
    cleaned_root.set("viewBox", f"{vx} {vy} {vw} {vh}")
    cleaned_root.set("width", "1024")
    cleaned_root.set("height", "1024")

    normalized_str = ET.tostring(cleaned_root, encoding="unicode")
    try:
        probe_png = resvg_py.svg_to_bytes(svg_string=normalized_str, width=256, height=256)
        im = Image.open(io.BytesIO(probe_png)).convert("RGBA")
        bbox = im.getbbox()
        if not bbox:
            return None
        alpha = im.getchannel("A")
        non_zero = sum(1 for px in alpha.tobytes() if px > 32)
        if non_zero < 120:  # reject practically blank SVGs
            return None
        x0, y0, x1, y1 = bbox
        bw, bh = max(1.0, x1 - x0), max(1.0, y1 - y0)
        # Re-center cleanly to 1024x1024 with uniform optical scale (74% artboard span)
        scale = (256.0 * 0.74) / max(bw, bh)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        inner_nodes = "".join(ET.tostring(ch, encoding="unicode") for ch in cleaned_root)
        final_scale = scale * (vw / 256.0)
        vb_cx = vx + (bcx / 256.0) * vw
        vb_cy = vy + (bcy / 256.0) * vh
        # Map 256 space ratio properly into 1024 canvas
        norm_scale = (1024.0 * 0.74) / max((bw / 256.0) * vw, (bh / 256.0) * vh)
        return (
            f'<svg xmlns="{SVG_NS}" viewBox="0 0 1024 1024" width="1024" height="1024">'
            f'<g transform="translate(512.0, 512.0) scale({norm_scale:.5f}) translate({-vb_cx:.2f}, {-vb_cy:.2f})">'
            f"{inner_nodes}</g></svg>"
        )
    except Exception:
        return None


def derive_monochrome_svg(svg_markup: str, ink_hex: str) -> str:
    """Produce true single-color black/white print or knockout vector SVG cleanly preserving masks."""
    if not svg_markup:
        return ""
    ET.register_namespace("", SVG_NS)
    try:
        root = ET.fromstring(svg_markup)
    except ET.ParseError:
        return svg_markup

    knockout_fill = "#FFFFFF" if ink_hex.upper() != "#FFFFFF" else "#111827"

    def _recolor(elem: ET.Element, inside_mask: bool) -> None:
        tag = elem.tag.split("}", 1)[-1]
        now_mask = inside_mask or (tag in ("mask", "clipPath"))
        if tag == "stop":
            elem.set("stop-color", ink_hex)
        elif not now_mask:
            fill = elem.get("fill")
            if fill and fill.lower() not in ("none", "transparent") and not fill.startswith("url("):
                if fill.lower() in ("#ffffff", "#fff"):
                    elem.set("fill", knockout_fill)
                else:
                    elem.set("fill", ink_hex)
            stroke = elem.get("stroke")
            if stroke and stroke.lower() not in ("none", "transparent"):
                if stroke.lower() in ("#ffffff", "#fff") and elem.get("fill", "none").lower() == "none":
                    elem.set("stroke", knockout_fill if tag in ("line", "polyline") else ink_hex)
                else:
                    elem.set("stroke", ink_hex)
        for child in elem:
            _recolor(child, now_mask)

    _recolor(root, False)
    return ET.tostring(root, encoding="unicode")


def render_svg_to_png_image(svg_markup: str, out_size: int = 1024) -> Image.Image:
    png_bytes = resvg_py.svg_to_bytes(
        svg_string=svg_markup,
        width=out_size,
        height=out_size,
        shape_rendering="geometric_precision",
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def compute_logo_audit(icon_rgba: Image.Image, spec: dict[str, Any], svg_markup: str | None) -> dict[str, Any]:
    """Deterministic industry quality checks: WCAG contrast, 32px favicon legibility, vector primitives."""
    c1 = spec.get("primary_color", "#1A1917")
    c2 = spec.get("secondary_color", "#1D1D1F")
    c3 = spec.get("accent_color", "#C87046")

    light_bg = "#F8FAFC"
    dark_bg = "#0F172A"
    render_mode = spec.get("render_mode", "duotone")

    # On dark background, luminous mesh/outline/cutout primary or accent is evaluated
    wcag_light = wcag_contrast_ratio(c1, light_bg)
    best_dark = max(wcag_contrast_ratio(c1, dark_bg), wcag_contrast_ratio(c3, dark_bg))

    # 32x32 micro-scale legibility probe
    small = icon_rgba.resize((32, 32), Image.Resampling.LANCZOS)
    alpha_bytes = small.getchannel("A").tobytes()
    ink_ratio = sum(1 for a in alpha_bytes if a > 40) / 1024.0
    strong_ink = sum(1 for a in alpha_bytes if a > 175) / max(1, sum(1 for a in alpha_bytes if a > 25))
    # Ideal icon silhouette fills ~20% to ~68% of square canvas cleanly
    balance_score = 100.0 - min(55.0, abs(ink_ratio - 0.40) * 140.0)
    legibility_score = int(round(max(45.0, min(99.0, balance_score * 0.65 + strong_ink * 35.0))))

    vector_elements = 0
    if svg_markup:
        vector_elements = len(re.findall(r"<(?:path|circle|ellipse|rect|polygon|polyline|line)\b", svg_markup))

    return {
        "subject_locked": bool(spec.get("subject_locked", True)),
        "primary_subject": spec.get("archetype", "spark"),
        "secondary_subject": spec.get("secondary_subject"),
        "asset_id": spec.get("asset_id"),
        "wcag_light_contrast": wcag_light,
        "wcag_dark_contrast": best_dark,
        "wcag_light_grade": "AAA" if wcag_light >= 7.0 else ("AA" if wcag_light >= 4.5 else "AA-Large" if wcag_light >= 3.0 else "Low"),
        "wcag_dark_grade": "AAA" if best_dark >= 7.0 else ("AA" if best_dark >= 4.5 else "AA-Large" if best_dark >= 3.0 else "Low"),
        "favicon_legibility_score": legibility_score,
        "ink_coverage_pct": round(ink_ratio * 100.0, 1),
        "vector_elements": vector_elements,
        "is_true_vector": bool(svg_markup),
    }


def _resolve_asset(asset_id: str | None, fallback_query: str) -> SymbolAsset:
    if asset_id and asset_id in semantic_engine.assets:
        return semantic_engine.assets[asset_id]
    hits = semantic_engine.search_assets(fallback_query or "spark", limit=1)
    if hits:
        return hits[0][1]
    return next(iter(semantic_engine.assets.values()))


def compose_logo_svg_and_png(
    spec: dict[str, Any],
    brand_name: str,
    provider: str = "local_vector",
    out_size: int = 1024,
) -> tuple[Image.Image, str, dict[str, Any]]:
    """Build crisp multi-layer SVG logo honoring user subject, secondary companion, engine & refinements."""
    c1_hex = spec.get("primary_color", "#C87046")
    c2_hex = spec.get("secondary_color", "#1A1917")
    c3_hex = spec.get("accent_color", "#E58E9B")
    hl_hex = "#FFFFFF" if not _is_light_hex(c1_hex) else "#111827"

    render_mode = spec.get("render_mode", "duotone")
    frame_shape = spec.get("frame_shape", "none")
    if frame_shape == "none" and spec.get("has_frame"):
        frame_shape = "squircle"
    layout = spec.get("layout_variant", "focal")
    rotation_deg = int(spec.get("rotation_deg", 0))
    stroke_scale = float(spec.get("stroke_scale", 1.0))
    icon_scale = float(spec.get("icon_scale", 1.0))
    has_orbit = bool(spec.get("has_orbit", False))
    has_rays = bool(spec.get("has_rays", False))
    has_sparkles = bool(spec.get("has_sparkles", False))

    # 0. Check if Cloud LLM generated a valid custom bespoke SVG directly
    custom_svg = spec.get("custom_svg_body")
    if custom_svg:
        cleaned = sanitize_custom_svg(custom_svg, (c1_hex, c2_hex, c3_hex))
        if cleaned:
            png = render_svg_to_png_image(cleaned, out_size)
            audit = compute_logo_audit(png, spec, cleaned)
            return png, cleaned, {"svg_engine": "Cloud LLM Bespoke SVG Architect", "audit": audit}

    primary_asset = _resolve_asset(spec.get("asset_id"), spec.get("archetype", "spark"))
    sec_asset_id = spec.get("secondary_asset_id")
    secondary_asset = semantic_engine.assets.get(sec_asset_id) if sec_asset_id else None

    defs_parts: list[str] = [
        f'<linearGradient id="bfGradPrimary" x1="12%" y1="8%" x2="88%" y2="92%">'
        f'<stop offset="0%" stop-color="{c1_hex}"/><stop offset="100%" stop-color="{c3_hex}"/></linearGradient>',
        f'<linearGradient id="bfGradDeep" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{c1_hex}"/><stop offset="55%" stop-color="{c2_hex}"/><stop offset="100%" stop-color="{c3_hex}"/></linearGradient>',
        f'<radialGradient id="bfMeshGlow" cx="32%" cy="28%" r="78%">'
        f'<stop offset="0%" stop-color="{c3_hex}" stop-opacity="0.96"/>'
        f'<stop offset="52%" stop-color="{c1_hex}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{c2_hex}" stop-opacity="1"/></radialGradient>',
    ]
    layers: list[str] = []

    # 1. Optional atmospheric rays / orbital ring / precision sparkles
    if has_rays:
        ray_lines = []
        for i in range(20):
            ang = math.radians(i * 18.0)
            r0 = 408.0 if i % 2 == 0 else 422.0
            r1 = 468.0 if i % 2 == 0 else 452.0
            ray_lines.append(
                f'<line x1="{512 + r0 * math.cos(ang):.1f}" y1="{512 + r0 * math.sin(ang):.1f}" '
                f'x2="{512 + r1 * math.cos(ang):.1f}" y2="{512 + r1 * math.sin(ang):.1f}" '
                f'stroke="{c3_hex}" stroke-width="{max(4, int(9 * stroke_scale))}" stroke-linecap="round"/>'
            )
        layers.append(f'<g opacity="0.88">{"".join(ray_lines)}</g>')

    if has_orbit:
        w_orb = max(6, int(14 * stroke_scale))
        layers.append(
            f'<g opacity="0.9">'
            f'<circle cx="512" cy="512" r="446" fill="none" stroke="{c3_hex}" stroke-width="{w_orb}" stroke-dasharray="480 180" stroke-linecap="round" transform="rotate(-24 512 512)"/>'
            f'<circle cx="512" cy="512" r="446" fill="none" stroke="{c1_hex}" stroke-width="{max(4, w_orb - 4)}" stroke-dasharray="160 520" stroke-linecap="round" transform="rotate(140 512 512)"/>'
            f'<circle cx="888" cy="272" r="18" fill="{c3_hex}"/>'
            f'<circle cx="136" cy="752" r="14" fill="{c1_hex}"/>'
            f'</g>'
        )

    if has_sparkles:
        for sx_p, sy_p, sr in [(168, 196, 36), (866, 224, 28), (820, 846, 32)]:
            layers.append(f'<polygon points="{_star_polygon_pts(sx_p, sy_p, sr, sr * 0.28, 4, 0)}" fill="{c3_hex}" opacity="0.92"/>')

    # 2. Engine / Render Mode Dispatch
    if provider == "local_generative":
        # Luminous Gradient Mesh Squircle + Crisp High-Contrast Vector Subject Cutout
        plate_shape = frame_shape if frame_shape not in ("none", "") else "squircle"
        layers.append(_frame_plate_shape(plate_shape, fill="url(#bfMeshGlow)", stroke="#FFFFFF", stroke_w=6, radius=390.0))
        # Subtle glass sheen arc inside plate
        layers.append('<path d="M 176 310 C 280 156 744 156 848 310 C 700 228 324 228 176 310 Z" fill="#FFFFFF" opacity="0.24"/>')
        span = 520.0 * icon_scale
        if secondary_asset is not None:
            layers.append(
                _place_asset_centered(
                    secondary_asset, 636, 366, span * 0.62,
                    c3_hex, "#FFFFFF", c3_hex, c2_hex, stroke_scale=stroke_scale, opacity=0.68
                )
            )
            layers.append(
                _place_asset_centered(
                    primary_asset, 456, 566, span * 0.82,
                    "#FFFFFF", c3_hex, "#FFFFFF", c2_hex, stroke_scale=stroke_scale, rotation_deg=rotation_deg
                )
            )
        else:
            layers.append(
                _place_asset_centered(
                    primary_asset, 512, 512, span,
                    "#FFFFFF", c3_hex, "#FFFFFF", c2_hex, stroke_scale=stroke_scale, rotation_deg=rotation_deg
                )
            )

    elif provider == "local_abstract":
        # Kinetic Radial Geometric Shards + Crisp Faceted Octagon Medallion holding User Subject
        shard_group = []
        for i in range(8):
            ang1 = math.radians(i * 45.0)
            ang2 = math.radians(i * 45.0 + 27.0)
            r_in, r_out = 210.0, (462.0 if i % 2 == 0 else 396.0)
            pts = (
                f"{512 + r_in * math.cos(ang1):.1f},{512 + r_in * math.sin(ang1):.1f} "
                f"{512 + r_out * math.cos(ang1 + 0.08):.1f},{512 + r_out * math.sin(ang1 + 0.08):.1f} "
                f"{512 + r_out * 0.86 * math.cos(ang2):.1f},{512 + r_out * 0.86 * math.sin(ang2):.1f} "
                f"{512 + r_in * math.cos(ang2):.1f},{512 + r_in * math.sin(ang2):.1f}"
            )
            col = c1_hex if i % 2 == 0 else c3_hex
            shard_group.append(f'<polygon points="{pts}" fill="{col}" opacity="{0.92 if i % 2 == 0 else 0.78}"/>')
        layers.append(f'<g>{"".join(shard_group)}</g>')
        oct_pts = _regular_polygon_pts(512, 512, 312, 8, -22.5)
        layers.append(f'<polygon points="{oct_pts}" fill="{c2_hex}" stroke="#FFFFFF" stroke-width="18" stroke-linejoin="round"/>')
        fg_ink = "#FFFFFF" if not _is_light_hex(c2_hex) else c1_hex
        layers.append(
            _place_asset_centered(
                primary_asset, 512, 512, 360.0 * icon_scale,
                fg_ink, c3_hex, c3_hex, c2_hex, stroke_scale=stroke_scale, rotation_deg=rotation_deg
            )
        )

    elif render_mode == "cutout":
        # True SVG <mask> Negative-Space Badge Cutout — razor sharp vector perforation!
        badge = frame_shape if frame_shape not in ("none", "") else "squircle"
        span = 520.0 * icon_scale

        if primary_asset.render_kind == "bespoke":
            # Black punches out the solid plate; highlight notches become white so eye/ear cuts stay solid!
            raw_b = _place_asset_centered(
                primary_asset, 512, 512, span,
                "__CUT_BLACK__", "__CUT_BLACK__", "__CUT_BLACK__", "__KEEP_WHITE__",
                stroke_scale=stroke_scale * 1.15, for_mask=False, rotation_deg=rotation_deg
            )
            hl_mask_body = raw_b.replace("__CUT_BLACK__", "#000000").replace("__KEEP_WHITE__", "#FFFFFF")
        else:
            hl_mask_body = _place_asset_centered(
                primary_asset, 512, 512, span,
                "#000000", "#000000", "#000000", "#FFFFFF",
                stroke_scale=stroke_scale * 1.15, for_mask=False, rotation_deg=rotation_deg
            )

        if secondary_asset is not None:
            # Separate secondary mark top-right cleanly so cutout silhouettes never slice each other
            sec_raw = _place_asset_centered(
                secondary_asset, 668, 336, span * 0.44,
                "#000000", "#000000", "#000000", "#FFFFFF",
                stroke_scale=stroke_scale * 1.1, for_mask=False
            )
            hl_mask_body = _place_asset_centered(
                primary_asset, 456, 566, span * 0.80,
                "__CUT_BLACK__" if primary_asset.render_kind == "bespoke" else "#000000",
                "__CUT_BLACK__" if primary_asset.render_kind == "bespoke" else "#000000",
                "__CUT_BLACK__" if primary_asset.render_kind == "bespoke" else "#000000",
                "__KEEP_WHITE__" if primary_asset.render_kind == "bespoke" else "#FFFFFF",
                stroke_scale=stroke_scale * 1.15, for_mask=False, rotation_deg=rotation_deg
            )
            if primary_asset.render_kind == "bespoke":
                hl_mask_body = hl_mask_body.replace("__CUT_BLACK__", "#000000").replace("__KEEP_WHITE__", "#FFFFFF")
            hl_mask_body = f"{sec_raw}{hl_mask_body}"

        defs_parts.append(
            f'<mask id="bfMaskCutout">'
            f'<rect x="0" y="0" width="1024" height="1024" fill="#FFFFFF"/>'
            f'{hl_mask_body}'
            f'</mask>'
        )
        plate_svg = _frame_plate_shape(badge, fill="url(#bfGradPrimary)", stroke=c3_hex, stroke_w=14, radius=390.0)
        layers.append(f'<g mask="url(#bfMaskCutout)">{plate_svg}</g>')

    elif layout == "monogram_fusion":
        # Architectural Monogram Shield/Badge + Interlocked User Subject
        if frame_shape not in ("none", ""):
            layers.append(_frame_plate_shape(frame_shape, fill="none", stroke=c1_hex, stroke_w=max(10, int(24 * stroke_scale)), radius=402.0))
        else:
            layers.append(_frame_plate_shape("squircle", fill=f"{c1_hex}14", stroke=c1_hex, stroke_w=max(10, int(22 * stroke_scale)), radius=402.0))

        # Offset main subject cleanly slightly top-left while anchoring bold brand monogram medallion bottom-right
        layers.append(
            _place_asset_centered(
                primary_asset, 456, 464, 520.0 * icon_scale,
                "url(#bfGradPrimary)" if primary_asset.render_kind != "monoline" else c1_hex,
                c2_hex, c3_hex, hl_hex, stroke_scale=stroke_scale, rotation_deg=rotation_deg
            )
        )
        initial = _xml_escape((brand_name.strip()[:1] or "B").upper())
        tcol = "#111827" if _is_light_hex(c2_hex) else "#FFFFFF"
        layers.append(
            f'<g>'
            f'<circle cx="718" cy="718" r="134" fill="{c2_hex}" stroke="#FFFFFF" stroke-width="18"/>'
            f'<text x="718" y="758" text-anchor="middle" font-family="Georgia, Times New Roman, serif" '
            f'font-weight="700" font-size="138" fill="{tcol}">{initial}</text>'
            f'</g>'
        )

    else:
        # Signature Duotone / Precision Monoline Grid / Heritage Crest / Dual-Subject Composition
        sym_span = 660.0 * icon_scale
        if frame_shape not in ("none", ""):
            fill_col = f"{c1_hex}12" if render_mode != "outline" else "none"
            sw_frame = max(10, int(24 * stroke_scale))
            layers.append(_frame_plate_shape(frame_shape, fill=fill_col, stroke=c1_hex, stroke_w=sw_frame, radius=402.0))
            if render_mode == "outline" or frame_shape == "circle":
                # Hairline architectural construction ring
                layers.append(
                    f'<circle cx="512" cy="512" r="356" fill="none" stroke="{c3_hex}" '
                    f'stroke-width="4" stroke-dasharray="14 14" opacity="0.52"/>'
                )
            sym_span = 515.0 * icon_scale

        force_outline = render_mode == "outline"

        if secondary_asset is not None:
            # Dual-subject editorial composition (e.g., Cat nestled inside Moon or paired with Coffee)
            layers.append(
                _place_asset_centered(
                    secondary_asset, 566, 468, sym_span * 0.92,
                    c3_hex, c3_hex, c1_hex, "#FFFFFF",
                    stroke_scale=stroke_scale, force_outline=force_outline, opacity=0.88
                )
            )
            layers.append(
                _place_asset_centered(
                    primary_asset, 456, 558, sym_span * 0.72,
                    "url(#bfGradPrimary)" if not force_outline and primary_asset.render_kind != "monoline" else c1_hex,
                    c2_hex, c3_hex, hl_hex,
                    stroke_scale=stroke_scale * 1.05, force_outline=force_outline, rotation_deg=rotation_deg
                )
            )
        else:
            layers.append(
                _place_asset_centered(
                    primary_asset, 512, 512, sym_span,
                    "url(#bfGradPrimary)" if not force_outline and primary_asset.render_kind != "monoline" else c1_hex,
                    c2_hex, c3_hex, hl_hex,
                    stroke_scale=stroke_scale, force_outline=force_outline, rotation_deg=rotation_deg
                )
            )

    svg_markup = (
        f'<svg xmlns="{SVG_NS}" viewBox="0 0 1024 1024" width="1024" height="1024">'
        f'<defs>{"".join(defs_parts)}</defs>'
        f'{"".join(layers)}'
        f'</svg>'
    )
    png_img = render_svg_to_png_image(svg_markup, out_size=out_size)
    audit = compute_logo_audit(png_img, spec, svg_markup)
    return png_img, svg_markup, {"audit": audit}
