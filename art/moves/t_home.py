"""Josie's father on his couch: he watches the game, he gets up because something ticks out there, and he sits down again. his own space: his hips are at 0 when he sits, the floor is at 0, he looks along z, and the couch is low"""
import sys; from cut import *; from draw import sheet; from t_yard import RX, RY, RZ, aim; from t_swing import limb
PI_ = np.pi; s3 = lambda a, b, t: ss((np.asarray(t, float) - a) / (b - a)); SEAT, EDGE, BACK, TOP = .38, .36, -.25, .80; HIPS = np.array([0, SEAT + .088, 0.]); SITS = 'm_sit_chair_idle_neutral_02'; A0 = 3.0
STILL = dict(spine=6, mid=6, chest=6, neck=4, head=4, clavL=2.2, clavR=2.2); TOES = {'L': np.array([.185, .018, .625]), 'R': np.array([-.165, .018, .575])}; NEAR = np.array([-.150, .018, .455])
def palm(S, f, p):
    """how a hand is turned that points there and whose palm looks there"""
    s = 1 if S == 'L' else -1; f = un(np.asarray(f, float)); p = np.asarray(p, float); p = un(p - (p * f).sum(-1, keepdims=True) * f); f, p = np.broadcast_arrays(f, p); return cont(m2q(np.stack([-s * p, -f, np.cross(-s * p, -f)], -1))) if f.ndim > 1 else m2q(np.stack([-s * p, -f, np.cross(-s * p, -f)], -1))
def lean(r, K): return r.bend('hips', [(t, a * .45, 0, 0) for t, a in K]).bend('spine', [(t, a * .55, 0, 0) for t, a in K])
def feet(r, P, turn={'L': .22, 'R': -.20}, heel=None):
    """the balls of his feet are there, all the time. heel: how far the heels are up"""
    out = []
    for S in 'LR':
        q = np.broadcast_to(RY(turn[S]), (r.n, 4)); h = heel[S] if heel else np.zeros(r.n); q = qm(q, RX(h)); limb(r, ('thigh' + S, 'shin' + S, 'foot' + S), P[S] - rotv(q, r.R.off[IX['toe' + S]] + [0, 0, .02]), q, [.22 if S == 'L' else -.20, .9, .6], np.ones(r.n)); r.q[:, IX['toe' + S]] = inv(RX(h)); out.append((S, P[S], q))
    return lambda F: [(F.pin('toe' + S, [0, 0, .02], p, 1., 40), F.face('foot' + S, q, 1., 3)) for S, p, q in out]
def knees(r, K, up=.052):
    """his hands on his thighs, that far towards the knee: K = {side: (how far, how much over time)}"""
    P = r.X(); out = []
    for S, (far, k) in K.items():
        s = 1 if S == 'L' else -1; hp, kn = P[:, IX['thigh' + S]], P[:, IX['shin' + S]]; d = un(kn - hp); n = un(np.array([0, 1., 0]) - d * d[:, 1:2]); c = hp + (kn - hp) * far + n * (up + .045) + np.array([s * .018, 0, 0]); q = palm(S, d + np.array([-s * .22, 0, 0]), -n); o = (r.R.mid1[S]) * .9; w = np.convolve(np.pad(k, 12, 'edge'), np.hanning(25) / np.hanning(25).sum(), 'valid'); pole = np.array([s * .75, -.25, -.55]); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), c - rotv(q, np.broadcast_to(o, c.shape)), q, pole, w); out.append((S, c, q, o, el, k))
    return lambda F: [(F.pin('hand' + S, o, c, k, 30), F.face('hand' + S, q, k, 2.4), F.pin('farm' + S, [0, 0, 0], el, k, 5)) for S, c, q, o, el, k in out]
_L = {}
def sit(say=False):
    if 'sit' in _L: return _L['sit']
    r = loop(SITS, 'dad', A0, A0 + 8.0, 1.2, (A0, 0, 0, 0), y=HIPS[1]); r.h[:] = HIPS + (r.h - r.h.mean(0)) * .5; lean(r, [(0, -.24)]); r.bend('chest', [(0, .10, 0, 0)]); aim(r, [(0, .03, .02, .9)]); P = {S: np.broadcast_to(TOES[S], (r.n, 3)) for S in 'LR'}; f = feet(r, P); k = knees(r, {'L': (.62, np.ones(r.n)), 'R': (.50, np.ones(r.n))}); F = r.fit(smooth=.14, hips=12, stiff=STILL); f(F); k(F); r.grip((0, .55, .5)); r.solve(10, say); r.q[-1] = r.q[0]; r.h[-1] = r.h[0]; say and F.tell(r.t); _L['sit'] = r; return r
def up(say=False):
    T = 3.1; L = sit(); r = Reel('dad', T); r.lay(SITS, [(A0, 0), (A0 + .6, .6)], (A0, 0, 0, 0), y=HIPS[1]); r.lay('m_sit_stand_up_chair_01', [(.30, .30), (.62, .78), (.80, 1.16), (1.0, 1.52), (1.25, 1.92), (1.55, 2.30), (2.05, T)], (.30, 0, 0, 0), fade=.5)
    # how high, and how far over his feet: lower than the chair in the recording was
    y = keys([(0, HIPS[1]), (.55, HIPS[1]), (1.08, HIPS[1] + .012), (1.30, .545), (1.62, .72), (1.98, .875), (2.30, r.R.H - .018), (T, r.R.H - .012)], r.t)[:, 0]; z = keys([(0, 0), (.50, .0), (.80, .03), (1.12, .085), (1.40, .20), (1.72, .345), (2.1, .44), (2.5, .455), (T, .45)], r.t)[:, 0]; x = r.h[:, 0] - r.h[0, 0]; r.h[:] = np.stack([x * .6 - .012 * s3(1.2, 2.2, r.t), y, z], -1)
    lean(r, [(0, -.24), (.25, -.24), (.75, .18), (1.15, .46), (1.36, .44), (1.75, .16), (2.2, 0), (T, 0)]); r.bend('chest', [(0, .10, 0, 0), (.30, .10, 0, 0), (.70, .10, .30, 0), (.85, .10, .28, 0), (1.25, .12, .04, 0), (2.1, .0, .06, 0), (2.8, .0, .26, 0)])
    # he hears it, and looks round before he gets up (his left: that is where the door is, behind him)
    aim(r, [(0, .03, .02, .9), (.12, .03, .02, .9), (.50, 1.12, -.03, .9), (.80, 1.10, .0, .9), (1.15, .25, .30, .7), (1.5, .10, .20, .7), (2.1, .55, .0, .8), (2.6, .95, -.02, .85), (T, 1.0, -.02, .85)])
    u = s3(.52, .84, r.t); P = {'L': np.broadcast_to(TOES['L'], (r.n, 3)), 'R': TOES['R'] + (NEAR - TOES['R']) * u[:, None] + np.array([0, .05, 0]) * (np.sin(PI_ * u) ** 2)[:, None]}; heel = {'L': np.zeros(r.n), 'R': .34 * s3(.50, .80, r.t) * (1 - s3(1.45, 1.95, r.t))}
    f = feet(r, P, heel=heel); k = knees(r, {'L': (.74, r.on((0, 1.52))), 'R': (.70, r.on((0, 1.60)))}); F = r.fit(smooth=.12, hips=9, stiff=dict(spine=4, mid=4, chest=4, neck=3, head=3)); f(F); k(F); r.grip((0, .55, .5), (.7, .5, .5), (1.5, .45, .5), (2.1, .7, .7), (T, .7, .7)); r.solve(12, say); w = 1 - s3(0, .35, r.t)
    r.q = cont(slerp(r.q, np.broadcast_to(L.q[:1], r.q.shape), np.broadcast_to(w[:, None], (r.n, NB)))); r.h += (L.h[:1] - r.h) * w[:, None]; say and F.tell(r.t); return r
def down(say=False):
    T = 3.3; L = sit(); r = Reel('dad', T); r.lay('m_sit_down_chair_01', [(0, 0), (.45, .50), (.75, .92), (1.0, 1.28), (1.25, 1.60), (1.5, 1.95), (2.2, 2.7), (2.6, T)], (0, 0, .44, 0))
    y = keys([(0, r.R.H - .012), (.45, r.R.H - .02), (.85, .80), (1.18, .62), (1.48, HIPS[1] + .03), (1.66, HIPS[1] - .030), (1.95, HIPS[1] + .006), (2.3, HIPS[1]), (T, HIPS[1])], r.t)[:, 0]; z = keys([(0, .44), (.35, .43), (.85, .31), (1.25, .17), (1.55, .10), (2.0, .075), (2.6, .0), (T, 0)], r.t)[:, 0]; x = r.h[:, 0] - r.h[-1, 0]; r.h[:] = np.stack([x * .6, y, z], -1)
    lean(r, [(0, 0), (.4, .05), (.95, .40), (1.35, .44), (1.75, .22), (2.45, -.22), (T, -.24)]); r.bend('chest', [(0, 0, 0, 0), (1.3, .10, 0, 0), (T, .10, 0, 0)]); aim(r, [(0, -.1, .05, .8), (.9, -.05, .28, .7), (1.4, 0, .15, .8), (2.0, .03, .02, .9), (T, .03, .02, .9)])
    u = s3(2.0, 2.5, r.t); P = {'L': np.broadcast_to(TOES['L'], (r.n, 3)), 'R': NEAR + (TOES['R'] - NEAR) * u[:, None] + np.array([0, .035, 0]) * (np.sin(PI_ * u) ** 2)[:, None]}; f = feet(r, P); k = knees(r, {'L': (.66, r.on((1.05, T))), 'R': (.58, r.on((.98, T)))}); F = r.fit(smooth=.12, hips=9, stiff=dict(spine=4, mid=4, chest=4, neck=3, head=3)); f(F); k(F); r.grip((0, .7, .7), (1.0, .5, .5), (T, .55, .5)); r.solve(12, say); w = s3(T - .75, T, r.t)
    r.q = cont(slerp(r.q, np.broadcast_to(L.q[:1], r.q.shape), np.broadcast_to(w[:, None], (r.n, NB)))); r.h += (L.h[:1] - r.h) * w[:, None]; say and F.tell(r.t); return r
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or ['sit', 'up', 'down']:
        t0 = time.time(); r = globals()[n](True); print(n, round(time.time() - t0, 1), 's'); C = [((0, 0, -1), (0, 0, 1.3)), ((-1, 0, 0), (1, 0, 0)), ((0, SEAT, BACK), (0, SEAT, EDGE)), ((0, SEAT, EDGE), (0, .0, EDGE)), ((0, 0, BACK), (0, TOP, BACK)), ((-1, TOP, BACK), (1, TOP, BACK)), ((-1, SEAT, EDGE), (1, SEAT, EDGE))]
        sheet(r, os.environ.get('OUT', './') + 'o_h_' + n + '.png', np.linspace(0, r.t[-1], 24 if n != 'sit' else 8), lambda i: C, 12, (150, 215), ('side', 'front'), lambda t: (0, .85, .2), 2.1)
