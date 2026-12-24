# Crowds seen as rows of round heads: copper bowls with a dark star or a wheel in them, rims of many small ticks, black contours, torn strokes of paint between. Where each head sits, how it is turned, how many rays it has and which strokes cross it comes from our own dice; only the five palettes and the density are those of the real ones.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PARTS, PX = {f'p{i}': (3.66, 1.83) for i in range(5)}, 73
W, H = 3.66, 1.83
def c3(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def field(g, h, w, m, k=1):      # smooth chance over a piece of the picture, m: how many dots one hill is wide
    a = g.random((max(2, int(h / m) + 3), max(2, int(w / m) + 3), k)).astype('f4'); return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.Resampling.BICUBIC)) for i in range(k)], -1)
def head(p, g, x, y, r, pal, turn=None, squash=None, rays=None, rim=None):
    X, Y = p.to(x, y); R = r * p.k; m = int(R * 1.32) + 3; x0, y0 = int(X) - m, int(Y) - m; x1, y1 = x0 + 2 * m, y0 + 2 * m; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(p.W, x1), min(p.H, y1)
    if a1 <= a0 or b1 <= b0: return
    v, u = np.mgrid[b0:b1, a0:a1].astype('f4'); u = (u - X) / R; v = -(v - Y) / R; h, w = u.shape; n = field(g, h, w, max(4, R * 0.22), 3) - 0.5; u, v = u + n[..., 0] * 0.10, v + n[..., 1] * 0.10; q = squash or g.uniform(0.86, 1.0); T = g.uniform(0, 6.28) if turn is None else turn; ca, sa = math.cos(T), math.sin(T); s, t = u * ca + v * sa, (-u * sa + v * ca) / q; d = np.hypot(s, t); a = np.arctan2(t, s); old = np.asarray(p.im.crop((a0, b0, a1, b1))).astype('f4'); o = old.copy()
    def lay(c, k): nonlocal o; k = np.clip(k, 0, 1)[..., None]; o = o * (1 - k) + (c if isinstance(c, np.ndarray) and c.ndim == 3 else c3(c)) * k
    soft = lambda z, e=0.05: np.clip(z / e + 0.5, 0, 1); black = pal['black']; N = rays or int(g.integers(4, 8)); rm = rim if rim is not None else g.random() < 0.62; ri = 0.72 if rm else 0.94
    lay(black, soft(1.13 + 0.16 * n[..., 2] - d, 0.10) * 0.95); lay(pal['deep'][int(g.integers(len(pal['deep'])))], soft(1.0 - d) * 0.9)
    if rm:      # the rim: many small ticks, on a part of the round only
        k = int(R / 3.2) + 14; w0 = g.uniform(0, 6.28); on = np.cos(a - w0) > g.uniform(-0.9, 0.1); tick = np.clip(np.sin(a * k) * 2.2 + 0.5, 0, 1); lay(pal['tick'][int(g.integers(len(pal['tick'])))], soft(0.97 - d) * soft(d - 0.77) * tick * on * 0.92); lay('#e9dcc4', np.exp(-((d - 0.76) / 0.022) ** 2) * on * 0.7)
    c = np.array([c3(v) for v in pal['copper']]); lx, ly = g.uniform(-0.25, 0.05), g.uniform(0.05, 0.32); z = np.clip(1.02 - np.hypot(u - lx * ri, v - ly * ri) / (ri * 1.02), 0, 1) ** 1.15 * (len(c) - 1.001); i = z.astype(int); f = (z - i)[..., None]; ball = c[i] * (1 - f) + c[np.minimum(i + 1, len(c) - 1)] * f; ball *= (0.90 + 0.35 * n[..., 0])[..., None]; ln = np.sin(a * int(R / 2.6 + 9) + 3 * n[..., 1]); ball *= (1 + 0.13 * np.clip(ln, -1, 1) * np.clip(d * 1.6, 0, 1))[..., None]; lay(ball, soft(ri - d))
    blade = np.zeros_like(d)      # dark blades, no two alike, as if cut into the bowl
    w0 = g.uniform(0, 6.28); K = N if g.random() < 0.7 else 3
    for b in range(K):
        if g.random() < 0.16: continue
        e = (a - w0 - b * 6.2832 / K - g.normal(0, 0.16) + 3.1416) % 6.2832 - 3.1416; far = ri * g.uniform(0.62, 0.98); wd = g.uniform(0.30, 0.66) * (4.6 / K) ** 0.5; z = np.clip(d / far, 0, 1); blade = np.maximum(blade, soft(wd * np.clip(np.sin(np.pi * np.clip(0.18 + 0.82 * z, 0, 1)), 0, 1) ** 0.7 - np.abs(e + 0.35 * (z - 0.5)), 0.10) * soft(far - d, 0.05))
    core = ri * g.uniform(0.16, 0.34); lay(black, blade * soft(d - core, 0.04) * g.uniform(0.80, 0.98)); lay(ball * 1.08, soft(core - d, 0.04)); lay('#fff1dc', np.exp(-(np.hypot(u - lx * 0.5, v - ly * 0.55) / 0.055) ** 2) * 0.95)
    for _ in range(int(g.integers(2, 5))):      # torn pieces of color across it
        w0, wd, d0, dd = g.uniform(-3.14, 3.14), g.uniform(0.25, 0.9), g.uniform(0.30, 0.95) * ri, g.uniform(0.05, 0.16); e = np.abs((a - w0 + 3.1416) % 6.2832 - 3.1416); lay(pal['bits'][int(g.integers(len(pal['bits'])))], soft(wd - e + n[..., 1] * 0.8, 0.10) * soft(dd - np.abs(d - d0 + 0.10 * (a - w0)), 0.05) * g.uniform(0.65, 0.95))
    for _ in range(int(g.integers(1, 4))): w0, d0 = g.uniform(-3.14, 3.14), g.uniform(0.55, 1.02); e = np.abs((a - w0 + 3.1416) % 6.2832 - 3.1416); lay(pal['light'], np.exp(-((d - d0) / 0.022) ** 2) * soft(0.7 - e, 0.3) * 0.75)
    lay(black, np.exp(-((d - 1.05 - 0.08 * n[..., 1]) / 0.075) ** 2) * 0.92); p.im.paste(Image.fromarray(np.clip(o, 0, 255).astype('u1')), (a0, b0))
def rags(p, g, n, box, colors, r=(0.03, 0.10)):      # torn scraps of paint with a dark edge, some with a glint
    for _ in range(n):
        x, y, q, a = g.uniform(box[0], box[2]), g.uniform(box[1], box[3]), g.uniform(*r), g.uniform(0, 360); P = [(math.cos(i / 7 * 6.283) * q * g.uniform(0.4, 1.4), math.sin(i / 7 * 6.283) * q * g.uniform(0.25, 0.7)) for i in range(7)]
        with p.turned(x, y, a): p.shape(P, colors[int(g.integers(len(colors)))], soft=g.random() < 0.5, edge='#0b0a0c' if g.random() < 0.45 else None, wide=g.uniform(0.006, 0.014), much=g.uniform(0.75, 1))
def strokes(p, g, n, box, colors, wide, long, lean, wob=0.5, much=(0.7, 1.0), dry=0.35):      # torn strokes of a broad brush
    for _ in range(n):
        x, y = g.uniform(box[0], box[2]), g.uniform(box[1], box[3]); l, a = g.uniform(*long), math.radians(lean + g.normal(0, 22 * wob)); b = float(np.clip(g.normal(0, 0.22 * wob), -0.35, 0.35)) * l; P = [(x + math.cos(a) * l * t - math.sin(a) * b * t * (1 - t) * 4, y + math.sin(a) * l * t + math.cos(a) * b * t * (1 - t) * 4) for t in (0, 0.33, 0.66, 1)]; p.brush(P, g.uniform(*wide), colors[int(g.integers(len(colors)))], dry=dry, vary=0.16, much=g.uniform(*much))
def rows(g, L):      # heads in uneven rows: (height, how many, size, how uneven)
    o = []
    for y, n, r, u in L:
        x = g.uniform(-0.1, 0.1)
        while x < W + 0.1: q = r * g.uniform(1 - u, 1 + u); x += q * 0.95; o.append((x, y + g.normal(0, 0.09), q)); x += q * g.uniform(0.55, 1.15)
    return sorted(o, key=lambda q: -q[2] + g.uniform(-0.05, 0.05))
COPPER = ['#160c09', '#3c241a', '#6e4631', '#a87650', '#d8ab84', '#f6dcbc']
PAL = dict(teal=dict(black='#07090b', deep=['#0f1f22', '#1b3335', '#241814'], tick=['#b9ad98', '#8f8a80', '#c9a46a'], copper=COPPER, bits=['#a92a26', '#1f5a5e', '#cfc4bb', '#d88a9a', '#c9a436', '#e4ddd4'], light='#e9e2d8'),
    night=dict(black='#0a0a0e', deep=['#1a1c24', '#2a2030', '#14262e'], tick=['#b9ad98', '#a8988a'], copper=COPPER, bits=['#2a5f8a', '#a82c28', '#ddd6d2', '#cf8f9a', '#4a8f96'], light='#f0e9e4'),
    rust=dict(black='#1c0c0a', deep=['#3a1410', '#5a1c12', '#2a1512'], tick=['#e0cdb8', '#c08a6a'], copper=['#1c0a07', '#521a10', '#8f2f1a', '#bf5632', '#e09a74', '#f4d4ba'], bits=['#b8351c', '#8f2a18', '#e9dcc8', '#d9b89a', '#5a2a20', '#7fa3a6'], light='#f4e9da'),
    lemon=dict(black='#0b0a0a', deep=['#1a1614', '#2a2422', '#231a18'], tick=['#b9a68c', '#8f8478', '#a89a88'], copper=COPPER, bits=['#3a4f9a', '#8f3a38', '#c9c2bc', '#5f8f86', '#b98a96', '#8a8078'], light='#dcd6d0'),
    blue=dict(black='#0a0a14', deep=['#141c3a', '#1c2a58', '#2a1a30'], tick=['#c9b49a', '#8f93b0'], copper=['#1a0d0a', '#4e2814', '#9a5220', '#d8823a', '#f0b478', '#fde4c4'], bits=['#d86a2a', '#d98aa4', '#2f4fa8', '#ece2dc', '#6aa3c4', '#a83a50'], light='#f4ece6'))
def paint(p, part):
    k = int(part[1:]); g = np.random.default_rng([71, 82, 93, 64, 55][k]); A = (0, 0, W, H)
    if k == 0:      # deep teal and black, red and white torn through it, large bowls in three rows
        q = PAL['teal']; p.fill('#0d1618'); strokes(p, g, 26, A, ['#123236', '#1f5a5e', '#0a0c0e', '#1a4448', '#0f2226'], (0.18, 0.4), (0.5, 1.2), 12, 1.2); strokes(p, g, 9, (0, 0, W, 0.5), ['#d9c3c6', '#a92a26', '#e4d8d2', '#c46a70'], (0.06, 0.16), (0.3, 0.9), 4, 0.6); strokes(p, g, 6, (0.4, 1.0, 3.2, 1.25), ['#e0d0cc', '#b8322c', '#d9a0a4'], (0.10, 0.22), (0.4, 0.8), 8, 0.8); strokes(p, g, 8, (0, 0, W, H), ['#a92a26', '#cfc4bb'], (0.03, 0.07), (0.2, 0.6), 60, 1.6); rags(p, g, 90, A, ['#a92a26', '#1f5a5e', '#0a0c0e', '#d9c3c6', '#143a3e', '#2c7a7c', '#c46a70', '#0a0c0e'], (0.04, 0.16)); L = rows(g, [(1.58, 0, 0.21, 0.50), (1.20, 0, 0.11, 0.40), (0.90, 0, 0.21, 0.50), (0.55, 0, 0.10, 0.40), (0.30, 0, 0.21, 0.45)])
        for x, y, r in L: head(p, g, x, y, r, q)
        rags(p, g, 46, A, ['#a92a26', '#1f5a5e', '#0a0c0e', '#d9c3c6', '#0a0c0e', '#c9a436'], (0.02, 0.07))
        strokes(p, g, 14, A, ['#07090b', '#0d1618'], (0.02, 0.06), (0.2, 0.7), 80, 2.0); strokes(p, g, 9, A, ['#e4ddd4', '#b8322c', '#2c7a7c'], (0.015, 0.04), (0.12, 0.4), 30, 2.4)
    elif k == 1:      # small faces crowded above, a pale rose slope, long blue, red and white streaks below
        q = PAL['night']; p.fade('#15171f', '#23202a', 90); strokes(p, g, 14, (0, 0.55, W, 0.95), ['#c9989a', '#d9b4b0', '#a87a84', '#e4ccc6'], (0.14, 0.30), (0.7, 1.5), -9, 0.4); strokes(p, g, 12, (0, 0.0, W, 0.6), ['#0c0d12', '#1b2a44', '#14262e'], (0.10, 0.26), (0.6, 1.4), -10, 0.6); strokes(p, g, 11, (0, 0.05, W, 0.65), ['#2a6a9a', '#3f8fb8', '#a82c28', '#c4382c', '#e6dedb'], (0.05, 0.13), (0.5, 1.4), -12, 0.6)
        for x in np.linspace(0.1, 3.6, 13): p.brush([(x + g.normal(0, 0.03), 1.15), (x + g.normal(0, 0.06), 0.8), (x + g.normal(0, 0.08), g.uniform(0.2, 0.6))], g.uniform(0.03, 0.09), ['#0c0d12', '#1b1a22', '#2a5f8a'][int(g.integers(3))], dry=0.5, much=0.92)
        rags(p, g, 60, (0, 0.95, W, H), ['#2a2030', '#0a0a0e', '#a82c28', '#ddd6d2', '#2a5f8a', '#cf8f9a'], (0.03, 0.12)); rags(p, g, 34, (0, 0, W, 0.95), ['#0a0a0e', '#a82c28', '#2a6a9a', '#e6dedb', '#1b2a44'], (0.04, 0.16))
        for x, y, r in rows(g, [(1.64, 0, 0.16, 0.50), (1.36, 0, 0.13, 0.50), (1.08, 0, 0.13, 0.50)]): head(p, g, x, y, r, q)
        rags(p, g, 30, (0, 0.9, W, H), ['#0a0a0e', '#a82c28', '#ddd6d2', '#4a8f96'], (0.015, 0.05))
        strokes(p, g, 12, (0, 0.9, W, H), ['#e6dedb', '#a82c28', '#4a8f96'], (0.012, 0.035), (0.10, 0.35), 70, 2.2)
    elif k == 2:      # nothing but rust, brick, brown and off-white: wheels, curls, horns
        q = PAL['rust']; p.fill('#8f2f1c'); strokes(p, g, 30, A, ['#a8351c', '#6a2214', '#c04a28', '#4a1a12', '#7a2818'], (0.14, 0.34), (0.4, 1.1), 25, 2.2); strokes(p, g, 16, A, ['#e9dcc8', '#dcc0a4', '#efe6d6'], (0.05, 0.15), (0.2, 0.7), 40, 2.6)
        rags(p, g, 90, A, ['#a8351c', '#e9dcc8', '#4a1a12', '#c04a28', '#1c0c0a', '#dcc0a4', '#7a2818'], (0.04, 0.15))
        for x, y, r in rows(g, [(1.54, 0, 0.16, 0.60), (1.18, 0, 0.11, 0.50), (0.84, 0, 0.17, 0.60), (0.40, 0, 0.17, 0.60)]): head(p, g, x, y, r, q)
        rags(p, g, 60, A, ['#e9dcc8', '#1c0c0a', '#c04a28', '#5a1c12', '#f0e4d2'], (0.02, 0.07))
        for _ in range(26):      # curls and horns
            x, y, r, a0 = g.uniform(0, W), g.uniform(0, H), g.uniform(0.07, 0.20), g.uniform(0, 360); T = [(x + r * (1 - 0.65 * t) * math.cos(math.radians(a0 + 300 * t)), y + r * (1 - 0.65 * t) * math.sin(math.radians(a0 + 300 * t))) for t in np.linspace(0, g.uniform(0.5, 1), 14)]; c = ['#e9dcc8', '#1c0c0a', '#c04a28', '#f0e4d2', '#5a1c12'][int(g.integers(5))]; w = g.uniform(0.02, 0.05); p.line(T, w * 1.6, '#1c0c0a', thin=1, much=0.85); p.line(T, w, c, thin=1, much=0.95)
        strokes(p, g, 12, A, ['#1c0c0a', '#2a1210'], (0.02, 0.05), (0.2, 0.6), 70, 2.4)
    elif k == 3:      # black figures with copper heads before lemon yellow
        q = PAL['lemon']; p.fill('#d8c800'); strokes(p, g, 22, A, ['#ddd000', '#cfc000', '#e6dc10', '#c4b400'], (0.14, 0.3), (0.5, 1.2), 88, 0.7, dry=0.2); F = [(0.36, 1.30, 0.62), (1.02, 1.02, 0.50), (1.46, 1.52, 0.30), (2.42, 1.16, 0.62), (3.02, 1.44, 0.46), (3.46, 0.90, 0.42)]; body = ['#0b0a0a', '#151212', '#1f1a18', '#2a2320']
        for x, y, w in F:      # each a dark mass from the ground up to a round shoulder
            for i in range(9): u = (i / 8 - 0.5) * w; p.brush([(x + u * 1.05 + g.normal(0, 0.02), -0.05), (x + u + g.normal(0, 0.02), y * 0.5), (x + u * 0.82, y - abs(u) * 0.5)], w / 5, body[int(g.integers(4))], dry=0.18, much=0.98)
        strokes(p, g, 10, (0.1, 0.1, 3.5, 0.9), ['#6a2f2c', '#2f5a54', '#3a4f9a', '#8a8078'], (0.02, 0.06), (0.15, 0.5), 85, 1.4)
        for x, y, w in F:
            r = w * 0.42; head(p, g, x, y, r, q, rim=True); z = y - r * 1.7
            while z > 0.12:
                for s in (-1, 1):
                    if g.random() < 0.85: head(p, g, x + s * w * g.uniform(0.16, 0.30), z + g.normal(0, 0.03), g.uniform(0.075, 0.125), q)
                z -= g.uniform(0.22, 0.30)
        rags(p, g, 60, (0, 1.36, W, H), ['#c9c2bc', '#2a2320', '#8a8078', '#0b0a0a', '#8f3a38', '#3a4f9a'], (0.03, 0.10))
        for x, y, r in rows(g, [(1.60, 0, 0.15, 0.45)]): head(p, g, x, y, r, q)
        rags(p, g, 60, (0.1, 0.05, 3.56, 1.3), ['#0b0a0a', '#151212', '#6a2f2c', '#8a8078', '#2f5a54', '#0b0a0a'], (0.02, 0.07))
        strokes(p, g, 12, A, ['#0b0a0a', '#c9c2bc'], (0.012, 0.035), (0.12, 0.4), 75, 1.8)
    else:      # deep blue, orange and rose, everything turns
        q = PAL['blue']; p.fill('#16224a')
        for cx, cy, n in ((0.95, 1.05, 16), (2.60, 0.80, 18), (1.85, 0.20, 8)):
            for i in range(n): r, a0, a1 = 0.14 + 0.055 * i, g.uniform(0, 360), g.uniform(70, 210); p.brush([(cx + r * 1.25 * math.cos(math.radians(a0 + a1 * t)), cy + r * math.sin(math.radians(a0 + a1 * t))) for t in np.linspace(0, 1, 7)], g.uniform(0.05, 0.13), ['#1f3a8a', '#2f55b0', '#d86a2a', '#e08aa0', '#0f1734', '#e9b49a', '#24407a', '#b8482a'][int(g.integers(8))], dry=0.35, vary=0.15, much=0.95)
        rags(p, g, 50, A, ['#d86a2a', '#e08aa0', '#0f1734', '#e9b49a', '#2f55b0', '#ece2dc'], (0.03, 0.12))
        for x, y, r in rows(g, [(1.52, 0, 0.17, 0.60), (0.94, 0, 0.16, 0.60), (0.34, 0, 0.17, 0.60)]): head(p, g, x, y, r, q)
        rags(p, g, 40, A, ['#0a0a14', '#d86a2a', '#ece2dc', '#2f4fa8'], (0.02, 0.06))
        strokes(p, g, 16, A, ['#ece2dc', '#d86a2a', '#0a0a14', '#e08aa0'], (0.012, 0.04), (0.15, 0.5), 20, 2.4)
