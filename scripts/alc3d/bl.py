"""Shared Blender helpers for the #243 scenes (scripts/alc3d/*): CC0 Poly Haven PBR materials, simple materials, object linking, glTF import.
Set bl.PH (texture folder) before building materials."""
import bpy, os
PH = 'out/ph'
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
def pbr(name, tex, scale, extra=None, tint=None, rough_mul=1., sat=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF'])
    bsdf, col = pbr_nodes(N, L, tex, scale, tint, rough_mul, sat); L.new(bsdf.outputs[0], N['Material Output'].inputs['Surface'])
    if extra: extra(m, N, L, bsdf, col)
    return m
def emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface']); return m
def plain(name, color, rough=.6, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m

def link(o, sc=None): (sc or bpy.context.scene).collection.objects.link(o); return o
def mesh_obj(name, verts, faces, mat=None, sc=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(o, sc)
def gltf(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.):
    """import a Poly Haven glTF model (fetch_assets.py MODELS) under an empty; returns the empty"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/models/{name}/{name}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.parent = parent; root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    return root
