# A traffic cabinet, unrolled: left side, door, right side, back (that one looks at the street). A soft ground from crimson to sand, round the top one word, community, in level rows in many languages and scripts, below it a string of pennants; and one long table that runs round all four sides, neighbors behind it who pass, pour, play, wave and laugh,
# a few in front of it seen from behind. Flat colors in an even dark outline, as in a comic. All of them are made up; so are their places, their gestures and what is on the table.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SIZE, PX, SEED = (3.90, 1.50), 172, 6
INK = '#201b24'; FX, RX, BX = 0.75, 1.95, 2.70
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)
def bend(P, n=7, closed=True):
    N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))]); R = []
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n): t = k / n; R.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return R if closed else R + [tuple(P[-1])]
def paint(p):
    r, (W, H) = p.r, SIZE; J = lambda *q: r.uniform(*q); y, x = np.mgrid[0:p.H, 0:p.W].astype('f4'); u, v = x / p.k, H - y / p.k
    s = np.clip(0.46 + 0.42 * np.cos((u - 2.05) / W * 6.2832) + 0.42 * (v / H - 0.5), 0, 1); stops = [(0, '#a82a42'), (0.32, '#c0454a'), (0.62, '#bb6647'), (1.0, '#a98156')]; A = np.zeros((p.H, p.W, 3), 'f4')
    for (a, c), (b, e) in zip(stops, stops[1:]): m = (s >= a) & (s <= b); t = ((s - a) / (b - a))[..., None]; A = np.where(m[..., None], np.array(rgb(c)) * (1 - t) + np.array(rgb(e)) * t, A)
    p.put(A); d = ImageDraw.Draw(p.im); TY = 0.545      # (how high the table stands)
    # ---- the words, in level rows; below the pennants they fade
    F = {'l': 'cormorant_600.ttf', 'j': 'josefin_600.ttf', 'D': '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 'C': '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'}; from pathlib import Path; import os, sys
    TYPE = sys.modules.get('__main__'); TYPE = getattr(TYPE, 'TYPE', None) or Path(os.environ.get('ROOMLIB', '.')) / 'src/type'; M = Image.new('L', (p.W, p.H), 0)
    def word(t, x, y, high, turn, f='l'):
        q = Path(F[f]) if F[f].startswith('/') else TYPE / F[f]
        if not q.exists(): return 0
        fo = ImageFont.truetype(str(q), max(6, int(high / 0.70 * p.k))); b = fo.getbbox(t); im = Image.new('L', (b[2] - b[0] + 6, b[3] - b[1] + 6), 0); ImageDraw.Draw(im).text((3 - b[0], 3 - b[1]), t, font=fo, fill=255); w = (b[2] - b[0]) / p.k; im = im.rotate(turn, expand=True, resample=Image.Resampling.BICUBIC); X, Y = p.to(x + w / 2 * math.cos(math.radians(turn)), y + w / 2 * math.sin(math.radians(turn))); X, Y = int(X - im.width / 2), int(Y - im.height / 2); M.paste(255, (X, Y), im); return w
    LINES = [('comunidad', 'l'), ('համայնք', 'D'), ('커뮤니티', 'C'), ('COMMUNITY', 'j'), ('jamii', 'l'), ('社區', 'C'), ('Gemeinschaft', 'l'), ('громада', 'D'), ('kaiāulu', 'D'), ('cộng đồng', 'D'), ('COMUNITÀ', 'j'), ('コミュニティ', 'C'), ('bulsho', 'l'), ('κοινότητα', 'D'), ('ZEJ ZOG', 'j'), ('topluluk', 'l'), ('communauté', 'l'), ('samudaay', 'l')]; k = 0
    for i, (y0, hi) in enumerate(((1.372, 0.092), (1.232, 0.112), (1.095, 0.086))):
        x = -0.05 - 0.17 * (i % 3); k = 4 + 7 * i
        while x < W + 0.05: t, f = LINES[k % len(LINES)]; k += 5; w = word(t, x, y0, hi * (0.84 if f in 'CD' else 1), 0, f); x += (w or 0.3) + J(0.075, 0.12)
    m = np.asarray(M, 'f4') * (0.30 + np.clip((v - 0.95) / 0.30, 0, 1) * 0.42); p.lay((0, 0, p.W, p.H), Image.fromarray(np.clip(m, 0, 255).astype('u1')), '#5d2338', 1.0)
    # ---- how a figure is drawn
    def S(P, c, o=INK, w=0.0052, soft=1):
        Q = [p.to(*q) for q in (bend(P) if soft else P)]
        if c: d.polygon(Q, fill=rgb(c))
        if o: d.line(Q + Q[:2], fill=rgb(o), width=max(1, int(w * p.k)), joint='curve')
    def L(P, w=0.0036, c=INK, soft=1): d.line([p.to(*q) for q in (bend(P, 7, False) if soft and len(P) > 2 else P)], fill=rgb(c), width=max(1, int(w * p.k)), joint='curve')
    def O(x, y, a, b, c, turn=0, o=INK, w=0.0052): co, si = math.cos(math.radians(turn)), math.sin(math.radians(turn)); S([(x + a * math.cos(t) * co - b * math.sin(t) * si, y + a * math.cos(t) * si + b * math.sin(t) * co) for t in (i / 24 * 6.2832 for i in range(24))], c, o, w, 0)
    def tube(P, w, c, o=INK):      # a limb with a round brush: first its outline, then its color
        Q = bend(P, 16, False) if len(P) > 2 else [tuple(P[0][j] + (P[-1][j] - P[0][j]) * i / 14 for j in (0, 1)) for i in range(15)]; n = len(Q); G = []
        for i in range(n): f = i / (n - 1) * (len(w) - 1); k = min(len(w) - 2, int(f)); G.append((w[k] + (w[k + 1] - w[k]) * (f - k)) / 2 * p.size())
        for e, z in ((max(1.0, 0.0046 * p.k), o), (0, c)):
            if z: [d.ellipse((X - g - e, Y - g - e, X + g + e, Y + g + e), fill=rgb(z)) for (X, Y), g in zip([p.to(*q) for q in Q], G)]
    # somebody seen from behind; H: how tall; arms: for each side the elbow and the hand, in parts of H (None: hangs down)
    def back(x, y, H, skin, hair, style, top, low, kind='pants', arms=(None, None), shoes='#3a3338', sleeve=0.5, lines=1, order=0):
        with p.turned(x, y, 0, H):
            if kind == 'skirt': [tube([(m * 0.05, 0.30), (m * 0.052, 0.05)], [0.052, 0.034], skin) for m in (-1, 1)]
            for m in (-1, 1): O(m * 0.055, 0.028, 0.046, 0.021, shoes, m * -8)
            if kind == 'pants': S([(-0.088, 0.51), (0.088, 0.51), (0.106, 0.41), (0.092, 0.24), (0.080, 0.045), (0.022, 0.045), (0.010, 0.375), (-0.010, 0.375), (-0.022, 0.045), (-0.080, 0.045), (-0.092, 0.24), (-0.106, 0.41)], low); L([(-0.075, 0.46), (-0.035, 0.455), (-0.03, 0.395), (-0.055, 0.38), (-0.078, 0.40)], 0.003); L([(0.075, 0.46), (0.035, 0.455), (0.03, 0.395), (0.055, 0.38), (0.078, 0.40)], 0.003); L([(0, 0.50), (0.0, 0.40)], 0.003)
            else: S([(-0.078, 0.53), (0.078, 0.53), (0.125, 0.36), (0.165, 0.17), (0.07, 0.145), (-0.07, 0.145), (-0.165, 0.17), (-0.125, 0.36)], low); [L([(q * 0.4, 0.48), (q * 0.8, 0.33), (q, 0.17)], 0.003) for q in (-0.10, -0.035, 0.045, 0.105)]
            def arm(m):
                a = arms[0 if m < 0 else 1] or ((0.158, 0.635), (0.150, 0.485)); (ex, ey), (hx, hy) = a; tube([(m * 0.112, 0.775), (m * ex, ey), (m * hx, hy)], [0.058, 0.046, 0.034], skin); O(m * hx, hy, 0.021, 0.024, skin); q = sleeve; tube([(m * 0.092, 0.770), (m * (0.112 + (ex - 0.112) * min(1, q * 2)), 0.775 + (ey - 0.775) * min(1, q * 2))] + ([(m * (ex + (hx - ex) * (q * 2 - 1) * 0.86), ey + (hy - ey) * (q * 2 - 1) * 0.86)] if q > 0.5 else []), [0.072, 0.068] + ([0.052] if q > 0.5 else []), top); O(m * 0.078, 0.752, 0.036, 0.038, top, o=None)
            tube([(0, 0.80), (0, 0.885)], [0.060, 0.052], skin, None); L([(-0.028, 0.835), (-0.026, 0.875)]); L([(0.028, 0.835), (0.026, 0.875)])
            [arm(m) for m in (-1, 1) if order != m]
            S([(-0.035, 0.838), (-0.105, 0.808), (-0.138, 0.745), (-0.104, 0.665), (-0.094, 0.50), (0.094, 0.50), (0.104, 0.665), (0.138, 0.745), (0.105, 0.808), (0.035, 0.838), (0, 0.828)], top)
            if lines: L([(-0.06, 0.60), (-0.02, 0.575), (0.03, 0.585)], 0.003); L([(-0.092, 0.70), (-0.075, 0.665), (-0.078, 0.63)], 0.003); L([(0.092, 0.70), (0.075, 0.665), (0.078, 0.63)], 0.003); L([(0.07, 0.535), (0.03, 0.525), (-0.03, 0.53)], 0.003)
            [arm(m) for m in (-1, 1) if order == m]
            [O(m * 0.054, 0.915, 0.011, 0.017, skin) for m in (-1, 1)]
            if style == 'scarf': S([(0, 0.995), (-0.052, 0.965), (-0.066, 0.90), (-0.080, 0.83), (-0.115, 0.775), (0, 0.745), (0.115, 0.775), (0.080, 0.83), (0.066, 0.90), (0.052, 0.965)], hair); L([(-0.05, 0.93), (-0.02, 0.85), (0.04, 0.79)], 0.003); L([(0.045, 0.90), (0.02, 0.84), (-0.03, 0.80)], 0.003); return
            if style == 'afro': S([(0.088 * (1 + 0.07 * math.sin(i * 2.4)) * math.cos(i / 26 * 6.2832), 0.935 + 0.080 * (1 + 0.07 * math.sin(i * 2.4)) * math.sin(i / 26 * 6.2832)) for i in range(26)], hair); return
            if style == 'long': S([(0, 0.992), (-0.058, 0.960), (-0.068, 0.88), (-0.078, 0.765), (-0.03, 0.735), (0.02, 0.728), (0.075, 0.752), (0.068, 0.88), (0.058, 0.960)], hair); [L([(q, 0.95), (q * 1.2, 0.85), (q * 1.25, 0.765)], 0.003, '#5b5560') for q in (-0.035, -0.008, 0.022, 0.045)]; return
            S([(0, 0.990), (-0.050, 0.965), (-0.060, 0.915), (-0.048, 0.870), (-0.018, 0.852), (0.018, 0.852), (0.048, 0.870), (0.060, 0.915), (0.050, 0.965)], hair)
            if style == 'bun': O(0.0, 1.000, 0.034, 0.029, hair); L([(-0.02, 1.005), (0.01, 1.015), (0.02, 0.995)], 0.003, '#6a6470')
            if style == 'braids': [(tube([(m * 0.040, 0.905), (m * 0.066, 0.835), (m * 0.062, 0.745)], [0.030, 0.034, 0.018], hair), L([(m * 0.050, 0.86), (m * 0.074, 0.845)], 0.003, '#6a6470'), L([(m * 0.052, 0.82), (m * 0.076, 0.805)], 0.003, '#6a6470')) for m in (-1, 1)]; L([(0, 0.985), (0, 0.86)], 0.003, '#6a6470')
            if style == 'cap': S([(0, 1.000), (-0.056, 0.975), (-0.064, 0.925), (0.064, 0.925), (0.056, 0.975)], '#d9c7a0'); L([(0, 0.998), (0, 0.928)], 0.003)
            if style == 'short': [L([(q, 0.975), (q * 1.25, 0.92), (q * 1.05, 0.872)], 0.003, '#5b5560') for q in (-0.032, 0.0, 0.032)]
    # somebody behind the table, seen from the front; H: how tall standing; the measures in parts of H, the feet at y (whoever sits is let down). arms: elbow and hand on either side; look: to the left -1, to the right 1
    def front(x, y, H, skin, hair, style, top, arms=(None, None), look=0.0, tilt=0, beard=None, glasses=0, laugh=0, sleeve=1.0, trim=None, held=None, first=None, wide=1.0):
        with p.turned(x, y, 0, H):
            nx, ny = 0.0, 0.845
            with p.turned(nx, ny, tilt):      # what of the hair falls behind the shoulders
                if style == 'long': S([(0, 0.190), (-0.068, 0.160), (-0.084, 0.07), (-0.092, -0.03), (-0.080, -0.125), (-0.03, -0.13), (0.03, -0.13), (0.080, -0.125), (0.092, -0.03), (0.084, 0.07), (0.068, 0.160)], hair)
                if style == 'afro': S([(0.112 * (1 + 0.05 * math.sin(i * 2.4)) * math.cos(i / 26 * 6.2832), 0.110 + 0.104 * (1 + 0.05 * math.sin(i * 2.4)) * math.sin(i / 26 * 6.2832)) for i in range(26)], hair)
                if style == 'bob': S([(0, 0.188), (-0.070, 0.160), (-0.086, 0.07), (-0.078, -0.005), (-0.04, 0.0), (0.04, 0.0), (0.078, -0.005), (0.086, 0.07), (0.070, 0.160)], hair)
            tube([(0, 0.79), (0, 0.875)], [0.060, 0.052], skin, None)
            def arm(m):
                a = arms[0 if m < 0 else 1]
                if not a: return
                (ex, ey), (hx, hy) = a; q = sleeve; tube([(m * 0.112 * wide, 0.772), (ex, ey), (hx, hy)] if q < 0.9 else [(ex + (hx - ex) * 0.5, ey + (hy - ey) * 0.5), (hx, hy)], [0.056, 0.046, 0.034] if q < 0.9 else [0.038, 0.034], skin); O(hx, hy, 0.022, 0.024, skin); tube([(m * 0.094 * wide, 0.768), (m * 0.112 * wide + (ex - m * 0.112 * wide) * min(1, q * 2), 0.772 + (ey - 0.772) * min(1, q * 2))] + ([(ex + (hx - ex) * (q * 2 - 1) * 0.84, ey + (hy - ey) * (q * 2 - 1) * 0.84)] if q > 0.5 else []), [0.070, 0.064] + ([0.050] if q > 0.5 else []), top); O(m * 0.080 * wide, 0.752, 0.036, 0.038, top, o=None)
            if first: arm(first)
            S([(-0.035, 0.836), (-0.105 * wide, 0.808), (-0.140 * wide, 0.745), (-0.112 * wide, 0.660), (-0.104 * wide, 0.40), (0.104 * wide, 0.40), (0.112 * wide, 0.660), (0.140 * wide, 0.745), (0.105 * wide, 0.808), (0.035, 0.836), (0, 0.800)], top)
            S([(-0.040, 0.838), (0, 0.795), (0.040, 0.838), (0.026, 0.860), (-0.026, 0.860)], skin, None); L([(-0.042, 0.838), (0, 0.792), (0.042, 0.838)], 0.004 / H, trim or INK)
            if trim: [L([(-0.115 * wide, q), (0, q - 0.012), (0.115 * wide, q)], 0.012 / H, trim) for q in (0.70, 0.64, 0.58)]
            for m in (-1, 1):
                if first != m: arm(m)
            with p.turned(nx, ny, tilt):
                e = 0.012 * look
                if style == 'scarf': S([(0, 0.192), (-0.066, 0.168), (-0.080, 0.09), (-0.080, 0.01), (-0.118, -0.060), (-0.05, -0.120), (0.05, -0.120), (0.118, -0.060), (0.080, 0.01), (0.080, 0.09), (0.066, 0.168)], hair); L([(-0.06, 0.0), (0.0, -0.035), (0.07, -0.075)], 0.003); O(e, 0.082, 0.047, 0.064, skin)
                else:
                    [O(m * 0.060, 0.078, 0.012, 0.018, skin) for m in (-1, 1) if style not in ('long', 'bob')]
                    S([(0, -0.004), (-0.036, 0.010), (-0.055, 0.050), (-0.059, 0.095), (-0.045, 0.142), (0, 0.162), (0.045, 0.142), (0.059, 0.095), (0.055, 0.050), (0.036, 0.010)], skin)
                if beard: S([(-0.059, 0.078), (-0.056, 0.012), (-0.032, -0.030), (0, -0.042), (0.032, -0.030), (0.056, 0.012), (0.059, 0.078), (0.036, 0.046), (e, 0.054), (-0.036, 0.046)], beard)
                if style in ('short', 'afro', 'puffs', 'bun'): S([(-0.063, 0.085), (-0.069, 0.135), (-0.040, 0.180), (0.012, 0.188), (0.056, 0.160), (0.064, 0.085), (0.050, 0.120), (0.018, 0.136), (-0.022, 0.130), (-0.048, 0.114)], hair)
                if style in ('long', 'bob'): S([(-0.066, 0.055), (-0.072, 0.135), (-0.038, 0.184), (0.012, 0.190), (0.060, 0.160), (0.068, 0.055), (0.050, 0.108), (-0.014, 0.142), (-0.050, 0.108)], hair)
                if style == 'bun': O(0.004, 0.208, 0.034, 0.028, hair)
                if style == 'puffs': [O(m * 0.064, 0.176, 0.040, 0.038, hair) for m in (-1, 1)]
                if style == 'bald': [S([(m * 0.052, 0.128), (m * 0.070, 0.105), (m * 0.068, 0.060), (m * 0.056, 0.070)], hair) for m in (-1, 1)]
                if style == 'turban': S([(-0.066, 0.100), (-0.086, 0.142), (-0.058, 0.198), (0.0, 0.216), (0.058, 0.198), (0.086, 0.142), (0.066, 0.100), (0.0, 0.146)], hair); [L(q, 0.003) for q in ([(-0.075, 0.135), (-0.02, 0.165), (0.03, 0.205)], [(-0.066, 0.170), (-0.02, 0.185), (0.0, 0.212)], [(0.075, 0.135), (0.03, 0.160), (0.0, 0.150)])]
                if style == 'cap': S([(-0.064, 0.108), (-0.066, 0.150), (-0.036, 0.186), (0.010, 0.190), (0.052, 0.172), (0.066, 0.108)], hair); S([(-0.070 + e * 3, 0.116), (0.066 + e * 3, 0.116), (0.050 + e * 4, 0.096), (-0.050 + e * 4, 0.096)], hair)
                if style == 'hat': S([(-0.050, 0.120), (-0.046, 0.192), (0.0, 0.204), (0.046, 0.192), (0.050, 0.120)], hair); O(0, 0.122, 0.110, 0.020, hair); L([(-0.048, 0.138), (0, 0.130), (0.048, 0.138)], 0.010, '#7a3a44')
                for m in (-1, 1):
                    if laugh: L([(m * 0.023 - 0.010 + e, 0.080), (m * 0.023 + e, 0.088), (m * 0.023 + 0.010 + e, 0.080)], 0.0042)
                    else: O(m * 0.022 + e, 0.083, 0.0056, 0.0066, INK, o=None)
                    L([(m * 0.022 - 0.011 + e, 0.104 - m * 0.001), (m * 0.022 + e, 0.109), (m * 0.022 + 0.011 + e, 0.104)], 0.0036)
                L([(e * 1.5 + 0.002, 0.076), (e * 1.5 + 0.009 * (1 if look >= 0 else -1), 0.057), (e * 1.5 - 0.002, 0.054)], 0.0032)
                if laugh: S([(-0.022 + e, 0.040), (0.022 + e, 0.040), (0.012 + e, 0.018), (-0.012 + e, 0.018)], '#7a2530', w=0.0036); S([(-0.018 + e, 0.0385), (0.018 + e, 0.0385), (0.014 + e, 0.031), (-0.014 + e, 0.031)], '#f3ede4', None)
                else: L([(-0.018 + e, 0.036), (e, 0.027), (0.018 + e, 0.036)], 0.0040)
                if glasses: [O(m * 0.023 + e, 0.082, 0.0175, 0.0155, None, w=0.0036) for m in (-1, 1)]; L([(-0.006 + e, 0.084), (0.006 + e, 0.084)], 0.0036)
            if held: held()
    K, SK = '#26222b', ['#8d5a43', '#c98f6e', '#e3b795', '#6b4334', '#b67a58', '#d9a27c']; CR, MU, WI, BG, PB, PK, TE = '#eadfca', '#dba543', '#8e2f42', '#6f7c9c', '#b4c3d4', '#efb7aa', '#5f8784'
    # ---- the string of pennants, from corner to corner
    for a, b, sag, n in ((0.0, 0.75, 0.085, 7), (0.75, 1.95, 0.12, 11), (1.95, 2.70, 0.075, 7), (2.70, 3.90, 0.13, 11)):
        at = lambda t: (a + (b - a) * t, 1.215 - sag * 4 * t * (1 - t)); L([at(i / 14) for i in range(15)], 0.004)
        for i in range(n): t = (i + 0.5) / n; (x0, y0), (x1, y1) = at(t - 0.36 / n), at(t + 0.36 / n); S([(x0, y0), (x1, y1), ((x0 + x1) / 2 + 0.006, (y0 + y1) / 2 - 0.088)], (CR, MU, PB, WI, PK, TE)[(i * 5 + int(a * 7)) % 6], soft=0)
    # ---- the neighbors behind the table
    def bowl(x, y, w, c, food=None):
        if food: S([(x - w * 0.42, y + w * 0.30), (x - w * 0.2, y + w * 0.50), (x + w * 0.05, y + w * 0.44), (x + w * 0.25, y + w * 0.52), (x + w * 0.42, y + w * 0.30)], food)
        S([(x - w / 2, y + w * 0.34), (x + w / 2, y + w * 0.34), (x + w * 0.36, y + w * 0.08), (x + w * 0.16, y), (x - w * 0.16, y), (x - w * 0.36, y + w * 0.08)], c)
    def glass(x, y, c, h=0.060): S([(x - 0.016, y), (x + 0.016, y), (x + 0.021, y + h), (x - 0.021, y + h)], '#e4ecec', soft=0); S([(x - 0.0165, y + 0.004), (x + 0.0165, y + 0.004), (x + 0.019, y + h * 0.66), (x - 0.019, y + h * 0.66)], c, None, soft=0)
    def pot(x, y, c, k=1.0):      # a tea pot, its spout to the right
        S([(x + 0.045 * k, y + 0.030 * k), (x + 0.085 * k, y + 0.045 * k), (x + 0.105 * k, y + 0.080 * k), (x + 0.092 * k, y + 0.084 * k), (x + 0.070 * k, y + 0.064 * k), (x + 0.045 * k, y + 0.060 * k)], c); L([(x - 0.050 * k, y + 0.070 * k), (x - 0.088 * k, y + 0.066 * k), (x - 0.080 * k, y + 0.024 * k), (x - 0.048 * k, y + 0.024 * k)], 0.010 * k); O(x, y + 0.045 * k, 0.055 * k, 0.043 * k, c); O(x, y + 0.088 * k, 0.026 * k, 0.009 * k, c); O(x, y + 0.101 * k, 0.008 * k, 0.008 * k, c)
    # left side: one plays
    gx, gy = 0.20, 0.10
    def guitar():
        with p.turned(0.01, 0.585, 24): S([(0.10, 0.018), (0.36, 0.014), (0.36, -0.014), (0.10, -0.018)], '#6b4334', soft=0); S([(0.36, 0.022), (0.415, 0.018), (0.415, -0.018), (0.36, -0.022)], '#4a2f26', soft=0); S([(-0.150, 0.0), (-0.120, 0.075), (-0.045, 0.082), (0.010, 0.052), (0.065, 0.066), (0.112, 0.0), (0.065, -0.066), (0.010, -0.052), (-0.045, -0.082), (-0.120, -0.075)], '#c98a45'); O(0.022, 0, 0.026, 0.026, '#4a2f26'); L([(-0.085, 0), (0.40, 0)], 0.004, '#efe6d2')
        tube([(-0.112, 0.772), (-0.185, 0.640), (-0.035, 0.590)], [0.062, 0.052, 0.040], TE); O(-0.022, 0.588, 0.022, 0.024, SK[4]); O(0.235, 0.672, 0.024, 0.026, SK[4])
    front(gx, gy, 0.98, SK[4], K, 'short', TE, (None, ((0.205, 0.600), (0.235, 0.672))), look=0.6, tilt=-7, laugh=1, held=guitar)
    # the door, all of them behind the table: an old one claps, a bowl goes from hand to hand, tea is poured from high up, a child holds up a cup, an old man tells something
    front(0.862, -0.085, 0.92, SK[2], '#d9d4cc', 'bun', PK, (((-0.150, 0.700), (-0.018, 0.752)), ((0.150, 0.700), (0.020, 0.760))), look=-0.8, tilt=6, glasses=1)
    front(1.092, -0.080, 0.97, SK[1], '#a9762f', 'turban', BG, (((-0.150, 0.690), (-0.080, 0.668)), ((0.172, 0.690), (0.118, 0.772))), look=0.9, tilt=-4, beard='#3a3036'); bowl(1.214, 0.672, 0.120, CR, '#b5533a')
    def pour(): pot(0.255, 0.905, PB, 1.02); L([(0.360, 0.985), (0.371, 0.930), (0.373, 0.650)], 0.008, '#b06a2c')
    front(1.372, 0.075, 0.94, SK[5], '#47708a', 'scarf', MU, (((-0.165, 0.690), (-0.118, 0.650)), ((0.215, 0.800), (0.170, 0.945))), look=0.8, tilt=-5, held=pour)
    front(1.795, 0.005, 0.76, SK[3], K, 'puffs', CR, (((-0.155, 0.740), (-0.112, 0.815)), ((0.130, 0.680), (-0.060, 0.735))), look=-0.8, tilt=7, trim=WI, laugh=1); glass(1.722, 0.612, '#b06a2c', 0.064)
    front(1.985, -0.105, 1.00, SK[2], '#e6e1da', 'bald', '#9aa7ba', (((-0.158, 0.680), (-0.070, 0.662)), ((0.165, 0.690), (0.090, 0.680))), look=-0.8, tilt=4, beard='#e6e1da', glasses=1, wide=1.12)
    # the right side: one brings the big pot, one waves to somebody far off
    def kettle():
        S([(-0.150, 0.690), (0.150, 0.690), (0.140, 0.560), (0.110, 0.530), (-0.110, 0.530), (-0.140, 0.560)], '#56606f'); O(0, 0.692, 0.152, 0.026, '#c9733c'); L([(-0.13, 0.62), (0.13, 0.62)], 0.004, '#8792a3'); [O(m * 0.168, 0.640, 0.022, 0.026, SK[0]) for m in (-1, 1)]
    front(2.250, 0.105, 1.00, SK[0], K, 'afro', CR, (((-0.205, 0.690), (-0.168, 0.640)), ((0.205, 0.690), (0.168, 0.640))), look=0.4, tilt=-3, held=kettle)
    front(2.535, -0.060, 0.93, SK[2], '#a3502f', 'long', WI, (((-0.150, 0.690), (-0.085, 0.685)), ((0.200, 0.840), (0.158, 1.015))), look=0.9, tilt=-6, laugh=1)
    # the back, toward the street: a raised glass, a small one on an arm, one who eats a melon, one with wide arms, an old one with a cup
    front(2.935, -0.075, 0.97, SK[5], '#3f5a80', 'cap', '#c9d3dc', (((-0.200, 0.800), (-0.142, 0.940)), ((0.160, 0.690), (0.090, 0.670))), look=0.7, tilt=-4, beard='#6b4a35', trim=BG); glass(2.797, 0.842, MU, 0.066)
    def small():
        with p.turned(0.150, 0.560, -4, 0.52): S([(-0.10, 0.66), (0.10, 0.66), (0.13, 0.30), (-0.13, 0.30)], MU); O(0, 0.800, 0.095, 0.105, SK[4]); S([(-0.100, 0.80), (-0.09, 0.89), (0, 0.925), (0.09, 0.89), (0.100, 0.80), (0.05, 0.865), (-0.05, 0.865)], K); [O(m * 0.036 - 0.012, 0.800, 0.010, 0.012, INK, o=None) for m in (-1, 1)]; L([(-0.040, 0.750), (-0.012, 0.735), (0.018, 0.750)], 0.0075)
        tube([(0.112, 0.772), (0.235, 0.655), (0.110, 0.640)], [0.062, 0.052, 0.038], '#a9574a'); O(0.095, 0.640, 0.022, 0.022, SK[4])
    front(3.160, 0.095, 0.95, SK[4], K, 'bob', '#a9574a', (((-0.160, 0.690), (-0.110, 0.640)), None), look=0.8, tilt=-7, held=small)
    front(3.430, 0.040, 0.68, SK[2], '#c98a45', 'hat', PB, (((-0.140, 0.700), (-0.055, 0.785)), ((0.140, 0.700), (0.055, 0.785))), look=0.0, held=lambda: (S([(-0.125, 0.855), (0.125, 0.855), (0.085, 0.760), (0, 0.725), (-0.085, 0.760)], '#4f7f4a'), S([(-0.112, 0.856), (0.112, 0.856), (0.074, 0.775), (0, 0.745), (-0.074, 0.775)], '#d9474a'), [O(x, y, 0.005, 0.008, INK, o=None) for x, y in ((-0.05, 0.825), (0.0, 0.800), (0.05, 0.828))], [O(m * 0.118, 0.838, 0.024, 0.026, SK[2]) for m in (-1, 1)]))
    front(3.640, 0.090, 1.03, SK[3], K, 'short', '#d8733f', (((-0.225, 0.790), (-0.265, 0.930)), ((0.215, 0.800), (0.245, 0.945))), look=-0.5, tilt=5, beard=K, laugh=1, wide=1.05)
    front(3.800, -0.120, 0.90, SK[1], '#efebe4', 'bob', '#6f6a94', (((-0.140, 0.720), (-0.030, 0.745)), ((0.140, 0.720), (0.030, 0.745))), look=-0.9, tilt=6, glasses=1); bowl(3.800, 0.548, 0.075, CR)
    # ---- the table: its top, the cloth that falls from it, a woven hem
    d.rectangle([p.to(-0.1, TY + 0.030), p.to(W + 0.1, TY - 0.004)], fill=rgb('#f0e6d2')); d.rectangle([p.to(-0.1, TY - 0.004), p.to(W + 0.1, 0.105)], fill=rgb('#dccdb2')); L([(-0.1, TY + 0.030), (W + 0.1, TY + 0.030)], 0.0048); L([(-0.1, TY - 0.004), (W + 0.1, TY - 0.004)], 0.0048)
    for i in range(26): x = 0.05 + i * 0.150 + J(-0.03, 0.03); l = J(0.10, 0.30); S([(x, TY - 0.012), (x + 0.012, TY - 0.02 - l * 0.5), (x + 0.004, TY - 0.02 - l), (x - 0.010, TY - 0.02 - l * 0.5)], '#c7b595', None)
    for i in range(78): x = i * 0.05 + 0.025; S([(x - 0.017, 0.165), (x, 0.190), (x + 0.017, 0.165), (x, 0.140)], (WI, MU, BG, MU)[i % 4], None, soft=0)
    [L([(-0.1, y), (W + 0.1, y)], 0.0045, WI) for y in (0.205, 0.125)]; d.rectangle([p.to(-0.1, 0.105), p.to(W + 0.1, -0.05)], fill=rgb('#7d2c40')); L([(-0.1, 0.105), (W + 0.1, 0.105)], 0.0048)
    # what stands on it
    Y = TY + 0.006
    def plate(x, w=0.17): O(x, Y + 0.012, w / 2, 0.016, '#f4f0e6'); O(x, Y + 0.013, w * 0.36, 0.009, '#dfe6e6', o=None)
    def salmon(x): plate(x, 0.24); S([(x - 0.100, Y + 0.022), (x - 0.045, Y + 0.052), (x + 0.045, Y + 0.046), (x + 0.082, Y + 0.026), (x + 0.115, Y + 0.052), (x + 0.110, Y + 0.004), (x + 0.080, Y + 0.018), (x + 0.03, Y + 0.008), (x - 0.05, Y + 0.008)], '#d8735a'); O(x - 0.075, Y + 0.030, 0.0045, 0.0045, INK, o=None); [L([(x - 0.03 + q, Y + 0.014), (x - 0.02 + q, Y + 0.044)], 0.003) for q in (0, 0.03, 0.06)]
    def loaf(x): S([(x - 0.075, Y), (x - 0.078, Y + 0.034), (x - 0.04, Y + 0.060), (x + 0.04, Y + 0.060), (x + 0.078, Y + 0.034), (x + 0.075, Y)], '#b9793a'); [L([(x + q, Y + 0.030), (x + q + 0.022, Y + 0.054)], 0.0038, '#e6c48a') for q in (-0.045, -0.01, 0.025)]
    def corn(x): plate(x, 0.15); [S([(x + q - 0.045, Y + 0.020), (x + q, Y + 0.036), (x + q + 0.045, Y + 0.026), (x + q, Y + 0.010)], '#e6bd45') for q in (-0.016, 0.018)]
    def jar(x):      # a jar with field flowers
        for a, h, c in ((-22, 0.15, '#e6e0d2'), (-8, 0.19, MU), (6, 0.16, PK), (20, 0.18, '#e6e0d2'), (32, 0.13, WI)): e = (x + h * math.sin(math.radians(a)), Y + 0.03 + h * math.cos(math.radians(a))); L([(x, Y + 0.04), e], 0.005, '#4f6f4a'); [O(e[0] + 0.013 * math.cos(t), e[1] + 0.013 * math.sin(t), 0.010, 0.010, c, w=0.003) for t in (0, 1.26, 2.51, 3.77, 5.03)]; O(e[0], e[1], 0.007, 0.007, '#8a5a2c', o=None)
        S([(x - 0.026, Y), (x + 0.026, Y), (x + 0.028, Y + 0.060), (x - 0.028, Y + 0.060)], '#a9c4cc', soft=0)
    glass(0.045, Y, MU); loaf(0.330); jar(0.690); bowl(0.862, Y, 0.110, BG, '#e6bd45'); salmon(1.085); glass(1.300, Y, WI); loaf(1.470); bowl(1.640, Y, 0.120, WI, '#8fae5a'); glass(1.900, Y, MU); corn(2.040); glass(2.450, Y, '#b06a2c'); loaf(2.655); bowl(2.810, Y, 0.115, TE, '#d9a27c'); salmon(3.000); jar(3.545); corn(3.690)
    # ---- before the table: on the left side one in a wheelchair, on the right side a girl on her toes, on the back a man on a stool, all from behind; at the door only a dog that hopes, and somebody small who crawled under the cloth
    back(2.385, 0.040, 0.60, SK[1], '#6b3f2a', 'bun', TE, '#c9574a', 'skirt', arms=(((0.150, 0.880), (0.120, 1.010)), ((0.165, 0.860), (0.190, 0.985))), sleeve=0.45, shoes='#efe6d2')
    cx = 0.535; [O(cx + m * 0.150, 0.150, 0.026, 0.128, '#3a3742') or O(cx + m * 0.150, 0.150, 0.010, 0.098, '#a9b0b8') for m in (-1, 1)]
    with p.turned(cx, -0.075, 0, 0.90): tube([(0.112, 0.772), (0.178, 0.680), (0.172, 0.735)], [0.062, 0.050, 0.036], PB); O(0.172, 0.744, 0.022, 0.024, SK[3]); tube([(-0.112, 0.772), (-0.172, 0.640), (-0.160, 0.480)], [0.062, 0.050, 0.038], PB); O(-0.160, 0.470, 0.022, 0.024, SK[3])
    back(cx, -0.075, 0.90, SK[3], K, 'long', PB, '#4a5470', arms=(((0.0, 0.70), (0.0, 0.66)), ((0.0, 0.70), (0.0, 0.66))), sleeve=0.9, order=0); S([(cx - 0.135, 0.075), (cx + 0.135, 0.075), (cx + 0.135, 0.420), (cx - 0.135, 0.420)], '#3f4656', soft=0); [L([(cx + m * 0.135, 0.07), (cx + m * 0.135, 0.475), (cx + m * 0.160, 0.485)], 0.012, '#8d949d', soft=0) for m in (-1, 1)]; L([(cx - 0.12, 0.25), (cx + 0.12, 0.25)], 0.004, '#6b7486')
    def stool(x, H, *a, **k):
        [L([(x + m * 0.075, 0.33), (x + m * 0.100, 0.035)], 0.020, '#7a4a2c') for m in (-1, 1)]; L([(x - 0.090, 0.150), (x + 0.090, 0.150)], 0.014, '#7a4a2c'); f = 0.335 - 0.50 * H
        with p.inside([(x - 0.4, 0.325), (x + 0.4, 0.325), (x + 0.4, 1.4), (x - 0.4, 1.4)]): pass
        keep = p.im.crop((0, int(p.to(0, 0.325)[1]), p.W, p.H)); back(x, f, H, *a, **k); p.im.paste(keep, (0, int(p.to(0, 0.325)[1]))); O(x, 0.325, 0.110, 0.022, '#9a6238')
    stool(3.215, 0.92, SK[5], '#8a8f96', 'cap', '#4f6a86', '#4a5470', arms=(((0.175, 0.680), (0.140, 0.590)), ((0.170, 0.690), (0.115, 0.625))), sleeve=0.92)
    d = ImageDraw.Draw(p.im)
    def dog(x, f, c, c2):
        P = lambda *q: [(x + a * f, b) for a, b in q]; L(P((0.115, 0.075), (0.175, 0.090), (0.195, 0.150)), 0.020, c); S(P((-0.055, 0.035), (-0.060, 0.170), (-0.075, 0.250), (-0.020, 0.300), (0.050, 0.235), (0.110, 0.140), (0.125, 0.060), (0.095, 0.035)), c); S(P((-0.055, 0.300), (-0.120, 0.285), (-0.150, 0.310), (-0.140, 0.335), (-0.085, 0.350), (-0.055, 0.385), (0.000, 0.380), (0.020, 0.330), (-0.005, 0.285)), c); S(P((-0.010, 0.385), (0.030, 0.375), (0.045, 0.310), (0.015, 0.300), (-0.005, 0.335)), c2); O(x - 0.146 * f, 0.326, 0.009, 0.008, INK, o=None); O(x - 0.070 * f, 0.345, 0.0055, 0.0065, INK, o=None); L(P((0.040, 0.040), (0.035, 0.100), (0.075, 0.130)), 0.0042); S(P((-0.075, 0.030), (-0.035, 0.030), (-0.030, 0.140), (-0.062, 0.140)), c); O(x + 0.068 * f, 0.185, 0.036, 0.028, c2, 20, o=None)
    dog(3.640, 1, '#4a434c', '#7a707a'); dog(1.530, -1, '#d9b98a', '#8a5a36')
    S([(1.010, 0.106), (1.045, 0.165), (1.105, 0.190), (1.165, 0.160), (1.200, 0.106)], '#5a2233'); [(tube([(1.080 + q, 0.130), (1.066 + q * 1.5, 0.075), (1.050 + q * 1.9, 0.052)], [0.046, 0.040, 0.032], '#e8c25a'), [L([(1.066 + q * 1.5 - 0.020, y), (1.066 + q * 1.5 + 0.020, y + 0.004)], 0.006, WI) for y in (0.082, 0.100)], O(1.042 + q * 2.1, 0.040, 0.030, 0.018, '#efe6d2', 10)) for q in (0.0, 0.052)]
    # ---- the steel below the film: slits for air, the seam of the door, wear at the lowest edge
    for x0 in (0.338, 0.435, 0.537, 0.634):
        for i in range(15): x, y = FX + x0, 0.155 + i * 0.0215; q = lambda a, b, c, k: d.polygon([p.to(x + a, y + b), p.to(x + 0.070 - a, y + b), p.to(x + 0.070 - a, y + c), p.to(x + a, y + c)], fill=tuple(int(v * k + (255 if k > 1 else 0) * 0.10) for v in p.im.getpixel((int(p.to(x + 0.035, y + 0.006)[0]), int(p.to(x + 0.035, y + 0.006)[1]))))); q(0.002, 0.010, 0.0145, 1.05); q(0.0, 0.0, 0.0065, 0.62)
    A = p.arr(); y, x = np.mgrid[0:p.H, 0:p.W] / p.k; y = H - y; A *= (1 - 0.30 * np.exp(-y / 0.035) - 0.10 * np.exp(-y / 0.16))[..., None]; p.put(A)
