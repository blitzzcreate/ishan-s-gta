# The cloth itself: small pictures of knits and weaves that repeat without a seam, worked out from how the threads run. weaves.py [names] writes them into the library (mats/<name>/).
# All are near white, to be multiplied with the color of a garment.
import sys, os, json, math
import numpy as np
from pathlib import Path
from PIL import Image
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib') / 'mats'
N = 512


def noise(cells, seed, n=N, stretch=(1, 1)):      # soft noise that repeats; cells: how many of its humps fit across
    r = np.random.default_rng(seed); cx, cy = max(1, round(cells * stretch[0])), max(1, round(cells * stretch[1])); g = r.random((cy, cx)); x, y = np.meshgrid((np.arange(n) + 0.5) / n * cx, (np.arange(n) + 0.5) / n * cy); ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - ix, y - iy; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); q = lambda a, b: g[b % cy, a % cx]
    return (q(ix, iy) * (1 - fx) + q(ix + 1, iy) * fx) * (1 - fy) + (q(ix, iy + 1) * (1 - fx) + q(ix + 1, iy + 1) * fx) * fy

def many(cells, seed, n=4, stretch=(1, 1)): return sum(noise(cells * 2 ** i, seed + i, stretch=stretch) * 0.5 ** i for i in range(n)) / sum(0.5 ** i for i in range(n))

def blur(a, r):      # round the edges, as the picture repeats
    f = np.fft.fft2(a); k = np.fft.fftfreq(a.shape[0]); l = np.fft.fftfreq(a.shape[1]); return np.fft.ifft2(f * np.exp(-2 * (math.pi * r) ** 2 * (k[:, None] ** 2 + l[None] ** 2))).real

def fuzz(seed, count=2600, long=34, wide=0.8):      # short hairs that lie every way
    r = np.random.default_rng(seed); a = np.zeros((N, N)); t = np.linspace(0, 1, long * 2)
    for _ in range(count):
        x, y, d, b = r.random() * N, r.random() * N, r.random() * 6.283, r.normal(0, 1.2); L = long * r.uniform(0.5, 1.3); px = x + L * (t * math.cos(d) + b * 0.18 * t * t * math.sin(d)); py = y + L * (t * math.sin(d) - b * 0.18 * t * t * math.cos(d)); np.add.at(a, (py.astype(int) % N, px.astype(int) % N), r.uniform(0.4, 1))
    return blur(np.minimum(a, 1.6), wide)

XY = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)

def stitches(nx, ny, lean=0.36, fat=0.5, seed=1, wobble=0.10):      # stocking stitch: rows of small V, each leg of it a plump thread. -> height, how deep between the threads, a number for each stitch
    r = np.random.default_rng(seed); u, v = XY[0] * nx, XY[1] * ny; w = (noise(9, seed) - 0.5) * wobble; u = u + w; H = np.zeros((N, N)); col = np.floor(u).astype(int); du = u - col; side = np.where(du < 0.5, -1, 1); a = np.abs(du - 0.5) * 2      # a: 0 in the middle of the V, 1 between two of them
    best = np.zeros((N, N)); tone = np.zeros((N, N)); T = r.random((ny, nx))
    for k in (-1, 0, 1, 2):
        row = np.floor(v - a * lean * 2).astype(int) + k; c = row + 0.5 + a * lean * 2; d = (v - c) / (0.72); e = (a - 0.5) / 0.60; h = np.clip(1 - d ** 2 - e ** 2 * 0.95, 0, 1) ** 0.5; m = h > best; best = np.where(m, h, best); tone = np.where(m, T[row % ny, col % nx], tone)
    return best, tone

def save(name, size, H, C, R, deep, what, bump=1.0):      # H: height 0..1, deep: how many meters that is; C: brightness; R: roughness
    H = H * deep; px = size / N; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px); n = np.stack([-gx, -gy, np.ones_like(H)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    d = LIB / name; d.mkdir(parents=True, exist_ok=True); im = lambda a: Image.fromarray(np.clip(np.round(a[::-1] * 255), 0, 255).astype('uint8'))      # (v goes up, rows go down)
    C = C if C.ndim == 3 else np.repeat(C[..., None], 3, 2); im(C).save(d / 'color.png'); im(n * 0.5 + 0.5).save(d / 'normal.png'); im(np.broadcast_to(R, H.shape)).save(d / 'rough.png')
    m = [int(v) for v in C.reshape(-1, 3).mean(0) * 255]; (d / 'meta.json').write_text(json.dumps(dict(size=size, what=what, metal=0, mean='#%02x%02x%02x' % tuple(m), rough=round(float(np.mean(R)), 2), dots=N, source='own'))); print(name, size, m)


def knit():      # a sweater of medium yarn
    h, t = stitches(20, 26, seed=3); f = fuzz(4, 3000, 30); H = blur(h, 0.9) + 0.10 * f + 0.10 * many(26, 5); C = 0.60 + 0.34 * np.clip(blur(h, 0.8), 0, 1) ** 0.8 + 0.05 * (t - 0.5) + 0.05 * f; save('knit', 0.090, H / 1.3, np.clip(C, 0, 1), 0.92, 0.0016, 'medium knit; tint me')

def rib():      # ribbing, two and two
    u = XY[0] * 10; w = 0.5 + 0.5 * np.cos(2 * math.pi * u); w = np.clip(w * 1.5 - 0.2, 0, 1) ** 0.7; h, t = stitches(20, 30, seed=7); f = fuzz(8, 2200, 26); H = 0.72 * w + 0.34 * blur(h, 0.9) * (0.4 + 0.6 * w) + 0.05 * f; C = 0.62 + 0.24 * w + 0.13 * h + 0.03 * f; save('rib', 0.080, H, np.clip(C, 0, 1), 0.92, 0.0030, 'ribbing; tint me')

def cable():      # cables between purl, for a fisherman's sweater
    nx = 24; u = XY[0] * 3; v = XY[1] * 4; du = u - np.floor(u); H = np.zeros((N, N)); s = 0.17 * np.sin(2 * math.pi * v)
    for k, ph in ((0, 0), (1, math.pi)):
        c = 0.36 + 0.105 * np.sin(math.pi * v * 2 + ph); front = np.cos(math.pi * v * 2 + ph) > 0; h = np.clip(1 - ((du - c) / 0.105) ** 2, 0, 1) ** 0.5; H = np.maximum(H, h * np.where(front, 1.0, 0.74))
    for c in (0.80,): H = np.maximum(H, 0.62 * np.clip(1 - ((du - c) / 0.05) ** 2, 0, 1) ** 0.5)
    st, t = stitches(30, 40, seed=11); f = fuzz(12, 2600, 26); H2 = blur(H, 2.0) + 0.16 * blur(st, 0.8) * (0.35 + 0.65 * H) + 0.05 * f + 0.05 * (1 - H) * (0.5 + 0.5 * np.sin(2 * math.pi * XY[1] * 40)); C = 0.50 + 0.30 * np.clip(blur(H, 3), 0, 1) + 0.14 * st + 0.04 * f; save('cable', 0.150, H2, np.clip(C, 0, 1), 0.93, 0.0052, 'cable knit; tint me')

def jersey():
    h, t = stitches(72, 84, seed=13, wobble=0.25, lean=0.30); H = blur(h, 0.7) * 0.8 + 0.3 * many(40, 14); C = 0.86 + 0.07 * blur(h, 0.8) + 0.05 * (many(60, 15) - 0.5); save('jersey', 0.090, H, np.clip(C, 0, 1), 0.90, 0.00020, 'T-shirt jersey; tint me')

def weave(nx, ny, seed, slub=0.0):      # plain weave: threads over and under
    r = np.random.default_rng(seed); u, v = XY[0] * nx + slub * (noise(8, seed) - 0.5), XY[1] * ny + slub * (noise(8, seed + 1) - 0.5); i, j = np.floor(u).astype(int), np.floor(v).astype(int); du, dv = u - i - 0.5, v - j - 0.5; A = r.normal(0, 1, nx), r.normal(0, 1, ny); over = (i + j) % 2 == 0
    warp = np.sqrt(np.clip(1 - (du * 2) ** 2 * 0.9, 0, 1)) * (0.75 + 0.25 * np.cos(dv * math.pi)); weft = np.sqrt(np.clip(1 - (dv * 2) ** 2 * 0.9, 0, 1)) * (0.75 + 0.25 * np.cos(du * math.pi)); return np.where(over, warp, weft), np.where(over, A[0][i % nx], A[1][j % ny])

def cotton(): h, t = weave(170, 150, 21, 1.2); C = 0.90 + 0.05 * h + 0.012 * t + 0.03 * (many(50, 22, stretch=(1, 0.15)) - 0.5); save('cotton', 0.110, h * 0.8 + 0.4 * many(34, 23), np.clip(C, 0, 1), 0.78, 0.00012, 'shirt poplin; tint me')

def silk(): m = many(24, 31, stretch=(0.25, 2.2)); C = 0.93 + 0.06 * (m - 0.5); save('silk', 0.160, 0.6 * m + 0.4 * many(70, 33, stretch=(1, 0.2)), np.clip(C, 0, 1), 0.46 + 0.10 * m, 0.00012, 'silk satin; tint me')

def coating():      # melton: a felted wool coat
    f = fuzz(41, 5200, 30, 0.7); g = fuzz(43, 3000, 46, 1.1); m = many(20, 44); H = 0.5 * f + 0.35 * g + 0.4 * m; C = 0.80 + 0.045 * f + 0.045 * (g - 0.4) + 0.10 * (m - 0.5); save('coating', 0.100, H, np.clip(C, 0, 1), 0.96, 0.00036, 'wool coating; tint me')

def denim_raw():      # twill: the blue threads run over three white ones, so white flecks stand in slanting rows
    n = 96; u, v = XY[0] * n + 0.9 * (noise(10, 51) - 0.5), XY[1] * n + 0.9 * (noise(10, 52) - 0.5); i, j = np.floor(u).astype(int), np.floor(v).astype(int); du, dv = u - i - 0.5, v - j - 0.5; r = np.random.default_rng(53); A = r.normal(0, 1, n); W = r.normal(0, 1, n); k = (i + j) % 3; weft = k == 0
    h = np.where(weft, 0.45 + 0.3 * np.cos(du * math.pi) * np.sqrt(np.clip(1 - (dv * 2) ** 2, 0, 1)), 0.62 + 0.38 * np.sqrt(np.clip(1 - (du * 2) ** 2, 0, 1)) * (0.8 + 0.2 * np.cos(((k - 1.5) + dv) * 1.6))); C = np.where(weft, 0.92 + 0.05 * W[j % n], 0.60 + 0.055 * A[i % n]) + 0.10 * (many(40, 54, stretch=(1.6, 0.12)) - 0.5) + 0.10 * (h - 0.7); save('denim_raw', 0.110, blur(h, 0.7), np.clip(blur(C, 0.6), 0, 1), 0.88, 0.00050, 'denim, one color with white flecks; tint me')

def nylon(): h, t = weave(120, 110, 61, 0.4); rip = np.maximum(np.abs((XY[0] * 14) % 1 - 0.5), np.abs((XY[1] * 14) % 1 - 0.5)) > 0.46; m = many(12, 62); C = 0.93 + 0.03 * h - 0.03 * rip; save('nylon', 0.090, h * 0.3 + 0.6 * rip + 0.5 * m, np.clip(C, 0, 1), 0.46 + 0.06 * m, 0.00010, 'ripstop nylon; tint me')

def suiting():      # a fine worsted twill for suits and trousers
    n = 128; u, v = XY[0] * n, XY[1] * n; d = (u + v) % 4; line = np.exp(-((d - 1.2) / 0.9) ** 2); m = many(16, 71); C = 0.86 + 0.055 * line + 0.05 * (m - 0.5) + 0.03 * (many(60, 72, stretch=(1, 0.1)) - 0.5); save('suiting', 0.100, line * 0.7 + 0.5 * m, np.clip(C, 0, 1), 0.84, 0.00010, 'fine worsted twill; tint me')

def plush():      # velvet for curtains: a short pile that lies in soft clouds, some this way, some that
    m, q = many(5, 81, 3), many(22, 82, 3); C = 0.80 + 0.16 * (m - 0.5) + 0.10 * (q - 0.5); save('plush', 0.500, 0.7 * m + 0.4 * q, np.clip(C, 0, 1), 0.78 + 0.12 * (m - 0.5), 0.00060, 'velvet; tint me')

def shirting():      # poplin with fine blue stripes woven in
    h, t = weave(96, 96, 91); s = (XY[0] * 7) % 1; line = blur(((s > 0.36) & (s < 0.64)).astype(float), 0.8)[..., None]; k = (0.90 + 0.05 * h + 0.022 * t)[..., None]; C = k * (1 - line) + k * np.array([0.40, 0.54, 0.74]) * line; save('shirting', 0.063, h, np.clip(C, 0, 1), 0.82, 0.00012, 'striped poplin; tint me')

def flannel():      # brushed cotton in a big check: where both ways of the threads are dark it is black
    h, t = weave(110, 110, 95); e = many(26, 96) * 0.008; a, b = [blur((((XY[i] + e) * 2) % 1 < 0.5).astype(float), 1.2) for i in (0, 1)]; twill = 0.5 + 0.5 * np.sin(2 * math.pi * (XY[0] + XY[1]) * 72); d = a + b; mid = 0.42 + 0.16 * (twill - 0.5); L = np.where(d < 1, 1 + (mid - 1) * d, mid + (0.10 - mid) * (d - 1)); f = fuzz(97, 5200, 22, 0.9); C = L * (0.86 + 0.05 * h + 0.03 * t) + 0.05 * f + 0.02 * (many(30, 98) - 0.5); save('flannel', 0.110, 0.6 * h + 0.5 * f, np.clip(C, 0, 1), 0.95, 0.00030, 'brushed cotton in a check; tint me')

ALL = dict(shirting=shirting, flannel=flannel, suiting=suiting, plush=plush, knit=knit, rib=rib, cable=cable, jersey=jersey, cotton=cotton, silk=silk, coating=coating, denim_raw=denim_raw, nylon=nylon)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
