"""Josie's body, from the MakeHuman base mesh (assets CC0): a girl of sixteen, posed with her arms down.
everything here is in metres, blender axes (x her left, -y forward, z up)"""
import json, re, os, numpy as np
MH = os.environ.get('MH', '/tmp/mh'); D = MH + '/D/'; R_ = MH + '/mpfb2-master/src/mpfb/data/rigs/standard/'
def obj(path):
    V, T, F, FT, G, g = [], [], [], [], {}, None
    for l in open(path):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]; G.setdefault(g, [])
        elif p[0] == 'f': q = [x.split('/') for x in p[1:]]; G[g].append(len(F)); F.append([int(x[0]) - 1 for x in q]); FT.append([int(x[1]) - 1 for x in q])
    return np.array(V), np.array(T), np.array(F), np.array(FT), G
BV, BT, BF, BFT, BG = obj(MH + '/makehuman-master/makehuman/data/3dobjs/base.obj')
TZ = np.load(D + 'targets.npz')
def target(n):
    d = np.zeros_like(BV); d[TZ['targets/' + n + '.index']] = TZ['targets/' + n + '.vector'] * 1e-3; return d
def both(n, k): return {n % 'l': k, n % 'r': k}
Y = float(os.environ.get('AGE', .52))                                                                     # between the child (0, twelve or so) and the young woman (1, twenty-five)
SHAPE = {'macrodetails/caucasian-female-child': 1 - Y, 'macrodetails/caucasian-female-young': Y,
  'macrodetails/universal-female-child-averagemuscle-averageweight': (1 - Y) * .65, 'macrodetails/universal-female-young-averagemuscle-averageweight': Y * .35, 'macrodetails/universal-female-child-averagemuscle-minweight': (1 - Y) * .65, 'macrodetails/universal-female-young-averagemuscle-minweight': Y * .65}
FACE = {}
FACE.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('WHO', 'josie').replace('josie', 'face') + '.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('WHO', 'josie').replace('josie', 'face') + '.json')) else {})
def shaped():
    v = BV.copy()
    for k, w in SHAPE.items(): v += target(k) * w
    for k, w in FACE.items():
        for s in ('l', 'r') if '%s' in k else ('',): v += target(k % s if '%s' in k else k) * w
    return v
def fit(path, v, snug=1.):
    """a thing made to be worn, put on this body. gives its corners, and what they hang on"""
    t = open(path).read(); sc = []
    for a in 'xyz': m = re.search(a + r'_scale (\d+) (\d+) ([\d.]+)', t); i, j, d = int(m[1]), int(m[2]), float(m[3]); sc.append(abs(v[i]['xyz'.index(a)] - v[j]['xyz'.index(a)]) / d)
    I, W, O = [], [], []; body = t[re.search(r'^verts 0.*$', t, re.M).end():]
    for l in body.strip().split('\n'):
        p = l.split()
        if len(p) == 1 and p[0].isdigit(): I.append([int(p[0])] * 3); W.append([1, 0, 0]); O.append([0, 0, 0])
        elif len(p) >= 6 and p[0].isdigit(): I.append([int(x) for x in p[:3]]); W.append([float(x) for x in p[3:6]]); O.append([float(x) for x in p[6:9]] if len(p) > 8 else [0, 0, 0])
        elif I: break
    dele = []; m = re.search(r'^delete_verts\n(.*?)(?=^[a-z]|\Z)', t, re.M | re.S)
    if m:
        p = m[1].split(); i = 0
        while i < len(p):
            if i + 2 < len(p) and p[i + 1] == '-': dele += range(int(p[i]), int(p[i + 2]) + 1); i += 3
            else: dele.append(int(p[i])); i += 1
    I, W, O = np.array(I), np.array(W), np.array(O) * sc * snug
    return (v[I] * W[..., None]).sum(1) + O, I, W, dele
def npz(path): z = np.load(path); return z['fvert'].astype(int), z['texco'], z['fuvs'].astype(int)
# ---- the skeleton
RIG = json.load(open(R_ + 'rig.game_engine.json')); WG = json.load(open(R_ + 'weights.game_engine.json'))['weights']
def cube(v, n): return v[np.unique(BF[BG[n]])].mean(0)
def joint(v, b, end='head'): return cube(v, RIG[b][end]['cube_name']) if RIG[b][end]['strategy'] == 'CUBE' else v[RIG[b][end]['vertex_indices']].mean(0) if 'vertex_indices' in RIG[b][end] else v[RIG[b][end]['vertex_index']]
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
MAP = {'pelvis': 'hips', 'spine_01': 'spine', 'spine_02': 'spine', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head'}
for s, S in (('l', 'L'), ('r', 'R')):
    MAP.update({'clavicle_' + s: 'clav' + S, 'upperarm_' + s: 'uarm' + S, 'lowerarm_' + s: 'farm' + S, 'hand_' + s: 'hand' + S, 'thigh_' + s: 'thigh' + S, 'calf_' + s: 'shin' + S, 'foot_' + s: 'foot' + S, 'ball_' + s: 'toe' + S}); MAP.update({f'{f}_0{i}_{s}': f'{f}{i}{S}' for f in FING for i in (1, 2, 3)})
BONES = ['root'] + list(dict.fromkeys(MAP.values())) + ['shoL', 'shoR', 'ftwL', 'ftwR']      # sho: the top of an arm, ftw: the end of a forearm. they turn less, and more, than the rest of it
ARMS = ('shoL', 'uarmL', 'farmL', 'ftwL', 'handL', 'shoR', 'uarmR', 'farmR', 'ftwR', 'handR'); TRUNK = ('chest', 'spine', 'hips', 'neck', 'root', 'clavL', 'clavR')
def arm(S, hand=True): return [BONES.index(n + S) for n in ('sho', 'uarm', 'farm', 'ftw') + (('hand',) if hand else ())]
def weights():
    W = np.zeros((len(BV), len(BONES)))
    for g, l in WG.items():
        if g in MAP and l: a = np.array(l); W[a[:, 0].astype(int), BONES.index(MAP[g])] += a[:, 1]
    rw = json.load(open(MH + '/makehuman-master/makehuman/data/rigs/default_weights.mhw'))['weights']
    def share(a, b):
        x, y = np.zeros(len(BV)), np.zeros(len(BV))
        for n, z in ((a, x), (b, y)): q = np.array(rw[n]); z[q[:, 0].astype(int)] = q[:, 1]
        return np.where(x + y > 1e-6, x / np.maximum(x + y, 1e-6), np.nan)
    for S in 'LR':
        for a, b, big, own in (('upperarm01.' + S, 'upperarm02.' + S, 'uarm' + S, 'sho' + S), ('lowerarm02.' + S, 'lowerarm01.' + S, 'farm' + S, 'ftw' + S)): k = share(a, b); k = np.where(np.isnan(k), 1. if own[0] == 's' else 1., k); i = BONES.index(big); w = W[:, i].copy(); W[:, BONES.index(own)] = w * k; W[:, i] = w * (1 - k)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); return W
def rot(a, b):
    """the smallest turn that takes direction a to b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); d = a @ b; K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + K + K @ K / (1 + d)
def axrot(ax, t): ax = np.array(ax, float) / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math_sin(t) * K + (1 - np.cos(t)) * K @ K
math_sin = np.sin
class Body:
    def __init__(s, height=float(os.environ.get('TALL', 1.63))):
        v = shaped(); body = np.unique(BF[BG['body']]); lo, hi = v[body][:, 1].min(), v[body][:, 1].max(); s.k = height / (hi - lo); s.raw = v; s.lo = lo; s.W = weights()
        s.v0 = s.to(v); J = lambda b, e='head': s.to(joint(v, b, e)[None])[0]
        inv = {}; [inv.setdefault(MAP[b], b) for b in RIG if b in MAP]; inv.update(spine='spine_01', chest='spine_03'); s.J0 = {n: J(b) for n, b in inv.items()}; s.J0['root'] = np.zeros(3); [s.J0.update({'sho' + S: s.J0['uarm' + S], 'ftw' + S: s.J0['farm' + S]}) for S in 'LR']; s.tail0 = {f'{f}3{S}': J(f'{f}_03_{S.lower()}', 'tail') for f in FING for S in 'LR'}; s.pose()
    def to(s, v): v = (v - [0, s.lo, 0]) * s.k; return np.c_[v[:, 0], -v[:, 2], v[:, 1]]
    def pose(s):
        """arms hanging, legs straight under her, feet forward"""
        M = {n: (np.eye(3), np.zeros(3)) for n in BONES}; J = s.J0
        def about(R, p): return R, p - R @ p
        def mul(a, b): return a[0] @ b[0], a[0] @ b[1] + a[1]
        ap = lambda m, p: m[0] @ p + m[1]
        for S, k in (('L', 1), ('R', -1)):
            m = about(rot(J['farm' + S] - J['uarm' + S], np.array([k * .19, .03, -1.])), J['uarm' + S]); M['uarm' + S] = m; e, h = ap(m, J['farm' + S]), ap(m, J['hand' + S]); m2 = mul(about(rot(h - e, np.array([k * .10, -.06, -1.])), e), m); 
            h = ap(m2, J['hand' + S]); kn = ap(m2, J['middle1' + S]); ix, pk = ap(m2, J['index1' + S]), ap(m2, J['pinky1' + S]); M['farm' + S] = m2
            m3 = mul(about(rot(kn - h, np.array([k * .02, -.10, -1.])), h), m2); a = ap(m3, J['index1' + S]) - ap(m3, J['pinky1' + S]); t = np.arctan2(a[0] * k, -a[1]); m3 = mul(about(axrot([0, 0, 1], (-t - .30) * -k * .8), h), m3)                          # and turned so that the thumb leads
            M['hand' + S] = m3
            md = ap(m3, J['middle2' + S]) - ap(m3, J['middle1' + S]); md /= np.linalg.norm(md)
            for f in FING:                                                  # fingers together, the way they are when nobody thinks about them
                d = ap(m3, J[f + '2' + S]) - ap(m3, J[f + '1' + S]); d /= np.linalg.norm(d); g = m3 if f == 'middle' else mul(about(rot(d, d + (md - d) * (.35 if f == 'thumb' else .72)), ap(m3, J[f + '1' + S])), m3); [M.__setitem__(f'{f}{i}{S}', g) for i in (1, 2, 3)]
            hp, kne, an, to = (J[n + S] for n in ('thigh', 'shin', 'foot', 'toe')); m = about(rot(kne - hp, np.array([k * .012, .0, -1.])), hp); kk = ap(m, kne); m2 = mul(about(rot(ap(m, an) - kk, np.array([k * .008, .035, -1.])), kk), m); an_, to_ = ap(m2, an), ap(m2, to); d = to_ - an_; m3 = mul(about(axrot([0, 0, 1], np.arctan2(d[0], -d[1])), an_), m2)
            d = m3[0] @ (J['toe' + S] - J['foot' + S]); d0 = J['toe' + S] - J['foot' + S]; m3 = mul(about(axrot([1, 0, 0], np.arctan2(d[2], np.hypot(d[0], d[1])) - np.arctan2(d0[2], np.hypot(d0[0], d0[1]))), an_), m3); M['thigh' + S], M['shin' + S], M['foot' + S], M['toe' + S] = m, m2, m3, m3
        for S in 'LR': M['sho' + S], M['ftw' + S] = M['uarm' + S], M['farm' + S]
        s.M = M; s.J = {n: ap(M[n], J[n]) for n in BONES}; s.tail = {n: ap(M[n], p) for n, p in s.tail0.items()}; s.v = s.skin(s.v0, s.W)
    def skin(s, v, W):
        A = np.array([s.M[n][0] for n in BONES]); B = np.array([s.M[n][1] for n in BONES]); return np.einsum('vb,bij,vj->vi', W, A, v) + W @ B
    def wear(s, path, snug=1.):
        """corners in the pose, their bone weights, and which corners of the body they hide"""
        p, I, w, dele = fit(path, s.raw, snug); W = np.clip((s.W[I] * w[..., None]).sum(1), 0, None); W /= np.maximum(W.sum(1, keepdims=True), 1e-9); return s.skin(s.to(p), W), W, dele, (I, w)
    def shape(s, d, I=None, w=None):
        """a target (or a sum of them) as movement in the pose"""
        d = d * s.k; d = np.c_[d[:, 0], -d[:, 2], d[:, 1]]; return d if I is None else (d[I] * w[..., None]).sum(1)
