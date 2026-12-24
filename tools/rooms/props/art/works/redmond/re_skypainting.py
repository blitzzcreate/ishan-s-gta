# A plank of fir as large as the lot: bands of ocher and sky blue, some broad, some narrow, run the length of it like the grain of sawn wood and part round four knots. Then ten years of cars and rain: grayer lanes, drips under the engines, the white lines of the stalls (from our own map).
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
SIZE, PX, SEED = (82.2, 37.0), 17, 11
W0, Z1, AT, H = -45.5, 19.0, (-5, -109), math.radians(200.57)
KNOTS = [(17.0, 22.5, 3.0, 1.9), (35.5, 11.5, 2.1, 2.3), (52.0, 24.0, 3.6, 1.7), (69.0, 9.0, 1.7, 2.6)]
def loc(X, Z): c, n = math.cos(H), math.sin(H); return (X - AT[0]) * -c + (Z - AT[1]) * n - W0, Z1 - ((X - AT[0]) * n + (Z - AT[1]) * c)
def paint(p):
    y, x = np.mgrid[0:p.H, 0:p.W] / p.k; y = p.h - y; n1, n2 = p.noise(11, 4), p.noise(2.6, 5)
    # the grain: a slow swell over the whole length; every knot (where, how thick, how long drawn out) pushes it aside as a stone does a brook
    f = y + 2.1 * np.sin(x / 15.5 + 0.9) + 0.8 * np.sin(x / 6.7 + 2.0) + (p.noise(5.0, 1) - 0.5) * 0.5; ring = np.zeros_like(y); knot = np.zeros(y.shape, bool)
    for kx, ky, R, e in KNOTS: d = np.hypot((x - kx) / e, y - ky); f = f - (y - ky) * np.minimum(R * R / np.maximum(d, 1e-3) ** 2, 1.0) * np.exp(-np.maximum(0, d - R) / (R * 3.2)); q = d < R; ring = np.where(q, d / R, ring); knot |= q
    r0 = np.random.default_rng(23); edges, v = [], -9.0
    while v < 50: v += r0.choice([0.7, 0.95, 1.3, 1.9, 2.6, 3.4], p=[0.16, 0.2, 0.2, 0.2, 0.14, 0.1]); edges.append(v)
    k = np.searchsorted(np.array(edges), f); k = np.where(knot, 1000 + np.floor(ring * 3.6 + 0.25 * np.sin(np.arctan2(y, x) * 3)).astype(int), k); tone = (np.sin(k * 12.9898) * 43758.5453) % 1; blue = (k % 2 == 0)[..., None]
    a = np.where(blue, np.array([40, 92, 122.0]) + (tone[..., None] - 0.5) * np.array([20, 22, 20.0]), np.array([133, 113, 52.0]) + (tone[..., None] - 0.5) * np.array([26, 20, 8.0]))      # sky blue and ocher, as they are by now, each band a little of its own
    lanes = np.exp(-((y - 27.3) / 2.2) ** 2) + np.exp(-((y - 10.6) / 2.2) ** 2)      # the two lanes the cars drive in
    wear = np.clip(0.16 + 0.17 * lanes + 0.24 * (n1 - 0.5) + 0.14 * (n2 - 0.5), 0, 0.8)[..., None]; a = a * (1 - wear) + np.array([92, 91, 88.0]) * wear; p.put(a * (0.94 + 0.12 * n1)[..., None])
    r = p.r; white, dark = Image.new('L', (p.W, p.H), 0), Image.new('L', (p.W, p.H), 0); dw, dk = ImageDraw.Draw(white), ImageDraw.Draw(dark); at = lambda q: p.to(*q)
    def spot(u, v, a, b, much): X, Y = p.to(u, v); dk.ellipse((X - a * p.k, Y - b * p.k, X + a * p.k, Y + b * p.k), fill=int(255 * much))
    for s in [s for s in json.loads((Path(__file__).resolve().parents[6] / 'src/data/redmond.json').read_text())['stallLines'] if -50 < s[0] < 38 and -137 < s[1] < -78]:
        A, B = loc(s[0], s[1]), loc(s[2], s[3])
        if 0 < A[0] < p.w and 0 < A[1] < p.h: dw.line([at(A), at(B)], fill=r.randint(140, 205), width=max(1, round(0.11 * p.k)))
        if r.random() < 0.5: m, dx, dy = 0.3 + 0.4 * r.random(), B[0] - A[0], B[1] - A[1]; u, v = A[0] + dx * m + (1.35 if abs(dy) > abs(dx) else 0), A[1] + dy * m + (1.35 if abs(dx) > abs(dy) else 0); [spot(u + r.gauss(0, 0.14), v + r.gauss(0, 0.14), r.uniform(0.05, 0.22), r.uniform(0.05, 0.18), r.uniform(0.10, 0.26)) for _ in range(5)]
    for _ in range(18): x0, y0, t = r.uniform(4, 74), r.choice([27.3, 10.6]) + r.uniform(-1.5, 1.5), r.uniform(-0.35, 0.35); [dk.line([at((x0, y0 + e)), at((x0 + 4, y0 + e + t)), at((x0 + 8, y0 + e + 3 * t))], fill=26, width=round(0.2 * p.k)) for e in (0, 1.5)]      # tracks of tires
    p.lay((0, 0, p.W, p.H), dark, '#2b2b2a'); p.lay((0, 0, p.W, p.H), white, '#dddcd4')
    for X, Z in ((-30.5, -96.0), (1.5, -112.5), (22.5, -120.0)): u = loc(X, Z); p.rect(u[0] - 0.36, u[1] - 0.36, u[0] + 0.36, u[1] + 0.36, '#474745')      # the drains
