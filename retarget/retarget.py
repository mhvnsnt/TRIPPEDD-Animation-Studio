#!/usr/bin/env python3
"""Retarget a BVH/FBX/GLB clip onto any roster GLB (Mixamo/rig28 or other humanoid rigs).

  retarget.py --target ONYX_rig28.glb --source 14_01.bvh --out onyx_14_01.glb [--clip NAME] [--range 1 240]
              [--step 1] [--fps 30] [--in-place] [--yaw 0] [--preview preview.png]
Outputs a GLB (target mesh + skeleton + one baked action) and <out>.report.json.
The target file is opened read-only; nothing is written next to it (protected roster law).
"""
import argparse, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from studio_assets import BLENDER, blender_ready, resolve

INNER = r'''
import bpy, sys, json, os
sys.path.insert(0, os.environ['RT_DIR'])
import retarget_core as rc
a = json.loads(os.environ['RT_ARGS'])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = a['fps']
tgt, tnew, _ = rc.import_any(a['target'])
src, snew, rng = rc.import_any(a['source'])
if a.get('clip'): rng = rc.pick_action(src, a['clip'])
if a.get('range'): rng = tuple(a['range'])
rep = rc.retarget(src, tgt, rng[0], rng[1], out_start=1, step=a['step'], in_place=a['in_place'], yaw_deg=a['yaw'], action_name='RT_' + a['name'])
keep = tgt.animation_data.action
for o in snew: bpy.data.objects.remove(o, do_unlink=True)
for act in list(bpy.data.actions):
    if act != keep: bpy.data.actions.remove(act)
keep.name = a['name']
sc.frame_start, sc.frame_end = rep['out_range']
rep.update(target=a['target'], source=a['source'], source_range=list(rng))
if a.get('preview'):
    import math
    from mathutils import Vector
    # frame the skinned meshes from the front of the TARGET rig (rest facing), whatever its scale/orientation
    from mathutils import Matrix
    fw = rc.rest_facing(tgt, rc.semantic_map(tgt))
    sc.frame_set(rep['out_range'][0]); bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in tnew if o.type == 'MESH' for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; h = max(hi.z - lo.z, 1e-3)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 35; dist = h * 1.9 + 0.5
    cam.location = ctr + Vector((fw.x * dist + fw.y * dist * 0.35, fw.y * dist - fw.x * dist * 0.35, h * 0.1))
    tr = cam.constraints.new('TRACK_TO'); e = bpy.data.objects.new('cam_tgt', None); sc.collection.objects.link(e); e.location = ctr; tr.target = e
    tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 640, 360
    sc.render.film_transparent = False
    frames = [rep['out_range'][0], (rep['out_range'][0] + rep['out_range'][1]) // 2, rep['out_range'][1]]
    outs = []
    for i, f in enumerate(frames):
        sc.frame_set(f); sc.render.filepath = a['preview'].replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); outs.append(sc.render.filepath)
    rep['preview'] = outs
bpy.ops.export_scene.gltf(filepath=a['out'], export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_yup=True)
json.dump(rep, open(a['out'] + '.report.json', 'w'), indent=1)
print('RT_OK', json.dumps({k: rep[k] for k in ('frames', 'scale', 'out_range', 'unmapped_semantic', 'auto_yaw_deg')}))
'''

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--target', required=True); ap.add_argument('--source', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--clip'); ap.add_argument('--range', type=int, nargs=2); ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--fps', type=int, default=30); ap.add_argument('--in-place', action='store_true'); ap.add_argument('--yaw', type=float, default=0)
    ap.add_argument('--name'); ap.add_argument('--preview')
    a = ap.parse_args()
    args = dict(target=blender_ready(os.path.abspath(resolve(a.target))), source=blender_ready(os.path.abspath(resolve(a.source))), out=os.path.abspath(a.out), clip=a.clip, range=a.range, step=a.step,
                fps=a.fps, in_place=a.in_place, yaw=a.yaw, name=a.name or os.path.splitext(os.path.basename(a.source))[0] + (('_' + a.clip) if a.clip else ''),
                preview=os.path.abspath(a.preview) if a.preview else None)
    os.makedirs(os.path.dirname(args['out']), exist_ok=True)
    env = dict(os.environ, RT_DIR=HERE, RT_ARGS=json.dumps(args))
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '--python-expr', INNER], env=env, capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith('RT_OK')]
    if r.returncode or not line:
        print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit('retarget failed')
    print(line[0])

if __name__ == '__main__':
    main()
