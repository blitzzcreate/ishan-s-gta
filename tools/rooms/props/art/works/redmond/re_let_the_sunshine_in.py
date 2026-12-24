# A crosswalk that is one picture, of colored sheets melted onto the roadway: a sun that stands well off the middle, over toward the north-east, and wheels across the whole street: zones of color in ever wider arcs, yellow, red, green, blue, violet, each cut by bent arms that change from light to dark from one zone to the next.
# Whoever comes from the south walks out of the violet toward the light. The layout is ours from the first line on: where the sun stands, zones, number of arms, their bend, the flames round the disk and the borders at both curbs come from the rules below.
# Tires have dulled it in their tracks, the joints of the concrete have broken through.
import math
import numpy as np
from PIL import Image, ImageDraw
SIZE, PX, SEED = (4.9, 7.52), 80, 3
RED, DRED, YEL, GRN, BLU, VIO, ROSE, SKY, BRN, BLK, PALE = '#c4452f', '#8d2630', '#d39628', '#1c8576', '#1d569b', '#4d2a5c', '#d56f86', '#4f97cf', '#6e3726', '#1f1d22', '#b3b8b9'
CX, CY = 3.34, 5.16                                   # where the sun lies
DRIFT = [(0, 0), (-0.06, -0.05), (-0.10, -0.16), (-0.22, -0.24), (-0.30, -0.42)]      # each ring round it has its middle a bit farther off, so the zones run wide on one side and narrow on the other
ZONES = [(1.02, 1.52, YEL, RED), (1.52, 2.08, RED, DRED), (2.08, 2.84, '#2f9f8c', GRN), (2.84, 3.78, SKY, BLU), (3.78, 9.0, '#7a5290', VIO)]      # from, to (meters from the middle), light and dark
ARMS, TWIST = 13, 0.40                                # so many pairs of arms, and how far they bend, in radians a meter
def paint(p):
    r, (W, H) = p.r, SIZE; J = lambda *q: r.uniform(*q); rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4'); yy, xx = np.mgrid[0:p.H, 0:p.W].astype('f4'); X, Y = xx / p.k, H - yy / p.k
    R, T = np.hypot(X - CX, Y - CY), np.arctan2(Y - CY, X - CX); A = np.zeros((p.H, p.W, 3), 'f4') + rgb(YEL)
    # the arms: broad and narrow in turn, bent like smoke; each zone turns their two tones about
    def light(R, T, z): a = (T - TWIST * (R - 1.0)) / (2 * math.pi) * ARMS; f = a - np.floor(a); k = np.floor(a) % 3; w = np.where(k == 0, 0.62, np.where(k == 1, 0.40, 0.50)); return (f < w) != (z % 2 == 1)
    off = [np.hypot(X - CX - dx, Y - CY - dy) for dx, dy in DRIFT]
    for z, (a, b, hell, dark) in enumerate(ZONES): m = off[z] >= a; l = light(R, T, z); A[m & l] = rgb(hell); A[m & ~l] = rgb(dark)
    for z in range(1, 5): A[np.abs(off[z] - ZONES[z][0]) < 0.020] = rgb(BLK)      # a thin black line between two zones, like the lead of a window
    # the disk: yellow, on deep violet, with seventeen flames, long and short, that lean the way the arms turn; in it rings that lie a little off its middle
    A[R < 1.02] = rgb('#3f2452'); n = 17; a = T / (2 * math.pi) * n; f = (a - np.floor(a) + 0.55 * (R - 0.62) / 0.36) % 1; flame = (R >= 0.60) & (R < 0.62 + 0.34 * np.where(np.floor(a) % 2 == 0, 1.0, 0.70) * (1 - np.abs(2 * f - 1)) ** 0.8); A[flame] = rgb(YEL); A[(R < 1.040) & (R > 1.000)] = rgb(BLK); A[R < 0.63] = rgb(YEL)
    for q, d, c in ((0.47, 0.14, '#e2723a'), (0.34, 0.105, YEL), (0.24, 0.08, ROSE), (0.155, 0.055, YEL)): A[np.hypot(X - CX - d * 0.8, Y - CY + d * 0.6) < q] = rgb(c)
    # a border at both curbs: steps of three colors, wide and narrow, as one enters and leaves
    for lo, hi, up in ((0.0, 0.62, 1), (H - 0.62, H, -1)):
        m = (Y >= lo) & (Y < hi); v = (Y - lo) if up > 0 else (hi - Y); A[m] = rgb(PALE); u = (X - 0.30) / 0.615; t = np.abs((u + (0.5 if up < 0 else 0)) % 1 - 0.5) * 2; k = np.floor(u + (0.5 if up < 0 else 0)).astype(int)
        for q, C in ((0.54, (BLU, RED, GRN, VIO)), (0.36, (YEL, SKY, ROSE, YEL)), (0.18, (BLK, BRN, BLK, DRED))): s = m & (v < q * (1 - t * 0.98)); [A.__setitem__(s & (k % 4 == i), rgb(c)) for i, c in enumerate(C)]
        A[(np.abs(Y - (hi if up > 0 else lo)) < 0.022)] = rgb(BLK)
    for x in (0, W - 0.30): A[(X >= x) & (X < x + 0.30)] = rgb('#cbcbc2')      # white lines along both edges
    g = A.mean(2, keepdims=True); gray = np.array([118, 117, 113], 'f4'); big, mid, fine = (np.asarray(p.noise(m, s), 'f4')[..., None] for m, s in ((1.1, 1), (0.22, 2), (0.05, 3))); A *= 0.92 + 0.16 * big
    # four tracks of tires along the street: grayer, with streaks
    st = np.asarray(Image.fromarray(np.random.default_rng(4).random((160, 5)).astype('f4')).resize((p.W, p.H), Image.Resampling.BICUBIC))[..., None]
    t = sum(np.exp(-((Y - y) / 0.24) ** 2) for y in (1.02, 2.72, 4.80, 6.50))[..., None]; A += (g * 0.55 + gray * 0.35 - A) * np.clip(t * (0.20 + 0.28 * st + 0.12 * mid), 0, 0.55)
    # joints: sheets of the paint, slabs of the concrete below; fine cracks that start at them; chips along them
    for y, w, q in ((1.86, 0.005, 0.28), (3.04, 0.007, 0.45), (5.22, 0.005, 0.25), (3.76, 0.009, 0.58), (6.30, 0.005, 0.28)): A *= (1 - q * np.clip(1.4 - np.abs(Y - y + 0.012 * (mid[..., 0] - 0.5)) / w, 0, 1) * (0.55 + 0.45 * (big[..., 0] > 0.35)))[..., None]
    A *= (1 - 0.5 * np.clip(1.4 - np.abs(X - 3.30 + 0.015 * (mid[..., 0] - 0.5)) / 0.007, 0, 1))[..., None]
    for _ in range(9):
        x, y, a = J(0.3, 4.6), r.choice((3.04, 3.76, 6.30, 1.86)), r.choice((80, 100, 260, 280)) + J(-25, 25); m = Image.new('L', (p.W, p.H), 0); P = [(x, y)]
        for _ in range(9): a += J(-28, 28); x += 0.07 * math.cos(math.radians(a)); y += 0.07 * math.sin(math.radians(a)); P.append((x, y))
        ImageDraw.Draw(m).line([p.to(*q) for q in P], fill=150, width=max(1, int(0.006 * p.k))); A *= 1 - (np.asarray(m, 'f4') / 255 * 0.55)[..., None]
    e = np.minimum.reduce([np.abs(Y - y) for y in (3.04, 3.76)] + [np.abs(X - 3.30), Y, H - Y]); c = (np.asarray(p.noise(0.07, 6)) + 0.33 * np.exp(-e / 0.04) > 1.10)[..., None]; A = np.where(c, gray * (0.9 + 0.2 * fine), A)
    p.put(240 * (np.clip(A, 0, 255) / 255) ** 1.25)
