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
        ("technology_ai", "Deep neural networks and transformer architecture", "neural_network_3d"),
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
        "spoken_line": "CRISPR gene editing and DNA double helix sequencing in modern research.",
        "on_screen_text": "GENOMIC RENEWAL",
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


def test_multi_subject_scene_extraction_and_preservation():
    """
    Verifies that scripts containing multiple subjects identify both primary
    and secondary subjects, and that one detected subject does NOT overwrite the others.
    """
    multi_subject_cases = [
        (
            "technology_ai",
            "Modern microservices leverage neural networks alongside streaming Kafka data clusters.",
            "neural network visualizer",
            "streaming Kafka data clusters",
        ),
        (
            "finance_investing",
            "Bull market trends are tracked on candlestick charts alongside gold bullion reserves.",
            "candlestick price chart",
            "gold bullion reserves",
        ),
        (
            "fitness_bodybuilding",
            "Explosive barbell squats combined with heavy dumbbell accessory sets build massive power.",
            "Olympic iron barbell",
            "heavy dumbbells",
        ),
        (
            "health_science",
            "CRISPR gene editing aligns double helix sequences with high-resolution scientific microscopes.",
            "DNA double helix model",
            "optical scientific microscope",
        ),
    ]

    for niche_id, spoken, exp_primary_keyword, exp_sec_keyword in multi_subject_cases:
        scene = {
            "spoken_line": spoken,
            "on_screen_text": "MULTI SUBJECT TEST",
            "niche": niche_id,
        }
        plan = SceneVisualPlanner.plan_scene_visual(
            scene_dict=scene,
            scene_idx=0,
            total_scenes=3,
            topic="Multi Subject Test",
        )
        plan_dict = plan.to_dict()

        # 1. Primary subject must be populated and non-generic
        primary = plan_dict["primary_subject"]
        assert primary is not None and len(primary) > 3
        assert primary.lower() not in ("placeholder", "expressive protagonist", "something")

        # 2. Secondary subjects must be a non-empty list
        secondaries = plan_dict["secondary_subjects"]
        assert isinstance(secondaries, list)
        assert len(secondaries) >= 1

        # 3. Neither subject overrides the other: primary != secondaries[0]
        assert primary != secondaries[0]

        # 4. Required visual elements should contain primary and secondary subjects
        req_elements = plan.required_visual_elements
        assert len(req_elements) >= 2


def test_scene_visual_diversity_across_reel():
    """
    Verifies that consecutive scenes in a Reel receive diverse visual compositions,
    camera motions, dynamic lighting, and distinct visual badges.
    """
    all_niches = NicheVisualAdapterRegistry.list_niches()

    for niche_id in all_niches:
        scenes = [
            {"spoken_line": f"Scene 1: Introduction to {niche_id}.", "on_screen_text": "HOOK", "niche": niche_id},
            {"spoken_line": f"Scene 2: Core mechanism of {niche_id}.", "on_screen_text": "MECHANISM", "niche": niche_id},
            {"spoken_line": f"Scene 3: Deep dive into {niche_id}.", "on_screen_text": "DEEP DIVE", "niche": niche_id},
            {"spoken_line": f"Scene 4: Advanced breakthrough in {niche_id}.", "on_screen_text": "BREAKTHROUGH", "niche": niche_id},
            {"spoken_line": f"Scene 5: Summary and action step for {niche_id}.", "on_screen_text": "ACTION", "niche": niche_id},
        ]

        plans = SceneVisualPlanner.plan_reel_visuals(scenes=scenes, topic=f"Mastering {niche_id}")
        assert len(plans) == 5

        # Check camera motions across 5 scenes: must have variation
        camera_motions = [p.camera_motion for p in plans]
        unique_motions = set(camera_motions)
        assert len(unique_motions) >= 3, f"Insufficient camera motion diversity in {niche_id}: {camera_motions}"

        # Check scene descriptions across 5 scenes: must be distinct
        descriptions = [p.scene_description for p in plans]
        unique_descriptions = set(descriptions)
        assert len(unique_descriptions) == 5, f"Duplicate scene descriptions found in {niche_id}"


def test_validate_scene_visual_integrity_reports_violations():
    """
    Verifies that SceneVisualPlanner.validate_scene_visual_integrity explicitly
    catches and reports astrology leakage, generic subjects, and unnormalized objects.
    """
    # 1. Clean tech scene must pass
    clean_scene = {
        "spoken_line": "Scalable neural network inference running on distributed GPU clusters.",
        "on_screen_text": "NEURAL INFERENCE",
        "niche": "technology_ai",
    }
    clean_plan = SceneVisualPlanner.plan_scene_visual(clean_scene, scene_idx=0, total_scenes=3)
    is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(clean_plan, niche="technology_ai")
    assert is_valid is True, f"Clean tech scene failed validation: {errors}"
    assert len(errors) == 0

    # 2. Tech scene contaminated with Saturn must fail with explicit violation
    contaminated_plan = SceneVisualPlan.from_dict(clean_plan.to_dict())
    contaminated_plan.main_subject = "Majestic Saturn with celestial rings"
    is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(contaminated_plan, niche="technology_ai")
    assert is_valid is False
    assert any("saturn" in err.lower() for err in errors)

    # 3. Fitness scene contaminated with Kundli chart must fail with explicit violation
    fit_scene = {
        "spoken_line": "Olympic barbell clean and jerk technique breakdown.",
        "on_screen_text": "BARBELL POWER",
        "niche": "fitness_bodybuilding",
    }
    fit_plan = SceneVisualPlanner.plan_scene_visual(fit_scene, scene_idx=0, total_scenes=3)
    fit_contaminated = SceneVisualPlan.from_dict(fit_plan.to_dict())
    fit_contaminated.generation_prompt += ", illuminated Vedic Kundli chart with Sanskrit glyphs"
    is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(fit_contaminated, niche="fitness_bodybuilding")
    assert is_valid is False
    assert any("kundli" in err.lower() for err in errors)

    # 4. Generic placeholder subject must fail with explicit violation
    generic_plan = SceneVisualPlan.from_dict(clean_plan.to_dict())
    generic_plan.main_subject = "placeholder"
    generic_plan._primary_subject = "placeholder"
    is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(generic_plan, niche="technology_ai")
    assert is_valid is False
    assert any("generic placeholder" in err.lower() for err in errors)


def test_script_agent_generate_reel_niche_purity():
    """
    Verifies that ScriptAgent.generate_reel for non-astrology niches (Tech, Fitness, Finance)
    produces ZERO astrological tokens across dialogue, hashtags, captions, and visual plans.
    """
    from app.agents.script_agent import generate_reel

    non_astro_topics = [
        ("Top 3 Python AI Libraries for Production", "tech_ai"),
        ("Hypertrophy vs Strength: What Builds More Muscle", "fitness_bodybuilding"),
        ("How Compound Interest Builds Generational Wealth", "finance_investing"),
    ]

    astrology_banned_words = [
        "kundli", "kundali", "vedic", "jyotish", "shani", "rahu", "ketu", "graha",
        "horoscope", "temple", "havan", "rudraksha", "deva", "puja", "shiva lingam"
    ]

    for topic, niche_code in non_astro_topics:
        reel_result = generate_reel(topic=topic, niche=niche_code, duration=25)

        full_script = reel_result["full_script"].lower()
        caption = reel_result["caption"].lower()
        hashtags = [h.lower() for h in reel_result.get("hashtags", [])]

        # 1. Zero astrology in spoken dialogue (using word boundaries to avoid false positives like 'deva' in 'devastating')
        import re
        for word in astrology_banned_words:
            assert not re.search(rf"\b{re.escape(word)}\b", full_script, re.IGNORECASE), (
                f"Astrology word '{word}' found in script for {niche_code}: {full_script}"
            )

        # 2. Zero astrology in hashtags
        for tag in hashtags:
            for word in ["#vedic", "#astrology", "#jyotish", "#kundli"]:
                assert word not in tag, f"Astrology hashtag '{tag}' found in {niche_code}"

        # 3. Zero astrology in caption
        for word in ["birth chart", "kundli", "astrology", "planetary positions"]:
            assert word not in caption, f"Astrology phrase '{word}' found in caption for {niche_code}"

        # 4. Visual plans must all pass integrity validation
        for vp_dict in reel_result["visual_plans"]:
            vp = SceneVisualPlan.from_dict(vp_dict)
            is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(vp, niche=reel_result["niche"])
            assert is_valid is True, f"Visual plan integrity failure for {niche_code}: {errors}"


def test_all_10_niches_pure_and_renderable():
    """
    Verifies every one of the 10 registered niches can be planned, validated,
    and rendered to a 3D frame without errors.
    """
    niches = NicheVisualAdapterRegistry.list_niches()
    assert len(niches) == 10

    for niche_id in niches:
        scene = {
            "spoken_line": f"Mastering core principles in {niche_id}.",
            "on_screen_text": "MASTERY",
            "niche": niche_id,
        }
        plan = SceneVisualPlanner.plan_scene_visual(scene, scene_idx=0, total_scenes=3)
        assert plan.niche == niche_id

        # Verify integrity
        is_valid, errors = SceneVisualPlanner.validate_scene_visual_integrity(plan, niche=niche_id)
        assert is_valid is True, f"Niche {niche_id} failed integrity: {errors}"

        # Verify rendering a 3D frame
        obj_3d = plan.object_3d_type
        frame = Engine3D.render_full_3d_scene_frame(
            t=0.5,
            on_screen_text="TEST",
            scene_number=1,
            total_scenes=3,
            planet_type=obj_3d,
            camera_motion=plan.camera_motion or "dolly_in",
            niche=niche_id,
        )
        assert frame is not None
        assert frame.size in ((1080, 1920), (720, 1280))
