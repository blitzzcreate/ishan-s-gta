# The wall of Qdoba: smooth blocks in half bond (block; dark: the two courses at the height of the sill), and what one sees in the window (win): a great print of a bowl with limes, faded green behind the glass, dim panes beside it, a name in thin handwriting. All our own drawing.
import math
import numpy as np
from PIL import Image, ImageFilter
B, C = 0.4064, 0.2032      # a block, a course
PARTS, PX, SEED = {'block': (8 * B, 8 * C), 'dark': (8 * B, 2 * C), 'win': (6.86, 2.0)}, 100, 5
def blocks(p, base, half, seed):      # half: the picture begins in the middle of a course, so that it goes on when it is laid mirrored above itself
    y, x = np.mgrid[0:p.H, 0:p.W] / p.k; y = y + (C / 2 if half else 0); j = np.floor(y / C + 1e-6).astype(int); u = x / B + (j % 2) * 0.5; i = np.floor(u + 1e-6).astype(int); g = np.random.default_rng(seed); t = g.normal(0, 1, (12, 12)); w = g.normal(0, 1, (12, 12)); tone, warm = t[j % 12, i % 12], w[j % 12, i % 12]
    fy, fx = np.minimum(y % C, C - y % C), np.minimum((u % 1) * B, B - (u % 1) * B); joint = np.clip(1.25 - np.minimum(fx, fy) / 0.0065, 0, 1)
    a = np.array(base, float) * (1 + 0.021 * tone + 0.045 * (p.noise(0.05, seed) - 0.5) + 0.07 * (p.noise(0.7, seed + 1) - 0.5))[..., None] + np.stack([0.7 * warm, 0 * warm, -1.1 * warm], -1); p.put(a * (1 - 0.24 * joint[..., None])); p.grain(0.016)
def window(p):
    w = p.w / 4; p.fill('#2f362f')
    # the print over the first two columns
    p.rect(0, 0, 2 * w, 2, '#46503f'); p.shape([[0.1, 1.55], [0.5, 1.95], [1.75, 2.0], [1.8, 1.72], [1.0, 1.70], [0.5, 1.45]], '#8fa58c', soft=1)      # a pale cloth above
    for x, y, a, b, c, t in [(2.2, 1.70, 0.34, 0.20, '#7a5742', 20), (2.75, 1.55, 0.50, 0.32, '#8d9f7d', -15), (3.1, 1.2, 0.36, 0.30, '#7f9372', 10), (2.6, 1.22, 0.30, 0.17, '#a3b092', 30), (2.95, 1.78, 0.3, 0.14, '#6d5a40', 0)]: p.oval(x, y, a, b, c, t)
    r = p.r
    for k in range(70): x, y = 2.05 + 1.35 * r.random(), 1.05 + 0.9 * r.random(); p.leaf(x, y, 0.10 + 0.12 * r.random(), 0.05, 360 * r.random(), r.choice(['#93a784', '#6f8560', '#b1bc9c', '#5d7250', '#86604a']))
    p.oval(1.42, 1.0, 0.98, 0.72, '#aebaa0', -8); p.oval(1.42, 1.0, 0.92, 0.665, '#39432f', -8)      # the bowl
    p.oval(1.35, 1.20, 0.74, 0.36, '#4d5236', -8)
    for k in range(60): a = 6.283 * r.random(); q = math.sqrt(r.random()); x, y = 1.35 + math.cos(a) * q * 0.72, 1.24 + math.sin(a) * q * 0.30; p.line([[x, y], [x + 0.10 * r.uniform(-1, 1), y + 0.08 * r.random()]], 0.022, r.choice(['#6b7046', '#858a5c', '#54583a', '#7c5f42']), thin=1)
    for x, y, q, t in [(0.98, 0.80, 0.24, 10), (1.36, 0.62, 0.25, 60), (1.75, 0.80, 0.22, 100), (1.18, 1.02, 0.17, 30)]:      # limes, cut across
        p.oval(x, y, q, q * 0.92, '#7f9560', t); p.oval(x, y, q * 0.88, q * 0.80, '#c3cda6', t)
        for i in range(8): a = math.radians(t + i * 45); b = math.radians(t + i * 45 + 36); p.shape([[x + math.cos(a) * q * 0.16, y + math.sin(a) * q * 0.14], [x + math.cos(a) * q * 0.76, y + math.sin(a) * q * 0.69], [x + math.cos((a + b) / 2) * q * 0.82, y + math.sin((a + b) / 2) * q * 0.75], [x + math.cos(b) * q * 0.76, y + math.sin(b) * q * 0.69]], '#9fb07c')
    p.shape([[0.42, 0.72], [0.55, 0.40], [0.85, 0.12], [1.30, 0.06], [1.42, 0.16], [1.05, 0.32], [0.72, 0.55]], '#b3cdbd', soft=1)      # a big pale leaf in front
    p.shape([[1.90, 0.06], [2.0, 0.42], [2.45, 0.05]], '#b9c7c6'); p.shape([[2.75, 0.10], [2.82, 0.62], [3.05, 0.78], [3.2, 0.60], [3.1, 0.12]], '#7d5040', soft=1); p.line([[2.62, 0.30], [2.80, 0.12], [3.1, 0.10]], 0.03, '#8d9a72', soft=1); p.line([[2.45, 1.0], [2.42, 0.1]], 0.05, '#8a9187')
    # the panes beside it: above dark, with the street in them; below pale blinds
    p.rect(2 * w, 1.0, 4 * w, 2, '#262c2c')
    for k in range(26): x = 2 * w + 0.12 + 1.0 * r.random(); y = 1.15 + 0.6 * r.random(); p.rect(x, y, x + 0.02 + 0.05 * r.random(), y + 0.08 + 0.18 * r.random(), r.choice(['#4a5260', '#3b4350', '#56504f', '#333b3c']))
    p.rect(2 * w, 0, 3 * w, 1.0, '#59655a'); p.rect(3 * w, 0, 4 * w, 1.0, '#5d6a5f'); p.shape([[2 * w + 0.95, 0.98], [2 * w + 1.02, 0.55], [2 * w + 0.98, 0.32], [2 * w + 1.08, 0.36], [2 * w + 1.09, 0.62]], '#1f2523', soft=1); p.rect(2 * w + 0.62, 0.30, 2 * w + 0.86, 0.75, '#5f5f4c')
    for x in (2 * w + 0.12, 2 * w + 1.18, 3 * w - 0.10, 3 * w + 0.10): p.rect(x, 0.06, x + 0.035, 0.36 + 0.2 * r.random(), '#8d9b90')
    p.rect(3 * w, 0, 4 * w, 0.20, '#6f8075'); p.rect(2 * w, 0.96, 4 * w, 1.0, '#39423b')
    # Redmond, in a thin hand
    L = {'R': [[[0, 0], [0.02, 0.20], [0.03, 0.30]], [[-0.03, 0.26], [0.09, 0.32], [0.15, 0.24], [0.04, 0.15], [0.15, 0.0]]], 'e': [[[0.0, 0.07], [0.08, 0.09], [0.06, 0.14], [0.01, 0.10], [0.02, 0.01], [0.10, 0.03]]], 'd': [[[0.09, 0.12], [0.02, 0.12], [0.01, 0.02], [0.08, 0.03], [0.11, 0.30], [0.11, 0.01]]], 'm': [[[0, 0], [0.01, 0.12], [0.05, 0.12], [0.055, 0.0], [0.06, 0.11], [0.10, 0.12], [0.11, 0.0]]], 'o': [[[0.05, 0.13], [0.0, 0.07], [0.04, 0.0], [0.09, 0.06], [0.05, 0.13]]], 'n': [[[0, 0], [0.01, 0.12], [0.06, 0.12], [0.08, 0.0]]]}
    x = 3 * w + 0.22
    for c, d in zip('Redmond', (0.17, 0.12, 0.14, 0.13, 0.11, 0.11, 0.13)):
        for P in L[c]: p.line([[x + a * 1.25, 0.52 + b * 1.25 + (x - 3 * w) * 0.03] for a, b in P], 0.017, '#1c211e', soft=1, thin=1)
        x += d * 1.25
    # behind glass everything is dimmer and greener, with a soft reflection from above
    a = p.arr(); y = 1 - np.mgrid[0:p.H, 0:p.W][0][..., None] / p.H; a = (a * 0.62 + a.mean(2, keepdims=True) * 0.30) * np.array([0.69, 0.74, 0.67]) * (0.84 + 0.20 * (1 - y)) + np.array([15, 18, 19]) * (0.25 + 0.75 * p.noise(1.1, 4)[..., None]); p.put(a); p.im = p.im.filter(ImageFilter.GaussianBlur(0.006 * p.k)); p.grain(0.02)
def paint(p, part):
    if part == 'win': window(p)
    else: blocks(p, (205, 200, 187) if part == 'block' else (163, 156, 144), part == 'block', 3 if part == 'block' else 8)
