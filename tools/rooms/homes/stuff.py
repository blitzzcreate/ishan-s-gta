# stuff.py: small personal things for the homes, built where they stand: what lies on tables, hangs on walls, stands in racks and corners. S = Stuff(K, H): every call sets one thing down and gives back what it is made of.
# What the library has goes through S.lib(name, ...), which leaves out what is not there yet instead of putting a gray box.
import math, json, random
import numpy as np
from mathutils import Matrix, Vector
from kit import LIB, D2R
from soft import Grid, lay, flat


class Stuff:
    def __init__(S, K, H): S.K, S.H, S.r = K, H, random.Random(11); S.missing = []

    def lib(S, name, x, y, z=0.0, h=180, s=1.0, solid=True, **tag):
        if (LIB / 'props' / name / 'prop.blend').exists() or name in [k[5:] for k in S.K.kept]: return S.K.put(name, x, y, z, h, s, solid, **tag)
        if name not in S.missing: S.missing.append(name); print('(%s is not in the library yet: left out)' % name)

    def move(S, objs, x, y, z, rz=0.0, rx=0.0, ry=0.0):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz * D2R, 4, 'Z') @ Matrix.Rotation(ry * D2R, 4, 'Y') @ Matrix.Rotation(rx * D2R, 4, 'X'); [o.data.transform(M) for o in objs]; return objs

    # ------------------------------------------------------------------------- to eat and drink from
    def mug(S, x, y, z, mat, rz=30, r=0.041, h=0.095, full=None):
        K = S.K; o = [K.turn('mug', [[r * 0.86, 0], [r * 0.95, 0.004], [r, 0.02], [r, h - 0.002], [r - 0.002, h], [r - 0.004, h - 0.002], [r - 0.004, 0.012], [0.001, 0.008]], 0, 0, 0, mat, 24), K.pipe('ear', [(r - 0.002, 0, h * 0.82), (r + 0.024, 0, h * 0.80), (r + 0.030, 0, h * 0.5), (r + 0.017, 0, h * 0.24), (r - 0.002, 0, h * 0.2)], 0.0052, mat, 8)]
        if full: o.append(K.turn('drink', [[0.001, h * 0.72], [r - 0.004, h * 0.72]][::-1], 0, 0, 0, full, 20))
        return S.move(o, x, y, z, rz)
    def bowl(S, x, y, z, mat, r=0.075, h=0.06): return S.move([S.K.turn('bowl', [[r * 0.42, 0], [r * 0.45, 0.005], [r * 0.7, h * 0.35], [r * 0.93, h * 0.8], [r, h], [r - 0.004, h], [r * 0.88, h * 0.78], [r * 0.62, h * 0.33], [0.001, h * 0.16]], 0, 0, 0, mat, 28)], x, y, z)
    def plate(S, x, y, z, mat, r=0.12, rx=0, ry=0, rz=0, lift=0.0): return S.move([S.K.turn('plate', [[r * 0.55, 0], [r * 0.62, 0.003], [r * 0.92, 0.014], [r, 0.019], [r, 0.022], [r * 0.90, 0.018], [r * 0.60, 0.007], [0.001, 0.006]], 0, 0, lift, mat, 32)], x, y, z, rz, rx, ry)
    def glass(S, x, y, z, r=0.034, h=0.115, fill=0.0, mat=None):
        K = S.K; g = mat or K.glass('#eef4f3'); o = [K.turn('glass', [[r * 0.82, 0], [r * 0.9, 0.003], [r, h], [r - 0.0018, h], [r * 0.82, 0.010], [0.001, 0.009]], 0, 0, 0, g, 24)]
        if fill: o.append(K.turn('water', [[r * 0.80, 0.0105], [r * 0.93, h * fill], [0.001, h * fill]], 0, 0, 0, K.glass('#dfeaea'), 20))
        return S.move(o, x, y, z)
    def bottle(S, x, y, z, glass='#5a3a1c', label=None, cap=None, h=0.232, r=0.0305, lie=None):
        K = S.K; o = [K.turn('bottle', [[r * 0.8, 0.0], [r, 0.006], [r, h * 0.56], [r * 0.92, h * 0.64], [r * 0.5, h * 0.76], [r * 0.42, h * 0.95], [r * 0.48, h * 0.955], [r * 0.48, h * 0.985], [r * 0.40, h]], 0, 0, 0, K.paint(glass, 0.08, coat=0.6), 20)]
        if label: o.append(K.turn('label', [[r + 0.0004, h * 0.16], [r + 0.0004, h * 0.50]], 0, 0, 0, K.paint(label, 0.6), 20))
        if cap: o.append(K.turn('cap', [[r * 0.5, h * 0.955], [r * 0.52, h * 1.0], [0.001, h * 1.004]], 0, 0, 0, K.paint(cap, 0.3, 0.6), 14))
        return S.move(o, x, y, z + (r if lie is not None else 0), lie or 0, 90 if lie is not None else 0)
    def can(S, x, y, z, color, band='#e9e6de', lie=None):
        K = S.K; r, h = 0.0325, 0.122; o = [K.turn('can', [[0.024, 0], [r, 0.008], [r, h - 0.013], [0.0265, h - 0.002], [0.0265, h], [0.0245, h], [0.0245, h - 0.005], [0.001, h - 0.005]], 0, 0, 0, K.paint('#c7c9cc', 0.28, 1.0), 24), K.turn('print', [[r + 0.0003, 0.010], [r + 0.0003, h - 0.015]], 0, 0, 0, K.paint(color, 0.32, 0.4), 24), K.turn('band', [[r + 0.0006, 0.045], [r + 0.0006, 0.078]], 0, 0, 0, K.paint(band, 0.4), 24)]; return S.move(o, x, y, z + (r if lie is not None else 0), lie or 0, 90 if lie is not None else 0)
    def fork(S, x, y, z, rz, steel, kind='fork'):
        K = S.K; o = [K.box('stem', -0.004, -0.10, 0.0015, 0.004, 0.02, 0.0035, steel, 0.0009, 1), K.box('end', -0.0075, -0.115, 0.001, 0.0075, -0.06, 0.003, steel, 0.0009, 1)]
        if kind == 'fork': o += [K.box('palm', -0.011, 0.018, 0.002, 0.011, 0.045, 0.0038, steel, 0.0009, 1)] + [K.box('tine', -0.0105 + i * 0.006, 0.044, 0.002, -0.0075 + i * 0.006, 0.085, 0.0036, steel) for i in range(4)]
        elif kind == 'knife': o += [K.box('blade', -0.008, 0.018, 0.0015, 0.007, 0.11, 0.0028, steel, 0.0008, 1)]
        else: b = K.turn('spoon', [[0.001, 0.0012], [0.011, 0.002], [0.017, 0.0055], [0.0172, 0.006], [0.0165, 0.0062], [0.010, 0.0032], [0.001, 0.0024]], 0, 0, 0, steel, 18); b.data.transform(Matrix.Translation((0, 0.045, 0)) @ Matrix.Diagonal((1, 1.5, 1, 1))); o.append(b)
        return S.move(o, x, y, z, rz)

    # ------------------------------------------------------------------------- the kitchen
    def kettle(S, x, y, z, enamel, black, rz=40):
        K = S.K; r = 0.095; return S.move([K.turn('kettle', [[r * 0.9, 0], [r, 0.012], [r * 1.02, 0.06], [r * 0.86, 0.115], [r * 0.55, 0.145], [r * 0.5, 0.15]], 0, 0, 0, enamel, 32), K.turn('lid', [[r * 0.5, 0.149], [r * 0.46, 0.158], [0.012, 0.166], [0.010, 0.174], [0.017, 0.182], [0.001, 0.19]], 0, 0, 0, enamel, 24), K.pipe('spout', [(r * 0.86, 0, 0.055), (r * 1.25, 0, 0.085), (r * 1.52, 0, 0.142)], 0.0145, enamel, 12), K.pipe('handle', [(-r * 0.62, 0, 0.13), (-r * 0.66, 0, 0.215), (0, 0, 0.247), (r * 0.66, 0, 0.215), (r * 0.62, 0, 0.13)], 0.0042, black, 8), K.pipe('grip', [(-0.045, 0, 0.243), (0, 0, 0.2475), (0.045, 0, 0.243)], 0.0095, black, 10)], x, y, z, rz)
    def pan(S, x, y, z, iron, rz=120, r=0.13):
        K = S.K; return S.move([K.turn('pan', [[r * 0.8, 0], [r * 0.83, 0.002], [r, 0.043], [r - 0.004, 0.043], [r * 0.80, 0.006], [0.001, 0.005]], 0, 0, 0, iron, 36), K.box('handle', r - 0.004, -0.013, 0.030, r + 0.17, 0.013, 0.040, iron, 0.004, 2)], x, y, z, rz)
    def pot(S, x, y, z, enamel, dark, r=0.10, h=0.12, rz=0, lid=True):
        K = S.K; o = [K.turn('pot', [[r * 0.93, 0], [r, 0.008], [r, h], [r + 0.004, h + 0.002], [r - 0.003, h], [r - 0.003, 0.01], [0.001, 0.008]], 0, 0, 0, enamel, 36)] + [K.pipe('ear', [(s * (r - 0.002), -0.03, h * 0.78), (s * (r + 0.026), -0.024, h * 0.80), (s * (r + 0.026), 0.024, h * 0.80), (s * (r - 0.002), 0.03, h * 0.78)], 0.0048, dark, 8) for s in (-1, 1)]
        if lid: o += [K.turn('lid', [[r + 0.003, h + 0.002], [r * 0.9, h + 0.012], [r * 0.3, h + 0.024], [0.001, h + 0.026]], 0, 0, 0, enamel, 32), K.turn('knob', [[0.007, h + 0.024], [0.008, h + 0.034], [0.015, h + 0.042], [0.012, h + 0.05], [0.001, h + 0.052]], 0, 0, 0, dark, 16)]
        return S.move(o, x, y, z, rz)
    def rack(S, x, y, z, wire, china, rz=0):      # a dish rack with yesterday's dishes in it
        K = S.K; w, d, h = 0.42, 0.30, 0.10; o = [K.pipe('rim', [(-w / 2, -d / 2, q), (w / 2, -d / 2, q), (w / 2, d / 2, q), (-w / 2, d / 2, q)], 0.0028, wire, 6, cyclic=True, res=1) for q in (0.012, h)]
        for i in range(15): u = -w / 2 + (i + 0.5) * w / 15; o.append(K.pipe('w', [(u, -d / 2, h), (u, -d / 2, 0.012), (u, d / 2, 0.012), (u, d / 2, h)], 0.0016, wire, 4, res=1))
        for i in range(5): v = -d / 2 + (i + 0.5) * d / 5; o.append(K.pipe('w', [(-w / 2, v, h), (-w / 2, v, 0.012), (w / 2, v, 0.012), (w / 2, v, h)], 0.0016, wire, 4, res=1))
        for i, (u, r) in enumerate(((-0.16, 0.125), (-0.128, 0.125), (-0.095, 0.10), (-0.03, 0.10))): o += S.plate(u, 0.0, 0.018 + r * 0.97, china[i % len(china)], r, ry=78 + S.r.uniform(-4, 4))
        q = S.mug(0, 0, 0, china[-1], 0); S.move(q, 0, 0, 0, 0, 180); S.move(q, 0.07, -0.07, 0.115, 20, 8); o += q; q = S.bowl(0, 0, 0, china[0], 0.07, 0.055); S.move(q, 0, 0, 0, 0, 158); S.move(q, 0.125, 0.06, 0.10); o += q; g = S.glass(0, 0, 0); S.move(g, 0, 0, 0, 0, 180); S.move(g, 0.15, -0.07, 0.135); o += g
        for i, k in enumerate(('fork', 'knife', 'spoon', 'fork')): o += S.move(S.fork(0, 0, 0, 0, wire, k), 0.02 + 0.014 * i, 0.10, 0.10, S.r.uniform(0, 90), 84)
        o.append(K.box('tray', -w / 2 - 0.02, -d / 2 - 0.02, 0, w / 2 + 0.02, d / 2 + 0.02, 0.008, wire, 0.003, 1)); return S.move(o, x, y, z, rz)
    def tin(S, x, y, z, color, r=0.05, h=0.14, lid='#d9d2c0', rz=0):
        K = S.K; m, l = K.paint(color, 0.35, 0.2), K.paint(lid, 0.35, 0.2); return S.move([K.turn('tin', [[r, 0], [r, h]], 0, 0, 0, m, 28), K.turn('tinlid', [[r + 0.0015, h - 0.022], [r + 0.0015, h], [r * 0.3, h + 0.004], [0.001, h + 0.004]], 0, 0, 0, l, 28), K.turn('label', [[r + 0.0006, h * 0.28], [r + 0.0006, h * 0.62]], 0, 0, 0, l, 28)], x, y, z, rz)
    def carton(S, x, y, z, w, d, h, color, rz=0, bands=(), bevel=0.0012):
        K = S.K; o = [K.box('carton', -w / 2, -d / 2, 0, w / 2, d / 2, h, K.paint(color, 0.55), bevel, 1)]; [o.append(K.box('print', -w / 2 - 0.0003, -d / 2 - 0.0003, h * a, w / 2 + 0.0003, d / 2 + 0.0003, h * b, K.paint(c, 0.5))) for a, b, c in bands]; return S.move(o, x, y, z, rz)
    def towel(S, x, y, z, mat, w=0.40, l=0.62, h=90, fold=0.45, seed=1):      # hung over a rail that runs across (z: the rail; h: where its front looks)
        g = Grid(w, l, 16, 26); t = g.v + l / 2; back = l * fold; drop = np.where(t < back, back - t, t - back); front = t >= back; bulge = 0.011 + 0.006 * np.sin(g.u * 26 + 1 + 2.0 * drop) * np.clip(drop * 6, 0, 1); P = np.stack([g.u * (1 - 0.10 * np.clip(drop * 1.2, 0, 1)) + 0.006 * np.sin(drop * 17 + seed), np.where(front, -bulge, bulge * 0.8), -drop + 0.004 * np.sin(g.u * 30)], 1)
        o = lay(S.K, 'towel', P, g.faces(), mat, flat(g), thick=0.004); S.H.turned(o, x, y, z, h); return [o]

    # ------------------------------------------------------------------------- paper, books, pictures
    def frame(S, wall, a, z, w, h, wood, pic, bar=0.022, deep=0.018, mount=None, rect=None, tilt=0.0):      # a picture on a wall, its middle at a, z. pic: a material; rect: which part of its picture is shown (u0, v0, u1, v1)
        K, H = S.K, S.H; b = lambda u0, u1, v0, v1, o0, o1, m, e=0.003: H.box('frame', wall, a + u0, a + u1, -o1, -o0, z + v0, z + v1, m, e, 1); W, T = w / 2, h / 2
        o = [b(-W - bar, -W, -T - bar, T + bar, 0.002, deep, wood), b(W, W + bar, -T - bar, T + bar, 0.002, deep, wood), b(-W, W, T, T + bar, 0.002, deep, wood), b(-W, W, -T - bar, -T, 0.002, deep, wood)]; m = mount[0] if mount else 0
        if mount: o.append(b(-W, W, -T, T, 0.001, 0.006, mount[1], 0))
        u0, v0, u1, v1 = rect or (0, 0, 1, 1); s = 1 if wall in ('rear', 'left') else -1; P = [H.at(wall, a - s * (W - m), -0.0075, z - T + m), H.at(wall, a + s * (W - m), -0.0075, z - T + m), H.at(wall, a + s * (W - m), -0.0075, z + T - m), H.at(wall, a - s * (W - m), -0.0075, z + T - m)]
        q = K.add('picture', P, [(0, 1, 2, 3)], pic, uv=False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [u0, v0, u1, v0, u1, v1, u0, v1]); o.append(q)
        if tilt: c = Vector(H.at(wall, a, 0, z)); M = Matrix.Translation(c) @ Matrix.Rotation(tilt * D2R, 4, 'Y' if wall in ('front', 'rear') else 'X') @ Matrix.Translation(-c); [i.data.transform(M) for i in o]
        return o
    def sheet(S, wall, a, z, w, h, pic, rect, rz=0.0, curl=0.007, lift=0.0016, pin=None):      # one sheet of an atlas pinned to a wall
        o = S.H.paper(pic, w, h, a, 0, z, rz, curl, wall=wall, lift=lift); S.clip(o, rect); return S.pin(wall, a, z + h / 2 - 0.012, pin, lift) if pin else o
    def on(S, x, y, z, w, h, pic, rect, rz=0.0, curl=0.004, lift=0.0008): return S.clip(S.H.paper(pic, w, h, x, y, z, rz, curl, lift=lift), rect)      # ... lying on something
    def clip(S, o, rect): u = o.data.uv_layers['uv'].data; a = np.empty(len(u) * 2, 'f4'); u.foreach_get('uv', a); a = a.reshape(-1, 2) * [rect[2] - rect[0], rect[3] - rect[1]] + [rect[0], rect[1]]; u.foreach_set('uv', a.astype('f4').ravel()); return o
    def pin(S, wall, a, z, mat, lift=0.0016):
        K = S.K; p = S.H.at(wall, a, -lift - 0.004, z); o = K.turn('pin', [[0.001, -0.004], [0.0045, -0.003], [0.005, 0.001], [0.003, 0.004], [0.0045, 0.008], [0.001, 0.0095]], 0, 0, 0, mat, 10); R = {'front': Matrix.Rotation(-90 * D2R, 4, 'X'), 'rear': Matrix.Rotation(90 * D2R, 4, 'X'), 'left': Matrix.Rotation(90 * D2R, 4, 'Y'), 'right': Matrix.Rotation(-90 * D2R, 4, 'Y')}[wall]; o.data.transform(Matrix.Translation(p) @ R); return p
    def string(S, pts, mat, r=0.0011):      # a thread from pin to pin, hanging through a little
        for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); m = (a + b) / 2; m.z -= (b - a).length * 0.025; S.K.pipe('string', [a, m, b], r, mat, 4, res=3)

    # ------------------------------------------------------------------------- furniture of no importance, boxes
    def table(S, x, y, w, d, h, wood, H_=180, leg=0.021, drawer=None, knob=None, name='table_plain'):      # a plain old table with turned legs, a drawer in front
        K = S.K
        def f(_=None):
            K.box('top', -w / 2, -d / 2, h - 0.026, w / 2, d / 2, h, wood, 0.006, 3)
            for sx in (-1, 1):
                for sy in (-1, 1): X, Y = sx * (w / 2 - 0.05), sy * (d / 2 - 0.05); K.box('block', X - 0.026, Y - 0.026, h - 0.17, X + 0.026, Y + 0.026, h - 0.026, wood, 0.003, 1); K.turn('leg', [[0.013, 0], [0.017, 0.01], [0.015, 0.05], [0.026, 0.14], [0.020, 0.30], [leg, h - 0.26], [0.027, h - 0.225], [0.019, h - 0.205], [0.027, h - 0.185], [0.026, h - 0.17]], X, Y, 0, wood, 14)
            for sy in (-1, 1): K.box('apron', -w / 2 + 0.07, sy * (d / 2 - 0.05) - 0.010, h - 0.125, w / 2 - 0.07, sy * (d / 2 - 0.05) + 0.010, h - 0.026, wood, 0.002, 1)
            for sx in (-1, 1): K.box('apron', sx * (w / 2 - 0.05) - 0.010, -d / 2 + 0.07, h - 0.125, sx * (w / 2 - 0.05) + 0.010, d / 2 - 0.07, h - 0.026, wood, 0.002, 1)
            if drawer: K.box('drawer', -drawer / 2, -d / 2 + 0.028, h - 0.112, drawer / 2, -d / 2 + 0.048, h - 0.036, wood, 0.004, 2); o = K.turn('knob', [[0.006, 0], [0.006, 0.010], [0.014, 0.020], [0.013, 0.028], [0.001, 0.031]], 0, 0, 0, knob or wood, 14); o.data.transform(Matrix.Translation((0, -d / 2 + 0.028, h - 0.074)) @ Matrix.Rotation(90 * D2R, 4, 'X'))
        if 'prop:' + name not in K.kept: K.own(name, f, solid=[[-w / 2, -d / 2, w / 2, d / 2, h]])
        return K.put(name, x, y, h=H_)
    def moving_box(S, x, y, z, w, d, h, card, tape, rz=0, open_=(70, 115, 60, 125), text=None):      # a cardboard box; open_: how far its four flaps stand open (degrees from shut), None: taped shut
        K = S.K; t = 0.005; o = [K.box('box', -w / 2, -d / 2, 0, w / 2, -d / 2 + t, h, card, 0.0012, 1), K.box('box', -w / 2, d / 2 - t, 0, w / 2, d / 2, h, card, 0.0012, 1), K.box('box', -w / 2, -d / 2, 0, -w / 2 + t, d / 2, h, card, 0.0012, 1), K.box('box', w / 2 - t, -d / 2, 0, w / 2, d / 2, h, card, 0.0012, 1), K.box('box', -w / 2, -d / 2, 0, w / 2, d / 2, t, card)]
        if open_ is None: o += [K.box('lid', -w / 2, -d / 2, h - t, w / 2, -0.0008, h, card, 0.001, 1), K.box('lid', -w / 2, 0.0008, h - t, w / 2, d / 2, h, card, 0.001, 1), K.box('tape', -w / 2 - 0.0006, -0.024, h - 0.001, w / 2 + 0.0006, 0.024, h + 0.0005, tape), K.box('tape', -w / 2 - 0.0008, -0.024, h - 0.07, -w / 2, 0.024, h, tape), K.box('tape', w / 2, -0.024, h - 0.07, w / 2 + 0.0008, 0.024, h, tape)]
        else:
            for i, a in enumerate(open_):
                l, e = (w, d / 2) if i < 2 else (d, w / 2); f = K.box('flap', -l / 2 + 0.002, 0, -t / 2, l / 2 - 0.002, e - 0.002, t / 2, card, 0.001, 1); f.data.transform(Matrix.Translation(((0, -d / 2, h), (0, d / 2, h), (-w / 2, 0, h), (w / 2, 0, h))[i]) @ Matrix.Rotation((0, 180, -90, 90)[i] * D2R, 4, 'Z') @ Matrix.Rotation(a * D2R, 4, 'X')); o.append(f)
        if text: mat, rect, tw, th = text; q = K.add('text', [(-tw / 2, -d / 2 - 0.0006, h * 0.5 - th / 2), (tw / 2, -d / 2 - 0.0006, h * 0.5 - th / 2), (tw / 2, -d / 2 - 0.0006, h * 0.5 + th / 2), (-tw / 2, -d / 2 - 0.0006, h * 0.5 + th / 2)], [(0, 1, 2, 3)], mat, uv=False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [rect[0], rect[1], rect[2], rect[1], rect[2], rect[3], rect[0], rect[3]]); o.append(q)
        return S.move(o, x, y, z, rz)
    def lamp_small(S, x, y, z, foot, silk, trim, r=0.115, h=0.34):      # a bedside lamp: a china foot, a pleated shade
        K = S.K; K.turn('foot', [[0.055, 0], [0.058, 0.006], [0.050, 0.014], [0.024, 0.022], [0.020, 0.035], [0.045, 0.07], [0.055, 0.10], [0.045, 0.135], [0.018, 0.165], [0.011, 0.18], [0.011, 0.20]], x, y, z, foot, 24); n = 60; V = []; z0 = z + h * 0.52
        for q, zz in ((1.0, 0), (0.55, h * 0.48)):
            for i in range(n): a = i / n * 2 * math.pi; e = r * q + (0.0025 if i % 2 else -0.0025) * (0.6 + 0.4 * q); V.append((x + e * math.cos(a), y + e * math.sin(a), z0 + zz))
        s = K.add('shade', V, [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)], silk); K.tone(s, lambda a, b, c: 0.75); [K.pipe('hem', [(x + r * q * math.cos(i / 20 * 6.2832), y + r * q * math.sin(i / 20 * 6.2832), z0 + zz) for i in range(20)], 0.003, trim, 5, cyclic=True, res=1) for q, zz in ((1.0, 0), (0.55, h * 0.48))]; K.turn('bulb', [[0.001, 0.0], [0.018, 0.012], [0.022, 0.03], [0.012, 0.055]], x, y, z + 0.215, K.glow('#ffd9a0', 8), 12)
    def plant(S, x, y, z, pot, leaf, bloom=None, r=0.065, seed=1, n=26, tall=0.2):      # a geranium in a pot: round leaves on thin stalks, heads of flowers
        K = S.K; q = random.Random(seed); K.turn('pot', [[r * 0.68, 0], [r * 0.72, 0.002], [r * 0.95, r * 1.55], [r * 1.07, r * 1.56], [r * 1.07, r * 1.85], [r * 0.95, r * 1.85], [r * 0.90, r * 1.6], [0.001, r * 1.58]], x, y, z, pot, 24); K.turn('soil', [[0.001, r * 1.63], [r * 0.92, r * 1.60]][::-1], x, y, z, K.paint('#33271d', 0.95), 16); top = z + r * 1.6; V, F = [], []
        for i in range(n):
            a, s = q.random() * 6.28, q.uniform(0.15, 1.0); l = tall * q.uniform(0.45, 1.0) * (1.15 - 0.45 * s); p = Vector((x + math.cos(a) * r * (0.3 + 1.5 * s), y + math.sin(a) * r * (0.3 + 1.5 * s), top + l)); K.pipe('stalk', [(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35, top - 0.005), (x + math.cos(a) * r * (0.35 + 0.7 * s), y + math.sin(a) * r * (0.35 + 0.7 * s), top + l * 0.6), p], 0.0013, leaf, 4, res=2); R = 0.019 * q.uniform(0.75, 1.3); T = Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(q.uniform(0.15, 0.75), 4, 'Y') @ Matrix.Rotation(q.uniform(-0.3, 0.3), 4, 'X'); b = len(V); V.append(T @ Vector((0, 0, -0.004))); m = 14
            for k in range(m): t = k / m * 6.2832; e = R * (1 + 0.13 * math.cos(t * 7)) * (0.55 if abs(t - math.pi) < 0.25 else 1); V.append(T @ Vector((e * math.cos(t), e * math.sin(t), 0.004 * math.cos(t * 3.5))))
            F += [(b, b + 1 + k, b + 1 + (k + 1) % m) for k in range(m)]
        K.smooth(K.add('leaves', V, F, leaf), 80)
        if bloom:
            for i in range(4):
                a, s = q.random() * 6.28, q.uniform(0.2, 0.9); p = Vector((x + math.cos(a) * r * 1.2 * s, y + math.sin(a) * r * 1.2 * s, top + tall * q.uniform(1.0, 1.25))); K.pipe('stalk', [(x, y, top), (p.x, p.y, p.z)], 0.0012, leaf, 4, res=1); V, F = [], []
                for j in range(13):
                    c = p + Vector((q.gauss(0, 0.010), q.gauss(0, 0.010), q.gauss(0.004, 0.007))); b = len(V); V += [c + Vector((0.007 * math.cos(k * 1.2566 + j), 0.007 * math.sin(k * 1.2566 + j), q.uniform(-0.002, 0.003))) for k in range(5)] + [c + Vector((0, 0, -0.003))]; F += [(b + 5, b + k, b + (k + 1) % 5) for k in range(5)]
                K.add('bloom', V, F, bloom)


# ------------------------------------------------------------------------- more of it, as plain functions
def bm_open(o, z):      # takes away what of a shape lies flat at the top, so that one looks into it
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if min(v.co.z for v in f.verts) > z], context='FACES'); b.to_mesh(o.data); b.free(); o.data.update()
def laptop(K, S, x, y, z, h, shell, art):      # open, its screen a picture of the page's
    a = K.paint('#8f9296', 0.32, 0.8); o = [K.box('base', -0.155, -0.105, 0, 0.155, 0.105, 0.014, a, 0.004, 2), K.box('keys', -0.135, -0.055, 0.0138, 0.135, 0.060, 0.0150, shell, 0.001, 1), K.box('pad', -0.045, -0.098, 0.0138, 0.045, -0.062, 0.0145, shell, 0.001, 1)]; l = [K.box('lid', -0.155, -0.004, 0, 0.155, 0.004, 0.205, a, 0.003, 2), K.box('rim', -0.150, -0.0045, 0.006, 0.150, -0.0038, 0.200, shell)]; q = K.add('page', [(-0.146, -0.0050, 0.010), (0.146, -0.0050, 0.010), (0.146, -0.0050, 0.196), (-0.146, -0.0050, 0.196)], [(0, 1, 2, 3)], K.slot('laptop', 0.292, 0.186, 0.08, 0.34), uv=False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); l.append(q); S.move(l, 0, 0.105, 0.012, 0, -17); return S.move(o + l, x, y, z, 180 - h)
def frame_stand(K, S, x, y, z, w, h, metal, art, rect, head):
    o = [K.box('rim', -w / 2 - 0.007, -0.005, 0, w / 2 + 0.007, 0.004, h + 0.014, metal, 0.0025, 1), K.box('leg', -0.012, 0.0, 0.0, 0.012, 0.0015, h * 0.8, metal)]; S.move(o[1:], 0, 0.045, 0, 0, 27); q = K.add('photo', [(-w / 2, -0.0056, 0.007), (w / 2, -0.0056, 0.007), (w / 2, -0.0056, h + 0.007), (-w / 2, -0.0056, h + 0.007)], [(0, 1, 2, 3)], art, uv=False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [rect[0], rect[1], rect[2], rect[1], rect[2], rect[3], rect[0], rect[3]]); S.move([o[0], q], 0, 0, 0, 0, -12); return S.move(o + [q], x, y, z, 180 - head)
def plate_wall(K, S, wall, a, z, r, china): o = S.plate(0, 0, 0, china, r); o.append(K.turn('ring', [[r * 0.72, 0.0085], [r * 0.80, 0.0125]], 0, 0, 0, K.paint('#5b7f9c', 0.15, coat=0.6), 32)); S.move(o, 0, 0, 0, 0, 0, 90); return S.move(o, -K.w / 2 + 0.004, a, z)
def cereal(K, S, x, y, z, art, rect, rz): o = [K.box('cereal', -0.095, -0.03, 0, 0.095, 0.03, 0.29, K.paint('#d08a34', 0.55), 0.0012, 1)]; q = K.add('front', [(-0.094, -0.0304, 0.001), (0.094, -0.0304, 0.001), (0.094, -0.0304, 0.289), (-0.094, -0.0304, 0.289)], [(0, 1, 2, 3)], art, uv=False); q.data.uv_layers.new(name='uv').data.foreach_set('uv', [rect[0], rect[1], rect[2], rect[1], rect[2], rect[3], rect[0], rect[3]]); return S.move(o + [q], x, y, z, rz)
def stool(K, S, x, y, wood): [K.turn('leg', [[0.011, 0], [0.015, 0.05], [0.013, 0.42]], 0, 0, 0, wood, 10).data.transform(Matrix.Translation((x + 0.125 * a, y + 0.125 * b, 0)) @ Matrix.Rotation(7 * b * D2R, 4, 'X') @ Matrix.Rotation(-7 * a * D2R, 4, 'Y')) for a in (-1, 1) for b in (-1, 1)]; K.turn('seat', [[0.16, 0.418], [0.172, 0.424], [0.174, 0.44], [0.165, 0.45], [0.001, 0.446]], x, y, 0, wood, 32); K.block(x - 0.17, y - 0.17, x + 0.17, y + 0.17, 0.46)
def pizza(K, S, x, y, z, card, art, rz):      # its box, open, and the two slices that were left
    o = [K.box('p', -0.16, -0.16, 0, 0.16, 0.16, 0.004, card, 0.001, 1), K.box('p', -0.16, -0.16, 0, 0.16, -0.156, 0.036, card, 0.001, 1), K.box('p', -0.16, -0.16, 0, -0.156, 0.16, 0.036, card, 0.001, 1), K.box('p', 0.156, -0.16, 0, 0.16, 0.16, 0.036, card, 0.001, 1)]; l = K.box('lid', -0.16, 0, 0, 0.16, 0.32, 0.004, card, 0.001, 1); S.move([l], 0, 0.158, 0.034, 0, 112); crust, cheese, red = K.paint('#b9803f', 0.7), K.paint('#d9a94a', 0.35, coat=0.2), K.paint('#9c3a26', 0.4)
    for a in (200, 262):
        n = 7; V = [(0, 0, 0.012)] + [(0.135 * math.cos((i / n - 0.5) * 0.76), 0.135 * math.sin((i / n - 0.5) * 0.76), 0.013) for i in range(n + 1)]; s = K.add('slice', V, [(0, i + 1, i + 2) for i in range(n)], cheese); c = K.pipe('crust', [(v[0] * 1.03, v[1] * 1.03, 0.014) for v in V[1:]], 0.010, crust, 8, res=2); b = [K.turn('salami', [[0.014, 0.0], [0.0135, 0.002], [0.001, 0.0022]], u, v, 0.013, red, 12) for u, v in ((0.055, 0.004), (0.095, 0.022), (0.097, -0.022))]; o += S.move([s, c] + b, 0.05, 0.05, 0, a)
    return S.move(o + [l], x, y, z, rz)
def remote(K, S, x, y, z, black, rz): o = [K.box('remote', -0.021, -0.08, 0, 0.021, 0.08, 0.016, black, 0.005, 2)] + [K.box('key', -0.014 + 0.0105 * i, -0.055 + 0.014 * j, 0.0155, -0.007 + 0.0105 * i, -0.047 + 0.014 * j, 0.0175, K.paint('#77797c' if j else '#b0342c', 0.5), 0.0015, 1) for i in range(3) for j in range(7)]; return S.move(o, x, y, z, rz)
def keys(K, S, x, y, z, steel): [S.move([K.turn('bow', [[0.004, 0], [0.011, 0], [0.011, 0.002], [0.004, 0.002], [0.004, 0]], 0, 0, 0, steel, 16), K.box('blade', 0.009, -0.0032, 0, 0.040, 0.0032, 0.002, steel, 0.0006, 1)], x, y, z + 0.0025 * i, 40 + 95 * i, 12, 0) for i in range(3)]; K.pipe('ring', [(x + 0.012 * math.cos(i), y + 0.012 * math.sin(i), z + 0.004) for i in range(6)], 0.0011, steel, 5, cyclic=True, res=2)
def hook(K, S, H, wall, a, z, brass): K.pipe('hook', [H.at(wall, a, -0.02, z + 0.012), H.at(wall, a, -0.05, z + 0.006), H.at(wall, a, -0.075, z + 0.022), H.at(wall, a, -0.080, z + 0.042)], 0.0042, brass, 8); K.pipe('hook', [H.at(wall, a, -0.02, z - 0.012), H.at(wall, a, -0.036, z - 0.028), H.at(wall, a, -0.052, z - 0.016)], 0.0036, brass, 8); H.box('plate', wall, a - 0.012, a + 0.012, -0.025, -0.02, z - 0.028, z + 0.028, brass, 0.002, 1)
def cap(K, S, x, y, z, cloth): o = [K.turn('cap', [[0.088, 0], [0.090, 0.012], [0.086, 0.05], [0.066, 0.088], [0.030, 0.106], [0.001, 0.110]], 0, 0, 0, cloth, 24), K.turn('button', [[0.007, 0.108], [0.006, 0.113], [0.001, 0.115]], 0, 0, 0, cloth, 10)]; v = K.box('peak', -0.075, -0.155, 0.0, 0.075, -0.055, 0.004, cloth, 0.0018, 1); return S.move(o + [v], x - 0.03, y, z - 0.07, 90, 62)
def drawer_front(K, x0, x1, y, z0, z1, mat, pull, vertical=False):
    K.box('front', x0, y - 0.019, z0, x1, y, z1, mat, 0.006, 2); c = (x0 + x1) / 2
    if vertical: u = x1 - 0.035 if vertical > 0 else x0 + 0.035; K.pipe('pull', [(u, y - 0.018, z1 - 0.06), (u, y - 0.045, z1 - 0.075), (u, y - 0.045, z1 - 0.155), (u, y - 0.018, z1 - 0.17)], 0.0048, pull, 8, res=3)
    else: z = (z0 + z1) / 2; K.pipe('pull', [(c - 0.055, y - 0.018, z), (c - 0.04, y - 0.045, z), (c + 0.04, y - 0.045, z), (c + 0.055, y - 0.018, z)], 0.0048, pull, 8, res=3)
def hang(K, H, cloth, x, y, z, seed):      # a shirt on a hanger, seen from the side: a soft slab, wide at the shoulders
    r = random.Random(seed); l = r.uniform(0.62, 0.80); V, F = [], []; n, m = 10, 9
    for j in range(m + 1):
        v = j / m; w = 0.44 - 0.05 * v + 0.03 * math.sin(v * 5 + seed); t = 0.018 + 0.016 * v + 0.006 * math.sin(v * 9 + seed)
        for i in range(n): a = i / n * 2 * math.pi; drop = 0.05 * abs(math.cos(a)) ** 1.5 if j == 0 else 0.05 * abs(math.cos(a)) ** 1.5 * (1 - v); V.append((x + t * math.sin(a) + 0.008 * math.sin(a * 3 + v * 6), y + w / 2 * math.cos(a), z - v * l - drop))
    for j in range(m):
        for i in range(n): F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    F.append(tuple(range(n))); K.smooth(K.add('shirt', V, F, cloth), 70); K.pipe('hook', [(x, y, z + 0.0), (x, y, z + 0.035), (x, y + 0.012, z + 0.045), (x, y + 0.004, z + 0.06)], 0.0018, K.paint('#8d8f92', 0.3, 1.0), 5, res=3)
