"""Open-Vocabulary Semantic Prompt Decomposer & 9,200+ Symbol Vector Catalog Engine."""

from __future__ import annotations

import gzip
import json
import math
import pathlib
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

from .bespoke_svgs import BESPOKE_MARKS

CATALOG_PATH = pathlib.Path(__file__).resolve().parent / "data_catalog" / "vector_catalog.json.gz"

FILLER_WORDS = {
    "a", "an", "the", "of", "for", "my", "our", "their", "your", "this", "that",
    "and", "or", "but", "not", "also", "with", "into", "onto", "from", "more", "less",
    "logo", "mark", "icon", "emblem", "symbol", "crest", "badge", "brand", "identity",
    "design", "make", "create", "generate", "want", "need", "should", "must", "please",
    "featuring", "showing", "depicting", "containing", "include", "including", "style",
    "look", "looks", "looking", "very", "super", "sleek", "clean", "modern", "minimal",
    "minimalist", "geometric", "abstract", "luxury", "vintage", "retro", "futuristic",
    "playful", "professional", "industry", "level", "custom", "bespoke", "color",
    "colors", "dark", "light", "bright", "bold", "flat", "vector", "monoline", "outline",
    "line", "cutout", "negative", "space", "filled", "solid", "origami", "faceted",
    "little", "small", "big", "cute", "cool", "epic", "centered", "there", "be", "one",
    "in", "on", "at", "to", "its", "it",
}

COMPOUND_CONNECTORS = re.compile(
    r"\b(?:with|and|plus|holding|wearing|under|over|above|inside|beside|next to|on top of)\b|[,&/+]",
    re.IGNORECASE,
)

# Irregular / high-frequency morphological lemmatization
IRREGULAR_LEMMAS: dict[str, str] = {
    "kittens": "cat", "kitten": "cat", "kitty": "cat", "kitties": "cat",
    "felines": "cat", "feline": "cat", "neko": "cat", "cats": "cat",
    "meow": "cat", "purr": "cat", "tabby": "cat", "panthers": "panther",
    "puppies": "dog", "puppy": "dog", "pupp": "dog", "hounds": "dog",
    "hound": "dog", "canine": "dog", "canines": "dog", "dogs": "dog",
    "corgi": "dog", "husky": "dog", "wolves": "wolf", "foxes": "fox",
    "kitsune": "fox", "owls": "owl", "lions": "lion", "tigers": "tiger",
    "eagles": "eagle", "falcons": "falcon", "hawks": "hawk", "birds": "bird",
    "dragons": "dragon", "butterflies": "butterfly", "bees": "bee", "bears": "bear",
    "rabbits": "rabbit", "bunnies": "rabbit", "bunny": "rabbit", "whales": "whale",
    "dolphins": "dolphin", "sharks": "shark", "deers": "deer", "stags": "stag",
    "leaves": "leaf", "trees": "tree", "flowers": "flower", "roses": "rose",
    "lotuses": "lotus", "flames": "flame", "fires": "flame", "mountains": "mountain",
    "peaks": "mountain", "waves": "wave", "oceans": "wave", "seas": "wave",
    "rockets": "rocket", "spaceships": "rocket", "bolts": "bolt", "lightning": "bolt",
    "crowns": "crown", "shields": "shield", "swords": "sword", "diamonds": "diamond",
    "gems": "diamond", "crystals": "diamond", "stars": "star", "moons": "moon",
    "crescents": "moon", "suns": "sun", "cameras": "camera", "lenses": "camera",
    "coffees": "coffee", "espressos": "coffee", "lattes": "coffee", "cafes": "coffee",
    "cups": "cup", "mugs": "cup", "pizzas": "pizza", "burgers": "burger",
    "brains": "brain", "robots": "bot", "bots": "bot", "chips": "circuit",
    "circuits": "circuit", "hearts": "heart", "houses": "house", "homes": "house",
    "music": "music", "notes": "music", "guitars": "guitar", "headphones": "headphones",
    "wheels": "wheel", "bikes": "bike", "bicycles": "bike", "cars": "car",
    "books": "book", "wings": "wings", "prisms": "prism", "cubes": "cube",
    "globes": "globe", "worlds": "globe", "planets": "planet", "compasses": "compass",
    "anchors": "anchor", "trophies": "trophy", "medals": "medal",
}

# Domain -> Ranked canonical vector concepts (zero substring hacks)
DOMAIN_SYNONYMS: dict[str, list[str]] = {
    "cat": ["cat", "feline", "hollow-cat", "saber-toothed-cat-head"],
    "panther": ["panther", "feline", "tiger-head", "cat"],
    "tiger": ["tiger-head", "tiger", "feline", "lion"],
    "lion": ["lion", "crown", "tiger-head"],
    "dog": ["dog", "sitting-dog", "hound", "paw"],
    "wolf": ["wolf-head", "howling-wolf", "wolf", "dog"],
    "fox": ["fox-head", "fox-tail", "fox", "wolf-head"],
    "owl": ["owl", "barn-owl", "bird"],
    "eagle": ["eagle-head", "eagle-emblem", "wings", "bird"],
    "falcon": ["falcon-moon", "wings", "eagle-head"],
    "phoenix": ["phoenix", "wings", "flame"],
    "bird": ["bird", "sparrow", "hummingbird", "wings", "dove"],
    "dragon": ["dragon-head", "spiked-dragon-head", "wyvern", "flame"],
    "butterfly": ["butterfly", "moth", "leaf"],
    "bee": ["bee", "honeycomb", "spark"],
    "rabbit": ["rabbit", "hare", "bunny"],
    "bear": ["bear-head", "polar-bear", "panda"],
    "panda": ["panda", "bear-head", "bamboo"],
    "shark": ["shark-fin", "shark-jaws", "wave"],
    "whale": ["whale-tail", "sperm-whale", "wave"],
    "dolphin": ["dolphin", "wave", "fish"],
    "octopus": ["octopus", "tentacle", "wave"],
    "deer": ["stag-head", "deer", "antlers"],
    "stag": ["stag-head", "deer"],
    "unicorn": ["unicorn", "horse-head", "spark"],
    "horse": ["horse-head", "knight", "chess-knight"],
    "snake": ["snake", "cobra", "ouroboros"],
    "turtle": ["turtle", "shell", "leaf"],
    "elephant": ["elephant", "elephant-head"],
    "coffee": ["coffee", "coffee-cup", "coffee-beans", "cup"],
    "cafe": ["coffee", "coffee-cup", "cup", "croissant"],
    "tea": ["cup", "teacup", "tea-leaves", "leaf"],
    "bakery": ["croissant", "bread", "chef-toque", "cake"],
    "pizza": ["pizza", "pizza-slice", "chef-toque"],
    "burger": ["burger", "chef-toque", "flame"],
    "eco": ["leaf", "sprout", "recycle", "tree"],
    "sustainability": ["leaf", "globe", "recycle", "tree"],
    "green": ["leaf", "sprout", "tree"],
    "organic": ["leaf", "seedling", "lotus"],
    "plant": ["leaf", "sprout", "cactus", "flower"],
    "flower": ["lotus", "flower", "rose", "cherry-blossom"],
    "yoga": ["lotus", "meditation", "yin-yang", "sun"],
    "spa": ["lotus", "spark", "flower", "water-drop"],
    "fitness": ["dumbbell", "flame", "barbell", "trophy"],
    "gym": ["dumbbell", "barbell", "flame"],
    "ai": ["brain", "circuit", "bot", "spark"],
    "ml": ["brain", "circuit", "cpu"],
    "llm": ["brain", "circuit", "message-circle", "spark"],
    "neural": ["brain", "circuit", "network"],
    "robot": ["bot", "robot-golem", "circuit"],
    "software": ["circuit", "code", "terminal", "cube"],
    "saas": ["circuit", "cloud", "cube", "rocket"],
    "cloud": ["cloud", "globe", "rocket"],
    "code": ["code", "terminal", "brackets-angle", "circuit"],
    "developer": ["code", "terminal", "circuit"],
    "crypto": ["cube", "shield", "diamond", "hexagon"],
    "blockchain": ["cube", "hexagon", "infinity"],
    "security": ["shield", "lock", "key", "fingerprint"],
    "fintech": ["shield", "coins", "chart-line", "diamond"],
    "bank": ["shield", "building-bank", "pillar"],
    "payment": ["credit-card", "shield", "bolt"],
    "aerospace": ["rocket", "orbit", "planet", "compass"],
    "space": ["rocket", "planet", "moon", "spark"],
    "startup": ["rocket", "spark", "bolt", "flame"],
    "delivery": ["rocket", "wings", "truck", "bolt"],
    "bike": ["bike", "leaf", "wheel"],
    "ev": ["bolt", "battery-charging", "plug"],
    "electric": ["bolt", "zap", "circuit"],
    "energy": ["bolt", "sun", "flame"],
    "solar": ["sun", "bolt", "leaf"],
    "luxury": ["crown", "diamond", "compass", "sparkles"],
    "fashion": ["crown", "diamond", "hanger", "butterfly"],
    "royal": ["crown", "shield", "lion"],
    "jewelry": ["diamond", "gem", "ring", "crown"],
    "photography": ["camera", "aperture", "focus"],
    "photo": ["camera", "aperture", "image"],
    "film": ["film", "camera", "clapperboard"],
    "audio": ["headphones", "music", "waveform", "mic"],
    "podcast": ["mic", "headphones", "music"],
    "music": ["music", "guitar", "headphones", "disc"],
    "gaming": ["gamepad", "sword", "crown", "dragon-head"],
    "esports": ["gamepad", "shield", "flame", "wolf-head"],
    "realty": ["house", "building", "key"],
    "architecture": ["house", "compass", "cube", "prism"],
    "construction": ["hammer", "house", "wrench", "anvil"],
    "medical": ["medical", "heart-pulse", "stethoscope"],
    "healthcare": ["medical", "heart", "stethoscope"],
    "dental": ["tooth", "spark", "medical"],
    "pharmacy": ["pill", "medical", "mortar-pestle"],
    "education": ["book", "graduation-cap", "owl", "brain"],
    "learning": ["book", "graduation-cap", "lightbulb"],
    "academy": ["book", "shield", "owl", "graduation-cap"],
    "travel": ["compass", "plane", "mountain", "globe"],
    "outdoor": ["mountain", "tent", "compass", "pine-tree"],
    "camping": ["tent", "campfire", "mountain"],
    "marine": ["anchor", "wave", "compass", "sailboat"],
    "design": ["prism", "palette", "pen-tool", "compass"],
    "art": ["palette", "brush", "prism", "feather"],
    "legal": ["scale", "gavel", "shield", "pillar"],
    "science": ["atom", "flask", "microscope", "dna"],
    "chemistry": ["flask", "atom", "test-tube"],
    "biology": ["dna", "microscope", "leaf"],
    "astrology": ["moon", "sun", "star", "zodiac"],
    "sleep": ["moon", "cloud", "bed", "owl"],
    "barber": ["scissors", "beard", "crown"],
    "salon": ["scissors", "butterfly", "lotus", "spark"],
}


@dataclass(frozen=True)
class SymbolAsset:
    asset_id: str          # e.g. "bespoke:cat_minimal", "game-icons:feline", "lucide:cat"
    canonical_name: str    # clean token label e.g. "cat", "feline"
    source: str            # "bespoke" | "game-icons" | "tabler" | "lucide"
    render_kind: str       # "bespoke" | "filled" | "monoline"
    view_w: int
    view_h: int
    body: str
    keywords: tuple[str, ...]


class SemanticCatalogEngine:
    """In-memory semantic index over Bespoke marks + 9,200+ curated vector symbols."""

    def __init__(self) -> None:
        self.assets: dict[str, SymbolAsset] = {}
        self.token_index: dict[str, list[str]] = defaultdict(list)
        self.name_exact_index: dict[str, list[str]] = defaultdict(list)
        self._load()

    def _register(self, asset: SymbolAsset) -> None:
        self.assets[asset.asset_id] = asset
        norm_name = asset.canonical_name.lower().strip()
        self.name_exact_index[norm_name].append(asset.asset_id)
        for tok in asset.keywords:
            if tok and asset.asset_id not in self.token_index[tok]:
                self.token_index[tok].append(asset.asset_id)

    def _load(self) -> None:
        # 1. Bespoke Studio Marks first (highest craftsmanship priority)
        for mark in BESPOKE_MARKS.values():
            kw = tuple(dict.fromkeys([mark["subject"], *mark["keywords"].lower().split()]))
            self._register(
                SymbolAsset(
                    asset_id=mark["id"],
                    canonical_name=mark["subject"],
                    source="bespoke",
                    render_kind="bespoke",
                    view_w=mark["view_w"],
                    view_h=mark["view_h"],
                    body=mark["body"],
                    keywords=kw,
                )
            )

        # 2. Compressed open-vocabulary catalog
        if CATALOG_PATH.exists():
            raw = json.loads(gzip.open(CATALOG_PATH, "rb").read().decode("utf-8"))
            pack_map = {"g": "game-icons", "t": "tabler", "l": "lucide"}
            for key, entry in raw.get("icons", {}).items():
                pack_short, kind_short, w, h, tokens_str, body = entry
                pack = pack_map.get(pack_short, "tabler")
                kind = "filled" if kind_short == "f" else "monoline"
                raw_name = key.split(":", 1)[1]
                clean = raw_name[:-7] if raw_name.endswith("-filled") else raw_name
                parts = [p for p in tokens_str.split() if p]
                kw = tuple(dict.fromkeys([clean, *parts]))
                self._register(
                    SymbolAsset(
                        asset_id=key,
                        canonical_name=clean,
                        source=pack,
                        render_kind=kind,
                        view_w=int(w),
                        view_h=int(h),
                        body=body,
                        keywords=kw,
                    )
                )

    @staticmethod
    def tokenize(text: str, strip_filler: bool = True) -> list[str]:
        raw = re.findall(r"[a-z0-9]+", (text or "").lower())
        out: list[str] = []
        for w in raw:
            if strip_filler and w in FILLER_WORDS:
                continue
            out.append(w)
            lemma = IRREGULAR_LEMMAS.get(w)
            if lemma and lemma != w:
                out.append(lemma)
            elif len(w) > 4 and w.endswith("es") and not w.endswith(("ses", "xes", "zes")):
                out.append(w[:-2])
            elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
                out.append(w[:-1])
        return list(dict.fromkeys(out))

    def search_assets(
        self,
        query: str,
        limit: int = 12,
        prefer_kind: str | None = None,
        allow_fuzzy: bool = True,
    ) -> list[tuple[float, SymbolAsset]]:
        """Score all 9,300+ vector symbols cleanly using exact, lemma & domain semantics (zero substring bugs)."""
        tokens = self.tokenize(query, strip_filler=True)
        if not tokens:
            tokens = self.tokenize(query, strip_filler=False)
        if not tokens:
            return []

        clean_phrase = "-".join(tokens)
        expanded_terms: Counter[str] = Counter()
        for t in tokens:
            expanded_terms[t] += 3.0
            for syn in DOMAIN_SYNONYMS.get(t, []):
                expanded_terms[syn] += 1.6

        # Gather candidate IDs via inverted token index
        candidate_scores: dict[str, float] = defaultdict(float)

        # Direct exact asset ID lookup if provided (e.g., "game-icons:feline")
        q_strip = (query or "").strip().lower()
        if q_strip in self.assets:
            candidate_scores[q_strip] += 100.0

        # Exact slug/name matches (e.g., "cat" matches bespoke:cat, game-icons:cat, lucide:cat, tabler:cat)
        token_set = set(tokens)
        for term, weight in expanded_terms.items():
            is_direct = term in token_set
            exact_mult = 42.0 if is_direct else 12.0
            for aid in self.name_exact_index.get(term, []):
                candidate_scores[aid] += exact_mult * weight
            # Also hyphenated exact phrase e.g. "fox-head" / "coffee-cup"
            for aid in self.name_exact_index.get(clean_phrase, []):
                candidate_scores[aid] += 48.0

            for aid in self.token_index.get(term, []):
                asset = self.assets[aid]
                tightness = 1.0 / max(1.0, len(asset.canonical_name.split("-")) * 0.52)
                tok_mult = 12.5 if is_direct else 6.0
                candidate_scores[aid] += (tok_mult * tightness) * weight

        # Optional prefix fallback ONLY on clean >= 4-char whole words when nothing exact matched
        if allow_fuzzy and len(candidate_scores) < 3:
            for t in tokens:
                if len(t) >= 4:
                    for key_tok, aids in self.token_index.items():
                        if key_tok.startswith(t) and key_tok != t:
                            for aid in aids[:20]:
                                candidate_scores[aid] += 2.2

        ranked: list[tuple[float, SymbolAsset]] = []
        for aid, base_score in candidate_scores.items():
            asset = self.assets[aid]
            bonus = 0.0
            if asset.source == "bespoke" and (
                asset.canonical_name in token_set or clean_phrase in asset.keywords or any(k in DOMAIN_SYNONYMS.get(t, ())[:1] for t in tokens for k in (asset.canonical_name,))
            ):
                bonus += 6.0
            elif asset.render_kind == "filled":
                bonus += 2.0
            if prefer_kind and asset.render_kind == prefer_kind:
                bonus += 6.5
            if len(asset.canonical_name.split("-")) == 1:
                bonus += 2.5
            ranked.append((base_score + bonus, asset))

        ranked.sort(key=lambda item: (item[0], item[1].source == "bespoke"), reverse=True)
        return ranked[:limit]

    def decompose_brief(
        self,
        optional_symbols: str,
        business_type: str,
        brand_name: str = "",
        target_audience: str = "",
        visual_style: str = "Minimalist",
    ) -> dict[str, Any]:
        """Parse arbitrary compound descriptions into locked primary + optional secondary subjects."""
        explicit_text = (optional_symbols or "").strip()
        style_low = (visual_style or "").lower()

        # Check explicit modifier cues in user prompt
        explicit_low = explicit_text.lower()
        origami_hint = any(w in explicit_low for w in ("origami", "faceted", "poly", "geometric"))
        monoline_hint = any(w in explicit_low for w in ("monoline", "line art", "line-art", "outline", "wireframe"))
        cutout_hint = any(w in explicit_low for w in ("cutout", "negative space", "stencil", "stamp"))

        segments = [
            seg.strip()
            for seg in COMPOUND_CONNECTORS.split(explicit_text)
            if seg.strip()
        ]

        primary_candidates: list[SymbolAsset] = []
        secondary_candidates: list[SymbolAsset] = []
        primary_label = ""
        secondary_label = ""

        if segments:
            # Score first main noun phrase cleanly
            first_hits = self.search_assets(segments[0], limit=16)
            if not first_hits and len(segments) > 1:
                # E.g. if first phrase was only adjectives, search whole explicit_text
                first_hits = self.search_assets(explicit_text, limit=16)

            if first_hits:
                primary_candidates = [a for _, a in first_hits]
                # Preserve exact user noun word if short cleanly lemmatized
                clean_toks = self.tokenize(segments[0], strip_filler=True)
                primary_label = primary_candidates[0].canonical_name
                if clean_toks and any(t == primary_candidates[0].canonical_name for t in clean_toks):
                    primary_label = primary_candidates[0].canonical_name

            # Check if a second distinct subject was requested ("cat with crescent moon", "fox and mountain")
            if len(segments) > 1:
                second_hits = self.search_assets(segments[1], limit=6)
                # Keep secondary only if it's a genuinely distinct motif
                filtered_sec = [
                    a for _, a in second_hits
                    if not primary_candidates or a.canonical_name != primary_candidates[0].canonical_name
                ]
                if filtered_sec:
                    secondary_candidates = filtered_sec
                    secondary_label = filtered_sec[0].canonical_name

        # Fallback: extract full explicit text if segmented search missed
        if not primary_candidates and explicit_text:
            hits = self.search_assets(explicit_text, limit=16)
            if hits:
                primary_candidates = [a for _, a in hits]
                primary_label = primary_candidates[0].canonical_name

        explicit_locked = bool(primary_candidates)

        # If no explicit subject given, infer semantically from business_type + brand + audience
        if not primary_candidates:
            domain_query = f"{business_type} {brand_name} {target_audience}"
            domain_hits = self.search_assets(domain_query, limit=16)
            # Also blend style-aligned bespoke seeds when business description is broad
            style_fallback = (
                "crown" if "luxury" in style_low or "vintage" in style_low
                else "circuit" if "futur" in style_low
                else "spark" if "playful" in style_low
                else "prism" if "geom" in style_low
                else "leaf" if "eco" in domain_query.lower() or "sustain" in domain_query.lower()
                else "spark"
            )
            style_hits = [a for _, a in self.search_assets(style_fallback, limit=6)]
            seen_ids: set[str] = set()
            merged: list[SymbolAsset] = []
            for a in [h[1] for h in domain_hits] + style_hits:
                if a.asset_id not in seen_ids:
                    seen_ids.add(a.asset_id)
                    merged.append(a)
            primary_candidates = merged
            primary_label = primary_candidates[0].canonical_name if primary_candidates else "spark"

        # Order bespoke origami/minimal variant based on user hints
        if origami_hint and primary_candidates:
            primary_candidates.sort(
                key=lambda a: (
                    0 if ("origami" in a.asset_id or a.render_kind == "bespoke") else 1,
                    0 if a.render_kind == "filled" else 1,
                )
            )

        return {
            "explicit_locked": explicit_locked,
            "primary_subject": primary_label or "spark",
            "secondary_subject": secondary_label or None,
            "primary_candidates": primary_candidates,
            "secondary_candidates": secondary_candidates,
            "style_hints": {
                "origami": origami_hint,
                "monoline": monoline_hint,
                "cutout": cutout_hint,
            },
        }


# Singleton initialized cleanly at module load
semantic_engine = SemanticCatalogEngine()
