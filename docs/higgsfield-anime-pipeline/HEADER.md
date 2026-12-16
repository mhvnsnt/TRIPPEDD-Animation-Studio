# TRIPPEDD-Animation-Studio — studio-tooling (3D/CGI pipeline)

Copy this whole `pack/` folder into the show repo. Then replace the two
placeholders above, in this file only:

- `TRIPPEDD-Animation-Studio` — the name of the repo this pack now lives in.
- `studio-tooling (3D/CGI pipeline)` — the class of that show: `2D-only`, `3D-only`, or `2D + 3D`
  (both versions, kept separate).

Nothing else in the pack names a specific repo or show. Every other file
works as-is in any show repo.

Class reminder:

- **2D-only** — use `ROUTE_2D.md`. Generated video is a 2D-route tool.
- **3D-only** — use `ROUTE_3D.md`. Generated video is previz / reference /
  inserts only. Final shots are real 3D models and rigs.
- **2D + 3D** — use both routes, as two separate versions of the show.
  Never merge them unless the owner says to merge them.

Classification note (2026-12-16, from actual README/tree): README: 3D animation/CGI, mocap retargeting, Blender headless, GLB catalog. Generated video = previz/reference/inserts ONLY here; final real 3D rigs.
