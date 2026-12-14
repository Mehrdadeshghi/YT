"""#244 sequence 1 — Nile bank at dusk (legend): Ameni kneels in the mud weaving three reeds into a ring, Nefret watches from a flat
stone; papyrus and reeds backlit by the setting sun, a half-built pyramid and mud-brick huts as silhouettes inland, violet sky.
Units metres, river at z 0 for y < 0, bank rises inland (+y). build(sc) → dict of handles; pose_weave()/pose_ring() set the two
staging poses and (re)build the costumes. Test: blender -b -P scripts/ring3d/nile.py -- --test OUT_DIR [--w 960 --h 540 --samples 32]"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import R, pbr, plain, link, mesh_obj, camera
HDRI = 'belfast_sunset_puresky'
SUN_DIR = Vector((-.25, 1., .045)).normalized()      # towards the sun: low, behind the pyramid (+y)

def ground_z(x, y):
    base = max(-.35, min(.55, (y - .15) * .16))
    return base + .05 * noise.noise(Vector((x * .5, y * .5, 0))) + .015 * noise.noise(Vector((x * 3, y * 3, 1)))

def bank(sc):
    nx, ny, x0, x1, y0, y1 = 120, 110, -30, 30, -3, 60
    vs = []
    for j in range(ny + 1):
        yy = y0 + (y1 - y0) * (j / ny) ** 1.6       # dense near the water
        for i in range(nx + 1):
            xx = x0 + (x1 - x0) * i / nx; vs.append((xx, yy, ground_z(xx, yy)))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    wet = pbr('nile_mud', 'brown_mud_02', 1.2, tint=(.55, .42, .3), rough_mul=.5, sat=1.1)
    o = mesh_obj('bank', vs, fs, wet, sc)
    for p in o.data.polygons: p.use_smooth = True
    return o

def water(sc):
    m = bpy.data.materials.new('nile_water'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (.045, .038, .022, 1); b.inputs['Roughness'].default_value = .06; b.inputs['IOR'].default_value = 1.33
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 4
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 3.5, 1); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(wv.outputs['Fac'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .07; bp.inputs['Distance'].default_value = .02; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return mesh_obj('water', [(-400, -400, 0), (400, -400, 0), (400, 0.6, 0), (-400, 0.6, 0)], [(0, 1, 2, 3)], m, sc)

def reed_mat():
    m = bpy.data.materials.new('reed'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    om = N.new('ShaderNodeObjectInfo'); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.09, .16, .03, 1); cr.color_ramp.elements[1].color = (.30, .34, .08, 1)
    L.new(om.outputs['Random'], cr.inputs['Fac']); ac = N.new('ShaderNodeAttribute'); ac.attribute_name = 'tone'; mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1
    cr2 = N.new('ShaderNodeValToRGB'); cr2.color_ramp.elements[0].color = (.55, .5, .35, 1); cr2.color_ramp.elements[1].color = (1.15, 1.05, .8, 1); L.new(ac.outputs['Fac'], cr2.inputs['Fac'])
    L.new(cr.outputs['Color'], mx.inputs['Color1']); L.new(cr2.outputs['Color'], mx.inputs['Color2']); L.new(mx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .55; b.inputs['Subsurface Weight'].default_value = 0
    tr = N.new('ShaderNodeBsdfTranslucent'); L.new(mx.outputs['Color'], tr.inputs['Color'])
    mxs = N.new('ShaderNodeMixShader'); mxs.inputs['Fac'].default_value = .38; L.new(b.outputs[0], mxs.inputs[1]); L.new(tr.outputs[0], mxs.inputs[2])
    L.new(mxs.outputs[0], N['Material Output'].inputs['Surface']); return m

def reeds(sc, rng, avoid):
    """papyrus (3-sided stalks with an umbel of threads) and flat reed blades in clumps along the waterline"""
    vs, fs, tone = [], [], []
    def strip(pts, w0, w1, side, t):
        base = len(vs); n = len(pts)
        for k, p in enumerate(pts):
            w = w0 + (w1 - w0) * k / (n - 1); vs.append(p - side * w); vs.append(p + side * w); tone.extend((t, t))
        for k in range(n - 1): fs.append((base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2))
    for c in range(420):
        cx = rng.uniform(-22, 22); cy = rng.uniform(-1.4, 1.6) if rng.random() < .8 else rng.uniform(1.6, 6)
        if any((cx - ax) ** 2 + (cy - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid): continue
        for s in range(rng.randint(14, 40)):
            x, y = cx + rng.gauss(0, .35), cy + rng.gauss(0, .25); z0 = ground_z(x, y) - .05
            h = rng.uniform(1.4, 3.2); lean = Vector((rng.gauss(0, .12), rng.gauss(0, .12) + .05, 0)); t = rng.random()
            pts = [Vector((x, y, z0)) + Vector((0, 0, h * k / 7)) + lean * (h * (k / 7) ** 2) for k in range(8)]
            ang = rng.uniform(0, math.pi); side = Vector((math.cos(ang), math.sin(ang), 0))
            if rng.random() < .55:   # papyrus: stalk + umbel
                strip(pts, .016, .008, side, t); strip(pts, .016, .008, Vector((-side.y, side.x, 0)), t)
                tip = pts[-1]
                for u in range(rng.randint(40, 70)):
                    a = rng.uniform(0, 2 * math.pi); el = rng.uniform(.25, 1.1); ln = rng.uniform(.22, .45)
                    d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
                    q = [tip + d * ln * k / 3 + Vector((0, 0, -.05 * (k / 3) ** 2)) for k in range(4)]
                    strip(q, .004, .0012, Vector((-d.y, d.x, 0)).normalized() if d.xy.length > .01 else side, t)
            else:                    # flat reed blade, curving over
                bend = Vector((rng.gauss(0, .5), rng.gauss(0, .5), 0)); q = [p + bend * ((k / 7) ** 2.2) * .5 for k, p in enumerate(pts)]
                strip(q, .02, .003, side, t)
    me = bpy.data.meshes.new('reeds'); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    at = me.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', tone)
    o = bpy.data.objects.new('reeds', me); link(o, sc); me.materials.append(reed_mat())
    for p in me.polygons: p.use_smooth = True
    return o

def pyramid(sc):
    """unfinished pyramid far inland (base 140 m, built to 52 m, flat working top, a mud-brick ramp) + mud-brick village"""
    stone = pbr('pyr_stone', 'sandstone_blocks_05', 3.5, tint=(.9, .8, .65))
    b, h, top, cx, cy = 115, 85, 115 * (1 - 85 / 146), -160, 900
    vs = [(cx - b, cy - b, 0), (cx + b, cy - b, 0), (cx + b, cy + b, 0), (cx - b, cy + b, 0),
          (cx - top, cy - top, h), (cx + top, cy - top, h), (cx + top, cy + top, h), (cx - top, cy + top, h)]
    mesh_obj('pyramid', vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], stone, sc)
    mud = pbr('mudbrick', 'clay_plaster', 1.5, tint=(.75, .6, .45))
    mesh_obj('ramp', [(cx - 30, cy - b - 200, 0), (cx - 10, cy - b - 200, 0), (cx - 10, cy - top, h), (cx - 30, cy - top, h)], [(0, 1, 2, 3)], mud, sc)
    rng = random.Random(7)
    for k in range(26):   # huts: mud-brick boxes with a low parapet roof
        x, y = rng.uniform(-60, 40), rng.uniform(70, 160); w, d, hh = rng.uniform(2.5, 5), rng.uniform(2.5, 4), rng.uniform(2, 2.8)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, ground_z(x, y) + hh / 2 - .1)); o = bpy.context.active_object; o.scale = (w, d, hh); o.name = f'hut{k}'
        o.rotation_euler.z = rng.uniform(-.3, .3); o.data.materials.append(mud)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y - d / 2 - .01, ground_z(x, y) + .75)); dr = bpy.context.active_object; dr.scale = (.7, .05, 1.5)
        dr.rotation_euler.z = o.rotation_euler.z; dr.data.materials.append(plain('door', (.01, .008, .006), .9))

def haze(sc):
    """thin warm air between the bank and the horizon (sun shafts, pyramid in haze)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 900, 120)); v = bpy.context.active_object; v.name = 'haze'; v.scale = (3000, 1800, 240)
    m = bpy.data.materials.new('haze'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF'])
    pv = N.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = .0005; pv.inputs['Color'].default_value = (1, .75, .55, 1); pv.inputs['Anisotropy'].default_value = .6
    L.new(pv.outputs[0], N['Material Output'].inputs['Volume']); v.data.materials.append(m); v.visible_shadow = False

def build(sc):
    rng = random.Random(244)
    env = kit.world_sky(sc, SUN_DIR, strength=.6, air=1.2, dust=3.5)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 7; sun.color = (1, .58, .32); sun.angle = R(1.2)
    so = bpy.data.objects.new('sun', sun); link(so, sc); so.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()
    bank(sc); water(sc); pyramid(sc); haze(sc)
    st = kit.gltf('namaqualand_boulder_02', loc=(1.05, 1.15, ground_z(1.05, 1.15) - .1), rot=(0, 0, R(30)), scale=.55)
    reeds(sc, rng, avoid=[(.5, .8, 1.9), (-1.6, -2.4, 1.6), (-.6, -.9, 1.0), (.1, -.4, .8)])
    H = {'stone': st, 'env': env}
    H['ameni'] = kit.person('ameni'); H['nefret'] = kit.person('nefret')
    H['linen'] = kit.cloth('linen_white', 'rough_linen', (1.0, .95, .86), .18)
    H['linen_cream'] = kit.cloth('linen_cream', 'rough_linen', (.82, .72, .55), .18, wrinkle=.6)
    H['reed_m'] = reed_mat()
    return H

def settle(rig, ground):
    """drop the rig so its lowest knee/foot/shin point touches ground z"""
    pts = [kit.bone_world(rig, b, t) for b in ('calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r') for t in (False, True)]
    rig.location.z += ground - min(p.z for p in pts) + .045; bpy.context.view_layer.update()

def costumes(H):
    for n in [o.name for o in bpy.data.objects if o.name.startswith('cos_')]: bpy.data.objects.remove(bpy.data.objects[n])
    a, n = H['ameni'], H['nefret']
    hl, hr = kit.bone_world(a, 'thigh_l'), kit.bone_world(a, 'thigh_r'); waist = kit.bone_world(a, 'spine_02').z
    # shendyt: a wrapped linen kilt from the waist to mid-thigh
    kit.garment(a, 'cos_ameni_kilt', ['pelvis', 'thigh_l', 'thigh_r', 'spine_01'], H['linen'], offset=.012, voxel=.01,
                keep=lambda v: v.z < waist and min((v - hl).length, (v - hr).length) < .30)
    # sheath dress: from under the arms to the ankles, legs merged into one skirt by the remesh
    kit.garment(n, 'cos_nefret_dress', ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r'], H['linen_cream'],
                offset=.02, voxel=.022, smooth=20)

def frame_vecs(rig):
    from mathutils import Matrix
    m = Matrix.Rotation(rig.rotation_euler.z, 3, 'Z'); return m @ Vector((0, -1, 0)), m @ Vector((1, 0, 0))   # forward, rig's left

def hands_front(rig, reach, dz, spread):
    """IK both hands to a point in front of the chest (weaving / holding), elbows out to the sides"""
    F, S = frame_vecs(rig); c = kit.bone_world(rig, 'spine_03')
    for side, sg in (('l', 1), ('r', -1)):
        kit.ik(rig, f'hand_{side}', c + F * reach + S * sg * spread + Vector((0, 0, dz)), chain=3, pole=c + S * sg * .6 - F * .2 + Vector((0, 0, -.4)), pole_angle=0)

def clear_props():
    for n in [o.name for o in bpy.data.objects if o.name.startswith(('prop_', 'cos_')) or o.name.endswith(('_ik', '_pole'))]: bpy.data.objects.remove(bpy.data.objects[n])

def strands(name, pts_list, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0016; cu.bevel_resolution = 2
    for pts in pts_list:
        sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for k, p in enumerate(pts): sp.points[k].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); link(o); cu.materials.append(mat); return o

def reset(rig):
    for b in rig.pose.bones:
        b.rotation_mode = 'XYZ'; b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
        for c in list(b.constraints): b.constraints.remove(c)

def pose_weave(H):
    clear_props(); reset(H['ameni']); reset(H['nefret'])
    a, n = H['ameni'], H['nefret']; a['pose'] = 'kneel'
    a.location = (.15, .55, 0); a.rotation_euler = (0, 0, R(17))      # kneeling at the water's edge, side-on to Nefret
    kit.pose(a, {'thigh_l': (-70, 0, 4), 'thigh_r': (-70, 0, -4), 'calf_l': (150, 0, 0), 'calf_r': (150, 0, 0), 'foot_l': (40, 0, 0), 'foot_r': (40, 0, 0),
                 'spine_01': (14, 0, 0), 'spine_02': (8, 0, 0), 'neck_01': (14, 0, 0), 'head': (12, 0, 0)})
    settle(a, kit.bone_world(a, 'calf_l').z * 0 + ground_z(.15, .55))
    hands_front(a, .30, -.26, .06)
    kit.fist(a, 'l', 45); kit.fist(a, 'r', 45)
    n['pose'] = 'sit'; n.location = (1.05, 1.2, 0); n.rotation_euler = (0, 0, R(-54))
    kit.pose(n, {'thigh_l': (-88, 0, 3), 'thigh_r': (-88, 0, -3), 'calf_l': (95, 0, 0), 'calf_r': (90, 0, 0), 'spine_01': (6, 0, 0), 'head': (8, 0, 0),
                 'upperarm_l': (20, 0, -10), 'upperarm_r': (20, 0, 10), 'lowerarm_l': (30, 0, 0), 'lowerarm_r': (30, 0, 0)})
    seat = kit.bone_world(n, 'pelvis'); n.location.z += (ground_z(1.05, 1.2) + .5) - seat.z + .08; bpy.context.view_layer.update()
    costumes(H)
    # the half-woven ring between his fingertips, three loose reed ends hanging from it
    tl, tr = kit.bone_world(a, 'index_03_l', True), kit.bone_world(a, 'index_03_r', True); mid = (tl + tr) / 2 + Vector((0, 0, .012))
    rg = kit.reed_ring('prop_reedring', mat=H['reed_m']); rg.location = mid; rg.rotation_euler = (R(80), 0, a.rotation_euler.z)
    sv = (tr - tl).normalized()
    strands('prop_reedends', [[mid + sv * (.012 + .02 * k) + Vector((0, 0, -.03 * k * k)) + sv.cross(Vector((0, 0, 1))) * (.006 * (i - 1)) for k in range(6)] for i in range(3)], H['reed_m'])

def pose_ring(H):
    """Ameni kneels on one knee in front of Nefret on her stone, holds her left hand and slides the reed ring onto the ring finger"""
    clear_props(); reset(H['ameni']); reset(H['nefret'])
    a, n = H['ameni'], H['nefret']
    n['pose'] = 'sit'; n.location = (1.05, 1.2, 0); n.rotation_euler = (0, 0, R(-54))
    kit.pose(n, {'thigh_l': (-88, 0, 3), 'thigh_r': (-88, 0, -3), 'calf_l': (95, 0, 0), 'calf_r': (90, 0, 0), 'spine_01': (4, 0, 0), 'head': (16, 0, 0),
                 'upperarm_r': (20, 0, 10), 'lowerarm_r': (30, 0, 0)})
    seat = kit.bone_world(n, 'pelvis'); n.location.z += (ground_z(1.05, 1.2) + .5) - seat.z + .08; bpy.context.view_layer.update()
    F, S = frame_vecs(n); sh = kit.bone_world(n, 'upperarm_l')
    hand = sh + F * .42 + S * .05 + Vector((0, 0, -.22))      # her left hand held out, palm down
    kit.ik(n, 'lowerarm_l', hand, chain=2, pole=sh + S * .5 + Vector((0, 0, -.5)))   # hand continues the forearm: held out flat
    kit.pose(n, {'hand_l': (0, 0, -8)})
    for f in ('index', 'middle', 'ring', 'pinky'): kit.pose(n, {f'{f}_01_l': (8, 0, 0), f'{f}_02_l': (6, 0, 0)})
    a['pose'] = 'kneel1'; a.location = n.location + F * .78 + Vector((0, 0, -n.location.z)); a.rotation_euler = (0, 0, n.rotation_euler.z + R(180))
    kit.pose(a, {'thigh_l': (-85, 0, 0), 'calf_l': (88, 0, 0), 'thigh_r': (-5, 0, -4), 'calf_r': (100, 0, 0), 'foot_r': (50, 0, 0),
                 'spine_01': (10, 0, 0), 'spine_02': (6, 0, 0), 'head': (-6, 0, 0)})
    settle(a, ground_z(a.location.x, a.location.y))
    hp = kit.bone_world(n, 'hand_l')
    kit.ik(a, 'hand_r', hp + Vector((0, 0, -.035)) - F * .02, chain=3, pole=kit.bone_world(a, 'spine_03') - frame_vecs(a)[1] * .6 + Vector((0, 0, -.4)))   # cradles her hand
    kit.ik(a, 'hand_l', kit.bone_world(n, 'ring_02_l') - frame_vecs(a)[0] * .02 + Vector((0, 0, .02)), chain=3, pole=kit.bone_world(a, 'spine_03') + frame_vecs(a)[1] * .6 + Vector((0, 0, -.4)))
    kit.fist(a, 'r', 25); kit.fist(a, 'l', 35, fingers=('middle', 'ring', 'pinky')); kit.pose(a, {'index_01_l': (20, 0, 0), 'thumb_02_l': (25, 0, 0)})
    costumes(H)
    rg = kit.reed_ring('prop_reedring', r=.0088, mat=H['reed_m']); kit.on_finger(rg, n, 'l', '01', .5)
    H['ring'] = rg

if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    arg = lambda k, d: A[A.index(k) + 1] if k in A else d
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    kit.render_setup(sc, int(arg('--w', 960)), int(arg('--h', 540)), int(arg('--samples', 32)))
    H = build(sc); (pose_ring if '--ring' in A else pose_weave)(H)
    out = arg('--test', '/tmp/nile')
    os.makedirs(out, exist_ok=True)
    cams = {'wide': ((-2.2, -3.4, .75), (.5, .9, .55), 32, 8), 'couple': ((-.9, -1.3, .62), (.55, .85, .6), 50, 4),
            'hands': ((.2, .05, .62), (.12, .5, .5), 70, 2.8), 'far': ((-14, -22, 2.5), (-10, 60, 8), 35, None)}
    hc = (kit.bone_world(H['ameni'], 'hand_l') + kit.bone_world(H['ameni'], 'hand_r')) / 2; print('hands at', tuple(round(x, 2) for x in hc))
    F, Sd = frame_vecs(H['ameni'])
    cams['hands'] = (hc + F * .55 + Sd * .25 + Vector((0, 0, .18)), hc, 70, 2.8)
    if '--ring' in A:
        rp = H['ring'].matrix_world.translation; Fn, Sn = frame_vecs(H['nefret'])
        print('ring at', tuple(round(x, 3) for x in rp), 'hand', tuple(round(x, 3) for x in kit.bone_world(H['nefret'], 'hand_l')))
        fd = (kit.bone_world(H['nefret'], 'ring_01_l', True) - kit.bone_world(H['nefret'], 'ring_01_l')).normalized()
        sd = fd.cross(Vector((0, 0, 1))).normalized()
        cams = {'ringclose': (rp + sd * .16 + fd * .05 + Vector((0, 0, .04)), rp, 100, 5.6), 'ringclose2': (rp - sd * .16 + fd * .05 + Vector((0, 0, .04)), rp, 100, 5.6), 'ringmid': (rp + Sn * 1.3 + Fn * .4 + Vector((0, 0, .25)), rp + Vector((0, 0, .25)), 40, 4),
                'ringwide': ((-1.4, -1.6, .7), rp + Vector((0, 0, .2)), 35, 6)}
    for k, (loc, tgt, lens, f) in cams.items():
        if A and '--cams' in A and k not in arg('--cams', '').split(','): continue
        sc.camera = camera(k, loc, tgt, lens, f); sc.render.filepath = f'{out}/nile_{k}.jpg'; bpy.ops.render.render(write_still=True); print('wrote', k, flush=True)
