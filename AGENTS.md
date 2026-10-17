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
## ANTI-CLOBBER LAW (owner 2026-10-17 — the DXMMII 54k-file deletion)
On 2026-10-17 an agent committed from a working tree missing 54,456 files. `git add -A` swept every missing file in as a deletion, and the commit rode into main through PR #221. The agent's real work was 105 files. Nobody checked the deletion list before committing or merging. Canonical text: mhvnsnt/agent-ops `docs/ANTI-CLOBBER-LAW.md`.
1. Read your deletions before every commit (`git status` + `git diff --cached --name-status`). Every deleted file must be something your task meant to delete. Unexplained deletions = STOP, do not commit. Assume your environment is corrupted — do not try to "fix" it by committing.
2. Never `git add -A` / `git commit -a` in a tree you didn't fully populate yourself. Verify tree completeness (file counts vs the remote branch) first.
3. Say what you deleted in the commit message (which dirs/file types, and why). Message/diff mismatch on deletions = hard failure, do not push.
4. Deletion circuit breaker: any deletion outside your task's scope blocks the commit. Stop and report instead of committing.
5. The merger reads the PR's deletion list and matches it against the task. Unexplained deletions block the merge. A giant diff's deletions are never "probably fine".
