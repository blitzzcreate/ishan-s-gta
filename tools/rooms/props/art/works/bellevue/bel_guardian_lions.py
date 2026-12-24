# The carved panels of the blocks: a frame, inside it clouds in scrolls; the front and the longer side beside each other
import math
PARTS, PX, SEED = {'panel': (2.34, 0.63), 'curl': (0.6, 0.6), 'mask': (1.12, 0.92)}, 170, 6
def curl(p):      # one curl of the mane from above: a scroll that winds in to a knob
    p.fill('#b9b6ad'); p.spray(0.3, 0.3, 0.34, '#cbc8c0', much=0.9); p.arc(0.3, 0.3, 0.292, 0, 360, 0.036, '#8f8c83')
    for k, (c, w, d) in enumerate((('#8a877d', 0.032, 0.0), ('#dbd8d0', 0.015, 0.021))): p.line([(0.3 + (0.045 + 0.235 * t / 36 + d * 0.6) * math.cos(t * 0.30), 0.3 + (0.045 + 0.235 * t / 36 + d * 0.6) * math.sin(t * 0.30)) for t in range(37)], (w * 0.7, w), c, soft=1, much=0.85)
    p.disk(0.3, 0.3, 0.060, '#7d7a71', much=0.8); p.disk(0.302, 0.306, 0.046, '#d6d3cb')
def mask(p):      # what the chisel drew on the face, seen from the front (twice its size): hairs of the brows, folds over the nose, nostrils, lips, whiskers, scrolls on the cheeks
    p.fill('#c3c0b8'); D, W, H = '#6f6c64', 1.12, 0.92; R = p.r
    for i in range(20): p.spray(R.uniform(0, W), R.uniform(0, H), R.uniform(0.05, 0.14), R.choice(['#cdcac2', '#b3b0a7', '#bab7ae']), much=0.4)
    for i in range(34): x = R.uniform(0.1, 1.02); y = R.uniform(0.3, 0.9); p.line([(x, y), (x + R.uniform(-0.008, 0.008), y - R.uniform(0.10, 0.30))], R.uniform(0.006, 0.016), R.choice(['#8f8c82', '#9a978d', '#cbc8c0']), soft=1, thin=1, much=0.45)      # where the rain runs
    X = lambda x: W / 2 + x * 2; Y = lambda y: (y - 0.54) * 2; L = lambda P, w=0.016, m=0.66: p.line([(X(a), Y(b)) for a, b in P], w, D, soft=1, thin=1, much=m)
    for s in (1, -1):
        p.oval(X(s * 0.092), Y(0.861), 0.082, 0.074, '#77746b'); p.oval(X(s * 0.092), Y(0.861), 0.064, 0.060, '#c4c1b8'); p.disk(X(s * 0.096), Y(0.858), 0.024, '#55524a')      # (the eyes, for those who see it from across the street; near by they are round)
        for i in range(9): t = i / 8; a, b = 0.030 + 0.150 * t, 0.905 + 0.034 * math.sin(t * 3.0); L([(s * a, b - 0.022), (s * (a + 0.012), b), (s * (a + 0.032), b + 0.018)], 0.014)
        L([(s * 0.028, 0.880), (s * 0.075, 0.900), (s * 0.125, 0.895), (s * 0.165, 0.860)], 0.018); L([(s * 0.040, 0.842), (s * 0.085, 0.822), (s * 0.130, 0.840)], 0.014)
        L([(s * 0.018, 0.862), (s * 0.030, 0.852), (s * 0.026, 0.838)], 0.012); L([(s * 0.014, 0.888), (s * 0.022, 0.900)], 0.012)
        p.oval(X(s * 0.031), Y(0.800), 0.022, 0.015, '#34312c', turn=s * 25, much=0.9); L([(s * 0.062, 0.815), (s * 0.072, 0.798), (s * 0.058, 0.785)], 0.014)
        L([(0, 0.772), (s * 0.030, 0.757), (s * 0.075, 0.742), (s * 0.110, 0.752)], 0.016); L([(s * 0.020, 0.662), (s * 0.060, 0.667), (s * 0.095, 0.680)], 0.012)
        for i in range(3):
            for j in range(3): p.disk(X(s * (0.052 + 0.018 * i)), Y(0.782 - 0.012 * j + 0.004 * i), 0.0055, D, much=0.8)
        L([(s * (0.165 + 0.035 * (1 - t / 14) * math.cos(t * 0.62)), 0.745 + 0.045 * (1 - t / 14) * math.sin(t * 0.62)) for t in range(14)], 0.014); L([(s * 0.150, 0.690), (s * 0.170, 0.672), (s * 0.180, 0.645)], 0.014)
        for i in range(3): L([(s * (0.008 + 0.014 * i), 0.640), (s * (0.010 + 0.018 * i), 0.615), (s * (0.004 + 0.010 * i), 0.585)], 0.012)
def paint(p, part):
    if part != 'panel': return {'curl': curl, 'mask': mask}[part](p)
    R = p.r; p.fill('#b9b6ad')
    for i in range(30): p.spray(R.uniform(0, 2.34), R.uniform(0, 0.63), R.uniform(0.08, 0.3), R.choice(['#c4c1b9', '#aca9a0', '#bebbb2', '#a3a096']), much=0.4)
    LO, HI = '#66635a', '#cfccc4'
    def cut(L, w=0.012, soft=1): p.line([(x + 0.004, y - 0.005) for x, y in L], w * 0.9, HI, soft=soft, much=0.8); p.line(L, w, LO, soft=soft, much=0.75)      # a groove: its upper edge in shadow, light caught below
    for x0, x1 in ((0.0, 0.971), (0.971, 2.34)):
        for d, w in ((0.055, 0.014), (0.095, 0.009)): cut([(x0 + d, d), (x1 - d, d), (x1 - d, 0.63 - d), (x0 + d, 0.63 - d), (x0 + d, d)], w, 0)
        n = 3 if x1 - x0 < 1 else 5; W = (x1 - x0 - 0.30) / n; X = lambda u: x0 + 0.15 + u * (x1 - x0 - 0.30); Y = 0.315      # a vine that runs in waves from end to end, a scroll in each bend, a leaf at each fork
        cut([(X(u), Y + 0.075 * math.sin(u * n * math.pi + math.pi / 2)) for u in (k / 40 for k in range(41))], 0.013)
        for i in range(n):
            c = X((i + 0.5) / n); s = 1 if i % 2 else -1; q = -s; cut([(c + q * (0.014 + 0.066 * t / 9) * math.cos(t * 0.85 + 1.2), Y + s * 0.045 + s * (0.014 + 0.066 * t / 9) * math.sin(t * 0.85 + 1.2)) for t in range(10)], 0.012)
            for d in (-1, 1): a = c + d * W * 0.42; b = Y - s * 0.055; cut([(a, b), (a + d * 0.030, b - s * 0.040), (a + d * 0.012, b - s * 0.075), (a - d * 0.018, b - s * 0.045), (a, b)], 0.008)
    for i in range(46): x = R.uniform(0, 2.34); y = R.uniform(0.35, 0.63); p.line([(x, y), (x + R.uniform(-0.01, 0.01), y - R.uniform(0.1, 0.45))], R.uniform(0.006, 0.022), R.choice(['#87847a', '#918e83', '#7f7d72']), soft=1, thin=1, much=0.4)      # where the rain runs down
    for i in range(26): p.spray(R.uniform(0, 2.34), R.uniform(-0.03, 0.07) ** 1.0 if i % 3 else R.uniform(0, 0.14), R.uniform(0.04, 0.11), R.choice(['#7b8268', '#878c74', '#6f775c']), much=0.32)      # a little green at the foot
    for x0, x1 in ((0.0, 0.971), (0.971, 2.34)): p.line([(x0, 0.005), (x1, 0.005)], 0.03, '#59604a', much=0.5); p.line([(x0, 0.626), (x1, 0.626)], 0.022, '#7b786e', much=0.6)
