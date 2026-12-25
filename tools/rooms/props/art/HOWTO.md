# How a work of art gets into the streets

Everything here runs in Node and plain Python, in seconds, without Blender and without a page.

```
cd tools/rooms/props/art
node take.js <list.jsonl> re_name                    starts works/redmond/re_name.js (and .py, if it has a picture) from its line in the list
node bench.js re_name                                how many triangles it has at the three distances, how large it is, and whether something looks the wrong way
python3 -I paint.py re_name                          paints its picture: pics/re_name.png
node view.js re_name /tmp/a.png from=30,8,1          a photograph of it in some seconds: from=side, up, distance; night=1; wall=1 (before a wall); step=1 or 2 (from farther off); zoom=3 at=0,1.6,0 (a detail)
```

One work, one file: `works/<town>/<id>.js`. Nobody else touches it, so nothing collides. What several works share goes into a file whose name begins with `_` (`const K = require('./works/redmond/_posts.js')`).

```js
work('ki_example', { at: [12.3, -45.6, 210], title: 'Example', by: 'Name, 1999', place: 'Lake Street at Park Lane', round: [[-0.6, -0.5, 0.6, 0.5, 2]] }, s => {
  s.on('granite_gray').box(-0.6, 0, -0.5, 0.6, 0.4, 0.5, 0.01);
  const b = body().melt(0.05).chain([[0, 1.3, 0], [0, 1.8, 0.04]], [0.15, 0.18]).ball([0, 2.1, 0.05], [0.09, 0.12, 0.10]).both(b => b.chain([[0.2, 1.75, 0], [0.42, 1.5, 0.1], [0.3, 1.3, 0.35]], [0.06, 0.05, 0.035]));
  s.on('bronze_brown').flesh(b, 0.03);
});
```

**Measure.** Meters. x to the right as one stands before it, y up from the ground, z toward whoever looks at it (its front). `at`: x and z on the map and the heading its front looks to (0 north, 90 east).

**Several places.** `posts: [[x, z, heading], ...]` instead of `at`: your function is called for each of them, and `s.post` (0, 1, ...) says which: `s.picture({ part: 'p' + s.post })`. What comes out the same is kept only once. `view.js` and `bench.js` show them one by one (`post=2`).

**What it takes the place of.** Our map has a plain shape for some works, a bit beside the true place: `was: 'art 3'` (or `'fountain 1'`, `'monument 0'`, `'kiosk 2'`, `'canopy 8'`, `'misc 67'`, a hydrant or the like, `'tree 2303'`: which one in its list in `src/data/<town>.json`, counted from 0). It goes, and what a car can run into moves along. (Not so with `'bridge 0'`, the old railway bridge in Redmond: only its picture goes, the six round things in its stone at both ends stay where they are, so such a work says `car: 0`, or lists what it has beyond them; its `round` boxes are for people on foot.) A painted crosswalk takes the stripes of the map's own away by itself (`pack.js` says which). `take.js` puts in the nearest one; look whether it is the right one.

**More about it.** `round`: what walkers go round, boxes `[x0, z0, x1, z1, height]` in its own measure; without it one walks through. A slab or a step up to 0.35 high is a box as well: one steps onto it. `car: 0.8`: how large it is for a car, a radius (left out: from `round`; `car: 0`: none; `car: [[x, z, radius], ...]`: these, in its own measure). `y: 0.5`: it stands so high over the ground. `wall: '1024338988'`: it hangs on that building; it is moved to the nearest wall by itself, so `at` may be half a meter off. `flat: 1`: it lies on the ground or the road and nobody goes round it. `road: 1`: it stands on the roadway, not on the sidewalk. `inside: 1`: it stands or hangs in a hall behind glass: its lamps burn by day too, about half as bright, and that it stands in a house is meant so. `lamps: [[x, y, z, '#ffd9a0', 1, 6]]`: a lamp of its own at night: where, color, how strong, how far it reaches. `plate: [x, y, z, tilt]`: where the little plaque with the title is: y how high its middle is, tilt 90 upright on a wall or a plinth, less: on a stand of its own; left out: it is set before a corner where there is room; `plate: 0`: none. (A work on a wall or on the ground has none unless you say where.)

**Three distances.** You make only the one for close by; the two farther off are made from it by themselves (`fewer.js`: corners are drawn together as long as nobody could tell from there, tiny parts are left out), with its colors, light and pictures. Limits: a figure 3,000 to 5,000 triangles, a large or intricate work up to 9,000, a cabinet 200. (`own: 1`: the function is called three times instead, and `s.l`, 0, 1, 2, says for which.) `plants: [['tuft', x, z, wide, high, '#5d7a38', turn, y, lean], ...]`: what grows in a bed that belongs to the work, in its own measure, drawn by the page like all its other green (43_flora.js: tuft, fern, shrub, shrub2, bloom, hedge ...; turn, lean: radians, it leans toward `[sin(turn), cos(turn)]`; a tuft is about as wide as high, a shrub three times as wide); `view.js` does not show it. A work beside a road out of town: `link: ['hill', 125, 12.5, heading]` instead of `at`: which road (15_links.js), meters along it, meters to the right of its middle.

## Shapes

Every call goes on with the material that `s.on(name)` or `s.paint(color)` set last.

| | |
|---|---|
| `s.box(x0, y0, z0, x1, y1, z1, bevel)` | a box from corner to corner, its edges broken by `bevel` |
| `s.lathe([[radius, y], ...], n)` | turned about the y axis, from its foot up (a bowl: up its outside, down its inside) |
| `s.rod([[x, y, z], ...], r, n, round, soft)` | a rod along points, `r` thick (one number or one for each point), `n` sides; `round`: closed to a ring; `soft`: so many steps from point to point, bent smoothly |
| `s.cut([[a, b], ...], axis, d0, d1, bevel)` | an outline made thick from d0 to d1. axis 2: a front view (x, y); 0: a side view (z, y); 1: a plan (x, z) |
| `s.sheet((u, v) => [x, y, z], nu, nv, { two: 1 })` | a bent sheet; `two`: seen from both sides |
| `s.at(x, y, z, turn, s => ..., tilt, lean)` | whatever is built in there is turned (degrees) and set down at x, y, z |
| `body()` ... `s.flesh(b, 0.035)` | people, animals, driftwood, whatever is round and grown. `.bone(a, b, ra, rb)`, `.chain([points], [how thick])`, `.ball(c, r or [rx, ry, rz], k, [turn x, y, z])`, `.slab(c, [half sizes], round)`; `.melt(0.05)`: how softly the next ones run into each other; `.less.ball(...)`: takes away; `.both(b => ...)`: also mirrored to -x; `.of('bronze_dark')`: what follows is of that; `.rough((x, y, z) => meters)`: folds, fur, tool marks. The second number of `flesh`: how fine (life size: 0.03 to 0.035) |
| `s.cast('<town>/_name', { skin: s => s.on('bronze_brown'), cloth: ..., hair, shoes, hat })` | a person out of the game's own figures: `human/human.js` makes `works/<town>/_name.mesh` from `_name.figure.js` (pose, clothes, face that is nobody's) |
| `s.stone([x, y, z], [half sizes], { how: 0.6, seed: 3 })` | a stone; `how`: 0 a pebble, 1 broken with edges |
| `s.plate([[x, y, z], ...], q => [holes], { t })` | a flat plate by its corners, with holes: `q => [oval(q.mx, q.my, 0.2, 0.1, 30)]` |
| `s.cutout(outline, holes, (u, w) => [x, y, z], { t, d })` | cut out flat, holes and all, then bent as you say; `t`: how thick, `d`: how wide its triangles are |
| `s.facets([corners], [[0, 1, 2, 3], ...])` | a closed body of flat sides (`t`: welded of plates instead) |
| `s.picture({ r }).face(a, b, c, d, u0, w0, u1, w1)` | your picture, or a part of it (0..1), on four corners: lower left, lower right, upper right, upper left. `s.picture({ part: 'left' })` for one of several |

Helpers: `loop(points, n)` and `line(points, n)`: smooth lines through points of two or three numbers; `oval(x, y, a, b, turn)`; `noise(x, y, z)` from -1 to 1; `V.add, V.sub, V.dot, V.crs, V.nor, V.mix`; `RAD`; `mulberry(seed)`: chance that is the same every time (`const r = mulberry(4); r()`); never `Math.random`.

**Materials**: bronze_brown bronze_dark bronze_green bronze_gold bronze_worn copper_green · steel_mirror steel_satin steel_brushed steel_galv steel_dark alu_satin corten iron_cast · granite_gray granite_black granite_red granite_rough marble_white limestone_pale fieldstone basalt concrete_gray concrete_dark gravel brick_red · cedar_red cedar_gray cedar_honey wood_dark wood_pale · glass_clear water (moves by itself). Any color: `s.paint('#f58a07', { r: 0.2 })` (powder coat, enamel, glaze; `r`: 0 mirrors, 1 is dull; `k: 1`: metal), `s.paint('#8a3fd0', { glass: 0.5, r: 0.04 })` colored glass, `s.paint('#60d0ff', { glow: 5, night: 1 })` neon or a lamp (`night: 1`: only at night; `day: 1`: only while the sun is up, for what mirrors bright ground). `skin: 'mosaic' | 'cast' | 'plaster' | 'hammer' | 'carved' | 'concrete' | 'wood' | 'brushed'` gives any color a relief, `c2` and `much` a second color in the hollows.

## Pictures

`works/<town>/<id>.py` paints with code; the head of `paint.py` lists all there is: areas, smooth shapes, lines, brush strokes, spray, letters, leaves, waves, mosaic, tiles, weather. Meters again, 0, 0 is the lower left corner. **Mosaics:** the picture gives only the colors, 60 dots a meter, no stones and no joints in it: `s.picture({ part: 'p0', r: 0.12, skin: 'mosaic' })` lays real stones of 2 cm over it (`m: 0.36`: 3 cm; `c2`: the color of the joints), sharp from any distance. `PX`, dots a meter: 240 for a cabinet or a panel one stands before, 120 for a mural, 60 for a roadway; never more than 2,048 dots on its longer side (a parking lot of 77 m: 26), and under 40 KB (paint.py says how much it is). All pictures of a town lie on one sheet. Letters come from the game's own typefaces (`src/data/rooms/font_*.bin`); only words in other alphabets take DejaVu and WenQuanYi Zen Hei from the system (`/usr/share/fonts/truetype`), and without them those words are missing.

## Into the game

`node pack.js redmond` packs all works of a town (`src/data/rooms/pic_art_redmond.bin`, its pictures `pic_artpics_redmond.bin`, the list `src/data/art.json`), and says which of them do not stand free on our map: in a house, on the roadway, in a tree, a lamp, another work. Set `ARTWORK` to a folder of your own first: the slow part is remembered there. Without a name after it, it packs all three towns, three to five minutes the first time; nothing outside the repository is needed but node and Python with Pillow, NumPy and SciPy. Only what is on the list `ready.txt` goes in: somebody besides its maker has looked at it. These files are not committed with a work: they are made anew from all files when a town is put together. `src/js/55_art.js` draws them; people walk round the boxes in `round`, their lines through the town are bent by the page itself.

## What is ours and what is not

Most of these works belong to living artists. We make the piece that stands at the same spot, in the same size, of the same kind, with the same subject and gesture, in the same material and colors. The shapes and brush strokes are our own: nothing is traced, measured point by point or read out of a photograph. Works marked `free` may be copied exactly. No signature, no emblem, no text of a plaque; no real person's face; no crests or family figures on carved poles. The comment at the top of a file says in one or two sentences what it is.

## Before you say it is done

`node bench.js <id>` without a warning; `view.js` from the front, from both sides, from a step away and from far off (step=1, step=2: made by themselves, only look whether something important is lost), once by night; beside the photograph: would somebody from here know at once which one is meant?

`works/` is full of finished ones to read; begin with a short file.
