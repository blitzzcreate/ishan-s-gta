# A true copy: Thruline Coffee Co. in Kirkland, 136 Park Lane, after photographs of its front by day and by night and of its room. A low house front under a shingled roof with a gable of gray boards and a round vent; under the
# eaves a string of bare bulbs, and in their shade a charcoal shop front: two big panes with the name in white, that turn in at a slant to a white door in a niche; painted flowers on the boards below them (ours). Inside: long and wide, cream paneled
# walls with small black frames in rows of four, dozens and dozens of them, a face in each (people of the game), over them all dark brown up to the ceiling; big flat drum lamps in yellow cloth, tables and chairs of red cherry, a high table with
# flowers, and across the far end the bar with a blue wave on its front, a glass case, three screens and a shelf with jars. A hall goes on beside it to the right.
# Measured from three photographs; the tables stand a step farther from the door than there, so that the door can open inward and people come by.
import math, random, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, wares as W_, fronts as S, greens as G_
from parts import At
TAU = math.pi * 2
T, TD, H, CREAM = 0.14, 0.10, 3.36, 2.60      # the front plane's wall, the thinner ones of the niche; the ceiling; how high the cream boards go
XL, XR = -3.71, 3.81      # the side walls; x = 0 is the middle of the door, y = 0 the inner side of the big panes
YD = 1.03      # the outer face of the wall the door is in
C0, C1, I0, I1 = Vector((-1.50, -T)), Vector((1.57, -T)), Vector((-1.15, YD)), Vector((1.16, YD))      # the corners of the niche, outer face: at the street, at the door
SILL, HEAD, BAND, TOP = 0.59, 2.45, 2.87, 3.06; WINL, WINR = (-3.24, -1.55), (1.62, 3.45); DOOR = (-0.51, 0.50)
END, WEST = 4.60, -3.90      # how far the front goes: to the corner of the house, to the neighbor's
ZE, YE, PITCH = 3.12, -T - 1.60, 0.85      # the eaves and the slope of the roof
BY, BACK, HX, DEND = 9.15, 11.5, 1.36, 13.75      # the bar's front, the wall behind it, the hall's left side, the far wall
PASS = BY + 1.80
RIDGE, FAR = 6.58, -18.28; roof = lambda y: ZE + PITCH * (y - YE)      # the ridge; how far the same roof goes on over the neighbors

def inside(p, q, t):      # the inner face of a wall whose outer face runs from p to q: where it meets y = 0 and the inner face of the door's wall
    u = (q - p).normalized(); n = Vector((-u.y, u.x)); n = n if n.x * (1 if p.x + q.x > 0 else -1) > 0 else -n; a = p + n * t; at = lambda y: a + u * ((y - a.y) / u.y); return at(0.0), at(YD + TD)
LA, LB = inside(C0, I0, TD); RA, RB = inside(C1, I1, TD)
r3 = lambda v: [round(v[0], 3), round(v[1], 3)]
OUTLINE = [[XL, 0], r3(LA), r3(LB), r3(RB), r3(RA), [XR, 0], [XR, DEND], [HX, DEND], [HX, BACK], [XL, BACK]]
ROOM = dict(w=round(2 * XR + 0.02, 2), d=DEND + 0.05, h=H, seed=8, outline=OUTLINE, front=dict(glass=[WINL[0], WINR[1]], sill=SILL, head=HEAD, door=list(DOOR), hinge='r', wall=T, own=True, gate=dict(a=[DOOR[0], round(YD + TD, 3)], b=[DOOR[1], round(YD + TD, 3)]), at=dict(b='804714458', wall=0, s=18.3), cuts=[[0, 14.4, 22.95, 99]]))
LOOKS = [dict(id='thruline', suits=['cafe'], art1='lake', nameBack='#f2f1ec', nameInk='#2a2c2f', boardBack='#0d1a28', boardInk='#e8eff6', warm='#ffe6c6', lamps=1.25)]
SIZES = dict(coffee_grinder=(0.2, 0.25, 0.55), till=(0.34, 0.19, 0.23))


GAIN = 1.9      # how much brighter all lamps are than the numbers below say: these only tell what they are to each other. Set beside the photographs: turn this first if the room is too dark or too bright
def build(K):
    lamp = K.lamp; K.lamp = lambda kind, x, y, z, lm=800, k=2900, **q: lamp(kind, x, y, z, lm=lm * GAIN, k=2750 + (k - 2300) * 0.7, **q)
    f = P.fixtures(K); cherry = S.dyed(K, 'wood_oak', '#5c2217', rough=0.5, coat=0.6, slot='wood')
    m = dict(K=K, f=f, rnd=K.rnd, cream=K.paint('#ecdcb4', 0.55, slot='wall', name='cream'), dark=K.paint('#3a2f2a', 0.62, slot='ceil', name='brown_dark'), floor=S.dyed(K, 'concrete_stained', '#776a4b', slot='floor'), red=S.dyed(K, 'concrete_stained', '#5c2325', slot='floor2'), cherry=cherry, black=K.paint('#17171a', 0.45, name='black'), steel=K.paint('#bcbfc1', 0.27, 1.0, name='steel_satin'), zinc=K.paint('#b3b6b8', 0.40, 0.9, name='zinc'), white=K.paint('#efede7', 0.4, name='white'),
        coal=K.paint('#3d4147', 0.42, name='charcoal'), coal2=K.paint('#33363b', 0.42, name='charcoal_dark'), door=K.paint('#eae7df', 0.42, name='door_white'), trim=K.paint('#ecebe6', 0.45, name='trim_white'), lap=K.paint('#83868b', 0.6, name='boards_gray'), mustard=K.paint('#e2b63a', 0.5, name='mustard'), ink=K.paint('#26282b', 0.6, name='ink'), glass=K.glass('#f3f8f7', 0.0), darkwood=S.dyed(K, 'wood_oak', '#4a372b', rough=0.8), vinyl=K.mat('vinyl', tint='#55606b'), sun=S.picture(K, 'thru_sun', rough=0.5, fine=(1024, 74)), faces=S.picture(K, 'thru_faces', rough=0.35, fine=(1024, 66)))
    m.update(A=At(K, 0, -T, 180), L=At(K, XL, 0, 90), R=At(K, XR, 0, 270), B=At(K, 0, BACK), F=At(K, 0, BY)); P.ghosts(K, SIZES)
    for part in (shell, windows, niche, eaves, gable, before, frames, bar, behind, sides, tables, lamps): part(**m)
    ways(K); P.wear(K, 0.10); S.finish(K); P.tidy(K)
    # a: the photograph of the room (the tables are nearer there); s: the front by night, t: by day
    K.cam('a', (-0.34, 1.75, 1.75), (-0.34 + 0.1, 5.5, 1.24), 13.2); K.cam('s', (-0.59, -4.26, 1.54), (-0.59 + 0.75, 1.69, 1.60), 22.0); K.cam('t', (1.03, -7.45, 1.57), (1.03 - 0.59, -1.45, 2.32), 25.9); K.cam('b', (-3.0, 6.6, 1.62), (2.2, 0.0, 1.3), 18); K.cam('c', (2.6, 10.6, 1.62), (-1.6, 3.0, 1.5), 18); K.cam('u', (7.5, -9.5, 1.65), (-0.3, 0, 2.6), 26); K.cam('v', (-8.5, -8.5, 1.65), (0.6, 0, 2.6), 26)


# ------------------------------------------------------------------------- the room
def shell(K, floor, red, dark, cream, L, R, B, black, white, darkwood, A, **_):
    P.sheet(K, 'floor', XL, 0, XR, BACK, 0, floor); P.sheet(K, 'floor', HX, BACK, XR, DEND, 0, floor); P.sheet(K, 'floor2', -1.00, 2.05, 1.04, 7.6, 0.002, red)
    P.sheet(K, 'ceil', XL, 0, XR, BACK, H, dark, False); P.sheet(K, 'ceil', HX, BACK, XR, DEND, H, dark, False); E = At(K, 0, DEND); G = At(K, HX, 0, 90)
    for Q, a0, a1, name in ((L, 0, 9.95, 'wall_l'), (R, -DEND, 0, 'wall_r'), (E, HX, XR, 'wall_e')): Q.face(name, a0, 0, a1, CREAM, 0, cream); Q.face('over', a0, CREAM, a1, H, 0, dark); Q.box('cornice', a0, -0.030, CREAM - 0.07, a1, 0, CREAM, cream, 0.006, 0); Q.box('skirt', a0, -0.014, 0, a1, 0, 0.13, cream, 0.004, 0)
    L.face('wall_b', 9.95, 0, BACK, H, 0, black); G.face('wall_h', PASS, 0, DEND, H, 0, dark); At(K, HX - 0.10, 0, 270).face('wall_k', -BACK, 0, -PASS, H, 0, dark); At(K, 0, PASS).face('post', HX - 0.10, 0, HX, H, 0, dark)      # (the staff come in between the bar and this wall)
    for i in range(12):      # the thin moldings that part the boards
        y = 0.90 + 1.105 * i
        if y < 9.5: L.box('batten', y - 0.028, -0.014, 0.13, y + 0.028, 0, CREAM - 0.07, cream, 0.004, 0)
        if y < DEND - 0.1: R.box('batten', -y - 0.028, -0.014, 0.13, -y + 0.028, 0, CREAM - 0.07, cream, 0.004, 0)
    E.box('batten', 2.55, -0.014, 0.13, 2.606, 0, CREAM - 0.07, cream, 0.004, 0)
    P.wall(B, 'wall_back', XL, HX, H, black, [(-2.95, 0.98, 1.06, 2.46)], t=0.12, jamb=darkwood, solid=False); [B.box('post', x - 0.045, -0.02, 1.06, x + 0.045, 0.12, 2.46, darkwood, 0.004) for x in (-1.62, -0.32)]
    K0 = At(K, 0, BACK + 1.7); K0.face('kitchen', XL, 0.8, HX, H - 0.4, 0, white); At(K, XL, 0, 90).face('kitchen', BACK + 0.12, 0.8, BACK + 1.7, H - 0.4, 0, white); At(K, HX - 0.03, 0, 270).face('kitchen', -BACK - 1.7, 0.8, -BACK - 0.12, H - 0.4, 0, white); P.sheet(K, 'kitchen', XL, BACK + 0.12, HX, BACK + 1.7, H - 0.4, white, False); P.sheet(K, 'kitchen', XL, BACK + 0.12, HX, BACK + 1.7, 0.9, K.paint('#b9bcbe', 0.35, 0.8, name='worktop'))
    for a, n in ((-2.3, 'shelf_wall_steel'), (-0.9, 'shelf_wall_steel'), (0.4, 'shelf_wall_steel')): K0.put(n, a, 0, 1.42, 180, 0.95, solid=False)
    [K.lamp('panel', a, BACK + 0.95, H - 0.44, lm=1300, k=3900, w=1.0, d=0.3) for a in (-2.2, 0.0)]
    K.wall([(DOOR[1], YD + TD), r3(RB), r3(RA), (XR, 0), (XR, DEND), (HX, DEND), (HX, PASS), (HX - 0.10, PASS), (HX - 0.10, BACK)]); K.wall([(XL, BACK), (XL, 0), r3(LA), r3(LB), (DOOR[0], YD + TD)])


# ------------------------------------------------------------------------- the front: panes and niche
def corners(K):      # the slanted walls, seen from the street, and the wall of the door
    return S.wall_at(K, C0, I0), S.wall_at(K, I1, C1), At(K, 0, YD, 180)

def windows(K, A, coal, coal2, cream, white, trim, sun, mustard, ink, **_):
    SL, SR, D = corners(K); I = S.inner(A, T); thin = dict(frame=0.045, bar=0.04, deep=0.04, case=0.06); dark = K.paint('#2c2f33', 0.5, name='frame_in')
    S.bay(A, *WINL, SILL, HEAD, T, 0.06, 1, 1, coal, cream, coal, cream, **thin); S.bay(A, *WINR, SILL, HEAD, T, 0.06, 1, 1, coal, cream, coal, cream, **thin); Lg = SL.long
    S.bay(SL, 0.06, Lg - 0.10, SILL, HEAD, TD, 0.05, 1, 1, coal, cream, coal, cream, **thin); S.bay(SR, 0.10, SR.long - 0.06, SILL, HEAD, TD, 0.05, 1, 1, coal, cream, coal, cream, **thin)
    with S.Out(K):
        P.wall(A, 'wall', WEST, C0.x, TOP, coal, [(*WINL, SILL, HEAD)], solid=False); P.wall(A, 'wall', C1.x, END, TOP, coal, [(*WINR, SILL, HEAD)], solid=False); A.face('wall', C0.x, BAND, C1.x, TOP, 0, coal); P.wall(SL, 'wall', 0, SL.long, BAND, coal, [(0.06, Lg - 0.10, SILL, HEAD)], solid=False); P.wall(SR, 'wall', 0, SR.long, BAND, coal, [(0.10, SR.long - 0.06, SILL, HEAD)], solid=False)
        K.add('ceil', [(C0.x, -T, BAND), (I0.x, YD, BAND), (I1.x, YD, BAND), (C1.x, -T, BAND)], [(0, 1, 2, 3)], coal2)
        # boards round the corners and between the windows and the panels: thin frames, as a carpenter covers his joints
        for B, a0, a1, z0, z1 in ((A, WINL[0] - 0.06, C0.x + 0.01, HEAD, HEAD + 0.075), (A, C1.x - 0.01, WINR[1] + 0.06, HEAD, HEAD + 0.075), (SL, -0.01, Lg, HEAD, HEAD + 0.075), (SR, 0, SR.long + 0.01, HEAD, HEAD + 0.075), (A, C0.x - 0.02, C1.x + 0.02, BAND, BAND + 0.05), (A, WEST, END, TOP - 0.05, TOP)): B.box('band', a0, -0.018, z0, a1, 0, z1, coal2, 0.004)
        for B, a0, a1 in ((A, WINL[0] - 0.06, C0.x + 0.015), (A, C1.x - 0.015, WINR[1] + 0.06), (SL, -0.015, Lg), (SR, 0, SR.long + 0.015)): B.box('sill', a0, -0.035, SILL - 0.055, a1, 0.02, SILL - 0.005, coal2, 0.006); B.box('foot', a0, -0.012, 0, a1, 0, 0.075, coal2, 0.004)
        for B, a0, a1 in ((A, C0.x - 0.05, C0.x + 0.004), (A, C1.x - 0.004, C1.x + 0.05), (SL, 0, 0.055), (SR, SR.long - 0.055, SR.long)): B.box('corner', a0, -0.012, 0.075, a1, 0, HEAD, coal2, 0.004)
        # the painted boards: big ones under the panes, small ones beside them, each a piece of the same picture
        def art(B, a0, a1, u0, u1, z0=0.095, z1=0.505): B.quad('art', [(a0, -0.004, z0), (a1, -0.004, z0), (a1, -0.004, z1), (a0, -0.004, z1)], sun, uv=[(u0, 0.02), (u1, 0.02), (u1, 0.98), (u0, 0.98)]); [B.box('bead', *q, coal2, 0.003) for q in ((a0 - 0.02, -0.012, z0 - 0.02, a1 + 0.02, 0, z0), (a0 - 0.02, -0.012, z1, a1 + 0.02, 0, z1 + 0.02), (a0 - 0.02, -0.012, z0, a0, 0, z1), (a1, -0.012, z0, a1 + 0.02, 0, z1))]
        art(A, -3.18, -1.60, 0.0, 1.0); art(A, 1.67, 3.40, 0.0, 1.0); art(SL, 0.10, Lg - 0.13, 0.18, 0.83); art(SR, 0.13, SR.long - 0.10, 0.36, 1.0); art(D, -1.07, -0.60, 0.36, 0.66); art(D, 0.60, 1.07, 0.70, 1.0)
        # piers at both ends with a raised frame, the last piece up to the corner of the house
        for a0, a1 in ((WEST + 0.02, -3.40), (3.60, 4.02)):
            A.box('pier', a0, -0.05, 0, a1, 0, TOP - 0.05, coal, 0.005); A.box('plinth', a0 - 0.015, -0.065, 0, a1 + 0.015, 0, 0.16, coal2, 0.005)
            for z0, z1 in ((0.24, 0.62), (0.72, 2.80)): A.mold('panel', [(a0 + 0.07, -0.05, z0), (a1 - 0.07, -0.05, z0), (a1 - 0.07, -0.05, z1), (a0 + 0.07, -0.05, z1)], (0, -1, 0), [[0, 0], [0.004, 0.012], [0.018, 0.012], [0.024, 0]], coal2, closed=True)
        # the name on both panes, a hand behind the outer face
        for c in (-2.395, 2.535):
            b = 0.056; w2 = S.both(K, '#f2f1ec'); S.letters(A, 'thruline', c, 1.665, 0.272, w2, 'slab', 0, 0.0, b=b, res=2, wide=1.33); S.letters(A, 'COFFEE CO.', c - 0.36, 1.475, 0.062, w2, 'mont_700', 0, 0.10, b=b, res=1, wide=0.62); A.face('bar', c, 1.480, c + 0.665, 1.532, b, S.both(K, '#e2b63a'))
        # the sign that hangs across the walk, the same on both sides
        for h, s in ((90, -1), (270, 1)): Q = At(K, 2.62 + 0.014 * (1 if h == 270 else -1) * -1, -T - 0.52, h); Q.face('sign', -0.42, 2.46, 0.42, 2.94, 0.0, trim); S.letters(Q, 'thruline', 0.0, 2.665, 0.155, ink, 'slab', 0, 0.0, b=-0.002, res=2, wide=0.68); S.letters(Q, 'COFFEE CO.', -0.17, 2.562, 0.036, ink, 'mont_700', 0, 0.10, b=-0.002, res=1, wide=0.34); Q.face('bar', 0.04, 2.564, 0.34, 2.594, -0.002, mustard)
        Z = At(K, 2.62, -T - 0.52, 180); [Z.box('edge', *q, trim, 0.002) for q in ((-0.013, -0.42, 2.455, 0.013, 0.42, 2.462), (-0.013, -0.42, 2.938, 0.013, 0.42, 2.945), (-0.013, -0.424, 2.455, 0.013, -0.418, 2.945), (-0.013, 0.418, 2.455, 0.013, 0.424, 2.945))]; [Z.pipe('rod', [(0, b, 2.94), (0, b, TOP)], 0.005, coal2, 6, 1) for b in (-0.33, 0.33)]
    # the room's side of these walls
    P.wall(I, 'wall_front', -LA.x, -XL, H, cream, [(-WINL[1], -WINL[0], SILL, HEAD)], solid=False); P.wall(I, 'wall_front', -XR, -RA.x, H, cream, [(-WINR[1], -WINR[0], SILL, HEAD)], solid=False)
    JL, JR = S.inner(SL, TD), S.inner(SR, TD)
    u = lambda J, v: (J.M.inverted() @ Vector((v.x, v.y, 0))).x; a = sorted((u(JL, LA), u(JL, LB))); P.wall(JL, 'wall_slant', a[0], a[1], H, cream, [(-Lg + 0.10, -0.06, SILL, HEAD)], solid=False); a = sorted((u(JR, RA), u(JR, RB))); P.wall(JR, 'wall_slant', a[0], a[1], H, cream, [(-SR.long + 0.06, -0.10, SILL, HEAD)], solid=False)

def niche(K, A, coal, coal2, cream, door, white, steel, trim, ink, glass, f, **_):
    SL, SR, D = corners(K); I = S.inner(D, TD); q = dict(frame=0.03, bar=0.03, deep=0.035, case=0.045)
    S.bay(D, -1.075, -0.555, 0.57, 2.47, TD, 0.05, 1, 1, coal, cream, coal, cream, **q); S.bay(D, 0.555, 1.075, 0.57, 2.47, TD, 0.05, 1, 1, coal, cream, coal, cream, **q); S.bay(D, -0.50, 0.49, 2.11, 2.41, TD, 0.05, 1, 1, coal, cream, coal, cream, **q)
    with S.Out(K):
        P.wall(D, 'wall', I0.x, I1.x, BAND, coal, [(-1.075, -0.555, 0.57, 2.47), (0.555, 1.075, 0.57, 2.47), (-0.50, 0.49, 2.11, 2.41), (*DOOR, 0, 2.05)], solid=False)
        for x, s in ((DOOR[0], 1), (DOOR[1], -1)): D.quad('reveal', [(x, 0, 0), (x, TD, 0), (x, TD, 2.05), (x, 0, 2.05)][::s], coal)
        D.quad('reveal', [(DOOR[0], 0, 2.05), (DOOR[0], TD, 2.05), (DOOR[1], TD, 2.05), (DOOR[1], 0, 2.05)], coal); D.box('saddle', DOOR[0], 0, 0, DOOR[1], TD, 0.012, K.paint('#8f9193', 0.4, 1.0, name='saddle'), 0.003)
        [D.box('stop', *v, coal2, 0.003) for v in ((DOOR[0] - 0.035, -0.014, 0, DOOR[0], 0, 2.085), (DOOR[1], -0.014, 0, DOOR[1] + 0.035, 0, 2.085), (DOOR[0], -0.014, 2.05, DOOR[1], 0, 2.085), (-1.10, -0.012, 0, 1.10, 0, 0.06))]
        S.letters(D, '136', 0.02, 2.215, 0.095, S.both(K, '#f2f1ec'), 'mont_400', 0, 0.22, b=0.046, res=2); D.box('strip', -1.06, -0.012, 2.565, 1.06, 0, 2.715, trim, 0.003); S.letters(D, 'COMMUNITY THRU COFFEE', 0, 2.604, 0.075, ink, 'mont_400', 0, 0.16, b=-0.0135, res=1, wide=1.98)
        D.turn('light', [[0.0, -0.115], [0.044, -0.115], [0.048, -0.11], [0.048, 0.0]], 0.02, -0.55, BAND, K.paint('#8c9094', 0.35, 0.9, name='can'), 18); D.turn('bulb', [[0.0, -0.1165], [0.038, -0.1165]], 0.02, -0.55, BAND, K.glow('#ffe3b4', 9), 14)
        A.box('mat', -0.72, 0.42, 0, 0.72, T + YD - 0.10, 0.012, K.paint('#1d1e20', 0.95, name='mat'), 0.004); V = [(C0.x, -T, 0.004), (C1.x, -T, 0.004), (I1.x, YD, 0.004), (I0.x, YD, 0.004)]; K.add('paving', V, [(0, 1, 2, 3)], S.dyed(K, 'tile_slate', '#5d6064'))
    S.leaves(D, DOOR[0], DOOR[1], 2.05, 0.055, door, door, steel, False, 0.135, 0.42, 0.155, 0.0, pull='thumb')
    with S.Out(K, 'door'):      # its steel plate, the slot for letters, the letter in a ring on the glass
        D.box('kick', -0.42, 0.028, 0.07, 0.41, 0.032, 0.235, steel, 0.001); D.box('slot', -0.16, 0.026, 0.30, 0.18, 0.032, 0.365, steel, 0.003); D.turn('ring', [[0.150, 0.0], [0.150, 0.0015], [0.162, 0.0015], [0.162, 0.0]], -0.005, 0.052, 1.46, white, 36, 1); S.letters(D, 't', -0.005, 1.365, 0.190, S.both(K, '#f2f1ec'), 'slab', 0, b=0.052, res=3); S.letters(D, '8am - 9pm', -0.005, 1.20, 0.028, S.both(K, '#f2f1ec'), 'mont_400', 0, 0.05, b=0.052, res=1)
    ix = lambda v: -v.x; P.wall(I, 'wall_door', ix(RB), ix(LB), H, cream, [(-1.075, -0.555, 0.57, 2.47), (0.555, 1.075, 0.57, 2.47), (-0.49, 0.50, 2.11, 2.41), (-DOOR[1], -DOOR[0], 0, 2.05)], solid=False); P.casing(I, -DOOR[1], -DOOR[0], 2.05, cream, prof=[[0, 0], [0, 0.012], [0.03, 0.012], [0.03, 0]]); K.kept['panes'].append(dict(a=I.xy(-DOOR[1] + 0.14, 0.02), b=I.xy(-DOOR[0] - 0.14, 0.02), z0=0.43, z1=1.88))
    P.exit_sign(I, f, 0.0, 2.72); I.box('mat', -0.75, -1.05, 0, 0.75, -0.10, 0.009, K.paint('#232528', 0.95, name='mat_in'), 0.004)


# ------------------------------------------------------------------------- the front: eaves, roof, gable
def bar2(A, p, q, w, b0, b1, mat, name='trim'):      # a board from p to q (a, z), its upper edge on that line, w wide, from b0 back to b1
    p, q = Vector(p), Vector(q); u = (q - p).normalized(); n = Vector((u.y, -u.x)); n = n if n.y < 0 else -n; c = [p, q, q + n * w, p + n * w]; V = [(v.x, b, v.y) for b in (b0, b1) for v in c]; F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; A.mesh(name, V, F if u.x * n.y - u.y * n.x < 0 else [f[::-1] for f in F], mat)

def laps(A, left, right, z0, z1, mat, step=0.127, b=0.0):      # boards that overlap, each a little out at its foot. left(z), right(z): how far they go at that height
    V, F = [], []; z = z0
    while z < z1 - 0.004:
        t = min(z1, z + step); a, b1, c, d = left(z), right(z), right(t), left(t); k = len(V); V += [(a, b - 0.020, z), (b1, b - 0.020, z), (c, b - 0.004, t), (d, b - 0.004, t), (a, b, z), (b1, b, z)]; F += [(k, k + 1, k + 2, k + 3), (k + 4, k + 5, k + 1, k)]; z += step
    A.mesh('laps', V, F, mat)

def eaves(K, A, trim, lap, coal, coal2, darkwood, **_):
    shingle = S.dyed(K, 'shingles', '#74716c'); brown = K.paint('#4a3a2f', 0.8, name='porch_boards'); y1 = YE + (RIDGE - ZE) / PITCH; yb = 2 * y1 + 0.05; Y = lambda y: y + T      # (A's b is counted from the outer face)
    with S.Out(K):
        # the ceiling of the walk: a pale strip along the wall, then dark boards to the gutter
        K.add('soffit', [(WEST, -T - 0.56, TOP), (WEST, -T, TOP), (END, -T, TOP), (END, -T - 0.56, TOP)], [(0, 1, 2, 3)], K.paint('#a9b0b8', 0.6, name='soffit')); n = 7; w = (1.60 - 0.56 - 0.06) / n
        A.box('edge', WEST, -0.60, TOP - 0.07, END, -0.55, TOP + 0.02, coal2, 0.004)
        for i in range(n): b = -0.60 - w * i; A.box('board', WEST, b - w + 0.006, TOP - 0.022, END, b, TOP, brown, 0.003, 0)
        # the gutter: an ogee of white tin, its boards behind it
        A.mold('gutter', [(WEST, -1.60, 2.86), (END + 0.06, -1.60, 2.86)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.04], [0.05, 0.075], [0.11, 0.085], [0.16, 0.115], [0.235, 0.125], [0.25, 0.125], [0.25, 0.11], [0.236, 0.10], [0.236, 0.0]], trim); A.box('fascia', WEST, -1.60, 2.84, END, -1.565, 3.12, trim, 0.004)
        # the roof: one sheet of shingles, thick at its foot
        k = math.hypot(1, PITCH); s1 = (y1 - YE) * k; q = lambda a, y, z: (a, Y(y), z); A.quad('roof', [q(WEST, YE - 0.06, roof(YE - 0.06) + 0.03), q(END + 0.05, YE - 0.06, roof(YE - 0.06) + 0.03), q(END + 0.05, y1, roof(y1) + 0.03), q(WEST, y1, roof(y1) + 0.03)], shingle, uv=[(WEST, 0), (END + 0.05, 0), (END + 0.05, s1 + 0.08), (WEST, s1 + 0.08)]); A.quad('roof', [q(WEST, YE - 0.06, roof(YE - 0.06)), q(END + 0.05, YE - 0.06, roof(YE - 0.06)), q(END + 0.05, YE - 0.06, roof(YE - 0.06) + 0.03), q(WEST, YE - 0.06, roof(YE - 0.06) + 0.03)], shingle, uv=[(0, 0), (8, 0), (8, 0.03), (0, 0.03)])
        s0 = (0 - YE) * k; A.quad('roof', [q(FAR, 0.0, roof(0) + 0.03), q(WEST, 0.0, roof(0) + 0.03), q(WEST, y1, roof(y1) + 0.03), q(FAR, y1, roof(y1) + 0.03)], shingle, uv=[(FAR, s0), (WEST, s0), (WEST, s1), (FAR, s1)]); A.quad('roof', [q(END + 0.05, yb, roof(0) + 0.03), q(FAR, yb, roof(0) + 0.03), q(FAR, y1, roof(y1) + 0.03), q(END + 0.05, y1, roof(y1) + 0.03)], shingle, uv=[(0, 0), (END - FAR, 0), (END - FAR, s1 - s0), (0, s1 - s0)])
        A.box('ridge', FAR, Y(y1) - 0.10, roof(y1) - 0.02, END + 0.05, Y(y1) + 0.12, roof(y1) + 0.045, shingle, 0.01)
        # both ends: a white board along the slope, gray boards under it
        for h, x, L_, two in ((90, END, [(YE, 2.86), (0.0, TOP), (0.0, 4.4), (yb, 4.4), (yb, roof(0)), (y1, RIDGE), (YE, ZE)], 1), (270, WEST, [(YE, 2.86), (0.0, 2.86), (0.0, roof(0.0)), (YE, ZE)], 1), (270, FAR, [(0.0, 4.4), (yb, 4.4), (yb, roof(0)), (y1, RIDGE), (0.0, roof(0))], 0)): sg = 1 if h == 90 else -1; V = [(y * sg, 0.0, z) for y, z in L_[::sg]]; f_ = tuple(range(len(V))); [At(K, x, 0, h).mesh('end', V, [q_], lap) for q_ in ((f_, f_[::-1]) if two else (f_,))]
        # bulbs on a black cord from hook to hook
        glow = K.glow('#ffd9a0', 7.0); x0 = WEST + 0.35; n = 9; d = 0.925
        for i in range(n):
            x = x0 + i * d; A.turn('hook', [[0.0, -0.02], [0.012, -0.018], [0.014, 0.0]], x, -1.36, 2.862 + 0.17, coal2, 6); A.turn('socket', [[0.0, 0.0], [0.014, 0.0], [0.016, 0.05], [0.008, 0.075], [0.0, 0.08]], x, -1.36, 2.85, coal2, 7); A.turn('bulb', [[0.0, -0.085], [0.018, -0.078], [0.030, -0.055], [0.028, -0.032], [0.014, -0.006]], x, -1.36, 2.85, glow, 8); A.pipe('hang', [(x, -1.36, 2.92), (x, -1.36, 3.03)], 0.004, coal2, 5, 1)
            if i < n - 1: A.pipe('cord', [(x, -1.36, 2.925), (x + d * 0.25, -1.36, 2.885), (x + d * 0.5, -1.36, 2.872), (x + d * 0.75, -1.36, 2.885), (x + d, -1.36, 2.925)], 0.0045, coal2, 5, 2)

def gable(K, A, trim, lap, **_):      # gray boards under a small roof of its own, white boards along its edges, a round vent
    shingle = S.dyed(K, 'shingles', '#74716c'); yf = -1.14; b = yf + T; x0, x1 = -1.78, 1.80; z0, z1 = roof(yf) - 0.05, 4.42; ex, za, ze = 2.16, 5.70, 4.60; up = (za - ze) / ex
    with S.Out(K):
        laps(A, lambda z: x0, lambda z: x1, z0 + 0.10, z1, lap, 0.127, b); A.face('wall', x0, z0, x1, z1, b, lap); A.box('flash', x0 - 0.04, b - 0.05, z0 - 0.02, x1 + 0.04, b, z0 + 0.10, K.paint('#2f3338', 0.4, 0.8, name='flashing'), 0.004)
        for x, s in ((x0, -1), (x1, 1)):
            A.box('corner', min(x, x + s * 0.10) - 0.0, b - 0.028, z0, max(x, x + s * 0.10), b + 0.02, z1, trim, 0.004); X = x + s * 0.10; zc = za + 0.03 - abs(X) * up; yb = YE + (zc - ZE) / PITCH; A.mesh('cheek', [(X, b, z0), (X, b, zc), (X, yb + T, zc)], [(0, 1, 2) if s < 0 else (2, 1, 0)], lap)
        # the band over them, the triangle, the boards along its slopes
        A.box('band', -ex, b - 0.10, z1, ex, b + 0.04, ze - 0.02, trim, 0.006); A.box('under', -ex, b - 0.10, z1 - 0.012, ex, b + 0.45, z1, trim, 0.003); half = lambda z: max(0.0, (za - 0.06 - z) / up); laps(A, lambda z: -half(z), half, ze - 0.02, za - 0.07, lap, 0.127, b - 0.02)
        for s in (-1, 1): bar2(A, (0, za), (s * (ex + 0.06), za - (ex + 0.06) * up), 0.155, b - 0.12, b + 0.02, trim)
        yr = YE + (za + 0.05 - ZE) / PITCH; ye = YE + (ze + 0.0 - ZE) / PITCH
        for s in (-1, 1):
            e = ex + 0.10; zz = za + 0.03 - e * up; pts = [(0, b - 0.17, za + 0.03), (s * e, b - 0.17, zz), (s * e, ye + T, zz), (0, yr + T, za + 0.03)]; L = math.hypot(e, e * up); uv = [(0, L), (0, 0), (ye + T - b + 0.17, 0), (yr + T - b + 0.17, L)]; o = 1 if s > 0 else -1; A.quad('roof', pts[::o], shingle, uv=uv[::o]); low = [(x, y, z - 0.03) for x, y, z in pts]; A.quad('roof', [pts[1], pts[0], low[0], low[1]][::o], shingle, uv=[(0, 0), (L, 0), (L, 0.03), (0, 0.03)]); A.quad('roof', [pts[2], pts[1], low[1], low[2]][::o], shingle, uv=[(0, 0), (1, 0), (1, 0.03), (0, 0.03)])
        zc = 4.99; A.turn('vent', [[0.272, 0.0], [0.272, 0.035], [0.262, 0.045], [0.215, 0.045], [0.205, 0.035], [0.205, 0.0]], 0, b - 0.02, zc, trim, 40, 1); A.turn('hole', [[0.205, 0.004], [0.0, 0.004]], 0, b - 0.02, zc, K.paint('#54575b', 0.8, name='shade'), 28, 1)
        for i in range(6): z = zc - 0.165 + i * 0.066; w = math.sqrt(max(0.0, 0.203 ** 2 - (z - zc) ** 2)); A.prism('louver', 0, [(b - 0.026, z + 0.018), (b - 0.058, z - 0.024), (b - 0.052, z - 0.028), (b - 0.022, z + 0.010)], -w, w, trim, 0, None)


# ------------------------------------------------------------------------- before it
def fold_chair(A, m, wire):      # a folding chair of flat steel: crossed legs, a seat and a back of slats
    for s in (-1, 1):
        x = s * 0.185; A.prism('leg', 0, [(-0.235, 0.0), (-0.205, 0.0), (0.225, 0.80), (0.197, 0.80)], x - 0.004, x + 0.004, m, 0.001); A.prism('leg', 0, [(0.225, 0.0), (0.255, 0.0), (-0.160, 0.445), (-0.190, 0.445)], x - s * 0.012 - 0.004, x - s * 0.012 + 0.004, m, 0.001); A.box('rail', x - s * 0.024 - 0.004, -0.205, 0.430, x - s * 0.024 + 0.004, 0.17, 0.448, m, 0.001)
    for i in range(6): y = -0.195 + i * 0.066; A.box('slat', -0.20, y, 0.448, 0.20, y + 0.052, 0.459, m, 0.003)
    for z in (0.655, 0.755): y = 0.140 + (z - 0.655) * 0.54; A.prism('back', 0, [(y - 0.006, z), (y + 0.002, z), (y + 0.038, z + 0.062), (y + 0.030, z + 0.062)], -0.20, 0.20, m, 0.002)
    A.pipe('foot', [(-0.185, -0.22, 0.012), (0.185, -0.22, 0.012)], 0.005, m, 6, 1); A.pipe('foot', [(-0.175, 0.24, 0.012), (0.175, 0.24, 0.012)], 0.005, m, 6, 1)

def fold_table(A, m, r=0.33):      # its round top with a rim, two pairs of crossed legs
    A.turn('top', [[0.0, 0.708], [r - 0.004, 0.708], [r, 0.704], [r, 0.682], [r - 0.006, 0.682], [r - 0.006, 0.698], [0.0, 0.698]][::-1], 0, 0, 0, m, 36, smooth=35)
    for s in (-1, 1): A.prism('leg', 0, [(-0.26, 0.0), (-0.232, 0.0), (0.225, 0.695), (0.197, 0.695)], s * 0.19 - 0.004, s * 0.19 + 0.004, m, 0.001); A.prism('leg', 0, [(0.232, 0.0), (0.26, 0.0), (-0.197, 0.695), (-0.225, 0.695)], s * 0.178 - 0.004, s * 0.178 + 0.004, m, 0.001)
    for y in (-0.245, 0.245): A.pipe('foot', [(-0.19, y, 0.012), (0.19, y, 0.012)], 0.005, m, 6, 1)

def conifer(A, seed=3, high=1.32, r0=0.44, n=430):      # a clipped thuja: flat sprays that stand up and out all over a cone
    K = A.K; r = random.Random(seed); greens = [G_.leafy(K, c, 0.7) for c in ('#6d7a2c', '#87923a', '#4f5f24', '#9aa347')]; B = {i: ([], []) for i in range(4)}; rad = lambda t: r0 * (1 - t) ** 0.72 * (0.55 + 0.45 * min(1, t * 7)) + 0.012
    A.turn('core', [[rad(t) * 0.80, high * t] for t in (0.0, 0.1, 0.25, 0.45, 0.65, 0.85)] + [[0.0, high * 0.97]], 0, 0, 0, K.paint('#2f3a18', 0.95, name='leaf_core'), 14, smooth=50)
    for i in range(n):
        t = (i + 0.5) / n; t = 1 - (1 - t) ** 0.62; a = i * 2.39996 + r.uniform(-0.3, 0.3); q = rad(t) * r.uniform(0.80, 0.98); c, s = math.cos(a), math.sin(a); o = Vector((c * q, s * q, high * t)); L = r.uniform(0.12, 0.19) * (1.1 - 0.5 * t); f = Vector((c * 0.55, s * 0.55, 0.84)).normalized(); w = Vector((-s, c, r.uniform(-0.5, 0.5))).normalized(); V, F = B[r.choices(range(4), (5, 4, 3, 1.5))[0]]
        for g in (-0.55, 0.0, 0.55): d = (f + w * g).normalized(); k = len(V); e = d.cross(Vector((c, s, 0))).normalized() * L * 0.17; l = L * (1 if g == 0 else 0.8); V += [tuple(o), tuple(o + d * l * 0.55 + e), tuple(o + d * l), tuple(o + d * l * 0.55 - e)]; F += [(k, k + 1, k + 2, k + 3)]
    for i, (V, F) in B.items(): A.mesh('leaf', V, F, greens[i], smooth=True, sharp=80)

def before(K, A, coal, trim, darkwood, **_):
    col = dict(blue='#4f8db0', yellow='#e6c63c', white='#ecece7'); lac = K.paint('#ffffff', 0.38, slot='tint', name='lacquer'); P.own(K, 't_chair', lambda B: fold_chair(B, lac, lac), solid=[[-0.21, -0.22, 0.21, 0.26, 0.82]]); P.own(K, 't_table', lambda B: fold_table(B, lac), solid=[[-0.30, -0.30, 0.30, 0.30, 0.71]])
    put = lambda n, x, y, h, **k: K.put(n, x, -T + y, -0.02, h=h, part='front', **k)
    for (x, y), t, c, d in (((2.70, -0.74), 'blue', ('yellow', 'blue'), 8), ((-2.55, -0.80), 'white', ('blue', 'yellow'), -10)): put('t_table', x, y, 90 + d, tint=col[t]); put('t_chair', x - 0.62, y - 0.02, 90 + d, tint=col[c[0]]); put('t_chair', x + 0.62, y + 0.03, 270 + d, tint=col[c[1]])
    # the evergreen in its tall tub at the right end
    tub = P.own(K, 't_tub', lambda B: B.mesh('tub', [(sx * w, sy * w, z) for z, w in ((0.0, 0.165), (0.60, 0.235), (0.62, 0.235), (0.62, 0.205), (0.56, 0.20)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(4) for i in range(4)] + [(16, 17, 18, 19)], K.paint('#4a3a30', 0.55, name='tub')), solid=[[-0.24, -0.24, 0.24, 0.24, 1.8]]); put(tub, 4.28, -0.42, 172)
    with S.Out(K): conifer(At(K, 4.28, -T - 0.42, 210, 0.54))
    # inside the big panes hang garlands of pink blossoms on a cord, with white ribbons at their ends
    pink = [S.both(K, c, 0.8) for c in ('#e9b7c4', '#f3d3da', '#d99aae')]; r = random.Random(7); B_ = [([], []) for _ in pink]
    with S.Out(K):
        for x0, x1 in ((WINL[0] + 0.10, WINL[1] - 0.30), (WINR[0] + 0.12, WINR[1] - 0.14)):
            cord = lambda t: (x0 + (x1 - x0) * t, HEAD - 0.075 - 0.075 * math.sin(math.pi * ((t * 2.5) % 1.0)) - 0.02 * math.sin(t * 17)); A.pipe('cord', [(cord(i / 20)[0], 0.095, cord(i / 20)[1]) for i in range(21)], 0.004, S.both(K, '#8a6a58'), 4, 1)
            for i in range(120):
                x, z = cord(r.random()); x += r.uniform(-0.03, 0.03); z += r.uniform(-0.055, 0.045); y = 0.095 + r.uniform(-0.018, 0.03); a, q = r.uniform(0, TAU), r.uniform(0.016, 0.027); t1, t2 = r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7); V, F = B_[r.randrange(3)]; k = len(V); V.append((x, y - 0.006, z))
                for j in range(5): b = a + TAU * j / 5; V.append((x + q * math.cos(b), y + q * (t1 * math.cos(b) + t2 * math.sin(b)) * 0.6, z + q * math.sin(b)))
                F += [(k, k + 1 + j, k + 1 + (j + 1) % 5) for j in range(5)]
            for x in (x0, x1): A.face('ribbon', x - 0.012, HEAD - 0.34, x + 0.012, HEAD - 0.06, 0.092, S.both(K, '#f4f1ec', 0.7))
        for m_, (V, F) in zip(pink, B_): A.mesh('blossom', V, F, m_)
        V, F = [], []      # white daisies stuck on the glass, strewn down the inner edges of both panes
        for x0, sg in ((WINL[1] - 0.13, -1), (WINR[0] + 0.10, 1)):
            for i in range(11):
                q = 0.030 + 0.030 * r.random(); x, z = x0 + sg * abs(r.gauss(0, 0.075)), HEAD - 0.20 - i * 0.145 + r.uniform(-0.05, 0.05); a = r.uniform(0, 1); k = 8
                for j in range(k): b = a + TAU * j / k; c, d = math.cos(b), math.sin(b); w = q * 0.21; o = len(V); V += [(x + c * q * u - d * w * v, 0.054, z + d * q * u + c * w * v) for u, v in ((0.22, 0), (0.65, -1), (1.0, 0), (0.65, 1))]; F.append((o, o + 1, o + 2, o + 3))
        A.mesh('daisy', V, F, S.both(K, '#f4f3ee', 0.6))


# ------------------------------------------------------------------------- the frames
def frames(K, L, R, faces, black, rnd, **_):      # black frames in rows of four, three to a board; whose face is in which goes by chance, but never the same twice side by side
    rows = (2.295, 1.905, 1.525, 1.140); w, h, t, d = 0.122, 0.152, 0.026, 0.018; last = []; r = random.Random(12)
    for A, L_ in ((L, [0.90 + 1.105 * i + c for i in range(4) for c in (0.18, 0.525, 0.87)] + [0.28, 0.64]), (R, [-(0.90 + 1.105 * i + c) for i in range(4) for c in (0.18, 0.525, 0.87)] + [-0.28, -0.64] + [-(0.90 + 1.105 * i + c) for i in (8, 9, 10, 11) for c in (0.18, 0.525, 0.87) if 0.90 + 1.105 * i + c < DEND - 0.25]), (At(K, 0, DEND), [1.60, 1.95, 2.30, 2.80, 3.15, 3.50])):
        V, F, PV, PF, UV = [], [], [], [], []
        for a in L_:
            for z in rows:
                x, y = a + r.uniform(-0.004, 0.004), z + r.uniform(-0.004, 0.004); k = len(V); q = lambda e, b: [(x - e[0], b, y - e[1]), (x + e[0], b, y - e[1]), (x + e[0], b, y + e[1]), (x - e[0], b, y + e[1])]; V += q((w, h), 0.0) + q((w, h), -d) + q((w - t, h - t), -d) + q((w - t, h - t), -0.006)
                for g in range(3): F += [(k + 4 * g + i, k + 4 * g + (i + 1) % 4, k + 4 * g + 4 + (i + 1) % 4, k + 4 * g + 4 + i) for i in range(4)]
                while (n := r.randrange(32)) in last[-6:]: pass
                last.append(n); u, v = n % 8 / 8, 1 - (n // 8 + 1) / 4; e = 0.004; k = len(PV); PV += q((w - t + 0.002, h - t + 0.002), -0.007); PF.append((k, k + 1, k + 2, k + 3)); UV += [(u + e, v + e), (u + 0.125 - e, v + e), (u + 0.125 - e, v + 0.25 - e), (u + e, v + 0.25 - e)]
        A.mesh('frames', V, F, black); A.mesh('faces', PV, PF, faces, uv=UV)


# ------------------------------------------------------------------------- the bar
def jar(A, black, white):      # a glass jar of leaves or beans with a white label, a black lid
    K = A.K; A.turn('tea', [[0.0, 0.006], [0.050, 0.006], [0.052, 0.02], [0.052, 0.135], [0.0, 0.138]], 0, 0, 0, K.paint('#4a3524', 0.8, slot='tint', name='tea'), 12); A.turn('jar', [[0.0, 0.0], [0.054, 0.0], [0.057, 0.006], [0.057, 0.150], [0.044, 0.165]], 0, 0, 0, K.glass('#f0f5f4', 0.0), 14); A.turn('lid', [[0.046, 0.160], [0.048, 0.162], [0.048, 0.185], [0.0, 0.187]], 0, 0, 0, black, 14); n = 5; A.mesh('label', [(0.0578 * math.sin(t), -0.0578 * math.cos(t), z) for t in [(-0.62 + 1.24 * i / n) for i in range(n + 1)] for z in (0.045, 0.105)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], white, smooth=True)

def cold(A, black, glass, white):      # a case for drinks: black, its front one round sheet of glass, lit from above. 1.64 wide, 0.86 deep, 1.24 high
    K = A.K; w = 0.82; n = 9; arc = [(-0.43 + 0.46 * (1 - math.cos(math.pi / 2 * i / n)), 0.50 + 0.70 * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    A.box('base', -w, -0.43, 0.05, w, 0.43, 0.46, black, 0.006); A.box('toe', -w + 0.03, -0.39, 0, w - 0.03, 0.41, 0.05, black, 0); A.box('sill', -w, -0.44, 0.46, w, 0.43, 0.50, black, 0.004); A.box('rear', -w, 0.40, 0.50, w, 0.43, 1.24, black, 0.002); A.box('top', -w, 0.03, 1.20, w, 0.43, 1.24, black, 0.004)
    for s in (-1, 1): q = [(y, z) for y, z in arc] + [(0.43, 1.20), (0.43, 0.50)]; A.prism('end', 0, [(y - 0.014, z + 0.014) for y, z in arc] + [(0.43, 1.215), (0.43, 1.165), (0.05, 1.165)] + [(y + 0.034 * math.cos(math.pi / 2 * i / n), z - 0.034 * math.sin(math.pi / 2 * i / n)) for i, (y, z) in list(enumerate(arc))[::-1]], s * w - (0.02 if s > 0 else 0), s * w + (0 if s > 0 else 0.02), black, 0.002); A.quad('side', [(s * (w - 0.01), y, z) for y, z in q], glass)
    A.mesh('front', [(x, y, z) for y, z in arc for x in (-w + 0.02, w - 0.02)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], glass, smooth=True, sharp=60); A.face('back', -w + 0.02, 0.50, w - 0.02, 1.20, 0.398, K.paint('#d9dcf0', 0.5, name='case_back'))
    for z, y0 in ((0.735, -0.24), (0.95, -0.06)): A.box('shelf', -w + 0.02, y0, z, w - 0.02, 0.39, z + 0.012, white, 0.001)
    A.box('light', -w + 0.04, 0.06, 1.180, w - 0.04, 0.10, 1.198, K.glow('#dfe2ff', 8), 0)

def bar(K, F, black, steel, glass, white, cherry, darkwood, f, rnd, dark, **_):
    x0, x1 = XL, HX - 0.04; cream = K.paint('#e9dfc6', 0.5, name='bar_cream'); Z = 0.93; F.box('body', x0, 0.03, 0, x1, 0.74, Z - 0.04, cream, 0.004); F.box('toe', x0, 0.028, 0, x1, 0.031, 0.10, black, 0); F.box('top', x0, -0.02, Z - 0.04, x1 + 0.02, 0.76, Z, darkwood, 0.006, 0); F.block(x0, 0, x1, 0.75, Z)
    waves = ((0.50, 0.150, 1.9, 0.3, '#8fc7d4'), (0.41, 0.140, 1.7, 0.0, '#3d92ab'), (0.33, 0.120, 1.8, -0.35, '#23647f'))      # the painted wave: three blues, one before the other
    for j, (z, amp, k, ph, c) in enumerate(waves): n = 44; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; b = 0.026 - 0.002 * j; top = lambda x: z + amp * math.sin(k * (x + ph)) + 0.03 * math.sin(4.1 * x + j); V = [(x, b, zz) for x in xs for zz in (0.10, top(x))]; F.mesh('wave', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], K.paint(c, 0.45, name='wave%d' % j))
    # what stands on it, from the left: cups in towers, the machine behind, a basket of bananas, the case with the baking, the till
    w = lambda n, a, b, h=0, s=1.0, z=Z, **k: F.put(W_.name(K, n[2:]) if n[:2] == 'w_' else n, a, b, z, h, s, solid=False, **k)
    for n, a, b, h, s in (('stack_cups', -3.30, 0.30, 180, 1.0), ('stack_cups', -2.95, 0.34, 178, 0.95), ('w_paper_cups', -2.62, 0.24, 0, 1.0), ('w_paper_cups', -2.50, 0.27, 0, 1.1), ('stack_lids', -2.32, 0.22, 0, 1.0), ('straws', -2.16, 0.18, 0, 1.0), ('napkin_dispenser', -1.98, 0.20, 180, 1.0), ('sugar_caddy', -1.80, 0.18, 0, 1.0), ('basket_bread', -1.45, 0.20, 10, 1.3), ('fruit_banana', -1.47, 0.18, 30, 1.0), ('fruit_banana', -1.42, 0.23, 80, 1.0), ('tip_jar', 0.66, 0.12, 0, 1.0), ('till', 0.98, 0.40, 0, 1.05), ('card_reader', 0.76, 0.18, 186, 1.0), ('plant_small_b', 1.22, 0.16, 40, 1.1)): w(n, a, b, h, s)
    cs = P.own(K, 't_case', lambda A: pastry(A, black, glass, steel, white)); w(cs, -0.38, 0.36, 180); K.lamp('panel', F.x - 0.38, F.y + 0.36, Z + 0.50, lm=420, k=3000, w=1.5, d=0.10); base = At(K, -0.38, BY + 0.36, 180, Z)
    for z, L_ in ((0.045, ('muffin', 'cake', 'muffin_b', 'loaf', 'cookie', 'roll')), (0.235, ('croissant', 'donut', 'cookie', 'croissant', 'bagel', 'donut_b')), (0.395, ('cookie', 'croissant', 'muffin', 'roll', 'bagel', 'cookie'))):
        for i, n in enumerate(L_):
            a = -0.70 + i * 0.28
            for q in range({'loaf': 1, 'cake': 1, 'croissant': 2}.get(n, 4)): v = base.p(a - 0.05 + (q % 2) * 0.10, -0.02 + (q // 2) * 0.10 - 0.02, z); W_.put(K, n, v.x, v.y, v.z, rnd.uniform(0, 360) if n != 'loaf' else 0)
    v = F.p(0.98, -0.44); K.mark('order', v.x, v.y, Z, 0, at=F.xy(0.98, 0.22)); [K.mark('idle', x, y, 0, h, role='queue', n=i) for i, (x, y, h) in enumerate(((1.30, 8.05, 350), (1.45, 7.35, 340), (1.55, 6.65, 345), (1.55, 5.95, 350)))]; K.mark('idle', -1.6, 8.6, 0, 10, role='bar'); K.mark('stand', 0.95, BY + 1.18, 0, 180, role='cashier'); K.mark('stand', -2.35, BY + 1.20, 0, 180, role='barista'); K.mark('stand', -0.5, BY + 1.22, 0, 180, role='server')
    # the screens over it, on rods from the ceiling, and the two long lights before them
    for x in (-1.82, 0.0, 1.79): Q = At(K, x, BY + 0.10, 180, 0); Q.prism('screen', 0, [(0.0, 2.44), (0.045, 2.43), (0.075, 3.13), (0.03, 3.14)], -0.62, 0.62, black, 0.004); Q.quad('slot_board', [(-0.60, 0.0, 2.46), (0.60, 0.0, 2.46), (0.60, 0.0285, 3.12), (-0.60, 0.0285, 3.12)], K.slot('board', 1.20, 0.66, 0.3, 0.9), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); [Q.pipe('rod', [(a, 0.055, 3.10), (a, 0.055, H)], 0.010, black, 8, 1) for a in (-0.35, 0.35)]
    for a, b, w_ in ((-1.90, -0.95, 1.05), (0.95, -0.95, 2.7)): F.box('tube', a - w_ / 2, b - 0.05, H - 0.10, a + w_ / 2, b + 0.05, H - 0.055, white, 0.004); F.box('glow', a - w_ / 2 + 0.02, b - 0.035, H - 0.106, a + w_ / 2 - 0.02, b + 0.035, H - 0.099, K.glow('#fff3df', 6), 0); K.lamp('panel', a, BY + b, H - 0.12, lm=700 * w_, k=3500, w=w_, d=0.07)
    cone = P.own(K, 't_cone', lambda A: (A.turn('shade', [[0.0, 0.10], [0.05, 0.095], [0.184, 0.0], [0.19, 0.0], [0.17, 0.02], [0.05, 0.11], [0.036, 0.13]], 0, 0, 0, black, 26), A.turn('cap', [[0.0, 0.19], [0.022, 0.185], [0.036, 0.13]][::-1], 0, 0, 0, black, 14), A.turn('bulb', [[0.0, 0.012], [0.03, 0.022], [0.035, 0.05], [0.0, 0.07]], 0, 0, 0, K.glow('#ffe2ac', 9), 12), A.pipe('cord', [(0, 0, 0.18), (0, 0, 1.18)], 0.0035, black, 5, 1)))
    for x in (-2.55, -1.05, 0.55): K.put(cone, x, BY + 0.30, H - 1.18, solid=False); K.lamp('spot', x, BY + 0.30, H - 1.17, lm=520, k=2800, deg=118, soft=0.7, r=0.04)

def pastry(A, black, glass, steel, white):      # a case of glass on the bar, 1.80 wide, 0.56 deep, 0.56 high: its front leans back
    K = A.K; w = 0.90; A.box('base', -w, -0.29, 0, w, 0.27, 0.035, black, 0.004); q = [(-0.285, 0.035), (-0.20, 0.52), (0.26, 0.52), (0.26, 0.035)]; A.quad('front', [(-w, -0.285, 0.035), (w, -0.285, 0.035), (w, -0.20, 0.52), (-w, -0.20, 0.52)], glass); [A.quad('side', [(s * w, y, z) for y, z in q], glass) for s in (-1, 1)]; A.box('top', -w - 0.006, -0.21, 0.52, w + 0.006, 0.27, 0.54, steel, 0.003); A.box('light', -w + 0.03, -0.17, 0.508, w - 0.03, -0.14, 0.519, K.glow('#ffeccb', 8), 0)
    for s in (-1, 0, 1): A.prism('post', 0, [(-0.292, 0.03), (-0.280, 0.03), (-0.195, 0.52), (-0.207, 0.52)], s * w - 0.006, s * w + 0.006, steel, 0.001)
    for z, y0 in ((0.225, -0.22), (0.385, -0.19)): A.box('shelf', -w + 0.01, y0, z, w - 0.01, 0.25, z + 0.008, glass, 0.001); A.box('rail', -w + 0.01, y0 - 0.004, z - 0.002, w - 0.01, y0 + 0.002, z + 0.012, steel, 0)
    A.box('rear', -w, 0.250, 0.035, w, 0.262, 0.52, K.paint('#cfd2d2', 0.3, name='rear'), 0)

def behind(K, B, L, black, white, darkwood, steel, f, rnd, dark, **_):      # the wall behind the bar: work top, a dark shelf with jars from end to end, all that a bar needs
    P.cabinet(B.at(0, -0.62), XL, HX - 0.14, 0, 0.90, 0.60, black, f['steel'], [(0.7, 'pair'), (0.6, 'drawers'), (0.7, 'steel'), (0.8, 'pair'), (0.7, 'steel'), (0.7, 'pair'), (0.7, 'pair')], toe_mat=dark); B.box('top', XL, -0.65, 0.90, HX - 0.12, 0, 0.935, darkwood, 0.005, 0); B.block(XL, -0.62, HX - 0.12, 0, 0.93)
    z = 1.86; B.box('shelf', -3.1, -0.24, z - 0.07, 1.10, 0.0, z, darkwood, 0.005, 0); [B.box('post', x - 0.03, -0.22, 0.935, x + 0.03, -0.16, z - 0.07, darkwood, 0.003) for x in (-3.06, -1.62, -0.32, 1.06)]
    j = P.own(K, 't_jar', lambda A: jar(A, black, white)); tea = ('#4a3524', '#6b5a2c', '#7a3f22', '#3a2a1f', '#8a7440'); x = -2.98
    while x < 1.0: B.put(j, x, -0.12 + rnd.uniform(-0.01, 0.01), z + 0.001, 180 + rnd.uniform(-9, 9), rnd.uniform(1.02, 1.12), solid=False, tint=rnd.choice(tea)); x += 0.162 if rnd.random() < 0.85 else 0.30
    for n, a, h, s in (('espresso_machine', -2.35, 180, 1.0), ('coffee_grinder', -1.78, 180, 1.0), ('coffee_grinder', -1.55, 180, 1.0), ('coffee_brewer', -1.05, 180, 1.05), ('coffee_brewer', -0.72, 180, 1.05), ('blender', -0.28, 180, 1.0), ('blender', 0.0, 180, 1.0), ('syrup_bottles', 0.36, 180, 1.0), ('stack_cups', 0.86, 180, 0.95), ('containers', -3.2, 180, 0.8)): B.put(n, a, -0.34, 0.936, h, s, solid=False)
    K.mark('steam', -2.2, BACK - 0.55, 1.2)


# ------------------------------------------------------------------------- along the walls
def sides(K, L, R, black, white, cream, steel, glass, cherry, darkwood, f, rnd, dark, ink, mustard, **_):
    # left: a clock and a board full of notes, a tray, the ledge with pots and milk
    c = 6.55; L.turn('clock', [[0.19, 0.0], [0.185, 0.03], [0.17, 0.035], [0.155, 0.03], [0.155, 0.012], [0.0, 0.012]], c - 0.45, 0, 2.24, steel, 36, 1); L.turn('dial', [[0.152, 0.0135], [0.0, 0.0135]], c - 0.45, 0, 2.24, black, 32, 1); [L.box('hand', *q, white, 0) for q in ((c - 0.455, -0.016, 2.24, c - 0.445, -0.014, 2.34), (c - 0.45, -0.016, 2.235, c - 0.37, -0.014, 2.245))]
    papers = [K.paint(v, 0.8, name='note%d' % i) for i, v in enumerate(('#f3efe4', '#d9c9a2', '#b9cbd6', '#e2b0a4', '#cbd3b0'))]
    for a, z, w, h in ((c - 0.42, 1.62, 0.46, 0.58), (c + 0.05, 2.22, 0.40, 0.44)):
        L.box('board', a - w / 2, -0.022, z - h / 2, a + w / 2, 0, z + h / 2, black, 0.004)
        for i in range(int(w * h * 95)): x, y = rnd.uniform(a - w / 2 + 0.06, a + w / 2 - 0.06), rnd.uniform(z - h / 2 + 0.06, z + h / 2 - 0.06); q, r = rnd.uniform(0.03, 0.055), rnd.uniform(0.035, 0.06); t = rnd.uniform(-0.2, 0.2); b = -0.0225 - 0.0004 * i; L.quad('note', [(x + u * math.cos(t) - v * math.sin(t), b, y + u * math.sin(t) + v * math.cos(t)) for u, v in ((-q, -r), (q, -r), (q, r), (-q, r))], rnd.choice(papers))
    L.turn('tray', [[0.188, 0.0], [0.185, 0.02], [0.165, 0.02], [0.155, 0.006], [0.0, 0.006]], c + 0.38, 0, 1.72, black, 36, 1)
    y0, y1 = 7.15, 8.95; P.cabinet(L.at(0, -0.42), y0, y1, 0, 0.88, 0.40, cream, f['steel'], [(0.6, 'door'), (0.6, 'door'), (0.6, 'door')], toe_mat=dark); L.box('top', y0 - 0.02, -0.45, 0.88, y1, 0, 0.92, K.mat('marble_white', tint='#efe6d0'), 0.004); L.block(y0, -0.43, y1, 0, 0.92)
    air = P.own(K, 't_airpot', lambda A: (A.turn('pot', [[0.0, 0.0], [0.078, 0.0], [0.082, 0.008], [0.082, 0.27], [0.066, 0.31], [0.0, 0.32]], 0, 0, 0, steel, 18), A.turn('lid', [[0.082, 0.262], [0.085, 0.268], [0.074, 0.312], [0.05, 0.335], [0.0, 0.34]], 0, 0, 0, black, 16), A.pipe('spout', [(0, -0.06, 0.30), (0, -0.105, 0.305), (0, -0.11, 0.275)], 0.010, black, 6, 2), A.box('foot', -0.085, -0.085, 0, 0.085, 0.085, 0.012, black, 0.004))); [L.put(air, y0 + 0.22 + i * 0.20, -0.18, 0.921, 180 + rnd.uniform(-5, 5), 1.0, solid=False) for i in range(3)]
    for n, a, h, s in (('carafe', y0 + 0.86, 0, 1.0), ('carafe', y0 + 0.98, 0, 1.0), ('sugar_caddy', y0 + 1.16, 0, 1.0), ('stack_lids', y0 + 1.36, 0, 1.0), ('napkin_dispenser', y0 + 1.55, 180, 1.0), ('straws', y0 + 1.70, 0, 1.0)): L.put(n, a, -0.20, 0.921, h, s, solid=False)
    L.box('post', 9.02, -0.12, 0, 9.20, 0, H, cream, 0.004)
    # right: the case with cold drinks, shelves with bags over it, shirts of the house on a rail, clips of light
    C = R.at(-7.45, -0.44); C.put(P.own(K, 't_cold', lambda A: cold(A, black, glass, white)), 0, 0, 0, 180, solid=False); C.block(-0.83, -0.44, 0.83, 0.44, 1.24); K.lamp('panel', *C.p(0, -0.05, 1.17), lm=520, k=5200, w=1.4, d=0.10)
    bottles = [P.own(K, 't_bottle%d' % i, lambda A, c=c: A.turn('bottle', [[0.0, 0.0], [0.029, 0.0], [0.031, 0.006], [0.031, 0.105], [0.012, 0.150], [0.012, 0.172], [0.0, 0.173]], 0, 0, 0, K.paint(c, 0.12, coat=0.6, name='bottle%d' % i), 10)) for i, c in enumerate(('#8e4a44', '#6f8f78', '#c9d3da', '#b99a62', '#5a6f8c'))]
    for z, b0, n in ((0.503, -0.26, 2), (0.748, -0.12, 1), (0.963, 0.06, 1)): [C.put(bottles[(i // 4 + int(z * 9)) % 5], -0.74 + i * 0.078, b0 + q * 0.09 + rnd.uniform(-0.004, 0.004), z, 0, solid=False) for q in range(n) for i in range(20)]
    for z in (1.78, 1.42): P.shelf(R, -8.40, -6.70, z, 0.24, black, black, 0.022, 0.8)
    bags = [P.own(K, 't_bag%d' % i, lambda A, c=c: bag(A, c, ink, mustard)) for i, c in enumerate(('#ece9e2', '#d9d4c6', '#2e3034'))]; [R.put(bags[0 if rnd.random() < 0.7 else 1 if rnd.random() < 0.6 else 2], -8.33 + i * 0.128, -0.12, z, 180 + rnd.uniform(-6, 6), solid=False) for z in (1.781, 1.421) for i in range(13)]
    for i, a in enumerate((-8.80, -9.00)): R.put('hung_knit', a, -0.16, 2.28, 180 + rnd.uniform(-12, 12), 1.0, solid=False, tint=('#6e2430', '#5fa8bd')[i])
    R.pipe('rail', [(-8.62, -0.16, 2.30), (-9.22, -0.16, 2.30)], 0.010, black, 8, 1); [R.pipe('arm', [(a, 0, 2.30), (a, -0.16, 2.30)], 0.008, black, 6, 1) for a in (-8.64, -9.20)]
    for a in (-8.55, -7.70, -6.80): Q = R.at(a, 0, 180, 2.66); Q.pipe('arm', [(0, 0, -0.02), (0.02, -0.14, 0.06), (0.05, -0.30, 0.0)], 0.006, black, 6, 4); Q.turn('shade', [[0.0, 0.03], [0.072, -0.05], [0.075, -0.05], [0.03, 0.07], [0.018, 0.09]], 0.05, -0.31, -0.07, black, 18); Q.turn('bulb', [[0.0, -0.045], [0.028, -0.03], [0.0, 0.0]], 0.05, -0.31, -0.07, K.glow('#ffe2ac', 10), 10); v = Q.p(0.05, -0.31, -0.13); K.lamp('spot', *v, lm=380, k=2850, deg=95, soft=0.7, r=0.03, aim=tuple(Q.p(0.05, -0.12, -1.6)))
    P.outlet(L, f, 2.2); P.outlet(R, f, -4.6); P.speaker(R, f, -1.0, 3.05); P.speaker(L, f, 8.8, 3.05); P.thermostat(R, f, -6.25, 1.55)

def bag(A, c, ink, mustard):      # a bag of beans with a plain label
    K = A.K; V = []
    for z, w, d in ((0, 0.050, 0.032), (0.012, 0.054, 0.036), (0.165, 0.054, 0.034), (0.21, 0.054, 0.010), (0.23, 0.054, 0.005)): V += [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    A.mesh('bag', V, [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(4) for i in range(4)] + [(16, 17, 18, 19)], K.paint(c, 0.5, name='bag_paper'), smooth=True, sharp=35); A.quad('label', [(-0.030, -0.0368, 0.075), (0.030, -0.0368, 0.075), (0.030, -0.0362, 0.115), (-0.030, -0.0362, 0.115)], ink if c[1] > '4' else K.paint('#f0eee6', 0.6, name='label')); A.quad('label', [(-0.030, -0.0370, 0.055), (0.012, -0.0370, 0.055), (0.012, -0.0368, 0.064), (-0.030, -0.0368, 0.064)], mustard)


# ------------------------------------------------------------------------- where one sits
def cherry_chair(A, wood, seat):      # a solid chair of cherry: curved legs, a back of five flat slats under a broad bent rail, a padded seat
    for s in (-1, 1):
        A.prism('leg', 0, [(0.205, 0.0), (0.240, 0.0), (0.222, 0.44), (0.262, 0.70), (0.292, 0.87), (0.262, 0.87), (0.228, 0.70), (0.186, 0.44)], s * 0.198 - 0.016, s * 0.198 + 0.016, wood, 0.004, 2); A.prism('leg', 1, [(s * 0.170 - 0.017, 0.0), (s * 0.170 + 0.017, 0.0), (s * 0.186 + 0.020, 0.42), (s * 0.186 - 0.020, 0.42)], -0.205, -0.170, wood, 0.004, 2); A.box('rail', s * 0.186 - 0.010, -0.17, 0.375, s * 0.186 + 0.010, 0.20, 0.425, wood, 0.003, 1); A.box('stretch', s * 0.182 - 0.009, -0.17, 0.17, s * 0.182 + 0.009, 0.212, 0.195, wood, 0.003, 1)
    A.box('rail', -0.17, -0.198, 0.375, 0.17, -0.178, 0.425, wood, 0.003, 0); A.box('rail', -0.18, 0.195, 0.375, 0.18, 0.215, 0.425, wood, 0.003, 0); A.box('stretch', -0.18, -0.01, 0.172, 0.18, 0.012, 0.192, wood, 0.003, 0); P.pillow(A, 'seat', -0.205, -0.215, 0.425, 0.205, 0.195, 0.468, seat, 0.018, (0, 0, 0.010), (5, 4, 1)); bend = lambda x: 0.030 * (1 - (x / 0.2) ** 2)
    def bow(z0, z1, y0, y1, t, xw=0.205, n=6):      # a board bent backward in the middle
        V = [];
        for i in range(n + 1): x = -xw + 2 * xw * i / n; e = bend(x); V += [(x, y0 + e, z0), (x, y1 + e, z1), (x, y1 + e + t, z1), (x, y0 + e + t, z0)]
        A.mesh('bow', V, [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k)[::-1] for i in range(n) for k in range(4)] + [(0, 1, 2, 3)[::-1], tuple(4 * n + k for k in range(4))], wood, smooth=True, sharp=40, grain=0)
    bow(0.785, 0.885, 0.256, 0.276, 0.020, 0.212); bow(0.555, 0.600, 0.220, 0.226, 0.018, 0.196)
    for x in (-0.128, -0.064, 0.0, 0.064, 0.128): e = bend(x); w = 0.017; A.prism('slat', 0, [(0.222 + e, 0.595), (0.232 + e, 0.595), (0.272 + e, 0.79), (0.262 + e, 0.79)], x - w, x + w, wood, 0.002, 2)

def tables(K, cherry, black, steel, vinyl, darkwood, rnd, L, R, white, glass, cream, **_):
    seat2 = K.mat('vinyl', tint='#23262a'); blue = K.mat('vinyl', tint='#2f4f86'); ch = {n: P.own(K, 't_cherry_' + n, lambda A, m=m: cherry_chair(A, cherry, m), solid=[[-0.23, -0.23, 0.23, 0.30, 0.9]], seat=dict(x=0, y=0, z=0.468, h=180)) for n, m in (('black', seat2), ('blue', blue))}; Z = At(K); pick = lambda i: ch['blue' if i % 3 == 2 else 'black']
    def top(name, x0, y0, x1, y1, z=0.76, t=0.038, mat=cherry): Z.box('top', x0, y0, z - t, x1, y1, z, mat, 0.012, 0); Z.block(x0, y0, x1, y1, z); K.mark('table', (x0 + x1) / 2, (y0 + y1) / 2, z, 0, id=name, w=round(x1 - x0, 2), d=round(y1 - y0, 2))
    foot = P.own(K, 't_foot', lambda A: (A.turn('stem', [[0.036, 0.03], [0.036, 0.70]], 0, 0, 0, black, 14), A.box('plate', -0.12, -0.12, 0.70, 0.12, 0.12, 0.722, black, 0.002), *[A.prism('arm', 0 if i else 1, [(-0.29, 0.0), (0.29, 0.0), (0.29, 0.022), (0.03, 0.052), (-0.03, 0.052), (-0.29, 0.022)], -0.026, 0.026, black, 0.004) for i in (0, 1)]))
    n = 0
    for name, y0 in (('t1', 2.72), ('t2', 4.76)):      # the two long ones in the middle
        top(name, -0.92, y0, 0.94, y0 + 0.76); [K.put(foot, x, y0 + 0.38, solid=False) for x in (-0.55, 0.57)]
        for s, xs in ((-1, (-0.58, 0.02, 0.60)), (1, (-0.57, 0.0, 0.60))):
            if name == 't1' and s > 0: continue      # (one has to come by between the two)
            for x in xs: y = y0 + 0.38 + s * 0.66; P.seat(K, pick(n), x, y, 180 if s > 0 else 0, name, [x, y0 + 0.38 + s * 0.20], [x, y + s * 0.62], loose=(0.03, 6), guest={1: 'laptop', 4: 'book', 7: 'cup'}.get(n)); n += 1
    # the high one with flowers before the bar, stools of black vinyl
    top('high', -1.18, 6.84, 1.15, 7.40, 1.05, 0.10, S.dyed(K, 'wood_oak', '#6d5a52', rough=0.9)); [Z.pipe('leg', [(x, y, 0), (x, y, 0.95)], 0.024, steel, 12, 1) for x in (-1.02, -0.92, 0.88, 0.98) for y in (7.12,)]; [Z.box('plate', x - 0.22, 6.88, 0, x + 0.22, 7.36, 0.014, steel, 0.004) for x in (-0.97, 0.93)]
    for i, x in enumerate((-0.75, -0.02, 0.70)): P.seat(K, 'stool_leather', x, 7.40 + 0.14, 180, 'high', [x, 7.24], [x, 8.06], 'stool', 0.77, (0.02, 8), guest={1: 'cup'}.get(i))
    vase = P.own(K, 't_flowers', lambda A: flowers(A, glass)); K.put(vase, 0.18, 7.09, 1.051, solid=False)
    # tables across to the benches along both walls, a chair at the aisle
    for A, s, xw in ((L, 1, XL), (R, -1, XR)):
        y0, y1 = 2.10, 6.06; lo, hi = (y0, y1) if s > 0 else (-y1, -y0); A.box('bench', lo, -0.44, 0.0, hi, 0, 0.40, cream, 0.004, 0); P.pillow(A, 'cushion', lo, -0.46, 0.40, hi, -0.02, 0.475, vinyl, 0.022, (0, 0, 0.012), (8, 3, 1)); A.block(lo, -0.45, hi, 0, 0.47)
        for i, y in enumerate((2.72, 4.08, 5.44)):
            name = ('l' if s > 0 else 'r') + str(i + 1); xa, xb = xw + s * 0.40, xw + s * 1.32; top(name, min(xa, xb), y - 0.33, max(xa, xb), y + 0.33); K.put(foot, xw + s * 0.88, y, solid=False); x = xw + s * 1.60; P.seat(K, pick(i + (s < 0)), x, y, 270 if s > 0 else 90, name, [xw + s * 1.12, y], [x + s * 0.55, y + 0.02], loose=(0.03, 7), guest={('l1'): 'laptop', 'r2': 'laptop', 'r3': 'cup'}.get(name)); K.mark('seat', xw + s * 0.26, y, 0.475, 90 if s > 0 else 270, table=name, plate=[round(xw + s * 0.58, 3), round(y, 3)], at=[round(xw + s * 0.92, 3), round(y - 0.68, 3)], sort='bench')
    # in the windows: a bench under the pane, a table, a chair of cane
    for x0, x1, name in ((XL + 0.05, LA.x - 0.06, 'wl'), (RA.x + 0.06, XR - 0.05, 'wr')):
        A = At(K, 0, 0, 0); A.box('bench', -x1, -0.42, 0, -x0, -0.02, 0.40, cream, 0.004, 0); P.pillow(A, 'cushion', -x1, -0.44, 0.40, -x0, -0.02, 0.47, vinyl, 0.022, (0, 0, 0.012), (5, 3, 1)); A.block(-x1, -0.43, -x0, 0, 0.47); xm = (x0 + x1) / 2; top(name, xm - 0.55, 0.52, xm + 0.55, 1.12); K.put(foot, xm, 0.82, solid=False); P.seat(K, 'chair_cane', xm, 1.42, 180, name, [xm, 0.96], [xm + (0.64 if x0 < 0 else -0.64), 1.70], loose=(0.03, 8)); q = 1 if x0 < 0 else -1; K.mark('seat', xm + q * 0.24, 0.24, 0.47, 0, table=name, plate=[round(xm + q * 0.24, 3), 0.66], at=[round(xm + q * 0.88, 3), 0.86], sort='bench')
    # and small ones in the hall
    for i, y in enumerate((10.05, 11.45, 12.85)): x = XR - 0.42; name = 'h%d' % (i + 1); top(name, x - 0.36, y - 0.31, x + 0.36, y + 0.31); K.put(foot, x, y, solid=False); [P.seat(K, pick(i + q), x - 0.02, y + d * 0.60, 180 if d > 0 else 0, name, [x, y + d * 0.16], [x - 0.62, y + d * 0.52], loose=(0.02, 6), guest='book' if (i, d) == (1, 1) else None) for q, d in enumerate((-1, 1))]

def flowers(A, glass):      # a glass with yellow and plum daisies and some green
    K = A.K; r = random.Random(6); A.turn('vase', [[0.0, 0.004], [0.044, 0.004], [0.050, 0.012], [0.050, 0.150], [0.042, 0.172], [0.044, 0.20], [0.041, 0.20], [0.039, 0.172], [0.047, 0.148], [0.047, 0.014], [0.0, 0.010]], 0, 0, 0, glass, 18); A.turn('water', [[0.0, 0.10], [0.046, 0.10]][::-1], 0, 0, 0, K.paint('#a9bcae', 0.05, name='water_vase'), 14); gr = G_.leafy(K, '#5d8a3c', 0.6); C = [G_.leafy(K, c, 0.6) for c in ('#f0c22c', '#7a2350', '#ef8aa0', '#f4efe2')]; heart = K.paint('#8a5a18', 0.8, name='heart')
    for i in range(13):
        t = i * 2.39996; q = 0.03 + 0.105 * math.sqrt((i + 0.5) / 13); x, y, z = q * math.cos(t), q * math.sin(t), 0.36 - q * 0.75 + r.uniform(-0.02, 0.03); A.pipe('stem', [(x * 0.12, y * 0.12, 0.03), (x * 0.35, y * 0.35, 0.19), (x, y, z)], 0.0022, gr, 4, 2); n = Vector((x * 2.2, y * 2.2, 0.22)).normalized(); u = n.cross(Vector((0, 0, 1))).normalized() if abs(n.z) < 0.98 else Vector((1, 0, 0)); v = n.cross(u); R_ = r.uniform(0.024, 0.036); o = Vector((x, y, z)); k = 9; V = [tuple(o + n * 0.004)]; F = []
        for j in range(k): s0, s1, s2 = [TAU * (j + d) / k for d in (-0.42, 0.0, 0.42)]; b = len(V); V += [tuple(o + (u * math.cos(s0) + v * math.sin(s0)) * R_ * 0.6), tuple(o + (u * math.cos(s1) + v * math.sin(s1)) * R_ + n * 0.004), tuple(o + (u * math.cos(s2) + v * math.sin(s2)) * R_ * 0.6)]; F += [(0, b, b + 1, b + 2)]
        A.mesh('petals', V, F, C[(0, 0, 1, 2, 0, 1, 3)[i % 7]]); V = [tuple(o + n * 0.010)] + [tuple(o + n * 0.004 + (u * math.cos(TAU * j / 6) + v * math.sin(TAU * j / 6)) * R_ * 0.30) for j in range(6)]; A.mesh('heart', V, [(0, j + 1, (j + 1) % 6 + 1) for j in range(6)], heart)
    V, F = [], []
    for i in range(16): t = i * 1.9 + 0.4; q = 0.07 + 0.05 * r.random(); o = Vector((q * math.cos(t) * 0.7, q * math.sin(t) * 0.7, 0.22 + 0.06 * r.random())); d = Vector((math.cos(t), math.sin(t), r.uniform(-0.1, 0.5))).normalized(); w = d.cross(Vector((0, 0, 1))).normalized() * 0.014; k = len(V); V += [tuple(o), tuple(o + d * 0.04 + w), tuple(o + d * 0.09), tuple(o + d * 0.04 - w)]; F += [(k, k + 1, k + 2, k + 3)]
    A.mesh('leaf', V, F, gr)


# ------------------------------------------------------------------------- overhead
def drum(A, steel):      # a flat drum of yellow cloth, 0.70 wide, 0.32 high, white below; it hangs from a dish on the ceiling by a rod: 0.80 down to its lower edge
    K = A.K; z = -0.80; R_ = 0.35; h = 0.32; cloth = K.paint('#ffb840', 0.75, name='shade_cloth'); A.turn('dish', [[0.0, -0.022], [0.055, -0.020], [0.070, -0.008], [0.072, 0.0]], 0, 0, 0, steel, 20); A.pipe('rod', [(0, 0, -0.02), (0, 0, z + h * 0.7)], 0.006, steel, 6, 1); A.turn('shade', [[R_, z], [R_ + 0.002, z + 0.004], [R_ + 0.002, z + h * 0.5], [R_, z + h]], 0, 0, 0, cloth, 36, smooth=60); A.turn('hem', [[R_ - 0.004, z], [R_ + 0.004, z], [R_ + 0.005, z + 0.012], [R_ + 0.002, z + 0.013]], 0, 0, 0, K.paint('#d9b45c', 0.8, name='hem'), 36)
    A.turn('lens', [[0.0, z + 0.020], [0.200, z + 0.022]], 0, 0, 0, K.glow('#fff4dc', 5.5), 28); A.turn('pleats', [[0.200, z + 0.022], [R_ - 0.003, z + 0.012]], 0, 0, 0, K.paint('#ffc45a', 0.8, name='pleats'), 36); A.turn('lid', [[0.0, z + h - 0.03], [R_ - 0.002, z + h - 0.01]][::-1], 0, 0, 0, K.glow('#ffc766', 0.9), 28)

def lamps(K, steel, zinc, white, black, f, L, R, dark, **_):
    d = P.own(K, 't_drum', lambda A: drum(A, steel))
    for x, y in ((-1.78, 2.85), (1.80, 2.95), (-1.90, 5.95), (1.80, 6.05)): K.put(d, x, y, H, h=20, solid=False); K.lamp('bulb', x, y, H - 0.62, lm=1500, k=2700, r=0.16); K.lamp('spot', x, y, H - 0.79, lm=950, k=2700, deg=140, soft=0.8, r=0.18)
    # thin rails with small white heads over both rows of frames; the duct on the left with its box
    lens = K.glow('#ffeccb', 11)
    for A, s in ((L, 1), (R, -1)):
        x = (XL + 0.95) if s > 0 else (XR - 0.95); At(K).pipe('rail', [(x, 0.8, H - 0.10), (x + 0.05 * s, 3.2, H - 0.10), (x - 0.03 * s, 6.4, H - 0.10)], 0.006, zinc, 6, 6)
        for y in (1.3, 2.3, 3.4, 4.5, 5.6): Q = At(K, x, y, 270 if s > 0 else 90, H - 0.10); Q.pipe('arm', [(0, 0, 0), (0, -0.01, -0.08)], 0.004, zinc, 6, 1); Q.prism('head', 0, [(0.03, -0.07), (0.03, -0.12), (-0.05, -0.17), (-0.075, -0.13), (-0.02, -0.06)], -0.032, 0.032, white, 0.006); Q.quad('lens', [(-0.026, -0.0515, -0.1705), (0.026, -0.0515, -0.1705), (0.026, -0.0755, -0.1325), (-0.026, -0.0755, -0.1325)], lens); K.lamp('spot', x - s * 0.08, y, H - 0.27, lm=430, k=2850, deg=72, soft=0.7, r=0.03, aim=((XL if s > 0 else XR), y + 0.1, 1.7))
    x, z, r = -2.95, 2.98, 0.165; A = At(K); n = 20; ys = [0.55 + i * 0.10 for i in range(int(6.6 / 0.10))]; V = [(x + (r + (0.005 if i % 2 else 0)) * math.cos(TAU * j / n), y, z + (r + (0.005 if i % 2 else 0)) * math.sin(TAU * j / n)) for i, y in enumerate(ys) for j in range(n)]; A.mesh('duct', V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(len(ys) - 1) for j in range(n)], zinc, smooth=True, sharp=60)
    for y, h in ((0.55, 180), (ys[-1], 0)): At(K, x, y, h, z).turn('lid', [[r + 0.008, -0.03], [r + 0.008, 0.02], [0.0, 0.02]], 0, 0, 0, zinc, 20, 1)
    B = At(K, x, 5.0, 90, z); B.box('box', -0.30, -0.30, -0.13, 0.30, -0.05, 0.13, zinc, 0.004); P.vent(At(K, x + 0.302, 5.0, 90), f, 0, z, 0.52, 0.18); [A.pipe('strap', [(x + d_ * r, y, z), (x + d_ * r, y, H)], 0.0025, zinc, 4, 1) for y in (1.4, 3.4, 6.2) for d_ in (-1, 1)]
    [P.sprinkler(K, f, a, y, H) for a, y in ((-0.6, 2.2), (0.6, 5.2), (2.6, 10.1), (-1.8, 9.9))]; P.smoke(K, f, 0.4, 3.9, H); P.camera(K, f, 3.4, 8.9, H); [K.lamp('spot', 2.6, y, H - 0.05, lm=700, k=2750, deg=100, soft=0.8, r=0.05) for y in (10.2, 11.9, 13.2)]; own = P.own(K, 't_can', lambda A: (A.turn('can', [[0.0, -0.012], [0.055, -0.012], [0.075, 0.0]], 0, 0, 0, white, 18), A.turn('lens', [[0.0, -0.0125], [0.05, -0.0125]], 0, 0, 0, K.glow('#ffeac4', 9), 14))); [K.put(own, 2.6, y, H, solid=False) for y in (10.2, 11.9, 13.2)]


def ways(K):
    W = lambda *p, **k: K.mark('way', 0, 0, pts=[[round(float(a), 2), round(float(b), 2)] for a, b in p], **k); d, a = (0.0, 0.75), (0.0, 1.66); l = ((-1.40, 1.80), (-1.39, 2.04), (-1.38, 3.40), (-1.38, 3.80), (-1.38, 4.76), (-1.40, 6.42), (-1.62, 8.22)); r = ((1.42, 1.80), (1.42, 2.04), (1.42, 3.40), (1.42, 3.80), (1.42, 4.76), (1.42, 6.42), (1.60, 8.22))
    W(d, a, *l, (0.2, 8.26), r[-1]); W(a, *r, (2.15, 9.1), (2.2, PASS - 0.50), (2.2, 11.6), (2.2, 13.1)); W((0.2, 8.26), (0.98, 8.66)); W(l[3], (0.0, 3.78), r[3]); W(l[5], (0.0, 6.42), r[5]); W(l[0], (-1.72, 1.10)); W(r[0], (1.76, 1.10)); W(l[-1], (-2.60, 8.3)); [W(L_[k], (x, L_[k][1])) for L_, x in ((l, -2.45), (r, 2.50)) for k in (1, 2, 4)]
    W((2.2, PASS - 0.50), (0.95, PASS - 0.50), (-1.0, BY + 1.33), (-3.0, BY + 1.33), staff=1)
