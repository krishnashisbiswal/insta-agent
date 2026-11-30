import logging
import math
import random
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

logger = logging.getLogger("Engine3D")

# Add project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import DEFAULT_FONT_PATH, FALLBACK_FONT_PATH, IMPACT_FONT_PATH, VIDEO_HEIGHT, VIDEO_WIDTH


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    """Load system font with fallbacks."""
    paths_to_try = []
    if bold:
        paths_to_try.extend([DEFAULT_FONT_PATH, IMPACT_FONT_PATH, FALLBACK_FONT_PATH])
    else:
        paths_to_try.extend([FALLBACK_FONT_PATH, DEFAULT_FONT_PATH])

    for p in paths_to_try:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


class Engine3D:
    """
    Procedural 3D Astronomical & Spatial Rendering Engine for Python.
    Renders 3D rotating shaded spheres, inclined ring systems, orbital tracks,
    and celestial depth without needing external 3D software or Blender.
    Supports all 9 Vedic Grahas + Earth, plus 3D objects for Crypto, Tech, Health & Mindset!
    """

    # Authoritative canonical set of 3D object identifiers
    ALL_VALID_3D_OBJECTS: Set[str] = {
        # Planetary / Celestial bodies
        "saturn", "jupiter", "mars", "sun", "moon", "venus", "mercury", "rahu", "ketu", "earth",
        # Astrology procedural objects
        "kundli_chart_3d", "sacred_yantra_3d", "zodiac_wheel_3d", "karmic_vortex_3d",
        # Gemstones
        "gemstone_3d", "emerald", "blue_sapphire", "yellow_sapphire", "ruby", "diamond",
        # Technology / AI
        "cyber_core", "neural_network_3d", "quantum_cube_3d", "data_stream_3d",
        # Finance / Investing
        "crypto_coin", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d", "growth_arrow_3d",
        # Health / Science
        "dna_helix", "molecule_3d", "brain_synapse_3d", "cellular_sphere_3d",
        # Fitness / Bodybuilding
        "dumbbell_3d", "kettlebell_3d", "protein_shaker_3d", "anatomical_muscle_3d",
        # Psychology / Mindset
        "prism_orb", "stoic_bust_3d", "chess_king_3d", "labyrinth_3d",
        # Education / History
        "vintage_globe_3d", "roman_pillar_3d", "ancient_scroll_3d",
        # Business / Entrepreneurship
        "startup_rocket_3d", "skyscraper_tower_3d",
        # Gaming / Entertainment
        "game_controller_3d", "poly_crystal_3d", "arcade_token_3d",
        # Neutral / Abstract
        "abstract_geometry_3d",
    }

    # Common aliases mapping to canonical identifiers
    OBJECT_TYPE_ALIASES: Dict[str, str] = {
        "planet_saturn": "saturn",
        "shani": "saturn",
        "planet_jupiter": "jupiter",
        "guru": "jupiter",
        "planet_mars": "mars",
        "mangal": "mars",
        "planet_sun": "sun",
        "surya": "sun",
        "planet_moon": "moon",
        "chandra": "moon",
        "planet_venus": "venus",
        "shukra": "venus",
        "planet_mercury": "mercury",
        "budh": "mercury",
        "kundli": "kundli_chart_3d",
        "kundali": "kundli_chart_3d",
        "birth_chart": "kundli_chart_3d",
        "yantra": "sacred_yantra_3d",
        "zodiac": "zodiac_wheel_3d",
        "vortex": "karmic_vortex_3d",
        "gemstone": "gemstone_3d",
        "ratna": "gemstone_3d",
        "crystal": "prism_orb",
        "dumbbell": "dumbbell_3d",
        "kettlebell": "kettlebell_3d",
        "globe": "vintage_globe_3d",
        "roman_pillar": "roman_pillar_3d",
        "ancient_scroll": "ancient_scroll_3d",
        "crypto": "crypto_coin",
        "bitcoin": "crypto_coin",
        "gold_bar": "gold_bar_3d",
        "growth_arrow": "growth_arrow_3d",
        "dna": "dna_helix",
        "cyber": "cyber_core",
        "quantum_cube": "quantum_cube_3d",
        "neural_network": "neural_network_3d",
        "game_controller": "game_controller_3d",
    }

    @classmethod
    def normalize_3d_object_type(cls, obj_type: Any, niche: str = "") -> str:
        """
        Strict object-type normalization and validation layer.
        Guarantees:
        1. Natural-language text descriptions (e.g. primary_subject prompts) are strictly rejected.
        2. Valid canonical identifiers are preserved.
        3. Known aliases are mapped to canonical identifiers.
        4. If obj_type is missing, unrecognized, malformed, or natural language,
           an intentional niche-specific procedural fallback is returned (never generic beige sphere).
        """
        from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
        adapter = NicheVisualAdapterRegistry.get_adapter(niche)
        niche_fallback = adapter.supported_3d_objects[0] if adapter.supported_3d_objects else "abstract_geometry_3d"

        if not obj_type or not isinstance(obj_type, str):
            return niche_fallback

        val = obj_type.strip()
        if not val or val.lower() in ("unknown", "generic", "auto", "none"):
            return niche_fallback

        # Strictly reject natural-language text descriptions:
        # e.g., sentences with spaces, punctuation, or descriptive English prose.
        words = val.split()
        if len(words) > 2 or any(c in val for c in [",", ".", ";", ":", "!", "?", '"', "'", "(", ")"]):
            logger.warning(
                f"[Engine3D] Rejected natural-language description as 3D object type: '{val[:60]}...'. "
                f"Falling back to intentional niche default: '{niche_fallback}'."
            )
            return niche_fallback

        # Check for common prose stop words in short strings (e.g. "a planet", "the chart")
        stop_words = {"a", "an", "the", "in", "on", "at", "to", "for", "with", "from", "by", "of"}
        if any(w.lower() in stop_words for w in words):
            logger.warning(
                f"[Engine3D] Rejected phrase with stop words as 3D object type: '{val}'. "
                f"Falling back to intentional niche default: '{niche_fallback}'."
            )
            return niche_fallback

        # Clean token
        token = val.lower().replace("-", "_").replace(" ", "_")

        # Direct canonical match
        if token in cls.ALL_VALID_3D_OBJECTS:
            return token

        # Alias match
        if token in cls.OBJECT_TYPE_ALIASES:
            return cls.OBJECT_TYPE_ALIASES[token]

        # Check if any canonical name is a substring of token or vice-versa
        for valid_obj in cls.ALL_VALID_3D_OBJECTS:
            if token == valid_obj.replace("_3d", ""):
                return valid_obj

        # If unsupported / unknown, use intentional niche-specific fallback
        logger.warning(
            f"[Engine3D] Unrecognized 3D object type '{val}'. "
            f"Using intentional niche fallback '{niche_fallback}' for niche '{adapter.niche_id}'."
        )
        return niche_fallback

    @classmethod
    def detect_3d_object_type(cls, topic: str = "", niche: str = "") -> str:
        """
        Intelligently select the 3D procedural object based on topic keywords and niche.
        Guarantees:
        1. Non-astrology niches NEVER default to or receive astrology planets (Saturn, Jupiter, etc.).
        2. Unknown topics return 'unknown', NEVER default to 'saturn'.
        """
        from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
        adapter = NicheVisualAdapterRegistry.get_adapter(niche)

        combined = f" {topic} {niche} ".lower()

        def contains_any(keywords):
            for k in keywords:
                pattern = r"\b" + re.escape(k) + r"\b"
                if re.search(pattern, combined):
                    return True
            return False

        # 1. Non-astrology niches first if explicitly specified or resolved
        if adapter.niche_id != "astrology_spirituality" and adapter.niche_id != "custom_neutral":
            # Check topic against adapter's supported 3D objects
            for obj in adapter.supported_3d_objects:
                obj_clean = obj.replace("_3d", "").replace("_", " ")
                if obj_clean in combined or any(k in combined for k in obj_clean.split()):
                    return obj
            # Check topic against vocabulary
            for word in adapter.visual_vocabulary:
                if word in combined:
                    return adapter.supported_3d_objects[0]
            # Default to adapter's primary 3D object (NEVER astrology)
            return adapter.supported_3d_objects[0]

        # 2. Modern Niches keywords in topic (when niche is generic or topic has clear cue)
        if contains_any(["crypto", "bitcoin", "btc", "eth", "ethereum", "web3", "defi", "trading", "stock", "investing", "finance", "money", "wealth", "rich", "passive income"]):
            return "crypto_coin"
        if contains_any(["ai", "artificial intelligence", "tech", "coding", "software", "developer", "robot", "cyber", "machine learning", "cloud", "algorithm", "python"]):
            return "cyber_core"
        if contains_any(["science", "biology", "dna", "genetics", "health", "biohack", "longevity"]):
            return "dna_helix"
        if contains_any(["fitness", "body", "muscle", "workout", "nutrition", "gym", "bodybuilding", "dumbbell", "exercise"]):
            return "dumbbell_3d"
        if contains_any(["mindset", "psychology", "motivation", "success", "discipline", "habits", "focus", "stoic", "stoicism"]):
            return "prism_orb"
        if contains_any(["history", "education", "ancient", "globe", "civilization", "geography"]):
            return "vintage_globe_3d"
        if contains_any(["business", "startup", "revenue", "scale", "sales", "growth"]):
            return "growth_arrow_3d"
        if contains_any(["gaming", "game", "esports", "gamer", "rpg"]):
            return "poly_crystal_3d"

        # 3. Astrology & Spirituality (ONLY when niche is astrology or keywords match)
        if adapter.niche_id == "astrology_spirituality" or contains_any(["astrology", "vedic", "kundli", "horoscope", "zodiac", "rashi", "planet", "graha"]):
            if contains_any(["saturn", "shani", "sade sati", "dhaiya", "neelam", "blue sapphire", "karma", "capricorn", "aquarius", "makar", "kumbh"]):
                return "saturn"
            if contains_any(["jupiter", "guru", "brihaspati", "pukhraj", "yellow sapphire", "sagittarius", "pisces", "dhanu", "meen"]):
                return "jupiter"
            if contains_any(["mars", "mangal", "manglik", "angarak", "coral", "moonga", "aries", "scorpio", "mesh", "vrishchik"]):
                return "mars"
            if contains_any(["sun", "surya", "aditya", "father", "authority", "ruby", "manik", "leo", "simha", "atmakaraka"]):
                return "sun"
            if contains_any(["moon", "chandra", "soma", "mind", "pearl", "moti", "mother", "cancer", "kark", "anxiety", "nakshatra"]):
                return "moon"
            if contains_any(["venus", "shukra", "luxury", "diamond", "heera", "taurus", "libra", "vrishabh", "tula", "romance", "marriage"]):
                return "venus"
            if contains_any(["mercury", "budh", "intellect", "emerald", "panna", "gemini", "virgo", "mithun", "kanya", "communication"]):
                return "mercury"
            if contains_any(["rahu", "north node", "eclipse", "illusion", "obsession", "maya", "gomed", "hessonite", "kal sarp"]):
                return "rahu"
            if contains_any(["ketu", "south node", "detachment", "moksha", "cat's eye", "cats eye", "lehsunia"]):
                return "ketu"
            if contains_any(["astrology", "vedic", "kundli", "horoscope", "zodiac", "rashi", "planet", "graha"]):
                return "earth"

        # 4. Unknown / Neutral Fallback: NEVER default to saturn
        return "unknown"

    @staticmethod
    def create_space_backdrop(width: int, height: int, t: float = 0.0, style: str = "space") -> Image.Image:
        """Render a deep celestial space background with subtle multi-layer star parallax or theme style."""
        if style == "crypto":
            # Dark obsidian luxury background with floating gold bokeh
            base = Image.new("RGBA", (width, height), (10, 8, 12, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(400, 0, -20):
                alpha = int(35 * (1 - (r / 400) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(160, 120, 20, alpha))
            rng = random.Random(42)
            for _ in range(70):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + int(t * 12)) % height
                s_sz = rng.randint(2, 5)
                draw.ellipse([sx, sy, sx + s_sz, sy + s_sz], fill=(255, 215, 80, rng.randint(80, 200)))
            return base

        elif style == "cyber":
            # Dark slate background with digital cyan glow and matrix grid
            base = Image.new("RGBA", (width, height), (6, 10, 18, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(420, 0, -20):
                alpha = int(40 * (1 - (r / 420) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(0, 140, 200, alpha))
            rng = random.Random(77)
            for _ in range(60):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + int(t * 18)) % height
                draw.rectangle([sx, sy, sx + 2, sy + rng.randint(4, 10)], fill=(0, 255, 230, rng.randint(60, 180)))
            return base

        elif style == "athletic":
            # Dark carbon fiber / iron mesh with energetic crimson/amber backlight
            base = Image.new("RGBA", (width, height), (12, 10, 14, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(430, 0, -20):
                alpha = int(45 * (1 - (r / 430) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(220, 60, 30, alpha))
            rng = random.Random(108)
            for _ in range(55):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) - int(t * 22)) % height
                s_sz = rng.randint(2, 4)
                draw.ellipse([sx, sy, sx + s_sz, sy + s_sz], fill=(255, 140, 40, rng.randint(100, 220)))
            return base

        elif style == "clinical":
            # Deep scientific navy with cyan cellular halo
            base = Image.new("RGBA", (width, height), (8, 15, 26, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(420, 0, -20):
                alpha = int(38 * (1 - (r / 420) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(16, 160, 180, alpha))
            rng = random.Random(204)
            for _ in range(45):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + int(t * 10)) % height
                s_sz = rng.randint(3, 7)
                draw.ellipse([sx, sy, sx + s_sz, sy + s_sz], fill=(60, 220, 210, rng.randint(60, 160)))
            return base

        elif style == "sepia":
            # Antique parchment dark study background with golden amber glow
            base = Image.new("RGBA", (width, height), (22, 16, 12, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(420, 0, -20):
                alpha = int(42 * (1 - (r / 420) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(190, 130, 40, alpha))
            rng = random.Random(314)
            for _ in range(50):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + int(t * 8)) % height
                s_sz = rng.randint(2, 4)
                draw.ellipse([sx, sy, sx + s_sz, sy + s_sz], fill=(230, 185, 90, rng.randint(70, 180)))
            return base

        elif style == "studio":
            # Clean dark slate modern studio backdrop with silver-blue halo
            base = Image.new("RGBA", (width, height), (14, 17, 22, 255))
            draw = ImageDraw.Draw(base)
            glow_center = (width // 2, int(height * 0.42))
            for r in range(420, 0, -20):
                alpha = int(35 * (1 - (r / 420) ** 1.8))
                draw.ellipse([glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r], fill=(60, 90, 130, alpha))
            rng = random.Random(404)
            for _ in range(40):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + int(t * 9)) % height
                s_sz = rng.randint(2, 5)
                draw.ellipse([sx, sy, sx + s_sz, sy + s_sz], fill=(200, 220, 240, rng.randint(60, 150)))
            return base

        # Default: Deep celestial indigo-black canvas
        base = Image.new("RGBA", (width, height), (6, 4, 16, 255))
        draw = ImageDraw.Draw(base)

        # Cosmic focal nebula glow
        glow_center = (width // 2, int(height * 0.42))
        for r in range(450, 0, -15):
            alpha = int(45 * (1 - (r / 450) ** 1.8))
            draw.ellipse(
                [glow_center[0] - r, glow_center[1] - r, glow_center[0] + r, glow_center[1] + r],
                fill=(90, 35, 160, alpha),
            )

        # 3D Parallax Starfield (3 depth planes)
        rng = random.Random(1337)
        for layer in range(3):
            drift_speed = (layer + 1) * 4.0
            y_shift = int(t * drift_speed) % height
            star_count = 60 + layer * 40
            star_size = layer + 1
            opacity = 100 + layer * 60

            for _ in range(star_count):
                sx = rng.randint(0, width)
                sy = (rng.randint(0, height) + y_shift) % height
                draw.ellipse(
                    [sx, sy, sx + star_size, sy + star_size],
                    fill=(255, 255, 255, opacity),
                )

        return base

    @staticmethod
    def render_3d_sphere(
        radius: int = 240,
        t: float = 0.0,
        planet_type: str = "saturn",
        light_dir: Tuple[float, float, float] = (-0.6, -0.4, 0.7),
    ) -> Tuple[Image.Image, np.ndarray, np.ndarray, np.ndarray]:
        """
        Render a mathematically shaded 3D textured planet sphere or 3D thematic object.
        Returns:
        - Image (RGBA)
        - nx, ny, nz surface normal grids
        """
        d = radius * 2
        y, x = np.mgrid[-radius:radius, -radius:radius]
        dist_sq = x**2 + y**2
        mask = dist_sq <= radius**2

        nx = np.zeros_like(x, dtype=np.float32)
        ny = np.zeros_like(y, dtype=np.float32)
        nz = np.zeros_like(x, dtype=np.float32)

        nx[mask] = x[mask] / radius
        ny[mask] = y[mask] / radius
        nz[mask] = np.sqrt(np.maximum(0.0, 1.0 - (x[mask]**2 + y[mask]**2) / (radius**2)))

        # Directional Lighting (Diffuse + Specular)
        lx, ly, lz = light_dir
        norm_l = math.sqrt(lx**2 + ly**2 + lz**2)
        lx, ly, lz = lx / norm_l, ly / norm_l, lz / norm_l

        dot = np.maximum(0.0, nx * lx + ny * ly + nz * lz)
        ambient = 0.12
        light_intensity = ambient + (1.0 - ambient) * dot

        # Limb Darkening (Fresnel effect on edge of 3D sphere)
        fresnel = np.power(nz, 0.7)
        light_intensity = light_intensity * fresnel

        # Planet Latitude Bands (texture mapping onto 3D sphere)
        theta = np.arcsin(np.clip(ny, -1.0, 1.0))
        rotation_angle = t * 0.8
        phi = np.arctan2(nx, nz) + rotation_angle

        # -------------------------------------------------------------
        # PROCEDURAL 3D SHADER PALETTES
        # -------------------------------------------------------------
        if planet_type == "saturn":
            # Golden gas giant bands: ochre, honey, amber, pale ivory
            band_freq = 14.0
            wave = np.sin(theta * band_freq) * 0.5 + 0.5
            swirl = np.sin(phi * 4.0 + theta * 6.0) * 0.1
            base_r = 230.0 + 25.0 * wave - 20.0 * swirl
            base_g = 180.0 + 35.0 * wave - 15.0 * swirl
            base_b = 95.0 + 40.0 * wave

        elif planet_type == "jupiter":
            # Swirling cream, terracotta, and deep mocha storm bands + Great Red Spot
            band1 = np.sin(theta * 18.0 + np.sin(phi * 3.0) * 0.25) * 0.5 + 0.5
            band2 = np.sin(theta * 36.0 + phi * 2.0) * 0.5 + 0.5
            base_r = 215.0 + 30.0 * band1
            base_g = 145.0 + 35.0 * band1
            base_b = 95.0 + 30.0 * band2

        elif planet_type == "mars":
            # Rust-red iron crust + dark basalt Syrtis Major basins
            crater_noise = np.sin(phi * 7.0) * np.cos(theta * 8.0) * 0.5 + np.sin(phi * 15.0 + theta * 12.0) * 0.25
            mare = np.sin(phi * 3.0 + 1.0) * np.sin(theta * 4.0)
            is_dark = (mare > 0.2).astype(np.float32)
            base_r = 215.0 + 30.0 * crater_noise - 60.0 * is_dark
            base_g = 65.0 + 20.0 * crater_noise - 30.0 * is_dark
            base_b = 35.0 + 15.0 * crater_noise - 15.0 * is_dark

        elif planet_type == "sun":
            # Radiant solar plasma flares and pulsing convection granulation
            pulse = np.sin(t * 3.0) * 0.15
            plasma = np.sin(phi * 8.0 + t * 2.0) * np.sin(theta * 8.0) * 0.5 + 0.5
            base_r = 255.0
            base_g = 185.0 + 50.0 * plasma + 20.0 * pulse
            base_b = 40.0 + 40.0 * plasma

        elif planet_type == "moon":
            # Pearl silver/white highlands + dark basalt lunar maria plains
            crater_field = np.sin(phi * 6.0) * np.cos(theta * 5.0) + 0.5 * np.sin(phi * 18.0 + theta * 14.0)
            lunar_maria = (np.sin(phi * 2.5 + 0.8) * np.sin(theta * 3.0) > 0.15).astype(np.float32)
            highland_val = 215.0 + 30.0 * crater_field
            luma = highland_val * (1.0 - 0.42 * lunar_maria)
            base_r = luma
            base_g = luma * 0.98
            base_b = luma * 1.02

        elif planet_type == "venus":
            # Luminous mother-of-pearl cream & amber swirling sulfuric clouds
            cloud = np.sin(theta * 8.0 + phi * 2.5 + np.sin(phi * 5.0) * 0.3) * 0.5 + 0.5
            base_r = 245.0 + 10.0 * cloud
            base_g = 225.0 + 20.0 * cloud
            base_b = 165.0 + 30.0 * cloud

        elif planet_type == "mercury":
            # Emerald-crystalline metallic crust with high-contrast crater terrain
            craters = np.sin(phi * 12.0) * np.sin(theta * 12.0) * 0.5 + 0.5
            base_r = 70.0 + 40.0 * craters
            base_g = 175.0 + 50.0 * craters
            base_b = 135.0 + 40.0 * craters

        elif planet_type == "rahu":
            # Deep obsidian shadow eclipse orb with violet limb corona
            shadow_core = 20.0 + 15.0 * (nz ** 2)
            swirl = np.sin(phi * 8.0 - t * 2.5) * np.sin(theta * 6.0) * 0.5 + 0.5
            base_r = shadow_core + 50.0 * (1.0 - nz) + 20.0 * swirl
            base_g = shadow_core * 0.6
            base_b = shadow_core + 110.0 * (1.0 - nz) + 40.0 * swirl

        elif planet_type == "ketu":
            # Dark meteor crust with glowing crimson molten magma veins
            crust_noise = np.abs(np.sin(phi * 10.0 + theta * 8.0))
            is_magma = (crust_noise < 0.22).astype(np.float32)
            base_r = 60.0 * (1.0 - is_magma) + 255.0 * is_magma
            base_g = 35.0 * (1.0 - is_magma) + 110.0 * is_magma
            base_b = 30.0 * (1.0 - is_magma) + 20.0 * is_magma

        elif planet_type == "earth":
            # Azure oceans, emerald/ochre landmasses, and white atmospheric clouds
            continents = (np.sin(phi * 3.0 + np.sin(theta * 4.0) * 0.8) * np.cos(theta * 2.0) > 0.1).astype(np.float32)
            clouds = (np.sin(phi * 7.0 + theta * 5.0 + t * 0.5) > 0.45).astype(np.float32)
            surf_r = 20.0 * (1.0 - continents) + 45.0 * continents
            surf_g = 75.0 * (1.0 - continents) + 140.0 * continents
            surf_b = 185.0 * (1.0 - continents) + 70.0 * continents
            base_r = surf_r * (1.0 - clouds) + 245.0 * clouds
            base_g = surf_g * (1.0 - clouds) + 245.0 * clouds
            base_b = surf_b * (1.0 - clouds) + 255.0 * clouds

        elif planet_type == "crypto_coin":
            # 3D Rotating Metallic Gold Coin with raised rim and specular glint
            r_norm = np.sqrt(x**2 + y**2) / radius
            rim = ((r_norm > 0.78) & (r_norm < 0.96)).astype(np.float32)
            angle = np.arctan2(y, x) + rotation_angle
            specular_flash = np.maximum(0.0, np.cos(angle - 0.75)) ** 6
            base_r = 255.0 * (0.85 + 0.15 * rim) + 60.0 * specular_flash
            base_g = 195.0 * (0.85 + 0.15 * rim) + 50.0 * specular_flash
            base_b = 45.0 + 30.0 * rim + 30.0 * specular_flash

        elif planet_type in ("cyber_core", "data_stream_3d"):
            # 3D Glowing Neon Cybernetic Core with digital wireframe grid
            lat_grid = np.abs(np.sin(theta * 14.0)) < 0.16
            lon_grid = np.abs(np.sin(phi * 14.0)) < 0.16
            grid = (lat_grid | lon_grid).astype(np.float32)
            base_r = 15.0 * (1.0 - grid) + 0.0 * grid
            base_g = 30.0 * (1.0 - grid) + 240.0 * grid
            base_b = 60.0 * (1.0 - grid) + 255.0 * grid

        elif planet_type in ("dna_helix", "molecule_3d", "brain_synapse_3d", "cellular_sphere_3d"):
            # 3D Double Helix Bio-luminescent Energy Orb
            dna_wave = np.sin(phi * 6.0 + theta * 10.0) * 0.5 + 0.5
            base_r = 20.0 + 30.0 * dna_wave
            base_g = 180.0 + 60.0 * dna_wave
            base_b = 210.0 + 40.0 * (1.0 - dna_wave)

        elif planet_type in ("prism_orb", "stoic_bust_3d", "chess_king_3d", "labyrinth_3d"):
            # 3D Crystalline Gemstone refracting violet-rose hues
            facet = np.sin(phi * 5.0) * np.cos(theta * 5.0)
            base_r = 190.0 + 60.0 * facet
            base_g = 120.0 + 80.0 * np.sin(theta * 6.0)
            base_b = 240.0 + 15.0 * facet

        elif planet_type in ("dumbbell_3d", "kettlebell_3d", "protein_shaker_3d", "anatomical_muscle_3d"):
            # 3D Textured Cast Iron & Chrome Dumbbell / Plate
            r_norm = np.sqrt(x**2 + y**2) / radius
            rim = ((r_norm > 0.74) & (r_norm < 0.96)).astype(np.float32)
            angle = np.arctan2(y, x) + rotation_angle
            knurl = np.sin(angle * 28.0) * 0.15
            specular = np.maximum(0.0, np.cos(angle - 0.6)) ** 8
            base_r = 50.0 + 130.0 * rim + 180.0 * specular + 25.0 * knurl
            base_g = 55.0 + 135.0 * rim + 185.0 * specular + 25.0 * knurl
            base_b = 60.0 + 145.0 * rim + 195.0 * specular + 25.0 * knurl

        elif planet_type in ("vintage_globe_3d", "roman_pillar_3d", "ancient_scroll_3d"):
            # Antique sepia parchment globe with continents & meridian coordinate lines
            continents = (np.sin(phi * 3.5 + np.sin(theta * 4.0) * 0.7) * np.cos(theta * 2.5) > 0.15).astype(np.float32)
            lat_grid = (np.abs(np.sin(theta * 12.0)) < 0.10).astype(np.float32)
            lon_grid = (np.abs(np.sin(phi * 12.0)) < 0.10).astype(np.float32)
            grid = np.maximum(lat_grid, lon_grid)
            base_r = (210.0 * (1.0 - continents) + 140.0 * continents) * (1.0 - grid * 0.3) + 215.0 * grid
            base_g = (180.0 * (1.0 - continents) + 105.0 * continents) * (1.0 - grid * 0.3) + 170.0 * grid
            base_b = (130.0 * (1.0 - continents) + 65.0 * continents) * (1.0 - grid * 0.3) + 70.0 * grid

        elif planet_type in ("growth_arrow_3d", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d", "startup_rocket_3d", "skyscraper_tower_3d"):
            # Glowing emerald-green / gold financial trajectory core with pulse waves
            trend = np.sin(phi * 4.0 + theta * 5.0 + t * 2.5) * 0.5 + 0.5
            rings = np.sin(np.sqrt(x**2 + y**2) / radius * 16.0 - t * 4.0) * 0.5 + 0.5
            base_r = 30.0 + 40.0 * trend + 180.0 * (rings ** 4)
            base_g = 215.0 + 40.0 * trend + 40.0 * rings
            base_b = 110.0 + 30.0 * trend

        elif planet_type in ("poly_crystal_3d", "game_controller_3d", "arcade_token_3d"):
            # Low-poly faceted iridescent gamer crystal (neon magenta, cyan, violet)
            facets = np.floor((phi + math.pi) / (math.pi / 4.0)) + np.floor((theta + math.pi/2.0) / (math.pi / 4.0))
            is_odd = (facets % 2 == 0).astype(np.float32)
            glint = np.maximum(0.0, np.cos(phi * 3.0 - theta * 2.0)) ** 4
            base_r = 175.0 + 80.0 * is_odd + 60.0 * glint
            base_g = 45.0 + 185.0 * (1.0 - is_odd) * 0.7 + 60.0 * glint
            base_b = 245.0 + 10.0 * is_odd + 70.0 * glint

        elif planet_type in ("abstract_geometry_3d", "quantum_cube_3d", "neural_network_3d"):
            # Dual-toned titanium & platinum geometric core with dynamic kinetic ripples
            ripple = np.sin(np.sqrt(x**2 + y**2) / radius * 12.0 - t * 3.0) * 0.5 + 0.5
            swirl = np.sin(phi * 6.0 + theta * 6.0) * 0.5 + 0.5
            base_r = 185.0 + 70.0 * ripple
            base_g = 165.0 + 60.0 * swirl
            base_b = 205.0 + 45.0 * (1.0 - ripple)

        else:
            # Fallback procedural shader: Dynamic iridescent platinum-indigo kinetic core
            # NEVER renders a dead flat beige sphere!
            ripple = np.sin(np.sqrt(x**2 + y**2) / radius * 14.0 - t * 3.5) * 0.5 + 0.5
            swirl = np.sin(phi * 7.0 + theta * 7.0 + t * 1.5) * 0.5 + 0.5
            base_r = 160.0 + 75.0 * ripple
            base_g = 140.0 + 80.0 * swirl
            base_b = 230.0 + 25.0 * (1.0 - ripple)

        # Apply lighting intensity
        img_r = np.clip(base_r * light_intensity, 0, 255).astype(np.uint8)
        img_g = np.clip(base_g * light_intensity, 0, 255).astype(np.uint8)
        img_b = np.clip(base_b * light_intensity, 0, 255).astype(np.uint8)
        img_a = (mask * 255).astype(np.uint8)

        rgba = np.stack([img_r, img_g, img_b, img_a], axis=-1)
        planet_img = Image.fromarray(rgba, mode="RGBA")

        return planet_img, nx, ny, nz

    @staticmethod
    def render_saturn_rings(
        outer_width: int,
        outer_height: int,
        tilt_deg: float = 26.0,
        inner_r: int = 300,
        outer_r: int = 490,
        center: Tuple[int, int] = (540, 800),
        front_only: bool = False,
        back_only: bool = False,
    ) -> Image.Image:
        """
        Render 3D tilted concentric rings with perspective, Cassini gap, and transparency.
        Can render either back_only (behind planet disk) or front_only (in front of disk).
        """
        img = Image.new("RGBA", (outer_width, outer_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        tilt_rad = math.radians(tilt_deg)
        cx, cy = center
        y_scale = math.sin(tilt_rad)

        for r in range(outer_r, inner_r, -2):
            # Cassini Division gap (space between ring A and ring B)
            is_cassini = (395 <= r <= 412)
            if is_cassini:
                continue

            rx = r
            ry = int(r * y_scale)

            # Opacity variation across rings
            alpha = 180 if r > 412 else 220
            color = (225, 195, 130, alpha) if r > 412 else (245, 215, 150, alpha)

            bbox = [cx - rx, cy - ry, cx + rx, cy + ry]

            if front_only:
                # Lower half (y > cy) passes in front of the planet
                draw.arc(bbox, start=0, end=180, fill=color, width=3)
            elif back_only:
                # Upper half (y <= cy) passes behind the planet
                draw.arc(bbox, start=180, end=360, fill=color, width=3)
            else:
                draw.ellipse(bbox, outline=color, width=2)

        return img

    # Memory cache for smooth 3D rotation frames
    _rotation_cache: Dict[str, List[Image.Image]] = {}

    @classmethod
    def preload_3d_rotation_cache(cls, planet_type: str = "saturn", steps: int = 24, radius: int = 240):
        """Pre-compute 360-degree rotation sequence for blazing fast 30fps rendering."""
        cache_key = f"{planet_type}_{radius}_{steps}"
        if cache_key in cls._rotation_cache:
            return cls._rotation_cache[cache_key]

        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 0.8)
            img, _, _, _ = cls.render_3d_sphere(radius=radius, t=t_rot, planet_type=planet_type)
            frames.append(img)

        cls._rotation_cache[cache_key] = frames
        return frames

    @classmethod
    def render_composite_3d_planet_frame(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        planet_type: str = "saturn",
        center: Optional[Tuple[int, int]] = None,
        radius: int = 240,
        use_cache: bool = False,
        bg_style: Optional[str] = None,
        light_dir: Optional[Tuple[float, float, float]] = None,
        secondary_subjects: Optional[List[str]] = None,
        niche: str = "",
    ) -> Image.Image:
        """
        Assemble the complete 3D scene frame:
        1. 3D Parallax Space Background (or themed backdrop)
        2. Dynamic time-dependent lighting computation
        3. Background secondary 3D subjects (depth-sorted)
        4. Back half of 3D inclined Rings (if Saturn)
        5. 3D Shaded Rotating Primary Object
        6. Atmospheric / Specular Limb Glow
        7. Front half of 3D inclined Rings (if Saturn)
        8. Foreground secondary 3D subjects (depth-sorted)
        """
        center_pos = center or (width // 2, int(height * 0.42))
        cx, cy = center_pos

        # Choose backdrop style
        if bg_style:
            b_style = bg_style
        elif planet_type in ("crypto_coin", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d"):
            b_style = "crypto"
        elif planet_type in ("cyber_core", "neural_network_3d", "quantum_cube_3d", "poly_crystal_3d", "game_controller_3d"):
            b_style = "cyber"
        elif planet_type in ("dumbbell_3d", "kettlebell_3d", "protein_shaker_3d", "anatomical_muscle_3d"):
            b_style = "athletic"
        elif planet_type in ("dna_helix", "molecule_3d", "cellular_sphere_3d"):
            b_style = "clinical"
        elif planet_type in ("vintage_globe_3d", "roman_pillar_3d", "ancient_scroll_3d"):
            b_style = "sepia"
        elif planet_type in ("abstract_geometry_3d", "prism_orb"):
            b_style = "studio"
        else:
            b_style = "space"

        # 1. Background
        frame = cls.create_space_backdrop(width, height, t=t, style=b_style)

        # 2. Dynamic time-dependent lighting direction
        if light_dir is None:
            lx = -0.65 * math.cos(0.55 * t) + 0.25 * math.sin(0.4 * t)
            ly = -0.45 + 0.15 * math.sin(0.75 * t)
            lz = 0.75 + 0.18 * math.cos(0.55 * t)
            calc_light = (lx, ly, lz)
        else:
            calc_light = light_dir

        # 3. Compute spatial arrangement of secondary subjects
        sec_render_list = []
        if secondary_subjects:
            valid_secs = [s for s in secondary_subjects if s and s != planet_type][:2]
            for idx_s, sec_raw in enumerate(valid_secs):
                norm_sec = cls.normalize_3d_object_type(sec_raw, niche=niche)
                orbit_speed = 0.9 + idx_s * 0.35
                phase = t * orbit_speed + idx_s * math.pi + 0.6
                
                # Orbit in inclined 3D plane
                orbit_rx = int(radius * 1.55)
                orbit_ry = int(radius * 0.48)
                dx = int(orbit_rx * math.cos(phase))
                dy = int(orbit_ry * math.sin(phase))
                z_depth = math.sin(phase)  # < 0 is behind primary, >= 0 is in front
                
                # Perspective scaling: further elements appear smaller
                p_scale = 0.35 * (1.0 + 0.24 * z_depth)
                s_radius = max(26, int(radius * p_scale))
                s_cx = max(s_radius + 10, min(width - s_radius - 10, cx + dx))
                s_cy = max(s_radius + 10, min(height - s_radius - 10, cy + dy))
                
                sec_render_list.append({
                    "type": norm_sec,
                    "cx": s_cx,
                    "cy": s_cy,
                    "radius": s_radius,
                    "z_depth": z_depth,
                    "t_offset": t * 1.15 + idx_s * 1.2,
                })

        # Render background secondary elements (z_depth < 0)
        for sec_item in [s for s in sec_render_list if s["z_depth"] < 0]:
            sec_img, _, _, _ = cls.render_3d_sphere(
                radius=sec_item["radius"],
                t=sec_item["t_offset"],
                planet_type=sec_item["type"],
                light_dir=calc_light,
            )
            frame.paste(sec_img, (sec_item["cx"] - sec_item["radius"], sec_item["cy"] - sec_item["radius"]), sec_img)

        if planet_type == "saturn":
            # 4. Back rings (depth behind planet)
            back_rings = cls.render_saturn_rings(
                outer_width=width,
                outer_height=height,
                tilt_deg=26.0,
                inner_r=int(radius * 1.25),
                outer_r=int(radius * 2.1),
                center=center_pos,
                back_only=True,
            )
            frame = Image.alpha_composite(frame, back_rings)

        # 5. 3D Shaded Primary Object Sphere
        if use_cache:
            cache = cls.preload_3d_rotation_cache(planet_type=planet_type, steps=24, radius=radius)
            frame_idx = int(t * 8.0) % len(cache)
            planet_img = cache[frame_idx]
        else:
            planet_img, _, _, _ = cls.render_3d_sphere(
                radius=radius,
                t=t,
                planet_type=planet_type,
                light_dir=calc_light,
            )

        planet_x = cx - radius
        planet_y = cy - radius
        frame.paste(planet_img, (planet_x, planet_y), planet_img)

        # 6. Atmospheric / Specular Limb Glow
        glow_colors = {
            "saturn": (180, 140, 255, 90),
            "jupiter": (255, 180, 80, 110),
            "mars": (255, 60, 40, 120),
            "sun": (255, 200, 50, 180),
            "moon": (190, 215, 255, 120),
            "venus": (255, 225, 160, 110),
            "mercury": (50, 230, 170, 110),
            "rahu": (180, 50, 255, 140),
            "ketu": (255, 80, 20, 140),
            "earth": (70, 150, 255, 130),
            "crypto_coin": (255, 215, 0, 130),
            "cyber_core": (0, 240, 255, 140),
            "dna_helix": (40, 240, 180, 130),
            "prism_orb": (220, 100, 255, 130),
            "dumbbell_3d": (255, 90, 40, 110),
            "vintage_globe_3d": (245, 180, 80, 100),
            "growth_arrow_3d": (16, 220, 130, 120),
            "poly_crystal_3d": (220, 50, 255, 130),
            "abstract_geometry_3d": (210, 190, 255, 100),
            "gold_bar_3d": (255, 215, 0, 130),
            "neural_network_3d": (6, 182, 212, 140),
            "quantum_cube_3d": (147, 92, 255, 130),
        }
        glow_color = glow_colors.get(planet_type, (180, 140, 255, 90))

        glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow_layer)
        glow_draw.ellipse(
            [planet_x - 14, planet_y - 14, planet_x + radius * 2 + 14, planet_y + radius * 2 + 14],
            outline=glow_color,
            width=10,
        )
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(16))
        frame = Image.alpha_composite(frame, glow_layer)

        if planet_type == "saturn":
            # 7. Front rings (depth in front of planet)
            front_rings = cls.render_saturn_rings(
                outer_width=width,
                outer_height=height,
                tilt_deg=26.0,
                inner_r=int(radius * 1.25),
                outer_r=int(radius * 2.1),
                center=center_pos,
                front_only=True,
            )
            frame = Image.alpha_composite(frame, front_rings)

        # 8. Render foreground secondary elements (z_depth >= 0)
        for sec_item in [s for s in sec_render_list if s["z_depth"] >= 0]:
            sec_img, _, _, _ = cls.render_3d_sphere(
                radius=sec_item["radius"],
                t=sec_item["t_offset"],
                planet_type=sec_item["type"],
                light_dir=calc_light,
            )
            frame.paste(sec_img, (sec_item["cx"] - sec_item["radius"], sec_item["cy"] - sec_item["radius"]), sec_img)
            
            # Subtle secondary glow
            s_glow = glow_colors.get(sec_item["type"], (180, 140, 255, 70))
            sec_glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            sec_draw = ImageDraw.Draw(sec_glow_layer)
            sec_draw.ellipse(
                [sec_item["cx"] - sec_item["radius"] - 6, sec_item["cy"] - sec_item["radius"] - 6,
                 sec_item["cx"] + sec_item["radius"] + 6, sec_item["cy"] + sec_item["radius"] + 6],
                outline=s_glow,
                width=4,
            )
            sec_glow_layer = sec_glow_layer.filter(ImageFilter.GaussianBlur(8))
            frame = Image.alpha_composite(frame, sec_glow_layer)

        return frame

    @classmethod
    def render_celestial_zodiac_orbits(
        cls,
        width: int,
        height: int,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
    ) -> Image.Image:
        """
        Render 3D inclined planetary orbit tracks with moving planetary nodes (Vedic Grahas).
        """
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx, cy = center or (width // 2, int(height * 0.42))

        # 3 Orbit Planes inclined in 3D perspective
        orbits = [
            {"rx": 360, "ry": 160, "tilt": 18, "color": (255, 215, 0, 110), "speed": 0.4, "label": "Shani", "node_color": (255, 215, 0)},
            {"rx": 440, "ry": 195, "tilt": -12, "color": (147, 92, 255, 90), "speed": -0.6, "label": "Guru", "node_color": (230, 180, 255)},
            {"rx": 520, "ry": 230, "tilt": 32, "color": (239, 68, 68, 80), "speed": 0.3, "label": "Rahu", "node_color": (255, 100, 100)},
        ]

        for orb in orbits:
            rx, ry = orb["rx"], orb["ry"]
            bbox = [cx - rx, cy - ry, cx + rx, cy + ry]
            draw.ellipse(bbox, outline=orb["color"], width=2)

            # Calculate moving 3D node position along orbit
            angle = t * orb["speed"]
            node_x = int(cx + rx * math.cos(angle))
            node_y = int(cy + ry * math.sin(angle))
            nr = 8

            # Glowing planetary node
            draw.ellipse([node_x - nr - 4, node_y - nr - 4, node_x + nr + 4, node_y + nr + 4], fill=orb["node_color"] + (80,))
            draw.ellipse([node_x - nr, node_y - nr, node_x + nr, node_y + nr], fill=orb["node_color"] + (255,))

            # Subtle connecting aspect line to center
            draw.line([(cx, cy), (node_x, node_y)], fill=orb["color"], width=1)

        return img

    # =====================================================================
    # MULTI-THEME 3D PROCEDURAL GENERATORS (GEMSTONES, KUNDLI, YANTRA, ETC.)
    # =====================================================================

    _gemstone_cache: Dict[str, List[Image.Image]] = {}
    _kundli_cache: Dict[str, List[Image.Image]] = {}
    _yantra_cache: Dict[str, List[Image.Image]] = {}
    _zodiac_cache: Dict[str, List[Image.Image]] = {}
    _vortex_cache: Dict[str, List[Image.Image]] = {}

    @classmethod
    def render_3d_gemstone(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
        radius: int = 240,
        gem_type: str = "blue_sapphire",
    ) -> Image.Image:
        """
        Renders a hyper-realistic brilliant-cut 3D crystal gemstone:
        - 3D Floating levitation with Euler pitch, yaw, and roll
        - Realistic multi-faceted crown, star, kite, and pavilion geometry
        - Deep crystal refraction with back-facet light transmission and internal caustics
        - Specular light glints and micro-edge refraction seams (no harsh cartoon wireframe)
        - Soft volumetric atmospheric aura glow
        - Dynamic anamorphic horizontal optical lens flare sweeps
        """
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        cx, cy = center or (width // 2, int(height * 0.42))

        # 3D Floating levitation
        float_y = math.sin(t * 2.0) * 12
        cy += int(float_y)

        # 3D Euler angles
        rot_y = t * 1.5
        rot_x = math.radians(22.0 + 5.0 * math.cos(t * 1.8))
        rot_z = math.radians(4.0 * math.sin(t * 1.2))

        # Luxury Gemstone Photorealistic Palettes
        gem_palettes = {
            "blue_sapphire": {
                "deep": (5, 18, 85),
                "base": (12, 42, 165),
                "mid": (28, 92, 235),
                "high": (95, 185, 255),
                "glint": (235, 248, 255),
                "glow": (30, 85, 255, 75),
            },
            "yellow_sapphire": {
                "deep": (90, 50, 5),
                "base": (180, 115, 10),
                "mid": (245, 180, 25),
                "high": (255, 225, 100),
                "glint": (255, 255, 220),
                "glow": (255, 190, 30, 75),
            },
            "ruby": {
                "deep": (80, 8, 20),
                "base": (160, 15, 45),
                "mid": (230, 35, 75),
                "high": (255, 110, 150),
                "glint": (255, 220, 235),
                "glow": (255, 30, 70, 75),
            },
            "emerald": {
                "deep": (5, 60, 30),
                "base": (12, 120, 65),
                "mid": (25, 195, 115),
                "high": (85, 250, 175),
                "glint": (215, 255, 235),
                "glow": (20, 230, 130, 75),
            },
            "diamond": {
                "deep": (90, 110, 140),
                "base": (140, 165, 200),
                "mid": (205, 225, 250),
                "high": (245, 252, 255),
                "glint": (255, 255, 255),
                "glow": (190, 225, 255, 75),
            },
            "red_coral": {
                "deep": (95, 15, 10),
                "base": (185, 30, 20),
                "mid": (235, 60, 45),
                "high": (255, 120, 105),
                "glint": (255, 220, 215),
                "glow": (235, 50, 35, 75),
            },
            "pearl": {
                "deep": (120, 120, 145),
                "base": (195, 195, 215),
                "mid": (235, 235, 248),
                "high": (250, 250, 255),
                "glint": (255, 255, 255),
                "glow": (210, 215, 245, 75),
            },
        }
        palette = gem_palettes.get(gem_type, gem_palettes["blue_sapphire"])

        # 1. Soft Volumetric Atmospheric Aura Glow behind the gem
        glow_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        g_draw = ImageDraw.Draw(glow_img)
        gr = int(radius * 1.45)
        g_draw.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=palette["glow"])
        glow_img = glow_img.filter(ImageFilter.GaussianBlur(44))
        canvas.paste(glow_img, (0, 0), glow_img)

        # 2. Brilliant-Cut Multi-Faceted Crystal Geometry (12-sided crown)
        n_facets = 12
        r_table = radius * 0.54
        r_crown = radius * 0.82
        r_girdle = radius * 1.00
        h_table = -radius * 0.44
        h_crown = -radius * 0.22
        h_girdle = 0.0
        h_pavilion = radius * 0.85

        cos_y, sin_y = math.cos(rot_y), math.sin(rot_y)
        cos_x, sin_x = math.cos(rot_x), math.sin(rot_x)
        cos_z, sin_z = math.cos(rot_z), math.sin(rot_z)

        def rot3d(x, y, z):
            x1 = x * cos_y + z * sin_y
            z1 = -x * sin_y + z * cos_y
            y2 = y * cos_x - z1 * sin_x
            z2 = y * sin_x + z1 * cos_x
            x3 = x1 * cos_z - y2 * sin_z
            y3 = x1 * sin_z + y2 * cos_z
            fov = 1200.0
            scale = fov / (fov - z2)
            return (cx + x3 * scale, cy + y3 * scale, z2)

        table_pts = [rot3d(r_table * math.cos(2*math.pi*i/n_facets), h_table, r_table * math.sin(2*math.pi*i/n_facets)) for i in range(n_facets)]
        crown_pts = [rot3d(r_crown * math.cos(2*math.pi*(i+0.5)/n_facets), h_crown, r_crown * math.sin(2*math.pi*(i+0.5)/n_facets)) for i in range(n_facets)]
        girdle_pts = [rot3d(r_girdle * math.cos(2*math.pi*i/(n_facets*2)), h_girdle, r_girdle * math.sin(2*math.pi*i/(n_facets*2))) for i in range(n_facets*2)]
        culet = rot3d(0, h_pavilion, 0)

        facets = []
        # Front table facet
        facets.append({"pts": table_pts, "type": "table"})
        # Crown star & kite facets
        for i in range(n_facets):
            i_next = (i + 1) % n_facets
            facets.append({"pts": [table_pts[i], table_pts[i_next], crown_pts[i]], "type": "star"})
            g1 = i * 2
            g2 = (i * 2 + 1) % (n_facets * 2)
            g3 = (i * 2 + 2) % (n_facets * 2)
            facets.append({"pts": [table_pts[i], crown_pts[i], girdle_pts[g1]], "type": "kite"})
            facets.append({"pts": [crown_pts[i], girdle_pts[g2], girdle_pts[g1]], "type": "upper_girdle"})
            facets.append({"pts": [crown_pts[i], girdle_pts[g3], girdle_pts[g2]], "type": "upper_girdle"})

        # Lower pavilion facets
        for i in range(n_facets * 2):
            i_next = (i + 1) % (n_facets * 2)
            facets.append({"pts": [girdle_pts[i], girdle_pts[i_next], culet], "type": "pavilion"})

        # Painter's depth sorting: back to front
        facets.sort(key=lambda f: sum(p[2] for p in f["pts"]) / len(f["pts"]))

        # Dynamic Light Vector (Key Light + Specular Glint Vector)
        lx, ly, lz = -0.55, -0.65, 0.75
        l_len = math.sqrt(lx**2 + ly**2 + lz**2)
        lx, ly, lz = lx / l_len, ly / l_len, lz / l_len

        gem_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(gem_layer)

        dp = palette["deep"]
        bp = palette["base"]
        mp = palette["mid"]
        hp = palette["high"]
        gp = palette["glint"]

        for f in facets:
            pts = f["pts"]
            if len(pts) < 3:
                continue
            v0, v1, v2 = pts[0], pts[1], pts[2]
            ax, ay, az = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            bx, by, bz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]

            nx = ay * bz - az * by
            ny = az * bx - ax * bz
            nz = ax * by - ay * bx
            n_len = math.sqrt(nx**2 + ny**2 + nz**2)
            if n_len > 0.001:
                nx, ny, nz = nx / n_len, ny / n_len, nz / n_len
            else:
                nx, ny, nz = 0.0, 0.0, 1.0

            is_front = nz > 0

            # Diffuse lighting calculation
            dot = max(0.0, nx * lx + ny * ly + nz * lz)

            # Crystal refraction internal caustics
            caustic = 0.5 + 0.5 * math.sin(pts[0][2] * 0.03 + rot_y * 3.0)

            # High-order specular glint
            rz = 2 * (nx * lx + ny * ly + nz * lz) * nz - lz
            spec = max(0.0, rz) ** 18

            if is_front:
                r = int(min(255, bp[0] * (1 - dot) + mp[0] * dot * 0.8 + hp[0] * caustic * 0.3 + gp[0] * spec))
                g = int(min(255, bp[1] * (1 - dot) + mp[1] * dot * 0.8 + hp[1] * caustic * 0.3 + gp[1] * spec))
                b = int(min(255, bp[2] * (1 - dot) + mp[2] * dot * 0.8 + hp[2] * caustic * 0.3 + gp[2] * spec))
                alpha = 245
            else:
                # Translucent back-facet crystal transmission
                r = int(min(255, dp[0] * 0.7 + bp[0] * 0.3 + hp[0] * caustic * 0.2))
                g = int(min(255, dp[1] * 0.7 + bp[1] * 0.3 + hp[1] * caustic * 0.2))
                b = int(min(255, dp[2] * 0.7 + bp[2] * 0.3 + hp[2] * caustic * 0.2))
                alpha = 140

            poly2d = [(p[0], p[1]) for p in pts]
            draw.polygon(poly2d, fill=(r, g, b, alpha))

            # Subtle micro-facet edge highlights (NOT cartoon wireframe lines!)
            if is_front:
                edge_r = min(255, r + 45)
                edge_g = min(255, g + 55)
                edge_b = min(255, b + 65)
                draw.line(poly2d + [poly2d[0]], fill=(edge_r, edge_g, edge_b, 110), width=1)

        # 3. Anamorphic Horizontal Optical Lens Flare Sweep
        flare_time = (t * 2.2) % (math.pi * 2)
        flare_intensity = max(0.0, math.sin(flare_time)) ** 6
        if flare_intensity > 0.05:
            fx, fy = table_pts[0][0], table_pts[0][1]
            flare_w = int(240 * flare_intensity)
            flare_h = int(14 * flare_intensity)
            flare_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            f_draw = ImageDraw.Draw(flare_img)
            # Horizontal optical beam
            f_draw.ellipse([fx - flare_w, fy - flare_h, fx + flare_w, fy + flare_h], fill=(220, 245, 255, int(185 * flare_intensity)))
            f_draw.ellipse([fx - flare_h * 2, fy - flare_w // 2, fx + flare_h * 2, fy + flare_w // 2], fill=(190, 230, 255, int(120 * flare_intensity)))
            # Brilliant white core
            core_r = int(16 * flare_intensity)
            f_draw.ellipse([fx - core_r, fy - core_r, fx + core_r, fy + core_r], fill=(255, 255, 255, int(245 * flare_intensity)))
            flare_img = flare_img.filter(ImageFilter.GaussianBlur(3))
            gem_layer = Image.alpha_composite(gem_layer, flare_img)

        canvas = Image.alpha_composite(canvas, gem_layer)
        return canvas

    @classmethod
    def preload_gemstone_cache(cls, gem_type: str = "blue_sapphire", steps: int = 36, radius: int = 240) -> List[Image.Image]:
        cache_key = f"{gem_type}_{radius}_{steps}"
        if cache_key in cls._gemstone_cache:
            return cls._gemstone_cache[cache_key]
        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 1.2)
            frames.append(cls.render_3d_gemstone(t=t_rot, gem_type=gem_type, radius=radius))
        cls._gemstone_cache[cache_key] = frames
        return frames

    @classmethod
    def render_3d_kundli_chart(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
        size: int = 480,
        highlight_house: int = 8,
    ) -> Image.Image:
        """
        Renders an authentic traditional North Indian Vedic Kundali diamond chart
        with glowing gold sacred grid lines, Sanskrit symbols, and pulsing warning aura on House 8.
        """
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        cx, cy = center or (width // 2, int(height * 0.42))

        bob_y = math.sin(t * 1.8) * 12
        tilt_rad = math.radians(16.0 + 3.0 * math.cos(t * 1.2))

        chart_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(chart_img)

        s, pad = size, 16
        half = s / 2.0

        draw.rectangle([pad, pad, s - pad, s - pad], fill=(12, 10, 24, 210), outline=(212, 175, 55, 220), width=3)

        p_tl, p_tr, p_br, p_bl = (pad, pad), (s - pad, pad), (s - pad, s - pad), (pad, s - pad)
        p_tm, p_rm, p_bm, p_lm = (half, pad), (s - pad, half), (half, s - pad), (pad, half)
        p_center = (half, half)

        draw.line([p_tl, p_br], fill=(212, 175, 55, 200), width=2)
        draw.line([p_tr, p_bl], fill=(212, 175, 55, 200), width=2)
        draw.line([p_tm, p_rm, p_bm, p_lm, p_tm], fill=(212, 175, 55, 240), width=3)

        pulse = 0.5 + 0.5 * math.sin(t * 4.5)
        warn_color = (int(235 + 20 * pulse), int(40 + 20 * pulse), 40, int(140 + 80 * pulse))

        # House 8 in North Indian Kundali (lower-right flank)
        h8_pts = [p_center, p_bm, p_rm]
        draw.polygon(h8_pts, fill=warn_color)
        draw.line(h8_pts + [p_center], fill=(255, 60, 60, 255), width=3)

        f_num = get_font(26, bold=True)
        f_badge = get_font(22, bold=True)
        draw.text((half - 10, half - 70), "1", font=f_num, fill=(255, 215, 0, 230))
        h8_cx = (half + s - pad) / 2 - 12
        h8_cy = (half + s - pad) / 2 + 10
        draw.text((h8_cx - 10, h8_cy - 20), str(highlight_house), font=f_num, fill=(255, 255, 255, 255))
        draw.text((h8_cx - 30, h8_cy + 10), "⚠️ KARMA", font=f_badge, fill=(255, 230, 0, 255))

        draw.text((pad + 12, pad + 10), "ॐ", font=get_font(28, bold=True), fill=(255, 215, 0, 200))
        draw.text((s - pad - 36, pad + 10), "卐", font=get_font(26, bold=True), fill=(255, 215, 0, 200))

        dx = int(math.sin(tilt_rad) * 60)
        dy = int(math.cos(tilt_rad) * size * 0.82)
        quad = [dx, 0, 0, dy, size, dy, size - dx, 0]
        tilted_chart = chart_img.transform((size, int(dy)), Image.Transform.QUAD, quad, resample=Image.Resampling.BICUBIC)

        paste_x = cx - size // 2
        paste_y = int(cy - dy // 2 + bob_y)

        glow_chart = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow_chart)
        glow_draw.ellipse([cx - size // 2 - 40, cy - dy // 2 - 30, cx + size // 2 + 40, cy + dy // 2 + 30], fill=(180, 40, 255, 80))
        glow_chart = glow_chart.filter(ImageFilter.GaussianBlur(32))
        canvas = Image.alpha_composite(canvas, glow_chart)
        canvas.paste(tilted_chart, (paste_x, paste_y), tilted_chart)
        return canvas

    @classmethod
    def preload_kundli_cache(cls, highlight_house: int = 8, steps: int = 24, size: int = 480) -> List[Image.Image]:
        cache_key = f"kundli_{highlight_house}_{steps}_{size}"
        if cache_key in cls._kundli_cache:
            return cls._kundli_cache[cache_key]
        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 4.5)
            frames.append(cls.render_3d_kundli_chart(t=t_rot, size=size, highlight_house=highlight_house))
        cls._kundli_cache[cache_key] = frames
        return frames

    @classmethod
    def render_3d_sacred_yantra(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
        radius: int = 260,
    ) -> Image.Image:
        """
        Renders the sacred 3D Sri Yantra mandala with interlocking golden triangles,
        concentric lotus circles, and divine radiating spiritual particle rays.
        """
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        cx, cy = center or (width // 2, int(height * 0.42))
        draw = ImageDraw.Draw(canvas)

        for i in range(16):
            ang = (2 * math.pi * i / 16) + (t * 0.3)
            b_len = radius * 1.8 + 15 * math.sin(t * 2.0 + i)
            bx = cx + b_len * math.cos(ang)
            by = cy + b_len * math.sin(ang)
            draw.line([(cx, cy), (bx, by)], fill=(255, 215, 0, 60), width=2)

        for r_mult in [1.0, 0.92, 0.84]:
            r = int(radius * r_mult)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 215, 0, 180), width=2)

        n_petals = 16
        rot_lotus = t * 0.2
        for i in range(n_petals):
            ang = (2 * math.pi * i / n_petals) + rot_lotus
            pr = radius * 0.92
            px = cx + pr * math.cos(ang)
            py = cy + pr * math.sin(ang)
            draw.ellipse([px - 14, py - 14, px + 14, py + 14], outline=(255, 223, 100, 140), width=2)

        up_triangles = [
            {"r": radius * 0.72, "w_mult": 1.15, "y_off": 15},
            {"r": radius * 0.58, "w_mult": 1.10, "y_off": 25},
            {"r": radius * 0.44, "w_mult": 1.05, "y_off": 30},
            {"r": radius * 0.30, "w_mult": 1.00, "y_off": 35},
        ]
        for tri in up_triangles:
            r, w_m, y_o = tri["r"], tri["w_mult"], tri["y_off"]
            draw.polygon([(cx, cy - r + y_o), (cx - r * w_m * 0.866, cy + r * 0.5 + y_o), (cx + r * w_m * 0.866, cy + r * 0.5 + y_o)], outline=(255, 215, 0, 220), width=2)

        down_triangles = [
            {"r": radius * 0.78, "w_mult": 1.18, "y_off": -15},
            {"r": radius * 0.65, "w_mult": 1.12, "y_off": -22},
            {"r": radius * 0.52, "w_mult": 1.08, "y_off": -28},
            {"r": radius * 0.38, "w_mult": 1.02, "y_off": -32},
            {"r": radius * 0.24, "w_mult": 0.98, "y_off": -36},
        ]
        for tri in down_triangles:
            r, w_m, y_o = tri["r"], tri["w_mult"], tri["y_off"]
            draw.polygon([(cx, cy + r + y_o), (cx - r * w_m * 0.866, cy - r * 0.5 + y_o), (cx + r * w_m * 0.866, cy - r * 0.5 + y_o)], outline=(255, 180, 50, 220), width=2)

        bindu_r = int(12 + 4 * math.sin(t * 5.0))
        draw.ellipse([cx - bindu_r, cy - bindu_r, cx + bindu_r, cy + bindu_r], fill=(255, 255, 220, 255))
        draw.ellipse([cx - bindu_r - 6, cy - bindu_r - 6, cx + bindu_r + 6, cy + bindu_r + 6], outline=(255, 215, 0, 160), width=2)
        return canvas

    @classmethod
    def preload_yantra_cache(cls, steps: int = 24, radius: int = 260) -> List[Image.Image]:
        cache_key = f"yantra_{radius}_{steps}"
        if cache_key in cls._yantra_cache:
            return cls._yantra_cache[cache_key]
        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 0.3)
            frames.append(cls.render_3d_sacred_yantra(t=t_rot, radius=radius))
        cls._yantra_cache[cache_key] = frames
        return frames

    @classmethod
    def render_3d_zodiac_wheel(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
        radius: int = 270,
    ) -> Image.Image:
        """
        Renders a 3D tilted rotating Kalpurusha Zodiac Wheel with 12 Rashi divisions.
        """
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        cx, cy = center or (width // 2, int(height * 0.42))
        draw = ImageDraw.Draw(canvas)

        zodiac_signs = [
            ("ARIES", "♈"), ("TAURUS", "♉"), ("GEMINI", "♊"), ("CANCER", "♋"),
            ("LEO", "♌"), ("VIRGO", "♍"), ("LIBRA", "♎"), ("SCORPIO", "♏"),
            ("SAGITTARIUS", "♐"), ("CAPRICORN", "♑"), ("AQUARIUS", "♒"), ("PISCES", "♓"),
        ]

        tilt_rad = math.radians(35.0)
        rot_speed = t * 0.4
        r_outer, r_inner = radius, int(radius * 0.72)
        ry_outer, ry_inner = int(r_outer * math.cos(tilt_rad)), int(r_inner * math.cos(tilt_rad))

        draw.ellipse([cx - r_outer, cy - ry_outer, cx + r_outer, cy + ry_outer], outline=(255, 215, 0, 220), width=3)
        draw.ellipse([cx - r_inner, cy - ry_inner, cx + r_inner, cy + ry_inner], outline=(255, 215, 0, 180), width=2)

        font_glyph = get_font(30, bold=True)
        for i, (name, glyph) in enumerate(zodiac_signs):
            angle = (2 * math.pi * i / 12) + rot_speed
            px_out, py_out = cx + r_outer * math.cos(angle), cy + ry_outer * math.sin(angle)
            px_in, py_in = cx + r_inner * math.cos(angle), cy + ry_inner * math.sin(angle)
            draw.line([(px_in, py_in), (px_out, py_out)], fill=(255, 215, 0, 140), width=2)

            mid_ang = angle + (math.pi / 12)
            r_mid, ry_mid = (r_outer + r_inner) / 2.0, (ry_outer + ry_inner) / 2.0
            gx, gy = cx + r_mid * math.cos(mid_ang), cy + ry_mid * math.sin(mid_ang)
            is_front = math.sin(mid_ang) > 0.0
            g_col = (255, 230, 80, 255) if is_front else (180, 180, 190, 110)
            draw.text((gx - 12, gy - 16), glyph, font=font_glyph, fill=g_col)

        cr = 30
        draw.ellipse([cx - cr, cy - int(cr * math.cos(tilt_rad)), cx + cr, cy + int(cr * math.cos(tilt_rad))], fill=(255, 215, 50, 240))
        return canvas

    @classmethod
    def preload_zodiac_cache(cls, steps: int = 36, radius: int = 270) -> List[Image.Image]:
        cache_key = f"zodiac_{radius}_{steps}"
        if cache_key in cls._zodiac_cache:
            return cls._zodiac_cache[cache_key]
        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 0.4)
            frames.append(cls.render_3d_zodiac_wheel(t=t_rot, radius=radius))
        cls._zodiac_cache[cache_key] = frames
        return frames

    @classmethod
    def render_3d_karmic_vortex(
        cls,
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        t: float = 0.0,
        center: Optional[Tuple[int, int]] = None,
        radius: int = 280,
    ) -> Image.Image:
        """
        Renders an intense, swirling 3D cosmic karmic black hole / shadow vortex.
        """
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        cx, cy = center or (width // 2, int(height * 0.42))
        draw = ImageDraw.Draw(canvas)

        n_arms = 4
        for arm in range(n_arms):
            arm_base_ang = (2 * math.pi * arm / n_arms) - (t * 1.8)
            pts = []
            for step in range(25):
                frac = step / 25.0
                r = radius * frac
                ang = arm_base_ang + (frac * 3.5)
                pts.append((cx + r * math.cos(ang), cy + int(r * 0.65 * math.sin(ang))))

            for j in range(len(pts) - 1):
                alpha = int(220 * (j / len(pts)))
                col = (180, 30, 255, alpha) if arm % 2 == 0 else (255, 50, 80, alpha)
                draw.line([pts[j], pts[j + 1]], fill=col, width=int(2 + 4 * (j / len(pts))))

        for r_disk in range(int(radius * 0.6), int(radius * 0.15), -4):
            alpha = int(90 * (1.0 - (r_disk / (radius * 0.6))))
            draw.ellipse([cx - r_disk, cy - int(r_disk * 0.45), cx + r_disk, cy + int(r_disk * 0.45)], fill=(140, 20, 255, alpha))

        bh_r = int(radius * 0.22)
        draw.ellipse([cx - bh_r, cy - int(bh_r * 0.45), cx + bh_r, cy + int(bh_r * 0.45)], fill=(0, 0, 0, 255), outline=(255, 80, 200, 220), width=2)
        return canvas

    @classmethod
    def preload_vortex_cache(cls, steps: int = 24, radius: int = 280) -> List[Image.Image]:
        cache_key = f"vortex_{radius}_{steps}"
        if cache_key in cls._vortex_cache:
            return cls._vortex_cache[cache_key]
        frames = []
        for i in range(steps):
            t_rot = (i / steps) * (2.0 * math.pi / 1.8)
            frames.append(cls.render_3d_karmic_vortex(t=t_rot, radius=radius))
        cls._vortex_cache[cache_key] = frames
        return frames

    @classmethod
    def detect_scene_theme_3d(
        cls,
        scene_idx: int,
        total_scenes: int,
        scene_text: str = "",
        topic: str = "",
        niche: str = "",
    ) -> Dict[str, Any]:
        """
        Intelligently select a distinct 3D visual theme for this specific scene!
        Guarantees:
        - Non-astrology niches use their respective modular visual adapter and NEVER receive astrology items.
        - Astrology niche uses progressive 5-beat narrative mapping (gemstones, kundli, planet, vortex, yantra).
        """
        from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
        adapter = NicheVisualAdapterRegistry.get_adapter(niche)

        # 1. Non-astrology niches use their respective visual adapter:
        if adapter.niche_id != "astrology_spirituality" and adapter.niche_id != "custom_neutral":
            spec = adapter.resolve_scene_visual(
                {"spoken_line": scene_text, "on_screen_text": scene_text},
                topic=topic,
                scene_idx=scene_idx,
                total_scenes=total_scenes,
            )
            return {
                "type": spec.object_3d_type or "abstract_geometry_3d",
                "planet_type": spec.object_3d_type or "abstract_geometry_3d",
                "accent": spec.accent_color,
                "badge": spec.topic_badge or adapter.niche_name.upper(),
                "camera_motion": spec.camera_motion,
                "object_motion": spec.object_motion,
                "lighting": spec.lighting,
                "particle_effects": spec.particle_effects,
                "bg_style": spec.bg_style,
            }

        # 2. Astrology & Spirituality progressive narrative mapping
        combined = f" {topic} {scene_text} {niche} ".lower()

        gem_type = "blue_sapphire"
        has_gem = False
        if any(k in combined for k in ["neelam", "blue sapphire", "sapphire"]):
            gem_type = "blue_sapphire"
            has_gem = True
        elif any(k in combined for k in ["pukhraj", "yellow sapphire", "topaz"]):
            gem_type = "yellow_sapphire"
            has_gem = True
        elif any(k in combined for k in ["ruby", "manik"]):
            gem_type = "ruby"
            has_gem = True
        elif any(k in combined for k in ["emerald", "panna"]):
            gem_type = "emerald"
            has_gem = True
        elif any(k in combined for k in ["diamond", "heera"]):
            gem_type = "diamond"
            has_gem = True
        elif any(k in combined for k in ["gemstone", "ratna", "crystal"]):
            gem_type = "blue_sapphire"
            has_gem = True

        house_num = 8
        m_house = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+house\b", combined)
        if m_house:
            try:
                house_num = int(m_house.group(1))
            except Exception:
                house_num = 8

        primary_planet = cls.detect_3d_object_type(topic=topic, niche=niche)
        if primary_planet == "unknown":
            primary_planet = "saturn"

        if scene_idx == 0:
            if has_gem:
                accent = (35, 95, 235) if gem_type == "blue_sapphire" else (255, 215, 0)
                return {"type": "gemstone_3d", "gem_type": gem_type, "accent": accent, "badge": "GEMSTONE ENERGY", "camera_motion": "dolly_in"}
            elif any(k in combined for k in ["kundli", "chart", "house", "awakening", "placement", "signs", "3 am", "wealth", "drain", "money", "ruin"]):
                return {"type": "kundli_chart_3d", "highlight_house": house_num, "accent": (239, 68, 68), "badge": "KUNDLI SECRET", "camera_motion": "dolly_in"}
            elif any(k in combined for k in ["saturn", "shani", "jupiter", "guru", "mars", "mangal", "venus", "shukra", "sun", "surya", "moon", "rahu", "ketu"]):
                return {"type": "planet_3d", "planet_type": primary_planet, "accent": (255, 215, 0), "badge": "PLANETARY IMPACT", "camera_motion": "orbit_clockwise"}
            else:
                return {"type": "kundli_chart_3d", "highlight_house": 8, "accent": (255, 215, 0), "badge": "VEDIC ASTROLOGY", "camera_motion": "dolly_in"}

        elif scene_idx == 1:
            return {"type": "kundli_chart_3d", "highlight_house": house_num, "accent": (239, 68, 68), "badge": f"HOUSE {house_num} SECRET", "camera_motion": "dolly_in"}

        elif scene_idx == 2:
            return {"type": "planet_3d", "planet_type": primary_planet, "accent": (255, 215, 0), "badge": "GRAHA CONFRONTATION", "camera_motion": "orbit_clockwise"}

        elif scene_idx == 3:
            return {"type": "karmic_vortex_3d", "accent": (168, 85, 247), "badge": "KARMIC CONSEQUENCE", "camera_motion": "tracking_pan"}

        else:
            return {"type": "sacred_yantra_3d", "accent": (255, 215, 0), "badge": "SACRED REMEDY", "camera_motion": "floating_drift"}

    @classmethod
    def render_full_3d_scene_frame(
        cls,
        t: float,
        on_screen_text: str,
        scene_number: int,
        total_scenes: int,
        planet_type: str = "auto",
        topic: str = "",
        niche: str = "",
        width: int = VIDEO_WIDTH,
        height: int = VIDEO_HEIGHT,
        show_orbits: bool = True,
        camera_motion: str = "orbit_clockwise",
        object_motion: str = "axial_rotation",
        lighting: str = "cinematic_chiaroscuro",
        particle_effects: str = "stardust_nebula",
        duration: float = 4.0,
        bg_style: Optional[str] = None,
        accent_color: Optional[Tuple[int, int, int]] = None,
        secondary_subjects: Optional[List[str]] = None,
    ) -> Image.Image:
        """
        Render a fully composited 3D frame ready for continuous video assembly:
        - Time-dependent 3D rotation and continuous camera movement (orbit, dolly-in, pan, drift, close-up, wide-angle, reveal)
        - 3D rotating planet, gemstone, sacred yantra, or thematic object
        - Volumetric god rays & dynamic particle systems
        - 3D inclined planetary orbits with moving nodes
        - Multi-subject spatial depth rendering and consistent lighting
        - Safe-zone viral card & category badge
        """
        base_cx = width // 2
        base_cy = int(height * 0.42)
        base_radius = 240
        frac = min(1.0, max(0.0, t / max(duration, 0.1)))

        # Resolve Theme & Object with strict normalization
        theme_info = {}
        if not planet_type or planet_type in ("auto", "unknown"):
            theme_info = cls.detect_scene_theme_3d(
                scene_idx=scene_number - 1,
                total_scenes=total_scenes,
                scene_text=on_screen_text,
                topic=topic,
                niche=niche,
            )
            raw_t = theme_info.get("planet_type") or theme_info.get("type") or "abstract_geometry_3d"
            resolved_type = cls.normalize_3d_object_type(raw_t, niche=niche)
            gem_type = theme_info.get("gem_type", "emerald")
            house_num = theme_info.get("highlight_house", 8)
            accent = accent_color or theme_info.get("accent", (255, 215, 0))
            badge_text = theme_info.get("badge", niche.upper() if niche else None)
            cam_motion = camera_motion if camera_motion != "orbit_clockwise" else theme_info.get("camera_motion", camera_motion)
            lighting_style = lighting if lighting != "cinematic_chiaroscuro" else theme_info.get("lighting", lighting)
            particle_style = particle_effects if particle_effects != "stardust_nebula" else theme_info.get("particle_effects", particle_effects)
            backdrop_style = bg_style or theme_info.get("bg_style")
        else:
            resolved_type = cls.normalize_3d_object_type(planet_type, niche=niche)
            gem_type = "emerald"
            house_num = 8
            accent = accent_color
            badge_text = niche.upper() if niche else None
            cam_motion = camera_motion
            lighting_style = lighting
            particle_style = particle_effects
            backdrop_style = bg_style

        # Comprehensive Camera Path Motion Suite (smooth, time-dependent, continuous)
        if cam_motion == "orbit_clockwise":
            cx = base_cx + int(32.0 * math.sin(t * 1.1))
            cy = base_cy + int(12.0 * math.cos(t * 1.1))
            radius = base_radius
        elif cam_motion == "orbit_counter_clockwise":
            cx = base_cx - int(32.0 * math.sin(t * 1.1))
            cy = base_cy + int(12.0 * math.cos(t * 1.1))
            radius = base_radius
        elif cam_motion in ("dolly_in", "push_in", "zoom_in"):
            scale = 1.0 + 0.22 * (frac ** 0.95)
            radius = int(base_radius * scale)
            cx = base_cx
            cy = base_cy - int(14.0 * frac)
        elif cam_motion in ("dolly_out", "pull_out", "zoom_out"):
            scale = 1.22 - 0.22 * (frac ** 0.95)
            radius = int(base_radius * scale)
            cx = base_cx
            cy = base_cy + int(14.0 * frac)
        elif cam_motion in ("tracking_pan", "pan_left", "pan_right"):
            pan_direction = -1.0 if "right" in cam_motion else 1.0
            pan_x = int(80.0 * (frac - 0.5) * pan_direction)
            cx = base_cx - pan_x
            cy = base_cy + int(8.0 * math.sin(t * 1.2))
            radius = base_radius
        elif cam_motion == "floating_drift":
            cx = base_cx + int(24.0 * math.sin(t * 1.3))
            cy = base_cy + int(18.0 * math.cos(t * 0.85))
            radius = base_radius
        elif cam_motion in ("close_up", "macro_focus"):
            # Close-up: tight dramatic framing with subtle drifting breath
            scale = 1.38 + 0.08 * math.sin(t * 0.85)
            radius = int(base_radius * scale)
            cx = base_cx + int(12.0 * math.sin(t * 0.7))
            cy = base_cy - int(25.0 + 10.0 * math.cos(t * 0.6))
        elif cam_motion in ("wide_angle", "establishing_wide"):
            # Wide angle: pulled back framing showing broader environment and secondary elements
            scale = 0.76 + 0.05 * math.cos(t * 0.8)
            radius = int(base_radius * scale)
            cx = base_cx + int(15.0 * math.cos(t * 0.9))
            cy = base_cy + int(15.0 + 8.0 * math.sin(t * 0.7))
        elif cam_motion in ("reveal_shot", "dramatic_reveal"):
            # Reveal shot: smooth ease-out upward sweep into centered hero composition
            ease = 1.0 - math.pow(1.0 - frac, 2.5)
            scale = 0.82 + 0.24 * ease
            radius = int(base_radius * scale)
            cx = base_cx + int(14.0 * (1.0 - ease) * math.sin(t * 2.2))
            cy = base_cy + int(130.0 * (1.0 - ease))
        else:
            # Default cinematic subtle living motion
            cx = base_cx + int(14.0 * math.sin(t * 0.9))
            cy = base_cy + int(10.0 * math.cos(t * 0.7))
            radius = base_radius

        # Safe margins clamp to strictly avoid stretching, distortion or boundary clipping
        margin_x = int(radius * 0.7)
        margin_y = int(radius * 0.7)
        cx = max(margin_x, min(width - margin_x, cx))
        cy = max(margin_y, min(height - margin_y, cy))

        # Determine background style
        if not backdrop_style:
            if resolved_type in ("crypto_coin", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d"):
                backdrop_style = "crypto"
            elif resolved_type in ("cyber_core", "neural_network_3d", "quantum_cube_3d", "poly_crystal_3d"):
                backdrop_style = "cyber"
            elif resolved_type in ("dumbbell_3d", "kettlebell_3d", "protein_shaker_3d", "anatomical_muscle_3d"):
                backdrop_style = "athletic"
            elif resolved_type in ("dna_helix", "molecule_3d", "cellular_sphere_3d"):
                backdrop_style = "clinical"
            elif resolved_type in ("vintage_globe_3d", "roman_pillar_3d", "ancient_scroll_3d"):
                backdrop_style = "sepia"
            elif resolved_type in ("abstract_geometry_3d", "prism_orb"):
                backdrop_style = "studio"
            else:
                backdrop_style = "space"

        # 1. Base Backdrop
        frame = cls.create_space_backdrop(width=width, height=height, t=t, style=backdrop_style)

        # 2. Volumetric God Rays
        if lighting_style in ("warm_golden", "volumetric_rays") or particle_style == "golden_bokeh_rays":
            ray_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            r_draw = ImageDraw.Draw(ray_layer)
            ray_osc = 0.55 + 0.45 * math.sin(t * 2.2)
            n_rays = 12
            for i in range(n_rays):
                ray_angle = (i / n_rays) * 2 * math.pi + t * 0.25
                r_len = 650
                rx = cx + int(r_len * math.cos(ray_angle))
                ry = cy + int(r_len * math.sin(ray_angle))
                ray_alpha = int(45 * ray_osc * (0.6 + 0.4 * math.sin(ray_angle * 3.0)))
                r_draw.polygon([(cx, cy), (rx - 25, ry - 25), (rx + 25, ry + 25)], fill=(255, 215, 80, ray_alpha))
            ray_layer = ray_layer.filter(ImageFilter.GaussianBlur(14))
            frame = Image.alpha_composite(frame, ray_layer)

        # 3. Render Center Subject (Planet, Gemstone, Kundli, Yantra, or Thematic 3D Object)
        if resolved_type in ("gemstone_3d", "emerald", "blue_sapphire", "yellow_sapphire", "ruby", "diamond"):
            gem_name = gem_type if resolved_type == "gemstone_3d" else resolved_type
            gem_layer = cls.render_3d_gemstone(width=width, height=height, t=t, center=(cx, cy), radius=radius, gem_type=gem_name)
            frame = Image.alpha_composite(frame, gem_layer)
        elif resolved_type == "kundli_chart_3d":
            k_layer = cls.render_3d_kundli_chart(width=width, height=height, t=t, center=(cx, cy), size=int(radius * 2.0), highlight_house=house_num)
            frame = Image.alpha_composite(frame, k_layer)
        elif resolved_type == "sacred_yantra_3d":
            y_layer = cls.render_3d_sacred_yantra(width=width, height=height, t=t, center=(cx, cy), radius=radius)
            frame = Image.alpha_composite(frame, y_layer)
        elif resolved_type == "zodiac_wheel_3d":
            z_layer = cls.render_3d_zodiac_wheel(width=width, height=height, t=t, center=(cx, cy), radius=radius)
            frame = Image.alpha_composite(frame, z_layer)
        elif resolved_type == "karmic_vortex_3d":
            v_layer = cls.render_3d_karmic_vortex(width=width, height=height, t=t, center=(cx, cy))
            frame = Image.alpha_composite(frame, v_layer)
        else:
            obj_name = "abstract_geometry_3d" if resolved_type in ("unknown", "generic") else resolved_type
            obj_frame = cls.render_composite_3d_planet_frame(
                width=width,
                height=height,
                t=t,
                planet_type=obj_name,
                center=(cx, cy),
                radius=radius,
                use_cache=False,
                bg_style=backdrop_style,
                secondary_subjects=secondary_subjects,
                niche=niche,
            )
            frame = obj_frame

        # 4. Celestial Orbits (only for planetary bodies)
        if show_orbits and resolved_type in ("saturn", "jupiter", "mars", "sun", "moon", "venus", "mercury", "rahu", "ketu", "earth"):
            orbit_layer = cls.render_celestial_zodiac_orbits(width, height, t=t, center=(cx, cy))
            frame = Image.alpha_composite(frame.convert("RGBA"), orbit_layer).convert("RGB")

        # 5. On-screen text card overlay
        from app.video.video_composer import render_scene_overlay
        if not accent:
            accent_map = {
                "saturn": (255, 215, 0),
                "jupiter": (234, 179, 8),
                "mars": (239, 68, 68),
                "sun": (245, 158, 11),
                "moon": (192, 192, 230),
                "venus": (251, 191, 36),
                "mercury": (16, 185, 129),
                "rahu": (168, 85, 247),
                "ketu": (239, 68, 68),
                "earth": (59, 130, 246),
                "crypto_coin": (255, 215, 0),
                "cyber_core": (6, 182, 212),
                "dna_helix": (16, 185, 129),
                "prism_orb": (168, 85, 247),
                "dumbbell_3d": (255, 90, 40),
                "vintage_globe_3d": (245, 180, 80),
                "growth_arrow_3d": (16, 220, 130),
                "poly_crystal_3d": (220, 50, 255),
                "abstract_geometry_3d": (210, 190, 255),
            }
            accent = accent_map.get(resolved_type, (255, 215, 0))

        final_frame = render_scene_overlay(
            bg_image=frame,
            on_screen_text=on_screen_text,
            scene_number=scene_number,
            total_scenes=total_scenes,
            accent_color=accent,
            topic_badge=badge_text,
        )

        return final_frame


if __name__ == "__main__":
    print("Testing Extended 3D Procedural Engine...")
    t_start = time.time()
    test_frame = Engine3D.render_full_3d_scene_frame(
        t=1.5,
        on_screen_text="STOP WEARING PUKHRAJ!",
        scene_number=1,
        total_scenes=5,
        planet_type="jupiter",
        niche="Vedic Astrology",
    )
    test_path = PROJECT_ROOT / "output" / "test_3d_jupiter_scene.jpg"
    test_frame.save(test_path, quality=95)
    print(f"Rendered 3D Scene in {time.time() - t_start:.2f}s -> {test_path}")
