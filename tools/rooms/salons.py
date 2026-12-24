# What the salons in the mall have in common (rooms/m_salon_8.py, m_brow_arc.py, m_organic_nail_bar.py, m_skinspirit.py, m_inspa.py): places before a mirror, basins, nail polish by the hundred, a wall of small shelves, treatment rooms behind doors.
import math
import parts as P, beauty as B, dining as D, stores as S
from parts import At
POLISH = ['#b3122a', '#e0405a', '#f19ab0', '#f6d5d2', '#7a1f3c', '#3b1a2e', '#c9582f', '#f0a04a', '#e9d37a', '#5f9a6a', '#2f5f6b', '#3b6fb0', '#8a7cc0', '#d9c6b0', '#9a8f88', '#1c1c20']


def place(K, A, a, frame, shelf, w=0.86, z0=0.92, hh=1.15, chair='chair_styling', id=None, clerk=False, led=None, off=0.98, lm=420, k=3500, deep=0.30, mark=True):      # one place on a wall (A: its place on it, a: where along it): a framed mirror, a board under it, a chair, whoever sits there and whoever works on them
    B.looking(A, a, z0 + hh / 2, w, hh, -0.004, frame, 0.03, mark); A.box('shelf', a - w / 2 - 0.04, -deep, z0 - 0.14, a + w / 2 + 0.04, 0, z0 - 0.10, shelf, 0.004, 0); led and [A.box('led', a + s * (w / 2 + 0.03) - 0.012, -0.022, z0 + 0.05, a + s * (w / 2 + 0.03) + 0.012, -0.010, z0 + hh - 0.05, led, 0) for s in (-1, 1)]
    A.lamp('panel', a, -0.06, z0 + hh + 0.02, lm=lm, k=k, w=w, d=0.05, aim=(a, -off, 1.1)); p = A.p(a, -off); g = A.deg(0); K.put(chair, p.x, p.y, h=g); q = A.p(a + 0.72, -off)
    if id: K.mark('seat', p.x, p.y, 0.50, g, sort='chair', role='client', at=[round(q.x, 3), round(q.y, 3)], id=id); s = A.p(a - 0.45, -off - 0.62); clerk and K.mark('stand', s.x, s.y, 0, (g + 25) % 360, role='clerk', at_seat=id)
    for n, u, c in (('brush_cups', -0.28, '#1b1b1c'), ('bt_mist', 0.24, '#2b2b30')): A.put(n, a + u, -0.13, z0 - 0.10, solid=False, tint=c, s=0.95)


def polish(K, name='polish_row'):      # ten bottles of nail polish side by side, each another color 0.30
    import random; r = random.Random(8)
    def f(A):
        c = K.paint('#17171a', 0.35); M = [K.paint(q, 0.12, coat=0.6) for q in POLISH]
        for i in range(10): x = (i - 4.5) * 0.030; A.prism('glass', 2, [(x - 0.011, -0.011), (x + 0.011, -0.011), (x + 0.011, 0.011), (x - 0.011, 0.011)], 0, 0.038, M[r.randrange(16)], 0, caps=(0, 1)); A.prism('cap', 2, [(x - 0.007, -0.007), (x + 0.007, -0.007), (x + 0.007, 0.007), (x - 0.007, 0.007)], 0.038, 0.074, c, 0, caps=(0, 1))
    return P.own(K, name, f, lm=0)


def cubes(A, a0, a1, z0, z1, n, m, deep, mat, back=None, t=0.022):      # a wall of open boxes, n wide and m high. -> their floors: [(a0, a1, z), ...]
    w, h = (a1 - a0) / n, (z1 - z0) / m; [A.box('post', a0 + i * w - t / 2, -deep, z0, a0 + i * w + t / 2, 0, z1, mat, 0.0015, 2) for i in range(n + 1)]; [A.box('board', a0 - t / 2, -deep, z0 + j * h - t / 2, a1 + t / 2, 0, z0 + j * h + t / 2, mat, 0.0015, 0) for j in range(m + 1)]; back and A.face('back', a0, z0, a1, z1, -0.004, back); A.block(a0, -deep, a1, 0, z1); return [(a0 + i * w + t, a0 + (i + 1) * w - t, z0 + j * h + t / 2) for j in range(m) for i in range(n)]


def partition(K, x0, y0, x1, y1, h, mat, t=0.10): K.box('partition', x0, y0, 0, x1, y1, h, mat); K.block(x0, y0, x1, y1, h)      # a wall in the room
