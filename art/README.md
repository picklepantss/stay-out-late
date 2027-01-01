# Making the art again

The game in `game/` runs as it is. These scripts are only needed to change the models, light or movement. They need Python with Blender's `bpy`, numpy, scipy and Pillow, plus free data that is not kept here:

- **People**: everything starts from Microsoft Rocketbox (MIT), github.com/microsoft/Microsoft-Rocketbox, expected in `/tmp/rocketbox` (or set `AV` to its `Assets/Avatars`).
  - Heads: `josie/rocket.py` takes them out and colours them, `josie/real.py` puts them on the bodies. The taken-out heads are in `josie/src`.
  - Bodies and clothes: `josie/dump.py` reads the avatars, `josie/tailor.py` cuts and joins the pieces, `josie/cloth.py` paints the fabrics, `josie/people.py` says who wears what and writes the finished person.
- **Movement**: the library's recordings, read with `moves/rb.py` into `/tmp/rocketbox_moves` (or set `RBM`). `moves/choice.py` lists which ones the game uses, `moves/pack.py` packs them into one file.
  - Whole movements that belong to one moment (the mask from one hand to the other, a knock on a door) are `moves/t_*.py`: pieces of recordings from the library and from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), where things are, and what hands and feet are on. `moves/cut.py` puts the pieces together, `moves/fit.py` lays them onto our bodies in that place. `python3 art/moves/takes.py` does all of it, packs everything and says where something jumps. The CMU files are fetched when they are needed.
  - Better where it exists: a whole movement made for games. `moves/window.py` (Tess comes out of her window) takes its from Rocketbox and from mesh2motion (github.com/scottpetrovic/mesh2motion-app, CC0), which `moves/m2m.mjs` unpacks into `/tmp/mesh2motion_moves` (or set `M2M`). `node tests/move.mjs out.png tess_climb` shows one movement from three sides in slow motion and measures what touches what.
  - What a movement cannot do well is not shown close up. The camera stays with Josie: it happens further away, or it is heard.
- **Sounds**: `sound/make.py` puts together recorded ones from Kenney (kenney.nl, CC0). Voices: `voice/`.

- **Places**: `yard.py` (the yard, the street and Dell's shop), `birch.py` (Tess's street) and `road.py` build the models. `bake.py` and `bake_birch.py` measure the light on them, `pack.py` and `bake_birch.py pack` put both together, `squeeze.py` makes the file smaller. The light is a picture that fits one model exactly: whoever moves a box in `near`, `far`, `street` or `row` has to bake that part again. `baked.json` remembers what was baked, and packing stops if it does not fit.

Nobody types in where a wall is. `game/src/solid.js` reads that from the models when a place opens, parked bikes included, so what you see is what you bump into.

`../tools/build.sh josie tess zach dell` rebuilds the people. `../tools/test-all.sh` plays the whole game through and checks that feet stay put, hands touch what they hold and nobody jerks. `../tests/through.mjs` does the same walk and measures whether anything goes through anything: people, clothes, bikes, doors, walls, the camera. It also walks Josie up to every single thing she can reach, and lets somebody who steers at random run around for minutes and bump into everything.
