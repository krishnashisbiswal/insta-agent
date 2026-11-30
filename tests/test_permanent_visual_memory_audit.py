"""
Comprehensive Audit & Hardening Test Suite for Permanent Visual Memory & Duplicate Prevention.

Verifies all production requirements:
1. Exact duplicates rejection (regardless of file name or directory).
2. Resized duplicates rejection (perceptual invariant matching).
3. Re-rendered similar scenes rejection (near-duplicate temporal/camera threshold).
4. Different compositions using the same 3D asset are NOT falsely flagged as duplicates.
5. Registry persistence across separate executions (disk serialization, cache invalidation).
6. Concurrent registry updates without data loss.
7. Deleted media with retained visual history (fingerprint permanence after unlink).
8. Safe recovery strategy when registry file is missing or corrupted.
9. Full schema verification: visual_identity, scene_description, niche, subject,
   object_type, composition_fingerprint, generation_timestamp, publication_status.
10. Uniqueness is NEVER claimed based only on file names or file paths.
"""

import json
import os
import shutil
import sys
import threading
import time
import uuid
from pathlib import Path
from PIL import Image, ImageDraw
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.storage.permanent_visual_memory import PermanentVisualMemory
from app.video.engine_3d import Engine3D


@pytest.fixture
def isolated_visual_memory(tmp_path, monkeypatch):
    """Sets up an isolated test registry file and resets in-memory cache."""
    test_storage = tmp_path / "storage"
    test_storage.mkdir(parents=True, exist_ok=True)

    perm_file = test_storage / "permanent_visual_registry.json"
    legacy_file = test_storage / "used_visuals_registry.json"
    lock_file = test_storage / "visual_memory.lock"

    monkeypatch.setattr("app.storage.permanent_visual_memory.STORAGE_DIR", test_storage)
    monkeypatch.setattr("app.storage.permanent_visual_memory.PERMANENT_REGISTRY_FILE", perm_file)
    monkeypatch.setattr("app.storage.permanent_visual_memory.LEGACY_REGISTRY_FILE", legacy_file)
    monkeypatch.setattr("app.storage.permanent_visual_memory.LOCK_FILE", lock_file)

    PermanentVisualMemory._cache_loaded = False
    PermanentVisualMemory._records = {}
    PermanentVisualMemory._sha256_set = set()
    PermanentVisualMemory._source_identities = set()
    PermanentVisualMemory._last_disk_mtime_ns = 0
    PermanentVisualMemory._last_disk_size = 0

    return {
        "root": tmp_path,
        "storage": test_storage,
        "perm_file": perm_file,
        "legacy_file": legacy_file,
    }


def create_rendered_pattern(path: Path, pattern_id: int = 1, size=(540, 960)) -> Path:
    """Generates a distinctive visual pattern with shapes and colors for perceptual testing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", size, (20 + (pattern_id * 35) % 200, 30 + (pattern_id * 50) % 180, 40 + (pattern_id * 70) % 190))
    draw = ImageDraw.Draw(img)

    for i in range(10):
        x0 = (i * 45 + pattern_id * 30) % (size[0] - 80)
        y0 = (i * 75 + pattern_id * 40) % (size[1] - 80)
        draw.rectangle([x0, y0, x0 + 70, y0 + 70], fill=((pattern_id * 80 + i * 20) % 255, (i * 30) % 255, (255 - i * 25) % 255))
        draw.ellipse([x0 + 10, y0 + 10, x0 + 60, y0 + 60], fill=(255, 215, 0))

    img.save(str(path), format="JPEG", quality=95)
    return path


# =============================================================================
# 1. EXACT DUPLICATES TEST
# =============================================================================
def test_exact_duplicates(isolated_visual_memory):
    """Proves exact identical images are detected and rejected even with renamed files in different paths."""
    tmp = isolated_visual_memory["root"]
    orig_path = create_rendered_pattern(tmp / "original_render.jpg", pattern_id=1)

    # Register original
    rec = PermanentVisualMemory.record_used_visual(
        image_input=orig_path,
        source_identity="original_render.jpg",
        scene_description="Neural network synapse firing",
        niche="technology",
        subject="AI Neural Core",
        object_type="neural_network",
        publication_status="PUBLISHED",
    )
    assert rec["asset_id"]

    # Exact duplicate saved under completely different name and path
    dup_path = tmp / "nested" / "completely_different_name_001.jpg"
    dup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(orig_path, dup_path)

    is_dup, reason, match = PermanentVisualMemory.check_duplicate(dup_path)
    assert is_dup is True, "Exact copy must be detected as duplicate"
    assert "Exact SHA-256 match" in reason or "match" in reason.lower()
    assert match is not None
    assert match["asset_id"] == rec["asset_id"]


# =============================================================================
# 2. RESIZED DUPLICATES TEST
# =============================================================================
def test_resized_duplicates(isolated_visual_memory):
    """Proves resized images (e.g., 1080x1920 downscaled to 540x960) are caught via perceptual hashing."""
    tmp = isolated_visual_memory["root"]
    high_res_path = create_rendered_pattern(tmp / "high_res_1080x1920.jpg", pattern_id=2, size=(1080, 1920))

    rec = PermanentVisualMemory.record_used_visual(
        image_input=high_res_path,
        scene_description="DNA Double Helix strand rotation",
        niche="health_science",
        subject="DNA Helix",
        object_type="dna_helix",
    )

    # Downscale image to 540x960 (new bytes, different file size, different SHA-256)
    with Image.open(high_res_path) as im:
        resized_im = im.resize((540, 960), Image.Resampling.LANCZOS)
        resized_path = tmp / "resized_540x960.jpg"
        resized_im.save(str(resized_path), format="JPEG", quality=85)

    assert high_res_path.stat().st_size != resized_path.stat().st_size
    fp_high = PermanentVisualMemory.compute_fingerprints(high_res_path)
    fp_resized = PermanentVisualMemory.compute_fingerprints(resized_path)
    assert fp_high["sha256"] != fp_resized["sha256"], "Cryptographic hash must differ"

    # Must be caught by perceptual hash duplicate detection
    is_dup, reason, match = PermanentVisualMemory.check_duplicate(resized_path)
    assert is_dup is True, "Resized duplicate must be detected by perceptual hash"
    assert match is not None
    assert match["asset_id"] == rec["asset_id"]


# =============================================================================
# 3. RE-RENDERED SIMILAR SCENES TEST
# =============================================================================
def test_rerendered_similar_scenes(isolated_visual_memory):
    """Proves re-rendered frames of the same scene with tiny time delta are detected as near-duplicates."""
    e = Engine3D()
    frame_t1 = e.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="DNA",
        scene_number=1,
        total_scenes=3,
        planet_type="dna_helix",
        niche="health_science",
        camera_motion="orbit_clockwise",
    )
    frame_t1_path = isolated_visual_memory["root"] / "frame_t1.jpg"
    frame_t1.save(str(frame_t1_path), format="JPEG", quality=95)

    rec = PermanentVisualMemory.record_used_visual(
        image_input=frame_t1_path,
        scene_description="DNA Helix revolving clockwise",
        niche="health_science",
        subject="DNA Helix",
        object_type="dna_helix",
        composition_metadata={"camera_motion": "orbit_clockwise", "camera_shot": "medium"},
    )

    # Re-render near identical scene (t=1.03s, delta 30ms)
    frame_t2 = e.render_full_3d_scene_frame(
        t=1.03,
        on_screen_text="DNA",
        scene_number=1,
        total_scenes=3,
        planet_type="dna_helix",
        niche="health_science",
        camera_motion="orbit_clockwise",
    )
    frame_t2_path = isolated_visual_memory["root"] / "frame_t2.jpg"
    frame_t2.save(str(frame_t2_path), format="JPEG", quality=95)

    is_dup, reason, match = PermanentVisualMemory.check_duplicate(
        frame_t2_path,
        object_type="dna_helix",
        composition_metadata={"camera_motion": "orbit_clockwise", "camera_shot": "medium"},
    )
    assert is_dup is True, "Re-rendered near-identical frame must be caught as near-duplicate"


# =============================================================================
# 4. DIFFERENT COMPOSITIONS USING THE SAME 3D ASSET TEST (NO FALSE POSITIVES)
# =============================================================================
def test_different_compositions_using_same_3d_asset(isolated_visual_memory):
    """
    Proves that reusing the SAME 3D model (e.g. neural_network) with a GENUINELY DIFFERENT
    composition (close-up vs wide-angle vs reveal) is NOT flagged as a duplicate.
    Avoids false positives!
    """
    e = Engine3D()

    # Composition 1: Dramatic Close-Up Shot
    frame_closeup = e.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="AI DEEP DIVE",
        scene_number=1,
        total_scenes=3,
        planet_type="neural_network",
        niche="technology",
        camera_motion="close_up",
    )
    closeup_path = isolated_visual_memory["root"] / "neural_closeup.jpg"
    frame_closeup.save(str(closeup_path), format="JPEG", quality=95)

    rec = PermanentVisualMemory.record_used_visual(
        image_input=closeup_path,
        scene_description="Macro close-up view of neural network synapse cluster",
        niche="technology",
        subject="Neural Network",
        object_type="neural_network",
        composition_metadata={"camera_motion": "close_up", "camera_shot": "close-up", "lighting": "focused"},
        publication_status="PUBLISHED",
    )

    # Composition 2: Establishing Wide-Angle Shot of the same 3D asset
    frame_wide = e.render_full_3d_scene_frame(
        t=1.0,
        on_screen_text="GLOBAL AI SYSTEM",
        scene_number=1,
        total_scenes=3,
        planet_type="neural_network",
        niche="technology",
        camera_motion="wide_angle",
    )
    wide_path = isolated_visual_memory["root"] / "neural_wide.jpg"
    frame_wide.save(str(wide_path), format="JPEG", quality=95)

    # Pre-render check: Proves scene planner recognizes different composition
    is_plan_dup, plan_reason, _ = PermanentVisualMemory.check_scene_plan_duplicate(
        niche="technology",
        subject="Neural Network",
        object_type="neural_network",
        camera_shot="wide",
        camera_motion="wide_angle",
        scene_description="Establishing wide angle of entire network ecosystem",
    )
    assert is_plan_dup is False, "Different composition scene plan must NOT be flagged as duplicate"

    # Post-render check: Proves rendered wide shot is NOT flagged as duplicate of close-up shot
    is_dup, reason, _ = PermanentVisualMemory.check_duplicate(
        wide_path,
        object_type="neural_network",
        composition_metadata={"camera_motion": "wide_angle", "camera_shot": "wide"},
    )
    assert is_dup is False, f"Different composition of same 3D asset must not be rejected! (Reason was: {reason})"


# =============================================================================
# 5. REGISTRY PERSISTENCE ACROSS SEPARATE EXECUTIONS TEST
# =============================================================================
def test_registry_persistence_across_separate_executions(isolated_visual_memory):
    """Proves registry data survives process cache purges and disk reloads."""
    tmp = isolated_visual_memory["root"]
    img_path = create_rendered_pattern(tmp / "persistent_asset.jpg", pattern_id=5)

    rec = PermanentVisualMemory.record_used_visual(
        image_input=img_path,
        scene_description="Financial Candlestick surge analysis",
        niche="finance",
        subject="Candlestick Chart",
        object_type="candlestick_chart",
        publication_status="PUBLISHED",
    )
    asset_id = rec["asset_id"]

    # Invalidate in-memory cache completely to simulate fresh execution / restart
    PermanentVisualMemory._cache_loaded = False
    PermanentVisualMemory._records = {}
    PermanentVisualMemory._sha256_set = set()
    PermanentVisualMemory._source_identities = set()

    # Reload from disk
    reloaded = PermanentVisualMemory.load_registry()
    assert asset_id in reloaded["records"]
    saved_rec = reloaded["records"][asset_id]
    assert saved_rec["object_type"] == "candlestick_chart"
    assert saved_rec["niche"] == "finance"
    assert saved_rec["publication_status"] == "PUBLISHED"
    assert saved_rec["composition_fingerprint"].startswith("comp::")


# =============================================================================
# 6. CONCURRENT REGISTRY UPDATES TEST
# =============================================================================
def test_concurrent_registry_updates(isolated_visual_memory):
    """Proves multiple concurrent threads writing to registry do not lose updates."""
    tmp = isolated_visual_memory["root"]
    num_threads = 8
    threads = []
    recorded_ids = []
    lock = threading.Lock()

    def worker(worker_id):
        img_p = create_rendered_pattern(tmp / f"worker_{worker_id}.jpg", pattern_id=worker_id + 10)
        rec = PermanentVisualMemory.record_used_visual(
            image_input=img_p,
            scene_description=f"Concurrent scene from worker {worker_id}",
            niche="fitness",
            subject=f"Anatomical Muscle {worker_id}",
            object_type="anatomical_muscle",
        )
        with lock:
            recorded_ids.append(rec["asset_id"])

    for i in range(num_threads):
        t = threading.Thread(target=worker, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Verify all records exist in registry file
    registry = PermanentVisualMemory.load_registry()
    records = registry["records"]
    assert len(recorded_ids) == num_threads
    for r_id in recorded_ids:
        assert r_id in records, f"Record {r_id} lost during concurrent execution!"


# =============================================================================
# 7. DELETED MEDIA WITH RETAINED VISUAL HISTORY TEST
# =============================================================================
def test_deleted_media_with_retained_visual_history(isolated_visual_memory):
    """Proves fingerprints remain in registry and reject future duplicates even after source files are unlinked."""
    tmp = isolated_visual_memory["root"]
    img_path = create_rendered_pattern(tmp / "disposable_image.jpg", pattern_id=7)

    # 1. Record fingerprint
    rec = PermanentVisualMemory.record_used_visual(
        image_input=img_path,
        scene_description="Gold bar vault storage",
        niche="finance",
        subject="Gold Bar",
        object_type="gold_bar",
    )

    # 2. Delete source file completely from disk to save storage
    img_path.unlink()
    assert not img_path.exists(), "Source media file must be unlinked"

    # 3. Re-render an identical visual in a new temporary location
    fresh_duplicate = create_rendered_pattern(tmp / "new_job_dir" / "identical_scene.jpg", pattern_id=7)

    # 4. Check duplicate against permanent history
    is_dup, reason, match = PermanentVisualMemory.check_duplicate(fresh_duplicate)
    assert is_dup is True, "Duplicate must be rejected by retained history even after old file deletion"
    assert match is not None
    assert match["asset_id"] == rec["asset_id"]


# =============================================================================
# 8. SAFE RECOVERY STRATEGY IF REGISTRY CORRUPTED
# =============================================================================
def test_safe_recovery_strategy_if_registry_corrupted(isolated_visual_memory):
    """Proves automated recovery restores from backup or snapshots when registry file is corrupted."""
    tmp = isolated_visual_memory["root"]
    img_path = create_rendered_pattern(tmp / "asset_for_recovery.jpg", pattern_id=8)

    rec = PermanentVisualMemory.record_used_visual(
        image_input=img_path,
        scene_description="Saturn Rings celestial angle",
        niche="astrology",
        subject="Saturn",
        object_type="shani_saturn",
    )
    perm_file = isolated_visual_memory["perm_file"]
    assert perm_file.exists()

    # Corrupt the registry file intentionally with malformed partial JSON
    with open(perm_file, "w", encoding="utf-8") as f:
        f.write('{"schema_version": "2.0.0", "records": { "corrupted_incomplete": ')

    # Reset in-memory cache
    PermanentVisualMemory._cache_loaded = False
    PermanentVisualMemory._records = {}

    # Read registry: SafeStore should detect corruption, quarantine, and restore from .bak
    recovered = PermanentVisualMemory.load_registry()
    assert isinstance(recovered, dict)
    assert "records" in recovered
    assert rec["asset_id"] in recovered["records"], "Registry must be restored from .bak backup"


# =============================================================================
# 9. SCHEMA VERIFICATION TEST
# =============================================================================
def test_schema_verification_all_required_fields(isolated_visual_memory):
    """Proves all 8 required metadata fields are stored in the permanent visual record."""
    tmp = isolated_visual_memory["root"]
    img_path = create_rendered_pattern(tmp / "schema_test.jpg", pattern_id=9)

    rec = PermanentVisualMemory.record_used_visual(
        image_input=img_path,
        source_identity="schema_test.jpg",
        scene_description="Quantum processor core humming",
        niche="technology",
        subject="Quantum Processor",
        object_type="quantum_cube",
        composition_metadata={"camera_shot": "macro", "camera_motion": "dolly_in", "lighting": "neon"},
        publication_status="PUBLISHED",
    )

    # Verify all required fields
    assert rec.get("visual_identity") == "schema_test.jpg"
    assert rec.get("scene_description") == "Quantum processor core humming"
    assert rec.get("niche") == "technology"
    assert rec.get("subject") == "Quantum Processor"
    assert rec.get("object_type") == "quantum_cube"
    assert rec.get("composition_fingerprint")
    assert rec.get("generation_timestamp")
    assert rec.get("publication_status") == "PUBLISHED"

    # Test update_publication_status
    updated = PermanentVisualMemory.update_publication_status(rec["asset_id"], "VERIFIED")
    assert updated is True
    assert PermanentVisualMemory.load_registry()["records"][rec["asset_id"]]["publication_status"] == "VERIFIED"


# =============================================================================
# 10. NO UNIQUENESS CLAIMED BASED ONLY ON FILENAME OR PATH
# =============================================================================
def test_no_uniqueness_claimed_by_filename_alone(isolated_visual_memory):
    """
    Proves:
    1. Renaming a duplicate file does NOT fool the detector.
    2. A fresh, visually distinct file that happens to share a common filename (e.g. 'scene1.jpg')
       is NOT falsely blocked if its visual content is genuinely unique.
    """
    tmp = isolated_visual_memory["root"]

    # File A: Registered under generic name 'scene1.jpg'
    file_a = create_rendered_pattern(tmp / "scene1.jpg", pattern_id=10)
    PermanentVisualMemory.record_used_visual(
        image_input=file_a,
        source_identity="scene1.jpg",
        scene_description="Scene A Pattern",
    )

    # Sub-test 1: Renamed duplicate with random UUID filename
    renamed_duplicate = tmp / f"random_{uuid.uuid4().hex}.jpg"
    shutil.copy2(file_a, renamed_duplicate)
    is_dup, reason, _ = PermanentVisualMemory.check_duplicate(renamed_duplicate)
    assert is_dup is True, "Renaming a file must not bypass duplicate detection"

    # Sub-test 2: Genuinely unique visual content saved with the same generic filename in another dir
    fresh_unique = create_rendered_pattern(tmp / "sub_folder" / "scene1.jpg", pattern_id=45)
    is_dup_unique, _, _ = PermanentVisualMemory.check_duplicate(fresh_unique)
    assert is_dup_unique is False, "Visually unique image must NOT be rejected just because filename is 'scene1.jpg'"
