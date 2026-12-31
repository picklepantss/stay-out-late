"""locks of curly hair, grown strand by strand and photographed, to be hung on her head afterwards. -> ../tex/curls.png"""
import numpy as np, math, sys, os
W_, L_ = .052, .36; rng = np.random.default_rng(5); NT = 8; TAU = math.tau
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noise(n, m, f, r): k = r.normal(0, 1, (n, int(m / f) + 4)); x = np.arange(m) / f; i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); return k[:, i] * (1 - t) + k[:, i + 1] * t
def lock(kind, r):
    """strands of one lock: a few coils that wind round one another, and what has come loose from them"""
    M = 190; s = np.linspace(0, 1, M); out = []; rad = []
    ncoil, N, lam, A, loose = [(2, 190, .058, .0125, .05), (1, 260, .064, .0150, .05), (2, 170, .050, .0110, .07), (1, 240, .072, .0160, .06), (3, 125, .048, .0090, .08), (2, 170, .062, .0120, .10), (1, 60, .060, .0095, .3), (0, 34, .07, .012, 1.)][kind]
    for c in range(max(1, ncoil)):
        ph = r.uniform(0, TAU); cx = (c - (ncoil - 1) / 2) * .0150 + r.normal(0, .002) if ncoil else 0; Ln = L_ * r.uniform(.84, .97); l0 = lam * r.uniform(.88, 1.14); a0 = A * r.uniform(.8, 1.15); dirc = r.choice([-1, 1]); n = N
        drift = noise(1, M, 60, r)[0] * .003 * s
        for j in range(n):
            ls = r.random() < loose; ln = Ln * (r.uniform(.72, 1.0) if not ls else r.uniform(.45, 1.0)); t = s * ln; ramp = .08 + .92 * sm(.05, .36, s); tight = .85 + .45 * s
            p = ph + TAU * t / l0 * tight + (r.normal(0, .30) if not ls else r.normal(0, 1.1)) + noise(1, M, 26, r)[0] * (.10 if not ls else .35); a = a0 * (1 + r.normal(0, .16)) * ramp * (1 - .35 * sm(.8, 1, s))
            rho = (.0082 * (1 - ramp) + .0033 * ramp) * (1 - .55 * sm(.75, 1, s)); o = r.normal(0, 1, (2, 1)) * rho * (1 if not ls else 1.7)
            fr = noise(2, M, 9, r) * (.00035 if not ls else .0008); x = cx * (1 - .25 * s) + drift + a * np.sin(p) + o[0] + fr[0]; y = dirc * a * .9 * np.cos(p) + o[1] + fr[1]; out.append(np.c_[x, y, -t]); rad.append(.00017 * (1 - .75 * sm(.72, 1, s)) * r.uniform(.8, 1.15))
    return np.array(out), np.array(rad)
def main(big=4096, out=2048):
    """every hair is drawn from the back forward; one deep inside a lock gets less light, and each catches it where it turns across"""
    P, R, T = [], [], []
    for k in range(NT):
        r = np.random.default_rng(100 + k); p, q = lock(k, r); q_ = p[..., 0] * .90; e = W_ * .34; z = W_ * .135; p[..., 0] = np.where(np.abs(q_) > e, np.sign(q_) * (e + z * np.tanh((np.abs(q_) - e) / z)), q_) + (k + .5) * W_; P.append(p); R.append(q); T.append(np.clip(r.normal(.72, .15, len(p)), .35, 1.1))
    P, R, T = np.concatenate(P), np.concatenate(R), np.concatenate(T); n, M = P.shape[:2]; m = 1900; s = np.linspace(0, M - 1, m); i = np.minimum(s.astype(int), M - 2); t = (s - i)[None, :, None]; p0, p1, p2, p3 = P[:, np.maximum(i - 1, 0)], P[:, i], P[:, i + 1], P[:, np.minimum(i + 2, M - 1)]
    Q = .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3); G = np.gradient(Q, axis=1); G /= np.linalg.norm(G, axis=-1, keepdims=True) + 1e-12; rd = R[:, i]
    x, y, d = Q[..., 0] / (W_ * NT) * big, -Q[..., 2] / L_ * big, Q[..., 1]      # small d is towards us
    # how much hair lies in front of, and lit side of, each bit
    c = 24; nz = 20; zi = np.clip(((d - d.min()) / (d.max() - d.min()) * nz).astype(int), 0, nz - 1); gx, gy = np.clip((x / c).astype(int), 0, big // c), np.clip((y / c).astype(int), 0, big // c); H = np.zeros((nz, big // c + 1, big // c + 1)); np.add.at(H, (zi, gy, gx), 1.); H = np.cumsum(H, 0) / 95.; from scipy.ndimage import gaussian_filter as gf; H = np.array([gf(h, .8) for h in H]); occ = np.exp(-.55 * np.where(zi > 0, H[np.maximum(zi - 1, 0), gy, gx], 0))
    L = np.array([-.35, -.75, .55]); L /= np.linalg.norm(L); V = np.array([0, -1., 0]); h = (L + V) / np.linalg.norm(L + V); td, th = G @ L, G @ h; dif = np.sqrt(np.clip(1 - td ** 2, 0, 1)); spc = np.clip(1 - th ** 2, 0, 1) ** 22; lum = T[:, None] * (.30 + .52 * dif) * (.22 + .78 * occ) + .30 * spc * occ * T[:, None]
    o = np.argsort(-d.ravel(), kind='stable'); X, Y, S, W = x.ravel()[o], y.ravel()[o], lum.ravel()[o], (rd.ravel() / (W_ * NT) * big)[o]; im = np.zeros((big, big), np.float32); al = np.zeros((big, big), np.float32); wx = np.array([(a, b) for a in range(-2, 3) for b in range(-1, 2)])
    K = len(X) // 40 + 1
    for a in range(0, len(X), K):                                 # in forty sheets, back to front
        sl = slice(a, a + K); xx, yy, ss_, ww = X[sl], Y[sl], S[sl], W[sl]
        for a_, b_ in wx: ix, iy = np.round(xx + a_).astype(int), np.round(yy + b_).astype(int); ok = (np.abs(ix - xx) <= np.maximum(ww, .55)) & (ix >= 0) & (ix < big) & (iy >= 0) & (iy < big); im[iy[ok], ix[ok]] = ss_[ok] * (1 - .25 * (np.abs(ix - xx) / np.maximum(ww, .8))[ok]); al[iy[ok], ix[ok]] = 1
    f = big // out; b = lambda q: q.reshape(out, f, out, f).mean((1, 3)); A = b(al); C = b(im) / np.maximum(A, 1e-3); from PIL import Image; C = np.clip(C, 0, 1); Image.fromarray((np.dstack([C, C, C, A]) * 255).astype(np.uint8)).save('../tex/curls_raw.png'); print('locks', n, 'hairs', C[A > .5].mean())
if __name__ == '__main__': main()
