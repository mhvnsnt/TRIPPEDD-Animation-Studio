# AUDIT — what already existed on the studio box before this pipeline (Phase 1)

Audited 2026-10-07 (CT). Nothing listed here was re-downloaded; existing assets are indexed **in place**
by `catalog/build_catalog.py` (root `box`). Status words follow studio law: UNKNOWN is never PASS.

## 1. Tools

| Item | Location | State |
|---|---|---|
| Blender 4.2.3 LTS | `/workspace/oss/blender/blender-4.2.3-linux-x64/blender` | **WIRED**. Runs headless (`-b --factory-startup`). Built-in add-ons present: Rigify, io_anim_bvh, io_scene_fbx, io_scene_gltf2, cycles, pose_library, node_wrangler. No GPU on the box → Cycles CPU (≈16 s/frame at 960×540, 10 spp, OIDN on this loaded box). EEVEE Next under Xvfb/llvmpipe measured ≈105 s/frame → not used. |
| Node 22 | `/workspace/tools/node-v22.*`, `/usr/bin/node` | present |
| ffmpeg / ffprobe 7.1.5 | `/usr/bin` | present; drawtext, loudnorm, lut3d, noise, vignette, colorbalance available |
| gltf-transform, meshoptimizer, gltfpack, sharp | `tools/node/` (added) | **WIRED** (`tools/node/decode_glb.mjs`) — roster GLBs are `EXT_meshopt_compression` + `EXT_texture_webp`, which Blender 4.2 cannot import; decoder writes a cache copy, source untouched. |
| FBX2glTF, assimp | — | **MISSING** (Blender's FBX/OBJ importers cover the need; recorded for next round) |
| three.js headless renderer | `/workspace/intro-movie/render` | exists (Vite + headless Chrome + swiftshader, React-three-fiber). **Coupled to the game repo** via the `@game` alias (ProceduralStage, BakedMotionBank, skin/bind repair). Snapshotted read-only into `render/threejs_intro/` as a source archive (see its README). |

## 2. Characters (canonical — PROTECTED, read-only)

`/workspace/vten-main-audit/public/models` — 79 GLBs (roster + attires). Rig = **Mixamo naming** (`mixamorig:*`, 58 joints incl. fingers;
`*_rig28.glb` are the BATCH_RERIG re-rigs). Indexed with `protected: true`.

Measured by this pipeline (`retarget_core.bind_health`, a port of the game's `BindSpaceRepair` lever-arm metric):

| GLB | mean lever | verdict | visual deform under retarget |
|---|---|---|---|
| VIPER | 0.186 m | OK | clean |
| STICKUP | 0.195 m | OK | clean (used for the demo) |
| EL_TORO_DE_ORO | 0.208 m | OK | clean |
| ONYX_rig28 | 0.212 m | OK by lever | **visual FAIL** (legs smear — skin-weight defect; game repairs it at load with `SkinWeightRepair`, not yet ported) |
| wrestler_base_rig28 | 0.857 m | **BIND_SPACE_DEFECT** | FAIL |

All other roster GLBs: **UNKNOWN** until measured (run `retarget.py --preview`).

## 3. Motion

| Bank | Location | Count | License |
|---|---|---|---|
| Game baked motion (owner-granted Bannon/Schwarzerblitz/UAL banks) | `vten-main-audit/public/motion/baked/*.json` | 456 JSON (+ .zst twins) | owner-granted; PROTECTED. Format = BF baked quaternion JSON on the Mixamo rig → three.js renderer only (not yet imported into Blender) |
| Quaternius UAL 1 + 2 (Standard) | `oss-anim-staging/quaternius-ual-*` | 86 + 86 clip entries | CC0 |
| KayKit Character Animations 1.1 / Adventurers 2.0 | `oss-anim-staging/kaykit-*` | 173 + 26 | CC0 |
| Mesh2Motion human GLBs | `oss-anim-staging/mesh2motion` | 178 | CC0 (art) |
| CMU mocap BVH (selected takes) + 804 cut segments | `oss-anim-staging/cmu-mocap-bvh*`, `cmu-segments` | 312 BVH takes, 804 segment GLB+BVH | CMU free-use (commercial OK, not CC0) |
| 100STYLE | `oss-anim-staging/100style` | 136 BVH (style locomotion) | **CC-BY-4.0** (verified on Zenodo 8127870; attribution recorded) — staging README had no license line |
| ACCAD Open Motion | `oss-anim-staging/accad-open-motion` | 300 BVH (incl. martial-arts kicks/punches/stances) | **CC-BY-3.0** (verified; attribution recorded) |
| Bandai Namco motion dataset subset | `oss-anim-staging/_reference_only_noncommercial` | 3 | CC BY-NC → `_reference_only` |
| Canon move list | `/workspace/canon-moves/canon-moves.json` | per-fighter signature moves | owner canon (text) |
| Retarget (game) | `vten-retarget` (`AnimationRetargeter`, `RuntimeUniversalRetarget`, `docs/retarget-matrix.md`: 870 clips × 69 rigs, 53,732 PASS) | — | runtime TS; **this pipeline adds an offline Blender retarget** using the same semantic-map + rest-relative approach |

## 4. Environments / stages

| Item | Location | Notes |
|---|---|---|
| 8 stage kits (aztec-temple, giant-banyan-tree, nightclub, parking-lot-night, political-debate-stage, swamp, void, wrestling-arena) | `oss-anim-staging/stage-assets/*` (782 MB) | Poly Haven HDRIs/textures/models + ambientCG + Kenney (car-kit, city-kit-roads, nature-kit, furniture-kit); provenance in `round4/_items.jsonl` |
| Intro-movie arenas | `intro-movie/arenas/` | `great_banyan_tree.glb` set, `banyan_marks.json`, Blender builders (`bfkit.py`, `banyan.py`), Poly Haven donors (`_donor/polyhaven`, manifest with licenses) |
| Wrestling ring | — | **MISSING as a GLB** — the game builds its ring procedurally (`ProceduralStage.tsx` WrestlingRing). No commercial-safe ring model found yet → next round: port the procedural ring to bpy (labelled blockout) or ask the owner for a ring GLB. |

## 5. Audio

`oss-anim-staging/audio` — Kenney (impact-sounds, rpg-audio, voiceover-pack-fighter, music-jingles; CC0), OpenGameArt CC0 SFX (hits/punches, whooshes, crowd ambience, applause, bells, wet-towel falls), Incompetech music (Kevin MacLeod, CC-BY-4.0 attribution recorded), OGA metal tracks.
`intro-movie/music/` — original generated placeholder score (code-only synthesis) + `verify_timing.py`.

## 6. Post / FMV

`intro-movie/render/post` (EDL → assemble, gfx), `offers/entrance-kit/build/post` (compose.py, gfx.py), `intro-movie/rough_cut.*` (EDL JSON + ffmpeg filter graph). Generalised into `post/finish.py` + `post/proof.py`.

## 7. Repos with pipeline specs (read, not modified)

- `TRIPPEDD-Production-studios-` — AGENTS.md studio law (donor-first, canonical components, UNKNOWN≠PASS, reopened bytes + SHA-256, Rocket→EP01 acceptance path), `docs/OPEN-SOURCE-PRODUCTION-STACK.md` (FFmpeg, OTIO, Blender, Kdenlive/MLT, OCIO, OpenCue), `tools/character/*` (MARS face/oral/eye chain — protected; not touched), 23 CI workflows incl. `history-size-gate` (fails on any blob >100 MiB).
- `God-Molecule-Show-Studio` — `docs/open_source_facial_pipeline.md`, `docs/GOD_MOLECULE_3D_WORLD_SPLAT_THEME.md`.
- `/workspace/ref-repos/*` — Bannon, brutalfist11, brutalfistgrokversion12, theyard, Dream-Infinite-World, SchwarzerblitzEngine, God-molecule-production-stage.

## 8. In progress elsewhere (not touched)

`/workspace/game-kits/` (another worker), `/workspace/offers/*` deliverables.

## What was missing → what this round added

| Missing | Added |
|---|---|
| One searchable catalog across everything | `catalog/catalog.json` + `catalog.sqlite` + `find_asset.py` |
| Re-pullable library (manifests + fetcher) | `manifests/sources/*.json` + `fetch_assets.py` |
| Large CC0 env/HDRI/texture/prop/VFX/font/SFX library | see README "Library" |
| Blender import of roster GLBs | `tools/node/decode_glb.mjs` |
| Offline retarget onto any roster GLB | `retarget/retarget.py` + `retarget_core.py` |
| Spec-driven shot renderer (Blender) | `render_shot.py` + `render/blender_scene.py` |
| Finishing + proof | `post/finish.py`, `post/proof.py` |
| Consumer-repo integration | `integrations/consumer/` + `tools/build_repo_index.py` |

## Rig findings made while wiring (2026-10-07/08)
- **Roster rigs are mirror-named and face +X**: in the decoded roster GLBs (`mixamorig:*`, e.g. STICKUP, TYNESHIA, WRECK_PATTERSON) the `Left*` bones sit on the
  anatomical right and the mesh faces +X. `retarget_core.semantic_map` now detects this (toe-forward vs hip-axis disagreement) and maps by body side;
  `rest_facing` + auto-yaw line any source rig (CMU -Y, UAL -Y, KayKit -Y, mesh2motion -Y) up with any target, and the scene auto-faces characters to camera.
  Demo renders v001 and v002 were aborted for these two issues (kept with `ABORTED.txt`, never overwritten); v003 is the proof render.
- ONYX_rig28: skin-weight defect visible in Blender (legs smear; the game repairs at load). Visual FAIL in this pipeline until a SkinWeightRepair port exists.

## Missing / next round
| gap | status | next step |
|---|---|---|
| Wrestling ring GLB | MODEL_MISSING (no commercial-safe donor found on the box) | model from Kenney/Quaternius primitives or commission; entrance template uses a ramp of lamps meanwhile |
| Game baked JSON clips (three.js BF format) | cataloged, not importable in Blender | write `retarget/bf_json_to_bvh.py` (mixamorigHips tracks -> BVH/action) |
| SkinWeightRepair / BindSpaceRepair port | only the `bind_health` metric is ported | port the game's repair to bpy so ONYX_rig28 etc. render clean |
| Kenney packs with wrong slugs (foley-sounds, retro-sounds, music-loops, watercraft-pack, conveyor-kit, animated-characters-1/2/3, mini-characters-1, weapon-pack) | 404 | correct slugs on kenney.nl and re-run `fetch_assets.py --manifest kenney_3d,kenney_2d_audio` |
| Quaternius 50-lowpoly-guns, lowpoly-cars, lowpoly-modular-street | fetched, but FBX/OBJ only (0 glTF) | install FBX2glTF or assimp and convert into the library |
| FBX2glTF / assimp | not installed | add to `scripts/setup.sh` |
| Fonts SpecialElite, Syncopate, LuckiestGuy | not in google/fonts `ofl/` path | point to their `apache/` paths |
| ambientCG CorrugatedSteel005A, Graffiti002 | 404 | replace with current asset ids |
| Sonniss GDC bundles / Freesound | manifest-only (redistribution / API key) | pull individually with attribution |
| OTIO / EDL export from shot specs | not started | add `post/otio_export.py` for editorial hand-off |
| GPU rendering | box is CPU-only | run `render_shot.py` on a GPU machine for 1080p/4K finals |
