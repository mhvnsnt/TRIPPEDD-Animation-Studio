---
name: 'Video production: trailers, ads, demos, FMV'
description: >-
  Use when making any video: a game intro FMV, trailer, commercial, ad cut,
  product or app demo, gig video, entrance video, or show segment.
---
# Video production
Run the `media-proof-standard` skill at the end, without exception.

## 1. Pre-production (write it down before rendering anything)
1. Read the source: the director's brief, the repo canon/docs, and the offer or plan files. Extract only facts that are actually stated; anything else is a PLACEHOLDER.
2. Audit assets before claiming anything is missing. List the real models, clips, stages, logos, and art with their paths. Grep the repo's catalogs (move catalogs, stage catalogs, rosters) rather than guessing.
3. Write a treatment with a beat grid. Pick a BPM, so frames per beat = fps×60/BPM (at 30fps and 120BPM, 1 beat = 15 frames and 1 bar = 60). Every impact, cut, and logo hit lands on a beat or snare frame. Build an EDL table: shot ID, start and end frames, duration, source type (ENG engine render / COMP / AI plate / GFX), content, and audio/FX notes.
4. Make an asset table per shot (character, attire, GLB path, status) and a move/clip table (real clip or MISSING_CLIP plus the closest real stand-in).

## 2. Capture and render
- Product/app demos: record REAL screen captures with headless Chromium (Playwright), using scripted, human-paced typing and clicks at the target viewport (390×844 phone, 1920×1080 desktop). Use dummy data only. Keep sending in dry-run mode. Never fake UI.
- 3D shots: render the user's own GLBs with the studio shot pipeline (shot spec to frames). Use a locked camera with RGBA output wherever you'll composite over swapped backgrounds (the smash-cut technique).
- Music: generate it originally in code (numpy/scipy synthesis, so the files can be regenerated bit-for-bit), locked to the beat grid, with sample-exact silences and hits. Normalize to about -14 LUFS with a true peak at or below -1 dBTP. Never use samples or sound-alikes of real themes.

## 3. Edit and finish (ffmpeg)
- Cut on beats. Use 1–2 frame white flashes on impacts and swaps, and speed ramps as written in the EDL.
- Look presets: "2003 FMV" (crushed blacks, bloom, 1–2px chromatic aberration, grain, light interlace), a clean product look, and a retro TV commercial look.
- Titles and lower thirds use OFL fonts. Captions must be readable without sound (vertical cuts: big, high-contrast, hook in the first 2s).
- Formats: 16:9 at 1920×1080 or 30fps H.264 with yuv420p, plus AAC 48k. Vertical at 1080×1920, ≤30s. Check each platform's limits online (Fiverr bans contact info; video length limits vary).
- End cards use a placeholder handle unless the user gave a real one.

## 4. Game integration (intro FMV)
In a PWA, play the intro in a `<video>` before the start screen:
- Attempt muted autoplay, with a tap-to-start gate for sound.
- Add a Skip button (Esc, Enter, and Start also skip).
- Use `onEnded` to hand off, through black, to the start screen.
- If the video is missing or errors, fall back straight to the start screen.
- Ship a labelled placeholder first, so the final render replaces a single file.

## 5. Deliver
Put everything in a versioned folder: the videos, thumbnails, scripts, README, PROOF.md, and PROVENANCE.md. Save to the repo through a PR (merge only if clean, CI passes, and nothing is deleted). Never publish or post without the user's explicit OK.
