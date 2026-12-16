# GPT-6.3 Astra in Higgsfield Supercomputer

GPT-6.3 Astra has been available in Higgsfield Supercomputer since
Dec 11, 2026. Source: https://higgsfield.company/whats-new

Use it as a planning brain, not as a render route:

- **Choreography:** break a fight, dance, chase, or gag into beats that
  fit short generated shots (2D route) or rig animation (3D route).
- **Prompt writing:** turn a storyboard panel description into a clean
  Kling / Wan prompt using `templates/prompt_template.md`, with the
  consistency block kept word-for-word.
- **Shot lists:** turn a script scene into a shot list that drops
  straight into `templates/shot_manifest.csv`.

## Credits warning

- **Supercomputer always spends credits.** The free generations on paid
  plans (Starter 2 x 480p + 1 x 1080p; Plus/Ultra 4 x 480p + 2 x 1080p)
  are a web higgsfield.ai thing. They do not cover Supercomputer, MCP,
  CLI, or Canvas.
- **No payment** without the owner's explicit money word. If there are
  no credits, plan on paper and wait for the word.
- **No source character packs.** Do not paste or upload original
  character packs, model files, or private source art into
  Supercomputer. Inputs and outputs may train the service unless on
  Enterprise. Describe characters in words (costume / colour notes);
  keep the packs in the repo.
- Plan first, ask once: write the question fully, include the format
  you want back, and save the answer in the repo with the episode.
  Do not burn credits re-asking what a saved answer already says.

## How Astra fits each route

- **2D route:** Astra writes the shot list and prompts; Kling 4.5
  (480p draft, 1080p final) or Wan 720p generates; Grease Pencil
  cleanup finishes. Astra never replaces the locked start/end frames.
- **3D route:** Astra helps choreograph and plan previz; generated
  clips stay previz / reference / inserts; final shots are real 3D
  rigs in Godot / Blender. Astra output is never labelled as a final
  3D shot.

## Copy-paste prompt starters

Replace the bracketed parts. Keep the consistency block from
`templates/prompt_template.md` unchanged when asking for prompts.

### 1. Choreography into beats

```text
You are planning animation choreography. Break this action into beats
for short shots of 3-8 seconds each. One beat per shot. For each beat
give: shot number, what happens, camera (locked / push in / pan /
follow), start pose, end pose, and duration in seconds. Keep it
physically readable: clear silhouettes, no impossible transitions
between the end pose of one shot and the start pose of the next.

Action: [describe the fight / dance / chase / gag]
Characters: [names + one-line costume/colour notes each]
Setting: [place, time of day, mood]
```

### 2. Panel description into a Kling / Wan prompt

```text
Turn this storyboard panel into one video generation prompt. Use
exactly this structure: [consistency block] + [action] + [camera] +
[background] + [style]. Do not change the consistency block wording.
The clip must start on the start frame and land on the end frame I
describe. No extra characters, no costume changes, no text on screen.

Consistency block: [paste from templates/prompt_template.md]
Start frame: [describe the exact first drawing]
End frame: [describe the exact last drawing]
Action between them: [what moves, in order]
Camera: [locked / push in / pan / follow, speed]
```

### 3. Script scene into a shot list (manifest-ready)

```text
Turn this scene into a shot list. Output CSV with exactly these
columns: shot_id,show,dimension,episode,scene,description,start_frame,
end_frame,model,resolution,duration_s,prompt,seed,status,output_file,
sha256,notes
Rules: dimension is 2d for generated 2D shots, or 3d-previz for
generated previz guiding a real 3D shot. Never 3d-final. Shots are
3-8 seconds unless a slow locked-off shot justifies longer, and never
over 15 seconds without splitting. model is kling-4.5 or wan.
resolution is 480p for kling-4.5 drafts, 720p for wan drafts.
Leave seed, output_file, and sha256 empty. status is planned.

Show: [show name]
Episode: [episode]
Scene: [scene]
Script: [paste the scene]
```

### 4. Consistency check before generating

```text
Here are prompts for shots of the same character. Check them against
the costume/colour notes. List every place a prompt contradicts the
notes or another prompt (hair, eyes, outfit pieces, colours, props).
Do not rewrite the prompts; only list the contradictions, shot by
shot, so I can fix them before spending credits.

Costume/colour notes: [paste notes]
Prompts: [paste prompts with shot_ids]
```
