#!/usr/bin/env python3
"""Shot spec (YAML/JSON) -> resolved spec -> Blender frames -> finished MP4 -> proof.

  render_shot.py shots/templates/demo_street_fight.yaml [--out renders/<scene>_vNNN] [--preview] [--dry-run]
                 [--engine cycles|eevee|workbench] [--samples N] [--res 960x540] [--frames 1-48 | --frames 1,48,96] [--no-post] [--validate]
--preview = workbench engine, half res, every frame (fast blocking pass).
Versioned output: renders/<scene>/v001, v002 ... (never overwrites).
See shots/SPEC.md for every field.
"""
import argparse, glob, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studio_assets import BLENDER, blender_ready, resolve, sha256

def load(p):
    if p.endswith(('.yaml', '.yml')):
        try:
            import yaml
        except ImportError:
            sys.exit('pyyaml missing: pip install pyyaml (or use the .venv from scripts/setup.sh), or write the spec as JSON')
        return yaml.safe_load(open(p))
    return json.load(open(p))

def tex_set(d):
    """directory (or diffuse file) -> {'diff','nor','rough'} maps"""
    if os.path.isfile(d): d = os.path.dirname(d)
    fs = sorted(glob.glob(os.path.join(d, '**', '*.*'), recursive=True))
    pick = lambda *ks: next((f for f in fs for k in ks if re.search(k, os.path.basename(f), re.I)), None)
    return {'diff': pick(r'_diff_', r'_Color\.', r'basecolor', r'albedo', r'diffuse'), 'nor': pick(r'_nor_gl_', r'_NormalGL\.', r'normal_gl', r'_nor_'),
            'rough': pick(r'_rough_', r'_Roughness\.', r'roughness')}

def resolve_spec(S, sd, missing=None, hashes=True):
    """missing=list -> collect unresolved refs instead of raising (used by --validate)."""
    R = json.loads(json.dumps(S)); used = []
    br = blender_ready if missing is None else (lambda p: p)
    def r(ref, kind):
        try:
            p = resolve(ref, sd)
        except FileNotFoundError as e:
            p = None
            if missing is None: raise
        if not p or not os.path.exists(p):
            if missing is None: raise FileNotFoundError(f'{kind}: {ref} -> {p}')
            missing.append({'kind': kind, 'ref': ref, 'path': p}); return p
        used.append({'kind': kind, 'ref': ref, 'path': p, 'sha256': sha256(p) if hashes and os.path.isfile(p) else None}); return p
    if R.get('hdri'): R['hdri']['path'] = r(R['hdri']['asset'], 'hdri')
    st = R.get('set') or {}
    if st.get('ground', {}).get('texture'):
        tp = r(st['ground']['texture'], 'texture-set')
        st['ground']['maps'] = tex_set(tp) if tp and os.path.exists(tp) else {}
    for p in st.get('pieces', []) + st.get('arrays', []):
        p['path'] = br(r(p['asset'], 'set-piece'))
    for c in R.get('characters', []):
        c['glb_src'] = r(c['glb'], 'character'); c['glb'] = br(c['glb_src'])
        if c.get('clip'): c['clip_src'] = r(c['clip'], 'clip'); c['clip'] = br(c['clip_src'])
    for v in R.get('vfx', []):
        if v.get('image'): v['image'] = r(v['image'], 'vfx')
        if v.get('images'): v['images'] = [r(x, 'vfx') for x in v['images']]
    a = R.get('audio', {}) or {}
    if a.get('music'): a['music']['path'] = r(a['music']['asset'], 'music')
    for s in a.get('sfx', []): s['path'] = r(s['asset'], 'sfx')
    return R, used

def next_version(base):
    os.makedirs(base, exist_ok=True); n = 1
    while os.path.exists(os.path.join(base, f'v{n:03d}')): n += 1
    return os.path.join(base, f'v{n:03d}')

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec'); ap.add_argument('--out'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--engine'); ap.add_argument('--samples', type=int); ap.add_argument('--res'); ap.add_argument('--frames'); ap.add_argument('--no-post', action='store_true')
    ap.add_argument('--threads', type=int)
    ap.add_argument('--validate', action='store_true', help='resolve every asset ref and exit (no Blender, no output dir); rc=1 if any is missing')
    a = ap.parse_args()
    S = load(a.spec); sd = os.path.dirname(os.path.abspath(a.spec))
    if a.validate:
        miss = []; R, used = resolve_spec(S, sd, missing=miss, hashes=False)
        for u in used: print('OK     ', u['kind'].ljust(12), u['path'])
        for m in miss: print('MISSING', m['kind'].ljust(12), m['ref'], '->', m['path'])
        print(f"{S.get('scene')}: {len(used)} resolved, {len(miss)} missing" + ('' if not miss else '  (run: python3 fetch_assets.py --core, or fix the refs)'))
        sys.exit(1 if miss else 0)
    if a.preview: S['engine'] = 'workbench'; S['resolution'] = [S.get('resolution', [1280, 720])[0] // 2, S.get('resolution', [1280, 720])[1] // 2]
    if a.engine: S['engine'] = a.engine
    if a.samples: S['samples'] = a.samples
    if a.res: S['resolution'] = [int(x) for x in a.res.lower().split('x')]
    if a.frames:
        if ',' in a.frames or '-' not in a.frames: S['frame_list'] = [int(x) for x in a.frames.split(',')]
        else: S['frame_range'] = [int(x) for x in a.frames.split('-')]
    if a.threads: S.setdefault('render', {})['threads'] = a.threads
    if a.dry_run: S['dry_run'] = True
    out = os.path.abspath(a.out or next_version(os.path.join(HERE, 'renders', S.get('scene', 'shot'))))
    os.makedirs(out, exist_ok=True)
    R, used = resolve_spec(S, sd)
    json.dump(R, open(os.path.join(out, 'resolved_spec.json'), 'w'), indent=1); json.dump(used, open(os.path.join(out, 'assets_used.json'), 'w'), indent=1)
    t0 = time.time()
    log = open(os.path.join(out, 'blender.log'), 'w')
    rc = subprocess.run([BLENDER, '-b', '--factory-startup', '-noaudio', '--python-exit-code', '1', '-P', os.path.join(HERE, 'render', 'blender_scene.py'), '--', os.path.join(out, 'resolved_spec.json'), out],
                        stdout=log, stderr=subprocess.STDOUT).returncode
    log.close()
    if rc: sys.exit(f'blender failed (rc={rc}); see {out}/blender.log')
    print(f'frames rendered in {time.time() - t0:.0f}s -> {out}/frames')
    if a.dry_run or a.no_post: return
    post = dict(R.get('post', {}) or {}); au = R.get('audio', {}) or {}
    if au.get('music'): post['music'] = au['music']
    if au.get('sfx'): post['sfx'] = au['sfx']
    json.dump(post, open(os.path.join(out, 'post.json'), 'w'), indent=1)
    final = os.path.join(out, f"{R.get('scene', 'shot')}.mp4")
    subprocess.run([sys.executable, os.path.join(HERE, 'post', 'finish.py'), '--frames', os.path.join(out, 'frames', 'f_%04d.png'), '--fps', str(R.get('fps', 24)),
                    '--out', final, '--post', os.path.join(out, 'post.json')], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'post', 'proof.py'), final], check=True)

if __name__ == '__main__':
    main()
