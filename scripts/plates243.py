#!/usr/bin/env python3
"""Plates for #243 (Alcatraz escape) in the documentary look of docs/style-simplicissimus.md: archive prints on a dark desk, a paper map of
San Francisco Bay (OSM coastline) and white line diagrams on a dark stage, red as the only accent. Stills only; the explainer engine moves
the camera over them. Inputs: out/ep243src/ (Commons photos + coast_osm.json, see sources.json). Output: scripts/explainer/ep243/*.jpg.
Run: .venv/bin/python scripts/plates243.py [name ...]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import polygonize, unary_union

SRC, OUT = 'out/ep243src', 'scripts/explainer/ep243'
W, H = 2400, 1350
RED = (210, 55, 43)
F = lambda name, size: ImageFont.truetype(f'fonts/{name}.woff2', size)
rng = np.random.default_rng(243)

def noise(w, h, sx, sy, seed):
    r = np.random.default_rng(seed).random((max(2, h // sy), max(2, w // sx))).astype(np.float32)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255

def vignette(im, k=.55, cx=.5, cy=.5):
    y, x = np.mgrid[0:im.height, 0:im.width]; d = np.sqrt(((x / im.width - cx) * 1.3) ** 2 + (y / im.height - cy) ** 2)
    m = np.clip(1 - k * np.clip(d - .25, 0, None) * 1.6, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im, np.float32) * m).astype(np.uint8))

def grade(im, warm=True, bw=False):
    """documentary grade: desaturated, lifted blacks, warm highlights"""
    im = im.convert('RGB')
    if bw: g = ImageOps.grayscale(im); im = Image.merge('RGB', (g, g, g))
    else: im = ImageEnhance.Color(im).enhance(.45)
    a = np.asarray(im, np.float32) / 255; a = a * .9 + .04
    if warm: a = a * np.array([1.04, 1.0, .9])
    return Image.fromarray((np.clip(a, 0, 1) ** 1.08 * 255).astype(np.uint8))

# ---------- archive desk ----------
def desk(seed=1):
    base = np.array([34, 25, 20], np.float32)
    grain = noise(W, H, 60, 2, seed) * .6 + noise(W, H, 400, 6, seed + 1) * .4
    planks = (np.sin(np.arange(H) / H * math.pi * 3.2 + seed) > .985)[:, None] * -.25
    a = base * (0.75 + .5 * grain[..., None] + planks[..., None])
    y, x = np.mgrid[0:H, 0:W]; light = np.exp(-(((x - W * .28) / (W * .55)) ** 2 + ((y - H * .2) / (H * .7)) ** 2))   # window light top left
    a = a * (0.55 + 1.1 * light[..., None]) + np.array([24, 14, 4]) * light[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def make_print(path, width, bw=None, border=.045, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop([int(c * s) for c, s in zip(crop, (im.width, im.height, im.width, im.height))])
    if bw is None: bw = np.asarray(im.convert('RGB'), np.float32).std(axis=2).mean() < 6
    im = grade(im, bw=bw); h = int(width * im.height / im.width); im = im.resize((width, h), Image.LANCZOS)
    b = int(width * border); card = Image.new('RGB', (width + 2 * b, h + 2 * b), (226, 219, 203)); card.paste(im, (b, b))
    paper = noise(card.width, card.height, 3, 3, 7)[..., None] * 18 - 9
    return Image.fromarray(np.clip(np.asarray(card, np.float32) + paper, 0, 255).astype(np.uint8))

def place(bg, card, cx, cy, angle=0, blur=0, shadow=28):
    rgba = card.convert('RGBA').rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', rgba.size, (0, 0, 0, 0)); sh.putalpha(rgba.getchannel('A').point(lambda v: int(v * .75)))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow))
    x, y = int(cx - rgba.width / 2), int(cy - rgba.height / 2)
    bg.paste(Image.new('RGB', sh.size, (0, 0, 0)), (x + shadow // 2, y + shadow), sh)
    if blur: rgba = rgba.filter(ImageFilter.GaussianBlur(blur))
    bg.paste(rgba, (x, y), rgba)

def slip(text, size=34):
    f = F('Mono-500', size); w = int(f.getlength(text)) + 60; im = Image.new('RGB', (w, size + 34), (232, 226, 210))
    ImageDraw.Draw(im).text((30, 15), text, font=f, fill=(30, 28, 26)); return im

def desk_plate(name, prints, seed=1, focus=(.5, .5)):
    bg = desk(seed)
    for p in prints:
        c = make_print(f"{SRC}/{p['src']}.jpg", p['w'], bw=p.get('bw'), crop=p.get('crop'))
        place(bg, c, p['x'] * W, p['y'] * H, p.get('a', 0), p.get('blur', 0))
        if p.get('slip'): place(bg, slip(p['slip']), p['x'] * W + p.get('sx', 0), p['y'] * H + c.height / 2 + 10, p.get('a', 0) * .6 - 1.5, p.get('blur', 0), 10)
    bg = vignette(bg, .7, *focus); save(bg, name)

# ---------- paper map ----------
LAT0, LAT1 = 37.770, 37.900
LONC = -122.455; LONW = (LAT1 - LAT0) * (W / H) / math.cos(math.radians(37.835)); LON0, LON1 = LONC - LONW / 2, LONC + LONW / 2
P = lambda lon, lat: ((lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H)
PLACES = {'alcatraz': (-122.4230, 37.8267), 'angel': (-122.4326, 37.8609), 'angel_s': (-122.4300, 37.8495), 'fortpoint': (-122.4771, 37.8106), 'limepoint': (-122.4790, 37.8255),
          'cronkite': (-122.5390, 37.8320), 'horseshoe': (-122.4760, 37.8320), 'sf': (-122.432, 37.783), 'marin': (-122.515, 37.848), 'tiburon': (-122.458, 37.874),
          'sausalito': (-122.488, 37.857), 'mainland_n': (-122.452, 37.882)}

def land_polys():
    d = json.load(open(f'{SRC}/coast_osm.json'))['elements']; frame = box(-122.615, 37.705, -122.305, 37.925)   # just inside the Overpass bbox
    lines = [LineString([(g['lon'], g['lat']) for g in e['geometry']]) for e in d if len(e.get('geometry', [])) > 1]
    clipped = [frame.intersection(l) for l in lines]   # cut ways at the frame so every open coastline ends on its edge
    polys = list(polygonize(unary_union([g for c in clipped if not c.is_empty for g in getattr(c, 'geoms', [c])] + [frame.exterior])))
    water_pt = Point(-122.43, 37.815)   # open bay next to Alcatraz
    water = [p for p in polys if p.contains(water_pt)]
    land = [p for p in polys if p not in water and p.area < frame.area * .9]
    # closed islands sit inside the water face: polygonize returns them as their own faces too
    return land, lines

def paper(seed=3):
    base = np.array([231, 220, 196], np.float32)
    a = base * (0.93 + .07 * noise(W, H, 300, 300, seed)[..., None] + .05 * noise(W, H, 3, 3, seed + 1)[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def map_plate(name, marks=(), routes=(), labels=True, seed=3):
    S2 = 2; im = paper(seed).resize((W * S2, H * S2)); d = ImageDraw.Draw(im)
    land, lines = land_polys(); Q = lambda lon, lat: tuple(v * S2 for v in P(lon, lat))
    water = Image.new('RGB', im.size, (98, 138, 134)); wn = noise(W * S2, H * S2, 400, 400, seed + 5)[..., None]
    water = Image.fromarray(np.clip(np.asarray(water, np.float32) * (0.92 + .12 * wn), 0, 255).astype(np.uint8))
    mask = Image.new('L', im.size, 255); md = ImageDraw.Draw(mask)
    for p in land:
        for g in ([p] if p.geom_type == 'Polygon' else p.geoms): md.polygon([Q(*c) for c in g.exterior.coords], fill=0)
    ring = mask.filter(ImageFilter.MaxFilter(1)).point(lambda v: 255 - v).filter(ImageFilter.GaussianBlur(14 * S2))   # light band along the shore
    im.paste(water, (0, 0), mask)
    im.paste(Image.new('RGB', im.size, (150, 182, 172)), (0, 0), Image.fromarray((np.asarray(ring, np.float32) * (np.asarray(mask) / 255) * .9).astype(np.uint8)))
    for ln in lines: d.line([Q(*c) for c in ln.coords], fill=(44, 46, 44), width=3 * S2)
    a, b = Q(*PLACES['fortpoint']), Q(*PLACES['limepoint']); d.line([a, b], fill=(60, 56, 52), width=7 * S2)    # Golden Gate Bridge
    serif, mono = F('Serif-700', 46 * S2), F('Mono-500', 26 * S2)
    def lab(key, txt, dx=0, dy=0, f=serif, fill=(40, 36, 32), anchor='mm'):
        x, y = Q(*PLACES[key]); d.text((x + dx * S2, y + dy * S2), txt, font=f, fill=fill, anchor=anchor)
    if labels:
        lab('sf', 'San Francisco'); lab('marin', 'Marin Headlands', f=F('Serif-700', 36 * S2)); lab('angel', 'Angel Island', 0, -10, F('Serif-700', 34 * S2))
        x, y = Q(*PLACES['alcatraz']); d.text((x + 34 * S2, y + 6 * S2), 'Alcatraz', font=F('Serif-700', 38 * S2), fill=(40, 36, 32), anchor='lm')
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; d.text((mx - 26 * S2, my), 'GOLDEN GATE BRIDGE', font=mono, fill=(50, 46, 42), anchor='rm')
        d.text((W * S2 - 60 * S2, H * S2 - 50 * S2), 'MAP DATA © OPENSTREETMAP CONTRIBUTORS', font=F('Mono-500', 18 * S2), fill=(90, 84, 76), anchor='rm')
        d.text((70 * S2, 70 * S2), 'SAN FRANCISCO BAY · 1962', font=F('Mono-500', 28 * S2), fill=(60, 56, 50))
    for pts, kind in routes:
        xy = [Q(*PLACES[p]) if isinstance(p, str) else Q(*p) for p in pts]; dash(d, xy, RED, 6 * S2, 22 * S2, 14 * S2) if kind == 'dash' else d.line(xy, fill=RED, width=6 * S2)
    for key, txt, side in marks:
        x, y = Q(*PLACES[key]) if isinstance(key, str) else Q(*key); r = 15 * S2
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(250, 240, 230), width=3 * S2)
        if txt:
            dx = 30 * S2 if side == 'r' else -30 * S2; d.text((x + dx, y), txt, font=F('Mono-500', 28 * S2), fill=(30, 28, 26), anchor='lm' if side == 'r' else 'rm')
    im = im.resize((W, H), Image.LANCZOS); im = vignette(im, .45); save(im, name)

def dash(d, xy, fill, width, on, off):
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L // (on + off)))
        for i in range(n + 1):
            s, e = i * (on + off) / L, min(1, (i * (on + off) + on) / L)
            if s < 1: d.line([(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s), (x0 + (x1 - x0) * e, y0 + (y1 - y0) * e)], fill=fill, width=width)

# ---------- dark stage line diagrams ----------
def stage(w=W, h=H):
    y, x = np.mgrid[0:h, 0:w]; r = np.sqrt(((x - w / 2) / (w * .6)) ** 2 + ((y - h * .45) / (h * .75)) ** 2)
    a = np.clip(30 - 22 * r, 8, 30)[..., None] * np.array([1, 1.04, 1.1]) + noise(w, h, 2, 2, 9)[..., None] * 6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

WL = (226, 228, 230); DIM = (120, 124, 130)
def route_plate(name, stage_n):
    S2 = 2; im = stage().resize((W * S2, H * S2)); d = ImageDraw.Draw(im); k = lambda *p: tuple(v * S2 for v in p)
    L = lambda pts, fill=WL, w=3: d.line([k(*p) for p in pts], fill=fill, width=w * S2)
    mono = F('Mono-500', 26 * S2)
    # cell house: three tiers of cells, utility corridor behind, empty top, roof with fan
    L([(260, 380), (1180, 380)], w=4); L([(260, 1180), (1180, 1180)], w=4); L([(260, 380), (260, 1180)]); L([(1180, 380), (1180, 1180)])
    for ty in (560, 740, 920): L([(260, ty), (1180, ty)], DIM, 2)
    for cx in range(260, 1181, 115): L([(cx, 920), (cx, 1180)], DIM, 2)
    L([(605, 560), (605, 1180)], DIM, 2); L([(675, 560), (675, 1180)], DIM, 2)                        # utility corridor
    d.rectangle([k(375, 1060), k(490, 1180)], outline=WL, width=3 * S2)                               # the cell
    d.rectangle([k(470, 1110), k(492, 1150)], outline=RED, width=3 * S2)                              # vent under the sink
    d.ellipse([k(600, 340), k(680, 420)], outline=WL, width=3 * S2); L([(640, 340), (640, 420)], WL, 2); L([(600, 380), (680, 380)], WL, 2)   # roof fan
    L([(1180, 420), (1300, 420), (1300, 1180)], WL, 3)                                                  # kitchen vent pipe
    L([(160, 1180), (1760, 1180)], WL, 3)                                                               # ground
    for fx in (1440, 1540):
        L([(fx, 1180), (fx, 990)], WL, 3); L([(fx - 30, 990 + 10 * (i % 2)) for i in range(0)] or [(fx - 28, 990), (fx + 28, 990)], WL, 2)
        for i in range(-2, 3): L([(fx + i * 12, 984), (fx + i * 12 + 8, 996)], WL, 2)
    L([(1760, 1180), (1900, 1250)], WL, 3)                                                             # shore
    for i in range(6): L([(1880 + i * 60, 1262 + (i % 2) * 10), (1910 + i * 60, 1256 + (i % 2) * 10)], DIM, 2)
    d.text(k(160, 300), 'CELL HOUSE · B BLOCK', font=F('Mono-500', 30 * S2), fill=DIM)
    path = [(492, 1130), (640, 1130), (640, 600), (640, 420), (640, 395), (1180, 395), (1300, 395), (1300, 1160), (1440, 975), (1540, 975), (1760, 1165), (1950, 1240)]
    cut = {1: 4, 2: 8, 3: len(path)}[stage_n]; dash(d, [k(*p) for p in path[:cut]], RED, 6 * S2, 20 * S2, 12 * S2)
    labs = [(1, (520, 1150), '1 VENT UNDER THE SINK', 'lt'), (1, (700, 640), '2 UTILITY CORRIDOR', 'lt'), (1, (700, 300), '3 FAN SHAFT TO THE ROOF', 'lt'),
            (2, (1330, 700), '4 KITCHEN VENT PIPE · 50 FT', 'lt'), (3, (1490, 930), '5 TWO FENCES · 12 FT', 'mb'), (3, (1800, 1110), '6 NORTHEAST SHORE', 'lt')]
    for s, p, t, an in labs:
        if s <= stage_n: d.text(k(*p), t, font=mono, fill=WL if s == stage_n else DIM, anchor=an)
    if stage_n == 3:
        d.polygon([k(1930, 1228), k(2010, 1228), k(2000, 1244), k(1940, 1244)], outline=RED, width=3 * S2)
    im = im.resize((W, H), Image.LANCZOS); save(vignette(im, .4), name)

def timeline_plate(name, ticks, events, title, w=4200):
    S2 = 1; im = stage(w, H); d = ImageDraw.Draw(im); y0 = 700; x0, x1 = 260, w - 260
    d.line([(x0, y0), (x1, y0)], fill=WL, width=3); mono, big = F('Mono-500', 30), F('Serif-700', 64)
    X = lambda v: x0 + (v - ticks[0][0]) / (ticks[-1][0] - ticks[0][0]) * (x1 - x0)
    for v, t in ticks: x = X(v); d.line([(x, y0 - 18), (x, y0 + 18)], fill=DIM, width=3); d.text((x, y0 + 50), t, font=mono, fill=DIM, anchor='mt')
    for i, (v, t, sub) in enumerate(events):
        x = X(v); up = i % 2 == 0; d.line([(x, y0), (x, y0 - 170 if up else y0 + 170)], fill=RED, width=3); d.ellipse([x - 12, y0 - 12, x + 12, y0 + 12], fill=RED)
        ty = y0 - 190 if up else y0 + 190; d.text((x, ty), t, font=big, fill=WL, anchor='mb' if up else 'mt')
        d.text((x, ty + (-80 if up else 80)), sub, font=mono, fill=DIM, anchor='mb' if up else 'mt')
    d.text((x0, 200), title, font=F('Mono-500', 34), fill=DIM); save(vignette(im, .35), name)

def island_plate(name):
    S2 = 2; im = stage().resize((W * S2, H * S2)); d = ImageDraw.Draw(im)
    d_ = json.load(open(f'{SRC}/coast_osm.json'))['elements']; a = Point(*PLACES['alcatraz'])
    isl = [e for e in d_ if len(e.get('geometry', [])) > 3 and LineString([(g['lon'], g['lat']) for g in e['geometry']]).distance(a) < .004]
    pts = [(g['lon'], g['lat']) for e in isl for g in e['geometry']]; lo = [p[0] for p in pts]; la = [p[1] for p in pts]
    cx, cy, s = (min(lo) + max(lo)) / 2, (min(la) + max(la)) / 2, 900 * S2 / max(max(lo) - min(lo), (max(la) - min(la)) / math.cos(math.radians(37.83)))
    Q = lambda lon, lat: (W * S2 / 2 + (lon - cx) * s * math.cos(math.radians(37.83)), H * S2 / 2 - (lat - cy) * s)
    for e in isl: d.line([Q(g['lon'], g['lat']) for g in e['geometry']], fill=WL, width=3 * S2)
    for i in range(1, 6):   # depth rings in the water
        for e in isl: d.line([((x - W * S2 / 2) * (1 + i * .1) + W * S2 / 2, (y - H * S2 / 2) * (1 + i * .1) + H * S2 / 2) for x, y in (Q(g['lon'], g['lat']) for g in e['geometry'])], fill=(60 - i * 6, 64 - i * 6, 70 - i * 6), width=2 * S2)
    d.text((140 * S2, 140 * S2), 'ALCATRAZ ISLAND · 37.83° N 122.42° W', font=F('Mono-500', 28 * S2), fill=DIM)
    save(vignette(im.resize((W, H), Image.LANCZOS), .4), name)

def photo_plate(name, src, bw=None, crop=None):
    im = Image.open(f'{SRC}/{src}.jpg').convert('RGB')
    if crop: im = im.crop([int(c * s) for c, s in zip(crop, (im.width, im.height, im.width, im.height))])
    if bw is None: bw = np.asarray(im, np.float32).std(axis=2).mean() < 6
    im = grade(im, bw=bw); k = max(W / im.width, H / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)); save(vignette(im, .6), name)

def save(im, name): os.makedirs(OUT, exist_ok=True); im.save(f'{OUT}/{name}.jpg', quality=88); print('wrote', name)

PLATES = {
  'island': lambda: island_plate('island'),
  'title': lambda: desk_plate('title', [dict(src='aerial1928', w=1500, x=.47, y=.5, a=-2.5), dict(src='tower', w=520, x=.83, y=.3, a=7, blur=5)], 1),
  'cellnight': lambda: photo_plate('cellnight', 'cell_dummy'),
  'heads': lambda: desk_plate('heads', [dict(src='heads', w=1300, x=.36, y=.62, a=3, blur=4), dict(src='head', w=900, x=.66, y=.45, a=-4)], 2, (.62, .45)),
  'roof': lambda: desk_plate('roof', [dict(src='roof', w=1600, x=.5, y=.52, a=1.5)], 3),
  'tower': lambda: desk_plate('tower', [dict(src='tower', w=760, x=.36, y=.5, a=-3), dict(src='guardhouse', w=1000, x=.7, y=.55, a=4, blur=4)], 4),
  'morris': lambda: desk_plate('morris', [dict(src='morris', w=700, x=.42, y=.46, a=-2, slip='FRANK LEE MORRIS · AZ-1441'), dict(src='aerial1928', w=900, x=.82, y=.7, a=8, blur=7)], 5, (.42, .46)),
  'brothers': lambda: desk_plate('brothers', [dict(src='john', w=720, x=.33, y=.46, a=-3, slip='JOHN WILLIAM ANGLIN · AZ-1476'), dict(src='clarence', w=720, x=.67, y=.47, a=2.5, slip='CLARENCE ANGLIN · AZ-1485')], 6),
  'vent': lambda: photo_plate('vent', 'vent_hole'),
  'grid': lambda: desk_plate('grid', [dict(src='grid', w=1200, x=.45, y=.5, a=-2), dict(src='vent', w=700, x=.82, y=.3, a=6, blur=6)], 7, (.45, .5)),
  'corridor': lambda: photo_plate('corridor', 'corridor2'),
  'pillow': lambda: photo_plate('pillow', 'cell_dummy2'),
  'power': lambda: desk_plate('power', [dict(src='sallyport', w=1250, x=.4, y=.52, a=-2), dict(src='northend', w=820, x=.78, y=.36, a=5, blur=5)], 8, (.4, .52)),
  'route1': lambda: route_plate('route1', 1), 'route2': lambda: route_plate('route2', 2), 'route3': lambda: route_plate('route3', 3),
  'night': lambda: timeline_plate('night', [(21, '9 PM'), (22, '10 PM'), (23, '11 PM'), (24, 'MIDNIGHT'), (25, '1 AM'), (26, '2 AM'), (27, '3 AM'), (28, '4 AM'), (29, '5 AM'), (30, '6 AM'), (31, '7 AM'), (32, '8 AM')],
                                  [(21.5, '9:30 PM', 'LIGHTS OUT'), (22, '~10 PM', 'RAFT LAUNCHED (ESTIMATE)'), (23.5, '11:30 PM', 'DELFT STUDY: BEST TIME TO LEAVE'), (31, '7:00 AM', 'ESCAPE DISCOVERED')], 'NIGHT OF 11–12 JUNE 1962'),
  'years': lambda: timeline_plate('years', [(1960, '1960'), (1970, '1970'), (1980, '1980'), (1990, '1990'), (2000, '2000'), (2010, '2010'), (2020, '2020'), (2026, '2026')],
                                  [(1962, '1962', 'THE ESCAPE'), (1963, '1963', 'ALCATRAZ CLOSED'), (1979, '1979', 'FBI CLOSES ITS FILE'), (2013, '2013', 'A LETTER SIGNED “JOHN”'), (2014, '2014', 'DELFT CURRENT STUDY'), (2026, '2026', 'MARSHALS CASE STILL OPEN')], 'THE CASE'),
  'bay': lambda: map_plate('bay'),
  'plan': lambda: map_plate('plan', marks=[('alcatraz', '', 'r'), ('angel_s', 'ANGEL ISLAND · THE PLAN', 'r')], routes=[(['alcatraz', 'angel_s', 'mainland_n'], 'dash')]),
  'finds': lambda: map_plate('finds', marks=[('alcatraz', '', 'r'), ('angel_s', 'JUNE 14 · PADDLE', 'r'), ('cronkite', 'JUNE 21 · LIFE VEST', 'r')]),
  'scott': lambda: map_plate('scott', marks=[('alcatraz', '', 'r'), ('fortpoint', 'DEC 1962 · FORT POINT', 'l')], routes=[(['alcatraz', 'fortpoint'], 'dash')]),
  'delft': lambda: map_plate('delft', marks=[('alcatraz', '', 'r'), ('horseshoe', 'HORSESHOE BAY', 'l'), ('angel_s', 'DEBRIS DRIFT', 'r')], routes=[(['alcatraz', (-122.455, 37.822), 'horseshoe'], 'dash'), (['alcatraz', 'angel_s'], 'line')]),
}
if __name__ == '__main__':
    for n in (sys.argv[1:] or PLATES): PLATES[n]()
