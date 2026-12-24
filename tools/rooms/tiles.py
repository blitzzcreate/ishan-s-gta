# tiles.py [name ...]      makes the surfaces of the library that nobody has photographed for us, from numbers alone: hand-made glazed wall tile, small hexagons, a cement tile with a pattern, a pressed tin ceiling, terrazzo.
# Each goes to $ROOMLIB/mats/<name>/ as color.jpg, normal.png (y up), rough.jpg, meta.json. All of them join without a seam, and all are near white, so that a room can give them any color.
# Runs with a plain Python that has numpy, scipy and PIL
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[2] / 'lib') / 'mats'; TAU = 2 * np.pi


def noise(n, scale, seed, sharp=1.0):      # clouds that join at the edges, about `scale` dots wide: mean 0, spread 1
    r = np.random.default_rng(seed).standard_normal((n, n)); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n))); q = np.fft.ifft2(np.fft.fft2(r) * np.exp(-(f * scale) ** 2 * 6 * sharp)).real; return (q - q.mean()) / q.std()
def blur(a, s): return nd.gaussian_filter(a, s, mode='wrap')
def step(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def grid(n): v = (np.arange(n) + 0.5) / n; return np.meshgrid(v, v)      # x right, y down, 0..1


def save(name, size, color, high, rough, what, bump=1.0):      # color: 0..1 as on a screen (n, n, 3); high: meters
    n = high.shape[0]; d = size / n; gx = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / (2 * d) * bump; gy = (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / (2 * d) * bump; q = np.stack([-gx, gy, np.ones_like(gx)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True)
    o = LIB / name; o.mkdir(parents=True, exist_ok=True); f = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    f(color).save(o / 'color.jpg', quality=93); f(q * 0.5 + 0.5).save(o / 'normal.png'); f(rough).save(o / 'rough.jpg', quality=93); (o / 'meta.json').write_text(json.dumps(dict(size=size, what=what, source='made by tools/rooms/tiles.py', license='own'))); f(color).resize((256, 256), Image.LANCZOS).save(o / 'look.jpg'); print(name, color.reshape(-1, 3).mean(0).round(3), 'steepest', round(float(np.hypot(gx, gy).max()), 2))


def glazed(n=1024, size=1.0, k=10):      # zellige: ten by ten centimeters, cut by hand, no two of the same white, each lying a little askew
    x, y = grid(n); r = np.random.default_rng(5); wx, wy = noise(n, 60, 1) * 0.012 + noise(n, 14, 2) * 0.006, noise(n, 60, 3) * 0.012 + noise(n, 14, 4) * 0.006; u, v = x * k + wx, y * k + wy; i, j = np.floor(u).astype(int) % k, np.floor(v).astype(int) % k; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    T = lambda lo, hi: r.uniform(lo, hi, (k, k))[j, i]; cut = T(0.462, 0.482); e = cut - np.maximum(np.abs(a - T(-0.008, 0.008)), np.abs(b - T(-0.008, 0.008))); corner = (0.5 - np.abs(a)) + (0.5 - np.abs(b)); e = np.minimum(e, (corner - T(0.05, 0.1)) * 0.7) - np.clip(noise(n, 7, 6) - 1.7, 0, 1) * 0.03 * (e < 0.06)      # how far inside the tile, in tiles
    on = step(e, 0.0, 0.012); wave = noise(n, 46, 7) * 0.00045 + noise(n, 18, 8) * 0.00009; high = on * (0.0026 + T(-0.0007, 0.0007) + a * 0.1 * T(-0.034, 0.034) + b * 0.1 * T(-0.034, 0.034) + wave) - np.exp(-np.clip(e, 0, 1) / 0.03) * 0.0011 * on
    pit = step(noise(n, 5, 9), 2.35, 2.9) * on; high -= pit * 0.0004; tone = T(0.80, 1.0) ** 1.0 + noise(n, 40, 10) * 0.022 + noise(n, 9, 11) * 0.008; tone -= np.exp(-np.clip(e, 0, 1) / 0.028) * 0.10; tone -= pit * 0.25
    hue = T(-1, 1); c = np.stack([tone + hue * 0.014, tone + 0.004, tone - hue * 0.02], -1); g = 0.70 + noise(n, 3, 12) * 0.03 + noise(n, 80, 13) * 0.02; color = c * on[..., None] + (np.stack([g, g * 0.985, g * 0.955], -1)) * (1 - on[..., None])
    save('tile_glazed', size, color, blur(high, 1.1), on * (0.10 + 0.05 * step(noise(n, 30, 14), -1, 2) + pit * 0.5) + (1 - on) * 0.85, 'hand-made glazed wall tile, 10 x 10 cm, near white; tint it')


def hexes(n=1024, size=0.6, cols=12, rows=14):      # white hexagons of five centimeters, now and then a dark flower
    x, y = grid(n); r = np.random.default_rng(8); U, V = x * cols, y * rows; best = np.full((n, n), 9.0); second = best.copy(); I = np.zeros((n, n), int); J = I.copy()
    q0 = np.floor(V).astype(int)
    for dj in (-1, 0, 1):
        j = q0 + dj; off = 0.5 * (j % 2)
        for di in (-1, 0, 1): i = np.floor(U - off).astype(int) + di; dx, dy = U - (i + 0.5 + off), (V - (j + 0.5)) * 0.857; d = np.hypot(dx, dy); m = d < best; second = np.where(m, best, np.minimum(second, d)); I = np.where(m, i % cols, I); J = np.where(m, j % rows, J); best = np.where(m, d, best)
    e = (second - best) / 2 - 0.022; on = step(e, 0.0, 0.03); T = lambda lo, hi: r.uniform(lo, hi, (rows, cols))[J, I]
    dark = np.zeros((rows, cols), bool)
    for ci, cj in ((3, 3), (9, 10)):
        for i, j in [(0, 0)] + ([(-1, 0), (1, 0), (0, -1), (1, -1), (0, 1), (1, 1)] if cj % 2 else [(-1, 0), (1, 0), (-1, -1), (0, -1), (-1, 1), (0, 1)]): dark[(cj + j) % rows, (ci + i) % cols] = True
    for ci, cj in ((3, 3), (9, 10)): dark[cj, ci] = False
    dk = dark[J, I]; tone = np.where(dk, 0.105 + T(-0.02, 0.03), T(0.86, 0.95)) + noise(n, 50, 1) * 0.012 + noise(n, 4, 2) * 0.006; c = np.stack([tone, tone * 0.995, tone * np.where(dk, 1.03, 0.965)], -1); dirt = 0.42 + noise(n, 90, 3) * 0.05 + noise(n, 3, 4) * 0.03; g = np.stack([dirt, dirt * 0.97, dirt * 0.92], -1)
    c *= (1 - 0.045 * step(noise(n, 120, 5), 0.0, 2.2))[..., None]; high = on * (0.0009 + T(-0.00012, 0.00012) + noise(n, 12, 6) * 0.00001) - np.exp(-np.clip(e, 0, 1) / 0.05) * 0.0003 * on
    save('tile_hex', size, c * on[..., None] + g * (1 - on[..., None]), blur(high, 0.9), on * (0.34 + 0.08 * step(noise(n, 40, 7), -1, 2)) + (1 - on) * 0.9, 'small unglazed hexagons, white with dark flowers')


def pattern(n=1024, size=0.8, k=4):      # cement tile, twenty centimeters: a star in the middle, a quarter of a flower in every corner, so that four of them make one
    S = 2; N = n * S; x, y = grid(N); r = np.random.default_rng(12); u, v = x * k, y * k; i, j = np.floor(u).astype(int) % k, np.floor(v).astype(int) % k; a, b = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5; A = np.arctan2(b, a); R = np.hypot(a, b); s = 1.5 / (n / k)
    star = np.minimum(np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / np.sqrt(2)); one = 1 - step(star, 0.245 - s, 0.245 + s); two = 1 - step(star, 0.165 - s, 0.165 + s); bud = 1 - step(R - 0.075 - 0.03 * np.cos(8 * A), -s, s)
    ca, cb = 0.5 - np.abs(a), 0.5 - np.abs(b); C, B = np.hypot(ca, cb), np.arctan2(cb, ca); ring = step(C, 0.30 - s, 0.30 + s) * (1 - step(C, 0.345 - s, 0.345 + s)); leaf = 1 - step(C - 0.17 - 0.075 * np.abs(np.cos(2 * B)), -s, s); eye = 1 - step(C, 0.06 - s, 0.06 + s)
    ink = np.zeros((N, N)); mid = np.zeros((N, N)); ink = np.maximum(ink, one * (1 - two)); mid = np.maximum(mid, two * (1 - bud)); ink = np.maximum(ink, ring); ink = np.maximum(ink, leaf * (1 - eye)); T = lambda lo, hi: r.uniform(lo, hi, (k, k))[j, i]
    white = np.stack([0.875 * np.ones((N, N)), 0.86 * np.ones((N, N)), 0.825 * np.ones((N, N))], -1); black = np.array([0.19, 0.195, 0.205]); gray = np.array([0.60, 0.60, 0.59]); c = white * (1 - mid[..., None]) + gray * mid[..., None]; c = c * (1 - ink[..., None]) + black * ink[..., None]; c = c * T(0.94, 1.03)[..., None]
    c = np.asarray(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0; x, y = grid(n); a, b = x * k - np.floor(x * k) - 0.5, y * k - np.floor(y * k) - 0.5; i, j = np.floor(x * k).astype(int) % k, np.floor(y * k).astype(int) % k; e = 0.5 - np.maximum(np.abs(a), np.abs(b)); on = step(e, 0.004, 0.010)
    wear = 0.5 + 0.5 * np.tanh(noise(n, 70, 1) * 0.8 + noise(n, 6, 2) * 0.35); c = c * (1 - 0.13 * wear[..., None]) + 0.62 * 0.13 * wear[..., None]; c *= (1 + noise(n, 3, 3) * 0.018 + noise(n, 30, 4) * 0.012)[..., None]; g = np.array([0.40, 0.385, 0.36]) * (1 + noise(n, 40, 5) * 0.08)[..., None]
    high = on * (0.0006 + r.uniform(-0.0002, 0.0002, (k, k))[j, i] + noise(n, 24, 6) * 0.00002) - np.exp(-np.clip(e, 0, 1) / 0.012) * 0.0002
    save('tile_pattern', size, c * on[..., None] + g * (1 - on[..., None]), blur(high, 0.8), on * (0.46 + 0.10 * (wear - 0.5)) + (1 - on) * 0.9, 'cement tile 20 x 20 cm, black and white pattern')


def tin(n=1024, size=0.61):      # a pressed ceiling: one panel, two feet wide; relief above all
    x, y = grid(n); a, b = x - 0.5, y - 0.5; m = np.maximum(np.abs(a), np.abs(b)); R = np.hypot(a, b); A = np.arctan2(b, a); h = np.zeros((n, n)); round_ = lambda d, w, t: t * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))      # a half round rib
    h += round_(m - 0.488, 0.008, 0.0035) + round_(m - 0.452, 0.014, 0.006); al = np.where(np.abs(a) > np.abs(b), b, a); beads = np.hypot(m - 0.418, (al * 36 - np.round(al * 36)) / 36); h += np.where(np.abs(al) < 0.425, round_(beads, 0.0115, 0.005), 0)      # ribs round the edge, a row of beads within
    h += 0.012 * (1 - step(m, 0.335, 0.385)); h += round_(m - 0.325, 0.009, 0.004); h -= 0.009 * (1 - step(m, 0.255, 0.300))      # a raised frame
    for s in (0, 1): t = A + s * TAU / 16; p = np.abs(np.cos(4 * t)); rr = (0.205 - 0.055 * s) * (0.45 + 0.55 * p ** 0.8); d = rr - R; h += np.where(d > 0, 0.0075 * (1 - s * 0.35) * np.sqrt(np.clip(d / 0.10, 0, 1)) * (0.55 + 0.45 * p), 0)      # two whorls of leaves
    h += round_(R, 0.032, 0.010) + round_(R - 0.047, 0.007, 0.003)
    for sx in (-1, 1):      # a fan in each corner of the frame
        for sy in (-1, 1): ca, cb = 0.247 - a * sx, 0.247 - b * sy; C, B = np.hypot(ca, cb), np.arctan2(cb, ca); q = (ca > 0) & (cb > 0); h += np.where(q & (C < 0.105), 0.006 * np.sqrt(np.clip((0.105 - C) / 0.05, 0, 1)) * (0.5 + 0.5 * np.abs(np.cos(5 * B))), 0)
    h = blur(h, 2.2) + noise(n, 200, 1) * 0.0006 + noise(n, 60, 2) * 0.0001; low = blur(h, 14) - h; shade = np.clip(low / 0.004, -1, 1); tone = 0.90 - 0.10 * np.clip(shade, 0, 1) + 0.02 * np.clip(-shade, 0, 1) + noise(n, 90, 3) * 0.012; c = np.stack([tone, tone * 0.985, tone * 0.95], -1)
    save('tin_ceiling', size, c, h, 0.42 + 0.10 * np.clip(shade, 0, 1) + noise(n, 20, 4) * 0.015, 'pressed tin ceiling, one panel of two feet, near white; tint it', 0.75)


def terrazzo(n=1024, size=1.0):      # chips of stone in white cement, ground flat
    x, y = grid(n); r = np.random.default_rng(3); c = np.stack([0.885 + noise(n, 5, 1) * 0.008, 0.875 + noise(n, 5, 1) * 0.008, 0.85 + noise(n, 5, 1) * 0.008], -1); taken = np.zeros((n, n), bool); chip = np.zeros((n, n)); inks = np.array([[.80, .79, .77], [.66, .64, .60], [.45, .44, .43], [.24, .24, .25], [.72, .60, .45], [.55, .62, .57], [.93, .92, .90], [.60, .47, .40]]); odds = np.array([.22, .20, .14, .10, .12, .08, .10, .04])
    for big, many in ((0.017, 260), (0.009, 900), (0.0045, 3600), (0.002, 6000)):
        for _ in range(many):
            cx, cy = r.random(2); rad = big * r.uniform(0.6, 1.25); w = int(rad * n * 1.6) + 2; ix, iy = int(cx * n), int(cy * n); gx, gy = np.meshgrid(np.arange(-w, w + 1), np.arange(-w, w + 1)); k = r.integers(4, 8); an = np.sort(r.uniform(0, TAU, k)); of = r.uniform(0.62, 1.0, k) * rad * n; d = np.max([gx * np.cos(t) + gy * np.sin(t) - o for t, o in zip(an, of)], 0)
            if np.diff(np.append(an, an[0] + TAU)).max() > 2.6: continue
            m = d < 0; yy, xx = (gy + iy) % n, (gx + ix) % n
            if (taken[yy, xx] & (d < 2.5)).any(): continue
            ink = inks[r.choice(len(inks), p=odds)] * r.uniform(0.92, 1.06); v = np.clip(0.5 - d, 0, 1)[..., None]; c[yy, xx] = c[yy, xx] * (1 - v) + (ink * (1 + r.uniform(-0.05, 0.05) * np.sin(gx * 0.3 + gy * 0.2))[..., None]) * v; taken[yy, xx] |= m; chip[yy, xx] = np.maximum(chip[yy, xx], v[..., 0])
    save('terrazzo', size, c, blur(chip * 0.00002 + noise(n, 60, 6) * 0.00001, 1), 0.20 + 0.05 * (1 - chip) + noise(n, 50, 7) * 0.012, 'white terrazzo, ground and polished')


ALL = dict(tile_glazed=glazed, tile_hex=hexes, tile_pattern=pattern, tin_ceiling=tin, terrazzo=terrazzo)
if __name__ == '__main__':
    for q in sys.argv[1:] or ALL: ALL[q]()
