# Suitsupply, level 1, after photographs: black and white. Behind a black portal a long room with a floor of light oak. Along the left wall black shelves of folded knitwear over rails of coats and jackets; to the right white walls, a tall chest
# of drawers with plants hanging over it, and more black frames; white lamps in rows on white tracks. Low black tables with shoes stand on a striped rug in the middle; at the back shirts to the ceiling, the tailors' table and the fitting rooms.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import store as G
ROOM = G.room('suitsupply', 17.0, h=3.70, seed=144, way=2.1, at=-1.25)
LOOKS = [dict(id='house', wood='#1b1b1d', metal='#141416', tile='#1b1b1d', seat='#8d9296', cloth='#1c1d20', stock='suits', nameInk='#ffffff', nameBack='#141416')]


def build(K):
    black = K.paint('#18181a', 0.42); S = G.Shop(K, wall=K.paint('#f1efe9', 0.86, slot='wall'), wall2=K.paint('#efece6', 0.86, slot='wall2'), floor=K.mat('wood_floor', tint='#b79a78', rough=0.42, slot='floor'), wood=black, panel=black, metal=K.paint('#141416', 0.35, 0.6, slot='metal'), stone=K.mat('marble_dark', slot='tile'), cloth=K.mat('velvet', tint='#1c1d20', slot='cloth'), skirt=black)
    oak = K.mat('wood_oak', tint='#a9764a'); m, w, d, h = S.m, S.w, S.d, S.h; S.shell(G.OF['suitsupply'], hall=60); white = m['track'] = K.paint('#f4f3ef', 0.5)
    # the ceiling: a lower band of white along the left, with the lamps let in; from it to the right the higher part, tracks under it
    G.lid(S); S.T.box('band', -w, 0.012, h - 0.42, -w + 2.3, d, h, m['ceil'], 0.004, 1)
    [G.can(S, -w + 1.55, y, h - 0.42, to=(-w + 0.3, y, 1.1), lm=1050, k=3300, deg=50) for y in (1.0, 2.6, 4.2, 5.8, 7.4, 9.0, 10.6, 12.2)]
    for x, y0, y1, side in ((-0.6, 1.2, 6.2, 0), (-0.6, 7.2, 12.2, 0), (w - 1.9, 1.4, 6.6, 1), (w - 1.9, 7.4, 12.6, 1)): G.track(S, (x, y0), (x, y1), [((w - 0.3, y0 + (y1 - y0) * (i + 0.5) / 5, 1.2) if side else (x + (-0.7, 0.8)[i % 2], y0 + (y1 - y0) * (i + 0.5) / 5 + 0.3, 0.7)) for i in range(5)], lm=1500, k=3400, z=h - 0.24)
    # left: knitwear over coats, in black, a line of light under every board
    G.niches(S.left(1.35, 12.9), 'A', ['x', 'x', 'x:suits', 'x:suits', 'm', 'x:suits', 'x', 'x', 'x'], deep=0.52, high=2.62, fin=0.05, back=black, head=0.10, skin=black, foot=black)
    # right: the chest of drawers and the plants, then frames of suits
    R = S.right(1.35, 4.3); R.box('chest', 0.35, 0, 0.10, 2.65, 0.52, 1.02, oak, 0.004, 0); R.slim('foot', 0.40, 0.02, 0, 2.60, 0.46, 0.10, black); [R.slim('front', 0.37 + i * 0.57, 0.52, 0.13 + j * 0.295, 0.37 + (i + 1) * 0.57 - 0.012, 0.535, 0.13 + (j + 1) * 0.295 - 0.012, oak, 0) for i in range(4) for j in range(3)]; [R.slim('pull', 0.37 + i * 0.57 + 0.20, 0.535, 0.27 + j * 0.295, 0.37 + i * 0.57 + 0.36, 0.55, 0.285 + j * 0.295, m['metal']) for i in range(4) for j in range(3)]
    R.block(0.35, 2.65, 0.55, 1.02); R.rack('T0', 1.5, 0.57, 1.1, 2.2, 'shelf'); R.shelf('T0', 0.45, 2.55, 0.50, 1.021, 0.44, 0.30, lot='scarves', shade=0); [R.put('plant_trail', 0.55 + i * 0.62, 0.30, 2.42 + 0.12 * (i % 2), S.r.uniform(0, 360), s=1.15) for i in range(4)]; R.slim('board', 0.3, 0.05, 2.40, 2.7, 0.42, 2.43, m['metal']); [R.A.pipe('wire', [(a, -0.38, 2.43), (a, -0.38, h)], 0.004, m['metal'], 5, res=1) for a in (0.35, 2.65)]
    G.frames(S.right(4.6, 12.9), 'B', ['rr:suits', 'r:suits', 'rr:suits', 'm', 'rr:pants', 'r:coats', 'rr:suits'], deep=0.50, high=2.44)
    # the middle: shoes on low black tables on a striped rug, ties and shirts on a long one, a mannequin or two
    K.put('rug_stripe', -0.3, 3.1, 0.002, 90, s=1.25, solid=False); G.table(S, 'M0', -0.7, 2.35, 0, 'low', of='shoes', lot='shoes'); G.table(S, 'M1', 0.2, 3.95, 0, 'low', of='shoes', lot='shoes'); K.put('armchair', 1.95, 3.0, 0, 200); K.mark('seat', 1.95, 3.0, 0.42, 200, sort='chair', at=[1.45, 2.45], role='shoes')
    G.dolls(S, 'D', [(-0.75, 6.1, 0.12, 176), (0.0, 6.35, 0.12, 184), (0.75, 6.1, 0.12, 188)], dais=(-1.25, 5.7, 1.25, 6.75, 0.12)); G.table(S, 'M2', 0.0, 8.5, 0, 'table', lot='shirts'); G.table(S, 'M3', 0.0, 10.7, 0, 'table', lot='knit')
    # the back: shirts to the ceiling, the table of the tailors, four fitting rooms
    y0 = G.cabins(S, -w, 0.9, 4, deep=1.7, wall=m['wall'], head=black, k=3300); K.wall([(0.9, y0), (0.9, d)]); G.cubby(S.rear(1.2, w), 'C', 8, 6, lot='shirts', high=2.6, ladder=0.75, skin=black); G.desk(S, 1.5, 3.9, 14.3, style='wood', back=None); S.T.box('over', 0.95, d - 0.42, 2.6, w, d, h, white, 0.004); S.T.pic('name', 2.8, 3.05, 2.4, 0.36, d - 0.425)
    G.paths(S, looks=[(-2.6, 4.4, 270), (2.6, 8.7, 90), (-0.2, 7.5, 0)])
    G.finish(S)
