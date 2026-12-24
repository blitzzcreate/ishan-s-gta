# Forest Deity, the wood once round the trunk (x: 0 the back, half the middle of the face, in meters along a round of 0.60 m; y: up to 4.4 m): red brown where it was carved smooth, silver gray and green everywhere else, cracks along the grain
import math
SIZE, PX, SEED = (3.77, 4.4), 140, 4
def paint(p):
    R = p.r; W, H = SIZE; C = W / 2; FY = 2.14
    p.fill('#474b50'); p.fade('#3c4040', '#4d5156', 90)
    for i in range(1000):      # gray with fine grain; the folds are in the shape
        x = R.uniform(-0.1, W + 0.1); y0 = R.uniform(-0.3, 4.1); L = R.uniform(0.3, 1.3); w = R.uniform(-0.03, 0.03); p.line([(x + w * math.sin(k * 0.9 + i), y0 + L * k / 5) for k in range(6)], R.uniform(0.007, 0.018), R.choice(['#656a6f', '#70757a', '#464a4e', '#34383b', '#4a504c', '#5f6368', '#25282b']), soft=1, thin=1, much=R.uniform(0.25, 0.65))
    oval = lambda k: [(C + 0.53 * k * math.cos(t), FY + (0.80 if math.sin(t) > 0 else 0.74) * k * math.sin(t)) for t in (i * math.pi / 24 for i in range(48))]
    # the hair: red strands from the parting down both sides, paler and grayer the farther down
    for m in (1, -1):
        for i in range(11):
            pts = [(C + m * 0.03 * i, FY + 1.02 - 0.012 * i), (C + m * (0.22 + 0.030 * i), FY + 0.93), (C + m * (0.42 + 0.055 * i), FY + 0.62), (C + m * (0.54 + 0.075 * i), FY + 0.12), (C + m * (0.55 + 0.080 * i), FY - 0.42), (C + m * (0.50 + 0.090 * i), FY - 0.90), (C + m * (0.46 + 0.105 * i), FY - 1.32)]
            p.line(pts, 0.080, '#5a3d34', soft=1, much=0.62); p.line([(x + 0.012 * m, y) for x, y in pts], 0.020, '#7d5b4e', soft=1, thin=1, much=0.55); p.line([(x - 0.036 * m, y) for x, y in pts], 0.016, '#1d1310', soft=1, thin=1, much=0.75)
    with p.inside(oval(1.06)):
        p.rect(0, 0, W, H, '#64443c'); p.fade('#58403a', '#6f4e44', 90, much=0.6)
        for i in range(460): x = R.uniform(C - 0.6, C + 0.6); y0 = R.uniform(FY - 1.0, FY + 0.8); L = R.uniform(0.15, 0.9); p.line([(x + 0.006 * math.sin(k * 1.7 + i), y0 + L * k / 4) for k in range(5)], R.uniform(0.005, 0.014), R.choice(['#7b574b', '#8b685d', '#53352c', '#452a24', '#735147', '#927064', '#5d433b']), soft=1, thin=1, much=R.uniform(0.3, 0.7))
        for x, y, r in ((C, FY - 0.06, 0.11), (C - 0.30, FY - 0.14, 0.15), (C + 0.30, FY - 0.14, 0.15), (C, FY - 0.40, 0.13), (C, FY + 0.45, 0.22)): p.spray(x, y, r, '#8a6656', much=0.40)      # worn by hands and sun
        for x, y, r in ((C - 0.22, FY + 0.16, 0.11), (C + 0.22, FY + 0.16, 0.11), (C, FY - 0.21, 0.09), (C, FY - 0.72, 0.22), (C, FY + 0.80, 0.25)): p.spray(x, y, r, '#33201b', much=0.45)
        for i in range(70):      # cracks: they open and close along the grain
            x = R.uniform(C - 0.5, C + 0.5); y0 = R.uniform(FY - 0.75, FY + 0.6)
            if abs(abs(x - C) - 0.22) < 0.16 and FY - 0.75 < y0 < FY + 0.14: continue      # none across the eyes
            L = R.choice([0.12, 0.2, 0.3, 0.5]) * R.uniform(0.7, 1.3); p.line([(x + 0.004 * R.uniform(-1, 1), y0 + L * k / 4) for k in range(5)], R.uniform(0.006, 0.010), '#180d0a', soft=1, thin=1, much=0.85)
        D = '#1d110e'      # the carved lines: lids, lashes, lips
        for m in (1, -1):
            X = lambda a: C + m * a; lid = [(X(0.218 + 0.152 * t), FY + 0.030 - 0.020 * t - 0.066 * (1 - t * t)) for t in (k / 7 - 1 for k in range(15))]; p.line(lid, 0.018, D, soft=1, much=0.95); p.line([(x, y - 0.016) for x, y in lid[2:-2]], 0.010, '#a3806f', soft=1, much=0.45)
            p.line([(X(0.220 + 0.165 * t), FY + 0.128 - 0.040 * t * t) for t in (k / 6 - 1 for k in range(13))], (0.007, 0.012), '#2a1914', soft=1, much=0.7); p.oval(X(0.050), FY - 0.168, 0.026, 0.013, '#120a08', much=0.9)
            p.line([(X(0.12), FY - 0.19), (X(0.175), FY - 0.25), (X(0.215), FY - 0.31)], (0.006, 0.010), '#33201a', soft=1, much=0.5)
        p.line([(C + x, FY - 0.350 + 1.75 * x * x) for x in (k * 0.024 - 0.168 for k in range(15))], 0.015, '#150b09', soft=1, much=0.95)
    p.line(oval(1.08) + oval(1.08)[:1], 0.050, '#1a1614', soft=1, much=0.75)
    for i in range(30): x = R.uniform(0, W); y0 = R.uniform(-0.1, 3.6); L = R.uniform(0.3, 1.2); p.line([(x + 0.012 * math.sin(k + i), y0 + L * k / 5) for k in range(6)], R.uniform(0.008, 0.018), '#1c1c1a', soft=1, thin=1, much=0.6 if abs(x - C) > 0.6 else 0.15)
    for i in range(40): p.spray(R.uniform(0, W), R.uniform(0, 1.1), R.uniform(0.06, 0.20), R.choice(['#414b34', '#353f2c', '#515a41']), much=0.35)
    p.grain(0.06)
