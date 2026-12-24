# A glass of red wine.
from wares import *

def make(): D = Dish('wine_red', 256); Cup(D, 'wine', glass(), 146, '#4a0714', n=32, meniscus=0.5); D.meta.update(eat='drink', grip=0.004, hold=0.06); return D
