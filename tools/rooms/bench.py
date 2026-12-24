# bench.py <room> <out.html> [more packs, or all]: one room by itself in the browser, drawn with the game's own files (those that run once: SHARED in build.py) and none of the towns, so it is there in seconds.
# It takes the room and what it needs from src/data/rooms (or from the folders in PACKS, first come first served, separated by ":"); more packs (prop_x, mat_y, or all there are) for a look that asks for others. What it can do: bench.js
import sys, os, re, base64, json, struct, zlib, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; s = importlib.util.spec_from_file_location('b', ROOT / 'tools/build.py'); b = importlib.util.module_from_spec(s); s.loader.exec_module(b)
DIRS = [Path(p) for p in os.environ.get('PACKS', '').split(':') if p] + [ROOT / 'src/data/rooms'] + [Path(p).parent / 'packs' for p in [os.environ.get('ROOMLIB')] if p]      # (the last, beside the library: what is still being worked on)


def find(name): return next((p for d in DIRS if (p := d / f'{name}.bin').exists()), None)


def head(p): f = p.read_bytes(); z = struct.unpack('<I', f[4:8])[0]; raw = zlib.decompressobj(-15).decompress(f[8:8 + z]); return json.loads(raw[4:4 + struct.unpack('<I', raw[:4])[0]])      # (the head of its JSON: README.md)
def need(p): return head(p).get('need', [])      # the other packs a pack asks for


rooms, out = sys.argv[1].split(','), Path(sys.argv[2]); room = rooms[0]; L, todo, more = {}, ['room_' + n for n in rooms] + ['room_%s_front' % n for n in rooms if find('room_%s_front' % n)], sys.argv[3:]      # (several with commas between: BENCH.go('pub') goes to another of them)
if not find(todo[0]): sys.exit(f'bench: no {todo[0]}.bin in ' + ', '.join(str(d) for d in DIRS))
todo += [f'room_{n}_front' for n in rooms if find(f'room_{n}_front')]
todo += [p.stem for d in DIRS for p in d.glob('*.bin') if p.stem.startswith(('prop_', 'mat_'))] if 'all' in more else more
# a store whose goods the page lays out by itself (87_stocked.js): that module, what it takes from the wardrobe (87_wares.js), all that may hang there, and whatever else stands in quotes in the lines of the stores
lines = [n for n in b.GAME if n.startswith('87_stocked') and (ROOT / f'src/js/{n}.js').exists()]; goods = ''
if any(m.get('kind') == 'goods' for n in rooms for m in head(find('room_' + n)).get('marks', [])):
    w = b.read('js/87_wares.js'); cut = lambda a, z: w[w.index(a):w.index(z)]; quoted = set(re.findall(r"['\"]([a-z][a-z0-9_]+)['\"]", '\n'.join(b.read(f'js/{n}.js') for n in lines)))
    todo += sorted({p.stem for d in DIRS for p in d.glob('prop_*.bin') if re.match('prop_(hung|fold|doll|ware)_', p.stem)} | {'prop_' + n for n in quoted if find('prop_' + n)})
    goods = 'const WARES = (() => {' + cut('  const GOODS = []', '  const worn = q =>') + re.sub(r', wordOf = p =>[^\n]*\n', ';\n', re.sub(r'const swaps = [^\n]*\n', '\n', cut('  const STOCK = {', '  function* fill(p, S) {'))) + '; return { picker, tint, GOODS, STOCK }; })();\n' + b.js(lines)
while todo:
    n = todo.pop(); p = find(n)
    if n in L: continue
    if not p: print(f'bench: {n} is not there'); continue
    L[n] = p; todo += need(p)
extra = [n for n in ('87_kitchens', '87_print') if (ROOT / f'src/js/{n}.js').exists()]      # what is written on menus and boards
for g in ('font_*.bin', 'pic_*.bin'):
    for p in (ROOT / 'src/data/rooms').glob(g): L[p.stem] = p
game = '\n'.join(['window.TEST = Object.assign({ bake: 0.25 }, window.TEST);', 'const TOWN_DATA = {};', b.people_data(), b.rooms() if hasattr(b, 'rooms') else 'const ROOM_OWN = {};', 'let D = null, world = new THREE.Group(), TOWN = null; let ' + ', '.join(b.TOWN_EXPORTS) + ';', b.js(b.SHARED), b.js(extra), goods, f'const BENCH_ROOM = {json.dumps(room)};', (HERE / 'bench.js').read_text(encoding='utf-8')]) + '\n'
packs = '\n'.join(f'<script type="text/plain" id="pack:{n}">{base64.b64encode(p.read_bytes()).decode()}</script>' for n, p in L.items()); page = b.read('page.html') + '\n'
for mark, text in (('/*{{css}}*/', '\n'.join(b.read(f'css/{n}.css') for n in b.CSS)), ('//{{loaderror}}', b.read('js/00_loaderror.js')), ('//{{game}}', game), ('<!--{{packs}}-->', packs)): page = page.replace(mark, text)
out.write_text(page, encoding='utf-8', newline='\n'); print(f'{out}: {len(L)} packs, {sum(p.stat().st_size for p in L.values()) / 1e3:.0f} kB')
