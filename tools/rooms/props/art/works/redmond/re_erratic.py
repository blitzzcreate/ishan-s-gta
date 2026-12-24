# The skin: rows of old tie plates, each with two ribs, spike holes and its own rust, overlapping like shingles; the glass: cloudy panes, blue turning to green, brighter at the foot where the lamps are.
from PIL import ImageDraw
PARTS, PX, SEED = {'skin': (4.8, 2.4), 'glass': (4.8, 2.4)}, 104, 5
def mix(a, b, t): a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b)]; return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def paint(p, part):
    r = p.r
    if part == 'glass':
        p.fade('#1b4f86', '#2c5f58', 90); p.fade('#1b5a96', '#1f7d56', 0, 0.55)
        for i in range(12): x = i * 0.4; p.rect(x, 0, x + 0.4, 2.4, r.choice(['#123f70', '#4a857c', '#23609a', '#1c6a52']), 0.28)
        for _ in range(60): x = r.uniform(0, 4.8); y = r.uniform(0, 2.2); p.line([(x, y), (x + r.uniform(-0.03, 0.03), y + r.uniform(0.3, 1.1))], r.uniform(0.01, 0.05), r.choice(['#7fa8a0', '#0c2c40', '#5a9a96']), much=0.22)
        for i in range(7): p.spray(r.uniform(0, 4.8), 0.05, r.uniform(0.4, 0.9), '#6fc0ea', 0.38)
        for i in range(13): p.line([(i * 0.4, 0), (i * 0.4, 2.4)], 0.012, '#12302e')
        p.grain(0.02); return
    # a weave: every plate 36 x 19 cm, most of them lying, some standing, here and there a hole one looks into the dark through
    p.fill('#150e0d'); col = ['#5e4a4c', '#544041', '#66514f', '#4b3937', '#5b4340', '#6c5856', '#51403d', '#604b4d', '#4a3732']; d = ImageDraw.Draw(p.im); box = lambda x0, y0, x1, y1, c: d.polygon([p.to(x0, y0), p.to(x1, y0), p.to(x1, y1), p.to(x0, y1)], fill=c)
    cx, cy, N, M = 4.8 / 27, 2.4 / 14, 27, 14; full, L = set(), []
    for j in range(M):
        for i in range(N):
            if (i, j) in full: continue
            lie = r.random() < (0.80 if (i // 5 + j // 4) % 2 else 0.58); opt = [(1, 0), (0, 1)] if lie else [(0, 1), (1, 0)]; got = None
            for a, b in opt:
                if (i + a, j + b) not in full and i + a <= N and j + b <= M: got = (a, b); break
            full.add((i, j))
            if not got or r.random() < 0.035: continue
            full.add((i + got[0], j + got[1])); L.append((i, j, got))
    r.shuffle(L); L.sort(key=lambda q: -q[1] - r.random() * 0.9)      # the lower ones lie on the upper ones
    for i, j, (a, b) in L:
        x, y = (i + (1 + a) / 2) * cx + r.uniform(-0.012, 0.012), (j + (1 + b) / 2) * cy + r.uniform(-0.010, 0.010); c = r.choice(col); w, h = 0.340 * r.uniform(0.95, 1.03) / 2, 0.160 * r.uniform(0.94, 1.06) / 2
        with p.turned(x, y, (90 if b else 0) + r.gauss(0, 2.0)):
            sx, sy = (-0.014, 0) if b else (0, -0.014); box(-w + sx, -h + sy, w + sx, h + sy, '#120b0a'); box(-w, -h, w, h, c)
            e = mix(c, '#a08c8c', 0.34); f = mix(c, '#1c1112', 0.45)
            if b: box(-w, -h, -w + 0.012, h, e); box(w - 0.016, -h, w, h, f)
            else: box(-w, -h, w, -h + 0.012, e); box(-w, h - 0.018, w, h, f)
            for q in (-0.064, 0.064): box(q - 0.010, -h, q + 0.010, h, mix(c, '#98817f', 0.26)); box(q + 0.010, -h, q + 0.018, h, mix(c, '#221516', 0.45))
            for _ in range(r.randint(1, 4)): u, v, m = r.uniform(-0.15, 0.15), r.uniform(-0.06, 0.06), r.uniform(0.012, 0.045); X, Y = p.to(u, v); R = m * p.size(); d.ellipse((X - R, Y - R * 0.6, X + R, Y + R * 0.6), fill=mix(c, r.choice(['#7c4a38', '#3f2b2b', '#8f767c']), 0.32))
            for sx in (-0.125, 0.125):
                for sy in (-0.052, 0.046): box(sx - 0.010, sy - 0.010, sx + 0.010, sy + 0.010, '#0d0807')
    p.grain(0.04)
