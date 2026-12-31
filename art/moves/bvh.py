"""reads a motion capture file, and says how far every bone of ours would have turned from its rest pose"""
import numpy as np, json, struct, sys
M = '/tmp/mocap/bvh/'
def rx(a, ax):
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    m = {'X': [[i, o, o], [o, c, -s], [o, s, c]], 'Y': [[c, o, s], [o, i, o], [-s, o, c]], 'Z': [[c, -s, o], [s, c, o], [o, o, i]]}[ax]; return np.moveaxis(np.array(m), (0, 1), (-2, -1))
def load(f):
    L = open(M + f + '.bvh').read().split('\n'); names, par, off, ch, st, k = [], [], [], [], [], 0
    for i, l in enumerate(L):
        w = l.split()
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): names.append(w[1]); par.append(st[-1] if st else -1); cur = len(names) - 1
        elif w[0] == 'End': cur = None
        elif w[0] == '{': st.append(cur if cur is not None else st[-1])
        elif w[0] == '}': st.pop()
        elif w[0] == 'OFFSET' and cur is not None and len(off) < len(names): off.append([float(x) for x in w[1:4]])
        elif w[0] == 'CHANNELS': ch.append(w[2:])
        elif w[0] == 'Frame': k = i + 1; break
    D = np.array([[float(x) for x in l.split()] for l in L[k:] if l.strip()]); T = len(D); c = 0; G, P = {}, {}
    for j, n in enumerate(names):
        R = np.broadcast_to(np.eye(3), (T, 3, 3)); p = np.zeros((T, 3)) + off[j]
        for h in ch[j]:
            v = D[:, c]; c += 1
            if h.endswith('rotation'): R = R @ rx(np.radians(v), h[0])
            else: p[:, 'XYZ'.index(h[0])] = v + (0 if j == 0 else off[j]['XYZ'.index(h[0])])
        if par[j] >= 0: q = names[par[j]]; P[n] = P[q] + (G[q] @ p[..., None])[..., 0]; G[n] = G[q] @ R
        else: P[n], G[n] = p, R
    return G, P
def rest(who='josie'):
    b = open(f'/home/user/stay-out-late/game/assets/{who}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); W = {}
    def q2m(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def go(i, A):
        o = J['nodes'][i]; m = np.eye(4); m[:3, :3] = q2m(o.get('rotation', [0, 0, 0, 1])) * np.array(o.get('scale', [1, 1, 1])); m[:3, 3] = o.get('translation', [0, 0, 0]); m = A @ m; W[o.get('name', str(i))] = m[:3, 3]
        for c in o.get('children', []): go(c, m)
    for i in J['scenes'][0]['nodes']: go(i, np.eye(4))
    return W
def between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v, c = np.cross(a, b), a @ b; k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + k + k @ k / (1 + c)
def quat(m):
    m = np.asarray(m); w = np.sqrt(np.maximum(0, 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2])) / 2; x = np.sqrt(np.maximum(0, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2])) / 2; y = np.sqrt(np.maximum(0, 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2])) / 2; z = np.sqrt(np.maximum(0, 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2])) / 2
    K = np.stack([x, y, z, w], -1); b = K.argmax(-1); o = np.empty_like(K); d = [m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]]; s = [m[..., 1, 0] + m[..., 0, 1], m[..., 0, 2] + m[..., 2, 0], m[..., 2, 1] + m[..., 1, 2]]
    for i in range(4):
        q = b == i; r = K[..., i]; r4 = 1 / np.maximum(4 * r, 1e-9); c = [[r, s[0] * r4, s[1] * r4, d[0] * r4], [s[0] * r4, r, s[2] * r4, d[1] * r4], [s[1] * r4, s[2] * r4, r, d[2] * r4], [d[0] * r4, d[1] * r4, d[2] * r4, r]][i]; o[q] = np.stack(c, -1)[q]
    if o.ndim > 1:
        for t in range(1, len(o)):
            if (o[t] * o[t - 1]).sum() < 0: o[t] = -o[t]
    return o / np.linalg.norm(o, axis=-1, keepdims=True)
def smooth(a, s):
    if s <= 0: return a
    r = int(s * 3) + 1; k = np.exp(-(np.arange(-r, r + 1) / s) ** 2 / 2); k /= k.sum(); p = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)]); return np.stack([np.convolve(p[:, i], k, 'valid') for i in range(a.shape[1])], 1)
R0 = rest(); up = lambda a, b: R0[b] - R0[a]
def turn(f, t0=0, t1=1e9, face=None):
    """-> dict of rotations (3x3, in her space, facing +z), hips' place (m), feet"""
    G, P = load(f); T0 = {n: G[n][0] for n in G}; a, b = int(t0 * 120) + 1, min(int(t1 * 120) + 1, len(G['Hips'])); W = {n: G[n][a:b] @ T0[n].T for n in G}; Q0 = {n: P[n][0] for n in P}; P = {n: P[n][a:b] for n in P}
    h = W['Hips'] @ np.array([0, 0, 1.]); ys = np.unwrap(np.arctan2(h[:, 0], h[:, 2])); yaw = ys.mean() * np.ones(len(h)) if face is None else smooth(ys[:, None], face * 120)[:, 0]; Y = rx(-yaw, 'Y'); W = {n: Y @ W[n] for n in W}
    leg = np.linalg.norm(Q0['LeftLeg'] - Q0['LeftUpLeg']) + np.linalg.norm(Q0['LeftFoot'] - Q0['LeftLeg']); s = (np.linalg.norm(up('thighL', 'shinL')) + np.linalg.norm(up('shinL', 'footL'))) / leg
    O = {}; O['hips'] = W['Hips']; O['spine'] = W['Spine']; O['chest'] = W['Spine1']; O['head'] = W['Head']; O['neck'] = W['Neck']
    for S, n in (('Left', 'L'), ('Right', 'R')):
        O['clav' + n] = W[S + 'Shoulder']; ua, fa = Q0[S + 'ForeArm'] - Q0[S + 'Arm'], Q0[S + 'Hand'] - Q0[S + 'ForeArm']; r1, r2 = up('uarm' + n, 'farm' + n), up('farm' + n, 'hand' + n)
        # an elbow is a hinge: it bends one way only. so the upper arm turns until it points right, and the lower arm just folds
        u, f_ = [W[S + k] @ (v / np.linalg.norm(v)) for k, v in (('Arm', ua), ('ForeArm', fa))]; L1, L2 = np.linalg.norm(r1), np.linalg.norm(r2); e = u * L1; d = e + f_ * L2; d /= np.linalg.norm(d, axis=1, keepdims=True); sd = e - d * (d * e).sum(1, keepdims=True); m = np.linalg.norm(sd, axis=1, keepdims=True); own = (W[S + 'Arm'] @ between(r1, ua)) @ np.array([0, 0, -1.]); own -= d * (d * own).sum(1, keepdims=True); own /= np.linalg.norm(own, axis=1, keepdims=True); k = np.clip((m - .015) / .04, 0, 1); sd = sd / np.maximum(m, 1e-6) * k + own * (1 - k); sd /= np.linalg.norm(sd, axis=1, keepdims=True); sd = smooth(sd, 4)
        def fr(y, p): y = y / np.linalg.norm(y, axis=-1, keepdims=True); x = np.cross(y, p); x /= np.linalg.norm(x, axis=-1, keepdims=True); return np.stack([x, y, np.cross(x, y)], -1)
        rp = np.array([0, 0, -1.]); O['uarm' + n] = fr(u, sd) @ fr(r1, rp).T; O['farm' + n] = fr(f_, sd) @ fr(r2, rp).T; O['hand' + n] = W[S + 'Hand'] @ between(r2, fa)
        O['thigh' + n] = W[S + 'UpLeg'] @ between(up('thigh' + n, 'shin' + n), Q0[S + 'Leg'] - Q0[S + 'UpLeg']); O['shin' + n] = W[S + 'Leg'] @ between(up('shin' + n, 'foot' + n), Q0[S + 'Foot'] - Q0[S + 'Leg']); O['foot' + n] = W[S + 'Foot']; O['toe' + n] = W[S + 'ToeBase']
    pos = {n: P[n] * s for n in P}; return O, pos, yaw, s
