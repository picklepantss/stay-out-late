"""The mask goes from Josie to Tess, onto Tess's face, and up on top of her head. everything is in Tess's space: she stands at 0, looks along z; Josie stands D in front of her and looks back"""
import sys; from cut import *; from draw import sheet
D = 1.14; MASK = RG.prop('mask'); FACE = np.array([0, .045, .068]); RY = lambda a: ax([0, 1, 0], np.asarray(a, float)); RX = lambda a: ax([1, 0, 0], np.asarray(a, float)); PI = np.pi
TOES = {'josie': {}, 'tess': {}}
def over(p): return np.array([-1., 1, -1]) * p + [0, 0, D]                                # from the one's space into the other's
# where the mask is, from taking it out of her hands to putting it on: position, and how far its face looks down
HOLD, MEET, NEAR = np.array([0, 1.135, D - .355]), np.array([.015, 1.15, .565]), np.array([0, 1.155, .36]); A0, A1, A2 = -.62, -.40, .30
T_OUT, T_MEET, T_TAKE, T_NEAR, T_UP, T_ON, T_OFF = .25, 1.0, 1.28, 1.95, 2.35, 3.0, 3.45
def path(t, face=None, fq=None):
    """face: where it sits once it is on (T x 3, and how it is turned)"""
    u = ss((t - T_OUT) / (T_MEET - T_OUT)); v = ss((t - T_TAKE) / (T_NEAR - T_TAKE)); p = HOLD + (MEET - HOLD) * u[:, None] + (NEAR - MEET) * v[:, None]; p[:, 1] += .03 * np.sin(PI * np.clip(u, 0, 1)) ** 2 - .02 * np.sin(PI * v) ** 2; a = A0 + (A1 - A0) * u + (A2 - A1) * v; q = RX(a)
    if face is None: return p, q
    w = ss((t - T_UP) / (T_ON - T_UP)); m = np.array([0, 1.50, .33]); W = w[:, None]; p = p * (1 - W) ** 2 + 2 * m * W * (1 - W) + face * W ** 2; return p, slerp(q, fq, np.clip(w * 1.05, 0, 1))
LOWER = dict(y=-.055, x=.076, z=-.010, turn=.5)           # where Josie has it: by the cheeks
STILL = dict(hips=20, spine=9, mid=9, chest=9, neck=6, head=6, clavL=2.4, clavR=2.4)
# a hand round its rim. side: +1 her left. pitch: how far up her fingers point, turn: how far in
def rim(r, F, S, p, q, k, pitch, turn=.35, y=-.01, x=.094, z=-.014, back=False, w=30, wf=3.2, o=None):
    """back: the mask looks at whoever holds it"""
    s = 1 if S == 'L' else -1; e = np.array([-s * x if back else s * x, y, z]); pt = p + rotv(q, np.broadcast_to(e, p.shape)); F.pin('hand' + S, r.R.fist[S] if o is None else o, pt, k, w); pit = keys(pitch, r.t)[:, 0] if np.ndim(pitch) else np.full(r.n, pitch); F.face('hand' + S, qm(RY(np.full(r.n, -s * turn)), RX(-PI / 2 - pit)), k, wf)
def base(r, say=False):
    """she just stands there"""
    r.lay('f_idle_neutral_01', [(.5, 0), (.5 + r.t[-1], r.t[-1])], (.5, 0, 0, 0)); return r
def feet(r, F):
    X = r.X()
    for S in 'LR': F.pin('toe' + S, [0, 0, .02], r.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., 40); F.face('foot' + S, acc(r.q)[:1, IX['foot' + S]] * np.ones((r.n, 1)), 1., 4)
def offs(r, p, q, S='R'):
    """where the thing is, seen from her hand"""
    D_, P = r.D, r.R.fk(r.D, r.h); i = IX['hand' + S]; iv = inv(D_[:, i]); return np.concatenate([rotv(iv, p - P[:, i]), cont(qm(iv, q))], 1)
def hold(say=False):
    """Josie has it in both hands and looks at it. her own space"""
    a, b = 3.55, 6.35; r = Reel('josie', b - a); base(r); g = loop('79_80', 'josie', a, b, .7, (4.5, 0, 0, 0)); r.q[:, 1:] = np.where(np.isin(np.arange(NB), [IX[n] for n in UPPER])[None, 1:, None], g.q[:, 1:], r.q[:, 1:]); r.q[:, 1] = qm(inv(r.q[:, 0]), qm(g.q[:, 0], g.q[:, 1])); Z = g.pt('handL'); d = Z - Z.mean(0)
    r.q[:, 0] = r.q[:1, 0]; r.h[:] = r.h[:1] + (g.h - g.h.mean(0)) * .7; r.bend('head', [(0, -.10, -.30, .22)]); r.bend('neck', [(0, -.05, -.05, 0)]); quiet(quiet(r, ARMS_, .3), ['uarmR', 'farmR', 'handR'], .4); p = over(HOLD) + d * .6; q = qm(RY(np.full(r.n, PI)), RX(np.full(r.n, A0))); F = r.fit(smooth=.25, stiff=STILL, hips=25); feet(r, F)
    for S in 'LR': rim(r, F, S, p, q, np.ones(r.n), .30, back=True, **LOWER)
    r.grip((0, 1.05, 1.05)); r.solve(12, say); say and F.tell(r.t); r.prop = offs(r, p, q); r.M = p, q; return r
def give(say=False):
    """Josie: here. her own space"""
    r = Reel('josie', 3.2); base(r); r.lay('79_80', [(4.6, 0), (5.3, .7)], (4.6, 0, 0, 0), only=UPPER); r.bend('head', [(0, -.10, -.30, .22), (.5, 0, 0, 0)]); r.lay('79_16', [(2.5, .12), (2.82, .62), (3.0, 1.0), (3.06, 1.36), (3.38, 1.85), (3.5, 2.1)], (2.5, 0, 0, 0), fade=.45, only=UPPER); r.lay('f_idle_neutral_01', [(1.55, 1.45), (3.3, 3.2)], (.5, 0, 0, 0), fade=.85, only=UPPER)
    r.bend('chest', [(.3, 0, 0, 0), (1.0, 0, -.14, -.06), (1.4, 0, -.14, -.06), (2.0, 0, 0, 0)]); r.shift([(.1, 0, 0, 0), (1.0, 0, -.004, .035), (1.35, 0, -.004, .035), (2.2, 0, 0, 0)]); still(r, ['uarmL', 'farmL', 'handL', 'clavL'], .25, .9); pt, qt = path(r.t); p = over(pt); q = qm(RY(np.full(r.n, PI)), qt); F = r.fit(stiff=STILL, hips=25, smooth=.085); feet(r, F); on = r.on
    rim(r, F, 'R', p, q, on((0, T_TAKE + .03)), [(0, .30), (1.0, .22)], back=True, **LOWER); rim(r, F, 'L', p, q, on((0, .34)), .30, back=True, **LOWER)
    # her left one lets go first, a little outwards, and goes down by itself
    r.via('handL', r.R.fist['L'], [(.50, .135, 1.10, .345)], 20); r.via('handR', r.R.fist['R'], [(T_TAKE + .2, -.155, 1.10, .52)], 14)
    r.grip((0, 1.05, 1.05), (.32, 1.05, 1.05), (.50, .35, 1.05), (.9, .6, 1.05), (1.26, .6, 1.05), (1.45, .6, .3), (2.0, .6, .6)); r.solve(12, say); say and F.tell(r.t); r.prop = offs(r, p, q); r.M = p, q; return r
def take(say=False):
    """Tess takes it, has a look at it, and puts it on"""
    r = Reel('tess', 5.0); base(r); r.lay('79_16', [(2.45, .30), (2.78, .80), (3.0, 1.1), (3.05, 1.35), (3.4, 1.9), (3.45, 2.5), (3.5, 2.9)], (2.5, 0, 0, 0), fade=.5, only=UPPER); r.lay('80_22', [(1.62, 2.15), (1.72, 2.55), (1.86, 2.95), (2.1, 3.3), (2.3, 3.6), (2.6, 4.5)], (2.1, 0, 0, 0), fade=.6, only=UPPER); r.lay('f_idle_neutral_01', [(4.02, 3.52), (5.5, 5.0)], (.5, 0, 0, 0), fade=.85, only=UPPER)
    # he leans back when he does that, and he had turned away to pick it up
    r.bend('spine', [(2.1, 0, 0, 0), (2.7, .15, 0, 0), (3.4, .15, 0, 0), (3.8, 0, 0, 0)]); r.bend('chest', [(.5, 0, 0, 0), (1.1, 0, -.12, 0), (1.5, 0, -.1, 0), (2.0, 0, .05, 0), (2.5, 0, .42, 0), (2.9, 0, .16, 0), (3.4, 0, .02, 0), (3.8, 0, 0, 0)]); r.bend('head', [(1.8, 0, 0, 0), (2.25, .30, .12, 0), (2.75, .20, .20, -.12), (3.0, .10, .12, -.15), (3.5, .12, .10, -.12), (3.9, 0, 0, 0)])
    r.shift([(.3, 0, 0, 0), (1.05, 0, -.006, .035), (1.35, 0, -.004, .03), (2.0, 0, 0, 0)]); on = r.on
    for pas in range(2):
        d = acc(r.q); P = r.R.fk(d, r.h); hp, hq = P[:, IX['head']], d[:, IX['head']]; face = hp + rotv(hq, FACE); p, q = path(r.t, face, hq); late = r.t >= T_ON; p[late] = face[late]; q[late] = hq[late]
        if pas == 0: q0, h0 = r.q.copy(), r.h.copy()
        r.q, r.h = q0.copy(), h0.copy(); F = r.fit(stiff=STILL, hips=25, smooth=.085); feet(r, F)
        rim(r, F, 'R', p, q, on((1.04, T_OFF)), [(1.0, .25), (1.9, .30), (2.35, .45), (3.0, 1.15), (3.5, 1.2)]); rim(r, F, 'L', p, q, on((1.72, T_OFF + .12)), [(1.7, .25), (2.35, .45), (3.0, 1.15), (3.5, 1.2)])
        F.keep([('farm' + S, (0, -.05, 0), .05) for S in 'LR'] + [('farm' + S, (0, -.16, 0), .05) for S in 'LR'], away(r, hp)); r.solve(12, say and pas)
    say and F.tell(r.t); r.grip((0, .6, .6), (.55, .6, .5), (.95, .5, .35), (1.15, .5, 1.05), (1.62, .35, 1.05), (1.8, 1.05, 1.05), (3.42, 1.05, 1.05), (3.6, 1.0, .45), (3.75, .45, .5), (4.2, .6, .6)); r.prop = offs(r, p, q); r.M = p, q; return r
def away(r, hp):
    """arms stay out of her face"""
    def push(p, rad): c = hp + [0, .03, .03]; d = p - c; n = np.linalg.norm(d, axis=-1, keepdims=True); return np.where(n < rad + .10, d / np.maximum(n, 1e-6) * (rad + .10 - n), 0)
    return push
UPQ, UP0, UP1 = 1.02, FACE, np.array([0, .172, -.004]); P0, P1 = 1.10, 1.72
def up(say=False):
    """Tess pushes it up on top of her head"""
    r = Reel('tess', 3.0); base(r); r.lay('79_28', [(.82, .08), (1.0, .46), (1.2, .92), (1.5, 1.25), (1.9, 1.6), (2.2, 1.75), (2.3, 2.0), (2.35, 2.6)], (2.5, 0, 0, 0), fade=.35, only=UPPER); r.lay('f_idle_neutral_01', [(1.95, 1.8), (3.15, 3.0)], (.5, 0, 0, 0), fade=.78, only=UPPER); r.bend('head', [(.5, 0, 0, 0), (1.1, .12, .12, 0), (1.45, -.06, .1, 0), (1.8, -.04, .05, 0), (2.2, 0, 0, 0)]); on = r.on; k = ss((r.t - P0) / (P1 - P0)); loc = UP0 + (UP1 - UP0) * k[:, None] + np.array([0, .012, .026]) * np.sin(PI * k)[:, None]; lq = RX(-UPQ * k)
    for pas in range(2):
        d = acc(r.q); P = r.R.fk(d, r.h); hp, hq = P[:, IX['head']], d[:, IX['head']]; p, q = hp + rotv(hq, loc), qm(hq, lq)
        if pas == 0: q0, h0 = r.q.copy(), r.h.copy()
        r.q, r.h = q0.copy(), h0.copy(); F = r.fit(stiff=STILL, hips=25, smooth=.085); feet(r, F); rim(r, F, 'L', p, q, on((.96, P1 + .10)), [(.9, 1.2), (1.1, 1.2), (1.7, 1.35)], y=-.035, x=.090); rim(r, F, 'R', p, q, on((1.04, P1 + .02)), [(.9, 1.2), (1.1, 1.2), (1.7, 1.35)], y=-.035, x=.090); F.keep([('farm' + S, (0, -.05, 0), .05) for S in 'LR'] + [('farm' + S, (0, -.16, 0), .05) for S in 'LR'], away(r, hp)); r.solve(12, say and pas)
    say and F.tell(r.t); r.grip((0, .6, .6), (.7, .4, .4), (.98, 1.0, .5), (1.08, 1.05, 1.05), (1.70, 1.05, 1.05), (1.88, .6, .4), (2.05, .45, .5), (2.5, .6, .6)); r.M = p, q; return r
def box(r, back=False):
    """the rim of the mask, to draw"""
    p, q = r.M; E = [np.array(v) for v in ((.06, .12, -.02), (.092, .03, -.02), (.08, -.05, -.02), (.04, -.115, -.02), (-.04, -.115, -.02), (-.08, -.05, -.02), (-.092, .03, -.02), (-.06, .12, -.02))]; return [(p + rotv(q, np.broadcast_to(a, p.shape)), p + rotv(q, np.broadcast_to(b, p.shape))) for a, b in zip(E, E[1:] + E[:1])] + [(p + rotv(q, np.broadcast_to([0, .01, .04], p.shape)), p + rotv(q, np.broadcast_to([0, -.01, .105], p.shape)))]
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or ['hold', 'give', 'take', 'up']:
        a = time.time(); r = globals()[n](True); print(n, round(time.time() - a, 1), 's'); sheet(r, 'o_m_' + n + '.png', np.linspace(0, r.t[-1], 24), lambda i, B=box(r): [(a[i], b[i]) for a, b in B], 12, (160, 230), ('side', 'front'), lambda t: (0, 1.15, .25), 1.35)
