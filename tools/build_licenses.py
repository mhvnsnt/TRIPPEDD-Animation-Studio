#!/usr/bin/env python3
"""catalog/catalog.json -> LICENSES.md (license summary + every attribution that must ship with a release).
  tools/build_licenses.py [--catalog catalog/catalog.json] [--out LICENSES.md]"""
import argparse, collections, json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMERCIAL_SAFE = ('CC0', 'CC-BY-4', 'CC-BY-3', 'MIT', 'Apache', 'BSD', 'OFL', 'Public Domain', 'CMU-free-use', 'Royalty-free-commercial')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--catalog', default=os.path.join(HERE, 'catalog', 'catalog.json')); ap.add_argument('--out', default=os.path.join(HERE, 'LICENSES.md'))
    a = ap.parse_args(); C = json.load(open(a.catalog)); rows = C['assets']
    by_lic = collections.Counter(r['license'] for r in rows)
    packs = collections.defaultdict(lambda: {'n': 0, 'attr': None, 'url': None, 'license': None})
    for r in rows:
        k = (r['license'], r.get('source') or '', r.get('pack') or ''); p = packs[k]; p['n'] += 1
        p['attr'] = p['attr'] or r.get('attribution'); p['url'] = p['url'] or r.get('source_url'); p['license'] = r['license']
    L = ['# Licenses', '', f"Generated from `catalog/catalog.json` ({C['meta']['n_assets']} assets, {C['meta']['generated_at']}) by `tools/build_licenses.py`.", '',
         'Studio rule: only commercial-safe licenses (CC0, CC-BY with attribution, MIT, Apache, BSD, OFL, CMU free-use) enter production.',
         'Non-commercial / unclear sources are listed in `_reference_only/README.md` and are never fetched into `library/`.',
         '`PROPRIETARY-TRIPPEDD` = the studio\'s own repo media (roster, motion, stages) - not redistributable. `UNKNOWN*` = must be verified before use (UNKNOWN is never PASS).', '',
         '## Summary by license', '', '| license | assets | production-safe |', '|---|---:|---|']
    for lic, n in by_lic.most_common():
        safe = 'yes' if lic.startswith(COMMERCIAL_SAFE) else ('own IP' if lic.startswith('PROPRIETARY') else 'VERIFY')
        L.append(f'| {lic} | {n} | {safe} |')
    L += ['', '## Required attributions (CC-BY and other attribution licenses)', '', 'Ship these lines in credits / description whenever a matching asset appears in a release.', '']
    seen = set()
    for (lic, src, pack), p in sorted(packs.items()):
        if not p['attr'] or (lic, p['attr']) in seen: continue
        seen.add((lic, p['attr'])); L.append(f"- **{pack or src}** ({lic}, {p['n']} assets): {p['attr']}" + (f" - {p['url']}" if p['url'] and p['url'].startswith('http') else ''))
    L += ['', '## Sources (pack-level)', '', '| license | source | pack | assets |', '|---|---|---|---:|']
    for (lic, src, pack), p in sorted(packs.items(), key=lambda kv: (kv[0][0], -kv[1]['n'])):
        L.append(f'| {lic} | {src} | {pack} | {p["n"]} |')
    L += ['', '## Code', '', '- Pipeline code in this repo: TRIPPEDD Production Studios (all rights reserved unless a LICENSE file says otherwise).',
          '- Blender (GPL-3.0, used as an external tool), ffmpeg (LGPL/GPL, external tool), gltf-transform (MIT), meshoptimizer (MIT), sharp (Apache-2.0), PyYAML (MIT).', '']
    open(a.out, 'w').write('\n'.join(L)); print(f'{a.out}: {len(by_lic)} licenses, {len(seen)} attributions')
if __name__ == '__main__':
    main()
