"""#243 full film, 3D part (Blender/Cycles). Builds the night island + desk scenes of blend_alc.py and the cell set (set_cell.py), then renders
the shots of scripts/alc3d/film243.json at their times in the finished audio. film_compose.py cuts them into the explainer video.
Every animated property is keyed at f-1, f, f+1 before each frame renders, so motion blur is right even when shards skip frames.
Run: blender -b -P scripts/alc3d/film.py -- --film --out DIR [--w 1920 --h 1080 --samples 48] [--shard k --of n] [--only B,D] [--step 15]"""
import bpy, os, sys, json, math
ROOT = os.getcwd(); SRC = f'{ROOT}/scripts/alc3d/blend_alc.py'
exec(compile(open(SRC).read(), SRC, 'exec'))   # night + desk scenes, helpers (clamp, ss, lerp, V3, B, hgt, set_night, ...)
import set_cell
from mathutils import Vector

SH = json.load(open(f'{ROOT}/scripts/alc3d/film243.json')); FF = SH['fps']
ONLY = [x for x in opt('--only', '').split(',') if x]; STEP = int(opt('--step', 1))

def K(o, *props, f):
    for p in props: o.keyframe_insert(p, frame=f)
def look(o, p, l): o.location = p; o.rotation_euler = (l - o.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------- cell ----------------
cellsc = bpy.data.scenes.new('cellsc')
C = set_cell.build(cellsc, f'{ROOT}/out/alc3d_rowers.blend', 0); CD = set_cell.CD; VC = C['vent']
cw = bpy.data.worlds.new('cw'); cellsc.world = cw; cw.color = (.002, .002, .003)
ccd = bpy.data.cameras.new('ccam'); ccd.dof.use_dof = True; ccam = bpy.data.objects.new('ccam', ccd); cellsc.collection.objects.link(ccam); cellsc.camera = ccam
CF = bpy.data.objects.new('cfocus', None); cellsc.collection.objects.link(CF); ccd.dof.focus_object = CF
HEAD, GR, HOLE, CB, SPOT, FL = C['head'], C['grille'], C['hole'], C['cardboard'], C['spot'], C['flash']
from mathutils import Matrix
_c = sum((v.co for v in HOLE.data.vertices), Vector()) / len(HOLE.data.vertices); HOLE.data.transform(Matrix.Translation(-_c)); HOLE.location += _c   # scale about its own centre
P0 = {o: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in [HEAD, GR, HOLE, CB, C['cement']] + list(C['tools'].values()) + C['rubble']}
bpy.ops.object.light_add(type='POINT', location=(.55, 1.9, .55)); WORK = bpy.context.active_object; WORK.location = (1.4, 1.45, 1.0); WORK.data.color = (1, .78, .5); WORK.data.shadow_soft_size = .04; WORK.data.energy = 0
LAMP0 = C['lamps'][0].data.energy; HEADPOS = HEAD.location.copy()
TOOL_T = {'saw': 103.92, 'spoon': 104.96, 'drill': 106.44}
HIDE = (1e-4, 1e-4, 1e-4)

def reset(o, f, loc=None, rot=None, show=True):
    l0, r0, s0 = P0[o]; o.location = loc if loc is not None else l0; o.rotation_euler = rot if rot is not None else r0; o.scale = s0 if show else HIDE
    K(o, 'location', 'rotation_euler', 'scale', f=f)

def drop(o, t0, t, f):   # falls in from 25 cm above with a small bounce; hidden before t0
    l0 = P0[o][0]; u = clamp((t - t0) / .35); d = t - t0 - .35
    z = (1 - u * u) * .25 if u < 1 else abs(math.sin(d * 16)) * .01 * math.exp(-d * 7)
    reset(o, f, loc=l0 + Vector((0, 0, z)), show=t > t0)

GR_FLOOR = (Vector((VC.x - .34, CD - .22, .008)), Vector((math.pi / 2, 0, .25)))
CB_LEAN = (Vector((VC.x - .5, CD - .07, .17)), Vector((.22, 0, 0)))

def cell_state(sid, t, f):
    day = sid == 'G'; lamp = LAMP0 * (2.4 if day else 1.)
    if sid == 'D': lamp *= .82 + .18 * math.sin(t * 1.9)   # time passes: the light comes and goes while they dig
    for L in C['lamps']: L.data.energy = lamp; L.data.keyframe_insert('energy', frame=f)
    C['fill'].data.energy = 160 if day else (90 if sid in ('D', 'E2') else 40); C['fill'].data.keyframe_insert('energy', frame=f)
    WORK.data.energy = (6 * (.85 + .15 * math.sin(t * 1.9)) if sid in ('D', 'E2') else 0); WORK.data.keyframe_insert('energy', frame=f)
    dig = sid in ('D', 'E')
    u = ss(99.6, 108.6, t) if sid == 'D' else (1. if sid == 'E' else 0.)
    s0 = P0[HOLE][2]; HOLE.scale = (s0.x * (1 + .5 * u), s0.y, s0.z * (1 + .65 * u)); K(HOLE, 'scale', f=f)
    for i, o in enumerate(C['rubble']): reset(o, f, show=dig and (sid == 'E' or t > 99.8 + i * .22))
    for k, o in C['tools'].items():
        if sid == 'D': drop(o, TOOL_T[k], t, f)
        else: reset(o, f, show=sid == 'E')
    reset(C['cement'], f, show=sid == 'E2')
    if dig: reset(GR, f, loc=GR_FLOOR[0], rot=GR_FLOOR[1])
    elif sid == 'E2':   # West pushes; the grille only rattles
        e = ss(150.4, 151.0, t) * (1 - ss(152.6, 153.2, t)); reset(GR, f, loc=P0[GR][0] + Vector((0, .0025 * e * math.sin(t * 47), 0)), rot=Vector((0, .008 * e * math.sin(t * 31), 0)))
    else: reset(GR, f)
    if sid == 'D': c = ss(109.1, 109.9, t); reset(CB, f, loc=P0[CB][0] + Vector((-.6 * (1 - c), -.05 * (1 - c), 0)), show=t > 109.05)
    elif sid == 'E': reset(CB, f, loc=CB_LEAN[0], rot=CB_LEAN[1])
    else: reset(CB, f, show=sid == 'G')
    h0, r0, _ = P0[HEAD]
    if sid == 'G':   # 184.42 "rolls": over the mattress edge (x .76) and down onto the floor at "floor" 185.38
        a = ss(184.35, 185.05, t); x = lerp(h0.x, 1.02, a); fall = clamp((x - .74) / .28); z = h0.z - (h0.z - .1) * fall * fall
        b = max(0, t - 185.1); z += abs(math.sin(b * 14)) * .03 * math.exp(-b * 8) if b > 0 else 0
        reset(HEAD, f, loc=Vector((x, h0.y + .04 * a, z)), rot=Vector((r0.x, r0.y - 3.2 * a, r0.z)))
    else: reset(HEAD, f, show=sid not in ('D', 'E2'))
    # flashlight: the guard's beam finds the head (B), stays on it (B2)
    on = sid in ('B', 'B2'); SPOT.data.energy = 260 if on else 0; SPOT.data.keyframe_insert('energy', frame=f)
    if on:
        aim = Vector((.25, 2.5, 1.1)).lerp(HEADPOS, ss(11.2, 14.6, t)) if sid == 'B' else HEADPOS
        FL.location = Vector((1.75, -1.35, 1.6)); FL.rotation_euler = (aim - FL.location).to_track_quat('-Z', 'Y').to_euler(); K(FL, 'location', 'rotation_euler', f=f)
    # camera
    cams = {'B': ((1.7, -1.55, 1.55), (1.15, -.9, 1.38), (.5, 1.3, .62), (.42, .8, .7), 28, 8),
            'B2': ((.82, 1.12, 1.08), (.7, 1.0, .98), (.4, .64, .78), (.4, .64, .78), 45, 5.6),
            'D': ((1.38, 1.62, .62), (1.3, 1.85, .52), (1.02, 2.5, .22), (1.05, 2.6, .26), 28, 8),
            'E': ((-.15, -1.35, 1.6), (.2, -.65, 1.45), (.85, 2.3, .5), (.9, 2.4, .45), 24, 8),
            'E2': ((.78, 2.0, .44), (.86, 2.22, .38), (1.08, CD, .3), (1.08, CD, .3), 35, 5.6),
            'G': ((1.05, -.3, 1.32), (.98, -.18, 1.25), (.62, .78, .45), (.7, .82, .35), 28, 8)}[sid]
    sh = next(s for s in SH['shots'] if s['id'] == sid); v = ss(sh['t0'], sh['t1'], t) * .6 + clamp((t - sh['t0']) / (sh['t1'] - sh['t0'])) * .4
    p = Vector(cams[0]).lerp(Vector(cams[1]), v); l = Vector(cams[2]).lerp(Vector(cams[3]), v); look(ccam, p, l); CF.location = HEAD.location if sid in ('B2',) else l
    ccd.lens = cams[4]; ccd.dof.aperture_fstop = cams[5]; K(ccam, 'location', 'rotation_euler', f=f); K(CF, 'location', f=f); ccd.keyframe_insert('lens', frame=f); ccd.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- desk: the three heads (FBI photo, 1962) ----------------
for o in [paper] + [c for g, _, _ in PINS for c in g.children] + [o for o, _, _ in DASH]: o.hide_render = True
with bpy.data.libraries.load(f'{ROOT}/out/alc3d_rowers.blend', link=False) as (src, dst): dst.objects = ['dummy1', 'dummy2']
HEADS = [HEAD.copy()] + list(dst.objects)
for i, h in enumerate(HEADS):
    h.parent = None; desk.collection.objects.link(h); h.location = ((i - 1) * .3, .12, 0); h.rotation_euler = (0, 0, (i - 1) * -.28)

def desk_state(t, f):
    v = ss(280.0, 289.16, t); p = V3(lerp(-.55, .4, v), lerp(-.78, -.7, v), lerp(.26, .2, v)); l = V3(lerp(-.2, .2, v), .12, .12)
    look(cam2, p, l); F2.location = l; cd2.lens = 50; cd2.dof.aperture_fstop = 8; K(cam2, 'location', 'rotation_euler', f=f); K(F2, 'location', f=f); cd2.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- night shots ----------------
NE2 = Vector((NE.x, NE.z)); PERP = Vector((-NE2.y, NE2.x)); ROOF = hgt(1, 6) + 13
def at_raft(off, side, h):
    def f_(t, tr):
        r = raft_xz(tr); c = r + NE2 * off + PERP * side; return V3(c.x, h, c.y), V3(r.x, .9, r.y)
    return f_
NCAM = {'A': lambda t, tr: (V3(420, 230, -520).lerp(V3(170, 75, -215), ss(0, 10.34, t)), V3(1, 14, 6)),
        'F': lambda t, tr: (V3(-240, 270, -320).lerp(V3(-200, 120, -260), ss(156.66, 168.84, t)),
                            V3(1, ROOF, 6).lerp(V3(SHORE.x, 1, SHORE.y), ss(158, 167, t))),
        'F2': at_raft(-9, 5, 2.6), 'F3': at_raft(7, 4, 1.8),
        'F4': lambda t, tr: (V3(SHORE.x + NE2.x * 4 - PERP.x * 6, 4.5, SHORE.y + NE2.y * 4 - PERP.y * 6), V3(*(lambda r: (r.x, .8, r.y))(raft_xz(tr))))}
RAFT_T = {'F2': -168.84, 'F3': -168.84, 'F4': -168.84 + 25}
def night_state(sid, t, f):
    tr = t + RAFT_T[sid] if sid in RAFT_T else 0.
    set_night(t, f, cam_fn=lambda tt: NCAM[sid](tt, tt + RAFT_T.get(sid, 0)), tr=tr)
    if sid in ('A', 'F'): RAFT.location.z -= 80; RAFT.keyframe_insert('location', frame=f)   # not on the water yet
    cam_d.dof.aperture_fstop = 16 if sid in ('A', 'F', 'F4') else 11; cam_d.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- render ----------------
cellsc.render.engine = 'CYCLES'
for sc in (cellsc,):
    sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_prefilter = 'ACCURATE'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.fps = FF; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .18; sc.cycles.filter_width = 1.0
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.2
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 6; sc.cycles.use_adaptive_sampling = True
SCN = {'night': night, 'cell': cellsc, 'desk': desk}
jobs = [(i, s) for s in SH['shots'] if not ONLY or s['id'] in ONLY for i in range(math.ceil(s['t0'] * FF), math.ceil(s['t1'] * FF), STEP)][k::n]
os.makedirs(OUT, exist_ok=True)
for i, s in jobs:
    sc = SCN[s['set']]; bpy.context.window.scene = sc
    for df in (-1, 1, 0):
        f = i + 1 + df; tt = (i + df) / FF; sc.frame_set(f)
        if s['set'] == 'cell': cell_state(s['id'], tt, f)
        elif s['set'] == 'desk': desk_state(tt, f)
        else: night_state(s['id'], tt, f)
    sc.frame_set(i + 1); sc.render.filepath = f'{OUT}/f{i:05d}.jpg'; bpy.ops.render.render(write_still=True, scene=sc.name)
print('rendered', len(jobs))
