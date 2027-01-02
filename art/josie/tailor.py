"""tailor.py: bodies and clothes made by artists (Microsoft Rocketbox, MIT), taken apart, resized and put together for our four.
all in metres, blender axes (x her left, -y forward, z up), in the pose they were modelled in, arms half out"""
import bpy, os, numpy as np
RAW = os.environ.get('RAW', '/tmp/rocketbox_bodies/')
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
MAP = {'Pelvis': 'hips', 'Spine': 'spine', 'Spine1': 'mid', 'Spine2': 'chest', 'Neck': 'neck', 'Head': 'head'}
for s, S in (('L', 'L'), ('R', 'R')):
    MAP.update({s + ' Clavicle': 'clav' + S, s + ' UpperArm': 'uarm' + S, s + ' Forearm': 'farm' + S, s + ' Hand': 'hand' + S, s + ' Thigh': 'thigh' + S, s + ' Calf': 'shin' + S, s + ' Foot': 'foot' + S, s + ' Toe0': 'toe' + S}); MAP.update({f'{s} Finger{f}{["", "1", "2"][i]}': f'{FING[f]}{i + 1}{S}' for f in range(5) for i in range(3)})
BONES = list(dict.fromkeys(MAP.values())); BI = {n: i for i, n in enumerate(BONES)}
PAR = {'spine': 'hips', 'mid': 'spine', 'chest': 'mid', 'neck': 'chest', 'head': 'neck'}
for S in 'LR': PAR |= {'clav' + S: 'chest', 'uarm' + S: 'clav' + S, 'farm' + S: 'uarm' + S, 'hand' + S: 'farm' + S, 'thigh' + S: 'hips', 'shin' + S: 'thigh' + S, 'foot' + S: 'shin' + S, 'toe' + S: 'foot' + S} | {f'{f}{i}{S}': f'{f}{i - 1}{S}' if i > 1 else 'hand' + S for f in FING for i in (1, 2, 3)}
def islands(T, UV, mi):
    key = {}; par = list(range(len(T)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in range(len(T)):
        for c in range(3):
            k = (T[t, c], round(float(UV[t, c, 0]), 4), round(float(UV[t, c, 1]), 4), mi[t])
            if k in key: par[fd(t)] = fd(key[k])
            else: key[k] = t
    return np.unique([fd(t) for t in range(len(T))], return_inverse=True)[1]
class Skel:
    """where the joints are and how each bone lies"""
    def __init__(s, z): n = [b.replace('Bip01 ', '') for b in z['bones'].tolist()]; s.J = {MAP[b]: z['J'][i].astype(float) for i, b in enumerate(n) if b in MAP}; s.R = {MAP[b]: z['R'][i].astype(float) for i, b in enumerate(n) if b in MAP}
class Av:
    def __init__(s, name): z = np.load(RAW + name + '.npz'); s.z = {k: z[k] for k in z.files}; s.name = name; s.sk = Skel(z); s.isl = islands(z['T'], z['UV'], z['mi']); n = [b.replace('Bip01 ', '') for b in z['bones'].tolist()]; s.W = np.zeros((len(z['X']), len(BONES))); [s.W.__setitem__((slice(None), BI[MAP.get(b, 'head')]), s.W[:, BI[MAP.get(b, 'head')]] + z['W'][:, i]) for i, b in enumerate(n)]
    def take(s, ids=None, ok=None):
        """some islands of it, as a Part. ok(centre of a triangle, its uv) picks among them"""
        q = np.isin(s.isl, ids) if ids is not None else np.ones(len(s.isl), bool); T, UV, N = s.z['T'][q], s.z['UV'][q].astype(float), s.z['N'][q].astype(float)
        if ok is not None: c = s.z['X'][T].mean(1); u = UV.mean(1); k = ok(c, u); T, UV, N = T[k], UV[k], N[k]
        us, inv = np.unique(T, return_inverse=True); return Part(s.z['X'][us].astype(float), inv.reshape(-1, 3), UV, s.W[us].copy(), s.name)
class Part:
    def __init__(s, X, T, UV, W, src=''): s.X, s.T, s.UV, s.W, s.src = X, T, UV, W, src; s.col = np.ones((len(X), 3))
    def copy(s): p = Part(s.X.copy(), s.T.copy(), s.UV.copy(), s.W.copy(), s.src); p.col = s.col.copy(); return p
    def __add__(s, o): p = Part(np.vstack([s.X, o.X]), np.vstack([s.T, o.T + len(s.X)]), np.vstack([s.UV, o.UV]), np.vstack([s.W, o.W]), s.src); p.col = np.vstack([s.col, o.col]); return p
    def only(s, ok): T = s.T[ok]; us, inv = np.unique(T, return_inverse=True); p = Part(s.X[us], inv.reshape(-1, 3), s.UV[ok], s.W[us], s.src); p.col = s.col[us]; return p
    def seam(s):
        """corners that sit on the same spot belong together"""
        k = np.round(s.X, 5); return np.unique(k, axis=0, return_inverse=True)[1].ravel()
    def normals(s):
        g = s.seam(); n = np.zeros((g.max() + 1, 3)); e = np.cross(s.X[s.T[:, 1]] - s.X[s.T[:, 0]], s.X[s.T[:, 2]] - s.X[s.T[:, 0]])
        for i in range(3): np.add.at(n, g[s.T[:, i]], e)
        return (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12))[g]
    def smooth(s, where, k=.5, times=1):
        """where: how much each corner gives way (0..1)"""
        g = s.seam(); n = g.max() + 1; e = np.unique(np.sort(g[np.concatenate([s.T[:, [0, 1]], s.T[:, [1, 2]], s.T[:, [2, 0]]])], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; P = np.zeros((n, 3)); P[g] = s.X; w = np.zeros(n); np.maximum.at(w, g, where)
        ec, cn = np.unique(np.sort(g[np.concatenate([s.T[:, [0, 1]], s.T[:, [1, 2]], s.T[:, [2, 0]]])], 1), axis=0, return_counts=True); rim = np.zeros(n, bool); rim[ec[cn == 1].ravel()] = True; w = np.where(rim, 0, w)
        for _ in range(times):
            a = np.zeros((n, 3)); c = np.zeros(n); [np.add.at(a, e[:, i], P[e[:, 1 - i]]) for i in (0, 1)]; [np.add.at(c, e[:, i], 1) for i in (0, 1)]; P += (a / np.maximum(c, 1)[:, None] - P) * (k * w)[:, None]
        s.X = P[g]; return s
def rot(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); d = a @ b; K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + K + K @ K / (1 + d)
def refit(p, a, b, wide):
    """from the skeleton it was made for (a) to another (b). wide[bone]: how much of its width it keeps (one number, or side and depth)"""
    nx = {'hips': 'spine', 'spine': 'mid', 'mid': 'chest', 'chest': 'neck', 'neck': 'head'} | {n + S: m + S for S in 'LR' for n, m in (('clav', 'uarm'), ('uarm', 'farm'), ('farm', 'hand'), ('hand', 'middle1'), ('thigh', 'shin'), ('shin', 'foot'), ('foot', 'toe'))} | {f'{f}{i}{S}': f'{f}{i + 1}{S}' for f in FING for i in (1, 2) for S in 'LR'}
    out = np.zeros_like(p.X)
    for n, i in BI.items():
        w = p.W[:, i]
        if w.max() < 1e-4: continue
        k = wide.get(n, wide.get(n[:-1], wide.get('*', 1))); k = np.array([k, k, 1.] if np.isscalar(k) else [*k, 1.], float); trunk = n in ('hips', 'spine', 'mid', 'chest', 'neck', 'head')
        if n in nx: da, db = a.J[nx[n]] - a.J[n], b.J[nx[n]] - b.J[n]; L = np.linalg.norm(db) / np.linalg.norm(da)
        else: da = db = np.array([0, 0, 1.]); L = 1.
        if trunk: A = np.diag([k[0], k[1], (db[2] / da[2] if n in nx else k[0])])
        else:
            u = da / np.linalg.norm(da); Q = rot(da, db); e = np.array([1., 0, 0]) if abs(u[0]) < .8 else np.array([0, 0, 1.]); e -= u * (e @ u); e /= np.linalg.norm(e); f = np.cross(u, e); A = Q @ (k[0] * np.outer(e, e) + k[1] * np.outer(f, f) + L * np.outer(u, u))
        out += w[:, None] * ((p.X - a.J[n]) @ A.T + b.J[n])
    p = p.copy(); p.X = out; return p
def tree(p): from mathutils import Vector; from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([Vector(x) for x in p.X], [list(map(int, t)) for t in p.T])
def outside(p, inner, gap, where=None, reach=.12):
    """p lies on what is under it, never in it. gap: how far off, for each corner"""
    from mathutils import Vector; t = tree(inner); nn = inner.normals(); fn = nn[inner.T].mean(1); g = np.broadcast_to(gap, len(p.X)); X = p.X.copy(); n = 0
    for i in range(len(X)):
        if where is not None and where[i] <= 0: continue
        h = t.find_nearest(Vector(X[i]), reach)
        if h[0] is None: continue
        c, m = np.array(h[0]), fn[h[2]]; d = (X[i] - c) @ m
        if d < g[i]: X[i] += m * (g[i] - d) * (1 if where is None else where[i]); n += 1
    p.X = X; return n
def fine(p, a=.62, where=None):
    """every triangle becomes four, and the new corners stand out a little, so that round things look round. crease: corners whose surface turns sharply stay flat"""
    g = p.seam(); n = p.normals(); T = p.T; e = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); ue, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel().reshape(-1, 3); A, B = ue[:, 0], ue[:, 1]; xa, xb, na, nb = p.X[A], p.X[B], n[A], n[B]; m = (xa + xb) / 2
    pa = m - ((m - xa) * na).sum(1, keepdims=True) * na; pb = m - ((m - xb) * nb).sum(1, keepdims=True) * nb; k = a * sm(.2, .75, (na * nb).sum(1))
    # an edge of the cloth stays where it was cut
    ge = np.sort(g[ue], 1); ce = np.sort(g[T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)], 1); u2, i2, cn = np.unique(ce, axis=0, return_inverse=True, return_counts=True); d = {tuple(q): c for q, c in zip(u2.tolist(), cn.tolist())}; rim = np.array([d[tuple(q)] == 1 for q in ge.tolist()]); k = np.where(rim, 0, k)
    if where is not None: k = k * (where[A] + where[B]) / 2
    M = m + ((pa + pb) / 2 - m) * k[:, None]; X = np.vstack([p.X, M]); W = np.vstack([p.W, (p.W[A] + p.W[B]) / 2]); C = np.vstack([p.col, (p.col[A] + p.col[B]) / 2]); i = inv + len(p.X); a_, b_, c_ = T.T; ab, bc, ca = i.T; NT = np.stack([np.stack(q, 1) for q in ((a_, ab, ca), (ab, b_, bc), (ca, bc, c_), (ab, bc, ca))], 1).reshape(-1, 3)
    U = p.UV; uab, ubc, uca = (U[:, 0] + U[:, 1]) / 2, (U[:, 1] + U[:, 2]) / 2, (U[:, 2] + U[:, 0]) / 2; NU = np.stack([np.stack(q, 1) for q in ((U[:, 0], uab, uca), (uab, U[:, 1], ubc), (uca, ubc, U[:, 2]), (uab, ubc, uca))], 1).reshape(-1, 3, 2); q = Part(X, NT, NU, W, p.src); q.col = C; return q

def cut(p, f, keep=1):
    """a clean cut where f (one number for each corner) is nothing; what is left is where it is more (keep=1) or less (-1)"""
    f = np.asarray(f, float) * keep; X, W, C = list(p.X), list(p.W), list(p.col); mem = {}; T, U = [], []
    def mid(i, j):
        k = (min(i, j), max(i, j))
        if k not in mem: a, b = k; t = f[a] / (f[a] - f[b]); mem[k] = len(X); X.append(p.X[a] + (p.X[b] - p.X[a]) * t); W.append(p.W[a] * (1 - t) + p.W[b] * t); C.append(p.col[a] * (1 - t) + p.col[b] * t)
        return mem[k]
    for t, u in zip(p.T.tolist(), p.UV):
        s = [f[i] > 0 for i in t]
        if all(s): T.append(t); U.append(u); continue
        if not any(s): continue
        P = []
        for a in range(3):
            b = (a + 1) % 3
            if s[a]: P.append((t[a], u[a]))
            if s[a] != s[b]: i, j = t[a], t[b]; q = f[i] / (f[i] - f[j]); P.append((mid(i, j), u[a] + (u[b] - u[a]) * q))
        for a in range(1, len(P) - 1): T.append([P[0][0], P[a][0], P[a + 1][0]]); U.append([P[0][1], P[a][1], P[a + 1][1]])
    q = Part(np.array(X), np.array(T), np.array(U), np.array(W), p.src); q.col = np.array(C); return q.only(np.ones(len(T), bool))
def edge(p, ok):
    """an open edge of the cloth, in order: the corners along it. ok(places): which one"""
    g = p.seam(); e = np.concatenate([p.T[:, [0, 1]], p.T[:, [1, 2]], p.T[:, [2, 0]]]); q = np.sort(g[e], 1); u, inv, cn = np.unique(q, axis=0, return_inverse=True, return_counts=True); e = e[(cn[inv.ravel()] == 1) & ok(p.X[e[:, 0]]) & ok(p.X[e[:, 1]])]; nx = {g[a]: (a, b) for a, b in e}; s = g[e[0, 0]]; o = []; k = s
    while k in nx: a, b = nx.pop(k); o.append(a); k = g[b]
    return o
def band(p, loop, rows, uv, du=.0):
    """cloth sewn on along an edge. rows: functions of the places along it -> where the next row of corners goes. uv: where on the sheet it is painted, from u0,v0 to u1,v1"""
    n = len(loop); e = p.X[loop].copy()
    for _ in range(14): e = (np.roll(e, 1, 0) + 2 * e + np.roll(e, -1, 0)) / 4      # drawn with a calmer hand than it was cut
    P = [p.X[loop]] + [r(e) for r in rows]; k = len(P); X = np.vstack(P); W = np.vstack([p.W[loop]] * k); T, U = [], []; at = lambda i, j: (uv[0] + (uv[2] - uv[0]) * j / n, uv[1] + (uv[3] - uv[1]) * i / (k - 1))
    for i in range(k - 1):
        for j in range(n): a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; T += [[b, a, c], [b, c, d]]; ua, ub, uc, ud = at(i, j), at(i, j + 1), at(i + 1, j), at(i + 1, j + 1); U += [[ub, ua, uc], [ub, uc, ud]]
    q = Part(X, np.array(T), np.array(U, float), W, p.src); return q
def slim(sk, **k):
    """the same skeleton with some bones longer or shorter: name=how much of its way from the bone before it is left (side, depth, height)"""
    q = object.__new__(Skel); q.R = sk.R; q.J = {n: v.copy() for n, v in sk.J.items()}
    for n in BONES:
        if n in PAR: d = sk.J[n] - sk.J[PAR[n]]; m = np.array(k.get(n, k.get(n[:-1], (1, 1, 1)))); q.J[n] = q.J[PAR[n]] + d * m
    return q
