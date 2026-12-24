# What weather has left on the old rail bridge: the paint of a riveted girder (dull cold gray, rain drawn down from the upper flange, rust below the rails, the lower third dark and greenish), concrete cast between upright boards, and ivy, leaf over leaf. All by our own dice.
from PIL import ImageDraw, ImageFilter, Image
import math
LIFE = {'steel': (5.456, 2.30), 'wall': (5.0, 5.0), 'ivy': (3.0, 3.0)}; SMALL = {'steel': 1.0, 'wall': 0.62, 'ivy': 0.92}      # (how large each is in life, and how much smaller it is painted: the sheet of a town is full)
PARTS, PX, SEED = {k: (round(w * SMALL[k], 3), round(h * SMALL[k], 3)) for k, (w, h) in LIFE.items()}, 100, 31
def mix(a, b, t): a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c for c in (a, b)]; return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def soft(p, much, f, c):      # f draws in white on black; what it draws is laid on in color c, blurred, so many hundredths strong
    m = Image.new('L', (p.W, p.H), 0); blur = f(ImageDraw.Draw(m)); p.lay(m.filter(ImageFilter.GaussianBlur((blur or 0.02) * p.size())), c, much)
def clouds(p, W, H, c, much, big, n):      # large soft patches, lighter and darker, so that no surface is of one color
    def f(d):
        for _ in range(n): x, y = p.to(p.r.uniform(0, W), p.r.uniform(0, H)); a = big * p.size() * p.r.uniform(0.4, 1.2); b = a * p.r.uniform(0.3, 0.9); d.ellipse((x - a, y - b, x + a, y + b), fill=p.r.randrange(90, 255))
        return big * 0.45
    soft(p, much, f, c)
def runs(p, W, c, much, n, top, long, wide, blur=0.006):      # what the rain draws down from an edge: thin, uneven, fading
    def f(d):
        for _ in range(n):
            x = p.r.uniform(0, W); l = long * p.r.uniform(0.15, 1.0) ** 1.5; w = wide * p.r.uniform(0.3, 1.0); y = top; k = 14
            for i in range(k): X, Y = p.to(x, y); Y1 = p.to(x, y - l / k)[1]; v = int(230 * (1 - i / k) ** 1.3 * p.r.uniform(0.75, 1)); q = max(1, w * p.size() / 2 * (1 - 0.6 * i / k)); d.rectangle((X - q, Y, X + q, Y1), fill=v); y -= l / k
        return blur
    soft(p, much, f, c)
def foot(p, high, power, step):      # darkness that rises from below
    return lambda d: [d.rectangle((0, p.to(0, i * step)[1], p.W, p.to(0, (i - 1.3) * step)[1]), fill=int(255 * max(0, 1 - i * step / high) ** power)) for i in range(1, int(high / step) + 1)] and 0.05
def paint(p, part):
    r, (W, H) = p.r, LIFE[part]
    with p.turned(0, 0, 0, SMALL[part]):
        if part == 'steel':
            p.fill('#7d8486'); clouds(p, W, H, '#8f9697', 0.45, 0.60, 40); clouds(p, W, H, '#646b6d', 0.45, 0.45, 40); soft(p, 0.92, foot(p, 1.05, 0.6, 0.04), '#3a433c'); soft(p, 0.50, foot(p, 0.70, 0.6, 0.04), '#2f3d2c')
            runs(p, W, '#4a5153', 0.65, 130, 2.12, 1.4, 0.026); runs(p, W, '#aeb4b4', 0.40, 50, 2.12, 1.0, 0.014)
            for y, n in ((1.76, 34), (0.92, 40), (0.34, 22)): runs(p, W, '#5c3018', 0.92, n, y, 0.75, 0.024)      # rust that the rails let run down
            for _ in range(150): x, y = r.uniform(0, W), r.choice([r.uniform(0.02, 0.3), r.uniform(0, H), H - abs(r.gauss(0, 0.2))]); q = r.uniform(0.004, 0.011); p.oval(x, y, q * r.uniform(0.7, 2.2), q, r.choice(['#6a4128', '#7b5136', '#54382a']), r.uniform(0, 180), much=r.uniform(0.35, 0.85))      # rust where the paint has let go
            # the angles along both flanges and beside the stiffeners (1.364 m from one to the next: re_bridge_gate.js), and their rivets
            for y0, y1, c in ((2.09, 2.25, '#91989a'), (0.055, 0.21, '#545b57')): p.rect(0, y0, W, y1, c, much=0.45); p.line([(0, y0), (W, y0)], 0.012, '#3f4546', much=0.8); p.line([(0, y1), (W, y1)], 0.008, '#b3b9b8' if y0 > 1 else '#7b827c', much=0.6)
            for i in range(4): x = 0.682 + 1.364 * i; p.rect(x - 0.085, 0.21, x + 0.085, 2.09, '#8d9496', much=0.30); [p.line([(x + d, 0.21), (x + d, 2.09)], 0.009, '#4b5253', much=0.7) for d in (-0.085, 0.085)]
            def rivet(x, y): p.disk(x + 0.004, y - 0.005, 0.0165, '#43494a', much=0.85); p.disk(x - 0.001, y + 0.002, 0.0135, '#a4abab'); p.disk(x - 0.004, y + 0.006, 0.006, '#c3c9c8')
            for y in (2.135, 2.20, 0.10, 0.165): [rivet(0.055 + 0.1091 * i + (0.0545 if y in (2.20, 0.10) else 0), y) for i in range(50)]
            for i in range(4): [rivet(0.682 + 1.364 * i + d, 0.30 + 0.142 * j) for d in (-0.055, 0.055) for j in range(13)]
            p.grain(0.018)
        elif part == 'wall':
            p.fill('#8a8881'); d = ImageDraw.Draw(p.im); x = 0
            while x < W:      # boards on end, each with a tone of its own and a fin of mortar between
                w = r.uniform(0.11, 0.16); t = r.uniform(-0.16, 0.16); c = mix('#8a8881', '#a9a79f' if t > 0 else '#696862', abs(t) * 3.4); a, b = p.to(x, 0), p.to(x + w, H); d.rectangle((a[0], b[1], b[0], a[1]), fill=c); d.line([p.to(x, 0), p.to(x, H)], fill=mix(c, '#4f4e4a', 0.6), width=3); x += w
            clouds(p, W, H, '#a8a69d', 0.42, 0.55, 40); clouds(p, W, H, '#5f5e59', 0.50, 0.45, 55)
            for y in (1.22, 2.44, 3.66, 4.88): p.line([(0, y), (W, y)], 0.014, '#55544f', much=0.8); [p.disk(x, y + dy, 0.019, '#44433f') for x in (0.4, 1.3, 2.2, 3.1, 4.0, 4.8) for dy in (-0.45, 0.45)]      # where one lift of concrete lies on the next; the holes of the ties
            runs(p, W, '#3f3e3a', 0.74, 170, 4.98, 4.2, 0.06, 0.012); runs(p, W, '#bcbab0', 0.45, 45, 4.6, 2.4, 0.035, 0.01); runs(p, W, '#4d4a3e', 0.50, 70, 2.6, 2.0, 0.035, 0.012); runs(p, W, '#6d4c34', 0.32, 10, 4.5, 1.6, 0.03, 0.01); soft(p, 0.66, foot(p, 0.8, 1.4, 0.03), '#3f4231'); p.grain(0.07)      # (green and wet at the foot)
        else:      # ivy: shade first, then leaf over leaf, the upper ones lighter; in places a shoot of young light leaves, a dry one here and there
            p.fill('#0b110b'); d = ImageDraw.Draw(p.im); B = [(r.uniform(0, W), r.uniform(0, H), r.uniform(0.25, 0.6), r.choice([-1, 1])) for _ in range(16)]
            def leaf(x, y, l, a, c):
                P = [(0, -0.06), (0.20, -0.16), (0.52, -0.04), (0.34, 0.16), (0.30, 0.42), (0.10, 0.55), (0, 1.0), (-0.10, 0.55), (-0.30, 0.42), (-0.34, 0.16), (-0.52, -0.04), (-0.20, -0.16)]; co, si = math.cos(a), math.sin(a); q = lambda u, v: p.to(x + (u * co - v * si) * l, y + (u * si + v * co) * l)
                d.polygon([q(u + 0.06, v - 0.06) for u, v in P], fill=(7, 11, 7)); d.polygon([q(*e) for e in P], fill=c); v = mix(c, '#a9b98e', 0.32)
                for t in ((0, 0.92), (0.40, 0.0), (-0.40, 0.0), (0.24, 0.34), (-0.24, 0.34)): d.line([q(0, 0), q(*t)], fill=v, width=2)
            for k in range(3400):
                x, y, l, a = r.uniform(0, W), r.uniform(0, H), r.uniform(0.055, 0.11), r.gauss(math.pi, 0.75); near = sum(s * max(0, 1 - math.hypot((x - u + W / 2) % W - W / 2, (y - v + H / 2) % H - H / 2) / q) for u, v, q, s in B); t = min(1, max(0, k / 3400 * r.uniform(0.45, 1.15) + 0.45 * near)); c = mix(r.choice(['#132116', '#172618', '#121e15']), r.choice(['#2b4524', '#36552a', '#254028', '#4a6234', '#2f4d33', '#3f5c2d']), t)
                if k > 2600 and r.random() < 0.012: c = r.choice([(116, 92, 52), (98, 74, 44), (120, 118, 60)])
                for dx in (-W, 0, W):      # (what sticks out on one side comes in on the other: it is laid side by side)
                    for dy in (-H, 0, H):
                        if -0.15 < x + dx < W + 0.15 and -0.15 < y + dy < H + 0.15: leaf(x + dx, y + dy, l, a, c)
            p.grain(0.04)
