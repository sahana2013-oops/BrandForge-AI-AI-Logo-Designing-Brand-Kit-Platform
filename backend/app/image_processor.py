"""Stage 4: Rust-SVG + Pillow Processing — Flood-Fill Matting, VTracer Vectorization, Typography Lockups & Production Brand Kit."""

from __future__ import annotations

import base64
import io
import json
import zipfile
from collections import deque
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .config import ASSETS_DIR
from .vector_renderer import derive_monochrome_svg, render_svg_to_png_image

FONT_CANDIDATES: dict[str, list[str]] = {
    "sans": [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "bold": [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "display": [
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "serif": [
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "mono": [
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/lucon.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ],
}


def find_system_font(style: str = "sans") -> str | None:
    """Locate a reliable TrueType font file on the host OS."""
    for path in FONT_CANDIDATES.get(style, []) + FONT_CANDIDATES["sans"]:
        if Path(path).exists():
            return path
    return None


def _load_font(style: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = find_system_font(style)
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def extract_transparent_symbol(img: Image.Image, target_size: int = 1024) -> Image.Image:
    """Border flood-fill background segmentation + anti-aliased de-fringing + centered crop for AI diffusion outputs."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    pixels = rgba.load()

    corners = [pixels[0, 0], pixels[w - 1, 0], pixels[0, h - 1], pixels[w - 1, h - 1]]
    if any(c[3] < 200 for c in corners):
        bbox = rgba.getbbox()
        if bbox:
            cropped = rgba.crop(bbox)
            out = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
            inner = int(target_size * 0.78)
            cropped.thumbnail((inner, inner), Image.Resampling.LANCZOS)
            out.alpha_composite(cropped, ((target_size - cropped.width) // 2, (target_size - cropped.height) // 2))
            return out
        return rgba.resize((target_size, target_size), Image.Resampling.LANCZOS)

    avg_r = sum(c[0] for c in corners) // 4
    avg_g = sum(c[1] for c in corners) // 4
    avg_b = sum(c[2] for c in corners) // 4

    # Only knock out uniform near-white / studio-paper backdrops using BFS flood fill from borders
    if avg_r > 215 and avg_g > 215 and avg_b > 215:
        visited = bytearray(w * h)
        queue: deque[tuple[int, int]] = deque()
        for x in range(w):
            queue.append((x, 0))
            queue.append((x, h - 1))
        for y in range(1, h - 1):
            queue.append((0, y))
            queue.append((w - 1, y))

        while queue:
            cx, cy = queue.popleft()
            idx = cy * w + cx
            if visited[idx]:
                continue
            visited[idx] = 1
            r, g, b, a = pixels[cx, cy]
            dist = abs(r - avg_r) + abs(g - avg_g) + abs(b - avg_b)
            if dist < 38:
                pixels[cx, cy] = (r, g, b, 0)
                if cx > 0:
                    queue.append((cx - 1, cy))
                if cx + 1 < w:
                    queue.append((cx + 1, cy))
                if cy > 0:
                    queue.append((cx, cy - 1))
                if cy + 1 < h:
                    queue.append((cx, cy + 1))
            elif dist < 74:
                alpha = int(((dist - 38) / 36.0) * a)
                pixels[cx, cy] = (r, g, b, alpha)

    bbox = rgba.getbbox()
    if bbox:
        cropped = rgba.crop(bbox)
        out = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
        inner = int(target_size * 0.78)
        cropped.thumbnail((inner, inner), Image.Resampling.LANCZOS)
        out.alpha_composite(cropped, ((target_size - cropped.width) // 2, (target_size - cropped.height) // 2))
        return out
    return rgba.resize((target_size, target_size), Image.Resampling.LANCZOS)


def vectorize_rgba_to_svg(icon_rgba: Image.Image) -> str | None:
    """Trace cleaned AI diffusion raster logo into scalable cubic Bezier SVG paths using Rust vtracer."""
    try:
        import vtracer

        buf = io.BytesIO()
        icon_rgba.save(buf, format="PNG")
        cfg = vtracer.Config(
            clustering="color-cluster",
            hierarchical="stacked",
            mode="spline",
            filter_speckle=8,
            color_precision=5,
            layer_difference=18,
            max_colors=6,
            path_precision=2,
        )
        svg = vtracer.convert_bytes(buf.getvalue(), config=cfg, format="png")
        return svg if "<svg" in svg.lower() else None
    except Exception:
        return None


def save_concept_assets(
    project_id: str, concept_id: str, icon_rgba: Image.Image
) -> tuple[str, str, str]:
    """Save icon-only transparent PNG plus light and dark preview PNGs."""
    folder = ASSETS_DIR / project_id
    folder.mkdir(parents=True, exist_ok=True)

    icon_file = f"{concept_id}_icon.png"
    light_file = f"{concept_id}_light.png"
    dark_file = f"{concept_id}_dark.png"

    icon_path = folder / icon_file
    light_path = folder / light_file
    dark_path = folder / dark_file

    icon_rgba.save(icon_path, format="PNG")

    preview_size = 640
    icon_scaled = icon_rgba.resize((460, 460), Image.Resampling.LANCZOS)

    light_bg = Image.new("RGBA", (preview_size, preview_size), (248, 250, 252, 255))
    light_bg.alpha_composite(icon_scaled, (90, 90))
    light_bg.convert("RGB").save(light_path, format="PNG", optimize=True)

    dark_bg = Image.new("RGBA", (preview_size, preview_size), (15, 23, 42, 255))
    dark_bg.alpha_composite(icon_scaled, (90, 90))
    dark_bg.convert("RGB").save(dark_path, format="PNG", optimize=True)

    return (
        f"{project_id}/{icon_file}",
        f"{project_id}/{light_file}",
        f"{project_id}/{dark_file}",
    )


def _draw_spaced_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    letter_spacing: int,
    anchor_center: bool = False,
) -> tuple[float, float]:
    """Draw text with custom letter-spacing and return (width, height)."""
    if not text:
        return 0.0, 0.0
    char_widths = []
    max_h = 0
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=font)
        char_widths.append(max(1, bbox[2] - bbox[0]))
        max_h = max(max_h, bbox[3] - bbox[1])

    total_w = sum(char_widths) + letter_spacing * max(0, len(text) - 1)
    x = pos[0] - (total_w / 2.0 if anchor_center else 0.0)
    y = pos[1] - (max_h / 2.0 if anchor_center else 0.0)

    for idx, ch in enumerate(text):
        draw.text((x, y), ch, font=font, fill=fill)
        x += char_widths[idx] + letter_spacing
    return float(total_w), float(max_h)


def _load_concept_symbol_at_size(concept: dict[str, Any], target_px: int) -> Image.Image:
    svg_markup = concept.get("svg_markup")
    if svg_markup and "<svg" in svg_markup:
        try:
            return render_svg_to_png_image(svg_markup, out_size=max(64, min(2048, target_px)))
        except Exception:
            pass
    icon_full_path = ASSETS_DIR / concept["icon_path"]
    return Image.open(icon_full_path).convert("RGBA").resize((target_px, target_px), Image.Resampling.LANCZOS)


def compose_lockup_png(
    concept: dict[str, Any],
    variant: str,
    background: str,
    brand_name: str,
    tagline: str,
    font_family: str,
    font_size: int,
    letter_spacing: int,
    text_color: str | None,
    size: int = 1024,
) -> bytes:
    """Compose a native-SVG rasterized lockup PNG (icon-only, horizontal, or stacked)."""
    if background == "transparent":
        bg_rgba = (0, 0, 0, 0)
        default_text = (15, 23, 42, 255)
    elif background == "dark":
        bg_rgba = (11, 17, 32, 255)
        default_text = (248, 250, 252, 255)
    elif background == "brand":
        r, g, b = _hex_to_rgb(concept["primary_color"])
        bg_rgba = (r, g, b, 255)
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        default_text = (15, 23, 42, 255) if luminance > 165 else (255, 255, 255, 255)
    else:
        bg_rgba = (248, 250, 252, 255)
        default_text = (15, 23, 42, 255)

    if text_color and text_color.startswith("#") and len(text_color) in (4, 7):
        tr, tg, tb = _hex_to_rgb(text_color)
        txt_rgba = (tr, tg, tb, 255)
    else:
        txt_rgba = default_text

    sub_rgba = (txt_rgba[0], txt_rgba[1], txt_rgba[2], 185)
    scale = size / 1024.0

    if variant == "icon_only":
        canvas = Image.new("RGBA", (size, size), bg_rgba)
        pad = int(size * 0.10)
        sym = _load_concept_symbol_at_size(concept, size - pad * 2)
        canvas.alpha_composite(sym, (pad, pad))
    elif variant == "horizontal":
        w = int(size * 1.65)
        h = int(size * 0.75)
        canvas = Image.new("RGBA", (w, h), bg_rgba)
        draw = ImageDraw.Draw(canvas, "RGBA")

        sym_size = int(h * 0.56)
        sym = _load_concept_symbol_at_size(concept, sym_size)

        main_font = _load_font(font_family, max(16, int(font_size * scale)))
        tag_font = _load_font("sans", max(12, int(font_size * 0.34 * scale)))
        spaced = int(letter_spacing * scale)

        tmp_w, tmp_h = _draw_spaced_text(
            ImageDraw.Draw(Image.new("RGBA", (10, 10))),
            (0, 0), brand_name, main_font, txt_rgba, spaced,
        )
        gap = int(56 * scale)
        group_w = sym_size + gap + tmp_w
        start_x = max(int(48 * scale), int((w - group_w) / 2))
        sym_y = int((h - sym_size) / 2)
        canvas.alpha_composite(sym, (start_x, sym_y))

        text_x = start_x + sym_size + gap
        if tagline.strip():
            text_y = int(h / 2 - tmp_h * 0.72)
            _draw_spaced_text(draw, (text_x, text_y), brand_name, main_font, txt_rgba, spaced)
            _draw_spaced_text(
                draw, (text_x + 2, text_y + tmp_h + int(22 * scale)),
                tagline.strip(), tag_font, sub_rgba, max(1, spaced // 2),
            )
        else:
            text_y = int((h - tmp_h) / 2 - 4 * scale)
            _draw_spaced_text(draw, (text_x, text_y), brand_name, main_font, txt_rgba, spaced)
    else:  # stacked
        canvas = Image.new("RGBA", (size, size), bg_rgba)
        draw = ImageDraw.Draw(canvas, "RGBA")
        sym_size = int(size * 0.44)
        sym = _load_concept_symbol_at_size(concept, sym_size)
        canvas.alpha_composite(sym, ((size - sym_size) // 2, int(size * 0.14)))

        main_font = _load_font(font_family, max(16, int(font_size * scale)))
        tag_font = _load_font("sans", max(12, int(font_size * 0.32 * scale)))
        spaced = int(letter_spacing * scale)

        _, th = _draw_spaced_text(
            draw, (size / 2.0, size * 0.70), brand_name, main_font, txt_rgba, spaced, anchor_center=True,
        )
        if tagline.strip():
            _draw_spaced_text(
                draw, (size / 2.0, size * 0.70 + th * 0.85 + 24 * scale),
                tagline.strip(), tag_font, sub_rgba, max(1, spaced // 2), anchor_center=True,
            )

    out = io.BytesIO()
    if background == "transparent":
        canvas.save(out, format="PNG")
    else:
        canvas.convert("RGB").save(out, format="PNG", optimize=True)
    return out.getvalue()


def _compose_squircle_app_icon(concept: dict[str, Any], size: int = 1024) -> bytes:
    """Render production iOS/macOS squircle app icon PNG."""
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.225), fill=255)
    tile = Image.new("RGBA", (size, size), (250, 249, 246, 255))
    sym = _load_concept_symbol_at_size(concept, int(size * 0.72))
    tile.alpha_composite(sym, (int(size * 0.14), int(size * 0.14)))
    out_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out_img.paste(tile, (0, 0), mask)
    buf = io.BytesIO()
    out_img.save(buf, format="PNG")
    return buf.getvalue()


def _render_brand_book_html(
    project: dict[str, Any], concept: dict[str, Any], brand_name: str, tagline: str, icon_b64: str
) -> str:
    audit = concept.get("model_info", {}).get("audit", {})
    colors = [
        ("Primary Ink", concept["primary_color"]),
        ("Secondary Ink", concept["secondary_color"]),
        ("Accent Ink", concept["accent_color"]),
    ]
    swatches_html = "".join(
        f'<div class="swatch"><div class="chip" style="background:{hx}"></div>'
        f'<div><b>{lbl}</b><br/><code>{hx}</code></div></div>'
        for lbl, hx in colors
    )
    svg_block = concept.get("svg_markup") or f'<img src="data:image/png;base64,{icon_b64}" width="180" height="180"/>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<title>{brand_name} — Brand Identity Guidelines</title>
<style>
  body{{font-family:Inter,-apple-system,sans-serif;background:#F7F6F2;color:#1A1917;margin:0;padding:48px}}
  .page{{max-width:940px;margin:auto;background:#FCFBF8;border:1px solid #DDD8CE;padding:48px;border-radius:8px}}
  h1{{font-family:Georgia,serif;font-size:40px;margin:0 0 8px}}
  .mono{{font-family:monospace;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#6E675F}}
  .stage{{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:32px 0}}
  .box{{border:1px solid #E5E0D6;border-radius:6px;padding:32px;display:flex;align-items:center;justify-content:center}}
  .box.dark{{background:#0F172A;color:#F8FAFC}}
  .box svg{{width:180px;height:180px}}
  .swatches{{display:flex;gap:20px;margin:20px 0}}
  .swatch{{display:flex;align-items:center;gap:12px;border:1px solid #E5E0D6;padding:12px 16px;border-radius:4px}}
  .chip{{width:28px;height:28px;border-radius:3px}}
</style></head>
<body><div class="page">
  <div class="mono">BRANDFORGE AI · BRAND IDENTITY SPECIFICATION</div>
  <h1>{brand_name}</h1>
  <p>{tagline or concept.get('rationale', '')}</p>
  <div class="stage">
    <div class="box">{svg_block}</div>
    <div class="box dark"><img src="data:image/png;base64,{icon_b64}" width="180" height="180"/></div>
  </div>
  <div class="mono">COLOR SPECIFICATION</div>
  <div class="swatches">{swatches_html}</div>
  <div class="mono">DESIGN AUDIT TELEMETRY</div>
  <p>Subject: <b>{concept.get('archetype')}</b> · Direction: <b>{concept.get('direction_type')}</b> ·
     WCAG Light: <b>{audit.get('wcag_light_contrast', '—')}:1 ({audit.get('wcag_light_grade', '—')})</b> ·
     32px Favicon Legibility: <b>{audit.get('favicon_legibility_score', '—')}/100</b></p>
</div></body></html>"""


def build_brand_kit_zip(
    project: dict[str, Any], concept: dict[str, Any], brand_name: str, tagline: str
) -> bytes:
    """Package production PNGs, monochrome/color SVGs, squircle, favicon, Brand Book HTML & JSON."""
    buf = io.BytesIO()
    typo = concept.get("typography_style", "sans")
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        icon_1024 = compose_lockup_png(
            concept, "icon_only", "transparent", brand_name, tagline, typo, 72, 2, None, 1024
        )
        icon_2048 = compose_lockup_png(
            concept, "icon_only", "transparent", brand_name, tagline, typo, 72, 2, None, 2048
        )
        light_bytes = compose_lockup_png(
            concept, "horizontal", "light", brand_name, tagline, typo, 72, 2, None, 1024
        )
        dark_bytes = compose_lockup_png(
            concept, "horizontal", "dark", brand_name, tagline, typo, 72, 2, None, 1024
        )
        stacked_bytes = compose_lockup_png(
            concept, "stacked", "light", brand_name, tagline, typo, 68, 2, None, 1024
        )
        squircle_bytes = _compose_squircle_app_icon(concept, 1024)
        fav_img = Image.open(io.BytesIO(icon_1024)).resize((64, 64), Image.Resampling.LANCZOS)
        fav_buf = io.BytesIO()
        fav_img.save(fav_buf, format="PNG")

        zf.writestr("01_icon_transparent_1024.png", icon_1024)
        zf.writestr("02_lockup_horizontal_light.png", light_bytes)
        zf.writestr("03_lockup_horizontal_dark.png", dark_bytes)
        zf.writestr("04_lockup_stacked_light.png", stacked_bytes)

        svg_color = concept.get("svg_markup")
        if svg_color:
            zf.writestr("05_symbol_vector.svg", svg_color)
            zf.writestr("06_symbol_monochrome_black.svg", derive_monochrome_svg(svg_color, "#111827"))
            zf.writestr("07_symbol_monochrome_white.svg", derive_monochrome_svg(svg_color, "#FFFFFF"))

        zf.writestr("08_app_icon_squircle_1024.png", squircle_bytes)
        zf.writestr("09_favicon_64.png", fav_buf.getvalue())
        zf.writestr("10_icon_transparent_2048.png", icon_2048)

        icon_b64 = base64.b64encode(icon_1024).decode("ascii")
        zf.writestr("brand_book.html", _render_brand_book_html(project, concept, brand_name, tagline, icon_b64))

        spec_doc = {
            "brand_name": brand_name,
            "tagline": tagline,
            "business_type": project["business_type"],
            "target_audience": project["target_audience"],
            "visual_style": project["visual_style"],
            "concept_title": concept["title"],
            "direction_type": concept["direction_type"],
            "subject": concept["archetype"],
            "version": concept["version"],
            "colors": {
                "primary": concept["primary_color"],
                "secondary": concept["secondary_color"],
                "accent": concept["accent_color"],
            },
            "image_prompt": concept["image_prompt"],
            "model_info": concept["model_info"],
        }
        zf.writestr("brand_guidelines.json", json.dumps(spec_doc, indent=2))

    return buf.getvalue()
