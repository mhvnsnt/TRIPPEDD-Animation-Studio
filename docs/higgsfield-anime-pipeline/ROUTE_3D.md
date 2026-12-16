# Route 3D — Real 3D Final, Generated Video as Previz Only

For 3D-only shows, and for the 3D version of a show that has both.

**The law:** 3D is 3D. Final 3D shots are real 3D models and rigs,
animated the 3D way in Godot / Blender. Generated video (Kling / Wan)
is **previz, reference, and inserts only** on this route. It helps you
decide the shot; it is never the shot.

**Terms reminder:** no payment and no uploading source character packs
without the owner's money/terms word. Disposable previz frames only —
never model files, rigs, or source packs. Inputs and outputs may train
the service unless on Enterprise. See `README.md` for costs.

## The route, step by step

### 1. Real 3D blockout (Godot / Blender)

- Block the shot out on the real 3D set with the real (or stand-in)
  3D models: staging, camera, rough poses, rough timing.
- This blockout is the truth of the shot. Everything after it is
  either advice (previz) or the real build (final rigs).

### 2. Render blockout frames as start / end previz frames

- Render the blockout's first and last frames.
- These renders become the start frame and end frame for a generated
  previz clip. They are disposable previz frames, which is exactly
  what may be uploaded under the terms rule.
- Keep the renders in the repo with the shot manifest.

### 3. Kling / Wan for previz, inserts, and reference motion

Use the generated clip to judge, before committing rig time:

- **Previz:** Does the camera move work? Does the action read? Is the
  timing right? Is the staging clear?
- **Reference motion:** How should cloth, hair, a cape, a splash, or a
  crowd move? Generate it, study it, then build that motion on the
  real rigs / simulation.
- **Inserts:** Small generated inserts only where the owner has agreed
  an insert may be generated (for example a background element or an
  effect plate), clearly labelled as inserts, never passed off as the
  3D characters performing.

Draft previz cheap: Kling 4.5 at **480p**, or **Wan at 720p**. Previz
does not need 1080p. Save the spend for shots that ship.

### 4. Final = real 3D rigs

- Build the final shot in Godot / Blender on the real models and rigs:
  real posing, real animation, real lighting, real render.
- Use the previz as the target for timing and camera, and reference
  clips as motion reference — the way an animator uses reference
  footage. The final frames come from the rigs, every time.
- Watch the final shot as video at full size before calling it done.

### 5. Ingest the previz clip — labelled as previz

```sh
python3 tools/ingest_clip.py \
  --clip path/to/previz.mp4 \
  --manifest path/to/shot.json \
  --dest-root path/to/shots
```

`dimension` must be exactly `3d-previz`. The tool files it under
`3d-previz/`, separate from any 2D material, and refuses labels like
`3d-final` for a generated clip — because a generated clip is never a
3D final.

## Gates: rejecting fake 2D and fake 3D

Check every shot against both gates before it is shown or shipped.
A shot that fails a gate is relabelled honestly or rebuilt. It is
never renamed to pass.

### Gate A — no fake 2D

Reject as "2D" anything that is really:

- A 3D model or 3D scene rendered from a flat / locked angle with a
  toon shader, presented as the 2D version.
- 2.5D: flat layers parallaxed in 3D space, presented as drawn 2D
  animation.
- A generated clip whose start/end frames were 3D renders, presented
  as hand-drawn 2D without saying so.

Real 2D is drawings, Grease Pencil rigs, and generated frames/video
made the 2D way (`ROUTE_2D.md`). If the 2D version of a shot does not
exist yet, say so. Do not dress the 3D version up as it.

### Gate B — no fake 3D

Reject as "3D" anything that is really:

- A Kling / Wan generated clip presented as the final 3D shot.
- 2D drawings or generated frames composited to look like a 3D scene,
  presented as real 3D models and rigs.
- A previz clip (label `3d-previz`) quietly promoted to final because
  the rig work is not done yet.

Real 3D is models and rigs animated in Godot / Blender. If the final
3D shot does not exist yet, show the previz labelled as previz and say
the final is still to build.

### The one-line test

Ask: "What actually made these frames?" Drawings / Grease Pencil /
2D-way generation → `2d`. Real 3D rigs → 3D final (not ingested by
this pack's tool). Generated clip guiding a 3D shot → `3d-previz`.
Anything else → stop, relabel, or rebuild.
