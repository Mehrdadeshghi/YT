"""Paddle + grip for the MakeHuman rowers (scripts/alc3d/make_rowers.py); used by blend_alc.py and the close-up test.
Owner 13.12.2026: hands and paddle need more detail. So the paddle is a real homemade plywood paddle and both fists close around its shaft:
the stroke is defined for the PADDLE (reach, catch, pull, lift, recovery), and each hand's IK target gets the position AND orientation
that put the shaft through the fist (hand frame measured from the rig: fingers +Y, knuckle line index->pinky = K, palm normal = N)."""
import math
import bpy
from mathutils import Matrix, Vector

K = {'l': Vector((.707, 0, -.707)), 'r': Vector((-.707, 0, -.707))}      # knuckle line index->pinky, hand bone space
N = {'l': Vector((.707, 0, .707)), 'r': Vector((-.707, 0, .707))}       # palm normal (fingers curl towards it)
GRIP = {'l': Vector((.03, .085, .006)), 'r': Vector((-.03, .085, .006))}  # shaft centre inside the fist, hand bone space (from the hand head)
L_SHAFT, L_BLADE = 1.5, .46


def build_paddle(name, wood, ply, tape, parent):
    """paddle object: origin = top end, local +Z runs down the shaft to the blade, blade width along X, blade face normal along Y"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.parent = parent
    def add(o, m):
        o.data.materials.append(m); o.parent = root; return o
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.017, depth=L_SHAFT - .1, location=(0, 0, (L_SHAFT - .1) / 2)); s = add(bpy.context.active_object, wood)
    s.modifiers.new('b', 'BEVEL').width = .004; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.024, location=(0, 0, 0)); add(bpy.context.active_object, wood).scale = (1.3, 1, .7); bpy.ops.object.shade_smooth()   # knob end
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, L_SHAFT - L_BLADE / 2)); b = add(bpy.context.active_object, ply); b.scale = (.17, .013, L_BLADE)
    bv = b.modifiers.new('b', 'BEVEL'); bv.width = .02; bv.segments = 4; bv.limit_method = 'ANGLE'
    for z in (L_SHAFT - L_BLADE + .03, L_SHAFT - L_BLADE - .05):   # tape wraps holding blade and shaft together
        bpy.ops.mesh.primitive_torus_add(major_radius=.019, minor_radius=.006, location=(0, 0, z)); add(bpy.context.active_object, tape).scale = (1, 1, 1.6)
    return root


def frame(x, y, z):
    return Matrix((x, y, z)).transposed()   # columns


def hand_target_matrix(side, grip_pt, s, fwd):
    """rig-space matrix for an IK target (use_tail + use_rotation on the hand bone) so the shaft (direction s, through grip_pt) sits in the fist.
    fwd = where the fingers should point (roughly), made perpendicular to s."""
    f = (fwd - s * fwd.dot(s)).normalized()
    Bl = frame(K[side], Vector((0, 1, 0)), N[side])
    g = s.cross(f) if Bl.determinant() > 0 else f.cross(s)
    R = frame(s, f, g) @ Bl.inverted()
    head = grip_pt - R @ GRIP[side]
    return R, head


def stroke(t, kk, side):
    """paddle pose + torso lean in the rower's rig space (man faces -Y, his left is +X; rig floor at z = drop): top end point, shaft direction, blade normal"""
    ph = t * 2.4 + kk * .9; c, sn = math.cos(ph), math.sin(ph)
    lift = max(0., -sn) * .12                                     # recovery: blade lifted out of the water
    top = Vector((side * .1, -.46 - .12 * c, .6 + .04 * sn + lift))   # stays in front of the chest through the whole stroke
    s = Vector((side * .85, -.22 * c, -.58)).normalized()          # outboard enough to clear the tube; blade forward at the catch (c = 1)
    nrm = Vector((0, -1, 0)); w = s.cross(nrm).normalized(); nrm = s.cross(w).normalized()   # right-handed frame (w, nrm, s)
    return top, s, w, nrm, math.radians(20 + 10 * c)   # last: spine_01 forward lean (reach at the catch)
