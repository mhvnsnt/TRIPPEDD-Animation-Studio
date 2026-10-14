# TRIPPEDD Animation Studio

Single source of truth for TRIPPEDD Production Studios 3D animation / CGI: a licensed donor-asset library (fetched, never committed),
a searchable catalog (library + studio box + every consumer repo's own cast), mocap retargeting onto the roster, a YAML shot spec rendered
headless in Blender, an ffmpeg finishing chain, and mandatory media proof.

> **Agents: read [`AGENTS.md`](AGENTS.md) and [`docs/playbooks/`](docs/playbooks/README.md) before making videos, kits, or animation.
> The media proof standard is mandatory.**

## Quickstart
```bash
scripts/setup.sh                    # venv + pyyaml, npm deps for GLB decoding, fetch the core CC0 set (~manifests/core.json)
.venv/bin/python find_asset.py --stats
.venv/bin/python find_asset.py --type hdri --tag night --limit 5
.venv/bin/python render_shot.py shots/templates/demo_street_fight.yaml --validate     # resolve every ref, no render
.venv/bin/python render_shot.py shots/templates/demo_street_fight.yaml --preview      # workbench blocking pass
.venv/bin/python render_shot.py shots/templates/demo_street_fight.yaml                # Cycles -> post -> proof (renders/<scene>/vNNN)
```
Needs Blender 4.2 LTS (`STUDIO_BLENDER=/path/to/blender`), ffmpeg/ffprobe, python3, node/npm (only for meshopt/webp GLBs).

## CLIs
| command | what it does |
|---|---|
| `fetch_assets.py [--core] [--manifest NAME] [--only src:id,..] [--group G] [--dry-run] [--include-optional] [--budget-gb 15]` | manifest-driven, license-gated downloader -> `library/` (asset.json + SHA-256 per file) |
| `find_asset.py [--type T] [--tag t ..] [--text s] [--license L] [--source S] [--root R] [--rig mixamo] [--min-duration s] [--include-protected] [--paths/--json/--stats]` | query `catalog/catalog.sqlite` |
| `catalog/build_catalog.py [--no-hash] [--repo-index f.json] [--box-root /workspace]` | rebuild catalog.json + catalog.sqlite |
| `render_shot.py SPEC [--validate] [--preview] [--engine] [--samples] [--res WxH] [--frames 1-48\|1,48,96] [--no-post] [--out]` | spec -> Blender frames -> MP4 -> proof |
| `retarget/retarget.py --target char.glb --source clip.bvh\|fbx\|glb [--clip NAME] [--range a b] [--in-place] [--yaw] --out out.glb [--preview p.png]` | standalone retarget (GLB + report) |
| `post/finish.py --frames 'f_%04d.png' --fps 24 --out x.mp4 --post post.json` | grade / grain / letterbox / titles / mix / -14 LUFS |
| `post/proof.py x.mp4` | reopen, ffprobe, SHA-256, check frames, contact sheet, loudness -> `x_proof/proof.json` |
| `tools/build_repo_index.py CHECKOUT --repo NAME` | index a repo's own media into `catalog/repo_index/NAME.json` (works on blobless clones) |
| `tools/build_licenses.py` | regenerate `LICENSES.md` from the catalog |
| `tools/build_core.py` | regenerate `manifests/core.json` from the templates |
| `integrations/consumer/install_consumer.py` | wire a consumer repo (vendor/animation-studio + tools/studio-pipeline + scripts/setup-animation.sh) |

## Templates (`shots/templates/`)
| template | what |
|---|---|
| `demo_street_fight.yaml` | Phase-4 proof demo: Brutal Fist STICK-UP (roster, read-only) + Quaternius/Poly Haven street set + night HDRI + CMU mocap (STAND-IN) + embers/sparks/smoke + music/SFX |
| `tv_segment.yaml` | talk-show two-shot (studio HDRI, sofa set, seated talking clips, lower third) |
| `game_cutscene.yaml` | pre-fight face-off, orbit camera, announcer VO, ROUND 1 / FIGHT! titles, 2.39 |
| `commercial.yaml` | hero turntable on a cyclorama, gold grade, CTA end card, 16:9 + 9:16 |
| `entrance.yaml` | wrestler walk-on toward camera: pyro sparks, strobes, smoke, lower third |

## Library at a glance
28924 cataloged assets (2026-10-08T00:37:56-0400). Run `find_asset.py --stats` for live numbers.

| type | count |
|---|---:|
| character | 997 |
| clip-baked | 456 |
| clip-pack | 23 |
| font | 106 |
| hdri | 129 |
| mocap | 1552 |
| model | 4511 |
| motion | 3331 |
| music | 51 |
| prop | 289 |
| rigged-model | 10 |
| set | 1 |
| sfx | 1535 |
| stage | 769 |
| texture-set | 212 |
| ui-sprite | 2992 |
| vfx-sprite | 11831 |
| video | 129 |

## Layout
`manifests/` source manifests (+ `core.json`) · `library/` fetched assets (gitignored) · `catalog/` catalog + repo indexes · `retarget/` · `render/` (Blender scene builder, three.js quick-pass archive) ·
`post/` · `shots/` (SPEC + templates) · `tools/` · `integrations/consumer/` · `docs/playbooks/` · `_reference_only/` · `AUDIT.md` (box audit) · `PIPELINE.md` · `LICENSES.md`.

## Rules
Donor-first · protect canonical components (roster GLBs / baked motion are read-only; decoded copies live in `~/.cache/trippedd-studio/decoded`) ·
UNKNOWN is never PASS · render claims need reopened bytes + SHA-256 · never generate AI faces for TRIPPEDD characters · record every license
(NC/unclear -> `_reference_only/`) · versioned renders, never overwrite · no bulk third-party binaries or files > 90 MB in git.

## Known gaps
See the "Missing / next round" section of `AUDIT.md`.
