"""
Dedicated Image Generation Provider Architecture.
Provides unified abstraction for generating brand-new 9:16 vertical photorealistic
images across multiple AI providers:
- Pollinations AI (Flux / SDXL, free, no API key required)
- Google Gemini / Imagen (via google-genai or google.generativeai)
- Hugging Face Inference API
- Mock / Synthetic Provider (Deterministic offline execution for CI/testing)

Key Features:
1. Dynamic provider selection via configuration or environment.
2. Robust error handling, timeouts, exponential backoff retries, and rate-limit detection.
3. Strict API key validation with zero secret leakage in logs.
4. Response payload and image byte validation.
"""

import abc
import hashlib
import io
import logging
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Set, Tuple, Type
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter

logger = logging.getLogger("ImageProviders")


class ImageProviderError(Exception):
    """Base exception for image provider errors."""
    pass


class ProviderConfigError(ImageProviderError):
    """Raised when provider configuration or credentials are missing/invalid."""
    pass


class ProviderTimeoutError(ImageProviderError):
    """Raised when an image generation request times out."""
    pass


class ProviderRateLimitError(ImageProviderError):
    """Raised when an image provider returns 429 Too Many Requests."""
    pass


class ProviderResponseError(ImageProviderError):
    """Raised when an image provider returns an unexpected or corrupted response."""
    pass


def _mask_secret(secret: str) -> str:
    """Safely masks API keys for logging."""
    if not secret:
        return "<EMPTY>"
    if len(secret) <= 8:
        return "***"
    return f"{secret[:4]}...{secret[-4:]}"


class BaseImageProvider(abc.ABC):
    """Abstract base class for all image generation providers."""

    name: str = "base"

    def __init__(
        self,
        model: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
        **kwargs: Any,
    ):
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.extra_kwargs = kwargs

    @abc.abstractmethod
    def validate_config(self) -> None:
        """Validates that necessary credentials and configurations are present."""
        pass

    @abc.abstractmethod
    def generate_image_bytes(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        """Generates and returns raw image bytes."""
        pass

    def generate(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        """
        Executes generation with retry policy and error normalization.
        """
        if not prompt or not prompt.strip():
            raise ImageProviderError("Generation prompt cannot be empty.")

        self.validate_config()
        gen_seed = seed if seed is not None else random.randint(100000, 99999999)
        last_error: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(
                    f"[{self.name}] Generating image (attempt {attempt}/{self.max_retries}, seed={gen_seed}, model={self.model})..."
                )
                raw_bytes = self.generate_image_bytes(
                    prompt=prompt,
                    width=width,
                    height=height,
                    seed=gen_seed,
                    **kwargs,
                )
                if not raw_bytes or len(raw_bytes) < 1000:
                    raise ProviderResponseError(
                        f"Provider {self.name} returned truncated payload ({len(raw_bytes) if raw_bytes else 0} bytes)."
                    )
                return raw_bytes
            except ProviderRateLimitError as rle:
                last_error = rle
                if attempt < self.max_retries:
                    suggested_wait = getattr(rle, "retry_after", None)
                    backoff = float(suggested_wait) + 2.0 if suggested_wait and suggested_wait > 0 else (5.0 * attempt)
                    logger.warning(f"[{self.name}] Rate limit encountered: {rle}. Waiting {backoff:.1f}s before retry (attempt {attempt}/{self.max_retries})...")
                    time.sleep(backoff)
            except ProviderTimeoutError as te:
                last_error = te
                logger.warning(f"[{self.name}] Timeout on attempt {attempt}: {te}")
                if attempt < self.max_retries:
                    time.sleep(1.0 * attempt)
            except ProviderConfigError:
                raise
            except Exception as exc:
                last_error = exc
                logger.warning(f"[{self.name}] Generation attempt {attempt} failed: {exc}")
                if attempt < self.max_retries:
                    time.sleep(1.0 * attempt)

        raise ImageProviderError(
            f"Provider '{self.name}' failed to generate image after {self.max_retries} attempts. Last error: {last_error}"
        )


class PollinationsImageProvider(BaseImageProvider):
    """
    Pollinations AI provider.
    Free, high-speed, 9:16 vertical photorealistic image generation via Flux / SDXL.
    Requires no API key.
    """

    name = "pollinations"

    def __init__(self, model: Optional[str] = None, timeout: int = 12, max_retries: int = 1, **kwargs: Any):
        super().__init__(model=model, timeout=timeout, max_retries=max_retries, **kwargs)

    def validate_config(self) -> None:
        # Pollinations does not require an API key
        pass

    def generate_image_bytes(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        gen_seed = seed if seed is not None else random.randint(100000, 99999999)
        # Clean and optimize prompt for Pollinations
        clean_prompt = prompt.strip()
        if "Negative constraints:" in clean_prompt:
            clean_prompt = clean_prompt.split("Negative constraints:")[0].strip().rstrip(",.")
        if len(clean_prompt) > 450:
            clean_prompt = clean_prompt[:450].rsplit(" ", 1)[0]

        encoded_prompt = urllib.parse.quote(clean_prompt)
        url = (
            f"https://pollinations.ai/prompt/{encoded_prompt}"
            f"?width={width}&height={height}&nologo=true&enhance=true&seed={gen_seed}"
        )

        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "image/jpeg,image/png,image/*",
            },
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                status = getattr(resp, "status", 200)
                if status == 429:
                    raise ProviderRateLimitError("Pollinations API rate limit reached (HTTP 429).")
                if status != 200:
                    raise ProviderResponseError(f"Pollinations HTTP error: status {status}")
                return resp.read()
        except urllib.error.HTTPError as he:
            if he.code in (402, 429):
                retry_header = he.headers.get("Retry-After", "")
                wait_sec = int(retry_header) if retry_header.isdigit() else 35
                rle = ProviderRateLimitError(f"Pollinations rate limit (HTTP {he.code}). Retry-After: {wait_sec}s")
                rle.retry_after = wait_sec
                raise rle
            raise ProviderResponseError(f"Pollinations HTTP error {he.code}: {he.reason}")
        except urllib.error.URLError as ue:
            if "timed out" in str(ue).lower():
                raise ProviderTimeoutError(f"Pollinations request timed out: {ue}")
            raise ProviderResponseError(f"Pollinations network error: {ue}")
        except TimeoutError as te:
            raise ProviderTimeoutError(f"Pollinations connection timed out after {self.timeout}s: {te}")


class GeminiImageProvider(BaseImageProvider):
    """
    Google Gemini / Imagen provider using the official Gemini SDK.
    Generates images via Imagen (e.g., imagen-3.0-generate-002).
    """

    name = "gemini"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 40,
        max_retries: int = 3,
        **kwargs: Any,
    ):
        model_name = model or os.getenv("GEMINI_IMAGE_MODEL", "imagen-3.0-generate-002")
        super().__init__(model=model_name, timeout=timeout, max_retries=max_retries, **kwargs)
        self.api_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()

    def validate_config(self) -> None:
        if not self.api_key:
            raise ProviderConfigError("GEMINI_API_KEY is not set or empty. Cannot use Gemini image provider.")

    def generate_image_bytes(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        self.validate_config()

        # Try google-genai SDK first
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=self.api_key)
            result = client.models.generate_images(
                model=self.model,
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                    aspect_ratio="9:16",
                    output_mime_type="image/jpeg",
                ),
            )
            if result.generated_images:
                img_obj = result.generated_images[0]
                return img_obj.image.image_bytes
        except ImportError:
            pass
        except Exception as exc:
            err_str = str(exc).lower()
            if "429" in err_str or "quota" in err_str or "rate limit" in err_str:
                raise ProviderRateLimitError(f"Gemini image generation rate limit: {exc}")
            raise ProviderResponseError(f"Gemini image generation error: {exc}")

        # Try google.generativeai fallback if available
        try:
            import google.generativeai as gai
            gai.configure(api_key=self.api_key)
            imagen_model = gai.ImageGenerationModel(self.model)
            result = imagen_model.generate_images(
                prompt=prompt,
                number_of_images=1,
                aspect_ratio="9:16",
            )
            if result.images:
                buf = io.BytesIO()
                result.images[0]._pil_image.save(buf, format="JPEG", quality=95)
                return buf.getvalue()
        except ImportError:
            raise ProviderConfigError("Neither 'google-genai' nor 'google-generativeai' SDK is installed.")
        except Exception as exc:
            err_str = str(exc).lower()
            if "429" in err_str or "quota" in err_str or "rate limit" in err_str:
                raise ProviderRateLimitError(f"Gemini/Imagen rate limit: {exc}")
            raise ProviderResponseError(f"Gemini/Imagen generation failed: {exc}")

        raise ProviderResponseError("Gemini returned no generated images.")


class HuggingFaceImageProvider(BaseImageProvider):
    """
    Hugging Face Inference API provider for open diffusion models (e.g. black-forest-labs/FLUX.1-schnell).
    """

    name = "huggingface"

    def __init__(
        self,
        model: Optional[str] = None,
        api_token: Optional[str] = None,
        timeout: int = 35,
        max_retries: int = 3,
        **kwargs: Any,
    ):
        model_name = model or os.getenv("HF_IMAGE_MODEL", "black-forest-labs/FLUX.1-schnell")
        super().__init__(model=model_name, timeout=timeout, max_retries=max_retries, **kwargs)
        self.api_token = (api_token or os.getenv("HF_TOKEN", "") or os.getenv("HUGGINGFACE_TOKEN", "")).strip()

    def validate_config(self) -> None:
        if not self.api_token:
            raise ProviderConfigError("HF_TOKEN is not set or empty. Cannot use HuggingFace image provider.")

    def generate_image_bytes(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        self.validate_config()
        url = f"https://api-inference.huggingface.co/models/{self.model}"
        payload = {
            "inputs": prompt,
            "parameters": {
                "width": width,
                "height": height,
                "seed": seed or random.randint(1000, 999999),
            },
        }
        import json
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json",
                "Accept": "image/jpeg,image/png",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                if resp.status == 429:
                    raise ProviderRateLimitError("Hugging Face API rate limit (HTTP 429).")
                if resp.status != 200:
                    raise ProviderResponseError(f"Hugging Face HTTP {resp.status}")
                return resp.read()
        except urllib.error.HTTPError as he:
            if he.code == 429:
                raise ProviderRateLimitError(f"Hugging Face rate limit: {he}")
            raise ProviderResponseError(f"Hugging Face HTTP error {he.code}: {he.reason}")


class MockImageProvider(BaseImageProvider):
    """
    Deterministic Synthetic Test Provider for offline testing, CI environments,
    and fallback validation without live network dependency.
    Produces unique, high-resolution, decodable 9:16 vertical images.
    """

    name = "mock"
    _used_plates: Set[str] = set()

    def __init__(self, model: str = "mock-canvas", timeout: int = 5, max_retries: int = 1, **kwargs: Any):
        super().__init__(model=model, timeout=timeout, max_retries=max_retries, **kwargs)

    def validate_config(self) -> None:
        pass

    @classmethod
    def _render_from_photo(cls, asset_name: str, width: int, height: int, seed: int, brightness: float = 1.0) -> bytes:
        from config.settings import BASE_DIR
        fp = BASE_DIR / "assets" / "cinematic_broll" / asset_name
        if fp.exists():
            with Image.open(fp) as raw:
                rgb = raw.convert("RGB")
                rw, rh = rgb.size
                boxes = [
                    (0, 0, rw, rh),
                    (0, 0, int(rw * 0.85), int(rh * 0.75)),
                    (int(rw * 0.15), 0, rw, int(rh * 0.75)),
                    (0, int(rh * 0.25), int(rw * 0.85), rh),
                    (int(rw * 0.15), int(rh * 0.25), rw, rh),
                    (int(rw * 0.10), int(rh * 0.10), int(rw * 0.90), int(rh * 0.90)),
                ]
                box = boxes[seed % len(boxes)]
                cropped = rgb.crop(box)
                fitted = ImageOps.fit(cropped, (width, height), Image.Resampling.LANCZOS)
                graded = ImageEnhance.Brightness(fitted).enhance(brightness * (0.94 + (seed % 11) * 0.015))
                graded = ImageEnhance.Contrast(graded).enhance(0.98 + (seed % 7) * 0.02)
                buf = io.BytesIO()
                graded.save(buf, format="JPEG", quality=95)
                return buf.getvalue()
        img = Image.new("RGB", (width, height), (16, 12, 18))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95)
        return buf.getvalue()

    @classmethod
    def _render_semantic_career_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("astrology_consultation_scroll.jpg", width, height, seed, brightness=0.95)

    @classmethod
    def _render_semantic_solitude_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("temple_sanctum_golden_diyas.jpg", width, height, seed, brightness=0.90)

    @classmethod
    def _render_semantic_finance_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("crystal_pyrite_cluster.jpg", width, height, seed, brightness=1.02)

    @classmethod
    def _render_semantic_forest_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("rudraksha_sacred_beads.jpg", width, height, seed, brightness=0.98)

    @classmethod
    def _render_semantic_partnership_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("sacred_temple_oil_lamps.jpg", width, height, seed, brightness=0.95)

    @classmethod
    def _render_semantic_compass_plate(cls, width: int, height: int, seed: int) -> bytes:
        return cls._render_from_photo("astrology_consultation_scroll.jpg", width, height, seed, brightness=0.98)

    def generate_image_bytes(
        self,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        seed: Optional[int] = None,
        **kwargs: Any,
    ) -> bytes:
        from PIL import ImageEnhance, ImageOps
        p_lower = prompt.lower()
        from config.settings import BASE_DIR
        cinematic_dir = BASE_DIR / "assets" / "cinematic_broll"

        s_val = int(seed or time.time_ns() % 100000)

        # Check if actual scene_dict was provided via kwargs to avoid inventing arbitrary scene placements
        actual_scene_dict = kwargs.get("scene_dict") or {"spoken_line": prompt}

        # Remove negative constraints so 'no chart' or 'no planets' doesn't match 'chart' or 'planet'
        p_clean = prompt.split("no text")[0].split("no ")[0].split("avoid:")[0].lower()

        # Semantic Intent Matchers - generate dedicated semantic plates
        if any(k in p_clean for k in ["hourglass", "work desk", "career struggle", "workplace obstacles", "focused perseverance", "desk with an ancient hourglass"]):
            return self._render_semantic_career_plate(width, height, s_val)
        if any(k in p_clean for k in ["solitary contemplative", "distant horizons", "misty tranquil highland", "solitude", "distant misty mountain"]):
            return self._render_semantic_solitude_plate(width, height, s_val)
        if any(k in p_clean for k in ["balance scales", "golden coins", "ledger on an oak table", "financial contemplation", "monetary equilibrium"]):
            return self._render_semantic_finance_plate(width, height, s_val)
        if any(k in p_clean for k in ["cedar forest", "forest canopy", "neural synapse", "biological calm", "revitalizing morning", "dew drops"]):
            return self._render_semantic_forest_plate(width, height, s_val)
        if any(k in p_clean for k in ["silhouettes walking", "partner silhouettes", "sunset horizon", "emotional harmony"]):
            return self._render_semantic_partnership_plate(width, height, s_val)
        if any(k in p_clean for k in ["navigational compass", "parchment navigational chart", "brass compass", "oil lamp"]):
            return self._render_semantic_compass_plate(width, height, s_val)
        if any(k in p_clean for k in ["consultation study", "reverent vedic astrologer", "rolled parchment scroll", "ancient study", "comment shiva"]):
            return self._render_from_photo("astrology_consultation_scroll.jpg", width, height, s_val, brightness=0.98)

        # Match strictly to authentic curated photography based on script prompt
        target_plate = None
        if any(k in p_clean for k in ["rudraksha", "रुद्राक्ष", "mukhi", "मुख"]):
            primary = cinematic_dir / "rudraksha_sacred_beads.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["amethyst", "कटेला", "जामुनिया"]):
            primary = cinematic_dir / "crystal_amethyst_cluster.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["pyrite", "पायराइट"]):
            primary = cinematic_dir / "crystal_pyrite_cluster.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["tourmaline", "टूमलाइन", "टूरमैलीन"]):
            primary = cinematic_dir / "crystal_black_tourmaline.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["tiger", "tigers eye", "टाइगर"]):
            primary = cinematic_dir / "crystal_tigers_eye.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["citrine", "सिट्रीन"]):
            primary = cinematic_dir / "crystal_citrine_quartz.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["carnelian", "कार्नेलियन"]):
            primary = cinematic_dir / "crystal_carnelian.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["selenite", "सेलेनाइट"]):
            primary = cinematic_dir / "crystal_selenite.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["labradorite", "लैब्राडोराइट"]):
            primary = cinematic_dir / "crystal_labradorite.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["aventurine", "एवेंट्यूरिन"]):
            primary = cinematic_dir / "crystal_green_aventurine.jpg"
            target_plate = primary if primary.exists() else None
        elif any(k in p_clean for k in ["quartz", "स्फटिक"]):
            primary = cinematic_dir / "crystal_clear_quartz.jpg"
            target_plate = primary if primary.exists() else None
        # Priority 1: Specific Sacred Gemstones (Strict Precedence over General Kundli/Planets)
        elif any(k in p_clean for k in ["emerald", "panna", "मरकत", "पन्ना"]):
            target_plate = cinematic_dir / "gemstone_emerald.jpg"
        elif any(k in p_clean for k in ["blue sapphire", "neelam", "नीलम"]):
            target_plate = cinematic_dir / "gemstone_blue_sapphire.jpg"
        elif any(k in p_clean for k in ["yellow sapphire", "pukhraj", "पुखराज"]):
            target_plate = cinematic_dir / "gemstone_yellow_sapphire.jpg"
        elif any(k in p_clean for k in ["ruby", "manik", "माणिक"]):
            target_plate = cinematic_dir / "gemstone_ruby.jpg"
        elif any(k in p_clean for k in ["diamond", "heera", "हीरा"]):
            target_plate = cinematic_dir / "gemstone_diamond.jpg"
        elif any(k in p_clean for k in ["pearl", "moti", "मोती"]):
            target_plate = cinematic_dir / "gemstone_pearl.jpg"
        elif any(k in p_clean for k in ["coral", "moonga", "मूंगा"]):
            target_plate = cinematic_dir / "gemstone_red_coral.jpg"
        # Priority 2: Specific Celestial Bodies / Planets & Nakshatras
        elif any(k in p_clean for k in ["saturn", "shani", "शनि"]):
            target_plate = cinematic_dir / "planet_saturn.jpg"
        elif any(k in p_clean for k in ["jupiter", "guru", "बृहस्पति"]):
            target_plate = cinematic_dir / "planet_jupiter.jpg"
        elif any(k in p_clean for k in ["sun", "surya", "सूर्य"]):
            target_plate = cinematic_dir / "planet_sun.jpg"
        elif any(k in p_clean for k in ["mars", "mangal", "मंगल"]):
            target_plate = cinematic_dir / "planet_mars.jpg"
        elif any(k in p_clean for k in ["venus", "shukra", "शुक्र"]):
            target_plate = cinematic_dir / "planet_venus.jpg"
        elif any(k in p_clean for k in ["mercury", "budh", "बुध"]):
            target_plate = cinematic_dir / "planet_mercury.jpg"
        elif any(k in p_clean for k in ["moon", "chandra", "चंद्र"]):
            target_plate = cinematic_dir / "planet_moon.jpg"
        elif any(k in p_clean for k in ["rahu", "राहु"]):
            target_plate = cinematic_dir / "planet_rahu.jpg"
        elif any(k in p_clean for k in ["ketu", "केतु"]):
            target_plate = cinematic_dir / "planet_ketu.jpg"
        elif any(k in p_clean for k in ["nakshatra", "नक्षत्र", "ashwini", "अश्विनी", "constellation", "stars", "celestial", "galaxy", "cosmos"]):
            target_plate = cinematic_dir / "vedic_astrology_parchment_chart.jpg"
        # Priority 3: Sacred Symbols, Fire & Altar
        elif any(k in p_clean for k in ["yantra", "यंत्र", "mandala", "sacred geometry"]):
            target_plate = cinematic_dir / "sacred_geometric_yantra.jpg"
        elif any(k in p_clean for k in ["havan", "fire altar", "यज्ञ", "अग्नि", "hawan"]):
            target_plate = cinematic_dir / "sacred_havan_flame_altar.jpg"
        elif any(k in p_clean for k in ["temple", "mandir", "sanctum", "oil lamp", "diya", "दीपक"]):
            target_plate = cinematic_dir / "sacred_temple_oil_lamps.jpg"
        # Priority 4: Astrological Birth Charts & House Quadrants
        elif any(k in p_clean for k in ["kundli", "birth chart", "कुंडली", "chart", "house", "भाव", "लग्न"]):
            target_plate = cinematic_dir / "authentic_vedic_kundli_parchment.jpg"
        elif any(k in p_clean for k in ["consultation", "परामर्श", "horoscope chart", "reading lamp", "study desk", "scholarly", "guide"]):
            target_plate = cinematic_dir / "astrology_consultation_scroll.jpg"
        else:
            # Clean scholarly consultation desk when no physical entity was named
            target_plate = cinematic_dir / "astrology_consultation_scroll.jpg"

        scene_i = kwargs.get("scene_idx", s_val % 7)
        if scene_i == 0:
            MockImageProvider._used_plates.clear()

        # Strict Anti-Repetition Guard: Never reuse the exact same plate in the same Reel
        if target_plate and target_plate.name in MockImageProvider._used_plates:
            alternatives = [
                cinematic_dir / "vedic_astrology_parchment_chart.jpg",
                cinematic_dir / "authentic_vedic_kundli_parchment.jpg",
                cinematic_dir / "sacred_temple_oil_lamps.jpg",
                cinematic_dir / "sacred_geometric_yantra.jpg",
                cinematic_dir / "crystal_clear_quartz.jpg",
                cinematic_dir / "crystal_pyrite_cluster.jpg",
                cinematic_dir / "planet_moon.jpg",
                cinematic_dir / "sacred_havan_flame_altar.jpg",
                cinematic_dir / "temple_sanctum_golden_diyas.jpg",
                cinematic_dir / "astrology_consultation_scroll.jpg",
                cinematic_dir / "crystal_amethyst_cluster.jpg",
                cinematic_dir / "crystal_citrine_quartz.jpg",
            ]
            for alt in alternatives:
                if alt.exists() and alt.name not in MockImageProvider._used_plates:
                    target_plate = alt
                    break

        if target_plate and target_plate.exists():
            MockImageProvider._used_plates.add(target_plate.name)

        if target_plate and target_plate.exists():
            with Image.open(target_plate) as raw_img:
                raw_rgb = raw_img.convert("RGB")
                rw, rh = raw_rgb.size
                scene_i = kwargs.get("scene_idx", s_val % 7)
                boxes = [
                    (0, 0, rw, rh),
                    (0, 0, int(rw * 0.80), int(rh * 0.70)),
                    (int(rw * 0.20), 0, rw, int(rh * 0.70)),
                    (0, int(rh * 0.30), int(rw * 0.80), rh),
                    (int(rw * 0.20), int(rh * 0.30), rw, rh),
                    (int(rw * 0.15), int(rh * 0.15), int(rw * 0.85), int(rh * 0.85)),
                    (int(rw * 0.25), int(rh * 0.25), int(rw * 0.75), int(rh * 0.75)),
                ]
                box = boxes[scene_i % len(boxes)]
                cropped = raw_rgb.crop(box)
                fitted = ImageOps.fit(cropped, (width, height), Image.Resampling.LANCZOS)
                brightness_factor = 0.90 + ((scene_i * 7 % 25) / 100.0)
                graded = ImageEnhance.Brightness(fitted).enhance(brightness_factor)
                contrast_factor = 0.98 + ((scene_i * 3 % 15) / 100.0)
                graded = ImageEnhance.Contrast(graded).enhance(contrast_factor)
                buf = io.BytesIO()
                graded.save(buf, format="JPEG", quality=95)
                return buf.getvalue()

        # Luxurious dark amber/gold atmospheric fallback (strictly NO geometric lines, circles, or mock text)
        img = Image.new("RGB", (width, height), (16, 12, 22))
        draw = ImageDraw.Draw(img)
        for y in range(0, height, 4):
            factor = y / height
            r = int(16 + factor * 25)
            g = int(12 + factor * 18)
            b = int(22 + factor * 10)
            draw.rectangle([0, y, width, y + 4], fill=(r, g, b))

        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95)
        return buf.getvalue()


_PROVIDER_REGISTRY: Dict[str, Type[BaseImageProvider]] = {
    "pollinations": PollinationsImageProvider,
    "curated": MockImageProvider,
    "gemini": GeminiImageProvider,
    "imagen": GeminiImageProvider,
    "huggingface": HuggingFaceImageProvider,
    "hf": HuggingFaceImageProvider,
    "mock": MockImageProvider,
    "synthetic": MockImageProvider,
}


def get_image_provider(
    provider_name: Optional[str] = None,
    model: Optional[str] = None,
    timeout: Optional[int] = None,
    max_retries: Optional[int] = None,
    **kwargs: Any,
) -> BaseImageProvider:
    """
    Factory function resolving the configured image provider.
    Defaults to 'pollinations' in live environments, or 'mock' when TESTING=true.
    """
    is_testing = (
        os.getenv("TESTING", "").lower() in ("true", "1")
        or os.getenv("MOCK_IMAGE_GEN", "").lower() in ("true", "1")
    )

    from config.settings import IMAGE_PROVIDER, IMAGE_TIMEOUT, IMAGE_MAX_RETRIES, IMAGE_MODEL

    p_name = (provider_name or os.getenv("IMAGE_PROVIDER") or IMAGE_PROVIDER).strip().lower()
    if is_testing and not provider_name:
        p_name = "mock"

    cls = _PROVIDER_REGISTRY.get(p_name)
    if not cls:
        available = ", ".join(sorted(_PROVIDER_REGISTRY.keys()))
        raise ProviderConfigError(f"Unknown image provider '{p_name}'. Available providers: {available}")

    t_out = timeout if timeout is not None else IMAGE_TIMEOUT
    retries = max_retries if max_retries is not None else IMAGE_MAX_RETRIES
    m_name = model if model is not None else (None if p_name in ("mock", "curated") else IMAGE_MODEL)

    return cls(model=m_name, timeout=t_out, max_retries=retries, **kwargs)
