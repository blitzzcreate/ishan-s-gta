# The Moon as a school globe of paper: twelve strips glued side by side, their seams a little open, cream gone yellow, ochre stains that, looked at for long, make a hare in full leap; craters as small sickles of shadow. Round it, on a slant, runs one sentence of our own, painted with a thin brush.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
W, H = 1.634, 0.817; SIZE, PX = (W, H), 270
WORDS = 'nobody up here but the dust and the quiet'
bowl = [(.38, .46), (.21, .62), (.02, .42), (.04, .12), (.20, 0), (.38, .15)]; bump = [(0, .42), (.19, .62), (.38, .44), (.35, .11), (.16, 0), (0, .11)]
GLYPH = dict(n=(.40, [[(0, .60), (.01, 0)], [(0, .40), (.18, .62), (.36, .50), (.38, 0)]]), o=(.42, [[(.20, .62), (.02, .44), (.03, .14), (.20, 0), (.39, .16), (.38, .46), (.20, .62)]]), b=(.40, [[(0, 1.02), (0, .02)], bump]), d=(.42, [[(.39, 1.02), (.38, 0)], bowl]), y=(.42, [[(0, .60), (.20, .06)], [(.41, .62), (.20, .06), (.05, -.33)]]), u=(.40, [[(0, .60), (.02, .15), (.18, 0), (.36, .15)], [(.37, .62), (.38, 0)]]), p=(.40, [[(0, .60), (.01, -.36)], bump]), h=(.40, [[(0, 1.02), (0, 0)], [(0, .40), (.19, .60), (.36, .48), (.37, 0)]]),
             e=(.39, [[(.03, .32), (.36, .37), (.30, .58), (.14, .62), (.01, .40), (.05, .11), (.20, 0), (.38, .10)]]), r=(.30, [[(0, .60), (0, 0)], [(0, .38), (.12, .56), (.29, .60)]]), t=(.32, [[(.12, .92), (.11, .12), (.21, 0), (.32, .06)], [(-.02, .61), (.28, .63)]]), s=(.34, [[(.32, .54), (.16, .62), (.03, .50), (.16, .34), (.32, .19), (.19, 0), (.01, .07)]]), a=(.40, [[(.38, .60), (.38, 0)], bowl]), q=(.44, [[(.38, .60), (.38, -.36), (.48, -.25)], bowl]), i=(.12, [[(.05, .60), (.05, 0)], [(.045, .84), (.055, .86)]]))
def paint(p):
    q = B.Pad(W, H, PX * p.SS, seed=17); r = q.r; X, Y = q.grid(); lat = lambda y: max(0.25, math.cos((y / H - 0.5) * math.pi)); q.fill('#d9cda6'); q.cloudy(['#cfc198', '#e2d8b6', '#d6c99e', '#e9e0c4', '#c9b98c'], 0.16, 1, 0.22, much=0.9)
    for k in range(12): t = 0.5 + 0.5 * math.sin(k * 2.7); q.wash(((X > W * k / 12) & (X <= W * (k + 1) / 12)).astype('f4'), '#c4b488' if k % 2 else '#eee6cc', 0.10 + 0.10 * t)      # every strip of paper a little other
    # the stains: a hare that leaps, stretched along the equator, and some that are nothing
    hare = [[(0.86, 0.505), (0.80, 0.540), (0.71, 0.545), (0.62, 0.520), (0.56, 0.470), (0.57, 0.430), (0.66, 0.425), (0.76, 0.440), (0.85, 0.455)], [(0.85, 0.530), (0.90, 0.560), (0.95, 0.545), (0.965, 0.515), (0.93, 0.490), (0.87, 0.480)], [(0.895, 0.555), (0.86, 0.610), (0.80, 0.650), (0.775, 0.645), (0.82, 0.595), (0.865, 0.545)], [(0.905, 0.560), (0.885, 0.625), (0.845, 0.680), (0.825, 0.675), (0.855, 0.610), (0.885, 0.555)], [(0.60, 0.440), (0.52, 0.415), (0.45, 0.365), (0.46, 0.345), (0.54, 0.380), (0.63, 0.420)], [(0.84, 0.460), (0.91, 0.415), (0.98, 0.395), (0.985, 0.375), (0.91, 0.385), (0.82, 0.430)], [(0.565, 0.490), (0.535, 0.505), (0.525, 0.480), (0.55, 0.462)]]
    for P in hare: q.mottle(P, ['#b99a5a', '#c8ad70', '#a98a4c', '#cdb67e'], 0.05, much=0.62); q.line(B.curve(P, 8, True), 0.0045, '#a8884a', soft=0, much=0.35)
    for x, y, a, b in ((0.16, 0.56, 0.10, 0.045), (0.27, 0.30, 0.07, 0.05), (1.22, 0.60, 0.09, 0.05), (1.40, 0.36, 0.11, 0.045), (1.12, 0.24, 0.06, 0.03), (0.38, 0.66, 0.05, 0.03)): q.mottle([(x + a * (1 + 0.25 * math.sin(3 * t + x * 9)) * math.cos(t), y + b * (1 + 0.25 * math.cos(2 * t + y * 9)) * math.sin(t)) for t in (i / 14 * 2 * math.pi for i in range(14))], ['#c2a566', '#cfb980', '#b8995a'], 0.05, much=0.45)
    for _ in range(150):      # craters: a sickle of shadow, a sickle of light
        x, y = r.uniform(0.03, W - 0.03), r.uniform(0.07, H - 0.07); s = r.choice([0.005, 0.007, 0.009, 0.013, 0.020]) * r.uniform(0.8, 1.2); z = 1 / lat(y); arc = lambda a0, a1, k: [(x + s * k * z * math.cos(math.radians(a)), y + s * k * math.sin(math.radians(a))) for a in range(a0, a1, 18)]
        q.shape(B.ring(x, y, s * z, s), '#cdbd90', much=0.55); q.shape(arc(60, 260, 1.0) + arc(60, 260, 0.62)[::-1], '#8f7c4e', much=0.8); q.line(arc(240, 420, 1.02), max(0.0016, s * 0.18), '#fbf5e2', soft=0, much=0.85)
    for x, y, s in ((0.33, 0.47, 0.055), (1.48, 0.55, 0.045), (1.02, 0.66, 0.05)):      # dust thrown out, in short dabs
        for k in range(30): a = r.uniform(0, 6.283); l = s * r.uniform(0.4, 1.3); q.dab(x + l * math.cos(a) / lat(y), y + l * math.sin(a), math.degrees(a), r.uniform(0.008, 0.022), 0.0035, '#f6f0dc', much=0.65, dry=0.3)
    for k in range(12): x = W * k / 12; P = [(x + 0.0016 * math.sin(i * 1.3 + k), H * i / 24) for i in range(25)]; q.line(P, 0.0030, '#8d7c52', soft=0, much=0.55); q.line([(a + 0.0030, b) for a, b in P], 0.0024, '#f7f1de', soft=0, much=0.6)      # the seams
    for _ in range(26): x, y = r.uniform(0.02, W - 0.1), r.uniform(0.12, H - 0.12); l = r.uniform(0.03, 0.12); a = r.uniform(0, 3.14); q.line([(x, y), (x + l * 0.5 * math.cos(a) + 0.004, y + l * 0.5 * math.sin(a)), (x + l * math.cos(a), y + l * math.sin(a))], 0.0016, '#9b8a60', much=0.4)      # creases
    # the sentence, once round on a slant
    h = 0.0560; x = 0.055; line = lambda x: (H * 0.5 + 0.085 * math.sin(2 * math.pi * (x / W) - 2.2), math.degrees(math.atan(0.085 * 2 * math.pi / W * math.cos(2 * math.pi * (x / W) - 2.2)))); total = sum((0.30 if c == ' ' else GLYPH[c][0] + 0.17) for c in WORDS); f = (W - 0.150) / (total * h)
    for c in WORDS:
        if c == ' ': x += 0.30 * h * f; continue
        w, S_ = GLYPH[c]; y, a = line(x + w * h / 2)
        with q.turned(x, y - 0.012 + r.gauss(0, 0.0012), a + r.gauss(0, 1.6), h * r.uniform(0.95, 1.06)):
            for P in S_: P = [(u * min(f, 1.25) + r.gauss(0, 0.008), v + r.gauss(0, 0.008)) for u, v in P]; q.ribbon([(u + 0.018, v - 0.02) for u, v in P], 0.10, '#f3ead0', much=0.35, streak=0); q.ribbon(P, [0.135, 0.105, 0.085] if len(P) > 2 else [0.13, 0.095], r.choice(['#8f4f16', '#a05c1c', '#96551a']), c2='#b8752c', streak=0.16, dry=0.12, cell=0.05, hair=0.5, ends='round', much=0.95)
        x += (w + 0.17) * h * f
    q.tone(q.field(0.006, 9, 1), 0.020); p.im = B.Image.fromarray((255 * (np.clip(q.a, 0, 255) / 255) ** 1.22).astype('u1')).resize((p.W, p.H))
