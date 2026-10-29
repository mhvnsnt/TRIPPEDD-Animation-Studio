#!/usr/bin/env python3
"""Reference source-kit router - TRIPPEDD Animation Studio.

Fetches the pro-rig study sources described by manifests/*.json from their
home GitHub repos (releases + in-tree files) into a LOCAL cache, on request,
and verifies every file's size and SHA-256 against the manifest before
calling it done.

Why this exists: the source binaries are reference-only material with an
UNKNOWN license (see each manifest). They are never committed to this repo,
never fetched into the production library/, and never used in a shipped
render. This router is the only sanctioned path for pulling them down for
study: manifest -> verified local cache -> study.

Default cache: ~/.cache/trippedd-studio/reference-source-kits
(override with --out or STUDIO_REFERENCE_CACHE).

Usage:
  route_sources.py --list
  route_sources.py --route smiling-friends-fla --dry-run
  route_sources.py --route smiling-friends-fla
  route_sources.py --route frankie-puppet-fla --route gumball-s2-rigs-zip
  route_sources.py --route fosters-model-turns-001 --assemble
  route_sources.py --route gumball-leak-rar --confirm-large   # 43.5 GB
  route_sources.py --route smiling-friends-fla --verify-only

Rules enforced here (studio law, AGENTS.md + docs/NO-DATA-LOSS-RULES.md):
  - Downloads go through the authenticated `gh` CLI by release-asset ID, so
    DRAFT releases (which have no working tag URL) resolve correctly.
  - A file that already exists with the manifest's size + SHA-256 is skipped
    (idempotent). A file that exists but does NOT match is never overwritten
    or deleted - the route fails and the file is preserved for inspection.
  - Partial downloads land in <name>.part and are only renamed into place
    after size + hash verification. A stale .part is preserved, not deleted.
  - Routes totalling over 15 GB refuse to run without --confirm-large.
  - Output inside a git worktree is refused without --allow-repo-output, so
    source binaries cannot be committed by accident.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_DIR = os.path.join(HERE, "manifests")
DEFAULT_CACHE = os.environ.get(
    "STUDIO_REFERENCE_CACHE",
    os.path.expanduser("~/.cache/trippedd-studio/reference-source-kits"))
LARGE_GB = 15.0
CHUNK = 1 << 20


def load_routes():
    routes = {}
    for fn in sorted(os.listdir(MANIFEST_DIR)):
        if not fn.endswith(".json"):
            continue
        doc = json.load(open(os.path.join(MANIFEST_DIR, fn), encoding="utf-8"))
        if doc.get("schema") != "trippedd.reference-source-kit/v1":
            continue  # index.json and anything else
        for route in doc.get("routes", []):
            route["_kit"] = doc["id"]
            route["_manifest_file"] = fn
            routes[route["id"]] = route
    return routes


def route_items(route):
    """Normalise a route into [{name, bytes, sha256, kind, ...}] download items."""
    items = []
    if route["kind"] == "github_release_assets":
        for a in route["assets"]:
            items.append({"name": a["name"], "bytes": a["bytes"],
                          "sha256": a.get("sha256"), "asset_id": a["asset_id"],
                          "repo": route["repo"]})
    elif route["kind"] == "github_repo_file":
        items.append({"name": os.path.basename(route["path"]), "bytes": route["bytes"],
                      "sha256": route.get("sha256"), "path": route["path"],
                      "repo": route["repo"], "ref": route.get("ref", "main")})
    elif route["kind"] == "github_repo_files":
        for f in route["files"]:
            items.append({"name": os.path.basename(f["path"]), "bytes": f["bytes"],
                          "sha256": f.get("sha256"), "path": f["path"],
                          "repo": route["repo"], "ref": route.get("ref", "main")})
    else:
        raise ValueError("unknown route kind: " + route["kind"])
    return items


def route_total(route):
    return sum(i["bytes"] for i in route_items(route))


def hash_file(path, algos=("sha256",)):
    hs = {a: hashlib.new(a) for a in algos}
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            for h in hs.values():
                h.update(block)
    return {a: h.hexdigest() for a, h in hs.items()}


def gh_stream(endpoint, headers, out_file):
    """Stream a gh api response body to out_file. Returns subprocess exit code."""
    cmd = ["gh", "api", endpoint]
    for h in headers:
        cmd += ["-H", h]
    with open(out_file, "wb") as f:
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.PIPE)
        _, err = proc.communicate()
    if proc.returncode != 0:
        sys.stderr.write(err.decode("utf-8", "replace")[:500] + "\n")
    return proc.returncode


def inside_git_worktree(path):
    p = os.path.abspath(path)
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return True
        parent = os.path.dirname(p)
        if parent == p:
            return False
        p = parent


def verify_item(dest, item, algos=("sha256",)):
    """Return 'ok', 'missing', or a failure string for one cached file."""
    if not os.path.exists(dest):
        return "missing"
    size = os.path.getsize(dest)
    if size != item["bytes"]:
        return "SIZE MISMATCH (have %d, manifest %d)" % (size, item["bytes"])
    if item.get("sha256"):
        got = hash_file(dest, algos)["sha256"]
        if got != item["sha256"]:
            return "SHA256 MISMATCH (have %s, manifest %s)" % (got, item["sha256"])
    return "ok"


def fetch_route(route, args):
    rid = route["id"]
    items = route_items(route)
    total = sum(i["bytes"] for i in items)
    dest_dir = os.path.join(args.out, route["destination_subdir"])
    print(f"\n== {rid} (kit: {route['_kit']}, manifest: {route['_manifest_file']})")
    print(f"   {len(items)} file(s), {total:,} bytes -> {dest_dir}")

    if total / 1e9 > LARGE_GB and not args.confirm_large and not args.dry_run \
            and not args.verify_only:
        print(f"   REFUSED: route is {total / 1e9:.1f} GB (> {LARGE_GB:.0f} GB guard). "
              "Re-run with --confirm-large if you really want it.")
        return False

    if args.dry_run:
        for i in items:
            print(f"   would fetch: {i['name']} ({i['bytes']:,} B, sha256 {i.get('sha256')})")
        if route.get("assembly"):
            print(f"   assembly: {route['assembly']['output_filename']} "
                  f"({route['assembly']['assembled_bytes']:,} B)")
        return True

    os.makedirs(dest_dir, exist_ok=True)
    st = os.statvfs(dest_dir)
    free = st.f_bavail * st.f_frsize
    if free < total * 1.2 + (1 << 30) and not args.verify_only:
        print(f"   REFUSED: only {free / 1e9:.1f} GB free under {args.out}; "
              f"route needs {total / 1e9:.1f} GB plus headroom.")
        return False

    receipt = {"route": rid, "kit": route["_kit"], "manifest": route["_manifest_file"],
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "files": []}
    ok = True
    for item in items:
        dest = os.path.join(dest_dir, item["name"])
        status = verify_item(dest, item)
        if status == "ok":
            print(f"   skip (verified on disk): {item['name']}")
            receipt["files"].append({"name": item["name"], "bytes": item["bytes"],
                                     "sha256": item.get("sha256"), "status": "already-present-verified"})
            continue
        if status != "missing":
            print(f"   FAIL {item['name']}: {status}. File preserved; route aborted.")
            return False
        if args.verify_only:
            print(f"   MISSING: {item['name']} (verify-only mode, not fetching)")
            ok = False
            continue
        part = dest + ".part"
        if os.path.exists(part):
            print(f"   FAIL: partial download already exists at {part} "
                  f"({os.path.getsize(part):,} B). It is preserved; inspect/remove it manually, then re-run.")
            return False
        if "asset_id" in item:
            endpoint = f"repos/{item['repo']}/releases/assets/{item['asset_id']}"
            headers = ["Accept: application/octet-stream"]
        else:
            endpoint = (f"repos/{item['repo']}/contents/"
                        f"{urllib.parse.quote(item['path'])}?ref={item['ref']}")
            headers = ["Accept: application/vnd.github.raw"]
        print(f"   fetching: {item['name']} ({item['bytes']:,} B) ...", flush=True)
        rc = gh_stream(endpoint, headers, part)
        if rc != 0:
            print(f"   FAIL: gh api exited {rc} for {item['name']}; partial preserved at {part}")
            return False
        status = verify_item(part, item)
        if status != "ok":
            print(f"   FAIL {item['name']}: downloaded bytes do not verify ({status}). "
                  f"Partial preserved at {part}")
            return False
        os.rename(part, dest)
        entry = {"name": item["name"], "bytes": item["bytes"],
                 "sha256": item.get("sha256"), "status": "fetched-verified"}
        if route.get("expected_md5") and item["name"].endswith(".zip"):
            entry["md5"] = hash_file(dest, ("md5",))["md5"]
            entry["md5_matches_manifest"] = entry["md5"] == route["expected_md5"]
            print(f"   md5: {entry['md5']} (manifest expects {route['expected_md5']}: "
                  f"{'MATCH' if entry['md5_matches_manifest'] else 'MISMATCH'})")
            if not entry["md5_matches_manifest"]:
                ok = False
        receipt["files"].append(entry)
        print(f"   ok: {item['name']} verified (size + sha256)")

    if args.assemble and route.get("assembly") and ok and not args.verify_only:
        asm = route["assembly"]
        out_path = os.path.join(dest_dir, asm["output_filename"])
        if os.path.exists(out_path):
            print(f"   assembly already exists: {out_path} (left untouched)")
        else:
            print(f"   assembling: {asm['output_filename']} from {len(items)} part(s) ...", flush=True)
            tmp = out_path + ".part"
            if os.path.exists(tmp):
                print(f"   FAIL: stale assembly partial at {tmp}; preserved, aborting assembly.")
                return False
            with open(tmp, "wb") as out:
                for item in items:
                    with open(os.path.join(dest_dir, item["name"]), "rb") as f:
                        for block in iter(lambda: f.read(CHUNK), b""):
                            out.write(block)
            size = os.path.getsize(tmp)
            if size != asm["assembled_bytes"]:
                print(f"   FAIL: assembled size {size:,} != manifest {asm['assembled_bytes']:,}. Partial preserved at {tmp}")
                return False
            checks = {}
            if asm.get("expected_sha1"):
                checks["sha1"] = (hash_file(tmp, ("sha1",))["sha1"], asm["expected_sha1"])
            if asm.get("expected_sha256"):
                checks["sha256"] = (hash_file(tmp, ("sha256",))["sha256"], asm["expected_sha256"])
            for algo, (got, want) in checks.items():
                print(f"   assembly {algo}: {got} (expected {want}: {'MATCH' if got == want else 'MISMATCH'})")
                if got != want:
                    return False
            os.rename(tmp, out_path)
            receipt["assembly"] = {"file": asm["output_filename"], "bytes": size,
                                   "checks": {a: g for a, (g, _) in checks.items()}}
            print(f"   ok: assembly verified ({size:,} B)")

    if ok and not args.verify_only:
        with open(os.path.join(dest_dir, ".route-receipt.json"), "w") as f:
            json.dump(receipt, f, indent=1)
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list every route and exit")
    ap.add_argument("--route", action="append", default=[], help="route id (repeatable)")
    ap.add_argument("--all-required", action="store_true",
                    help="fetch every route marked required in its kit")
    ap.add_argument("--out", default=DEFAULT_CACHE, help="cache root (default: %(default)s)")
    ap.add_argument("--dry-run", action="store_true", help="print what would be fetched; fetch nothing")
    ap.add_argument("--verify-only", action="store_true",
                    help="re-verify cached files against the manifests; fetch nothing")
    ap.add_argument("--assemble", action="store_true",
                    help="for split-archive routes, concatenate the parts and verify the assembly")
    ap.add_argument("--confirm-large", action="store_true",
                    help=f"allow routes over {LARGE_GB:.0f} GB (e.g. gumball-leak-rar, 43.5 GB)")
    ap.add_argument("--allow-repo-output", action="store_true",
                    help="allow --out inside a git worktree (binaries must still never be committed)")
    args = ap.parse_args()

    routes = load_routes()
    if args.list:
        for rid, r in routes.items():
            total = route_total(r)
            print(f"{rid:26s} kit={r['_kit']:15s} {'required' if r.get('required') else 'optional':8s} "
                  f"{len(route_items(r)):3d} file(s)  {total:>13,} B  {r['destination_subdir']}")
        return 0

    wanted = list(args.route)
    if args.all_required:
        wanted += [rid for rid, r in routes.items() if r.get("required")]
    if not wanted:
        ap.print_help()
        print("\nerror: give --route, --all-required, or --list", file=sys.stderr)
        return 2
    unknown = [w for w in wanted if w not in routes]
    if unknown:
        print("error: unknown route(s): " + ", ".join(unknown), file=sys.stderr)
        print("run with --list to see route ids", file=sys.stderr)
        return 2

    if not args.dry_run and not args.verify_only and inside_git_worktree(args.out) \
            and not args.allow_repo_output:
        print(f"REFUSED: --out {args.out} is inside a git worktree. Source binaries must "
              "never land in a repo by accident. Use the default cache, or pass "
              "--allow-repo-output if you truly mean it (and never commit the files).")
        return 4

    ok = True
    for rid in dict.fromkeys(wanted):
        ok = fetch_route(routes[rid], args) and ok
    print("\nDONE" if ok else "\nFAILED - see route output above")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
