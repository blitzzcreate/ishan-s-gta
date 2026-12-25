# Market St, Kirkland: Drive Test

A three.js driving game that ships as a single `index.html`. The source is in `src/`, and a small Python script puts it together. There are no packages to install.

## Build

```bash
python3 tools/build.py
```

This writes `index.html` in the project root (about 60 MB: the rooms one can walk into, map data and the game itself). Don't edit that file by hand, because the next build overwrites it. Pass a path to write somewhere else: `python3 tools/build.py /tmp/test.html`. The first build on a computer takes a minute or two. After that it keeps what it has packed in `~/.cache/town-page` and is through in seconds.

## Run

Open `index.html` in a browser, or serve the folder and go to http://localhost:8000:

```bash
python3 -m http.server 8000
```

It needs WebGL and an internet connection: three.js r128 comes from cdnjs and the Overpass font from Google Fonts. Without the font it falls back to system ones; without three.js it shows an error. Where there is only WebGL 1 it still runs, but without the picture effects (reflections, glow, soft shade and so on).

There is no watch mode and no test suite. After a change, build, reload, and check the browser console. Saved progress is in localStorage under `kirkland-drive-1`, so clear that (or use Reset game on the home screen) to start fresh. The picture quality the game settled on for this computer is kept separately, under `kirkland-drive-picture`; clear it to have the game measure again.

## Layout

- `src/page.html`: the page and all its markup. The `{{...}}` marks are where the build puts everything else.
- `src/css/`: styles, joined in the order listed in `build.py`.
- `src/js/`: the game, one file per part (`60_car`, `70_traffic`, `86_city` and so on). Each opens with a comment saying what it does.
- `src/js/00_loaderror.js`: a script of its own that runs before three.js, so it can say when the game failed to start.
- `src/data/`: map data, one JSON file per town. They are huge single lines, so don't print them or read them whole. The build writes them a sixth as long (`tools/townpack.py`), and `11_unpack` reads each when it's first asked for. If you change one side, change the other. The rest is for people: their body (`human.bin`), their skin (`skin_*.webp`), and photographs of them (`shot_*`).
- `src/data/rooms/`: rooms, what stands in them, and surfaces, packed. Don't edit these files, make them again.
- `tools/people/`, `tools/rooms/`, `tools/walls/`: the scripts that made all of that. The first two have a README. The build doesn't need them.
- `CREDITS.md`: who made what we didn't. Anything new from outside needs a line in `tools/rooms/sources.json`, and a license that allows it.

## Where the look comes from

Roads, cars, sky, water and street furniture are made by code while the page loads. People, leaves, outside walls and everything indoors start from models and photographs that come with the page.

- `12_render`: how a picture is drawn: the light, the effects after it, and the film curve. `POST` holds five quality levels. `PACE` goes through a row of steps (a level, and how fine the picture is), picks one to suit the computer, and changes it while playing, down and up again. The Graphics button on the home screen and in the help sets it to auto, best or fast, and the help says what is being drawn. `PACE.state()` in the console tells more, and `AHEAD` gets shaders ready behind the loading screen.
- `14_surfaces`, `16_decals`, `18_solid`: ground textures, road markings and covers, and the one material for solid things (`KIND` says what each part is made of).
- `20_environment`, `24_light`: sky, sun and weather for day, sunset and night, and the map of street light and shade over the town. To make a time of day brighter, warmer or hazier, change its line in `TODS` (the race has its own, `RACETODS`).
- `40_buildings`, `42_facade`, `26_trim`, `51_roofs`: walls, windows with rooms behind them, cornices, canopies and walkways. Buildings and shop fronts have a section of their own below.
- `43_flora`, `32_meadow`, `34_outskirts`: trees, grass and flower beds, and the land beyond the map. Leaves are photographs (`pic_green.bin`), set on twigs by `tools/rooms/props/leaves.py`.
- `21_around` (`AROUND`): the street as shiny things see it, a cube picture around the player, renewed one side at a time.
- `44_carbody` to `48_carfleet`: car bodies, parts and paint, police cars, extras, and how traffic is drawn.
- `49_furniture`, `51_train`, `86_heli`: street furniture and boats, the train, the helicopter. People have a section of their own below.
- `75_marks`, `78_effects`: markers in the street, smoke, skid marks and debris.
- `85_showroom` is the garage; `86_circuit`, `86_circuit_stand` and `86_circuit_land` are the race circuit.

## Buildings and shop fronts

The buildings are the real ones. What each of them looks like was read off street photographs, which aren't part of the project.

- `36_houses` (`HOUSES`): each building by its number on the map: materials, colors, floors, height, windows, cornice, roof. `40_buildings` builds by it. One that isn't listed gets something that suits its style. `tools/walls/houses.py` made the file, but you can just as well correct a line by hand.
- `37_likeness` (`LIKENESS`): one entry for nearly every restaurant, café, bar and clothes store: its front (frames, panes, door, awning, wall, sign), its room, what it serves and what that costs. Anything may be missing; the place then gets something that suits its cuisine and its name. To change a place, change its entry. A name that several towns have is looked up as `town/Name` first.
- `37_signs` (`SIGNS`): what each sign says and how it is made. `87_inside_sign` (`SIGNWORK`) builds it when somebody is within 40 m, in letters with depth, as a box, in neon. Farther away it is flat writing.
- `17_walls` (`WALL`), `13_skins` (`SKINS`): photographed brick, stucco, stone, wood and metal, laid in their true size. They are nearly gray, because the color is the wall's own. They are fetched once the game has begun; until then walls are drawn plainly.
- `38_frontkit` (`FRONTKIT`), `41_fronts` (`FRONTS`): what shop fronts are made of, and the fronts themselves. `plan` decides before the walls are built how wide each front is and what goes where, and notes it on the opening (`o.span`, `o.awn`, `o.field` and so on). Walls, signs and the sidewalk read it there, so none of them has to guess. The shapes are made when somebody comes near, a few milliseconds a picture. All fronts of three towns at once would cost 1.5 s of loading, so keep it that way.
- `NAMELESS` in `40_buildings`: the fronts of shops, banks and offices nobody can go into. `fittings` in `26_trim`: rain pipes, vents, lamps and whatever else a wall has on it.
- `49_sidewalk` (`SIDEWALK`): tables, umbrellas, pots and boards before a place. What finds no room beside the door and the line people walk on is left out.

Keep to what anybody can see from the sidewalk or on a public menu: names, colors, materials, dishes, prices. No emblems, and no copies of artwork or photographs. Signs are set in the free lettering that comes nearest.

## Going inside

On foot, some 250 restaurants, cafés, bars and clothes stores along the streets can be walked into, and so can the four homes of the story. The mall in Bellevue has a section of its own below. Behind the glass is a real room, with the street outside its windows. Nothing of it is made while the game loads.

The rooms were built and lit in Blender by the scripts in `tools/rooms/` and packed into `src/data/rooms/`: `room_` is a room, `prop_` a thing, `mat_` a surface. The README there says how to change one, and the build puts the packs at the end of the page as text.

How a room gets into the street:

- `37_places` (`PLACES`): which place has which room, and where in its wall the front goes. The few places that find no spot for a front stay pictures. To give a place another room, change its entry in `37_likeness`, or `NAMED` and `CLOTHES` here.
- `40_buildings` leaves the wall out there (`OPENINGS`, one list for each town). From afar a flat pane hangs in the gap, with photographs of our own rooms on it (`shot_windows.webp`). When a shared room has changed, take them again: `tools/rooms/windows.js`, then `windows.py`.
- `87_inside` (`INSIDE`): fetches a room when the player comes within 38 m on foot, and lets it go again. A second and a third one stand at the same time only if they are within 20 m. For a car there is one room, and only while it stands or crawls; whoever drives past sees the photographs in the panes. `INSIDE.at` is the place the player is in. Other files take part through `INSIDE.on('open' | 'enter' | 'leave' | 'close', f)`.
- `87_inside_front` (`SHOPFRONT`): what a front has only close by: glass that mirrors the street, stickers, the door that opens. It has to match the still front of `41_fronts` to the millimeter, or the door jumps when somebody walks up to it.
- `86_foot` keeps the walls and furniture of a room as a `FOOT.site`.
- A room lies in the scene, not in the town's group, because that is mirrored and a room isn't. `place.toWorld` and `place.toRoom` go from one to the other.
- `room_x_<name>` is a room made after photographs of one real place, with a size, windows and a door of its own. `tools/build.py` reads those out of the pack, because the walls are cut before the packs are there. Most bring their whole outside as well (`room_x_<name>_front`): `37_twins` says which stretches of wall give way to it, `87_twin` puts it there.

How it is drawn:

- `53_pack` (`PACKS`) takes the packs apart in a worker. Without WebGL 2 there are no rooms. `run`, `lay`, `unknit` and `blend` are one half of a pair, the other is in `pack.py` and `bake.py`. If you change one side, change the other and pack everything again.
- `53_interior` (`INTERIOR`): the light of a room was worked out beforehand in three parts, its lamps, the sky and the sun. They are mixed when the hour changes (`relight`), not in every picture. Direct sun through the panes is worked out for each dot. `HOURS` says how bright the lamps are at which hour.
- People and anything else of a standard material take the room's light by themselves while they are in it. That is done in the shared shader chunks of `12_render`, so every such material has to call `withGU`.
- All surfaces of all rooms share one shader (`FRAG`), and what differs is in uniforms. Don't add anything that makes a second version of it, because each version has to be made while somebody walks up to a door.
- A pack outlives the rooms that are built from it: a table on the sidewalk or the front of a copied house can keep it. So never store a function or an object of a built room with a pack, or that room stays in memory for good, about 30 MB each time somebody goes in.
- `53_interior_art`, `53_interior_prints`: the pictures on the walls, painted by code. `53_interior_goods`: sheets of many small pictures (covers of books, boxes, screens, cartons, headings) for what stands on shelves. A sheet costs nothing in the pack; `tools/rooms/printed.py` has the same table of what is where on it, change both together.
- To see one room by itself, run `python3 tools/rooms/bench.py cafe out.html`, open the page, and try `BENCH.cam('a')`, `BENCH.look(1)` or `setTOD('night')` in the console.

What goes on in there:

- `87_guests` (`GUESTS`), `87_manners` (`MANNERS`): who is there and what they do, and how somebody sits, eats, drinks and carries. Guests and the player share the same poses. `GUESTS.staff(role)` hands over somebody who can be sent. `87_outdoors` (`OUTDOORS`) has the people before the places.
- `87_kitchens` (`KITCHEN`): what every place has to eat. A new dish is a line in `CARDS`. `87_print` (`PRINT`) and `87_menucard` (`MENUCARD`) draw menus, boards and the check.
- `87_seated` (`SEATED`), `87_dine` (`DINE`): sitting down, ordering, eating and paying, at a table or a counter. `87_roomtone` (`ROOMTONE`): the sound of a room, all of it made by code.
- `87_wares` (`WARES`): the clothes stores, with racks, a fitting room and a till. `GOODS` lists the pieces. What was bought is kept in `STORE.d.wares`. An item of the wardrobe with `shop: true` can be worn only after that, so never put that mark on something people can wear already.
- `87_dwell` (`DWELL`): the four homes. `HOMES` says where they are, and the marks in a room's script say what can be done there.

On a test page, `TEST.room = 'cafe'` puts that room behind every door, and `TEST.noinside` leaves the rooms out.

## Bellevue Square

The mall has an inside: three levels around a center court, with some 160 stores where they stand in life, most of them with a room of their own. All of that was read off the map every visitor gets and off photographs, which aren't part of the project. From a car nothing of the inside is there. It comes when somebody on foot is within 45 m of an entrance.

What it's built from:

- `src/data/mall.json` is the plan, in the hall's own meters: x to the right, y along the long walk toward Nordstrom, z up, all from the middle of the center court. The floors go up and down a little (`floors`, `steps`, `ramps`). `mall_stores.jsonl` says what each store's front looks like, one store a line, and `mall_things.json` what stands in the hall. The build takes as much of the three as the game needs. Without `room_mall.bin` it leaves the inside out, and the house is an ordinary one.
- `37_mall` (`MALL`): everything that follows from the plan without drawing: how high the floor is, the entrances, the fronts, the stores and the way from anywhere to anywhere. `MALL.toTown` and `MALL.toHall` go from the hall's meters to the town's and back.
- `87_mall` (`HALL`): what moves: doors that slide open, escalators that carry, elevators. The hall is a room like any other (`room_mall`), only larger, and the stores are places like those in the streets, so `INSIDE` treats both alike.
- `36_square` (`BELSQ`), `40_square` (`SQUARE`): the mall from outside, with its garages and bridges. The first is a table, one line for each wall. The outline and what a car can hit are still the map's.

What one sees in there:

- `38_mallfront` (`MALLKIT`) builds the fronts from the parts of `38_frontkit`, `38_mallsigns` writes the names, `38_mallguide` draws the maps on the stands. To change how a store looks from outside, change its line in `mall_stores.jsonl`. What only one store has before its front stands in `38_mallmore`, by the name its line gives (`more`).
- `54_mallthings` (`MALLTHINGS`): chairs, trees, planters, lamps, kiosks. To move something, change `tools/rooms/props/mall/spots.js` and run it. `87_mallfolk` (`MALLFOLK`): the people. There are only as many as can be seen from where the player is.
- From the Friday after Thanksgiving to January 6 the mall is decorated, going by the date on the player's computer (`MALLTHINGS.fest`; `TEST.fest` on a test page).
- The hall is cut into arms (`N1`, `C`, `W` and so on), and only what one can see from the arm one stands in is drawn. Whatever you add to the hall should say its arm, or ask `INTERIOR.sees(arm)`.

The stores:

- A store gets the room `room_m_<id>`, with the id from the plan. When such a pack is there it's found by itself, door and all. A store without one gets a shared room that suits it, or stays shut.
- These rooms are made in `tools/rooms/rooms/m_<id>.py`. What they share is in `stores.py`, `beauty.py`, `salons.py`, `cases.py`, `larder.py`, `counters.py` and `garments/store.py`. They have no daylight, so they need one set of light instead of three.
- Clothes, shoes, books and most small things aren't in the pack. The room only says where the shelves and rails are, and `87_stocked` fills them when the room opens. What a store sells is a few lines in `87_stocked_wear` or `87_stocked_home`.
- Only one room is there in full at a time. One or two more stand as they look through the glass, and behind all other fronts hang pictures the game has taken itself (`INTERIOR.photograph`). Keep it that way: a full room costs as much to draw as the rest of the hall.
- A room and the hall around it each have their own light. Anything of a standard material takes the light of the one it stands in (`INTERIOR.volume(room, hall)`).

`TEST.nogate` and `TEST.noinside` leave the inside out.

## The art in the streets

Works of art stand where they stand in life: bronzes, steel, glass, fountains, murals, painted cabinets, crosswalks, the panels at the stations. Most of them belong to living artists, and the game is public. So ours have the same spot, size, kind, subject, material and colors, but the pose, the composition and every shape are our own. The test: lay ours over a photograph of the original, from the side everybody knows. If the outlines fall on each other, or the parts follow each other one by one, it's too close and stays out. A mirrored copy is a copy too. Plain things such as clocks, plinths and buildings may look like the real ones. There are no signatures, no emblems and no faces of real people. `CREDITS.md` names every work and its artist. Keep to that when you add one, unless the artist allows a copy.

- `tools/rooms/props/art` makes them, in Node and Python, without Blender. Start with `HOWTO.md` there. Each work is one file in `works/<town>/`, and a second one paints its picture if it has one. `pack.js` puts a town together: it writes `src/data/art.json`, the packs `pic_art*` and the list in `CREDITS.md`, so don't edit those by hand.
- `55_art` (`ART`) draws them, all of a town in one call and what is glass in a second one. Each work has three versions, for close by, across the street and far off. From a car one mostly sees the second, so look at that one too. Without its packs a town keeps the plain shapes of the map.
- A work can take the place of a plain shape of the map (`was`), and what a car runs into moves along with it. New obstacles are `soft`: the player's car hits them, traffic doesn't know them and drives as before. People walk around what a work lists in `round`.
- `40_halls` (`HALLS`): halls behind glass that one only looks into, such as the lobby on Bellevue Way with the chandelier.
- `TEST.noart` leaves the art out.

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
- Without WebGL 2 there are no rooms, and parts of `INTERIOR`, `GUESTS` and `HALL` are missing. A file that uses them at its top level has to ask first, or the whole script stops there and the game doesn't start.
- three.js tells only its lit materials and `ShaderMaterial` where the camera is. If you add a shader that uses `cameraPosition` to a `MeshBasicMaterial` or a `PointsMaterial`, hand it over yourself (`EYE` in `38_mallinside.js`). Otherwise it is drawn for an eye in the middle of the world.
- The `TEST.something` checks are debug switches read from `window.TEST`, which has to be set before the game script runs. Some comments mention `tools/run.sh`, which isn't in this project.
- A page with `TEST` set builds only the town it starts in (`TEST.town`) and the next one when the car gets there. `TEST.warm` makes it build everything, as a player's page does, and `TEST.nogate` leaves the roads between the towns out.
- For testing the look: `TEST.quality` (0 to 4) fixes the quality level, `TEST.bake` (0.25 or 0.5) makes smaller textures so the page loads faster, `TEST.plain` turns the picture effects off, and `TEST.eye` (`[x, y, z, lookX, lookY, lookZ, fov]`) puts the camera anywhere. With `TEST` set, the game doesn't adjust quality by itself.

### What a player waits for

- The page is long, and most of it is packs that stand behind the script. What the loading screen needs comes first there (`first` in `packs`, `tools/build.py`). Wait only for the pack you need (`PACKS.come(name)`). Never wait for the end of the page (`PACKS.there`) before the game has begun: on a slow connection that takes many seconds, and on your own computer you won't notice.
- `READY.add` is for what has to be done before the game begins. What can wait goes to `READY.later` (a piece at a time) or `READY.last` (only while nobody drives).
- Each new kind of shader program has to be made by the graphics driver while somebody waits. Before you add a material, see whether one that is there will do. `renderer.info.programs` counts them.

### Changing how things look without changing how they play

- What a car can hit is separate from what it looks like: `OBST`, `BRK`, the building outlines and `CAR_SPEC`. New shapes that a car could reach need an entry there too, and restyling something shouldn't touch it.
- `RND` (used by `rr` and `pick`) is one shared stream of random numbers that also places solid things. One extra call moves everything placed after it. For anything that is only for show, start a new stream with `mulberry(seed)`, or use `hashStr`.
- Shapes are gathered into big batches, `PB` for solid parts and `QB` for textured rectangles, and drawn together. `56_wreck.js` lifts lamps and signs back out of them when they are knocked down, so keep the `markAt()` and `markOf()` calls around those.
- `SEE` and the other see-through batches are for glass, mesh and railings only; solid parts in them get drawn wrong. Thin wires go through `PB.wire`, which keeps them from flickering in the distance.
- Every material reads a shared set of values (`GU`: time, exposure, headlights and so on). One that has its own `onBeforeCompile` has to call `withGU(sh)` first.
