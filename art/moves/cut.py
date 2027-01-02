"""cut.py: puts pieces of recordings one after the other: when, where, which way, and softly from one into the next"""
import os, numpy as np, functools; from scipy.interpolate import PchipInterpolator as PC; from scipy.ndimage import gaussian_filter1d; import rig as RG; from rig import *; from fit import Fit, log, exp
ss = lambda x: (lambda x: x * x * x * (x * (x * 6 - 15) + 10))(np.clip(x, 0, 1)); HZ = 60
def keys(K, t):
    """a smooth line through [(t, value...)], that never swings past a value"""
    K = sorted(K, key=lambda k: k[0]); T = np.array([k[0] for k in K], float); V = np.array([np.atleast_1d(np.asarray(k[1:], float)) for k in K]);
    return np.broadcast_to(V[0], (len(t), V.shape[1])).copy() if len(K) < 2 else PC(T, V, axis=0)(np.clip(t, T[0], T[-1]))
def yaw(D): L = rotv(D[..., 0, :], np.array([1., 0, 0])); return np.arctan2(-L[..., 2], L[..., 0])
@functools.lru_cache(None)
def whole(name, who):
    """a whole recording on one of us: how far bones turn, where the hips go (floor at 0), frames a second"""
    R = RG.rig(who)
    if name.startswith('mm_'): import m2m; D, _, hip = m2m.load(name[3:], who); return D, hip, 30        # made by animators, for games: there is nothing to mend
    if name[0] in 'fm' and '_' in name: D, h, f = RG.rb(name); hip = h * R.leg + [0, R.H - R.leg, 0]
    else:
        D, hip, f = RG.cmu(name, 0, 1e9, 60, R); X = R.fk(D, hip); lo = np.minimum(X[:, IX['toeL'], 1], X[:, IX['toeR'], 1]); hip[:, 1] -= np.percentile(lo, 4) - .002; D = calm(name, D)
    return (*mend(R, D, hip, f), f)
def mend(R, D, hip, f, most=70.):
    """where a marker was lost for a moment an arm or a back jumps, faster than anybody can move one (most: metres a second, a second). there, and only there, it goes the way it went before and after"""
    from scipy.ndimage import gaussian_filter1d as G, maximum_filter1d as M; D = np.stack([cont(D[:, i]) for i in range(NB)], 1); hip = hip.copy(); lim = most / f / f
    for bones, tips in ((('hips',), ('hips',)), (('spine', 'mid', 'chest'), ('chest', 'clavL', 'clavR')), (('neck', 'head'), ('head',)), (('clavL', 'uarmL', 'farmL', 'handL'), ('farmL', 'handL')), (('clavR', 'uarmR', 'farmR', 'handR'), ('farmR', 'handR'))):
        for n in range(6):
            X = R.fk(D, hip)[:, [IX[t] for t in tips]]; e = np.zeros(len(D)); e[1:-1] = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=-1).max(-1); b = e > lim
            if not b.any(): break
            w = np.clip(G(M(b.astype(float), 2 * (4 + n) + 1), 2.5) * 1.1, 0, 1)[:, None]
            for i in (IX[x] for x in bones): D[:, i] = un(D[:, i] * (1 - w) + un(G(D[:, i], 2.6 + n, axis=0)) * w)
            if 'hips' in bones: hip += (G(hip, 2.6 + n, axis=0) - hip) * w
    return D, hip
# how somebody holds the head (and the back) when he just stands there is his own business: [pitch of neck and head, pitch of the back] to take away, in radians
OWN = {}
def calm(name, D):
    o = OWN.get(name.split('_')[0])
    if not o: return D
    q = rel(D)
    for b, a in o.items(): q[:, IX[b]] = qm(q[:, IX[b]], ax([1, 0, 0], np.full(len(q), a)))
    return acc(q)
SW = np.array([IX[n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]]] if n[-1] in 'LR' else IX[n] for n in BODY])
def mirror(D, hip): return D[:, SW] * np.array([1., -1, -1, 1]), hip * [-1, 1, 1]
def at(D, hip, f, t):
    u = np.clip(np.asarray(t) * f, 0, len(D) - 1 - 1e-6); i = u.astype(int); k = u - i; return slerp(D[i], D[i + 1], np.broadcast_to(k[:, None], D[i].shape[:-1])), hip[i] + (hip[i + 1] - hip[i]) * k[:, None]
def reach(R, S, c, u, f):
    """the wrist, seen from the chest: collar bone, upper arm, forearm turned like that"""
    D1 = c; D2 = qm(D1, u); D3 = qm(D2, f); s = rotv(D1, np.broadcast_to(R.off[IX['uarm' + S]], D1.shape[:-1] + (3,))); e = s + rotv(D2, np.broadcast_to(R.off[IX['farm' + S]], s.shape)); return s, e, e + rotv(D3, np.broadcast_to(R.off[IX['hand' + S]], s.shape)), D1, D2, D3
def straight(R, S, old, new, k, q, bow=.10):
    """blending joint by joint swings a bent arm out to the side on its way down. so: the wrist takes the short way, a little in front of her, and the elbow goes from the side where it was to the side where it will be. old, new, q: [clav, uarm, farm] before, after, and as it was blended ; q is changed"""
    K = k[:, None]; O, N_ = reach(R, S, *old), reach(R, S, *new); s, e, w, D1, D2, D3 = reach(R, S, *q)
    far = np.linalg.norm(N_[2] - O[2], axis=-1, keepdims=True); to = O[2] + (N_[2] - O[2]) * K; to = to + np.array([0, 0, 1.]) * bow * 4 * K * (1 - K) * np.clip(far / .4, 0, 1.2)
    # which way an elbow points, seen along the line from shoulder to wrist: as an angle from where elbows point by themselves (down, back, and a little out), so that on its way from one side to the other it goes past there, and never the other way round
    u = un(to - s); flat = lambda v, u: v - (v * u).sum(-1, keepdims=True) * u; easy = un(np.array([.5 if S == 'L' else -.5, -.7, -.6])); ref = un(flat(np.broadcast_to(easy, u.shape), u)); side = np.cross(u, ref)
    def angle(s_, e_, w_): u_ = un(w_ - s_); v = flat(e_ - s_, u_); v = rotv(fromto(u_, u), v); return np.unwrap(np.arctan2((v * side).sum(-1) , (v * ref).sum(-1) + .004))[:, None]
    g0, g1 = angle(*O[:3]), angle(*N_[:3]); g = g0 * (1 - K) + g1 * K; p = ref * np.cos(g) + side * np.sin(g)
    lu, lf = np.linalg.norm(e - s, axis=-1, keepdims=True), np.linalg.norm(w - e, axis=-1, keepdims=True); d = np.clip(np.linalg.norm(to - s, axis=-1, keepdims=True), np.abs(lu - lf).max() + .02, (lu + lf) * .998); x = (lu * lu - lf * lf + d * d) / (2 * d); E_ = s + u * x + p * np.sqrt(np.maximum(lu * lu - x * x, 1e-9))
    D2 = qm(fromto(e - s, E_ - s), D2); D3 = qm(fromto(w - e, to - E_), D3); q[1] = qm(inv(D1), D2); q[2] = qm(inv(D2), D3); return q
def own(who):
    """forearms and hands, and what they must not go into: body, hips and thighs, as thick as they are in the clothes this one wears (measured on the skin: skin.py)"""
    w, r = dict(josie=(.045, .112), tess=(.045, .102), zach=(.05, .112), dell=(.06, .125), dad=(.064, .135))[who]
    return [(b + S, o, k) for S in 'LR' for b, o, k in (('farm', (0, 0, 0), .035), ('farm', (0, -.07, 0), .035), ('farm', (0, -.14, 0), .032), ('farm', (0, -.20, 0), .028), ('hand', (0, -.03, 0), .022), ('hand', (0, -.09, 0), .022))], \
        [(b, (k * w, y, z), r * q) for k in (-1, 1) for b, y, z, q in (('hips', .0, 0, 1), ('hips', .09, 0, 1), ('spine', .05, 0, 1), ('mid', .04, 0, 1), ('mid', .12, 0, .95), ('chest', .08, 0, .9))] + [('thigh' + S, (0, y, 0), k) for S in 'LR' for y, k in ((-.06, .08), (-.16, .075), (-.26, .07))]
class Reel:
    def __init__(s, who, T): s.who, s.R = who, RG.rig(who); s.t = np.arange(int(round(T * HZ)) + 1) / HZ; s.n = len(s.t); s.q = np.zeros((s.n, NB, 4)); s.q[..., 3] = 1; s.h = np.zeros((s.n, 3)); s.h[:, 1] = s.R.H; s.any = np.zeros(s.n, bool); s.ends = []; s.grips = [(0, .6, .6)]; s.marks = {}
    def lay(s, name, when, put, fade=.3, out=0, flip=False, only=None, up=0., pace=1., turn=None, y=None, sweep=False):
        """when: [(moment in the recording, moment here)...]; put: (moment in the recording, x, z, which way the hips face) ; up: how high the floor is there ; pace: steps longer or shorter than they were; turn: [(t here, angle)...] on top; y: how high the hips are at the moment of put; sweep: arms go round in the shoulders, not straight to where they are wanted"""
        D, hip, f = whole(name, s.who); D, hip = (mirror(D, hip) if flip else (D, hip)); W = np.array(when, float); a, b = W[0, 1], W[-1, 1]; I = np.where((s.t >= a - 1e-6) & (s.t <= b + 1e-6))[0]; t = s.t[I]; d0, h0 = at(D, hip, f, np.array([put[0]])); r = ax([0, 1, 0], np.array(put[3] - yaw(d0)[0]))
        clock = (lambda t: PC(W[:, 1], W[:, 0])(t)) if len(W) > 2 else (lambda t: np.interp(t, W[:, 1], W[:, 0])); fast = float((clock(np.array([b])) - clock(np.array([b - .02])))[0] / .02); rest = max((len(D) - 1) / f - W[-1, 0], .02) / max(fast, 1e-3)
        def piece(t):
            """how she is at these moments ; after the end it runs on, as far as the recording goes, for as long as the next one needs to take over"""
            over = np.maximum(t - b, 0); st = clock(np.minimum(t, b)) + fast * rest * (1 - np.exp(-over / rest)); d, h = at(D, hip, f, st); h = rotv(np.broadcast_to(r, (len(h), 4)), (h - h0 * [1, 0, 1]) * [pace, 1, pace]) + [put[1], 0, put[2]]; h[:, 1] += up if np.isscalar(up) else up(h[:, 0], h[:, 2]); d = qm(np.broadcast_to(r, d.shape), d)
            if turn is not None: a_ = keys(turn, t)[:, 0]; rr = ax([0, 1, 0], a_); c = np.array([put[1], 0, put[2]]); d = qm(np.broadcast_to(rr[:, None], d.shape), d); h = rotv(rr, h - c) + c
            if y is not None: h[:, 1] += y - h0[0, 1] - (up if np.isscalar(up) else up(np.array(put[1]), np.array(put[2])))
            return d, h
        bones = list(range(NB)) if only is None else [IX[n] for n in only]; half = only is not None and 'spine' in only and 'hips' not in only
        # only the upper half: her back stands the way theirs did, whatever the hips under it do
        def turns(d, I): q = rel(d); (q.__setitem__((slice(None), 1), qm(inv(s.q[I, 0]), d[:, 1])) if half else None); return q
        # what ends while this one is still on its way in does not vanish half way
        for o in [o for o in s.ends if a - 1e-6 <= o[0] < a + fade - 1e-6]:
            s.ends.remove(o); J_ = np.where((s.t > o[0] + 1e-6) & (s.t <= a + fade + 1e-6))[0]
            if len(J_): d_, h_ = o[2](s.t[J_]); q_ = o[3](d_, J_); [s.q.__setitem__((J_, i), q_[:, i]) for i in o[1]]; (s.h.__setitem__(J_, h_), s.any.__setitem__(J_, True)) if 0 in o[1] else None
        d, h = piece(t); q = turns(d, I)
        s.ends = [(e, [i for i in B_ if i not in bones] if a + fade <= e + 1e-6 and b > e else B_, p_, q_) for e, B_, p_, q_ in s.ends]      # (what this one has taken over already is not theirs to go on with)
        if not out and b < s.t[-1] - 1e-6: s.ends.append((b, bones, piece, turns))
        k = ss((t - a) / fade) if fade else np.ones(len(t)); k = np.where(s.any[I], k, 1.)
        if out: k = k * (1 - ss((t - (b - out)) / out))
        was = {S: [s.q[I, IX[n + S]].copy() for n in ('clav', 'uarm', 'farm')] for S in 'LR'} if (only is None or 'uarmL' in only) and not sweep else {}
        for i in bones: s.q[I, i] = slerp(s.q[I, i], q[:, i], k)
        for S, o in was.items():
            j = [IX[n + S] for n in ('clav', 'uarm', 'farm')]; m = np.where((k > 1e-4) & (k < 1 - 1e-4) & s.any[I])[0]
            if len(m): c = straight(s.R, S, [x[m] for x in o], [q[m][:, i] for i in j], k[m], [s.q[I[m], i] for i in j]); s.q[I[m], j[1]] = c[1]; s.q[I[m], j[2]] = c[2]
        if only is None or 'hips' in only: s.h[I] += (h - s.h[I]) * k[:, None]; s.any[I] = True
        return s
    def bend(s, bone, K, own=False):
        """turns a bone some more: K = [(t, about x (nods), about y (turns), about z (tilts))...], in her own space (or in that of the bone)"""
        v = keys(K, s.t); i = IX[bone]; e = exp(v); D = acc(s.q)
        if own: s.q[:, i] = qm(s.q[:, i], e); return s
        y = ax([0, 1, 0], yaw(D)); g = qm(qm(y, e), inv(y)); p = D[:, UP[i]] if UP[i] >= 0 else np.broadcast_to([0, 0, 0, 1.], (s.n, 4)); s.q[:, i] = qm(qm(qm(inv(p), g), p), s.q[:, i]); return s
    def shift(s, K): s.h += keys(K, s.t); return s
    def grip(s, *K): s.grips = list(K); return s
    def fit(s, **k): s.F = Fit(s.R, s.q, s.h, HZ, **k); s.F.apart(*own(s.who)); return s.F
    def solve(s, n=10, say=False, soft=True):
        s.q, s.D, s.h = s.F.run(n, say)
        if soft: s.soften(say)
        return s
    def along(s, S, D, P, X, on):
        """X: where the wrist goes and how the hand is turned (T x 7), in the world. -> the three joints"""
        p_, q_ = X[:, :3], un(X[:, 3:]); q_ = cont(q_); sh, e, w = P[:, IX['uarm' + S]], P[:, IX['farm' + S]], P[:, IX['hand' + S]]; lu, lf = np.linalg.norm(e - sh, axis=-1, keepdims=True), np.linalg.norm(w - e, axis=-1, keepdims=True); g = p_ - sh; d = np.clip(np.linalg.norm(g, axis=-1, keepdims=True), np.abs(lu - lf).max() + .02, (lu + lf) * .9996); u = un(g)
        r = rotv(fromto(un(w - sh), u), e - sh); r = r - (r * u).sum(-1, keepdims=True) * u; c = np.clip(np.linalg.norm(r, axis=-1, keepdims=True) / .06, 0, 1); rs = gaussian_filter1d(r, 5, axis=0); rs = rs - (rs * u).sum(-1, keepdims=True) * u; r = un(un(r) * c + un(rs) * (1 - c)); x = (lu * lu - lf * lf + d * d) / (2 * d); el = sh + u * x + r * np.sqrt(np.maximum(lu * lu - x * x, 1e-9)); to = sh + u * d; k = (~on)[:, None]
        D2 = np.where(k, qm(fromto(un(e - sh), un(el - sh)), D[:, IX['uarm' + S]]), D[:, IX['uarm' + S]]); D3 = np.where(k, qm(fromto(un(w - e), un(to - el)), D[:, IX['farm' + S]]), D[:, IX['farm' + S]]); Dh = np.where(k, q_, D[:, IX['hand' + S]])
        return np.concatenate([cont(qm(inv(up), now)) for now, up in ((D2, D[:, IX['clav' + S]]), (D3, D2), (Dh, D3))], 1)
    def soften(s, say=False):
        """a hand sets out in good time for what it takes hold of, and comes away from it no faster than people do. what it holds, and how, stays as it is"""
        F = s.F; D = acc(s.q); P = s.R.fk(D, s.h); E_ = {}
        for S in 'LR':
            i = IX['hand' + S]; on, via = np.zeros(s.n, bool), np.zeros(s.n, bool)
            for n, (j, o, to, w) in enumerate(F.pts):
                if j != i or not w.any(): continue
                e = np.diff(np.r_[0, (w > .5 * w.max()).astype(int), 0]); w = w.copy(); to = to.copy()
                for a, b in zip(np.where(e == 1)[0], np.where(e == -1)[0] - 1):
                    if b - a < 4: via[a:b + 1] = True; continue
                    # what begins or ends a moment after the beginning, or before the end, is there from the beginning, or to the end
                    if 0 < a < 15: to[:a] = to[a]; w[:a] = w[a]; a = 0
                    if s.n - 16 < b < s.n - 1: to[b + 1:] = to[b]; w[b + 1:] = w[b]; b = s.n - 1
                    on[a:b + 1] = True
                F.pts[n] = (j, o, to, w)
            if on.any() and not on.all(): E_[S] = on, via & ~on
        if not E_: return
        soft = {}
        for S, (on, via) in E_.items():
            # several ways to get there: round in the joints or along a line, with the least jerk or from one way into the other, slower or faster. for every gap the one that looks most like a person
            J = [IX[b + S] for b in ('uarm', 'farm', 'hand')]; f = P[:, IX['hand' + S]]; X = np.concatenate([cont(s.q[:, j]) for j in J], 1); e = np.diff(np.r_[0, (~on).astype(int), 0]); best = {}
            def look(q, a, b):
                lo, hi = max(0, a - 4), min(s.n, b + 5); t = s.q.copy()
                for n, j in enumerate(J): t[a:b + 1, j] = un(q[a:b + 1, 4 * n:4 * n + 4])
                A_ = acc(t); p = s.R.fk(A_, s.h); h, l, ch = p[lo:hi, IX['hand' + S]], p[lo:hi, IX['farm' + S]], p[lo:hi, IX['chest']]; v = np.linalg.norm(np.diff(h - ch, axis=0), axis=-1).max() * HZ; c = lambda p: np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=-1).max() * 100
                return (v / 1.9) ** 2 + (c(h) / 1.5) ** 2 + (c(l) / 1.5) ** 2 + .5 * (np.linalg.norm(h - f[lo:hi], axis=-1).max() / .35) ** 2 + (.6 * max([np.linalg.norm(push(p[:, i] + rotv(A_[:, i], o), r)[lo:hi], axis=-1).max() for B_, push, _ in F.walls for i, o, r in B_ if BODY[i] in ('hand' + S, 'farm' + S)] or [0]) / .03), v, c(h)
            G0 = list(zip(np.where(e == 1)[0], np.where(e == -1)[0] - 1)); ways = [('as it was', X)]
            for k_ in (.15, .25, .35): ways.append((f'joints {k_}', easy(f, on, via, X, kap=k_)))
            for k_ in (.6, .8, 1.): ways.append((f'joints over {k_}', over(f, on, X, k_))); ways.append((f'line over {k_}', s.along(S, D, P, over(f, on, np.concatenate([f, cont(D[:, J[2]])], 1), k_), on)))
            for k_ in (.2, .35): ways.append((f'line {k_}', s.along(S, D, P, easy(f, on, via, np.concatenate([f, cont(D[:, J[2]])], 1), kap=k_), on)))
            for a, b in G0:
                c = [look(x, a, b) for _, x in ways]; w = int(np.argmin([x[0] for x in c])); best[a] = w; s.q[a:b + 1, J[0]], s.q[a:b + 1, J[1]], s.q[a:b + 1, J[2]] = (un(ways[w][1][a:b + 1, 4 * n:4 * n + 4]) for n in range(3))
                if say: print(f'   {S} free {s.t[a]:.2f}-{s.t[b]:.2f}: {c[0][1]:.1f} m/s, jolt {c[0][2]:.1f} -> {ways[w][0]}: {c[w][1]:.1f} m/s, jolt {c[w][2]:.1f}')
            soft[S] = s.R.fk(acc(s.q), s.h)[:, IX['hand' + S]], np.where(on, 0, 1.)
        # and where that leads through something, round it. only her arms give way, and only while they are free
        G_ = Fit(s.R, s.q, s.h, HZ, hips=100, smooth=.09, stiff={n: 100 for n in BODY if n[:4] not in ('uarm', 'farm', 'hand')})
        for S, (p, k) in soft.items(): G_.pin('hand' + S, [0, 0, 0], p, k, 6); G_.pin('hand' + S, [0, 0, 0], P[:, IX['hand' + S]], 1 - k, 60); G_.pin('farm' + S, [0, 0, 0], P[:, IX['farm' + S]], 1 - k, 30); G_.face('hand' + S, D[:, IX['hand' + S]], 1 - k, 10)
        for S in set('LR') - set(soft): [G_.pin(b + S, [0, 0, 0], P[:, IX[b + S]], 1., 60) for b in ('farm', 'hand')]
        G_.walls, G_.pairs = F.walls, F.pairs; s.q, s.D, s.h = G_.run(5, False, 0); F.q0, F.h0, F.x = s.q.copy(), s.h.copy(), F.x * 0
    def X(s): return s.R.fk(acc(s.q), s.h)
    def pt(s, bone, o=(0, 0, 0)): D = acc(s.q); P = s.R.fk(D, s.h); return P[:, IX[bone]] + rotv(D[:, IX[bone]], np.asarray(o, float))
    def on(s, *w):
        """how much, over time: on between a and b, for each (a, b) ; it is there at once: what comes before and after bends towards it by itself"""
        k = np.zeros(s.n)
        for a, b in w: k = np.maximum(k, ((s.t >= a - 1e-6) & (s.t <= b + 1e-6)).astype(float))
        return k
    def via(s, bone, o, K, w=12., wide=.0):
        """on the way: K = [(t, x, y, z)...], None where it does not matter"""
        for t, *p in K: k = np.exp(-((s.t - t) / max(wide, 1e-3)) ** 2) if wide else (np.abs(s.t - t) < .5 / HZ).astype(float); s.F.pin(bone, o, np.array(p, float), k, w)
        return s
    def write(s, fps=30):
        st = HZ // fps; g = keys(s.grips, s.t); g = np.concatenate([g, np.ones((s.n, 2))], 1) if g.shape[1] == 2 else g; return s.q[::st], g[::st], s.h[::st], fps
def over(f, on, X, k=1., far=.95, t0=.26):
    """the same, another way: from where it let go over into what it was, and from that over into where it takes hold, each in the time it takes a person to go that far (k: times that)"""
    X = np.asarray(X, float); out = X.copy(); N = len(f); e = np.diff(np.r_[0, (~on).astype(int), 0])
    for a, b in zip(np.where(e == 1)[0], np.where(e == -1)[0] - 1):
        A, B = a - 1, b + 1; I = np.arange(a, b + 1); L = (B - A) / HZ; ends = []
        for at, way in ((A, 1), (B, -1)):
            if not 0 <= at < N: ends.append(None); continue
            T = .4
            for _ in range(4): j = np.clip(at + way * int(T * HZ), max(A, 0), min(B, N - 1)); T = np.clip((t0 + far * np.linalg.norm(f[j] - f[at])) * k, .2, 1.2)
            v = (X[at] - X[at - way * 2]) / 2 * HZ if 0 <= at - way * 2 < N else X[at] * 0; t = np.abs(I - at) / HZ; ends.append((X[at] + v * (.1 * (1 - np.exp(-t / .1)))[:, None], ss(t / min(T, L))))
        if ends[0] is None and ends[1] is None: continue
        if ends[0] is None or ends[1] is None: way, g = ends[0] or ends[1]
        else: m = ss((I - A) / (B - A))[:, None]; way = ends[0][0] * (1 - m) + ends[1][0] * m; g = ends[0][1] * ends[1][1]
        out[I] = way + (X[I] - way) * g[:, None]
    return out
def easy(f, on, via, X, far=.95, t0=.26, kap=.35):
    """f: where the hand is (T x 3), X: what is to change smoothly (T x n: how the joints turn), fixed where on is. between that it stays close to what it was, but leaves slowly and comes slowly: the farther, the longer that takes. (the way with the least jerk that is near f: nearer and nearer, the longer ago it let go)"""
    f = np.asarray(f, float); X = np.asarray(X, float); out = X.copy(); N = len(f); e = np.diff(np.r_[0, (~on).astype(int), 0]); t1 = .045
    for a, b in zip(np.where(e == 1)[0], np.where(e == -1)[0] - 1):
        L = b - a + 1; lo, hi = max(0, a - 3), min(N - 1, b + 3); I = np.arange(lo, hi + 1); n = len(I); tau = np.full(n, t1)
        for at, way in ((a - 1, 1), (b + 1, -1)):
            if not 0 <= at < N: continue
            T = .4
            for _ in range(4): j = np.clip(at + way * int(T * HZ), lo, hi); T = np.clip(t0 + far * np.linalg.norm(f[j] - f[at]), .3, 1.1)
            tau = np.maximum(tau, t1 + kap * T * (1 - np.clip(np.abs(I - at) / HZ / T, 0, 1)))
        m = (t1 / tau) ** 6; m = np.where(via[I], np.maximum(m, .15), m); fix = (I < a) | (I > b); fr = ~fix
        if n < 8 or not fix.any(): continue
        D3 = np.zeros((n - 3, n)); k = np.arange(n - 3); D3[k, k], D3[k, k + 1], D3[k, k + 2], D3[k, k + 3] = -1, 3, -3, 1; A = (t1 * HZ) ** 6 * D3.T @ D3 + np.diag(m); B = m[:, None] * X[I]
        out[I[fr]] = np.linalg.solve(A[np.ix_(fr, fr)], B[fr] - A[np.ix_(fr, fix)] @ X[I[fix]])
    return out
def loop(name, who, a, b, fade, put, make=None, **k):
    """a piece that can go on and on: its end runs softly into its beginning. make(r): what is done to it"""
    T = b - a; r = Reel(who, T); D, hip, f = whole(name, who); e = Reel(who, fade); r.lay(name, [(a, 0), (b, T)], put, **k); e.lay(name, [(b, 0), (b + fade, fade)], put, **k); w = 1 - ss(e.t / fade); n = e.n
    for i in range(NB): r.q[:n, i] = slerp(r.q[:n, i], e.q[:, i], w)
    r.h[:n] += (e.h - r.h[:n]) * w[:, None]; r.q[-1] = r.q[0]; r.h[-1] = r.h[0]; return r
def arc(r, a, b, p0, p1, g=9.81, soft=.16):
    """nothing holds her up between a and b: the hips fall from p0 to p1. before and after that they are led there"""
    T = b - a; p0, p1 = np.array(p0, float), np.array(p1, float); v = (p1 - p0) / T; v[1] += g * T / 2; u = np.clip(r.t - a, 0, T); w = p0 + v * u[:, None]; w[:, 1] -= g * u * u / 2; d = w - r.h; i, j = np.searchsorted(r.t, a - 1e-6), np.searchsorted(r.t, b - 1e-6); o = np.zeros_like(r.h); o[i:j + 1] = d[i:j + 1]; return o, v, v - np.array([0, g * T, 0])
# where feet stand still in the recording they stand still here, on the ground there is
def steps(r, F, a, b, ground, sides='LR', slow=.45, low=.06, least=.10, say=False, fix={}):
    """ground(x, z) -> height. between a and b. fix: {(side, number): (x, z)} puts one of them somewhere else"""
    D = acc(r.q); P = r.R.fk(D, r.h); out = []
    for S in sides:
        b_ = P[:, IX['toe' + S]] + rotv(D[:, IX['toe' + S]], np.array([0, .0, .02])); v = np.linalg.norm(np.gradient(b_, axis=0), axis=-1) * HZ; h = b_[:, 1] - ground(b_[:, 0], b_[:, 2]); I = (r.t >= a) & (r.t <= b); base = np.percentile(h[I], 8); on = I & (v < slow) & (h < base + low); e = np.diff(np.r_[0, on.astype(int), 0]); n = 0
        for i, j in zip(np.where(e == 1)[0], np.where(e == -1)[0] - 1):
            if (j - i) / HZ < least: continue
            m = slice(i, j + 1); x, z = fix.get((S, n), (b_[m, 0].mean(), b_[m, 2].mean())); k = np.zeros(r.n); k[m] = 1; F.pin('toe' + S, [0, 0, .02], np.array([x, ground(x, z) + .002, z]), k); out.append((S, n, round(r.t[i], 2), round(r.t[j], 2), round(float(x), 2), round(float(z), 2))); n += 1
    if say: print(*out, sep='\n')
    return out
def tilt(r, F, k, nrm, sides='LR', w=3.):
    """feet lie on the slope the way they would lie on flat ground"""
    D = acc(r.q); g = fromto(np.array([0, 1., 0]), np.asarray(nrm, float))
    for S in sides: F.face('foot' + S, qm(np.broadcast_to(g, (r.n, 4)), D[:, IX['foot' + S]]), k, w)
# ---- what is in the way. every box says which ways out of it there are
def boxes(B, more=()):
    """B: [(x0, x1, y0, y1, z0, z1, 'ways out: +y-z...')], more: [(normal, distance, where(p) -> bool)] : ground that may slope"""
    def push(p, r):
        out = np.zeros_like(p)
        for x0, x1, y0, y1, z0, z1, ways in B:
            lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); c = np.clip(p, lo, hi); d = p - c; n = np.linalg.norm(d, axis=-1); inside = n < 1e-9; near = (n < r) & ~inside
            # outside, but closer than it is round: straight away from the nearest place on it
            v = np.where(near[:, None], d / np.maximum(n, 1e-9)[:, None] * (r - n)[:, None], 0.); best = np.full(len(p), 1e9); e = np.zeros_like(p)
            for w in (ways[i:i + 2] for i in range(0, len(ways), 2)):
                a = 'xyz'.index(w[1]); g = (hi[a] - p[:, a] + r) if w[0] == '+' else (p[:, a] - lo[a] + r); u = np.zeros(3); u[a] = 1 if w[0] == '+' else -1; m = g < best; best = np.where(m, g, best); e = np.where(m[:, None], g[:, None] * u, e)
            v = np.where(inside[:, None], e, v); big = np.linalg.norm(v, axis=-1) > np.linalg.norm(out, axis=-1); out = np.where(big[:, None], v, out)
        for nrm, dist, where in more:
            nrm = un(np.asarray(nrm, float)); g = r - (p @ nrm - dist); v = np.where(((g > 0) & where(p))[:, None], g[:, None] * nrm, 0.); big = np.linalg.norm(v, axis=-1) > np.linalg.norm(out, axis=-1); out = np.where(big[:, None], v, out)
        return out
    return push
UPPER = ['spine', 'mid', 'chest', 'neck', 'head'] + [n + S for S in 'LR' for n in ('clav', 'uarm', 'farm', 'hand')]
def quiet(r, bones, k=.3):
    """what these do in the recording matters less than where they are"""
    for n in bones: i = IX[n]; q = cont(r.q[:, i]); m = un(q.mean(0)); r.q[:, i] = slerp(np.broadcast_to(m, q.shape), q, np.full(len(q), k))
    return r
def still(r, bones, t0, t1):
    """until t0 these stay as they are at the beginning, from t1 on they do what the recording does"""
    k = ss((r.t - t0) / (t1 - t0))
    for n in bones: i = IX[n]; q = cont(r.q[:, i]); r.q[:, i] = slerp(np.broadcast_to(q[:1], q.shape), q, k)
    return r
ARMS_ = [n + S for S in 'LR' for n in ('uarm', 'farm', 'hand')]
FLAT = lambda s: qm(ax([0, 0, 1], np.array(s * 1.45)), ax([1, 0, 0], np.array(-1.42))); PALM = .047
