"""Characters for the #244 Blender film (The ring on your finger), built with MPFB 2 (MakeHuman for Blender; CC0 system assets) like
scripts/alc3d/make_rowers.py. Each person = collection '<id>' with rig '<id>_rig' (game_engine) and body '<id>_body' + eyes, brows, lashes,
hair; NO clothes: costumes are made per shot from the posed body (kit.garment). Saved with packed textures to out/ring_people.blend
(release asset `ring3d-assets`). Run (local, MPFB 2 + asset pack installed): blender -b -P scripts/ring3d/people.py"""
import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
A = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
RACE = {'egypt': {'african': .45, 'caucasian': .45, 'asian': .1}, 'euro': {'caucasian': 1.}, 'iran': {'caucasian': .85, 'asian': .1, 'african': .05}}
# looks vary, never portraits of real people (Maximilian / Mary are shown small, in candlelight, from behind or as hands)
PEOPLE = {
  'ameni':  dict(g=1, age=.5, muscle=.6, weight=.35, height=.55, race='egypt', skin='young_african_male', tint=(1.25, 1.12, 1.), hair='short02', brow='eyebrow001'),
  'nefret': dict(g=0, age=.47, muscle=.4, weight=.4, height=.45, race='egypt', skin='young_african_female', tint=(1.3, 1.15, 1.), hair='long01', brow='eyebrow010'),
}

def tint_skin(o, rgb):   # lighten/warm the MakeHuman skin texture (Egyptian olive-brown between the CC0 African and Caucasian skins)
    for m in o.data.materials:
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and 'diffuse' in n.image.name.lower()]:
            for l in list(n.outputs['Color'].links):
                mx = m.node_tree.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1; mx.inputs['Color2'].default_value = (*rgb, 1)
                m.node_tree.links.new(n.outputs['Color'], mx.inputs['Color1']); m.node_tree.links.new(mx.outputs['Color'], l.to_socket)

only = [a for a in os.environ.get('RING_PEOPLE', '').split(',') if a]
for pid, P in PEOPLE.items():
    if only and pid not in only: continue
    mac = TargetService.get_default_macro_info_dict()
    mac.update({'gender': float(P['g']), 'age': P['age'], 'muscle': P['muscle'], 'weight': P['weight'], 'height': P['height'], 'race': {'caucasian': 0., 'african': 0., 'asian': 0., **RACE[P['race']]}})
    h = HumanService.create_human(macro_detail_dict=mac, scale=0.1); h.name = f'{pid}_body'
    HumanService.add_builtin_rig(h, 'game_engine')
    HumanService.set_character_skin(f"{A}/skins/{P['skin']}/{P['skin']}.mhmat", h, skin_type='ENHANCED_SSS')
    for typ, f in (('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', f"eyebrows/{P['brow']}/{P['brow']}.mhclo"),
                   ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01.mhclo'), ('Hair', f"hair/{P['hair']}/{P['hair']}.mhclo")):
        HumanService.add_mhclo_asset(f'{A}/{f}', h, asset_type=typ, subdiv_levels=1, material_type='MAKESKIN')
    if P.get('tint'): tint_skin(h, P['tint'])
    rig = h.parent; rig.name = f'{pid}_rig'
    col = bpy.data.collections.new(pid); bpy.context.scene.collection.children.link(col)
    for o in [rig] + list(rig.children_recursive):
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    print('built', pid, [o.name for o in rig.children_recursive])
bpy.ops.file.pack_all()
os.makedirs('out', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/ring_people.blend'), compress=True)
