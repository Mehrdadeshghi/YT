"""Soft piano + string pad for the 10 s mascot test, synthesized (no sound files). python music.py OUT.wav"""
import sys, numpy as np, soundfile as sf
SR, D = 44100, 10.0
t = np.arange(int(SR * D)) / SR
f = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros_like(t)
def piano(m, t0, v=0.25, dur=2.5):
    i = int(t0 * SR); n = min(len(t) - i, int(dur * SR)); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f(m) * k * tt) / k ** 1.6 for k in (1, 2, 3, 4)) * np.exp(-tt * 2.2) * (1 - np.exp(-tt * 300))
    out[i:i + n] += v * s
chords = [(0, [60, 64, 67, 71]), (2.5, [57, 60, 64, 67]), (5.0, [53, 57, 60, 64]), (6.0, [55, 59, 62, 67]), (8.2, [48, 60, 64, 67, 72])]
for t0, ch in chords:
    for k, m in enumerate(ch): piano(m, t0 + k * 0.09, 0.18 if t0 < 8 else 0.22, 1.8 if t0 < 8 else 2.0)
melody = [(0.6, 76), (1.2, 74), (1.8, 72), (3.1, 72), (3.7, 71), (4.3, 69), (5.4, 72), (6.05, 79), (6.6, 77), (7.1, 76), (7.6, 74), (8.25, 76)]
for t0, m in melody: piano(m, t0, 0.2, 2.0)
# string pad: slow attack, swells with the page burst
for t0, ch in chords:
    t1 = next((c[0] for c in chords if c[0] > t0), D); a = (t >= t0) & (t < t1 + 0.4)
    env = np.clip((t - t0) / 0.6, 0, 1) * np.clip((t1 + 0.4 - t) / 0.4, 0, 1)
    for m in ch: out += a * env * 0.05 * (np.sin(2 * np.pi * f(m - 12) * t) + 0.5 * np.sin(2 * np.pi * f(m) * 1.003 * t))
out *= 0.6 + 0.7 * np.clip((t - 5.5) / 0.6, 0, 1) * np.clip((9.4 - t) / 2, 0.4, 1)   # quiet start, swell at the burst
out *= np.clip((D - t) / 0.8, 0, 1) * np.clip(t / 0.3, 0, 1)
out = np.convolve(out, np.r_[1, np.zeros(2205), 0.3, np.zeros(4410), 0.15])[:len(t)]  # small room
sf.write(sys.argv[1], (out / np.abs(out).max() * 0.5).astype(np.float32), SR)
