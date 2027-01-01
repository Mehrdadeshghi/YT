"""Test #245 (Vox explainer + code drawing + Bang Motion): every picture drawn in code, no image model.
Halftone 'studio photographs' built as height fields (claude-drawing-skill lib/newscollage.py, MIT, cloveric),
cut out with a scissor margin and saved as RGBA PNG cutouts, plus the kraft board the camera travels over.
python3 scripts/vox245/draw.py OUTDIR   (needs the skill in ~/.claude/skills/claude-drawing-skill)"""
import os, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.expanduser('~/.claude/skills/claude-drawing-skill/lib'))
from newscollage import NewsCollage, Photo, Sheet, RED, INK, PAPER

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/vox245'
os.makedirs(OUT, exist_ok=True)
nc = NewsCollage(400, 400, seed=245)
ACC = '#D8402E'
STEEL = dict(albedo=0.32, metal=0.75, gloss=0.45)
BRASS = dict(albedo=0.8, metal=1.0, gloss=0.5)


def save(sheet, name):
    rgba = np.dstack([np.clip(sheet.rgb, 0, 1), np.clip(sheet.mask, 0, 1)])
    Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.png')
    print('saved', name, sheet.w, sheet.h)


def cut(photo, name, margin=16, cell=6.0, **dev):
    s = nc.print_photo(photo, cell=cell, **dev)
    s.cutout(margin=margin)
    save(s, name)


def watch():
    P = Photo(560, 660, seed=3, lift=30)
    cx, cy, R = 280, 370, 225
    P.ring(cx, cy - R - 38, 26, 40, **BRASS)                       # bow
    P.rod((cx, cy - R - 6), (cx, cy - R + 20), 22, **BRASS)         # crown stem
    P.disc(cx, cy - R - 10, 30, height=14, **BRASS)                 # crown
    P.disc(cx, cy, R, height=22, bevel=10, **BRASS)                  # case
    P.disc(cx, cy, R - 26, z=22, height=3, bevel=2, albedo=0.96, metal=0.0, gloss=0.25)   # enamel dial
    ticks = []
    for k in range(60):
        a = k / 60 * 2 * np.pi
        r0 = R - 44 if k % 5 == 0 else R - 38
        ticks.append([(cx + np.sin(a) * r0, cy - np.cos(a) * r0), (cx + np.sin(a) * (R - 32), cy - np.cos(a) * (R - 32))])
    P.lines(ticks, 3.0, 0.08)
    for h in range(1, 13):
        a = h / 12 * 2 * np.pi
        P.text(['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][h % 12],
               cx + np.sin(a) * (R - 78), cy - np.cos(a) * (R - 78), 34, tone=0.08)
    cut(P, 'watch')


def loco():
    P = Photo(1000, 560, seed=7, lift=30)
    P.rod((40, 500), (960, 500), 7, albedo=0.5, metal=0.9, gloss=0.4)         # rail
    P.poly([(130, 470), (790, 470), (790, 430), (130, 430)], height=14, albedo=0.18, metal=0.4)   # frame
    for x, r in ((250, 95), (440, 95), (630, 95)):                               # drivers with spokes
        P.disc(x, 400, r, z=14, height=14, bevel=5, **STEEL)
        P.ring(x, 400, r - 14, r, z=28, height=4, albedo=0.55, metal=0.9)
        for k in range(10):
            a = k / 10 * 2 * np.pi
            P.rod((x, 400), (x + np.cos(a) * (r - 14), 400 + np.sin(a) * (r - 14)), 5, z=28, albedo=0.5, metal=0.8)
        P.disc(x, 400, 18, z=32, height=6, albedo=0.6, metal=0.9)
    P.rod((250, 430), (630, 430), 9, z=36, albedo=0.65, metal=1.0, gloss=0.6)    # side rod
    for x in (800, 880):                                                           # pilot wheels
        P.disc(x, 448, 48, z=14, height=10, **STEEL)
    P.rod((300, 250), (860, 250), 92, z=20, **STEEL)                               # boiler
    for x in (420, 600, 760):
        P.ring(x, 250, 0, 4, z=40)                                                  # (keeps rivet rhythm subtle)
    P.dome(560, 160, 52, 34, z=40, **STEEL)                                        # steam dome
    P.rod((800, 150), (800, 40), 30, z=40, **STEEL)                                # stack
    P.rod((780, 44), (820, 44), 30, z=44, albedo=0.25, metal=0.6)                  # stack lip
    P.disc(868, 190, 30, z=50, height=18, albedo=0.9, metal=0.2, gloss=0.8)        # headlamp
    P.poly([(870, 330), (975, 470), (870, 470)], height=10, albedo=0.22, metal=0.5)   # cowcatcher
    P.poly([(90, 110), (320, 110), (320, 430), (90, 430)], z=20, height=24, albedo=0.2, metal=0.35)   # cab
    P.poly([(70, 90), (340, 90), (340, 120), (70, 120)], z=44, height=8, albedo=0.15, metal=0.3)      # roof
    P.poly([(130, 160), (210, 160), (210, 250), (130, 250)], z=44, height=2, albedo=0.92, metal=0, gloss=0.6)   # window
    cut(P, 'loco', margin=18)


def telegraph():
    P = Photo(700, 420, seed=11, lift=28)
    P.poly([(40, 330), (660, 330), (620, 250), (80, 250)], height=30, albedo=0.55, metal=0.0, gloss=0.5)   # walnut base
    P.disc(160, 285, 30, z=30, height=20, **BRASS)
    P.disc(520, 285, 30, z=30, height=20, **BRASS)
    P.rod((150, 230), (560, 200), 14, z=52, **BRASS)                                # lever
    P.rod((560, 200), (560, 150), 10, z=60, albedo=0.3, metal=0.2)                  # knob stem
    P.disc(560, 135, 50, z=64, height=24, bevel=12, albedo=0.08, metal=0.0, gloss=0.6)   # black knob
    P.spiral(330, 250, 4, 26, turns=5, width=4, z=50)                               # spring
    cut(P, 'telegraph')


def phone():
    P = Photo(460, 860, seed=13, lift=30)
    def rrect(x0, y0, x1, y1, r):
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for k in range(10):
                a = np.deg2rad(a0 + k * 9)
                pts.append((cx + np.cos(a) * r, cy + np.sin(a) * r))
        return pts
    P.poly(rrect(30, 30, 430, 830, 64), height=26, bevel=10, albedo=0.25, metal=0.8, gloss=0.6)
    P.poly(rrect(52, 52, 408, 808, 46), z=26, height=2, bevel=1, albedo=0.06, metal=0.0, gloss=0.9)
    cut(P, 'phone')


def newspaper():
    body = nc.newsprint(720, 560, columns=3, size=13, headline=0, folio=False, picture=False)
    s = Sheet(720, 900, body.colour, seed=21)
    s.rgb[340:] = body.rgb                                          # pseudo-text columns below a clean masthead
    s.text('THE SENTINEL', 360, 92, 64, font='news_bold', anchor='ms')
    s.rule(30, 112, 690, 112, width=2)
    s.text('INDIANAPOLIS, NOV. 17, 1883', 360, 146, 24, font='news_bold', anchor='ms')
    s.text('MARRY BY', 360, 238, 70, font='news_bold', anchor='ms')
    s.text('RAILROAD TIME', 360, 316, 64, font='news_bold', anchor='ms')
    s.tear(sides='lrb', depth=10)
    s.age(0.8)
    save(s, 'news')


def usmap():
    T = json.load(open('models/geo/countries-50m.json'))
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
    g = next(g for g in T['objects']['countries']['geometries'] if g.get('properties', {}).get('name') in ('United States of America', 'United States'))
    polys = [p[0] for p in g['arcs']] if g['type'] == 'MultiPolygon' else [g['arcs'][0]]
    main = max((ring(p) for p in polys), key=lambda r: sum(1 for x, y in r if -125 < x < -66 and 24 < y < 50))
    main = [(x, y) for x, y in main if -125.5 < x < -66 and 24 < y < 50]
    W, Hh = 1000, 620
    k = 0.79                                     # cos(38 deg): keeps the lower 48 from looking stretched
    def pr(x, y): return (40 + (x + 125) / 59 * (W - 80), 40 + (50 - y) / 26 * (Hh - 80) * 1 / k * 0.62)
    pts = [pr(x, y) for x, y in main]
    s = Sheet(W, Hh, '#efe3c8', seed=17)
    s.cut(pts)
    s.age(0.5)
    save(s, 'usmap')
    # zone meridians (75, 90, 105, 120 W) in map px, for the SVG overlay
    json.dump({'w': W, 'h': Hh, 'x': {m: pr(-m, 37)[0] for m in (75, 90, 105, 120)}}, open(f'{OUT}/usmap.json', 'w'))


def board():
    big = NewsCollage(2400, 5400, seed=99)
    big.board()
    for cx, cy, rot in ((180, 420, -6), (1150, 1900, 5), (2250, 380, 4), (180, 3700, 3), (2250, 2300, -4), (1250, 5150, 2), (2200, 4600, -3)):
        p = big.newsprint(420, 560, columns=2, size=11)
        p.tear(sides='lrtb', depth=9)
        p.age(1.0)
        big.paste(p, cx, cy, rot=rot, lift=0.5)
    big.save(f'{OUT}/board.jpg')
    print('saved board')


for f in (watch, loco, telegraph, phone, newspaper, usmap, board):
    f()
