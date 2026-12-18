# House-style source kits — pro-rig study sources, routed on request

**Status: REFERENCE ONLY.** These kits document how professional Flash puppet
rigs are actually built, using the owner's own archived production files as
the study sources. The sources are **never** committed to this repo as
binaries, never fetched into the production `library/`, and never used in a
shipped render. What transfers into TRIPPEDD work is **structure and
convention only** — rig systems, layer stacks, naming, mouth/eye library
design. Per `WORKING-METHOD.md`, proprietary characters, character names,
logos and branding are always replaced with original TRIPPEDD material.

Built 2026-10-29 from the located-sources checkpoint
(`agent-ops/checkpoints/pro-study-files-locations-20261029.json`), with every
count and hash re-verified against the GitHub API and the files themselves
(see `VERIFICATION.md`).

## The three kits

| kit | source repo | what it holds | routes |
|---|---|---|---|
| [smiling-friends](smiling-friends/README.md) | `mhvnsnt/cn-gigaleak-cartoon-vault` | Charlie + Pim production `.fla` rigs (Animate 22.0 XFL, fully parsed) | `smiling-friends-fla`, `smiling-friends-zip` |
| [frankie-foster](frankie-foster/README.md) | `mhvnsnt/cn-gigaleak-fosters-home` | Frankie Foster puppet rig `.fla` (`pds3hx.fla`, DRAFT release) + 2 supporting Foster's Flash packages | `frankie-puppet-fla`, `fosters-flash-sources`, `fosters-model-turns-001` |
| [gumball](gumball/README.md) | `mhvnsnt/cn-gigaleak-gumball` | The Gumball Flash puppet archive: S2 rigs zip (62 `.fla` parsed), CN-Leaks 001, Flash `.rar`, full 43.5 GB leak `.rar`, guides | `gumball-s2-rigs-zip`, `gumball-cnleaks-001`, `gumball-flash-rar`, `gumball-leak-rar`, `gumball-guides-tree`, `gumball-bibles-release` |

## Pull a source (verified, on request)

```bash
cd _reference_only/house-style-source-kits
python3 route_sources.py --list                       # every route + size
python3 route_sources.py --route smiling-friends-fla --dry-run
python3 route_sources.py --route smiling-friends-fla  # fetch + SHA-256 verify
python3 route_sources.py --route frankie-puppet-fla
python3 route_sources.py --route gumball-s2-rigs-zip
python3 route_sources.py --route fosters-model-turns-001 --assemble
python3 route_sources.py --route smiling-friends-fla --verify-only
```

- Downloads land in `~/.cache/trippedd-studio/reference-source-kits/` (override
  with `--out` or `STUDIO_REFERENCE_CACHE`). The router **refuses** to write
  inside a git worktree without `--allow-repo-output`, and refuses routes over
  15 GB without `--confirm-large` (the 43.5 GB leak route is opt-in only).
- Fetching goes through the authenticated `gh` CLI **by release-asset ID**, so
  DRAFT releases — which have no working tag URL — resolve correctly.
- Every file is verified against the manifest (exact bytes + SHA-256 from the
  GitHub release-asset digest) before the route reports success. A mismatched
  existing file is preserved and fails the route; nothing is overwritten or
  deleted. Each fetched route dir gets a `.route-receipt.json`.

## License / status — read before using anything

- **License for all three sources: UNKNOWN.** No LICENSE file exists in any of
  the three source repos (recursive trees checked 2026-10-29), and no release
  states terms. The Foster's and Gumball repos describe their material as
  "For study purposes only."
- Under this repo's `AGENTS.md`, unclear-license material is reference-only:
  no production use, no redistribution. The manifests record this per source,
  with the evidence, in their `license` blocks.
- Authorship of the individual rig files is likewise UNKNOWN except where a
  file's own embedded notes say something (recorded per kit, as UNKNOWN
  otherwise). Nothing in these kits invents a credit.

## The count correction (Gumball)

A "2,419 Gumball rigs" figure circulated in a 2026-10-29 repo audit. **It is
refuted** — the archive it was attributed to has 1,893 entries *total*. The
verified numbers are: **62** `.fla` in `Gumball_S2_Rigs.zip` (central directory
parsed), **71** in `CN-Leaks-001-gumball.zip` (release-body reported), **138**
in `Gumball_leaks.rar` (torrent listing), **255 total entries** in
`Gumball Flash.rar` (Internet Archive metadata; `.fla` subset UNKNOWN). Full
detail in [gumball/README.md](gumball/README.md) and the `count_correction`
block of `manifests/gumball.json`.

## House rules distilled from all three (structure, not art)

1. One master symbol per character; a scene holds a single instance of it.
2. The head is a nested sub-rig: face plate, mouth level, pupils (parented +
   masked), eye shapes, 3-state lids, brows/expression levels, headwear.
3. The mouth is ONE symbol/level holding a frame-addressed drawing library —
   pros run 25 (Charlie) to 28 (Pim) drawings; core phonemes first, a `bonus`
   tail for one-offs.
4. Eyes are a library too: named, numbered expression sets with hold poses,
   organised per head variant; pupils always separate (`CLEAN_PUPILS`).
5. Limbs are pose-swap symbols (2–6 frames); leg symbols carry labelled cycle
   segments (`standing` / `walk start` / `walk end`).
6. Characters ship as **per-view packs** (front / three-quarter / back / side),
   each view a versioned folder — never one universal rig.
7. Compositions nest: `HEADCOMP` / `BODYCOMP` / `EYESCOMP` contain the parts.
8. Stock library parts and shot-specific builds are different name spaces
   (`st-…` stock vs `c###s###-…` shot builds at Foster's).
9. Every part carries a version suffix; usage notes are written inside the
   rig file itself (Gumball doc strings).

How these land on Wizard Gang specifically is the WG rig template's job
(Tahoma2D translation); these kits are the evidence base underneath it.
