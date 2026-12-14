# M Spawn in this repo

This repo builds itself the M Spawn way. Every agent working here follows these rules. The full method is in Bannon-game `m-spawn/SPAWN_METHOD.md`; the builders it draws on are in Bannon-game `m-spawn/vendor/`.

1. **Main is the live build.** Every change lands on main the same turn and runs. Nothing is left on a branch, in a PR or on an agent's computer.
2. **One system per change.** Build, test and land one system, then the next.
3. **Still-works list first.** Before landing, run `bash .mspawn/scripts/still_works.sh`. Every line in `.mspawn/still_works.txt` must still pass. Add a line for each thing that starts working.
4. **Check assets at the door.** Run `python3 .mspawn/scripts/check_assets.py` on new models. A character without a skeleton is refused there, not at runtime.
5. **Test in the real thing, with the hard case,** and report numbers and a screenshot or clip from the running build.
6. **Small files, one per thing.** One file per system or object, so one change can't break the others.
7. **Shared state in one place, randomness seeded.**
8. **Say the plan in one line, do it, say what's next.**
9. **Log the owner's words verbatim** in the repo's dev log or handoff, with secrets, emails and sign-in details left out.
10. **Add, don't replace.** Originals stay; new work goes beside them.

Settings for this repo are in `.mspawn/mspawn.json`.
