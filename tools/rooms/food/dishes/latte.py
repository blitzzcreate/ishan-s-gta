# Coffee with milk in a wide cup, a tulip poured on it; the saucer is a thing of its own (the cup is lifted, the saucer stays).
from larder import *; from wares import *

def tulip():      # five pushes of milk one behind the other, a heart in front, and the stream drawn through all of them
    o = [('drop', 0.0, -0.18, 0.16, 0.0)]; y = -0.30
    for i, (r, w) in enumerate(((0.42, 0.0), (0.33, 0.034), (0.30, 0.036), (0.28, 0.038), (0.25, 0.042))): o += ([('drop', 0.012 * (-1) ** i, y, math.sqrt(2 * r * w + w * w), 0.0)] if w else []) + [('drop', 0.012 * (-1) ** i, y, r, 1.0)]; y += 0.012 * i      # (a brown line w wide between two pushes)
    return o + [('drop', 0.0, -0.40, 0.06, 1.0), ('pull', 0.0, 0.0, math.pi / 2, 0.42, 0.030)]

def crema(name, base, light, art=None, bubbles=0.4):      # the face of a coffee: brown foam, a paler ring where it touches the cup, small bubbles. art: a raster 0..1 of milk
    s = Surf(name); x, y, _ = s.xyz(); n = s.noise(7, 5, 0.6, dist=1.2); f = s.noise(1.3, 3, seed=2); q = (x * x + y * y) ** 0.5; c = s.mix(base, light, n.step(0.3, 0.8) * 0.7 + f.step(0.4, 0.8) * 0.2); k = s.cells(1.5, seed=4); b = k.step(0.25, 0.18) * s.noise(8, 2, seed=5).step(0.55, 0.62) * bubbles; return s, c, b, q, f

def make():
    D = Dish('latte', 512, 2); W = paint('#eef0ea', 0.12); C = Cup(D, 'latte', W, 54.5, '#a8713f', gap=0.1, n=36, top=False); D.C['ware'].objects['liquid'].hide_render = False; ear(D, 'ear', (48.4, 50), (40, 20), 25, W, '', side=0)
    R = C.R * MM; z = 54.5 * MM; n = 260; V, F, q, a = disc(R + 0.0002, n, 0.0); d = q * C.R; V[:, 2] = z + (0.9 * smooth(C.R - 2.4, C.R, d) + 0.10 * noise(V, 12 * MM, 3) * smooth(1, 0.8, q)) * MM
    A = marble(512, tulip()); g = (np.arange(512) + 0.5) / 512 * 2 - 1; f = Floor(1.0, 512); art = f.at(V[:, 0] / R / 0.94, V[:, 1] / R / 0.94, A.T); soft = f.blur(0.012, A.T); edge = f.at(V[:, 0] / R / 0.94, V[:, 1] / R / 0.94, soft); art = np.where(np.hypot(V[:, 0], V[:, 1]) / R < 0.94, 0.75 * art + 0.25 * edge, 0)
    s, c, b, _, h = crema('face', '#8a4f22', '#b57a42'); m = s.attr('art'); rim = s.attr('rim'); c = s.mix(c, '#c99a63', rim * 0.8); w = s.mix('#f3e6d0', '#e9d2b0', h.step(0.45, 0.8) * 0.5); c = s.mix(c, w, (m + (s.noise(0.8, 2, seed=8) - 0.5) * 0.22).step(0.36, 0.62)); c = s.mix(c, '#5c3214', b * (1 - m)); s.out(c, 0.30 - b * 0.1 + h * 0.08, bump=m * 0.10 - b * 0.12 + h * 0.03, sss=0.5, depth=1.0, tint=(1, 0.7, 0.45)); o = D.hi('face', (V, F), s.m, art=art, rim=smooth(C.R - 3.2, C.R - 0.8, d))
    L = lathe(np.array([[r, z] for r, z in ((0, 54.5), (C.R * 0.5, 54.5), (C.R - 2.4, 54.5), (C.R - 0.9, 54.9), (C.R, 55.4))])[::-1] * MM, 44); D.lo('foam', L, src=o, out=1.0, deep=2.0, U=L[0][L[1]][..., :2], back=True, tint=('foam', '#ffffff'))
    D.meta.update(eat='drink', grip=0.05, steam=[0, 0, 0.065], handle=[0.07, 0, 0.036]); return D
