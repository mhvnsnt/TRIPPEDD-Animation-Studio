# AnimLab pipeline stage — TRIPPEDD-Animation-Studio

Staged 2026-11-20 on branch `tools/animlab-wireup-20261120` (AnimLab wire-up, binaries UNFETCHED — see
`tools/animlab/README.md`).

## Where AnimLab slots in

This repo's root PIPELINE.md defines the pipeline: Acquire (fetch_assets.py, license-gated) -> catalog -> render_shot.py -> Blender 4.2 headless render -> post/finish.py (grade, grain, letterbox, titles, music+SFX mix, -14 LUFS) -> scene.mp4 + 9:16 -> post/proof.py -> visual QC. AnimLab slots in as a Draw -> Rig/Tween -> Composite stage BEFORE the Blender render / alongside post/finish: vector drawing, Bone/Game Bone/Curve/Envelope rigging and tweening, node-graph compositing, multi-camera timeline, MP4/PNG export. AnimLab output feeds the same proof/QC gate (reopen, check frames) as every other stage — nothing ships unproofed.

## Stages AnimLab covers (for this show)

1. **Draw** — vector drawing, pegs.
2. **Rig/Tween** — Bone / Game Bone / Curve / Envelope rigging, tweening.
3. **Composite** — node-graph compositing, multi-camera timeline, audio mixer.
4. **Finish** — MP4 / PNG export.

## What AnimLab does NOT do here

- It does not replace this show's existing core pipeline or its locked rules.
- It does not ship unproofed: AnimLab output goes through the same own-eyes / proof
  gate as every other stage before it reaches the owner.
- Binaries are UNFETCHED as of 2026-11-20 (itch 429). Until `fetch-animlab.sh` lands
  them on Release `animlab-v0.2.26`, this stage is docs + fetch route only.
