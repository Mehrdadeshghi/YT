#!/usr/bin/env python3
"""Labels, credits, fades, grade for the Blender frames of the #243 animation test (same timing as scripts/alc3d/world.js).
Reads DIR/f%04d.jpg + DIR/anchors_*.json (screen anchors written by blend_alc.py), writes OUT/f%04d.jpg.
Run: python3 scripts/alc3d/overlay.py DIR OUT"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
FPS, CUT, END = 30, 7.4, 15.0
os.makedirs(OUT, exist_ok=True)
anc = {}
for f in glob.glob(f'{SRC}/anchors_*.json'): anc.update({int(k): v for k, v in json.load(open(f)).items()})
clamp = lambda x: min(1., max(0., x)); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(clamp((x - a) / (b - a)))
font = lambda px: ImageFont.truetype('fonts/Mono-500.woff2', px)

def spaced(d, xy, txt, f, fill, sp):   # letter-spaced text (Pillow has no letter-spacing)
    x, y = xy
    for ch in txt: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x

def label(img, txt, x, y, a, lead, S):
    if a <= 0: return img
    f = font(int(30 * S)); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    w = sum(ds.textlength(c, font=f) + 4 * S for c in txt); x = min(x, img.size[0] - w - 70 * S)
    for dd in (ds, d):
        col = (0, 0, 0, 230) if dd is ds else None
        if lead: dd.line([tuple(lead), (x - 14 * S, y - 10 * S)], fill=col or (255, 255, 255, 215), width=max(1, int(2 * S))); r = 5 * S; dd.ellipse([lead[0] - r, lead[1] - r, lead[0] + r, lead[1] + r], fill=col or (255, 255, 255, 255))
        dd.rectangle([x, y - 24 * S, x + 18 * S, y - 21 * S], fill=col or (200, 50, 42, 255))
        spaced(dd, (x + 30 * S, y - 36 * S), txt, f, col or (242, 239, 232, 255), 4 * S)
    sh = sh.filter(ImageFilter.GaussianBlur(10 * S)); lay = Image.alpha_composite(sh, lay)
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    return Image.alpha_composite(img, lay)

files = sorted(glob.glob(f'{SRC}/f*.jpg'))
rng = np.random.default_rng(1)
for p in files:
    i = int(os.path.basename(p)[1:5]); t = i / FPS; fnum = i + 1
    img = Image.open(p).convert('RGBA'); W, H = img.size; S = W / 1920
    A = anc.get(fnum, {})
    if t < CUT:
        img = label(img, 'ALCATRAZ · JUNE 11, 1962 · ABOUT 10 PM', 120 * S, 140 * S, ss(.6, 1.2, t) * (1 - ss(3.6, 4.1, t)), None, S)
        if 'raft' in A and A['raft'][2] > 0:
            x, y = A['raft'][0] * W, A['raft'][1] * H
            img = label(img, 'THE NORTHEAST SHORE · A BLIND SPOT', x + 90 * S, y - 120 * S, ss(4.4, 5, t) * (1 - ss(6.9, 7.3, t)), (x, y), S)
        cr = 'ILLUSTRATION · 3D RECONSTRUCTION · ISLAND AND BUILDINGS © OPENSTREETMAP CONTRIBUTORS'
    else:
        if 'pin2' in A:
            x, y = A['pin2'][0] * W, A['pin2'][1] * H
            img = label(img, 'THE PLAN: ANGEL ISLAND, THEN THE MAINLAND', x + 70 * S, y - 90 * S, ss(12.2, 12.8, t), (x, y), S)
        cr = 'GRAPHIC · MAP DATA © OPENSTREETMAP CONTRIBUTORS'
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); spaced(ImageDraw.Draw(sh), (56 * S, H - 64 * S), cr, font(int(20 * S)), (0, 0, 0, 200), 2 * S)
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(4 * S))); d = ImageDraw.Draw(img); spaced(d, (56 * S, H - 64 * S), cr, font(int(20 * S)), (232, 228, 218, 220), 2 * S)
    # grade: vignette, fine grain, fades at the cut and the end
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]; q = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2); a *= (1 - q * .7)[..., None]
    a += (rng.random((H, W, 1)) - .5) * .03
    fade = ss(0, .4, t) * (1 - ss(CUT - .35, CUT, t)) if t < CUT else ss(CUT, CUT + .4, t) * (1 - ss(END - .3, END, t))
    Image.fromarray((np.clip(a * fade, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/f{i:04d}.jpg', quality=93)
print('overlay', len(files))
