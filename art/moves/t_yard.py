"""Josie in the yard: the latch of the garden gate, the radio out of her back pocket and back into it, and the swing. her own space: she stands at 0 (on the swing: the seat hangs over 0), looks along z"""
import sys; from cut import *; from draw import sheet
PI_ = np.pi; RX, RY, RZ = (lambda a: ax([1, 0, 0], np.asarray(a, float))), (lambda a: ax([0, 1, 0], np.asarray(a, float))), (lambda a: ax([0, 0, 1], np.asarray(a, float))); FLOOR = lambda x, z: np.zeros_like(np.asarray(x, float)) + 0.
def aim(r, K, neck=.45):
    """where the head looks, whatever the back does: K = [(t, to her left, down, how much)...], radians"""
    v = keys(K, r.t); D = acc(r.q); w = v[:, 2]; to = qm(RY(v[:, 0]), RX(v[:, 1]))
    for b, k in (('neck', neck), ('head', 1.)): i = IX[b]; D[:, i] = slerp(D[:, i], slerp(D[:, UP[i]] if b == 'neck' else D[:, i], to, np.full(r.n, k)), w)
    for b in ('neck', 'head'): i = IX[b]; r.q[:, i] = qm(inv(D[:, UP[i]]), D[:, i])
    r.q[:] = cont(r.q); return r
def hang(r, S, was, K):
    """an arm with nothing to do hangs down, however the back leans and turns. was: the way it hung before (acc), K = [(t, how much)...]"""
    D = acc(r.q); w = keys(K, r.t)[:, 0]; y = RY(np.unwrap(yaw(D) * .5 + np.arctan2(*[rotv(D[:, IX['chest']], np.array([0, 0, 1.]))[:, k] for k in (0, 2)]) * .5)); i, j = IX['uarm' + S], IX['farm' + S]; to = qm(y, was[:, i]); g = slerp(D[:, i], to, w * .85); f = slerp(D[:, j], qm(y, was[:, j]), w * .75); r.q[:, i] = qm(inv(D[:, UP[i]]), g); r.q[:, j] = qm(inv(g), f); r.q[:] = cont(r.q); return r
def feet(r, F, w=40, sides='LR'):
    """feet stay where they stood at the beginning ; the heels may come up"""
    for S in sides: F.pin('toe' + S, [0, 0, .02], r.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., w)
# ---- the gate. the gate turns about a post on her right
AT = (-8.33, -2.08); HINGE = np.array([-9.35 - AT[0], 0, 2.6 + AT[1]]); LATCH = np.array([1.115, 1.035, -.050]); T0, T1, A1, A2 = .98, 1.70, .34, 1.42
def angle(t):
    """how far it is open: as long as she pushes it gets faster, then it swings on by itself and comes to rest (story.js knows the same)"""
    u = np.clip((t - T0) / (T1 - T0), 0, 1); w = 2 * A1 / (T1 - T0); T = 2 * (A2 - A1) / w; v = np.clip(t - T1, 0, T); return A1 * u * u + w * v - w * v * v / (2 * T)
def latch(t, p=LATCH): a = -angle(t); c, s = np.cos(a), np.sin(a); return HINGE + np.stack([c * p[0] + s * p[2], np.full_like(c, p[1]), -s * p[0] + c * p[2]], -1)
def gate(say=False):
    T = 3.5; r = Reel('josie', T); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, 0, 0)); base = acc(r.q); arm = [n for n in BODY if n not in ('clavL', 'uarmL', 'farmL', 'handL', 'neck', 'head')]
    r.lay('f_try_door_inwards', [(.2, 0), (1.28, .52), (1.9, .78), (2.5, .96), (3.2, 1.14), (4.16, 1.52), (4.8, 1.78), (6.4, 2.02), (7.04, 2.28), (7.68, 2.68), (8.32, 3.15), (8.66, 3.5)], (0, 0, 0, 0), fade=.25, flip=True, only=arm); hang(r, 'L', base, [(0, 0), (.3, 1), (2.6, 1), (3.3, 0)])
    aim(r, [(0, 0, 0, 0), (.45, .15, .42, .85), (.95, .15, .45, .9), (1.45, .05, .32, .85), (1.9, -.10, .18, .8), (2.6, -.45, .10, .8), (3.1, -.4, .08, .7), (3.5, -.2, .05, .5)]); F = r.fit(smooth=.1, hips=3); on = r.on; steps(r, F, 0, T, FLOOR, say=say, least=.14)
    p = latch(r.t) + np.array([0, .016, 0]) * (ss((r.t - .80) / .10) * (1 - ss((r.t - 1.15) / .2)))[:, None]; F.pin('handR', r.R.fist['R'], p, on((.72, T1)), 32); F.face('handR', qm(RY(.35 - .5 * angle(r.t)), RX(np.full(r.n, -PI_ / 2 - .12))), on((.74, T1 - .02)), 2.2)
    r.grip((0, .6, .6), (.4, .6, .25), (.66, .6, .5), (.78, .6, 1.0), (1.1, .6, .95), (1.5, .6, .5), (T1, .6, .3), (2.2, .6, .5), (T, .6, .6)); r.solve(12, say); say and F.tell(r.t); return r
# ---- the radio. it is in her back pocket; she has it in front of her mouth, antenna up, the palm towards her face
RADIO = np.array([.034, -.066, .022]); CALL = 'f_cell_phone_talk_01'; LOOP = (10.0, 35.6)
def mouth(r, F, k, kq=None, w=30):
    """the radio goes with the head: a little to her right, close to the lips. the elbow hangs low. kq: how much of how the hand lies"""
    D = acc(r.q); P = r.R.fk(D, r.h); hq = slerp(D[:, IX['head']], D[:, IX['chest']], np.full(r.n, .35)); hd = qm(qm(hq, RY(np.full(r.n, .95))), RX(np.full(r.n, -1.45 - .50))); kq = k if kq is None else kq; F.pin('handR', RADIO, P[:, IX['head']] + rotv(hq, np.array([-.060, -.034, .150])), k, w); F.face('handR', hd, kq, 3.)
    c = D[:, IX['chest']]; e = un(np.array([-.34, -1., .20])) * np.linalg.norm(r.R.off[IX['farmR']]); F.pin('farmR', [0, 0, 0], P[:, IX['uarmR']] + rotv(c, e), k, 7)
PHONE = dict(uarmR=.16, farmR=.16, handR=.5, clavR=1.2)
def call(say=False):
    T = 3.3; r = Reel('josie', T); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, 0, 0)); r.lay(CALL, [(.62, 0), (1.18, .40), (1.5, .62), (1.9, .88), (2.3, 1.06), (3.1, 1.42), (3.75, 1.86), (4.3, 2.2), (4.9, 2.7)], (.62, 0, 0, 0), fade=.3); r.lay(CALL, [(LOOP[0] - 1.25, T - 1.25), (LOOP[0], T)], (.62, 0, 0, 0), fade=1.1)
    F = r.fit(smooth=.12, hips=3, stiff=PHONE); feet(r, F); mouth(r, F, r.on((1.98, T)), r.on((1.0, T))); r.grip((0, .6, .6), (.25, .6, .3), (.42, .6, .9), (.6, .6, 1.15), (T, .6, 1.15)); r.solve(10, say); say and F.tell(r.t); return r
def talk(say=False):
    r = loop(CALL, 'josie', *LOOP, .8, (.62, 0, 0, 0)); F = r.fit(smooth=.12, hips=3, stiff=PHONE); i = Reel('josie', .2); i.lay(CALL, [(.62, 0), (.82, .2)], (.62, 0, 0, 0)); [F.pin('toe' + S, [0, 0, .02], i.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., 40) for S in 'LR']; mouth(r, F, 1.); r.grip((0, .6, 1.15)); r.solve(8, say); say and F.tell(r.t); r.fps = 15; return r
def away(say=False):
    T = 2.9; r = Reel('josie', T); r.lay(CALL, [(36.5, 0), (37.2, .35), (37.7, .62), (38.25, .92), (38.9, 1.28), (39.45, 1.62), (39.9, 2.05), (40.9, T)], (.62, 0, 0, 0)); i = Reel('josie', .2); i.lay(CALL, [(.62, 0), (.82, .2)], (.62, 0, 0, 0)); r.lay('f_idle_neutral_01', [(.5, T - 1.1), (1.6, T)], (.5, 0, 0, 0), fade=1.)
    F = r.fit(smooth=.12, hips=3, stiff=PHONE); [F.pin('toe' + S, [0, 0, .02], i.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., 40) for S in 'LR']; mouth(r, F, r.on((0, .22)), r.on((0, 1.0))); r.grip((0, .6, 1.15), (1.5, .6, 1.1), (1.72, .6, .3), (2.1, .6, .6), (T, .6, .6)); r.solve(10, say); say and F.tell(r.t); return r
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or ['gate', 'call', 'talk', 'away']:
        a = time.time(); r = globals()[n](True); print(n, round(time.time() - a, 1), 's'); G_ = lambda i: [(latch(r.t[i:i + 1], np.array([x, y, .02]))[0], latch(r.t[i:i + 1], np.array([x2, y2, .02]))[0]) for x, y, x2, y2 in ((.02, .1, 1.18, .1), (.02, 1.05, 1.18, 1.05), (.02, .1, .02, 1.3), (1.18, .1, 1.18, 1.3), (.6, .1, .6, 1.4))] + [((-8.09 - AT[0], 0, .5), (-8.09 - AT[0], 1.9, .5))]
        D = acc(r.q); P = r.R.fk(D, r.h); hr = IX['handR']; W_ = lambda i: [(P[i, hr] + rotv(D[i, hr], RADIO + [0, 0, -.07]), P[i, hr] + rotv(D[i, hr], RADIO + [0, 0, .25]))]
        sheet(r, 'o_y_' + n + '.png', np.linspace(0, r.t[-1], 26), G_ if n == 'gate' else W_, 13, (160, 220), ('side', 'front'), lambda t: (-.1, .9, .35) if n == 'gate' else (0, .87, .1), 2.0)
