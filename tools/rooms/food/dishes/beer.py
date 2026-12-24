# A pint of lager with its head of foam.
from larder import *; from wares import *

def foamy(name='foam', c='#fcf5e4', d='#ecdcb8'):
    s = Surf(name); a, b = s.cells(1.7, 'SMOOTH_F1', s.warp(0.5, 2)), s.cells(0.75, 'SMOOTH_F1', seed=3); e = s.attr('edge'); n = s.noise(9, 3); big = s.cells(3.4, seed=6).step(0.42, 0.30) * s.attr('edge'); c = s.mix(s.mix(d, c, (a * 0.7 + b * 0.5).step(0.05, 0.40)), d, big * 0.7); return s.out(c, 0.5, bump=-(1 - a.step(0.0, 0.5)) * 0.22 - (1 - b.step(0, 0.5)) * 0.10 + n * 0.6 - big * 0.5, sss=0.8, depth=3.0, tint=(1, 0.95, 0.85))

def head(D, C, kind, z0, z1, crown=3.0, gap=0.15, n=32, c='#fcf5e4', d='#ecdcb8', weight=1.0):      # foam from z0 to z1 (mm) and a little dome on top
    f = lambda m: arc([[C.r(z0) - gap, z0], [C.r((z0 + z1) / 2) - gap, (z0 + z1) / 2], [C.r(z1) - gap, z1 - 0.4], [C.r(z1) - 1.6, z1 + crown * 0.25], [C.r(z1) * 0.7, z1 + crown * 0.8], [C.r(z1) * 0.3, z1 + crown], [0, z1 + crown]], m); P = f(12); V, F = lathe(P * MM, 200); q = np.hypot(V[:, 0], V[:, 1]) / MM; V = V + np.array([0, 0, 1]) * ((np.clip(2.6 * fbm(V, 24 * MM, 3, seed=3) + 0.8 * noise(V, 8 * MM, 6), -2.4, 2.4) * smooth(C.r(z1) + 0.5, C.r(z1) - 4, q) + 1.3 * smooth(1.9, 0.5, cells(V, 3.6 * MM, 8)[0] / MM) * smooth(C.r(z1) - 7.5, C.r(z1) - 3, q)) * (V[:, 2] > z1 * MM + 0.0002) * MM)[:, None]; o = D.hi('head', (V, F), foamy(c=c, d=d), edge=np.maximum(smooth(C.r(z1) - 6, C.r(z1) - 1, q) * (V[:, 2] > (z1 - 1) * MM), smooth(z0 + 6, z0, V[:, 2] / MM) * 0.8)); Q = f(1); Q = np.concatenate([Q[:3], Q[3:]]); S = lathe(Q * MM, n); D.lo('foam', S, src=o, out=1.2, deep=3, back=True, weight=weight, tint=('foam', '#ffffff'), sharp=60, up=1.0)

def make():
    D = Dish('beer', 256, 71); C = Cup(D, 'pint', glass(), 122, '#d98a14', n=32, top=False, skin=0.0); head(D, C, 'pint', 121.6, 144, 8.0); D.meta.update(eat='drink', grip=0.036, hold=0.07); return D
