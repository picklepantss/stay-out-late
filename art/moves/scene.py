"""scene.py out.bin out.json: only what one small moment needs, all of it made by animators, each movement whole"""
import sys, json, io, contextlib, numpy as np, pack, choice, m2m, three
from three import add_q, add_r, P
L = {}
def q(k, n, **o): L[k] = add_q(k, k.split('_')[0], n, **o)
def r(k, n, **o): L[k] = (add_r(k, k.split('_')[0], n, **o), 0)
q('tess_sneak', 'walk-cautious', loops=5); q('josie_sneak', 'walk-cautious', loops=5); q('zach_text', 'texting-walk', loops=5); q('josie_soft', 'walk-stealth', loops=3)
for w, s in (('tess', 'f'), ('josie', 'f'), ('zach', 'm'), ('josie', 'm'), ('tess', 'm')):
    t = '' if (w == 'zach') == (s == 'm') else '2'
    for n in ('crouch_in', 'crouch_idle', 'crouch_gestic', 'crouch_out', 'gestic_laugh_low', 'gestic_laugh_loud', 'gestic_shrug_01', 'gestic_shrug_02', 'idle_look_around_01', 'idle_look_around_02', 'idle_nervous_01', 'gestic_listen_nervous_01'): r(f'{w}_{n}{t}', f'{s}_{n}')
with contextlib.redirect_stdout(io.StringIO()): choice.fill(P)
P.write(sys.argv[1]); json.dump(L, open(sys.argv[2], 'w')); print(len(L)); print({k: [round(float(x), 2) for x in v] for k, v in L.items()})
