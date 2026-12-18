# Kit: Frankie Foster — production puppet rig

**Source repo:** `mhvnsnt/cn-gigaleak-fosters-home` (main @ `265ff955076655406ccbdce1a8120ffe347be7f7`)
**Status:** REFERENCE ONLY — license UNKNOWN (see `../README.md` and the manifest's `license` block)
**Manifest:** `../manifests/frankie-foster.json` · **Routes:** `frankie-puppet-fla`, `fosters-flash-sources`, `fosters-model-turns-001`

## Where the files live (verified 2026-10-29)

| file | location | bytes | hash |
|---|---|---|---|
| `pds3hx.fla` (the Frankie puppet rig) | **DRAFT** release `frankie-rig-fla-v1` (release ID 416043176, asset ID 651528239) | 18,385,408 | SHA-256 `2cb5f107f76943ee97d12ae848ff0f45ea3556ce09cd95f8d40b167e58e52e31` · MD5 `81a240319f85a851c84ad0a42780c493` |
| `default.tmp-fosters-flash.zip` | release `fosters-flash-v1` (release ID 415142348) | 90,993,866 | SHA-256 in manifest |
| `cnfosters001-part-aa/ab/ac` | **DRAFT** release `fosters-001-cowchicken-v1` (release ID 415216527) | 419,430,400 / 419,430,400 / 413,468,754 | SHA-256 in manifest |

**Draft-release warning:** `frankie-rig-fla-v1` and `fosters-001-cowchicken-v1`
are DRAFT releases. Their tag URLs do not resolve, and downloads need an
authenticated session with repo access. The router handles this correctly by
fetching **by asset ID** through the GitHub API.

```bash
python3 ../route_sources.py --route frankie-puppet-fla
python3 ../route_sources.py --route fosters-flash-sources      # supporting cast rigs
python3 ../route_sources.py --route fosters-model-turns-001 --assemble
```

The MD5 above was recomputed on the local copy on 2026-10-29 and matches the
release body's published MD5 (which the release body states also matches the
Internet Archive server copy).

## What the rig is

A binary, pre-XFL **OLE2 compound `.fla`** — there is no XFL XML inside, so
the Smiling Friends parse method does not apply. Verified facts:

- **607 OLE streams** total in the file (counted locally, 2026-10-29).
- Release body (source-reported): a production puppet rig with **3/4, front,
  and side view turnarounds** — mouths, arms, hair, chin, ears, eyes — and
  **294 `st-frankie` symbols**.
- UTF-16 string extraction from the byte-identical local copy shows the
  naming system in full:
  - **View codes:** `34` (three-quarter), `34bv` (three-quarter back), `sv`
    (side view); back-view stock parts under a `bv` space.
  - **Compositions:** `headcomp`, `bodycomp`, `mouthcomp`, `hair comp`,
    `hairback comp`, `jacketcomp`, and emotion-variant comps —
    `chin happy comp` / `chin sad comp`, `mouth happy comp` / `mouth sad comp`.
  - **Two name spaces:** `st-frankie-…` = reusable **stock** library parts;
    `c###s###-frankie-…` = **shot-specific** builds.
  - **Pose libraries as numbered stock:** e.g. `frankie-armscrossed-00` …
    `frankie-armscrossed-19`.
  - **Part vocabulary:** mouth, chin, hair, hairspike, hairclip, ponytail,
    hoodfront, hoodback, ear, eyeL/eyeR, brow, nose, neck, arm + armcrease
    patches, hand, jacket, shirt, skirt, tummy, leg, foot, shoe, teeth —
    every part its own named, version-suffixed (`-001`, `-002`) symbol.

## Supporting packages

- **`fosters-flash-sources`** — CN-dot-com Flash sources for 7 other Foster's
  characters (Berry, Bloo, Cheese, Coco, Ivan, Uncle Pockets, Wilt). Central
  directory read 2026-10-29: **37 entries, 209,211,912 B uncompressed** —
  7 `.fla`, 15 `.swf`, 8 `.jpg`, 7 `.doc` (full listing in the manifest).
  No Frankie file inside. **Flag:** two `.jpg` entries (`8663_048.jpg`,
  `8663_049.jpg`) are **0 bytes** in the central directory — cause UNKNOWN.
- **`fosters-model-turns-001`** — the FOSTERS-001 model-turnaround archive
  (source zip `FOSTERS-20261011T213542Z-1-001.zip`, 1,252,329,554 B
  reassembled). Release body reports **604 files, 20 `.fla`** turnarounds,
  including the Frankie turnaround set. Interior not independently parsed in
  this lane — those two counts are release-body reported, marked as such in
  the manifest.

Not routed (whole-show / multi-show archives, Frankie content not isolated):
`fosters-cnleaks-main-v1` (80 assets, 8,170,145,861 B), `fosters-complete-v1`
(8 assets, 3,402,743,036 B), `fosters-7z-v1` (16 assets, 5,729,867,930 B).

## House-style rules this kit proves

1. A character ships as **per-view puppet sets** (3/4, 3/4-back, side,
   front/back stock), each view composed from the same part vocabulary.
2. Emotion lives in **variant compositions** (mouth/chin happy vs sad comps),
   not in redrawn heads.
3. Stock parts and shot builds are separate name spaces; stock pose sets are
   numbered libraries (`-00`…`-19`).
4. Small repair parts are first-class symbols (arm-crease patches, hair
   spikes/clips, shoe tongues) — the rig anticipates its own fixes.

## Unknowns

- License/terms: **UNKNOWN**.
- Flash authoring version of `pds3hx.fla`: **UNKNOWN** (OLE2 binary, no XFL
  metadata).
- Full layer/timeline dissection: **NOT DONE** in this lane. The facts above
  are release-body statements + OLE stream count + string evidence — honest
  evidence, not a layer-by-layer parse. (The 294-symbol figure is
  source-reported; 607 is the total OLE stream count — different metrics,
  not a contradiction anyone has resolved.)
- FOSTERS-001 interior counts (604 / 20): release-body reported.
- The two 0-byte JPGs in `fosters-flash-v1`: cause UNKNOWN.
