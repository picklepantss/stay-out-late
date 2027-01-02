"""takes.py [out.bin [module:function=name ...]] : whole movements, each for one moment of the story: a hand on a sill, a mask handed over, a jump off a roof. real people did them (CMU's and Rocketbox's recordings); t_*.py say which
pieces, where things are and what hands and feet are on; cut.py puts the pieces one after the other, fit.py lays them onto our bodies. window.py: whole movements made for games, nothing glued. packed together with everything that pack.py packs -> game/assets/moves.bin
what has been fitted once is kept in rig.NP, as long as nothing that it depends on changes"""
import sys, os, hashlib, pickle, io, contextlib; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ALL = '''t_mask:hold=josie_mask t_mask:give=josie_give t_mask:take=tess_mask t_mask:up=tess_up
t_stone:gather=josie_gather t_stone:throw=josie_throw
t_yard:gate=josie_gate t_yard:call=josie_call t_yard:talk=josie_talk t_yard:away=josie_away
t_swing:sit=josie_sit t_swing:swing=josie_swing t_swing:up=josie_up
t_dell:sit=zach_sit t_dell:down=zach_down t_dell:wave=tess_wave t_dell:lock=dell_lock t_dell:turn=dell_turn t_dell:knock=dell_knock t_dell:cells=dell_cells t_dell:offer=dell_offer t_dell:gives=dell_gives t_dell:takes=josie_takes
t_home:sit=dad_sit t_home:up=dad_up t_home:down=dad_down
t_roof:come=tess_come t_roof:edge=tess_edge t_roof:drop=tess_drop t_roof:pulled=tess_pulled t_roof:pull=josie_pull t_roof:ready=josie_catch t_roof:duck=josie_duck'''.split()
def made(m, f):
    import rig; k = hashlib.md5(b''.join(open(os.path.join(HERE, x + '.py'), 'rb').read() for x in ('cut', 'fit', 'rig', m)) + f.encode()).hexdigest()[:16]; p = os.path.join(rig.NP, f'fit_{m}_{f}.pkl')
    if os.path.exists(p):
        h, v = pickle.load(open(p, 'rb'))
        if h == k: return v
    import importlib; r = getattr(importlib.import_module(m), f)(); fps = getattr(r, 'fps', 30); v = (r.write(fps), None if getattr(r, 'prop', None) is None else r.prop[::60 // fps], r.t[-1]); pickle.dump((k, v), open(p, 'wb')); print('fitted', f, round(r.t[-1], 2), 's', flush=True); return v
def split(s): m, n = s.split(':'); f, *nm = n.split('='); return m, f, nm[0] if nm else f
def every(L=ALL):
    import multiprocessing as mp; os.environ['OMP_NUM_THREADS'] = '1'
    with mp.get_context('fork').Pool(3) as po: return po.starmap(made, [split(s)[:2] for s in L], chunksize=1)
def jumps(L, V):
    """does anything jump from one frame to the next in what was fitted? (landings and knocks do)"""
    import numpy as np, rig as RG
    for s, (w, prop, T) in zip(L, V):
        q, g, go, fps = w; a = split(s)[2]; R = RG.rig(next(x for x in ('tess', 'josie', 'zach', 'dell', 'dad') if a.startswith(x))); P = R.fk(RG.acc(q), np.asarray(go)); e = np.linalg.norm(P[2:] - 2 * P[1:-1] + P[:-2], axis=-1)
        o = [(round((i + 1) / fps, 2), n, round(e[i, RG.IX[n]] * 100, 1)) for n in ('head', 'chest', 'hips', 'handL', 'handR', 'farmL', 'farmR', 'footL', 'footR') for i in np.where(e[:, RG.IX[n]] > .055 * 30 / fps)[0]]; print(f'{a:13s} {T:5.2f} s ', '  '.join(f'{t} s {n} {x} cm' for t, n, x in sorted(o)[:6]) or 'smooth')
def main():
    L = sys.argv[2:] or ALL; V = every(L); import pack, choice; P = pack.Pack(); [P.take(split(s)[2], *v[0], it=v[1]) for s, v in zip(L, V)]
    if L is ALL: import window; window.all_(P)
    with contextlib.redirect_stdout(io.StringIO()): choice.fill(P); import camping; camping.all_(P)
    P.write(sys.argv[1] if len(sys.argv) > 1 else pack.OUT); jumps(L, V)
if __name__ == '__main__': main()
