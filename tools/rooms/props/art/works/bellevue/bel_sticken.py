# Sticken, bronze cast from apple prunings. 'sticks': half way round the body, from its round end (below) to the neck (above): broad strands of long thin branches that lie over and under one another like a loose plait. 'twigs': the bark of an arm, short cut twigs like scales, all pointing up to the tip
import math
PARTS, PX, SEED = {'sticks': (2.4, 3.6), 'twigs': (0.8, 1.1)}, 104, 8
T = ['#5e4a3c', '#735e4e', '#4a382c', '#83705e', '#544134', '#94806c', '#3f2f25', '#685343']
def paint(p, part):
    R = p.r
    if part == 'sticks':
        p.fill('#1d1510'); S, G, B = 0.30, 0.42, 0.42      # how much a strand slants, how far apart they lie, how broad they are
        mid = lambda s, y: s['x'] + s['way'] * S * y + 0.05 * math.sin(y * 2.3 + s['x'] * 7) + 0.02 * math.sin(y * 5.1 + s['x'] * 3)
        def make(x, way): return {'x': x, 'way': way, 'L': sorted(((i * 0.618 + R.uniform(0, 0.06)) % 1 * 2 - 1, R.uniform(-0.9, 3.5), R.uniform(0.7, 1.7), R.uniform(0.017, 0.032), R.uniform(-0.035, 0.035), R.choice(T), R.uniform(0, 6)) for i in range(120))[::1 if way > 0 else -1]}
        def lay(s, y0=-0.3, y1=3.9):      # a bundle of sticks, round like a rope: lighter in its middle, dark at both edges
            Y = [y0 - 0.1 + (y1 - y0 + 0.2) * k / 12 for k in range(13)]; p.shape([(mid(s, y) - B / 2, y) for y in Y] + [(mid(s, y) + B / 2, y) for y in Y[::-1]], '#20160f')
            for u, a, l, w, q, c, f in s['L']:
                if a > y1 or a + l < y0: continue
                Q = [(mid(s, a + l * k / 7) + u * B * 0.46 + q * math.sin(k * 0.8 + f), a + l * k / 7) for k in range(8)]; d = mix(c, '#1a110c', 0.72 * u * u); p.line([(x + w * 0.45, y) for x, y in Q], w * 1.15, '#150e0a', thin=1, much=0.8); p.line(Q, w, d, thin=1); p.line([(x - w * 0.2, y) for x, y in Q], w * 0.36, mix('#b09c88', d, 0.3 + 0.7 * u * u), thin=1, much=0.55)
            for m in (-1, 1): p.line([(mid(s, y) + m * B * 0.5, y) for y in Y], 0.060, '#0b0705', much=0.7)
        mix = lambda a, b, t: '#' + ''.join('%02x' % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
        A = [make(-0.75 + i * G, 1) for i in range(9)]; C = [make(-0.05 + j * G, -1) for j in range(9)]
        for s in A + C: lay(s)
        for i, s in enumerate(A):      # where a strand of the first kind crosses one of the second, it lies over it at every other crossing
            for j, z in enumerate(C):
                y = (z['x'] - s['x']) / (2 * S)
                if -0.8 < y < 4.4 and (i + j) % 2 == 0:
                    x0 = (mid(s, y) + mid(z, y)) / 2; h = B * 0.5 / S; e = [math.sin(math.pi * k / 8) * 0.018 for k in range(9)]; D = [(x0, y - h), (x0 + B * 0.52, y), (x0, y + h), (x0 - B * 0.52, y)]; O = []      # (what the two have in common: a long lozenge)
                    for k in range(4): (ax, ay), (bx, by) = D[k], D[(k + 1) % 4]; O += [(ax + (bx - ax) * m / 8 + (1 if k < 2 else -1) * e[m], ay + (by - ay) * m / 8) for m in range(8)]
                    with p.inside(O): lay(s, y - h, y + h)
    else:
        p.fill('#30251d'); y = -0.05
        while y < 1.15:
            for j in range(19):
                x = (j + R.random()) * 0.043; L = R.uniform(0.05, 0.10); a = R.gauss(0, 0.012); w = R.uniform(0.011, 0.018); c = R.choice(T); p.line([(x + 0.005, y - 0.004), (x + a + 0.005, y + L)], w * 1.25, '#2a1e16', much=0.8); p.line([(x, y), (x + a, y + L)], w, c); p.line([(x - w * 0.2, y), (x + a - w * 0.2, y + L)], w * 0.3, '#b09c88', much=0.5); p.oval(x + a, y + L, w * 0.55, w * 0.38, '#a08c78')
            y += 0.030
    p.grain(0.05)
