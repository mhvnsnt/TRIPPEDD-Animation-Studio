#!/usr/bin/env python3
"""Self-test for ingest_clip.py.

Creates dummy clips and manifests in a temp folder under /tmp, then
checks: valid 2d ingest, valid 3d-previz ingest, CLI-only ingest, and
refused mislabels (3d-final, missing start/end frames for 2d, invalid
dimension). Prints PASS/FAIL per case; exit 0 only if all pass.

Python 3 standard library only.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INGEST = os.path.join(HERE, "ingest_clip.py")

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"{status}: {name}" + (f" -- {detail}" if detail and not condition else ""))
    if not condition:
        FAILURES.append(name)


def run_ingest(*extra_args):
    return subprocess.run(
        [sys.executable, INGEST, *extra_args],
        capture_output=True, text=True,
    )


def write_clip(path, content):
    with open(path, "wb") as handle:
        handle.write(content)
    return hashlib.sha256(content).hexdigest()


def write_manifest(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    return path


def main():
    work = tempfile.mkdtemp(prefix="ingest_test_", dir="/tmp")
    dest = os.path.join(work, "shots")
    print(f"test folder: {work}")

    # --- valid 2d ---------------------------------------------------
    clip_2d = os.path.join(work, "draft_take1.mp4")
    sha_2d = write_clip(clip_2d, b"dummy 2d clip bytes")
    manifest_2d = write_manifest(os.path.join(work, "shot_2d.json"), {
        "shot_id": "ep01_sc01_sh001", "show": "Test Show", "dimension": "2d",
        "episode": "ep01", "scene": "sc01", "description": "hero waves",
        "start_frame": "frames/ep01_sc01_sh001_start.png",
        "end_frame": "frames/ep01_sc01_sh001_end.png",
        "model": "kling-4.5", "resolution": "480p", "duration_s": 5,
        "prompt": "consistency block + waves", "seed": "42",
        "status": "picked", "output_file": "", "sha256": "", "notes": "",
    })
    result = run_ingest("--clip", clip_2d, "--manifest", manifest_2d, "--dest-root", dest)
    filed_2d = os.path.join(dest, "2d", "ep01_sc01_sh001.mp4")
    check("valid 2d exits 0", result.returncode == 0, result.stderr)
    check("valid 2d filed under 2d/ by shot_id", os.path.isfile(filed_2d))
    check("valid 2d prints sha256", sha_2d in result.stdout, result.stdout)

    # --- valid 3d-previz ---------------------------------------------
    clip_previz = os.path.join(work, "previz_take1.mp4")
    sha_previz = write_clip(clip_previz, b"dummy previz clip bytes")
    manifest_previz = write_manifest(os.path.join(work, "shot_previz.json"), {
        "shot_id": "ep01_sc02_sh001", "show": "Test Show", "dimension": "3d-previz",
        "episode": "ep01", "scene": "sc02", "description": "camera previz",
        "start_frame": "frames/ep01_sc02_sh001_blockout_start.png",
        "end_frame": "frames/ep01_sc02_sh001_blockout_end.png",
        "model": "wan", "resolution": "720p", "duration_s": 6,
        "prompt": "consistency block + push in", "seed": "7",
        "status": "drafted", "output_file": "", "sha256": "", "notes": "",
    })
    result = run_ingest("--clip", clip_previz, "--manifest", manifest_previz, "--dest-root", dest)
    filed_previz = os.path.join(dest, "3d-previz", "ep01_sc02_sh001.mp4")
    check("valid 3d-previz exits 0", result.returncode == 0, result.stderr)
    check("valid 3d-previz filed under 3d-previz/ by shot_id", os.path.isfile(filed_previz))

    # --- index holds both, with hashes --------------------------------
    with open(os.path.join(dest, "manifest_index.json"), encoding="utf-8") as handle:
        index = json.load(handle)
    by_id = {shot["shot_id"]: shot for shot in index["shots"]}
    check("index has both shots", set(by_id) == {"ep01_sc01_sh001", "ep01_sc02_sh001"},
          str(sorted(by_id)))
    check("index 2d sha256 correct", by_id["ep01_sc01_sh001"]["sha256"] == sha_2d)
    check("index 3d-previz sha256 correct", by_id["ep01_sc02_sh001"]["sha256"] == sha_previz)
    check("index output_file recorded",
          by_id["ep01_sc01_sh001"]["output_file"] == os.path.join("2d", "ep01_sc01_sh001.mp4"))
    check("index status ingested", by_id["ep01_sc01_sh001"]["status"] == "ingested")

    # --- refused: generated clip labelled 3d-final ---------------------
    manifest_final = write_manifest(os.path.join(work, "shot_final.json"), {
        "shot_id": "ep01_sc02_sh002", "dimension": "3d-final",
        "start_frame": "frames/a.png", "end_frame": "frames/b.png",
        "model": "kling-4.5",
    })
    result = run_ingest("--clip", clip_previz, "--manifest", manifest_final, "--dest-root", dest)
    check("3d-final refused (exit 2)", result.returncode == 2, result.stdout + result.stderr)
    check("3d-final error explains previz", "3d-previz" in result.stderr, result.stderr)
    check("3d-final clip not filed",
          not os.path.exists(os.path.join(dest, "3d-final", "ep01_sc02_sh002.mp4")))

    # --- refused: 2d with missing start/end frame refs -----------------
    manifest_no_frames = write_manifest(os.path.join(work, "shot_no_frames.json"), {
        "shot_id": "ep01_sc01_sh002", "dimension": "2d", "model": "kling-4.5",
    })
    result = run_ingest("--clip", clip_2d, "--manifest", manifest_no_frames, "--dest-root", dest)
    check("2d missing frames refused (exit 2)", result.returncode == 2,
          result.stdout + result.stderr)
    check("2d missing frames error names the frame", "start_frame" in result.stderr, result.stderr)
    check("2d missing frames clip not filed",
          not os.path.exists(os.path.join(dest, "2d", "ep01_sc01_sh002.mp4")))

    # --- refused: invalid dimension ------------------------------------
    result = run_ingest("--clip", clip_2d, "--dest-root", dest,
                        "--shot-id", "ep01_sc01_sh003", "--dimension", "2.5d",
                        "--start-frame", "frames/a.png", "--end-frame", "frames/b.png")
    check("dimension 2.5d refused (exit 2)", result.returncode == 2,
          result.stdout + result.stderr)

    # --- CLI-only valid ingest (no manifest file) -----------------------
    result = run_ingest("--clip", clip_2d, "--dest-root", dest,
                        "--shot-id", "ep01_sc01_sh004", "--dimension", "2d",
                        "--start-frame", "frames/a.png", "--end-frame", "frames/b.png",
                        "--model", "wan", "--resolution", "720p", "--duration-s", "4")
    check("CLI-only valid 2d exits 0", result.returncode == 0, result.stderr)
    check("CLI-only valid 2d filed",
          os.path.isfile(os.path.join(dest, "2d", "ep01_sc01_sh004.mp4")))

    # --- re-ingest updates index instead of duplicating -----------------
    result = run_ingest("--clip", clip_2d, "--manifest", manifest_2d, "--dest-root", dest)
    with open(os.path.join(dest, "manifest_index.json"), encoding="utf-8") as handle:
        index = json.load(handle)
    ids = [shot["shot_id"] for shot in index["shots"]]
    check("re-ingest exits 0", result.returncode == 0, result.stderr)
    check("re-ingest does not duplicate index entry", ids.count("ep01_sc01_sh001") == 1, str(ids))

    if FAILURES:
        print(f"\n{len(FAILURES)} FAILURE(S): {', '.join(FAILURES)}")
        return 1
    print("\nALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
