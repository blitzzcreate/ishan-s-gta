# Market St, Kirkland: Drive Test

A three.js driving game that ships as a single `index.html`. The source is in `src/`, and a small Python script puts it together. There are no packages to install.

## Build

```bash
python3 tools/build.py
```

This writes `index.html` in the project root (about 7 MB, most of it map data). Don't edit that file by hand, because the next build overwrites it. Pass a path to write somewhere else: `python3 tools/build.py /tmp/test.html`.

## Run

Open `index.html` in a browser, or serve the folder and go to http://localhost:8000:

```bash
python3 -m http.server 8000
```

It needs WebGL and an internet connection: three.js r128 comes from cdnjs and the Overpass font from Google Fonts. Without the font it falls back to system ones; without three.js it shows an error.

There is no watch mode and no test suite. After a change, build, reload, and check the browser console. Saved progress is in localStorage under `kirkland-drive-1`, so clear that (or use Reset game on the home screen) to start fresh.

## Layout

- `src/page.html`: the page and all its markup. The `{{...}}` marks are where the build puts everything else.
- `src/css/`: styles, joined in the order listed in `build.py`.
- `src/js/`: the game, one file per part (`60_car`, `70_traffic`, `86_city` and so on). Each opens with a comment saying what it does.
- `src/js/00_loaderror.js`: a script of its own that runs before three.js, so it can say when the game failed to start.
- `src/data/`: map data, one JSON file per town. They are huge single lines, so don't print them or read them whole.
- `src/vendor/sky.js`: the sky shader from the three.js examples.

## Things to know before editing

- These aren't modules. The game files are joined into one script and share one scope, so there's no `import` or `export`, and two files can't both declare the same top-level name.
- Load order is set by the lists in `tools/build.py`, not by the numbers in the filenames. A new file has to be added to a list; the build stops if one is missing.
- The files in the `TOWN` list are wrapped in one function, `makeTownInner(D, TOWN_ID, world)`, that runs once per town. What they declare is private to that town. To use something from outside, add its name to `TOWN_EXPORTS` in `build.py`.
- Outside the town files, names like `TRAF` and `GATES` mean the town being played and change when the player goes through a gate. Don't keep a copy. If you need to react to the change, add a function to `TOWN_HOOKS`.
- The game runs in sloppy mode. There is a `'use strict'` in the output, but it isn't the first statement, so it does nothing. Moving it to the top would change how the code runs.
- x is mirrored on screen: +x is east, +z is north, units are meters. See the top of `10_core.js`.
- The `TEST.something` checks are debug switches read from `window.TEST`, which has to be set before the game script runs. Some comments mention `tools/run.sh`, which isn't in this project.
