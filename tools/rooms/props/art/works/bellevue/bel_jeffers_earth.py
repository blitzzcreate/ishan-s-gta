# The Earth as a painted ball that hangs with the south up, for there is no up out there; so our own corner of it comes down to where one stands, and a red pin in it says: here. Sea in broad violet blue strokes that run with the currents, lands of pale lilac with a shadow under their coasts, white clouds that turn, and over a third of it night with small warm lights where people live. No word on it. x: once round, 270 west to 90 east; y: pole to pole. The coasts are plain, from the head; all painted by us.
import importlib.util as iu, math, pathlib
import numpy as np
_s = iu.spec_from_file_location('brushes', pathlib.Path(__file__).with_name('_brushes.py')); B = iu.module_from_spec(_s); _s.loader.exec_module(B)
W, H = 5.97, 2.985; SIZE, PX = (W, H), 86
C, S, R = math.cos, math.sin, math.radians; SUN = (-175, 15); HOME = (-122.2, 47.6)
at = lambda a, b: ((a + 270) / 360 * W, (b + 90) / 180 * H); wide = lambda b: 1 / max(0.16, C(R(b)))
L = [[(-165, 65), (-160, 70), (-140, 70), (-125, 71), (-110, 68), (-95, 72), (-82, 70), (-85, 64), (-93, 60), (-88, 56), (-80, 52), (-78, 60), (-70, 61), (-62, 56), (-56, 52), (-65, 48), (-61, 46), (-70, 43), (-75, 38), (-81, 31), (-80, 25), (-84, 30), (-97, 27), (-97, 20), (-90, 21), (-88, 15), (-82, 9), (-78, 8), (-95, 16), (-105, 21), (-112, 30), (-118, 34), (-124, 41), (-124, 48), (-131, 55), (-141, 60), (-152, 59), (-160, 56)], [(-52, 61), (-44, 60), (-30, 68), (-20, 73), (-20, 81), (-45, 83), (-65, 80), (-58, 74), (-53, 67)], [(-78, 8), (-72, 12), (-62, 10), (-52, 5), (-44, -2), (-35, -7), (-39, -15), (-41, -22), (-48, -27), (-54, -34), (-60, -39), (-66, -46), (-70, -54), (-75, -50), (-73, -40), (-71, -18), (-77, -12), (-81, -5)],
     [(-6, 35), (10, 37), (20, 32), (32, 31), (37, 22), (43, 12), (51, 12), (46, 3), (40, -5), (40, -15), (35, -22), (32, -28), (26, -34), (18, -34), (14, -24), (12, -14), (13, -5), (9, 3), (4, 6), (-8, 4), (-15, 11), (-17, 16), (-14, 26), (-9, 32)], [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (3, 51), (8, 54), (12, 55), (20, 55), (24, 59), (28, 60), (23, 66), (17, 61), (12, 57), (6, 58), (6, 62), (14, 68), (28, 71), (42, 67), (55, 69), (70, 73), (82, 73), (104, 77), (115, 74), (140, 73), (160, 70), (179, 68), (170, 60), (162, 58), (157, 51), (155, 59), (142, 59), (136, 54), (140, 50), (130, 42), (127, 35), (122, 39), (118, 38), (122, 31), (118, 24), (109, 21), (106, 16), (108, 11), (104, 9), (100, 13), (103, 2), (98, 9), (96, 17), (90, 22), (84, 18), (80, 14), (78, 8), (73, 18), (67, 25), (57, 25), (59, 21), (52, 16), (43, 13), (38, 22), (35, 31), (36, 36), (27, 37), (22, 38), (18, 42), (13, 45), (17, 40), (11, 43), (3, 43), (-1, 38)],
     [(114, -22), (122, -18), (131, -12), (136, -12), (142, -11), (146, -19), (153, -26), (150, -37), (141, -38), (132, -32), (118, -35), (115, -32)], [(-6, 50), (1, 51), (-1, 55), (-4, 58), (-5, 55)], [(131, 32), (139, 35), (142, 40), (144, 43), (140, 39), (135, 35)], [(44, -25), (49, -14), (50, -17), (47, -25)], [(96, 5), (105, -5), (103, -1)], [(109, 1), (117, 6), (117, -3), (111, -3)], [(131, -1), (141, -3), (150, -10), (138, -8)], [(172, -34), (178, -38), (170, -46), (167, -45), (173, -40)], [(-24, 65), (-14, 65), (-19, 63)], [(-85, 22), (-77, 20), (-74, 20), (-80, 23)]]
CITY = '-74 40.7 3,-71 42.4 2,-77 38.9 2,-80.2 25.8 2,-79.4 43.7 2,-73.6 45.5 2,-82.4 23.1 1,-76.8 18 1,-69.9 18.5 2,-66.1 18.4 1,-66.9 10.5 2,-74.1 4.7 3,-75.6 6.2 1,-79.5 9 1,-78.5 0 1,-79.9 -2.2 1,-77 -12 3,-68.1 -16.5 1,-70.6 -33.4 3,-58.4 -34.6 3,-57.6 -25.3 1,-64.2 -31.4 1,-46.6 -23.5 3,-43.2 -22.9 3,-43.9 -19.9 2,-47.9 -15.8 2,-38.5 -13 2,-34.9 -8 2,-38.5 -3.7 1,-48.5 -1.5 1,-60 -3.1 1,-51.2 -30 1,-49.3 -25.4 1,0 51.5 3,2.3 48.9 3,-3.7 40.4 2,-9.1 38.7 1,2.2 41.4 2,4.9 52.4 2,7 51.4 2,13.4 52.5 2,9.2 45.5 2,12.5 41.9 2,14.3 40.9 1,16.4 48.2 1,21 52.2 2,19 47.5 1,26.1 44.4 1,23.7 38 2,29 41 3,30.5 50.4 2,37.6 55.8 3,30.3 59.9 2,18 59.3 1,12.6 55.7 1,10.7 59.9 1,24.9 60.2 1,-6.3 53.3 1,-3.2 55.9 1,31.2 30 3,34.8 32 2,44.4 33.3 2,51.4 35.7 3,46.7 24.7 2,55.3 25.2 2,39.2 21.5 1,3.1 36.8 2,10.2 36.8 1,-7.6 33.6 2,-17.4 14.7 1,-4 5.3 2,0 5.6 2,3.4 6.5 3,7.5 9.1 1,15.3 -4.4 3,13.2 -8.8 2,28 -26.2 3,18.4 -33.9 2,31 -29.9 1,36.8 -1.3 2,38.7 9 2,32.5 15.6 2,39.3 -6.8 1,32.6 0.3 1,31 -17.8 1,47.5 -18.9 1,72.9 19.1 3,77.2 28.6 3,77.6 13 2,80.3 13.1 2,67 24.9 3,74.3 31.5 2,79.9 6.9 1,69.2 41.3 1,69.2 34.5 1'
def paint(p):
    q = B.Pad(W, H, PX * p.SS, seed=7); r = q.r; X, Y = q.grid(); lon, lat = np.radians(X / W * 360 - 270), np.radians(Y / H * 180 - 90)
    def dab(a, b, turn, long, w, c, **o):      # a stroke at lon a, lat b, as long and wide as it is on the ball; once more where the picture closes
        x, y = at(a, b); k = wide(b)
        for ox in (0, W, -W):
            if -long * k < x + ox < W + long * k:
                with q.turned(x + ox, y, 0, k, sy=1): q.dab(0, 0, turn, long, w / math.sqrt(k), c, **o)
    def path(P, w, c, **o):      # a stroke along points in degrees
        Q = [at(a, b) for a, b in P]
        for ox in (0, W, -W):
            if max(x for x, _ in Q) + ox > -0.1 and min(x for x, _ in Q) + ox < W + 0.1: q.ribbon([(x + ox, y) for x, y in Q], w, c, **o)
    # the sea, its strokes run round five great whirls
    GYRE = [(-145, 30, 38, 1), (-40, 30, 30, 1), (-110, -30, 40, -1), (-15, -30, 30, -1), (80, -28, 34, -1), (165, 30, 34, 1), (165, -30, 34, -1)]; q.fade([(0, '#7a80dc'), (0.55, '#3f44ba'), (1.10, '#34349f'), (1.5, '#3a3cae'), (1.95, '#3a3daf'), (2.45, '#5057c8'), (2.985, '#a8adea')])
    def way(a, b): f = lambda a, b: sum(-d * math.exp(-((((a - ga + 180) % 360 - 180) / (1.5 * s)) ** 2 + ((b - gb) / s) ** 2) * 2) for ga, gb, s, d in GYRE); u, v = f(a, b + 1) - f(a, b - 1), -(f(a + 1, b) - f(a - 1, b)); return math.degrees(math.atan2(v, u)) if abs(u) + abs(v) > 0.004 else 0
    for i in range(1150):
        b = math.degrees(math.asin(r.uniform(-0.995, 0.995))); a = r.uniform(-270, 90); n = abs(b) / 90; dab(a, b, way(a, b) + r.gauss(0, 7), r.uniform(0.16, 0.42), r.uniform(0.035, 0.085), r.choice(['#2b2b96', '#3a3fb0', '#474ec6', '#5a62d8', '#3034a4'] if n < 0.5 else ['#4a50c4', '#6a72dc', '#8a90e8', '#3f46ba']), c2=r.choice(['#5a62d8', '#2f329e', '#7a82e4']), streak=0.10, dry=0.25, thick=1.2, much=0.78, bend=r.uniform(-0.08, 0.08), cell=0.012, hair=0.2)
    for i in range(130): b = math.degrees(math.asin(r.uniform(-0.9, 0.9))); a = r.uniform(-270, 90); dab(a, b, way(a, b) + r.gauss(0, 5), r.uniform(0.10, 0.26), r.uniform(0.010, 0.022), r.choice(['#a4aaf2', '#8a90e8', '#c2c6f8', '#4fa0d8']), dry=0.5, thick=1.6, much=0.7, cell=0.012)
    # the lands
    for P in L:
        Q = [at(a, b) for a, b in P]; xs, ys = [a for a, _ in Q], [b for _, b in Q]
        for ox in (0, -W):
            if max(xs) + ox < 0 or min(xs) + ox > W: continue
            with q.turned(ox, 0):
                with q.turned(0.016, -0.018): q.shape(Q, '#1c1c78', soft=1, much=0.55)
                q.shape(Q, '#a9aeec', soft=1, thick=1.0)
                with q.inside(Q, soft=1):
                    for _ in range(int(14 + 130 * (max(xs) - min(xs)) * (max(ys) - min(ys)))): x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)); b = y / H * 180 - 90; dry_ = 14 < abs(b) < 34; q.dab(x, y, r.gauss(24, 20), r.uniform(0.12, 0.30), r.uniform(0.030, 0.060), r.choice(['#eeeefb', '#dfe0f8', '#f8f8fe', '#d0d4f6'] if b > 62 else ['#e4d2e8', '#eadfea', '#d8cdf0', '#cfcdf2'] if dry_ else ['#9da3e8', '#b4b9f0', '#c6caf5', '#a6acec', '#cfd0f6']), c2=r.choice(['#d4d6f8', '#a0a5ea']), streak=0.07, dry=0.3, thick=1.3, much=0.7, cell=0.012, ends='round', bend=r.uniform(-0.12, 0.12))
                q.line(Q + [Q[0]], 0.0105, '#f1effb', much=0.62)
    for P in ([(-150, 62), (-135, 60), (-124, 52), (-117, 46), (-110, 41), (-106, 34), (-104, 26), (-99, 19)], [(-77, 7), (-79, -3), (-76, -12), (-69, -20), (-70, -32), (-73, -46)], [(68, 38), (76, 35), (84, 30), (92, 29), (99, 27)], [(-2, 43), (7, 46), (14, 47)], [(36, 12), (37, 0), (34, -10), (29, -28)]):      # the great ranges, in small strokes
        for x, y in B.curve(P, 5): dab(x + r.gauss(0, 0.8), y + r.gauss(0, 0.8), 65 + r.gauss(0, 14), 0.060, 0.016, '#5a60c4', dry=0.1, much=0.8); dab(x + 1.3, y + r.gauss(0, 0.6), 62, 0.050, 0.012, '#ffffff', dry=0.2, much=0.75)
    # ice at both ends
    for i in range(150): a = r.uniform(-270, 90); s = r.choice([-1, 1]); b = s * r.uniform(74 if s < 0 else 82, 89) + (4 * S(R(a * 3)) if s < 0 else 0); dab(a, b, r.gauss(0, 14), r.uniform(0.08, 0.22), r.uniform(0.04, 0.07), r.choice(['#ffffff', '#e8eafa', '#d4d8f6']), dry=0.15, thick=1.2, much=0.9)
    # clouds that turn, no two alike, with the fronts they draw after them
    for a0, b0, s, d, n in ((-151, 43, 19, 1, 2), (-134, 16, 7, 1, 3), (-172, -36, 20, -1, 2), (-112, -50, 15, -1, 2), (-43, 48, 18, 1, 2), (-60, 25, 7, 1, 3), (-18, -45, 19, -1, 2), (48, -44, 14, -1, 2), (150, 44, 16, 1, 2), (131, 18, 8, 1, 3), (108, -50, 19, -1, 2), (22, 58, 11, 1, 2)):      # lon, lat, how large, which way, how many arms
        z, open_ = wide(b0) * 0.92, r.uniform(3.2, 5.0); t0 = r.uniform(0, 6.28)
        for arm in range(n):
            for j in range(4 if s > 10 else 2):
                k, u0, u1 = 1 - 0.16 * j + r.uniform(-0.04, 0.04), r.uniform(0.06, 0.20), r.uniform(0.70, 1.0); e = t0 + arm * 6.283 / n + 0.16 * j; P = [(a0 + s * k * u * C(e + d * open_ * (1 - u)) * z, b0 + s * k * u * S(e + d * open_ * (1 - u)) * 0.88) for u in (u0 + (u1 - u0) * i / 12 for i in range(13))]; path(P, [0.012, r.uniform(0.030, 0.052), r.uniform(0.020, 0.036), 0.005], r.choice(['#ffffff', '#f4f4fe', '#e2e5fb']), c2='#b4baf0', streak=0.08, dry=r.uniform(0.35, 0.60), thick=1.8, much=r.uniform(0.62, 0.90), cell=0.012, hair=0.22)
        q0 = -1 if b0 > 0 else 1
        for j in range(3): m = r.uniform(0.7, 1.2); P = [(a0 + s * z * (0.55 + 0.75 * t * m), b0 + q0 * s * (0.30 + 0.16 * j + 0.9 * t * t * m)) for t in (0, 0.35, 0.7, 1)]; path(P, [0.010, 0.034 - 0.007 * j, 0.004], '#eff0fd', c2='#aab0ee', dry=0.6, thick=1.6, much=0.66, cell=0.012, hair=0.22)      # the cold front it draws after it
    for i in range(56):      # streaks high up, that go with the wind
        s = r.choice([-1, 1]); a, b = r.uniform(-270, 90), s * r.gauss(40, 10); l = r.uniform(7, 20); path([(a, b), (a + l * 0.5, b + s * r.uniform(-1, 3)), (a + l, b + s * r.uniform(-2, 6))], [0.004, r.uniform(0.010, 0.024), 0.003], r.choice(['#ffffff', '#dfe2fb', '#c8cdf6']), dry=0.6, thick=1.5, much=0.60, cell=0.010, hair=0.2)
    for a0, b0, l in ((-262, 3, 14), (-226, 6, 9), (-196, 4, 16), (-170, 7, 8), (-147, 5, 13), (-122, 9, 10), (-98, 7, 9), (-52, 2, 13), (-28, 6, 12), (12, 3, 12), (24, -2, 9), (58, 4, 12), (84, 2, 9)):      # towers of cloud along the middle, soft heaps
        for _ in range(int(l * 2.0)): u = r.gauss(0, 0.42); x, y = at(a0 + l * u, b0 + r.gauss(0, 1.6) * (1.2 - abs(u))); s = r.uniform(0.010, 0.030); k = r.choice(['#ffffff', '#f0f1fd', '#dfe2fa']); [(q.disk(x + ox + s * 0.25, y - s * 0.3, s * 1.1, '#7a80dc', b=s * 0.8, much=0.20), q.disk(x + ox, y, s, k, b=s * 0.72, much=0.42)) for ox in (0, W, -W) if -0.1 < x + ox < W + 0.1]
    q.relief(0.50)
    # night, with a last rose along its edge
    c = np.sin(lat) * S(R(SUN[1])) + np.cos(lat) * C(R(SUN[1])) * np.cos(lon - R(SUN[0])); c = c + 0.018 * q.field(0.22, 5, 2); night = 1 - B.step(-0.16, 0.12, c); rose = np.exp(-((c - 0.03) / 0.085) ** 2); pale = np.clip(q.a.mean(2) / 255, 0, 1); q.wash((rose * pale).astype('f4'), '#f09aa4', 0.42); dark = q.a * np.array([0.21, 0.20, 0.42], 'f4') + np.array([8, 7, 26], 'f4'); q.a += (dark - q.a) * (night * 0.93)[..., None]
    towns = [tuple(float(v) for v in t.split()) for t in CITY.split(',')]; dots = [(a, b, 0.0085 + 0.0055 * s, 1.0) for a, b, s in towns] + [(a + r.gauss(0, 1.6), b + r.gauss(0, 1.2), 0.0055, 0.8) for a, b, s in towns for _ in range(int((1.2 if 36 < b < 62 and a > -12 else 3) * s))]
    for i, (a, b, s) in enumerate(towns):
        for a1, b1, _ in towns[i + 1:]:
            if math.hypot((a - a1) * C(R(b)), b - b1) < 9: dots += [(a + (a1 - a) * t + r.gauss(0, 0.5), b + (b1 - b) * t + r.gauss(0, 0.5), 0.0045, 0.7) for t in (0.2, 0.4, 0.6, 0.8)]
    for a, b, s, k in dots:
        x, y = at(a, b); j, i = int(np.clip(q.H - y * q.k, 0, q.H - 1)), int(np.clip(x * q.k, 0, q.W - 1)); n = float(night[j, i])
        if n > 0.22: z = wide(b); m = int(s * 5 * z * q.k) + 2; v = (slice(max(0, j - m), j + m + 1), slice(max(0, i - m), i + m + 1)); d2 = ((X[v] - x) / z) ** 2 + (Y[v] - y) ** 2; h = np.exp(-d2 / (s * 1.9) ** 2) * 0.36 * k * n; q.a[v] += (B.rgb('#f4a040') - q.a[v]) * h[..., None]; h = np.exp(-d2 / (s * 0.95) ** 2) * k * n; q.a[v] += (B.rgb('#fff0c4') - q.a[v]) * np.clip(h, 0, 1)[..., None]
    x, y = at(*HOME); q.disk(x + 0.014, y + 0.010, 0.030, '#1c1c78', b=0.017, much=0.45)      # here the red pin stands, its small shadow
    q.tone(q.field(0.012, 9, 1), 0.020); p.im = B.Image.fromarray((255 * (np.clip(q.a, 0, 255) / 255) ** 1.16).astype('u1')).resize((p.W, p.H))
