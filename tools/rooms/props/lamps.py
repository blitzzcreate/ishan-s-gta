# lamps.py [name ...]: lamps, modelled here. What hangs has its origin at the ceiling; meta.json "light": where the light comes from, for K.lamp
from plib import *
from fittings import plate, screw
WARM = '#ffd9a8'
def brass(p): return p.mat('brass', slot='metal')
def black(p): return p.mat('steel_black', slot='metal')
def rot(p, objs, **k): [p.move(o, **k) for o in (objs if isinstance(objs, (list, tuple)) else [objs])]; return objs
def canopy(p, m, r=0.06, h=0.022): return p.lathe('can', [[0, 0], [r, 0], [r, -0.004], [r * 0.93, -h * 0.7], [r * 0.8, -h], [0.012, -h], [0.010, -h - 0.012], [0, -h - 0.012]], m, n=32)
def cord(p, z0, z1, m=None, r=0.0032, x=0, y=0): return p.pipe('cord', [(x, y, z0), (x, y, z1)], r, m or p.paint('#141414', 0.7), 6, res=1)

def bulb(p, z, up=1, s=1.0, x=0, y=0, on=9, clear=True, n=16):      # a filament bulb, its cap at z, hanging down (up=-1) or standing
    q = lambda P_: [[r * s, z + up * h * s] for r, h in P_]; L = [p.lathe('cap', q([[0, 0], [0.013, 0], [0.0135, 0.006], [0.0130, 0.024], [0.0145, 0.028]]), p.paint('#a58a55', 0.35, 1.0), at=(x, y, 0), n=12)]
    prof = q([[0.0135, 0.027], [0.0150, 0.038], [0.0235, 0.056], [0.0300, 0.078], [0.0290, 0.097], [0.0200, 0.113], [0.0075, 0.1195], [0, 0.1205]])
    if clear:
        L.append(p.lathe('glass', prof, p.glass('#ffe9c8'), at=(x, y, 0), n=n)); g = p.glow('#ffb25e', on * 2.2)
        for i in range(4): a = (i * 90 + 20) * D2R; c, d = math.cos(a), math.sin(a); L.append(p.pipe('fil', [(x + c * 0.004 * s, y + d * 0.004 * s, z + up * 0.044 * s), (x + c * 0.0105 * s, y + d * 0.0105 * s, z + up * 0.094 * s)], 0.0009 * s, g, 4, res=1))
        L.append(p.pipe('stem', [(x, y, z + up * 0.026 * s), (x, y, z + up * 0.05 * s)], 0.003 * s, p.glass('#ffffff'), 6, res=1))
    else: L.append(p.lathe('glass', prof, p.glow(WARM, on), at=(x, y, 0), n=n))
    return L

def globe(p, r, z, m, x=0, y=0, n=36, rings=16, neck=0.0): return p.lathe('globe', [[max(neck if i == rings else 0, r * math.sin(math.pi * i / rings)), z - r * math.cos(math.pi * i / rings)] for i in range(rings + 1)], m, at=(x, y, 0), n=n, angle=180)
def opal(p, on=2.4, tint='#ffe0b8'): return p.glow(tint, on)

def shade(p, prof, m, inner, n=48, t=0.0012, at=(0, 0, 0)):      # a shade with a thickness: outside m, inside another color
    a = p.lathe('sh', prof, m, at=at, n=n); b = p.lathe('shi', [[max(0, r - t), z - (t if i == len(prof) - 1 else 0)] for i, (r, z) in enumerate(prof)], inner, at=at, n=n); b.data.flip_normals(); r, z = prof[0]; e = p.lathe('lip', [[r - t, z], [r, z]], m, at=at, n=n); return [a, b, e]

def pendant_globe(n):
    p = P(n); b = brass(p); canopy(p, b); p.pipe('rod', [(0, 0, -0.03), (0, 0, -0.60)], 0.005, b, 10, res=1); p.lathe('cup', [[0, -0.585], [0.008, -0.588], [0.012, -0.60], [0.042, -0.606], [0.046, -0.612], [0.046, -0.628], [0.043, -0.630]], b, n=32); globe(p, 0.14, -0.750, opal(p), neck=0.043); p.save('opal glass globe 0.28 on a brass rod, 0.89 m long', solid=None, at='ceiling', light=[0, 0, -0.75], view=(-30, -6))
def pendant_globe_small(n):
    p = P(n); b = black(p); canopy(p, b, 0.05); cord(p, -0.03, -0.70); p.lathe('cup', [[0, -0.69], [0.010, -0.692], [0.022, -0.700], [0.034, -0.712], [0.034, -0.728]], b, n=28); globe(p, 0.085, -0.802, opal(p), neck=0.031, n=30, rings=14); p.save('opal glass globe 0.17 on a black cord, 0.89 m long', solid=None, at='ceiling', light=[0, 0, -0.8], view=(-30, -6))
def pendant_cone(n):
    p = P(n); m, w = p.paint('#20332c', 0.28, slot='lamp', coat=0.4), p.paint('#efece4', 0.4); canopy(p, black(p), 0.05); cord(p, -0.03, -0.66); p.lathe('neck', [[0, -0.655], [0.012, -0.657], [0.022, -0.665], [0.026, -0.69], [0.026, -0.728], [0.030, -0.732]], brass(p), n=28); shade(p, [[0.170, -0.900], [0.1705, -0.896], [0.160, -0.868], [0.110, -0.795], [0.060, -0.745], [0.031, -0.732], [0.026, -0.730]], m, w); bulb(p, -0.735, -1, 0.95, clear=False, on=7); p.save('enamelled metal shade 0.34, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.86], view=(-30, -10))
def pendant_dome(n):
    p = P(n); m, w = p.paint('#1c1c1d', 0.42, slot='lamp'), p.paint('#d9b36a', 0.3, 0.9); canopy(p, black(p), 0.06); cord(p, -0.03, -0.62, r=0.004); p.lathe('neck', [[0, -0.61], [0.016, -0.612], [0.030, -0.622], [0.034, -0.655], [0.040, -0.662]], m, n=28); R = 0.245; shade(p, [[R, -0.900]] + [[R * math.cos(a), -0.898 + R * math.sin(a) * 0.985] for a in [i / 12 * (math.pi / 2 - 0.16) for i in range(13)]], m, w, n=56); bulb(p, -0.67, -1, 1.1, clear=False, on=7); p.save('large metal dome 0.49, gold inside, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.84], view=(-30, -12))
def pendant_brass(n):
    p = P(n); b = brass(p); w = p.paint('#f1e4c4', 0.35, 0.0); canopy(p, b, 0.05); cord(p, -0.03, -0.72); p.lathe('neck', [[0, -0.71], [0.010, -0.712], [0.017, -0.72], [0.018, -0.765], [0.022, -0.77]], b, n=24); shade(p, [[0.078, -0.900], [0.0785, -0.897], [0.074, -0.862], [0.058, -0.815], [0.036, -0.782], [0.022, -0.770], [0.018, -0.768]], b, w, n=40); bulb(p, -0.772, -1, 0.72, clear=False, on=7); p.save('small brass shade 0.16, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.86], view=(-30, -10))
def pendant_bulb(n):
    p = P(n); b = brass(p); canopy(p, black(p), 0.045); cord(p, -0.03, -0.70, p.paint('#5b4630', 0.85)); p.lathe('sock', [[0, -0.695], [0.008, -0.697], [0.017, -0.705], [0.019, -0.725], [0.019, -0.762], [0.021, -0.764], [0.021, -0.772], [0.015, -0.774]], b, n=24); bulb(p, -0.755, -1, 1.15, on=9, n=24); p.save('bare filament bulb on a cord, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.84], view=(-30, -6))
def pendant_linen(n):
    p = P(n); c, b = p.mat('linen', sort='shade', tint='#f3ecdd', slot='lamp'), black(p); canopy(p, b); cord(p, -0.03, -0.62); R, z0, z1 = 0.25, -0.90, -0.62; o = p.lathe('sh', [[R, z0], [R, z1]], c, n=64); i = p.lathe('shi', [[R - 0.0015, z0], [R - 0.0015, z1]], p.glow('#ffdcae', 1.5), n=64); i.data.flip_normals()
    for z in (z0, z1): p.lathe('hem', [[R - 0.0025, z - 0.004], [R + 0.0012, z - 0.004], [R + 0.0012, z + 0.004], [R - 0.0025, z + 0.004]], c, n=64)
    p.lathe('dif', [[0, z0 + 0.012], [R - 0.003, z0 + 0.012]], p.glow('#ffe3bd', 2.6), n=56); [p.pipe('sp', [(0, 0, -0.64), ((R - 0.003) * math.cos(a), (R - 0.003) * math.sin(a), z1 - 0.004)], 0.002, b, 5, res=1) for a in (0.3, 2.4, 4.5)]; p.lathe('hub', [[0, -0.61], [0.014, -0.612], [0.014, -0.65], [0, -0.652]], b, n=14); p.save('linen drum shade 0.5, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.9], view=(-30, -10))
def pendant_paper(n):      # a round paper lamp on its spiral of wire
    p = P(n); canopy(p, p.paint('#efece6', 0.5), 0.045); cord(p, -0.03, -0.50, p.paint('#e9e6df', 0.6)); R, zc = 0.225, -0.72; N, S = 22, 48; V, F = [], []
    for j in range(N * 2 + 1):
        t = 0.10 + (math.pi - 0.20) * j / (N * 2); r = R * math.sin(t) * (1.0 if j % 2 == 0 else 0.982); z = zc + R * 0.93 * math.cos(t)
        for i in range(S): a = i / S * 2 * math.pi; k = 1 + 0.004 * math.sin(a * 5 + j * 1.3); V.append((r * k * math.cos(a), r * k * math.sin(a), z))
    for j in range(N * 2):
        for i in range(S): F.append((j * S + i, (j + 1) * S + i, (j + 1) * S + (i + 1) % S, j * S + (i + 1) % S))
    m = p.mat('paper_washi', slot='lamp'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, 0.72, 0.42, 1); b.inputs['Emission Strength'].default_value = 1.6; w = json.loads(m['room']); w['glow'] = 1.6; w['glowcolor'] = '#ffdcae'; m['room'] = json.dumps(w); o = p.add('paper', V, F, m, uv=False); p.smooth(o, 180); p.wrap(o); p.pipe('ring', [(0.024 * math.cos(a), 0.024 * math.sin(a), zc + R * 0.925) for a in [i / 12 * 2 * math.pi for i in range(12)]], 0.002, black(p), 5, cyclic=True, res=1); p.pipe('br', [(-0.024, 0, zc + R * 0.925), (0, 0, -0.50), (0.024, 0, zc + R * 0.925)], 0.0015, black(p), 5, res=1); p.save('round paper lamp 0.45, 0.93 m long', solid=None, at='ceiling', light=[0, 0, zc], view=(-30, -8))
def pendant_linear(n):
    p = P(n); b = black(p); [canopy(p, b, 0.035, 0.018) and p.pipe('w', [(x, 0, -0.02), (x, 0, -0.88)], 0.0009, p.paint('#3a3a3a', 0.4, 0.8), 5, res=1) for x in (0,)]; [p.move(p.lathe('c', [[0, 0], [0.03, 0], [0.03, -0.016], [0, -0.018]], b, n=20), x=x) for x in (-0.5, 0.5)]; [p.pipe('w', [(x, 0, -0.016), (x, 0, -0.875)], 0.0010, p.paint('#3a3a3a', 0.4, 0.8), 5, res=1) for x in (-0.5, 0.5)]; p.box('bar', -0.6, -0.017, -0.905, 0.6, 0.017, -0.875, b, 0.0015, 1); p.box('l', -0.597, -0.013, -0.9075, 0.597, 0.013, -0.9045, p.glow('#ffe6c6', 8)); p.save('thin bar of light 1.2 m, 0.9 m below the ceiling', solid=None, at='ceiling', light=[0, 0, -0.91], view=(-30, -8))
def pendant_rattan(n):      # a woven bell: strands of cane, crossing
    p = P(n); m = p.mat('wood_ash', tint='#c39a63', slot='lamp'); canopy(p, black(p), 0.05); cord(p, -0.03, -0.60); prof = lambda t: (0.045 + 0.215 * math.sin(min(1, t * 1.02) * math.pi * 0.5) ** 0.8, -0.60 - 0.30 * t); N = 26
    for k in range(N):
        for s in (-1, 1):
            pts = []
            for j in range(9): t = j / 8; r, z = prof(t); a = k / N * 2 * math.pi + s * t * 1.15; pts.append(((r + s * 0.0016) * math.cos(a), (r + s * 0.0016) * math.sin(a), z))
            p.bar('st', pts, [[0.0052, 0.0022]] * 9, m, up=(math.cos(k / N * 6.283), math.sin(k / N * 6.283), 0.001), n=4, res=1, round_=0.0, cap=False)
    for t, rr in ((0.0, 0.005), (0.33, 0.0028), (0.66, 0.0028), (1.0, 0.0065)): r, z = prof(t); p.lathe('ring', [[r - rr, z], [r, z - rr], [r + rr, z], [r, z + rr], [r - rr, z]], m, n=48)
    bulb(p, -0.63, -1, 1.0, clear=False, on=8); p.lathe('sock', [[0, -0.595], [0.012, -0.597], [0.018, -0.61], [0.018, -0.645]], black(p), n=18); p.save('woven cane shade 0.52, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.74], view=(-30, -10))
def chandelier(n):
    p = P(n); b = brass(p); canopy(p, b, 0.07, 0.03); p.pipe('rod', [(0, 0, -0.04), (0, 0, -0.62)], 0.007, b, 10, res=1); p.lathe('hub', [[0, -0.60], [0.02, -0.605], [0.034, -0.625], [0.034, -0.655], [0.02, -0.675], [0.008, -0.69], [0, -0.70]], b, n=24)
    for i in range(8):
        a = i / 8 * 2 * math.pi; c, s = math.cos(a), math.sin(a); R = 0.36; p.pipe('arm', [(c * 0.03, s * 0.03, -0.64), (c * R * 0.55, s * R * 0.55, -0.665), (c * R, s * R, -0.64), (c * R, s * R, -0.605)], 0.0048, b, 8); p.lathe('cup', [[0, -0.605], [0.020, -0.602], [0.024, -0.594], [0.022, -0.586]], b, at=(c * R, s * R, 0), n=16); globe(p, 0.052, -0.538, opal(p, 2.6), x=c * R, y=s * R, n=20, rings=10)
    p.save('brass chandelier with eight small globes 0.83, 0.7 m long', solid=None, at='ceiling', light=[0, 0, -0.56], view=(-30, -10))

def track(n):
    p = P(n); m = p.paint('#141415', 0.42, slot='metal'); p.box('t', -0.75, -0.0175, -0.018, 0.75, 0.0175, 0, m, 0.001, 1); p.box('g', -0.748, -0.0075, -0.0182, 0.748, 0.0075, -0.0179, p.paint('#050505', 0.8)); [p.box('e', x - 0.004, -0.019, -0.0195, x + 0.004, 0.019, 0, m, 0.001, 1) for x in (-0.75, 0.75)]; p.save('light track 1.5 m along x', solid=None, at='ceiling')
def track_lamp(n, tilt=35):      # a small black head: hangs from the track, looks toward -y and down
    p = P(n); m = p.paint('#141415', 0.42, slot='metal'); p.box('ad', -0.035, -0.014, -0.030, 0.035, 0.014, -0.0, m, 0.002, 1); p.lathe('st', [[0.0085, -0.028], [0.0085, -0.052], [0, -0.054]], m, n=14); L = [p.lathe('h', [[0, 0.078], [0.024, 0.078], [0.0275, 0.074], [0.0285, 0.066], [0.0285, -0.046], [0.0275, -0.050], [0.0255, -0.050], [0.0235, -0.030]], m, n=28), p.lathe('l', [[0, -0.031], [0.0238, -0.031]], p.glow('#ffe2bb', 14), n=20)] + [p.lathe('f', [[0.0288, z], [0.0268, z - 0.001], [0.0268, z - 0.0025], [0.0288, z - 0.0035]], p.paint('#0a0a0a', 0.5), n=28) for z in (0.062, 0.056, 0.050)]
    for o in L: p.move(o, rx=-tilt); p.move(o, z=-0.075)
    p.save('head for a track, looks to -y and %d degrees off straight down' % tilt, solid=None, at='ceiling', light=[0, -0.05 * math.sin(tilt * D2R), -0.075 - 0.05 * math.cos(tilt * D2R)], aim=[0, -math.sin(tilt * D2R), -math.cos(tilt * D2R)], view=(-35, -8))
def spot_ceiling(n): 
    p = P(n); m = p.paint('#141415', 0.42, slot='metal'); p.lathe('c', [[0, 0], [0.04, 0], [0.04, -0.12], [0.038, -0.124], [0.034, -0.122], [0.032, -0.09]], m, n=32); p.lathe('l', [[0, -0.092], [0.0325, -0.092]], p.glow('#ffe2bb', 12), n=24); p.save('short round ceiling spot', solid=None, at='ceiling', light=[0, 0, -0.12])

def sconce(n):
    p = P(n); b = brass(p); o = p.lathe('pl', [[0, 0], [0.052, 0], [0.052, 0.006], [0.046, 0.012], [0.014, 0.016], [0.010, 0.022]], b, n=32); p.move(o, rx=90); p.pipe('arm', [(0, -0.015, 0), (0, -0.075, 0.0), (0, -0.105, 0.018), (0, -0.108, 0.045)], 0.0055, b, 10); p.lathe('cup', [[0, 0.042], [0.020, 0.045], [0.036, 0.055], [0.038, 0.066]], b, at=(0, -0.108, 0), n=28); globe(p, 0.075, 0.130, opal(p), y=-0.108, n=32, rings=14); p.save('wall lamp, glass globe on brass', solid=None, at='wall', light=[0, -0.108, 0.13])
def sconce_shade(n):
    p = P(n); b = brass(p); o = p.lathe('pl', [[0, 0], [0.050, 0], [0.050, 0.005], [0.040, 0.013], [0.012, 0.017]], b, n=32); p.move(o, rx=90); p.pipe('arm', [(0, -0.015, 0), (0, -0.070, -0.030), (0, -0.118, -0.010), (0, -0.120, 0.050)], 0.0050, b, 10); p.lathe('cand', [[0, 0.05], [0.018, 0.052], [0.020, 0.058], [0.0115, 0.062], [0.0115, 0.118], [0, 0.12]], b, at=(0, -0.12, 0), n=18); c = p.mat('linen', sort='shade', tint='#f3ecdd', slot='lamp'); a, z0, z1, r0, r1 = (0, -0.12, 0), 0.085, 0.225, 0.075, 0.048; p.lathe('sh', [[r0, z0], [r1, z1]], c, at=a, n=36); i = p.lathe('shi', [[r0 - 0.0015, z0], [r1 - 0.0015, z1]], p.glow('#ffdcae', 1.9), at=a, n=36); i.data.flip_normals(); bulb(p, 0.118, 1, 0.62, y=-0.12, clear=False, on=6, n=12); p.save('wall lamp with a linen shade', solid=None, at='wall', light=[0, -0.12, 0.16])
def sconce_up(n):
    p = P(n); m = black(p); p.box('b', -0.045, -0.030, -0.045, 0.045, 0, 0.045, m, 0.003); p.lathe('t', [[0.036, -0.11], [0.038, -0.112], [0.040, -0.11], [0.040, 0.11], [0.038, 0.112], [0.036, 0.11]], m, at=(0, -0.068, 0), n=32)
    for s in (-1, 1): q = p.lathe('l', [[0, s * 0.085], [0.0365, s * 0.085]], p.glow(WARM, 9), at=(0, -0.068, 0), n=24); q.data.flip_normals() if s > 0 else None; w = p.lathe('w', [[0.0362, 0.085], [0.0362, 0.11]] if s > 0 else [[0.0362, -0.11], [0.0362, -0.085]], p.paint('#2a2a2a', 0.5), at=(0, -0.068, 0), n=32); w.data.flip_normals()
    p.save('wall lamp shining up and down', solid=None, at='wall', light=[0, -0.068, 0])
def picture_light(n): p = P(n); b = brass(p); o = p.lathe('pl', [[0, 0], [0.028, 0], [0.028, 0.004], [0.010, 0.010]], b, n=24); p.move(o, rx=90); p.pipe('arm', [(0, -0.008, 0), (0, -0.05, 0.015), (0, -0.115, 0.05), (0, -0.16, 0.045)], 0.004, b, 8); t = p.lathe('tube', [[0, -0.17], [0.017, -0.17], [0.018, -0.168], [0.018, 0.168], [0.017, 0.17], [0, 0.17]], b, n=20); p.move(t, ry=90); p.move(t, y=-0.165, z=0.042); g = p.box('g', -0.16, -0.010, -0.0187, 0.16, 0.010, -0.0172, p.glow(WARM, 8)); p.move(g, y=-0.163, z=0.042); p.save('brass lamp over a picture', solid=None, at='wall', light=[0, -0.16, 0.02])
def string_lights(n):
    p = P(n); k = p.paint('#17171a', 0.6); N, L, sag = 9, 4.0, 0.28; f = lambda x: -sag * (1 - (2 * x / L) ** 2); p.pipe('w', [(x, 0, f(x)) for x in np.linspace(-L / 2, L / 2, 25)], 0.0032, k, 5, res=1)
    for i in range(N): x = -L / 2 + L * (i + 0.5) / N; z = f(x); p.lathe('s', [[0, z - 0.004], [0.010, z - 0.008], [0.0145, z - 0.02], [0.0145, z - 0.052], [0.012, z - 0.054]], k, at=(x, 0, 0), n=10); bulb(p, z - 0.045, -1, 0.62, x=x, clear=False, on=7, n=10)
    p.save('string of nine bulbs, 4 m along x, hangs 0.28 deep', solid=None, at='ceiling', light=[0, 0, -0.35])

def candle_lamp(n):
    p = P(n); b = brass(p); p.lathe('f', [[0, 0], [0.050, 0], [0.052, 0.003], [0.052, 0.010], [0.046, 0.014], [0.010, 0.017], [0.006, 0.024], [0.006, 0.205], [0, 0.207]], b, n=36); shade(p, [[0.058, 0.165], [0.0585, 0.168], [0.040, 0.232], [0.030, 0.246], [0.0, 0.249]], b, p.paint('#f3e6c8', 0.4), n=36); p.lathe('l', [[0, 0.200], [0.018, 0.200], [0.018, 0.222]], p.glow(WARM, 8), n=20); p.save('small cordless table lamp, brass', solid=None, at='table', light=[0, 0, 0.19])
def table_lamp(n):
    p = P(n); b = brass(p); p.lathe('foot', [[0, 0], [0.066, 0], [0.068, 0.003], [0.068, 0.014], [0.062, 0.018], [0.052, 0.020]], b, n=40); m = p.paint('#5b6b62', 0.22, slot='lamp', coat=0.5); p.lathe('body', [[0.050, 0.020], [0.070, 0.035], [0.094, 0.080], [0.098, 0.125], [0.086, 0.175], [0.058, 0.220], [0.034, 0.250], [0.026, 0.275], [0.026, 0.290]], m, n=48, angle=80); p.lathe('nk', [[0.028, 0.288], [0.028, 0.296], [0.010, 0.300], [0.008, 0.345], [0, 0.346]], b, n=24); c = p.mat('linen', sort='shade', tint='#f3ecdd'); z0, z1, r0, r1 = 0.315, 0.545, 0.185, 0.150; p.lathe('sh', [[r0, z0], [r1, z1]], c, n=56); i = p.lathe('shi', [[r0 - 0.0015, z0], [r1 - 0.0015, z1]], p.glow('#ffdcae', 1.7), n=56); i.data.flip_normals()
    for r, z in ((r0, z0), (r1, z1)): p.lathe('hem', [[r - 0.002, z - 0.003], [r + 0.0012, z - 0.003], [r + 0.0010, z + 0.003], [r - 0.002, z + 0.003]], c, n=56)
    [p.pipe('sp', [(0, 0, 0.535), ((r1 - 0.002) * math.cos(a), (r1 - 0.002) * math.sin(a), 0.541)], 0.0016, b, 5, res=1) for a in (0.4, 2.5, 4.6)]; p.pipe('harp', [(0, 0, 0.34), (0, 0, 0.55)], 0.003, b, 6, res=1); bulb(p, 0.345, 1, 0.95, clear=False, on=6, n=12); p.save('table lamp, ceramic foot, linen shade 0.55', solid=None, at='table', light=[0, 0, 0.42])
def floor_lamp(n):
    p = P(n); m = black(p); p.lathe('foot', [[0, 0], [0.135, 0], [0.140, 0.004], [0.140, 0.014], [0.134, 0.018], [0.018, 0.022], [0.011, 0.034], [0.0095, 0.06], [0.0095, 1.40], [0, 1.402]], m, n=44); c = p.mat('linen', sort='shade', tint='#f3ecdd', slot='lamp'); z0, z1, r0, r1 = 1.26, 1.56, 0.225, 0.190; p.lathe('sh', [[r0, z0], [r1, z1]], c, n=60); i = p.lathe('shi', [[r0 - 0.0015, z0], [r1 - 0.0015, z1]], p.glow('#ffdcae', 1.7), n=60); i.data.flip_normals()
    for r, z in ((r0, z0), (r1, z1)): p.lathe('hem', [[r - 0.002, z - 0.003], [r + 0.0012, z - 0.003], [r + 0.0010, z + 0.003], [r - 0.002, z + 0.003]], c, n=60)
    [p.pipe('sp', [(0, 0, 1.55), ((r1 - 0.002) * math.cos(a), (r1 - 0.002) * math.sin(a), 1.556)], 0.002, m, 5, res=1) for a in (0.4, 2.5, 4.6)]; p.pipe('ex', [(0, 0, 1.40), (0, 0, 1.56)], 0.004, m, 6, res=1); bulb(p, 1.36, 1, 1.0, clear=False, on=6, n=12); p.pipe('pull', [(0.05, 0, 1.36), (0.05, 0, 1.18)], 0.0012, brass(p), 4, res=1); p.save('standing lamp with a linen shade, 1.56', solid=[[-0.14, -0.14, 0.14, 0.14, 1.5]], light=[0, 0, 1.42])
def floor_lamp_arc(n):
    p = P(n); b = brass(p); p.lathe('foot', [[0, 0], [0.165, 0], [0.170, 0.005], [0.170, 0.045], [0.165, 0.050], [0.02, 0.052]], p.mat('marble_white', slot='tile'), n=48); pts = [(0, 0, 0.05), (0, 0, 0.75), (0.02, 0, 1.40), (0.22, 0, 1.86), (0.62, 0, 2.02), (1.02, 0, 1.90), (1.22, 0, 1.66)]; p.pipe('arc', pts, 0.0095, b, 12, res=8); shade(p, [[0.155, 1.44], [0.1555, 1.445], [0.145, 1.50], [0.112, 1.565], [0.060, 1.610], [0.018, 1.628], [0.0, 1.63]], b, p.paint('#efe3c6', 0.35), n=48, at=(1.22, 0, 0)); p.pipe('dr', [(1.22, 0, 1.67), (1.22, 0, 1.62)], 0.006, b, 8, res=1); bulb(p, 1.60, -1, 0.9, x=1.22, clear=False, on=6, n=12); p.save('arc lamp, marble foot; the lamp hangs 1.22 to the right', solid=[[-0.17, -0.17, 0.17, 0.17, 1.6]], light=[1.22, 0, 1.47])
def desk_lamp(n):
    p = P(n); m = black(p); b = brass(p); p.lathe('foot', [[0, 0], [0.082, 0], [0.085, 0.004], [0.085, 0.014], [0.078, 0.019], [0.02, 0.022], [0.012, 0.04], [0, 0.042]], m, n=40); A, B, C = (0, 0, 0.035), (0, 0.13, 0.30), (0, -0.10, 0.47)
    for s in (-1, 1): p.pipe('a1', [(s * 0.008, *A[1:]), (s * 0.008, *B[1:])], 0.0035, m, 8, res=1); p.pipe('a2', [(s * 0.008, *B[1:]), (s * 0.008, *C[1:])], 0.0035, m, 8, res=1)
    for q in (A, B, C): o = p.lathe('j', [[0, -0.014], [0.012, -0.014], [0.012, 0.014], [0, 0.014]], b, n=16); p.move(o, ry=90); p.move(o, y=q[1], z=q[2])
    L = shade(p, [[0.066, -0.115], [0.0665, -0.112], [0.058, -0.07], [0.038, -0.025], [0.022, -0.010], [0.020, 0.018], [0.0, 0.020]], m, p.paint('#f1ede2', 0.4), n=36) + bulb(p, -0.012, -1, 0.72, clear=False, on=6, n=12); [p.move(o, rx=-22) for o in L]; [p.move(o, y=-0.125, z=0.475) for o in L]; p.save('jointed desk lamp', solid=None, at='table', light=[0, -0.16, 0.39])
def lantern(n):
    p = P(n); m = black(p); canopy(p, m, 0.05); [p.pipe('ch', [(0.006 * math.cos(a), 0.006 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 0.0014, m, 4, cyclic=True, res=1) for z in ()]; cord(p, -0.03, -0.50, m, 0.004); z0, z1, w0, w1 = -0.90, -0.60, 0.085, 0.105
    p.box('b', -w0 - 0.012, -w0 - 0.012, z0 - 0.012, w0 + 0.012, w0 + 0.012, z0, m, 0.002, 1); p.box('t', -w1 - 0.012, -w1 - 0.012, z1, w1 + 0.012, w1 + 0.012, z1 + 0.010, m, 0.002, 1); V = [(-w1, -w1, z1 + 0.01), (w1, -w1, z1 + 0.01), (w1, w1, z1 + 0.01), (-w1, w1, z1 + 0.01), (0, 0, z1 + 0.09)]; p.add('roof', V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m)
    for sx in (-1, 1):
        for sy in (-1, 1): p.bar('post', [(sx * w0, sy * w0, z0), (sx * w1, sy * w1, z1)], 0.010, m, n=4, res=1, round_=0)
    g = p.glass('#fff4e0'); [p.add('gl', [(c[0][0] * w0, c[0][1] * w0, z0), (c[1][0] * w0, c[1][1] * w0, z0), (c[1][0] * w1, c[1][1] * w1, z1), (c[0][0] * w1, c[0][1] * w1, z1)], [(0, 1, 2, 3)], g) for c in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
    p.lathe('cn', [[0, z0], [0.019, z0], [0.019, z0 + 0.10], [0.015, z0 + 0.104], [0, z0 + 0.102]], p.paint('#efe6d2', 0.5), n=20); p.lathe('fl', [[0, z0 + 0.108], [0.0055, z0 + 0.120], [0.0040, z0 + 0.138], [0, z0 + 0.155]], p.glow('#ffb45a', 16), n=10); p.save('hanging lantern, 0.9 m long', solid=None, at='ceiling', light=[0, 0, -0.76], view=(-30, -6))

NAMES = [k for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and hasattr(v, '__code__') and v.__code__.co_varnames[:1] == ('n',)]
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        try: globals()[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
