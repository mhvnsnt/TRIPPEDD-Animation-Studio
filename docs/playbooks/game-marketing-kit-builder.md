---
name: Game marketing kit builder
description: >-
  Use when building a promo kit, entrance kit, commercial kit, logo system,
  box/menu/store art, or per-character art for a game or character.
---
# Game marketing kit builder
Run the `media-proof-standard` skill at the end. For the video parts, use the `video-production-trailers-ads-demos-fmv` skill.

## 0. Research the game (write INVENTORY.md)
Cover: theme, genre, and tone (from the README, canon, and docs); every character with a model (GLB path, attires, rig); animation clips; stages; existing logos, UI, and art (find the start-screen logo in the code); and canon facts per character (name, nickname, finisher, colors, motifs). Look at the user's best existing kit as the quality bar, and match or beat it.

## 1. Logo system (art/logo/ + LOGO_GUIDE.md)
Treat the existing logo as the donor. Edit and extend it; never replace it. Make:
- a primary full-color version, a stacked version, and a horizontal/wide version;
- an icon/monogram, including PWA icons at 192, 512, and maskable;
- one-color white and black versions;
- a metallic/chrome title-screen version, and a small-size version;
- an animated sting (3–5s MP4, plus a transparent WebM or PNG sequence).
All PNGs are transparent, with SVG where feasible. The guide covers clear space, the color palette with hex codes, and do's and don'ts.

## 2. Per-character art (art/characters/<NAME>/ + CHARACTER_STYLES.md)
Every character gets their own palette, a typography accent, and a motif taken from their canon or attire, so each feels personal. Make:
- a hero render or key pose;
- a select portrait;
- a transparent full-body cutout;
- a name plate or title card;
- an emblem.
Render only from the user's own models. Never use AI faces.

## 3. Game and menu art (art/)
Make several variations each of:
- box art (2:3 front, plus a 1920×1080 key art);
- the main menu, character select, VS screen, and three or more loading screens;
- pause, options, victory, and defeat screens;
- a stage-select thumbnail per stage;
- a social banner;
- store capsules: 460×215, 616×353, 231×87, 1232×706, 374×448, and a 600×900 library capsule.
Ratings and platform areas get a marked PLACEHOLDER. Never use a fake ESRB rating or fake badges.

## 4. Kits
- **Promo kit** (promo/): a 30–45s 1080p hype trailer, a ≤30s vertical cut, key stills, and the logo sting.
- **Entrance kit** (entrance/, per character): an original theme generated in code, with a big intro hit (never a clone of a real wrestler's cue); an entrance video that is the same length as the theme (silhouette, then name reveal on the hit, walk-out on the beat, poses, pyro, and a lower third with canon-only facts); and horizontal and vertical title cards.
- **Commercial kit** (commercial/): a 30s spot plus a 15s cut, in a style that fits the game's era and vibe.
Reuse the art library inside every video, so the kit looks unified.

## 5. Rules
- Use no real wrestler names, real brand logos, fake reviews, or invented canon.
- Edit the user's own assets, show before/after proof, and never overwrite: version everything.
- Lay it out so it drops into the game repo at marketing/kit/ with every file under 90 MB, and save it through a PR under the user's merge rule.
- Never publish without the user's OK.
