# Kit: Smiling Friends — Charlie + Pim production rigs

**Source repo:** `mhvnsnt/cn-gigaleak-cartoon-vault` (main @ `44d9a81191590f0e7915496c18a5c8d296f069c4`)
**Status:** REFERENCE ONLY — license UNKNOWN (see `../README.md` and the manifest's `license` block)
**Manifest:** `../manifests/smiling-friends.json` · **Routes:** `smiling-friends-fla`, `smiling-friends-zip`

## Where the files live (verified 2026-10-29)

| file | location | bytes | SHA-256 |
|---|---|---|---|
| `SmileFriends.Charlie.fla` | release `tv-gigaleak-fla-v1` (release ID 417571632, asset ID 657071342) | 82,390 | `4fc151c5bde20ff92e61d5f7e8b5d8492f2eb8332149d5ed0b2c72c0e2c63c53` |
| `SmileFriends.PimRigUpdate.fla` | release `tv-gigaleak-fla-v1` (asset ID 657072097) | 296,483 | `0d23c0b60a1ff4feed2fc6ee783ecf6c12a97a65b15b0822dceb67301a2d8a0b` |
| `smiling-friends/smiling-friends.zip` | in-tree on `main` | 748,767 | `91bcdb866f2b923db1287a1523a442b62c9232759a3e0a3a604eed2281fa4b66` |

The release holds **12 assets / 241,583,416 B total**; only these two are
Smiling Friends rigs (the other 10 are unrelated `Unsorted.*` files and are
not routed — all 12 are listed in the manifest's `release_appendix`).
The in-tree zip's central directory lists 3 entries — `smiling-friends.tar.gz`
(374,334 B), `PimRigUpdate.fla` (296,483 B), `Charlie.fla` (82,390 B) — the
two `.fla` sizes match the release assets exactly. Original source path
inside `Cartoon Network.zip`: `FLA Files/SmileFriends/…`.

Pull them:

```bash
python3 ../route_sources.py --route smiling-friends-fla   # loose rigs, verified
python3 ../route_sources.py --route smiling-friends-zip   # in-tree zip alternate
```

## How the rigs are built (parsed from the XFL, 2026-10-29)

Both files are **Adobe Animate 22.0 XFL** (Charlie: Windows build 179; Pim:
build 217). Stage **1920×1080**, and the stage itself holds **one layer with
one instance of the master symbol** — scenes just drop the character in.
Each `.fla` contains 29 XFL entries. Animate writes a non-standard ZIP
central directory for these, so the parse walked the local file headers and
decompressed each entry individually (a stock `zipfile` read fails on them).

### Charlie — master symbol `Charlie`, 18 library symbols

Master layers, top → bottom (9): `front_arm` · `body_move` (a dedicated
torso-motion helper symbol) · `body_mask` (a real mask layer) · `body_thingies`
· `body` · `head` · `body_back` · `legs` · `back_arm`.

Head symbol `Charlie Head` (8 layers): `rbrow`, `lbrow`, `lpupil`, `rpupil`,
`mouth`, `face_scalp`, `hat`, `pubes`. Note the layer names `rbrow`/`lbrow`
hold the opposite-named brow symbols (author's own wiring, recorded as-is).

Swap libraries (keyframes = drawings in the symbol):

| symbol | Mouth | Legs | Back Arm | Front Arm | Brows L/R | Body, Hat, Scalp, Pupils |
|---|---|---|---|---|---|---|
| keyframes | **25** | 10 | 3 | 2 | 3 each | 1 each |

The Mouth symbol is 25 keyframes on one layer, **no labels** — drawings are
addressed by frame number only.

### Pim — master symbol `Pim`, 17 library symbols, all under `PimAssets/`

Master layers (5): `head`, `Larm`, `body`, `legs`, `Rarm` — arms are single
symbols with pose frames (no upper/lower split).

Head symbol `Pim Head` — 15 `DOMLayer` entries (13 content/mask layers + 2
folder organisers): pupil **PARENT** wrappers (`LpupilPARENT`, `RpupilPARENT`
— travel is keyed on the parent, the pupil drawing stays untouched), dedicated
eye **mask** layers (`LeyeMASK`, `ReyeMASK`) clipping the pupils to the eye
shape, lids, eyes, `mouth`, `scalp`, and the exposed-nerve detail (`dingle`)
as its own symbol.

Swap libraries:

| symbol | Mouth | Legs | Front Arm | Back Hand | Lids L/R | Pupils L/R | Scalp | Body |
|---|---|---|---|---|---|---|---|---|
| keyframes | **28** | 11 | 6 | 6 | 3 each | 3 each | 2 | 2 layers |

Labels exist where they earn their keep: the Mouth layer (`mouths`) has one
label, **`bonus`** — one-off shapes parked after the main set; the Legs symbol
labels its cycle segments **`standing` / `walk start` / `walk end`**. The Body
splits into mass + clothing (`fatbaby`, `shirt`). Blinks are 3-drawing lid
sets per eye, never a squash.

## House-style rules this kit proves

1. One master symbol per character; the scene is a single instance.
2. Head is a sub-symbol with its own layer stack; every feature that moves on
   its own (pupils, brows, mouth) is its own symbol on its own layer.
3. Mouths are a frame-addressed drawing library inside ONE symbol — 25–28
   drawings, core set first, `bonus` tail.
4. Pupils get parent wrappers + eye masks instead of redrawn eyes.
5. Masks are real layers in the master (`body_mask`, eye masks).
6. Label cycle segments inside the leg symbol, not in a side document.

## Unknowns

- License/terms: **UNKNOWN** (nothing stated in repo or release).
- Authorship of the two files: **UNKNOWN** (XFL metadata says only
  "Adobe Animate").
- Contents of the nested `smiling-friends.tar.gz` inside the in-tree zip:
  **UNKNOWN** (not unpacked in this lane).
- Byte-identity of zip copies vs release assets: sizes and CRC32 match;
  member-level SHA-256 not computed (recorded honestly in the manifest).
