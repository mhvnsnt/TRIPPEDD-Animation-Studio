# Verification record — house-style source kits

Built 2026-10-29 on branch `feat/house-style-kits-router-20261029`, based on
`mhvnsnt/TRIPPEDD-Animation-Studio` main @ `a04e0447dfa1ec33287cc1c10ad4135852f9dad3`
(full, non-sparse checkout: 102/102 tree files present before branching).
Source repos were **not modified** — every source fact below comes from
read-only GitHub API calls and pre-existing local copies.

## How each fact class was verified

| fact class | method |
|---|---|
| Release IDs, tags, draft flags, bodies, asset names/sizes | GitHub releases API **by release ID** (list endpoint + per-ID fetch), re-read 2026-10-29. (One bulk `gh release list` output seen during the earlier locate task was internally inconsistent and was discarded; nothing here rests on it.) |
| Per-asset SHA-256 | The `digest` field of each release asset via the API — present for **every** routed asset (checked: no missing digests on any of the 8 releases used). |
| Smiling Friends construction | The two `.fla` files were parsed directly: local-file-header walk of the XFL zip (Animate's central directory is non-standard), per-entry decompression, XML parse of all 18 (Charlie) / 17 (Pim) library symbols — layer names, keyframe counts, and frame labels in the kit are the parser's output. Local copies' SHA-256 equal the release asset digests. |
| Frankie construction | Local copy is byte-identical to the release asset (SHA-256 match; MD5 recomputed = release body's MD5). OLE stream count (607) via olefile; naming evidence via UTF-16LE string extraction. Full layer parse NOT done — marked UNKNOWN in the kit. |
| Fosters-flash interior | ZIP central directory read locally: 37 entries, sizes in the manifest. |
| Gumball S2 interior | ZIP central directory parse (`s2_cd.json`, 132 entries) from the put-to-use lane, re-counted here: 62 `.fla`, 53 `.swf`, 8 `.jpg`, 8 `.db`, 1 `.png`; 14 `ORIGINAL_PUPPET` `.fla`. Two puppets' SHA-256 + OLE stream counts from the extracted copies. |
| Gumball leak interior | Torrent file listing counted locally: 1,893 entries; 138 `.fla`, 109 `.swf`, 48 `.png`. |
| Gumball guides SHA-256 | Computed from the raw in-tree files fetched via the contents API. |
| License status | Recursive git trees of all three source repos read in full: **no LICENSE file exists in any of them**; README/release wording recorded in each manifest's `license.evidence`. |

## Router proof runs (2026-10-29, this machine)

All runs used `route_sources.py` from this kit, default cache
`~/.cache/trippedd-studio/reference-source-kits`:

| command | result |
|---|---|
| `--list` | 11 routes listed with exact file counts and byte totals |
| `--route smiling-friends-fla` | 2 files fetched, **size + SHA-256 verified** (82,390 B + 296,483 B) |
| `--route smiling-friends-zip` | 1 file fetched, verified (748,767 B) |
| `--route frankie-puppet-fla` | 1 file fetched from a **DRAFT** release by asset ID, verified (18,385,408 B) |
| `--route fosters-flash-sources` | 1 file fetched, verified (90,993,866 B) |
| `--route gumball-guides-tree` | 4 in-tree files fetched, verified (19,366,293 B total) |
| `--route smiling-friends-fla --route frankie-puppet-fla --verify-only` | both routes re-verified from cache, exit 0, nothing re-downloaded |
| `--route gumball-leak-rar` (no `--confirm-large`) | **REFUSED** (43.5 GB > 15 GB guard), exit 3, nothing fetched |
| `--route smiling-friends-fla --out <inside this repo>` | **REFUSED** (git-worktree output guard), exit 4 |
| `--dry-run` on `smiling-friends-fla`, `gumball-leak-rar`, `fosters-model-turns-001` | correct asset lists, sizes, SHA-256 and assembly targets printed; nothing fetched |

Each fetched route directory holds a `.route-receipt.json` written by the
router. Fetched cache total: 5 routes, 9 files, 129,873,207 B.

## NOT done — disclosed, not hidden

- The big Gumball packages (`gumball-s2-rigs-zip` 686 MB, `gumball-cnleaks-001`
  1.71 GB, `gumball-flash-rar` 1.94 GB, `fosters-model-turns-001` 1.25 GB) were
  **dry-run verified only**, not downloaded, in this lane. Their manifests
  carry the same API-verified sizes/SHA-256 the proven routes used, and the
  split routes' `--assemble` path is implemented but unexercised.
- `Gumball Flash.rar`'s `.fla` subset count: UNKNOWN (255 total entries only).
- `CN-Leaks-001-gumball.zip` interior counts (876 / 71): release-body reported.
- Frankie rig layer-by-layer parse: NOT done (see kit README).
- The 43.5 GB leak route was never fetched; the router's refusal is the proof
  it stays opt-in.

## PR hygiene

- Additions only: 11 new files under `_reference_only/house-style-source-kits/`
  plus 3 added rows and a closing note in `_reference_only/README.md`.
  **Zero deletions, zero modifications to existing code, zero binaries.**
- All four manifest JSONs parse (`json.load`) and load through the router;
  `route_sources.py` passes `py_compile`. gitleaks is not installed on this
  machine, so no local gitleaks run — the kit contains no credentials (the
  router uses the operator's own `gh` session at runtime).
