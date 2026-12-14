#!/usr/bin/env bash
# M Spawn "still works" list: run every check in .mspawn/still_works.txt
# (one shell command per line, # for comments) and stop the change from
# landing if any of them fails. Run from the repo root.
set -u
LIST="${1:-.mspawn/still_works.txt}"
fails=0
while IFS= read -r cmd || [ -n "$cmd" ]; do
  case "$cmd" in ''|'#'*) continue;; esac
  if bash -c "$cmd" >/tmp/mspawn_check.log 2>&1; then
    echo "STILL WORKS: $cmd"
  else
    echo "BROKE: $cmd"; tail -5 /tmp/mspawn_check.log; fails=$((fails+1))
  fi
done < "$LIST"
echo "M SPAWN STILL-WORKS DONE failures=$fails"
exit $fails
