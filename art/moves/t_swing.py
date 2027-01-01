"""Josie on the swing. her own space: the seat hangs over 0, she looks along z, away from it. how the seat hangs at each moment (a, forward is more) is known here and to story.js"""
import sys; from cut import *; from draw import sheet; from t_yard import RX, RY, RZ, aim, hang, feet, FLOOR
PI_ = np.pi; TOP, SEAT, HIP, BACK, GROUND = 2.32, 1.85, .062, -.065, -.012; W0 = np.sqrt(9.81 / 2.05); PERIOD = 2 * PI_ / W0; CH = .240; HOLD_ = 1.09
s3 = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1))
def turned(a, p):
    """a place on the swing, when it hangs like that: p as it is when it hangs straight down"""
    a = np.asarray(a, float); p = np.broadcast_to(np.asarray(p, float), a.shape + (3,)); y, z = p[..., 1] - TOP, p[..., 2]; c, s = np.cos(a), np.sin(a); return np.stack([p[..., 0], TOP + c * y + s * z, -s * y + c * z], -1)
seat = lambda a, dz=0.: turned(a, [0, TOP - SEAT + HIP, BACK + dz])
GRIP_ = lambda S, n, yaw_=.25, up=.55: qm(RY(np.full(n, (-1 if S == 'L' else 1) * yaw_)), RX(-PI_ / 2 - np.broadcast_to(np.asarray(up, float), (n,))))
def limb(r, L, to, q, pole, k):
    """a first guess for the fit: arm or leg L = (upper, lower, end) goes straight to where it has to be, elbow or knee towards pole"""
    i, j, e = (IX[n] for n in L); D = acc(r.q); P = r.R.fk(D, r.h); A = P[:, i]; U, V = r.R.off[j], r.R.off[e]; l, m = np.linalg.norm(U), np.linalg.norm(V); d = to - A; n = np.linalg.norm(d, axis=-1, keepdims=True); y = d / n; n = np.clip(n, abs(l - m) + .01, (l + m) * .996); x = (l * l - m * m + n * n) / (2 * n); g = np.broadcast_to(np.asarray(pole, float), y.shape); g = un(g - y * (g * y).sum(-1, keepdims=True)); K = A + y * x + g * np.sqrt(np.maximum(l * l - x * x, 1e-6)); E_ = A + y * n
    rp = np.array([0, 0, -1. if L[0][0] == 'u' else 1.]); D1 = m2q(RG.FR(K - A, g) @ RG.FR(U, rp).T); D2 = m2q(RG.FR(E_ - K, g) @ RG.FR(V, rp).T); w = np.broadcast_to(np.asarray(k, float), (r.n,)); was = r.q.copy(); N = D.copy(); N[:, i], N[:, j], N[:, e] = D1, D2, q; o = rel(N)
    for c in (i, j, e): r.q[:, c] = slerp(was[:, c], o[:, c], w)
    r.q = cont(r.q); return K
def chains(r, a, h, on, up=.55, low=1.):
    """both hands round the chains, the elbows behind her and (low) down. up: where the fingers point, over time. before the fit: a guess ; gives back what the fit has to hold"""
    out = []; low = np.broadcast_to(np.asarray(low, float), (r.n,))[:, None]
    for S in 'LR':
        s = 1 if S == 'L' else -1; p = turned(a, np.stack([np.full(r.n, s * CH), np.broadcast_to(h, (r.n,)), np.zeros(r.n)], -1)); q = qm(RX(-np.asarray(a, float)), GRIP_(S, r.n, up=up)); g = un(np.array([s * .30, -.70, -.70]) * (1 - low) + np.array([s * .46, -.90, .34]) * low); k = on[S]; w = np.convolve(np.pad(k, 9, 'edge'), np.hanning(19) / np.hanning(19).sum(), 'valid'); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), p - rotv(q, r.R.fist[S]), q, g, w); out.append((S, p, q, el, k))
    return out
def held(r, F, C, w=30):
    for S, p, q, el, k in C: F.pin('hand' + S, r.R.fist[S], p, k, w); F.face('hand' + S, q, k, 2.); F.pin('farm' + S, [0, 0, 0], el, k, 6)
def foot(r, S, toe, pitch, k):
    """the ball of the foot stays there, the heel comes up"""
    q = RX(np.broadcast_to(np.asarray(pitch, float), (r.n,))); limb(r, ('thigh' + S, 'shin' + S, 'foot' + S), toe - rotv(q, r.R.off[IX['toe' + S]] + [0, 0, .02]), q, [(.10 if S == 'L' else -.10), .25, 1.], k); i = IX['toe' + S]; r.q[:, i] = slerp(r.q[:, i], inv(q), np.broadcast_to(np.asarray(k, float), (r.n,))); return q
def base(name='f_sit_chair_breathe_01', t=1.):
    D, h, f = whole(name, 'josie'); d, _ = at(D, h, f, np.array([t])); return qm(np.broadcast_to(RY(-yaw(d)[0]), d.shape), d)[0]
def even(r, K, bones=('hips', 'spine', 'mid', 'chest', 'neck', 'head')):
    """with both hands on the chains nobody leans over to one side: halfway to the mirror image, K = [(t, how much)...]"""
    D = acc(r.q); M_, _ = mirror(D, r.h); w = keys(K, r.t)[:, 0] * .5
    for b in bones: D[:, IX[b]] = slerp(D[:, IX[b]], M_[:, IX[b]], w * (.55 if b == 'head' else 1))
    for b in bones[1:]: i = IX[b]; r.q[:, i] = qm(inv(D[:, UP[i]]), D[:, i])
    o = acc(r.q)[:, [IX['thighL'], IX['thighR'], IX['clavL'], IX['clavR']]]; r.q[:, 0] = D[:, 0]
    for S in 'LR': i = IX['thigh' + S]; r.q[:, i] = qm(inv(r.q[:, 0]), o[:, 'LR'.index(S)])
    r.q = cont(r.q); return r
# ---- round and round: 0 is as far back as it goes, 1/2 as far forward
AMP = .36
def swing(say=False):
    n = int(round(PERIOD * HZ)); T = n / HZ; r = Reel('josie', T); u = np.linspace(0, 1, r.n); a = -AMP * np.cos(2 * PI_ * u); D0 = base()
    def cyc(K, sh=0., k=1., m=0.): V = np.array(K + [(1 + K[0][0], K[0][1])], float); from scipy.interpolate import CubicSpline as CS; c = CS(V[:, 0], V[:, 1], bc_type='periodic')(np.mod(u - sh, 1)); return m + (c - m) * k
    lean = cyc([(0, .20), (.13, .12), (.29, .00), (.45, .00), (.60, .14), (.76, .24), (.9, .24)]); D = np.broadcast_to(D0, (r.n, NB, 4)).copy(); up = {}
    for b, k in (('hips', .45), ('spine', .65), ('mid', .85), ('chest', 1.)): D[:, IX[b]] = qm(RX(lean * k), D0[IX[b]])
    nod = .62 * a + .07 + .25 * (lean - .13)
    for b, k in (('neck', .5), ('head', 1.)): D[:, IX[b]] = slerp(D[:, IX['chest']], qm(RX(nod), RY(np.zeros(r.n))), np.full(r.n, k))
    for S, s, sh, k in (('L', 1, .018, .93), ('R', -1, 0., 1.)):
        th = cyc([(0, .02), (.20, .10), (.5, .13), (.74, .06)], sh, k); sg = cyc([(0, -.44), (.12, -.16), (.25, .34), (.39, .76), (.5, .80), (.62, .40), (.75, -.26), (.88, -.54)], sh, k); fo = cyc([(0, .16), (.25, .34), (.5, .55), (.75, .12), (.88, .06)], sh, k)
        y = RY(np.full(r.n, s * (.13 if S == 'L' else .10))); D[:, IX['thigh' + S]] = qm(y, RX(-(PI_ / 2 + th))); D[:, IX['shin' + S]] = qm(y, RX(-sg)); D[:, IX['foot' + S]] = qm(y, RX(-sg + fo)); D[:, IX['toe' + S]] = D[:, IX['foot' + S]]
        # arms: somewhere near where they will be
        D[:, IX['clav' + S]] = D[:, IX['chest']]; D[:, IX['uarm' + S]] = qm(RX(np.full(r.n, .75)), RZ(np.full(r.n, s * .18))); D[:, IX['farm' + S]] = RX(np.full(r.n, -1.35)); D[:, IX['hand' + S]] = GRIP_(S, r.n)
    r.q = cont(rel(D)); r.h = np.broadcast_to([0, TOP - SEAT + HIP, BACK], (r.n, 3)).copy(); r.any[:] = True; r.a = a
    C = chains(r, np.zeros(r.n), HOLD_, {'L': np.ones(r.n), 'R': np.ones(r.n)}); F = r.fit(smooth=.12, hips=9); held(r, F, C)
    # the ground comes up under her and goes away again
    nr = np.stack([np.zeros(r.n), np.cos(a), -np.sin(a)], -1)
    def under(p, rad): w = TOP + (np.cos(a) * (p[:, 1] - TOP) + np.sin(a) * p[:, 2]); d = GROUND + .015 + rad - w; return np.where((d > 0)[:, None], d[:, None] * nr, 0.)
    F.keep([('toe' + S, [0, 0, .06], .012) for S in 'LR'] + [('toe' + S, [0, 0, 0], .018) for S in 'LR'] + [('foot' + S, [0, -.06, -.04], .03) for S in 'LR'], under, 20)
    r.grip((0, 2.6, 2.6, .9, .9)); r.solve(14, say); say and F.tell(r.t); r.q[-1] = r.q[0]; r.h[-1] = r.h[0]; return r
def world(r, a):
    """from the swing into the yard"""
    D = acc(r.q); g = RX(-a); D = qm(np.broadcast_to(g[:, None], D.shape), D); h = turned(a, r.h); return D, h
# ---- how the seat hangs while she sits down, pushes herself back with her feet and lets go ; and while she gets up
OFF, LETS, UPS, FAR = 3.45, 1.28, .28, .11
def a_sit(t): t = np.asarray(t, float); return np.where(t < OFF, .06 * s3(.80, 1.15, t) - .06 * s3(1.25, 2.0, t) - FAR * s3(2.62, OFF, t), -FAR * np.cos(W0 * (t - OFF)))
def a_up(t): return .05 * s3(.75, 1.2, np.asarray(t, float))
_L = {}
def round_(say=False): return _L.setdefault('l', swing(say))
def sit(say=False):
    T = 4.45; L = round_(); r = Reel('josie', T); a = r.a = a_sit(r.t); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, UPS, 0))
    r.lay('f_sit_down_chair_01', [(.9, .28), (1.3, .72), (1.62, 1.0), (1.95, 1.27), (2.27, 1.52), (2.6, 1.76), (2.92, 2.0), (3.57, 2.42), (3.9, 2.7), (4.1, 3.2)], (.9, 0, UPS, 0), fade=.4); i0 = {S: r.pt('toe' + S, [0, 0, .02])[0] for S in 'LR'}; even(r, [(.3, 0), (.85, .72), (T, .8)])
    # once she sits her back comes up, and she pushes with both feet
    d = a_back = None; on = r.on; w = s3(2.05, 2.6, r.t) * .9; B = qm(RX(-a + .21)[:, None] * np.ones((1, NB, 1)), np.broadcast_to(base(), (r.n, NB, 4))); D = acc(r.q)
    for b in ('hips', 'spine', 'mid', 'chest', 'neck', 'head'): D[:, IX[b]] = slerp(D[:, IX[b]], B[:, IX[b]], w)
    r.q = rel(D); k = s3(OFF - .05, OFF + .62, r.t); u = np.clip((r.t - OFF) / PERIOD, 0, 1) * (L.n - 1); j = np.minimum(u.astype(int), L.n - 2); lq = slerp(L.q[j], L.q[j + 1], np.broadcast_to((u - j)[:, None], (r.n, NB))); lq[:, 0] = qm(RX(-a), lq[:, 0]); r.q = cont(slerp(r.q, lq, np.broadcast_to(k[:, None], (r.n, NB)))); S_ = seat(a); m = s3(1.5, 2.0, r.t)[:, None]; r.h += (S_ - r.h) * m
    lift = .95 * s3(2.66, OFF - .04, r.t); go = s3(OFF - .02, OFF + .60, r.t); E_ = Reel('josie', T); E_.q, E_.h = lq, S_; LD = acc(lq)
    for S in 'LR':
        # the balls of her feet: on the ground where she stood, and from there to where they are when she swings
        q = slerp(RX(lift), LD[:, IX['foot' + S]], go); toe = i0[S] + (E_.pt('toe' + S, [0, 0, .02]) - i0[S]) * go[:, None] + np.array([0, .035, 0]) * (np.sin(PI_ * np.clip(go, 0, 1)) ** 2)[:, None]; tq = slerp(np.broadcast_to([0, 0, 0, 1.], (r.n, 4)), LD[:, IX['toe' + S]], go); st = s3(1.6, 2.0, r.t) * (1 - s3(OFF + .55, OFF + .85, r.t))
        limb(r, ('thigh' + S, 'shin' + S, 'foot' + S), toe - rotv(q, r.R.off[IX['toe' + S]]) - rotv(tq, np.array([0, 0, .02])), q, [(.10 if S == 'L' else -.10), .25, 1.], st); i = IX['toe' + S]; r.q[:, i] = slerp(r.q[:, i], qm(inv(q), tq), st)
    C = chains(r, a, HOLD_, {'R': on((.84, T)), 'L': on((1.0, T))}, up=.05 + .50 * s3(1.2, 2.1, r.t), low=s3(1.0, 1.9, r.t))
    F = r.fit(smooth=.11, hips=4, stiff=dict(hips=6, spine=4, mid=4, chest=4)); F.pin('hips', [0, 0, 0], S_, on((2.0, T)), 60); held(r, F, C)
    for S in 'LR': F.pin('toe' + S, [0, 0, .02], i0[S], on((0, OFF - .02)), 40); F.face('foot' + S, RX(lift), on((2.3, OFF - .02)), 3)
    def under(p, rad): d = GROUND + .012 + rad - p[:, 1]; return np.where((d > 0)[:, None], d[:, None] * np.array([0, 1., 0]), 0.)
    F.keep([('toe' + S, [0, 0, .06], .012) for S in 'LR'] + [('foot' + S, [0, -.06, -.04], .03) for S in 'LR'], under, 20)
    r.grip((0, .6, .6, .6, .6), (.55, .5, .3, .7, .8), (.80, .5, 2.4, .8, .9), (.97, 2.4, 2.6, .9, .9), (T, 2.6, 2.6, .9, .9)); r.solve(14, say); say and F.tell(r.t); return r
def up(say=False):
    T = 2.9; r = Reel('josie', T); a = r.a = a_up(r.t); on = r.on; r.lay('f_sit_stand_up_chair_01', [(.72, 0), (.89, .35), (1.11, .6), (1.33, .8), (1.56, 1.0), (1.78, 1.2), (2.0, 1.45), (2.22, 1.72), (2.67, 2.2), (3.33, T)], (3.3, 0, UPS + .02, 0)); r.lay('f_idle_neutral_01', [(.5, T - 1.), (1.5, T)], (.5, 0, UPS + .02, 0), fade=.9); even(r, [(0, .8), (1.3, .7), (2.1, 0)])
    B = np.broadcast_to(qm(RX(.21), base()), (r.n, NB, 4)); D = acc(r.q); w = 1 - s3(.1, .75, r.t)
    for b in ('hips', 'spine', 'mid', 'chest', 'neck', 'head'): D[:, IX[b]] = slerp(D[:, IX[b]], B[:, IX[b]], w)
    r.q = rel(D); e = {S: r.pt('toe' + S, [0, 0, .02])[-1] for S in 'LR'}; S_ = seat(np.zeros(r.n)); r.h += (S_ - r.h) * (1 - s3(.72, 1.1, r.t))[:, None]; C = chains(r, a, HOLD_, {'R': on((0, LETS)), 'L': on((0, LETS - .12))}, up=.55 - .5 * s3(.6, 1.25, r.t), low=1 - s3(.6, 1.2, r.t)); F = r.fit(smooth=.11, hips=4); F.pin('hips', [0, 0, 0], S_, on((0, .72)), 60); held(r, F, C)
    for S in 'LR': F.pin('toe' + S, [0, 0, .02], e[S], 1., 40)
    r.grip((0, 2.6, 2.6, .9, .9), (LETS - .16, 2.5, 2.6, .9, .9), (LETS + .02, .5, .9, .8, .8), (LETS + .3, .5, .4, .6, .6), (T, .6, .6, .6, .6)); r.solve(14, say); say and F.tell(r.t); return r
if __name__ == '__main__':
    import time, copy
    for n in sys.argv[1:] or ['swing', 'sit', 'up']:
        t0 = time.time(); r = globals()[n](True); print(n, round(time.time() - t0, 1), 's'); q = copy.copy(r)
        if n == 'swing': D, h = world(r, r.a); q.q = rel(D); q.h = h
        L = lambda i: [(turned(r.a[i], [s * CH, TOP, 0]), turned(r.a[i], [s * CH, TOP - SEAT, 0])) for s in (1, -1)] + [(turned(r.a[i], [CH, TOP - SEAT, 0]), turned(r.a[i], [-CH, TOP - SEAT, 0])), (turned(r.a[i], [0, TOP - SEAT, .09]), turned(r.a[i], [0, TOP - SEAT, -.09])), ((0, GROUND, -1), (0, GROUND, 1.2)), ((-1, GROUND, 0), (1, GROUND, 0))]
        sheet(q, 'o_w_' + n + '.png', np.linspace(0, r.t[-1], 16 if n == 'swing' else 30), L, 8 if n == 'swing' else 15, (260, 230) if n == 'swing' else (150, 220), ('side', 'front'), lambda t: (0, .75, .1), 2.3 if n == 'swing' else 2.0)
