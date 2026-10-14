#!/usr/bin/env python3
"""Index a repo's OWN media (models, clips, stages, audio, video) into a shared-catalog fragment.

Works on any git checkout, including blobless/sparse ones (reads `git ls-tree -r -l`, never needs the blobs):
  tools/build_repo_index.py /path/to/checkout --repo Brutal-Fist [--ref HEAD] [--out catalog/repo_index/Brutal-Fist.json]
Output = {repo, ref, commit, default_license, assets:[{path,type,name,tags,bytes,git_blob_sha1,sha256,license,protected}]}
- sha256 is "UNKNOWN" unless --hash and the blob is present locally (UNKNOWN is never PASS: verify before claiming).
- protected=True for canonical roster/motion paths (public/models, public/motion, canon/roster dirs): read-only for the pipeline.
- License: repo-original media = "PROPRIETARY-TRIPPEDD"; paths that look third-party = "UNKNOWN-third-party (verify)".
build_catalog.py merges every catalog/repo_index/*.json into catalog.json/.sqlite (root "repo:<name>").
"""
import argparse, hashlib, json, os, re, subprocess, sys, time

SKIP = re.compile(r'(^|/)(node_modules|\.git|vendor|dist|build|\.next|out|coverage|library|renders|__pycache__|\.venv|Library|Temp)(/|$)')
MODEL = ('.glb', '.gltf', '.vrm', '.fbx', '.obj', '.blend', '.usdz', '.usd', '.dae')
AUDIO = ('.wav', '.ogg', '.mp3', '.flac', '.m4a', '.aac', '.opus')
VIDEO = ('.mp4', '.webm', '.mov', '.mkv')
HDRI = ('.hdr', '.exr')
THIRD = re.compile(r'(mixamo|kenney|quaternius|polyhaven|poly_haven|kaykit|sketchfab|cc0|ambientcg|opengameart|oga_|freesound|mesh2motion|ual\d|readyplayer|rpm_|three/examples|xbot|ybot|soldier\.glb|robotexpressive)', re.I)
CANON = re.compile(r'(^|/)(public/models|public/motion|canon|canonical|roster)(/|$)', re.I)

def classify(p):
    lp = p.lower(); ext = os.path.splitext(lp)[1]
    if ext in MODEL:
        if re.search(r'(anim|motion|mocap|clips?)(/|_|\b)', lp) and ext in ('.fbx', '.glb', '.gltf'): return 'motion' if re.search(r'(anim|motion|mocap)', lp) else 'model'
        if re.search(r'(stage|arena|environment|level|world|scene|set|ring|venue|map)s?(/|_|\b)', lp): return 'stage'
        if re.search(r'(prop|weapon|item|pickup)s?(/|_|\b)', lp): return 'prop'
        if re.search(r'(character|model|roster|avatar|fighter|wrestler|hero|npc|cast|actor)s?(/|_|\b)', lp): return 'character'
        return 'model'
    if ext == '.bvh': return 'motion'
    if ext == '.json' and re.search(r'(^|/)(motion|baked|clips|anims?)(/)', lp): return 'motion'
    if ext in AUDIO: return 'music' if re.search(r'(music|bgm|theme|soundtrack|song|track)', lp) else 'sfx'
    if ext in VIDEO: return 'video'
    if ext in HDRI: return 'hdri'
    return None

def words(s):
    return {w for w in re.split(r'[^a-z0-9]+', s.lower()) if len(w) > 1 and not w.isdigit()}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('checkout'); ap.add_argument('--repo'); ap.add_argument('--ref', default='HEAD'); ap.add_argument('--out')
    ap.add_argument('--github', help='owner/repo: read the tree from the GitHub API (auto for partial clones)')
    ap.add_argument('--hash', action='store_true', help='sha256 blobs that are present in the working tree')
    ap.add_argument('--max-json-motion', type=int, default=4000)
    a = ap.parse_args()
    co = os.path.abspath(a.checkout); repo = a.repo or os.path.basename(co.rstrip('/'))
    commit = subprocess.run(['git', '-C', co, 'rev-parse', a.ref], capture_output=True, text=True, check=True).stdout.strip()
    promisor = subprocess.run(['git', '-C', co, 'config', '--get', 'remote.origin.promisor'], capture_output=True, text=True).stdout.strip() == 'true'
    if promisor or a.github:
        # partial clone: `ls-tree -l` would lazily download every missing blob just to size it -> ask GitHub for the tree instead
        gh = a.github
        if not gh:
            url = subprocess.run(['git', '-C', co, 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout.strip()
            m = re.search(r'github\.com[:/]([^/]+/[^/]+?)(\.git)?$', url); gh = m.group(1) if m else None
        if not gh: sys.exit('partial clone without a GitHub remote: pass --github owner/repo')
        tr = json.loads(subprocess.run(['gh', 'api', f'repos/{gh}/git/trees/{commit}?recursive=1'], capture_output=True, text=True, check=True).stdout)
        if tr.get('truncated'): print('WARNING: GitHub tree truncated; index is partial', file=sys.stderr)
        ls = '\n'.join(f"{e['mode']} {e['type']} {e['sha']} {e.get('size', '-')}\t{e['path']}" for e in tr['tree'] if e['type'] == 'blob')
    else:
        ls = subprocess.run(['git', '-C', co, 'ls-tree', '-r', '-l', '--full-tree', a.ref], capture_output=True, text=True, check=True).stdout
    attrs = ''
    try: attrs = subprocess.run(['git', '-C', co, 'show', f'{a.ref}:.gitattributes'], capture_output=True, text=True, timeout=60).stdout
    except Exception: pass
    lfs = [l.split()[0] for l in attrs.splitlines() if 'filter=lfs' in l]
    assets = []; nmotion_json = 0
    for line in ls.splitlines():
        meta, path = line.split('\t', 1)
        mode, kind, sha1, size = meta.split()
        if kind != 'blob' or SKIP.search(path): continue
        t = classify(path)
        if not t: continue
        if t == 'motion' and path.lower().endswith('.json'):
            nmotion_json += 1
            if nmotion_json > a.max_json_motion: continue
        size = int(size) if size != '-' else None
        lp = path.lower()
        lfs_ptr = bool(size is not None and size < 200 and os.path.splitext(lp)[1] in MODEL + AUDIO + VIDEO + HDRI)
        third = bool(THIRD.search(path))
        e = {'path': path, 'type': t, 'name': os.path.splitext(os.path.basename(path))[0], 'bytes': size, 'git_blob_sha1': sha1,
             'sha256': 'UNKNOWN', 'license': 'UNKNOWN-third-party (verify)' if third else 'PROPRIETARY-TRIPPEDD',
             'protected': bool(CANON.search(path)), 'tags': sorted(words(os.path.dirname(path)) | {t}),
             'metrics': {'git_blob_sha1': sha1}}
        if lfs_ptr: e['lfs_pointer'] = True; e['tags'].append('lfs')
        if a.hash:
            fp = os.path.join(co, path)
            if os.path.isfile(fp) and (size is None or os.path.getsize(fp) == size):
                h = hashlib.sha256()
                with open(fp, 'rb') as f:
                    for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
                e['sha256'] = h.hexdigest()
        assets.append(e)
    counts = {}
    for e in assets: counts[e['type']] = counts.get(e['type'], 0) + 1
    out = {'repo': repo, 'ref': a.ref, 'commit': commit, 'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
           'default_license': 'PROPRIETARY-TRIPPEDD', 'counts_by_type': counts, 'lfs_patterns': lfs,
           'note': 'repo-original media contributed to the shared TRIPPEDD-Animation-Studio index; sha256 UNKNOWN until verified', 'assets': assets}
    dst = a.out or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'catalog', 'repo_index', f'{repo}.json')
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    json.dump(out, open(dst, 'w'), indent=1)
    print(f'{repo}@{commit[:10]}: {len(assets)} assets {counts} -> {dst}')

if __name__ == '__main__':
    main()
