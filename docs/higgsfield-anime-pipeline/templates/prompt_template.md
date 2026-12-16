# Prompt Template — Kling 4.5 / Wan

Fill in every bracket. Keep the consistency block word-for-word
identical across every shot of the same character. Record the finished
prompt and the seed in the shot manifest.

Kling 4.5 takes a start frame and an end frame only — no
reference-to-video. The frames plus this prompt carry the character.
Draft at Kling 480p or Wan 720p; final at Kling 1080p / upscale.

---

## Consistency block (lock this, reuse verbatim)

```text
Character: [name]. Hair: [shape, length, colour + hex]. Eyes: [colour + hex].
Skin: [tone]. Outfit: [every piece, colours + hex, what never changes].
Signature items: [props, accessories, markings — always present].
Art style: [line weight, shading style, palette — same words every shot].
Never: no costume change, no hair change, no extra characters,
no text on screen, no watermark, no photorealism.
```

Costume / colour notes live here. If it is not in this block and not
in the start/end frames, the model will invent it differently each
time.

## Shot prompt (fill in per shot)

```text
[Paste the consistency block above, unchanged.]

Start frame: [the exact first drawing — pose, framing, background].
End frame: [the exact last drawing — where the action lands].
Action: [what moves between the frames, in order, one beat only].
Camera: [locked / slow push in / pan left / follow — speed and amount].
Background: [place, time of day, what stays still, what moves].
Lighting/mood: [light direction, colour mood, matching the episode].
Duration: [seconds — default 3-8, split anything over 15].
```

## Model notes

- **Kling 4.5 (`kling-4.5`):** start frame + end frame, up to 45s
  (stay at 3–8s by default), 480p draft → 1080p final.
- **Wan (`wan`):** cheaper 720p drafts. Same frames, same prompt,
  same consistency block.
- **Seed:** reuse a seed that held the character; write every seed in
  the manifest (`seed` field), even for rejected takes.
- **3D shows:** this prompt makes previz / reference / inserts only
  (`dimension: 3d-previz`). The final shot is real 3D rigs. Never
  label a generated clip `3d-final`.
