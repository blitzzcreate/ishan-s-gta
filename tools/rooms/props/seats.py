# seats.py [name ...]: chairs, stools and armchairs: Berkeley objects made light and covered with the surfaces of the library, so that a room can give them its own wood, cloth and metal
from take import *
OAK, HONEY, WALNUT, DARK, BLACK = '#c9a27a', '#b98a5a', '#80593c', '#4a3022', '#1d1b1a'
wood = lambda tint=OAK, of='wood_oak': (of, dict(tint=tint, slot='wood'))
seat = lambda of, tint: (of, dict(tint=tint, slot='seat'))
metal = lambda tint='#ffffff', of='steel_black': (of, dict(tint=tint, slot='metal'))
rest, by = '*', lambda f: (lambda m: f(m))
high = lambda z: (lambda m: m.p[m.f].mean(1)[:, 2] > z * m.p[:, 2].max())      # what lies above that share of its height
L = dict(
    chair_curve=lambda n: take(n, 'abo:B07B83KVGK', 'ash chair with a curved back, light', 2400, {rest: wood(OAK, 'wood_ash')}, seat='auto'),
    chair_cafe=lambda n: take(n, 'abo:B07MBFDL34', 'wooden cafe chair, cross back', 2000, {rest: wood(HONEY)}, seat='auto'),
    chair_spindle=lambda n: take(n, 'abo:B084T7ML94', 'spindle back chair', 1800, {rest: ('steel_black', dict(tint='#ffffff', slot='wood', rough=0.9))}, seat='auto'),
    chair_wood=lambda n: take(n, 'abo:B075YNJQLB', 'dining chair, curved wooden back, padded seat', 1700, {0: seat('cloth', '#77787a'), 10: 'gone', rest: wood(DARK)}, seat='auto'),
    chair_dining=lambda n: take(n, 'abo:B0853KTR7M', 'upholstered dining chair, cloth, rounded back', 1700, {0: seat('canvas', '#8b7a55'), rest: wood(DARK)}, seat=-0.08),
    chair_leather=lambda n: take(n, 'abo:B08568VZZR', 'channelled leather chair on a steel frame', 2000, {(0, 1): seat('leather', '#7a4a2c'), rest: metal()}, seat=-0.06),
    chair_velvet=lambda n: take(n, 'abo:B07QGWLBBC', 'velvet dining chair, high rounded back', 1900, {(5, 6, 7, 8): wood(DARK), rest: seat('velvet', '#4d5438')}, seat=-0.08),
    chair_tufted=lambda n: take(n, 'ph:dining_chair_02', 'tall buttoned leather chair', 1900, None, pic=768, seat=-0.05),
    chair_metal=lambda n: take(n, 'abo:B07DYJ8J4Z', 'pressed steel cafe chair, wooden seat', 2300, {1: wood(WALNUT), rest: metal()}, seat='auto'),
    chair_shell=lambda n: take(n, 'abo:B085559VGM', 'molded shell on wooden legs', 1700, {0: lambda p: p.paint('#d9d5cd', 0.42, slot='seat'), (10, 11, 12, 13): wood(HONEY), rest: lambda p: p.paint('#d8d8d8', 0.4)}, seat=-0.05),
    chair_cane=lambda n: take(n, 'abo:B07QK35B7K', 'armchair with cane seat and back', 3000, {(6, 16, 38, 40): ('cane', dict(alpha=1, two=1, slot='seat')), (7, 17, 39, 41): 'gone', rest: wood('#c2935a')}, seat='auto'),
    armchair=lambda n: take(n, 'abo:B082QBH69W', 'armchair, wool, short wooden legs', 2700, {(4, 5, 8, 9): wood(DARK), rest: seat('wool', '#b9b4a8')}, seat=-0.1),
    armchair_leather=lambda n: take(n, 'abo:B075X2WN27', 'square leather armchair', 2700, {(15, 16, 17, 18): wood(DARK), rest: seat('leather_worn', '#a5633a')}, seat=-0.1),
    chair_lounge=lambda n: take(n, 'abo:B082QDSXMN', 'low lounge chair, wooden arms, channelled cushions', 2900, {0: seat('canvas', '#cfc9bd'), rest: wood(WALNUT)}, seat=-0.12),
    stool_low=lambda n: take(n, 'abo:B08555N6YQ', 'wooden stool, saddle seat 0.65', 1500, {rest: ('steel_black', dict(tint='#ffffff', slot='wood', rough=0.8))}, sz=1.09, seat=0.0),
    stool_wood=lambda n: take(n, 'abo:B07HSHXVZX', 'wooden bar stool with a low lip, seat 0.75', 1600, {rest: wood(OAK, 'wood_ash')}, sz=1.10, seat=-0.03),
    stool_wire=lambda n: take(n, 'abo:B075YPTF1L', 'wooden seat on thin steel legs, seat 0.75', 1900, {0: wood(HONEY), rest: metal()}, sz=1.13, seat=0.0),
    stool_leather=lambda n: take(n, 'abo:B085693MWK', 'channelled leather bar stool with a back, steel frame, seat 0.76', 1900, {(0, 1): seat('leather', '#7a4a2c'), rest: metal()}, seat=-0.06),
    stool_pub=lambda n: take(n, 'abo:B07QGWMRVV', 'round padded pub stool, wooden legs, seat 0.75', 2400, {0: seat('leather', '#5c2422'), rest: wood(DARK)}, sz=1.16, seat=0.0),
    stool_metal=lambda n: take(n, 'abo:B07GNCVKSG', 'pressed steel stool, seat 0.75', 2000, {(8, 9, 10, 11): lambda p: p.paint('#1c1c1c', 0.7), rest: lambda p: p.paint('#e9e8e4', 0.35, slot='metal')}, sz=1.24, seat=0.0),
    stool_metal_low=lambda n: take(n, 'abo:B07GNCVKSG', 'pressed steel stool, seat 0.46', 1900, {(8, 9, 10, 11): lambda p: p.paint('#1c1c1c', 0.7), rest: lambda p: p.paint('#e9e8e4', 0.35, slot='metal')}, sz=0.76, seat=0.0),
    stool_ring=lambda n: take(n, 'abo:B0861T22RR', 'round wooden seat on steel tube, seat 0.75', 1900, {0: wood(WALNUT), rest: metal()}, sz=1.23, seat=0.06),
)
if __name__ == '__main__':
    for n in sys.argv[1:] or L:
        try: L[n](n)
        except Exception as e: import traceback; print(n, 'FAILED'); traceback.print_exc()
