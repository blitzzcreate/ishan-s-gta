# tiles_x.py [name ...]      surfaces the true copies of real places need and nobody has photographed for us (rooms/x_*.py), made from numbers like those in tiles.py, which has the tools.
# Runs with a plain Python that has numpy, scipy and PIL
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from tiles import LIB, TAU, noise, blur, step, grid
import tiles


def save(name, size, color, high, rough, what, bump=1.0):      # as in tiles.py. What was worked out in 1024 dots is kept in 512: finer than that nobody comes near enough to see, and a pack of it weighs a third
    tiles.save(name, size, color, high, rough, what, bump)
    if high.shape[0] < 1024: return
    o = LIB / name; half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; read = lambda f: np.asarray(Image.open(o / f)).astype(float) / 255; put = lambda a, f, **k: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(o / f, **k)
    c, n, r = read('color.jpg'), read('normal.png'), read('rough.jpg'); q = half(n) * 2 - 1; q /= np.linalg.norm(q, axis=-1, keepdims=True); put(half(c), 'color.jpg', quality=93); put(q * 0.5 + 0.5, 'normal.png'); put(half(r), 'rough.jpg', quality=93)


def cells(n, k, seed, jitter=0.72):      # k x k points put down roughly in rows, and for every dot: which one is nearest, how far that is, how far the next one is (in parts of the picture); joins at the edges
    r = np.random.default_rng(seed); px, py = (np.arange(k) + 0.5)[None, :] + r.uniform(-0.5, 0.5, (k, k)) * jitter, (np.arange(k) + 0.5)[:, None] + r.uniform(-0.5, 0.5, (k, k)) * jitter; x, y = grid(n); i, j = np.floor(x * k).astype(int), np.floor(y * k).astype(int); a = np.full((n, n), 9.0); b = a.copy(); w = np.zeros((n, n), int); vx, vy = a.copy(), a.copy()
    for dj in (-2, -1, 0, 1, 2):
        for di in (-2, -1, 0, 1, 2):
            q, p = (j + dj) % k, (i + di) % k; dx, dy = px[q, p] + (i + di - p) - x * k, py[q, p] + (j + dj - q) - y * k; d = np.hypot(dx, dy); m = d < a; b = np.where(m, a, np.minimum(b, d)); w = np.where(m, q * k + p, w); vx, vy = np.where(m, dx, vx), np.where(m, dy, vy); a = np.where(m, d, a)
    return w, a / k, b / k, vx / k, vy / k


def mosaic_brick(n=512, size=0.6, cols=8, rows=15):      # small bricks of gray stone, 7.5 by 4 cm, honed, laid like a wall
    x, y = grid(n); r = np.random.default_rng(3); v = y * rows; j = np.floor(v).astype(int); u = x * cols + 0.5 * (j % 2) + 0.06 * r.uniform(-1, 1, rows)[j % rows]; i = np.floor(u).astype(int); T = lambda lo, hi, s=r: s.uniform(lo, hi, (rows, cols))[j % rows, i % cols]
    a, b = (0.5 - np.abs(u - i - 0.5)) * size / cols, (0.5 - np.abs(v - j - 0.5)) * size / rows; e = np.minimum(a, b) - 0.0013 + noise(n, 5, 1) * 0.0002; on = step(e, 0.0, 0.0009); tone = T(0.50, 0.66) + noise(n, 24, 2) * 0.012 + noise(n, 3, 3) * 0.012; warm = T(-1, 1); g = 0.40 + noise(n, 30, 4) * 0.02
    c = np.stack([tone + 0.012 + warm * 0.010, tone + 0.004, tone - 0.012 - warm * 0.012], -1) * on[..., None] + np.stack([g, g * 0.98, g * 0.94], -1) * (1 - on[..., None]); high = on * (0.0010 + T(-0.0002, 0.0002) + noise(n, 16, 5) * 0.00003)
    save('mosaic_brick', size, c, blur(high, 0.8), on * (0.40 + noise(n, 40, 6) * 0.03) + (1 - on) * 0.85, 'small bricks of gray honed stone, 7.5 x 4 cm')


def mosaic_pebble(n=512, size=0.6, k=17):      # flat pieces of pale stone the size of a coin, each with a shape of its own, in gray mortar
    w, a, b, vx, vy = cells(n, k, 11); e = (b - a) / 2 * size - 0.0014 + noise(n, 7, 1) * 0.0003; e = blur(e, 1.2); on = step(e, 0.0, 0.0014); r = np.random.default_rng(5); T = lambda lo, hi: r.uniform(lo, hi, k * k)[w]; tone = T(0.70, 0.86) + noise(n, 14, 2) * 0.012; hue = T(-1, 1); g = 0.47 + noise(n, 24, 4) * 0.03 + noise(n, 3, 5) * 0.02
    c = np.stack([tone + 0.02 + hue * 0.012, tone - 0.012, tone - 0.075 - hue * 0.018], -1) * on[..., None] + np.stack([g, g * 0.95, g * 0.87], -1) * (1 - on[..., None]); high = np.sqrt(np.clip(e / 0.006, 0, 1)) * 0.0011
    save('mosaic_pebble', size, c, blur(high, 0.8), on * (0.46 + noise(n, 30, 6) * 0.03) + (1 - on) * 0.9, 'flat pale pebbles laid close, 3 cm')


def relief_bark(n=1024, size=0.9, cols=32):      # plaster worked upright, stroke by stroke, like the bark of an old tree. How light catches in it from below is painted in: where it is used lamps hide at its foot
    x, y = grid(n); r = np.random.default_rng(21); u = x * cols + noise(n, 120, 1) * 0.10 + noise(n, 40, 2) * 0.05; i = np.floor(u).astype(int) % cols; f = u - np.floor(u); high = np.zeros((n, n)); m = 24
    for q in range(cols):      # each strip: strokes of different lengths, every one rises and breaks off
        cut = np.sort(np.cumsum(r.uniform(0.6, 1.5, m))); cut = cut / cut[-1]; lift = r.uniform(0.55, 1.0, m); on = i == q; v = (y[on] + 0.016 * (f[on] - 0.5) ** 2 * r.choice([-4, 4]) + 0.006 * (f[on] - 0.5) * r.choice([-1, 1]) + noise(n, 26, 3)[on] * 0.004) % 1; k = np.minimum(np.searchsorted(cut, v), m - 1); lo = np.concatenate([[0], cut])[k]; t = (v - lo) / (cut[k] - lo); high[on] = lift[k] * (0.30 + 0.70 * t ** 1.5) * np.sin(np.pi * np.clip(f[on], 0.03, 0.97)) ** 0.55
    high = blur(high, 1.6) + noise(n, 9, 6) * 0.035 + noise(n, 3, 7) * 0.012; gy = (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / 2 * 34; gx = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / 2 * 34; low = blur(high, 9) - high; lit = 0.74 - 0.13 * np.clip(-gy, -1.6, 1.6) - 0.20 * np.clip(low, -0.6, 0.9) - 0.02 * np.abs(gx) - 0.15 * np.exp(-(np.minimum(f, 1 - f) / 0.11) ** 2)
    c = np.stack([lit, lit * 0.955, lit * 0.90], -1); save('relief_bark', size, c, high * 0.0062, 0.80 + noise(n, 20, 8) * 0.02, 'plaster worked upright like bark, near white, lit from below', 0.8)


def bronze_hammered(n=512, size=0.42, k=15):      # sheet bronze beaten by hand, every blow a shallow hollow
    w, a, b, vx, vy = cells(n, k, 31, 0.9); r = np.random.default_rng(7); T = lambda lo, hi: r.uniform(lo, hi, k * k)[w]; d = a * k; high = (np.minimum(d, 1.1) ** 2) * 0.0042 * T(0.8, 1.2) + (vx * T(-1, 1) + vy * T(-1, 1)) * 0.012; high = blur(high, 1.7) + noise(n, 5, 2) * 0.00004; ridge = step((b - a) * k, 0.20, 0.0); t = 0.60 + 0.16 * ridge + T(-0.05, 0.05) + noise(n, 50, 3) * 0.03 - 0.06 * step(d, 0.4, 0.0)
    save('bronze_hammered', size, np.stack([t, t * 0.80, t * 0.55], -1), high, 0.34 - 0.06 * ridge + noise(n, 12, 4) * 0.03, 'sheet bronze beaten by hand (metal)'); q = LIB / 'bronze_hammered' / 'meta.json'; q.write_text(json.dumps(dict(json.loads(q.read_text()), metal=1)))


def wood_weave(n=1024, size=0.5):      # two by two carved fields of an oak door: small blocks left standing in rows, every row half a step on; plain wood between the fields. Its grain is that of wood_oak
    x, y = grid(n); u, v = x * 2, y * 2; a, b = u - np.floor(u), v - np.floor(v); m = 0.065; s, t = (a - m) / (1 - 2 * m), (b - m) / (1 - 2 * m); inn = np.minimum(np.minimum(s, 1 - s), np.minimum(t, 1 - t)); field = step(inn, 0.0, 0.006); R, C = 11, 6; j = np.floor(np.clip(t, 0, 0.9999) * R).astype(int); q = s * C + 0.5 * (j % 2); f, g = q - np.floor(q), t * R - j
    block = step(np.minimum(np.minimum(f, 1 - f) - 0.19, (np.minimum(g, 1 - g) - 0.03) * 0.5), 0.0, 0.018); high = 1 - field * (1 - block); deep = blur(high, 6); shade = np.clip(deep - high, 0, 1); drop = np.clip(np.roll(blur(high, 1.5), 9, 0) - high, 0, 1)      # (drop: the shadow of a block on what lies under it, the light comes from above)
    im = Image.open(LIB / 'wood_oak' / 'color.jpg').convert('RGB'); w = np.asarray(im.resize((n * 2, n * 2), Image.LANCZOS))[:n, :n].astype('f4') / 255; k = (1 - 0.42 * shade - 0.38 * drop) * (0.97 + 0.03 * block); edge = np.clip(np.roll(high, -2, 0) - high, 0, 1) * 0.0
    save('wood_weave', size, w * k[..., None] + edge[..., None], blur(high, 1.1) * 0.0055, 0.52 + 0.1 * (1 - high), 'oak carved in small standing blocks, two by two fields; tint me', 0.85)


def relief_hills(n=1024, size=3.4):      # a country of hills seen from above, cut out of layers of dark metal, one on the other
    f = noise(n, 330, 41) * 0.75 + noise(n, 150, 42) * 0.40 + noise(n, 70, 43) * 0.12; x, y = grid(n); f = nd.map_coordinates(f, [(y * n + noise(n, 110, 44) * 26) % n, (x * n + noise(n, 110, 45) * 26) % n], order=1, mode='wrap'); K = 7.0; q = f * K; k = np.floor(q); t = q - k; gy, gx = np.gradient(f); g = np.hypot(gx, gy) * n / 40 + 0.02
    rise = step(t / g / K, 0.0, 0.05); steep = step(noise(n, 260, 46), -1.15, -0.7); high = (k + rise) * 0.006 * steep + (1 - steep) * 0.0; high = blur(high, 1.1); low = np.clip((blur(high, 7) - high) / 0.006, 0, 1.4); c = 0.155 - 0.075 * low + noise(n, 60, 47) * 0.010 + noise(n, 6, 48) * 0.004
    save('relief_hills', size, np.stack([c * 1.08, c * 0.98, c * 0.86], -1), high, 0.33 + 0.10 * low + noise(n, 50, 49) * 0.03, 'hills cut out of layers of dark metal, seen from above', 1.4)


def paper_clouds(n=1024, size=1.5):      # wall paper: strokes of a brush lying side by side, that gather to clouds and roofs; pale on dusty rose
    r = np.random.default_rng(61); x, y = grid(n); rows = 150; j = np.floor(y * rows).astype(int); g = y * rows - j; cloud = noise(n, 110, 62) * 0.38 + noise(n, 40, 63) * 0.30; line = nd.gaussian_filter1d(np.random.default_rng(64).standard_normal((n, n)), 6, axis=1, mode='wrap'); line = line / line.std(); same = line[(np.floor(y * rows) * (n / rows)).astype(int) % n, np.arange(n)[None, :].repeat(n, 0)]; ink = step(same * 0.8 + cloud, 0.55, 0.85) * step(np.minimum(g, 1 - g), 0.06, 0.2); up = nd.gaussian_filter1d(np.random.default_rng(65).standard_normal((n, n)), 7, axis=0, mode='wrap'); up = up / up.std(); cols = 200; i = (np.floor(x * cols) * (n / cols)).astype(int) % n; stem = step(up[np.arange(n)[:, None].repeat(n, 1), i] * 0.8 + cloud * 1.1, 1.35, 1.7)
    ink = np.maximum(ink, stem * 0.8) * (0.82 + 0.18 * step(noise(n, 4, 66), -1.2, 0.2)); base = np.array([0.665, 0.565, 0.515]) * (1 + noise(n, 3, 67) * 0.018 + noise(n, 120, 68) * 0.03)[..., None]; pale = np.array([0.86, 0.79, 0.72]); c = base * (1 - ink[..., None] * 0.85) + pale * ink[..., None] * 0.85
    save('paper_clouds', size, c, blur(ink, 1) * 0.00018, 0.72 - ink * 0.12, 'wall paper, pale strokes on dusty rose')


# ----------------------------------------------------------------------------- Cactus: tile with stars, a pressed wall, walnut cut like lanterns, buttoned leather, pierced copper, black floor tile
def hexc(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def tile_stars(n=512, size=0.4):      # cement tile of 20 cm, four of them make the pattern: a star of four long points on one corner, bands woven to a star of eight round the opposite one
    S = 3; N = n * S; x, y = grid(N); s = 1.6 / N; a, b = x - 0.5, y - 0.5; u, v = ((x + 0.5) % 1) - 0.5, ((y + 0.5) % 1) - 0.5      # a, b: from the middle (the bands), u, v: from the corners (the star)
    soft = lambda d: np.clip(0.5 - d / s, 0, 1)[..., None]; put = lambda c, d, col: c * (1 - soft(d)) + hexc(col) * soft(d); c = np.ones((N, N, 3)) * hexc('#ece2ca')
    sq, di = np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / np.sqrt(2); c = put(c, np.minimum(sq, di) - 0.395, '#aab7c3'); c = put(c, np.maximum(sq, di) - 0.30, '#ece2ca')
    for r, w, col in ((0.372, 0.013, '#54575f'), (0.345, 0.013, '#b5945c'), (0.318, 0.013, '#54575f')): c = put(c, np.where(di < 0.50, np.abs(sq - r) - w, 9), col); c = put(c, np.where(sq < 0.50, np.abs(di - r) - w, 9), col)
    T = np.arctan2(b, a); R = np.hypot(a, b); c = put(c, R - 0.135 - 0.045 * np.cos(8 * T), '#6a4e55'); c = put(c, R - 0.088 - 0.028 * np.cos(8 * T), '#ece2ca'); c = put(c, np.minimum(np.abs(a), np.abs(b)) + np.maximum(R - 0.10, 0) - 0.012, '#6a4e55'); c = put(c, R - 0.028, '#c8973c')
    t = np.arctan2(v, u); q = np.hypot(u, v); k = (t / (np.pi / 2)) % 1.0
    def spike(w, far, near): return far * near * np.sin(np.pi / 4) / (near * np.sin(np.pi / 4 - w) + far * np.sin(w))      # how far a star of four points reaches, w: the angle to the nearest point
    m = q - spike(np.minimum(k, 1 - k) * np.pi / 2, 0.335, 0.085); c = put(c, np.maximum(q - spike(np.abs(k - 0.5) * np.pi / 2, 0.215, 0.07), -m), '#c9b27c'); c = put(c, np.where(k < 0.5, m, 9), '#d39a35'); c = put(c, np.where(k >= 0.5, m, 9), '#6a4e55')
    c = np.asarray(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0; x, y = grid(n); e = np.minimum(0.5 - np.abs((x * 2) % 1 - 0.5), 0.5 - np.abs((y * 2) % 1 - 0.5)); on = step(e, 0.004, 0.010); wear = 0.5 + 0.5 * np.tanh(noise(n, 50, 1) * 0.8); c = c * (1 - 0.07 * wear[..., None]) * (1 + noise(n, 3, 3) * 0.015 + noise(n, 30, 4) * 0.012)[..., None]
    save('tile_stars', size, c * on[..., None] + hexc('#8b857b') * (1 - on[..., None]), blur(on * 0.0007 + noise(n, 24, 6) * 0.00002, 0.8), on * 0.42 + (1 - on) * 0.9, 'cement tile 20 x 20 cm, stars in ochre and plum, woven bands, pale blue and cream')


def wall_pressed(n=1024, size=0.6):      # heavy paper pressed like old tin: rings and roses and leaves in fours; painted orange red, a little gold rubbed over what stands out
    x, y = grid(n); h = np.zeros((n, n)); rnd = lambda d, w, t: t * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); W = lambda cx, cy: (((x - cx + 0.5) % 1) - 0.5, ((y - cy + 0.5) % 1) - 0.5)
    for cx, cy, kind in ((0, 0, 0), (0.5, 0.5, 0), (0.5, 0, 1), (0, 0.5, 1)):
        a, b = W(cx, cy); R, T = np.hypot(a, b), np.arctan2(b, a)
        if kind == 0:      # a rose in three rings
            for r, w, t in ((0.232, 0.010, 1.0), (0.205, 0.006, 0.7), (0.150, 0.008, 0.8), (0.085, 0.006, 0.7)): h = np.maximum(h, rnd(R - r, w, t))
            h = np.maximum(h, rnd(R - 0.178, 0.012, 0.75) * (np.cos(28 * T) > -0.2)); h = np.maximum(h, np.where((R > 0.09) & (R < 0.142), 0.75 * np.clip(np.cos(5 * T) ** 2 - np.abs(R - 0.116) / 0.034, 0, 1) ** 0.5, 0)); h = np.maximum(h, np.where(R < 0.075, 0.9 * (0.45 + 0.55 * np.abs(np.cos(4 * T))) * np.sqrt(np.clip(1 - (R / 0.075) ** 2, 0, 1)), 0))
        else:      # four lobes, a leaf in each
            for i in range(4):
                g = i * np.pi / 2 + np.pi / 4; p, q = a - 0.105 * np.cos(g), b - 0.105 * np.sin(g); r = np.hypot(p, q); h = np.maximum(h, np.where(R > 0.062, rnd(r - 0.088, 0.010, 0.95), 0)); h = np.maximum(h, rnd(r - 0.066, 0.005, 0.6)); d, s = p * np.cos(g) + q * np.sin(g), -p * np.sin(g) + q * np.cos(g); h = np.maximum(h, 0.8 * np.sqrt(np.clip(1 - (d / 0.048) ** 2 - (s / 0.020) ** 2, 0, 1)))
            h = np.maximum(h, rnd(R, 0.034, 0.95)); h = np.maximum(h, rnd(R - 0.048, 0.006, 0.7))
    for cx, cy in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)): a, b = W(cx, cy); R, T = np.hypot(a, b), np.arctan2(b, a); h = np.maximum(h, np.where(R < 0.045, 0.8 * np.sqrt(np.clip(1 - (R / (0.030 + 0.014 * np.cos(4 * T))) ** 2, 0, 1)), 0))
    h = blur(h, 2.2); uneven = noise(n, 4, 3) * 0.02 + noise(n, 26, 4) * 0.03; low = np.clip(blur(h, 9) - h, 0, 1); rub = step(h + uneven * 1.5, 0.52, 0.95) * step(noise(n, 60, 5), -1.6, 0.6); c = hexc('#c65a3b') * (1 + uneven * 0.7 - 0.55 * low + 0.05 * h)[..., None]; c = c * (1 - 0.34 * rub[..., None]) + hexc('#dd9a4e') * 0.34 * rub[..., None]
    save('wall_pressed', size, c, h * 0.0030, 0.50 - 0.08 * rub + 0.1 * low, 'paper pressed in rings, roses and leaves, orange red with a little gold rubbed in', 0.9)


def wood_lanterns(n=1024, size=1.02, k=6):      # tiles of walnut 17 cm wide, each cut with four curves, so that they lie in one another like Moorish lanterns; every one from another board
    x, y = grid(n); p, q = (x + y) * k, (x - y) * k; A = 0.20; P, Q = p + A * np.sin(np.pi * q), q + A * np.sin(np.pi * p); i, j = np.floor(P / 2 + 0.5).astype(int), np.floor(Q / 2 + 0.5).astype(int); a, b = P / 2 + 0.5 - i, Q / 2 + 0.5 - j; e = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); r = np.random.default_rng(17); key = ((i + j) % (2 * k)) * 31 + ((i - j) % (2 * k)); rnd = lambda lo, hi: r.uniform(lo, hi, 4096)[key]
    im = np.asarray(Image.open(LIB / 'wood_walnut' / 'color.jpg').convert('RGB').resize((n, n), Image.LANCZOS)).astype('f4') / 255; t = np.radians(52); u, v = x * size, y * size; su, sv = u * np.cos(t) + v * np.sin(t) + rnd(0, 1), -u * np.sin(t) + v * np.cos(t) + rnd(0, 1); w = im[(sv * n).astype(int) % n, (su * n).astype(int) % n]; w = w * rnd(0.80, 1.14)[..., None] * np.stack([rnd(0.98, 1.02), np.ones((n, n)), rnd(0.95, 1.03)], -1)
    on = step(e, 0.010, 0.026); edge = np.exp(-np.clip(e - 0.014, 0, 1) / 0.022); c = w * (1 - 0.32 * edge * on)[..., None] * on[..., None] + np.array([0.05, 0.035, 0.03]) * (1 - on[..., None]); high = on * (0.0032 * (1 - np.exp(-np.clip(e - 0.010, 0, 1) / 0.030)) + rnd(-0.0006, 0.0006)); save('wood_lanterns', size, c, blur(high, 1.0), on * (0.50 + noise(n, 20, 3) * 0.03) + (1 - on) * 0.9, 'walnut tiles cut like Moorish lanterns, 17 cm; tint me')


def leather_buttoned(n=512, size=0.36, kx=4, ky=3):      # leather drawn down by buttons, deep folds from one to the next; near white, tint me
    x, y = grid(n); u, v = x * kx, y * ky; p, q = u + v, u - v; a, b = np.abs(np.sin(np.pi * p)), np.abs(np.sin(np.pi * q)); bu, bv = ((p + 0.5) % 1) - 0.5, ((q + 0.5) % 1) - 0.5; f = np.minimum(np.abs(bu), np.abs(bv)); puff = (a * b) ** 0.42; d = np.hypot(bu, bv) * size / kx / np.sqrt(2); pit = np.exp(-(d / 0.013) ** 2); btn = 1 - step(d, 0.0055, 0.0075); high = puff * 0.017 - pit * 0.005 + btn * 0.0045 + noise(n, 5, 2) * 0.00006
    fold = np.exp(-f / 0.035); c = 0.86 - 0.36 * fold * (1 - btn) - 0.18 * pit * (1 - btn) + 0.05 * puff + noise(n, 30, 3) * 0.015 + noise(n, 3, 4) * 0.010; save('leather_buttoned', size, np.stack([c, c * 0.99, c * 0.975], -1), blur(high, 1.4), 0.40 + 0.10 * fold + noise(n, 6, 5) * 0.02, 'leather drawn down by buttons; tint me', 0.9)


def metal_pierced(n=512, size=0.16, k=4):      # sheet copper cut through: rings side by side with a star in each
    S = 3; N = n * S; x, y = grid(N); u, v = (x * k) % 1 - 0.5, (y * k) % 1 - 0.5; R = np.hypot(u, v); s = 2.0 / (N / k); spokes = np.minimum(np.minimum(np.abs(u), np.abs(v)), np.minimum(np.abs(u - v), np.abs(u + v)) / np.sqrt(2)) - 0.030; solid = np.minimum(np.abs(R - 0.43) - 0.055, np.where(R < 0.43, spokes, 9)); solid = np.minimum(solid, R - 0.095); al = np.clip(0.5 - solid / s, 0, 1); al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0
    save('metal_pierced', size, np.stack([0.60 + noise(n, 40, 1) * 0.03, 0.42 + noise(n, 40, 1) * 0.02, 0.33 + noise(n, 40, 2) * 0.02], -1), blur(al, 1.2) * 0.0006, 0.42 + noise(n, 12, 3) * 0.04, 'sheet copper pierced in rings and stars (say alpha=1, two=1)'); o = LIB / 'metal_pierced'; c = np.asarray(Image.open(o / 'color.jpg').convert('RGB')); Image.fromarray(np.dstack([c, (al * 255).astype(np.uint8)])).save(o / 'color.png'); (o / 'color.jpg').unlink(); q = o / 'meta.json'; q.write_text(json.dumps(dict(json.loads(q.read_text()), metal=1)))


def tile_black(n=512, size=0.62):      # floor tile, black, 31 cm, thin gray joints
    x, y = grid(n); r = np.random.default_rng(9); i, j = (x * 2).astype(int), (y * 2).astype(int); e = np.minimum(0.5 - np.abs((x * 2) % 1 - 0.5), 0.5 - np.abs((y * 2) % 1 - 0.5)) * size / 2; on = step(e, 0.0014, 0.0026); t = r.uniform(0.10, 0.125, (2, 2))[j, i] + noise(n, 60, 1) * 0.008 + noise(n, 4, 2) * 0.005; g = 0.36 + noise(n, 20, 3) * 0.03
    save('tile_black', size, np.stack([t * 1.02, t, t * 1.0], -1) * on[..., None] + np.stack([g, g * 0.98, g * 0.94], -1) * (1 - on[..., None]), blur(on * 0.0010 + noise(n, 40, 4) * 0.00002, 0.9), on * (0.34 + 0.05 * step(noise(n, 40, 5), -1, 2)) + (1 - on) * 0.9, 'black floor tile 31 cm, gray joints')


# ----------------------------------------------------------------------------- The British Pantry: painted shingles, a carpet strewn with feathers, flags
def shingles(n=512, size=1.12, rows=8):      # split shingles of cedar, painted pale gray long ago, each row laid over the one below it
    x, y = grid(n); r = np.random.default_rng(71); v = y * rows; j = np.floor(v).astype(int); f = v - j; c = np.zeros((n, n)); e = np.full((n, n), 9.0); tone = np.zeros((n, n)); drop = np.zeros((n, n))
    for k in range(rows):      # (f: 0 at the upper edge of what one sees of a row, 1 at its foot)
        w = r.uniform(0.07, 0.17, 14); w = w / w.sum(); cut = np.concatenate([[0], np.cumsum(w)]); on = j == k; u = (x[on] + r.random()) % 1; i = np.clip(np.searchsorted(cut, u, side='right') - 1, 0, 13); e[on] = np.minimum(u - cut[i], cut[i + 1] - u) * size; tone[on] = r.uniform(-1, 1, 14)[i]; drop[on] = r.uniform(0, 0.05, 14)[i]; c[on] = i + 14 * k
    foot = step(f, 1.0 - 0.07 - drop, 1.0 - 0.02 - drop); gap = step(e, 0.0035, 0.0012); grainy = nd.gaussian_filter1d(np.random.default_rng(72).standard_normal((n, n)), 14, axis=0, mode='wrap'); grainy = grainy / grainy.std(); high = (0.35 + 0.65 * f) * 0.011 * (1 - foot) * (1 - gap); s = 0.80 + 0.035 * tone + 0.018 * grainy + noise(n, 40, 73) * 0.012; s = s * (1 - 0.55 * foot) * (1 - 0.5 * gap) * (1 - 0.16 * np.exp(-f / 0.10))
    save('shingles', size, np.stack([s * 0.985, s * 0.985, s * 0.955], -1), blur(high, 0.9), 0.72 + noise(n, 20, 74) * 0.03, 'shingles of cedar painted pale gray', 0.9)


def carpet_feathers(n=512, size=0.72, k=6):      # a short carpet, blue black, little sand-colored feathers strewn over it in rows, each turned another way
    x, y = grid(n); r = np.random.default_rng(81); ink = np.zeros((n, n))
    for j in range(k):
        for i in range(k):
            cx, cy = (i + 0.5 + 0.5 * (j % 2) + r.uniform(-.08, .08)) / k, (j + 0.5 + r.uniform(-.08, .08)) / k; a = [0.5, 2.2, -0.6, 3.5][(i * 2 + j) % 4] + r.uniform(-.2, .2); dx, dy = ((x - cx + 0.5) % 1) - 0.5, ((y - cy + 0.5) % 1) - 0.5; u, v = (dx * np.cos(a) + dy * np.sin(a)) * k, (-dx * np.sin(a) + dy * np.cos(a)) * k; v = v - 0.10 * np.sin(u * 4.0); w = 0.105 * np.sqrt(np.clip(1 - (u / 0.30) ** 2, 0, 1)); m = (np.abs(v) < w) & (np.cos(u * 62 - np.abs(v) * 70) > -0.25) | (np.abs(v) < 0.014) & (np.abs(u) < 0.36); ink = np.maximum(ink, m)
    ink = blur(ink.astype(float), 0.8); yarn = noise(n, 2.2, 82); base = np.array([0.115, 0.125, 0.150]) * (1 + 0.22 * yarn + 0.05 * noise(n, 60, 83))[..., None]; sand = np.array([0.46, 0.42, 0.34]) * (1 + 0.16 * yarn)[..., None]; save('carpet_feathers', size, base * (1 - 0.72 * ink[..., None]) + sand * 0.72 * ink[..., None], yarn * 0.0004, 0.95 + 0 * x, 'short carpet, blue black, strewn with sand-colored feathers')


def wood_barn(n=1024, size=1.92, k=11):      # boards off an old barn, upright, no two of the same width or gray: some brown yet, some nearly black, a few with a rest of white paint; nails, cracks along the grain
    x, y = grid(n); r = np.random.default_rng(27); w = r.uniform(0.75, 1.3, k); c = np.concatenate([[0], np.cumsum(w / w.sum())]); i = np.clip(np.searchsorted(c, x, 'right') - 1, 0, k - 1); e = np.minimum(x - c[i], c[i + 1] - x) * size
    cut = r.random(k); two = r.random(k) < 0.7; part = r.uniform(0.35, 0.6, k); j = np.where(two[i] & (((y - cut[i]) % 1) < part[i]), 1, 0) + 2 * i; ends = np.minimum(np.abs(((y - cut[i] + 0.5) % 1) - 0.5), np.abs(((y - cut[i] - part[i] + 0.5) % 1) - 0.5)) * size; ends = np.where(two[i], ends, 1.0)
    fine = lambda a, b, s: (lambda q: q / q.std())(nd.gaussian_filter(np.random.default_rng(s).normal(size=(n, n)), (a, b), mode='wrap')); g1, g2, g3 = fine(46, 0.9, 1), fine(120, 3.0, 2), fine(20, 9, 3)
    tones = np.array([[0.47, 0.42, 0.37], [0.40, 0.32, 0.25], [0.30, 0.25, 0.21], [0.55, 0.50, 0.44], [0.41, 0.31, 0.25], [0.36, 0.33, 0.31], [0.50, 0.40, 0.30]]); base = tones[r.integers(0, len(tones), 2 * k)][j] * r.uniform(0.85, 1.15, 2 * k)[j][..., None]; col = base * (1 + 0.13 * g1 + 0.12 * g2)[..., None]
    paint = (r.random(2 * k) < 0.16)[j] * step(g2 * 0.6 + g3 * 0.7 + 0.3, -0.1, 0.5); col = col * (1 - 0.75 * paint[..., None]) + np.array([0.70, 0.68, 0.62]) * 0.75 * paint[..., None]
    crack = step(g1 * 0.55 + fine(200, 1.1, 5) * 0.75, 1.75, 2.3); gap = np.exp(-(e / 0.0035) ** 2) + np.exp(-(ends / 0.003) ** 2) * 0.8; nail = np.zeros((n, n))
    for q in range(2 * k):
        a = (c[q // 2] + c[q // 2 + 1]) / 2; b = r.random()
        for s in (-0.25, 0.25): u = np.hypot((x - a - s * (c[q // 2 + 1] - c[q // 2])) * size, (((y - b + 0.5) % 1) - 0.5) * size); nail = np.maximum(nail, step(-u, -0.0055, -0.003))
    col = col * (1 - 0.55 * crack)[..., None] * (1 - 0.88 * np.clip(gap, 0, 1))[..., None] * (1 - 0.7 * nail)[..., None]
    high = g1 * 0.00022 + g2 * 0.0003 - crack * 0.0012 - np.clip(gap, 0, 1) * 0.004 + r.uniform(-0.0012, 0.0012, 2 * k)[j] * (1 - np.clip(gap, 0, 1)) - nail * 0.0006; save('wood_barn', size, np.clip(col, 0.02, 1), blur(high, 0.8), 0.78 + 0.04 * g1, 'weathered barn boards, upright, of many grays and browns')


def flags(n=768):      # six flags on one picture, two by three (for coordinates 0..1): the union, St George, St Andrew, the stars and stripes, a plain one in gold and red, St David
    S = 2; N = n * S; im = np.zeros((N, N, 3)); W, H = N // 2, N // 3; u, v = np.meshgrid((np.arange(W) + 0.5) / W * 2 - 1, 1 - (np.arange(H) + 0.5) / H * 2); X, Y = u * 1.5, v; red, white, blue = hexc('#c8202f'), hexc('#f2f0ea'), hexc('#1c2f6b')      # X: -1.5..1.5, Y: -1..1
    def put(c, m, col): c[m] = col; return c
    def union():
        c = np.ones((H, W, 3)) * blue; L = np.hypot(1.5, 1); d1, d2 = (Y * 1.5 - X) / L, (Y * 1.5 + X) / L; put(c, (np.abs(d1) < 0.10) | (np.abs(d2) < 0.10), white); side1, side2 = np.where(X > 0, -1, 1), np.where(X > 0, 1, -1); put(c, ((d1 * side1 > 0) & (np.abs(d1) < 0.067)) | ((d2 * side2 > 0) & (np.abs(d2) < 0.067)), red); put(c, (np.abs(X) < 0.17) | (np.abs(Y) < 0.17), white); put(c, (np.abs(X) < 0.10) | (np.abs(Y) < 0.10), red); return c
    def cross(bg, fg, w): c = np.ones((H, W, 3)) * bg; return put(c, (np.abs(X) < w) | (np.abs(Y) < w), fg)
    def andrew(): c = np.ones((H, W, 3)) * hexc('#274c94'); L = np.hypot(1.5, 1); return put(c, (np.abs(Y * 1.5 - X) / L < 0.12) | (np.abs(Y * 1.5 + X) / L < 0.12), white)
    def stripes():
        c = np.ones((H, W, 3)) * white; put(c, np.floor((1 - Y) / 2 * 13).astype(int) % 2 == 0, red); can = (X < -0.30) & (Y > 1 - 14 / 13); put(c, can, blue)
        for a in range(9):
            for b in range(6 if a % 2 == 0 else 5): sx, sy = -1.5 + (b * 2 + (1 if a % 2 == 0 else 2)) / 12 * 1.2, 1 - (a + 1) / 10 * (14 / 13); d, t = np.hypot(X - sx, Y - sy), np.arctan2(X - sx, Y - sy); put(c, d < 0.045 * (0.62 + 0.38 * np.cos(5 * t)), white)
        return c
    def gold(): c = np.ones((H, W, 3)) * hexc('#f2b632'); d = np.minimum(1.5 - np.abs(X), 1 - np.abs(Y)); put(c, (np.abs(d - 0.16) < 0.03) | (np.abs(d - 0.25) < 0.015), red); R, t = np.hypot(X, Y), np.arctan2(Y, X); return put(c, R < 0.36 * (0.72 + 0.28 * np.abs(np.cos(2.5 * t))), red)
    P = [union(), cross(white, red, 0.16), andrew(), stripes(), gold(), cross(hexc('#1b1b1d'), hexc('#f0c23a'), 0.16)]
    for i, c in enumerate(P): im[(i // 2) * H:(i // 2 + 1) * H, (i % 2) * W:(i % 2 + 1) * W] = c
    im = np.asarray(Image.fromarray((im * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0; save('flags', 1.0, im * (1 + noise(n, 2.5, 91) * 0.02)[..., None], noise(n, 2.5, 92) * 0.0002, 0.82 + noise(n, 30, 93) * 0.02, 'six flags on one picture, two by three (for coordinates 0..1)')


# ----------------------------------------------------------------------------- Bellevue Square: the floor of the hall, its roof seen from below
def tile_jura(n=1024, size=3.04, rows=8):      # honed limestone in stones 38 cm wide and 40 to 75 long, laid like a wall: every stone a shade of its own, some with clouds, all with crumbs of shell in it. Near white, tint me: cream for the floor, golden and tan for the lines in it, that begin and end at a joint
    x, y = grid(n); r = np.random.default_rng(41); v = y * rows; j = np.floor(v).astype(int); i, a = np.zeros((n, n), int), np.zeros((n, n))
    for k in range(rows):      # five stones in every row, each of its own length, the row pushed on by some of it
        w = r.uniform(0.42, 0.76, 5); w *= size / w.sum(); e = np.concatenate([[0], np.cumsum(w)]); m = j == k; q = (x[m] * size + (k % 2) * 0.31 + r.uniform(0, 0.12)) % size; c = np.searchsorted(e, q, 'right') - 1; i[m], a[m] = c, np.minimum(q - e[c], e[c + 1] - q)
    T = lambda lo, hi, s=r: s.uniform(lo, hi, (rows, 5))[j % rows, i % 5]; b = (0.5 - np.abs(v - j - 0.5)) * size / rows; on = step(np.minimum(a, b), 0.0008, 0.0032); own = T(-1, 1); dull = step(T(0, 1), 0.80, 0.88); shift = (r.integers(0, n, (rows, 5, 2))[j % rows, i % 5]); at = lambda f: f[(np.arange(n)[:, None] + shift[..., 0]) % n, (np.arange(n)[None, :] + shift[..., 1]) % n]
    cloud, fine, crumb = at(noise(n, 60, 42)), at(noise(n, 9, 43)), at(noise(n, 2.2, 44)); tone = 0.90 + own * 0.016 - dull * 0.055 + cloud * 0.013 + fine * 0.008 - step(crumb, 1.6, 2.7) * 0.07 * (0.5 + dull) + step(-crumb, 1.8, 2.8) * 0.02; warm = T(-1, 1) * 0.007 + dull * 0.012
    c = np.stack([tone + 0.010 + warm, tone, tone - 0.022 - warm * 1.6], -1) * on[..., None] + (np.array([0.70, 0.665, 0.61]) * (1 + noise(n, 12, 45) * 0.04)[..., None]) * (1 - on[..., None])
    tiles.save('tile_jura', size, c, blur(on * 0.0005 + noise(n, 60, 46) * 0.00003, 0.9), on * (0.22 + dull * 0.05 + fine * 0.012) + (1 - on) * 0.75, 'honed limestone floor, stones 38 cm wide in bond, long side along u; near white, tint me')      # (kept in all its dots: it is the largest surface of the largest room)


def deck_ribs(n=512, size=0.608, k=4):      # steel sheet pressed in ribs, painted white, as it carries a roof: seen from below. The ribs run up, along v; near white, tint me
    x, _ = grid(n); t = (x * k) % 1; h = step(t, 0.10, 0.20) * (1 - step(t, 0.52, 0.62)); shade = 0.93 - 0.13 * (1 - h) - 0.16 * np.exp(-((t - 0.15) / 0.045) ** 2) - 0.05 * np.exp(-((t - 0.57) / 0.05) ** 2) + noise(n, 40, 47) * 0.008
    save('deck_ribs', size, np.stack([shade, shade * 0.995, shade * 0.98], -1), h * 0.038, 0.62 + noise(n, 30, 48) * 0.02, 'steel roof deck with ribs every 15 cm, painted; ribs along v; near white, tint me')


def ceiling_wood(n=1024, size=2.4, cols=2, rows=4):      # panels of wood under a ceiling, 1.2 by 0.6 m, laid like a wall, the grain along them, thin dark joints; near white, tint me
    x, y = grid(n); r = np.random.default_rng(51); v = y * rows; j = np.floor(v).astype(int); u = x * cols + 0.5 * (j % 2); i = np.floor(u).astype(int); T = lambda lo, hi: r.uniform(lo, hi, (rows, cols))[j % rows, i % cols]; a, b = (0.5 - np.abs(u - i - 0.5)) * size / cols, (0.5 - np.abs(v - j - 0.5)) * size / rows; on = step(np.minimum(a, b), 0.0015, 0.0045)
    q = np.random.default_rng(52).standard_normal((n, n)); f = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)); grain = np.fft.ifft2(np.fft.fft2(q) * np.exp(-((f[0] * 90) ** 2 + (f[1] * 2.6) ** 2) * 6)).real; grain /= grain.std(); shift = r.integers(0, n, (rows, cols, 2))[j % rows, i % cols]; grain = grain[(np.arange(n)[:, None] + shift[..., 0]) % n, (np.arange(n)[None, :] + shift[..., 1]) % n]
    tone = (0.86 + T(-0.045, 0.045) + grain * 0.030 + noise(n, 70, 53) * 0.012) * (0.30 + 0.70 * on); save('ceiling_wood', size, np.stack([tone * 1.01, tone, tone * 0.985], -1), blur(on * 0.002, 0.8), 0.42 + grain * 0.02, 'wooden ceiling panels 1.2 x 0.6 m in bond, grain along u; near white, tint me')


ALL = dict(ceiling_wood=ceiling_wood, tile_jura=tile_jura, deck_ribs=deck_ribs, wood_barn=wood_barn, mosaic_brick=mosaic_brick, mosaic_pebble=mosaic_pebble, relief_bark=relief_bark, bronze_hammered=bronze_hammered, wood_weave=wood_weave, relief_hills=relief_hills, paper_clouds=paper_clouds, tile_stars=tile_stars, wall_pressed=wall_pressed, wood_lanterns=wood_lanterns, leather_buttoned=leather_buttoned, metal_pierced=metal_pierced, tile_black=tile_black, shingles=shingles, carpet_feathers=carpet_feathers, flags=flags)
if __name__ == '__main__':
    for q in sys.argv[1:] or ALL: ALL[q]()
