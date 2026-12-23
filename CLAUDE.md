# Market St, Kirkland: Drive Test

A three.js driving game that ships as a single `index.html`. The source is in `src/`, and a small Python script puts it together. There are no packages to install.

## Build

```bash
python3 tools/build.py
```

This writes `index.html` in the project root (about 8 MB, most of it map data). Don't edit that file by hand, because the next build overwrites it. Pass a path to write somewhere else: `python3 tools/build.py /tmp/test.html`.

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
- `src/data/`: map data, one JSON file per town. They are huge single lines, so don't print them or read them whole.

## Where the look comes from

There are no image or model files. Every shape, texture and sky is made by code while the page loads.

- `12_render`: how a picture is drawn: the light, the effects after it, and the film curve. `POST` holds five quality levels, `PACE` picks one to suit the computer and changes it while playing, and `AHEAD` gets shaders ready behind the loading screen.
- `14_surfaces`, `16_decals`, `18_solid`: ground textures, road markings and covers, and the one material for solid things (`KIND` says what each part is made of).
- `20_environment`, `24_light`: sky, sun and weather for day, sunset and night, and the map of street light and shade over the town. To make a time of day brighter, warmer or hazier, change its line in `TODS` (the race has its own, `RACETODS`).
- `40_buildings`, `42_facade`, `26_trim`, `51_roofs`: walls, windows with rooms behind them, cornices and awnings, canopies and walkways.
- `43_flora`, `32_meadow`, `34_outskirts`: trees, grass and flower beds, and the land beyond the map.
- `44_carbody` to `48_carfleet`: car bodies, parts and paint, police cars, extras, and how traffic is drawn.
- `49_people`, `49_furniture`, `51_train`, `86_heli`: people, street furniture and boats, the train, the helicopter.
- `75_marks`, `78_effects`: markers in the street, smoke, skid marks and debris.
- `85_showroom` is the garage; `86_circuit`, `86_circuit_stand` and `86_circuit_land` are the race circuit.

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

- `88_ride` (`LRT`): the 2 Line between Redmond and Bellevue. Stop at the blue sign by a station and press E. The ride takes a bit over half a minute and can be skipped, and the towns are exchanged inside a covered stretch. All of it is worked out from the seconds since it began, so on a test page `LRT.to(12, 'redmond')` holds it at second 12.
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
