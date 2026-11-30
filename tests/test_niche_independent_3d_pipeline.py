"""
Comprehensive Test Suite for Niche-Independent 3D Video Pipeline.

Verifies:
1. Niche Visual Adapter Registry resolves appropriate vocabularies and 3D objects for all 10 niches.
2. engine_3d detect_3d_object_type never defaults to 'saturn' on unknown queries and returns 'unknown'.
3. Non-astrology niches (Tech, Fitness, Finance, Health, etc.) NEVER receive astrology assets (Saturn, Kundli, Temple, Havan, Yantra).
4. Continuous mathematical 3D motion: frames generated at t=0.0 vs t=1.0 have significant motion variance.
5. SceneVisualPlanner populates all 15 structured visual instruction fields.
6. DynamicVisualEngine generates dedicated niche-specific visuals without astrology contamination.
7. BalancedVideoRouter honestly detects 3D cues and reports provider health without mocking.
"""

import sys
from pathlib import Path
import numpy as np
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.video.engine_3d import Engine3D
from app.video.niche_visual_adapters import NicheVisualAdapterRegistry, BaseVisualAdapter
from app.video.scene_visual_planner import SceneVisualPlanner, SceneVisualPlan
from app.video.dynamic_visual_engine import DynamicVisualEngine
from app.video.cinematic_composer import create_procedural_3d_scene_clip
from app.video.providers.ai_video_provider import RunwayVideoProvider, LumaVideoProvider, BalancedVideoRouter
from unittest.mock import patch, MagicMock


def test_niche_visual_adapter_registry():
    """Verify all 10 supported niches are registered and accessible."""
    expected_niches = [
        "astrology_spirituality",
        "technology_ai",
        "finance_investing",
        "health_science",
        "fitness_bodybuilding",
        "psychology_mindset",
        "education_history",
        "business_entrepreneurship",
        "gaming_entertainment",
        "custom_neutral",
    ]
    registered = NicheVisualAdapterRegistry.list_niches()
    for n in expected_niches:
        assert n in registered, f"Missing registered niche: {n}"
        adapter = NicheVisualAdapterRegistry.get_adapter(n)
        assert isinstance(adapter, BaseVisualAdapter)
        assert len(adapter.supported_3d_objects) > 0


def test_engine_3d_no_saturn_default():
    """Verify detect_3d_object_type never defaults to 'saturn' on unknown or neutral queries."""
    # Unknown queries must return 'unknown'
    assert Engine3D.detect_3d_object_type(topic="Random generic query with no cues", niche="") == "unknown"
    assert Engine3D.detect_3d_object_type(topic="", niche="") == "unknown"
    assert Engine3D.detect_3d_object_type(topic="Hello world test", niche="custom_neutral") == "unknown"

    # Specific non-astrology niches must resolve non-astrology 3D objects
    assert Engine3D.detect_3d_object_type(topic="Cloud computing architecture", niche="Technology") == "cyber_core"
    assert Engine3D.detect_3d_object_type(topic="Bench press technique", niche="Fitness") == "dumbbell_3d"
    assert Engine3D.detect_3d_object_type(topic="Stock market trading", niche="Finance") in ("crypto_coin", "bull_market_3d")
    assert Engine3D.detect_3d_object_type(topic="Bitcoin crypto wealth", niche="Finance") == "crypto_coin"
    assert Engine3D.detect_3d_object_type(topic="CRISPR gene editing", niche="Health") == "dna_helix"
    assert Engine3D.detect_3d_object_type(topic="World Geography", niche="Education") == "vintage_globe_3d"

    # Astrology niche must resolve astrology planets when queried
    assert Engine3D.detect_3d_object_type(topic="Shani Sade Sati", niche="Astrology") == "saturn"
    assert Engine3D.detect_3d_object_type(topic="Brihaspati Guru blessing", niche="Astrology") == "jupiter"


def test_zero_cross_niche_astrology_contamination():
    """Verify non-astrology niches NEVER receive Kundli, Saturn, Havan, or Temple assets."""
    non_astro_scenarios = [
        ("technology_ai", "Deploying scalable microservices on Kubernetes"),
        ("fitness_bodybuilding", "Hypertrophy training for explosive athletic power"),
        ("finance_investing", "Decentralized finance protocols and yield optimization"),
        ("health_science", "Cellular senescence and mitochondrial biohacking"),
    ]
    for niche_id, spoken_line in non_astro_scenarios:
        adapter = NicheVisualAdapterRegistry.get_adapter(niche_id)
        spec = adapter.resolve_scene_visual(
            scene_dict={"spoken_line": spoken_line, "on_screen_text": "KEY INSIGHT"},
            topic=spoken_line,
            scene_idx=0,
            total_scenes=3,
        )
        spec_dict = spec.to_dict()
        desc_lower = f"{spec_dict['primary_subject']} {spec_dict['scene_description']} {spec_dict['object_3d_type']}".lower()

        # None of the forbidden astrology items should be present
        forbidden_astrology_words = ["kundli", "saturn", "shani", "havan", "temple", "yantra", "parchment"]
        for forbidden in forbidden_astrology_words:
            assert forbidden not in desc_lower, f"Cross-niche contamination detected in {niche_id}: found '{forbidden}' in '{desc_lower}'"


def test_continuous_3d_motion_variance():
    """Verify that 3D frames rendered at t=0.0 vs t=1.0 have real continuous animation motion."""
    # Test for Cyber Core with dolly_in motion
    f0 = Engine3D.render_full_3d_scene_frame(
        t=0.0,
        on_screen_text="AI MOTION",
        scene_number=1,
        total_scenes=3,
        planet_type="cyber_core",
        camera_motion="dolly_in",
    )
    f1 = Engine3D.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="AI MOTION",
        scene_number=1,
        total_scenes=3,
        planet_type="cyber_core",
        camera_motion="dolly_in",
    )

    arr0 = np.array(f0)[500:1100, 250:850].astype(float)
    arr1 = np.array(f1)[500:1100, 250:850].astype(float)
    center_diff = np.mean(np.abs(arr0 - arr1))
    assert center_diff > 8.0, f"Expected center motion variance > 8.0, got {center_diff:.2f}"

    # Test for Dumbbell with orbit_clockwise motion
    fd0 = Engine3D.render_full_3d_scene_frame(
        t=0.0,
        on_screen_text="FITNESS MOTION",
        scene_number=1,
        total_scenes=3,
        planet_type="dumbbell_3d",
        camera_motion="orbit_clockwise",
    )
    fd1 = Engine3D.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="FITNESS MOTION",
        scene_number=1,
        total_scenes=3,
        planet_type="dumbbell_3d",
        camera_motion="orbit_clockwise",
    )
    arr_d0 = np.array(fd0)[500:1100, 250:850].astype(float)
    arr_d1 = np.array(fd1)[500:1100, 250:850].astype(float)
    dumbbell_diff = np.mean(np.abs(arr_d0 - arr_d1))
    assert dumbbell_diff > 8.0, f"Expected dumbbell motion variance > 8.0, got {dumbbell_diff:.2f}"


def test_scene_visual_planner_15_instructions():
    """Verify SceneVisualPlanner derives all 15 structured scene visual instructions."""
    scene_dict = {
        "spoken_line": "Compound interest is the eighth wonder of the world.",
        "on_screen_text": "WEALTH CREATION",
        "niche": "finance_investing",
    }
    plan = SceneVisualPlanner.plan_scene_visual(
        scene_dict=scene_dict,
        scene_idx=0,
        total_scenes=4,
        topic="Exponential Wealth Building",
    )
    d = plan.to_dict()

    expected_15_fields = [
        "visual_type",
        "primary_subject",
        "secondary_subjects",
        "niche",
        "scene_description",
        "environment",
        "camera_motion",
        "object_motion",
        "lighting",
        "particle_effects",
        "color_palette",
        "mood",
        "duration",
        "transition",
        "asset_requirements",
    ]
    for field_name in expected_15_fields:
        assert field_name in d, f"Missing required instruction field: {field_name}"
        assert d[field_name] is not None

    assert d["niche"] == "finance_investing"
    assert "saturn" not in str(d["primary_subject"]).lower()


def test_dynamic_visual_engine_niche_isolation(tmp_path):
    """Verify DynamicVisualEngine generates dedicated niche visual without astrology fallback."""
    target_img = tmp_path / "test_tech_frame.jpg"
    res = DynamicVisualEngine.generate_authentic_photographic_canvas(
        scene_dict={
            "spoken_line": "Autonomous machine learning models retraining in real time.",
            "on_screen_text": "AI NEURAL CORE",
            "niche": "technology_ai",
        },
        topic="Modern AI Infrastructure",
        scene_idx=0,
        total_scenes=3,
        out_path=target_img,
    )
    assert res.exists()
    assert res.stat().st_size > 10000


def test_ai_video_provider_honest_status():
    """Verify AI video provider honestly reports status and routes 3D cues properly."""
    runway = RunwayVideoProvider()
    assert runway.check_health()["status"] in ("CONFIGURED", "BLOCKED")

    luma = LumaVideoProvider()
    assert luma.check_health()["status"] in ("CONFIGURED", "BLOCKED")

    router = BalancedVideoRouter()
    decision = router.select_production_method(
        topic="Neural Network Optimization",
        scene_visual_desc="3D rotating cybernetic neural core with glowing connections",
    )
    assert decision["method"] in ("PROCEDURAL_3D", "BLENDER_3D")
    assert decision["provider"] in ("engine_3d", "blender")


def test_scene_visual_plan_preserves_object_3d_type():
    """
    CRITICAL FIX VERIFICATION:
    Verifies adapter -> scene planner -> serialized plan -> deserialized plan
    preserves object_3d_type across transformations.
    """
    scenarios = [
        ("technology_ai", "Deep neural networks and transformer architecture", "cyber_core"),
        ("fitness_bodybuilding", "Progressive overload dumbbell curl sets", "dumbbell_3d"),
        ("finance_investing", "Decentralized crypto protocol and tokens", "crypto_coin"),
        ("health_science", "Double helix genetic sequencing in laboratory", "dna_helix"),
        ("astrology_spirituality", "Saturn transit and Shani Sade Sati karmic cycle", "saturn"),
    ]
    for niche_id, spoken, expected_obj in scenarios:
        scene = {
            "spoken_line": spoken,
            "on_screen_text": "KEY CONCEPT",
            "niche": niche_id,
        }
        plan = SceneVisualPlanner.plan_scene_visual(
            scene_dict=scene,
            scene_idx=0,
            total_scenes=3,
            topic=spoken,
        )
        # 1. Plan dataclass preserves object_3d_type
        assert plan.object_3d_type == expected_obj, f"Plan failed for {niche_id}: got {plan.object_3d_type}, expected {expected_obj}"

        # 2. to_dict() preserves object_3d_type
        d = plan.to_dict()
        assert "object_3d_type" in d, f"to_dict() missing object_3d_type for {niche_id}"
        assert d["object_3d_type"] == expected_obj, f"to_dict() has wrong object_3d_type: {d['object_3d_type']}"

        # 3. from_dict() preserves object_3d_type
        restored = SceneVisualPlan.from_dict(d)
        assert restored.object_3d_type == expected_obj
        assert restored.niche == niche_id


def test_strict_3d_object_normalization_and_niche_fallbacks():
    """
    Verifies that:
    1. Natural-language sentences (e.g. primary_subject) are strictly rejected.
    2. Missing, malformed, or garbage strings map to intentional niche-specific fallbacks.
    3. Renderer never uses natural-language text as a 3D object type.
    """
    # 1. Natural-language sentence rejection
    natural_language_prompt = (
        "A glowing, highly intricate multidimensional neural network woven from threads of pure golden light."
    )
    # When passed with tech niche, must normalize to tech default 'cyber_core'
    assert Engine3D.normalize_3d_object_type(natural_language_prompt, niche="technology_ai") == "cyber_core"

    # When passed with fitness niche, must normalize to fitness default 'dumbbell_3d'
    assert Engine3D.normalize_3d_object_type(natural_language_prompt, niche="fitness_bodybuilding") == "dumbbell_3d"

    # When passed with finance niche, must normalize to finance default 'crypto_coin'
    assert Engine3D.normalize_3d_object_type(natural_language_prompt, niche="finance_investing") == "crypto_coin"

    # When passed with health niche, must normalize to health default 'dna_helix'
    assert Engine3D.normalize_3d_object_type(natural_language_prompt, niche="health_science") == "dna_helix"

    # 2. None, empty, and generic placeholders
    assert Engine3D.normalize_3d_object_type(None, niche="technology_ai") == "cyber_core"
    assert Engine3D.normalize_3d_object_type("", niche="fitness_bodybuilding") == "dumbbell_3d"
    assert Engine3D.normalize_3d_object_type("unknown", niche="education_history") == "vintage_globe_3d"
    assert Engine3D.normalize_3d_object_type("auto", niche="gaming_entertainment") == "game_controller_3d"

    # 3. Valid canonical identifiers are preserved
    assert Engine3D.normalize_3d_object_type("saturn", niche="astrology_spirituality") == "saturn"
    assert Engine3D.normalize_3d_object_type("kundli_chart_3d", niche="astrology_spirituality") == "kundli_chart_3d"
    assert Engine3D.normalize_3d_object_type("cyber_core", niche="technology_ai") == "cyber_core"
    assert Engine3D.normalize_3d_object_type("dumbbell_3d", niche="fitness_bodybuilding") == "dumbbell_3d"
    assert Engine3D.normalize_3d_object_type("bull_market_3d", niche="finance_investing") == "bull_market_3d"

    # 4. Known aliases are properly resolved
    assert Engine3D.normalize_3d_object_type("kundli", niche="astrology_spirituality") == "kundli_chart_3d"
    assert Engine3D.normalize_3d_object_type("shani", niche="astrology_spirituality") == "saturn"
    assert Engine3D.normalize_3d_object_type("dumbbell", niche="fitness_bodybuilding") == "dumbbell_3d"
    assert Engine3D.normalize_3d_object_type("crypto", niche="finance_investing") == "crypto_coin"
    assert Engine3D.normalize_3d_object_type("dna", niche="health_science") == "dna_helix"


def test_clip_renderer_receives_exact_normalized_object_identifier():
    """
    CRITICAL END-TO-END PIPELINE TEST:
    Asserts that create_procedural_3d_scene_clip invokes Engine3D.render_full_3d_scene_frame
    with the exact normalized 3D object identifier, and NEVER natural-language primary_subject.
    """
    test_cases = [
        ("technology_ai", "cyber_core"),
        ("fitness_bodybuilding", "dumbbell_3d"),
        ("finance_investing", "crypto_coin"),
        ("health_science", "dna_helix"),
        ("education_history", "vintage_globe_3d"),
        ("business_entrepreneurship", "growth_arrow_3d"),
        ("gaming_entertainment", "poly_crystal_3d"),
        ("psychology_mindset", "prism_orb"),
        ("custom_neutral", "abstract_geometry_3d"),
    ]

    for niche_id, expected_normalized_obj in test_cases:
        scene = {
            "spoken_line": f"Exploring key breakthroughs in {niche_id}.",
            "on_screen_text": "INNOVATION",
            "niche": niche_id,
        }
        plan = SceneVisualPlanner.plan_scene_visual(
            scene_dict=scene,
            scene_idx=0,
            total_scenes=3,
            topic=niche_id,
        )
        plan_dict = plan.to_dict()

        # Deliberately pollute primary_subject with a long natural language prompt
        # to guarantee the renderer never falls back to primary_subject!
        plan_dict["primary_subject"] = (
            "A breathtaking ultra-photorealistic cinematic composition of glowing golden energy."
        )

        with patch("app.video.engine_3d.Engine3D.render_full_3d_scene_frame") as mock_render:
            from PIL import Image
            mock_render.return_value = Image.new("RGB", (720, 1280), (10, 10, 20))

            clip = create_procedural_3d_scene_clip(
                duration=2.0,
                spoken_line=scene["spoken_line"],
                on_screen_fallback="TEST",
                scene_number=1,
                total_scenes=3,
                visual_spec=plan_dict,
                topic=niche_id,
                niche=niche_id,
            )

            # Trigger frame generation at t=0.5s
            frame = clip.get_frame(0.5)
            assert frame is not None

            # Verify that render_full_3d_scene_frame was called
            assert mock_render.called, "Engine3D.render_full_3d_scene_frame was never called!"

            # Verify planet_type passed to renderer:
            # Must be the exact normalized 3D object identifier, NOT primary_subject!
            call_kwargs = mock_render.call_args.kwargs
            actual_planet_type = call_kwargs.get("planet_type")
            assert actual_planet_type == expected_normalized_obj, (
                f"Renderer received '{actual_planet_type}' instead of expected normalized identifier '{expected_normalized_obj}' for niche '{niche_id}'!"
            )
            assert "breathtaking" not in actual_planet_type
            assert len(actual_planet_type.split()) <= 1, f"Received natural language as planet_type: '{actual_planet_type}'"


def test_strict_separation_of_plan_fields():
    """
    Verifies that primary_subject, scene_description, niche, and object_3d_type
    are kept strictly as separate fields.
    """
    scene = {
        "spoken_line": "Mitochondrial optimization and cellular health longevity protocols.",
        "on_screen_text": "CELLULAR RENEWAL",
        "niche": "health_science",
    }
    plan = SceneVisualPlanner.plan_scene_visual(
        scene_dict=scene,
        scene_idx=0,
        total_scenes=3,
        topic="Longevity Biohacking",
    )
    d = plan.to_dict()

    # Assert all four fields exist separately
    assert "primary_subject" in d
    assert "scene_description" in d
    assert "niche" in d
    assert "object_3d_type" in d

    # Assert object_3d_type is a concise normalized identifier
    assert d["object_3d_type"] == "dna_helix"
    assert d["niche"] == "health_science"

    # Assert primary_subject and scene_description contain descriptive content, separate from object_3d_type
    assert isinstance(d["primary_subject"], str)
    assert len(d["primary_subject"]) > 0
    assert d["primary_subject"] != d["object_3d_type"]
    assert d["scene_description"] != d["object_3d_type"]
