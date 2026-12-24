# The five pictures as they look from farther off (tall kelp with a shoal, crowns of trees, heron, bull kelp, madrone): painted from the same bands and leaves that re_st_kelp.js lays, so that nobody sees where one changes into the other. (Whoever changes the .js changes a line here too, or the old picture stays.)
import importlib.util as u, pathlib; q = u.spec_from_file_location('_posts', pathlib.Path(__file__).with_name('_posts.py')); T = u.module_from_spec(q); q.loader.exec_module(T)
PARTS, PX = {f'p{i}': (3.66, 1.83) for i in range(5)}, 45
def paint(p, part): T.stones(p, 're_st_kelp', int(part[1:]))
