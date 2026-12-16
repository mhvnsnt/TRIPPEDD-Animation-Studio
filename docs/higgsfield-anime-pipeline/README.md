# Higgsfield Anime Pipeline Pack

A self-contained pack for making anime-style shots with Higgsfield
(Kling 4.5 Preview, Wan, and GPT-6.3 Astra in Higgsfield Supercomputer),
without mixing up 2D and 3D.

Copy the whole `pack/` folder into a show repo. Fill in `HEADER.md`
(`{{REPO}}` and `{{CLASS}}`). Everything else works as-is.

## The law: 2D is 2D, 3D is 3D

2D and 3D versions stay separate unless the owner merges them.
Some shows are 2D-only, some are 3D-only, some have both.

- **2D means real 2D animation:** drawings, Grease Pencil rigs, and
  generated images, frames, and video made the 2D way.
- **3D means real 3D:** real 3D models and rigs, animated the 3D way
  in Godot / Blender.
- Never present 3D shot from a flat angle, or 2.5D, as the 2D version.
- Never present 2D or 2.5D as the 3D version.
- Generated video (Kling / Wan) is a **2D-route tool**: panels and frames
  become shots, then Grease Pencil cleanup and rigs finish them.
- For 3D shows, generated video is **previz, reference, and inserts
  only**. Final 3D stays real 3D rigs in Godot / Blender.

If a clip cannot honestly be labelled `2d` or `3d-previz`, it does not
go in. The ingest tool in `tools/` enforces this.

## What the research found

Sources (checked for this pack):

- https://higgsfield.ai/blog/best-ways-to-use-kling-4-5
- https://higgsfield.ai/kling/4-5
- https://higgsfield.company/whats-new

### Kling 4.5 Preview (in Higgsfield)

- Clips up to **45 seconds**.
- **480p** for drafts, **1080p** for the picked take.
- Takes a **start frame and an end frame only**.
- **No reference-to-video.** You cannot hand it a character reference
  sheet and expect it to hold the character for you. Character
  consistency has to come from locked start/end frames, locked prompts,
  and locked seeds (see `ROUTE_2D.md`).

### GPT-6.3 Astra (in Higgsfield Supercomputer)

- Available in Higgsfield Supercomputer since **Dec 11, 2026**.
- Useful for choreography, prompt writing, and shot lists
  (see `ASTRA_SUPERCOMPUTER.md`).
- **Spends credits.** It is not a free route.

### Wan

- **720p** generations are the cheaper draft alternative when a Kling
  draft is not worth the spend. Same rules: 2D-route tool, previz-only
  for 3D shows.

## Costs and terms — read before generating anything

- **Free generations exist only on PAID plans, on the web at
  higgsfield.ai.** They do not apply everywhere.
  - Starter: **$19/mo, 270 credits** — free gens: 2 x 480p + 1 x 1080p.
  - Plus: **$59/mo, 1200 credits** — free gens: 4 x 480p + 2 x 1080p.
  - Ultra: **$129/mo, 3000 credits** — free gens: 4 x 480p + 2 x 1080p.
- **MCP, CLI, Canvas, and Supercomputer always spend credits**, even on
  a paid plan. Do not route work through them expecting free gens.
- Free plan: **$0, 10 credits once**, watermark possible, **no
  commercial use**.
- **Training terms:** inputs and outputs may be used for training
  unless on Enterprise.

### Standing rules for this pack

1. **No payment** without the owner's explicit money word. This pack
   does not authorise buying a plan or credits.
2. **No uploading source character packs.** Because inputs may train
   the service, never upload original character packs, model files, or
   source art that must stay private. Disposable frames and previz
   frames only, until the owner gives a money/terms word.
3. Treat every generation as spending something (credits, free-gen
   allowance, or the one-time free credits) until proven otherwise on
   screen. Draft cheap, pick once, then render final.

## How each route works (short version)

### 2D route — `ROUTE_2D.md`

Manga / storyboard panels → start frame + end frame → Kling 4.5 480p
draft (or Wan 720p draft) → pick the take → 1080p / upscale → Grease
Pencil rig and cleanup pass → video-fix-tools pass → ingest with
`dimension: "2d"`.

### 3D route — `ROUTE_3D.md`

Real 3D blockout in Godot / Blender → render blockout frames → use them
as start/end frames for a Kling/Wan **previz** clip → judge timing,
camera, and choreography from the previz → build the final shot on real
3D rigs → ingest the previz clip with `dimension: "3d-previz"`.
The generated clip is never the final 3D shot.

### Astra — `ASTRA_SUPERCOMPUTER.md`

GPT-6.3 Astra in Supercomputer helps plan: choreography, prompts, shot
lists. It spends credits, so plan on paper first, ask once, keep the
answer in the repo.

## Pack files

| File | What it is |
|---|---|
| `HEADER.md` | The only repo-specific file. Fill in `{{REPO}}` and `{{CLASS}}`. |
| `README.md` | This file. Law, research, costs, terms, index. |
| `ROUTE_2D.md` | Full 2D route: panels to finished 2D shot. |
| `ROUTE_3D.md` | Full 3D route: blockout, previz, real 3D final, anti-fake gates. |
| `ASTRA_SUPERCOMPUTER.md` | GPT-6.3 Astra use, credits warning, prompt starters. |
| `templates/shot_manifest.json` | One-shot manifest template (JSON). |
| `templates/shot_manifest.csv` | Shot list template (CSV, one row per shot). |
| `templates/prompt_template.md` | Fill-in Kling / Wan prompt with consistency block. |
| `tools/ingest_clip.py` | Ingest a generated clip: validates the label, files it under `2d/` or `3d-previz/`, hashes it, updates the index. Python 3, standard library only. |
| `tools/test_ingest.py` | Self-test for the ingest tool. Run it after copying the pack. |

## Quick start

1. Copy `pack/` into the show repo. Fill in `HEADER.md`.
2. Pick the route for the show's class (`ROUTE_2D.md` or `ROUTE_3D.md`).
3. Plan shots in `templates/shot_manifest.csv` (copy it per episode).
4. Write prompts from `templates/prompt_template.md`.
5. Draft cheap (Kling 480p or Wan 720p). Pick. Then 1080p / upscale.
6. Ingest every kept clip:

   ```sh
   python3 tools/ingest_clip.py \
     --clip path/to/clip.mp4 \
     --manifest path/to/shot.json \
     --dest-root path/to/shots
   ```

   The clip lands in `shots/2d/` or `shots/3d-previz/`, named by
   `shot_id`, with its SHA-256 recorded in `shots/manifest_index.json`.
   Mislabelled clips are refused, not filed.

7. Run the self-test any time the tool is touched:

   ```sh
   python3 tools/test_ingest.py
   ```

## Research corrections (verified 2026-12-16, see research in so-real/TRIPPEDD index)
- Credit rates: full 2 cr/s 480p draft, 7.75 cr/s 1080p; launch promo 1 / 2.5 cr/s to ~Dec 21, 2026. Budget on full rate.
- "Wan" on Higgsfield = Happy Wan: 2-45s, up to 1080p, References (50 images/10 video/10 audio) + Edit + Extend — use it for consistency drafts; Kling 4.5 still has NO reference-to-video.
- Commercial use: Higgsfield Terms (Oct 23, 2026) claim no ownership and do not restrict commercial use; only the pricing table marks Free excluded. Free real limits: watermark, 10 credits once, no Kling 4.5. Training on inputs/outputs below Enterprise; C2PA marks persist. Still: no source character packs uploaded, disposable frames only, no payment without the owner's money word.
- Kling 4.5: 3-45s, 480p/1080p only, start+end frames, native audio, timed shot-list prompt. Anime fights/smears strong; expect re-rolls, some 3D drift — draft first.
