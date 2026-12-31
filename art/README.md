# Making the art again

The game in `game/` runs as it is. These scripts are only needed to change the models, light or movement. They need Python with Blender's `bpy`, numpy, scipy and Pillow, plus free data that is not kept here:

- **People**: everything starts from Microsoft Rocketbox (MIT), github.com/microsoft/Microsoft-Rocketbox, expected in `/tmp/rocketbox` (or set `AV` to its `Assets/Avatars`).
  - Heads: `josie/rocket.py` takes them out and colours them, `josie/real.py` puts them on the bodies. The taken-out heads are in `josie/src`.
  - Bodies and clothes: `josie/dump.py` reads the avatars, `josie/tailor.py` cuts and joins the pieces, `josie/cloth.py` paints the fabrics, `josie/people.py` says who wears what and writes the finished person.
- **Movement**: the library's recordings, read with `moves/rb.py` into `/tmp/rocketbox_moves` (or set `RBM`). `moves/choice.py` lists which ones the game uses, `moves/pack.py` packs them into one file.

`../tools/build.sh josie tess zach dell` rebuilds the people. `../tools/test-all.sh` plays the whole game through with 26 tests, and checks that feet stay put, hands touch what they hold and nobody jerks.
