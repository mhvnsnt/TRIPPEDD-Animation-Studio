# Free-Stack Pipeline Stage — TRIPPEDD-Animation-Studio

Staged 2026-11-20 (lane B, Harmony + free-stack wire-up, branch
`tools/free-stack-wireup-20261120`). Sources: mhvnsnt/dream-girl branch
`tools/harmony-equivalents` (@8e2ffdada272679918c0dd8df9b3f648c9926732) and
branch `tools/production-stack-free` (@91314564). Binaries live on
releases `harmony-equivalents-20261120` and `production-stack-free-20261120`
on mhvnsnt/dream-girl — fetch + verify with `tools/free-stack/fetch-verify.sh`.

## This repo's pipeline

Root `PIPELINE.md` flow: **Acquire → Index → Find → Shot → Retarget →
Post → Proof → Consumers**. The tools below slot into that flow; they do
not replace any stage. Blender headless render (`render/blender_scene.py`)
stays the hero path; `render/threejs_intro/` stays the archived
animatic path.

Existing seats these tools complement (NOT duplicated): Blender
Grease Pencil / compositor + EEVEE, `post/finish.py` (grade, grain,
letterbox, titles, music+SFX mix, -14 LUFS), `retarget/retarget_core.py`.
AnimLab is already staged on branch `tools/animlab-wireup-20261120` —
NOT re-staged here. Tahoma2D 1.6.3 (best overall Harmony equivalent)
is already wired in dream-girl — NOT re-pulled here.

## Stage map — each tool's exact slot in this repo's flow

| Tool | Version | Slot in this repo's flow | Status |
|---|---|---|---|
| Synfig Studio | 1.5.5 | **Shot (rig / tween)** — bone-rigged cut-out characters + automatic vector tweening feeding the Shot stage; the live rigging pick | LANDED on `harmony-equivalents-20261120` |
| Rigby2D | 0.5.1 | **Shot (rig / tween)** — 2D skeletal + mesh animation, IK + physics, JSON/.skel export; the live Spine/Moho cover, alongside Synfig. Retargeting itself stays in `retarget/retarget_core.py` | LANDED on `production-stack-free-20261120` |
| AniCraft | 0.2.1 | **Shot (interchange)** — clean-room Animate reimplementation (XFL/FLA/SWF per project description) feeding Animate-format material into Shot; FLA-compat test still owed | LANDED on `production-stack-free-20261120` |
| Enve | continuous d919d4d (2021-06-22) | **Shot (rig / tween), SPARE seat only** — STALE upstream (last push 2022-09-25); do not plan new production on it | LANDED on `harmony-equivalents-20261120` |
| Pencil2D | 0.7.2 | **Before Shot (draw)** — hand-drawn frame-by-frame roughs, timing tests, light cel work | LANDED on `production-stack-free-20261120` |
| Douga | build 1116 | **Before Shot (draw / line-test)** — pen-first cel animation with a real dope sheet; Windows 10/11 64-bit only; free exports carry a small "made with douga.app" watermark | LANDED on `production-stack-free-20261120` |
| Glaxnimate | 0.6.0-series | **Post (motion graphics / titles)** — Lottie + animated SVG feeding `post/finish.py` titles; Kdenlive companion. NOT character rigging | LANDED on `harmony-equivalents-20261120` |
| Wick Editor | 1.19.0 pre-release (2020-12-11) | **Animatics / quick cartoons** — Flash-style vector drawing, symbols, motion tweens, in-editor JavaScript; desktop builds stale since 2020, web editor live | LANDED on `harmony-equivalents-20261120` |
| Kdenlive | 26.08.3 | **Post (finish / edit, primary)** — cutting episodes, assembling renders, subtitles, colour, alongside `post/finish.py` | LANDED on `production-stack-free-20261120` |
| Olive | 0.2.0-nightly | **Post (finish / edit, secondary, alpha)** — node-based experiments + fallback only; PAUSED upstream, do NOT cut deadline work in it | LANDED on `production-stack-free-20261120` |

## Composite

Compositing stays in the Blender compositor + EEVEE and the Tahoma2D /
OpenToonz node schematic (Tahoma2D already wired). None of the tools
above replaces the composite stage.

## Proof / QC gate — same gate as the rest of the repo

`post/proof.py` is mandatory (see `docs/playbooks/media-proof-standard.md`):
reopen bytes, ffprobe, SHA-256, check frames, loudness — and `visual_qc`
stays `QC_PENDING` until someone looks. Same proof/QC gate as every
other deliverable in this repo. A tool being LANDED here means its binary
is verified (size + SHA-256) — it does NOT mean a shot made with it has
passed QC.

## GPU route (owner law 2026-11-20)

GPU-accelerated work (Kdenlive/Olive effects + preview, Cycles/EEVEE
renders that want a GPU) routes via Kaggle GPU / Colab / Lightning AI /
Oracle — the coordinator owns that routing. CPU fallback works (Cycles
CPU + OIDN is this repo's documented path). Never a dead end for lack
of a local GPU.
