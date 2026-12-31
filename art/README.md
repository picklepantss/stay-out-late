# Making the art again

The game in `game/` runs as it is. These scripts are only needed to change the models, light or movement. They need Python with Blender's `bpy`, numpy, scipy and Pillow, plus free data that is not kept here:

- **People**: MakeHuman's CC0 assets, expected in `/tmp/mh` (or set `MH`). See the top of `josie/body.py`. From github.com/makehumancommunity: `makehuman`, `makehuman-assets`, `mpfb2`.
- **Movement**: CMU motion capture as `.bvh` files, expected in `/tmp/mocap/bvh`. `moves/clips.py` lists which ones. From github.com/una-dinosauria/cmu-mocap.

`../tools/build.sh josie tess zach dell` rebuilds the people. `../tools/test-all.sh` plays the whole game through with 24 tests.
