"""window.py: Tess at her window and on the grass below it, with movements made for games (Rocketbox and mesh2motion), each of them whole. where things are: x from the middle of her window, y up, z to the street, from the outside of the wall.
how she gets from the one to the other (down the shingles, a look over the edge, the drop) has been fitted to the house: t_roof.py. opening the window is heard, and seen in Josie's face"""
import sys, io, contextlib, numpy as np, rig as RG, pack, m2m; from rig import *; from fit import Fit; from cut import own, boxes
FL, SILL, SL = 2.95, 3.545, .1912; roof = lambda z: 3.28 - z * SL; LAWN = -.03; WHO = 'tess'; R = RG.rig(WHO); HZ = 30
NR = np.array([0, 1, SL]); nr = np.linalg.norm(NR)
WALL = [(-3, 3, FL - .5, SILL, -.14, 0, '+y-z'), (-.7, .7, 3.2, SILL, 0, .15, '+y+z'), (-3, 3, 4.46, 6, -.14, 0, '-y-z+z'), (-3, -.51, SILL, 6, -.14, 0, '+x'), (.51, 3, SILL, 6, -.14, 0, '-x'), (-.72, -.56, SILL, 6, 0, .07, '+x+z'), (.56, .72, SILL, 6, 0, .07, '-x+z'), (-3, 3, 2, FL, -3, -.14, '+y')]
ROOF = [(NR, 3.28 / nr, lambda p: (p[:, 2] > 0) & (p[:, 2] < 2.78) & (p[:, 1] > 2.5))]; EDGE = [(-3, 3, 2.5, 2.78, 2.6, 2.82, '+y+z')]; ONLAWN = [(np.array([0, 1., 0]), LAWN, lambda p: p[:, 2] > 2.85)]
TB = [('head', (0, .09, 0), .112), ('head', (0, .05, -.10), .085), ('chest', (.06, .09, -.06), .115), ('chest', (-.06, .09, -.06), .115), ('mid', (0, .05, -.02), .115), ('spine', (0, .03, -.02), .115)]
LEGS = [(n + S, o, r) for S in 'LR' for n, o, r in (('thigh', (0, -.1, 0), .075), ('thigh', (0, -.2, 0), .072), ('thigh', (0, -.3, 0), .064), ('shin', (0, 0, .01), .06), ('shin', (0, -.1, -.01), .05), ('shin', (0, -.2, -.01), .05), ('shin', (0, -.3, -.01), .045), ('foot', (0, -.068, -.03), .03), ('foot', (0, -.02, .0), .04), ('toe', (0, .02, .01), .02), ('toe', (0, .015, .045), .015))]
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
def at(hip, x=0, y=0, z=0): return hip + [x, y, z]
PALM = .034
def onsill(q, h, z):
    """as high as it takes for her hands to lie on the sill"""
    P_ = R.fk(acc(q[:, :NB]), h); y = np.minimum(P_[:, IX['handL'], 1], P_[:, IX['handR'], 1]); return at(h - [h[0, 0], 0, h[0, 2]], 0, SILL + PALM - np.percentile(y, 20), z)
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1)); A, B, SILLZ = .55, 2.2, .02
PLACE = boxes([w for w in WALL if w[3] != FL] + [(-3, 3, 4.41, 6, -.11, -.03, '-y-z+z')] + EDGE, ROOF + ONLAWN)
def tips(q, h):
    """where the tips of her middle fingers are"""
    D = acc(q[:, :NB]); P = R.fk(D, h); o = {}
    for S in 'LR':
        r, p, last = D[:, IX['hand' + S]], P[:, IX['hand' + S]], 'hand' + S
        for i in (1, 2, 3): b = f'middle{i}{S}'; p = p + rotv(r, R.W[b] - R.W[last]); r = qm(r, q[:, NB + pack.HAND.index(b)]); last = b
        o[S] = p + rotv(r, (R.W['middle3' + S] - R.W['middle2' + S]) * .8)
    return o, P
def climb(edge=-.33, hips=3., smooth=.18, n=20, tip=.008, thick=.012, over=(.18, .54), arc=.022, fingers=.045, belly=.02):
    """'ledge-climb-up', from where she leans over the edge to where she squats on it. the edge is her window sill; fingertips and shoes lie on it and do not slide. belly: her thighs stay out of her own stomach (it was made for somebody thinner).
    it is seen from the lawn, where the porch roof stands in front of everything below the sill. so her legs move as the animator made them, and a knee goes through the wall down there, where nobody can look: lifting them over it instead twists them"""
    q0, h0, _ = quat('ledge-climb-up', a=A, b=B); h0 = at(h0, 0, SILL - 1.97, edge - .07); t = np.arange(len(q0)) / HZ; F = Fit(R, q0[:, :NB], h0, HZ, hips=hips, smooth=smooth); on = lambda a, b, e=.10: ss((t - a + e) / e) * ss((b + e - t) / e); T, P0 = tips(q0, h0); D0 = acc(q0[:, :NB]); a = A - .87
    for S in 'LR':
        # her fingertips: they hold the inner edge first, go over to the top of the sill close above the wood while she pushes herself up, and lie there until she squats (.80, counted from .87 of the recording)
        w, f = P0[:, IX['hand' + S]], T[S]; k = (t + a > .40) & (t + a < .76); i0 = int(round(over[0] * HZ)); u = ss((t - over[0]) / (over[1] - over[0])); go = np.stack([f[i0, 0] + (f[k, 0].mean() - f[i0, 0]) * u, np.maximum(f[i0, 1], SILL) * (1 - u) + (SILL + tip) * u + arc * np.sin(np.pi * u) ** 2, f[i0, 2] + (SILLZ - f[i0, 2]) * u], -1)
        on_ = on(over[0], .79 - a); F.pin('hand' + S, [0, 0, 0], w - f + go, on_, 30); F.face('hand' + S, D0[:, IX['hand' + S]], on_, 2)
    for S, at_ in (('R', .66), ('L', 1.10)):
        i = IX['toe' + S]; m = t + a >= at_; to = np.broadcast_to(P0[m, i].mean(0), P0[:, i].shape).copy(); to[:, 1] = SILL + R.W['toe' + S][1] + .004; to[:, 2] = np.minimum(to[:, 2], .07); F.pin('toe' + S, [0, 0, 0], to, on(at_ - a, 9), 30)
    F.keep(TB, PLACE); F.apart(*own(WHO)[:2])
    F.apart([(x + S, o, r) for S in 'LR' for x, o, r in (('farm', (0, -.06, 0), .045), ('farm', (0, -.14, 0), .04), ('farm', (0, -.20, 0), .035), ('hand', (0, -.03, 0), fingers), ('hand', (0, -.09, 0), fingers))], [(x + S, o, r + thick) for S in 'LR' for x, o, r in (('thigh', (0, -.22, 0), .07), ('thigh', (0, -.30, 0), .066), ('thigh', (0, -.38, .01), .062), ('shin', (0, -.06, 0), .055))])
    F.apart([(x + S, (0, y, 0), r) for S in 'LR' for x, y, r in (('thigh', -.22, .07), ('thigh', -.30, .066), ('thigh', -.38, .062), ('shin', -.02, .058), ('shin', -.10, .055), ('shin', -.18, .05), ('shin', -.26, .046))], [(b, c, r - belly) for b, c, r in own(WHO)[1] if b in ('spine', 'mid', 'chest')])
    r, D, h = F.run(n); q = q0.copy(); q[:, :NB] = r
    return q, h
def put(P, name, q, hip): P.take(name, q[:, :NB], np.zeros((len(q), 4)), hip, HZ, fing=q[:, NB:])
def all_(P):
    q, h = rb('f_sit_table_idle_waiting_01'); put(P, 'tess_sill2', kneel(q), onsill(q, h, -.22))
    put(P, 'tess_climb', *climb())
    q, h, _ = quat('sit-ground-idle'); put(P, 'tess_sat', q, at(h, -.05, LAWN, 3.75))
