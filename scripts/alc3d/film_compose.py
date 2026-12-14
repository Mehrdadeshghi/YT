#!/usr/bin/env python3
"""#243 full film: cuts the Blender shots (film.py, RAW/f%05d.jpg = frame index at 30 fps) into the finished explainer video on its own audio.
Per 3D frame: soft grade (vignette + grain, like the explainer), kicker top-left (red dash, mono caps), honest chip bottom-left
'ILLUSTRATION · 3D RECONSTRUCTION'. 10-frame dissolves where 3D meets the explainer. Shots: scripts/alc3d/film243.json.
Run: python3 scripts/alc3d/film_compose.py ORIGINAL.mp4 RAW OUT.mp4"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ORIG, RAW, OUTF = sys.argv[1:4]
SH = json.load(open('scripts/alc3d/film243.json')); FPS = SH['fps']; W, H = 1920, 1080; FADE = 10
font = ImageFont.truetype('fonts/Mono-500.woff2', 26); small = ImageFont.truetype('fonts/Mono-500.woff2', 19)
shot_of = {}
for s in SH['shots']:
    for i in range(math.ceil(s['t0'] * FPS), math.ceil(s['t1'] * FPS)): shot_of[i] = s
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .38 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) * .55 - .12, 0, 1))[..., None].astype(np.float32)
rng = np.random.default_rng(3)

def spaced(d, x, y, txt, fill, sp=4, f=None):
    f = f or font
    for ch in txt: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x

def text_layer(img, s, t):
    a = min(1., (t - s['t0']) / .5, (s['t1'] - t) / .3) if s['kick'] else 0
    d = ImageDraw.Draw(img, 'RGBA')
    if a > 0:
        al = int(255 * max(0, a)); d.rectangle([96, 118, 118, 121], fill=(200, 50, 42, al))
        for dx, dy, col in ((2, 2, (0, 0, 0, int(al * .55))), (0, 0, (240, 236, 226, al))): spaced(d, 132 + dx, 104 + dy, s['kick'], col)
    for dx, dy, col in ((2, 2, (0, 0, 0, 150)), (0, 0, (225, 220, 210, 200))): spaced(d, 58 + dx, H - 58 + dy, 'ILLUSTRATION · 3D RECONSTRUCTION', col, 3, small)
    return img

def grade(fr):
    f = fr.astype(np.float32) * VIG
    f += rng.normal(0, 4.5, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return np.clip(f, 0, 255).astype(np.uint8)

dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', ORIG, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', ORIG,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', OUTF], stdin=subprocess.PIPE)
i = used = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    o = np.frombuffer(buf, np.uint8).reshape(H, W, 3); s = shot_of.get(i); p = f'{RAW}/f{i:05d}.jpg'
    if s and os.path.exists(p):
        t = i / FPS; im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
        im = text_layer(Image.fromarray(grade(np.asarray(im))), s, t); v = np.asarray(im)
        k_in = next((j for j in range(FADE) if (i - j - 1) not in shot_of), FADE); k_out = next((j for j in range(FADE) if (i + j + 1) not in shot_of), FADE)
        a = min(1., (k_in + .5) / FADE if i > 0 else 1., (k_out + .5) / FADE)
        o = (v.astype(np.float32) * a + o.astype(np.float32) * (1 - a)).astype(np.uint8); used += 1
    elif s: print('missing 3D frame', i, file=sys.stderr)
    enc.stdin.write(o.tobytes()); i += 1
enc.stdin.close(); enc.wait(); print('frames', i, '3D', used)
