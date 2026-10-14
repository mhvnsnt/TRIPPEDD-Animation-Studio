# Shot spec format (YAML or JSON)

One file = one shot. `render_shot.py <spec>` resolves every asset ref, renders frames in Blender,
finishes them with ffmpeg (`post/finish.py`) and writes proof (`post/proof.py`).
`render_shot.py <spec> --validate` resolves refs only (no Blender) and exits 1 if anything is missing.

## Asset refs (anywhere a file is expected)
| form | resolves to |
|---|---|
| `library:<path>` | `$STUDIO_LIBRARY` (default `<studio>/library`, filled by `fetch_assets.py`) |
| `box:<path>` | `$STUDIO_BOX_ROOT` (default `/workspace`) - studio box only |
| `repo:<Name>:<path>` | `$STUDIO_REPO_<NAME>` or, when this repo is vendored at `<consumer>/vendor/animation-studio`, the consumer checkout |
| `find:type=hdri,tag=night[,tag=..][,text=..]` | first existing catalog match (catalog.sqlite) |
| `[ref1, ref2, ...]` | first ref that exists on this machine (box path first, library fallback second) |
| `*` / `**` inside a library/box ref | first sorted glob match (survives differing zip layouts) |
| plain path | relative to the spec file |

## Top level
| key | default | notes |
|---|---|---|
| `scene` | `shot` | output goes to `renders/<scene>/vNNN/` (never overwritten) |
| `fps`, `duration` | 24, 5 | seconds |
| `resolution` | [1280, 720] | |
| `engine` | cycles | `cycles` / `eevee` / `workbench` (preview). On the CPU box Cycles+OIDN is fastest |
| `samples` | 16 | Cycles samples (OIDN denoise on) |
| `look`, `exposure` | AgX - Medium High Contrast, 0 | view transform look |
| `render` | | `{bounces, noise_threshold, texture_limit: '1024', threads, motion_blur, transparent}` |
| `world_color` | | flat world colour when no HDRI / behind HDRI with background_strength 0 |
| `fog` | | `{density, color}` volumetric world fog (slow - keep low) |
| `save_blend` | true | writes `scene.blend` next to the frames |

## hdri
`{asset, strength, background_strength, rotation}` - lighting strength vs what the camera sees are separate.

## set
- `ground: {texture: <texture-set dir>, size, uv_scale, z}` - PBR plane (diff/nor/rough auto-picked).
- `pieces: [{asset, pos, rot, scale}]` - glTF/GLB/FBX/OBJ set dressing (meshopt/webp GLBs are decoded to a cache automatically).
- `arrays: [{asset, start, step, count, rot}]` - repeats (sidewalks, walls, lamp rows).

## characters (list; referenced as `char0`, `char1`, ...)
| key | notes |
|---|---|
| `glb` | the character (roster GLBs are read-only; decoded copies live in `~/.cache/trippedd-studio/decoded`) |
| `clip` | BVH / FBX / GLB motion source - retargeted onto the character rig (`retarget/retarget_core.py`) |
| `clip_name` | action name inside a multi-clip GLB (UAL, KayKit, mesh2motion) |
| `clip_range`, `clip_fps` | source frame range and source fps (BVH: 120 for CMU) |
| `embedded_clip` | play an action already inside the character GLB instead of retargeting |
| `height`, `mark`, `facing` | normalise height (m), floor position, yaw degrees (0 = faces -Y / camera) |
| `in_place` | strip horizontal root motion |
| `path` | `[{t, pos, facing?}]` keyframed mark (walk-ons / entrances; combine with `in_place`) |
| `hold_last` | hold last pose after the clip ends (default true) |
Every character gets a `bind_health` report (mean bone-lever, >0.30 m = BIND_SPACE_DEFECT) in `blender_report.json`.

## camera
- path camera: `lens`, `path: [{t, pos, target, lens?}]`, `follow: char0[:bone]` + `follow_z` (target rides a bone), `interpolation`.
- orbit camera: `type: orbit, center, radius, height, start_deg, end_deg`.
- `dof: {fstop, focus: char0:spine1 | [x,y,z] | distance}`; `shake: {amp, freq}` (baked keyframes, no drivers).
Bone names are semantic: `hips spine spine1 chest neck head l_hand r_hand l_foot r_foot ...` (mapped per rig).

## lights
`[{type: area|spot|point|sun, pos, target: char0:head | [x,y,z], power, color, size, cone, flicker}]` (flicker is baked).

## vfx
| type | keys |
|---|---|
| `embers`, `dust`, `sparks` | particle systems: `at` (point or `char0:r_hand`), `radius`, `count`, `start`, `end`, `life`, `strength`, `color`, `velocity` |
| `smoke`, `sprite`, `flash`, `flipbook` | camera-facing cards: `image`/`images`, `count`, `stagger`, `life`, `scale: [from, to]`, `strength`, `color`, `jitter` |
| `light_pulse` | `at`, `start`, `power`, `life` |

## audio
`music: {asset, gain_db, fade_out}`; `sfx: [{asset, t, gain_db}]`. Mixed and loudness-normalised to -14 LUFS / -1 dBTP in post.

## post (post/finish.py)
`grade` (neutral, teal_orange, bleach_bypass, noir, warm_vhs, cold_steel, gold_hour, neon_night) · `grain` · `vignette` ·
`letterbox: 2.39` · `fade_in` / `fade_out` · `titles: [{text, start, end, font, size, y (px expr or 0-1 fraction), color, box}]` ·
`lower_third: {name, sub, start, end, font, sub_font, accent, bar}` · `lufs`, `true_peak` · `vertical: true` (adds a 9:16 centre crop).
Fonts are OFL families from `library/fonts` by name (Anton, BebasNeue, Oswald, BlackOpsOne, Bangers, BarlowCondensed, ...).

## CLI overrides
`--preview` (workbench, half res) · `--engine` · `--samples` · `--res 960x540` · `--frames 1-48 | 1,48,96 | 97` · `--no-post` · `--threads` · `--out` · `--dry-run` · `--validate`.

## Outputs (`renders/<scene>/vNNN/`)
`resolved_spec.json`, `assets_used.json` (path + SHA-256 of every input), `blender.log`, `blender_report.json` (retarget + bind_health),
`frames/f_####.png`, `scene.blend`, `<scene>.mp4` (+ `.ffmpeg.json`, `.sha256`), `<scene>_proof/` (proof.json, check frames, contact sheet).
