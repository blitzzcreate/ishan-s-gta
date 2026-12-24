# The sheet with the squares of glass and their signs, each pair of colors with the few signs it knows; and the five woods as they look from farther off, put together from it just as re_st_bitstreams.js sets them.
import importlib.util as u, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
PARTS, PX = T.sheet('re_st_bitstreams', 5), 60
def paint(p, part): T.bits(p, 're_st_bitstreams') if part == 'bits' else T.cards(p, 're_st_bitstreams', int(part[1:]))
