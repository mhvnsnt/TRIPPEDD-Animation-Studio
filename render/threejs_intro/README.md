# three.js quick-pass renderer (copied from /workspace/intro-movie/render)

`intro_render_src.tar.gz` is a verbatim copy of the Brutal Fist intro-movie renderer
(Vite + React-Three-Fiber + headless Chrome via playwright-core), minus `node_modules/` and
`motion_snapshot/` (baked game clips — those stay in the game repo, protected).

It ships as an archive on purpose: consumer repos vendor this repo as a submodule, and loose
`.ts/.tsx` files here would be picked up by their `tsc` / Next.js type-check.

Use it for fast look-dev / animatics in the game's own renderer; use `render_shot.py` (Blender) for hero frames.

```bash
mkdir -p /tmp/intro && tar -C /tmp/intro -xzf render/threejs_intro/intro_render_src.tar.gz
cd /tmp/intro/render && npm install
GAME_ROOT=/path/to/brutal-fist-checkout node render.mjs --shots S4 --out ./renders   # see src/shots*.ts
```

Notes
- `vite.config.mjs` aliases `@game` to `$GAME_ROOT` (the game checkout that owns the roster GLBs + baked motion).
- `src/main.tsx` `SNAP_CLIPS` points at `motion_snapshot/`; regenerate it from the game (`snap:NAME` pairs) or edit the path.
- Frames land in `renders/<SHOT>/f_00000.png`; finish them with `post/finish.py` + `post/proof.py` like any other render.
