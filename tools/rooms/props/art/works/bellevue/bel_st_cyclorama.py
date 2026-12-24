# a quarter of the ring's picture, 4.8 m wide, 0.96 high; the page mirrors it at both ends. 'out': the evening, violet above, gold at the horizon, dark brown reeds, white birds; 'in': the same shore at night, blue with a yellow band
import math
PARTS, PX, SEED = {'out': (4.8, 0.96), 'in': (4.8, 0.96)}, 100, 17
def paint(p, part):
    R = p.r; o = part == 'out'; W, H = 4.8, 0.96
    sky = [(0.00, '#f2b23a'), (0.16, '#f7d27a'), (0.30, '#f3d3d8'), (0.50, '#cfa6e0'), (0.74, '#8a58bd'), (1.0, '#4d2f86')] if o else [(0.00, '#e9c23c'), (0.10, '#b9b05a'), (0.22, '#5f82c0'), (0.48, '#3752ad'), (0.76, '#24327f'), (1.0, '#161c4c')]
    mix = lambda a, b, t: '#' + ''.join('%02x' % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
    def at(v):
        for (a, c), (b, d) in zip(sky, sky[1:]):
            if v <= b: return mix(c, d, (v - a) / (b - a))
        return sky[-1][1]
    for i in range(48): v = i / 48; p.rect(0, v * H, W, (v + 1 / 40) * H, at(v))
    for i in range(46):      # long thin clouds, lit from below
        x, y, l = R.uniform(-0.6, W), R.uniform(0.26, 0.92) * H, R.uniform(0.4, 1.7); c = R.choice(['#ffe9c0', '#f6c8dc', '#e6c9f2'] if o else ['#7f9ad6', '#9db0e2', '#5a6fc0']); w = R.uniform(0.012, 0.042); p.line([(x + l * k / 6, y + 0.018 * math.sin(k * 0.9 + i)) for k in range(7)], w, c, soft=1, thin=1, much=R.uniform(0.18, 0.45))
    if o: p.disk(3.62, 0.60, 0.115, '#fff3d6', much=0.5); p.disk(3.62, 0.60, 0.092, '#ffffff', much=0.9)      # the moon has just come up
    else:
        for i in range(150): p.disk(R.uniform(0, W), H * (0.42 + 0.56 * R.random() ** 0.8), R.uniform(0.003, 0.008), R.choice(['#ffffff', '#fff2b0', '#cfdcff']), much=0.9)
    hill = '#5b3a6e' if o else '#1b2660'; p.shape([(0, 0)] + [(x, 0.150 + 0.035 * math.sin(x * 1.7 + 0.6) + 0.020 * math.sin(x * 4.1)) for x in (k * 0.12 for k in range(41))] + [(W, 0)], hill, much=0.8)
    p.rect(0, 0, W, 0.075, '#e8a63a' if o else '#5b6a8c', much=0.75); [p.line([(x, y), (x + l, y)], 0.006, '#fff0c4' if o else '#f1d666', thin=1, much=0.7) for x, y, l in ((R.uniform(0, W), R.uniform(0.012, 0.068), R.uniform(0.05, 0.3)) for i in range(42))]      # water, and the light on it
    dark = '#2c1a0c' if o else '#0d1230'
    for i in range(150):      # reeds, in clumps, some with their brown heads
        c = R.choice([0.35, 1.25, 1.5, 2.55, 3.1, 4.35, 4.55]); x = c + R.gauss(0, 0.17); h = R.uniform(0.16, 0.50) * (1 - 0.5 * min(1, abs(x - c) * 2.2)); b = R.uniform(-0.09, 0.12); Q = [(x + b * (k / 5) ** 2, h * k / 5) for k in range(6)]; p.line(Q, (0.011, 0.004), dark, much=0.95)
        if i % 5 == 0: (ax, ay), (bx, by) = Q[-2], Q[-1]; p.line([(ax, ay), (bx, by)], 0.024, dark)
    for x0, y0, a0, l0 in ((0.0, 0.62, -14, 0.62), (2.02, 0.0, 78, 0.70), (4.8, 0.74, 196, 0.66)):      # bare twigs: from the sides, and one small tree
        def twig(x, y, a, l, w, d):
            if d == 0 or w < 0.0025: return
            Q = [(x, y)]
            for k in range(4): a += R.uniform(-11, 11); x += l / 4 * math.cos(math.radians(a)); y += l / 4 * math.sin(math.radians(a)); Q.append((x, y))
            p.line(Q, (w, w * 0.62), dark, much=0.95)
            for (qx, qy), s in ((Q[2], 1), (Q[3], -1), (Q[4], R.choice([1, -1]))): twig(qx, qy, a + s * R.uniform(24, 46), l * R.uniform(0.50, 0.66), w * 0.60, d - 1)
        twig(x0, y0, a0, l0, 0.022, 5)
    def bird(x, y, s, f):      # two wings and a body, seen from the side
        c = '#ffffff' if o else '#f4f0d0'; p.shape([(x - 1.0 * s, y + (0.42 - f) * s), (x - 0.42 * s, y + 0.30 * s * (1 - f)), (x, y + 0.05 * s), (x + 0.46 * s, y + 0.34 * s * (1 - f)), (x + 1.05 * s, y + (0.36 - f) * s), (x + 0.44 * s, y + 0.12 * s * (1 - f)), (x + 0.10 * s, y - 0.10 * s), (x - 0.10 * s, y - 0.10 * s), (x - 0.40 * s, y + 0.10 * s * (1 - f))], c); p.line([(x - 0.16 * s, y - 0.04 * s), (x + 0.42 * s, y - 0.02 * s)], (0.10 * s, 0.05 * s), c)
    for i in range(23): t = i / 22; bird(0.55 + 3.7 * t + R.uniform(-0.05, 0.05), 0.40 + 0.40 * t - 0.42 * (t - 0.45) ** 2 + 0.05 * math.sin(i * 2.2), 0.050 + 0.030 * abs(math.sin(i * 1.3)), R.uniform(0.0, 0.8))
    for i in range(9): t = i / 8; bird(4.2 - 1.5 * t, 0.86 - 0.16 * t + 0.015 * math.sin(i * 3), 0.030, R.uniform(0.1, 0.7))
    p.grain(0.015)
