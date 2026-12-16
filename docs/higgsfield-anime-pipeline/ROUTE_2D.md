# Route 2D — Panels to Finished 2D Shot

For 2D-only shows, and for the 2D version of a show that has both.
Generated video here is a 2D-route tool: drawings and frames in,
2D shots out, Grease Pencil cleanup and rigs to finish.

**The law:** 2D is 2D. This route makes real 2D. Never substitute 3D
shot from a flat angle or 2.5D and call it the 2D version. If a shot
was made on 3D rigs, it belongs to the 3D version, not here.

**Terms reminder:** no payment and no uploading source character packs
without the owner's money/terms word. Disposable frames only. Inputs
and outputs may train the service unless on Enterprise. See
`README.md` for costs.

## The route, step by step

### 1. Manga / storyboard panels

- Board the scene as panels first: one panel per beat, clear staging,
  clear silhouettes, who is where, what moves.
- Mark camera moves on the panel (push in, pan, hold). Kling follows
  the frames you give it; vague panels make vague clips.
- Decide the shot list here, not at generation time. One manifest row
  per shot (`templates/shot_manifest.csv`).

### 2. Start frame and end frame

Kling 4.5 takes a start frame and an end frame only. There is no
reference-to-video. So the two frames carry the whole shot:

- **Start frame:** the exact first drawing of the shot — character
  design, costume, colours, background, framing.
- **End frame:** the exact last drawing — where the action lands.
- Draw them, or generate them as stills and clean them up, but lock
  them before generating video. Same character design in both.
- Keep the two frames in the repo with the shot manifest. The ingest
  tool refuses a `2d` clip with no start/end frame references.

### 3. Draft generation — Kling 4.5 at 480p

- Generate the draft at **480p**. Drafts are for judging motion,
  timing, and staging — not for judging final picture quality.
- Free generations (paid plans, web higgsfield.ai only) are limited:
  Starter 2 x 480p + 1 x 1080p; Plus/Ultra 4 x 480p + 2 x 1080p.
  MCP / CLI / Canvas / Supercomputer always spend credits.
- Write the prompt from `templates/prompt_template.md`, including the
  consistency block. Record prompt and seed in the manifest.

### 4. Alternative draft — Wan at 720p

- When a Kling draft is not worth the spend, draft in **Wan at 720p**:
  cheaper, good enough to judge motion and staging.
- Same start/end discipline, same prompt template, same manifest.
  Record `model: "wan"` so the take's origin is never a guess.

### 5. Pick the take

- Judge drafts on: does the action read, does the character stay on
  model, does the camera do what the panel said, does it land on the
  end frame.
- Pick one take. Do not upscale three maybes. Upscaling is the spend;
  picking is free.

### 6. Final generation — 1080p / upscale

- Regenerate the picked take at **1080p**, or upscale the picked draft
  if the tool path offers it and the result holds up by eye.
- Same start frame, same end frame, same prompt, same seed where the
  tool allows it. Change one thing at a time, or you cannot tell what
  fixed or broke the shot.

### 7. Grease Pencil rig / cleanup pass

Generated video is raw material, not finished 2D animation. Finish it
the 2D way in Blender Grease Pencil:

- Clean up line boil, melting details, extra fingers, drifting costume
  pieces, and background wobble.
- Re-draw holds and key poses where the generation smears them.
- Put recurring characters on Grease Pencil rigs where a shot needs
  controlled, repeatable motion instead of generated motion.
- Match line weight and colour to the locked character sheet.

### 8. Video-fix-tools pass

- Run the cleaned shot through the video fix tools: stabilise,
  de-flicker, frame interpolation only where it helps (never to fake
  smoothness the drawing does not have), colour match to the episode
  palette, and export at episode resolution/frame rate.
- Watch the whole shot at full size before calling it done. Movement
  proof is video, never still frames.

### 9. Ingest

```sh
python3 tools/ingest_clip.py \
  --clip path/to/clip.mp4 \
  --manifest path/to/shot.json \
  --dest-root path/to/shots
```

`dimension` must be exactly `2d`, with `start_frame` and `end_frame`
set, or the tool refuses the clip. It files the clip under `2d/`,
names it by `shot_id`, records SHA-256, and updates the index.

## Character consistency without reference-to-video

Kling 4.5 has no reference-to-video, so consistency is a discipline,
not a feature:

1. **Locked character sheet frames.** One approved sheet per character:
   front / side / back, expressions, costume, exact colours. Every
   start/end frame is drawn or checked against this sheet. The sheet
   itself is not uploaded as a source pack — only the disposable
   start/end frames for the shot go up.
2. **Same start-frame design.** Reuse the same locked start-frame
   design (pose family, costume, palette, line style) across shots of
   a scene, so cuts match. New angle, same design language.
3. **Seed and prompt lock.** Keep the consistency block of the prompt
   word-for-word identical across a character's shots (see
   `templates/prompt_template.md`). Reuse seeds that held the
   character; record every seed in the manifest.
4. **Costume / colour notes.** Write them down per character and paste
   them into every prompt: hair shape and colour, eye colour, outfit
   pieces, signature colours (with hex values), what never changes.
   If it is not in the prompt and not in the frames, the model will
   invent it, and it will invent it differently each time.
5. **Fix drift in cleanup, not by regenerating forever.** Small drift
   is a Grease Pencil cleanup job. Regenerate only when the action or
   staging is wrong.

## Shot length guidance

- Kling 4.5 allows up to **45 seconds**, but long single generations
  drift: faces melt, costumes wander, backgrounds swim. The limit is
  a ceiling, not a target.
- **Default: 3–8 seconds per generated shot.** One beat, one action,
  one camera idea.
- **10–15 seconds** only for simple, slow, locked-off shots (a hold, a
  slow push-in, a walk cycle that loops cleanly).
- **Over 15 seconds:** split at a panel beat into two shots with a
  shared middle frame (end frame of shot A = start frame of shot B).
  The cut hides in the shared frame and consistency resets.
- Dialogue shots: generate the acting beat, not the whole speech.
  Cut on lines like real editing.
- Record `duration_s` in the manifest for every shot, so episode
  timing adds up before final generation, not after.
