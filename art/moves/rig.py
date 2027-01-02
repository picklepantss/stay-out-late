"""rig.py: our four bodies in python: where the joints are, and how a recording lies on them. three.js axes: x her left, y up, z ahead. D[n]: how far a bone has turned from standing at ease"""
import numpy as np, json, struct, os, sys, functools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../josie']
GL = os.path.abspath(HERE + '/../../game/assets') + '/'; NP = os.environ.get('MADE', '/tmp/made_moves/'); os.makedirs(NP, exist_ok=True)        # (NP: what has been read or fitted once is kept there)
BODY = ['hips', 'spine', 'mid', 'chest', 'neck', 'head'] + [n + S for S in 'LR' for n in ('clav', 'uarm', 'farm', 'hand')] + [n + S for S in 'LR' for n in ('thigh', 'shin', 'foot', 'toe')]; NB = len(BODY); IX = {n: i for i, n in enumerate(BODY)}
PAR = {'hips': None, 'spine': 'hips', 'mid': 'spine', 'chest': 'mid', 'neck': 'chest', 'head': 'neck'}
for S in 'LR': PAR |= {'clav' + S: 'chest', 'uarm' + S: 'clav' + S, 'farm' + S: 'uarm' + S, 'hand' + S: 'farm' + S, 'thigh' + S: 'hips', 'shin' + S: 'thigh' + S, 'foot' + S: 'shin' + S, 'toe' + S: 'foot' + S}
UP = np.array([IX[PAR[n]] if PAR[n] else -1 for n in BODY])
def qm(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
inv = lambda q: q * np.array([-1., -1, -1, 1])
def rotv(q, v): u = q[..., :3]; t = 2 * np.cross(u, v); return v + q[..., 3:] * t + np.cross(u, t)
def q2m(q): x, y, z, w = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def m2q(m):
    m = np.asarray(m, float); t = np.stack([m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], m[..., 1, 1] - m[..., 0, 0] - m[..., 2, 2], m[..., 2, 2] - m[..., 0, 0] - m[..., 1, 1], m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1); K = np.zeros(m.shape[:-2] + (4, 4)); K[..., [0, 1, 2, 3], [0, 1, 2, 3]] = t
    for i, j, v in ((0, 1, m[..., 0, 1] + m[..., 1, 0]), (0, 2, m[..., 0, 2] + m[..., 2, 0]), (1, 2, m[..., 1, 2] + m[..., 2, 1]), (0, 3, m[..., 2, 1] - m[..., 1, 2]), (1, 3, m[..., 0, 2] - m[..., 2, 0]), (2, 3, m[..., 1, 0] - m[..., 0, 1])): K[..., i, j] = K[..., j, i] = v
    return np.linalg.eigh(K / 3)[1][..., -1]
def cont(q):
    """no jumps of sign along the first axis"""
    d = (q[1:] * q[:-1]).sum(-1); s = np.cumprod(np.concatenate([np.ones((1,) + d.shape[1:]), np.where(d < 0, -1, 1)]), 0); q = q * s[..., None]; return q * np.where(q[:1, ..., 3:] < 0, -1, 1)
un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def ax(a, t): a = un(np.asarray(a, float)); t = np.asarray(t, float); return np.concatenate([a * np.sin(t / 2)[..., None], np.cos(t / 2)[..., None]], -1)
def eul(x, y, z):
    """like three's E(x, y, z, 'YXZ')"""
    X, Y, Z = ax([1, 0, 0], x), ax([0, 1, 0], y), ax([0, 0, 1], z); return qm(qm(Y, X), Z)
def slerp(a, b, k):
    k = np.asarray(k, float)[..., None]; d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); near = s < 1e-4; s = np.where(near, 1, s); return un(np.where(near, a + (b - a) * k, (a * np.sin((1 - k) * th) + b * np.sin(k * th)) / s))
def fromto(a, b): a, b = un(a), un(b); c = np.cross(a, b); w = 1 + (a * b).sum(-1, keepdims=True); return un(np.concatenate([c, np.maximum(w, 1e-9)], -1))
class Rig:
    def __init__(s, who):
        b = open(GL + who + '.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); W, Q = {}, {}
        def go(i, A):
            o = J['nodes'][i]; m = np.eye(4); m[:3, :3] = q2m(np.array(o.get('rotation', [0, 0, 0, 1.]))) * np.array(o.get('scale', [1, 1, 1])); m[:3, 3] = o.get('translation', [0, 0, 0]); m = A @ m; nm = o.get('name', str(i)); W[nm] = m[:3, 3]; Q[nm] = m[:3, :3]
            for c in o.get('children', []): go(c, m)
        for i in J['scenes'][0]['nodes']: go(i, np.eye(4))
        s.who = who; s.W = W; s.Q = Q; s.P0 = np.array([W[n] for n in BODY]); s.off = np.array([s.P0[i] - (s.P0[UP[i]] if UP[i] >= 0 else 0) for i in range(NB)]); s.H = s.P0[0, 1]; L = lambda a, b: np.linalg.norm(W[a] - W[b]); s.leg = L('thighL', 'shinL') + L('shinL', 'footL'); s.arm = L('uarmL', 'farmL') + L('farmL', 'handL'); s.sex = 'm' if who in ('zach', 'dell', 'dad') else 'f'
        s.fist = {}; s.mid1 = {S: W['middle1' + S] - W['hand' + S] for S in 'LR'}; s.tip = {S: W['middle3' + S] - W['hand' + S] for S in 'LR'}
        for S, k in (('L', 1), ('R', -1)): kk = un(W['pinky1' + S] - W['index1' + S]); fd = un(W['middle2' + S] - W['middle1' + S]); palm = un(np.cross(kk, fd) * k); s.fist[S] = W['middle1' + S] - W['hand' + S] + palm * .026 + fd * .012
    def fk(s, D, hip):
        """D: T x n x 4, hip: T x 3 -> T x n x 3"""
        P = np.zeros(D.shape[:-1] + (3,)); P[:, 0] = hip
        for i in range(1, NB): P[:, i] = P[:, UP[i]] + rotv(D[:, UP[i]], s.off[i])
        return P
@functools.lru_cache(None)
def rig(who): return Rig(who)
def rel(D): o = D.copy(); [o.__setitem__((slice(None), i), qm(inv(D[:, UP[i]]), D[:, i])) for i in range(NB) if UP[i] >= 0]; return cont(o)
def acc(r):
    D = r.copy()
    for i in range(NB):
        if UP[i] >= 0: D[:, i] = qm(D[:, UP[i]], r[:, i])
    return D
# ---- Rocketbox
_rb = {}
def rb(name):
    """-> D, hips (in our units: lengths of her leg), fps"""
    if not _rb: import pack; _rb['m'] = pack
    pk = _rb['m']; q, p, f = pk.load(name); O = [pk.BI[n] for n in BODY]; D = cont(qm(q[:, O], inv(pk.REST[name[0]][O])[None])); return D, p[:, 0] / pk.LEGH[name[0]], f
# ---- CMU
import bvh
SEG = {'hips': 'Hips', 'spine': 'LowerBack', 'mid': 'Spine', 'chest': 'Spine1', 'neck': 'Neck', 'head': 'Head'}
FR = lambda d, pole: (lambda Y, X: np.stack([X, Y, np.cross(X, Y)], -1))(un(d), un(np.cross(un(d), pole)))
# a forearm or a shin turns about the same hinge as what it hangs on. not: 'its front is where the thigh has its front', that turns round when a knee bends past a right angle
FX = lambda d, hinge: (lambda Y: (lambda X: np.stack([X, Y, np.cross(X, Y)], -1))(un(hinge - Y * (hinge * Y).sum(-1, keepdims=True))))(un(d))
def steady(pole, bend, fps, lo, hi):
    """a limb that is almost straight does not say which way its elbow (its knee) points: then what counts is where it pointed before and where it will point after. bend: how bent, in radians (T x 1)"""
    from scipy.ndimage import gaussian_filter1d as G; k = np.clip((bend - lo) / (hi - lo), 0, 1); k = k * k * (3 - 2 * k); p = un(pole); s = un(G(p * (.02 + k), .16 * fps, axis=0) + .02 * p); return un(G(un(p * k + s * (1 - k)), .03 * fps, axis=0))
TILT = {}          # how each actor holds back and head when standing, compared with ours: found out in calib()
def cmu(name, t0=0, t1=1e9, fps=30, R=None, raw=False):
    R = R or rig('tess'); N, par, G, P = bvh.load(name); j = {n: i for i, n in enumerate(N)}; a, b = max(1, int(round(t0 * 120))), min(len(P) - 1, int(round(t1 * 120))); st = 120 // fps; sl = slice(a, b + 1, st); W = lambda n: G[sl, j[n]] @ G[0, j[n]].T; X = lambda n: P[sl, j[n]]; X0 = lambda n: P[0, j[n]]; T = len(P[sl]); D = np.zeros((T, NB, 4)); wq = {}
    for o, n in SEG.items(): D[:, IX[o]] = cont(m2q(W(n)))
    D[:, IX['neck']] = slerp(D[:, IX['neck']], cont(m2q(W('Neck1'))), np.full(T, .5))
    s = R.leg / (np.linalg.norm(X0('LeftLeg') - X0('LeftUpLeg')) + np.linalg.norm(X0('LeftFoot') - X0('LeftLeg')))
    for S, n, k in (('Left', 'L', 1), ('Right', 'R', -1)):
        D[:, IX['clav' + n]] = cont(m2q(W(S + 'Shoulder')))
        # arms: where they point, and the elbow is a hinge about the actor's own axis
        u, f = X(S + 'ForeArm') - X(S + 'Arm'), X(S + 'Hand') - X(S + 'ForeArm'); Wu = W(S + 'Arm'); hinge = Wu @ np.array([0, -k, 0.]) ; pole = np.cross(un(u), hinge) * k  # in a T-pose the forearm folds forward, about a line that points down
        bend = np.linalg.norm(np.cross(un(u), un(f)), axis=-1, keepdims=True); pb = -(f - un(u) * (f * un(u)).sum(-1, keepdims=True)); w = np.clip((bend - .12) / .25, 0, 1); pole = steady(un(pole) * (1 - w) + un(pb) * w, bend, fps, .15, .55)
        rp = np.array([0, 0, -1.]); U0, F0 = R.W['farm' + n] - R.W['uarm' + n], R.W['hand' + n] - R.W['farm' + n]; D[:, IX['uarm' + n]] = cont(m2q(FR(u, pole) @ FR(U0, rp).T)); D[:, IX['farm' + n]] = cont(m2q(FX(f, np.cross(un(u), pole)) @ FR(F0, rp).T))
        # hands: in a T-pose palms look down and fingers out; at ease fingers look down and palms in
        mid = un(R.mid1[n]); kn = un(R.W['index1' + n] - R.W['pinky1' + n]); B0 = np.stack([mid, un(kn - mid * (kn @ mid)), np.cross(mid, un(kn - mid * (kn @ mid)))], -1); m1 = np.array([k, 0, 0.]); k1 = np.array([0, 0, 1.]); B1 = np.stack([m1, k1, np.cross(m1, k1)], -1); D[:, IX['hand' + n]] = cont(m2q(W(S + 'Hand') @ B1 @ B0.T))
        # legs: thigh and shin point where theirs do, the knee bends where theirs does
        t, sh = X(S + 'Leg') - X(S + 'UpLeg'), X(S + 'Foot') - X(S + 'Leg'); Wt = W(S + 'UpLeg'); pole = Wt @ np.array([0, 0, 1.]); t0_, s0_ = X0(S + 'Leg') - X0(S + 'UpLeg'), X0(S + 'Foot') - X0(S + 'Leg'); bend = np.linalg.norm(np.cross(un(t), un(sh)), axis=-1, keepdims=True); pb = -(sh - un(t) * (sh * un(t)).sum(-1, keepdims=True)); w = np.clip((bend - .2) / .3, 0, .8) * np.clip((un(pb) * un(pole)).sum(-1, keepdims=True) * 2, 0, 1); pole = steady(un(pole) * (1 - w) + un(pb) * w, bend, fps, .12, .45)
        rp = np.array([0, 0, 1.]); D[:, IX['thigh' + n]] = cont(m2q(FR(t, pole) @ FR(R.W['shin' + n] - R.W['thigh' + n], rp).T)); D[:, IX['shin' + n]] = cont(m2q(FX(sh, np.cross(un(t), pole)) @ FR(R.W['foot' + n] - R.W['shin' + n], rp).T))
        D[:, IX['foot' + n]] = cont(m2q(W(S + 'Foot'))); D[:, IX['toe' + n]] = cont(m2q(W(S + 'ToeBase')))
    # the middle of her: between the hips, not where theirs has its root
    c = (X('LeftUpLeg') + X('RightUpLeg')) / 2; c0 = (R.W['thighL'] + R.W['thighR']) / 2 - R.W['hips']; hip = c * s - rotv(D[:, 0], c0); return D, hip, fps
def prop(name):
    """every corner of one of the things they carry (props.glb)"""
    b = open(GL + 'props.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; o = []
    for p in J['meshes'][next(x for x in J['nodes'] if x.get('name') == name)['mesh']]['primitives']:
        a = J['accessors'][p['attributes']['POSITION']]; v = J['bufferViews'][a['bufferView']]; t = np.dtype({5126: np.float32, 5123: np.uint16, 5122: np.int16, 5121: np.uint8, 5120: np.int8}[a['componentType']]); at = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize * 3
        o.append(np.stack([np.frombuffer(B, t, 3, at + k * st) for k in range(a['count'])]))
    return np.concatenate(o).astype(float)
