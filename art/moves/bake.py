"""real people's movements, cut into pieces and put on ours -> game/assets/moves.bin"""
import numpy as np, json, struct, sys; from bvh import *
FPS = 20; B = ['hips', 'spine', 'chest', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR']; REL = dict(spine='hips', chest='spine', head='chest', clavL='chest', uarmL='chest', farmL='uarmL', handL='farmL', clavR='chest', uarmR='chest', farmR='uarmR', handR='farmR')
exec(open('clips.py').read())
def cut(f, a, b, face=1.2):
    pad = .3; a0 = max(0, a - pad); O, P, yaw, s = turn(f, a0, b + pad, face); n = len(yaw); Y = rx(-yaw, 'Y'); mid = (P['LeftFoot'] + P['RightFoot']) / 2; h = P['Hips'] - smooth(mid, 14); h = (Y @ h[..., None])[..., 0]; h[:, 1] = P['Hips'][:, 1] - np.percentile((P['LeftFoot'][:, 1] + P['RightFoot'][:, 1]) / 2, 20); Q = []
    for k, t in (('hips', .03), ('spine', .03), ('chest', .06)):           # everybody in the recordings leans by a different amount: that is the suit, not the person
        u = O[k] @ np.array([0, 1., 0]); O[k] = rx(np.array(t * 1. - np.arctan2(u[:, 2], u[:, 1]).mean()), 'X') @ O[k]
    for k in B: m = O[k] if k == 'hips' else np.swapaxes(O[REL[k]], -1, -2) @ O[k]; q = quat(m); q = smooth(q, 3.2 if 'hand' in k else 2.2); Q.append(q / np.linalg.norm(q, axis=1, keepdims=True))
    i = np.round((np.arange(0, b - a, 1 / FPS) + a - a0) * 120).astype(int); i = i[i < n]; return np.stack(Q, 1)[i], smooth(h, 3)[i]
def nlerp(p, q, t): q = np.where((p * q).sum(-1, keepdims=True) < 0, -q, q); r = p + (q - p) * t; return r / np.linalg.norm(r, axis=-1, keepdims=True)
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def wrist(q, ax, most=.55, roll=1.5):
    ax = ax / np.linalg.norm(ax); q = np.where(q[:, 3:] < 0, -q, q); a = 2 * np.arctan2(q[:, :3] @ ax, q[:, 3]); a = (a + np.pi) % (2 * np.pi) - np.pi; t = np.concatenate([np.sin(a / 2)[:, None] * ax, np.cos(a / 2)[:, None]], 1); s = mul(q, inv(t)); a = np.clip(a, -roll, roll); t = np.concatenate([np.sin(a / 2)[:, None] * ax, np.cos(a / 2)[:, None]], 1)
    w = 2 * np.arccos(np.clip(np.abs(s[:, 3]), 0, 1)); return mul(nlerp(np.broadcast_to([0, 0, 0, 1.], s.shape), s, np.minimum(1, most / np.maximum(w, .01))[:, None]), t)
inv = lambda q: q * np.array([-1, -1, -1, 1.])
def stride(f, a, b, N=32):
    """one step left and one step right, as seen by somebody who moves along at an even speed"""
    O, P, yaw, s = turn(f, a, b, None); Y = rx(-yaw, 'Y'); H = P['Hips']; v = (H[-1] - H[0]); v[1] = 0; th = np.arctan2(v[0], v[2]); dy = th - yaw.mean(); Z = rx(np.array(-th), 'Y'); fix = rx(np.array(-dy), 'Y'); O = {k: fix @ m for k, m in O.items()}; H = (Z @ H[..., None])[..., 0]; A = {n: (Z @ P[k][..., None])[..., 0] for n, k in (('L', 'LeftFoot'), ('R', 'RightFoot'))}
    rel = smooth((A['L'] - H)[:, 2:3], 3)[:, 0]; pk = [i for i in range(12, len(rel) - 12) if rel[i] == rel[max(0, i - 40):i + 40].max() and rel[i] > .12]; best = None
    for i in range(len(pk) - 1):
        p, q = pk[i], pk[i + 1]
        if not 60 < q - p < 220: continue
        e = sum(np.abs(O[k][p] - O[k][q]).sum() for k in ('hips', 'chest', 'uarmL', 'uarmR', 'farmL', 'farmR', 'thighL', 'thighR')); best = min(best, (e, p, q)) if best else (e, p, q)
    if best is None: return None
    e, p, q = best; n = q - p; S = H[q, 2] - H[p, 2]; ph = np.arange(-n // 4, n + n // 4 + 1) / n; ix = np.clip(np.arange(p - n // 4 - (n % 4 > 0), p + n + n // 4 + 1)[-len(ph):], 0, len(H) - 1); g = min(np.percentile(A['L'][:, 1], 8), np.percentile(A['R'][:, 1], 8)); out = []
    for k, t in (('hips', .04), ('spine', .05), ('chest', .07)): u = O[k] @ np.array([0, 1., 0]); O[k] = rx(np.array(max(t, 0) - np.arctan2(u[p:q, 2], u[p:q, 1]).mean()), 'X') @ O[k] if n > 95 else O[k]
    def per(a):                                               # sampled over the cycle; and the seam rubbed out
        a = a[ix]; x = np.arange(N) / N; r = np.stack([np.interp(x, ph, a[:, i]) for i in range(a.shape[1])], 1); r1 = np.stack([np.interp(x + 1, ph, a[:, i]) for i in range(a.shape[1])], 1); r0 = np.stack([np.interp(x - 1, ph, a[:, i]) for i in range(a.shape[1])], 1); w = np.clip(1 - x / .12, 0, 1)[:, None] * .5; w2 = np.clip((x - .88) / .12, 0, 1)[:, None] * .5; return r * (1 - w - w2) + r1 * w + r0 * w2
    for k in B:
        m = O[k] if k == 'hips' else np.swapaxes(O[REL[k]], -1, -2) @ O[k]; c = smooth(quat(m), 2.5); c = per(c); c /= np.linalg.norm(c, axis=1, keepdims=True)
        if k == 'head': z = c.mean(0); z /= np.linalg.norm(z); c = mul(c, np.broadcast_to(inv(z), c.shape))
        if 'hand' in k: c = wrist(c, up('farm' + k[-1], 'hand' + k[-1]), .3)
        out.append(c)
    t = (np.arange(len(H)) - p) / n * S + H[p, 2]; X = np.interp(np.arange(len(H)), [p, q], [H[p, 0], H[q, 0]]) if q > p else H[:, 0]; X = X + (np.arange(len(H)) < p) * 0; h = smooth(np.stack([H[:, 0] - X, H[:, 1], H[:, 2] - t], 1), 2.5); hp = per(h); zc = (per(A['L'] - np.stack([X, 0 * t, t], 1))[:, 2].max() + per(A['L'] - np.stack([X, 0 * t, t], 1))[:, 2].min()) / 2; hp[:, 1] -= s_leg + g; hp[:, 0] -= hp[:, 0].mean(); top = hp[:, 1].max(); hp[:, 1] += (.004 if n > 95 else .020) - top; out.append(np.concatenate([hp, np.zeros((N, 1))], 1) - np.array([0, 0, 0, 0]))
    for n_ in 'LR':
        c = A[n_] - np.stack([X, 0 * t, t], 1); c[:, 1] -= g; c = per(smooth(c, 2)); fr_ = quat(O['foot' + n_]); fr_ = per(smooth(fr_, 2.5)); fr_ /= np.linalg.norm(fr_, axis=1, keepdims=True); tq = quat(np.swapaxes(O['foot' + n_], -1, -2) @ O['toe' + n_]); tq = per(smooth(tq, 2.5)); tq /= np.linalg.norm(tq, axis=1, keepdims=True); out += [np.concatenate([c, np.zeros((N, 1))], 1), fr_, tq]
    D = np.stack(out, 1); D = D.copy(); pos = [len(B), len(B) + 1, len(B) + 4]; I = np.round(np.clip(D, -1, 1) * 32767); I[:, pos] = np.round(D[:, pos] * 1e4); return I.reshape(N, -1), S, 'cycle %.2fs stride %.2fm speed %.2f err %.1f hipy %.3f %.3f ankle %.3f %.3f' % (n / 120, S, S / n * 120, e, hp[:, 1].min(), hp[:, 1].max(), out[len(B) + 1][:, 1].min(), out[len(B) + 1][:, 1].max())
s_leg = np.linalg.norm(up('thighL', 'shinL')) + np.linalg.norm(up('shinL', 'footL')) + (R0['hips'] - R0['thighL'])[1]
if __name__ == '__main__':
    H, blob = {'b': B, 'fps': FPS, 'c': {}}, b''; rest_y = None
    for name, c in CLIPS.items():
        q, h = cut(*c['src']); L = c.get('loop')
        if L:                                                   # the end runs into the beginning
            k = int(L * FPS); n = len(q) - k; w = np.linspace(0, 1, k); w = (w * w * (3 - 2 * w)); q2, h2 = q[:n].copy(), h[:n].copy(); q2[:k] = nlerp(q[n:n + k], q[:k], w[:, None, None]); h2[:k] = h[n:n + k] * (1 - w[:, None]) + h[:k] * w[:, None]; q, h = q2, h2
        m = q[:, 3].mean(0); m /= np.linalg.norm(m); q[:, 3] = mul(q[:, 3], np.broadcast_to(inv(m), q[:, 3].shape)); h = h - np.array([h[:, 0].mean(), np.percentile(h[:, 1], 90), h[:, 2].mean()])
        for S in 'LR':                                            # wrists are noisy: they may roll, but they bend only so far
            j = B.index('hand' + S); q[:, j] = wrist(q[:, j], up('farm' + S, 'hand' + S))
        if c.get('mirror'): idx = [0, 1, 2, 3, 8, 9, 10, 11, 4, 5, 6, 7]; q = q[:, idx] * np.array([1, -1, -1, 1]); h = h * np.array([-1, 1, 1])
        d = np.concatenate([np.round(np.clip(q, -1, 1) * 32767).astype('<i2').reshape(len(q), -1), np.round(np.clip(h, -.3, .3) * 1e5).astype('<i2')], 1); H['c'][name] = [len(blob), len(q), 1 if L else 0]; blob += d.tobytes()
    H['w'] = {}
    for name, (f, a, b_) in WALKS.items():
        r = stride(f, a, b_)
        if r is None: print(name, f, 'no whole step'); continue
        d, S, info = r; H['w'][name] = [len(blob), len(d), round(S, 4)]; blob += d.astype('<i2').tobytes(); print(name, f, info)
    J = json.dumps(H, separators=(',', ':')).encode(); J += b' ' * (-(len(J)) % 4); open('/home/user/stay-out-late/game/assets/moves.bin', 'wb').write(struct.pack('<I', len(J)) + J + blob); print(len(H['c']), 'clips', len(blob) // 1000, 'KB')
