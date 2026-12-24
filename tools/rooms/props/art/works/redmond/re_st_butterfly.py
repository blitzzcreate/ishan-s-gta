# The sheet with every blossom, bud and leaf of the five panels, each petal shaded and veined as in an old plant book; and the panels as they look from farther off, put together from it just as re_st_butterfly.js lays them.
import importlib.util as u, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
PARTS, PX = T.sheet('re_st_butterfly', 5), 60
def paint(p, part): T.bits(p, 're_st_butterfly') if part == 'bits' else T.cards(p, 're_st_butterfly', int(part[1:]))
