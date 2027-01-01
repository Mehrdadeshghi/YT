"""Test #246 (what-if hook, Vox collage look): code-drawn halftone cutouts, no image model.
globe_00..23.png = the globe turning (one frame per 15 deg of longitude), car, person, wave, worldmap.
python3 scripts/vox246/draw.py OUTDIR   (needs ~/.claude/skills/claude-drawing-skill)"""
import os, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.expanduser('~/.claude/skills/claude-drawing-skill/lib'))
from newscollage import NewsCollage, Photo, Sheet, poly_mask

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/vox246'
ONLY = sys.argv[2:]
os.makedirs(OUT, exist_ok=True)
nc = NewsCollage(400, 400, seed=246)


def save(sheet, name):
    rgba = np.dstack([np.clip(sheet.rgb, 0, 1), np.clip(sheet.mask, 0, 1)])
    Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.png')
    print('saved', name, flush=True)


def land_rings(path='models/geo/land-110m.json'):
    T = json.load(open(path))
    sc, tr = T['transform']['scale'], T['transform']['translate']
    arcs = []
    for a in T['arcs']:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)
    def ring(ix):
        out = []
        for i in ix:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += seg if not out else seg[1:]
        return out
    rings = []
    for g in T['objects']['land']['geometries']:
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
        for p in polys: rings.append(ring(p[0]))
    return rings


RINGS = land_rings()


def globe(k, lon0):
    N, R, c = 720, 300, 360
    P = Photo(N, N, seed=31, lift=30)
    P.dome(c, c, R, R, height=R * 0.9, albedo=0.32, metal=0.0, gloss=0.35)     # ocean
    lat0 = np.deg2rad(12)
    land = np.zeros((N, N), np.float32)
    for rg in RINGS:
        lo = np.deg2rad(np.array([p[0] for p in rg]) - lon0); la = np.deg2rad(np.array([p[1] for p in rg]))
        cosc = np.sin(lat0) * np.sin(la) + np.cos(lat0) * np.cos(la) * np.cos(lo)
        if (cosc > 0).sum() < 2: continue
        x = np.cos(la) * np.sin(lo); y = np.cos(lat0) * np.sin(la) - np.sin(lat0) * np.cos(la) * np.cos(lo)
        r = np.hypot(x, y) + 1e-9
        hid = cosc <= 0
        x = np.where(hid, x / r, x); y = np.where(hid, y / r, y)             # hidden points slide to the rim
        pts = list(zip(c + x * R * 0.985, c - y * R * 0.985))
        pm = poly_mask(N, N, pts)
        if pm.sum() > 0.45 * np.pi * R * R: continue             # a ring round a hidden pole wraps the whole disc: skip it
        land = np.maximum(land, pm)
    P.mark(land, tone=0.86)
    s = nc.print_photo(P, cell=6.0)
    s.cutout(margin=16)
    save(s, f'globe_{k:02d}')


def car():
    P = Photo(760, 380, seed=41, lift=28)
    body = [(40, 260), (60, 200), (200, 180), (280, 110), (500, 105), (590, 180), (710, 195), (730, 260)]
    P.poly(body, height=30, bevel=12, albedo=0.55, metal=0.6, gloss=0.7)
    P.poly([(300, 125), (490, 122), (560, 182), (250, 186)], z=30, height=3, albedo=0.92, metal=0.0, gloss=0.8)   # window
    P.rod((395, 124), (395, 184), 6, z=34, albedo=0.5)
    for x in (180, 580):
        P.disc(x, 275, 62, z=20, height=16, albedo=0.12, metal=0.2)
        P.disc(x, 275, 30, z=36, height=4, albedo=0.7, metal=1.0)
    P.disc(715, 215, 14, z=30, height=6, albedo=0.95, gloss=0.9)
    s = nc.print_photo(P, cell=6.0)
    s.cutout(margin=16)
    save(s, 'car')


def person():
    from newscollage import lines_mask
    W, H = 380, 660
    s = Sheet(W, H, '#2a2622', seed=43)
    t = np.linspace(0, 2 * np.pi, 40)
    m = poly_mask(H, W, list(zip(190 + 48 * np.cos(t), 78 + 52 * np.sin(t))))                 # head
    limbs = [([(190, 150), (200, 360)], 92),                                                  # torso
             ([(185, 175), (120, 270), (70, 350)], 40), ([(205, 175), (280, 240), (345, 200)], 40),   # arms: back, flung forward
             ([(195, 350), (140, 480), (90, 620)], 50), ([(205, 350), (270, 470), (310, 620)], 50)]   # legs mid-stride
    for pts, w in limbs:
        m = np.maximum(m, lines_mask(H, W, [pts], w))
        for x, y in pts: m = np.maximum(m, poly_mask(H, W, list(zip(x + w / 2 * np.cos(t), y + w / 2 * np.sin(t)))))
    s.mask = m
    save(s, 'person')


def wave():
    W, H = 760, 360
    s = Sheet(W, H, '#2d5d7b', seed=47)
    x = np.linspace(0, W, 80)
    top = 150 + 60 * np.sin(x / W * 2 * np.pi * 1.5) - 80 * np.exp(-((x - 560) / 90) ** 2)
    m = poly_mask(H, W, list(zip(x, top)) + [(W, H), (0, H)])
    s.mask = m
    for k in range(4):                                                        # white foam lines
        s.rule(60 + k * 160, 250 + 10 * k, 180 + k * 160, 240 + 10 * k, width=6, colour='#f1e6cc')
    save(s, 'wave')


def worldmap():
    W, H = 1000, 520
    s = Sheet(W, H, '#efe3c8', seed=51)
    m = np.zeros((H, W), np.float32)
    for rg in RINGS:
        lon = np.unwrap(np.deg2rad([p[0] for p in rg])); lon = np.rad2deg(lon); lat = np.array([p[1] for p in rg])
        pts = list(zip(lon, lat))
        if abs(lon[-1] - lon[0]) > 300:                                   # ring round the pole (Antarctica): close via the pole
            pts += [(lon[-1], -90), (lon[0], -90)]
        for off in (-360, 0, 360):
            m = np.maximum(m, poly_mask(H, W, [((x + off + 180) / 360 * W, (90 - y) / 180 * H) for x, y in pts]))
    s.mask = m
    s.age(0.4)
    save(s, 'worldmap')


jobs = {'car': car, 'person': person, 'wave': wave, 'worldmap': worldmap}
for name, f in jobs.items():
    if not ONLY or name in ONLY: f()
if not ONLY or 'globe' in ONLY:
    for k in range(24): globe(k, -100 + k * 15)
