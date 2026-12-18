"""Stage B: Image Model — Rust resvg-py Vector Synthesizer, Multi-Style Generative Compositors & Cloud Diffusion + VTracer SVG."""

from __future__ import annotations

import base64
import io
from typing import Any

import httpx
from PIL import Image

from .config import settings
from .image_processor import extract_transparent_symbol, vectorize_rgba_to_svg
from .vector_renderer import compose_logo_svg_and_png, compute_logo_audit


def _generate_huggingface_image(prompt: str, negative_prompt: str) -> Image.Image:
    url = f"https://router.huggingface.co/hf-inference/models/{settings.hf_image_model}"
    headers = {"Authorization": f"Bearer {settings.hf_token}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "negative_prompt": negative_prompt,
            "width": 768,
            "height": 768,
        },
    }
    with httpx.Client(timeout=90.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        raw = Image.open(io.BytesIO(resp.content)).convert("RGBA")
        return extract_transparent_symbol(raw)


def _generate_openai_image(prompt: str) -> Image.Image:
    url = "https://api.openai.com/v1/images/generations"
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.openai_image_model,
        "prompt": prompt,
        "n": 1,
        "size": "1024x1024",
        "response_format": "b64_json",
    }
    with httpx.Client(timeout=90.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        b64 = resp.json()["data"][0]["b64_json"]
        raw = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
        return extract_transparent_symbol(raw)


def _generate_gemini_image(prompt: str) -> Image.Image:
    model = settings.gemini_image_model.strip()
    if "imagen" in model.lower():
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:predict?key={settings.gemini_api_key}"
        )
        payload = {
            "instances": [{"prompt": prompt}],
            "parameters": {"sampleCount": 1, "aspectRatio": "1:1"},
        }
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            b64 = resp.json()["predictions"][0]["bytesBase64Encoded"]
            raw = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
            return extract_transparent_symbol(raw)

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={settings.gemini_api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }
    with httpx.Client(timeout=90.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        parts = resp.json()["candidates"][0]["content"]["parts"]
        for part in parts:
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                raw = Image.open(io.BytesIO(base64.b64decode(inline["data"]))).convert("RGBA")
                return extract_transparent_symbol(raw)
        raise ValueError("Gemini response did not contain image bytes")


def generate_logo_symbol(
    spec: dict[str, Any], brand_name: str, seed_text: str, provider: str
) -> tuple[Image.Image, str | None, dict]:
    """Generate transparent RGBA + crisp SVG symbol across local Rust-SVG engines or Cloud Diffusion + vtracer."""
    if provider == "local_generative":
        img, svg, meta = compose_logo_svg_and_png(spec, brand_name, provider="local_generative")
        return img, svg, {
            "image_provider": "local_generative",
            "image_model": "Rust resvg Gradient Mesh & Vector Knockout",
            **meta,
        }

    if provider == "local_abstract":
        img, svg, meta = compose_logo_svg_and_png(spec, brand_name, provider="local_abstract")
        return img, svg, {
            "image_provider": "local_abstract",
            "image_model": "Rust resvg Isometric Poly & Radial Shard",
            **meta,
        }

    if provider in {"huggingface", "openai", "gemini"}:
        # If Cloud LLM already authored clean custom SVG geometry for this lead concept, render it crisp natively!
        if spec.get("custom_svg_body"):
            img, svg, meta = compose_logo_svg_and_png(spec, brand_name, provider="local_vector")
            if meta.get("svg_engine"):
                return img, svg, {
                    "image_provider": provider,
                    "image_model": "Cloud LLM Bespoke SVG Architect + resvg",
                    **meta,
                }
        try:
            if provider == "huggingface":
                img = _generate_huggingface_image(spec["image_prompt"], spec["negative_prompt"])
                model_label = settings.hf_image_model
            elif provider == "openai":
                img = _generate_openai_image(spec["image_prompt"])
                model_label = settings.openai_image_model
            else:
                img = _generate_gemini_image(spec["image_prompt"])
                model_label = settings.gemini_image_model

            traced_svg = vectorize_rgba_to_svg(img)
            audit = compute_logo_audit(img, spec, traced_svg)
            return img, traced_svg, {
                "image_provider": provider,
                "image_model": f"{model_label} + VTracer SVG" if traced_svg else model_label,
                "audit": audit,
            }
        except Exception as exc:
            img, svg, meta = compose_logo_svg_and_png(spec, brand_name, provider="local_vector")
            return img, svg, {
                "image_provider": "local_vector",
                "image_model": "Rust resvg Vector Architect (Fallback)",
                "image_fallback_reason": f"{provider} Image API error: {str(exc)[:180]}",
                **meta,
            }

    img, svg, meta = compose_logo_svg_and_png(spec, brand_name, provider="local_vector")
    return img, svg, {
        "image_provider": "local_vector",
        "image_model": meta.get("svg_engine") or "Rust resvg Vector Architect + 9,300 Corpus",
        **meta,
    }
