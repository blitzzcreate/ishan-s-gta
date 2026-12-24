# make.py <room> [--shot cam|all] [--light day|dusk|night] [--spp 48] [--res 960x540] [--out folder]      builds rooms/<room>.py in Blender and takes pictures of it with Blender's own renderer.
# Run it with the Python that has Blender in it (README.md). BL_THREADS: how many threads (2)
import sys, argparse, importlib.util, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import kit

def build(name): s = importlib.util.spec_from_file_location('room_' + name, HERE / 'rooms' / f'{name}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); K = kit.Kit(name, **m.ROOM); m.build(K); K.mod = m; return K

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('room'); a.add_argument('--shot', default=''); a.add_argument('--light', default='day'); a.add_argument('--spp', type=int, default=48); a.add_argument('--res', default='960x540'); a.add_argument('--out', default='.'); q = a.parse_args(); t = time.time()
    K = build(q.room); print('%s: %d triangles, %d lamps, %d marks, %.1f s' % (q.room, K.count(), len(K.lamps), len(K.marks), time.time() - t)); Path(q.out).mkdir(parents=True, exist_ok=True)
    for c in (list(K.cams) if q.shot == 'all' else [x for x in q.shot.split(',') if x]): t = time.time(); f = Path(q.out).resolve() / f'{q.room}_{c}_{q.light}.png'; K.shot(c, f, q.light, q.spp, tuple(int(v) for v in q.res.split('x'))); print('%s %.1f s' % (f, time.time() - t))
