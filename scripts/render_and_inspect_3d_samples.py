import os
import sys
import time
from pathlib import Path
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.video.cinematic_composer import create_procedural_3d_scene_clip
from app.utils.ffmpeg_resolver import get_ffmpeg_binary

SAMPLE_OUT_DIR = PROJECT_ROOT / "output" / "test_cinematic_samples"
SAMPLE_OUT_DIR.mkdir(parents=True, exist_ok=True)


def inspect_rendered_mp4(mp4_path: Path, expected_duration: float, expected_width: int, expected_height: int):
    """Rigorous video inspection using MoviePy/OpenCV and container metadata checks."""
    import cv2

    assert mp4_path.exists(), f"File does not exist: {mp4_path}"
    file_size = mp4_path.stat().st_size
    assert file_size > 50_000, f"File size too small ({file_size} bytes): {mp4_path}"

    cap = cv2.VideoCapture(str(mp4_path))
    assert cap.isOpened(), f"Cannot open video container: {mp4_path}"

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    assert width == expected_width, f"Width mismatch: got {width}, expected {expected_width}"
    assert height == expected_height, f"Height mismatch: got {height}, expected {expected_height}"
    assert abs(fps - 30.0) < 1.0 or abs(fps - 24.0) < 1.0, f"Unexpected FPS: {fps}"

    # Read and inspect frame progression
    prev_frame = None
    frame_diffs = []
    identical_frame_count = 0
    read_frames = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        read_frames += 1

        if prev_frame is not None:
            diff = np.mean(np.abs(frame.astype(float) - prev_frame.astype(float)))
            frame_diffs.append(diff)
            if diff < 0.05:
                identical_frame_count += 1
        prev_frame = frame.copy()

    cap.release()

    assert read_frames > 20, f"Too few frames read: {read_frames}"
    duration_calc = read_frames / fps
    assert abs(duration_calc - expected_duration) < 0.35, f"Duration mismatch: {duration_calc} vs {expected_duration}"

    # Verify motion continuity
    mean_motion = np.mean(frame_diffs)
    min_motion = np.min(frame_diffs)
    max_motion = np.max(frame_diffs)

    # Frame motion must be continuous: zero frozen consecutive frames
    assert identical_frame_count == 0, f"Detected {identical_frame_count} frozen identical frames in {mp4_path.name}"
    assert mean_motion > 0.2, f"Motion too low (mean_diff={mean_motion:.4f}) in {mp4_path.name}"

    print(f"[OK] {mp4_path.name}:")
    print(f"     Resolution: {width}x{height} (9:16 vertical)")
    print(f"     Frames: {read_frames} @ {fps:.1f} fps ({duration_calc:.2f}s)")
    print(f"     File Size: {file_size / 1024:.1f} KB")
    print(f"     Motion Mean Diff: {mean_motion:.3f} (min: {min_motion:.3f}, max: {max_motion:.3f})")
    print(f"     Frozen Frames: {identical_frame_count} / {read_frames}")

    return {
        "file": mp4_path.name,
        "resolution": f"{width}x{height}",
        "frames": read_frames,
        "fps": fps,
        "duration_seconds": round(duration_calc, 2),
        "file_size_kb": round(file_size / 1024, 1),
        "mean_motion_diff": round(float(mean_motion), 3),
        "min_motion_diff": round(float(min_motion), 3),
        "max_motion_diff": round(float(max_motion), 3),
        "frozen_frames": identical_frame_count,
        "status": "PASSED",
    }


def render_all_samples():
    print("=== RENDERING REAL 3D SAMPLE MP4s AND INSPECTING ===")
    
    samples = [
        {
            "name": "sample_1_tech_ai_cyber_core.mp4",
            "duration": 2.5,
            "spoken": "The neural networks are scaling at an exponential rate.",
            "fallback": "CYBERNETIC CORE",
            "scene_num": 1,
            "total_scenes": 3,
            "niche": "technology_ai",
            "visual_spec": {
                "object_3d_type": "cyber_core",
                "camera_motion": "orbit_clockwise",
                "lighting": "cyber_neon",
                "secondary_subjects": ["neural_network_3d"],
            },
        },
        {
            "name": "sample_2_fitness_dumbbell.mp4",
            "duration": 2.5,
            "spoken": "Progressive overload forces adaptation and muscle growth.",
            "fallback": "IRON PRINCIPLE",
            "scene_num": 2,
            "total_scenes": 3,
            "niche": "fitness_bodybuilding",
            "visual_spec": {
                "object_3d_type": "dumbbell_3d",
                "camera_motion": "close_up",
                "lighting": "cinematic_chiaroscuro",
            },
        },
        {
            "name": "sample_3_finance_crypto_coin.mp4",
            "duration": 2.5,
            "spoken": "Liquidity surges trigger massive institutional breakouts.",
            "fallback": "LIQUIDITY WAVE",
            "scene_num": 3,
            "total_scenes": 3,
            "niche": "finance",
            "visual_spec": {
                "object_3d_type": "crypto_coin",
                "camera_motion": "reveal_shot",
                "lighting": "warm_golden",
                "secondary_subjects": ["candlestick_chart_3d"],
            },
        },
    ]

    qc_results = []
    for s in samples:
        out_file = SAMPLE_OUT_DIR / s["name"]
        print(f"\nRendering {s['name']} ({s['niche']})...")

        clip = create_procedural_3d_scene_clip(
            duration=s["duration"],
            spoken_line=s["spoken"],
            on_screen_fallback=s["fallback"],
            scene_number=s["scene_num"],
            total_scenes=s["total_scenes"],
            visual_spec=s["visual_spec"],
            niche=s["niche"],
            width=720,
            height=1280,
        )

        clip.write_videofile(
            str(out_file),
            fps=30,
            codec="libx264",
            audio=False,
            preset="ultrafast",
            threads=2,
            logger=None,
        )

        # Inspect rendered MP4
        report = inspect_rendered_mp4(out_file, expected_duration=s["duration"], expected_width=720, expected_height=1280)
        report["niche"] = s["niche"]
        report["primary_3d_object"] = s["visual_spec"]["object_3d_type"]
        report["camera_motion"] = s["visual_spec"]["camera_motion"]
        qc_results.append(report)

    # Save QC Report JSON and Markdown
    import json
    json_path = SAMPLE_OUT_DIR / "qc_report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(qc_results, f, indent=2)

    md_path = SAMPLE_OUT_DIR / "qc_report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 3D Multi-Niche Rendering Quality Control (QC) Report\n\n")
        f.write("| Sample File | Niche | 3D Object | Camera Motion | Resolution | FPS | Frames | Size (KB) | Mean Motion Diff | Frozen Frames | QC Status |\n")
        f.write("|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in qc_results:
            f.write(f"| `{r['file']}` | {r['niche']} | `{r['primary_3d_object']}` | `{r['camera_motion']}` | {r['resolution']} | {r['fps']} | {r['frames']} | {r['file_size_kb']} | {r['mean_motion_diff']} | {r['frozen_frames']} | **{r['status']}** |\n")

    print(f"\n[QC] QC reports saved to {json_path} and {md_path}")
    print("\n=== ALL 3 SAMPLE MP4 VIDEOS SUCCESSFULLY RENDERED & RIGOROUSLY INSPECTED ===")


if __name__ == "__main__":
    render_all_samples()
