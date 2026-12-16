# Cape Jones Ep1 (2D) — Free / already-paid drafting alternatives to Higgsfield credits

**Date checked:** 2026-12-16. **Status:** research only. No generation, no uploads, no signups, no credit spend by this agent. Higgsfield credits remain on HOLD; everything (script, model sheets, start/end frames, prompts) must be ready and shown to the user before any spend anywhere (user, 2026-12-16).

**Update incorporated 2026-12-16:** the user already pays for **Google AI Pro**, so **Google Flow / Veo is the PRIMARY draft route**, not a free-tier curiosity. Everything else below is a backup / cross-check. His standing method applies: locked model sheets, storyboard start/end frames, image-to-video, one action per short shot, style-bible consistency, draft/select, Grease Pencil cleanup, edit + sound — never one-prompt text-to-video as a finished shot, and no AI slop.

**How to read this:** "Verified" = read on the vendor's own page or multiple dated Dec-2026 reads of it. "Unverified" = single secondary source, conflicting sources, or not published — do not plan credits around it until the parent's live browser check confirms it on the actual account.

---

## 1. PRIMARY: Google Flow on Google AI Pro

### Credit allowance (verified, official)
- **50 Flow credits/day for every account, with or without a subscription; unused daily credits do not roll over.** Daily refresh is triggered by the first generation of the day.
- **Google AI Pro adds an extra 1,000 Flow credits/month**, refreshing at the start of the billing cycle; unused monthly credits do not roll over. Pro US list price $19.99/mo (already paid by the user — no new spend).
- Pro also unlocks: Omni clips up to 15s (free caps at 10s), Omni Extend, upscaling to 1080p, AI-credit top-ups (do not buy — hold), and no peak-hour generation block (non-subscribers can be blocked ~14:00–17:00 UTC).
- Source: Google's own credits page, crawled 2026-12-16: https://support.google.com/flow/answer/16526234 — corroborated by dated reads 2026-12-11/12/15: https://aitube.app/blog/is-google-flow-free , https://aliteq.com/google-flow-pricing , https://www.saastrials.com/guides/veo-3-free

### ⚠️ The catch: Veo 3.1 Fast and Quality are GONE from Flow
This is the single most important correction to older guides. **On 2026-12-05 Google retired Veo 3.1 Fast, Veo 3.1 Quality and Omni Flash 1.1 from Flow.** The current Flow credits page lists only two video models: **Veo 3.1 Lite** and **Gemini Omni Flash 1.2**. Fast/Quality still exist on Google Cloud / third parties, but **not** spendable with Flow credits.
- Historical Flow costs (pre-2026-12-05, no longer available): Fast 20 credits/clip (10 Ultra), Quality 100 credits/8s clip. Do not budget for these in Flow.
- Sources: https://support.google.com/flow/answer/16526234 (current tables show Lite + Omni only); retirement reported from Google's page read 2026-11-29, re-checked 2026-12-11: https://aitube.app/blog/is-google-flow-free ; re-read 2026-12-12: https://aliteq.com/google-flow-pricing ; re-read 2026-12-14: https://www.techdaur.com/blog/google-flow-free-veo-3-1-50-credits

### Current cost per shot on Pro (verified, official page 2026-12-16)
| Model | Shot | Credits | Notes |
|---|---|---|---|
| Veo 3.1 Lite | 4s, 6s **or 8s**, 720p | **10 flat** (5 on Ultra) | Same price any length → always draft at 8s. Native audio. |
| Omni Flash 1.2 | 5s, 360p draft | 5 (1/s) | Cheapest motion test |
| Omni Flash 1.2 | 8s, 360p draft | 8 | |
| Omni Flash 1.2 | 5s, 720p | 15 (3/s) | |
| Omni Flash 1.2 | 8s, 720p | 24 | |
| Omni Flash 1.2 | 10s, 720p | 30 | |
| Omni Flash 1.2 | 15s, 720p (Pro) | 60 (30 + 5×6) | Seconds 11–15 cost double |
| Omni upscale →1080p | ≤10s (Pro) | **0** | 1 credit/extra second over 10s. Whether this applies to Veo Lite clips or Omni only: **unverified** — check in UI. |

### What Pro actually buys for a ~10-shot episode (math)
Pool if drafting over 5 days: 1,000 monthly + 5×50 daily = **1,250 credits** (actual remaining balance is being browser-checked by the parent — this is the allowance, not the balance).
- All Veo 3.1 Lite 8s: **125 takes** = 12.5 takes per shot for 10 shots. Even at 3 takes/shot (300 credits) the episode draft uses under a quarter of one month's pool.
- All Omni 720p 8s: **52 takes** ≈ 5 takes/shot.
- Sensible mix: Omni 360p motion tests (8cr) → Lite 8s keepers (10cr) → Omni 720p only where Lite fails. **Credits are not the bottleneck on Pro; shot quality and character lock are.** That is exactly why the ready-first rule matters more than rationing.

### Frames-to-Video + Ingredients on Pro
- **Frames to Video (start frame, or start + end frame): available in Flow** — drag in "+ Add start frame" / "+ Add end frame"; Veo fills the motion between. Not reported as Pro-gated. https://www.llms.blog/posts/what-is-google-flow-ai-filmmaking-tool-explained (read 2026-11-04), https://professionalstoolkit.com/articles/google-flow-for-marketers
- **Ingredients (character/object reference images reused across clips): available** — this is Flow's character-consistency mechanism. On Veo 3.1 Lite, ingredient clips are **8 seconds only**. Up to ~3 reference images per Veo 3.1 generation (Vertex docs; Flow limit unverified). https://aitoolrush.com/reviews/google-veo (checked 2026-12-04), https://www.therundown.ai/tools/veo-3
- **Unverified:** whether start+end frames and Ingredients can be combined in one Lite/Omni generation, and Omni Flash 1.2's exact ingredient/reference limits in Flow. Parent browser check should confirm in the actual UI before the shot list is locked to a mode. Plan A per shot: start+end frames (strongest composition lock for 2D panels). Plan B: Ingredients (strongest identity lock when frames don't exist yet).

### Watermark / commercial on Pro
- **Invisible SynthID watermark on every Flow output, every plan, no opt-out** (Omni also carries C2PA Content Credentials).
- **Visible watermark: optional toggle** for US users; forced only in India / South Korea / Vietnam unless on Ultra 20x. (One old Oct-2025 community post claims Pro Veo videos carry a visible mark — superseded by multiple Nov–Dec 2026 reads of Flow help; still, confirm the toggle is off on the user's account before generating.)
- **Commercial:** Google does not claim ownership of generated content; use is governed by Google's Terms + Generative AI Prohibited Use Policy. There is **no explicit "commercial licence" grant and no free-vs-Pro distinction published** — i.e. Pro does not buy extra rights, it buys credits/features. Fine for drafting; read terms before monetised release.
- Sources: https://professionalstoolkit.com/articles/google-flow-for-marketers , https://ai.interlinkey.com/blog/google-flow-review/ (checked 2026-10-22), https://catalora.ai/tool/google-flow

### Anime/2D quality vs Kling (honest)
- Veo 3.1 **Lite is the budget tier, below Kling**: one editorial scorecard (Apr 2026, not a same-prompt test) rates Lite visual quality 6.7/10 and consistency-over-time 6.7 vs Kling 3 Standard 7.9 / 7.6; Lite wins on speed/reliability and audio/lip-sync (8.1). https://maxvideoai.com/ai-video-engines/kling-3-standard-vs-veo-3-1-lite
- No credible Dec-2026 same-prompt **2D anime** benchmark of Lite vs Kling was found — anime-specific quality is **unverified** until we run one locked hero shot. Mitigation is the user's method: strong start/end frames do the drawing; the model only in-betweens. Flat cel look survives image-to-video far better than text-to-video inventing the character.
- Omni Flash 1.2 anime quality/consistency: **unverified** (newer model, marketed on consistency + conversational editing). Worth one A/B shot against Lite (see §4).

---

## 2. Comparison table (primary + backups)

| Route | Free / included allowance | Cost per 5–10s shot | Shots/day (draft) | Start/end frames? | Character refs? | Watermark | Commercial | Anime/2D quality notes |
|---|---|---|---|---|---|---|---|---|
| **Google Flow — AI Pro (PRIMARY, already paid)** | 50/day + 1,000/mo | Lite 8s 720p = 10cr; Omni 8s = 8cr @360p / 24cr @720p | Not day-limited: ~125 Lite takes per 5-day pool | **Yes** (Frames to Video) | **Yes** (Ingredients; 8s only on Lite) | Invisible SynthID always; visible toggle off (US) | No ownership claim; terms govern; no explicit licence, same free/Pro | Lite below Kling on detail/consistency scores; audio strong; anime unverified — frame-locked I2V is the play |
| Google Flow — free (reference) | 50/day, no rollover | Lite 8s = 10cr | 5× 8s/day | Yes | Yes (8s) | Same as Pro | Same as Pro | Same models; peak-hour block possible |
| Vidu (backup: best anime consistency) | Trial + daily-login credits, **amount unpublished**; one Nov-2026 test got 20 credits once + 2 free model trials | Q4 540p: 2cr/s (Dec reads) → 5s=10cr, 8s=16cr; older Oct reads said 4cr/s on free — **conflicting, unverified** | **Not plannable** — daily amount unknown; user reports of it shrinking to ~5/day or none (unverified) | Yes (first/last frame) | **Yes — best in class**: Reference-to-Video, up to 7 refs (Q4: up to 15 + voice refs), saved My References; free cap 10 refs/month | Yes on free | No on free; paid only | Repeatedly rated strongest for anime/illustrated character consistency (9/12 clean in one test; KrASIA: anime ahead of Kling/Hailuo) |
| PixVerse (backup: plannable trickle) | 60 at signup + **30/day**, expire midnight UTC, ≤540p | V6 5s 540p w/audio ≈ **38cr** (live UI read Oct 2026); web-app per-clip cost not published | **~0.8/day** (≈1 clip/day; 2 on day one with starter) | Yes (transition mode, 5/8s) | Yes, up to 7 reference images | Yes on free | No on free; paid = PixVerse's own models only | Anime style preset; stylised/social strength; 540p + watermark = draft only |
| Krea (backup: 2 low-res drafts/day) | **100 units/day**, no rollover | ~50 units per 5s 512p LTX-2 19B clip (Krea's own estimate: ~2 clips/day) | **2/day @512p** | Start frame only on free LTX-2; start+end is on paid models (Kling/Veo/Seedance) | Reference-guided claims on model page; free-tier depth **unverified** | **Unverified** (one Krea blog says none; pricing/terms silent) | **No** on free; licence starts at Basic $9/mo | LTX-2 at 512p is a motion sketch, not Kling-comparable; LTX-2.5 pages exist on Krea but free access to 2.5 **unverified** |
| Runway (one-time benchmark only) | **125 credits once**, never refresh | Gen-4 Turbo 5cr/s → 5s=25cr; Gen-4/4.5 12cr/s → 5s=60cr (4.5 needs Standard+, free model list **unverified**) | 5× 5s Turbo total, ever | Start frame (I2V); end-frame on free **unverified** | Gen-4 Image References (≤3, @tag) to build consistent first frames | Yes, every free video | Terms don't restrict commercial use even on free — but watermark rules it out for delivery | Strong consistency workflow via References; anime via reference style; free pool too small to draft an episode |
| Wan 2.2 local ComfyUI (backup IF a GPU exists) | Unlimited (own hardware), Apache-2.0 | $0 marginal; ~3–9 min/clip on a 4090-class card (varies, unverified for our shots) | Hardware-bound, same-day batches | **Yes** (I2V first/last; FLF2V via Fun-Inpaint) | No native multi-ref; character LoRA / IP-Adapter route | None | **Yes, Apache-2.0** | Base model kept flat cartoon/anime look + character in a 6-picture test; AnimeGen-I2V fine-tune + anime LoRAs exist; ghosting/less motion on some clips |
| LTX-2.5 local (backup, heavy) | Unlimited (own hardware), gated download | $0 marginal | Hardware-bound | Yes (FLF2V template; opening + optional closing frame) | No reference mode listed; LoRA / first-frame anchoring; face drift reported | None | LTX-2.x Community License: free commercial under **$10M/yr revenue** | Native audio+video, long takes; uneven quality, faces can drift in I2V; anime cel test exists but no benchmark |

Sources for backups: PixVerse https://whathetech.net/ai-compare/tools/pixverse (checked 2026-12-12), https://honeyvid.ai/learn/pixverse-ai-free/ (facts checked 2026-12-14), https://bestaivideo.tools/tools/pixverse/ (38cr UI read, 2026-10-23) · Vidu https://catalora.ai/tool/vidu , https://bunnypick.com/tools/vidu (checked 2026-11-23), https://penchan.co/en/ai/creative/vidu-guide/ (rates as of 2026-12-10), https://adtestbench.com/tools/vidu/pricing/ · Krea https://whathetech.net/ai-compare/tools/krea (checked 2026-12-12), https://www.krea.ai/apps/image-to-video , https://novoads.ai/en/blog/krea-pricing · Runway https://whathetech.net/ai-compare/tools/runway (checked 2026-12-15), https://similarlabs.com/blog/best-free-ai-video-generators (verified 2026-12-08) · Wan https://pixelrope.com/blog/comfyui-wan-2-2 (checked 2026-12-04), https://optracloud.com/can-wan-2-2-make-2d-cartoon-videos-six-cartoon-pictures-two-setups-one-rtx-5090/ · LTX-2.5 https://vdf.ai/blog/ltx-2-5-local-comfyui/ (read 2026-11-14), https://infinitenoodle.com/en/comfyui/ltx-2-5-gguf-low-vram/ (checked 2026-12-15)

### Local-route hardware reality (checked on this machine, 2026-12-16)
- **This VM cannot run Wan or LTX:** no NVIDIA GPU (`nvidia-smi` absent), ~7 GB RAM, 57 GB free disk. Local routes require the user's own GPU PC or a rented GPU (spend — on hold).
- Wan 2.2 sizes/VRAM: TI2V-5B fp16 file 10.0 GB, fits 8 GB VRAM in ComfyUI with offloading (official script wants 24 GB); I2V/T2V-A14B fp8 14.29 GB **per expert** (two experts, 27B total), practical at 24 GB, GGUF Q4 ~9.65 GB/expert at 16 GB; official bf16 downloads ~126 GB per A14B model. Apache-2.0 throughout. https://pixelrope.com/blog/comfyui-wan-2-2 , https://www.runpod.io/articles/guides/comfyui-wan-2-2
- LTX-2.5: 22B audio+video model, official minimum **32 GB VRAM** (A100/H100 recommended), distilled bf16 transformer 42.02 GB + Gemma-4 encoder ~26 GB; INT8 transformer 21.5 GB; community GGUF from 8.46 GB makes 12–16 GB cards possible with compromises. Gated Hugging Face repo (licence click-through). https://vdf.ai/blog/ltx-2-5-local-comfyui/ , https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/

---

## 3. Days needed to draft ~10 shots, per route

Assumes 10 keeper shots; "3 takes" = realistic draft/select (30 generations). Generation time/queue not counted.

| Route | 1 take/shot (10 gens) | 3 takes/shot (30 gens) | Verdict |
|---|---|---|---|
| **Flow Pro — Lite 8s** | 100cr — **same day** (daily 50 + monthly pool) | 300cr — **same day**, <⅓ of monthly pool | ✅ Primary. Credits are a non-issue; quality lock is the work. |
| Flow Pro — Omni 720p 8s | 240cr — same day | 720cr — same day, most of monthly pool | Use selectively where Lite fails. |
| Flow free — Lite 8s | 100cr ÷ 50/day = **2 days** | 300cr = **6 days** | (Reference only — user is on Pro.) |
| Vidu free | **Unknown** — daily credit amount unpublished; signup 20cr ≈ 2× 5s clips | Unknown | Test 1–2 shots for anime consistency; cannot schedule an episode on it. |
| PixVerse free | 380cr − 60 starter = 320 ÷ 30/day ≈ **11 days** | 1,140 − 60 ÷ 30 = **36 days** | Too slow; watermarked 540p. |
| Krea free | 10 ÷ 2/day = **5 days** @512p | **15 days** @512p | Motion sketches only. |
| Runway free | Impossible: 125cr total = max 5× 5s Turbo | Impossible | One benchmark clip, not a route. |
| Wan 2.2 local | Same day **if** 16–24 GB GPU available; impossible on this VM | Same day / overnight batch | Best backup if hardware appears; zero marginal cost, Apache-2.0. |
| LTX-2.5 local | Same day **if** 24–32 GB GPU (or GGUF 16 GB); impossible on this VM | Same day | Audio included; face-drift risk on close-ups. |

---

## 4. Ranked recommendation

1. **Google Flow on the already-paid AI Pro — try this first, and only this first.** It is the only route that is simultaneously Kling-adjacent, frame-lockable (start/end), character-referenceable (Ingredients), watermark-clean on screen (SynthID invisible), and effectively unrationed for a 10-shot draft (300 credits for 3 takes/shot vs a 1,000/mo + 50/day pool). The honest caveat: since 2026-12-05 Flow's Veo is **Lite only** — Fast/Quality are gone — so per-clip fidelity will sit below Kling/Higgsfield hero renders. That is acceptable for a **draft** whose drawings come from locked start/end frames, with Grease Pencil cleanup after; finals can be re-rendered later wherever the user chooses.
   - **First test (after everything is ready and shown to the user, per the hold):** one hero shot, A/B — (a) Veo 3.1 Lite, Frames-to-Video start+end, 8s, 10cr; (b) Omni Flash 1.2, same frames/ingredients, 8s 720p, 24cr. **Total 34 credits** decides the episode's default model. Judge on: cel-look retention, line boil/morphing, character identity at cut points, mouth/eye integrity.
   - Draft cheap, keep dear: Omni 360p (8cr/8s) for motion blocking → Lite 8s (10cr) keepers → Omni 720p only for shots Lite breaks. Always 8s on Lite (flat price).
2. **Vidu — quality cross-check, not a schedule.** Best reported anime character consistency (Reference-to-Video). Spend only its free trial credits on the same hero shot to see if it visibly beats Flow; if it does, that is evidence for a future paid decision — not a reason to stall Ep1, since its free daily amount is unpublished and unplannable.
3. **Wan 2.2 local — best long-term backup if a 16–24 GB GPU is available** (user's PC or later rental): unlimited takes, Apache-2.0, first/last-frame, anime fine-tunes/LoRAs, no watermark. Blocked today by hardware (this VM has no GPU), not by quality or licence.
4. **PixVerse free** — anime preset + refs + start/end, but ~1 watermarked 540p clip/day = 11–36 days. Emergency trickle only.
5. **Krea free** — 2× 512p LTX-2 sketches/day, no commercial licence, start-frame only. Blocking only.
6. **LTX-2.5 local** — native audio is attractive, but 32 GB official VRAM, gated download, face drift, no reference mode. Revisit if hardware + a dialogue-heavy episode justify it.
7. **Runway free** — 125 one-time credits. Save for a single Gen-4 References consistency benchmark if ever needed; not a drafting route.

**Bottom line:** draft Cape Jones Ep1 in Flow Pro with frame-locked image-to-video, prove Lite-vs-Omni on one 34-credit hero-shot A/B once the package is shown and approved, and keep Vidu/Wan as the quality escape hatches. No new spend is required for the entire draft.

---

## 5. Unverified / to confirm on the live account (parent browser check)
- Actual remaining Flow credit balance + billing-cycle refresh date on the user's Pro account.
- Whether Frames (start+end) and Ingredients combine in one generation; Omni ingredient limits; whether 1080p upscale applies to Veo Lite clips.
- Visible-watermark toggle state on the user's account (expected off in US).
- Vidu free daily-login credit amount and free Q4 rate (2 vs 4 cr/s conflict).
- Krea free watermark (yes/no) and whether LTX-2.5 (vs LTX-2 19B) is actually available on Krea Free.
- Runway free-tier model list (Turbo vs Gen-4.5 access).
- Any anime-specific quality claim above — all are secondary reports until our own hero-shot A/B is judged by eye.
