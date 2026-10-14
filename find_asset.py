#!/usr/bin/env python3
"""Search the studio catalog.

Examples:
  find_asset.py --type hdri --tag night
  find_asset.py --type character --rig mixamo --limit 20
  find_asset.py --type mocap --tag boxing
  find_asset.py --text "street lamp" --type model --json
  find_asset.py --type sfx --tag punch --license CC0
  find_asset.py --stats
Types: hdri texture-set model rigged-model character clip-pack clip-baked mocap set sfx music font vfx-sprite ui-sprite
Prints the resolved absolute path (library/box/repo roots resolved via env STUDIO_LIBRARY, STUDIO_BOX_ROOT, STUDIO_REPO_<NAME>).
"""
import argparse, json, os, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'catalog', 'catalog.sqlite')

def resolve(root, path):
    if root == 'library': return os.path.join(os.environ.get('STUDIO_LIBRARY', os.path.join(HERE, 'library')), path)
    if root == 'box': return os.path.join(os.environ.get('STUDIO_BOX_ROOT', '/workspace'), path)
    if root.startswith('repo:'):
        n = root[5:]; base = os.environ.get('STUDIO_REPO_' + n.upper().replace('-', '_'))
        if not base:
            # consumer layout: <repo>/vendor/animation-studio -> repo root is two levels up
            up = os.path.dirname(os.path.dirname(HERE))
            base = up if os.path.basename(os.path.dirname(HERE)) == 'vendor' else os.path.join(os.environ.get('STUDIO_BOX_ROOT', '/workspace'), 'repos', n)
        return os.path.join(base, path)
    return path

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--type'); ap.add_argument('--tag', action='append', default=[]); ap.add_argument('--text')
    ap.add_argument('--license'); ap.add_argument('--source'); ap.add_argument('--root'); ap.add_argument('--rig')
    ap.add_argument('--min-duration', type=float); ap.add_argument('--max-duration', type=float)
    ap.add_argument('--include-protected', action='store_true', help='include canonical roster/baked motion (read-only)')
    ap.add_argument('--exists', action='store_true', help='only assets present on this machine')
    ap.add_argument('--limit', type=int, default=25); ap.add_argument('--json', action='store_true'); ap.add_argument('--paths', action='store_true')
    ap.add_argument('--stats', action='store_true')
    a = ap.parse_args()
    if not os.path.exists(DB): sys.exit('catalog.sqlite missing: run catalog/build_catalog.py')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    if a.stats:
        print(c.execute("SELECT v FROM meta WHERE k='meta'").fetchone()[0]); return
    q, p = 'SELECT * FROM assets WHERE 1=1', []
    if a.type: q += ' AND type IN (%s)' % ','.join('?' * len(a.type.split(','))); p += a.type.split(',')
    for t in a.tag: q += ' AND (tags LIKE ? OR name LIKE ? OR path LIKE ?)'; p += [f'% {t.lower()} %', f'%{t}%', f'%{t}%']
    if a.text:
        try:
            ids = [r[0] for r in c.execute('SELECT id FROM fts WHERE fts MATCH ? LIMIT 5000', (a.text,))]
        except sqlite3.OperationalError:
            ids = [r[0] for r in c.execute('SELECT id FROM assets WHERE name LIKE ? OR tags LIKE ?', (f'%{a.text}%', f'%{a.text}%'))]
        q += ' AND id IN (%s)' % ','.join('?' * len(ids)) if ids else ' AND 0'; p += ids
    if a.license: q += ' AND license LIKE ?'; p.append(a.license + '%')
    if a.source: q += ' AND source LIKE ?'; p.append(f'%{a.source}%')
    if a.root: q += ' AND root LIKE ?'; p.append(a.root + '%')
    if a.rig: q += ' AND metrics LIKE ?'; p.append(f'%"rig": "{a.rig}"%')
    if not a.include_protected and a.root != 'box' and not (a.source or '').startswith('brutalfist'): q += ' AND (protected=0 OR type IN ("model","character"))'
    rows = list(c.execute(q + ' ORDER BY type, name', p))
    out = []
    for r in rows:
        m = json.loads(r['metrics'] or '{}'); d = m.get('duration_s')
        if a.min_duration is not None and (d is None or d < a.min_duration): continue
        if a.max_duration is not None and (d is None or d > a.max_duration): continue
        ap_ = resolve(r['root'], r['path'])
        if a.exists and not os.path.exists(ap_): continue
        out.append(dict(r) | {'metrics': m, 'abs_path': ap_, 'tags': r['tags'].split()})
        if len(out) >= a.limit: break
    if a.json: print(json.dumps(out, indent=1))
    elif a.paths: print('\n'.join(o['abs_path'] for o in out))
    else:
        for o in out:
            m = o['metrics']; info = ' '.join(f'{k}={m[k]}' for k in ('tris', 'joints', 'rig', 'n_clips', 'duration_s', 'resolution') if m.get(k))
            print(f"[{o['type']}] {o['name']}  ({o['license']}{', PROTECTED' if o['protected'] else ''})  {info}\n    {o['abs_path']}")
        print(f'-- {len(out)} shown (limit {a.limit})', file=sys.stderr)

if __name__ == '__main__':
    main()
