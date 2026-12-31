# build.sh who... : rebuilds in the background, /tmp/b_<who>.txt, waits
cd "$(dirname "$0")/../art/josie"; for w in "$@"; do f=build.py; case $w in zach|dell) f=boys.py;; esac; (WHO=$w python3 $f > /tmp/b_$w.txt 2>&1; echo "$w $?") & done; wait
