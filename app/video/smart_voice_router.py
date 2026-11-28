import os
import re
from typing import Any, Dict, Tuple
from app.video.pronunciation_preprocessor import (
    ASTRO_CORE_TERMS as ASTRO_DEVNAGARI_MAP,
    PronunciationPreprocessor,
)


def clean_pronunciation_for_hindi(text: str) -> str:
    """
    Substitutes Roman / English astrological keywords with precise Devanagari phonemes
    and cleans formatting symbols to guarantee zero slurring or pronunciation distortion.
    Delegates to PronunciationPreprocessor for unified terminology and prosody.
    """
    return PronunciationPreprocessor.preprocess_for_tts(
        text=text,
        engine="sarvam",
        language="hindi",
    )



def determine_smart_voice(
    topic: str,
    voice_mode: str = "smart",
    gender: str = "male",
) -> Tuple[str, str, str]:
    """
    Smart Voice Switch:
    Selects the optimal language mode, target voice ID, and scriptural prompt profile.
    Default persona is Sarvam Bulbul v3 Shubh at 1.20x pace (Vedic Astrologer).

    Returns:
    - (selected_language, selected_voice_id, script_mode)
    """
    mode = voice_mode.lower().strip()

    if mode in ["astrologer", "vedic", "pandit", "guruji", "shubh", "sarvam"]:
        return "Hinglish", "sarvam:shubh", "pure_hindi"

    if mode in ["hindi", "hi", "hinglish"]:
        voice_id = "sarvam:shubh" if gender == "male" else "hi-IN-SwaraNeural"
        return "Hinglish", voice_id, "pure_hindi"

    if mode in ["english", "en"]:
        voice_id = "en-IN-PrabhatNeural" if gender == "male" else "en-IN-NeerjaNeural"
        return "English", voice_id, "pure_english"

    # SMART AUTOMATIC MODE (Default for Vedic Astrology & Spiritual Content: Hinglish Astrologer)
    t_lower = topic.lower()
    if t_lower.startswith("[english]") or "[english]" in t_lower or "in english" in t_lower:
        voice_id = "en-IN-PrabhatNeural" if gender == "male" else "en-IN-NeerjaNeural"
        return "English", voice_id, "pure_english"

    # By default, all content in our Vedic Astrology channel uses Sarvam bulbul:v3 shubh
    voice_id = "sarvam:shubh" if gender == "male" else "hi-IN-SwaraNeural"
    return "Hinglish", voice_id, "pure_hindi"
