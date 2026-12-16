#!/usr/bin/env python3
"""Ingest a generated clip (Kling 4.5 / Wan) into a shots folder.

The law this tool enforces: 2D is 2D, 3D is 3D, separate.
Generated video is a 2D-route tool, and for 3D shows it is previz /
reference / inserts only. So a generated clip may be labelled exactly
"2d" or "3d-previz" -- never "3d-final", never anything else.

Usage:
    python3 ingest_clip.py --clip FILE --manifest shot.json --dest-root DIR
    python3 ingest_clip.py --clip FILE --shot-id ID --dimension 2d \
        --start-frame F --end-frame F --dest-root DIR

On success the clip is copied to DIR/2d/<shot_id><ext> or
DIR/3d-previz/<shot_id><ext>, its SHA-256 is computed, the entry is
appended/updated in DIR/manifest_index.json, and a JSON result is
printed to stdout.

Exit codes: 0 = ingested, 2 = validation refused the clip,
1 = file / IO error. Errors go to stderr.

Python 3 standard library only.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

ALLOWED_DIMENSIONS = ("2d", "3d-previz")
ALLOWED_MODELS = ("kling-4.5", "wan")
FIELDS = (
    "shot_id", "show", "dimension", "episode", "scene", "description",
    "start_frame", "end_frame", "model", "resolution", "duration_s",
    "prompt", "seed", "status", "output_file", "sha256", "notes",
)
SHOT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class Refused(Exception):
    """Validation refusal: the clip must not be filed as labelled."""


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        raise Refused(f"manifest not found: {path}")
    except json.JSONDecodeError as exc:
        raise Refused(f"manifest is not valid JSON ({path}): {exc}")
    if not isinstance(data, dict):
        raise Refused(f"manifest must be a JSON object, got {type(data).__name__}: {path}")
    return data


def validate(entry):
    shot_id = entry.get("shot_id")
    if not shot_id or not isinstance(shot_id, str):
        raise Refused("missing shot_id: set it in the manifest or pass --shot-id")
    if ".." in shot_id or not SHOT_ID_RE.match(shot_id):
        raise Refused(
            f"unsafe shot_id {shot_id!r}: use letters, digits, '.', '_' or '-' only, "
            "starting with a letter or digit"
        )

    dimension = entry.get("dimension")
    if dimension == "3d-final":
        raise Refused(
            "dimension '3d-final' refused: a generated clip (Kling/Wan) is never a "
            "3D final. Final 3D is real 3D models/rigs in Godot/Blender. "
            "Label generated previz '3d-previz', or generated 2D-route work '2d'."
        )
    if dimension not in ALLOWED_DIMENSIONS:
        raise Refused(
            f"dimension {dimension!r} refused: must be exactly '2d' or '3d-previz'. "
            "2D is 2D, 3D is 3D -- no 2.5d, no flat-angle 3D as 2D, "
            "no generated clip as 3D final."
        )

    if dimension == "2d":
        for field in ("start_frame", "end_frame"):
            value = entry.get(field)
            if not value or not isinstance(value, str) or not value.strip():
                raise Refused(
                    f"dimension '2d' refused: missing {field} reference. "
                    "Kling 4.5 takes a start frame and an end frame only, "
                    "so a 2D shot must record both frames."
                )

    model = entry.get("model")
    if model and model not in ALLOWED_MODELS:
        raise Refused(
            f"model {model!r} refused: must be 'kling-4.5' or 'wan' "
            "(leave empty only if genuinely unknown)"
        )

    duration = entry.get("duration_s")
    if duration not in (None, ""):
        try:
            duration_value = float(duration)
        except (TypeError, ValueError):
            raise Refused(f"duration_s {duration!r} refused: must be a number of seconds")
        if duration_value <= 0:
            raise Refused(f"duration_s {duration!r} refused: must be greater than 0")
        entry["duration_s"] = duration_value


def update_index(dest_root, entry):
    index_path = os.path.join(dest_root, "manifest_index.json")
    shots = []
    if os.path.exists(index_path):
        try:
            with open(index_path, "r", encoding="utf-8") as handle:
                existing = json.load(handle)
        except json.JSONDecodeError as exc:
            raise Refused(
                f"existing index is not valid JSON, refusing to overwrite it "
                f"({index_path}): {exc}"
            )
        if isinstance(existing, dict) and isinstance(existing.get("shots"), list):
            shots = existing["shots"]
        elif isinstance(existing, list):
            shots = existing
        else:
            raise Refused(
                f"existing index has an unexpected shape, refusing to overwrite it: {index_path}"
            )

    for position, old in enumerate(shots):
        if isinstance(old, dict) and old.get("shot_id") == entry["shot_id"]:
            shots[position] = entry
            break
    else:
        shots.append(entry)

    # Write atomically so a crash cannot leave a half-written index.
    fd, tmp_path = tempfile.mkstemp(dir=dest_root, prefix=".manifest_index.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"shots": shots}, handle, indent=2)
            handle.write("\n")
        os.replace(tmp_path, index_path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
    return index_path


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Ingest a generated clip, enforcing the 2d / 3d-previz labels."
    )
    parser.add_argument("--clip", required=True, help="path to the generated clip file")
    parser.add_argument("--manifest", help="path to a shot manifest JSON file")
    parser.add_argument("--dest-root", required=True,
                        help="shots folder; clip lands in <dest-root>/2d/ or <dest-root>/3d-previz/")
    parser.add_argument("--force", action="store_true",
                        help="overwrite an existing filed clip with different content")
    # Manifest fields, as an alternative to (or override of) --manifest.
    parser.add_argument("--shot-id")
    parser.add_argument("--show")
    parser.add_argument("--dimension", help="exactly '2d' or '3d-previz'")
    parser.add_argument("--episode")
    parser.add_argument("--scene")
    parser.add_argument("--description")
    parser.add_argument("--start-frame")
    parser.add_argument("--end-frame")
    parser.add_argument("--model", help="'kling-4.5' or 'wan'")
    parser.add_argument("--resolution")
    parser.add_argument("--duration-s", type=float)
    parser.add_argument("--prompt")
    parser.add_argument("--seed")
    parser.add_argument("--status")
    parser.add_argument("--notes")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    try:
        entry = {field: "" for field in FIELDS}
        if args.manifest:
            entry.update(load_manifest(args.manifest))
        for field in FIELDS:
            value = getattr(args, field, None)
            if value is not None:
                entry[field] = value

        validate(entry)

        if not os.path.isfile(args.clip):
            raise Refused(f"clip not found: {args.clip}")

        clip_sha = sha256_of(args.clip)
        extension = os.path.splitext(args.clip)[1].lower()
        dest_dir = os.path.join(args.dest_root, entry["dimension"])
        os.makedirs(dest_dir, exist_ok=True)
        dest_path = os.path.join(dest_dir, entry["shot_id"] + extension)

        if os.path.exists(dest_path) and os.path.abspath(dest_path) != os.path.abspath(args.clip):
            if sha256_of(dest_path) != clip_sha and not args.force:
                raise Refused(
                    f"destination already exists with different content: {dest_path}. "
                    "Re-run with --force only if replacing it is intended."
                )

        if os.path.abspath(dest_path) != os.path.abspath(args.clip):
            shutil.copyfile(args.clip, dest_path)

        entry["output_file"] = os.path.join(entry["dimension"], entry["shot_id"] + extension)
        entry["sha256"] = clip_sha
        entry["status"] = "ingested"
        index_path = update_index(args.dest_root, entry)

    except Refused as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps({
        "result": "ingested",
        "shot_id": entry["shot_id"],
        "dimension": entry["dimension"],
        "output_file": entry["output_file"],
        "dest_path": dest_path,
        "sha256": clip_sha,
        "manifest_index": index_path,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
