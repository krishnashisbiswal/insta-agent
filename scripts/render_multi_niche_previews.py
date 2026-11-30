"""
Render actual preview MP4 reels across 5 diverse niches:
1. Technology & AI
2. Finance & Investing
3. Fitness & Bodybuilding
4. Health & Science
5. Vedic Astrology

Inspects each generated video file with VideoQualityControl.
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.video.cinematic_composer import create_cinematic_reel_video
from app.video.video_qc import VideoQualityControl

niches_to_render = [
    {
        "niche": "technology_ai",
        "topic": "The Neural Network Revolution",
        "language": "english",
        "scenes": [
            {
                "scene_id": 1,
                "spoken_line": "Artificial intelligence models are now self-optimizing in real time.",
                "on_screen_text": "AI REVOLUTION",
                "estimated_seconds": 2.5,
                "niche": "technology_ai",
            },
            {
                "scene_id": 2,
                "spoken_line": "Quantum algorithms process billions of neural parameters simultaneously.",
                "on_screen_text": "QUANTUM CORE",
                "estimated_seconds": 2.5,
                "niche": "technology_ai",
            },
        ],
    },
    {
        "niche": "finance_investing",
        "topic": "Decentralized Wealth Protocols",
        "language": "english",
        "scenes": [
            {
                "scene_id": 1,
                "spoken_line": "Smart contracts are completely replacing traditional financial intermediaries.",
                "on_screen_text": "DEFI WEALTH",
                "estimated_seconds": 2.5,
                "niche": "finance_investing",
            },
            {
                "scene_id": 2,
                "spoken_line": "Exponential compound growth is the primary driver of institutional capital.",
                "on_screen_text": "EXPONENTIAL GROWTH",
                "estimated_seconds": 2.5,
                "niche": "finance_investing",
            },
        ],
    },
    {
        "niche": "fitness_bodybuilding",
        "topic": "Peak Athletic Hypertrophy",
        "language": "english",
        "scenes": [
            {
                "scene_id": 1,
                "spoken_line": "Progressive mechanical tension is the non-negotiable law of muscle growth.",
                "on_screen_text": "MECHANICAL TENSION",
                "estimated_seconds": 2.5,
                "niche": "fitness_bodybuilding",
            },
            {
                "scene_id": 2,
                "spoken_line": "Train with disciplined intensity to force physiological adaptation.",
                "on_screen_text": "MAXIMUM INTENSITY",
                "estimated_seconds": 2.5,
                "niche": "fitness_bodybuilding",
            },
        ],
    },
    {
        "niche": "health_science",
        "topic": "Mitochondrial Longevity Secrets",
        "language": "english",
        "scenes": [
            {
                "scene_id": 1,
                "spoken_line": "Mitochondrial density dictates your cellular biological age.",
                "on_screen_text": "CELLULAR AGE",
                "estimated_seconds": 2.5,
                "niche": "health_science",
            },
            {
                "scene_id": 2,
                "spoken_line": "Targeted biohacking protocols reverse oxidative cellular damage.",
                "on_screen_text": "BIOHACK LONGEVITY",
                "estimated_seconds": 2.5,
                "niche": "health_science",
            },
        ],
    },
    {
        "niche": "astrology_spirituality",
        "topic": "Shani Sade Sati Karmic Blueprint",
        "language": "hindi",
        "scenes": [
            {
                "scene_id": 1,
                "spoken_line": "शनिदेव की साढ़े साती जीवन में केवल अनुशासन सिखाने आती है।",
                "on_screen_text": "शनि साढ़े साती",
                "estimated_seconds": 2.5,
                "niche": "astrology_spirituality",
            },
            {
                "scene_id": 2,
                "spoken_line": "कुंडली के आठवें भाव में कर्मों का संतुलन ही असली समाधान है।",
                "on_screen_text": "कर्म का फल",
                "estimated_seconds": 2.5,
                "niche": "astrology_spirituality",
            },
        ],
    },
]

print("=== STARTING MULTI-NICHE PREVIEW VIDEO RENDERING (5 NICHES) ===")
rendered_reports = []

for idx, script_info in enumerate(niches_to_render, 1):
    niche_name = script_info["niche"]
    topic = script_info["topic"]
    print(f"\n[{idx}/5] Rendering Reel for Niche: '{niche_name}' | Topic: '{topic}'...")

    t0 = time.time()
    out_video = create_cinematic_reel_video(
        script_data=script_info,
        output_filename=f"preview_reel_{niche_name}_{int(time.time())}.mp4",
    )
    render_time = time.time() - t0
    print(f" -> Successfully rendered {out_video.name} in {render_time:.2f}s (Size: {out_video.stat().st_size / (1024*1024):.2f} MB)")

    # Run Video Quality Control Audit
    qc = VideoQualityControl.audit_video(
        video_path=out_video,
        expected_scenes=len(script_info["scenes"]),
        generate_contact_sheet=True,
    )
    print(f" -> QC Audit Passed: {qc.passed} | Duration: {qc.duration}s | Dimensions: {qc.dimensions} | Audio: {qc.has_audio}")
    if not qc.passed:
        print(f" !! QC Errors: {qc.errors}")
    assert qc.passed, f"Video QC failed for {niche_name}: {qc.errors}"
    rendered_reports.append((niche_name, out_video, qc))

print("\n=== ALL 5 MULTI-NICHE PREVIEW REELS RENDERED & QUALITY CONTROL PASSED! ===")
for niche_name, vid, qc in rendered_reports:
    print(f"  [{niche_name.upper()}]: {vid} ({qc.duration}s, {qc.dimensions[0]}x{qc.dimensions[1]})")
