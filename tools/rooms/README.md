# Where the rooms come from

What you see when you walk into a restaurant, a store or a home is built and lit in [Blender](https://www.blender.org) by the scripts in this folder, and packed into the small files in `src/data/rooms/`. You only need the scripts to change a room. Building the game doesn't use them.

## What you need

Blender as a Python module, plus numpy and Pillow. Blender 5.3 wants Python 3.13:

```bash
python3.13 -m venv bl
bl/bin/pip install bpy numpy pillow
```

The furniture and the surfaces the rooms are made of aren't in the repository, because they are too big. They lie in a folder of their own, the library. Say where it is with `ROOMLIB=/path/to/lib`:

- `props/<name>/`: `prop.blend` with one object called `prop` (its origin on the floor, its front toward -y) and `meta.json` with its size and what nobody can walk through.
- `mats/<name>/`: `color`, `normal` and `rough` as pictures, and `meta.json` with `size`, how many meters one picture is wide.
- `hdri/street.hdr`: a photographed street, for test pictures only.

What is missing in the library shows as a gray box or plain gray, so a room can be built before its furniture is there.

## Making a room

A room is a file in `rooms/`. It says how big the room is and has a function `build(K)`. `K` is the kit (`kit.py`), a small language on top of Blender: `K.room`, `K.box`, `K.put`, `K.lamp` and so on. Read `rooms/demo.py` first, it uses most of it.

```bash
bl/bin/python tools/rooms/make.py demo --shot a --light day --out /tmp
```

This builds the room and takes a picture of it with Blender's own path tracer. `a` is a camera the room sets up with `K.cam`. The light outside, the exposure and the film are the game's, so the picture shows what you'll get.

Some things to know:

- The game draws only the outer side of things. Blender's pictures show both, so a wall that is inside out looks fine there and is missing in the game.
- Where two walls meet, let each run a centimeter past the other. Surfaces that only just touch leave pinholes, and daylight glitters through them. `pack.py` closes those it finds along straight edges.
- `slot='wall'` and the like name what may look different from place to place. `LOOKS` in the room's file lists the sets of colors, surfaces and pictures. The first one is the room as it was built.
- What has `o['part'] = 'front'` or `'door'` stands in the street, in front of the room. It takes the light of the town and none of the room's, and is written into a pack of its own (`room_<name>_front`), so that it can be there long before the room is.
- `K.mark` tells the game what is where: seats, tables, where staff stand, where people walk. `K.wall` and `K.block` say what is solid. `check.py <room>` finds seats nobody can get to.
- Something a room needs many times and nobody else needs at all (a booth, a screen) is made once with `K.own` and then put down like any other prop.
- A place that is laid from the start (plate, napkin, cutlery) gets an id that begins with `set_`. The game takes it away when somebody is served there.

## Working out the light

```bash
bl/bin/python tools/rooms/bake.py demo
```

This is a draft. With `FULL=1 BL_THREADS=4` in front it is the bake that counts, finer and with less noise; that takes two to four minutes with four processors to itself. It writes `src/data/rooms/room_demo.bin`, along with the surfaces and props the room needs. `--nolight` writes only the shapes and takes seconds.

The light is kept in a folder `baked` beside the library. If only marks, looks or names have changed since, it isn't worked out again. `baked/look` has small pictures of the room with nothing but the mean color of each thing and its light, from the room's own cameras: the quickest way to see blotches, seams and places that are too dark (`--look` makes them again without working out the light).

`--px` is how many dots of light there are to a meter, 28 in a bake that counts. For a room of more than 200 square meters, 16 to 20 will do. `--keep` packs a room again with the light it has, as long as nothing has changed its shape. `--again` works the light out although nothing in the room has changed: needed after a change in `bake.py` itself.

Daylight comes in through the glass of `front` or the openings in `panes`, whose ends `a` and `b` are left and right as seen from inside. If a room has them the other way round, the bake says so and turns them. The line `sky ... in the air` in its output tells whether daylight gets in: 0.1 to 0.5 is right, 0.00 is a mistake.

How it's done: everything in the room becomes one mesh, cut into pieces that are laid out flat, and Blender works out how much light reaches each dot of it. That happens three times: for the lamps, for the sky in the window, and for what the sun's patch on the floor throws back into the room. The game mixes the three by the time of day. The same is done for a net of points in the air, for people and anything else that moves, and for the six sides around each small thing. The noise a path tracer leaves is averaged away over the thing the light falls on: widely where the light changes slowly, narrowly at the edge of a shadow.

If bake.py says that something is inside out or inside something else, it probably is.

## Looking at it

`bench.py <room> <out.html>` puts one room into a page by itself, drawn the way the game draws it, without any town. `bench.js` says what you can do there from the console, such as `BENCH.cam('a')` or `BENCH.look(2)`.

## Packing

`pack.py` packs every surface and prop that a room or `wanted.txt` asks for and that has changed in the library, then prints what everything costs. `wanted.txt` lists what the game itself puts on tables or into hands, such as dishes. The same input always gives the same file.

It warns when something is over its limit: 300 KB for a room, 45 for a prop, 130 for a surface, and for a room with everything in it 450,000 triangles and 160 draws. It also says when a prop has another shape than the one a room was lit with. Until that room is baked again, the game lights that prop by the air around it.

## What is in a pack

`room_<name>.bin`, `prop_<name>.bin` and `mat_<name>.bin` are all built the same way (little endian):

```
'RP01'
u32 z                    length of the packed part
z bytes, deflate-raw     u32 j, j bytes of JSON, then the numbers
the rest                 the pictures (webp and avif), one after the other. The first row is v = 0
```

In the JSON, `[type, at, n, per]` stands for a run of numbers: `n` things of `per` numbers each. They are written one component after the other, each number as the difference from the one before (types `d8` and `d16`: from a guess, see below), zigzag, and 16-bit ones as all low bytes followed by all high bytes. `run()` in `53_pack.js` reads them. `pics` lists the pictures, `need` the other packs this one can't do without.

- **Axes.** What is drawn is in the page's axes: x right, y up, z toward the street, which is (x, z, -y) of Blender's. Marks, solids, the front and the cameras keep the room's own: x right, y into the room, z up.
- **Meshes.** Each is one draw: everything that uses the same pictures. `m` lists its materials, `n` is the number of points, `at` and `step` turn whole numbers into meters, `uvat` and `uvstep` into picture coordinates (in meters, to be divided by the material's `size`). `part` and `pivot` belong to something that moves, `pieces` to a dish that gets less.
- **Shapes** are knitted: `knit()` in `pack.py` writes nothing that can be guessed from what went before, only how far off the guess was, and `unknit()` in `53_pack.js` makes the same guesses. Whoever changes one has to change the other, to the last digit. The triangles come so that each shares a side with the one before if it can: `side` says which one (0: none), `third` which corner is new to it, `free` all three corners where nothing is shared, each as the distance from the next new number.
  - `again`: points at the same place share it. How many places back, 0 for a new one.
  - `dp`, `dq`: a new place, and where a point lies in the picture. The guess: together with the triangle on the other side of the edge it makes a parallelogram.
  - `dn`: which way a point looks (octahedral). The guess is the point beside it, or what the triangles around it say (`by & 1`). `by & 2`: half as fine, for what is dull.
  - `dt`: how dark a point is. `dl` and `dm`: piece of the light map and material. A whole triangle has the same, so only points that hang on to nothing yet say them.
- **Where a point lies in the light map** follows from its place. `dl` tells the piece it belongs to, `pt` has for each piece the axis along which it is seen, and its place and size in dots. The edge of a piece lies on the middle of its outermost dots, so pieces need no gap between them (`lay()` in `53_pack.js`).
- **Pictures.** Surfaces are AVIF (`shot()`), which keeps more of their grain in fewer bytes. The light and whatever is cut out are WebP. Encoded pictures are kept in a folder `pics` beside the library, because it takes a while.
- **Materials.** `color`, `rough`, `metal`, `coat`, `bump`, `size`, and one of `lib` (the pictures of a `mat_` pack), `own` (pictures in this pack) or neither (a plain color). `slot` is what a look may change, `tint` a color per copy. `glow` shines by itself, `glass` is clear, `liquid` a drink, `show` a picture the game draws, `cut` is cut out where its picture is, `two` is seen from both sides, `flat` takes only the relief of its picture. `sort` is `cloth`, `leaf` or `shade`.
- **Copies.** `copies` says which prop stands where, and either `lm`, its tile of the light map, or `cube`, the number of its light from six sides. With neither it takes the light of the air around it.
- **Light.** `light.sets` has `lamps`, `sky` and `sun` (`sun2` for the sunset, in homes). Each is a few points on every piece, how bright (`y`) and what color (`k`), and a picture `f` that says how each dot differs from what lies between them. `blend()` in `53_pack.js` puts them together. `grid` and `cubes` hold what a white surface gives off that looks along +x, -x, up, down, to the street and into the room. The points of `grid` lie as `light.grid` says, those of the lamps as `net` says.

## Where the things come from

Most of what stands in the rooms is built by the scripts in `props/`, `food/`, `garments/` and `homes/`. They write it into the library, each thing with a small picture of itself (`look.png`). The rest are models and photographed surfaces that others have given away: from [Poly Haven](https://polyhaven.com) (CC0), the [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html) (CC BY 4.0) and the Amazon Lumberyard Bistro (CC BY 4.0). The lettering on menus and signs uses open fonts (SIL Open Font License), packed by `fonts.py`. `sources.json` lists every one of them, with its author, its license and what was changed. Anything new from outside needs a line there, and a license that allows it.

The trees and hedges of the streets have one pack of their own, `pic_green.bin`: twigs that `props/leaves.py` puts together from photographed leaves, four barks, and one picture of what holds plants (iron grate, mulch, concrete, steel, clay, wood, coir). `LEAVES_OUT=<folder> python3 -I props/leaves.py [field ...]` draws the twigs (all, or only those named), `... leaves.py pack <file>` packs them. What is grown from them: `src/js/43_flora.js`.

When a thing in the library gets another shape, bake the rooms it stands in again. A new color or surface needs only `pack.py`.
