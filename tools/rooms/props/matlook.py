# matlook.py [name ...]: pictures of the surfaces (lib/mats/<name>/look.png): what is for floors and walls as a floor 2.4 m wide with light from a window beyond, cloth and leather as a cushion half a meter wide
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plib import *
SOFT = 'leather leather_worn vinyl linen cloth canvas hessian wool velvet corduroy terry denim jacquard gingham carpet felt'.split()

def one(name):
    p = P('_m'); m = p.mat(name); sc = p.sc; soft = name in SOFT
    if soft:
        o = p.cushion('c', 0.5, 0.5, 0.16, m, r=0.06, puff=0.6, n=28); at, to, lens = (0.12, -0.72, 0.5), (0, 0, 0.07), 60; R = 0.35; p.box('b', -3, -3, -0.01, 3, 3, 0, p.paint('#77736d', 0.8))
    else: o = p.box('f', -1.6, 0, -0.02, 1.6, 3.2, 0, m, 0); p.uv(o, (0, 0)); at, to, lens = (0, -0.95, 1.5), (0, 0.95, 0), 40; R = 1.2
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.52, 0.55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.45
    def area(a, b, ww, h, e): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy = ww, h, e; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = a; q.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler()
    if soft: area((-0.9, 0.5, 0.9), (0, 0, 0), 0.6, 0.6, 22); area((0.8, -0.6, 0.7), (0, 0, 0), 0.4, 0.4, 3)
    else: area((-0.5, 5.2, 1.9), (0, 1.2, 0), 1.6, 1.7, 230); area((-2.6, 0.2, 2.4), (0, 1.2, 0), 1.0, 1.0, 45)
    cd = bpy.data.cameras.new('c'); cd.lens = lens; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); cam.location = at; cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 24; cy.use_denoising = True; cy.max_bounces = 4; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('BL_THREADS', 2)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = sc.render.resolution_y = 320; sc.render.filepath = str(LIB / 'mats' / name / 'look.png'); bpy.ops.render.render(write_still=True)

for n in sys.argv[1:] or sorted(d.name for d in (LIB / 'mats').iterdir() if (d / 'meta.json').exists()): one(n)
