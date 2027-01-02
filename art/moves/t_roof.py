"""Tess on the porch roof: down to its edge on her behind, hands and heels; there she sits, legs dangling, one hand on the shingles. then she lets herself drop, lands on her feet, and her knees have other plans. and Josie pulls her up.
x from the middle of her window to the east, y up, z to the street, from the outside of the wall: as in window.py"""
import sys; from cut import *; from draw import sheet; from t_yard import RX, RY, RZ, aim; from t_swing import limb; from t_home import palm, lean
import m2m, window
PI_ = np.pi; s3 = lambda a, b, t: ss((np.asarray(t, float) - a) / (b - a)); SL = window.SL; roof = window.roof; LAWN = -.03; NEVER = dict(spine=5, mid=5, chest=5, neck=4, head=4, clavL=2., clavR=2.)
LIP, GUT = 2.82, 2.78; TILT = np.arctan(SL); ON = .078         # where the gutter ends, how high it is ; how far over what she sits on her hips are
SITS = 'f_sit_chair_idle_neutral_02'; A0 = 2.0; HIPS = np.array([0, roof(2.49) + ON, 2.49]); HANDS = {'L': np.array([.315, 0, 2.40]), 'R': np.array([-.262, 0, 2.61])}
for S in 'LR': HANDS[S][1] = roof(HANDS[S][2])
def legs(r, K):
    """legs that hang over an edge. K[side]: how far the thigh points down, how far the shin swings forward, how far the toes hang, how far out the knee is: each over time"""
    D = acc(r.q)
    for S, s in (('L', 1), ('R', -1)):
        th, sg, fo, o = (np.broadcast_to(np.asarray(v, float), (r.n,)) for v in K[S]); y = RY(s * o); t = qm(y, RX(-(PI_ / 2 - th))); k = qm(y, RX(-sg)); f = qm(y, RX(-sg + fo)); D[:, IX['thigh' + S]], D[:, IX['shin' + S]], D[:, IX['foot' + S]], D[:, IX['toe' + S]] = t, k, f, qm(f, RX(np.full(r.n, .10)))
    r.q = cont(rel(D)); return r
def flat(S, out=.30, slope=True): return qm(RX(TILT if slope else 0.), palm(S, [(1 if S == 'L' else -1) * np.sin(out), 0, np.cos(out)], [0, -1, 0]))
def hand(r, S, to, k, out=.30, slope=True, pole=None, wrist=.036):
    """a hand flat on what is under it: to (the wrist, on the surface), when (k). a guess first, and then what the fit has to hold"""
    s = 1 if S == 'L' else -1; q = np.broadcast_to(np.asarray(out if np.ndim(out) else flat(S, out, slope), float), (r.n, 4)); p = np.broadcast_to(np.asarray(to, float), (r.n, 3)) + [0, wrist, 0]; w = np.convolve(np.pad(k, 9, 'edge'), np.hanning(19) / np.hanning(19).sum(), 'valid'); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), p, q, pole or [s * .55, -.1, -.85], w)
    return lambda F: (F.pin('hand' + S, [0, 0, 0], p, k, 34), F.face('hand' + S, q, k, 3.), F.pin('farm' + S, [0, 0, 0], el, k, 4))
ROOF = boxes([(-3, 3, 2.64, GUT, 2.60, LIP, '+y+z-y')], [(window.NR, 3.28 / window.nr, lambda p: (p[:, 2] > 0) & (p[:, 2] < 2.74) & (p[:, 1] > 2.5))]); LEGS = window.LEGS
_L = {}
T_EDGE = 9.0
def dangle(t, T=T_EDGE):
    """nobody keeps legs still that hang over the edge of something: one of them swings for a while and runs out, then the other one. (a shin is a pendulum: once to and fro in 1.2 s)"""
    def one(a, b, amp, ph): u = np.clip((t - a) / (b - a), 0, 1); return amp * np.sin(PI_ * u) ** 1.5 * np.sin(2 * PI_ * (t - a) / 1.18 + ph)
    return one(.5, 4.6, .24, 0) + one(6.9, 8.8, .09, 1.), one(3.3, 8.3, .30, .6)
def edge(say=False):
    if 'edge' in _L: return _L['edge']
    r = loop(SITS, 'tess', A0, A0 + T_EDGE, 1.2, (A0, 0, 0, 0), y=HIPS[1]); r.h[:] = HIPS + (r.h - r.h.mean(0)) * [.5, .3, .5]; quiet(r, ['hips'], .5); lean(r, [(0, .02)]); [r.bend(b, [(0, x, y, z)]) for b, x, y, z in (('hips', -.03, -.05, .03), ('spine', .0, 0, -.05), ('mid', .03, 0, -.04), ('chest', .07, .05, .02))]; aim(r, [(0, -.10, .34, .75)]); r.bend('head', [(0, 0, 0, .05)])        # (she leans on her left hand, and holds her head against that)
    a, b = dangle(r.t); va, vb = np.gradient(a, r.t), np.gradient(b, r.t); legs(r, {'L': (.02 - .10 * np.abs(a), a + .05, .40 - .05 * va, .24), 'R': (.06 - .10 * np.abs(b), b - .10, .50 - .05 * vb, .07)}); knee = {S: r.pt('shin' + S) for S in 'LR'}; D = acc(r.q); H = [hand(r, S, HANDS[S], np.ones(r.n)) for S in 'LR']
    F = r.fit(smooth=.12, hips=14, stiff=NEVER); [h(F) for h in H]
    for S in 'LR': [F.face(b + S, D[:, IX[b + S]], 1., 5) for b in ('thigh', 'shin', 'foot')]
    F.keep([x for x in LEGS if x[0][:4] in ('shin', 'foot')], ROOF, 20); r.grip((0, .12, .12)); r.solve(10, say); r.q[-1] = r.q[0]; r.h[-1] = r.h[0]; say and F.tell(r.t); _L['edge'] = r; return r
def way(r, K, hold=()):
    """somewhere at each moment: K = [(t, x, y, z)...]; between two of them it starts slowly and ends slowly"""
    K = np.array(K, float); o = np.broadcast_to(K[0, 1:], (r.n, K.shape[1] - 1)).copy()
    for a, b in zip(K[:-1], K[1:]): o += (b[1:] - a[1:]) * s3(a[0], b[0], r.t)[:, None]
    return o
def bump(r, *B):
    """up and down again: (from, to, how much)"""
    o = np.zeros(r.n)
    for a, b, k in B: o += k * np.sin(PI_ * np.clip((r.t - a) / (b - a), 0, 1)) ** 2
    return o
def leg(r, S, at, q, pole=(.16, .9, .55)):
    """an ankle there, the foot turned like that, and the knee up"""
    s = 1 if S == 'L' else -1; kn = limb(r, ('thigh' + S, 'shin' + S, 'foot' + S), at, q, [pole[0] * s, pole[1], pole[2]], np.ones(r.n)); return kn
ANK = .096
def onroof(z, x, up=0.): return [x, roof(z) + ANK + up, z]
def come(say=False):
    """she has slipped once. so she goes down to the edge the safe way: feet, behind, hands, feet, behind, hands. a look over it. and then the legs"""
    T = 4.5; E = edge(); r = Reel('tess', T); r.lay('mm_sit-ground-idle', [(0, 0), (2.9, T)], (0, 0, 0, 0)); e = E.X()[0]; eD = acc(E.q[:1])[0]
    Z = way(r, [(0, 1.30), (.36, 1.30), (.74, 1.68), (1.16, 1.68), (1.52, 2.05), (2.80, 2.05), (3.28, 2.49), (T, 2.49)])[:, 0]; x = way(r, [(0, .05), (.36, .05), (.74, .015), (1.16, .015), (1.52, .03), (2.80, .03), (3.28, 0), (T, 0)])[:, 0]; y = roof(Z) + .074 + bump(r, (.34, .76, .050), (1.14, 1.54, .055), (2.78, 3.30, .045)); r.h[:] = np.stack([x, y, Z], -1)
    # leaning back on her hands ; forward, to see how far down that is ; back again for the legs
    lean(r, [(0, .06), (.3, .16), (.72, -.02), (1.1, .14), (1.5, .0), (1.78, .30), (2.02, .52), (2.30, .50), (2.62, .02), (3.1, -.06), (3.5, .18), (T, .30)]); r.bend('chest', [(0, 0, 0, .03), (.5, .05, .05, -.03), (.95, 0, -.05, .04), (1.35, .05, .05, -.03), (1.9, .10, 0, 0), (2.7, 0, -.06, .05), (T, .05, 0, 0)])
    aim(r, [(0, .05, .30, .9), (.9, .0, .55, .9), (1.5, 0, .50, .9), (1.9, 0, .78, .9), (2.28, -.02, .80, .9), (2.5, -.05, .42, .9), (2.95, .05, .55, .9), (3.6, -.08, .36, .9), (T, -.10, .34, .8)])
    L, R = {}, {}; H = {}
    fl = lambda o: qm(RX(TILT), RY(o)); hung = {S: eD[IX['foot' + S]] for S in 'LR'}
    for S, sx, t0, zs, over in (('L', .17, 0., (1.84, 1.99, 2.38), 2.46), ('R', -.15, .13, (1.80, 1.94, 2.32), 2.60)):
        a = [(0, *onroof(zs[0], sx))]; a += [(.10 + t0, *onroof(zs[0], sx)), (.36 + t0, *onroof(zs[1], sx)), (.88 + t0, *onroof(zs[1], sx)), (1.14 + t0, *onroof(zs[2], sx)), (over, *onroof(zs[2], sx))]
        k = e[IX['foot' + S]]; P = way(r, a); up = bump(r, (.10 + t0, .36 + t0, .045), (.88 + t0, 1.14 + t0, .05)); P[:, 1] += up
        # over the edge: up, out, and down
        late = .10 if S == 'R' else 0.; c = keys([(over, *P[-1]), (over + .15, sx, 3.02, zs[2] + .17), (over + .30, sx, 2.905, 2.76 - late * .3), (2.98 + late, sx, 2.90, 2.79), (3.18 + late, sx * .97, 2.82, 3.02), (3.50 + late, k[0], k[1] + .01, k[2] + .05), (T, *k)], r.t); m = r.t >= over; P[m] = c[m]; dn = np.maximum(r.t - 3.42 - late, 0); sw = -.26 * np.exp(-dn / .42) * np.sin(2 * PI_ * dn / 1.1) * s3(0, .12, dn) * (1 - s3(T - .5, T - .05, r.t)); P[:, 2] += sw * .30; P[:, 1] += np.abs(sw) * .05
        pitch = keys([(0, -.05), (.10 + t0, -.05), (.24 + t0, -.22), (.38 + t0, -.02), (.88 + t0, 0), (1.0 + t0, -.22), (1.16 + t0, .0), (over - .05, 0), (over + .16, .16), (over + .32, -.26), (2.98 + late, -.20), (3.4 + late, .25), (T, 0)], r.t)[:, 0]; w = s3(3.0 + late, 3.5 + late, r.t); q = slerp(qm(np.broadcast_to(fl(.16 * np.sign(sx)), (r.n, 4)), RX(pitch)), np.broadcast_to(hung[S], (r.n, 4)), w); kn = leg(r, S, P, q); L[S] = (P, q, kn, (r.t < over) & (up < .004))
    for S, s, K in (('L', 1, [(0, .29, 1.06), (.70, .29, 1.06), (.96, .27, 1.52), (1.50, .27, 1.52), (1.76, .29, 1.90), (3.26, .29, 1.90), (3.58, HANDS['L'][0], HANDS['L'][2])]), ('R', -1, [(0, -.25, 1.02), (.82, -.25, 1.02), (1.06, -.26, 1.50), (1.62, -.26, 1.50), (1.90, -.25, 1.86), (3.42, -.25, 1.86), (3.84, HANDS['R'][0], HANDS['R'][2])])):
        w = way(r, K); p = np.stack([w[:, 0], roof(w[:, 1]), w[:, 1]], -1); gaps = [(a[0], b[0]) for a, b in zip(K[:-1], K[1:]) if a[1:] != b[1:]]; p[:, 1] += bump(r, *[(a, b, .07) for a, b in gaps]); k = 1 - np.maximum.reduce([((r.t > a + .02) & (r.t < b - .02)).astype(float) for a, b in gaps]); H[S] = (p, k, gaps)
    hs = []
    for S in 'LR': p, k, gaps = H[S]; hs.append(hand(r, S, p, k, out=.55 if S == 'L' else .45)); 
    F = r.fit(smooth=.09, hips=16, stiff=dict(spine=3, mid=3, chest=3, neck=3, head=3, clavL=1.6, clavR=1.6)); [h(F) for h in hs]
    for S in 'LR': P, q, kn, on = L[S]; F.pin('foot' + S, [0, 0, 0], P, np.where(on, 1., .35), 36); F.face('foot' + S, q, np.where(on, 1., .5), 4); F.pin('shin' + S, [0, 0, 0], kn, 1., 5)
    for S in 'LR':       # while it is in the air a hand goes where it goes: a little above the shingles
        p, k, gaps = H[S]; F.pin('hand' + S, [0, 0, 0], p + [0, .036, 0], 1 - k, 7)
    F.keep([x for x in LEGS if x[0][:4] in ('shin', 'foot')], ROOF, 16); F.keep([('hips', (d * .07, 0, -.03), .07) for d in (-1, 1)], ROOF, 10); r.grip((0, .12, .12)); r.solve(10, say, soft=False); w = s3(T - .8, T, r.t)
    r.q = cont(slerp(r.q, np.broadcast_to(E.q[:1], r.q.shape), np.broadcast_to(w[:, None], (r.n, NB)))); r.h += (E.h[:1] - r.h) * w[:, None]; say and F.tell(r.t); return r
def curve(r, K):
    """through places, at speeds: K = [(t, place, speed)...], for something that is thrown, hits, and comes to rest"""
    from scipy.interpolate import CubicHermiteSpline as CH; K = sorted(K, key=lambda k: k[0]); return CH([k[0] for k in K], [k[1] for k in K], [k[2] for k in K])(np.clip(r.t, K[0][0], K[-1][0]))
OFF, UP0, FAR = .92, .25, 1.32; TOP = (2.930, 2.90); DOWN = LAWN + .80; AIR = (UP0 + np.sqrt(UP0 ** 2 + 2 * 9.81 * (TOP[0] - DOWN))) / 9.81; HIT = OFF + AIR        # when nothing holds her any more, how fast up and forward ; how long it takes ; when she is down
def sat():
    """how she sits there afterwards: the whole of it, hips and all"""
    D, h, f = whole('mm_sit-ground-idle', 'tess'); return rel(D), h + [-.05, LAWN, 3.75], f
def drop(say=False):
    """forward on both hands, a last look, and off. what falls falls the way things fall. feet first, and the knees take most of it, and then her feet go on without her"""
    T = HIT + 2.0; E = edge(); r = Reel('tess', T); sq, sh, _ = sat(); u = r.t - HIT
    r.q[:] = E.q[np.minimum(np.arange(r.n), E.n - 1)]; r.h[:] = E.h[np.minimum(np.arange(r.n), E.n - 1)]; r.any[:] = True
    r.lay('mm_jump-land', [(0, .88), (.012, HIT), (.13, HIT + .115), (.26, HIT + .27)], (0, 0, 0, 0), fade=.34); r.lay('mm_sit-ground-idle', [(0, HIT + .10), (T - HIT - .10, T)], (0, 0, 0, 0), fade=.30)
    w = s3(.50, .84, r.t); r.h[:, 0] = way(r, [(0, E.h[0, 0]), (.3, E.h[0, 0]), (.8, .0), (HIT, -.02), (HIT + .3, -.05), (T, sh[0, 0])])[:, 0]
    a = r.t < OFF; z = curve(r, [(0, E.h[0, 2], 0), (.18, E.h[0, 2], 0), (.50, 2.60, .25), (OFF, TOP[1], FAR)]); y = curve(r, [(0, E.h[0, 1], 0), (.18, E.h[0, 1], 0), (.50, roof(2.61) + ON + .012, .05), (OFF, TOP[0], UP0)]); v = np.maximum(r.t - OFF, 0); z = np.where(a, z, TOP[1] + FAR * v); y = np.where(a, y, TOP[0] + UP0 * v - 9.81 / 2 * v * v); zl = TOP[1] + FAR * AIR; vl = UP0 - 9.81 * AIR; fl = sh[0, 1]
    b = u >= 0; y = np.where(b, curve(r, [(HIT, DOWN, vl), (HIT + .120, .285, -1.9), (HIT + .245, fl - .006, -1.5), (HIT + .262, fl - .014, 0), (HIT + .335, fl + .012, .0), (HIT + .44, fl, 0), (T, fl, 0)]), y); z = np.where(b, curve(r, [(HIT, zl, FAR), (HIT + .12, zl + .075, -.05), (HIT + .25, zl - .015, -.75), (HIT + .50, sh[0, 2] - .01, -.02), (HIT + .9, sh[0, 2], 0), (T, sh[0, 2], 0)]), z); r.h[:, 1], r.h[:, 2] = y, z
    lean(r, [(0, 0), (.15, .02), (.50, .42), (.74, .62), (OFF, .40), (OFF + .22, .12), (HIT - .1, .10), (HIT + .03, .22), (HIT + .14, .58), (HIT + .24, .30), (HIT + .36, -.20), (HIT + .47, -.34), (HIT + .78, .10), (HIT + 1.15, .02), (HIT + 1.6, 0), (T, 0)])
    r.bend('chest', [(0, 0, 0, 0), (.5, .10, 0, .03), (OFF, .05, .06, -.04), (HIT, 0, -.10, .05), (HIT + .15, .22, -.05, 0), (HIT + .30, .25, .05, 0), (HIT + .5, .10, .06, .03), (HIT + .9, 0, 0, 0), (T, 0, 0, 0)])
    # her eyes are where she is going ; down there her chin goes onto her chest, and the head comes last
    aim(r, [(0, -.10, .34, 0), (.16, -.08, .40, .8), (.45, 0, .85, .9), (OFF, 0, .95, .9), (HIT - .12, 0, .72, .9), (HIT + .06, .02, .70, .8), (HIT + .17, .05, .92, .8), (HIT + .34, .02, .42, .7), (HIT + .50, -.02, .02, .7), (HIT + .74, 0, .34, .7), (HIT + 1.1, .0, .22, .6), (T, 0, .1, 0)])
    D = acc(r.q); P = r.X(); eD = acc(E.q[:1])[0]; eP = E.X()[0]; sD = acc(sq[:1])[0]; sP = r.R.fk(acc(sq[:1]), sh[:1])[0]; out = []
    for S, s_, late, xa, za in (('L', 1, 0., .135, zl + .33), ('R', -1, .035, -.150, zl + .25)):
        i = IX['foot' + S]; hp = r.h; end = sP[i]; t1 = HIT + late; fl_ = LAWN + ANK
        rl = keys([(0, *(eP[i] - E.h[0])), (.40, *(eP[i] - E.h[0] + [0, .0, .02])), (.66, .11 * s_, -.50, .28), (OFF, .12 * s_, -.60, .17), (OFF + .20, .13 * s_, -.62 + .02 * s_, .12 - .05 * s_), (HIT - .16, .135 * s_, -.64, .22), (t1, .14 * s_, fl_ - DOWN, za - zl), (T, .14 * s_, fl_ - DOWN, za - zl)], r.t); p = hp + rl
        # where a foot has come down it stays, until there is no weight on it any more: then it slides on, as far as the grass lets it
        g = np.array([xa, fl_, za]); go = way(r, [(t1, *g), (HIT + .15, *g), (HIT + .40, xa * .6 + end[0] * .4, fl_, end[2] + .02), (T, xa * .6 + end[0] * .4, fl_, end[2] + .02)]); home = s3(HIT + .95, HIT + 1.5, r.t)[:, None]; go = go * (1 - home) + end * home; go[:, 1] += bump(r, (HIT + .20 + late, HIT + .70 + late * 2, .085 if S == 'L' else .060)); k = (r.t >= t1)[:, None]; p = np.where(k, go, p)
        # (the last bit of the way is a straight one: this foot comes down a moment after the other)
        m = ((r.t < t1) & (r.t > t1 - .10))[:, None]; near = s3(t1 - .10, t1 - .005, r.t)[:, None]; p = np.where(m, p * (1 - near) + (g + np.stack([0 * u, -vl * .86 * np.maximum(t1 - r.t, 0), 0 * u], -1)) * near, p)
        pit = keys([(0, 0), (.4, 0), (.8, .42), (OFF + .25, .50), (HIT - .12, .34), (t1, .16), (t1 + .05, .0), (HIT + .18, -.06), (HIT + .36 + late, -.62), (HIT + .62 + late, -.10), (HIT + .9, -.02), (T, 0)], r.t)[:, 0]; q0 = qm(RY(np.full(r.n, .16 * s_)), RX(pit)); q = slerp(np.broadcast_to(eD[i], (r.n, 4)), q0, s3(.35, .80, r.t)); q = slerp(q, np.broadcast_to(sD[i], (r.n, 4)), s3(HIT + .5, HIT + 1.3, r.t)); kn = leg(r, S, p, q, (.22, .9, .6)); out.append((S, p, q, kn, t1))
    # hands: on the edge, pushing ; then up and out, as far as the air takes them ; when everything else has stopped they still go down ; and then they look for the ground behind her
    H, air = [], []
    for S, s_, d in (('L', 1, 0.), ('R', -1, -.05)):
        i = IX['hand' + S]; k0 = (r.t < .16) if S == 'L' else (r.t < .27); ta, tb = (.38, OFF - .02) if S == 'L' else (.47, OFF); k1 = (r.t > ta) & (r.t < tb); ed = np.array([.265 * s_, roof(2.655) + .036, 2.655]); end = sP[i]; t2 = HIT + (.33 if S == 'L' else .285); k2 = r.t >= t2; h_ = lambda t: r.h[np.argmin(np.abs(r.t - t))]
        W_ = [(0, *(HANDS[S] + [0, .036, 0])), (.16 if S == 'L' else .27, *(HANDS[S] + [0, .036, 0])), ((.27 if S == 'L' else .37), *(HANDS[S] * .4 + ed * .6 + [0, .07, 0])), (ta, *ed), (tb, *ed)] + [(t, *(h_(t) + o)) for t, o in ((OFF + .14, [.38 * s_, .12 + d, -.26]), (OFF + .32, [.52 * s_, .38 + d, -.14 + d]), (HIT - .12, [.55 * s_, .47 + d, .06 + d]), (HIT + .05, [.52 * s_, .34 + d, .14 + d]))] + [(HIT + .15, .46 * s_, .30 + d, zl + .02 + d), (t2, *end), (T, *end)]
        to = keys(W_, r.t); k = (k0 | k1 | k2).astype(float); q = np.broadcast_to(flat(S, .30), (r.n, 4)).copy(); q[r.t > HIT - .1] = sD[i]; s1 = 1 - k; H.append(hand(r, S, to - [0, .036, 0], k, out=q)); air.append((S, to, 1 - k))
    F = r.fit(smooth=.045, hips=40, stiff=dict(spine=3, mid=3, chest=3, neck=3, head=3, clavL=1.6, clavR=1.6, uarmL=.3, uarmR=.3, farmL=.3, farmR=.3)); [h(F) for h in H]; [F.pin('hand' + S, [0, 0, 0], to, k, 9) for S, to, k in air]
    for S, p, q, kn, t1 in out: on = (r.t >= t1) | (r.t < .3); F.pin('foot' + S, [0, 0, 0], p, np.where(on, 1., .30), 36); F.face('foot' + S, q, np.where(on, 1., .5), 4); F.pin('shin' + S, [0, 0, 0], kn, 1., 4)
    F.keep([x for x in LEGS if x[0][:4] in ('shin', 'foot', 'thig')], ROOF, 16); F.keep([(b + S, o, k) for S in 'LR' for b, o, k in (('farm', (0, -.1, 0), .03), ('farm', (0, 0, 0), .04), ('hand', (0, -.05, 0), .02))] + [x for x in LEGS if x[0][:4] in ('shin', 'foot')], boxes([], [(np.array([0, 1., 0]), LAWN, lambda p: p[:, 2] > 2.85)]), 16)
    r.grip((0, .12, .12), (.5, .30, .30), (OFF, .3, .3), (OFF + .2, .25, .2), (HIT, .2, .3), (HIT + .3, .05, .05), (T, .12, .12)); r.solve(12, say, soft=False); w = s3(HIT + 1.0, T, r.t); m = np.minimum(np.arange(r.n), 10 ** 6)
    r.q = cont(slerp(r.q, np.broadcast_to(sq[:1], r.q.shape), np.broadcast_to(w[:, None], (r.n, NB)))); r.h += (sh[:1] - r.h) * w[:, None]; w0 = 1 - s3(0, .15, r.t); r.q = cont(slerp(r.q, E.q[:r.n], np.broadcast_to(w0[:, None], (r.n, NB)))); r.h += (E.h[:r.n] - r.h) * w0[:, None]; r.fps = 60; say and F.tell(r.t); say and print('   off at', round(OFF, 2), 'down at', round(HIT, 3), 'as fast as', round(vl, 1)); return r
# ---- and up again: two of them, and their right hands are in the same place at the same time. Josie stands at HERE and looks at the house
HERE = np.array([-.05, LAWN, 4.80]); TU = 3.5; TAKE, PULL, UPTO = .98, 1.32, 2.10
GRASP = [(0, -.05, .74, 4.24), (.55, -.05, .735, 4.235), (TAKE, -.05, .75, 4.22), (PULL - .05, -.05, .755, 4.225), (PULL + .20, -.05, .85, 4.40), (PULL + .45, -.05, .99, 4.48), (UPTO, -.04, 1.05, 4.49), (UPTO + .25, -.03, 1.03, 4.48), (TU, -.03, 1.0, 4.46)]
def grasp(r): return keys(GRASP, r.t)
def palmside(R, S='R'): kk = un(R.W['pinky1' + S] - R.W['index1' + S]); fd = un(R.W['middle2' + S] - R.W['middle1' + S]); return un(np.cross(kk, fd) * (1 if S == 'L' else -1))
def clasp(r, to, f, p, k):
    """her right hand in the other one's: where, which way the fingers go, where the palm looks"""
    S = 'R'; o = r.R.mid1[S] * .66 + palmside(r.R) * .020; q = cont(np.broadcast_to(palm(S, f, p), (r.n, 4)).copy()); w = np.convolve(np.pad(k, 15, 'edge'), np.hanning(31) / np.hanning(31).sum(), 'valid'); el = limb(r, ('uarmR', 'farmR', 'handR'), to - rotv(q, np.broadcast_to(o, to.shape)), q, [-.55, -.75, -.25], w); return lambda F: (F.pin('handR', o, to, k, 40), F.face('handR', q, k, 4), F.pin('farmR', [0, 0, 0], el, k, 3))
GONE_ = TU - .95
def up(say=False):
    """she looks at the hand, and takes it. feet under her, weight forward over them, and then it goes by itself: a little too fast, so that one foot has to come after"""
    r = Reel('tess', TU); sq, sh, _ = sat(); sD = acc(sq[:1])[0]; sP = r.R.fk(acc(sq[:1]), sh[:1])[0]; r.lay('mm_sit-ground-idle', [(0, 0), (1.5, 1.5)], (0, 0, 0, 0)); r.lay('f_crouch_out', [(.15, 1.30), (.95, 1.78), (1.55, 2.30), (2.55, TU)], (2.4, 0, 0, 0), fade=.45)
    z = way(r, [(0, sh[0, 2]), (.95, sh[0, 2]), (1.0, sh[0, 2]), (1.5, 3.76), (TU, 3.76)])[:, 0]; z = curve(r, [(0, sh[0, 2], 0), (.95, sh[0, 2], 0), (PULL, 3.71, .22), (PULL + .30, 3.86, .55), (PULL + .58, 3.985, .34), (UPTO, 4.06, .22), (UPTO + .40, 4.10, 0), (TU, 4.09, 0)]); top = r.R.H + LAWN; y = curve(r, [(0, sh[0, 1], 0), (1.10, sh[0, 1], 0), (PULL, sh[0, 1] + .035, .55), (PULL + .30, .36, 1.35), (PULL + .58, .70, .95), (UPTO + .02, top - .012, .10), (UPTO + .25, top - .022, -.04), (UPTO + .6, top - .010, 0), (TU, top - .010, 0)])
    x = way(r, [(0, sh[0, 0]), (1.0, sh[0, 0]), (1.7, -.055), (2.2, -.05), (2.6, -.06), (TU, -.05)])[:, 0]; r.h[:] = np.stack([x, y, z], -1); r.any[:] = True
    lean(r, [(0, 0), (.35, .04), (TAKE, .34), (PULL - .1, .46), (PULL + .25, .62), (PULL + .55, .34), (UPTO, .03), (UPTO + .35, .0), (TU, 0)]); r.bend('chest', [(0, 0, 0, 0), (.45, 0, .05, 0), (TAKE, .04, .30, .04), (PULL + .2, .05, .26, .05), (UPTO, .0, .16, 0), (TU - .5, 0, 0, 0), (TU, 0, 0, 0)])
    aim(r, [(0, 0, .0, .7), (.30, .0, .03, .85), (.62, 0, .06, .85), (TAKE + .1, 0, -.15, .85), (PULL + .1, 0, -.02, .85), (PULL + .45, 0, .16, .8), (UPTO, .0, .12, .8), (UPTO + .5, 0, .02, .8), (TU, 0, .02, .7)])
    out = []
    for S, s_, a, b, c, far in (('L', 1, .42, .74, None, [.085, 3.985]), ('R', -1, .66, .96, UPTO - .18, [-.175, 4.03])):
        i = IX['foot' + S]; g0 = sP[i]; g1 = np.array([far[0], LAWN + ANK, far[1]]); K = [(0, *g0), (a, *g0), (b, *g1)]; ups = [(a, b, .055)]
        if c: g2 = np.array([-.155, LAWN + ANK, 4.20]); K += [(c, *g1), (c + .30, *g2)]; ups.append((c, c + .30, .075)); K.append((TU, *g2))
        else: K.append((TU, *g1))
        p = way(r, K) ; lift = bump(r, *ups); p[:, 1] += lift; heel = keys([(0, 0), (PULL - .05, 0), (PULL + .2, .10 if S == 'L' else .22), (PULL + .5, .02 if S == 'L' else .16), (UPTO - .1, 0 if S == 'L' else .30), (UPTO + .05, 0), (TU, 0)], r.t)[:, 0]; p[:, 1] += np.sin(heel) * .11; q = qm(RY(np.full(r.n, (.20 if S == 'L' else -.16))), RX(heel - .5 * lift)); q = slerp(np.broadcast_to(sD[i], q.shape), q, s3(a, b, r.t)); kn = leg(r, S, p, q, (.30, .75, .75)); out.append((S, p, q, kn, lift < .004))
    H = grasp(r); k = ((r.t >= TAKE) & (r.t <= GONE_)).astype(float); f = np.stack([.10 + 0 * r.t, keys([(0, .1), (.5, .25), (TAKE, .38), (PULL + .4, .18), (UPTO, -.05), (TU, -.2)], r.t)[:, 0], 0 * r.t + .9], -1); hr = clasp(r, H, f, np.broadcast_to([1., -.10, 0], f.shape), k)
    st = lambda S: sP[IX['hand' + S]] - [0, .036, 0]; h0 = [hand(r, 'R', st('R'), (r.t < .36).astype(float), out=sD[IX['handR']]), hand(r, 'L', st('L') , (r.t < PULL - .02).astype(float), out=sD[IX["handL"]])]; w = s3(.30, TAKE, r.t)[:, None]; pR = (st('R') + [0, .036, 0]) * (1 - w) + (H - [0, .02, .09]) * w + np.stack([0 * r.t - .05, .10 + 0 * r.t, 0 * r.t], -1) * (4 * w * (1 - w))
    F = r.fit(smooth=.085, hips=22, stiff=dict(spine=3, mid=3, chest=3, neck=3, head=3, clavL=1.4, clavR=1.2)); hr(F); [h(F) for h in h0]; F.pin('handR', [0, 0, 0], pR, ((r.t >= .36) & (r.t < TAKE)).astype(float), 7)
    for S, p, q, kn, on in out: F.pin('foot' + S, [0, 0, 0], p, np.where(on, 1., .5), 36); F.face('foot' + S, q, np.where(on, 1., .5), 4); F.pin('shin' + S, [0, 0, 0], kn, 1., 4)
    F.keep([(b + S, o, k) for S in 'LR' for b, o, k in (('farm', (0, -.1, 0), .03), ('farm', (0, 0, 0), .04), ('hand', (0, -.05, 0), .02))], boxes([], [(np.array([0, 1., 0]), LAWN, lambda p: p[:, 2] > 2.85)]), 16)
    r.grip((0, .12, .12), (.5, .12, .25), (TAKE - .1, .12, .30), (TAKE + .12, .12, .72), (PULL + .3, .3, .78), (GONE_, .5, .6), (GONE_ + .3, .5, .4), (TU, .5, .5)); r.solve(12, say); w0 = 1 - s3(0, .2, r.t); r.q = cont(slerp(r.q, np.broadcast_to(sq[:1], r.q.shape), np.broadcast_to(w0[:, None], (r.n, NB)))); r.h += (sh[:1] - r.h) * w0[:, None]; say and F.tell(r.t); return r
def pulled(say=False):
    """the same, counted from the lawn"""
    r = up(say); r.h[:, 1] -= LAWN; return r
def pull(say=False):
    """Josie. a hand, down to where she can reach it ; and then her whole weight goes back, one foot behind her, and the arm is only the rope"""
    r = Reel('josie', TU); r.lay('f_idle_neutral_01', [(1.0, 0), (1.0 + TU, TU)], (1.0, 0, 0, 0)); loc = lambda p: np.stack([HERE[0] - p[:, 0], p[:, 1] - HERE[1], HERE[2] - p[:, 2]], -1); X0 = r.X(); D0 = acc(r.q); h0 = r.h[:1].copy()
    r.h[:] = h0 + np.stack([way(r, [(0, 0), (.1, 0), (.62, .035), (PULL - .1, .03), (PULL + .35, -.02), (UPTO, -.01), (TU, 0)])[:, 0], keys([(0, 0), (.12, -.002), (.55, -.085), (TAKE, -.10), (PULL, -.135), (PULL + .30, -.155), (PULL + .60, -.085), (UPTO, -.03), (UPTO + .5, -.008), (TU, -.006)], r.t)[:, 0], keys([(0, 0), (.15, -.004), (.60, .04), (TAKE, .05), (PULL, .01), (PULL + .28, -.055), (PULL + .55, -.09), (UPTO, -.10), (UPTO + .45, -.085), (2.95, .07), (TU, .085)], r.t)[:, 0]], -1)
    lean(r, [(0, 0), (.12, .02), (.58, .50), (TAKE, .53), (PULL - .02, .34), (PULL + .26, -.14), (PULL + .55, -.20), (UPTO, -.04), (UPTO + .5, .02), (TU, 0)]); r.bend('chest', [(0, 0, 0, 0), (.55, .06, .28, .03), (TAKE, .06, .30, .03), (PULL + .3, 0, .10, 0), (UPTO, 0, .06, 0), (TU - .4, 0, 0, 0), (TU, 0, 0, 0)])
    aim(r, [(0, 0, .46, .8), (.5, 0, .50, .85), (TAKE, 0, .58, .85), (PULL + .2, 0, .36, .85), (UPTO, 0, .02, .85), (TU, 0, .0, .7)])
    out = []
    for S, s_ in (('L', 1), ('R', -1)):
        i = IX['foot' + S]; g0 = X0[0, i]; q0 = D0[0, i]; a, b, g1 = (.16, .46, g0 + [.01, 0, .20]) if S == 'L' else (PULL - .06, PULL + .20, g0 + [-.02, 0, -.27]); g2 = g1 if S == 'L' else g0 + [-.01, 0, .10]; p = way(r, [(0, *g0), (a, *g0), (b, *g1), (2.60, *g1), (2.94, *g2), (TU, *g2)]); lift = bump(r, (a, b, .055), *([] if S == 'L' else [(2.60, 2.94, .05)])); p[:, 1] += lift; heel = keys([(0, 0), (.3, 0), (.62, .0 if S == 'L' else .20), (PULL - .08, .02 if S == 'L' else .28), (PULL + .2, 0 if S == 'L' else .05), (PULL + .4, 0), (TU, 0)], r.t)[:, 0]; p[:, 1] += np.sin(heel) * .10; q = qm(np.broadcast_to(q0, (r.n, 4)), RX(heel + .4 * lift)); kn = leg(r, S, p, q, (.10, .15, 1.)); out.append((S, p, q, kn, lift < .004))
    H = loc(grasp(r)); k = ((r.t >= TAKE - .42) & (r.t <= GONE_)).astype(float); f = np.stack([.10 + 0 * r.t, -keys([(0, .3), (.5, .55), (TAKE, .48), (PULL + .4, .18), (UPTO, -.05), (TU, .6)], r.t)[:, 0], 0 * r.t + .9], -1); hr = clasp(r, H, f, np.broadcast_to([1., .10, 0], f.shape), k)
    F = r.fit(smooth=.10, hips=18, stiff=dict(spine=2.5, mid=2.5, chest=2.5, neck=3, head=3, clavL=1.6, clavR=1.1)); hr(F)
    for S, p, q, kn, on in out: F.pin('foot' + S, [0, 0, 0], p, np.where(on, 1., .5), 36); F.face('foot' + S, q, np.where(on, 1., .5), 4); F.pin('shin' + S, [0, 0, 0], kn, 1., 3)
    r.grip((0, .5, .5), (.5, .5, .22), (TAKE - .05, .5, .25), (TAKE + .12, .5, .72), (PULL + .3, .6, .78), (GONE_, .5, .6), (GONE_ + .3, .5, .4), (TU, .5, .5)); r.solve(12, say); say and F.tell(r.t); return r
# ---- "I've got you." arms out, knees soft, and she means it. until somebody lets go of the roof
CATCH = {'L': ([.225, 1.13, .335], [.12, .16, 1.], [-.25, 1., -.12]), 'R': ([-.245, 1.05, .315], [-.20, .04, 1.], [.30, 1., 0.])}; SHIELD = {'L': ([.130, 1.440, .345], [-.34, 1., -.05], [.25, .05, 1.]), 'R': ([-.105, 1.335, .400], [.40, 1., .05], [-.05, -.05, 1.])}; T_CATCH = 4.8; FEET = {'L': [.02, 0, .10], 'R': [-.03, 0, -.07]}
def stands_(r, off=1.0): r.lay('f_idle_neutral_01', [(off, 0), (off + r.t[-1], r.t[-1])], (off, 0, 0, 0)); return r.X(), acc(r.q), r.h[:1].copy()
def soles(r, out, w=36):
    """out: (side, where its ankle is, how it is turned, the knee, whether it stands)"""
    F = r.F_
    for S, p, q, kn, on in out: F.pin('foot' + S, [0, 0, 0], p, np.where(on, 1., .5), w); F.face('foot' + S, q, np.where(on, 1., .5), 4); F.pin('shin' + S, [0, 0, 0], kn, 1., 3)
def ready(say=False):
    """a loop: she shifts from one foot to the other, and her hands measure it"""
    if 'ready' in _L: return _L['ready']
    r = loop('f_idle_neutral_01', 'josie', 1.0, 1.0 + T_CATCH, 1.0, (1.0, 0, 0, 0)); X0, D0, h0 = r.X(), acc(r.q), r.h[:1].copy(); quiet(r, ['hips'], .4); ph = 2 * PI_ * r.t / T_CATCH; sw = np.sin(2 * ph); r.h[:] = h0 + np.stack([.026 * sw, -.062 + .007 * np.cos(4 * ph) + .004 * np.sin(ph), .030 + .006 * np.sin(ph + 1)], -1)
    lean(r, [(0, .05)]); r.bend('chest', [(0, -.10, 0, 0)]); r.bend('hips', [(0, 0, 0, 0)]); aim(r, [(0, 0, -.50, .8)]); out = []
    for S, s_ in (('L', 1), ('R', -1)): g = X0[0, IX['foot' + S]] + FEET[S]; p = np.broadcast_to(g, (r.n, 3)); q = qm(np.broadcast_to(D0[0, IX['foot' + S]], (r.n, 4)), RY(np.full(r.n, .10 * s_))); out.append((S, p, q, leg(r, S, p, q, (.20, .10, 1.)), np.ones(r.n, bool)))
    hs = []
    for S, s_ in (('L', 1), ('R', -1)): c, f, pm = CATCH[S]; to = np.array(c) + np.stack([.5 * (r.h[:, 0] - h0[0, 0]) + .006 * np.sin(ph + s_), .016 * np.sin(2 * ph + .7 * s_) + .010 * np.sin(ph), .012 * np.cos(ph + s_)], -1); q = np.broadcast_to(palm(S, f, pm), (r.n, 4)); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), to, q, [s_ * .55, -.85, -.35], np.ones(r.n)); hs.append((S, to, q, el))
    F = r.F_ = r.fit(smooth=.12, hips=16, stiff=dict(spine=3, mid=3, chest=3, neck=3, head=3, clavL=1.4, clavR=1.4)); soles(r, out); [(F.pin('hand' + S, [0, 0, 0], to, 1., 26), F.face('hand' + S, q, 1., 3), F.pin('farm' + S, [0, 0, 0], el, 1., 5)) for S, to, q, el in hs]; r.grip((0, .30, .24)); r.solve(10, say); r.q[-1] = r.q[0]; r.h[-1] = r.h[0]; say and F.tell(r.t); _L['ready'] = r; return r
T_DUCK = 2.7; B1, B2, B3 = (.13, .34), (.32, .55), (.66, .86)        # three steps back: the right foot, the left one, and the right one once more
def duck(say=False):
    """for a tenth of a second she really would have. counted from the moment Tess lets go. then it is two long steps back, and behind both arms; and when nothing hits her she has a look at what there is to see"""
    E = ready(); r = Reel('josie', T_DUCK); X0, D0, h0 = stands_(r); eX = E.X()[0]; eD = acc(E.q[:1])[0]; BACK = -.70
    hz = curve(r, [(0, E.h[0, 2], 0), (.12, E.h[0, 2] + .005, -.25), (.34, -.27, -1.65), (.55, -.58, -1.05), (.74, -.70, -.15), (.95, -.725, 0), (1.5, BACK, 0), (T_DUCK, BACK, 0)]); hy = keys([(0, E.h[0, 1]), (.14, E.h[0, 1] - .022), (.36, h0[0, 1] - .085), (.58, h0[0, 1] - .105), (.76, h0[0, 1] - .135), (1.02, h0[0, 1] - .118), (1.55, h0[0, 1] - .030), (2.1, h0[0, 1] - .006), (T_DUCK, h0[0, 1] - .004)], r.t)[:, 0]; hx = keys([(0, E.h[0, 0]), (.20, .028), (.44, -.030), (.70, .016), (1.2, -.012), (1.9, .004), (T_DUCK, 0)], r.t)[:, 0]; r.h[:] = np.stack([hx, hy, hz], -1); r.any[:] = True
    lean(r, [(0, .05), (.12, .02), (.34, -.14), (.55, .02), (.74, .30), (1.0, .28), (1.5, .08), (2.0, 0), (T_DUCK, 0)]); r.bend('chest', [(0, -.10, 0, 0), (.34, -.04, -.08, .03), (.72, .16, .26, .05), (1.0, .14, .22, .04), (1.5, .03, .05, 0), (2.1, 0, 0, 0), (T_DUCK, 0, 0, 0)])
    aim(r, [(0, 0, -.50, .8), (.16, 0, -.42, .85), (.42, .10, -.05, .85), (.70, .62, .30, .9), (.98, .60, .32, .9), (1.30, .22, .16, .9), (1.62, .02, .38, .9), (T_DUCK, 0, .42, .8)]); out = []
    for S, s_, steps in (('L', 1, [(B2, -.46, .070)]), ('R', -1, [(B1, -.60, .065), (B3, -.80, .045)])):
        i = IX['foot' + S]; g = eX[i].copy(); K = [(0, *g)]; ups = []
        for (a, b), z, u in steps: n = np.array([X0[0, i, 0] + s_ * .015, X0[0, i, 1], X0[0, i, 2] + z]); K += [(a, *g), (b, *n)]; g = n; ups.append((a, b, u))
        K.append((T_DUCK, *g)); p = way(r, K); lift = bump(r, *ups); p[:, 1] += lift; toe = bump(r, *[(a + .01, b + .10, .42) for a, b, _ in ups]); p[:, 1] += np.sin(toe) * .07; q0 = qm(np.broadcast_to(D0[0, i], (r.n, 4)), RY(np.full(r.n, .10 * s_))); q = qm(q0, RX(toe)); kn = leg(r, S, p, q, (.12, .15, 1.)); out.append((S, p, q, kn, (lift < .004)))
    hs = []
    for S, s_, d in (('L', 1, 0.), ('R', -1, .05)):
        c, f, pm = CATCH[S]; c2, f2, pm2 = SHIELD[S]; c = eX[IX['hand' + S]]; z = hz - E.h[0, 2]; P = keys([(0, *c), (.11 + d, c[0], c[1] + .03, c[2] + .01), (.34 + d, s_ * .25, 1.28, .33), (.62 + d, c2[0], c2[1] - .09, c2[2] + .03), (.98 + d, c2[0], c2[1] - .09, c2[2] + .04), (1.36 + 2.2 * d, c2[0] + s_ * .06, 1.20 - .02 * s_, .30), (1.85 + 2.2 * d, s_ * .21, .88, .14), (T_DUCK, s_ * .21, .80, .05)], r.t); P[:, 2] += z
        qa, qb = (np.broadcast_to(palm(S, u, v), (r.n, 4)) for u, v in ((f, pm), (f2, pm2))); q = slerp(qa, qb, s3(.12 + d, .50 + d, r.t)); w = 1 - s3(1.25 + 3 * d, 1.85 + 3 * d, r.t); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), P, q, [s_ * .75, -.75, -.10], w); hs.append((S, P, q, el, w))
    F = r.F_ = r.fit(smooth=.075, hips=20, stiff=dict(spine=2.5, mid=2.5, chest=2.5, neck=3, head=3, clavL=1.2, clavR=1.2)); soles(r, out); [(F.pin('hand' + S, [0, 0, 0], P, w, 16), F.face('hand' + S, q, w, 2.5), F.pin('farm' + S, [0, 0, 0], el, w, 4)) for S, P, q, el, w in hs]
    F.apart and None; r.grip((0, .30, .24), (.12, .30, .24), (.40, .10, .10), (.62, .30, .34), (1.0, .34, .40), (1.6, .5, .5), (T_DUCK, .5, .5)); r.solve(12, say); w0 = 1 - s3(0, .12, r.t); r.q = cont(slerp(r.q, np.broadcast_to(E.q[:1], r.q.shape), np.broadcast_to(w0[:, None], (r.n, NB)))); r.h += (E.h[:1] - r.h) * w0[:, None]; say and F.tell(r.t); return r
PLACE = [((0, 3.28, 0), (0, 2.76, 2.72)), ((0, 2.78, 2.72), (0, 2.78, 2.82)), ((0, 2.78, 2.82), (0, 2.70, 2.82)), ((0, 2.70, 2.82), (0, 2.64, 2.69)), ((0, 2.64, 2.69), (0, 2.64, 1.2)), ((-1, 2.78, 2.82), (1, 2.78, 2.82)), ((-1, 2.70, 2.82), (1, 2.70, 2.82)), ((0, LAWN, 2.9), (0, LAWN, 6)), ((-2, LAWN, 3.7), (2, LAWN, 3.7))]
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or ['edge']:
        t0 = time.time(); r = globals()[n](True); print(n, round(time.time() - t0, 1), 's', r.n); v = dict(edge=(12, lambda t: (0, 2.95, 2.55), 1.9), come=(30, lambda t: (0, 3.1, 2.1), 2.2), drop=(40, lambda t: (0, 1.55, 3.4), 3.6), ready=(12, lambda t: (0, .85, .1), 2.1), duck=(30, lambda t: (0, .85, -.25), 2.3), up=(30, lambda t: (0, .75, 3.95), 2.1), pull=(30, lambda t: (0, .8, .2), 2.1)).get(n, (30, None, 2.3)); sheet(r, os.environ.get('OUT', './') + 'o_r_' + n + '.png', np.linspace(0, r.t[-1], v[0]), lambda i: PLACE, 10 if v[0] > 12 else 6, (196, 230), ('side', 'front'), v[1], v[2])
