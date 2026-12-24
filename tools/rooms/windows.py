# windows.py <folder with the pictures> [folders with packs that are not in src/data/rooms yet]: the rooms as they are seen from the street, on one sheet for the flat fronts (42_facade.js), and what goes with it.
# The pictures come from windows.js: <room>_<day|sunset|night>.png, all directions side by side. It writes src/data/shot_windows.webp: a row for each room, by day from every direction and then by night;
# and src/data/rooms/windows.json: the rows, how large each room is, how bright it is at sunset between day and night, and what its surfaces give back of the light by the slots of its look (the first; cafe2, the second picture of the cafe: LOOK), so that a place with colors of its own gets the picture tinted (PLACES.tint, 37_places.js)
import sys, json, struct, zlib
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent; DATA = ROOT / 'src/data'; IN = Path(sys.argv[1]); TW, TH, TAU = 256, 104, json.loads((Path(sys.argv[1]) / 'tau.json').read_text()); VN, LOOK = len(TAU), 2; DIRS = [DATA / 'rooms'] + [Path(p) for p in sys.argv[2:]]


def head(p):
    b = p.read_bytes(); z = struct.unpack('<I', b[4:8])[0]; raw = zlib.decompressobj(-15).decompress(b[8:8 + z]); return json.loads(raw[4:4 + struct.unpack('<I', raw[:4])[0]])


def lin(h): h = h.lstrip('#'); return np.array([((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in (int(h[i:i + 2], 16) for i in (0, 2, 4))])


def load(name): return np.asarray(Image.open(IN / f'{name}.png').convert('RGB').resize((TW * VN, TH), Image.BOX), dtype=np.float32) / 255


libs = {p.stem[4:]: [round(float(v), 3) for v in lin(h['avg'])] for p in sorted((DATA / 'rooms').glob('mat_*.bin')) if 'avg' in (h := head(p)) and '_food' not in p.stem}
names = sorted({p.name[:-8] for p in IN.glob('*_day.png')}); rooms, sheet, fits = {}, np.zeros((TH * len(names), TW * 2 * VN, 3), np.float32), []
for i, n in enumerate(names):
    p = next((q for d in DIRS if (q := d / f"room_{n.rstrip('2')}.bin").exists()), None)
    if not p: sys.exit(f"windows: there is no room_{n.rstrip('2')}.bin")
    h = head(p); D, N = load(f'{n}_day'), load(f'{n}_night'); S = load(f'{n}_sunset') if (IN / f'{n}_sunset.png').exists() else np.sqrt(D ** 2 * 0.65 + N ** 2 * 0.58);      # (without one: as it is in most rooms)
    if n in ('x_zoka', 'x_ladro'):      # (they have windows on a second street, which is not in the pictures: something as bright as it would be there)
        for T, c in ((D, (0.235, 0.25, 0.265)), (N, (0.045, 0.05, 0.065)), (S, (0.17, 0.165, 0.18))): T[T.max(axis=2) < 0.006] = c
    y = i * TH; sheet[y:y + TH, :TW * VN] = D; sheet[y:y + TH, TW * VN:] = N
    A = np.stack([(D ** 2).mean(axis=2).ravel(), (N ** 2).mean(axis=2).ravel()], 1); k = np.linalg.lstsq(A, (S ** 2).mean(axis=2).ravel(), rcond=None)[0]; fits.append(k); look = (h.get('looks') or [{}])[LOOK if n.endswith('2') else 0]; slots = {}
    for m in h['mats']:
        s = m.get('slot')
        if not s or s in slots: continue
        d = np.array(libs.get(m.get('lib') or '', [1, 1, 1])); v = look.get(s, m.get('color') or '#ffffff'); c = lin(v) if isinstance(v, str) else lin(v.get('tint', '#ffffff')) * 1.0; e = d if isinstance(v, str) or not v.get('lib') else np.array(libs.get(v['lib'], [1, 1, 1])); slots[s] = [[round(float(q), 3) for q in d], [round(float(q), 4) for q in c * e]]
    rooms[n] = {'row': i, 'w': h['w'], 'h': h['h'], 'd': h['d'], 'dusk': [round(float(v), 3) for v in k], 'slots': slots}
    print(f'{n}: mean by day {float((D ** 2 * 4).mean()):.3f}, by night {float((N ** 2 * 4).mean()):.3f}, at sunset {float((S ** 2 * 4).mean()):.3f} = {k[0]:.2f} day + {k[1]:.2f} night')
Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8)).save(DATA / 'shot_windows.webp', quality=75, method=6); k = np.median(np.array(fits), axis=0)
(DATA / 'rooms' / 'windows.json').write_text(json.dumps({'tile': [TW, TH], 'tau': TAU, 'dusk': [round(float(v), 3) for v in k], 'rooms': rooms, 'libs': libs}, separators=(',', ':')) + '\n'); print((DATA / 'shot_windows.webp').stat().st_size // 1000, 'kB,', sheet.shape[1], 'x', sheet.shape[0])
