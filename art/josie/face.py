"""what a face can do. built on the open MakeHuman head (CC0): its muscle shapes, its jaw, and shapes of our own where it has none.
everything is worked out on the coarse head and carried over to a finer one by one matrix"""
import json, math, numpy as np, scipy.sparse as sp
from body import BV, BT, BF, BFT, BG, MH, target, D
def fine(F, FT, pick, nv, nt):
    """cuts the picked quads in four (catmull-clark), and stitches their neighbours to them. -> S (new corners from old), faces, uv matrix, uv faces"""
    F, FT = np.asarray(F), np.asarray(FT); P = F[pick]; E = np.sort(np.concatenate([P[:, [i, (i + 1) % 4]] for i in range(4)]), 1); eu, ei, ec = np.unique(E, axis=0, return_inverse=True, return_counts=True); ei = ei.ravel(); m = len(P); ei = ei.reshape(4, m).T; ne = len(eu)
    fi = nv + ne + np.arange(m); r, c, w = [], [], []
    def put(i, j, k): r.append(np.ravel(np.broadcast_to(i, np.broadcast(i, j, k).shape))); c.append(np.ravel(np.broadcast_to(j, np.broadcast(i, j, k).shape))); w.append(np.ravel(np.broadcast_to(np.asarray(k, float), np.broadcast(i, j, k).shape)))
    put(fi[:, None], P, .25); FC = sp.coo_matrix((np.full(4 * m, .25), (np.repeat(np.arange(m), 4), P.ravel())), shape=(m, nv)).tocsr()
    inn = ec == 2; ev = sp.coo_matrix((np.full(2 * ne, .5), (np.repeat(np.arange(ne), 2), eu.ravel())), shape=(ne, nv)).tocsr(); ef = sp.coo_matrix((np.full(4 * m, .5), (ei.ravel(), np.repeat(np.arange(m), 4))), shape=(ne, m)).tocsr(); EP = sp.diags(np.where(inn, .5, 1.)) @ ev + sp.diags(np.where(inn, .5, 0.)) @ ef @ FC
    used = np.unique(P); allE = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); val = np.bincount(eu.ravel(), minlength=nv).astype(float); nf = np.bincount(P.ravel(), minlength=nv).astype(float); edge = np.zeros(nv, bool); edge[eu[~inn].ravel()] = True; inside = np.zeros(nv, bool); inside[used] = True; inside &= ~edge
    vf = sp.coo_matrix((np.ones(4 * m), (P.ravel(), np.repeat(np.arange(m), 4))), shape=(nv, m)).tocsr(); ve = sp.coo_matrix((np.ones(2 * ne), (eu.ravel(), np.repeat(np.arange(ne), 2))), shape=(nv, ne)).tocsr(); n = np.maximum(val, 1)
    VP = sp.diags(np.where(inside, 1 / n / np.maximum(nf, 1), 0)) @ vf @ FC + sp.diags(np.where(inside, 2 / n / n, 0)) @ ve @ ev + sp.diags(np.where(inside, (n - 3) / n, 1.))
    S = sp.vstack([VP, EP, FC]).tocsr(); q = np.concatenate([np.c_[P[:, i], nv + ei[:, i], fi, nv + ei[:, (i + 3) % 4]] for i in range(4)])
    # the paint goes with them, straight
    PT = FT[pick]; ET = np.sort(np.concatenate([PT[:, [i, (i + 1) % 4]] for i in range(4)]), 1); tu, ti = np.unique(ET, axis=0, return_inverse=True); ti = ti.ravel().reshape(4, m).T; nte = len(tu); T = sp.vstack([sp.eye(nt), sp.coo_matrix((np.full(2 * nte, .5), (np.repeat(np.arange(nte), 2), tu.ravel())), shape=(nte, nt)), sp.coo_matrix((np.full(4 * m, .25), (np.repeat(np.arange(m), 4), PT.ravel())), shape=(m, nt))]).tocsr(); tf = nt + nte + np.arange(m); qt = np.concatenate([np.c_[PT[:, i], nt + ti[:, i], tf, nt + ti[:, (i + 3) % 4]] for i in range(4)])
    # neighbours: a corner more on the side that was cut
    key = {tuple(e): nv + k for k, e in enumerate(eu)}; tkey = {tuple(e): nt + k for k, e in enumerate(tu)}; rest = []; rt = []
    for f, t in zip(F[~pick], FT[~pick]):
        a, b = [], []
        for i in range(4):
            a.append(int(f[i])); b.append(int(t[i])); k = key.get((min(f[i], f[(i + 1) % 4]), max(f[i], f[(i + 1) % 4])))
            if k is not None and f[i] != f[(i + 1) % 4]: a.append(k); tt = tkey.get((min(t[i], t[(i + 1) % 4]), max(t[i], t[(i + 1) % 4]))); b.append(tt if tt is not None else int(t[i]))
        rest.append(a); rt.append(b)
    return S, [list(map(int, x)) for x in q] + rest, T, [list(map(int, x)) for x in qt] + rt
RW = json.load(open(MH + '/makehuman-master/makehuman/data/rigs/default_weights.mhw'))['weights']
def rw(*names):
    """how much of the open rig's own bones is in each corner"""
    w = np.zeros(len(BV))
    for n in names: a = np.array(RW[n]); w[a[:, 0].astype(int)] += a[:, 1]
    return w
def front(P):
    """the part of the head worth making finer: her face, down to under the jaw (1), and not her ears or the back of her head"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; return ((y < -.012 - .35 * np.clip(-.03 - z, 0, 1)) & (x < .072) & (z > -.085) & (z < .125)).astype(int)
# ---- the muscles
HINGE = np.array([0, -.016, .004]); OPEN = .36                                 # where the jaw hangs (from the head's own joint), and how far it opens
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_E = np.concatenate([BF[BG['body']][:, [i, (i + 1) % 4]] for i in range(4)]); _A = sp.coo_matrix((np.ones(len(_E) * 2), np.r_[_E, _E[:, ::-1]].T), shape=(len(BV),) * 2).tocsr(); _A.data[:] = 1; _N = sp.diags(1 / np.maximum(np.asarray(_A.sum(1)).ravel(), 1)) @ _A
def ease(d, k, w=None, a=.5):
    """softens a movement over its neighbours"""
    for _ in range(k): e = _N @ d; d = d + (e - d) * (a if w is None else a * w[:, None])
    return d
def jawW():
    """what goes with the jaw when it drops"""
    w = np.clip(rw('jaw', 'oris01', 'oris07.L', 'oris07.R', 'special04', *[n for n in RW if n.startswith('tongue')]), 0, 1); return w
def turn(P, a, h=HINGE):
    """nose down by a, about the hinge"""
    q = P - h; c, s = np.cos(a), np.sin(a); return np.c_[q[:, 0], c * q[:, 1] - s * q[:, 2], s * q[:, 1] + c * q[:, 2]] + h
def shapes(B, eye=None):
    P = B.v - B.J['head']; x, y, z = P.T; ax = np.abs(x); u = lambda n: B.shape(target('expression/units/caucasian/' + n)); sx = np.sign(x); g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2)); V = lambda dx, dy, dz: np.c_[np.broadcast_to(dx, x.shape), np.broadcast_to(dy, x.shape), np.broadcast_to(dz, x.shape)]
    hf = lambda s, k=.006: (1 / (1 + np.exp(-s * x / k)))[:, None]; X = {}; lo = np.clip(rw('oris01', 'oris07.L', 'oris07.R') + rw('jaw'), 0, 1); up = np.clip(rw('oris03.L', 'oris03.R', 'oris05'), 0, 1); inner = y > -.088 + .0          # inside the mouth
    face_ = (y < -.03).astype(float)
    def two(n, d, k=.006): X[n + 'L'] = d * hf(1, k); X[n + 'R'] = d * hf(-1, k)
    # brows
    for S, s, lr in (('L', 1, 'left'), ('R', -1, 'right')):
        own = (x * s > -.004)[:, None]
        X['browDown' + S] = ease(u(f'eyebrows-{lr}-down'), 2) * .85 + V(-s * .0016 * g(.016, -.105, .056, .014), 0, 0) * own
        X['browIn' + S] = ease(u(f'eyebrows-{lr}-inner-up'), 2) * 1.15 + V(0, 0, .0034 * g(.013, -.107, .074, .017)) * own * (z > .05)[:, None]
        X['browOut' + S] = ease(u(f'eyebrows-{lr}-extern-up') * .62 + u(f'eyebrows-{lr}-up') * .55, 2) + V(0, 0, .0028 * g(.040, -.092, .080, .020)) * own * (z > .055)[:, None]
        X['blink' + S] = u(f'eye-{lr}-closure'); X['wide' + S] = u(f'eye-{lr}-opened-up'); sl = u(f'eye-{lr}-slit'); zc = .0425; X['low' + S] = ease(sl * sm(zc + .002, zc - .003, z)[:, None], 1) * 1.25 + V(0, -.0008 * g(.034, -.093, .030, .010), .0008 * g(.034, -.093, .030, .012)) * own; X['slit' + S] = sl
        X['cheek' + S] = ease(V(s * .0012 * g(.036, -.088, .010, .019), -.0030 * g(.034, -.091, .012, .017), .0046 * g(.035, -.090, .010, .021)) * own * face_[:, None], 2)
        X['sneer' + S] = ease(u(f'nose-{lr}-elevation'), 1) + V(0, 0, .0012 * g(.010, -.108, .024, .012)) * own; 
    X['flare'] = (u('nose-left-dilatation') + u('nose-right-dilatation')) * 1.6
    # mouth: corners
    cp, re, ur = u('mouth-corner-puller'), u('mouth-retraction'), u('mouth-upward-retraction'); two('smile', ease(cp, 4) * .50 + ease(re, 3) * .46 + V(sx * .0012, .0006, .0012) * g(.026, -.092, -.024, .010)[:, None]); ul = np.clip(up, 0, 1) * sm(.031, .010, ax) * sm(.000, -.013, z) * (y < -.088); two('grin', ease(ur, 3) * .62 + ease(re, 3) * .40 + ease(V(0, .0006 * ul, .0036 * ul), 2) + V(sx * .0014, .0004, .0004) * g(.026, -.092, -.024, .009)[:, None])
    two('frown', ease(u('mouth-depression'), 1)); two('stretch', ease(u('mouth-depression-retraction'), 1)); two('upper', ease(u('mouth-elevation'), 1) * .9); two('dimple', ease(re, 1) * .9 + V(0, .0022, .0004) * g(.026, -.092, -.026, .008)[:, None])
    X['pucker'] = ease(u('mouth-pursing'), 1); X['funnel'] = ease(u('mouth-protusion'), 1) * .9; X['pout'] = ease(u('mouth-eversion'), 1); X['part'] = u('mouth-parling'); X['press'] = ease(u('mouth-compression'), 1)
    # lips rolled in (m, b, p), lower lip under the teeth (f, v), lower lip down
    seam = lipline(B)[0]; red = np.clip(1 - np.abs(z - seam) / .0115, 0, 1) * (ax < .026) * (y < -.0925) * sm(.027, .017, ax); lowr = (lo > .3) & (up < .3); X['roll'] = ease(V(0, .0030 * red, np.where(lowr, .0016, -.0018) * red), 1); lr_ = np.where(lowr, 1, 0) * sm(-.0425, -.029, z) * sm(.024, .012, ax) * (y < -.095); X['fv'] = ease(V(0, .0050 * lr_, .0040 * lr_), 1) + ease(u('mouth-parling'), 1) * np.where(lowr, 0., .9)[:, None]
    lw = np.where(lowr, 1, 0) * sm(-.050, -.030, z) * sm(.026, .010, ax) * (y < -.09); X['lower'] = ease(V(0, -.0012 * lw, -.0058 * lw), 2)
    X['shrug'] = ease(V(0, -.0016 * lw, .0042 * np.where(lowr, 1, 0) * sm(-.062, -.045, z) * sm(.034, .008, ax) * (y < -.08)), 2) + ease(V(0, -.001 * up, .0030 * up * sm(.026, .010, ax) * sm(-.004, -.018, z)) * (y < -.09)[:, None], 1)
    rg = np.clip(up + lo, 0, 1) * sm(-.066, -.045, z) * sm(.05, .02, ax) * (y < -.07); X['shift'] = ease(V(.0055 * rg, .0008 * rg * sx, 0), 3); X['puff'] = ease(V(sx * .0085, -.0045, 0) * (g(.040, -.080, -.018, .020) * face_)[:, None], 2)
    lt = np.where(lo > .3, 1, 0) * (up < .3) * sm(-.052, -.030, z) * np.exp(-((ax - .0145) / .0065) ** 2) * (y < -.085); X['laugh'] = ease(V(sx * .0030 * lt, -.0006 * lt, -.0062 * lt), 3) * 1.3 + ease(V(0, .0004 * up, .0030 * up * sm(.028, .004, ax) * sm(.002, -.014, z)) * (y < -.09)[:, None], 2)      # an open laugh is wide at the bottom, not pointed
    X['neck'] = ease(u('neck-platysma'), 1)
    return X
def opening(P, T, c, r, step=.0004, w=.022, h=.016):
    """looks at one eye from the front: where the ball can be seen between the lids. -> mask[z, x]"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    t = BVHTree.FromPolygons([Vector(p) for p in P], [list(map(int, q)) for q in T]); xs, zs = np.arange(-w, w, step), np.arange(-h, h, step); m = np.zeros((len(zs), len(xs)), bool)
    for a, z in enumerate(zs):
        for b, x in enumerate(xs):
            k = r * r - x * x - z * z
            if k <= 0: continue
            hit = t.ray_cast(Vector((c[0] + x, c[1] - .06, c[2] + z)), Vector((0, 1, 0)), .08)[0]; m[a, b] = hit is None or hit[1] > c[1] - math.sqrt(k) * 1.02
    return m
def ball(q, r):
    """how far out a lid has to be, over a ball with a cornea on it. q: from the middle of the eye"""
    n = np.linalg.norm(q, axis=1) + 1e-9; st = np.sqrt(np.maximum(0, 1 - (q[:, 1] / n) ** 2)); return r * (1 + .035 * np.clip(1 - (st / .55) ** 2, 0, 1) * (q[:, 1] < 0)) + .00045
def clear(B, e):
    """no eye stands out through its lid"""
    P = B.v - B.J["head"]; d = np.zeros_like(P)
    for S in 'LR': q = P - e[S]; n = np.linalg.norm(q, axis=1); m = (q[:, 1] < -.004) & (n < e['r'] * 1.12) & (n > e['r'] * .80); d[m] += (q / n[:, None] * np.maximum(ball(q, e['r']) - n, 0)[:, None])[m]
    print('lids moved off the ball', int((np.abs(d).max(1) > 1e-5).sum()), 'most', round(float(np.linalg.norm(d, axis=1).max() * 1000), 2), 'mm'); return d
def lids(P, X, eye, r, T=None):
    """a lid goes round the ball, not through it: what has to be added half way down (times 4w(1-w)). and it goes down until the eye is shut"""
    out = {}; r = eye['r']; R = r * 1.045 + .0005
    for S in 'LR':
        c = eye[S]; d0 = X['blink' + S]; m = np.abs(d0).max(1) > 1e-5; k = 1 - np.clip((P[:, 2] - c[2] - .004) / .020, 0, 1)
        def end(g): b = P + d0 * g; q = b[m] - c; n = np.linalg.norm(q, axis=1); f = np.clip(np.linalg.norm(d0[m], axis=1) / .003, 0, 1); b[m] = c + q * (1 + f * (np.maximum(R / n, 1) - 1))[:, None]; return b
        g = 1.
        if T is not None:
            near = (np.linalg.norm(P[T].mean(1) - c, axis=1) < .034); seen = []
            for g in np.arange(1., 1.42, .06):
                n = opening(end(g) + X['low' + S] * .22, T[near], c, r, .0008).sum(); seen.append(int(n))
                if n <= 1: break
            print('lid', S, 'gain', round(float(g), 2), 'still open', seen)
        d = X['blink' + S] = end(g) - P; a, b = P[m] - c, P[m] + d[m] - c; h = (a + b) / 2; ra = np.maximum((np.linalg.norm(a, axis=1) + np.linalg.norm(b, axis=1)) / 2, R * np.clip(np.linalg.norm(d[m], axis=1) / .004, 0, 1)); k = np.linalg.norm(h, axis=1); e = np.zeros_like(P); e[m] = h / k[:, None] * np.maximum(ra - k, 0)[:, None]; out['mid' + S] = e
    return out
def lipline(B):
    """where the lips meet, and how far out they stand. seen from the front"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; P = B.v - B.J['head']; F = BF[BG['body']]; F = F[(np.abs(P[F].mean(1)[:, 0]) < .03) & (P[F].mean(1)[:, 1] < -.06)]; t = BVHTree.FromPolygons([Vector(p) for p in P], [list(map(int, f)) for f in F]); zs = np.arange(-.046, -.012, .0003); ys = np.array([(lambda h: h[1] if h is not None else np.nan)(t.ray_cast(Vector((.0012, -.2, z)), Vector((0, 1, 0)), .2)[0]) for z in zs])
    pk = [i for i in range(3, len(ys) - 3) if ys[i] == np.nanmin(ys[i - 3:i + 4])]; print('lips', [(round(float(zs[i]), 4), round(float(ys[i]), 4)) for i in pk]); pk = sorted(sorted(pk, key=lambda i: ys[i])[:2]); m = pk[0] + int(np.nanargmax(ys[pk[0]:pk[1] + 1])); return zs[m], ys[pk].mean()
def teethpart(f, n):
    """which piece each corner belongs to"""
    from scipy.sparse.csgraph import connected_components; e = np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]); return connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(n,) * 2), False)[1]
def teethlow(v, f):
    """1 for what sits in the lower jaw"""
    from scipy.sparse.csgraph import connected_components; e = np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]); l = connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(len(v),) * 2), False)[1]; mz = np.array([v[l == c, 2].mean() for c in range(l.max() + 1)]); return (mz < (mz.min() + mz.max()) / 2)[l].astype(float)

def shut(B, raw=False):
    """at rest the lips of the open head stand a hair apart. these meet"""
    P = B.v - B.J['head']; x, y, z = P.T; ax = np.abs(x); lo = np.clip(rw('oris01', 'oris07.L', 'oris07.R') + rw('jaw'), 0, 1); up = np.clip(rw('oris03.L', 'oris03.R', 'oris05'), 0, 1); seam = -.0266 if raw else lipline(B)[0]; k = np.clip(1 - np.abs(z - seam) / .0062, 0, 1) ** .7 * sm(.0235, .015, ax) * (y < -.090) * (y > -.1075); d = np.zeros_like(P); low = (lo > .3) & (up < .3); d[:, 2] = np.where(low, .00085, -.00060) * k; return ease(d, 1)
