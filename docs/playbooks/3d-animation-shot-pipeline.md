---
name: 3D animation shot pipeline
description: >-
  Use when making any 3D-animated or CGI content (show segments, cutscenes,
  commercials, entrances, intros) from character models, or when adding assets
  or retargeting motion for the studio pipeline.
---
# 3D animation shot pipeline
Run the `media-proof-standard` skill on every render.

## 0. Find the pipeline
Check for the shared animation-studio repo or vendor folder first (look for `pipeline/`, `catalog/`, `find_asset.py`, `fetch_assets.py`, and its README/PIPELINE.md). If a consumer repo has `scripts/setup-animation.sh`, run that. Never rebuild what exists. Copy and extend it; don't edit protected canonical components in place.

## 1. Find assets (donor-first)
- Search the catalog (e.g. `find_asset.py --type hdri --tag night`), then the user's own repos, then commercial-safe open source (Poly Haven, ambientCG, Kenney, Quaternius, KayKit, CMU/ACCAD/100STYLE mocap). Hand-build a blockout only as a last resort, and label it as one.
- Record the license, source URL, and SHA-256 for anything new, and add it to the catalog. Non-commercial material goes in `_reference_only/` and is never used in production.
- Before claiming a model or clip is missing, grep the model folders, the motion folders, and the move catalogs. Two-person moves need both the deliverer and the receiver halves; check the pairing data.

## 2. Write a shot spec
`{scene, set, characters:[{glb, attire, clip, mark, facing}], camera:{type, path, lens, fps}, lights, hdri, vfx, audio, duration}`
Use marks files for multi-character staging, and a beat grid if cut to music.

## 3. Motion
Retarget mocap (BVH/FBX/GLB) to the target rig with the pipeline's retarget tool, following the rig convention in the game repo. Preview every clip on the actual model before using it; reject ones that play with arms stuck out, feet together, or foot sliding. Choose the closest real clip as a labelled STAND-IN rather than faking one.

## 4. Render
- Quick passes: use the headless three.js/GLB renderer.
- Hero quality: use Blender headless (bpy) with HDRI lighting and motion blur where needed.
- Render RGBA for compositing. Use locked cameras for background-swap sequences.
- Output PNG sequences, then assemble the MP4 with ffmpeg.

## 5. Post
Run the ffmpeg finishing chain: grade preset, grain, letterbox, titles and lower thirds, a music and SFX mix normalized to -14 LUFS, and the format exports.

## 6. Save
Version every render (never overwrite). Commit code, specs, catalogs, and small original assets. Big third-party packs stay out of git and are pulled through manifests plus fetch scripts. Keep each file under 90 MB. Save through a PR, merged only if it's clean, CI passes, and nothing is deleted.
