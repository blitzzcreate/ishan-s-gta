# python3 fonts.py <folder with the npm packages @fontsource/..., unpacked> : the lettering of menus, boards and signs -> src/data/rooms/font_<name>.bin
# Each is a woff2 file as it is, read by 87_print.js (FONTS there says which is which). All of them are under the SIL Open Font License (sources.json). Those whose license reserves their name are taken
# unchanged from their package; the others are cut down to the letters a menu needs. Needs fonttools and brotli.
import sys, tempfile
from pathlib import Path
from fontTools import subset, merge
from fontTools.ttLib import TTFont

SRC, OUT = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parents[2] / 'src/data/rooms'
LATIN = ''.join(map(chr, range(0x20, 0x7f))) + ''.join(map(chr, range(0xc0, 0x100))) + '\u00a0¡¿¢£©°·½¼¾×Œœ–—‘’“”„…•−′″€'
VIET = 'ảòởếìơữđáèỞẾĐƠƯưăằ'
# the few words of Japanese and Chinese there are on menus (87_print.js says what they mean)
CJK = '御品書お寿司麺飯飲物前菜甘味茶酒福單點心火鍋本日'
WHOLE = {'playfair_700': ('playfair-display', 'latin-700-normal'), 'playfair_400i': ('playfair-display', 'latin-400-italic'), 'josefin_600': ('josefin-sans', 'latin-600-normal'), 'josefin_400': ('josefin-sans', 'latin-400-normal'), 'slab': ('alfa-slab-one', 'latin-400-normal')}
# for the names of houses, set as their signs are: letters, figures and what else is in a name
NAME = ''.join(map(chr, range(0x20, 0x7f))) + 'ÀÂÄÇÈÉÊËÍÎÏÑÓÔÖÚÛÜàâäãçèéêëíîïñóôöúûü\u00a0·–—‘’“”&°'
WHOLE.update({'dancing_700': ('dancing-script', 'latin-700-normal'), 'limelight': ('limelight', 'latin-400-normal'), 'uncial': ('uncial-antiqua', 'latin-400-normal')})
CUT = {'cormorant_600': ('cormorant-garamond', 'latin-600-normal', LATIN), 'cormorant_500i': ('cormorant-garamond', 'latin-500-italic', LATIN), 'cormorant_600v': ('cormorant-garamond', 'vietnamese-600-normal', VIET), 'oswald_500': ('oswald', 'latin-500-normal', LATIN),
       'caveat_600': ('caveat', 'latin-600-normal', LATIN), 'pacifico': ('pacifico', 'latin-400-normal', LATIN), 'mincho_600': ('shippori-mincho', '*-600-normal', CJK),
       'mont_700': ('montserrat', 'latin-700-normal', NAME), 'mont_400': ('montserrat', 'latin-400-normal', NAME), 'anton': ('anton', 'latin-400-normal', NAME), 'bebas': ('bebas-neue', 'latin-400-normal', NAME), 'inter_700': ('inter', 'latin-700-normal', NAME), 'nunito_800': ('nunito', 'latin-800-normal', NAME),
       'bodoni_600': ('bodoni-moda', 'latin-600-normal', NAME), 'cinzel_600': ('cinzel', 'latin-600-normal', NAME)}

def find(pkg, what): return [p for p in sorted(SRC.rglob(f'{pkg}-{what}.woff2')) if p.stem == f'{pkg}-{what}' or '*' in what]
def cut(path, text, flavor, plain=False):
    o = subset.Options(); o.flavor = flavor; o.layout_features = [] if plain else ['kern', 'liga', 'ccmp', 'locl', 'mark', 'mkmk', 'lnum', 'pnum']; o.hinting = False; o.notdef_outline = True; o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    f = subset.load_font(str(path), o); s = subset.Subsetter(o); s.populate(text=text); s.subset(f); return f, o

OUT.mkdir(parents=True, exist_ok=True); total = 0
for name, (pkg, what) in WHOLE.items(): b = find(pkg, what)[0].read_bytes(); (OUT / f'font_{name}.bin').write_bytes(b); total += len(b); print(f'{name:16} {len(b) / 1000:6.1f} KB  as it is')
for name, (pkg, what, text) in CUT.items():
    L = find(pkg, what); q = OUT / f'font_{name}.bin'
    if len(L) == 1: f, o = cut(L[0], text, 'woff2'); subset.save_font(f, str(q), o); have = set(f.getBestCmap())
    else:      # (a Japanese font comes in some hundred slices: what is wanted of each, put together again)
        have, parts, left = set(), [], list(dict.fromkeys(text))
        with tempfile.TemporaryDirectory() as t:
            for i, p in enumerate(L):
                mine = [c for c in left if ord(c) in TTFont(str(p)).getBestCmap()]
                if not mine: continue
                f, o = cut(p, ''.join(mine), None, True); s = Path(t) / f'{i}.ttf'; subset.save_font(f, str(s), o); parts.append(str(s)); have |= {ord(c) for c in mine}; left = [c for c in left if c not in mine]
            f = merge.Merger().merge(parts); f.flavor = 'woff2'; f.save(str(q))
    n = q.stat().st_size; total += n; lost = [c for c in dict.fromkeys(text) if ord(c) not in have]; print(f'{name:16} {n / 1000:6.1f} KB  of {sum(p.stat().st_size for p in L) / 1000:.1f}' + (('   missing: ' + ' '.join(lost)) if lost else ''))
print(f'all together {total / 1000:.0f} KB')
