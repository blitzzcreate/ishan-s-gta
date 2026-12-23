# Market St, Kirkland: Drive Test

A three.js driving game that ships as a single `index.html`. The source is in `src/`, and a small Python script puts it together. There are no packages to install.

## Build

```bash
python3 tools/build.py
```

This writes `index.html` in the project root (about 7.5 MB, most of it map data). Don't edit that file by hand, because the next build overwrites it. Pass a path to write somewhere else: `python3 tools/build.py /tmp/test.html`.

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
- `73_gate`, `75_marks`, `78_effects`: gates, markers in the street, smoke, skid marks and debris.
- `85_showroom` is the garage; `86_circuit`, `86_circuit_stand` and `86_circuit_land` are the race circuit.

## Things to know before editing

- These aren't modules. The game files are joined into one script and share one scope, so there's no `import` or `export`, and two files can't both declare the same top-level name.
- Load order is set by the lists in `tools/build.py`, not by the numbers in the filenames. A new file has to be added to a list; the build stops if one is missing.
- The files in the `TOWN` list are wrapped in one function, `makeTownInner(D, TOWN_ID, world)`, that runs once per town. What they declare is private to that town. To use something from outside, add its name to `TOWN_EXPORTS` in `build.py`.
- Outside the town files, names like `TRAF` and `GATES` mean the town being played and change when the player goes through a gate. Don't keep a copy. If you need to react to the change, add a function to `TOWN_HOOKS`.
- The game runs in sloppy mode. There is a `'use strict'` in the output, but it isn't the first statement, so it does nothing. Moving it to the top would change how the code runs.
- x is mirrored on screen: +x is east, +z is north, units are meters. See the top of `10_core.js`.
- The `TEST.something` checks are debug switches read from `window.TEST`, which has to be set before the game script runs. Some comments mention `tools/run.sh`, which isn't in this project.
- For testing the look: `TEST.quality` (0 to 4) fixes the quality level, `TEST.bake` (0.25 or 0.5) makes smaller textures so the page loads faster, `TEST.plain` turns the picture effects off, and `TEST.eye` (`[x, y, z, lookX, lookY, lookZ, fov]`) puts the camera anywhere. With `TEST` set, the game doesn't adjust quality by itself.

### Changing how things look without changing how they play

- What a car can hit is separate from what it looks like: `OBST`, `BRK`, the building outlines and `CAR_SPEC`. New shapes that a car could reach need an entry there too, and restyling something shouldn't touch it.
- `RND` (used by `rr` and `pick`) is one shared stream of random numbers that also places solid things. One extra call moves everything placed after it. For anything that is only for show, start a new stream with `mulberry(seed)`, or use `hashStr`.
- Shapes are gathered into big batches, `PB` for solid parts and `QB` for textured rectangles, and drawn together. `56_wreck.js` lifts lamps and signs back out of them when they are knocked down, so keep the `markAt()` and `markOf()` calls around those.
- `SEE` and the other see-through batches are for glass, mesh and railings only; solid parts in them get drawn wrong. Thin wires go through `PB.wire`, which keeps them from flickering in the distance.
- Every material reads a shared set of values (`GU`: time, exposure, headlights and so on). One that has its own `onBeforeCompile` has to call `withGU(sh)` first.
