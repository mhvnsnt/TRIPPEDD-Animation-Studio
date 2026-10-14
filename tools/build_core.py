#!/usr/bin/env python3
"""Rebuild manifests/core.json = the manifest items every bundled template + the consumer example shot need.
Scans shots/templates/*.yaml (+ EXTRA refs used by integrations/consumer examples) for library: refs and maps each to the
manifest item whose destination folder contains it.   tools/build_core.py"""
import fnmatch, glob, json, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import fetch_assets as F
EXTRA = ['library:env/hdri/polyhaven/photo_studio_loft_hall/x', 'library:env/texture/polyhaven/concrete_floor_02/x',
         'library:audio/music/oga/battle-theme-a/x', 'library:characters/itch/universal-base-characters/x', 'library:motion/cmu/github_files/cmu-014/x'] + [f'library:fonts/github_files/{f}/x' for f in ('anton', 'bebasneue', 'oswald', 'blackopsone', 'bangers', 'barlowcondensed')]
def main():
    refs = set(EXTRA)
    for f in glob.glob(os.path.join(HERE, 'shots', 'templates', '*.yaml')):
        refs |= set(re.findall(r'library:[^"\',\]\n]+', open(f).read()))
    items = F.load_items(None) if hasattr(F, 'load_items') else None
    if items is None: sys.exit('fetch_assets.load_items missing')
    keys, unmatched = [], []
    for r in sorted(refs):
        rel = r[len('library:'):].strip()
        hit = None
        for it in items:
            d = os.path.relpath(F.dest_of(it), F.LIB)
            if rel == d or rel.startswith(d + '/') or ('*' in rel and fnmatch.fnmatch(d, rel.split('/**')[0] + '*')):
                hit = it; break
        if hit: keys.append(f"{hit['source']}:{hit['asset_id']}")
        else: unmatched.append(r)
    keys = sorted(set(keys))
    json.dump({'description': 'Assets the bundled templates + consumer example shots need (fetch_assets.py --core). Built by tools/build_core.py', 'keys': keys}, open(os.path.join(HERE, 'manifests', 'core.json'), 'w'), indent=1)
    print(len(keys), 'core items;', 'unmatched (box-only or not in a manifest):', unmatched)
if __name__ == '__main__':
    main()
