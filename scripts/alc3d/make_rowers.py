"""Three realistic seated rowers for the #243 Blender scenes (owner 13.12.2026: "die Figuren müssen realistischer aussehen").
Built with MPFB 2 (MakeHuman for Blender, GPL code; base mesh, skins, hair, clothes from makehuman_system_assets = CC0) and saved with
packed textures to out/alc3d_rowers.blend. That file is uploaded to the release `alc3d-assets`; blend_alc.py appends it (CI downloads it).
Each man gets a game-engine rig with IK on arms and legs: the targets are empties parented to the rig object
(names r{k}_hand_top, r{k}_hand_bot, r{k}_foot_l/r, poles), so blend_alc.py only moves the hand targets per frame.
Needs (local, once): MPFB 2.0.18 extension installed, the CC0 system asset pack copied into MPFB's user data folder.
Run: blender -b -P scripts/alc3d/make_rowers.py"""
import bpy, math, os
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

A = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
DROP = .776          # the rig object sits this much lower than standing: pelvis ~0.18 m above the seat
MEN = [  # three white men in their early thirties (Morris 35, John Anglin 32, Clarence Anglin 31); looks vary, not portraits
    {'age': .56, 'muscle': .55, 'weight': .45, 'height': .55, 'skin': 'middleage_caucasian_male', 'hair': 'short02', 'brow': 'eyebrow001'},
    {'age': .52, 'muscle': .62, 'weight': .55, 'height': .5, 'skin': 'middleage_caucasian_male', 'hair': 'short04', 'brow': 'eyebrow006'},
    {'age': .5, 'muscle': .6, 'weight': .5, 'height': .6, 'skin': 'middleage_caucasian_male', 'hair': 'short01', 'brow': 'eyebrow003'},
]

def darken(o, rgb):   # prison denim: multiply the clothes' base colour
    for m in o.data.materials:
        bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs or not bs.inputs['Base Color'].links: continue
        src = bs.inputs['Base Color'].links[0].from_socket; mx = m.node_tree.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1
        mx.inputs['Color2'].default_value = (*rgb, 1); m.node_tree.links.new(src, mx.inputs['Color1']); m.node_tree.links.new(mx.outputs['Color'], bs.inputs['Base Color'])

for k, M in enumerate(MEN):
    mac = TargetService.get_default_macro_info_dict()
    mac.update({'gender': 1.0, 'age': M['age'], 'muscle': M['muscle'], 'weight': M['weight'], 'height': M['height'], 'race': {'caucasian': 1.0, 'asian': 0., 'african': 0.}})
    h = HumanService.create_human(macro_detail_dict=mac, scale=0.1); h.name = f'r{k}_body'
    HumanService.add_builtin_rig(h, 'game_engine')
    HumanService.set_character_skin(f"{A}/skins/{M['skin']}/{M['skin']}.mhmat", h, skin_type='ENHANCED_SSS')
    for typ, f in (('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', f"eyebrows/{M['brow']}/{M['brow']}.mhclo"), ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01.mhclo'),
                   ('Hair', f"hair/{M['hair']}/{M['hair']}.mhclo"), ('Clothes', 'clothes/male_worksuit01/male_worksuit01.mhclo'), ('Clothes', 'clothes/shoes01/shoes01.mhclo')):
        HumanService.add_mhclo_asset(f'{A}/{f}', h, asset_type=typ, subdiv_levels=1, material_type='MAKESKIN')
    rig = h.parent; rig.name = f'r{k}_rig'
    col = bpy.data.collections.new(f'rower{k}'); bpy.context.scene.collection.children.link(col)
    for o in [rig] + list(rig.children_recursive):
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
        if 'worksuit' in o.name: darken(o, (.2, .23, .3))
    pb = rig.pose.bones
    for fn in ('index', 'middle', 'ring', 'pinky'):   # fists around the paddle shaft
        for side in 'lr':
            for j in ('01', '02', '03'):
                b = pb[f'{fn}_{j}_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler.x = math.radians(75 if j == '01' else 80)
    for side in 'lr': b = pb[f'thumb_02_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler.x = math.radians(40)
    pb['spine_01'].rotation_mode = 'XYZ'; pb['spine_01'].rotation_euler.x = math.radians(18)
    def emp(n, p):
        e = bpy.data.objects.new(f'r{k}_{n}', None); col.objects.link(e); e.parent = rig; e.location = Vector(p) + Vector((0, 0, DROP)); e.empty_display_size = .05; return e
    def ik(bone, tgt, pole, angle):
        c = pb[bone].constraints.new('IK'); c.target = tgt; c.pole_target = pole; c.pole_angle = math.radians(angle); c.chain_count = 2
    ik('calf_l', emp('foot_l', (.17, -.62, .06)), emp('knee_l', (.25, -.5, 1.2)), -90)
    ik('calf_r', emp('foot_r', (-.17, -.62, .06)), emp('knee_r', (-.25, -.5, 1.2)), -90)
    # paddle on the man's left (+x) for k even, right for k odd: top hand = the far-side hand
    s = 1 if k % 2 == 0 else -1
    top, bot = emp('hand_top', (s * .08, -.42, .62)), emp('hand_bot', (s * .52, -.40, .30))
    def ik_hand(bone, tgt, pole, angle):   # IK on the hand bone (position + orientation): rowing.py puts the shaft through the fist
        c = pb[bone].constraints.new('IK'); c.target = tgt; c.pole_target = pole; c.pole_angle = math.radians(angle); c.chain_count = 3; c.use_tail = True; c.use_rotation = True
    ik_hand('hand_r' if s > 0 else 'hand_l', top, emp('elbow_top', (-s * .5, .3, .3)), 0 if s > 0 else 180)
    ik_hand('hand_l' if s > 0 else 'hand_r', bot, emp('elbow_bot', (s * .8, .2, .2)), 0 if s > 0 else 180)
    rig['paddle_side'] = s; rig['drop'] = DROP

# dummy heads (soap, toothpaste, concrete dust, toilet paper, real hair from the barbershop floor): a MakeHuman head cut at the neck,
# hair and brows baked in, matte painted-plaster skin. Separate static objects 'dummy{k}' (origin at the neck base) so a shot can roll one off the bed.
import bmesh
def plaster(m_name, base):
    m = bpy.data.materials.new(m_name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = .78
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; bm_ = N.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = .18
    L.new(nz.outputs['Fac'], bm_.inputs['Height']); L.new(bm_.outputs['Normal'], b.inputs['Normal'])
    mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = .35; mx.inputs['Color1'].default_value = (*base, 1)
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; L.new(n2.outputs['Color'], mx.inputs['Color2']); L.new(mx.outputs['Color'], b.inputs['Base Color'])
    return m
dcol = bpy.data.collections.new('dummies'); bpy.context.scene.collection.children.link(dcol)
for k, M in enumerate(MEN):
    rig = bpy.data.objects[f'r{k}_rig']; body = bpy.data.objects[f'r{k}_body']
    cut = (rig.matrix_world @ rig.pose.bones['head'].head).z - .07
    dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in [body] + [c for c in rig.children if c is not body and any(t in c.name for t in ('eyebrow', 'eyelash', 'high-poly', M['hair']))]:   # MPFB parents proxies to the rig
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context='VERTS')
        if o is body: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(f'dpart{k}', me); dcol.objects.link(ob); parts.append(ob)
    skin_mat = plaster(f'plaster{k}', (.62, .46, .38))
    parts[0].data.materials.clear(); parts[0].data.materials.append(skin_mat)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts: ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); d = bpy.context.active_object; d.name = f'dummy{k}'
    cx = sum((d.matrix_world @ v.co).x for v in d.data.vertices) / len(d.data.vertices); cy = sum((d.matrix_world @ v.co).y for v in d.data.vertices) / len(d.data.vertices)
    off = Vector((cx, cy, cut)); d.data.transform(__import__('mathutils').Matrix.Translation(-off)); d.location = (k * .4, 0, 0)
    for pl in d.data.polygons: pl.use_smooth = True

bpy.ops.file.pack_all()
os.makedirs('out', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/alc3d_rowers.blend'), compress=True)
print('saved rowers', [c.name for c in bpy.data.collections])
