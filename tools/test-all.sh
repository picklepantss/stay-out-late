# three lines of tests side by side; results in /tmp/o_*
cd "$(dirname "$0")/.."; S=${S:-/tmp}
r(){ n=$1; shift; node tests/"$@" > /tmp/o_$n.txt 2>&1; }
# n: the first night at camp, played from one part to another, and does anything go through anything there?
n(){ n=$1; shift; THROUGH=1 node tests/night.mjs "$@" > /tmp/o_$n.txt 2>&1; }
# x: does anything go through anything in this part of the evening?
x(){ node tests/through.mjs "$@" > /tmp/o_x$(echo $* | tr -d " ").txt 2>&1; }
(r d play.mjs desk; r dr ride.mjs desk race; r pm2 ride.mjs phone mask 2; r nm shots.mjs; r sa play.mjs desk street a; r v voice.mjs $S/mix; r dc ride.mjs desk corner; r pb play.mjs phone birch b; r pro ride.mjs phone road 1; r rd real.mjs d; r jm jerks.mjs mask 230; r jy jerks.mjs yard 200; r fg feet.mjs josie tess 60; x dell; x yard; x edges yard 0; x edges birch; x rideX; x roamY 300; r wy walk.mjs yard 70; n n1 desk hill plan; n n2 phone plan gary; x campH 45; x campI 45; r me1 menu.mjs keys walk; r me4 menu.mjs camp) &
(r p play.mjs phone; r pl ride.mjs phone lose; r dm1 ride.mjs desk mask 1; r sb play.mjs phone street b; r pd1 ride.mjs phone dell 1; r ra real.mjs a; r ba play.mjs phone birch a; r t title.mjs; r re real.mjs e; r jh jerks.mjs house 95; r jt jerks.mjs two 60; r jd jerks.mjs road 110; r to touch.mjs; x dell2; x mask; x house; x yard2; x edges yard 1; x twoX; x roamB 300; r wh walk.mjs house 70; n n3 desk plan gary; n n4 phone gary; x campK 60; r me2 menu.mjs pad birch; r me5 menu.mjs end) &
(r db play.mjs desk birch b; r pr ride.mjs phone race; r dd2 ride.mjs desk dell 2; r rb real.mjs b; r rc real.mjs c; r dro ride.mjs desk road 2; r pc ride.mjs phone corner; r dba play.mjs desk birch a; r ji jerks.mjs house2 105; r jr jerks.mjs ride 60; r fb feet.mjs zach dell 30; x road; x road2; x two; x mask2; x house2; x ride; x edges corner; x roadX; CLOSE=.5 x roamC 130; x roamS 130; r wc walk.mjs corner 70; n n5 desk gary; n n6 phone hill plan; x campV 45; x campG 60; r me3 menu.mjs dell road) &
# the sound after leaving the browser: on its own, because it is measured against the clock
wait; r so1 sound.mjs good late mute frozen; r so2 sound.mjs throws finger dead silent
wait; echo done > /tmp/o_done.txt
for f in /tmp/o_*.txt; do case $(tail -1 $f) in *PASS*|*'are fine'*|*'rests on something'*|done|*ok*) ;; *) echo "$f: $(tail -1 $f | cut -c1-160)";; esac; done; echo "$(ls /tmp/o_*.txt | wc -l) results looked at"
