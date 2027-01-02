"""fit.py: lays a recorded movement onto one of our bodies in a real place. hands and feet are put where things are, nothing goes through anything,
and everything else stays as close to the recording as it can: one big least squares problem over all the frames at once (after Gleicher, 'Retargetting motion to new characters')"""
import numpy as np; from scipy.linalg import solveh_banded; from rig import *
M = 3 + 3 * NB; ANC = []          # for every bone: the bones it hangs on, itself too
for i in range(NB):
    a, c = [], i
    while c >= 0: a.append(c); c = UP[c]
    ANC.append(a[::-1])
def log(q): q = q * np.where(q[..., 3:] < 0, -1, 1); s = np.linalg.norm(q[..., :3], axis=-1, keepdims=True); return q[..., :3] * np.where(s > 1e-6, 2 * np.arctan2(s, q[..., 3:]) / np.maximum(s, 1e-9), 2)
def exp(v): t = np.linalg.norm(v, axis=-1, keepdims=True); return np.concatenate([v * np.where(t > 1e-6, np.sin(t / 2) / np.maximum(t, 1e-9), .5), np.cos(t / 2)], -1)
def skew(v): o = np.zeros(v.shape[:-1] + (3, 3)); x, y, z = np.moveaxis(v, -1, 0); o[..., 0, 1], o[..., 0, 2], o[..., 1, 0], o[..., 1, 2], o[..., 2, 0], o[..., 2, 1] = -z, y, z, -x, -y, x; return o
# how unwilling each joint is to leave the recording (per radian), and the hips (per metre)
STIFF = dict(hips=2.2, spine=2.0, mid=2.0, chest=2.0, neck=1.2, head=1.2, clavL=1.6, clavR=1.6, uarmL=.5, uarmR=.5, farmL=.5, farmR=.5, handL=.8, handR=.8, thighL=.6, thighR=.6, shinL=.5, shinR=.5, footL=.7, footR=.7, toeL=1., toeR=1.)
# nobody locks a knee or an elbow: a limb that is dead straight and then starts to bend jumps at the joint. and nobody folds one up completely. (which way it bends, how far it always is and how far it can, in radians)
BENT = dict(shinL=(1, .24, 2.55), shinR=(1, .24, 2.55), farmL=(-1, .20, 2.5), farmR=(-1, .20, 2.5))
def bend(q, way): a = log(q)[..., 0] * way; return np.where(a < -1, a + 2 * np.pi, a)
class Fit:
    """q: T x bones x 4, how far each bone has turned from the one it hangs on. hip: T x 3"""
    def __init__(s, R, q, hip, fps=60, stiff={}, hips=2.5, smooth=.13):
        s.R, s.q0, s.h0, s.fps, s.T = R, q.copy(), hip.copy(), fps, len(q); s.x = np.zeros((s.T, M)); w = {**STIFF, **stiff}; s.w = np.concatenate([np.full(3, hips)] + [np.full(3, w[n]) for n in BODY]) ** 2; s.sm = (smooth * fps) ** 2; s.pts, s.rots, s.walls, s.pairs = [], [], [], []
    # smooth: how many seconds a change takes to come and to go
    # k: how much at each moment (T), o: where on the bone, standing at ease, p: where it has to be (T x 3)
    def pin(s, bone, o, p, k, w=40.): s.pts.append((IX[bone], np.asarray(o, float), np.broadcast_to(np.asarray(p, float), (s.T, 3)), np.broadcast_to(np.asarray(k, float), (s.T,)) * w))
    def face(s, bone, q, k, w=6.): s.rots.append((IX[bone], np.broadcast_to(np.asarray(q, float), (s.T, 4)), np.broadcast_to(np.asarray(k, float), (s.T,)) * w))
    # balls: [(bone, o, radius)], push(p, r) -> T x 3: the way out for a ball at p (nothing, if it is free)
    def keep(s, balls, push, w=30.): s.walls.append(([(IX[b], np.asarray(o, float), r) for b, o, r in balls], push, w))
    # somebody's own arms and their own body: balls on the one that stay out of the balls on the other
    def apart(s, arms, body, w=30.): s.pairs.append(([(IX[b], np.asarray(o, float), r) for b, o, r in arms], [(IX[b], np.asarray(o, float), r) for b, o, r in body], w))
    def pose(s): q = qm(exp(s.x[:, 3:].reshape(s.T, NB, 3)), s.q0); D = acc(q); return q, D, s.h0 + s.x[:, :3]
    def run(s, n=8, say=False, first=6):
        # where hands and feet go comes first; what is in the way comes after that
        if (s.walls or s.pairs) and first: W, Q, s.walls, s.pairs = s.walls, s.pairs, [], []; s.run(first, say, 0); s.walls, s.pairs = W, Q
        T = s.T; n += 14 if s.pairs else 0; less, was = 1., 9.
        for it in range(n):
            q, D, h = s.pose(); P = s.R.fk(D, h); Dp = np.stack([q2m(D[:, UP[i]]) if UP[i] >= 0 else np.broadcast_to(np.eye(3), (T, 3, 3)) for i in range(NB)], 1); A = np.zeros((T, M, M)); b = np.zeros((T, M)); err = 0.
            A[:, range(M), range(M)] += s.w; b -= s.w * s.x
            # only the moments that matter, and only the joints that can help
            def add(i, I, J, r, w):
                c = np.r_[0:3, [3 + 3 * a + k for a in ANC[i] for k in range(3)]]; J = J * w[:, None, None]; r = r * w[:, None]; g = np.ix_(I, c, c); A[g] += np.swapaxes(J, 1, 2) @ J; b[np.ix_(I, c)] += (np.swapaxes(J, 1, 2) @ r[..., None])[..., 0]
            def jac(i, p, I): return np.concatenate([np.broadcast_to(np.eye(3), (len(I), 3, 3))] + [-skew(p - P[I, a]) @ Dp[I, a] for a in ANC[i]], 2)
            for i, o, to, w in s.pts:
                I = np.nonzero(w)[0]
                if len(I): p = P[I, i] + rotv(D[I, i], o); r = to[I] - p; add(i, I, jac(i, p, I), r, w[I]); err = max(err, (np.linalg.norm(r, axis=-1) * (w[I] > w.max() * .9)).max())
            for i, to, w in s.rots:
                I = np.nonzero(w)[0]
                if len(I): add(i, I, np.concatenate([np.zeros((len(I), 3, 3))] + [Dp[I, a] for a in ANC[i]], 2), log(qm(to[I], inv(D[I, i]))), w[I])
            for n, (way, least, most) in BENT.items():
                i = IX[n]; a = bend(q[:, i], way); r = np.maximum(least - a, 0) - np.maximum(a - most, 0); I = np.nonzero(r)[0]
                if len(I): J = np.zeros((len(I), 1, 3 + 3 * len(ANC[i]))); J[:, 0, -3] = way; add(i, I, J, r[I, None], np.full(len(I), 4.))
            worst = 0.
            for balls, push, w in s.walls:
                for i, o, rad in balls:
                    p = P[:, i] + rotv(D[:, i], o); v = push(p, rad); d = np.linalg.norm(v, axis=-1); worst = max(worst, d.max()); I = np.nonzero(d > 0)[0]
                    if len(I): add(i, I, ((v[I] / d[I, None])[:, None, :] @ jac(i, p[I], I)), d[I, None], np.full(len(I), w))
            own = 0.
            for arms, body, w in s.pairs:
                at = [(j, o, rb, P[:, j] + rotv(D[:, j], o)) for j, o, rb in body]
                for i, o, ra in arms:
                    p = P[:, i] + rotv(D[:, i], o)
                    for j, _, rb, c in at:
                        g = p - c; l = np.linalg.norm(g, axis=-1); d = ra + rb - l; I = np.nonzero(d > 0)[0]
                        if not len(I): continue
                        own = max(own, d.max()); u = (g[I] / np.maximum(l[I], 1e-6)[:, None])[:, None, :]; K = np.zeros((len(I), 1, M)); K[:, :, np.r_[0:3, [3 + 3 * a + k for a in ANC[i] for k in range(3)]]] = u @ jac(i, p[I], I); K[:, :, np.r_[0:3, [3 + 3 * a + k for a in ANC[j] for k in range(3)]]] -= u @ jac(j, c[I], I)
                        n_ = np.nonzero(np.abs(K[:, 0]).max(0) > 1e-9)[0]; K = K[:, :, n_] * w; A[np.ix_(I, n_, n_)] += np.swapaxes(K, 1, 2) @ K; b[np.ix_(I, n_)] += K[:, 0] * (d[I] * w)[:, None]
            # what is changed changes smoothly: no quick turns in it
            c = s.sm ** 2 * s.w; B = np.zeros((2 * M + 1, T * M)); mid = np.zeros((T, M)); o1 = np.zeros((T, M)); o2 = np.zeros((T, M))
            mid[:-2] += c; mid[1:-1] += 4 * c; mid[2:] += c; o1[1:-1] += -2 * c; o1[2:] += -2 * c; o2[2:] += c; X = s.x; dd = X[:-2] - 2 * X[1:-1] + X[2:]; b[:-2] -= c * dd; b[1:-1] += 2 * c * dd; b[2:] -= c * dd
            A[:, range(M), range(M)] += mid; n2 = 2 * M
            for k in range(M): r = np.arange(M - k); v = A[:, r, r + k]; B[n2 - k, (np.arange(T)[:, None] * M + r + k).ravel()] = v.ravel()
            B[n2 - M, M:] = o1[1:].ravel(); B[0, 2 * M:] = o2[2:].ravel(); dx = solveh_banded(B, b.ravel(), overwrite_ab=True, overwrite_b=True, check_finite=False).reshape(T, M); m = np.abs(dx).max(); less, was = max(.25, less * .6) if m > was * 1.02 else min(1., less * 1.25), float(m); s.x += dx * min(1, .6 / m) * (1 if own < .012 else .5) * less        # (steps that grow again go to and fro: half as far, then)
            if say == 2: k = np.unravel_index(np.abs(dx).argmax(), dx.shape); print('      most:', BODY[(k[1] - 3) // 3] if k[1] > 2 else 'where the hips are', 'xyz'[k[1] % 3], 'at', round(k[0] / s.fps, 2), 'to', round(float(s.x[k]), 2))
            if say: print('  ', it, 'off by', round(err * 1000, 1), 'mm, inside', round(worst * 1000, 1), 'mm, in herself', round(own * 1000, 1), 'mm, step', round(float(m), 4))
            if m < 2e-3 or s.pairs and m < .012 and own < .012 and it > 5: break
        s.err, s.worst = err, worst; return s.pose()
    def tell(s, t, least=.012):
        """what could not be had"""
        q, D, h = s.pose(); P = s.R.fk(D, h)
        for i, o, to, w in s.pts:
            d = np.linalg.norm(to - P[:, i] - rotv(D[:, i], o), axis=-1) * (w > w.max() * .9); k = d.argmax()
            if d[k] > least: print('   ', BODY[i], 'is', round(d[k] * 1000), 'mm off at', round(t[k], 2), 'wants', to[k].round(2), 'is at', (P[k, i] + rotv(D[k, i], o)).round(2), 'of', round(t[np.where(w > 0)[0][0]], 2), round(t[np.where(w > 0)[0][-1]], 2))
        for arms, body, w in s.pairs:
            for i, o, ra in arms:
                p = P[:, i] + rotv(D[:, i], o); d = np.stack([ra + rb - np.linalg.norm(p - P[:, j] - rotv(D[:, j], c), axis=-1) for j, c, rb in body], 1); k, m = np.unravel_index(d.argmax(), d.shape)
                if d[k, m] > least: print('   ', BODY[i], o, 'is', round(d[k, m] * 1000), 'mm in her own', BODY[body[m][0]], 'at', round(t[k], 2), '; longer than that:', round((d.max(1) > least).sum() * (t[1] - t[0]), 2), 's')
        for balls, push, w in s.walls:
            for i, o, rad in balls:
                p = P[:, i] + rotv(D[:, i], o); d = np.linalg.norm(push(p, rad), axis=-1); k = d.argmax()
                if d[k] > least: print('   ', BODY[i], o, 'is', round(d[k] * 1000), 'mm inside at', round(t[k], 2), 'at', p[k].round(2), '; longer than that:', round((d > least).sum() * (t[1] - t[0]), 2), 's')
