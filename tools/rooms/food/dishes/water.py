# A glass of water.
from larder import *; from wares import *

def make():
    D = Dish('water', 256, 72); C = Cup(D, 'tumbler', glass(), 92, '#d3e6e9', n=30, meniscus=0.6, rough=0.02, clear=True); D.meta.update(eat='drink', grip=0.033, hold=0.06); return D
