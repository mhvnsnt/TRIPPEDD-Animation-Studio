#!/usr/bin/env python3
"""Select a curated Poly Haven set (by category quota + download count) and write
manifests/sources/polyhaven_{hdris,textures,models}.json. Skips ids already on the box
(listed in manifests/existing_polyhaven_ids.txt) so nothing is downloaded twice."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(HERE, 'manifests')
UA = {'User-Agent': 'TRIPPEDD-Animation-Studio/1.0'}
def api(t):
    p = os.path.join(M, f'ph_{t}.json')
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/assets?t={t}', headers=UA)).read())
    return json.load(open(p))
existing = set(open(os.path.join(M, 'existing_polyhaven_ids.txt')).read().split()) if os.path.exists(os.path.join(M, 'existing_polyhaven_ids.txt')) else set()
def pick(t, quotas, total, kind, res, group):
    d = api(t); ranked = sorted(d.items(), key=lambda kv: -kv[1].get('download_count', 0))
    chosen, seen = [], set()
    for cat, q in quotas:
        n = 0
        for aid, a in ranked:
            if n >= q: break
            if aid in seen or aid in existing or cat not in a.get('categories', []): continue
            seen.add(aid); chosen.append((aid, a)); n += 1
    for aid, a in ranked:
        if len(chosen) >= total: break
        if aid in seen or aid in existing: continue
        seen.add(aid); chosen.append((aid, a))
    items = [{'source': 'polyhaven', 'asset_id': aid, 'kind': kind, 'res': res, 'group': group, 'name': a['name'],
              'tags': sorted(set(a.get('categories', []) + a.get('tags', []))), 'authors': list((a.get('authors') or {}).keys()),
              'license': 'CC0-1.0', 'license_evidence': 'https://polyhaven.com/license', 'source_url': f'https://polyhaven.com/a/{aid}'}
             for aid, a in chosen]
    json.dump({'description': f'Poly Haven {t} curated set ({res}); CC0', 'items': items}, open(os.path.join(M, 'sources', f'polyhaven_{t}.json'), 'w'), indent=1)
    print(t, len(items))
pick('hdris', [('night', 22), ('urban', 18), ('indoor', 18), ('studio', 10), ('sunrise-sunset', 10), ('nature', 8), ('skies', 6), ('low contrast', 4), ('high contrast', 4)], 104, 'hdri', '2k', 'env/hdri')
pick('textures', [('floor', 12), ('wall', 12), ('brick', 8), ('concrete', 8), ('metal', 10), ('wood', 10), ('fabric', 8), ('ground', 8), ('rock', 6), ('plaster', 4), ('asphalt', 4), ('roofing', 3), ('terrain', 3)], 104, 'texture', '1k', 'env/texture')
pick('models', [('furniture', 18), ('decorative', 10), ('industrial', 10), ('lighting', 8), ('props', 14), ('nature', 14), ('electronics', 6), ('food', 4), ('tools', 6)], 104, 'model', '1k', 'env/model')
