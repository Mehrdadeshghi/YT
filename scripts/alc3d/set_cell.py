"""Cell set for #243 (Blender): one Alcatraz B-block cell, 5 x 9 ft, bars to the tier walkway, bunk with blanket, sink with the air vent
below it, toilet, shelf, plus the walkway outside with its caged lamps. Used for the cold open (dummy head, guard's flashlight),
the digging at the vent, the night of the escape (heads into the beds, West's stuck grille) and the morning count.
Units: metres. Cell interior x 0..1.52 (bars side y = 0, back wall y = 2.74), floor z = 0, ceiling z = 2.13.
build(sc) builds into scene sc and returns a dict of the objects the shots animate."""
import bpy, math
from mathutils import Vector
from bl import pbr, plain, emit, gltf

CW, CD, CH = 1.52, 2.74, 2.13


def box(name, size, loc, mat, parent=None, bevel=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3
    o.data.materials.append(mat); o.parent = parent; return o


def cyl(name, r, depth, loc, rot, mat, parent=None, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(mat); o.parent = parent; bpy.ops.object.shade_smooth(); return o


def lathe(name, prof, loc, mat, parent=None, sx=1., sy=1., n=48, rot=(0, 0, 0)):
    """surface of revolution from a (radius, z) profile, optionally squashed to an oval: basins, bowls, cups"""
    vs, fs = [], []
    for r, z in prof:
        for k in range(n): a = k / n * 2 * math.pi; vs.append((math.cos(a) * r * sx, math.sin(a) * r * sy, z))
    for i in range(len(prof) - 1):
        for k in range(n): fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.parent = parent; me.materials.append(mat)
    o.modifiers.new('s', 'SUBSURF').levels = 1; o.modifiers['s'].render_levels = 2
    for pl in me.polygons: pl.use_smooth = True
    return o


def build(sc, rowb=None, which=0):
    bpy.context.window.scene = sc
    wall = pbr('cellwall', 'painted_concrete_02', 1.2, tint=(.78, .8, .7), sat=.6)
    floor = pbr('cellfloor', 'concrete_floor_worn_001', 1.5, tint=(.55, .55, .52), sat=.5)
    bars = plain('bars', (.16, .17, .17), .42, .6)
    rust = pbr('grille', 'rusty_metal_02', .3, tint=(.32, .32, .3), sat=.25)
    wool = pbr('blanket', 'poly_wool_herringbone', .35, tint=(.42, .4, .36), sat=.5)
    enamel, steel, sheet = plain('enamel', (.82, .82, .78), .25), plain('steel', (.6, .6, .62), .35, 1.), plain('sheet', (.75, .73, .68), .8)
    root = bpy.data.objects.new('cell', None); sc.collection.objects.link(root)
    # shell: floor, back wall, side walls, ceiling, the walkway floor outside
    box('floor', (CW + 3, CD + 2.5, .1), (CW / 2, CD / 2 - 1, -.05), floor, root)
    box('back', (CW + .4, .2, CH), (CW / 2, CD + .1, CH / 2), wall, root)
    for x in (-.1, CW + .1): box('side', (.2, CD + .2, CH), (x, CD / 2, CH / 2), wall, root)
    box('ceil', (CW + .4, CD + .4, .15), (CW / 2, CD / 2, CH + .075), wall, root)
    box('lintel', (CW + .4, .25, .25), (CW / 2, -.05, CH - .12), wall, root)
    # bars: round verticals every 12 cm, two flat cross straps, door frame
    for i in range(13):
        cyl('bar', .011, CH - .25, (.04 + i * .12, 0, (CH - .25) / 2), (0, 0, 0), bars, root, 12)
    for z in (.12, 1.05, CH - .3): box('strap', (CW, .02, .05), (CW / 2, 0, z), bars, root, .004)
    box('lock', (.12, .06, .22), (CW - .12, -.01, 1.05), bars, root, .01)
    # bunk: steel frame bolted to the left wall, thin mattress, wool blanket, pillow
    box('bunk', (.76, 1.8, .05), (.38, 1.32, .42), bars, root, .01)
    for y in (.46, 2.18): box('leg', (.04, .04, .42), (.72, y, .21), bars, root)
    box('mattress', (.72, 1.76, .1), (.38, 1.32, .5), sheet, root, .04)
    pil = box('pillow', (.5, .32, .1), (.38, .6, .6), sheet, root, .05)
    # blanket: subdivided plane, shrink-wrapped over a body-shaped lump (towels under the blanket in the real escape)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(.38, 1.5, .62)); lump = bpy.context.active_object; lump.scale = (.24, .68, .14); lump.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(.38, .84, .6)); sho = bpy.context.active_object; sho.scale = (.26, .2, .15)   # shoulders under the blanket
    bpy.ops.mesh.primitive_cube_add(size=1, location=(.38, 1.32, .5)); mb = bpy.context.active_object; mb.scale = (.8, 1.8, .12)   # mattress + overhang for the blanket to fall on
    bpy.ops.object.select_all(action='DESELECT'); lump.select_set(True); mb.select_set(True); sho.select_set(True); bpy.context.view_layer.objects.active = lump; bpy.ops.object.join()
    lump.hide_render = True; lump.hide_viewport = True
    bpy.ops.mesh.primitive_plane_add(size=1, location=(.38, 1.41, .9)); bl_ = bpy.context.active_object; bl_.name = 'blanket'; bl_.scale = (.86, 1.6, 1)
    bpy.ops.object.transform_apply(scale=True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=60); bpy.ops.object.mode_set(mode='OBJECT')
    sw = bl_.modifiers.new('sw', 'SHRINKWRAP'); sw.target = lump; sw.wrap_method = 'PROJECT'; sw.use_project_z = True; sw.use_negative_direction = True; sw.offset = .015
    tx = bpy.data.textures.new('folds', 'CLOUDS'); tx.noise_scale = .12; dp = bl_.modifiers.new('folds', 'DISPLACE'); dp.texture = tx; dp.strength = .025
    so = bl_.modifiers.new('th', 'SOLIDIFY'); so.thickness = .012; sm = bl_.modifiers.new('sm', 'SMOOTH'); sm.iterations = 6
    bl_.data.materials.append(wool); bl_.parent = root; bpy.ops.object.shade_smooth()
    # sink on the back wall, the air vent below it, toilet, shelf
    sink = lathe('sink', [(.0, -.02), (.12, -.015), (.17, .0), (.2, .08), (.205, .12), (.19, .125), (.16, .1), (.1, .06), (.0, .055)], (1.08, CD - .2, .7), enamel, root, sx=1.05, sy=.8)
    box('bracket', (.05, .2, .04), (1.08, CD - .1, .66), bars, root)
    cyl('tap', .012, .1, (1.08, CD - .05, .9), (math.pi / 2, 0, 0), steel, root)
    vent_c = Vector((1.08, CD - .005, .3))
    hole = box('venthole', (.24, .02, .17), vent_c + Vector((0, .006, 0)), plain('dark', (.01, .01, .01), 1.), root)
    # Allen West's vent: the cement around it had hardened (bead around the frame, only shown in his shot)
    cement = bpy.data.objects.new('cement', None); sc.collection.objects.link(cement); cement.parent = root; cement.location = vent_c
    for (sx, sz, x, z) in ((.32, .03, 0, .11), (.32, .03, 0, -.11), (.03, .25, -.145, 0), (.03, .25, .145, 0)):
        box('bead', (sx, .025, sz), (x, -.008, z), wall, cement, .008)
    # tools of the dig (fall into the shot on their words) and the painted cardboard that hid the hole
    tools = {}
    tools['saw'] = gltf('rusted_hacksaw', parent=root, loc=(.86, CD - .32, .012), rot=(0, 0, .5), scale=.9)
    sp = bpy.data.objects.new('spoon', None); sc.collection.objects.link(sp); sp.parent = root; sp.location = (1.12, CD - .2, .01); sp.rotation_euler = (0, 0, -.9)
    box('handle', (.012, .13, .004), (0, -.07, .004), steel, sp, .002)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, .03, .012)); bw = bpy.context.active_object; bw.scale = (.022, .032, .01); bw.data.materials.append(steel); bw.parent = sp; bpy.ops.object.shade_smooth()
    tools['spoon'] = sp
    dr = bpy.data.objects.new('drill', None); sc.collection.objects.link(dr); dr.parent = root; dr.location = (.98, CD - .44, .045); dr.rotation_euler = (0, math.pi / 2, .3)
    green = plain('motor', (.12, .17, .13), .45, .3)
    cyl('motor', .04, .13, (0, 0, 0), (0, 0, 0), green, dr, 24); cyl('cap', .028, .03, (0, 0, .08), (0, 0, 0), steel, dr); cyl('bit', .004, .12, (0, 0, .15), (0, 0, 0), steel, dr, 8)
    for k in range(6): box('fin', (.084, .004, .09), (0, 0, -.01), green, dr).rotation_euler = (0, 0, k * math.pi / 6)
    cyl('cord', .005, .5, (0, .0, -.3), (0, 0, 0), plain('cord', (.02, .02, .02), .6), dr, 8)
    tools['drill'] = dr
    cb = bpy.data.objects.new('cardboard', None); sc.collection.objects.link(cb); cb.parent = root; cb.location = vent_c + Vector((0, -.012, 0))
    box('board', (.42, .006, .32), (0, 0, 0), plain('card', (.2, .19, .16), .9), cb, .002)
    for i in range(7): box('paint', (.26, .002, .01), (0, -.004, -.075 + i * .025), plain('paintdark', (.05, .05, .05), .8), cb)
    rubble = []
    import random; rnd = random.Random(7)
    for i in range(40):
        r_ = rnd.uniform(.012, .035); o = box('chip', (r_, r_ * .8, r_ * .6), (vent_c.x + rnd.uniform(-.25, .25), CD - .02 - rnd.uniform(0, .25), r_ * .3), wall, root, r_ * .2)
        o.rotation_euler = (rnd.random(), rnd.random(), rnd.random() * 6); rubble.append(o)
    grille = bpy.data.objects.new('grille', None); sc.collection.objects.link(grille); grille.parent = root; grille.location = vent_c
    box('gframe', (.26, .012, .19), (0, -.004, 0), rust, grille, .003)
    for i in range(7): box('slat', (.24, .01, .012), (0, -.012, -.075 + i * .025), rust, grille)
    toil = lathe('toilet', [(.0, .0), (.13, .0), (.12, .12), (.16, .26), (.2, .38), (.21, .4), (.19, .41), (.15, .36), (.08, .24), (.0, .22)], (.42, CD - .3, 0), enamel, root, sx=.85, sy=1.15)
    box('tank_pipe', (.04, .04, .5), (.42, CD - .03, .62), steel, root)
    box('shelf', (CW - .1, .26, .025), (CW / 2, CD - .13, 1.6), bars, root, .005)
    for x, h in ((.3, .2), (.45, .16), (.62, .22)): box('book', (.04, .14, h), (x, CD - .12, 1.6 + h / 2), plain('book', (.3, .18, .12), .7), root)
    # walkway outside: railing and caged ceiling lamps; at night only these light the cell (bar shadows)
    box('rail', (6, .04, .04), (CW / 2, -1.15, 1.0), bars, root)
    lamps = []
    for x in (-1.6, CW + 1.6):
        bpy.ops.object.light_add(type='POINT', location=(x, -1.0, 2.6)); L = bpy.context.active_object; L.data.energy = 350; L.data.color = (1, .82, .6); L.data.shadow_soft_size = .05; L.parent = root; lamps.append(L)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.06, location=(x, -1.0, 2.62)); b = bpy.context.active_object; b.data.materials.append(emit('bulb', (1, .85, .6), 30)); b.parent = root
    bpy.ops.object.light_add(type='AREA', location=(CW / 2, -1.8, 1.8)); fill = bpy.context.active_object; fill.data.energy = 40; fill.data.size = 3; fill.data.color = (.75, .8, 1)
    fill.rotation_euler = (math.radians(80), 0, 0); fill.parent = root   # soft bounce from the walkway
    # guard's flashlight (spot + the CC0 vintage flashlight model), animated by the shots
    fl = bpy.data.objects.new('flash_rig', None); sc.collection.objects.link(fl); fl.parent = root; fl.location = (CW / 2, -1.6, 1.5)
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 0)); spot = bpy.context.active_object; spot.parent = fl; spot.data.energy = 120; spot.data.spot_size = math.radians(22); spot.data.spot_blend = .5
    spot.data.color = (1, .93, .78); spot.data.shadow_soft_size = .02
    torch = gltf('vintage_flashlight', parent=fl, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), scale=1.)
    for o in [torch] + list(torch.children_recursive): o.hide_render = True   # shown only when the guard is in frame
    head = None
    if rowb:   # dummy head on the pillow, face towards the bars, blanket up to the chin
        with bpy.data.libraries.load(rowb, link=False) as (src, dst): dst.objects = [f'dummy{which}']
        head = dst.objects[0]; sc.collection.objects.link(head); head.parent = root
        head.rotation_euler = (math.radians(-90), math.radians(-25), math.radians(180)); head.location = (.4, .62, .76)   # face up, turned a little towards the walkway
    return {'hole': hole, 'cement': cement, 'tools': tools, 'cardboard': cb, 'rubble': rubble, 'fill': fill, 'head': head, 'root': root, 'grille': grille, 'vent': vent_c, 'blanket': bl_, 'pillow': pil, 'flash': fl, 'spot': spot, 'torch': torch, 'lamps': lamps}
