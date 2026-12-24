# The three scenes as they look from farther off, painted from the same pieces that re_st_traveler.js lays.
import importlib.util as u, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
PARTS, PX = {f'p{i}': (3.66, 1.83) for i in range(3)}, 45
def paint(p, part): T.stones(p, 're_st_traveler', int(part[1:]))
