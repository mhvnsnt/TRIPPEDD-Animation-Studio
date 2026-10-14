# Playbooks (read before making videos, kits, or animation)

These are the studio's working standards. Any agent or person producing media for a TRIPPEDD repo reads the relevant
playbook first. **The media proof standard is mandatory for every deliverable.**

| playbook | use it when |
|---|---|
| [media-proof-standard.md](media-proof-standard.md) | **always** - before calling any video, image, render, animation, kit or music "done" (bytes reopened, SHA-256, check frames looked at, honesty labels, provenance) |
| [3d-animation-shot-pipeline.md](3d-animation-shot-pipeline.md) | any 3D / CGI content: show segments, cutscenes, commercials, entrances, intros; adding assets; retargeting motion |
| [video-production-trailers-ads-demos-fmv.md](video-production-trailers-ads-demos-fmv.md) | any video: game intro FMV, trailer, commercial, ad cut, demo, entrance video, show segment |
| [game-marketing-kit-builder.md](game-marketing-kit-builder.md) | promo / entrance / commercial kits, logo systems, box/menu/store art, per-character art |

How they map onto this repo:
- shots -> `shots/SPEC.md`, `shots/templates/*.yaml`, `render_shot.py`
- assets -> `find_asset.py`, `fetch_assets.py`, `catalog/` (every asset carries license + source URL; SHA-256 recorded at render time in `assets_used.json`)
- proof -> `post/proof.py` writes `<mp4>_proof/proof.json` (byte_verification PASS/FAIL, visual_qc QC_PENDING until someone looks at the check frames)

Source of truth: copied verbatim from the studio box workflows (`/home/box/agent-data/workflows/*/SKILL.md`) on 2026-10-07. Update here, via PR.
