# The sides of the concrete plinths of Park Lane, four of them side by side: gray, streaked by the rain, rust from the bolts, holes of air bubbles, the line where the boards of the mold met, green at the foot. (The fine grain comes from the relief of the material)
import math, random
import numpy as np
SIDE, HIGH = 0.55, 0.62
SIZE, PX = (SIDE * 4, HIGH), 170


def paint(p):
    p.fill('#9b978c'); r = random.Random(12)
    for i, c in enumerate(('#a29e92', '#8f8b80', '#9a958a', '#a5a096')): p.rect(i * SIDE, -.1, (i + 1) * SIDE, HIGH + .1, c)
    a = p.arr(); a = a * (0.80 + 0.40 * (0.6 * p.noise(0.22, 1) + 0.4 * p.noise(0.06, 2)))[..., None]; p.put(a)
    for i in range(4):
        x0 = i * SIDE
        with p.inside([(x0, -.1), (x0 + SIDE, -.1), (x0 + SIDE, HIGH + .1), (x0, HIGH + .1)]):
            y = 0.18 + 0.12 * r.random(); p.line([(x0, y), (x0 + SIDE, y + r.uniform(-.004, .004))], 0.005, '#6d695f', much=0.55); p.line([(x0, y - 0.005), (x0 + SIDE, y - 0.005)], 0.004, '#b9b5a9', much=0.45)      # where the boards met
            for _ in range(34): x, l, w = x0 + r.uniform(0, SIDE), r.uniform(0.08, 0.60), r.uniform(0.004, 0.030); p.line([(x, HIGH), (x + r.uniform(-.008, .008), HIGH - l * 0.6), (x + r.uniform(-.012, .012), HIGH - l)], (w, w * 0.35), r.choice(('#6b675d', '#5d5a52', '#77736a', '#c0bcb0')), soft=1, much=r.uniform(0.10, 0.30))      # rain
            for x in (x0 + 0.055 + r.uniform(-.01, .01), x0 + SIDE - 0.055 + r.uniform(-.01, .01))[:1 + i % 2]: l = r.uniform(0.16, 0.42); [p.line([(x + s, HIGH), (x + s + r.uniform(-.006, .006), HIGH - l * k)], (0.016 * k, 0.004), '#7a5238', soft=0, much=0.24) for s, k in ((0, 1), (0.008, 0.6), (-0.007, 0.45))]      # rust from the bolts
            for _ in range(46): x, y, s = x0 + r.uniform(0.01, SIDE - 0.01), r.uniform(0.03, HIGH - 0.02), 0.0015 + 0.0045 * r.random() ** 2; p.oval(x, y, s, s * 0.85, '#4b4840', much=0.8); p.line([(x - s, y - s), (x + s, y - s)], 0.0018, '#c7c3b7', much=0.5)
            for _ in range(5): x, y, s = x0 + r.uniform(0.03, SIDE - 0.03), r.uniform(0.08, HIGH - 0.05), r.uniform(0.012, 0.045); p.oval(x, y, s, s * r.uniform(.4, .9), r.choice(('#b8b4a8', '#7d796f')), r.uniform(0, 180), much=0.28)
    # damp and green at the foot
    a = p.arr(); y = (np.arange(p.H)[::-1] / p.k)[:, None]; n = p.noise(0.05, 5); k = np.clip(np.exp(-y / 0.055) * (0.35 + 1.1 * n), 0, 1)[..., None]; a = a + (np.array((74, 78, 52), 'f4') - a) * k * 0.80; k = np.clip(np.exp(-(HIGH - y) / 0.030) * (0.3 + 0.7 * p.noise(0.08, 6)), 0, 1)[..., None]; a = a + (np.array((92, 88, 78), 'f4') - a) * k * 0.45; p.put(a)
    p.put(p.arr() * 0.92)
