# The crossing of Lake Street and Kirkland Avenue: pale concrete with right angles of a slightly darker gray that point to the middle from all four corners, a small square before them; round it four crosswalks of brown pavers between white lines. Worn: tracks of tires, drops of oil, joints, two iron covers.
# (our own number, size and spacing: two angles and a square at each corner, fitted into the roadway as it is on our map; in life there are more, and larger. The fine grain comes from the relief of the material, here are only the tones.) x to the east-northeast, z to the south-southeast, as in ki_scramble.js
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import __main__ as MAIN      # (paint.py: its smooth line)
X0, X1, Z0, Z1 = -10.1, 10.7, -16.1, 9.7
SIZE, PX = (X1 - X0, Z1 - Z0), 36
WALKS = (((-5.05, -14.37), (2.46, -13.66)), ((7.95, -6.02), (8.86, 1.66)), ((3.19, 8.11), (-4.98, 7.07)), ((-8.34, 2.82), (-7.85, -4.87)))      # the middle lines of the four crosswalks, as people walk on our map
MID, ANGLES = (-1.15, -1.92), ((2.90, 2.72, 0.80), (1.46, 1.72, 0.52), (0.62, 0.36, 0.36))      # how far its corner lies from the middle, how long its arms are, how wide (the last one: a square)
at = lambda x, z: (x - X0, Z1 - z)


def paint(p):
    p.fill('#b3b2a7'); r = random.Random(7); g = np.random.default_rng(3)
    # slabs poured on different days
    for i in range(-5, 6):
        for j in range(-8, 5): x, z = MID[0] + i * 2.90, MID[1] + j * 2.90; k = r.uniform(-1, 1); p.shape([at(x, z), at(x + 2.90, z), at(x + 2.90, z + 2.90), at(x, z + 2.90)], '#c4c3b8' if k > 0 else '#a3a297', much=abs(k) * 0.30)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for o, a, w in ANGLES: C = (MID[0] + sx * o, MID[1] + sz * o); P = [(0, 0), (a, 0), (a, w), (w, w), (w, a), (0, a)]; p.shape([at(C[0] + sx * u, C[1] + sz * v) for u, v in P], '#85857c', much=0.94); p.line([at(C[0] + sx * u, C[1] + sz * v) for u, v in P + P[:1]], 0.022, '#77776f', much=0.55)
    # joints, sawn: on from the outermost angles, and three slanting ones
    for i in range(-5, 6): x = MID[0] + i * 2.90; p.line([at(x, Z0), at(x, Z1)], 0.022, '#6e6d65', much=0.50)
    for j in range(-8, 5): z = MID[1] + j * 2.90; p.line([at(X0, z), at(X1, z)], 0.022, '#6e6d65', much=0.50)
    a = p.arr(); n = 0.6 * p.noise(2.6, 1) + 0.4 * p.noise(0.7, 2); a = a * (0.90 + 0.20 * n)[..., None]      # clouds in the concrete, damp and dry
    # what the wheels leave: two dark bands to a lane, straight on and round the corners
    dirt = Image.new('L', (p.W, p.H), 0)
    def track(P, much, half=0.76, wide=0.38):
        Q = MAIN.curve(P, 14, False)
        for s in (-half, half):
            L = []
            for i, q in enumerate(Q): b, c = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; l = math.hypot(c[0] - b[0], c[1] - b[1]) or 1; L.append(p.to(*at(q[0] - (c[1] - b[1]) / l * s, q[1] + (c[0] - b[0]) / l * s)))
            m = Image.new('L', (p.W, p.H), 0); ImageDraw.Draw(m).line(L, fill=int(255 * much), width=int(wide * p.k), joint='curve'); dirt.paste(Image.fromarray(np.maximum(np.asarray(dirt), np.asarray(m))), (0, 0))
    for P, k in (([(-3.0, -17), (-3.0, -5), (-3.1, 11)], 0.75), ([(0.5, -17), (0.6, -5), (0.6, 11)], 0.80), ([(12, -4.1), (3, -3.7), (-3, -3.2), (-12, -1.9)], 0.62), ([(12, -0.9), (4, -0.6), (-3, 0.2), (-12, 1.7)], 0.55), ([(12, -4.1), (3.2, -3.6), (-1.5, -1.0), (-2.9, 4), (-3.1, 11)], 0.40), ([(0.6, 11), (0.7, 3.0), (2.8, 0.2), (7, -0.8), (12, -0.9)], 0.42), ([(-12, 1.7), (-5.5, 0.9), (-3.2, 3.2), (-3.1, 11)], 0.30)): track(P, k)
    m = np.asarray(dirt.filter(ImageFilter.GaussianBlur(0.12 * p.k))).astype('f4') / 255 * (0.15 + 1.1 * p.noise(1.3, 4)) * (0.70 + 0.6 * p.noise(0.16, 5)); a = a + (np.array((92, 91, 86), 'f4') - a) * np.clip(m * 0.34, 0, 1)[..., None]; p.put(a)
    # the crosswalks: pavers of three browns, white lines on both sides, rubbed off where cars go over
    worn = np.clip(m * 1.5 + 0.35 * p.noise(0.10, 6) - 0.16, 0, 1)
    for A, B in WALKS:
        l = math.hypot(B[0] - A[0], B[1] - A[1]); u = ((B[0] - A[0]) / l, (B[1] - A[1]) / l); v = (-u[1], u[0]); T = lambda s, q: at(A[0] + u[0] * s + v[0] * q, A[1] + u[1] * s + v[1] * q)
        with p.inside([T(-2, -1.36), T(l + 2, -1.36), T(l + 2, 1.36), T(-2, 1.36)]):
            p.fill('#a08f79')
            for _ in range(int(l * 34)): t, q = r.uniform(-1.5, l + 1.5), r.uniform(-1.3, 1.3); p.shape([T(t, q), T(t + 0.4, q), T(t + 0.4, q + 0.2), T(t, q + 0.2)], r.choice(('#b2a28c', '#8d7c68', '#a89478', '#958674')), much=r.uniform(0.25, 0.6))
        for q in (-1.5, 1.5): p.shape([T(-2, q - 0.15), T(l + 2, q - 0.15), T(l + 2, q + 0.15), T(-2, q + 0.15)], '#dedfd6')
    b = p.arr(); white = (b.min(2) > 205)[..., None]; k = np.clip(m * 0.40, 0, 1)[..., None]; b = b + (np.array((88, 84, 78), 'f4') - b) * k * np.where(white, 0.0, 0.85); b = np.where(white, b + (np.array((150, 148, 140), 'f4') - b) * (worn[..., None] * 0.85), b); p.put(b)
    # drops of oil down the middle of the lanes, chewing gum, two covers of cast iron
    for _ in range(150): x = r.choice((-3.0, 0.55)) + r.gauss(0, 0.16); z = r.uniform(Z0, Z1); s = 0.02 + 0.07 * r.random() ** 3; p.oval(*at(x, z), s, s * r.uniform(1, 2.2), '#5d5b55', much=r.uniform(0.2, 0.55))
    for _ in range(90): p.disk(*at(r.uniform(-9, 9), r.uniform(-15, 9)), r.uniform(0.014, 0.028), r.choice(('#77766e', '#6a6962', '#cfcec4')), much=0.6)
    for x, z in ((2.35, -9.3), (-1.9, 4.9)): p.disk(*at(x, z), 0.42, '#a5a499'); p.disk(*at(x, z), 0.345, '#5b5955'); p.arc(*at(x, z), 0.27, 0, 360, 0.02, '#76736c'); p.arc(*at(x, z), 0.17, 0, 360, 0.02, '#76736c'); [p.line([at(x + 0.33 * math.cos(t), z + 0.33 * math.sin(t)), at(x - 0.33 * math.cos(t), z - 0.33 * math.sin(t))], 0.016, '#46443f') for t in (0.3, 1.35, 2.4)]
    p.put(p.arr() * 0.89)
