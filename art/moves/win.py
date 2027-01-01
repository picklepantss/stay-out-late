"""win.py out.bin: Tess's window with movements made for games, each of them whole. where things are: x from the middle of her window, y up, z to the street, from the outside of the wall (as in t_tess.py).
what nobody has recorded (opening it, climbing out, the drop) is not here: it is heard, and seen in Josie's face"""
import sys, json, io, contextlib, numpy as np, rig as RG, pack, choice, takes, m2m; from rig import *; from fit import Fit
FL, SILL, SL = 2.95, 3.545, .1912; roof = lambda z: 3.28 - z * SL; LAWN = -.03; WHO = 'tess'; R = RG.rig(WHO); HZ = 30
def rb(n, a=0, b=None):
    """-> how far every bone has turned from the one it hangs on, fingers too, and where the hips are (floor at 0), 30 a second"""
    q, p, f = pack.load(n); o = pack.turned(q, n[0]); t = np.arange(len(q)) / f; i = (t >= a - 1e-6) & (t <= (b or 1e9) + 1e-6); hip = p[:, 0] / pack.LEGH[n[0]] * R.leg + [0, R.H - R.leg, 0]; o, hip, t = cont(o[i]), hip[i], t[i] - t[i][0]; T = np.arange(0, t[-1] + 1e-6, 1 / HZ)
    return pack.near(t, o, T), np.stack([np.interp(T, t, hip[:, c]) for c in range(3)], 1)
def quat(n, loops=1, go=None, a=0, b=None):
    D, H, hip = m2m.load(n, WHO, a, b); v = 0
    if go is not None or loops > 1: D, H, hip, v = m2m.walk(D, H, hip, WHO, loops, go)
    return np.concatenate([rel(D), m2m.fingers(D, H)], 1), hip, v
def kneel(q):
    """nobody sees her legs behind the wall: she kneels there"""
    q = q.copy(); W = acc(q[:, :NB])
    for S, x in (('L', .05), ('R', -.05)): t, s = ax([0, 0, 1], np.full(len(q), x)), ax([1, 0, 0], np.full(len(q), 1.45)); q[:, IX['thigh' + S]] = qm(inv(W[:, 0]), t); q[:, IX['shin' + S]] = qm(inv(t), s); q[:, IX['foot' + S]] = qm(inv(s), ax([1, 0, 0], np.full(len(q), 1.9))); q[:, IX['toe' + S]] = [0, 0, 0, 1.]
    return q
def sloped(q, hip, k=1.):
    """the same on the roof: feet lie on the slope, knees give what that takes. everything else stays as it is"""
    F = Fit(R, q[:, :NB], hip, HZ, hips=8, smooth=.10); D0 = acc(q[:, :NB]); P0 = R.fk(D0, hip); t = ax([1, 0, 0], np.array(np.arctan(SL))); h0 = hip[:, 2:] * 0
    for S in 'LR':
        i = IX['toe' + S]; a = P0[:, i].copy(); low = np.clip(1 - (a[:, 1] - np.percentile(a[:, 1], 5)) / .10, 0, 1); to = a.copy(); to[:, 1] += roof(a[:, 2]); w = .25 + .75 * low; F.pin('toe' + S, [0, 0, 0], to, w, 40); F.face('foot' + S, qm(np.broadcast_to(t, D0[:, i - 1].shape), D0[:, i - 1]), w, 6)
    F.h0 = hip + np.stack([0 * hip[:, 0], roof(hip[:, 2]), 0 * hip[:, 0]], 1); r, D, h = F.run(8); o = q.copy(); o[:, :NB] = r; print('   feet off by', round(F.err * 1000, 1), 'mm'); return shod(o, h, roof)
def shod(q, h, top, hips=30., smooth=.06, n=10):
    """shoes stand on what is there and not in it: the tip, the ball and the heel of each of them"""
    D_ = acc(q[:, :NB]); P_ = R.fk(D_, h); F = Fit(R, q[:, :NB], h, HZ, hips=hips, smooth=smooth)
    for S in 'LR':
        rt, rf = R.W['toe' + S][1], R.W['foot' + S][1]
        for b, o in (('toe', (0, -rt, .065)), ('toe', (0, -rt, 0)), ('foot', (0, -rf, -.05))): a = P_[:, IX[b + S]] + rotv(D_[:, IX[b + S]], np.array(o, float)); y = top(a[:, 2]); to = a.copy(); to[:, 1] = np.maximum(a[:, 1], y + .002); F.pin(b + S, o, to, np.clip((y + .03 - a[:, 1]) / .026, 0, 1), 60)
    r, _, h_ = F.run(n); o = q.copy(); o[:, :NB] = r; return o, h_
def at(hip, x=0, y=0, z=0): return hip + [x, y, z]
PALM = .034
def onsill(q, h, z):
    """as high as it takes for her hands to lie on the sill"""
    P_ = R.fk(acc(q[:, :NB]), h); y = np.minimum(P_[:, IX['handL'], 1], P_[:, IX['handR'], 1]); return at(h - [h[0, 0], 0, h[0, 2]], 0, SILL + PALM - np.percentile(y, 20), z)
def put(P, L, name, q, hip): P.take(name, q[:, :NB], np.zeros((len(q), 4)), hip, HZ, fing=q[:, NB:]); L[name] = round((len(q) - 1) / HZ, 2)
def all_(P):
    L = {}; Z = -.22
    for k, n, a, b in (('sill', 'f_sit_table_idle_relaxed_01', 0, None), ('sill2', 'f_sit_table_idle_waiting_01', 0, None), ('sillthink', 'f_sit_table_gestic_thoughtful', 0, None), ('sillshrug', 'f_sit_table_gestic_shrug_02', 0, None), ('sillhair', 'f_sit_table_idle_touch_hair', 0, None), ('silllook', 'f_sit_table_idle_look_around', 0, None), ('sillcalm', 'f_sit_table_idle_neutral_01', 0, None)):
        q, h = rb(n, a, b); put(P, L, 'tess_' + k, kneel(q), onsill(q, h, Z))
    for k, n in (('rail', 'idle-rail'), ('railcall', 'idle-rail-call')): q, h, _ = quat(n); put(P, L, 'tess_' + k, q, at(h, 0, SILL - .93, .0))
    q, h, v = quat('tightrope-walk', 2, None); print('tightrope', round(v, 3), 'm/s'); o, h = sloped(q, at(h, 0, 0, .55)); put(P, L, 'tess_rope', o, h)
    q, h, v = quat('crouch-walk', 2, None); print('crouch-walk', round(v, 3)); o, h = sloped(q, at(h, 0, 0, .55)); put(P, L, 'tess_low', o, h)
    for k, n in (('perch', 'f_crouch_idle'), ('perchsay', 'f_crouch_gestic'), ('perchin', 'f_crouch_in')): q, h = rb(n); o, h = sloped(q, at(h - [h[0, 0], 0, h[0, 2]], 0, 0, 2.40)); put(P, L, 'tess_' + k, o, h)
    for k, n in (('down', 'f_crouch_idle'), ('rise', 'f_crouch_out'), ('dust', 'f_idle_dust_01')): q, h = rb(n); put(P, L, 'tess_' + k, q, at(h - [h[0, 0], 0, h[0, 2]], 0, LAWN, 3.75))
    for k, n, z in (('sat', 'sit-ground-idle', 3.75), ('hero', 'land-three-point', 3.6), ('landed', 'jump-land', 3.6), ('tired', 'tired-kneeling', 3.7)): q, h, _ = quat(n); put(P, L, 'tess_' + k, q, at(h, -.05, LAWN, z))
    return L
if __name__ == '__main__':
    V = takes.every(takes.ALL); P = pack.Pack(); [P.take(takes.split(s)[2], *v[0], it=v[1]) for s, v in zip(takes.ALL, V)]; L = all_(P)
    with contextlib.redirect_stdout(io.StringIO()): choice.fill(P)
    P.write(sys.argv[1]); json.dump(L, open(sys.argv[2], 'w')); print(L)
