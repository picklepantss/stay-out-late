"""m2m.py: movements made by animators (mesh2motion, CC0), on our bodies: arms, legs and every finger point where theirs do. what it reads comes out of m2m.mjs"""
import json, os, numpy as np, rig as RG; from rig import *; import pack
RAW = os.environ.get('M2M', '/tmp/mesh2motion_moves/'); I = json.load(open(RAW + 'index.json')); FING = ('thumb', 'index', 'middle', 'ring', 'pinky'); HAND = pack.HAND
def raw(n): F, N, T, nm = I[n]; a = np.fromfile(RAW + n + '.f32', np.float32).astype(float); return un(a[:F * N * 4].reshape(F, N, 4)), a[F * N * 4:].reshape(F, N, 3), {x: i for i, x in enumerate(nm)}
Q0, X0, J = raw('rest-pose'); Q0, X0 = Q0[0], X0[0]
def load(n, who, a=0, b=None):
    """-> how far each bone has turned from standing at ease (T x bones), the same for fingers, hips in metres, 30 a second"""
    R = RG.rig(who); Q, X, j = raw(n); i0 = int(round(a * 30)); i1 = len(Q) if b is None else int(round(b * 30)) + 1; Q, X = Q[i0:i1], X[i0:i1]; T = len(Q); D = np.zeros((T, NB, 4)); H = np.zeros((T, len(HAND), 4)); turn = lambda b: qm(Q[:, j[b]], inv(Q0[J[b]])[None]); at = lambda b: X0[J[b]]
    lie = lambda b, Fs, Ft: cont(qm(turn(b), np.broadcast_to(m2q(Fs @ Ft.T), (T, 4))))
    for o, b in dict(hips='pelvis', spine='spine_01', mid='spine_02', chest='spine_03', neck='neck_01', head='head').items(): D[:, IX[o]] = cont(turn(b))
    fr = lambda d, p: FR(np.asarray(d, float), np.asarray(p, float))
    for S, s, k in (('L', '_l', 1), ('R', '_r', -1)):
        W = R.W; back, fore = [0, 0, -1.], [0, 0, 1.]; D[:, IX['clav' + S]] = cont(turn('clavicle' + s))
        D[:, IX['uarm' + S]] = lie('upperarm' + s, fr(at('lowerarm' + s) - at('upperarm' + s), back), fr(W['farm' + S] - W['uarm' + S], back)); D[:, IX['farm' + S]] = lie('lowerarm' + s, fr(at('hand' + s) - at('lowerarm' + s), back), fr(W['hand' + S] - W['farm' + S], back))
        ms, ks = at('middle_01' + s) - at('hand' + s), at('index_01' + s) - at('pinky_01' + s); mt, kt = W['middle1' + S] - W['hand' + S], W['index1' + S] - W['pinky1' + S]; D[:, IX['hand' + S]] = lie('hand' + s, fr(ms, ks), fr(mt, kt)); ps, pt = np.cross(ms, ks) * k, np.cross(mt, kt) * k
        for f in FING:
            for i in (1, 2, 3):
                ds = at(f'{f}_0{i + 1}' + ('_leaf' if i == 3 else '') + s) - at(f'{f}_0{i}' + s); dt = W[f'{f}{i + 1}{S}'] - W[f'{f}{i}{S}'] if i < 3 else W[f'{f}3{S}'] - W[f'{f}2{S}']; qs, qt = (ps, pt) if f != 'thumb' else (at('index_01' + s) - at('thumb_01' + s), W['index1' + S] - W['thumb1' + S]); H[:, HAND.index(f'{f}{i}{S}')] = lie(f'{f}_0{i}' + s, fr(ds, qs), fr(dt, qt))
        D[:, IX['thigh' + S]] = lie('thigh' + s, fr(at('calf' + s) - at('thigh' + s), fore), fr(W['shin' + S] - W['thigh' + S], fore)); D[:, IX['shin' + S]] = lie('calf' + s, fr(at('foot' + s) - at('calf' + s), fore), fr(W['foot' + S] - W['shin' + S], fore)); D[:, IX['foot' + S]] = cont(turn('foot' + s)); D[:, IX['toe' + S]] = cont(turn('ball' + s))
    s = R.leg / (np.linalg.norm(at('calf_l') - at('thigh_l')) + np.linalg.norm(at('foot_l') - at('calf_l'))); c0 = (R.W['thighL'] + R.W['thighR']) / 2 - R.W['hips']; f0 = at('ball_l')[1] - R.W['toeL'][1]; hip = ((X[:, j['thigh_l']] + X[:, j['thigh_r']]) / 2 - [0, f0, 0]) * s - rotv(D[:, 0], c0); return D, H, hip
def fingers(D, H):
    """fingers, each turned from the one before it"""
    o = H.copy()
    for x, b in enumerate(HAND): i, S = int(b[-2]), b[-1]; p = D[:, IX['hand' + S]] if i == 1 else H[:, HAND.index(b[:-2] + str(i - 1) + S)]; o[:, x] = qm(inv(p), H[:, x])
    return cont(o)
def soft(X, s, turn=True, r=6, g=2.2):
    """where one round runs over into the next, the two do not quite go the same way: a few pictures of each are averaged there"""
    O, n = X.copy(), len(X)
    for i in range(max(0, s - r), min(n, s + r + 1)):
        j = np.arange(max(0, i - 7), min(n, i + 8)); w = np.exp(-((j - i) / g) ** 2 / 2); Y = X[j]
        if turn: Y = Y * np.where((Y * X[i]).sum(-1, keepdims=True) < 0, -1, 1)
        m = (Y * (w / w.sum()).reshape((-1,) + (1,) * (X.ndim - 1))).sum(0)
        if turn: m = m / np.linalg.norm(m, axis=-1, keepdims=True); m = m * np.where((m * X[i]).sum(-1, keepdims=True) < 0, -1, 1)
        k = np.cos(np.pi / 2 * min(1, abs(i - s) / (r + 1))) ** 2; O[i] = X[i] * (1 - k) + m * k
        if turn: O[i] /= np.linalg.norm(O[i], axis=-1, keepdims=True)
    return O
def walk(D, H, hip, who, n, v=None):
    """somebody who walks on the spot really goes: as fast as the foot that stands goes back. n: how many times round"""
    R = RG.rig(who); P = R.fk(D, hip); V = []; go = lambda a, b: np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1))).max(-1); L = len(D) - int(go(D[0], D[-1]) < .5 * go(D[1:], D[:-1]).mean())     # some end where they begin, some one step before that
   
    for S in 'LR': t = P[:, IX['toe' + S]]; vz = np.gradient(t[:, 2]) * 30; lo = t[:, 1] <= np.percentile(t[:, 1], 30); V += list(vz[lo])
    v = float(np.clip(-np.median(V), 0, 3.2)) if v is None else v; k = np.arange(n * L + 1); i = k % L; h, q, f = hip[i].copy(), D[i].copy(), H[i].copy()
    for s in range(L, n * L, L): q, f, h = soft(q, s), soft(f, s), soft(h, s, False)
    h[:, 2] += v * k / 30; return q, f, h, v
