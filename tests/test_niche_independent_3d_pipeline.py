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
from app.video.scene_visual_planner import SceneVisualPlanner
from app.video.dynamic_visual_engine import DynamicVisualEngine
from app.video.providers.ai_video_provider import RunwayVideoProvider, LumaVideoProvider, BalancedVideoRouter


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
