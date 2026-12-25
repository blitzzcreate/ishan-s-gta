# Market St, Kirkland: Drive Test

A driving game set in the real streets of Kirkland, Redmond and Bellevue, Washington. It runs in the browser, it's built with three.js, and the whole thing ships as one HTML file.

## Play

**[Play it in your browser](https://blitzzcreate.github.io/ishan-s-gta/)**

The page is about 60 MB, so give it a moment on a slow connection. You can also download `index.html` and open it. Either way you need WebGL and an internet connection, because three.js and the font come from the web. If it runs slowly, make sure graphics acceleration is on in your browser, or set Graphics to Fast on the home screen.

## What you can do

- **Drive** around town, by car or on foot. Some 250 restaurants, cafés, bars and clothes stores have a room behind the door, and so does Bellevue Square.
- **Grand Thief Auto VII** is the story: find your missing brother, across all three towns.
- **Race** the Cascade Skyway against five rivals or your own ghosts.
- **Cops vs Robbers** happens after dark. Hunt a getaway car, or be the one the police are after.
- **Garage** is where you change your car and your character.

## Controls

| Key | What it does |
| --- | --- |
| W A S D or arrows | Drive, or walk when you're on foot |
| Space | Handbrake |
| F | Get out of the car, or back in |
| Shift | Run (on foot) |
| Mouse | Drag to look around, wheel to zoom (on foot) |
| E | Find a place to go, or do what the prompt says |
| Tab | Full map |
| M | Map beside you while you drive |
| C | Camera |
| T | Time of day |
| B | Traffic |
| Z | Sound |
| Esc | Home screen |

A few more keys depend on the mode. Press H while driving for the full list.

Your progress is saved in the browser, so it stays on that computer. Reset game on the home screen clears it.

## Build it yourself

The source is in `src/`. You need Python 3 and nothing else:

```bash
python3 tools/build.py
```

That writes `index.html`, so don't edit that file by hand. The first build takes a minute or two, and later ones take seconds. To try the result, serve the folder and go to http://localhost:8000:

```bash
python3 -m http.server 8000
```

## Find your way around

- `src/js/`: the game, one file per part
- `src/css/` and `src/page.html`: the page around it
- `src/data/`: map data, rooms, people and surfaces
- `tools/`: the build, and the scripts that made the data

[CLAUDE.md](CLAUDE.md) explains how it all fits together. Read it before you change anything.

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the Open Database License. [CREDITS.md](CREDITS.md) lists everything else that came from outside, and the artists behind the works in the streets.

The places are real, but none of them has anything to do with this game.
