# Layers of rock on a square column, unrolled: four faces of 0.8 m side by side. From below: pale steep triangles at the foot, two black wedges at eye height and above, a long quiet stretch of level layers in cream and gray, one field of steep splinters in the upper third, layers again up to the ceiling. Heights, tilts, widths and the grain come from our own dice.
from PIL import ImageDraw
PARTS, PX, SEED = {'column': (3.2, 7.45), 'ceiling': (3.3, 2.9)}, 110, 47
PALE, MID = ['#a9a5a4', '#b3aeaa', '#9d999a', '#b8b3ab'], ['#8b8590', '#7d7683', '#948c93', '#86828a']
E = [0, 0.8, 1.6, 2.4, 3.2]
def mix(a, b, t): a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c for c in (a, b)]; return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def paint(p, part):
    r, (W, H) = p.r, PARTS[part]; p.fill('#a5a19f'); d = ImageDraw.Draw(p.im); poly = lambda Q, c: d.polygon([p.to(*q) for q in Q], fill=mix(c, c, 0)); last = [None]
    def pick(dark=0.0, violet=0.0):
        k = r.random(); c = '#17151a' if k < dark else '#3a2550' if k < dark + violet else r.choice(MID if r.random() < 0.48 else PALE)
        return pick(dark, violet) if c == last[0] else last.__setitem__(0, c) or c
    def edge(y, w): h = [y + r.uniform(-w, w) for _ in range(4)]; return h + [h[0]]
    def layers(low, top, n, w, dark=0.0, violet=0.0):
        T = [0] + sorted(r.uniform(0.06, 0.94) for _ in range(n - 1)) + [1]; L = [low] + [(lambda l: l + [l[0]])([low[k] + (top[k] - low[k]) * t + r.uniform(-w, w) for k in range(4)]) for t in T[1:-1]] + [top]
        for a, b in zip(L, L[1:]):
            c = pick(dark, violet); [poly([(E[i], a[i]), (E[i + 1], a[i + 1]), (E[i + 1], max(a[i + 1], b[i + 1]) + 0.01), (E[i], max(a[i], b[i]) + 0.01)], c) for i in range(4)]
    if part == 'ceiling':      # (painted half as large as it is) long level bands that fan out from the column, edges straight
        a = -14.0
        for k in range(17):
            y = -1.0 + k * 0.30; w = r.choice([0.10, 0.16, 0.22, 0.30]); s0, s1 = r.uniform(-0.20, 0.20), r.uniform(-0.20, 0.20); poly([(-0.1, y + s0), (3.4, y + 0.55 + s1), (3.4, y + 0.55 + s1 + w * r.uniform(0.2, 1.5)), (-0.1, y + s0 + w)], pick(0.10, 0.14))
        for _ in range(420): x, y, l = r.uniform(0, 3.2), r.uniform(0, 2.9), r.uniform(0.05, 0.4); X, Y = p.to(x, y); c = p.im.getpixel((max(0, min(p.W - 1, int(X))), max(0, min(p.H - 1, int(Y))))); d.line([p.to(x, y), p.to(x + l, y + l * 0.157)], fill=mix(c, r.choice(['#e4e0da', '#4b4650']), r.uniform(0.15, 0.35)), width=r.choice([1, 2]))
        return
    y1, y2, y3, y4, y5 = edge(1.35, 0.16), edge(2.75, 0.10), edge(5.05, 0.12), edge(6.35, 0.16), edge(7.8, 0.02)
    layers(edge(-0.2, 0.05), y1, 3, 0.10)
    for i in range(4):      # the foot: tall pale triangles that lean against each other
        for _ in range(5): x = E[i] + r.uniform(0.0, 0.62); w = r.uniform(0.12, 0.34); t = E[i] + r.uniform(0.05, 0.75); poly([(max(E[i], x), 0), (min(E[i + 1], x + w), 0), (min(E[i + 1], max(E[i], t)), r.uniform(0.75, 1.3))], pick())
    layers(y1, y2, 6, 0.05); layers(y2, y3, 11, 0.045)
    for y, h, t in ((2.02, 0.17, 0.20), (2.38, 0.13, 0.26)):      # two black wedges, one above the other, thick at one corner, run out before the next
        for i in range(4): a, b = (E[i], E[i + 1]) if (i + (t > 0.22)) % 2 else (E[i + 1], E[i]); u = y + r.uniform(-0.12, 0.12); poly([(a, u), (a, u + h), (a + (b - a) * r.uniform(0.62, 1.0), u + t * r.choice([-0.4, 0.5]))], '#17151a')
    for i in range(4):      # the one field of steep splinters
        a, b, s = E[i], E[i + 1], r.uniform(0.16, 0.42) * (1 if i % 2 else -1); x = a - 0.6; q = [(a, y3[i]), (b, y3[i + 1]), (b, y4[i + 1]), (a, y4[i])]
        with p.inside(q):
            while x < b + 0.6: w = r.choice([0.06, 0.09, 0.13, 0.19]); p.shape([(x, 4.8), (x + w, 4.8), (x + w + s * r.uniform(0.8, 1.15), 6.7), (x + s, 6.7)], pick(0.22, 0.07)); x += w
    layers(y4, y5, 6, 0.07, 0.10, 0.06)
    # the grain: fine lines along the layers, specks, scuffs one can see from two meters
    d = ImageDraw.Draw(p.im); px = p.im.load()
    for _ in range(1500): i = r.randrange(4); x = E[i] + r.uniform(0, 0.75); y = r.uniform(0, H); l = r.uniform(0.05, 0.42); X, Y = p.to(x, y); c = px[max(0, min(p.W - 1, int(X))), max(0, min(p.H - 1, int(Y)))]; s = r.uniform(-0.06, 0.06); d.line([p.to(x, y), p.to(min(E[i + 1], x + l), y + s * l)], fill=mix(c, r.choice(['#e4e0da', '#4b4650', '#6b6570']), r.uniform(0.18, 0.42)), width=r.choice([1, 2, 3]))
    for _ in range(420): x, y = r.uniform(0, W), r.uniform(0, H); X, Y = p.to(x, y); c = px[max(0, min(p.W - 1, int(X))), max(0, min(p.H - 1, int(Y)))]; q = r.uniform(0.004, 0.013) * p.k; d.ellipse((X - q, Y - q, X + q, Y + q), fill=mix(c, r.choice(['#d9d5ce', '#3d3942']), 0.4))
    p.weather(0.30, '#7d7973')
