"""Blender (bpy) shot builder + renderer. Run: blender -b --factory-startup -P blender_scene.py -- resolved_spec.json out_dir
The spec is the RESOLVED form produced by render_shot.py (all asset refs are absolute paths).
Coordinates: Blender Z-up metres; angles in degrees.
"""
import bpy, json, math, os, sys, random
from mathutils import Vector, Euler, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'retarget'))
import retarget_core as rc

argv = sys.argv[sys.argv.index('--') + 1:]
S = json.load(open(argv[0])); OUT = argv[1]
REPORT = {'scene': S.get('scene'), 'characters': [], 'warnings': []}

def V(x): return Vector(x)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    fps = int(S.get('fps', 24)); sc.render.fps = fps
    sc.frame_start = 1; sc.frame_end = int(round(S.get('duration', 5) * fps))
    w, h = S.get('resolution', [1280, 720]); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    return sc

def setup_engine(sc):
    eng = S.get('engine', 'cycles').lower(); R = S.get('render', {})
    if eng == 'eevee':
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
        try:
            sc.eevee.taa_render_samples = int(S.get('samples', 32)); sc.eevee.use_shadows = True; sc.eevee.use_raytracing = R.get('raytracing', False)
        except Exception: pass
    elif eng == 'workbench':
        sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
    else:
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
        sc.cycles.samples = int(S.get('samples', 32)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = R.get('noise_threshold', 0.05)
        sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.max_bounces = R.get('bounces', 4); sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
        sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
        sc.cycles.use_persistent_data = True
        sc.render.threads_mode = 'FIXED'; sc.render.threads = int(R.get('threads', max(2, (os.cpu_count() or 4) - 2)))
        sc.cycles.texture_limit_render = R.get('texture_limit', '2048')
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = S.get('look', 'AgX - Medium High Contrast'); sc.view_settings.exposure = S.get('exposure', 0.0)
    sc.render.film_transparent = bool(S.get('transparent', False))
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if sc.render.film_transparent else 'RGB'
    mb = S.get('motion_blur')
    if mb: sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = float(mb if not isinstance(mb, bool) else 0.5)

def world(sc):
    H = S.get('hdri'); w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    if not H:
        bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Color'].default_value = (*S.get('world_color', [0.02, 0.02, 0.025]), 1); nt.links.new(bg.outputs[0], out.inputs[0]); return
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(H['path'])
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(H.get('rotation', 0)))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    bgL = nt.nodes.new('ShaderNodeBackground'); bgL.inputs['Strength'].default_value = H.get('strength', 1.0); nt.links.new(env.outputs['Color'], bgL.inputs['Color'])
    bs = H.get('background_strength')
    if bs is None: nt.links.new(bgL.outputs[0], out.inputs[0])
    else:
        bgC = nt.nodes.new('ShaderNodeBackground'); bgC.inputs['Strength'].default_value = bs; nt.links.new(env.outputs['Color'], bgC.inputs['Color'])
        lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bgL.outputs[0], mx.inputs[1]); nt.links.new(bgC.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    fog = S.get('fog')
    if fog:
        v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = fog.get('density', 0.01); v.inputs['Color'].default_value = (*fog.get('color', [0.6, 0.65, 0.75]), 1)
        nt.links.new(v.outputs[0], out.inputs['Volume'])

def import_glb(path, name):
    before = set(bpy.data.objects)
    if path.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=path)
    elif path.lower().endswith('.obj'): bpy.ops.wm.obj_import(filepath=path)
    else: bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    return root, new

def place(root, p):
    root.location = V(p.get('pos', [0, 0, 0])); r = p.get('rot', [0, 0, 0]); root.rotation_euler = Euler([math.radians(a) for a in r])
    s = p.get('scale', 1); root.scale = (s, s, s) if not isinstance(s, list) else s

def pbr_material(name, tex):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    files = tex.get('maps', {}); uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); s = tex.get('uv_scale', 1)
    mp.inputs['Scale'].default_value = (s, s, 1); nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    def img(p, nc=False):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
        if nc: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs[0], t.inputs[0]); return t
    if files.get('diff'): nt.links.new(img(files['diff']).outputs['Color'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*tex.get('color', [0.3, 0.3, 0.3]), 1)
    if files.get('rough'): nt.links.new(img(files['rough'], True).outputs['Color'], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = tex.get('roughness', 0.7)
    if files.get('nor'):
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = tex.get('normal_strength', 1.0)
        nt.links.new(img(files['nor'], True).outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if tex.get('metallic') is not None: b.inputs['Metallic'].default_value = tex['metallic']
    return m

def build_set(sc):
    st = S.get('set', {}) or {}
    g = st.get('ground')
    if g:
        bpy.ops.mesh.primitive_plane_add(size=g.get('size', 40), location=(0, 0, g.get('z', 0))); pl = bpy.context.object; pl.name = 'GROUND'
        pl.data.materials.append(pbr_material('ground', g))
    for i, p in enumerate(st.get('pieces', [])):
        try:
            root, new = import_glb(p['path'], f"SET_{i}_{os.path.basename(p['path'])}"); place(root, p)
            for o in new:
                if o.type == 'MESH' and p.get('shadow', True) is False: o.visible_shadow = False
        except Exception as e:
            REPORT['warnings'].append(f"set piece {p.get('path')}: {e}")
    for i, a in enumerate(st.get('arrays', [])):  # repeat a piece along a line: {path, start, step, count, rot, scale}
        for k in range(a.get('count', 1)):
            p = dict(a); p['pos'] = [a['start'][j] + a['step'][j] * k for j in range(3)]
            root, _ = import_glb(a['path'], f'ARR_{i}_{k}'); place(root, p)

def char_height(arm, objs):
    zs = []
    for o in objs:
        if o.type == 'MESH':
            for c in o.bound_box: zs.append((o.matrix_world @ Vector(c)).z)
    return (max(zs) - min(zs), min(zs)) if zs else (1.8, 0)

def build_characters(sc):
    chars = []
    fps = sc.render.fps
    for i, c in enumerate(S.get('characters', [])):
        root, new = import_glb(c['glb'], f'CHAR_{i}_{c.get("name", "")}')
        arm = next((o for o in new if o.type == 'ARMATURE'), None)
        bpy.context.view_layer.update()
        h, zmin = char_height(arm, new)
        rep = {'name': c.get('name'), 'glb': c.get('glb_src', c['glb']), 'height_m_raw': round(h, 3)}
        if arm is not None: rep['bind_health'] = rc.bind_health(arm)
        if c.get('height'):
            s = c['height'] / max(h, 1e-3); root.scale = (s, s, s); rep['scale'] = round(s, 4)
        base_yaw = 0.0
        if arm is not None and c.get('auto_face', True):  # rigs export facing -Y / -X / +Y ...: turn so facing 0 = towards -Y (camera)
            fw = rc.rest_facing(arm, rc.semantic_map(arm)); base_yaw = math.atan2(-1.0, 0.0) - math.atan2(fw.y, fw.x)
            rep['rest_facing'] = [round(fw.x, 3), round(fw.y, 3)]; rep['auto_face_deg'] = round(math.degrees(base_yaw), 1)
        root.location = V(c.get('mark', [0, 0, 0])) - Vector((0, 0, zmin * root.scale.z)); root.rotation_euler = Euler((0, 0, base_yaw + math.radians(c.get('facing', 0))))
        bpy.context.view_layer.update()
        if c.get('clip') and arm is not None:
            src, snew, rng = rc.import_any(c['clip'])
            if c.get('clip_name'): rng = rc.pick_action(src, c['clip_name'])
            if c.get('clip_range'): rng = tuple(c['clip_range'])
            src_fps = c.get('clip_fps', 120 if c['clip'].lower().endswith('.bvh') else fps)
            step = max(1, round(src_fps / fps * c.get('speed', 1.0)))
            start = int(round(c.get('start', 0) * fps)) + 1
            r = rc.retarget(src, arm, rng[0], rng[1], out_start=start, step=step, in_place=c.get('in_place', False), yaw_deg=c.get('clip_yaw', 0), action_name=f'RT_{i}')
            for o in snew: bpy.data.objects.remove(o, do_unlink=True)
            rep['retarget'] = {k: r[k] for k in ('frames', 'scale', 'out_range', 'unmapped_semantic', 'auto_yaw_deg')} | {'clip': c.get('clip_src', c['clip']), 'source_range': list(rng), 'step': step}
            if c.get('hold_last', True) and arm.animation_data and arm.animation_data.action:
                for fc in arm.animation_data.action.fcurves: fc.extrapolation = 'CONSTANT'
        elif arm is not None and c.get('embedded_clip'):
            rc.pick_action(arm, c['embedded_clip'])
        if c.get('path'):  # walk-ons / entrances: keyframed mark [{t, pos, facing?}], floor offset kept
            base_z = root.location.z - V(c.get('mark', [0, 0, 0])).z; fps = bpy.context.scene.render.fps
            for k in c['path']:
                f = int(round(k['t'] * fps)) + 1
                root.location = V(k['pos']) + Vector((0, 0, base_z)); root.keyframe_insert('location', frame=f)
                if 'facing' in k: root.rotation_euler = Euler((0, 0, base_yaw + math.radians(k['facing']))); root.keyframe_insert('rotation_euler', frame=f)
            if root.animation_data and root.animation_data.action:
                for fc in root.animation_data.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = c.get('path_interpolation', 'LINEAR')
        for o in new:
            if o.type == 'MESH': o.visible_shadow = True
        chars.append({'root': root, 'arm': arm, 'objs': new, 'spec': c}); REPORT['characters'].append(rep)
    return chars

def bone_target(chars, ref):
    """'char0' | 'char0:head' | [x,y,z] -> object or vector"""
    if isinstance(ref, list): return V(ref)
    ci, _, bone = ref.partition(':'); ch = chars[int(ci.replace('char', ''))]
    if not bone: bone = 'hips'
    m = rc.semantic_map(ch['arm']) if ch['arm'] else {}
    return (ch['arm'], m.get(bone, bone))

def make_tracker(name, chars, ref, z_off=0.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    t = bone_target(chars, ref)
    if isinstance(t, Vector): e.location = t + Vector((0, 0, z_off))
    else:
        con = e.constraints.new('COPY_LOCATION'); con.target = t[0]; con.subtarget = t[1]
        if z_off: e.location.z = z_off; con.use_offset = True
    return e

def build_camera(sc, chars):
    C = S.get('camera', {}); cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = C.get('lens', 35); cam.data.sensor_width = 36; cam.data.clip_end = 500
    fps = sc.render.fps; path = C.get('path') or [{'t': 0, 'pos': C.get('pos', [0, -6, 1.6]), 'target': C.get('target', [0, 0, 1.2])}]
    tgt = bpy.data.objects.new('CAM_TARGET', None); sc.collection.objects.link(tgt)
    follow = C.get('follow')
    if follow:
        fol = make_tracker('CAM_FOLLOW', chars, follow, C.get('follow_z', 0.0))
        tgt.parent = fol
    for k in path:
        f = int(round(k['t'] * fps)) + 1
        cam.location = V(k['pos']); cam.keyframe_insert('location', frame=f)
        if 'lens' in k: cam.data.lens = k['lens']; cam.data.keyframe_insert('lens', frame=f)
        tv = k.get('target', [0, 0, 1.2])
        if isinstance(tv, list): tgt.location = V(tv) if not follow else Vector(tv); tgt.keyframe_insert('location', frame=f)
    if C.get('type') == 'orbit':  # orbit: radius/height/start_deg/end_deg around center
        cam.animation_data_clear(); ctr = V(C.get('center', [0, 0, 1.2])); r = C.get('radius', 5); hz = C.get('height', 1.6)
        n = sc.frame_end
        for f in range(1, n + 1, max(1, n // 24)):
            a = math.radians(C.get('start_deg', -30) + (C.get('end_deg', 30) - C.get('start_deg', -30)) * (f - 1) / max(1, n - 1))
            cam.location = ctr + Vector((r * math.sin(a), -r * math.cos(a), hz - ctr.z)); cam.keyframe_insert('location', frame=f)
        tgt.location = ctr
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = C.get('interpolation', 'BEZIER'); kp.easing = 'AUTO'
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    if C.get('roll'): cam.rotation_euler.y = 0; cam.delta_rotation_euler = Euler((0, 0, 0))
    shake = C.get('shake')
    if shake:  # handheld noise on the target, baked as keyframes (no python drivers: works with autoexec off)
        from mathutils import noise as _n
        fq, amp = shake.get('freq', 0.05), shake.get('amp', 0.03)
        for f in range(1, sc.frame_end + 1, 2):
            tgt.delta_location = [_n.noise(Vector((f * fq, i * 13.1, 0.5))) * amp for i in range(3)]; tgt.keyframe_insert('delta_location', frame=f)
    dof = C.get('dof')
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = dof.get('fstop', 2.8)
        ft = dof.get('focus')
        if ft: cam.data.dof.focus_object = make_tracker('FOCUS', chars, ft) if not isinstance(ft, (int, float)) else None
        if isinstance(ft, (int, float)): cam.data.dof.focus_distance = ft
    return cam

def build_lights(sc, chars):
    for i, L in enumerate(S.get('lights', [])):
        t = L.get('type', 'area').upper(); ld = bpy.data.lights.new(f'L{i}', t)
        ld.energy = L.get('power', 500 if t != 'SUN' else 3); ld.color = L.get('color', [1, 1, 1])
        if t == 'AREA': ld.size = L.get('size', 2); ld.shape = 'DISK'
        if t == 'SPOT': ld.spot_size = math.radians(L.get('cone', 40)); ld.spot_blend = L.get('blend', 0.3)
        if L.get('volumetric') is False: ld.volume_factor = 0
        o = bpy.data.objects.new(f'L{i}', ld); sc.collection.objects.link(o); o.location = V(L.get('pos', [2, -2, 3]))
        if L.get('target') is not None:
            tr = o.constraints.new('TRACK_TO'); tr.target = make_tracker(f'L{i}_T', chars, L['target']); tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
        elif L.get('rot'): o.rotation_euler = Euler([math.radians(a) for a in L['rot']])
        fl = L.get('flicker')
        if fl:  # baked flicker keyframes
            from mathutils import noise as _n
            e0 = ld.energy
            for f in range(1, sc.frame_end + 1, 2):
                ld.energy = e0 * (1 - fl * max(0.0, _n.noise(Vector((f * 0.3, i, 0.5))))); ld.keyframe_insert('energy', frame=f)

def emissive_mat(name, color, strength, image=None, alpha_from_image=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    em.inputs['Color'].default_value = (*color, 1)
    if image:
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(image, check_existing=True)
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        nt.links.new(tex.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = (*color, 1); nt.links.new(mul.outputs[2], em.inputs['Color'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        a = tex.outputs['Alpha'] if alpha_from_image else None
        if a is not None:
            # alpha * luminance keeps black-background sprites clean
            rgb2bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tex.outputs['Color'], rgb2bw.inputs[0])
            mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(a, mm.inputs[0]); nt.links.new(rgb2bw.outputs[0], mm.inputs[1])
            fade = nt.nodes.new('ShaderNodeValue'); fade.name = 'FADE'; fade.outputs[0].default_value = 1.0
            mm2 = nt.nodes.new('ShaderNodeMath'); mm2.operation = 'MULTIPLY'; nt.links.new(mm.outputs[0], mm2.inputs[0]); nt.links.new(fade.outputs[0], mm2.inputs[1])
            nt.links.new(mm2.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m

def build_vfx(sc, chars, cam):
    fps = sc.render.fps; rnd = random.Random(7)
    for i, X in enumerate(S.get('vfx', [])):
        t = X.get('type'); f0 = int(round(X.get('start', 0) * fps)) + 1; f1 = int(round(X.get('end', X.get('start', 0) + 1) * fps)) + 1
        at = X.get('at', [0, 0, 1])
        anchor = make_tracker(f'VFX{i}_AT', chars, at) if not isinstance(at, list) else None
        loc = V(at) if isinstance(at, list) else Vector((0, 0, 0))
        if t in ('sparks', 'embers', 'dust'):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=X.get('size', 0.012 if t != 'dust' else 0.006), location=(0, 0, -50)); inst = bpy.context.object; inst.name = f'VFX{i}_P'
            col = X.get('color', [1.0, 0.55, 0.15] if t != 'dust' else [0.8, 0.75, 0.7]); inst.data.materials.append(emissive_mat(f'VFX{i}_M', col, X.get('strength', 30 if t == 'sparks' else (8 if t == 'embers' else 0.6))))
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=X.get('radius', 0.15), location=loc); em = bpy.context.object; em.name = f'VFX{i}_EMIT'
            if anchor: em.parent = anchor
            ps = em.modifiers.new('ps', 'PARTICLE_SYSTEM').particle_system; p = ps.settings
            em.show_instancer_for_render = False; em.visible_shadow = False
            p.count = X.get('count', 300); p.frame_start = f0; p.frame_end = max(f0 + 1, f1); p.lifetime = X.get('life', 0.6 if t == 'sparks' else 2.5) * fps
            p.lifetime_random = 0.5; p.emit_from = 'VOLUME'; p.render_type = 'OBJECT'; p.instance_object = inst; p.particle_size = 1; p.size_random = 0.6
            p.normal_factor = 0; p.object_align_factor = X.get('velocity', [0, 0, 2.5 if t == 'sparks' else 0.4]); p.factor_random = X.get('spread', 3.0 if t == 'sparks' else 0.6)
            p.effector_weights.gravity = 1.0 if t == 'sparks' else (-0.05 if t == 'embers' else 0.02)
            p.use_rotations = True; p.show_unborn = False; p.use_dead = False
            if t == 'sparks': p.use_die_on_collision = False
            ps.seed = i * 17 + 3
        elif t in ('sprite', 'smoke', 'flash', 'flipbook'):
            n = X.get('count', 1 if t == 'flash' else 6); imgs = X.get('images') or ([X['image']] if X.get('image') else [])
            for k in range(n):
                bpy.ops.mesh.primitive_plane_add(size=1, location=loc); pl = bpy.context.object; pl.name = f'VFX{i}_S{k}'
                if anchor: pl.parent = anchor
                img = imgs[k % len(imgs)] if imgs else None
                mat = emissive_mat(f'VFX{i}_SM{k}', X.get('color', [1, 1, 1] if t != 'flash' else [1, 0.9, 0.7]), X.get('strength', 2.0 if t == 'smoke' else 15), image=img)
                pl.data.materials.append(mat)
                tr = pl.constraints.new('TRACK_TO'); tr.target = cam; tr.track_axis = 'TRACK_Z'; tr.up_axis = 'UP_Y'
                fade = mat.node_tree.nodes.get('FADE')
                ks = f0 + int(k * X.get('stagger', 0.1) * fps); ke = ks + int(X.get('life', 1.0 if t != 'flash' else 0.15) * fps)
                s0, s1 = X.get('scale', [0.4, 2.0] if t == 'smoke' else [0.5, 1.6])
                off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1))) * X.get('jitter', 0.25)
                rise = Vector(X.get('drift', [0, 0, 0.6 if t == 'smoke' else 0]))
                for f, s, a, d in ((ks - 1, 0.001, 0.0, 0), (ks, s0, 1.0, 0), (ke, s1, 0.0, 1)):
                    pl.scale = (s, s, s); pl.keyframe_insert('scale', frame=f)
                    pl.location = (loc if not anchor else Vector((0, 0, 0))) + off + rise * d; pl.keyframe_insert('location', frame=f)
                    if fade: fade.outputs[0].default_value = a; fade.outputs[0].keyframe_insert('default_value', frame=f)
                pl.visible_shadow = False
                try: pl.visible_diffuse = False
                except Exception: pass
        elif t == 'light_pulse':  # flash light (impact)
            ld = bpy.data.lights.new(f'VFX{i}_L', 'POINT'); o = bpy.data.objects.new(f'VFX{i}_L', ld); sc.collection.objects.link(o)
            o.location = loc
            if anchor: o.parent = anchor
            ld.color = X.get('color', [1, 0.7, 0.4]); ld.shadow_soft_size = 0.2
            for f, e in ((f0 - 1, 0), (f0, X.get('power', 2000)), (f0 + int(X.get('life', 0.2) * fps), 0)):
                ld.energy = e; ld.keyframe_insert('energy', frame=f)
        else:
            REPORT['warnings'].append(f'unknown vfx type {t}')

def render(sc):
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    sc.render.filepath = os.path.join(OUT, 'frames', 'f_')
    fr = S.get('frame_range')
    if fr: sc.frame_start, sc.frame_end = fr
    if S.get('save_blend', True):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'), compress=True)
    fl = S.get('frame_list')
    if fl:  # spot-check specific frames only
        for f in fl:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, 'frames', f'f_{f:04d}.png'); bpy.ops.render.render(write_still=True)
        return
    bpy.ops.render.render(animation=True)

sc = reset(); setup_engine(sc); world(sc); build_set(sc)
chars = build_characters(sc); cam = build_camera(sc, chars); build_lights(sc, chars); build_vfx(sc, chars, cam)
REPORT['frames'] = [sc.frame_start, sc.frame_end]; REPORT['engine'] = sc.render.engine
json.dump(REPORT, open(os.path.join(OUT, 'blender_report.json'), 'w'), indent=1)
if not S.get('dry_run'): render(sc)
print('SCENE_OK', json.dumps(REPORT)[:2000])
