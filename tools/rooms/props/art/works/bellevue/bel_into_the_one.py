# The bed under the ring from above: dark leaves of many kinds, between them earth, red flowers
SIZE, PX, SEED = (2.2, 1.15), 140, 9
def paint(p):
    import math
    R = p.r; p.fill('#16220f')
    for C, n, l, w in ((['#1f2f1a', '#25391d', '#1a2815'], 1500, 0.040, 0.014), (['#2b4420', '#334f26', '#263c1c'], 1700, 0.036, 0.012), (['#3f5a2a', '#466331', '#385226'], 1000, 0.032, 0.009), (['#5a7a3a', '#688a45'], 160, 0.034, 0.005)):
        for i in range(n): x, y, a, q = R.uniform(0, 2.2), R.uniform(0, 1.15), R.uniform(0, 6.283), R.uniform(0.7, 1.3); co, si = math.cos(a) * l * q, math.sin(a) * l * q; p.shape([(x + co * u - si * v * w / l, y + si * u + co * v * w / l) for u, v in ((0, 0), (0.3, 0.5), (0.7, 0.42), (1, 0), (0.7, -0.42), (0.3, -0.5))], C[i % len(C)], much=0.92)
    for c, n in (('#7a1515', 20), ('#8e1c18', 12), ('#a8802a', 7), ('#d0cec2', 3)):
        for i in range(n): p.disk(R.uniform(0.05, 2.15), R.uniform(0.05, 1.1), R.uniform(0.006, 0.013), c, much=0.95)
