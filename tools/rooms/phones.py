# What the stores for phones have in common (m_t_mobile, m_verizon, m_att): thin lines of light under a dark ceiling, tables on which phones and tablets stand in rows, bays of cartons under a heading. Lengths in meters, headings as in the kit
import math
import dining as D, parts as P, stores as S
from dining import to

LABEL = dict(eb_phone_a='Phone, 6.3 inch', eb_phone_b='Phone, 6.1 inch', eb_phone_c='Phone, 6.7 inch', eb_tablet_a='Tablet, 11 inch', eb_tablet_b='Tablet, 11 inch', eb_tablet_c='Tablet with keys', eb_laptop_a='Laptop, 13 inch', eb_watch_a='Watch, 42 mm', eb_watch_b='Watch, 42 mm', eb_watch_c='Watch, 46 mm', eb_watch_d='Watch, 46 mm', eb_buds='Earbuds in their case')
PRICE = dict(eb_phone_a=799, eb_phone_b=699, eb_phone_c=999, eb_tablet_a=599, eb_tablet_b=599, eb_tablet_c=899, eb_laptop_a=1099, eb_laptop_b=1099, eb_laptop_c=1299, eb_desktop_a=1299, eb_desktop_b=1299, eb_watch_a=399, eb_watch_b=399, eb_watch_c=429, eb_watch_d=429, eb_buds=129, headphones_stand=549, headphones=349, speaker_home=99)
CARTONS = [('eb_cartons_' + c, 0.61) for c in 'abcdefgh']


def line(K, x0, y0, x1, y1, z, lit, body, top, lm=2600, k=4000, wide=0.055, drop=()):      # a thin lamp from one point to another, hung on wires from the ceiling
    L = math.hypot(x1 - x0, y1 - y0); u = abs(x1 - x0) > abs(y1 - y0); a, b = (min(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)); h = wide / 2; e = (0, h) if u else (h, 0)
    K.box('line', a[0] - e[0], a[1] - e[1], z + 0.006, b[0] + e[0], b[1] + e[1], z + 0.075, body, 0.002, 1); K.box('line_lit', a[0] - e[0] * 0.86, a[1] - e[1] * 0.86, z, b[0] + e[0] * 0.86, b[1] + e[1] * 0.86, z + 0.0065, lit); K.lamp('panel', (x0 + x1) / 2, (y0 + y1) / 2, z - 0.01, lm=lm, k=k, w=L if u else wide, d=wide if u else L)
    for t in (0.12, 0.88): x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; K.pipe('wire', [(x, y, z + 0.07), (x, y, top)], 0.0016, body, 5, res=1)


def laid_out(K, id, x, y, w, d, z, kinds, heads=(90, 270), n=None, tags=True, band=('#f2f0ea', '#33404f', '#e4572e', '#8fb996')):      # devices in rows along the long sides (d, along y) of a table; every side is one rack to look at
    for s, h in enumerate(heads):
        L = d if h in (90, 270) else w; W = w if h in (90, 270) else d; m = n or max(2, round((L - 0.3) / 0.46)); R = S.Rack(K, '%s%d' % (id, s), 'table', *to(x, y, h, -W / 2 - 0.05), h, z, L * 0.9, mid=to(x, y, h, -W * 0.2)); step = (L - 0.36) / m
        for q in range(m):
            p = kinds[(q + s) % len(kinds)]; dy = (q - (m - 1) / 2) * step; R.put(p, *to(x, y, h, -W / 2 + (0.24 if 'phone' in p or 'watch' in p or 'buds' in p else 0.27), dy), z, (h + 180) % 360 + K.rnd.uniform(-1.5, 1.5), LABEL.get(p, 'Phone'), PRICE.get(p), tint=band[q % 4] if 'watch' in p else None)
            if tags: K.put('eb_tag', *to(x, y, h, -W / 2 + 0.10, dy + (0.12 if 'phone' in p or 'watch' in p else 0.22)), z, h=(h + 180) % 360, solid=False)
        R.done()


def bay(K, name, w, h, zs, frame, back, board, led, head=0.42, deep=0.34, base=None):      # cartons in rows on thin boards under a board for a heading; base: how high the closed foot is, and of what
    def f(K):
        a = w / 2; [K.box('post', x0, -deep, 0, x0 + 0.03, 0, h, frame, 0.002, 1) for x0 in (-a, a - 0.03)]; K.box('back', -a + 0.03, -0.02, 0.1, a - 0.03, 0, h - head, back); K.box('head', -a, -deep - 0.012, h - head, a, 0, h, frame, 0.003, 1); K.box('toe', -a + 0.03, -deep + 0.04, 0, a - 0.03, 0, 0.1, frame); K.box('led', -a + 0.05, -deep + 0.05, h - head - 0.006, a - 0.05, -deep + 0.066, h - head - 0.0005, led)
        if base: K.box('base', -a + 0.03, -deep, 0.1, a - 0.03, -0.02, base[0], base[1], 0.003, 1); K.box('base_gap', -0.002, -deep - 0.0006, 0.11, 0.002, -deep + 0.01, base[0] - 0.01, frame)
        for z in zs: K.box('board', -a + 0.03, -deep + 0.02, z - 0.016, a - 0.03, -0.02, z, board, 0.0015, 1)
    K.own(name, f, solid=[[-w / 2, -deep - 0.012, w / 2, 0, h]])


def wall_of(K, name, a, h, n, w, zs, words, id, high, deep=0.34, head=0.42, lm=420, k=4200, things=None, sizes=0.30):      # n of them side by side, filled; words: what stands over them, one for each (or None)
    G = (h + 180) % 360; SALE = [('eb_buds', 0.40, 'Earbuds in their case', 129, None), ('eb_watch_d', 0.40, 'Watch band, sport', 49, '#e4572e')]
    for i in range(n):
        x, y = to(a[0], a[1], h, 0, (i + 0.5) * w); K.put(name, x, y, h=G); R = S.Rack(K, '%s%d' % (id, i), 'shelf', *to(x, y, h, -deep - 0.04), h, 1.25, w - 0.1); c = (w - 0.06) // 0.61; o = ((w - 0.06) - c * 0.61) / 2
        for j, z in enumerate(zs): e = (i * 3 + j * 5) % 8; S.fill(K, to(x, y, h, -deep + 0.10, -w / 2 + 0.03 + o), h, z, w - 0.06 - o, CARTONS[e:] + CARTONS[:e], every=0.98)
        z = min(zs, key=lambda q: abs(q - 1.2)); [R.put(p, *to(x, y, h, -deep + 0.045, r), z, G + K.rnd.uniform(-6, 6), t, d, tint=c_) for p, r, t, d, c_ in ((SALE[0][0], 0.05, *SALE[0][2:]), (SALE[1][0], -0.22, *SALE[1][2:]))]; R.done(); u = h % 180 == 0; K.lamp('panel', *to(x, y, h, -deep + 0.02), high - head - 0.03, lm=lm, k=k, w=w - 0.12 if u else 0.04, d=0.04 if u else w - 0.12, aim=(x, y, 0.7))
        if words[i % len(words)]: S.heading(K, words[i % len(words)], x, y, h, high - head / 2 - sizes / 2 * 0.5, sizes * 0.5, out=deep + 0.0135)


def fluted(K, x, y, w, h, mat, dark, foot=0.16, pitch=0.045):      # a pillar in narrow upright ribs on a dark foot, its skin in one piece (a core behind single ribs would lie in the dark)
    a = w / 2; K.box('pillar_foot', x - a, y - a, 0, x + a, y + a, foot, dark, 0.004); n = round((w - 0.02) / pitch); step = (w - 0.02) / n; r = step * 0.44; L = []
    for s in range(4):
        c, e = math.cos(s * math.pi / 2), math.sin(s * math.pi / 2)
        for i in range(n):
            u = -a + 0.01 + (i + 0.5) * step
            for q in range(6): b = math.pi * q / 5; px, py = u - r * math.cos(b), -a + 0.012 - r * 0.8 * math.sin(b); L.append((x + px * c - py * e, y + px * e + py * c))
    k = len(L); K.smooth(K.add('pillar', [(*q, z) for z in (foot, h) for q in L], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mat), 50); K.block(x - a, y - a, x + a, y + a, h)