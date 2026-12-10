# AGENTS.md - TRIPPEDD Animation Studio

This repo is the single source of truth for TRIPPEDD 3D animation / CGI production (assets catalog, fetchers,
retargeting, shot renderer, post, proof). Consumer repos vendor it at `vendor/animation-studio/`.

## Before you make any video, kit, or animation
1. **Read `docs/playbooks/`** (index: `docs/playbooks/README.md`) - pick the playbook for the job.
2. **The media proof standard (`docs/playbooks/media-proof-standard.md`) is mandatory.** Nothing is "done" until the
   output bytes were reopened, ffprobed / decoded, SHA-256 recorded, and check frames were actually looked at.
   UNKNOWN is never PASS. Label every stand-in (STAND-IN, PLACEHOLDER, MODEL_MISSING, MISSING_CLIP, AI_PLATE).

## Studio law
- Donor-first: find an existing asset (`./find_asset.py`) or a commercial-safe donor before hand-building anything.
- Record the license of every asset. Only CC0 / CC-BY (with attribution) / MIT / Apache / BSD / OFL / CMU free-use go to production;
  NC or unclear sources go to `_reference_only/` and are never fetched into `library/`.
- Canonical roster GLBs and baked motion (e.g. Brutal Fist `public/models`, `public/motion`) are **read-only**. The pipeline decodes
  copies into `~/.cache/trippedd-studio/decoded`; never write back.
- Never generate AI faces for TRIPPEDD characters. Use their own models.
- Renders are versioned (`renders/<scene>/vNNN`); never overwrite. Render claims need reopened bytes + SHA-256 (`post/proof.py`).
- No bulk third-party binaries in git (`library/` is gitignored; `fetch_assets.py` rebuilds it). No file over 90 MB.

## Quick map
`README.md` (quickstart) · `PIPELINE.md` (architecture) · `shots/SPEC.md` (shot format) · `LICENSES.md` · `AUDIT.md` (box audit, 2026-10-07)


## Sale status (owner rule, Oct 14, 2026)

No game is on a commercial or sale track until the owner explicitly says "I'm going to sell this," even if earlier docs say it is being made to sell. Until then, agents must not withhold, water down, or refuse requested work because it might affect publishing or sale readiness. Sale-readiness rework (rescanning or replacing third-party-derived content) happens only after the owner declares a sale.

## No-data-loss rules (MANDATORY)
Read and follow [`docs/NO-DATA-LOSS-RULES.md`](docs/NO-DATA-LOSS-RULES.md) (canonical: mhvnsnt/agent-ops). No force-push, no rebase/amend of pushed work, no history rewrite, no branch/asset deletion without backup + owner approval, PRs only, empty D-filter + gitleaks + green CI before merge, push incrementally, keep WORKLOG, back up and sha256-verify before disk cleanup, never touch other agents' or Muse's work.

## PULL-IN-FIRST LAW (owner order, Nov 27 2026)
Never hand-tool or build from scratch anything that already exists. Before writing new code, assets, rigs, animations, tools or pipelines, search for and pull in complete existing work in full: commercial/industry-standard tools the owner owns (e.g. Toon Boom Harmony), open-source engines, templates, kits and add-ons, mocap/animation libraries, and already decoded or deciphered formats and data (the owner's reverse-engineering and teardown repos, Tekken 7 Steam files, community modding tools). Wire them in instead of rebuilding. Hand-building is allowed only for the parts nothing existing covers, and the PR must say what was searched. Licensing: decoded commercial game data stays in private repos for reference; anything shipped or sold must use owned, licensed or open-licensed pieces.
