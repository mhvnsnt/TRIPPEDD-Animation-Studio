# _reference_only - NOT for production

Sources below are useful for study / look-dev reference but are **non-commercial, no-derivatives, redistribution-restricted,
or unclear**. They are never fetched into `library/`, never indexed as production assets, and must not appear in a shipped render.

| source | license / problem | note |
|---|---|---|
| Bandai Namco Research Motion Dataset | CC BY-NC-ND 4.0 | NC + ND - reference only |
| Ubisoft LaFAN1 | CC BY-NC-ND 4.0 | NC + ND - reference only |
| SFU Motion Capture Database | non-commercial research terms | reference only |
| Truebones free BVH packs | custom EULA, redistribution unclear | verify per pack before any use |
| Motifect / misc. "free mocap" sites | unclear terms | reference only |
| AI4Animation (code + data) | CC BY-NC 4.0 | reference only |
| Mixamo | Adobe ToS: free to use in projects, **no redistribution** of raw files | can be used in a project build by the account holder; never committed / redistributed here |
| Freesound | per-sound licenses (CC0 / CC-BY / CC-BY-NC) + API key required | only CC0/CC-BY sounds may be pulled, one by one, with attribution; not automated here |
| Sonniss GDC bundles | royalty-free commercial use, **no redistribution** of the raw library | allowed in renders; never committed / mirrored |
| Sketchfab "free download" models | per-model license (many CC-BY-NC) | only CC0/CC-BY models, recorded individually |
| incompetech / Kevin MacLeod | CC-BY 4.0 (production-safe **with attribution**) | listed for clarity: attribution line in LICENSES.md |
| CN gigaleak — Smiling Friends rigs (`mhvnsnt/cn-gigaleak-cartoon-vault`) | **UNKNOWN** — no license stated in repo or release | pro-rig study only; house-style source kit: [`house-style-source-kits/smiling-friends/`](house-style-source-kits/smiling-friends/README.md) |
| CN gigaleak — Frankie Foster puppet rig (`mhvnsnt/cn-gigaleak-fosters-home`) | **UNKNOWN** — repo says "for study purposes only", no license stated | pro-rig study only; house-style source kit: [`house-style-source-kits/frankie-foster/`](house-style-source-kits/frankie-foster/README.md) |
| CN gigaleak — Gumball Flash archive (`mhvnsnt/cn-gigaleak-gumball`) | **UNKNOWN** — repo says "for study purposes only", no license stated | pro-rig study only; house-style source kit: [`house-style-source-kits/gumball/`](house-style-source-kits/gumball/README.md) |

If you add a source, add it here first, decide the license, then (only if commercial-safe) add a manifest under `manifests/sources/`.

The three CN gigaleak sources above are **not** commercial-safe and never will be added under
`manifests/sources/`. Their router manifests live with their kits in
[`house-style-source-kits/manifests/`](house-style-source-kits/manifests/) and fetch **only** into a
local cache (`~/.cache/trippedd-studio/reference-source-kits`) via
[`house-style-source-kits/route_sources.py`](house-style-source-kits/route_sources.py) — never into
`library/`, never committed, never in a shipped render.
