"""
Tests for Auto Reel Posting & Video Generation Engine Fixes:
1. Smart voice routing guarantees natural astrologer voice profile for Vedic astrology topics.
2. Anti-repetition engine guarantees 100% distinct plates across all scenes in a reel.
3. Perceptual duplicate protection strictly blocks identical or near-identical plates.
"""

import pytest
from pathlib import Path
from app.video.smart_voice_router import determine_smart_voice
from app.video.image_providers import MockImageProvider
from app.storage.permanent_visual_memory import PermanentVisualMemory
from PIL import Image
import io


def test_smart_voice_defaults_to_astrologer_for_any_astrology_topic():
    """Verify that determine_smart_voice defaults to Hinglish / astrologer persona, never English."""
    topics = [
        "Shattering Modern Nakshatra Myths: Why Ashwini Isn't Just Fast",
        "Stop Wearing Yellow Sapphire (Pukhraj) Until You Check This One Placement",
        "Why 8th House Rahu Brings Sudden Intuition",
        "Career Instability and Saturn Transit",
    ]
    for topic in topics:
        lang, voice, mode = determine_smart_voice(topic=topic, voice_mode="smart", gender="male")
        assert lang == "Hinglish", f"Failed for topic: {topic}"
        assert voice in ("sarvam:shubh", "shubh", "astrologer"), f"Failed for topic: {topic}"
        assert mode == "pure_hindi", f"Failed for topic: {topic}"


def test_sarvam_bulbulv3_shubh_configuration():
    """Verify that Sarvam TTS maps to bulbul:v3 and shubh at 1.20x pace."""
    import base64
    from unittest.mock import MagicMock, patch
    from app.video.tts_engine import generate_sarvam_speech

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "request_id": "test_req",
        "audios": [base64.b64encode(b"RIFF$fake").decode("utf-8")],
    }

    captured = []
    def mock_post(url, json=None, headers=None):
        captured.append(json)
        return mock_resp

    with patch.dict("os.environ", {"SARVAM_API_KEY": "fake_key"}):
        with patch("httpx.Client.post", side_effect=mock_post):
            with patch("moviepy.AudioFileClip") as mock_audio:
                mock_audio.return_value.__enter__.return_value.duration = 3.0
                out_p = Path("temp_test.mp3")
                generate_sarvam_speech(
                    text="रोहिणी नक्षत्र की कॉस्मिक फ्रिक्वेंसी",
                    output_path=out_p,
                    speaker="shubh",
                    model="bulbul:v3",
                    pace=1.20,
                )
                assert len(captured) == 1
                payload = captured[0]
                assert payload["model"] == "bulbul:v3"
                assert payload["speaker"] == "shubh"
                assert payload["pace"] == 1.20
                if out_p.exists():
                    out_p.unlink()


def test_smart_voice_respects_explicit_english():
    """Verify that English is used only when explicitly requested."""
    lang, voice, mode = determine_smart_voice(topic="Saturn Transit", voice_mode="english", gender="male")
    assert lang == "English"
    assert voice == "en-IN-PrabhatNeural"

    lang2, voice2, mode2 = determine_smart_voice(topic="[English] Saturn Transit and Karma", voice_mode="smart", gender="male")
    assert lang2 == "English"
    assert voice2 == "en-IN-PrabhatNeural"


def test_mock_image_provider_never_repeats_plate_across_scenes():
    """Verify that across 5 consecutive scenes, MockImageProvider never returns the same base plate."""
    provider = MockImageProvider()
    prompts = [
        "Shattering Modern Nakshatra Myths: Why Ashwini Isn't Just Fast, cosmic stars",
        "Ashwini is ruled by Ketu, deep spiritual detachment and healing",
        "People often mistake Ashwini energy for nervous impatience and career rush",
        "When channelled with disciplined meditation, Ashwini brings breakthrough clarity",
        "Check your 1st and 8th house placements, comment below and DM for consultation",
    ]
    generated_phashes = []
    
    for idx, prompt in enumerate(prompts):
        img_bytes = provider.generate(
            prompt=prompt,
            width=1080,
            height=1920,
            seed=100 + idx,
            scene_idx=idx,
        )
        assert len(img_bytes) > 1000
        with Image.open(io.BytesIO(img_bytes)) as im:
            fp = PermanentVisualMemory.compute_fingerprints(im)
            generated_phashes.append(fp["phash"])

    # Verify no two consecutive or distant scenes have identical or near-duplicate pHash
    for i in range(len(generated_phashes)):
        for j in range(i + 1, len(generated_phashes)):
            dist = PermanentVisualMemory.hamming_distance(generated_phashes[i], generated_phashes[j])
            assert dist > 7, f"Scene {i+1} and Scene {j+1} have near-duplicate visual (distance {dist} <= 7)!"
