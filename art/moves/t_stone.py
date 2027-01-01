"""Josie picks up a few small stones from the drive, and throws one up at the window. her own space: she stands at 0, looks along z"""
PI_ = 3.141592653589793
import sys; from cut import *; from draw import sheet
RY = lambda a: ax([0, 1, 0], np.asarray(a, float)); RX = lambda a: ax([1, 0, 0], np.asarray(a, float)); FLOOR = lambda x, z: np.zeros_like(np.asarray(x, float)) + 0.
def aim(r, K, neck=.45):
    """where the head looks, whatever the back does: K = [(t, to her left, down, how much)...], radians"""
    v = keys(K, r.t); D = acc(r.q); w = v[:, 2]; to = qm(RY(v[:, 0]), RX(v[:, 1]))
    for b, k in (('neck', neck), ('head', 1.)): i = IX[b]; D[:, i] = slerp(D[:, i], slerp(D[:, UP[i]] if b == 'neck' else D[:, i], to, np.full(r.n, k)), w)
    for b in ('neck', 'head'): i = IX[b]; r.q[:, i] = qm(inv(D[:, UP[i]]), D[:, i])
    r.q[:] = cont(r.q); return r
def feet(r, F, w=40):
    """both feet stay where they stood at the beginning ; the heels may come up"""
    for S in 'LR': F.pin('toe' + S, [0, 0, .02], r.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., w)
DOWN, UPAG, LOOK, DONE = 1.0, 1.95, 3.0, 5.0
# an open hand, palm up ; and one that points at what lies in it
OPEN = lambda S, n, yaw_, nod=0.: qm(qm(RY(np.full(n, yaw_)), RX(np.full(n, -PI_ / 2 - nod))), RY(np.full(n, (1 if S == 'L' else -1) * 1.35)))
def gather(say=False):
    """down she goes, one hand shovels a few into the other, twice ; up again, and a look at what she has"""
    T = 6.2; r = Reel('josie', T); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, 0, 0)); base = acc(r.q)
    r.lay('111_18', [(1.0, .06), (1.5, .58), (1.92, 1.0), (2.15, 1.85), (2.4, 2.15), (2.85, 2.65), (3.3, 3.15)], (1.0, .02, 0, 0), fade=.4, out=.5)
    r.lay('79_80', [(3.8, 2.5), (6.35, 5.05)], (4.5, 0, 0, 0), fade=.8, only=UPPER); r.lay('f_idle_neutral_01', [(5.05, 4.55), (.5 + T, T)], (.5, 0, 0, 0), fade=1., only=UPPER)
    aim(r, [(0, 0, .1, 0), (.35, 0, .55, .8), (DOWN, 0, .75, .9), (UPAG, .05, .8, .9), (2.6, .05, .55, .9), (LOOK, .06, .58, .8), (4.5, .06, .55, .8), (5.1, 0, .1, .5), (5.7, 0, 0, 0)]); F = r.fit(smooth=.1, hips=3); feet(r, F); on = r.on; k = ss((r.t - .35) / .6) * (1 - ss((r.t - 1.95) / .8))
    for S in 'LR': F.face('foot' + S, qm(base[:1, IX['foot' + S]] * np.ones((r.n, 1)), RX(.62 * k)), 1., 4)
    A, B = np.array([.075, .15, .415]), np.array([.02, .215, .405])           # the open hand, and just above it
    p = keys([(.98, -.15, .05, .46), (1.12, -.11, .030, .44), (1.24, -.07, .034, .39), (1.44, *B), (1.50, *B), (1.66, -.12, .032, .43), (1.77, -.07, .034, .38), (1.95, *B), (2.0, *B)], r.t); F.pin('handR', r.R.fist['R'], p, on((1.0, 1.98)), 30); F.face('handR', qm(RY(np.full(r.n, .35)), RX(np.full(r.n, -.45))), on((1.02, 1.96)), 2.5)
    F.pin('handL', r.R.fist['L'], A, on((1.1, 2.0)), 26); F.face('handL', OPEN('L', r.n, -.5, -.35), on((1.2, 1.98)), 3)
    r.grip((0, .6, .6), (.7, .5, .2), (1.1, .5, .3), (1.26, .5, .85), (1.42, .5, .8), (1.50, .5, .3), (1.64, .5, .3), (1.79, .5, .9), (1.93, .5, .8), (2.02, .5, .3), (2.2, .75, .5), (2.9, .8, .6), (3.15, .5, .75), (4.3, .5, .75), (4.65, .95, .6), (T, .95, .6)); r.solve(14, say); say and F.tell(r.t); return r
PI_ = np.pi; REL = 2.14; LEGS = ['hips'] + [n + S for S in 'LR' for n in ('thigh', 'shin', 'foot', 'toe')]
def throw(say=False):
    """she takes one out of her left hand, steps back with the right foot, and up it goes"""
    T = 4.3; r = Reel('josie', T); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, 0, 0)); iL, iR = (r.pt('toe' + S, [0, 0, .02])[0] for S in 'LR'); ih = r.h[0].copy(); a, tw = 5.72, -.12
    D, h, f = whole('113_24', 'josie'); P = r.R.fk(D, h); i = int(a * f); y = RY(tw - yaw(D[i:i + 1])[0]); Lf = rotv(y, P[i, IX['toeL']] - h[i]); W = [(4.72, 0), (5.02, .40), (5.5, .74), (5.9, 1.10), (6.5, 1.64), (7.1, REL), (7.6, REL + .5), (8.3, REL + 1.3)]; when = lambda t: float(PC(*zip(*W))(t))
    r.lay('113_24', [(t, u) for t, u in [(a, when(a))] + W[3:]], (a, iL[0] - Lf[0], iL[2] - Lf[2], tw), fade=.30, only=LEGS); end = r.pt('toeL', [0, 0, .02])[int(3.0 * 60)]
    r.lay('113_24', W, (a, 0, 0, tw), fade=.35, only=[n for n in UPPER if n not in ('neck', 'head')])
    # she ends the way she stands, right there
    off = end - iL; r.lay('f_idle_neutral_01', [(.5 + 2.75, 2.75), (.5 + T, T)], (.5, off[0], off[2], 0), fade=1.1)
    r.bend('spine', [(1.0, 0, 0, 0), (1.55, -.10, 0, 0), (REL, -.16, 0, 0), (2.5, -.02, 0, 0), (2.9, 0, 0, 0)]); aim(r, [(0, 0, 0, 0), (.30, .05, .55, .9), (.62, .05, .55, .9), (1.0, 0, -.38, .95), (REL, 0, -.42, .95), (2.9, 0, -.44, .95), (3.6, 0, -.42, .9), (T, 0, -.40, .85)])
    F = r.fit(smooth=.1, hips=3); ok = lambda S, k: [o for o in r.S if o[0] == S and o[1] == k]
    r.S = steps(r, F, 0, T, FLOOR, say=say, least=.14, fix=FIX(iL, iR, end, off)); 
    r.grip((0, .6, .95), (.3, .6, .7), (.5, .8, .5), (.72, .9, 1.05), (REL - .05, .9, 1.0), (REL + .02, .9, .15), (REL + .5, .9, .3), (3.2, .95, .6), (T, .95, .6)); r.solve(12, say); say and F.tell(r.t); r.end = off; return r
def FIX(iL, iR, end, off):
    back = (iL[0] - .17, -.19); home = (iR[0] + off[0], iR[2] + off[2]); return {('R', 1): back, ('R', 2): back, ('R', 3): home, ('R', 4): home, ('L', 1): (end[0], end[2]), ('L', 2): (end[0], end[2])}
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or ['gather', 'throw']:
        a = time.time(); r = globals()[n](True); r = r[0] if isinstance(r, tuple) else r; print(n, round(time.time() - a, 1), 's'); sheet(r, 'o_s_' + n + '.png', np.linspace(0, r.t[-1], 26), [((-.5, 0, -1), (-.5, 0, 1)), ((-1, 0, 0), (1, 0, 0))], 13, (160, 230), ('side', 'front'), lambda t: (0, .85, .2), 2.1)
