---
name: Media proof standard
description: >-
  Use before calling ANY video, image, render, animation, kit, or music
  deliverable done, and before telling the user something looks better, works,
  or exists.
---
# Media proof standard
No deliverable counts as done until it passes every gate below. If a gate can't be checked, the status is UNKNOWN, and UNKNOWN is never PASS.

## 1. Bytes exist
- Reopen every output file after writing it. Don't trust the writer's return value.
- Videos: run `ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate`. Then fully decode with `ffmpeg -v error -i f.mp4 -f null -`; any error means it's broken. Check the duration against the spec, frame-exact if timing matters.
- Images: open them (e.g. PIL `Image.open().verify()`) and confirm the size matches the spec.
- 3D: load every GLB with gltf-transform or a validator, and confirm mesh, skin, and animation counts.
- Audio: confirm duration and sample rate, measure LUFS and true peak (no clipping), and measure RMS at every cue point that should be silent or should hit.
- Record SHA-256 for every deliverable in PROVENANCE.md or a SHA256SUMS file.

## 2. Content is real
- Extract 3–6 check frames per video (at about 8%, 35%, 62%, and 90%, plus every key beat) and LOOK at them with an image reader. Confirm that:
  - the subject actually appears (the right character, not a T-pose, not off-frame);
  - the text is readable and spelled right;
  - there are no black or empty frames;
  - no banned names or branding appear (OCR with tesseract when a name is banned).
- Use a video-analysis reviewer on the final cut when one is available. Never claim you watched a video yourself.
- You can't hear audio. Say so, and ask the user to listen.

## 3. Proof for edits
- Whenever you edit or improve the user's art, footage, or models, save before/after stills of the same frame side by side, and show them. Never claim "looks better" without that pair.
- Edit the user's own images, models, and footage. Never generate a new face for their characters or replace them with AI imagery. AI images are only OK for non-character backgrounds and textures, and must be labelled AI_PLATE.
- Never restart or regenerate over existing work. Copy it, version it (v2, v3), and keep the old one.

## 4. Honesty labels
In the README and the report, mark every stand-in, placeholder, or missing item explicitly. Use labels like MODEL_MISSING, MISSING_CLIP, STAND-IN, PLACEHOLDER, NOT IN CANON, and AI_PLATE. Never invent canon, stats, testimonials, reviews, ratings, clients, or platform badges. Ads use example data, labelled as example data (FTC).

## 5. Provenance and licenses
PROVENANCE.md lists tools and versions, every source file used (path plus SHA-256), every third-party asset (URL plus license), and how the music was made. Only commercial-safe licenses (CC0, CC-BY with attribution, MIT, Apache, BSD, OFL) go into production. Non-commercial or unclear material goes in `_reference_only/`.

## 6. Report format
Give the user the file paths, durations and sizes, and SHA-256s, plus the check-frame paths you actually looked at, and the stand-ins and caveats. Lead with what's done; never pad. If something failed, say exactly what failed.
