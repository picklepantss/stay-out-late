# three lines of tests side by side; results in /tmp/o_*
cd "$(dirname "$0")/.."; S=${S:-/tmp}
r(){ n=$1; shift; node tests/"$@" > /tmp/o_$n.txt 2>&1; }
(r d play.mjs desk; r dr ride.mjs desk race; r pm2 ride.mjs phone mask 2; r sa play.mjs desk street a; r v voice.mjs $S/mix; r dc ride.mjs desk corner; r pb play.mjs phone birch b; r pro ride.mjs phone road 1) &
(r p play.mjs phone; r pl ride.mjs phone lose; r dm1 ride.mjs desk mask 1; r sb play.mjs phone street b; r pd1 ride.mjs phone dell 1; r ra real.mjs a; r ba play.mjs phone birch a; r t title.mjs) &
(r db play.mjs desk birch b; r pr ride.mjs phone race; r dd2 ride.mjs desk dell 2; r rb real.mjs b; r rc real.mjs c; r dro ride.mjs desk road 2; r pc ride.mjs phone corner; r dba play.mjs desk birch a) &
wait; echo done > /tmp/o_done.txt
