"""three.py out.bin: the same kinds of movement from three places, as performances without anything done to them: q_: animators (mesh2motion), r_: Rocketbox, box: lab (CMU), as they were in the clip"""
import sys, os, numpy as np, io, contextlib, json; import rig as RG, pack, choice, takes, m2m, box; from rig import *
P = pack.Pack(); WHO = ('tess', 'josie', 'zach')
def add_q(name, who, n, loops=1, go=None, a=0, b=None):
    D, H, hip = m2m.load(n, who, a, b); v = 0
    if loops > 1 or go is not None: D, H, hip, v = m2m.walk(D, H, hip, who, loops, go)
    P.take(name, rel(D), np.zeros((len(D), 4)), hip, 30, fing=m2m.fingers(D, H)); return len(D) / 30, v
def add_r(name, who, n, a=0, b=None):
    q, p, f = pack.load(n); R = RG.rig(who); o = pack.turned(q, n[0]); t = np.arange(len(q)) / f; i = (t >= a) & (t <= (b or 1e9)); hip = p[:, 0] / pack.LEGH[n[0]] * R.leg + [0, R.H - R.leg, 0]; o, hip = cont(o[i]), hip[i]; hip = hip - [hip[0, 0], 0, hip[0, 2]]
    T = np.arange(0, t[i][-1] - t[i][0] + 1e-6, 1 / 30); o = pack.near(t[i] - t[i][0], o, T); hip = np.stack([np.interp(T, t[i] - t[i][0], hip[:, c]) for c in range(3)], 1); P.take(name, o[:, :NB], np.zeros((len(T), 4)), hip, 30, fing=o[:, NB:]); return len(T) / 30
L = {}
if __name__ == '__main__':
    cyc = {'walk-stealth': 3, 'crouch-walk': 2, 'walk-cautious': 2, 'run-stealth': 3, 'walk-carry': 2, 'zombie-walk': 3, 'zombie-walk-2': 2, 'zombie-walk-3': 2, 'walk-injured': 2, 'walk-happy': 3, 'walk-relaxed': 3, 'texting-walk': 3, 'drunk-walk': 2, 'walk-backwards': 3, 'walk-female': 3, 'walk': 2, 'jog': 1}
    still = {'climb-ladder': 1, 'rope-pull': 2, 'shiver': 10, 'clapping': 2, 'swim-fwd': 2, 'swim-idle': 1, 'sitting-talking': 1, 'tired-hunched': 3, 'cheer-two-arms': 2, 'dance-simple': 3}
    for n in m2m.I:
        if n == 'rest-pose' or any(x in n for x in ('sword', 'pistol', 'rifle', 'shield', 'spell', 'dagger', 'wield', 'polearm', 'staff', 'weapon', 'melee', 'slash', 'fly', 'levitate', 'wall-run', 'golf')): continue
        who = WHO[len(L) % 2] if not n.startswith(('zombie', 'guitar', 'drum', 'drunk')) else 'zach'; d = {}; k = f'{who}_q_' + n.replace('-', '_'); L[k] = add_q(k, who, n, cyc.get(n, still.get(n, 1)), None if n in cyc else 0 if n in still else None)
    for n in ('f_gestic_laugh_extreme', 'f_gestic_laugh_loud', 'f_cheer_01', 'f_cheer_03', 'f_cheer_05', 'f_claphands_01', 'f_crouch_in', 'f_crouch_gestic', 'f_listen_door', 'f_knock_door', 'f_run_funny_01', 'f_walk_funny_01', 'f_walk_injured', 'f_take_picture', 'f_cell_phone_talk_01', 'f_gestic_talk_sad_01', 'f_gestic_talk_femalestressed_01', 'f_sit_table_gestic_thoughtful', 'f_try_door_inwards', 'f_waiting_walk', 'f_wave_02', 'm_gestic_laugh_extreme', 'm_cheer_01', 'm_cheer_04', 'm_crouch_in', 'm_listen_door', 'm_gestic_talk_angry_02', 'm_gestic_talk_cool', 'm_walk_funny_01', 'm_walk_cool_02'):
        who = 'zach' if n[0] == 'm' else WHO[len(L) % 2]; k = f'{who}_r_' + n[2:].replace('-', '_'); L[k] = add_r(k, who, n)
    for f in box.L: w = takes.made('box', f); P.take(f, *w[0], it=w[1]); L[f] = w[2]
    with contextlib.redirect_stdout(io.StringIO()): choice.fill(P)
    P.write(sys.argv[1]); json.dump({k: v if isinstance(v, tuple) else (v, 0) for k, v in L.items()}, open(sys.argv[2], 'w')); print(len(L))
