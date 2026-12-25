# 'stone': what lies over the grain of the pale gray granite: flecks of black mica and white quartz, and here and there a patch of short, fine, parallel strokes of the toothed chisel, another way each time (drawn 5/3 as large as it lies on the stone, so that the strokes stay sharp); 'split': the dark stone where it was broken: crystals, bruises, streaks of water; 'dark': the same stone rubbed smooth, dull; 'bloom': white azalea over dark leaves; 'green': the low green that covers the bed
import math
PARTS, PX, SEED = {'stone': (0.60, 0.60), 'split': (0.94, 0.28), 'dark': (0.15, 0.15), 'bloom': (0.22, 0.22), 'green': (0.33, 0.33)}, 380, 14
def paint(p, part):
    R = p.r; W, H = PARTS[part]
    if part == 'stone':
        p.fill('#dcdcda'); round_ = [(a * W, b * H) for a in (0, 1, -1) for b in (0, 1, -1)]      # (endless: whatever runs over an edge comes in again on the other side)
        for i in range(40):
            x, y, r, c = R.uniform(0, W), R.uniform(0, H), R.uniform(0.05, 0.12), R.choice(['#eeeeec', '#d6d6d3', '#dcdeda'])
            for a, b in round_:
                if -r < x + a < W + r and -r < y + b < H + r: p.spray(x + a, y + b, r, c, much=0.35)
        for i in range(2700): x, y, k = R.uniform(0, W), R.uniform(0, H), R.random(); r = R.uniform(0.0019, 0.0034); p.oval(x, y, r, r * R.uniform(0.6, 1), R.choice(['#4c4e4b', '#5f615d', '#70726d']) if k < 0.60 else '#ffffff', R.uniform(0, 180), much=R.uniform(0.5, 0.95))
        for i in R.sample(range(64), 46):      # the strokes, patch by patch
            x, y, l, a = (i % 8 + R.uniform(-0.2, 0.5)) * W / 8, (i // 8 + R.uniform(-0.2, 0.5)) * H / 8, R.uniform(0.050, 0.085), R.choice([0.35, 0.75, 0.9, 1.5, 2.3, 2.7]) + R.gauss(0, 0.16); c, s = math.cos(a), math.sin(a); g, m = R.uniform(0.0070, 0.0086), R.uniform(0.34, 0.66)
            for k in range(R.randint(6, 11)):
                u = k * g + R.uniform(-0.0008, 0.0008); o = R.uniform(-0.010, 0.010); q = [(x - s * u + c * (o + t), y + c * u + s * (o + t)) for t in (0, l * R.uniform(0.6, 1))]
                for e, f in round_:
                    w = [(X + e, Y + f) for X, Y in q]
                    if max(w[0][0], w[1][0]) < -0.01 or min(w[0][0], w[1][0]) > W + 0.01 or max(w[0][1], w[1][1]) < -0.01 or min(w[0][1], w[1][1]) > H + 0.01: continue
                    p.line([(X - s * 0.0034, Y + c * 0.0034) for X, Y in w], 0.0040, '#f8f8f6', thin=1, much=1.25 * m); p.line(w, 0.0027, '#6a6c68', thin=1, much=m)      # (a light one beside each dark one: from afar a patch is as bright as what is round it)
    elif part == 'split':      # as wide as the block is long, so that nothing in it comes twice
        p.fill('#383d3a')
        for i in range(170): p.spray(R.uniform(0, W), R.uniform(0, H), R.uniform(0.014, 0.05), R.choice(['#4a504c', '#2b2f2e', '#575d57', '#333936']), much=0.55)
        for i in range(100): x, y = R.uniform(0, W), R.uniform(0, H); p.line([(x, y), (x + R.uniform(-0.04, 0.04), y + R.uniform(-0.025, 0.025))], R.uniform(0.003, 0.007), R.choice(['#7c7f77', '#686c65', '#262a29']), thin=1, much=0.5)
        for i in range(1300): x, y = R.uniform(0, W), R.uniform(0, H); r = R.uniform(0.0014, 0.0030); p.oval(x, y, r, r * 0.8, R.choice(['#8d9088', '#a4a69d', '#222625', '#737770']), much=R.uniform(0.3, 0.7))
        for i in range(17): x = R.uniform(0, W); p.line([(x, H), (x + R.uniform(-0.005, 0.005), H - R.uniform(0.07, 0.24))], R.uniform(0.003, 0.007), '#1f2322', thin=1, much=0.5)
    elif part == 'dark':
        p.fill('#2b312e')
        for i in range(14): p.spray(R.uniform(0, W), R.uniform(0, H), R.uniform(0.03, 0.06), R.choice(['#323a36', '#262c2a']), much=0.5)
        for i in range(260): x, y = R.uniform(0, W), R.uniform(0, H); r = R.uniform(0.0012, 0.0024); p.oval(x, y, r, r, R.choice(['#454e4a', '#191d1c', '#565f5a', '#39413d']), much=0.7)
    elif part == 'green':      # periwinkle, leaf over leaf
        p.fill('#1b2c14')
        for i in range(420): p.leaf(R.uniform(0, W), R.uniform(0, H), R.uniform(0.026, 0.040), R.uniform(0.013, 0.018), R.uniform(0, 360), R.choice(['#2b4526', '#36552d', '#426638', '#243b20', '#4f7440']), vein='#5f8a4a' if i % 3 == 0 else None)
    else:
        p.fill('#24351c')
        for i in range(70): p.leaf(R.uniform(0, W), R.uniform(0, H), R.uniform(0.022, 0.036), 0.011, R.uniform(0, 360), R.choice(['#2f4a22', '#3c5c2a', '#1c2b16', '#4a6b33']))
        for i in range(19):
            x, y, r, a = R.uniform(0, W), R.uniform(0, H), R.uniform(0.014, 0.020), R.uniform(0, 72); c = R.choice(['#e9e8e1', '#dfdfd6', '#f3f2ec', '#d5d7cc'])
            for k in range(5): t = math.radians(a + 72 * k); p.oval(x + math.cos(t) * r * 0.62, y + math.sin(t) * r * 0.62, r * 0.62, r * 0.42, c, a + 72 * k)
            p.disk(x, y, r * 0.17, '#cdd2a8')
