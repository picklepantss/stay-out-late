# build.sh who... : rebuilds josie, tess, zach or dell in the background, /tmp/b_<who>.txt, waits
cd "$(dirname "$0")/../art/josie"; for w in "$@"; do (WHO=$w python3 people.py paint > /tmp/b_$w.txt 2>&1; echo "$w $?") & done; wait
