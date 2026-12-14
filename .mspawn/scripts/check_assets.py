#!/usr/bin/env python3
"""M Spawn door check: refuse bad assets when they come in, not at runtime.

For every .glb under the given folders it reads the glTF JSON (no engine
needed) and reports: has a skeleton (skin), joint count, clip count,
morph count. A file listed as a character that has no skeleton fails
(Spawn's body_no_rig rule). Exit code = number of failures.

  python3 check_assets.py --characters assets/characters --any assets/models
"""
import json, struct, sys, os, argparse

def glb_json(path):
    with open(path, 'rb') as f:
        head = f.read(20)
        if len(head) < 20 or head[:4] != b'glTF':
            return None
        (clen,) = struct.unpack_from('<I', head, 12)
        return json.loads(f.read(clen))

def info(path):
    j = glb_json(path)
    if j is None:
        return None
    skins = j.get('skins', [])
    joints = max((len(s.get('joints', [])) for s in skins), default=0)
    morphs = sum(len(p.get('targets', [])) for m in j.get('meshes', []) for p in m.get('primitives', [])[:1])
    return {'skins': len(skins), 'joints': joints, 'clips': len(j.get('animations', [])), 'morphs': morphs}

def walk(folder):
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if f.lower().endswith('.glb'):
                yield os.path.join(root, f)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--characters', nargs='*', default=[])
    ap.add_argument('--any', nargs='*', default=[])
    a = ap.parse_args()
    fails = 0
    for group, must_rig in ((a.characters, True), (a.any, False)):
        for folder in group:
            for p in walk(folder):
                i = info(p)
                if i is None:
                    print(f"FAIL not_a_glb {p}"); fails += 1; continue
                if must_rig and i['skins'] == 0:
                    print(f"FAIL body_no_rig {p}"); fails += 1; continue
                print(f"PASS {p} joints={i['joints']} clips={i['clips']} morphs={i['morphs']}")
    print(f"M SPAWN DOOR CHECK DONE failures={fails}")
    sys.exit(min(fails, 125))

if __name__ == '__main__':
    main()
