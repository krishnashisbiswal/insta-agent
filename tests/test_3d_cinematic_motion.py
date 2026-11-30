import hashlib
import math
import numpy as np
import pytest
from PIL import Image

from app.video.engine_3d import Engine3D
from app.video.cinematic_composer import create_procedural_3d_scene_clip


def test_consecutive_frame_motion():
    """Verify that consecutive frames at 30 fps have real, smooth continuous motion (no static freezes, no teleports)."""
    t1 = 1.0
    t2 = 1.0 + (1.0 / 30.0)  # Next frame at 30fps

    f1 = np.array(Engine3D.render_full_3d_scene_frame(
        t=t1,
        on_screen_text="",
        scene_number=1,
        total_scenes=4,
        planet_type="cyber_core",
        niche="technology_ai",
        camera_motion="orbit_clockwise",
        width=720,
        height=1280,
    ))
    f2 = np.array(Engine3D.render_full_3d_scene_frame(
        t=t2,
        on_screen_text="",
        scene_number=1,
        total_scenes=4,
        planet_type="cyber_core",
        niche="technology_ai",
        camera_motion="orbit_clockwise",
        width=720,
        height=1280,
    ))

    # Calculate mean absolute pixel difference between consecutive frames
    diff = np.mean(np.abs(f1.astype(float) - f2.astype(float)))

    # Frame motion MUST exist (> 0.2) and MUST be smooth (< 40.0, not an abrupt glitch)
    assert diff > 0.2, f"Consecutive frames are frozen or nearly identical (diff={diff:.4f})"
    assert diff < 40.0, f"Consecutive frame change is too abrupt/teleporting (diff={diff:.4f})"


def test_no_repeated_identical_frames():
    """Verify that in an animated 3D scene, no two time steps produce identical frames."""
    hashes = set()
    frames = []

    for i in range(8):
        t = 0.2 * i
        img = Engine3D.render_full_3d_scene_frame(
            t=t,
            on_screen_text="",
            scene_number=2,
            total_scenes=4,
            planet_type="crypto_coin",
            niche="finance",
            camera_motion="floating_drift",
            width=540,
            height=960,
        )
        arr = np.array(img)
        frames.append(arr)
        frame_hash = hashlib.md5(arr.tobytes()).hexdigest()
        assert frame_hash not in hashes, f"Duplicate frame detected at t={t}!"
        hashes.add(frame_hash)

    # Cross-check pairwise pixel differences
    for i in range(len(frames) - 1):
        diff = np.mean(np.abs(frames[i].astype(float) - frames[i + 1].astype(float)))
        assert diff > 1.0, f"Frames at indices {i} and {i+1} have near-zero difference ({diff:.4f})"


def test_all_camera_paths_produce_distinct_movement():
    """Verify all supported camera paths (close_up, wide_angle, reveal_shot, orbit, dolly, tracking, drift)."""
    paths = [
        "close_up",
        "wide_angle",
        "reveal_shot",
        "orbit_clockwise",
        "orbit_counter_clockwise",
        "dolly_in",
        "dolly_out",
        "tracking_pan",
        "floating_drift",
    ]

    for cam in paths:
        f_start = np.array(Engine3D.render_full_3d_scene_frame(
            t=0.0,
            on_screen_text="",
            scene_number=1,
            total_scenes=3,
            planet_type="dumbbell_3d",
            niche="fitness_bodybuilding",
            camera_motion=cam,
            duration=3.0,
            width=540,
            height=960,
        ))
        f_mid = np.array(Engine3D.render_full_3d_scene_frame(
            t=1.5,
            on_screen_text="",
            scene_number=1,
            total_scenes=3,
            planet_type="dumbbell_3d",
            niche="fitness_bodybuilding",
            camera_motion=cam,
            duration=3.0,
            width=540,
            height=960,
        ))

        delta = np.mean(np.abs(f_start.astype(float) - f_mid.astype(float)))
        assert delta > 2.0, f"Camera motion '{cam}' failed to create substantial scene change (delta={delta:.4f})"


def test_frame_consistency_and_dimensions():
    """Verify frame consistency: aspect ratio, RGB channels, uint8 type, and no stretching/clipping."""
    test_resolutions = [(720, 1280), (540, 960)]

    for w, h in test_resolutions:
        img = Engine3D.render_full_3d_scene_frame(
            t=0.8,
            on_screen_text="CONSISTENCY CHECK",
            scene_number=1,
            total_scenes=3,
            planet_type="dna_helix",
            niche="health_science",
            width=w,
            height=h,
        )
        arr = np.array(img)
        assert arr.shape == (h, w, 3), f"Expected shape ({h}, {w}, 3), got {arr.shape}"
        assert arr.dtype == np.uint8, f"Expected uint8 dtype, got {arr.dtype}"
        # Ensure no blank frames or NaN/inf values
        assert np.isfinite(arr).all(), "Frame contains NaN or Infinite values!"
        assert arr.mean() > 5.0, "Frame is completely black!"


def test_multi_subject_spatial_depth():
    """Verify that scenes with secondary subjects maintain spatial relationships and distinct pixels."""
    f_single = np.array(Engine3D.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="",
        scene_number=2,
        total_scenes=4,
        planet_type="cyber_core",
        secondary_subjects=[],
        niche="technology_ai",
        width=540,
        height=960,
    ))
    f_multi = np.array(Engine3D.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="",
        scene_number=2,
        total_scenes=4,
        planet_type="cyber_core",
        secondary_subjects=["neural_network_3d", "quantum_cube_3d"],
        niche="technology_ai",
        width=540,
        height=960,
    ))

    # Multi-subject frame must contain additional rendered elements
    diff = np.mean(np.abs(f_single.astype(float) - f_multi.astype(float)))
    assert diff > 0.5, f"Secondary subjects were not rendered into scene (diff={diff:.4f})"


def test_scene_transition_smoothing():
    """Verify that scene transitions at t=0.0 to t=0.25 have progressive luminance ramp (no harsh visual cuts)."""
    vis_spec = {
        "object_3d_type": "crypto_coin",
        "niche": "finance",
        "camera_motion": "dolly_in",
    }
    clip = create_procedural_3d_scene_clip(
        duration=2.0,
        spoken_line="Track market trends closely.",
        on_screen_fallback="MARKET CODE",
        scene_number=2,  # Scene > 1 triggers transition easing
        total_scenes=3,
        visual_spec=vis_spec,
        niche="finance",
        width=540,
        height=960,
    )

    f_cut = clip.get_frame(0.0)
    f_mid_transition = clip.get_frame(0.12)
    f_post_transition = clip.get_frame(0.50)

    luma_cut = float(np.mean(f_cut))
    luma_mid = float(np.mean(f_mid_transition))
    luma_post = float(np.mean(f_post_transition))

    # Easing curve ramps smoothly
    assert luma_cut <= luma_mid + 5.0, "Transition brightness should ramp smoothly"
    assert luma_mid > 5.0, "Frame during transition should not be zero"
