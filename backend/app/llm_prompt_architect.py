"""Stage A: Language Model — Open-Vocabulary Semantic Brief Architect, LLM Bespoke SVG Planner & Refinement Engine."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from .bespoke_svgs import BESPOKE_MARKS
from .config import LOCAL_PROVIDERS, settings
from .schemas import BrandBriefRequest
from .semantic_engine import SymbolAsset, semantic_engine

# Classic archetype set retained for API/backwards reference while supporting all 9,300+ subjects
ARCHETYPES = sorted({m["subject"] for m in BESPOKE_MARKS.values()} | {
    "rocket", "bolt", "globe", "cube", "diamond", "heart", "sun", "moon", "book",
    "music", "camera", "house", "medical", "wings", "cup", "leaf", "lotus", "circuit",
    "shield", "crown", "flame", "mountain", "compass", "wave", "infinity", "prism",
    "spark", "monogram", "cat", "dog", "fox", "owl", "wolf", "lion", "coffee", "brain", "butterfly",
})

COLOR_NAME_MAP = {
    "emerald": "#10B981", "green": "#16A34A", "mint": "#2DD4BF", "teal": "#0D9488",
    "cyan": "#06B6D4", "sky": "#0EA5E9", "blue": "#0071E3", "navy": "#1E3A8A",
    "indigo": "#4F46E5", "purple": "#7C3AED", "violet": "#8B5CF6", "pink": "#EC4899",
    "coral": "#F43F5E", "rose": "#E11D48", "red": "#DC2626", "crimson": "#BE123C",
    "orange": "#EA580C", "terracotta": "#C87046", "amber": "#D97706", "gold": "#CA8A04",
    "yellow": "#EAB308", "black": "#111827", "charcoal": "#1E293B", "slate": "#475569",
    "silver": "#94A3B8", "white": "#F8FAFC",
}

VISUAL_STYLE_PROFILES = {
    "minimalist": {
        "complexity": "minimal",
        "shape_style": "sharp",
        "typography_style": "sans",
        "default_frame": "none",
        "prompt_flavor": "ultra-clean minimalist flat vector brand logo, crisp negative space, pure geometric balance",
    },
    "geometric": {
        "complexity": "balanced",
        "shape_style": "sharp",
        "typography_style": "display",
        "default_frame": "hexagon",
        "prompt_flavor": "precision faceted geometric vector logo, golden-ratio polygons, sharp architectural symmetry",
    },
    "futuristic": {
        "complexity": "balanced",
        "shape_style": "tech",
        "typography_style": "mono",
        "default_frame": "circle",
        "prompt_flavor": "futuristic tech brand emblem, angular chamfered lines, orbital rings, cyber precision",
    },
    "luxury": {
        "complexity": "detailed",
        "shape_style": "emblem",
        "typography_style": "serif",
        "default_frame": "circle",
        "prompt_flavor": "refined luxury brand crest, fine metallic hairline rings, symmetrical high-fashion poise",
    },
    "playful": {
        "complexity": "balanced",
        "shape_style": "rounded",
        "typography_style": "bold",
        "default_frame": "squircle",
        "prompt_flavor": "energetic playful modern brand mascot icon, smooth rounded silhouettes, expressive friendly form",
    },
    "vintage emblem": {
        "complexity": "detailed",
        "shape_style": "stamp",
        "typography_style": "serif",
        "default_frame": "circle",
        "prompt_flavor": "classic heritage stamp badge logo, double notched seal ring, timeless craft emblem",
    },
}

# 6 genuinely distinct architectural brand directions
CONCEPT_COMPOSITIONS = [
    {
        "direction_type": "Signature Studio Mark",
        "title_suffix": "Signature Mark",
        "layout_variant": "focal",
        "render_mode": "duotone",
        "frame_shape": "none",
        "prefer_kind": "bespoke",
        "has_orbit": False,
        "has_rays": False,
        "has_sparkles": False,
        "rotation_deg": 0,
    },
    {
        "direction_type": "Negative-Space Cutout",
        "title_suffix": "Cutout Seal",
        "layout_variant": "negative_cutout",
        "render_mode": "cutout",
        "frame_shape": "squircle",
        "prefer_kind": "filled",
        "has_orbit": False,
        "has_rays": False,
        "has_sparkles": False,
        "rotation_deg": 0,
    },
    {
        "direction_type": "Monogram & Motif Fusion",
        "title_suffix": "Monogram Crest",
        "layout_variant": "monogram_fusion",
        "render_mode": "duotone",
        "frame_shape": "shield",
        "prefer_kind": "bespoke",
        "has_orbit": False,
        "has_rays": False,
        "has_sparkles": False,
        "rotation_deg": 0,
    },
    {
        "direction_type": "Precision Monoline Grid",
        "title_suffix": "Monoline Grid",
        "layout_variant": "line_art",
        "render_mode": "outline",
        "frame_shape": "circle",
        "prefer_kind": "monoline",
        "has_orbit": False,
        "has_rays": False,
        "has_sparkles": False,
        "rotation_deg": 0,
    },
    {
        "direction_type": "Dynamic Orbital Emblem",
        "title_suffix": "Orbital Emblem",
        "layout_variant": "orbital_crest",
        "render_mode": "duotone",
        "frame_shape": "hexagon",
        "prefer_kind": "filled",
        "has_orbit": True,
        "has_rays": False,
        "has_sparkles": True,
        "rotation_deg": -8,
    },
    {
        "direction_type": "Heritage Notched Stamp",
        "title_suffix": "Heritage Stamp",
        "layout_variant": "diamond_stamp",
        "render_mode": "cutout",
        "frame_shape": "diamond",
        "prefer_kind": "filled",
        "has_orbit": False,
        "has_rays": True,
        "has_sparkles": False,
        "rotation_deg": 0,
    },
]


def _style_profile(visual_style: str) -> dict[str, str]:
    key = (visual_style or "").lower().strip()
    if key in VISUAL_STYLE_PROFILES:
        return VISUAL_STYLE_PROFILES[key]
    for name, prof in VISUAL_STYLE_PROFILES.items():
        if name in key or key in name:
            return prof
    return VISUAL_STYLE_PROFILES["minimalist"]


def _ordered_compositions(logo_category: str, style_hints: dict[str, bool]) -> list[dict[str, Any]]:
    comps = [dict(c) for c in CONCEPT_COMPOSITIONS]
    cat = (logo_category or "auto").lower().strip()
    if cat == "cutout" or style_hints.get("cutout"):
        comps.sort(key=lambda c: 0 if c["render_mode"] == "cutout" else 1)
    elif cat == "monoline" or style_hints.get("monoline"):
        comps.sort(key=lambda c: 0 if c["render_mode"] == "outline" else 1)
    elif cat == "monogram":
        comps.sort(key=lambda c: 0 if c["layout_variant"] == "monogram_fusion" else 1)
    return comps


def _pick_asset_for_direction(
    candidates: list[SymbolAsset],
    prefer_kind: str,
    used_ids: set[str],
    fallback_idx: int,
) -> SymbolAsset:
    """Pick the strongest distinct candidate matching the direction's vector kind (filled vs monoline vs bespoke)."""
    if not candidates:
        return semantic_engine.search_assets("spark", limit=1)[0][1]

    # Prefer unused candidate matching exact render_kind (e.g., lucide:cat for monoline, game-icons:cat for cutout)
    for asset in candidates:
        if asset.asset_id not in used_ids and asset.render_kind == prefer_kind:
            return asset

    # For monoline/outline direction, still prefer unused monoline before falling back to outlined bespoke
    if prefer_kind == "monoline":
        for asset in candidates:
            if asset.render_kind == "monoline":
                return asset

    # For filled cutout direction, strictly avoid skinny monoline if a solid filled/bespoke candidate exists!
    if prefer_kind == "filled":
        for asset in candidates:
            if asset.asset_id not in used_ids and asset.render_kind in ("filled", "bespoke"):
                return asset
        for asset in candidates:
            if asset.render_kind in ("filled", "bespoke"):
                return asset

    for asset in candidates:
        if asset.asset_id not in used_ids:
            return asset

    return candidates[fallback_idx % len(candidates)]


def _build_local_concepts(brief: BrandBriefRequest, provider: str) -> tuple[list[dict[str, Any]], dict]:
    decomp = semantic_engine.decompose_brief(
        optional_symbols=brief.optional_symbols,
        business_type=brief.business_type,
        brand_name=brief.brand_name,
        target_audience=brief.target_audience,
        visual_style=brief.visual_style,
    )
    candidates: list[SymbolAsset] = decomp["primary_candidates"]
    sec_candidates: list[SymbolAsset] = decomp["secondary_candidates"]
    primary_subject: str = decomp["primary_subject"]
    secondary_subject: str | None = decomp["secondary_subject"]
    explicit_locked: bool = decomp["explicit_locked"]

    profile = _style_profile(brief.visual_style)
    comps = _ordered_compositions(getattr(brief, "logo_category", "auto"), decomp["style_hints"])

    p_colors = brief.color_palette
    primary = p_colors[0]
    secondary = p_colors[1] if len(p_colors) > 1 else "#1D1D1F"
    accent = p_colors[2] if len(p_colors) > 2 else "#38BDF8"
    style_low = brief.visual_style.lower()

    # Keep only tightly aligned candidates when user explicitly asked for a specific subject (e.g., "cat")
    # so Concept 1..6 ALL depict a real cat rather than wandering off to unrelated items.
    if explicit_locked:
        subject_locked = [
            a for a in candidates
            if primary_subject in a.canonical_name.split("-") or primary_subject in a.keywords
        ]
        if subject_locked:
            candidates = subject_locked

    used_asset_ids: set[str] = set()
    concepts: list[dict[str, Any]] = []

    for idx in range(brief.num_concepts):
        comp = comps[idx % len(comps)]
        asset = _pick_asset_for_direction(candidates, comp["prefer_kind"], used_asset_ids, idx)
        used_asset_ids.add(asset.asset_id)

        sec_asset: SymbolAsset | None = None
        if sec_candidates and idx in (0, 1, 4):
            sec_asset = sec_candidates[idx % len(sec_candidates)]

        # Palette role permutations per concept
        if idx == 0:
            c1, c2, c3 = primary, secondary, accent
        elif idx == 1:
            c1, c2, c3 = secondary, primary, accent
        elif idx == 2:
            c1, c2, c3 = primary, accent, secondary
        else:
            c1, c2, c3 = accent, secondary, primary

        frame_shape = comp["frame_shape"]
        render_mode = comp["render_mode"]
        has_orbit = comp["has_orbit"] or ("futur" in style_low and idx in (0, 4))
        has_rays = comp["has_rays"] or ("vintage" in style_low and idx == 1)
        has_sparkles = comp["has_sparkles"] or ("playful" in style_low and idx == 2)

        # In Concept 4 (Monoline Grid), keep render_mode="outline" only when using a filled/bespoke asset;
        # monoline assets natively render as crisp uniform strokes!
        if asset.render_kind == "monoline" and render_mode == "cutout":
            render_mode = "duotone"

        if "minimal" in style_low and idx == 0 and getattr(brief, "logo_category", "auto") == "auto":
            frame_shape = "none"
            has_orbit = False
            has_rays = False
        elif "geom" in style_low and frame_shape in ("none", "circle") and idx > 0:
            frame_shape = "hexagon" if idx % 2 == 1 else "diamond"
        elif "vintage" in style_low and idx == 0:
            frame_shape = "circle"
            has_rays = True

        req_desc = brief.optional_symbols.strip() or primary_subject
        pair_desc = f" paired with '{secondary_subject}' ({sec_asset.asset_id})" if sec_asset else ""
        engine_hint = (
            "luminous layered gradient mesh squircle plate with high-contrast vector knockout"
            if provider == "local_generative"
            else "kinetic angular radial facets & octagonal heraldic medallion"
            if provider == "local_abstract"
            else f"scalable SVG geometry ({render_mode}, frame={frame_shape}, source={asset.asset_id})"
        )

        image_prompt = (
            f"Minimalist flat vector brand logo mark depicting '{req_desc}' "
            f"(primary subject: {primary_subject}{pair_desc}) for '{brief.brand_name}', "
            f"a {brief.business_type} brand targeting {brief.target_audience}. "
            f"Style: {brief.visual_style} ({profile['prompt_flavor']}), direction: {comp['direction_type']}, "
            f"{engine_hint}. Palette: primary {c1}, secondary {c2}, accent {c3}. "
            f"Isolated centered emblem on pure #FFFFFF white backdrop, NO text, NO mockups."
        )
        negative_prompt = (
            "photorealistic, 3d mockup, paper texture, cluttered scenery, watermark, blurry, "
            "random gibberish letters, multiple unrelated icons"
        )
        rationale = (
            f"{brief.visual_style} {comp['direction_type']} ({render_mode}) depicting {primary_subject}"
            f"{f' + {secondary_subject}' if sec_asset else ''} in {c1}/{c3}, engineered for {brief.business_type}."
        )

        concepts.append(
            {
                "title": f"{brief.brand_name} — {comp['title_suffix']}",
                "direction_type": comp["direction_type"],
                "rationale": rationale,
                "archetype": primary_subject if explicit_locked else asset.canonical_name,
                "asset_id": asset.asset_id,
                "secondary_subject": sec_asset.canonical_name if sec_asset else None,
                "secondary_asset_id": sec_asset.asset_id if sec_asset else None,
                "subject_locked": explicit_locked,
                "primary_color": c1,
                "secondary_color": c2,
                "accent_color": c3,
                "image_prompt": image_prompt,
                "negative_prompt": negative_prompt,
                "typography_style": profile["typography_style"],
                "complexity": profile["complexity"],
                "shape_style": profile["shape_style"],
                "visual_style": brief.visual_style,
                "layout_variant": comp["layout_variant"],
                "render_mode": render_mode,
                "frame_shape": frame_shape,
                "has_frame": frame_shape != "none",
                "has_orbit": has_orbit,
                "has_rays": has_rays,
                "has_sparkles": has_sparkles,
                "rotation_deg": comp["rotation_deg"],
                "stroke_scale": 1.0,
                "icon_scale": 1.0,
            }
        )

    llm_name = (
        "Compound Semantic Aesthetic Architect"
        if provider == "local_generative"
        else "Compound Semantic Geometric Architect"
        if provider == "local_abstract"
        else "Open-Vocabulary Compound Semantic Architect"
    )
    return concepts, {"llm_provider": provider, "llm_model": llm_name}


def _extract_json_array(text: str) -> list[dict[str, Any]]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    start = text.find("[")
    end = text.rfind("]")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    data = json.loads(text)
    if isinstance(data, dict) and "concepts" in data:
        data = data["concepts"]
    if not isinstance(data, list):
        raise ValueError("LLM did not return a JSON array of concepts")
    return data


def _extract_json_obj(text: str) -> dict[str, Any]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("LLM did not return a JSON object")
    return data


def _sanitize_concept_spec(raw: dict[str, Any], fallback: dict[str, Any]) -> dict[str, Any]:
    # Open-vocabulary subject mapping: resolve ANY subject LLM chose into a real vector asset!
    raw_subject = str(raw.get("subject") or raw.get("archetype") or fallback["archetype"]).lower().strip()
    asset_id = fallback.get("asset_id")
    archetype = fallback["archetype"]
    if raw_subject:
        hits = semantic_engine.search_assets(raw_subject, limit=3)
        if hits:
            asset_id = hits[0][1].asset_id
            archetype = raw_subject

    sec_subj = raw.get("secondary_subject") or fallback.get("secondary_subject")
    sec_asset_id = fallback.get("secondary_asset_id")
    if sec_subj and isinstance(sec_subj, str):
        sec_hits = semantic_engine.search_assets(sec_subj, limit=1)
        if sec_hits:
            sec_asset_id = sec_hits[0][1].asset_id
            sec_subj = sec_hits[0][1].canonical_name
        else:
            sec_subj = None

    def _valid_hex(val: Any, default: str) -> str:
        s = str(val or "").strip()
        return s.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", s) else default

    typo = str(raw.get("typography_style", fallback["typography_style"])).lower()
    if typo not in {"sans", "display", "serif", "mono", "bold"}:
        typo = fallback["typography_style"]

    complexity = str(raw.get("complexity", fallback["complexity"])).lower()
    if complexity not in {"minimal", "balanced", "detailed"}:
        complexity = fallback["complexity"]

    shape_style = str(raw.get("shape_style", fallback["shape_style"])).lower()
    if shape_style not in {"sharp", "rounded", "tech", "emblem", "stamp"}:
        shape_style = fallback["shape_style"]

    render_mode = str(raw.get("render_mode", fallback["render_mode"])).lower()
    if render_mode not in {"solid", "duotone", "outline", "cutout"}:
        render_mode = fallback["render_mode"]

    frame_shape = str(raw.get("frame_shape", fallback["frame_shape"])).lower()
    if frame_shape not in {"none", "circle", "squircle", "hexagon", "diamond", "shield"}:
        frame_shape = fallback["frame_shape"]

    custom_svg = raw.get("custom_svg_body") or raw.get("custom_svg")
    if not isinstance(custom_svg, str) or "<svg" not in custom_svg.lower():
        custom_svg = None

    return {
        "title": str(raw.get("title") or fallback["title"])[:80],
        "direction_type": str(raw.get("direction_type") or fallback["direction_type"])[:50],
        "rationale": str(raw.get("rationale") or fallback["rationale"])[:300],
        "archetype": archetype,
        "asset_id": asset_id,
        "secondary_subject": sec_subj,
        "secondary_asset_id": sec_asset_id,
        "subject_locked": bool(fallback.get("subject_locked", True)),
        "custom_svg_body": custom_svg,
        "primary_color": _valid_hex(raw.get("primary_color"), fallback["primary_color"]),
        "secondary_color": _valid_hex(raw.get("secondary_color"), fallback["secondary_color"]),
        "accent_color": _valid_hex(raw.get("accent_color"), fallback["accent_color"]),
        "image_prompt": str(raw.get("image_prompt") or fallback["image_prompt"])[:750],
        "negative_prompt": str(raw.get("negative_prompt") or fallback["negative_prompt"])[:350],
        "typography_style": typo,
        "complexity": complexity,
        "shape_style": shape_style,
        "visual_style": str(raw.get("visual_style") or fallback["visual_style"]),
        "layout_variant": str(raw.get("layout_variant") or fallback["layout_variant"]),
        "render_mode": render_mode,
        "frame_shape": frame_shape,
        "has_frame": frame_shape != "none",
        "has_orbit": bool(raw.get("has_orbit", fallback["has_orbit"])),
        "has_rays": bool(raw.get("has_rays", fallback["has_rays"])),
        "has_sparkles": bool(raw.get("has_sparkles", fallback["has_sparkles"])),
        "rotation_deg": int(raw.get("rotation_deg", fallback.get("rotation_deg", 0))),
        "stroke_scale": float(raw.get("stroke_scale", fallback.get("stroke_scale", 1.0))),
        "icon_scale": float(raw.get("icon_scale", fallback.get("icon_scale", 1.0))),
    }


def _call_openai_compatible_llm(
    url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
) -> str:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 2200,
    }
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


def _call_gemini_llm(api_key: str, model: str, system_prompt: str, user_prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2400},
    }
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


def test_llm_connection(provider: str) -> dict:
    """Live connectivity test for the chosen Language Model."""
    if provider in LOCAL_PROVIDERS:
        return {
            "ok": True,
            "detail": f"{provider} Open-Vocabulary Semantic Engine ready ({len(semantic_engine.assets):,} vectors indexed, <5 ms).",
        }
    sys_p = "Reply with strictly the word: OK"
    usr_p = "Ping"
    if provider == "huggingface":
        txt = _call_openai_compatible_llm(
            "https://router.huggingface.co/v1/chat/completions",
            settings.hf_token, settings.hf_llm_model, sys_p, usr_p,
        )
        return {"ok": True, "detail": f"Connected to {settings.hf_llm_model} ({txt.strip()[:20]})"}
    if provider == "gemini":
        txt = _call_gemini_llm(settings.gemini_api_key, settings.gemini_llm_model, sys_p, usr_p)
        return {"ok": True, "detail": f"Connected to {settings.gemini_llm_model} ({txt.strip()[:20]})"}
    if provider == "openai":
        txt = _call_openai_compatible_llm(
            "https://api.openai.com/v1/chat/completions",
            settings.openai_api_key, settings.openai_llm_model, sys_p, usr_p,
        )
        return {"ok": True, "detail": f"Connected to {settings.openai_llm_model} ({txt.strip()[:20]})"}
    raise ValueError(f"Unsupported provider: {provider}")


def plan_logo_concepts(
    brief: BrandBriefRequest, provider: str
) -> tuple[list[dict[str, Any]], dict]:
    """Generate structured logo concept specs, open-vocabulary vector bindings, & Cloud SVG/Diffusion prompts."""
    fallback_concepts, fallback_meta = _build_local_concepts(brief, provider)
    if provider in {"local", *LOCAL_PROVIDERS}:
        return fallback_concepts, fallback_meta

    system_prompt = (
        "You are an expert Senior Brand Identity Director & Bespoke Vector Architect. "
        "Given a client brand brief, output ONLY a valid JSON array of logo concept objects. "
        "CRITICAL RULE: If the user explicitly asks for a specific subject (such as 'cat', 'owl', 'coffee', 'fox with moon'), "
        "EVERY concept MUST explicitly depict that subject! Never ignore or substitute requested animals/objects. "
        "Each JSON object must contain keys: title, direction_type, rationale, "
        "subject (exact canonical object/animal noun requested e.g. 'cat', 'fox', 'coffee', 'rocket'), "
        "secondary_subject (optional paired noun or null), "
        "primary_color (#RRGGBB), secondary_color (#RRGGBB), accent_color (#RRGGBB), "
        "image_prompt (crisp centered flat vector logo prompt on pure #FFFFFF backdrop with zero text), "
        "negative_prompt, typography_style (sans|display|serif|mono|bold), "
        "complexity (minimal|balanced|detailed), shape_style (sharp|rounded|tech|emblem|stamp), "
        "render_mode (duotone|cutout|outline|solid), frame_shape (none|circle|squircle|hexagon|diamond|shield), "
        "and optionally for the lead concept custom_svg_body: a clean self-contained '<svg viewBox=\"0 0 1024 1024\">...</svg>' "
        "geometric vector illustration crafted with only basic SVG paths/shapes in their palette (no text elements)."
    )
    user_prompt = (
        f"Create {brief.num_concepts} distinct logo concepts for:\n"
        f"- Brand Name: {brief.brand_name}\n"
        f"- Tagline: {brief.tagline or 'None'}\n"
        f"- Business Type: {brief.business_type}\n"
        f"- Target Audience: {brief.target_audience}\n"
        f"- Visual Style: {brief.visual_style}\n"
        f"- Preferred Colors: {', '.join(brief.color_palette)}\n"
        f"- Explicit Required Symbols / Subject: {brief.optional_symbols or 'AI domain choice'}\n"
        "Return ONLY the JSON array."
    )

    try:
        if provider == "huggingface":
            raw_text = _call_openai_compatible_llm(
                "https://router.huggingface.co/v1/chat/completions",
                settings.hf_token, settings.hf_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.hf_llm_model
        elif provider == "openai":
            raw_text = _call_openai_compatible_llm(
                "https://api.openai.com/v1/chat/completions",
                settings.openai_api_key, settings.openai_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.openai_llm_model
        elif provider == "gemini":
            raw_text = _call_gemini_llm(
                settings.gemini_api_key, settings.gemini_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.gemini_llm_model
        else:
            return fallback_concepts, fallback_meta

        parsed = _extract_json_array(raw_text)
        sanitized = []
        for idx, fb in enumerate(fallback_concepts):
            item = parsed[idx] if idx < len(parsed) and isinstance(parsed[idx], dict) else {}
            sanitized.append(_sanitize_concept_spec(item, fb))

        return sanitized, {"llm_provider": provider, "llm_model": model_used}
    except Exception as exc:
        fallback_meta["llm_fallback_reason"] = f"{provider} LLM error: {str(exc)[:180]}"
        return fallback_concepts, fallback_meta


def _refine_locally(
    base: dict[str, Any], instruction: str, provider: str
) -> tuple[dict[str, Any], dict]:
    low = instruction.lower()
    m_info = base.get("model_info", {})
    updated = {
        "title": base["title"],
        "direction_type": base["direction_type"],
        "rationale": base["rationale"],
        "archetype": base["archetype"],
        "asset_id": m_info.get("asset_id"),
        "secondary_subject": m_info.get("secondary_subject"),
        "secondary_asset_id": m_info.get("secondary_asset_id"),
        "subject_locked": m_info.get("subject_locked", True),
        "primary_color": base["primary_color"],
        "secondary_color": base["secondary_color"],
        "accent_color": base["accent_color"],
        "image_prompt": base["image_prompt"],
        "negative_prompt": base["negative_prompt"],
        "typography_style": base["typography_style"],
        "complexity": m_info.get("complexity", "balanced"),
        "shape_style": m_info.get("shape_style", "rounded"),
        "visual_style": m_info.get("visual_style", "Minimalist"),
        "layout_variant": m_info.get("layout_variant", "focal"),
        "render_mode": m_info.get("render_mode", "duotone"),
        "frame_shape": m_info.get("frame_shape", "none"),
        "has_frame": m_info.get("has_frame", False),
        "has_orbit": m_info.get("has_orbit", False),
        "has_rays": m_info.get("has_rays", False),
        "has_sparkles": m_info.get("has_sparkles", False),
        "rotation_deg": int(m_info.get("rotation_deg", 0)),
        "stroke_scale": float(m_info.get("stroke_scale", 1.0)),
        "icon_scale": float(m_info.get("icon_scale", 1.0)),
    }

    # 1. Colors
    hexes = re.findall(r"#[0-9A-Fa-f]{6}", instruction)
    if hexes:
        updated["primary_color"] = hexes[0].upper()
        if len(hexes) > 1:
            updated["accent_color"] = hexes[1].upper()

    matched_colors = [
        hex_val for name, hex_val in COLOR_NAME_MAP.items() if re.search(rf"\b{name}\b", low)
    ]
    if matched_colors and not hexes:
        updated["primary_color"] = matched_colors[0]
        if len(matched_colors) > 1:
            updated["accent_color"] = matched_colors[1]

    if "invert" in low or "swap color" in low:
        updated["primary_color"], updated["secondary_color"] = (
            updated["secondary_color"], updated["primary_color"],
        )

    # 2. Compound / Open-Vocabulary Symbol Swap or Addition
    instr_no_hex = re.sub(r"#[0-9A-Fa-f]{6}", " ", low)
    # Remove known color tokens before identifying symbol nouns
    for cname in COLOR_NAME_MAP:
        instr_no_hex = re.sub(rf"\b{cname}\b", " ", instr_no_hex)

    # Secondary companion trigger: "add <noun>", "pair with <noun>", "<noun> behind/under it"
    add_sec_match = re.search(
        r"\b(?:add|pair(?:\s+with)?|put)\s+(?:a|an|the)?\s*([a-z][a-z\s-]{2,28})(?:\s+(?:behind|under|backdrop))?$",
        instr_no_hex,
    )
    swap_verb = any(v in low for v in ("switch", "change", "replace", "make it a", "use a", "symbol", "instead"))

    modifier_words = set(COLOR_NAME_MAP.keys()) | {
        "hexagon", "diamond", "squircle", "shield", "circle", "frame", "border",
        "outline", "cutout", "solid", "duotone", "tilt", "rotate", "degrees", "deg",
        "thick", "bold", "thin", "fine", "bigger", "larger", "smaller", "compact",
        "orbit", "ring", "halo", "rays", "sunburst", "sparkle", "sparkles", "monogram",
        "initial", "crest", "simple", "simpler", "simplify", "switch", "change", "replace",
        "swap", "invert", "make", "add", "with", "pair", "style", "primary", "secondary",
        "accent", "backdrop", "background", "behind", "under", "put",
    }
    # Allow explicit "shield symbol" / "a shield" even though shield can also be a frame shape
    frame_only_words = modifier_words - {"shield", "diamond"}
    subject_tokens = [t for t in semantic_engine.tokenize(instr_no_hex, strip_filler=True) if t not in frame_only_words]

    # Note: treat "hexagon frame" / "diamond frame" / "inside a hexagon" as frame adjustment, NOT a symbol swap,
    # unless paired explicitly with "symbol" or a swap verb!
    frame_context = any(w in low for w in ("inside a ", "frame", "border"))
    non_frame_tokens = [t for t in subject_tokens if not (frame_context and t in ("shield", "diamond", "hexagon", "circle"))]

    if add_sec_match and not swap_verb and non_frame_tokens:
        sec_query = add_sec_match.group(1).strip()
        sec_toks = semantic_engine.tokenize(sec_query, strip_filler=True)
        if sec_toks and sec_toks[0] not in ("ring", "orbit", "frame", "border", "rays", "sparkles"):
            sec_hits = semantic_engine.search_assets(" ".join(sec_toks), limit=2)
            if sec_hits and sec_hits[0][1].canonical_name != updated["archetype"]:
                updated["secondary_subject"] = sec_hits[0][1].canonical_name
                updated["secondary_asset_id"] = sec_hits[0][1].asset_id
    elif non_frame_tokens:
        hits = semantic_engine.search_assets(" ".join(non_frame_tokens), limit=4)
        if hits and (hits[0][0] >= 35.0 or swap_verb):
            top_asset = hits[0][1]
            updated["archetype"] = (
                non_frame_tokens[0]
                if non_frame_tokens[0] == top_asset.canonical_name
                else top_asset.canonical_name
            )
            updated["asset_id"] = top_asset.asset_id

    if any(w in low for w in ("remove moon", "no secondary", "single symbol", "solo")):
        updated["secondary_subject"] = None
        updated["secondary_asset_id"] = None

    # 3. Render mode adjustments
    if any(w in low for w in ("outline", "line art", "line-art", "wireframe", "stroke only", "monoline")):
        updated["render_mode"] = "outline"
        if updated.get("archetype"):
            mono_hits = semantic_engine.search_assets(updated["archetype"], limit=6, prefer_kind="monoline")
            if mono_hits and mono_hits[0][1].render_kind == "monoline":
                updated["asset_id"] = mono_hits[0][1].asset_id
    elif any(w in low for w in ("cutout", "negative space", "punch", "stencil")):
        updated["render_mode"] = "cutout"
        if updated["frame_shape"] == "none":
            updated["frame_shape"] = "squircle"
        if updated.get("archetype"):
            fill_hits = semantic_engine.search_assets(updated["archetype"], limit=6, prefer_kind="filled")
            if fill_hits and fill_hits[0][1].render_kind in ("filled", "bespoke"):
                updated["asset_id"] = fill_hits[0][1].asset_id
    elif any(w in low for w in ("solid", "filled", "duotone", "gradient")):
        updated["render_mode"] = "duotone"

    # 4. Frame shapes
    for shape in ("hexagon", "diamond", "squircle", "shield", "circle"):
        if shape in low:
            updated["frame_shape"] = shape
            break
    if any(w in low for w in ("remove frame", "no frame", "remove border", "no border", "frameless")):
        updated["frame_shape"] = "none"

    # 5. Rotation / scale / stroke weight
    deg_match = re.search(r"(-?\d{1,2})\s*(?:deg|degree|degrees)", low)
    if deg_match:
        updated["rotation_deg"] = max(-45, min(45, int(deg_match.group(1))))
    elif any(w in low for w in ("tilt", "angle", "slant", "rotate")):
        updated["rotation_deg"] = 18 if updated["rotation_deg"] == 0 else -updated["rotation_deg"]
    elif any(w in low for w in ("upright", "straight", "level")):
        updated["rotation_deg"] = 0

    if any(w in low for w in ("thick", "bold line", "heavy", "chunky")):
        updated["stroke_scale"] = 1.45
    elif any(w in low for w in ("thin", "delicate", "fine line", "lightweight")):
        updated["stroke_scale"] = 0.68

    if any(w in low for w in ("bigger", "larger", "zoom in")):
        updated["icon_scale"] = 1.15
    elif any(w in low for w in ("smaller", "compact", "more padding")):
        updated["icon_scale"] = 0.78

    # 6. Style & decorative layers
    if any(w in low for w in ("origami", "faceted")):
        orig_hits = semantic_engine.search_assets(f"{updated['archetype']} origami", limit=3)
        if orig_hits:
            updated["asset_id"] = orig_hits[0][1].asset_id

    if any(w in low for w in ("simpl", "minimal", "clean", "less detail", "flat")):
        updated["complexity"] = "minimal"
        updated["shape_style"] = "sharp"
        updated["visual_style"] = "Minimalist"
        updated["frame_shape"] = "none"
        updated["has_orbit"] = False
        updated["has_rays"] = False
        updated["has_sparkles"] = False
    elif any(w in low for w in ("vintage", "retro", "stamp", "heritage")):
        updated["visual_style"] = "Vintage Emblem"
        updated["shape_style"] = "stamp"
        updated["complexity"] = "detailed"
        updated["frame_shape"] = "circle"
        updated["has_rays"] = True
    elif any(w in low for w in ("luxury", "elegant", "royal", "serif")):
        updated["visual_style"] = "Luxury"
        updated["shape_style"] = "emblem"
        updated["typography_style"] = "serif"
        if updated["frame_shape"] == "none":
            updated["frame_shape"] = "circle"
    elif any(w in low for w in ("futur", "cyber", "tech", "neon", "sci-fi")):
        updated["visual_style"] = "Futuristic"
        updated["shape_style"] = "tech"
        updated["typography_style"] = "mono"
        updated["has_orbit"] = True
    elif any(w in low for w in ("playful", "fun", "bubbly", "round", "friendly", "soft")):
        updated["visual_style"] = "Playful"
        updated["shape_style"] = "rounded"
        updated["typography_style"] = "bold"
        updated["has_sparkles"] = True
    elif any(w in low for w in ("geometr", "angular", "sharp", "polygon")):
        updated["visual_style"] = "Geometric"
        updated["shape_style"] = "sharp"
        updated["typography_style"] = "display"
        if updated["frame_shape"] == "none":
            updated["frame_shape"] = "hexagon"

    if any(w in low for w in ("add ring", "add orbit", "orbit", "halo")):
        updated["has_orbit"] = True
    if any(w in low for w in ("no orbit", "remove orbit", "no ring")):
        updated["has_orbit"] = False
    if any(w in low for w in ("sunburst", "rays", "burst")):
        updated["has_rays"] = True
    if any(w in low for w in ("sparkle", "sparkles", "stars")):
        updated["has_sparkles"] = True
    if any(w in low for w in ("monogram", "initial", "crest")):
        updated["layout_variant"] = "monogram_fusion"

    updated["has_frame"] = updated["frame_shape"] != "none"
    sec_part = f", secondary={updated['secondary_subject']}" if updated.get("secondary_subject") else ""
    updated["image_prompt"] = (
        f"Minimalist flat vector logo depicting {updated['archetype']}{sec_part}. "
        f"Refined per request: '{instruction}'. Mode={updated['render_mode']}, "
        f"frame={updated['frame_shape']}, rot={updated['rotation_deg']}deg, "
        f"palette=({updated['primary_color']}, {updated['secondary_color']}, {updated['accent_color']})."
    )
    updated["rationale"] = f"Refined v{base['version'] + 1} ({instruction})."

    return updated, {
        "llm_provider": provider,
        "llm_model": "Compound Semantic Refinement Planner",
    }


def refine_concept_spec(
    base_concept: dict[str, Any], instruction: str, provider: str
) -> tuple[dict[str, Any], dict]:
    """Translate natural-language refinements into open-vocabulary updated vector specs."""
    fallback_spec, fallback_meta = _refine_locally(base_concept, instruction, provider)
    if provider in {"local", *LOCAL_PROVIDERS}:
        return fallback_spec, fallback_meta

    system_prompt = (
        "You are an expert Logo Design Prompt Editor. Modify the existing logo concept JSON "
        "according to the user's natural-language refinement instruction. Output ONLY a single valid JSON object "
        "with keys: title, direction_type, rationale, subject (any clean noun e.g. 'cat', 'fox', 'owl'), "
        "secondary_subject (optional noun or null), primary_color (#RRGGBB), secondary_color (#RRGGBB), "
        "accent_color (#RRGGBB), image_prompt, negative_prompt, typography_style "
        "(sans|display|serif|mono|bold), complexity (minimal|balanced|detailed), "
        "shape_style (sharp|rounded|tech|emblem|stamp), visual_style, layout_variant, "
        "render_mode (duotone|cutout|outline|solid), frame_shape (none|circle|squircle|hexagon|diamond|shield), "
        "has_orbit, has_rays, has_sparkles, rotation_deg, stroke_scale, icon_scale."
    )
    user_prompt = (
        f"Current Concept Spec:\n{json.dumps(fallback_spec, indent=2)}\n\n"
        f"Refinement Request: \"{instruction}\"\n"
        "Return ONLY the updated JSON object."
    )

    try:
        if provider == "huggingface":
            raw_text = _call_openai_compatible_llm(
                "https://router.huggingface.co/v1/chat/completions",
                settings.hf_token, settings.hf_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.hf_llm_model
        elif provider == "openai":
            raw_text = _call_openai_compatible_llm(
                "https://api.openai.com/v1/chat/completions",
                settings.openai_api_key, settings.openai_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.openai_llm_model
        elif provider == "gemini":
            raw_text = _call_gemini_llm(
                settings.gemini_api_key, settings.gemini_llm_model, system_prompt, user_prompt,
            )
            model_used = settings.gemini_llm_model
        else:
            return fallback_spec, fallback_meta

        parsed = _extract_json_obj(raw_text)
        sanitized = _sanitize_concept_spec(parsed, fallback_spec)
        return sanitized, {"llm_provider": provider, "llm_model": model_used}
    except Exception as exc:
        fallback_meta["llm_fallback_reason"] = f"{provider} LLM error: {str(exc)[:180]}"
        return fallback_spec, fallback_meta
