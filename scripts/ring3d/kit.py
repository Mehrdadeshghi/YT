"""Shared helpers for the #244 sets (scripts/ring3d/*): render setup, people from out/ring_people.blend, posing, costumes made from the
posed body, rings. Uses scripts/alc3d/bl.py for Poly Haven materials."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'alc3d'))
import bl
from bl import pbr, plain, emit, link, mesh_obj, gltf
bl.PH = 'out/ph'
R = math.radians

def render_setup(sc, w, h, samples):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_prefilter = 'ACCURATE'; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 4; sc.cycles.volume_bounces = 1
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.filter_size = 1.0
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
    sc.render.fps = 30

def world_hdri(sc, name, strength=1., rot=0.):
    w = bpy.data.worlds.new(name); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
    env = N.new('ShaderNodeTexEnvironment'); env.image = bl.img(f'{bl.PH}/{name}.hdr')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, rot)
    L.new(tc.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], env.inputs['Vector'])
    bg = N['Background']; bg.inputs['Strength'].default_value = strength; L.new(env.outputs['Color'], bg.inputs['Color'])
    return env

def world_sky(sc, sun_dir, strength=1., air=1., dust=2., ozone=1.):
    """physical (Nishita) sky with the sun in sun_dir (vector towards the sun)"""
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
    sk = N.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_disc = True
    sk.sun_elevation = math.asin(sun_dir.normalized().z); sk.sun_rotation = math.atan2(sun_dir.x, sun_dir.y) * -1 + math.pi
    sk.air_density, sk.dust_density, sk.ozone_density = air, dust, ozone
    bg = N['Background']; bg.inputs['Strength'].default_value = strength; L.new(sk.outputs['Color'], bg.inputs['Color'])
    return sk

def hdri_sun_azimuth(name):
    """azimuth (rad, Blender world z-rotation convention) of the brightest pixel of an equirect HDRI = where its sun sits"""
    import numpy as np
    im = bl.img(f'{bl.PH}/{name}.hdr'); W, H = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[..., :3].sum(2)
    y, x = np.unravel_index(px.argmax(), px.shape)
    return (x / W) * 2 * math.pi - math.pi, (y / H - .5) * math.pi   # (azimuth from -x axis… , elevation)

def person(pid, loc=(0, 0, 0), rot_z=0.):
    """append person '<pid>' (collection with rig + body + proxies); returns the rig"""
    with bpy.data.libraries.load(os.path.abspath('out/ring_people.blend'), link=False) as (src, dst): dst.collections = [pid]
    col = dst.collections[0]; bpy.context.scene.collection.children.link(col)
    rig = bpy.data.objects[f'{pid}_rig']; rig.location = loc; rig.rotation_euler = (0, 0, rot_z)
    return rig

def pose(rig, bones):
    """bones: {name: (x, y, z) degrees, local XYZ euler}"""
    for n, e in bones.items():
        b = rig.pose.bones[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = tuple(R(a) for a in e)
    bpy.context.view_layer.update()

def bone_world(rig, name, tail=False):
    b = rig.pose.bones[name]; return rig.matrix_world @ (b.tail if tail else b.head)

def bone_matrix(rig, name):
    return rig.matrix_world @ rig.pose.bones[name].matrix

def ik(rig, bone, target_loc, chain=2, pole=None, pole_angle=0.):
    e = bpy.data.objects.new(f'{rig.name}_{bone}_ik', None); link(e); e.location = target_loc
    c = rig.pose.bones[bone].constraints.new('IK'); c.target = e; c.chain_count = chain
    if pole is not None:
        p = bpy.data.objects.new(f'{rig.name}_{bone}_pole', None); link(p); p.location = pole; c.pole_target = p; c.pole_angle = R(pole_angle)
    bpy.context.view_layer.update(); return e

def fist(rig, side, curl=70, fingers=('index', 'middle', 'ring', 'pinky'), thumb=30):
    for f in fingers:
        for j in ('01', '02', '03'):
            b = rig.pose.bones[f'{f}_{j}_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler.x = R(curl)
    b = rig.pose.bones[f'thumb_02_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler.x = R(thumb)

def body_of(rig): return next(o for o in rig.children if o.name.endswith('_body'))

def garment(rig, name, groups, mat, offset=.012, voxel=.01, smooth=12, helpers=(), keep=None, thick=.003):
    """a costume piece from the POSED body: the vertices whose weight in `groups` (+ helper groups such as 'helper-skirt') is > .5,
    pushed out along the normals, voxel-remeshed (closes the gap between legs → one skirt), smoothed and given a thin shell.
    keep(v_world) → bool filters further (e.g. hemline height)."""
    body = body_of(rig); masks = [m for m in body.modifiers if m.type == 'MASK']
    for m in masks: m.show_viewport = m.show_render = False
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    for m in masks: m.show_viewport = m.show_render = True
    me.transform(body.matrix_world)
    gi = {g.name: g.index for g in body.vertex_groups}; want = {gi[g] for g in groups if g in gi}; hel = {gi[g] for g in helpers if g in gi}
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; bodyg = gi['body']
    def inside(v):   # skin vertices of the wanted bones (the base mesh also carries joint cubes / tights helpers), or a wanted helper
        d = v[dl]
        if any(d.get(k, 0) > .5 for k in hel): return True
        return d.get(bodyg, 0) > .5 and sum(w for k, w in d.items() if k in want) >= .5
    kill = [v for v in bm.verts if not inside(v) or (keep and not keep(v.co))]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.normal_update()
    for v in bm.verts: v.co += v.normal * .006      # just outside the skin; the real offset comes after the smoothing (it shrinks)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); link(o)
    sl = o.modifiers.new('vol', 'SOLIDIFY'); sl.thickness = .02; sl.offset = 1; sl.use_even_offset = True   # closed volume → clean voxel remesh
    r = o.modifiers.new('remesh', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('smooth', 'SMOOTH'); s.iterations = smooth; s.factor = .8
    d = o.modifiers.new('inflate', 'DISPLACE'); d.direction = 'NORMAL'; d.mid_level = 0; d.strength = offset
    # bake the stack, drop stray voxel islands (finger tips, toes caught by the region), keep pieces > 5 % of the largest
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2
    bm = bmesh.new(); bm.from_mesh(me2); seen, isl = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, comp = [v], []
        seen.add(v)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        isl.append(comp)
    big = max(len(c) for c in isl)
    bmesh.ops.delete(bm, geom=[v for c in isl if len(c) < .05 * big for v in c], context='VERTS'); bm.to_mesh(me2); bm.free()
    for p in me2.polygons: p.use_smooth = True
    return o

def cloth(name, tex, tint, scale=.25, wrinkle=.35):
    """woven fabric: Poly Haven texture tinted, plus soft large-scale fold shading (noise bump) so costumes don't look like plastic"""
    def extra(m, N, L, bsdf, col):
        bsdf.inputs['Sheen Weight'].default_value = .12; bsdf.inputs['Sheen Roughness'].default_value = .6
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 3
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = wrinkle; L.new(nz.outputs['Fac'], bp.inputs['Height'])
        nm = bsdf.inputs['Normal'].links[0].from_node if bsdf.inputs['Normal'].links else None
        if nm: L.new(nm.outputs['Normal'], bp.inputs['Normal'])
        L.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    return pbr(name, tex, scale, extra, tint=tint, sat=0.)   # Poly Haven rough_linen is blue: grey it, then tint

def reed_ring(name, r=.0095, strand=.0014, mat=None):
    """three green reed strands twisted around each other into a closed ring (Nile legend)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = strand; cu.bevel_resolution = 3
    for i in range(3):
        sp = cu.splines.new('POLY'); n = 96; sp.points.add(n - 1); sp.use_cyclic_u = True
        for k in range(n):
            u = 2 * math.pi * k / n; ph = 3 * u + 2 * math.pi * i / 3; rr = r + strand * 1.1 * math.cos(ph)
            sp.points[k].co = (rr * math.cos(u), rr * math.sin(u), strand * 1.1 * math.sin(ph), 1)
    o = bpy.data.objects.new(name, cu); link(o)
    if mat: cu.materials.append(mat)
    return o

def band(name, r=.0095, w=.005, t=.0018, mat=None, segs=96):
    """plain finger ring (iron, gold, platinum): a rounded band, axis = local z"""
    bpy.ops.mesh.primitive_torus_add(major_radius=r + t / 2, minor_radius=t / 2, major_segments=segs, minor_segments=16)
    o = bpy.context.active_object; o.name = name; o.scale = (1, 1, w / t)
    bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth()
    if mat: o.data.materials.append(mat)
    return o

def on_finger(ring, rig, side='l', seg='01', at=.45):
    """put a ring on the ring finger: centre on the bone at `at` of its length, ring axis along the bone; parented to the bone"""
    pb = rig.pose.bones[f'ring_{seg}_{side}']
    ring.parent = rig; ring.parent_type = 'BONE'; ring.parent_bone = pb.name
    ring.matrix_parent_inverse = Matrix.Identity(4)
    # bone-parent space: origin at the bone TAIL, y along the bone → move back along y; ring axis z → bone y
    ring.location = (0, -pb.length * (1 - at), 0); ring.rotation_euler = (R(90), 0, 0)
    bpy.context.view_layer.update(); return ring

def look_at(cam, target):
    d = Vector(target) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(name, loc, target, lens=50, fstop=None, focus=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36; c.clip_start = .01; c.clip_end = 3000
    o = bpy.data.objects.new(name, c); link(o); o.location = loc; look_at(o, target)
    if fstop:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    return o
