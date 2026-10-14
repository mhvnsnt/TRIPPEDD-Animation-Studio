"""Retarget core (runs inside Blender 4.2, bpy). Generic rest-relative world-rotation transfer.

Method (same idea as the game's vten-retarget AnimationRetargeter: semantic bone map +
rest-pose-relative rotation transfer + hips-height-scaled root motion), done offline in Blender:
  world_tgt(t) = [world_src(t) * world_src_rest^-1] * A * world_tgt_rest
where A aligns the target rest bone direction with the source rest bone direction, so a
T-pose source drives an A-pose target correctly. Local pose = parent^-1 * world (pure math,
no depsgraph round trips). Root translation scaled by hips height ratio.
"""
import bpy, math, re
from mathutils import Matrix, Quaternion, Vector

# semantic joint -> regexes (first match wins) for common rigs: mixamo, CMU/cgspeed BVH,
# UE/Quaternius UAL, KayKit, 100STYLE, Mesh2Motion, Rigify DEF, generic
SEM = {
 'hips':      [r'(^|:)hips$', r'^pelvis$', r'^root_?hips', r'^def-pelvis', r'^hip$'],
 'spine':     [r'(^|:)spine$', r'^spine_?01$', r'^lowerback$', r'^chest$', r'^def-spine$', r'^abdomen$'],
 'spine1':    [r'(^|:)spine1$', r'^spine_?02$', r'^spine$', r'^chest2$', r'^def-spine\.001$'],
 'spine2':    [r'(^|:)spine2$', r'^spine_?03$', r'^spine1$', r'^chest3$', r'^upperchest$', r'^chest$', r'^def-spine\.003$'],
 'neck':      [r'(^|:)neck$', r'^neck_?01$', r'^neck1?$', r'^def-spine\.004$'],
 'head':      [r'(^|:)head$', r'^def-spine\.006$'],
 'l_shoulder':[r'(^|:)leftshoulder$', r'^clavicle_l$', r'^lcollar$', r'^shoulder\.l$', r'^l_?clavicle$', r'^def-shoulder\.l$', r'^leftcollar$'],
 'l_arm':     [r'(^|:)leftarm$', r'^upperarm_l$', r'^lshldr$', r'^upperarm\.l$', r'^l_?upperarm$', r'^def-upper_arm\.l$', r'^leftshoulder$'],
 'l_forearm': [r'(^|:)leftforearm$', r'^lowerarm_l$', r'^lforearm$', r'^lowerarm\.l$', r'^forearm\.l$', r'^l_?forearm$', r'^def-forearm\.l$', r'^leftelbow$'],
 'l_hand':    [r'(^|:)lefthand$', r'^hand_l$', r'^lhand$', r'^hand\.l$', r'^l_?hand$', r'^def-hand\.l$', r'^leftwrist$'],
 'r_shoulder':[r'(^|:)rightshoulder$', r'^clavicle_r$', r'^rcollar$', r'^shoulder\.r$', r'^r_?clavicle$', r'^def-shoulder\.r$', r'^rightcollar$'],
 'r_arm':     [r'(^|:)rightarm$', r'^upperarm_r$', r'^rshldr$', r'^upperarm\.r$', r'^r_?upperarm$', r'^def-upper_arm\.r$', r'^rightshoulder$'],
 'r_forearm': [r'(^|:)rightforearm$', r'^lowerarm_r$', r'^rforearm$', r'^lowerarm\.r$', r'^forearm\.r$', r'^r_?forearm$', r'^def-forearm\.r$', r'^rightelbow$'],
 'r_hand':    [r'(^|:)righthand$', r'^hand_r$', r'^rhand$', r'^hand\.r$', r'^r_?hand$', r'^def-hand\.r$', r'^rightwrist$'],
 'l_upleg':   [r'(^|:)leftupleg$', r'^thigh_l$', r'^lthigh$', r'^upperleg\.l$', r'^thigh\.l$', r'^l_?thigh$', r'^def-thigh\.l$', r'^lefthip$'],
 'l_leg':     [r'(^|:)leftleg$', r'^calf_l$', r'^lshin$', r'^lowerleg\.l$', r'^shin\.l$', r'^l_?calf$', r'^def-shin\.l$', r'^leftknee$'],
 'l_foot':    [r'(^|:)leftfoot$', r'^foot_l$', r'^lfoot$', r'^foot\.l$', r'^l_?foot$', r'^def-foot\.l$', r'^leftankle$'],
 'l_toe':     [r'(^|:)lefttoebase$', r'^ball_l$', r'^toes\.l$', r'^l_?toe', r'^def-toe\.l$', r'^lefttoe$'],
 'r_upleg':   [r'(^|:)rightupleg$', r'^thigh_r$', r'^rthigh$', r'^upperleg\.r$', r'^thigh\.r$', r'^r_?thigh$', r'^def-thigh\.r$', r'^righthip$'],
 'r_leg':     [r'(^|:)rightleg$', r'^calf_r$', r'^rshin$', r'^lowerleg\.r$', r'^shin\.r$', r'^r_?calf$', r'^def-shin\.r$', r'^rightknee$'],
 'r_foot':    [r'(^|:)rightfoot$', r'^foot_r$', r'^rfoot$', r'^foot\.r$', r'^r_?foot$', r'^def-foot\.r$', r'^rightankle$'],
 'r_toe':     [r'(^|:)righttoebase$', r'^ball_r$', r'^toes\.r$', r'^r_?toe', r'^def-toe\.r$', r'^righttoe$'],
}
CHILD = {'hips': 'spine', 'spine': 'spine1', 'spine1': 'spine2', 'spine2': 'neck', 'neck': 'head',
         'l_shoulder': 'l_arm', 'l_arm': 'l_forearm', 'l_forearm': 'l_hand', 'r_shoulder': 'r_arm', 'r_arm': 'r_forearm', 'r_forearm': 'r_hand',
         'l_upleg': 'l_leg', 'l_leg': 'l_foot', 'l_foot': 'l_toe', 'r_upleg': 'r_leg', 'r_leg': 'r_foot', 'r_foot': 'r_toe'}
ALIGN_PARENT = {'head': 'neck', 'l_hand': 'l_forearm', 'r_hand': 'r_forearm', 'l_toe': 'l_foot', 'r_toe': 'r_foot'}


def semantic_map(arm):
    names = [b.name for b in arm.data.bones]
    out, used = {}, set()
    for sem, pats in SEM.items():
        for p in pats:
            hit = next((n for n in names if n not in used and re.search(p, n.lower().replace(' ', ''))), None)
            if hit:
                out[sem] = hit; used.add(hit); break
    if _mirrored_names(arm, out):  # e.g. TRIPPEDD roster: 'Left*' bones sit on the anatomical right -> map by body side, not by name
        out = {('r_' + k[2:] if k.startswith('l_') else 'l_' + k[2:] if k.startswith('r_') else k): v for k, v in out.items()}
        MIRRORED[arm.name] = True
    else:
        MIRRORED.pop(arm.name, None)
    return out


MIRRORED = {}


def _toe_forward(arm, m):
    def hw(b): return arm.matrix_world @ arm.data.bones[m[b]].head_local
    f = Vector((0, 0, 0))
    for a, b in (('l_foot', 'l_toe'), ('r_foot', 'r_toe')):
        if a in m and b in m: f += hw(b) - hw(a)
    f.z = 0
    return f.normalized() if f.length > 1e-6 else None


def _mirrored_names(arm, m):
    """True when the name-based left/right axis disagrees with the toe-based forward (a reflected / mirror-named rig)."""
    if not all(k in m for k in ('l_upleg', 'r_upleg')): return False
    tf = _toe_forward(arm, m)
    if tf is None: return False
    def hw(b): return arm.matrix_world @ arm.data.bones[m[b]].head_local
    right = hw('r_upleg') - hw('l_upleg'); right.z = 0
    if right.length < 1e-6: return False
    hf = Vector((0, 0, 1)).cross(right.normalized())
    return hf.dot(tf) < -0.3


def _wrest(arm, bname):
    return arm.matrix_world @ arm.data.bones[bname].matrix_local


def _rot(m):
    return m.to_quaternion().normalized()


def rest_facing(arm, m):
    """Horizontal forward vector of a rig at rest (armature world space), from hip (or shoulder) left->right axis: forward = Z x right."""
    def hw(b): return arm.matrix_world @ arm.data.bones[m[b]].head_local
    for l, r in (('l_upleg', 'r_upleg'), ('l_arm', 'r_arm'), ('l_shoulder', 'r_shoulder')):
        if l in m and r in m:
            right = hw(r) - hw(l); right.z = 0
            if right.length > 1e-6:
                f = Vector((0, 0, 1)).cross(right.normalized()); return f.normalized()
    return Vector((0, -1, 0))


def retarget(src, tgt, frame_start, frame_end, out_start=1, step=1, root_motion=True, in_place=False, yaw_deg=0.0, action_name='retargeted', auto_yaw=True):
    """Bake src armature motion onto tgt armature. Returns report dict."""
    sc = bpy.context.scene
    ms, mt = semantic_map(src), semantic_map(tgt)
    common = [s for s in SEM if s in ms and s in mt]
    missing = [s for s in SEM if s not in common]
    if 'hips' not in common:
        raise RuntimeError(f'retarget: hips not mapped (src {list(ms)[:5]} tgt {list(mt)[:5]})')
    # rest data
    def head_w(arm, b): return arm.matrix_world @ arm.data.bones[b].head_local
    rest_src = {s: _rot(_wrest(src, ms[s])) for s in common}
    rest_tgt = {s: _rot(_wrest(tgt, mt[s])) for s in common}
    # facing: rotate source motion into the target's rest facing (rigs exported facing -Y, -X, +Z... all line up)
    fs, ft = rest_facing(src, ms), rest_facing(tgt, mt)
    auto = math.atan2(fs.x * ft.y - fs.y * ft.x, fs.x * ft.x + fs.y * ft.y) if auto_yaw else 0.0
    yaw = Quaternion(Vector((0, 0, 1)), auto + math.radians(yaw_deg))
    align = {}
    for s in common:
        c = CHILD.get(s)
        if c in common:
            ds = (yaw @ (head_w(src, ms[c]) - head_w(src, ms[s]))).normalized(); dt = (head_w(tgt, mt[c]) - head_w(tgt, mt[s])).normalized()
            align[s] = dt.rotation_difference(ds) if ds.length > 0 and dt.length > 0 else Quaternion()
    for s in common:
        if s not in align: align[s] = align.get(ALIGN_PARENT.get(s, ''), Quaternion())
    align['hips'] = Quaternion()  # hips keep facing; spine chain handles bend
    hs = head_w(src, ms['hips']); ht = head_w(tgt, mt['hips'])
    src_h = max(1e-4, hs.z - min(head_w(src, ms[f]).z for f in ('l_foot', 'r_foot') if f in ms) if any(f in ms for f in ('l_foot', 'r_foot')) else hs.z)
    tgt_h = max(1e-4, ht.z - min(head_w(tgt, mt[f]).z for f in ('l_foot', 'r_foot') if f in mt) if any(f in mt for f in ('l_foot', 'r_foot')) else ht.z)
    scale = tgt_h / src_h
    tgt_inv = tgt.matrix_world.inverted()
    # target bone order: parents first
    order = []
    def walk(b):
        order.append(b)
        for c in b.children: walk(c)
    for b in tgt.data.bones:
        if b.parent is None: walk(b)
    sem_of = {mt[s]: s for s in common}
    act = bpy.data.actions.new(action_name); tgt.animation_data_create(); tgt.animation_data.action = act
    for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
    # floor references: target = rest feet height; source = lowest foot/toe over the sampled range
    feet = [k for k in ('l_foot', 'r_foot', 'l_toe', 'r_toe') if k in common]
    tgt_floor = min((head_w(tgt, mt[k]).z for k in feet), default=0.0)
    src_floor = None
    if feet:
        for f in range(frame_start, frame_end + 1, max(step, (frame_end - frame_start) // 120 or 1)):
            sc.frame_set(f)
            z = min((src.matrix_world @ src.pose.bones[ms[k]].matrix.translation).z for k in feet)
            src_floor = z if src_floor is None else min(src_floor, z)
    if src_floor is None: src_floor = min((head_w(src, ms[k]).z for k in feet), default=0.0)
    src0 = None; n = 0
    for f in range(frame_start, frame_end + 1, step):
        sc.frame_set(f)
        # source world rotations
        wq = {}
        for s in common:
            pm = src.matrix_world @ src.pose.bones[ms[s]].matrix
            wq[s] = (yaw @ _rot(pm) @ rest_src[s].inverted() @ yaw.inverted()) @ align[s] @ rest_tgt[s]
        hp = src.matrix_world @ src.pose.bones[ms['hips']].matrix.translation
        if src0 is None: src0 = hp.copy()
        # target armature-space pose matrices, parents first
        arm_m = {}
        of = out_start + n
        for b in order:
            rest_local = b.matrix_local
            par = b.parent
            if b.name in sem_of:
                s = sem_of[b.name]
                rot_arm = (_rot(tgt_inv) @ wq[s]).normalized()
                if par is None:
                    pos = rest_local.translation.copy()
                else:
                    pos = (arm_m[par.name] @ (par.matrix_local.inverted() @ rest_local)).translation
                if s == 'hips' and root_motion:
                    d = yaw @ (hp - src0) * scale
                    if in_place: d.x = d.y = 0
                    pos = (tgt_inv @ Vector((ht.x + d.x, ht.y + d.y, tgt_floor + (hp.z - src_floor) * scale))).copy()
                M = Matrix.Translation(pos) @ rot_arm.to_matrix().to_4x4()
            else:
                M = (arm_m[par.name] @ (par.matrix_local.inverted() @ rest_local)) if par else rest_local.copy()
            arm_m[b.name] = M
            pb = tgt.pose.bones[b.name]
            base = (par.matrix_local.inverted() @ rest_local) if par else rest_local
            parentM = arm_m[par.name] if par else Matrix.Identity(4)
            basis = base.inverted() @ parentM.inverted() @ M
            loc, q, _ = basis.decompose()
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=of, group=b.name)
            if b.name in sem_of and sem_of[b.name] == 'hips':
                pb.location = loc; pb.keyframe_insert('location', frame=of, group=b.name)
        n += 1
    # quaternion continuity
    for fc in act.fcurves:
        pass
    return {'auto_yaw_deg': round(math.degrees(auto), 1), 'mapped': common, 'unmapped_semantic': missing, 'src_map': ms, 'tgt_map': mt, 'frames': n, 'scale': round(scale, 4),
            'out_range': [out_start, out_start + n - 1]}


def import_any(path):
    """Import BVH/FBX/GLB/GLTF; return (armature, frame_range)."""
    before = set(bpy.data.objects)
    lp = path.lower()
    if lp.endswith('.bvh'):
        bpy.ops.import_anim.bvh(filepath=path, global_scale=1.0, update_scene_fps=False, update_scene_duration=False, rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
    elif lp.endswith('.fbx'):
        bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False, ignore_leaf_bones=True)
    else:
        bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    if arm is None: raise RuntimeError('no armature in ' + path)
    rng = (1, 1)
    if arm.animation_data and arm.animation_data.action:
        r = arm.animation_data.action.frame_range; rng = (int(r[0]), int(r[1]))
    return arm, new, rng


def pick_action(arm, name=None):
    """For GLB clip packs: choose an action by (sub)name."""
    acts = [a for a in bpy.data.actions if any(fc.data_path.startswith('pose.bones') for fc in a.fcurves)]
    if name:
        a = next((a for a in acts if a.name == name), None) or next((a for a in acts if name.lower() in a.name.lower()), None)
        if a is None: raise RuntimeError(f'clip {name} not found; have {[x.name for x in acts][:40]}')
    else:
        a = arm.animation_data.action if arm.animation_data and arm.animation_data.action else acts[0]
    arm.animation_data_create(); arm.animation_data.action = a
    r = a.frame_range; return int(r[0]), int(r[1])


def bind_health(arm):
    """Port of the game's BindSpaceRepair measurement: mean distance from each skinned vertex to
    the rest head of its dominant joint. >0.30 m = BIND_SPACE_DEFECT (mesh offset from skeleton;
    deforms with long lever arms). Returns {'mean_lever_m', 'pct_over_40cm', 'verdict'}."""
    import statistics
    tot, n, over = 0.0, 0, 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or not any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers): continue
        gi = {g.index: g.name for g in o.vertex_groups}
        for i in range(0, len(o.data.vertices), 7):
            v = o.data.vertices[i]
            if not v.groups: continue
            g = max(v.groups, key=lambda g: g.weight)
            b = arm.data.bones.get(gi.get(g.group, ''))
            if not b: continue
            d = ((o.matrix_world @ v.co) - (arm.matrix_world @ b.head_local)).length
            tot += d; n += 1; over += d > 0.40
    if not n: return {'verdict': 'UNKNOWN', 'note': 'no skinned vertices found'}
    mean = tot / n
    return {'mean_lever_m': round(mean, 3), 'pct_over_40cm': round(100 * over / n, 1), 'samples': n,
            'verdict': 'BIND_SPACE_DEFECT' if mean > 0.30 else 'OK'}
