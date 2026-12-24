# What the stores for toys and presents have in common (m_snapdoodle, m_go_calendars, m_fireworks, m_made_in_washington): what stands on their shelves, with names and prices, shelves full of it, tables with a heap on them
import dining as D, stores as S
from dining import to

GAMES = [('eb_games_' + c, 0.56) for c in 'abcdefgh']; PUZZLES = [('eb_puzzles_' + c, 0.715) for c in 'abcde']; SETS = [('eb_sets_' + c, 0.80) for c in 'abcde']; DOLLS = [('eb_dolls_a', 0.85), ('eb_dolls_b', 0.85)]; TINS = [('eb_tins_' + c, 0.30) for c in 'abcdefgh']; CARDS = [('eb_cards_a', 0.575), ('eb_cards_b', 0.575)]; CALENDARS = [('eb_calendars_' + c, 0.88) for c in 'abcd']; KIDS = [('eb_faces_d', 0.86), ('eb_spines_f', 0.43)]
FUR = dict(plush_bear=('#b9825a', '#7c5335', '#e7d3b8'), plush_rabbit=('#f4eee6', '#d8c3b4', '#b9b3b0'), plush_orca=('#22262e', '#3b4a5c', '#22262e'), plush_dino=('#6cae75', '#e8853d', '#5c9fb8'), plush_salmon=('#e58a72', '#c96f63', '#9aa7b0'))
PLUSH = [(k, 0.24, n, d, c) for i in range(3) for k, n, d in (('plush_bear', 'Bear, soft', 24), ('plush_rabbit', 'Rabbit, soft', 22), ('plush_dino', 'Dinosaur, soft', 24), ('plush_orca', 'Orca, soft', 26), ('plush_salmon', 'Salmon, soft', 19)) for c in [FUR[k][i]]]
WOOD = [('toy_train', 0.42, 'Wooden train', 32), ('toy_rings', 0.20, 'Stacking rings', 18), ('toy_blocks', 0.34, 'Building blocks', 28)]
ONE = [('eb_blind_a', 0.10, 'Box with a surprise in it', 12), ('eb_blind_c', 0.10, 'Box with a surprise in it', 12), ('eb_book_g', 0.18, 'Picture book “Good Night, Bear”', 18), ('eb_book_h', 0.18, 'Picture book “Fox Finds a Hat”', 18)]


def turn(L, i): i %= len(L); return L[i:] + L[:i]


BOXES = SETS + GAMES + PUZZLES + [('eb_set_' + c, 0.395) for c in 'abcdefghij'] + [('eb_blinds_' + c, 0.52) for c in 'abcdef'] + [('eb_pile_' + c, 0.29) for c in 'abcd'] + DOLLS + [('eb_blind_' + c, 0.09) for c in 'abcdef']


REST = [('eb_pile_' + c, 0.29) for c in 'abcd'] + [('eb_blind_' + c, 0.09) for c in 'cf']      # what fills the end of a board on which only one kind stands


def packed(K, a, h, z, w, room, menu, first=0):      # a shelf without air: things of different widths until nothing fits any more, boxes on each other as far as the next board (room: how much there is)
    r = K.rnd; u, i = 0.0, first
    while True:
        L = [t for t in menu if t[1] <= w - u + 0.014] or [t for t in REST if len(menu) == 1 and t[1] <= w - u + 0.014]
        if not L: break
        t = L[(i * 5 + r.randrange(4)) % len(L)]; q = S.tall(t[0]); m = 1 if t[0][:5] in ('plush', 'toy_t', 'toy_r', 'toy_b') else max(1, min(4, int((room - 0.015) / q))); x, y = to(a[0], a[1], h, 0.0, u + t[1] / 2)
        for s in range(m): K.put(t[0], x, y, z + s * q, h=(h + 180) % 360 + r.uniform(-1, 1), solid=False, **(dict(tint=t[4]) if len(t) > 4 and t[4] else {}))
        u += t[1]; i += 1


def wall_of(K, name, a, h, n, w, zs, menu, id, deep, back=0.10, lm=0, k=3200, high=2.6, every=0.98, top=None, small=None, full=None, full_h=2.4, pile=0.0):      # n bays side by side; menu(i, j): what goes on board j of bay i, a list for fill(); whatever in it has a name and a price can be taken. top: what is piled on the shelves
    G = (h + 180) % 360
    for i in range(n):
        x, y = to(a[0], a[1], h, 0, (i + 0.5) * w); K.put(name, x, y, h=G); R = S.Rack(K, '%s%d' % (id, i), 'shelf', *to(x, y, h, -deep - 0.04), h, 1.2, w - 0.1); q = to(x, y, h, -deep + back, -w / 2 + 0.035)
        for j in sorted(range(len(zs)), key=lambda j: abs(zs[j] - 1.2)):
            L = menu(i, j)
            if not L: continue
            if full and (L is full or full is True and all(len(t) == 2 for t in L)): packed(K, to(x, y, h, -deep + back + 0.03, -w / 2 + 0.035), h, zs[j], w - 0.06, (zs[j + 1] if j + 1 < len(zs) else full_h) - zs[j] - 0.03, L, i * 3 + j)      # (full: the menu whose boxes are packed as high as they go; True: every menu that has no names in it)
            elif small: S.fill(K, to(x, y, h, -0.15, -w / 2 + 0.035), h, zs[j], w - 0.06, turn(L, i * 2 + j), every=every); S.fill(K, to(x, y, h, -deep + 0.07, -w / 2 + 0.06), h, zs[j], w - 0.10, turn([t for t in small if t[1] < 0.2], i * 5 + j * 2), rack=R, every=0.55)      # (small: what stands before the larger things)
            else: S.fill(K, q, h, zs[j], w - 0.06, turn(L, i * 2 + j), rack=R, every=every, pile=pile)
        if top: packed(K, to(x, y, h, -deep + 0.10, -w / 2 + 0.03), h, top[0], w - 0.04, top[2], [top[1][i % len(top[1])]] if i % 3 else turn(top[1], i), i) if len(top) > 2 else S.fill(K, to(x, y, h, -deep + 0.10, -w / 2 + 0.03), h, top[0], w - 0.04, turn(top[1], i), every=0.9)      # (its third: how high they may be piled there)
        R.done(); u = h % 180 == 0
        if lm: K.lamp('panel', *to(x, y, h, -deep - 0.25), high, lm=lm, k=k, w=w - 0.1 if u else 0.05, d=0.05 if u else w - 0.1, aim=(x, y, 0.9))


def heap(K, x, y, z, w, d, L, id=None, h=0, rows=2):      # things side by side on a table or in a bin, in rows; whoever stands before it looks toward h
    R = S.Rack(K, id, 'table', *to(x, y, h, -d / 2 - 0.05), h, z, w, mid=(x, y)) if id else None; r = K.rnd
    for j in range(rows):
        u, i = -w / 2, j * 2
        while u < w / 2 - 0.12:
            t = L[i % len(L)]; i += 1; q = t[1]
            if u + q > w / 2 + 0.03: break
            p = to(x, y, h, -d / 2 + d * (j + 0.5) / rows + r.uniform(-0.02, 0.02), u + q / 2); g = (h + 180) % 360 + r.uniform(-12, 12); u += q
            if R and len(t) > 2: R.put(t[0], *p, z, g, *t[2:])
            else: K.put(t[0], *p, z, h=g, solid=False, **(dict(tint=t[4]) if len(t) > 4 and t[4] else {}))
    if R: R.done()
