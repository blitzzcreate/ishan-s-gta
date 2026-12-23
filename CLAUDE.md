# Market St, Kirkland: Drive Test

A three.js driving game that ships as a single `index.html`. The source is in `src/`, and a small Python script puts it together. There are no packages to install.

## Build

```bash
python3 tools/build.py
```

This writes `index.html` in the project root (about 12 MB, most of it map data). Don't edit that file by hand, because the next build overwrites it. Pass a path to write somewhere else: `python3 tools/build.py /tmp/test.html`.

## Run

Open `index.html` in a browser, or serve the folder and go to http://localhost:8000:

```bash
python3 -m http.server 8000
```

It needs WebGL and an internet connection: three.js r128 comes from cdnjs and the Overpass font from Google Fonts. Without the font it falls back to system ones; without three.js it shows an error. Where there is only WebGL 1 it still runs, but without the picture effects (reflections, glow, soft shade and so on).

There is no watch mode and no test suite. After a change, build, reload, and check the browser console. Saved progress is in localStorage under `kirkland-drive-1`, so clear that (or use Reset game on the home screen) to start fresh. The picture quality the game settled on for this computer is kept separately, under `kirkland-drive-look`; clear it to have the game measure again.

## Layout

- `src/page.html`: the page and all its markup. The `{{...}}` marks are where the build puts everything else.
- `src/css/`: styles, joined in the order listed in `build.py`.
- `src/js/`: the game, one file per part (`60_car`, `70_traffic`, `86_city` and so on). Each opens with a comment saying what it does.
- `src/js/00_loaderror.js`: a script of its own that runs before three.js, so it can say when the game failed to start.
- `src/data/`: map data, one JSON file per town. They are huge single lines, so don't print them or read them whole. The rest is for people: their body (`human.bin`), their skin (`skin_*.webp`), and photographs of them (`shot_*`).
- `tools/people/`: the scripts that made the body and the skin, with a README. The build doesn't need them.

## Where the look comes from

Apart from the people, there are no image or model files. Every other shape, texture and sky is made by code while the page loads.

- `12_render`: how a picture is drawn: the light, the effects after it, and the film curve. `POST` holds five quality levels, `PACE` picks one to suit the computer and changes it while playing, and `AHEAD` gets shaders ready behind the loading screen.
- `14_surfaces`, `16_decals`, `18_solid`: ground textures, road markings and covers, and the one material for solid things (`KIND` says what each part is made of).
- `20_environment`, `24_light`: sky, sun and weather for day, sunset and night, and the map of street light and shade over the town. To make a time of day brighter, warmer or hazier, change its line in `TODS` (the race has its own, `RACETODS`).
- `40_buildings`, `42_facade`, `26_trim`, `51_roofs`: walls, windows with rooms behind them, cornices and awnings, canopies and walkways.
- `43_flora`, `32_meadow`, `34_outskirts`: trees, grass and flower beds, and the land beyond the map.
- `44_carbody` to `48_carfleet`: car bodies, parts and paint, police cars, extras, and how traffic is drawn.
- `49_furniture`, `51_train`, `86_heli`: street furniture and boats, the train, the helicopter. People have a section of their own below.
- `75_marks`, `78_effects`: markers in the street, smoke, skid marks and debris.
- `85_showroom` is the garage; `86_circuit`, `86_circuit_stand` and `86_circuit_land` are the race circuit.

## People

Everybody is built on one real human body: the player's character, the people in the streets, and those in cars and trains. The body and its skin come from MakeHuman, which is free for any use (CC0). Hair, clothes, eyes and movement are code.

What somebody looks like is a flat list of values: how tall, which nose, which jacket in what color. For the player it's `STORE.d.me`. The files below add to that list (`AVATAR.field`, `AVATAR.item`, `AVATAR.part`), and the Character screen in the garage is made from it. So a new slider or a new jacket shows up there by itself.

The body:

- `49_human` (`HUMAN`): the body as a mesh, the axes it can be changed along (`HUMAN.AXES`), and how it hangs on the joints.
- `49_avatar` (`AVATAR`): what a character is, the kit its pieces are made with (`K`), and the figure (`AVATAR.Figure`). The graphics card bends it. The 48 numbers of a pose are listed above `BEND`.
- `49_avatar_flesh`: puts in the skin that shows (`K.flesh`), and cuts clothes out of the body's own surface (`K.wrap`, `K.hem`). The trunk itself is never drawn. It's a tailor's dummy.
- `49_avatar_body`, `49_avatar_move`: the scales of the body, and how it stands, walks, runs, sits and gestures. A foot on the ground stays where it is and the leg follows, so nothing slides at any speed.

Head and hair:

- `49_avatar_skin`, `49_avatar_face`: the skin of each face is painted when it's needed. The fine grain comes from the skin pictures in `src/data/`. Color, freckles, lips and make-up are worked out for any skin. The second file has the scales of the face, the eyes, the faces to start from, and `AVATAR.randomFace`.
- `49_avatar_hair` (`HAIR`), `49_avatar_styles`, `49_avatar_brows`, `49_avatar_head`: hair is made of thin ribbons with single hairs drawn on them. A new hairstyle is a line in the second file. The last one has hats, glasses and earrings.

Clothes:

- `49_avatar_cloth` (`CLOTH`), `49_avatar_wear` (`TAILOR`): what cloth looks like, and how a garment is cut, hung and sewn.
- `49_avatar_tops`, `49_avatar_coats`, `49_avatar_legs`, `49_avatar_shoes`, `49_avatar_extras`, `49_avatar_looks`: the pieces, and whole outfits. A new top is mostly a line of numbers.

Everybody else:

- `49_people`, `49_people_cast` (`PEOPLE`), `49_people_draw` (`PDRAW`): the people in the streets. The first says what they wear and how they move, the second who they are, the third draws them. They are put together from pieces of the same wardrobe, each in five levels of detail, with everybody's own colors and shape. To let strangers wear a new garment, name it in `outfit` or `coat` in `who()`.
- `49_people_atelier` (`ATELIER`): those pieces are made in a worker (two of them from four cores up) while the towns are being built. It runs the page's own text from `const HUMAN` to `const ATELIER`, so these files have to stay together in the build list and may not touch the page as they are read. If they need another helper from outside, hand it over in `open()`. Otherwise the worker fails, the page makes everything itself, and loading takes several seconds longer. On a test page the console says so (`tailor: ...`).
- `61_driver` (`DRIVER`), `49_avatar_work`: who sits at the wheel, and what the game puts on somebody that the garage doesn't offer, such as the racing helmet.
- `86_portrait` (`PORTRAIT`), `86_rooms` (`INDOORS`): photographs of people. The first takes those for the talks and the phone, the second those for the rooms behind the windows and for the train at the platform.
- `86_closet` (`CLOSET`): the Character screen.

When you change people:

- Skin and clothes have to hang on the joints in the same way, or one comes through the other. Take the weights from the points that `K.wrap` gives back.
- Pieces are kept from one dressing to the next. The kit notes which values a piece reads, so a piece may depend on nothing else. What you keep yourself with `K.keep(key, f)` needs everything it depends on in its key.
- Lengths in these files are the figure's own: 1.7575 m tall, soles at 0. How tall somebody is comes in at the very end.
- When somebody changes something, everyone in `AVATAR.hooks` is told, many times a second while a scale is dragged. A hook should only take note of it.
- The photographs look the same for everybody, so they come with the page instead of being taken at every start. Take them again when clothes, hair, faces or the people of the story have changed. Open the page with `window.TEST = { bake: 1, skin: 1, quality: 4, town: 'redmond' }`, wait until it is up, run this in the console, put the three files it saves into `src/data/`, and build:

  ```js
  const save = (n, u) => { const a = document.createElement('a'); a.download = n; a.href = u; a.click(); };
  save('shot_rooms.webp', await INDOORS.shoot());
  const [faces, who] = PORTRAIT.row();
  save('shot_faces.webp', faces);
  save('shot_faces.txt', URL.createObjectURL(new Blob([who + '\n'])));
  ```
- On a test page, `TEST.skin` paints skins in full (it does them at half size), `TEST.plainfolk` draws the simple people that browsers without WebGL 2 get, and `TEST.notailor` leaves the worker out.

## On foot

The player can get out of the car with F and walk, in free driving and in the story. `86_foot` (`FOOT`) does that, and `AFOOT` says whether they are out.

- `P` is then where the player stands, so the traffic, the police, the maps and the camera follow without knowing the difference. The car (`hero`) stays where it was left. Change it only with `setRide` or `heroDress`.
- Floors above the street, such as stairs and platforms, are told with `FOOT.floor`, and what can't be walked through with `FOOT.wall`. Something to do close by goes through `FOOT.offer`, which shows it and does it on its key.
- Another game that needs the player in the car calls `FOOT.end()` first. Whatever takes the player to another town while the car stays behind has to ask `FOOT.stays()`.
- How drivers treat somebody on foot is in `70_traffic`: `giveWay` and `goRound`. `TEST.nogate` leaves that out.
- `52_railway` builds the stations as places to walk through (`RAIL.foot`). Anything you add there that a person could bump into needs a `block(...)` or `wall(...)` beside its shape. `88_platform` (`PLATFORM`) brings them to life: when the next train comes, what the boards say, who gets on and off.

## Between the towns

There are three towns: Kirkland, Redmond and Bellevue. Each one is a world of its own, with its own map data, its own coordinates and its own group in the scene, and only one is in play at a time. Two roads and a train join them. Nothing loads on the way, because all three are built behind the loading screen.

The roads:

- `15_links` (`LINKS`): the two roads as lines, with their width, height, lanes, speed limits and names. `hill` goes over the hill from Kirkland to Redmond (Central Way, NE 85th St, Redmond Way), `sr520` from Redmond to Bellevue. A place on a road is `s`, the meters along it, and `d`, the meters to the right of its middle. To the car, the traffic and the police a road is one more street of the town.
- `88_roads` (`WAYS`): what happens out there. Near the middle of a road (`swap` in `15_links`) the town behind is exchanged for the one ahead, and everything on the road moves over with it: the car, the camera, the traffic, the police. It also closes roads, with barriers until the story opens the next town, or with a truck behind the player.
- `88_roadside` (`ROADSIDE`): each road has a group that belongs to neither town. Other files add to it with `ROADSIDE.part(id, k => ...)`.
- `88_roadkit` (`ROADKIT`), `88_roadway`: what roads are made with (paint, walls, rails, lamps, signs, passing cars), and the two roads built with it.
- `88_side_hill`, `88_side_sr520`, `88_side_405`: the scenery along them. The last one is Interstate 405 at Bellevue.
- `29_ends`, `88_ends`: where a road meets the streets. The first is the ground there, built with the town. The second is what stands on it, and the road-works of a closed road.

Nobody may see the exchange. On the hill road neither town is in sight at that point: the crest, the firs and the freeway bridge hide them. On SR 520 the towers of Bellevue are in sight, so `88_skyline` draws the other town from afar along that stretch. (It also leaves out what the woods and banks hide anyway, on both roads.) If you thin out the woods or lower a bank, drive through and look back as well.

The train:

- `88_ride` (`LRT`): the 2 Line between Redmond and Bellevue. By car, stop at the blue sign by a station and press E; the car comes along. On foot, go up to the platform and get on the train there. The ride takes a bit over half a minute and can be skipped, and the towns are exchanged inside a covered stretch. All of it is worked out from the seconds since it began, so on a test page `LRT.to(12, 'redmond')` holds it at second 12.
- `88_cabin` (`CABIN`), `88_ride_land` (`COUNTRY`): the inside of the car, and the country between the stations.
- `52_railway` (`RAIL`), `51_train`: the tracks and stations in the towns, and the trains on them.

What ties it together:

- `74_towns` builds the towns and switches between them. `89_ready` (`READY`) is the loading screen: it builds everything a piece at a time and then draws it all once, so that nothing goes to the graphics card for the first time while someone is driving.
- `76_nav` finds the way, through another town or by train if need be, and `88_roadmap` draws the roads and stations on the maps.

When you add something out there:

- Scenery is only for show. Nothing in it is solid. What stops a car on a road is told in `15_links` (`edge` for its sides, `mid` for what stands in the middle).
- A town keeps off the land of the roads. `LINKS.kept(town, x, z)` says whether a spot belongs to one. In town files ask `TAKEN(x, z)`, for anything placed by a rule: trees, parked cars, people.
- A sign goes on a post with `ROADKIT.post`, at the back of the sidewalk or shoulder, 0.6 m beyond where a car is stopped (`L.er(s)`, `L.el(s)`). On the hill road add its place to `SIGNS` in `88_side_hill` too, so that no tree hides it. All signs share one sheet of lettering, and the console says when that is full.
- A pattern that depends on where things are in the scene jumps at the exchange. `surfMat` hangs it on the group instead; a material of your own has to do the same.

The gates that used to join the towns are gone, and so are `73_gate`, `19_tunnel` and `88_warp`. Only saved games still use the word, for a road that is open (`flags.gate_redmond`) and for one that is to be shut (`ph.gate`), so leave those names alone.

## Things to know before editing

- These aren't modules. The game files are joined into one script and share one scope, so there's no `import` or `export`, and two files can't both declare the same top-level name.
- Load order is set by the lists in `tools/build.py`, not by the numbers in the filenames. A new file has to be added to a list; the build stops if one is missing.
- The files in the `TOWN` list are wrapped in one function, `makeTownInner(D, TOWN_ID, world)`, that runs once per town. What they declare is private to that town. To use something from outside, add its name to `TOWN_EXPORTS` in `build.py`.
- `makeTownInner` is a generator, so that a town can be built in pieces while the loading screen stays alive. The build puts a `yield` between the files, and long files have more of their own. A loop that takes a while should have `if (long()) yield;` in it. That works at the top level of a file and in plain blocks and loops, but not inside a function. A town that throws is left out and the roads to it stay closed, so check the console.
- The first town is built while the page loads, before the files in the `GAME` list have run. Until it stands, a town file can't use anything from those.
- Outside the town files, names like `TRAF` and `OGRID` mean the town being played and change when the player goes to another one. Don't keep a copy. If you need to react to the change, add a function to `TOWN_HOOKS`. It gets the new town, the old one and `over`. With `over` the car is on the road between the two: everything has moved by `over.dx` and `over.dz`, and whatever is under way goes on. Without it the player was put down somewhere new, by the train, the story or the R key.
- The game runs in sloppy mode. There is a `'use strict'` in the output, but it isn't the first statement, so it does nothing. Moving it to the top would change how the code runs.
- x is mirrored on screen: +x is east, +z is north, units are meters. See the top of `10_core.js`.
- The `TEST.something` checks are debug switches read from `window.TEST`, which has to be set before the game script runs. Some comments mention `tools/run.sh`, which isn't in this project.
- A page with `TEST` set builds only the town it starts in (`TEST.town`) and the next one when the car gets there. `TEST.warm` makes it build everything, as a player's page does, and `TEST.nogate` leaves the roads between the towns out.
- For testing the look: `TEST.quality` (0 to 4) fixes the quality level, `TEST.bake` (0.25 or 0.5) makes smaller textures so the page loads faster, `TEST.plain` turns the picture effects off, and `TEST.eye` (`[x, y, z, lookX, lookY, lookZ, fov]`) puts the camera anywhere. With `TEST` set, the game doesn't adjust quality by itself.

### Changing how things look without changing how they play

- What a car can hit is separate from what it looks like: `OBST`, `BRK`, the building outlines and `CAR_SPEC`. New shapes that a car could reach need an entry there too, and restyling something shouldn't touch it.
- `RND` (used by `rr` and `pick`) is one shared stream of random numbers that also places solid things. One extra call moves everything placed after it. For anything that is only for show, start a new stream with `mulberry(seed)`, or use `hashStr`.
- Shapes are gathered into big batches, `PB` for solid parts and `QB` for textured rectangles, and drawn together. `56_wreck.js` lifts lamps and signs back out of them when they are knocked down, so keep the `markAt()` and `markOf()` calls around those.
- `SEE` and the other see-through batches are for glass, mesh and railings only; solid parts in them get drawn wrong. Thin wires go through `PB.wire`, which keeps them from flickering in the distance.
- Every material reads a shared set of values (`GU`: time, exposure, headlights and so on). One that has its own `onBeforeCompile` has to call `withGU(sh)` first.
