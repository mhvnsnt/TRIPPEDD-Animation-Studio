# Higgsfield anime pipeline — verification research

**Checked:** 2026-12-16 (America/Chicago; pages crawled 2026-12-16 UTC)
**Trigger:** User reel Dec 16, 2026 (DropStudios): GPT-6.3 Astra + Higgsfield Kling 4.5 = "S-tier anime studio"; free claim: 2 Kling 4.5 gens 480p Draft, 1 upscale to 1080p or 1 direct 1080p, 1 Wan gen 720p; comment Higgsfield/KLING.
**Method:** Public web search + page-text fetch only. NO sign-up, NO payment, NO uploads. Prices are volatile launch-week figures — re-check the Generate-button quote / pricing page on the day of any purchase.
**2D/3D law note:** Per standing law (2026-12-16), generated video is a **2D-route tool** (panels/frames → shots, Grease Pencil cleanup/rigs). For 3D shows it is previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender. Nothing below changes that.

Status tags: **VERIFIED** (primary Higgsfield/Kling/Alibaba page read this session, or multiple consistent sources), **UNVERIFIED** (single third-party source / not on a primary page read), **CONTRADICTED** (sources disagree — both sides given).

---

## 1. Reel claims, one by one

### 1.1 "2 free Kling 4.5 gens 480p Draft + 1 at 1080p" — VERIFIED, but PAID-plan only, web only
- Higgsfield's Dec 15, 2026 comparison: "Starter includes 2 free Kling 4.5 generations at 480p and 1 at 1080p. Plus and Ultra include 4 at 480p and 2 at 1080p." Free gens "work only on higgsfield.ai. Generations through MCP/CLI, Canvas, or Supercomputer spend credits." Pricing checked Dec 15, 2026, monthly billing.
  Source: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5
- Higgsfield changelog Dec 14, 2026: Kling 4.5 Preview availability = "all paid plans" (not Free).
  Source: https://www.higgsfield.company/whats-new
- So the reel's "free" = free generations bundled with a paid plan, usable only manually on the website. There is no $0 route to Kling 4.5 on Higgsfield, and Kling's own free Basic plan lists it "Not available yet" (same Higgsfield comparison page).
- Whether the 1080p free gen can be spent as "upscale a 480p draft" vs only direct 1080p: Higgsfield workflow is draft → Assets → "Generate in 1080p"; a third-party summary of the plan widget describes the 1080p free gens as "new or upscaled from a draft" (Ultra, Dec 14). **UNVERIFIED for Starter specifically** — confirm on the plan card before relying on it.
  Source: https://handbook.reopt.ai/en/books/higgsfield-free-trial-guide/upgrade-decision

### 1.2 "1 Wan gen 720p free" — PARTLY VERIFIED / CONTRADICTED on counts
This is **Happy Wan** (Alibaba, launched Dec 7, 2026 on Higgsfield), not Wan 3.0 — see §5.
- Dec 14, 2026 Higgsfield price list (via third-party read that evening): Starter 1 free Happy Wan gen up to 720p, Plus/Ultra 2 up to 1080p, each up to 45s, higgsfield.ai only. This matches the reel's "1 Wan gen 720p" **if the reel assumes Starter**.
  Source: https://aliteq.com/happy-wan-on-higgsfield
- **CONTRADICTED:** Dec 12–13 reads of the pricing page list 2 free Happy Wan gens up to 1080p/45s on monthly billing (4 on annual) on Starter, Plus AND Ultra.
  Sources: https://www.pixara.ai/blogs/higgsfield-ai-pricing ; https://cirrela.com/best/higgsfield-unlimited
- **CONTRADICTED (plan access):** Higgsfield's own HappyWan comparison (prices checked Dec 7, 2026) says "HappyWan is available on the Free Plan, and new accounts get 10 credits to try it" — while another Higgsfield version of the same comparison says "Plus and above." Both cannot be current; treat Free-plan Happy Wan access as **unconfirmed until seen on the live pricing page**.
  Source: https://higgsfield.ai/blog/best-platforms-happy-wan

### 1.3 "GPT-6.3 Astra + Kling 4.5" — VERIFIED as available; "S-tier studio" is marketing, UNVERIFIED
- Higgsfield changelog Dec 11, 2026: GPT-6.3 Astra (OpenAI flagship, successor to GPT-6.2 Astra) added to **Supercomputer**; meant for large multi-part projects "such as a full site, an app, a game, or an animation"; start via Supercomputer → select GPT-6.3 Astra. Changelog lists no price/plan limits.
  Source: https://www.higgsfield.company/whats-new
- Supercomputer generations spend plan credits (see §4), so Astra directing Kling shots is **not** covered by the free web generations. Text/agent credit cost varies with prompt/model (**UNVERIFIED exact rate** — no primary rate found).
  Source (third-party): https://aliteq.com/gpt-6-3-astra-vs-higgsfield
- No independent quality benchmark for "S-tier anime studio" was found; Higgsfield's own Kling 4.5 tests claim strong anime fights/transformations/smear+impact frames, weaker realism/CG, some anime shots drifting 3D, batch variance → plan re-rolls.
  Source: https://higgsfield.ai/blog/kling-4-5-on-higgsfield

---

## 2. Kling 4.5 Preview — specs

| Item | Finding | Status |
|---|---|---|
| Duration | 3–45s in one generation (Kling 4.0 max 30s); whole seconds | VERIFIED — https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 ; https://www.higgsfield.company/whats-new |
| Resolution | 480p Draft or 1080p final only; no 720p tier, no 4K | VERIFIED — same |
| Actual pixel size | One hands-on test (Dec 15) got 1888×1072 for "1080p" 16:9 and 848×480 draft — slightly under true 1920×1080 | UNVERIFIED (single tester) — https://ranthis.com/guides/kling-4-5-higgsfield |
| FPS | 24 fps, stereo AAC (44.1 kHz per API resellers) | UNVERIFIED on primary pages (not stated by Higgsfield/Kling pages read); consistent across tester + resellers — https://ranthis.com/guides/kling-4-5-higgsfield ; https://spicyapi.ai/models/kling-4-5-preview |
| Inputs | Text, start frame, end frame, or both. **No reference-to-video, no References mode, no video editing/extend** | VERIFIED — https://higgsfield.ai/blog/kling-4-5-on-higgsfield |
| Prompt | Up to 16,000 tokens; shot list with time ranges per shot recommended | VERIFIED — https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 |
| Audio | Native dialogue/singing/music/SFX in same pass; dialogue 18+ languages (comparison) / 26 languages (changelog, per Kling) — count CONTRADICTED, feature VERIFIED | https://www.higgsfield.company/whats-new |
| Aspect ratios | Auto + 21:9, 16:9, 4:3, 1:1, 3:4, 9:16 (frame-based clips follow image ratio) | VERIFIED — https://higgsfield.ai/blog/kling-4-5-on-higgsfield |
| Multi-shot | Model breaks a story outline into shots and assembles them itself; prompt-level shot list with timings. **No structured multi-shot UI** (no per-shot length/scene slots) in Preview per third-party guide | VERIFIED (internal multi-shot) / UNVERIFIED (UI absence) — https://www.higgsfield.company/whats-new ; https://vigshot.com/en/guide/kling-4-5-preview |
| Storyboard / Precision Mode | Kling enterprise API "Precision Mode" for script/storyboard-driven generation; not a consumer web feature | UNVERIFIED (launch reporting) — https://sequencer.media/posts/model-reviews/kling-4-5-preview |
| Status | Preview / early version; full Kling 4.5 still being refined, no date | VERIFIED — https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 |

**Anime-pipeline consequence:** character consistency inside Kling 4.5 rests on the start/end frames + prompt only. There is no character/reference slot to lock a cast member across separate generations (that was Kling 4.0 References: up to 10 images / 5 videos, up to 10 keyframes, 4K).

## 3. Higgsfield plans & Kling 4.5 credit math

### Plans (US list, monthly billing) — VERIFIED
- Free $0, 0 monthly credits, selected models, 1 generation at a time, visible watermark possible. New accounts reportedly get **10 credits once** at sign-up (tool-page FAQ via third parties; **UNVERIFIED on a primary page read** — and 10 credits does not buy a Kling 4.5 clip at full rate; Kling 4.5 is paid-plan only anyway).
- Starter $19/mo, 270 credits. Plus $59/mo, 1,200 credits. Ultra $129/mo, 3,000 credits (6,000/9,000 tiers exist).
- Annual/first-month sale prices seen Dec 14–15 (Plus $30/mo annual, $47 first month; Ultra 3K $45/mo annual, $79 first month) — volatile, **re-check live**.
  Sources: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 ; https://handbook.reopt.ai/en/books/higgsfield-free-trial-guide/upgrade-decision ; https://www.artificialintelligencetoolslist.com/ai-tools/higgsfield

### Kling 4.5 credit rate — CONTRADICTED (launch discount vs full rate) ⚠️ correction to prior research
- Higgsfield launch post (prices checked **Dec 14, 2026**): **1 credit/s at 480p Draft, 2.5 credits/s at 1080p** → 45s draft = 45 credits, 45s 1080p = 112.5 credits (~$5.53 of Plus credits).
  Source: https://higgsfield.ai/blog/kling-4-5-on-higgsfield
- Higgsfield comparison (pricing checked **Dec 15, 2026**): **2 credits/s draft, 7.75 credits/s 1080p** → 45s 1080p = 348.75 credits (~$17.15 of Plus credits).
  Source: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5
- Third-party reconciliation: launch rate includes ~68% discount running to end of **Dec 21, 2026**; Dec 15 comparison lists the full rate. A Dec 15 hands-on run was actually charged the launch rate (10s draft 10 credits, 10s 1080p 25 credits).
  Sources: https://aliteq.com/higgsfield-video-length-limit ; https://ranthis.com/guides/kling-4-5-higgsfield
- **Budget on the full rate (2 / 7.75 cr/s); treat anything cheaper as a Dec 21-expiring promo.** At full rate Starter's 270 credits ≈ one 34s 1080p clip or ~6× 45s drafts — the bundled free gens are the real Starter value.

## 4. API / MCP / CLI / Canvas / Supercomputer — VERIFIED
- Higgsfield offers Kling 4.5 Preview via web app, MCP ("Try via MCP" in panel), and Higgsfield API.
  Source: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5
- **Unlimited access and free generations apply only on higgsfield.ai.** MCP, CLI, Canvas, Supercomputer and other automated tools **always deduct credits**, even for Unlimited/free-gen models. Rationale given: free/unlimited is for manual use, not programmatic generation.
  Source: https://higgsfield.ai/creator-hub/help-center/credits/what-uses-my-credits
- MCP/CLI use plan credits at standard web rates and require an active paid subscription (3-day MCP trial for eligible new users reported, UNVERIFIED primary). CLI: `npm i -g @higgsfield/cli`, `higgsfield auth login`, skills via `npx skills add higgsfield-ai/skills` (third-party read of Higgsfield docs).
  Sources: https://aliteq.com/is-higgsfield-mcp-free ; https://aliteq.com/higgsfield-cli
- Higgsfield API is a **separate product**: own account/console, prepaid USD balance, $5 minimum top-up, per-second billing, does not use plan credits (and plan free gens don't apply). Exact Kling 4.5 API per-second rate on Higgsfield API: **UNVERIFIED** (not on pages read; HappyWan API rate is $0.05/$0.10/$0.20 per s at 480/720/1080p).
  Sources: https://www.artificialintelligencetoolslist.com/ai-tools/higgsfield ; https://higgsfield.ai/blog/best-platforms-happy-wan
- **Pipeline consequence:** an agent-driven Astra→Kling pipeline (Supercomputer/MCP/CLI) pays full credits per clip. The reel's free gens only work hand-clicked on the website.

## 5. Wan (Alibaba) — versions, pricing, free routes
- **Happy Wan / HappyWan** (Dec 7, 2026): 2–45s, up to 1080p, native audio; References (up to 50 images / 10 videos / 10 audio), Frames (start/end), Edit, Extend modes on Higgsfield. Prime = faster, pricier. This — not Wan 3.0 — is the "Wan gen" in current Higgsfield promos.
  Sources: https://www.higgsfield.company/whats-new ; https://higgsfield.ai/blog/best-platforms-happy-wan
- Happy Wan Higgsfield web rate CONTRADICTED: launch comparison (Dec 7) 3.5 cr/s @720p, 6.75 @1080p; Dec 14 cost quote 2 cr/s @720p, 4 @1080p (5s 720p = 10 credits). Trust the Generate button.
  Sources: https://higgsfield.ai/blog/best-platforms-happy-wan ; https://aliteq.com/happy-wan-on-higgsfield
- Happy Wan API list: $0.05/s 480p, $0.10/s 720p, $0.20/s 1080p (Higgsfield API, fal, Qwen Cloud, Model Studio International; Model Studio Global cheaper at 1080p $0.165/s). No free quota on Model Studio.
  Source: https://higgsfield.ai/blog/best-platforms-happy-wan
- **Wan 3.0** (older, still listed): 2–30s, 480/720/1080p; Higgsfield ~7.5 credits per 5s @720p (Nov 27 read); Alibaba API $0.10/s @720p, Prime $0.14/s. No open weights (open/self-hostable = Wan 2.2). Alibaba wan.video $0 plan: daily check-in credits, watermarked, below 1080p; Model Studio API free quota 30s total, Singapore region only (Nov 3, 2026 reads — may have changed).
  Sources: https://aliteq.com/is-wan-3-free ; https://aliteq.com/wan-3-vs-seedance-2-5
- **Draft economics:** at full rates a 720p Happy Wan second (2 cr) equals a Kling 4.5 480p draft second (2 cr) but at higher resolution and **with references**; Wan 3.0 720p (~1.5 cr/s) is cheaper still. "Wan for cheaper drafts" holds vs Kling 1080p, roughly ties vs Kling draft.

## 6. Kling native site (klingai) — pricing / free tier
- Kling 4.5 Preview: subscribers only, web (+desktop; mobile later), free Basic excluded. Launched Dec 14, 2026. API for selected enterprise/developers (Precision Mode).
- Credit rate on Kling's own platform: 4 cr/s 480p draft, 15 cr/s 1080p → 45s 1080p = 675 credits. Launch promo to Dec 21, 2026: 50% off drafts, 33% off 1080p (third-party).
  Sources: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 ; https://smarterthanus.ai/kling-4-5-preview-45-second-clips-cost-veo-luma/
- Plan prices CONTRADICTED by region/source: Higgsfield comparison says Standard $10/mo (660 cr), Pro $37/mo (3,000 cr). Kling membership-page reads Dec 13–16 say Standard $6.99 first month → $8.80 (660 cr), Pro $25.99 → $32.56 (3,000 cr), Premier $144.99 → $181.99 (18,000 cr). Either way Kling-native is the cheapest 1080p route per clip (~$8.33 for 45s on Pro per Higgsfield's own math, less on promo).
  Sources: https://higgsfield.ai/blog/best-ways-to-use-kling-4-5 ; https://dvnc.agency/blog/kling-4-5 ; https://aicoreupdates.com/article/kling-4-5-preview-review-45-second-video-3-24-final-draft-catch
- Advertised floor rates "from $0.014/s draft, $0.072/s 1080p" are tier+promo dependent, not flat (third-party).

## 7. Character consistency on Higgsfield (Soul ID / Elements / Popcorn)
- **Soul ID:** trained identity from 20–80 photos of one person (reported 25 credits, 3–5 min — UNVERIFIED primary), persists across models via @ mention; trained characters appear in Elements automatically.
- **Elements:** saved Character/Location/Prop references (can start from a single image / character sheet), @-tagged into prompts, reusable across Cinema Studio projects; one Cinema Studio 4.0 generation accepts up to 50 references.
- **Popcorn:** storyboard sequences of 4/6/8 connected frames, up to 4 reference images; continuity within a session only — cross-session consistency comes from Elements/Soul ID.
  Sources: https://www.higgsfield.company/blog/consistent-characters-locations ; https://higgsfield.ai/blog/ai-short-film-pipeline ; https://higgsfield-enterprise-help.higgsfield.app/docs/ai-models
- ⚠️ **Key limit for this pipeline:** Kling 4.5 Preview takes **no references**, so Soul ID/Elements cannot be attached to a Kling 4.5 generation directly. The working route is: Soul ID/Elements/Popcorn → generate consistent keyframe stills → feed best still as Kling 4.5 **start frame** (and a second as end frame). Models that DO take Elements/references on Higgsfield include Cinema Studio 4.0, Seedance, Happy Wan (References mode), Kling 4.0.

## 8. Commercial rights / terms — ⚠️ correction to prior research
Prior research said Free plan = "no commercial use." Current evidence is **CONTRADICTED**:
- Higgsfield Terms of Use §4.4 (updated Oct 23, 2026, via multiple third-party reads): Higgsfield "does not claim ownership of any of your Inputs or Outputs, nor does it restrict your commercial use of Outputs"; rights survive cancellation; help centre reportedly says commercial use (incl. YouTube monetization) is **not tied to a plan**.
- BUT the pricing/plan comparison table marks commercial use as **not included on Free**.
  Sources: https://whathetech.net/ai-compare/tools/higgsfield ; https://whatblag.com/tools/higgsfield/ ; https://www.artificialintelligencetoolslist.com/ai-tools/higgsfield
- Practical read: legal terms permit commercial use on any plan; the Free-plan barriers are the **visible watermark**, tiny/no credits, and model lockout (no Kling 4.5). Paid plans remove the visible watermark. Do not publish Free-plan output commercially without resolving the table-vs-terms conflict — and regenerating after subscribing is Higgsfield's own suggested fix for watermarked files.
- **Training:** inputs/outputs may be used to train Higgsfield models on all individual plans; only Enterprise agreements exclude training (API console has an "Exclude data from training" toggle, off by default, per third-party). Only stop on consumer plans = delete content/account (stops future use; already-trained content can't be removed). IP indemnification = Enterprise only.
- **Invisible marks:** Terms §6.4 allow embedded machine-readable watermark / C2PA provenance on every plan; §5.5 forbids removing them.
- Ownership not claimed by Higgsfield — VERIFIED (consistent across sources). Uploading another person's face/voice requires their consent.
- Note: these are Higgsfield's terms for its platform; underlying model providers (Kuaishou/Alibaba) may impose their own output terms — **UNVERIFIED**, not checked this session. Not legal advice.

## 9. Corrections to prior research (summary)
1. **Commercial use:** prior "Free = no commercial use" is contradicted — Terms §4.4 don't restrict commercial use on any plan; only the pricing table says Free excludes it. Watermark + no Kling 4.5 access are the real Free limits.
2. **Credit rate missing:** prior research omitted per-second rates and the launch discount. Full rate 2 cr/s draft / 7.75 cr/s 1080p (Dec 15); launch rate 1 / 2.5 cr/s to ~Dec 21, 2026. Budget on full rate.
3. **"Wan" = Happy Wan**, with references/edit/extend and 45s — a stronger draft tool than "720p cheaper drafts" implied; free-gen counts contradicted between Dec 12–13 and Dec 14 price lists.
4. **Soul ID/Elements don't plug into Kling 4.5** (no references) — consistency must be baked into start/end frame stills.
5. **Free plan 10 credits once:** still only third-party/FAQ-sourced, and irrelevant to Kling 4.5 (paid plans only).
6. Everything else in prior research VERIFIED: 45s max, 480p/1080p, start+end frames only, no reference-to-video, free gens paid-plan + web-only, Starter $19/270 (2+1), Plus $59/1,200 & Ultra $129/3,000 (4+2), MCP/CLI/Canvas/Supercomputer always spend credits, GPT-6.3 Astra in Supercomputer since Dec 11 spending credits.

## 10. Ranked next steps (research-based)
1. **Before any spend:** re-read live higgsfield.ai pricing page + plan cards (Happy Wan free count, Kling 4.5 free-gen upscale rule, sale end dates) — three contradictions above all sit on that page.
2. **Cheapest test of the reel's claim:** Starter $19 for one month, hand-run on web only: 2× 45s 480p drafts + 1× 1080p Kling 4.5 + Happy Wan free gen(s), using 2D panel stills as start/end frames. Do it before Dec 21 if launch credit rates still apply to extra attempts.
3. **Consistency test design:** same character still (Soul/Elements-generated) as start frame across 3 Kling 4.5 gens vs Happy Wan References mode vs Kling 4.0 References — measure drift before committing a show pipeline to 4.5.
4. **If agent automation is wanted** (Astra directing), price it at full credit rates via MCP/CLI/Supercomputer — free gens will not apply; compare Kling-native Pro and Higgsfield API per-second billing for volume.
5. **Rights hygiene:** generate publishable finals on a paid plan (no visible watermark); assume uploads can train Higgsfield models unless Enterprise/API opt-out — keep unreleased character sheets off consumer plans if that matters.
