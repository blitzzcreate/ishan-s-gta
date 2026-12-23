# sheets.py: contact sheets of what is in the library, one for each kitchen: lib/sheets/food_<kitchen>.png. Each dish whole, half eaten, finished and the bite. Plain python3 with Pillow
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; LIB = next(p for p in (Path(os.environ.get('ROOMLIB', '/nowhere')), *(q / 'shared' / 'lib' for q in HERE.parents)) if (p / 'props').is_dir())
KITCHENS = dict(cafe='latte mug espresso tea iced togo croissant muffin cinnamon donut bagel cake cheesecake sandwich soup', trattoria='pizza pepperoni pasta salad tapas wine_red wine_white water', steak='steak salmon cocktail', pub='burger fishchips chicken hotdog pretzel beer', izakaya='ramen sushi tempura teriyaki matcha sake', lotus='dumplings pho noodles padthai friedrice springrolls hotpot mango', spice='curry biryani kebab hummus wrap lassi', grill='tacos burrito guac poke soda sparkling juice', morning='eggs pancakes', scoop='cone cup boba')
ONES = dict(counter='pastry_croissant pastry_muffin pastry_cookie pastry_bagel pastry_donut pastry_donut_choc pastry_cinnamon pastry_danish pastry_loaf pastry_loaf_cut pastry_cake pastry_cake_carrot case_sushi gelato_vanilla gelato_choc gelato_berry gelato_pistachio gelato_mint gelato_mango gelato_coffee gelato_lemon topping_lettuce topping_tomato topping_onion topping_cheese topping_olive topping_corn topping_beans topping_pickle used_cup used_plate used_glass')
W, H, B = 330, 248, 20
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except OSError: font = ImageFont.load_default()
def cell(sh, name, x, y):
    f = LIB / 'props' / name / 'look.png'; ok = f.exists() and (f.parent / 'prop.blend').exists(); d = ImageDraw.Draw(sh)
    if ok: im = Image.open(f).convert('RGB'); k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); a, b = (im.width - W) // 2, (im.height - H) // 2; sh.paste(im.crop((a, b, a + W, b + H)), (x, y))
    d.text((x + 6, y + H + 3), name if ok else f'({name})', fill=(40, 40, 40) if ok else (170, 170, 170), font=font); return ok
def main():
    for k, names in KITCHENS.items():
        L = names.split(); sh = Image.new('RGB', (W * 4, (H + B) * len(L)), (250, 249, 246)); n = sum(cell(sh, 'food_' + name + st, W * j, (H + B) * i) for i, name in enumerate(L) for j, st in enumerate(('', '_b', '_c', '_bite')) if j == 0 or (LIB / 'props' / ('food_' + name + st)).exists()); sh.save(LIB / 'sheets' / f'food_{k}.png'); print(k, n)
    for k, names in ONES.items():
        L = names.split(); c = 5; sh = Image.new('RGB', (W * c, (H + B) * -(-len(L) // c)), (250, 249, 246)); print(k, sum(cell(sh, name, W * (i % c), (H + B) * (i // c)) for i, name in enumerate(L))); sh.save(LIB / 'sheets' / f'food_{k}.png')
if __name__ == '__main__': main()
