# store_things.py [name ...]: what stands in the middle of stores that sell clothes and shoes: racks one can walk round, tables, plinths, a gondola of shelves. Without a name: all of them.
# They stand in dozens of stores, in the wood (slot wood), the metal (slot metal) and the stone (slot tile) of each; garments/store.py puts them down and says what lies on them.
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import plib, parts as Q
T = {}


def thing(what, solid=None):
    def f(b): T[b.__name__] = (what, b, solid); return b
    return f


class Shop(Q.At):
    def __init__(A, p): super().__init__(p); A.wood = p.mat('wood_oak', tint='#d2b48c', slot='wood'); A.metal = p.paint('#1d1e20', 0.4, 0.7, slot='metal'); A.stone = p.paint('#e9e6df', 0.55, slot='tile'); A.foot = p.paint('#17181a', 0.6)
    def slim(A, a0, b0, c0, a1, b1, c1, m, grain=None): V = [(x, y, z) for x in (a0, a1) for y in (b0, b1) for z in (c0, c1)]; return A.mesh('b', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, grain=grain)
    def square(A, pts, w, m): [A.slim(min(a[0], b[0]) - w / 2, min(a[1], b[1]) - w / 2, min(a[2], b[2]) - w / 2, max(a[0], b[0]) + w / 2, max(a[1], b[1]) + w / 2, max(a[2], b[2]) + w / 2, m) for a, b in zip(pts, pts[1:])]      # square tube along the axes


@thing('clothes rail that stands by itself, 1.5 m long, 1.42 high', [[-0.76, -0.24, 0.76, 0.24, 1.42]])
def fx_rail(A):
    for s in (-1, 1): x = s * 0.74; A.square([(x, 0, 0.03), (x, 0, 1.42)], 0.025, A.metal); A.slim(x - 0.0125, -0.24, 0.0, x + 0.0125, 0.24, 0.025, A.metal)
    A.pipe('rail', [(-0.74, 0, 1.42), (0.74, 0, 1.42)], 0.0125, A.metal, 8, res=1); A.square([(-0.74, 0, 0.16), (0.74, 0, 0.16)], 0.02, A.metal)


@thing('rack with four arms, one to each side', [[-0.5, -0.5, 0.5, 0.5, 1.4]])
def fx_four(A):
    A.square([(0, 0, 0.02), (0, 0, 1.40)], 0.038, A.metal)
    for i in range(4):
        q = A.at(0, 0, 180 + 90 * i); z = 1.36 - 0.08 * (i % 2); q.pipe('arm', [(0, 0, z), (0, -0.50, z), (0, -0.515, z + 0.022)], 0.010, A.metal, 6, res=1); V = [(-0.02, 0, 0), (0.02, 0, 0), (0.02, -0.44, 0), (-0.02, -0.44, 0), (-0.02, 0, 0.022), (0.02, 0, 0.022), (0.02, -0.44, 0.010), (-0.02, -0.44, 0.010)]; q.mesh('leg', V, [(4, 5, 6, 7)[::-1], (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], A.metal)


@thing('round clothes rack', [[-0.5, -0.5, 0.5, 0.5, 1.3]])
def fx_ring(A):
    n = 28; A.pipe('ring', [(0.46 * math.cos(math.tau * i / n), 0.46 * math.sin(math.tau * i / n), 1.30) for i in range(n)], 0.0125, A.metal, 6, res=1, cyclic=True); A.square([(0, 0, 0.02), (0, 0, 1.30)], 0.03, A.metal)
    for i in range(4): a = math.tau * i / 4; c, s = math.cos(a), math.sin(a); A.pipe('spoke', [(0, 0, 1.30), (0.46 * c, 0.46 * s, 1.30)], 0.008, A.metal, 5, res=1); A.pipe('leg', [(0, 0, 0.10), (0.42 * c, 0.42 * s, 0.012)], 0.011, A.metal, 5, res=1)


@thing('table 1.80 x 0.85 with a board below', [[-0.9, -0.425, 0.9, 0.425, 0.78]])
def fx_table(A):
    A.box('top', -0.90, -0.425, 0.74, 0.90, 0.425, 0.78, A.wood, 0.003, 0); A.slim(-0.86, -0.385, 0.115, 0.86, 0.385, 0.14, A.wood, 0)
    for x in (-0.875, 0.875):
        for y in (-0.40, 0.40): A.square([(x, y, 0.015), (x, y, 0.725)], 0.03, A.metal)
    A.square([(-0.875, -0.40, 0.725), (0.875, -0.40, 0.725)], 0.03, A.metal); A.square([(-0.875, 0.40, 0.725), (0.875, 0.40, 0.725)], 0.03, A.metal); [A.square([(x, -0.40, 0.725), (x, 0.40, 0.725)], 0.03, A.metal) for x in (-0.875, 0.875)]


@thing('low table 1.50 x 0.70 on a steel frame', [[-0.75, -0.35, 0.75, 0.35, 0.52]])
def fx_low(A):
    A.box('top', -0.75, -0.35, 0.485, 0.75, 0.35, 0.52, A.wood, 0.003, 0)
    for x in (-0.70, 0.70): A.square([(x, -0.32, 0.012), (x, 0.32, 0.012)], 0.024, A.metal); [A.square([(x, y, 0.012), (x, y, 0.473)], 0.024, A.metal) for y in (-0.32, 0.32)]; A.square([(x, -0.32, 0.473), (x, 0.32, 0.473)], 0.024, A.metal)


@thing('round table 1.30 on a drum', [[-0.58, -0.58, 0.58, 0.58, 0.76]])
def fx_round(A): A.turn('top', [[0.0, 0.715], [0.60, 0.715], [0.645, 0.722], [0.65, 0.735], [0.65, 0.752], [0.644, 0.76], [0.0, 0.76]], 0, 0, 0, A.wood, 40); A.turn('drum', [[0.30, 0.0], [0.30, 0.015], [0.27, 0.02], [0.27, 0.715]], 0, 0, 0, A.stone, 28)


@thing('plinth 1.60 x 0.80, 0.80 high', [[-0.8, -0.4, 0.8, 0.4, 0.8]])
def fx_block(A): A.box('block', -0.80, -0.40, 0.04, 0.80, 0.40, 0.80, A.stone, 0.004); A.slim(-0.77, -0.37, 0, 0.77, 0.37, 0.04, A.foot)


@thing('low plinth 1.60 x 0.80, 0.45 high', [[-0.8, -0.4, 0.8, 0.4, 0.45]])
def fx_block_low(A): A.box('block', -0.80, -0.40, 0.04, 0.80, 0.40, 0.45, A.stone, 0.004); A.slim(-0.77, -0.37, 0, 0.77, 0.37, 0.04, A.foot)


@thing('shelves in the middle of a room, open to both sides, 1.50 wide, 1.38 high', [[-0.75, -0.39, 0.75, 0.39, 1.38]])
def fx_gondola(A):
    A.box('top', -0.75, -0.39, 1.35, 0.75, 0.39, 1.38, A.wood, 0.003, 0); [A.slim(x, -0.38, 0, x + 0.025, 0.38, 1.35, A.wood, 2) for x in (-0.75, 0.725)]; A.slim(-0.725, -0.006, 0.10, 0.725, 0.006, 1.35, A.wood, 0); [A.slim(-0.725, -0.38, z - 0.022, 0.725, 0.38, z, A.wood, 0) for z in (0.14, 0.56, 0.98)]; A.slim(-0.725, -0.34, 0, 0.725, 0.34, 0.118, A.foot)


@thing('wooden bin on legs for what is on sale, 1.50 x 0.80', [[-0.75, -0.4, 0.75, 0.4, 0.86]])
def fx_bin(A):
    A.slim(-0.72, -0.37, 0.62, 0.72, 0.37, 0.64, A.wood, 0); [A.box('side', -0.75, y, 0.58, 0.75, y + 0.022, 0.86, A.wood, 0.003, 0) for y in (-0.40, 0.378)]; [A.box('end', x, -0.378, 0.58, x + 0.022, 0.378, 0.86, A.wood, 0.003, 1) for x in (-0.75, 0.728)]
    for x in (-0.70, 0.70):
        for y in (-0.35, 0.35): A.square([(x, y, 0.02), (x, y, 0.62)], 0.045, A.wood)


if __name__ == '__main__':
    for name in sys.argv[1:] or T: what, f, solid = T[name]; p = plib.P(name); f(Shop(p)); p.save(what, solid=solid or (), look=False)
