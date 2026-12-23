# Where the people come from

`src/data/human.bin` (the body) and `src/data/skin_*.webp` (its skin) are made from the base mesh, the shape targets and the skin pictures of [MakeHuman](http://www.makehumancommunity.org). Its makers have released them to the public under CC0; see `LICENSE.md` in the [MakeHuman repository](https://github.com/makehumancommunity/makehuman).

You only need the scripts in this folder to change that data. Building the game doesn't use them.

## What you need

Python 3 with numpy, scipy and Pillow, a C compiler, and a folder with these files from MakeHuman:

- `base.obj` from `makehuman/data/3dobjs` in the repository, and `default.mhskel` and `default_weights.mhw` from `makehuman/data/rigs`.
- `targets.npz` and the folder `textures` (it's in `data/skins`) from an installed copy of MakeHuman or its Linux packages.

## Making the data

```bash
cd tools/people
MAKEHUMAN=/path/to/that/folder python3 pack3.py
```

```bash
MAKEHUMAN=/path/to/that/folder python3 skins.py
```

The first one writes `human.bin` and takes a few minutes. The second one writes the skins.

## What the scripts do

- `mh.py` reads the files from MakeHuman, and `rest.py` puts the body into the pose the game's figure rests in: arms hanging, joints at fixed heights.
- `axes.py` lists what a person can be changed by, such as a longer nose or wider shoulders, and which shape targets that takes. To add one, add a line there and a slider in the game (`49_avatar_face.js` or `49_avatar_body.js`).
- `pack.py`, `pack2.py` and `pack3.py` pick the points and faces the game needs, sample the surface that clothes are cut from, and pack it all. The middle of the chest isn't taken from the model. It's filled in smoothly from what is around it, because all it's there for is to cut clothes from.
- `light.py` (with `light.c`) works out how much light each point of the skin gets and how thin the body is there.
- `skins.py` cuts the head, hands, arms and legs out of the skin pictures.
