#!/usr/bin/env python3
"""#244 The ring on your finger — assembles the film from painterly key frames (scripts/ring2d/<shot>.jpg, Figma image generation) and their
Wan 2.2 clips (CLIPS/<shot>.mp4, workflow animate.yml) on the finished audio (hf-render release, black carrier video).
Shots start on spoken words (scripts/ring2d/words.json = Whisper word times of that audio). A shot without a clip shows its still with a slow
push-in. Clips: first 61-frame part only, motion-interpolated to half speed, slowed ≤ 1.5x more if the shot is longer, longer ones trimmed. 12-frame dissolves, soft vignette + grain, era kicker
top-left (red dash, mono caps), honest chip bottom-left. Run: python3 scripts/ring2d/compose.py CARRIER.mp4 CLIPS OUT.mp4 [--stills]"""
import json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CAR, CLIPS, OUTF = sys.argv[1:4]; STILLS = '--stills' in sys.argv
D = 'scripts/ring2d'; FPS, W, H, FADE = 30, 1920, 1080, 12
# (shot, words it starts on — searched after the previous shot's start, kicker shown from this shot)
PLAN = [('n1_hands', 'look at', 'THE NILE · A LEGEND'), ('nile_wide', 'where did', ''), ('n3_ring', 'it has no', ''), ('n4_silhouette', "it's a beautiful", ''),
        ('r1_atrium', 'ancient rome', 'ANCIENT ROME · 2ND CENTURY BC'), ('r2_tray', 'one of gold', ''), ('r3_iron', 'from this hour', ''), ('r4_contract', 'back then', ''),
        ('r5_writer', 'and the finger', 'THE VENA AMORIS'), ('r6_vein', 'a vein', ''), ('r7_book', 'it was still', '1686'),
        ('g1_goldsmith', '1477', '1477'), ('g2_tweezers', 'small diamonds', ''), ('g3_hall', "it's for archduke", 'MAXIMILIAN OF AUSTRIA · MARY OF BURGUNDY'),
        ('g4_ring', "it's the first", 'GHENT · AUGUST 19, 1477'), ('g5_nobles', 'and after them', ''),
        ('w1_trench', '1944', 'FRANCE · WINTER 1944'), ('w2_jeweller', 'in britain', 'BRITAIN · WARTIME RINGS FROM 1942'), ('w3_soldier', 'in america', ''),
        ('t1_living', 'today', 'TEHRAN · TODAY'), ('t2_boy', 'their son', ''), ('t3_right', 'in germany', 'GERMANY · POLAND · RUSSIA'),
        ('t4_rings', 'from reeds', ''), ('t5_hands', 'which', 'LEFT OR RIGHT?')]
WD = json.load(open(f'{D}/words.json'))
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
TOK = [norm(w['w']) for w in WD]
def at(seq, after):
    q = [norm(x) for x in seq.split()]
    for i in range(len(WD) - len(q) + 1):
        if WD[i]['s'] >= after and TOK[i:i + len(q)] == q: return WD[i]['s']
    raise KeyError(seq)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', CAR], capture_output=True, text=True).stdout)
SH = []
prev = 0.
for k, (n, w, kick) in enumerate(PLAN):
    t0 = 0. if k == 0 else max(0., at(w, prev + .3) - .25); prev = t0
    SH.append(dict(n=n, t0=t0, kick=kick))
for a, b in zip(SH, SH[1:]): a['t1'] = b['t0']
SH[-1]['t1'] = dur
for s in SH: print(f"{s['n']:14s} {s['t0']:6.2f}–{s['t1']:6.2f} ({s['t1'] - s['t0']:.1f}s) {s['kick']}")

font = ImageFont.truetype('fonts/Mono-500.woff2', 26); small = ImageFont.truetype('fonts/Mono-500.woff2', 19)
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .34 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) * .55 - .12, 0, 1))[..., None].astype(np.float32)
rng = np.random.default_rng(3)

def load_clip(n):
    p = f'{CLIPS}/{n}.mp4'
    if STILLS or not os.path.exists(p): return None
    # only the first 61-frame part (later parts drift), motion-interpolated to twice the frames → played at 24 fps = smooth half speed
    hd = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout) >= 1000
    # HD clips (Veo) are clean over their full length: no trim, no interpolation
    vf = f'scale={W}:{H}:flags=lanczos' if hd else f'trim=end_frame=61,minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6'
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), 24.
CACHE = {}
def frame_of(s, t):
    n = s['n']
    if n not in CACHE:
        CACHE[n] = load_clip(n)
        if CACHE[n] is None: CACHE[n] = Image.open(f'{D}/{n}.jpg').convert('RGB')
    c = CACHE[n]; u = (t - s['t0']) / max(.1, s['t1'] - s['t0'])
    if isinstance(c, Image.Image):   # still: slow push-in to the centre
        z = 1 + .07 * u; iw, ih = c.size; cw, ch = iw / z, ih / z; box = ((iw - cw) / 2, (ih - ch) / 2, (iw + cw) / 2, (ih + ch) / 2)
        return np.asarray(c.resize((W, H), Image.LANCZOS, box=box))
    fr, cfps = c; L = len(fr) / cfps; span = s['t1'] - s['t0'] + FADE / FPS
    rate = max(1 / 1.5, min(1., L / span))   # slow a short clip a little more, never speed up; then hold the last frame
    return fr[min(len(fr) - 1, int((t - s['t0']) * rate * cfps))]

def spaced(d, x, y, txt, fill, sp=4, f=None):
    f = f or font
    for ch in txt: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp

def finish(arr, s, t):
    f = arr.astype(np.float32) * VIG + rng.normal(0, 4., (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    if s['kick']:
        a = max(0., min(1., (t - s['t0'] - .3) / .5, (s['t1'] - t) / .4)); al = int(255 * a)
        if al: d.rectangle([96, 118, 118, 121], fill=(200, 50, 42, al))
        for dx, dy, col in ((2, 2, (0, 0, 0, int(al * .55))), (0, 0, (240, 236, 226, al))):
            if al: spaced(d, 132 + dx, 104 + dy, s['kick'], col)
    for dx, dy, col in ((2, 2, (0, 0, 0, 150)), (0, 0, (225, 220, 210, 200))): spaced(d, 58 + dx, H - 58 + dy, 'ILLUSTRATION · AI-ANIMATED', col, 3, small)
    return np.asarray(im)

enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', CAR,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', OUTF], stdin=subprocess.PIPE)
N = int(dur * FPS); k = 0
for i in range(N):
    t = i / FPS
    while k < len(SH) - 1 and t >= SH[k]['t1']: k += 1
    s = SH[k]; v = frame_of(s, t).astype(np.float32)
    if k > 0 and t < s['t0'] + FADE / FPS:   # dissolve from the previous shot (which keeps running)
        a = (t - s['t0']) / (FADE / FPS); v = v * a + frame_of(SH[k - 1], t).astype(np.float32) * (1 - a)
    if t > dur - .8: v *= max(0., (dur - t) / .8)
    enc.stdin.write(finish(v, s, t).tobytes())
    if k > 1: CACHE.pop(SH[k - 2]['n'], None)
enc.stdin.close(); enc.wait(); print('frames', N)
