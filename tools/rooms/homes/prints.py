# prints.py: cloth prints and papers painted by code (numpy and Pillow): the squares of a patchwork, crocheted squares, wallpaper. Each gives a color picture and the relief that goes with it.
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def noise(n, cells, seed, octaves=4):      # soft clouds that repeat, 0..1
    r = np.random.default_rng(seed); out = np.zeros((n, n)); amp, tot = 1.0, 0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > n // 2: break
        g = np.pad(r.random((c, c)), ((0, 1), (0, 1)), 'wrap'); x = np.linspace(0, c, n, endpoint=False); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
        a = g[np.ix_(i, i)] * (1 - f)[None, :] + g[np.ix_(i, i + 1)] * f[None, :]; b = g[np.ix_(i + 1, i)] * (1 - f)[None, :] + g[np.ix_(i + 1, i + 1)] * f[None, :]; out += amp * (a * (1 - f)[:, None] + b * f[:, None]); tot += amp; amp *= 0.55
    return out / tot


def relief(h, strength):      # a height picture -> a normal picture (+y up), repeating
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * strength; n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return Image.fromarray(np.uint8(np.clip(n * 127.5 + 127.5, 0, 255)))


def rose(d, x, y, r, c, rnd, deep=5):      # a small printed rose: petals round a darker heart
    dark, pale = mix(c, (60, 20, 30), 0.45), mix(c, (255, 246, 236), 0.5)
    for k in range(deep):
        q = r * (1 - k / deep * 0.82); m = 5 if k < 2 else 4 if k < 4 else 3; a0 = rnd.random() * 6.28
        for i in range(m):
            a = a0 + i * 6.283 / m; px, py, w = x + math.cos(a) * q * 0.42, y + math.sin(a) * q * 0.42, q * 0.62; col = mix(pale, c, min(1, k / (deep - 1) * 1.1)) if i % 2 else mix(pale, c, min(1, k / (deep - 1) * 0.8 + 0.2)); d.ellipse([px - w, py - w * 0.92, px + w, py + w * 0.92], fill=col, outline=mix(col, dark, 0.35), width=max(1, int(r * 0.045)))
    d.ellipse([x - r * 0.12, y - r * 0.12, x + r * 0.12, y + r * 0.12], fill=dark)


def leaf(d, x, y, a, l, c, fat=0.34):
    P = [(t / 10, math.sin(t / 10 * math.pi) ** 0.8 * fat / 2) for t in range(11)]; R = lambda u, v: (x + (u * math.cos(a) - v * math.sin(a)) * l, y + (u * math.sin(a) + v * math.cos(a)) * l); d.polygon([R(u, v) for u, v in P] + [R(u, -v) for u, v in reversed(P)], fill=c); d.line([R(0, 0), R(0.95, 0)], fill=mix(c, (240, 240, 220), 0.4), width=max(1, int(l * 0.03)))


def prints(n=128, seed=5):      # sixteen washed-out prints for a patchwork, as one picture of 4 x 4, with the relief of the quilting
    rnd = random.Random(seed); S = n * 4; cream, rose_, blue, sage, must, lilac, navy, brick_ = '#ece3cf', '#c0776f', '#7f9cb8', '#8fa284', '#d2ab5b', '#a994b4', '#3f506b', '#a85a4a'
    def sheet(bg): im = Image.new('RGB', (S, S), rgb(bg)); return im, ImageDraw.Draw(im)
    def ditsy(bg, c, lf, m=4, r=0.085):
        im, d = sheet(bg); q = random.Random(rnd.random())
        for i in range(m + 1):
            for j in range(m + 1):
                x, y, a = (i + (j % 2) * 0.5) * S / m + q.uniform(-1, 1) * S * 0.02, j * S / m + q.uniform(-1, 1) * S * 0.02, q.random() * 6.28; [leaf(d, x, y, a + k, S * r * 1.7, rgb(lf)) for k in (0.5, 2.4)]; rose(d, x, y, S * r * q.uniform(0.7, 1.05), rgb(c), q)
        return im
    def ging(bg, c, m=8): a = np.asarray(sheet(bg)[0]).astype(float); t = (np.arange(S) // (S // m // 2)) % 2; k = ((t[:, None] + t[None, :]) / 2)[..., None] * 0.85; return Image.fromarray((a * (1 - k) + np.array(rgb(c)) * k).astype('u1'))
    def dots(bg, c, m=7, r=0.026):
        im, d = sheet(bg)
        for i in range(m + 1):
            for j in range(2 * m + 1): x, y = (i + (j % 2) * 0.5) * S / m, j * S / m / 2; d.ellipse([x - S * r, y - S * r, x + S * r, y + S * r], fill=rgb(c))
        return im
    def stripe(bg, c, m=9, k=0.35, c2=None):
        im, d = sheet(bg)
        for i in range(m):
            x, w = (i + 0.5) * S / m, S / m * k / 2; d.rectangle([x - w, 0, x + w, S], fill=rgb(c))
            if c2: d.line([x + S / m / 2, 0, x + S / m / 2, S], fill=rgb(c2), width=5)
        return im
    def leaves(bg, c, m=5):
        im, d = sheet(bg); q = random.Random(rnd.random())
        for i in range(m + 1):
            for j in range(m + 1): x, y, a = (i + (j % 2) * 0.5) * S / m, j * S / m, q.random() * 6.28; [leaf(d, x, y, a + k * 2.1, S * 0.085, rgb(c), 0.42) for k in range(3)]
        return im
    L = [ditsy(cream, rose_, sage), ging('#e9e6de', blue), dots(brick_, '#eadfce'), leaves(must, '#8a6c2c'), stripe('#dfe0d0', sage, 9, 0.4), ditsy('#e4dbe4', lilac, sage, 5, 0.066), dots(navy, '#c9cfd8', 9, 0.018), sheet('#e6dcc6')[0], stripe('#efe2da', rose_, 11, 0.3, '#d9b9a6'), ging('#ebe7da', sage, 10), ditsy(blue, '#ead9cf', '#5f7a68', 4, 0.075), ging('#e4d5bd', '#8c6a4c', 6), ditsy('#dfe6ea', blue, '#7f967a', 6, 0.055), sheet('#8397ad')[0], dots('#eee3d0', '#cf8a4a', 6, 0.03), leaves('#c98f88', '#8f5450')]
    A = Image.new('RGB', (4 * n, 4 * n)); x = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(x, x); puff = (1 - np.abs(X) ** 5) * (1 - np.abs(Y) ** 5); H = np.zeros((4 * n, 4 * n))
    for i, im in enumerate(L):
        a = np.asarray(im.resize((n, n), Image.LANCZOS)).astype(float); g = a.mean(-1, keepdims=True); a = (g + (a - g) * 0.86) * 0.93 + 14; a *= (0.80 + 0.20 * np.clip(puff * 2.2, 0, 1))[..., None]; a *= (0.95 + 0.10 * noise(n, 8, i))[..., None]; a *= (1 + 0.035 * np.random.default_rng(i).standard_normal((n, n)))[..., None]
        oy, ox = (3 - i // 4) * n, i % 4 * n; A.paste(Image.fromarray(np.clip(a, 0, 255).astype('u1')), (ox, oy)); w = noise(n, 5, 40 + i, 3); st = 0.10 * ((np.abs(np.abs(X) - 0.86) < 0.02) * (np.sin(Y * 60) > 0) + (np.abs(np.abs(Y) - 0.86) < 0.02) * (np.sin(X * 60) > 0)); H[oy:oy + n, ox:ox + n] = puff + 0.35 * (w - 0.5) * (0.3 + 0.7 * (1 - puff)) - st
    return A, relief(H, n * 0.055)


def granny(n=128, seed=3):      # sixteen crocheted squares: rounds of color, all with the same dark last round, as one picture of 4 x 4 with holes in it, and the relief of the yarn
    rnd = random.Random(seed); pal = ['#c0563f', '#d99a3c', '#e8d9b8', '#5f7f6a', '#6f8fae', '#a8546f', '#86629a', '#cf7f4a', '#dcc067', '#4f6f86']; x = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(x, x); R = np.maximum(np.abs(X), np.abs(Y)); r2 = np.hypot(X, Y); A = np.zeros((4 * n, 4 * n, 4), 'f4'); H = np.zeros((4 * n, 4 * n)); rows = 6
    for i in range(16):
        cs = [rgb(rnd.choice(pal)) for _ in range(rows - 1)] + [rgb('#39322f')]; q = np.clip(np.where(R > 0.3, R, r2) * rows, 0, rows - 0.001); k = q.astype(int); f = q - k; along = np.where(np.abs(X) > np.abs(Y), Y, X); m = np.maximum(1, k); st = np.abs(((along / np.maximum(R, 1e-3) * m + 0.5 * (k % 2)) % 1.0) - 0.5) * 2; strand = np.abs(np.sin((f + along * 9) * 9.0)) * 0.35 + 0.65
        body = np.clip(1.25 - np.abs(f - 0.5) * 1.6, 0, 1) * np.clip(1.15 - st ** 3 * 0.95, 0, 1); hole = (st > 0.80) & (np.abs(f - 0.55) < 0.36) & (k > 0) & (k < rows - 1); c = np.array(cs)[k].astype('f4') * (0.55 + 0.45 * body * strand)[..., None]; oy, ox = (3 - i // 4) * n, i % 4 * n; A[oy:oy + n, ox:ox + n, :3] = c; A[oy:oy + n, ox:ox + n, 3] = np.where(hole, 0, 255); H[oy:oy + n, ox:ox + n] = body * (0.7 + 0.3 * strand)
    return Image.fromarray(np.clip(A, 0, 255).astype('u1'), 'RGBA'), relief(H, n * 0.05)


def wallpaper(n=1024, bg='#e4dbc3', line='#d3c6a6', flower='#b98a80', green='#94a088'):      # sprigs of roses on faded stripes, 53 cm wide -> color, relief
    K, N = 2, 8; S = n * K; im = Image.new('RGB', (S, S), rgb(bg)); d = ImageDraw.Draw(im)
    for i in range(N): x, w = (i + 0.5) * S / N, S * 0.010; d.rectangle([x - w, 0, x + w, S], fill=rgb(line)); [d.line([x + s * S * 0.017, 0, x + s * S * 0.017, S], fill=mix(rgb(line), rgb(bg), 0.35), width=int(S * 0.0022)) for s in (-1, 1)]
    def sprig(x, y, s, kind):
        r = random.Random(); stem = mix(rgb(green), (90, 96, 76), 0.35); pts = [(x + s * S * 0.012 * math.sin(t * 2.4), y - S * 0.062 + t * S * 0.13) for t in np.linspace(0, 1, 12)]
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if not (-S * 0.2 < x + ox < S * 1.2 and -S * 0.2 < y + oy < S * 1.2): continue
                r.seed(kind * 7 + 1); d.line([(a + ox, b + oy) for a, b in pts], fill=stem, width=int(S * 0.0026), joint='curve')
                for k, t in enumerate((2, 4, 6, 8, 10)): a, b = pts[t]; an = math.pi / 2 + (1 if k % 2 else -1) * s * 0.95 + r.uniform(-.25, .25); leaf(d, a + ox, b + oy, an, S * r.uniform(0.026, 0.036), mix(rgb(green), (226, 222, 196), r.uniform(0.0, 0.35)), 0.42)
                (a, b), (e, f), (g, h) = pts[0], pts[5], pts[7]; rose(d, a + ox, b + oy, S * 0.0265, rgb(flower), r, 6); rose(d, e + ox + s * S * 0.03, f + oy - S * 0.004, S * 0.0145, mix(rgb(flower), rgb(bg), 0.22), r, 5); rose(d, g + ox - s * S * 0.027, h + oy, S * 0.0095, mix(rgb(flower), rgb(bg), 0.1), r, 4)
    for i in range(N // 2):
        for j in range(4): sprig((2 * i + 1 + (j % 2)) * S / N, (j + 0.5) * S / 4, 1 if (i + j) % 2 else -1, (i + j) % 3)
    a = np.asarray(im.resize((n, n), Image.LANCZOS)).astype(float); a += (np.asarray(Image.fromarray(a.astype('u1')).filter(ImageFilter.GaussianBlur(n / 700))).astype(float) - a) * 0.5      # (ink that has sunk in)
    age = noise(n, 3, 2, 5); fine = np.random.default_rng(1).standard_normal((n, n)); a *= (0.955 + 0.07 * age)[..., None]; a[..., 2] *= 0.985 - 0.03 * (1 - age); a += (fine * 1.6)[..., None]; h = np.asarray(Image.fromarray(np.uint8(np.clip(fine * 30 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255 + 0.5 * noise(n, 24, 4, 3); return Image.fromarray(np.clip(a, 0, 255).astype('u1')), relief(h, 1.0)
