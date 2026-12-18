# Kit: Gumball — Flash puppet archive

**Source repo:** `mhvnsnt/cn-gigaleak-gumball` (main @ `9da915b4cc4c67c963395679c83e011e8555203d`)
**Status:** REFERENCE ONLY — license UNKNOWN (see `../README.md` and the manifest's `license` block)
**Manifest:** `../manifests/gumball.json` · **Routes:** `gumball-s2-rigs-zip`, `gumball-cnleaks-001`, `gumball-flash-rar`, `gumball-leak-rar`, `gumball-guides-tree`, `gumball-bibles-release`

## Where the files live (verified 2026-10-29)

| package | location | assets | bytes |
|---|---|---|---|
| `Gumball_S2_Rigs.zip` | **DRAFT** release `untagged-1676e192ae8c72e95791` (release ID 412768250) | 1 of 2 | 685,983,662 |
| `CN-Leaks-001-gumball.zip` | same DRAFT release | 1 of 2 | 1,709,550,213 |
| `Gumball Flash.rar` (4 split parts) | release `gumball-flash-v1` (release ID 414995766) | 4 | 1,940,020,461 |
| `Gumball_leaks.rar` (86 split parts) | **DRAFT** release `gumball-leak-v1` (release ID 413855063) | 86 | 43,516,516,745 |
| 4 guide PDFs | in-tree on `main` | 4 files | 19,366,293 |
| Bibles/guides release | release `gumball-bibles-v1` (release ID 410731126) | 3 | 194,005,608 |

Per-asset SHA-256 for every routed asset is in the manifest (from the GitHub
release-asset digests, re-read 2026-10-29). Draft releases need the router's
asset-ID fetch path — their tag URLs do not resolve.

```bash
python3 ../route_sources.py --route gumball-s2-rigs-zip        # the headline puppets, 686 MB
python3 ../route_sources.py --route gumball-guides-tree        # production guides, 19 MB
python3 ../route_sources.py --route gumball-flash-rar --assemble   # rebuild + SHA1-verify the .rar
python3 ../route_sources.py --route gumball-leak-rar --confirm-large  # 43.5 GB - only on explicit need
```

## The count correction — read this before quoting any number

A figure of **2,419 Gumball rigs** circulated in a 2026-10-29 repo audit,
attributed to `gumball-leak-v1` as a "pull-record interior census."
**That figure is refuted.** The archive it was attributed to contains 1,893
entries *in total*, so it cannot hold 2,419 of anything. Verified counts:

| archive | total entries | `.fla` | how verified |
|---|---|---|---|
| `Gumball_S2_Rigs.zip` | 132 | **62** | ZIP central directory parsed 2026-10-29 (full listing in the manifest) |
| `CN-Leaks-001-gumball.zip` | 876 | **71** | release-body reported (not independently parsed) |
| `Gumball_leaks.rar` | 1,893 | **138** | the item's torrent file listing, counted 2026-10-29 |
| `Gumball Flash.rar` | 255 | UNKNOWN | Internet Archive metadata filecount; `.fla` subset never separately counted |

## What is actually in the S2 rigs zip

132 entries: 62 `.fla`, 53 `.swf`, 8 `.jpg`, 8 `.db`, 1 `.png` —
780,668,303 B uncompressed. **14 `.fla` are `ORIGINAL_PUPPET` masters**
(Gumball ×4 versions, Darwin ×3, Anais ×2, Mom ×2, Dad ×2, Hector ×1);
the rest are shot cleanup / key-animation scene files, hurt-pose one-offs,
and support parts (full central-directory listing in the manifest).

Two puppets were extracted and dissected on 2026-10-29:

| file | uncompressed | OLE streams | SHA-256 (extracted copy) |
|---|---|---|---|
| `GB200_ORIGINAL_PUPPET_GUMBALL_VERSION_001_CS3.fla` | 2,736,640 B | 54 | `78ff2596e1dafd46236e627fd47f4c10c48c406178bda67eace9a6c63a07be40` |
| `GB200_HECTOR_ORIGINAL_PUPPET_V001_CS3.fla` | 1,512,448 B | 62 | `a5bd7a977a82f292f5b7875c526ce97581f5f97a596b9d8aefb90625c45e88c7` |

## How the puppets are built (CS3 binary `.fla`, string/structure evidence)

- **Naming is the system:** `GB<block>_<CHAR>_<VIEW>_<PART>` — e.g.
  `GB200_GB_FRONTVIEW_HEADCOMP`, `GB200_HECTOR3.4BACK_FOOT_L`. Puppet folders
  are versioned (`…_V001/`); a character is **one rig per view** — `FRONT`,
  `FRONTVIEW`, `3.4BACK`, `BACK`, `BACKVIEW`, plus `Flopped_` pose states.
- **`COMP` = nested composition:** `HEADCOMP`, `BODYCOMP`, `EYESCOMP` hold
  their own sub-parts (`…/GB200_GB_EAR`, `…/GB200_GB_STD_MOUTH`,
  `…/GB200_GB_L_ARM`, `…/GB200_GB_TAIL`).
- **Mouth + eye expression libraries, per head variant.** The puppets carry
  their own doc strings: mouth shapes "for lipsynch", "for lipsynch and hold
  poses", and separate sets "for head with a big cheek" (`GB200_GB_STD_MOUTH`
  for the standard head; `MOUTH_HOLD_POSE`; `_Eating_Mouth_01`; per-view
  `frontview_mouth`). Eyes likewise: standard vs extreme-expression sets —
  `ANGRY_EYES_01`, `CLOSED_EYES`, `CLOSED_EYES_ANGRY_HOLD_01`,
  `CLOSED_EYES_DESPERATE_03`, `CRYING_EYES_01`, `CUTE_EYES_01`,
  `EYES_CLOSED_SQUASH_01`, `EXT_EYES_HAPPY_01`, `SCARED_EYES_01`,
  `SNEEKY_EYES_01/02/03`, `STANDARD_EYES_01` — and pupils as a standalone
  `CLEAN_PUPILS` symbol.
- **Usage notes live inside the rig file itself** (approval/update notes as
  doc strings in the puppet), not in a side document.

## The big archives

- **`gumball-flash-rar`** — release body: "complete FLA source archive",
  SHA1 `a526fdedf6560f02b810ca086b16fb8fac70b8ad`. `--assemble` rebuilds the
  `.rar` from the 4 parts and checks that SHA1.
- **`gumball-leak-rar`** — the full leak: 85 parts × 508,559,360 B + a
  288,971,145 B final part = **43,516,516,745 B** (live API sum; an older
  checkpoint's 43,593,181,185 B total does not match the release's own asset
  list and should not be quoted). Interior per torrent listing: 1,893
  entries — 138 `.fla`, 109 `.swf`, 48 `.png`, the rest mostly show-art
  (`.ai` 550, `.jpg` 447, `.psd` 178, `.eps` 147…). No assembled hash is
  published — per-part SHA-256 are the verification anchor. The router
  refuses this route without `--confirm-large`.
- **`gumball-guides-tree` / `gumball-bibles-release`** — the production
  guides (character composition, colour palettes, 2012 guide, show bible):
  in-tree text versions routed by SHA-256, plus the full-resolution release
  PDFs if wanted.

## House-style rules this kit proves

1. Name everything `SHOW_CHAR_VIEW_PART` and version every puppet folder.
2. Build per-view rig packs, not one universal rig.
3. Mouths AND eyes are expression **libraries** — named, numbered, with hold
   poses — organised **per head variant**.
4. Pupils stay a standalone clean symbol.
5. Write the usage notes inside the rig file itself.
6. Ship puppet masters and shot files in one archive but keep the masters
   identifiable by name (`ORIGINAL_PUPPET`), so a census never has to guess.

## Unknowns

- License/terms: **UNKNOWN**.
- `Gumball Flash.rar` `.fla` subset: **UNKNOWN** (255 total entries only).
- `CN-Leaks-001-gumball.zip` interior (876 / 71): release-body reported.
- `Gumball_leaks.rar` reassembled hash: **UNKNOWN** (none published).
- Full nested-archive census of the 43.5 GB set: **not performed** — it
  cannot raise the verified per-archive ceilings above.
