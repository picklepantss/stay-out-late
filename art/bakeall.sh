#!/bin/bash
# everything, at full quality, one after another so they do not fight over the processor
cd "$(dirname "$0")"; for w in verts far street ground near; do python3 bake.py $w $1 > /tmp/bake_$w.log 2>&1; tail -n1 /tmp/bake_$w.log; done; python3 pack.py 2>&1 | grep "GLB\|leaf light\|Trace"
