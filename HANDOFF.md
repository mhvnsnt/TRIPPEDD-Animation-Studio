# HANDOFF — TRIPPEDD-Animation-Studio

**Last updated: 2026-11-22 (America/New_York).**
**Repo:** `mhvnsnt/TRIPPEDD-Animation-Studio` (PRIVATE), default branch `main`.
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 1. What this repo is

TRIPPEDD 3D animation / CGI pipeline — the single source of truth for it. What it does: a licensed donor-asset library (fetched, never committed), a searchable catalog (library + studio box + every consumer repo's own cast), mocap retargeting onto the roster, a YAML shot spec rendered headless in Blender, an ffmpeg finishing chain, and mandatory media proof. Agents read `AGENTS.md` and `docs/playbooks/` before making videos, kits, or animation. This is the pipeline backbone the shows consume — it is not itself a show repo.

## 2. Where we're at

### DONE
- **Viggle-Animate body replacement (2026-10-16, PR #6 merged):** free unlimited AI body replacement wired in.
- **Working method statement (2026-10-27):** `WORKING-METHOD.md` landed.
- **Anti-clobber / no-data-loss rules (2026-10-17):** in `AGENTS.md` (owner law, after the DXMMII 54k-file wipe).

### IN PROGRESS
- **Law PRs, still open:** #7 (ANTI-CLOBBER LAW), #8 (ANTI-CLOBBER LAWS — the DXMMII 54k-file wipe), #9 (house-style source kits + verified router for the pro-rig study sources: Smiling Friends / Frankie Foster / Gumball), #10 (PRE-MADE PARTS FIRST rule to `AGENTS.md`). Next step: land or close these — #7 and #8 are the same law filed twice, so one of them lands and the other closes; #9 and #10 are the live rules to approve.
- **No new pipeline work since 2026-10-27.** Last push 2026-11-20 was the working-method sync, not new pipeline work. The pipeline is quiet, not broken.

### BLOCKED
- Nothing hard-blocked. The only stall is the unlanded law PRs above.

## 3. What we're working toward

The TRIPPEDD pipeline as the reusable 3D/CGI backbone for the shows (TRIPPEDD EP01 first, then every consumer repo). Bar for done: every shot renders headless in Blender from a YAML spec, finishes through ffmpeg, and lands with media proof — no shot ships proof-less, no pipeline step is rebuilt per show.

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **Real-source-only:** every part comes from the actual source code and files, wired up fully. No hand-tooled lookalikes, no fake panels.
- **Pre-made parts first:** use existing parts/kits before building anything new (rule landing via PR #10).
- **Anti-clobber / no-data-loss:** never wipe or overwrite another lane's work; donor assets are fetched, never committed.
- **No-gaps / solve-it law:** a gap or block is never the end of the work — route-switch until it's done or every reasonable route is exhausted with exact errors recorded.

## 5. Key files and paths

| What | Where |
|---|---|
| Agent rules (read first) | `AGENTS.md`, `WORKING-METHOD.md` |
| Pipeline spec | `PIPELINE.md`, `WORKING-METHOD.md` |
| Playbooks | `docs/playbooks/` |
| Asset catalog | `catalog/`, `manifests/`, `studio_assets.py`, `find_asset.py`, `fetch_assets.py` |
| Mocap retargeting | `retarget/` |
| Shots + shot renderer | `shots/`, `render_shot.py`, `render/` |
| Finishing / proofs | `post/`, `proofs/` |
| Donor-asset tooling | `ai-body-replace/`, `integrations/`, `tools/`, `scripts/` |
| Reference only (never a source of truth) | `_reference_only/` |

## 6. Open decisions needing the owner

- **#7 vs #8:** the same anti-clobber law filed twice — which one lands. A lead can pick; the owner doesn't need to weigh in unless he wants to.
- **#9 house-style source kits router:** approve the verified router for Smiling Friends / Frankie Foster / Gumball as pro-rig study sources.
- **#10 pre-made parts first:** approve the rule landing in `AGENTS.md`.

## 7. How to pick up

1. Read this HANDOFF.md first, then `AGENTS.md` and `docs/playbooks/README.md`, then `PIPELINE.md`.
2. Check the four open PRs (#7–#10) before starting anything — land or close them first so the rules are settled.
3. Resume from the stated next step — never restart, never re-derive finished work.
4. Land work branch → PR → merge, add-only. Stage finished work to the repo as it lands.
5. Update this HANDOFF.md in the same PR when the state changes. Verify with your own eyes before claiming anything done.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
