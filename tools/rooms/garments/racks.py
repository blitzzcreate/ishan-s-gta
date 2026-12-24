# What both clothes stores hang up and pile up. A piece on a rail is there in several sizes, side by side; every copy is named <rack>_<piece>_<number>, so that the game knows them (87_wares.js) and can give each piece the color it is sold in.
import math
def many(K, n): return n + ('_row' if n in getattr(K, 'rows', ()) else '_side')      # (K.rows: what a store has by the hundred, hung_jeans, fold_jeans, ...: there the still lighter ones hang and lie, make.py)


MARK = 0xc83c3c      # (the color that stands for "whatever color this copy has" when a thing is taken out of the game: wares.py)


def shade(c, k): return '#' + ''.join('%02x' % max(0, min(255, round(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))


def rail(K, id, x, y0, y1, z, pieces, step=0.042, h=180, out=None, gaps=2, first=True):      # what hangs on a rail along y: pieces: (what, how many of it, its color): the sizes of one piece hang together. The first of all is seen from the front, the others from the side. -> where each piece is
    # Nobody hangs things up evenly: people have looked through them. There are gaps, hangers that stand askew beside one, and one piece turned round to face the room. out: (which of the pieces, the heading it looks to): it needs a gap of its own. first=False: nobody sees the first of them from the front
    r = K.rnd; n = sum(p[1] for p in pieces); free = y1 - y0 - 0.12; gap, lean, whose = [], [], []; k = 0
    for a, (_kind, m, _t) in enumerate(pieces):
        for b in range(m): whose.append((a, b)); gap.append(r.uniform(0.66, 1.42)); lean.append(r.gauss(0, 4.6)); k += 1
    spots = [i for i in range(2, n - 2) if whose[i][1] == 0]; r.shuffle(spots); wide = {i: r.uniform(1.6, 3.4) for i in spots[:gaps]}
    for i, w in wide.items(): gap[i] += w; lean[i] += r.uniform(5, 13); lean[i - 1] -= r.uniform(4, 11)      # (beside a gap they turn toward it)
    room = 0.40 if out else 0; k = min(step * 1.25, (free - room) / sum(gap)); y = y0 + 0.06 + (free - room - k * sum(gap)) * r.uniform(0.0, 0.5); at = []; i = 0
    for a, (kind, m, tone) in enumerate(pieces):
        ys = []
        for b in range(m):
            face = i == 0 and first; turned = out and out[0] == a and b == 0; y += k * gap[i] + (0.035 if i == 1 else 0) + (0.20 if turned else 0)
            K.put('hung_' + kind if face or turned else many(K, 'hung_' + kind), x + r.gauss(0, 0.013), y, z, out[1] + r.uniform(-9, 9) if turned else h + (r.uniform(-4, 4) if face else lean[i]), s=r.uniform(0.930, 1.045), solid=False, tint=shade(tone, r.uniform(0.95, 1.05)), id=f'{id}_{a}_{b}'); ys.append(y); y += 0.20 if turned else 0; i += 1
        at.append([kind, round(x, 3), round(ys[0] if out and out[0] == a else sum(ys) / len(ys), 3), z, tone])
    return at


def pile(K, id, a, x, y, z, h, n, tone, kind='fold_knit', high=0.050, fine=True):      # folded things one on the other, no two of them quite in line
    r = K.rnd; [K.put(kind if fine and b == n - 1 else many(K, kind), x + r.uniform(-0.007, 0.007), y + r.uniform(-0.007, 0.007), z + b * high, h + r.uniform(-3, 3) + (180 if b % 2 and r.random() < 0.2 else 0), s=r.uniform(0.98, 1.02), solid=False, tint=shade(tone, r.uniform(0.95, 1.05)), id=f'{id}_{a}_{b}') for b in range(n)]


# what the mannequins wear: the goods (87_wares.js) by their name, and what that is in the wardrobe
DOLLS = dict(
    doll_a=dict(frame=1, stance='hip', wear=[('slip', dict(top='slip', topC=MARK)), ('heels', dict(shoes='heels', shoesC=MARK, shoes2=0x2a1518)), ('handbag', dict(bag='handbag', bagC=MARK))]),
    doll_b=dict(frame=0.1, stance='pockets', wear=[('overcoat', dict(coat='overcoat', coatC=MARK)), ('roll', dict(top='turtle', topC=MARK)), ('suit', dict(legs='suit', legsC=MARK)), ('chunky', dict(shoes='chunky', shoesC=MARK, shoes2=0x17181b))]),
    doll_c=dict(frame=1, stance='relaxed', wear=[('blazer', dict(coat='blazer', coatC=MARK)), ('blouse', dict(top='blouse', topC=MARK, tuck=True)), ('palazzo', dict(legs='palazzo', legsC=MARK)), ('loafers', dict(shoes='loafers', shoesC=MARK, shoes2=0x1c1512))]),
    doll_e=dict(frame=0.1, stance='pockets', wear=[('hoodie', dict(top='hoodie', topC=MARK)), ('joggers', dict(legs='joggers', legsC=MARK)), ('high', dict(shoes='hightops', shoesC=MARK, shoes2=0x1f2a40))]),
    doll_f=dict(frame=1, stance='hip', wear=[('track', dict(coat='track', coatC=MARK, coat2=0xf4f2ec)), ('tank', dict(top='tank', topC=MARK)), ('leggings', dict(legs='leggings', legsC=MARK)), ('runners', dict(shoes='runners', shoesC=MARK, shoes2=0xe06a3a))]),
    doll_g=dict(frame=1, stance='relaxed', sits=True, wear=[('roll', dict(top='turtle', topC=MARK)), ('palazzo', dict(legs='palazzo', legsC=MARK)), ('ankle', dict(shoes='ankle', shoesC=MARK, shoes2=0x1a1412))]),
    doll_i=dict(frame=0.1, stance='relaxed', sits=True, wear=[('denim', dict(coat='denimjacket', coatC=MARK)), ('tee', dict(top='tee', topC=MARK)), ('jeans', dict(legs='jeans', legsC=MARK)), ('court', dict(shoes='sneakers', shoesC=MARK, shoes2=0x2f5a44))]),
    doll_j=dict(frame=0.1, stance='pockets', wear=[('denim', dict(coat='denimjacket', coatC=MARK)), ('tee', dict(top='tee', topC=MARK)), ('jeans', dict(legs='jeans', legsC=MARK)), ('court', dict(shoes='sneakers', shoesC=MARK, shoes2=0x2f5a44))]),
    doll_k=dict(frame=1, stance='relaxed', wear=[('longtee', dict(top='longtee', topC=MARK, tuck=True)), ('widejeans', dict(legs='wide', legsC=MARK)), ('chunky', dict(shoes='chunky', shoesC=MARK, shoes2=0x17181b))]),
    doll_l=dict(frame=1, stance='hip', wear=[('denim', dict(coat='denimjacket', coatC=MARK)), ('tee', dict(top='tee', topC=MARK, tuck=True)), ('slim', dict(legs='slim', legsC=MARK)), ('ankle', dict(shoes='ankle', shoesC=MARK, shoes2=0x1a1412))]),
    doll_m=dict(frame=1, stance='relaxed', wear=[('daydress', dict(top='dress', topC=MARK)), ('tall', dict(shoes='tall', shoesC=MARK, shoes2=0x17181b))]),
    doll_n=dict(frame=1, stance='hip', wear=[('blouse', dict(top='blouse', topC=MARK, tuck=True)), ('midi', dict(legs='midi', legsC=MARK)), ('ankle', dict(shoes='ankle', shoesC=MARK, shoes2=0x1a1412))]),
    doll_h=dict(frame=0.1, stance='relaxed', half=True, wear=[('blazer', dict(coat='blazer', coatC=MARK)), ('poplin', dict(top='shirt', topC=MARK)), ('tie', dict(neck='tie', neckC=MARK))]),
    doll_d=dict(frame=1, stance='relaxed', wear=[('cable', dict(top='cable', topC=MARK)), ('leatherskirt', dict(legs='leatherskirt', legsC=MARK)), ('tall', dict(shoes='tall', shoesC=MARK, shoes2=0x17181b))]))


def doll(K, id, name, x, y, z, h, tints):      # a mannequin and what it has on, every piece a copy of its own on the same spot. tints: a color for each piece
    K.put(name + '_body', x, y, z, h, solid=False); K.block(x - 0.24, y - 0.18, x + 0.24, y + 0.18, 1.8 if z < 0.2 else 1.6); w = DOLLS[name]['wear']; [K.put(f'{name}_{k}', x, y, z, h, solid=False, tint=tints[k % len(tints)], id=f'{id}_{k}_0') for k in range(len(w))]
    K.mark('rack', x, y + (0.45 if 0.05 < z < 1 else 0), z, 180, id=id, sort='mannequin', mid=[round(x, 3), round(y, 3)], face=h, w=0.7, holds=[['#' + g, round(x, 3), round(y, 3), z, tints[k % len(tints)]] for k, (g, _w) in enumerate(w)])
