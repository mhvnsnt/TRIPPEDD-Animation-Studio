#!/usr/bin/env python3
"""Build catalog/catalog.json + catalog/catalog.sqlite: one row per usable asset.

Sources indexed:
  library   - everything fetched by fetch_assets.py (library/**/asset.json)
  box       - assets already staged on the studio box (oss-anim-staging, intro-movie donors,
              canon roster, baked motion). Indexed in place, never copied.
  repo:<n>  - contributions from consumer repos (tools/studio-pipeline/repo_assets.json)
Every row: id, root, path, type, name, tags, license, attribution, source, source_url,
sha256, bytes, metrics (tris / duration / resolution / clips / bones), protected.

Usage: build_catalog.py [--no-hash] [--repo-index path/to/repo_assets.json ...] [--box-root /workspace]
"""
import argparse, glob, hashlib, json, os, re, sqlite3, struct, subprocess, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get('STUDIO_LIBRARY', os.path.join(HERE, 'library'))
ROWS = []; SEEN = set(); HASH = True; HASH_CACHE = {}

MODEL_EXT = ('.glb', '.gltf'); TEX_EXT = ('.jpg', '.jpeg', '.png'); AUD_EXT = ('.wav', '.ogg', '.mp3', '.flac')

def sha_file(p):
    if not HASH or os.path.isdir(p): return None
    st = os.stat(p); k = (p, st.st_size, int(st.st_mtime))
    if k in HASH_CACHE: return HASH_CACHE[k]
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    HASH_CACHE[k] = h.hexdigest(); return HASH_CACHE[k]

def gltf_json(p):
    try:
        if p.endswith('.glb'):
            with open(p, 'rb') as f:
                hd = f.read(20)
                if hd[:4] != b'glTF': return None
                n = struct.unpack('<I', hd[12:16])[0]; return json.loads(f.read(n))
        return json.load(open(p))
    except Exception:
        return None

def gltf_metrics(p):
    j = gltf_json(p)
    if not j: return {}
    acc = j.get('accessors', []); tris = 0
    for m in j.get('meshes', []):
        for pr in m.get('primitives', []):
            if 'indices' in pr and pr['indices'] < len(acc): tris += acc[pr['indices']]['count'] // 3
            elif 'POSITION' in pr.get('attributes', {}): tris += acc[pr['attributes']['POSITION']]['count'] // 3
    anims = []
    for a in j.get('animations', []):
        d = 0
        for s in a.get('samplers', []):
            mx = acc[s['input']].get('max') if s['input'] < len(acc) else None
            if mx: d = max(d, mx[0])
        anims.append({'name': a.get('name'), 'duration_s': round(d, 3)})
    joints = len(j['skins'][0]['joints']) if j.get('skins') else 0
    bones = [j['nodes'][i].get('name', '') for i in j['skins'][0]['joints']] if j.get('skins') else []
    rig = 'mixamo' if any(b.startswith('mixamorig') for b in bones) else ('ue-mannequin' if 'pelvis' in bones else ('kaykit' if 'hips' in bones else ('generic' if bones else None)))
    return {k: v for k, v in {'tris': tris, 'meshes': len(j.get('meshes', [])), 'materials': len(j.get('materials', [])),
            'skinned': bool(j.get('skins')), 'joints': joints, 'rig': rig, 'clips': anims[:400], 'n_clips': len(anims)}.items() if v not in (None, [], 0, False) or k in ('tris',)}

def img_res(p):
    try:
        with open(p, 'rb') as f: h = f.read(32)
        if h[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', h[16:24])
        from PIL import Image
        with Image.open(p) as im: return im.size
    except Exception:
        return None

def hdr_res(p):
    try:
        with open(p, 'rb') as f:
            for _ in range(20):
                l = f.readline().decode('latin1')
                m = re.match(r'-Y (\d+) \+X (\d+)', l)
                if m: return int(m.group(2)), int(m.group(1))
    except Exception: pass
    return None

def audio_dur(p):
    try:
        o = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], timeout=20)
        return round(float(o.strip()), 3)
    except Exception: return None

def bvh_info(p):
    try:
        with open(p, 'r', errors='ignore') as f: s = f.read(400000)
        fr = re.search(r'Frames:\s*(\d+)', s); ft = re.search(r'Frame Time:\s*([\d.]+)', s)
        joints = len(re.findall(r'\b(JOINT|ROOT)\b', s.split('MOTION')[0]))
        if fr and ft: return {'frames': int(fr.group(1)), 'fps': round(1 / float(ft.group(1)), 2), 'duration_s': round(int(fr.group(1)) * float(ft.group(1)), 3), 'joints': joints}
    except Exception: pass
    return {}

def words(*xs):
    t = set()
    for x in xs:
        for w in re.split(r'[^A-Za-z0-9]+', str(x).lower()):
            if len(w) > 1 and not w.isdigit(): t.add(w)
    return t

def add(root, path, typ, base, extra_tags=(), name=None, metrics=None, absolute=None, protected=False):
    ap = absolute or path
    key = (root, path)
    if key in SEEN or not os.path.exists(ap): return
    SEEN.add(key)
    nm = name or os.path.splitext(os.path.basename(path))[0]
    tags = sorted((set(base.get('tags', [])) | set(extra_tags) | words(nm)) - {'glb', 'gltf', 'png', 'jpg'})
    st = os.stat(ap)
    if metrics is None:
        lp = ap.lower()
        if lp.endswith(MODEL_EXT): metrics = gltf_metrics(ap)
        elif lp.endswith('.hdr') or lp.endswith('.exr'): r = hdr_res(ap); metrics = {'resolution': list(r)} if r else {}
        elif lp.endswith(TEX_EXT): r = img_res(ap); metrics = {'resolution': list(r)} if r else {}
        elif lp.endswith(AUD_EXT): metrics = {'duration_s': audio_dur(ap)}
        elif lp.endswith('.bvh'): metrics = bvh_info(ap)
        else: metrics = {}
    if typ == 'model' and metrics.get('skinned'): typ = 'character' if base.get('group') == 'characters' or 'character' in tags else 'rigged-model'
    if typ in ('model', 'character', 'rigged-model') and metrics.get('n_clips', 0) and not metrics.get('tris'): typ = 'clip-pack'
    ROWS.append({'id': f'{root}:{path}', 'root': root, 'path': path, 'type': typ, 'name': nm, 'tags': tags,
                 'license': base.get('license', 'UNKNOWN'), 'attribution': base.get('attribution'), 'source': base.get('source'),
                 'source_url': base.get('source_url'), 'pack': base.get('pack'), 'sha256': sha_file(ap), 'bytes': st.st_size,
                 'metrics': metrics, 'protected': protected})

def typ_for(p, kind, group):
    lp = p.lower()
    if lp.endswith(MODEL_EXT): return 'model'
    if lp.endswith(('.hdr', '.exr')): return 'hdri'
    if lp.endswith(AUD_EXT): return 'music' if 'music' in group else 'sfx'
    if lp.endswith(('.ttf', '.otf')): return 'font'
    if lp.endswith('.bvh'): return 'mocap'
    if lp.endswith(TEX_EXT):
        if group.startswith('vfx'): return 'vfx-sprite'
        if group.startswith('ui'): return 'ui-sprite'
        return None
    return None

# ---------------------------------------------------------------- library (fetched)
def index_library():
    for aj in glob.glob(os.path.join(LIB, '**', 'asset.json'), recursive=True):
        m = json.load(open(aj)); d = os.path.dirname(aj); group = m.get('group', '')
        base = {k: m.get(k) for k in ('license', 'attribution', 'source', 'source_url', 'tags', 'group')}
        base['pack'] = f"{m['source']}:{m['asset_id']}"
        if m.get('kind') == 'texture':  # one row per PBR set
            files = [f['path'] for f in m.get('files', [])]
            diff = next((f for f in files if re.search(r'(_diff_|_Color\.|basecolor|albedo)', f, re.I)), files[0] if files else None)
            if diff:
                ap = os.path.join(LIB, diff); r = img_res(ap)
                add('library', os.path.relpath(d, LIB), 'texture-set', base, name=m.get('name') or m['asset_id'], absolute=d,
                    metrics={'resolution': list(r) if r else None, 'maps': [os.path.basename(f) for f in files]})
                ROWS[-1]['sha256'] = sha_file(ap); ROWS[-1]['bytes'] = sum(f['bytes'] for f in m['files'])
            continue
        pref = 'GLB format/' if any('GLB format/' in f['path'] for f in m.get('files', [])) else None
        for f in m.get('files', []):
            p = f['path']
            if pref and '/GLTF format/' in p: continue  # GLB twin exists
            t = typ_for(p, m.get('kind'), group)
            if t: add('library', p, t, base, extra_tags=[m['asset_id']], absolute=os.path.join(LIB, p))
        if m.get('kind') == 'hdri': pass

# ---------------------------------------------------------------- box-local existing assets
def index_box(W):
    st = f'{W}/oss-anim-staging'
    if os.path.exists(f'{st}/MANIFEST.json'):
        M = json.load(open(f'{st}/MANIFEST.json'))
        lic = {'quaternius-ual-1': 'CC0-1.0', 'quaternius-ual-2': 'CC0-1.0', 'kaykit-character-animations': 'CC0-1.0', 'kaykit-adventurers': 'CC0-1.0',
               'mesh2motion': 'CC0-1.0', 'cmu-mocap-bvh': 'CMU-free-use', 'cmu-segments': 'CMU-free-use'}
        for f in sorted({c['file'] for c in M.get('clips', [])}):
            src = f.split('/')[0]
            add('box', f'oss-anim-staging/{f}', 'clip-pack', {'license': lic.get(src, 'UNKNOWN'), 'source': src, 'source_url': M['sources'].get(src, {}).get('source_url'), 'tags': ['mocap', 'animation', src]}, absolute=f'{st}/{f}')
    CMU = {'license': 'CMU-free-use', 'source': 'cmu-mocap', 'source_url': 'http://mocap.cs.cmu.edu/', 'tags': ['mocap', 'cmu', 'bvh'],
           'attribution': 'The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.'}
    for p in glob.glob(f'{st}/cmu-mocap-bvh*/**/*.bvh', recursive=True) + glob.glob(f'{st}/cmu-segments/**/*.bvh', recursive=True):
        add('box', os.path.relpath(p, W), 'mocap', CMU, absolute=p)
    S100 = {'license': 'CC-BY-4.0', 'source': '100style', 'source_url': 'https://zenodo.org/records/8127870', 'tags': ['mocap', '100style', 'locomotion', 'style'],
            'attribution': 'The 100STYLE Dataset - Ian Mason, Sebastian Starke, Taku Komura (2022), CC BY 4.0'}
    for p in glob.glob(f'{st}/100style/**/*.bvh', recursive=True):
        add('box', os.path.relpath(p, W), 'mocap', S100, extra_tags=[p.split('/')[-2]], absolute=p)
    ACC = {'license': 'CC-BY-3.0', 'source': 'accad', 'source_url': 'https://accad.osu.edu/research/motion-lab/mocap-system-and-data', 'tags': ['mocap', 'accad'],
           'attribution': 'Open Motion Project by ACCAD/The Ohio State University, CC BY 3.0'}
    for p in glob.glob(f'{st}/accad-open-motion/**/*.bvh', recursive=True):
        add('box', os.path.relpath(p, W), 'mocap', ACC, extra_tags=[p.split('/')[-2]], absolute=p)
    for p in glob.glob(f'{st}/kaykit-adventurers/extracted/**/Characters/gltf/*.glb', recursive=True) + glob.glob(f'{st}/round4/quaternius-ultimate-animated-character/**/*.glb', recursive=True) \
             + glob.glob(f'{st}/quaternius-ual-2/extracted/**/*Mannequin*.glb', recursive=True) + glob.glob(f'{st}/mesh2motion/files/**/model-*.glb', recursive=True):
        add('box', os.path.relpath(p, W), 'model', {'license': 'CC0-1.0', 'source': p.split('/')[3], 'tags': ['character', 'cc0'], 'group': 'characters'}, absolute=p)
    # round4 staged stage-assets + audio (records carry license/source/sha)
    items = f'{st}/round4/_items.jsonl'
    if os.path.exists(items):
        for l in open(items):
            r = json.loads(l); p = f"{st}/{r['path']}"
            base = {'license': r.get('license'), 'attribution': r.get('attribution'), 'source': r.get('source'), 'source_url': r.get('source_url'), 'tags': [r.get('stage') or '', r.get('category') or '', r.get('asset_id') or '']}
            if p.endswith('.zip'):
                ex = os.path.join(os.path.dirname(p), 'extracted')
                for q in glob.glob(f'{ex}/**/*', recursive=True):
                    if '/FBX' in q or '/OBJ' in q: continue
                    t = typ_for(q, '', 'audio/sfx' if r.get('category') == 'audio' else 'env')
                    if t in ('model', 'sfx', 'music', 'font'): add('box', os.path.relpath(q, W), t, base, absolute=q)
            else:
                t = typ_for(p, '', 'audio/music' if 'music' in r['path'] else 'env')
                if t: add('box', os.path.relpath(p, W), t, base, absolute=p)
                elif r.get('asset_type') == 'tex' or r.get('role', '').startswith('PBR'):
                    pass
    for p in glob.glob(f'{st}/stage-assets/*/polyhaven/*/*'):
        if os.path.isdir(p):
            kind = p.split('/')[-2]; fs = os.listdir(p)
            base = {'license': 'CC0-1.0', 'source': 'polyhaven', 'source_url': f'https://polyhaven.com/a/{os.path.basename(p)}', 'tags': [p.split('/')[-4], 'polyhaven']}
            if kind == 'hdri':
                for f in fs:
                    if f.endswith('.hdr'): add('box', os.path.relpath(os.path.join(p, f), W), 'hdri', base, absolute=os.path.join(p, f))
            elif kind == 'model':
                for f in fs:
                    if f.endswith(MODEL_EXT): add('box', os.path.relpath(os.path.join(p, f), W), 'model', base, absolute=os.path.join(p, f))
            elif kind == 'tex':
                add('box', os.path.relpath(p, W), 'texture-set', base, name=os.path.basename(p), absolute=p, metrics={'maps': fs})
    for p in glob.glob(f'{st}/stage-assets/*/ambientcg/*'):
        if os.path.isdir(p):
            add('box', os.path.relpath(p, W), 'texture-set', {'license': 'CC0-1.0', 'source': 'ambientcg', 'source_url': f'https://ambientcg.com/view?id={os.path.basename(p)}', 'tags': [p.split('/')[-3], 'pbr']}, name=os.path.basename(p), absolute=p, metrics={})
    for p in glob.glob(f'{st}/audio/**/*', recursive=True):
        t = typ_for(p, '', 'audio/music' if '/music/' in p else 'audio/sfx')
        if t in ('sfx', 'music'):
            lic = 'CC-BY-4.0' if '/incompetech/' in p else 'CC0-1.0'
            add('box', os.path.relpath(p, W), t, {'license': lic, 'source': p.split('/')[5] if len(p.split('/')) > 5 else 'audio',
                'attribution': (f'"{os.path.basename(p)[:-4].replace("_", " ")}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0' if '/incompetech/' in p else None),
                'tags': p.split('/')[4:7]}, absolute=p)
    # intro-movie Poly Haven donors (manifest.json carries license)
    dm = f'{W}/intro-movie/arenas/_donor/polyhaven/manifest.json'
    if os.path.exists(dm):
        for aid, r in json.load(open(dm)).items():
            for f in r.get('files', []):
                p = f'{W}/intro-movie/arenas/_donor/polyhaven/{f}'
                t = {'hdri': 'hdri', 'model': 'model'}.get(r['kind'])
                base = {'license': 'CC0-1.0', 'source': 'polyhaven', 'source_url': r.get('page'), 'tags': ['polyhaven', 'intro-movie-donor']}
                if t: add('box', os.path.relpath(p, W), t, base, absolute=p)
                elif r['kind'] == 'tex' and f is r['files'][0]:
                    add('box', os.path.relpath(os.path.dirname(p), W), 'texture-set', base, name=aid, absolute=os.path.dirname(p), metrics={'maps': [os.path.basename(x) for x in r['files']]})
    for p in glob.glob(f'{W}/intro-movie/arenas/glb/*.glb'):
        add('box', os.path.relpath(p, W), 'set', {'license': 'Owner-original (TRIPPEDD) + CC0 donors', 'source': 'intro-movie', 'tags': ['set', 'brutal-fist', 'arena']}, absolute=p)
    # canonical roster (protected, read-only) + baked game motion
    R = f'{W}/vten-main-audit/public'
    for p in glob.glob(f'{R}/models/*.glb'):
        add('box', os.path.relpath(p, W), 'model', {'license': 'Owner-original (TRIPPEDD Production Studios / mhvnsnt) - all rights reserved', 'source': 'brutalfistgrokversionten',
            'tags': ['roster', 'brutal-fist', 'canon', 'character'], 'group': 'characters'}, absolute=p, protected=True)
    for p in glob.glob(f'{R}/motion/baked/*.json'):
        try:
            with open(p) as f: h = f.read(300)
            dur = re.search(r'"dur":([\d.]+)', h); bank = re.search(r'"bank":"([^"]+)"', h); sem = re.search(r'"semantic":"([^"]+)"', h)
        except Exception: dur = bank = sem = None
        add('box', os.path.relpath(p, W), 'clip-baked', {'license': 'Owner-granted game motion bank (brutalfistgrokversionten)', 'source': 'brutalfistgrokversionten',
            'tags': ['baked', 'mixamo-rig', 'game-motion'] + ([bank.group(1)] if bank else []) + ([sem.group(1)] if sem else [])}, absolute=p, protected=True,
            metrics={'duration_s': float(dur.group(1)) if dur else None, 'rig': 'mixamo', 'format': 'bf-baked-json'})

def index_repo(path):
    d = json.load(open(path)); repo = d['repo']
    for a in d.get('assets', []):
        ROWS.append({'id': f'repo:{repo}:{a["path"]}', 'root': f'repo:{repo}', 'path': a['path'], 'type': a.get('type', 'model'), 'name': a.get('name') or os.path.basename(a['path']),
                     'tags': sorted(set(a.get('tags', [])) | words(a.get('name', a['path'])) | {repo.lower()}), 'license': a.get('license', d.get('default_license', 'UNKNOWN')),
                     'attribution': a.get('attribution'), 'source': repo, 'source_url': f'https://github.com/mhvnsnt/{repo}/blob/{d.get("commit") or d.get("ref", "main")}/{a["path"]}',
                     'pack': repo, 'sha256': a.get('sha256'), 'bytes': a.get('bytes'), 'metrics': dict(a.get('metrics', {}), commit=d.get('commit')), 'protected': a.get('protected', True)})

def write():
    out = os.path.join(HERE, 'catalog')
    counts = {}
    for r in ROWS: counts[r['type']] = counts.get(r['type'], 0) + 1
    lic = {}
    for r in ROWS: lic[r['license']] = lic.get(r['license'], 0) + 1
    meta = {'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'n_assets': len(ROWS), 'counts_by_type': dict(sorted(counts.items())),
            'counts_by_license': dict(sorted(lic.items(), key=lambda kv: -kv[1])), 'roots': {'library': 'library/ (fetch_assets.py)', 'box': '$STUDIO_BOX_ROOT (default /workspace) - studio box only',
            'repo:<name>': 'consumer repo checkout (tools/studio-pipeline/repo_assets.json)'}}
    json.dump({'meta': meta, 'assets': ROWS}, open(os.path.join(out, 'catalog.json'), 'w'), separators=(',', ':'))
    db = os.path.join(out, 'catalog.sqlite')
    if os.path.exists(db): os.remove(db)
    c = sqlite3.connect(db)
    c.execute('CREATE TABLE assets (id TEXT PRIMARY KEY, root TEXT, path TEXT, type TEXT, name TEXT, tags TEXT, license TEXT, attribution TEXT, source TEXT, source_url TEXT, pack TEXT, sha256 TEXT, bytes INTEGER, metrics TEXT, protected INTEGER)')
    c.executemany('INSERT OR REPLACE INTO assets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', [(r['id'], r['root'], r['path'], r['type'], r['name'], ' ' + ' '.join(r['tags']) + ' ', r['license'], r['attribution'],
                  r['source'], r['source_url'], r['pack'], r['sha256'], r['bytes'], json.dumps(r['metrics']), int(r['protected'])) for r in ROWS])
    c.execute('CREATE INDEX i_type ON assets(type)'); c.execute('CREATE INDEX i_lic ON assets(license)')
    try:
        c.execute("CREATE VIRTUAL TABLE fts USING fts5(id UNINDEXED, name, tags, path)")
        c.execute('INSERT INTO fts SELECT id, name, tags, path FROM assets')
    except sqlite3.OperationalError:
        pass
    c.execute('CREATE TABLE meta (k TEXT, v TEXT)'); c.execute('INSERT INTO meta VALUES (?,?)', ('meta', json.dumps(meta)))
    c.commit(); c.close()
    print(json.dumps(meta, indent=1))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--no-hash', action='store_true'); ap.add_argument('--repo-index', action='append', default=[])
    ap.add_argument('--box-root', default=os.environ.get('STUDIO_BOX_ROOT', '/workspace')); ap.add_argument('--no-box', action='store_true')
    a = ap.parse_args(); HASH = not a.no_hash
    hc = os.path.join(HERE, 'catalog', '.hash_cache.json')
    if os.path.exists(hc): HASH_CACHE = {tuple(json.loads(k)): v for k, v in json.load(open(hc)).items()}
    index_library()
    if not a.no_box and os.path.isdir(a.box_root): index_box(a.box_root)
    for ri in a.repo_index + glob.glob(os.path.join(HERE, 'catalog', 'repo_index', '*.json')): index_repo(ri)
    json.dump({json.dumps(list(k)): v for k, v in HASH_CACHE.items()}, open(hc, 'w'))
    write()
