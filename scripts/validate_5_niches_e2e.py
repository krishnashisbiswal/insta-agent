"""
End-to-End Production Video Pipeline Validation across 5 Distinct Niches:
1. Astrology — planets, Kundali, planetary aspects
2. Technology — AI neural network, data processing, futuristic technology
3. Fitness — bodybuilding, muscle movement, gym environment
4. Finance — financial markets, charts, business data
5. Health/Science — scientific visualization and biological subjects

For each script:
- Generate scene plan
- Verify correct niche adapter
- Verify subject and object mapping
- Render every scene using production renderer
- Compose final MP4
- Execute OpenCV frame-by-frame QC checks
- Save generated MP4s and structured QC report
"""

import json
import math
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.video.cinematic_composer import create_cinematic_reel_video, create_procedural_3d_scene_clip
from app.video.engine_3d import Engine3D
from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
from app.video.scene_visual_planner import SceneVisualPlanner

OUTPUT_DIR = PROJECT_ROOT / "output" / "e2e_niche_validation"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


NICHE_SCRIPTS = [
    {
        "niche": "astrology_spirituality",
        "expected_adapter": "AstrologySpiritualityAdapter",
        "topic": "Shani Sade Sati and 8th House Karmic Transformation",
        "scenes": [
            {
                "scene_number": 1,
                "spoken_line": "Jab Shani aapke aathve bhav me pravesh karta hai, tab karmic transformation shuru hota hai.",
                "on_screen_text": "SHANI 8TH HOUSE TRANSIT",
                "estimated_seconds": 2.2,
                "niche": "astrology_spirituality",
            },
            {
                "scene_number": 2,
                "spoken_line": "Vedic Kundali ka yeh bhav gehri chhipe rahasyo aur achanak badlaav ko darshata hai.",
                "on_screen_text": "KUNDLI SECRETS REVEALED",
                "estimated_seconds": 2.2,
                "niche": "astrology_spirituality",
            },
            {
                "scene_number": 3,
                "spoken_line": "Neelam aur Shani yantra ki divya urja aapke sankalp ko atoot shakti deti hai.",
                "on_screen_text": "SACRED SHANI YANTRA",
                "estimated_seconds": 2.2,
                "niche": "astrology_spirituality",
            },
        ],
    },
    {
        "niche": "technology_ai",
        "expected_adapter": "TechnologyAIAdapter",
        "topic": "Autonomous Neural Networks and Deep Learning Architecture",
        "scenes": [
            {
                "scene_number": 1,
                "spoken_line": "Autonomous neural networks are processing billions of data points in real time.",
                "on_screen_text": "NEURAL NETWORK CORE",
                "estimated_seconds": 2.2,
                "niche": "technology_ai",
            },
            {
                "scene_number": 2,
                "spoken_line": "High-density quantum processing nodes route complex latent embeddings across distributed clusters.",
                "on_screen_text": "QUANTUM DATA NODES",
                "estimated_seconds": 2.2,
                "niche": "technology_ai",
            },
            {
                "scene_number": 3,
                "spoken_line": "The cybernetic algorithm converges on near-zero latency edge intelligence.",
                "on_screen_text": "EDGE INTELLIGENCE",
                "estimated_seconds": 2.2,
                "niche": "technology_ai",
            },
        ],
    },
    {
        "niche": "fitness_bodybuilding",
        "expected_adapter": "FitnessBodybuildingAdapter",
        "topic": "Hypertrophy Science and Progressive Muscle Overload",
        "scenes": [
            {
                "scene_number": 1,
                "spoken_line": "Progressive mechanical tension forces deep myofibrillar adaptation and muscle fiber recruitment.",
                "on_screen_text": "MECHANICAL OVERLOAD",
                "estimated_seconds": 2.2,
                "niche": "fitness_bodybuilding",
            },
            {
                "scene_number": 2,
                "spoken_line": "Cast iron dumbbell resistance training stimulates peak protein synthesis during intense sets.",
                "on_screen_text": "CAST IRON INTENSITY",
                "estimated_seconds": 2.2,
                "niche": "fitness_bodybuilding",
            },
            {
                "scene_number": 3,
                "spoken_line": "Targeted recovery and post-workout nutrition complete the ultimate anabolic growth cycle.",
                "on_screen_text": "ANABOLIC RECOVERY",
                "estimated_seconds": 2.2,
                "niche": "fitness_bodybuilding",
            },
        ],
    },
    {
        "niche": "finance",
        "expected_adapter": "FinanceInvestingAdapter",
        "topic": "Algorithmic Market Breakouts and Liquidity Dynamics",
        "scenes": [
            {
                "scene_number": 1,
                "spoken_line": "Institutional order flow creates explosive liquidity sweeps across critical market levels.",
                "on_screen_text": "LIQUIDITY SURGE",
                "estimated_seconds": 2.2,
                "niche": "finance",
            },
            {
                "scene_number": 2,
                "spoken_line": "Multi-timeframe candlestick volume confirms a sustained macro breakout structure.",
                "on_screen_text": "CANDLESTICK BREAKOUT",
                "estimated_seconds": 2.2,
                "niche": "finance",
            },
            {
                "scene_number": 3,
                "spoken_line": "Capital preservation and strict risk-reward ratios separate elite traders.",
                "on_screen_text": "WEALTH PRESERVATION",
                "estimated_seconds": 2.2,
                "niche": "finance",
            },
        ],
    },
    {
        "niche": "health_science",
        "expected_adapter": "HealthScienceAdapter",
        "topic": "Cellular Longevity and DNA Helix Repair Mechanisms",
        "scenes": [
            {
                "scene_number": 1,
                "spoken_line": "Inside every human cell, the double helix DNA structure undergoes constant repair.",
                "on_screen_text": "DNA HELIX REPAIR",
                "estimated_seconds": 2.2,
                "niche": "health_science",
            },
            {
                "scene_number": 2,
                "spoken_line": "Mitochondrial energy production drives cellular regeneration and enzymatic longevity pathways.",
                "on_screen_text": "CELLULAR RENEWAL",
                "estimated_seconds": 2.2,
                "niche": "health_science",
            },
            {
                "scene_number": 3,
                "spoken_line": "Optimizing molecular biomarkers slows down biological aging from within.",
                "on_screen_text": "MOLECULAR LONGEVITY",
                "estimated_seconds": 2.2,
                "niche": "health_science",
            },
        ],
    },
]


def inspect_video_file(mp4_path: Path, expected_duration: float, expected_width: int = 720, expected_height: int = 1280) -> Dict[str, Any]:
    """Rigorous OpenCV frame-by-frame quality control."""
    import cv2

    assert mp4_path.exists(), f"Video file not found: {mp4_path}"
    file_size_bytes = mp4_path.stat().st_size
    assert file_size_bytes > 50_000, f"File size unexpectedly small: {file_size_bytes} bytes"

    cap = cv2.VideoCapture(str(mp4_path))
    assert cap.isOpened(), f"OpenCV failed to open MP4 container: {mp4_path}"

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    assert w == expected_width, f"Width mismatch: expected {expected_width}, got {w}"
    assert h == expected_height, f"Height mismatch: expected {expected_height}, got {h}"
    assert abs(fps - 30.0) < 1.0 or abs(fps - 24.0) < 1.0, f"FPS mismatch: {fps}"

    prev_frame = None
    frame_diffs = []
    identical_count = 0
    black_frame_count = 0
    read_frames = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        read_frames += 1

        # Check for black frames
        mean_luma = float(np.mean(frame))
        if mean_luma < 3.0:
            black_frame_count += 1

        # Check consecutive frame motion
        if prev_frame is not None:
            diff = float(np.mean(np.abs(frame.astype(float) - prev_frame.astype(float))))
            frame_diffs.append(diff)
            if diff < 0.05:
                identical_count += 1
        prev_frame = frame.copy()

    cap.release()

    assert read_frames > 30, f"Too few frames read: {read_frames}"
    calc_duration = round(read_frames / fps, 2)
    mean_motion = round(float(np.mean(frame_diffs)), 3)
    min_motion = round(float(np.min(frame_diffs)), 3)
    max_motion = round(float(np.max(frame_diffs)), 3)

    return {
        "file": mp4_path.name,
        "path": str(mp4_path),
        "file_size_kb": round(file_size_bytes / 1024, 1),
        "resolution": f"{w}x{h}",
        "aspect_ratio": "9:16",
        "fps": round(fps, 1),
        "frames": read_frames,
        "duration_seconds": calc_duration,
        "mean_motion_diff": mean_motion,
        "min_motion_diff": min_motion,
        "max_motion_diff": max_motion,
        "frozen_frames": identical_count,
        "black_frames": black_frame_count,
        "continuous_motion": identical_count == 0 and mean_motion > 0.2,
        "qc_status": "PASSED" if (identical_count == 0 and black_frame_count == 0 and mean_motion > 0.2) else "FAILED",
    }


def execute_validation():
    print("=" * 80)
    print("STARTING REAL END-TO-END VALIDATION: 5 DISTINCT PRODUCTION NICHES")
    print("=" * 80)

    comparison_results = []

    for item in NICHE_SCRIPTS:
        niche = item["niche"]
        expected_adapter_name = item["expected_adapter"]
        topic = item["topic"]
        scenes = item["scenes"]

        print(f"\n[{niche.upper()}] Testing pipeline for topic: '{topic}'")

        # 1. Adapter Resolution Check
        adapter = NicheVisualAdapterRegistry.get_adapter(niche)
        actual_adapter_name = type(adapter).__name__
        assert actual_adapter_name == expected_adapter_name, (
            f"Adapter mismatch for {niche}: expected {expected_adapter_name}, got {actual_adapter_name}"
        )
        print(f" -> Verified Adapter: {actual_adapter_name} ({adapter.niche_id})")

        # 2. Scene Plan Generation & Verification
        script_data = {
            "topic": topic,
            "niche": niche,
            "scenes": scenes,
            "language": "English",
        }
        plans = SceneVisualPlanner.plan_reel_visuals(scenes=scenes, topic=topic)
        assert len(plans) == len(scenes), f"Plan count mismatch: {len(plans)} vs {len(scenes)}"

        scene_object_mappings = []
        is_astrology = "astrology" in niche

        for idx, p in enumerate(plans):
            obj_type = p.object_3d_type
            main_sub = p.main_subject
            # Assert no generic sphere or unmapped text
            assert obj_type not in (None, "generic", "unknown", "sphere", ""), (
                f"Scene {idx+1} has invalid object_3d_type: {obj_type}"
            )
            # Assert cross-niche purity: non-astrology niches must NEVER contain astrology objects
            if not is_astrology:
                assert obj_type not in ("saturn", "jupiter", "mars", "sun", "moon", "venus", "mercury", "rahu", "ketu", "kundli_chart_3d", "sacred_yantra_3d"), (
                    f"Cross-niche contamination detected in {niche}: scene {idx+1} contains {obj_type}"
                )

            scene_object_mappings.append({
                "scene": idx + 1,
                "primary_subject": main_sub,
                "object_3d_type": obj_type,
                "camera_motion": p.camera_motion,
                "lighting": p.lighting,
            })
            print(f"    Scene {idx+1}: Subject='{main_sub[:30]}...' -> Object3D='{obj_type}', Camera='{p.camera_motion}'")

        # 3. Production Video Rendering and Composition
        # Render each scene clip with MoviePy and concatenate into production MP4
        from moviepy import VideoClip, concatenate_videoclips

        video_clips = []
        total_scenes = len(scenes)

        for idx, sc in enumerate(scenes):
            sc_dur = float(sc.get("estimated_seconds", 2.0))
            vis_spec = {
                "object_3d_type": plans[idx].object_3d_type,
                "camera_motion": plans[idx].camera_motion,
                "lighting": plans[idx].lighting,
                "particle_effects": plans[idx].particle_effects,
                "secondary_subjects": plans[idx].secondary_subjects,
                "niche": niche,
            }
            clip = create_procedural_3d_scene_clip(
                duration=sc_dur,
                spoken_line=sc["spoken_line"],
                on_screen_fallback=sc["on_screen_text"],
                scene_number=idx + 1,
                total_scenes=total_scenes,
                visual_spec=vis_spec,
                topic=topic,
                niche=niche,
                width=720,
                height=1280,
            )
            video_clips.append(clip)

        final_clip = concatenate_videoclips(video_clips, method="compose")
        out_mp4_path = OUTPUT_DIR / f"e2e_production_{niche}.mp4"

        print(f" -> Rendering production MP4 to {out_mp4_path.name} (duration: {final_clip.duration:.1f}s)...")
        final_clip.write_videofile(
            str(out_mp4_path),
            fps=30,
            codec="libx264",
            audio=False,
            preset="ultrafast",
            threads=2,
            logger=None,
        )

        # 4. Strict OpenCV Frame-by-Frame QC Inspection
        print(" -> Executing frame-by-frame OpenCV QC inspection...")
        qc_metrics = inspect_video_file(out_mp4_path, expected_duration=final_clip.duration, expected_width=720, expected_height=1280)
        qc_metrics["niche"] = niche
        qc_metrics["adapter"] = actual_adapter_name
        qc_metrics["topic"] = topic
        qc_metrics["scene_count"] = total_scenes
        qc_metrics["scene_mappings"] = scene_object_mappings

        print(f"    QC Status: {qc_metrics['qc_status']} | Frames: {qc_metrics['frames']} | Motion Mean Diff: {qc_metrics['mean_motion_diff']} | Frozen: {qc_metrics['frozen_frames']}")
        comparison_results.append(qc_metrics)

    # 5. Generate and Save Comparison QC Reports
    json_report_path = OUTPUT_DIR / "comparison_qc_report.json"
    with open(json_report_path, "w", encoding="utf-8") as f:
        json.dump(comparison_results, f, indent=2)

    md_report_path = OUTPUT_DIR / "comparison_qc_report.md"
    with open(md_report_path, "w", encoding="utf-8") as f:
        f.write("# Production Video Pipeline: 5-Niche End-to-End Validation Report\n\n")
        f.write("Validation executed with real procedural 3D rendering and frame-by-frame OpenCV quality inspection.\n\n")
        f.write("## 1. Niche Pipeline Comparison Table\n\n")
        f.write("| Niche | Resolved Adapter | Output File | Resolution | FPS | Duration | Frames | Size | Motion Diff | Frozen | QC Verdict |\n")
        f.write("|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in comparison_results:
            f.write(
                f"| **{r['niche']}** | `{r['adapter']}` | `{r['file']}` | {r['resolution']} | {r['fps']} | "
                f"{r['duration_seconds']}s | {r['frames']} | {r['file_size_kb']} KB | {r['mean_motion_diff']} | {r['frozen_frames']} | **{r['qc_status']}** |\n"
            )

        f.write("\n## 2. Detailed Scene Object Mappings & Niche Purity\n\n")
        for r in comparison_results:
            f.write(f"### {r['niche'].upper()} — {r['topic']}\n\n")
            f.write(f"- **Output Path:** `{r['path']}`\n")
            f.write(f"- **Adapter:** `{r['adapter']}`\n")
            f.write(f"- **Continuous Motion Verified:** {r['continuous_motion']}\n")
            f.write(f"- **Black Frames Detected:** {r['black_frames']}\n")
            f.write(f"- **Scenes Rendered:**\n")
            for sm in r["scene_mappings"]:
                f.write(f"  - Scene {sm['scene']}: Object3D=`{sm['object_3d_type']}`, Camera=`{sm['camera_motion']}`, Lighting=`{sm['lighting']}`\n")
            f.write("\n")

    print("\n" + "=" * 80)
    print(f"ALL 5 NICHES END-TO-END VALIDATION COMPLETE!")
    print(f"Reports saved to:")
    print(f"  - JSON: {json_report_path}")
    print(f"  - Markdown: {md_report_path}")
    print("=" * 80)

    failed_niches = [r["niche"] for r in comparison_results if r["qc_status"] != "PASSED"]
    if failed_niches:
        raise RuntimeError(f"5-Niche E2E Validation FAILED for niches: {failed_niches}")


if __name__ == "__main__":
    execute_validation()
