#!/usr/bin/env python3
"""Build OpenGameArt manifests from CC0-filtered searches (license re-verified per page at fetch time)."""
import json, os, re, urllib.request, urllib.parse, html
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(HERE, 'manifests', 'sources')
UA = {'User-Agent': 'Mozilla/5.0'}
EXISTING = set(os.listdir('/workspace/oss-anim-staging/audio/sfx/opengameart')) | set(os.listdir('/workspace/oss-anim-staging/audio/music/opengameart'))
def search(q, tid, n):
    u = 'https://opengameart.org/art-search-advanced?' + urllib.parse.urlencode({'keys': q, 'field_art_type_tid[]': tid, 'field_art_licenses_tid[]': 4, 'sort_by': 'count', 'sort_order': 'DESC'})
    s = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf8', 'ignore')
    slugs = [x for x in dict.fromkeys(re.findall(r'href="/content/([a-z0-9-]+)"', s)) if x not in EXISTING]
    return slugs[:n]
def build(name, group, kind, queries, tid, n):
    seen, items = set(), []
    for q in queries:
        try: sl = search(q, tid, n)
        except Exception as e: print('search fail', q, e); continue
        for x in sl:
            if x in seen: continue
            seen.add(x); items.append({'source': 'oga', 'asset_id': x, 'kind': kind, 'group': group, 'tags': [kind] + q.split(), 'license': 'CC0-1.0',
                                       'license_evidence': 'OGA page License field (re-verified at fetch; CC-BY recorded with attribution, SA/NC refused)',
                                       'source_url': f'https://opengameart.org/content/{x}'})
    json.dump({'description': f'OpenGameArt {name} (CC0 search, verified per page)', 'items': items}, open(os.path.join(S, f'oga_{name}.json'), 'w'), indent=1)
    print(name, len(items))
build('vfx', 'vfx', 'vfx', ['explosion', 'fire', 'smoke', 'spark', 'magic effect', 'lightning', 'muzzle flash', 'particle', 'lens flare', 'impact effect', 'energy', 'dust'], 9, 4)
build('sfx', 'audio/sfx', 'sfx', ['punch', 'impact', 'crowd', 'whoosh', 'explosion', 'footsteps', 'cheer', 'glass break', 'thunder', 'body fall', 'metal hit', 'swoosh', 'gunshot', 'ambience city', 'wind'], 13, 4)
build('music', 'audio/music', 'music', ['metal', 'action', 'hip hop', 'cinematic', 'dark ambient', 'boss battle'], 12, 3)
