# Pipeline architecture

```mermaid
flowchart LR
  subgraph Sources["Donor sources (commercial-safe only)"]
    PH[Poly Haven<br/>HDRI / textures / models CC0]
    ACG[ambientCG CC0]
    KN[Kenney CC0]
    QT[Quaternius / KayKit CC0<br/>itch $0 flow]
    OGA[OpenGameArt<br/>CC0 / CC-BY]
    MOC[Mocap: CMU free-use,<br/>UAL / mesh2motion CC0,<br/>100STYLE CC-BY, ACCAD CC-BY]
    FONT[Google Fonts OFL]
    REPOS[Consumer repos<br/>own cast / clips / stages]
  end
  MAN[manifests/sources/*.json<br/>license + URL per item] --> FETCH[fetch_assets.py<br/>budget + license gate]
  Sources --> FETCH
  FETCH --> LIB[(library/<br/>asset.json + SHA-256)]
  REPOS --> RIDX[tools/build_repo_index.py<br/>catalog/repo_index/*.json]
  LIB --> CAT[catalog/build_catalog.py]
  RIDX --> CAT
  BOX[(studio box /workspace<br/>staged banks, roster)] --> CAT
  CAT --> DB[(catalog.json<br/>catalog.sqlite FTS5)]
  DB --> FIND[find_asset.py]
  SPEC[shot spec YAML<br/>shots/templates] --> RS[render_shot.py<br/>resolve refs + SHA-256]
  DB -. find: refs .-> RS
  RS --> DEC[studio_assets.blender_ready<br/>meshopt/webp decode cache]
  DEC --> BL[Blender 4.2 headless<br/>render/blender_scene.py]
  RT[retarget/retarget_core.py<br/>semantic map + rest-relative<br/>world-rotation transfer + auto-facing] --> BL
  BL --> FR[frames/*.png + scene.blend<br/>blender_report.json bind_health]
  FR --> POST[post/finish.py<br/>grade, grain, letterbox, titles,<br/>music+SFX mix, -14 LUFS]
  POST --> MP4[scene.mp4 + 9:16]
  MP4 --> PROOF[post/proof.py<br/>reopen, ffprobe, SHA-256,<br/>check frames, loudness]
  PROOF --> QC{visual QC<br/>QC_PENDING until looked at}
```

## Stages
1. **Acquire** - `fetch_assets.py` reads `manifests/sources/*.json` (one item per asset/pack with `license`, `license_evidence`, `source_url`, `keep` regex).
   Handlers: polyhaven, ambientcg, kenney, itch ($0 download flow), github (zip + keep regex), github_files, url, polypizza, oga (license page checked;
   multi-license pages pick CC0; CC-BY records attribution; SA/NC refused). Streams to disk, keeps only matching files, writes `asset.json` with SHA-256
   per file and `.done`; `_fetch_log.jsonl`. Guards: `--budget-gb` (15) and `--min-free-gb`. `skip_if_exists` avoids re-downloading banks already staged on the box.
2. **Index** - `catalog/build_catalog.py` merges the library, the studio box (staged motion banks, roster GLBs marked protected, audio, stages) and every
   `catalog/repo_index/<repo>.json` into `catalog.json` + `catalog.sqlite` (FTS5). Metrics: tris, joints, rig family, clip count, resolution, duration, BVH frames/fps.
3. **Find** - `find_asset.py` (type / tag / text / license / rig / duration filters, `--paths`, `--json`, `--stats`).
4. **Shot** - YAML spec (`shots/SPEC.md`) -> `render_shot.py` resolves `library:` / `box:` / `repo:` / `find:` refs (list = fallbacks), hashes every input into
   `assets_used.json`, then runs Blender headless (`--python-exit-code 1`) with `render/blender_scene.py`: world HDRI, PBR ground, set pieces/arrays, characters
   (height-normalised, auto-faced, retargeted), camera path/orbit/follow with baked shake + DOF on a bone, lights with bone targets + baked flicker, VFX
   (particle embers/dust/sparks, sprite smoke/flash cards, light pulses).
5. **Retarget** - `retarget/retarget_core.py`: semantic bone map (Mixamo, CMU/BVH, UE/UAL, KayKit, 100STYLE, Rigify), rest-relative world-rotation transfer
   `W_t = (Y·W_s·R_s⁻¹·Y⁻¹)·A·R_t` (Y = auto facing yaw between rigs, A = rest bone-direction alignment), hips translation scaled by leg length with
   floor references; `bind_health` lever metric (port of the game's BindSpaceRepair check). CLI: `retarget/retarget.py` (GLB + report + preview PNG).
6. **Post** - `post/finish.py`: 8 grades, grain, vignette, letterbox, titles / lower third (OFL fonts), fades, music + timed SFX, loudnorm -14 LUFS / -1 dBTP, optional 9:16.
7. **Proof** - `post/proof.py` (mandatory, see `docs/playbooks/media-proof-standard.md`): reopen bytes, ffprobe, SHA-256 (`.sha256` file), 6 check frames with SHA,
   contact sheet, EBU R128 loudness -> `<mp4>_proof/proof.json` (`byte_verification` PASS/FAIL, `visual_qc` QC_PENDING until someone looks).
8. **Consumers** - each repo vendors this repo at `vendor/animation-studio` (submodule, or config-only pinned clone when a submodule would affect its build),
   with `tools/studio-pipeline/` (config, own-asset index, example shot, `studio.sh`) and `scripts/setup-animation.sh`. Installed by `integrations/consumer/install_consumer.py`.

## Quick-pass renderer
`render/threejs_intro/` keeps the Brutal Fist intro-movie three.js renderer (archived, see its README) for in-engine animatics; Blender is the hero path.

## Performance notes (studio box, CPU only)
Cycles CPU + OIDN at 960x540 / 10 spp: ~16-50 s per frame depending on box load. EEVEE Next under Xvfb/llvmpipe was ~105 s/frame (not used).
Use `--preview` (workbench, half-res) for blocking and `--frames 1,48,96` for look checks before a full render.
