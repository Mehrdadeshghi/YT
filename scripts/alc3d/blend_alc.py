"""#243 animation test in Blender/Cycles (owner 13.12.2026: graphics must reach Simplicissimus quality). Builds two scenes from data:
 night: Alcatraz at night (OSM island + buildings, scripts/alc3d/alc.json + out/alc3d_terrain.npy), CC0 Poly Haven materials (out/ph, see
        fetch_assets.py), depth haze, sweeping searchlight beams, glossy bay, San Francisco lights, the raft with three men paddling away.
 desk:  the paper map (scripts/explainer/ep243/bay.jpg) on a wooden desk; pins drop, the planned route grows.
Same timeline as scripts/alc3d/world.js (30 fps, cut at 7.4 s, 15 s). Also writes the 2D screen anchors for the label overlay.
Run: blender -b -P scripts/alc3d/blend_alc.py -- --out DIR [--frames 1-450 | 10,80,200] [--w 1920 --h 1080 --samples 48] [--shard k --of n]"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: A[A.index(k) + 1] if k in A else d
OUT, W, H, SAMPLES = opt('--out', 'out/alc3d_frames'), int(opt('--w', 960)), int(opt('--h', 540)), int(opt('--samples', 32))
FPS, CUT, END = 30, 7.4, 15.0
NF = int(END * FPS)
fr = opt('--frames', f'1-{NF}')
FRAMES = list(range(int(fr.split('-')[0]), int(fr.split('-')[1]) + 1)) if '-' in fr else [int(x) for x in fr.split(',')]
k, n = int(opt('--shard', 0)), int(opt('--of', 1)); FRAMES = FRAMES[k::n]
ROOT = os.getcwd(); D = json.load(open(f'{ROOT}/scripts/alc3d/alc.json')); TER = np.load(f'{ROOT}/out/alc3d_terrain.npy')[0]; TJ = json.load(open(f'{ROOT}/out/alc3d_terrain.json'))
PH = f'{ROOT}/out/ph'
clamp = lambda x, a=0., b=1.: min(b, max(a, x)); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(clamp((x - a) / (b - a))); lerp = lambda a, b, u: a + (b - a) * u
B = lambda x, z, y=0.: Vector((x, -z, y))       # data (x east, z south, y up) -> Blender (X east, Y north, Z up)
def hgt(x, z):
    i, j = (z - TJ['z0']) / TJ['step'], (x - TJ['x0']) / TJ['step']
    i0, j0 = int(clamp(math.floor(i), 0, TJ['nz'] - 2)), int(clamp(math.floor(j), 0, TJ['nx'] - 2)); fi, fj = clamp(i - i0), clamp(j - j0)
    return float(TER[i0, j0] * (1 - fi) * (1 - fj) + TER[i0, j0 + 1] * (1 - fi) * fj + TER[i0 + 1, j0] * fi * (1 - fj) + TER[i0 + 1, j0 + 1] * fi * fj)

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------- materials ----------------
def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr_nodes(N, L, tex, scale, tint=None, rough_mul=1., sat=1.):
    """box-projected PBR nodes from a Poly Haven set (object coordinates in metres / scale) in tree N/L; returns its BSDF"""
    bsdf = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def t(kind, nc):
        x = N.new('ShaderNodeTexImage'); x.image = img(f'{PH}/{tex}_{kind}.jpg', nc); x.projection = 'BOX'; x.projection_blend = .3; L.new(mp.outputs['Vector'], x.inputs['Vector']); return x
    col = t('diff', False).outputs['Color']
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; L.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if tint: mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1; L.new(col, mx.inputs['Color1']); mx.inputs['Color2'].default_value = (*tint, 1); col = mx.outputs['Color']
    L.new(col, bsdf.inputs['Base Color'])
    rm = N.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul; L.new(t('rough', True).outputs['Color'], rm.inputs[0]); L.new(rm.outputs[0], bsdf.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); L.new(t('nor', True).outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return bsdf, col
def pbr(name, tex, scale, extra=None, tint=None, rough_mul=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF'])
    bsdf, col = pbr_nodes(N, L, tex, scale, tint, rough_mul); L.new(bsdf.outputs[0], N['Material Output'].inputs['Surface'])
    if extra: extra(m, N, L, bsdf, col)
    return m
def emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface']); return m
def plain(name, color, rough=.6, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m

def terrain_mat():
    """grass/rock on the plateau, cliff rock on steep faces (by the geometry normal)"""
    m = bpy.data.materials.new('terrain'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; out = N['Material Output']; N.remove(N['Principled BSDF'])
    b1, _ = pbr_nodes(N, L, 'cliff_side', 14, (.5, .52, .56), sat=.35); b2, _ = pbr_nodes(N, L, 'aerial_grass_rock', 14, (.45, .5, .42), sat=.6)
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .08; ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(sep.outputs['Z'], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[1])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 1.15; ramp.color_ramp.elements[1].position = 1.4; L.new(ad.outputs[0], ramp.inputs['Fac'])
    mix = N.new('ShaderNodeMixShader'); L.new(ramp.outputs['Color'], mix.inputs['Fac']); L.new(b1.outputs[0], mix.inputs[1]); L.new(b2.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs['Surface'])
    return m

def building_mat(lit):
    """concrete walls, windows from a brick pattern on metre UVs; some windows lit warm, none on roofs"""
    def extra(m, N, L, bsdf, col):
        uv = N.new('ShaderNodeUVMap'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .55
        br.inputs['Brick Width'].default_value = 2.4; br.inputs['Row Height'].default_value = 3.3; br.offset = 0; br.squash = 1
        br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); L.new(uv.outputs['UV'], br.inputs['Vector'])
        geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0]); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sep.outputs['Z'], ab.inputs[0])
        wall = N.new('ShaderNodeMath'); wall.operation = 'LESS_THAN'; wall.inputs[1].default_value = .5; L.new(ab.outputs[0], wall.inputs[0])
        win = N.new('ShaderNodeMath'); win.operation = 'SUBTRACT'; win.inputs[0].default_value = 1; L.new(br.outputs['Fac'], win.inputs[1])
        wm = N.new('ShaderNodeMath'); wm.operation = 'MULTIPLY'; L.new(win.outputs[0], wm.inputs[0]); L.new(wall.outputs[0], wm.inputs[1])
        rgb = N.new('ShaderNodeRGBToBW'); L.new(br.outputs['Color'], rgb.inputs[0]); on = N.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; on.inputs[1].default_value = 1 - lit; L.new(rgb.outputs[0], on.inputs[0])
        em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; L.new(wm.outputs[0], em.inputs[0]); L.new(on.outputs[0], em.inputs[1])
        es = N.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 6.0; L.new(em.outputs[0], es.inputs[0])
        bsdf.inputs['Emission Color'].default_value = (1, .58, .25, 1); L.new(es.outputs[0], bsdf.inputs['Emission Strength'])
        dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'; L.new(wm.outputs[0], dark.inputs['Factor']); L.new(col, dark.inputs['A']); dark.inputs['B'].default_value = (.02, .02, .025, 1); L.new(dark.outputs['Result'], bsdf.inputs['Base Color'])
    return pbr(f'bld{lit}', 'concrete_wall_008', 3, extra, tint=(.85, .82, .76))

# ---------------- night scene ----------------
night = bpy.data.scenes.new('night'); bpy.context.window.scene = night
def link(o, sc=None): (sc or bpy.context.scene).collection.objects.link(o); return o
def mesh_obj(name, verts, faces, mat=None, sc=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(o, sc)

# terrain
nz, nx, st = TJ['nz'], TJ['nx'], TJ['step']
vs = [B(TJ['x0'] + j * st, TJ['z0'] + i * st, float(TER[i, j])) for i in range(nz) for j in range(nx)]
fs = [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(nz - 1) for j in range(nx - 1)]
terr = mesh_obj('terrain', vs, fs, terrain_mat())
for p in terr.data.polygons: p.use_smooth = True

# boulders along the coastline
rk = pbr('boulder', 'coast_land_rocks_01', 2.5, tint=(.55, .53, .5))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); proto = bpy.context.active_object; proto.data.materials.append(rk)
tx = bpy.data.textures.new('bn', 'CLOUDS'); tx.noise_scale = .6; dm = proto.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = .45
bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth(); proto.hide_render = True; proto.hide_viewport = True
P = D['island']; rnd = np.random.default_rng(5); kcount = 0
for i in range(len(P)):
    (ax, az), (bx, bz) = P[i], P[(i + 1) % len(P)]; L_ = math.hypot(bx - ax, bz - az); s = 0.
    while s < L_:
        u = s / L_; x, z = lerp(ax, bx, u) + rnd.uniform(-2.5, 2.5), lerp(az, bz, u) + rnd.uniform(-2.5, 2.5); sc = .6 + rnd.random() ** 2 * 2.6
        o = proto.copy(); o.hide_render = o.hide_viewport = False; o.location = B(x, z, rnd.uniform(-.6, .2)); o.scale = (sc * rnd.uniform(.8, 1.3), sc * rnd.uniform(.8, 1.3), sc * rnd.uniform(.5, .9)); o.rotation_euler = Euler(rnd.uniform(0, 6.3, 3)); link(o); kcount += 1; s += 2.0

# buildings
LIT = {'Main Prison': .22, 'Building 64': .3, 'Administration Block': .3}
mats = {}
BLD = {}
for b in D['buildings']:
    lit = 0 if b['ruin'] else LIT.get(b['name'], .16)
    if lit not in mats: mats[lit] = building_mat(lit) if not b['ruin'] else pbr('ruin', 'concrete_wall_008', 3, tint=(.45, .42, .38))
    ring = b['ring']; cx, cz = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    base = max(min(hgt(x, z) for x, z in ring), hgt(cx, cz) - 3) - .5
    bm = bmesh.new(); vv = [bm.verts.new(B(x, z, base)) for x, z in ring]; f = bm.faces.new(vv); bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.z < 0: f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, b['h']))
    me = bpy.data.meshes.new(b['name'] or 'b'); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(b['name'] or 'b', me)); me.materials.append(mats[lit])
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    BLD[b['name']] = (Vector((cx, -cz, base + b['h'])), base)
wt = BLD.get('Water Tower')
if wt:
    c, base = wt; met = plain('tank', (.75, .73, .68), .5)
    bpy.ops.mesh.primitive_cylinder_add(radius=5.5, depth=6, location=(c.x, c.y, base + 22)); bpy.context.active_object.data.materials.append(met)
    for i in range(6):
        a = i / 6 * 6.283; bpy.ops.mesh.primitive_cylinder_add(radius=.3, depth=20, location=(c.x + math.cos(a) * 5, c.y + math.sin(a) * 5, base + 10)); bpy.context.active_object.data.materials.append(met)

# world: night HDRI, very dim + haze volume around the island
wd = bpy.data.worlds.new('w'); night.world = wd; wd.use_nodes = True; N, L = wd.node_tree.nodes, wd.node_tree.links
envt = N.new('ShaderNodeTexEnvironment'); envt.image = img(f'{PH}/kloppenheim_02_puresky.hdr'); N['Background'].inputs['Strength'].default_value = .3; L.new(envt.outputs['Color'], N['Background'].inputs['Color'])
mapw = N.new('ShaderNodeMapping'); tcw = N.new('ShaderNodeTexCoord'); L.new(tcw.outputs['Generated'], mapw.inputs['Vector']); L.new(mapw.outputs['Vector'], envt.inputs['Vector']); mapw.inputs['Rotation'].default_value[2] = 2.2
# depth haze as a compositor mist pass (a volume box showed its edges in the water reflection as a dark 'mountain')
night.view_layers[0].use_pass_mist = True; wd.mist_settings.start = 350; wd.mist_settings.depth = 6000; wd.mist_settings.falloff = 'QUADRATIC'
night.use_nodes = True; ct = night.node_tree; ct.nodes.clear(); rl = ct.nodes.new('CompositorNodeRLayers'); co = ct.nodes.new('CompositorNodeComposite')
mx_ = ct.nodes.new('CompositorNodeMixRGB'); mx_.inputs[2].default_value = (.035, .045, .07, 1); mf = ct.nodes.new('CompositorNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = .75
ct.links.new(rl.outputs['Mist'], mf.inputs[0]); ct.links.new(mf.outputs[0], mx_.inputs[0]); ct.links.new(rl.outputs['Image'], mx_.inputs[1]); ct.links.new(mx_.outputs[0], co.inputs['Image'])

# moon
bpy.ops.object.light_add(type='SUN'); moon = bpy.context.active_object; moon.data.energy = .6; moon.data.color = (.62, .72, 1.); moon.data.angle = math.radians(.6)
moon.rotation_euler = Euler((math.radians(68), 0, math.radians(-150)))   # low, from the north-west

# water: dark glossy with moving ripples (4D noise bump)
bpy.ops.mesh.primitive_plane_add(size=400000, location=(0, 0, 0)); water = bpy.context.active_object
wm_ = bpy.data.materials.new('water'); wm_.use_nodes = True; wN, wL = wm_.node_tree.nodes, wm_.node_tree.links; wb = wN['Principled BSDF']
wb.inputs['Base Color'].default_value = (.004, .012, .022, 1); wb.inputs['Roughness'].default_value = .035; wb.inputs['IOR'].default_value = 1.33; wb.inputs['Specular IOR Level'].default_value = .6
wtc = wN.new('ShaderNodeTexCoord'); wno = wN.new('ShaderNodeTexNoise'); wno.noise_dimensions = '4D'; wno.inputs['Scale'].default_value = .35; wno.inputs['Detail'].default_value = 6; wno.inputs['Roughness'].default_value = .6
wL.new(wtc.outputs['Object'], wno.inputs['Vector']); wbump = wN.new('ShaderNodeBump'); wbump.inputs['Strength'].default_value = .25; wbump.inputs['Distance'].default_value = .4; wL.new(wno.outputs['Fac'], wbump.inputs['Height']); wL.new(wbump.outputs['Normal'], wb.inputs['Normal'])
water.data.materials.append(wm_); WNOISE = wno

# distant city (south) and the Golden Gate (west): warm points
city = emit('city', (1., .78, .5), 25); vs, fs = [], []
for i in range(2400):
    x = rnd.uniform(-3500, 3500); z = 2050 + rnd.random() * 900; y = 4 + rnd.random() * 30 + 60 * (math.sin(x * .0013) + 1); s = rnd.uniform(1.5, 4)
    b0 = len(vs); vs += [B(x + dx * s, z + dz * s, y + dy * s) for dx in (0, 1) for dz in (0, 1) for dy in (0, 1)]; fs += [(b0, b0 + 1, b0 + 3, b0 + 2), (b0 + 4, b0 + 6, b0 + 7, b0 + 5), (b0, b0 + 4, b0 + 5, b0 + 1), (b0 + 2, b0 + 3, b0 + 7, b0 + 6), (b0, b0 + 2, b0 + 6, b0 + 4), (b0 + 1, b0 + 5, b0 + 7, b0 + 3)]
CITY = mesh_obj('city', vs, fs, city); CITY.hide_render = '--nocity' in A
red = emit('red', (1, .15, .08), 60); amber = emit('amber', (1, .7, .4), 40)
for (x, z) in ((-4300, 1400), (-4500, 2900)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=4, location=B(x, z, 225)); bpy.context.active_object.data.materials.append(red)
for i in range(31):
    u = i / 30; bpy.ops.mesh.primitive_uv_sphere_add(radius=2.2, location=B(lerp(-4300, -4500, u), lerp(1400, 2900, u), 70 + 150 * (2 * u - 1) ** 2)); bpy.context.active_object.data.materials.append(amber)

# lighthouse lamp + searchlights (spot lights cut beams into the haze)
lamp = emit('lamp', (1, .93, .78), 80)
def lamp_ball(pos, r): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pos); bpy.context.active_object.data.materials.append(lamp)
lh = BLD.get('Alcatraz Island Lighthouse')
if lh: lamp_ball(lh[0] + Vector((0, 0, 1.5)), 1.4); bpy.ops.object.light_add(type='POINT', location=lh[0] + Vector((0, 0, 1.5))); bpy.context.active_object.data.energy = 4e4; bpy.context.active_object.data.color = (1, .85, .6)
SEARCH = []
for name, off, ph, sp in (('Guard Tower', (0, 0, 1), 0., .35), ('Main Prison', (30, 6, 1.5), 2.2, -.28)):
    if name not in BLD: continue
    pos = BLD[name][0] + Vector(off); lamp_ball(pos, .9)
    bpy.ops.object.light_add(type='SPOT', location=pos); s = bpy.context.active_object; s.data.energy = 6e6; s.data.spot_size = math.radians(7); s.data.spot_blend = .35; s.data.color = (1, .95, .84); s.data.shadow_soft_size = .3
    # visible beam: additive cone (emission + transparent), bright core fading along its length
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=210 * math.tan(math.radians(3.5)), radius2=0, depth=210, end_fill_type='NOTHING', location=(0, 0, -105))
    cone = bpy.context.active_object; bpy.ops.object.transform_apply(location=True); cone.parent = s; cone.location = (0, 0, 0)
    bm_ = bpy.data.materials.new('beam'); bm_.use_nodes = True; bN, bL = bm_.node_tree.nodes, bm_.node_tree.links; bN.remove(bN['Principled BSDF'])
    tr, em, ad = bN.new('ShaderNodeBsdfTransparent'), bN.new('ShaderNodeEmission'), bN.new('ShaderNodeAddShader'); em.inputs['Color'].default_value = (.85, .88, 1, 1)
    gco = bN.new('ShaderNodeTexCoord'); sz_ = bN.new('ShaderNodeSeparateXYZ'); bL.new(gco.outputs['Generated'], sz_.inputs[0])
    lw = bN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = bN.new('ShaderNodeMath'); fc.operation = 'POWER'; fc.inputs[1].default_value = 2.5
    inv = bN.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; bL.new(lw.outputs['Facing'], inv.inputs[1]); bL.new(inv.outputs[0], fc.inputs[0])
    m1 = bN.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; bL.new(fc.outputs[0], m1.inputs[0]); bL.new(sz_.outputs['Z'], m1.inputs[1])
    m2 = bN.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 1.4; bL.new(m1.outputs[0], m2.inputs[0]); bL.new(m2.outputs[0], em.inputs['Strength'])
    bL.new(tr.outputs[0], ad.inputs[0]); bL.new(em.outputs[0], ad.inputs[1]); bL.new(ad.outputs[0], bN['Material Output'].inputs['Surface']); cone.data.materials.append(bm_)
    cone.visible_shadow = False; cone.visible_diffuse = False; cone.visible_glossy = False
    SEARCH.append((s, ph, sp))

# raft + men
NE = Vector((.72, 0, -.69)).normalized()
pw = BLD.get('Powerhouse'); sx, sz = (pw[0].x, -pw[0].y) if pw else (60, -120)
def inside(x, z):
    c = False
    for i in range(len(P)):
        (xi, zi), (xj, zj) = P[i], P[i - 1]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi: c = not c
    return c
while inside(sx, sz): sx += NE.x; sz += NE.z
SHORE = Vector((sx, sz))
raft_xz = lambda t: SHORE + Vector((NE.x, NE.z)) * (9 + max(0, t - .5) * 1.9)
rub, cloth, skin, wood = plain('rubber', (.03, .03, .028), .45), plain('cloth', (.05, .07, .11), .9), plain('skin', (.42, .26, .18), .55), plain('wood', (.3, .2, .11), .7)
RAFT = bpy.data.objects.new('raft', None); link(RAFT)
def part(o, mat, parent):
    o.data.materials.append(mat); o.parent = parent; return o
for (l, x, y, rz) in ((3.9, 0, .7, 0), (3.9, 0, -.7, 0), (1.1, 2.0, 0, math.pi / 2), (1.1, -2.0, 0, math.pi / 2)):
    bpy.ops.mesh.primitive_cylinder_add(radius=.21, depth=l, location=(x, y, .2), rotation=(0, math.pi / 2, rz)); o = part(bpy.context.active_object, rub, RAFT); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .1)); o = part(bpy.context.active_object, rub, RAFT); o.scale = (2, .7, .03)
# three seated rowers: organic bodies from skin-modifier skeletons (smooth limbs, no blobs); arms + paddle swing on a shoulder pivot
cap = plain('cap', (.02, .02, .025), .9)
def skin_obj(name, pts, edges, radii, mat, parent):
    me = bpy.data.meshes.new(name); me.from_pydata(pts, edges, []); o = bpy.data.objects.new(name, me); link(o); o.parent = parent
    sk = o.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True
    for v, r in zip(me.skin_vertices[0].data, radii): v.radius = (r, r * .85)
    me.skin_vertices[0].data[0].use_root = True
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2; me.materials.append(mat); return o
PADDLES = []; ROWERS = []
ROWB = f'{ROOT}/out/alc3d_rowers.blend'   # realistic MakeHuman rowers (scripts/alc3d/make_rowers.py, release alc3d-assets)
if os.path.exists(ROWB):
    with bpy.data.libraries.load(ROWB, link=False) as (src, dst): dst.collections = [c for c in src.collections if c.startswith('rower')]
    for kk, (cl, x) in enumerate(zip(dst.collections, (-1.25, 0, 1.25))):
        night.collection.children.link(cl); rig = next(o for o in cl.objects if o.type == 'ARMATURE')
        rig.parent = RAFT; rig.location = (x, 0, .13 + .18 - .956); rig.rotation_euler = (0, 0, math.pi / 2)   # faces raft +x, pelvis 0.18 m above the floor
        tg = {o.name.split('_', 1)[1]: o for o in cl.objects if o.type == 'EMPTY'}
        bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=1.0); shaft = bpy.context.active_object; shaft.data.materials.append(wood)
        bpy.ops.mesh.primitive_cube_add(size=1); blade = bpy.context.active_object; blade.scale = (.13, .012, .28); blade.data.materials.append(wood)
        ROWERS.append((rig, tg, shaft, blade, kk))
else:
    for kk, x in enumerate((-1.25, 0, 1.25)):
        side = 1 if kk % 2 else -1
        hip = bpy.data.objects.new(f'hip{kk}', None); link(hip); hip.parent = RAFT; hip.location = (x, 0, .22)
        skin_obj(f'body{kk}', [(0, 0, 0), (.05, 0, .3), (.08, 0, .52), (.1, 0, .6), (.3, -.13, .12), (.52, -.13, -.02), (.3, .13, .12), (.52, .13, -.02)],
                 [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (0, 6), (6, 7)], [.16, .17, .15, .06, .075, .06, .075, .06], cloth, hip)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.105, segments=32, ring_count=16, location=(.13, 0, .74)); hd = part(bpy.context.active_object, skin, hip); hd.scale = (1, .88, 1.1); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.112, segments=32, ring_count=16, location=(.12, 0, .78)); cp = part(bpy.context.active_object, cap, hip); cp.scale = (1, .92, .8); bpy.ops.object.shade_smooth()
        sh = bpy.data.objects.new(f'sh{kk}', None); link(sh); sh.parent = hip; sh.location = (.09, 0, .56)
        hand_a, hand_b = (.42, side * .3, -.12), (.36, side * .34, .12)   # both hands on the paddle shaft
        for hn, hand in (('a', hand_a), ('b', hand_b)):
            y0 = side * .17 if hn == 'a' else -side * .17
            skin_obj(f'arm{kk}{hn}', [(0, y0, 0), (.18, (y0 + hand[1]) / 2, -.16), hand], [(0, 1), (1, 2)], [.055, .045, .04], cloth, sh)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.04, location=hand); part(bpy.context.active_object, skin, sh); bpy.ops.object.shade_smooth()
        pv_ = bpy.data.objects.new(f'pv{kk}', None); link(pv_); pv_.parent = sh; pv_.location = ((hand_a[0] + hand_b[0]) / 2, side * .32, 0)
        pv_.rotation_euler = (side * .8, -.3, 0)   # shaft leans outboard, blade in the water beside the tube
        bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=1.4, location=(0, 0, -.25)); part(bpy.context.active_object, wood, pv_)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.98)); bl = part(bpy.context.active_object, wood, pv_); bl.scale = (.012, .13, .26)
        bpy.ops.object.modifier_add(type='BEVEL'); bl.modifiers[-1].width = .004
        PADDLES.append((sh, hip, kk))
FOCUS = bpy.data.objects.new('focus', None); link(FOCUS)

# camera path (same as world.js)
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 50; cam_d.dof.use_dof = True; cam_d.dof.focus_object = FOCUS; cam_d.clip_end = 400000
cam = link(bpy.data.objects.new('cam', cam_d)); night.camera = cam
def V3(x, y, z): return Vector((x, y, z))
def cam_night(t):
    u = ss(0, CUT, t); r = raft_xz(t); r3 = V3(r.x, .8, r.y)
    p0, l0 = V3(420, 230, -520), V3(0, 12, 0); p1 = V3(r.x + NE.x * 26 - NE.z * 15, 7, r.y + NE.z * 26 + NE.x * 15)
    p = p0.lerp(p1, u); p.y += math.sin(u * math.pi) * 40; l = l0.lerp(r3, ss(.25, 1, u)); return p, l

def set_night(t, f):
    for s, ph, sp in SEARCH:
        a = ph + t * sp; d = Vector((math.cos(a), -.2, math.sin(a))).normalized(); tgt = Vector((s.location.x + d.x * 210, s.location.y - d.z * 210, 0))
        s.rotation_euler = (tgt - s.location).to_track_quat('-Z', 'Y').to_euler(); s.keyframe_insert('rotation_euler', frame=f)
    r = raft_xz(t); RAFT.location = B(r.x, r.y, math.sin(t * 1.7) * .05); RAFT.rotation_euler = (math.sin(t * 1.3) * .03, math.sin(t * 1.1) * .03, math.atan2(-NE.z, NE.x) * -1 + 0)
    RAFT.rotation_euler[2] = math.atan2(-(NE.z), NE.x); RAFT.keyframe_insert('location', frame=f); RAFT.keyframe_insert('rotation_euler', frame=f)
    for rig, tg, shaft, blade, kk in ROWERS:   # stroke: hands reach forward, pull back, lift; the paddle runs through both fists
        ph = t * 2.4 + kk * .9; c, sn = math.cos(ph), math.sin(ph); sd = rig['paddle_side']; D_ = rig['drop']
        tg['hand_top'].location = (sd * .08, -.42 - .14 * c, .62 + .05 * sn + D_); tg['hand_bot'].location = (sd * .52, -.40 - .24 * c, .30 + .08 * sn + D_)
        rig.pose.bones['spine_01'].rotation_euler.x = math.radians(18 + 8 * c)
        for o_ in (tg['hand_top'], tg['hand_bot']): o_.keyframe_insert('location', frame=f)
        rig.pose.bones['spine_01'].keyframe_insert('rotation_euler', frame=f)
    if ROWERS:
        bpy.context.view_layer.update()
        for rig, tg, shaft, blade, kk in ROWERS:
            sd = rig['paddle_side']; pb_ = rig.pose.bones; mw = rig.matrix_world
            ht, hb = ('middle_01_r', 'middle_01_l') if sd > 0 else ('middle_01_l', 'middle_01_r')
            a_, b_ = mw @ pb_[ht].head, mw @ pb_[hb].head
            if b_.z > a_.z: a_, b_ = b_, a_   # blade always below the lower hand, in the water
            d_ = (b_ - a_).normalized(); q = d_.to_track_quat('Z', 'Y')
            shaft.location = a_ + d_ * .35; shaft.rotation_euler = q.to_euler(); shaft.scale = (1, 1, 1.5)
            blade.location = a_ + d_ * 1.2; blade.rotation_euler = q.to_euler()
            for o_ in (shaft, blade): o_.keyframe_insert('location', frame=f); o_.keyframe_insert('rotation_euler', frame=f)
    for sh, hip, kk in PADDLES:   # fallback mannequins: stroke: reach forward, pull back; torso leans with it
        ph = t * 2.4 + kk * .9; sh.rotation_euler = (0, -.55 * math.cos(ph) + .1, .12 * math.sin(ph)); hip.rotation_euler = (0, .12 * math.cos(ph), 0)
        sh.keyframe_insert('rotation_euler', frame=f); hip.keyframe_insert('rotation_euler', frame=f)
    p, l = cam_night(t); cam.location = B(p.x, p.z, p.y); cam.rotation_euler = (B(l.x, l.z, l.y) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    FOCUS.location = B(l.x, l.z, l.y); FOCUS.keyframe_insert('location', frame=f)
    cam_d.dof.aperture_fstop = lerp(16, 7, ss(0, CUT, t)); cam_d.dof.keyframe_insert('aperture_fstop', frame=f)   # owner 13.12.: objects must be sharp
    WNOISE.inputs['W'].default_value = t * .12; WNOISE.inputs['W'].keyframe_insert('default_value', frame=f)

# ---------------- desk scene ----------------
desk = bpy.data.scenes.new('desk'); bpy.context.window.scene = desk
dw = bpy.data.worlds.new('dw'); desk.world = dw; dw.use_nodes = True; dw.node_tree.nodes['Background'].inputs['Color'].default_value = (.035, .028, .022, 1); dw.node_tree.nodes['Background'].inputs['Strength'].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); top = bpy.context.active_object; top.scale = (4.2, 2.4, 1); top.data.materials.append(pbr('desk', 'wood_table_worn', .9, tint=(.55, .42, .32)))
MW, MH = 1.6, .9
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, .0015)); paper = bpy.context.active_object; paper.scale = (MW, MH, 1); paper.rotation_euler[2] = -.02
pm = bpy.data.materials.new('paper'); pm.use_nodes = True; pN, pL = pm.node_tree.nodes, pm.node_tree.links; pi = pN.new('ShaderNodeTexImage'); pi.image = img(f'{ROOT}/scripts/explainer/ep243/bay.jpg'); pL.new(pi.outputs['Color'], pN['Principled BSDF'].inputs['Base Color']); pN['Principled BSDF'].inputs['Roughness'].default_value = .85
pnz = pN.new('ShaderNodeTexNoise'); pnz.inputs['Scale'].default_value = 60; pbm = pN.new('ShaderNodeBump'); pbm.inputs['Strength'].default_value = .08; pL.new(pnz.outputs['Fac'], pbm.inputs['Height']); pL.new(pbm.outputs['Normal'], pN['Principled BSDF'].inputs['Normal'])
paper.data.materials.append(pm)
sol = paper.modifiers.new('s', 'SOLIDIFY'); sol.thickness = .003
mpos = lambda uv: Vector(((uv[0] - .5) * MW, -(uv[1] - .5) * MH, .003))
redm = plain('pinred', (.42, .015, .01), .3); steel = plain('steel', (.8, .8, .8), .25, 1.)
def pin():
    g = bpy.data.objects.new('pin', None); link(g)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.016, location=(0, 0, .052)); part(bpy.context.active_object, redm, g); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=.0016, depth=.045, location=(0, 0, .022)); part(bpy.context.active_object, steel, g); return g
PINS = [(pin(), mpos(D['map']['alcatraz']), 8.6), (pin(), mpos(D['map']['angel_s']), 11.6)]
ROUTE = [mpos(D['map'][k]) for k in ('alcatraz', 'angel_s', 'mainland_n')]; DASH = []; acc = 0.
for a_, b_ in zip(ROUTE, ROUTE[1:]):
    Lr = (b_ - a_).length; nd = int(Lr / .028)
    for i in range(nd):
        p0, p1 = a_.lerp(b_, i / nd), a_.lerp(b_, (i + .55) / nd); bpy.ops.mesh.primitive_cylinder_add(radius=.0028, depth=1, location=(p0 + p1) / 2)
        o = bpy.context.active_object; o.data.materials.append(redm); o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); DASH.append((o, (p1 - p0).length, acc + i / nd * Lr))
    acc += Lr
TOTAL = acc
bpy.ops.object.light_add(type='AREA', location=(-1.2, -.8, 1.6)); kl = bpy.context.active_object; kl.data.energy = 180; kl.data.size = .6; kl.data.color = (1, .86, .68); kl.rotation_euler = (V3(0, 0, 0) - kl.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(1.5, 1.2, 1.0)); fl = bpy.context.active_object; fl.data.energy = 25; fl.data.size = 2; fl.data.color = (.7, .8, 1); fl.rotation_euler = (V3(0, 0, 0) - fl.location).to_track_quat('-Z', 'Y').to_euler()
cd2 = bpy.data.cameras.new('cam2'); cd2.lens = 50; cd2.dof.use_dof = True; cd2.dof.aperture_fstop = 5.6; cam2 = link(bpy.data.objects.new('cam2', cd2)); desk.camera = cam2
F2 = bpy.data.objects.new('focus2', None); link(F2); cd2.dof.focus_object = F2
def set_desk(t, f):
    u = ss(CUT, END, t); a_, b_ = mpos(D['map']['alcatraz']), mpos(D['map']['angel_s']); mid = a_.lerp(b_, ss(.2, .9, u))
    cam2.location = mid + V3(lerp(-.08, -.3, u), -lerp(.42, .62, u), lerp(.32, .62, u)); cam2.rotation_euler = (mid - cam2.location).to_track_quat('-Z', 'Y').to_euler(); F2.location = mid
    for o_ in (cam2, F2): o_.keyframe_insert('location', frame=f)
    cam2.keyframe_insert('rotation_euler', frame=f)
    for g, at, t0 in PINS:
        uu = clamp((t - t0) / .5); z = (1 - uu * uu) * .35 if uu < 1 else abs(math.sin((t - t0 - .5) * 14)) * .012 * math.exp(-(t - t0 - .5) * 6)
        g.location = at + V3(0, 0, z); g.scale = (1, 1, 1) if t > t0 - .05 else (0, 0, 0); g.keyframe_insert('location', frame=f); g.keyframe_insert('scale', frame=f)
    grown = TOTAL * ss(9.2, 13.4, t)
    for o_, ln, dd in DASH:
        v = clamp((grown - dd) / .03); o_.scale = (1, 1, max(.0001, ln * v)) if v > 0 else (0, 0, 0); o_.keyframe_insert('scale', frame=f)

# ---------------- render ----------------
for sc in (night, desk):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.fps = FPS; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .18; sc.cycles.filter_width = 1.0; sc.cycles.denoising_prefilter = 'ACCURATE'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94
    sc.render.use_persistent_data = True; sc.cycles.max_bounces = 4; sc.cycles.light_sampling_threshold = .01
night.cycles.use_adaptive_sampling = True; night.view_settings.exposure = 1.9
desk.view_settings.view_transform = 'Standard'; desk.view_settings.look = 'None'; desk.view_settings.exposure = -.35
os.makedirs(OUT, exist_ok=True); anchors = {}
for f in FRAMES:
    t = (f - 1) / FPS
    if t < CUT:
        bpy.context.window.scene = night; night.frame_set(f); set_night(t, f); night.frame_set(f)
        p = world_to_camera_view(night, cam, RAFT.location + Vector((0, 0, 1.2))); anchors[f] = {'raft': [p.x, 1 - p.y, p.z]}
        night.render.filepath = f'{OUT}/f{f - 1:04d}.jpg'; bpy.ops.render.render(write_still=True, scene='night')
    else:
        bpy.context.window.scene = desk; desk.frame_set(f); set_desk(t, f); desk.frame_set(f)
        p = world_to_camera_view(desk, cam2, PINS[1][1] + Vector((0, 0, .06))); anchors[f] = {'pin2': [p.x, 1 - p.y, p.z]}
        desk.render.filepath = f'{OUT}/f{f - 1:04d}.jpg'; bpy.ops.render.render(write_still=True, scene='desk')
json.dump(anchors, open(f'{OUT}/anchors_{k}.json', 'w'))
print('rendered', len(FRAMES))
