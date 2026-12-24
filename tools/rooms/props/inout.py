# inout.py [name ...]: looks at things from the sides from which they are seen in a room, and says where one sees the inner side of a surface there: a hole, or a piece turned inside out. (The page does not draw inner sides, unless the surface says "two")
import sys, json
import numpy as np
import preview
from preview import PREV
VIEWS = dict(floor=[(-30, 15), (60, 15), (150, 15), (-120, 15), (0, 50)], table=[(-30, 20), (60, 20), (150, 20), (-120, 20), (0, 60)], wall=[(-55, 10), (0, 0), (55, 10), (0, 40), (0, -40)], ceiling=[(-30, -15), (60, -15), (150, -15), (-120, -15), (0, -60)])
def main(names):
    out = []
    for n in names:
        if not (PREV / (n + '.npz')).exists(): continue
        b = []
        for v in VIEWS.get(str(np.load(PREV / (n + '.npz'))['at']), VIEWS['floor']):
            try: preview.draw(n, 170, 1, v); b.append(preview.draw.back)
            except Exception: b.append(-1)
        if max(b) > 0.003: out.append((max(b), n, b))
    for w, n, b in sorted(out, reverse=True): print('%-22s inner sides: %5.1f%% of the picture at most   %s' % (n, w * 100, ' '.join('%.3f' % x for x in b)))
    print(len(names), 'looked at,', len(out), 'to look into')
if __name__ == '__main__': main(sys.argv[1:] or sorted(p.stem for p in PREV.glob('*.npz') if p.stem[0] != '_' and not p.stem.startswith('ins_')))
