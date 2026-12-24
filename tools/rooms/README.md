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
- What has `o['shade'] = 1` (or `K.put(..., shade=1)`) is there for the light only. It throws its shadow and its color, but the game never sees it: a stand-in for what the game puts there itself.
- `m['back'] = '#90a6ab'` on a material names the color it throws back, where that should not be its own: a floor that lies half under things the game puts there would tint a whole room.

## A hall

`rooms/mall.py` is the hall of Bellevue Square: three levels, 290 meters from end to end. It is built, lit and packed like a room, with a few things of its own:

- Every line in it comes from `src/data/mall.json`: the floor plan, the fronts of the stores, the openings in the floors, how high each floor lies, steps, ramps, stairs, lifts, the roof. Change a number there and build again, and everything that hangs on it moves. The script itself holds no measure of the plan.
- Everything belongs to a cell, an arm of the hall and a level: `o['cell'] = 'N1.2'`. The game draws only the cells one can see from where the player stands. `K.arms` says which those are; the script finds out with rays, and that takes ten seconds. `NOARMS=1` leaves it out while you're working on something else.
- Where a store is, the hall is open. The stores are rooms of their own, and their fronts are data. For the light a board stands behind each opening (`o['shade'] = 1`: the light meets it, the game never sees it), so that nothing shines through a store into the next arm.
- `MALLSHADE=<folder>` puts simple shapes of the trees, seats and stands into the light as well, from `standins.json` and `spots.json` in that folder.
- Nordstrom and Macy's are the exception among the stores: their gates have to look their size from a hundred meters, so stone, arch and show windows are built here and lit with the hall. `"built": 1` in `src/data/mall_stores.jsonl` tells the game to leave them out of its own fronts. On level 2 a gate stands over the one of level 1, wherever the middle of its front is.
- `masts.at` in `mall.json` lists the lamps on masts in the railings of level 2. The hall leaves the gap in the glass and throws their light at the roof; the game puts up the mast itself.
- `o['px']` says how finely the light on a thing is kept, against that on the floor (`FINE` in the script). `o['one'] = 1` lights a floor of several kinds of stone in one piece.
- `bake.py mall --arms N1,C.2` works out the light of these arms only. The others keep what they have.

### What stands in the hall

Chairs, planters, trees, lamp posts, stands with the plan, kiosks, and what goes up before Christmas aren't part of the room. They're drawn all at once by `src/js/54_mallthings.js`, a thousand things in some fifteen calls, from one pack (`pic_mall.bin`) and one list (`src/data/mall_things.json`). `props/mall/` makes both, with Node and plain Python, no Blender:

- `shapes/` has the shapes, one line each, in meters (x right, y up, z to the front). `def('mall_bin', { foot, tall, sit, look, stand, queue, make })`: how much floor it takes, where people sit, stop or line up at it. `make(s)` draws it for the step `s.l`: 0 close by, 1 across the hall, 2 far off, where 150 triangles are enough.
- `node export.js <folder>` works out how much light gets into every corner (it remembers what hasn't changed), and `python3 -I pack.py <folder>` packs it.
- `node spots.js [folder]` puts everything in its place, says what stands in the way of a door, a stair, a ramp, a column (it reads them from the hall's pack) or of something else, and writes the list. The lamp posts stand where the plan says (`masts` in `mall.json`), for the railings have their gaps there. With a folder it also writes `standins.json` and `spots.json` for the light of the hall.
- `node view.js out.png -4,69,8,333,-13,90` draws a view of it in a few seconds: x, y, height of the eye, heading, tilt, angle of view. The things are placed by the game's own code; the hall around them is only sketched.
- What is `season: 1` shows from the Friday after Thanksgiving to January 6, by the clock of whoever plays (`MALL.fest`, which also opens Santa's workshop). `TEST.fest` turns it on or off.
- The small lamps in the fir are single points. On the closed roll that a garland is from afar they are part of its picture (`firroll`): the third number of its relief says where they shine. How bright they are goes by the hour (`SHINE` in `54_mallthings.js`).

After a change to the shapes, run `export.js`, `pack.py` and `spots.js`. The pack, the list and `54_mallthings.js` belong together.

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

### A store in a hall

A store that opens into a hall has no window to the street. `panes=[]` says so: then only the lamps are worked out. `bake.py` puts a faint panel into its opening by itself, which stands for the light of the hall: for each square meter of glass three tenths of what the store's own lamps give for each square meter of floor, at least 70 lumens and at most 140. (If the script sets such a lamp there, that one counts.) Without it whatever faces the hall from behind the glass is black. Its points in the air are a meter apart, which is enough for a store and makes its pack small (`air=(along, up)` says otherwise), and what it makes itself with `K.own` is lit about as finely as `--px` says, not finer. Goods by the hundred should have `lm: 0` in their `meta.json`: then they take light from six sides and no place in the light map.

`stores.py` gives a store its true shape out of the plan of the mall, and the parts that stores share: walls, shelves, desks, lamps. `larder.py` builds on it for whoever sells boxes, jars and bottles by the hundred. There a board is only a mark (`goods`). What lies on it stands in a line of `src/js/87_stocked_*.js` and is laid out by the page, so the pack stays small; while the light is worked out, a plain box takes its place. `bench.py` shows such a room with its goods.

### A hall

A hall has several floors, skylights and more than one way in. It says where it lies with `box=(x0, y0, x1, y1)`, has `front=False`, and is built in arms: `o['cell'] = 'N1.2'` on everything, none longer than 65 meters. Each arm is drawn by itself, so the game can leave out those nobody sees. Which ones are seen from where, `see()` in `rooms/mall.py` works out with rays, partly by chance. An arm that is missing there leaves a hole one sees the sky through, so after a change look at the list again: it should not have become shorter. `o['z0']` is how high the floor of a thing lies, `o['px']` how much finer its light is than that of the rest.

- A skylight is a pane that lies overhead: `dict(quad=[...])` with its four corners, or `dict(disc=[x, y, z, radius])`. It shines evenly, like milky glass. With `suns=[]` the sun never gets in, and one set of light is saved.
- Points in the air are worked out only where a floor is straight below them, `air=(2.2, 1.35)` meters apart.
- `bake.py <hall> --arms N1,C.2` lights only these arms, while the others stand round them. What was worked out is kept thing by thing, so it holds wherever the thing comes to lie in the light map. What has changed since gets the mean light of its arm until that arm is lit again; the bake says how much that is. `--later` stops there, without packing. `--keep` only packs, `--keep --look` takes the small pictures with all arms in them. So a hall is best lit in pieces of a few arms with `--later`, and packed once at the end.
- Where a floor or a wall goes on from one arm into the next, the light is evened out over three meters on both sides (`heal()`).
- The light map keeps a rectangle for every surface that hangs together. A floor shaped like an L wastes much of it, so make it of two.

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

In the page a pack stands as text, and its numbers are packed more tightly. `tools/build.py` does both when it builds (`tight`, `text118`), so nothing changes for the files here. There it begins with `RP02`, then `z`, then `u32` how many bytes come out, and the `z` bytes are packed the way LZMA does it. `take()` in `53_pack.js` reads either form.

In the JSON, `[type, at, n, per]` stands for a run of numbers: `n` things of `per` numbers each. They are written one component after the other, each number as the difference from the one before (types `d8` and `d16`: from a guess, see below), zigzag, and 16-bit ones as all low bytes followed by all high bytes. `run()` in `53_pack.js` reads them. `pics` lists the pictures, `need` the other packs this one can't do without.

- **Axes.** What is drawn is in the page's axes: x right, y up, z toward the street, which is (x, z, -y) of Blender's. Marks, solids, the front and the cameras keep the room's own: x right, y into the room, z up.
- **Halls** say where they lie (`box`), and what their script tells of the arms (`arms`). Every mesh and every copy says which arm it belongs to (`arm`).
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
- **Light.** `light.sets` has `lamps`, `sky` and `sun` (`sun2` for the sunset, in homes). Each is a few points on every piece, how bright (`y`) and what color (`k`), and a picture `f` that says how each dot differs from what lies between them. `blend()` in `53_pack.js` puts them together. `grid` and `cubes` hold what a white surface gives off that looks along +x, -x, up, down, to the street and into the room. The points of `grid` lie as `light.grid` says, those of the lamps as `net` says. In a hall most points of the net lie outside, so only the others are written, and `light.grid.on` says how many are missing and how many there, by turns (`wide()` fills in those beside them).

## Where the things come from

Most of what stands in the rooms is built by the scripts in `props/`, `food/`, `garments/` and `homes/`. They write it into the library, each thing with a small picture of itself (`look.png`). The rest are models and photographed surfaces that others have given away: from [Poly Haven](https://polyhaven.com) (CC0), the [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html) (CC BY 4.0) and the Amazon Lumberyard Bistro (CC BY 4.0). The lettering on menus and signs uses open fonts (SIL Open Font License), packed by `fonts.py`. `sources.json` lists every one of them, with its author, its license and what was changed. Anything new from outside needs a line there, and a license that allows it.

Goods for the stores of the mall (gifts, sweets, toys, shoe boxes, balls, things for salons and opticians) are shaped in JavaScript as well, in `props/goods.js`, on the same bench as the things of the hall. `node goods.js` says what each costs; `python props/goods.py [name ...]` makes them into things of the library.

The trees and hedges of the streets have one pack of their own, `pic_green.bin`: twigs that `props/leaves.py` puts together from photographed leaves, four barks, and one picture of what holds plants (iron grate, mulch, concrete, steel, clay, wood, coir). `LEAVES_OUT=<folder> python3 -I props/leaves.py [field ...]` draws the twigs (all, or only those named), `... leaves.py pack <file>` packs them. What is grown from them: `src/js/43_flora.js`.

The works of art in the streets (statues, fountains, murals, painted cabinets, mosaics, crosswalks) are made without Blender, by `props/art`: one small file for each work, plain Node and Python, a picture of it in seconds. How one is made: `props/art/HOWTO.md`. `ready.txt` there names the works that go into the game, `gone.json` the plain shapes of the map at whose place nothing stands any more. `node pack.js` puts all of them together: `src/data/art.json` (what stands where), `pic_art_<town>.bin` (the shapes), `pic_artpics_<town>.bin` (their pictures on one sheet), `pic_art.bin` (the relief of the materials), and who made them into `CREDITS.md`. `src/js/55_art.js` draws all works of a town in two calls. They are our own versions of works that belong to their artists: same place, size, subject and material, never a copy of the shapes or brush strokes.

When a thing in the library gets another shape, bake the rooms it stands in again. A new color or surface needs only `pack.py`.
