"""puts one of the heads in src/ (see rocket.py) on a body: the skin down to under the collar, eyes on their bones, a mouth, lashes, hair -> the same <who>.face as before"""
import os, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import head as HD_, paint, brush
from body import BF, BFT, BG, BT, BV, BONES
HERE = os.path.dirname(os.path.abspath(__file__)); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# how big the head is on this body, and how it sits: right, back, up
FIT = {'josie': (1.02, (0, 0, -.014)), 'tess': (1.02, (0, 0, -.012)), 'zach': (.97, (0, 0, -.010)), 'dell': (1.0, (0, 0, -.004))}
LOOSE = ('hair', 'mane', 'lash', 'eyes', 'lens', 'frame', 'mouth')      # what throws no soft shade
def shade(o, bake, H, *a):
    """the soft shade where things meet; on a face there is some in the picture already, so there it only counts under the collar"""
    me = o.data; at = me.color_attributes['Col']; b0 = np.empty(len(at.data) * 4, 'f4'); at.data.foreach_get('color', b0); b0 = b0.reshape(-1, 4)[:, :3].copy(); bake(o, *a)
    if o.name.split('.')[0] != 'skin': return
    at = me.color_attributes['Col']; c = np.empty(len(at.data) * 4, 'f4'); at.data.foreach_get('color', c); c = c.reshape(-1, 4); z = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', z); z = z.reshape(-1, 3)[:, 2] - H[2]; k = sm(-.055, -.10, z)
    if at.domain == 'CORNER': v = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', v); k = k[v]
    c[:, :3] = b0 * (1 + (c[:, :3] / np.maximum(b0, 1e-3) - 1) * k[:, None]); at.data.foreach_set('color', c.ravel())
# how much bigger the eyes, how much smaller the nose, how much narrower the jaw
STYLE = {'josie': (.13, .10, .08), 'tess': (.12, .08, .06), 'zach': (.10, .07, .05), 'dell': (.05, .0, .0)}
class Head:
    def __init__(s, B, who, add, over):
        """over: [(corners, faces)...] of what is worn: the neck goes inside it"""
        s.B, s.who, s.P_, s.add = B, who, who[0] + '_', add; H = s.H = B.J['head']; z = np.load(f'{HERE}/src/{who}_head.npz'); k, mv = FIT[who]; X = z['X'].astype(float) * k + mv; T, UV, kind = z['T'], z['UV'].astype(float), z['kind']; S = dict(zip(z['names'].tolist(), z['S'].astype(float) * k)); s.eye = {S_: z['eye' + S_] * k + mv for S_ in 'LR'}; s.R = s.eye['r'] = float(z['r']) * k; s.X = S; s.parts = {}
        # drawn, not measured: larger eyes, a smaller nose. what is near moves along, and so does everything it does
        g, ns, jw = STYLE.get(who, (0, 0, 0))
        def grow(c, k, a, b, sq=(1, .7, 1)):
            f = k * sm(b, a, np.linalg.norm((X - c) * sq, axis=1))[:, None]; X[:] = X + (X - c) * f
            for q in S: S[q] = S[q] * (1 + f)
        for S_ in 'LR': grow(s.eye[S_], g, .0185, .046)
        s.R = s.eye['r'] = s.R * (1 + g); m = (kind == 0); tip = X[np.unique(T[m])]; tip = tip[(np.abs(tip[:, 0]) < .004) & (tip[:, 2] > .03) & (tip[:, 2] < .08)]; tip = tip[tip[:, 1].argmin()]; grow(tip + [0, .016, 0], -ns, .013, .034); f = 1 - jw * sm(.045, .0, X[:, 2]) * sm(-.065, -.02, X[:, 2]) * sm(.02, -.04, X[:, 1]); X[:, 0] *= f
        if who in STYLE:      # a shorter chin for the young ones; and no lower lashes hair by hair: those are painted
            c = sm(.012, -.030, X[:, 2]) * sm(-.055, -.040, X[:, 2]) * sm(-.02, -.06, X[:, 1]); X[:, 2] += c * (0 if who == 'dell' else .0035); l = kind == 3; lo = np.array([X[t].mean(0)[2] < s.eye['L'][2] - .002 for t in T]); ok = ~(l & lo); T, UV, kind = T[ok], UV[ok], kind[ok]
        if who == 'josie':    # her hair comes further down on her forehead
            brush.lower(X, np.unique(T[kind >= 4]))
        s.hands()
        # under a collar, inside a shirt
        cl = [BVHTree.FromPolygons([Vector(x) for x in v - H], [list(map(int, q)) for q in f]) for v, f in over]; far = np.zeros(len(X), bool)
        for i in np.unique(T[kind == 0]):
            p = X[i]; t = sm(-.060, -.085, p[2])
            if t <= 0: continue
            c = np.array([0, .018, p[2] - .02]); d = p - c; L = np.linalg.norm(d); d /= L; hit = [h[3] for h in (b.ray_cast(Vector(c), Vector(d), .5) for b in cl) if h[0] is not None]
            if hit and min(hit) < L + .006: X[i] = c + d * (L + (min(hit) - .006 - L) * t); far[i] = L > min(hit) + .02 or p[2] < -.12
        for i in np.unique(T[kind == 0]):        # shoulders stay under the coat: nothing of them above it
            p = X[i]; t = sm(.050, .074, abs(p[0])) * sm(-.055, -.075, p[2]) * sm(-.050, -.022, p[1])
            if t <= 0: continue
            top = [h[0][2] for h in (b.ray_cast(Vector((p[0], p[1], .02)), Vector((0, 0, -1)), .6) for b in cl) if h[0] is not None]
            if top and p[2] > max(top) - .008: X[i, 2] += (max(top) - .008 - p[2]) * t
        W = z['W']; nm = ['head', 'neck', 'chest', 'clavL', 'clavR', 'uarmL', 'uarmR']; W = np.c_[W[:, :3], W[:, 3:].sum(1) * 0]; W[:, 2] += z['W'][:, 3:].sum(1); W = W[:, :3]; nm = nm[:3]
        s.P = X[np.unique(T[kind == 0])]; fu = UV[kind == 0].reshape(-1, 2); fi = T[kind == 0].ravel(); q = np.hypot(fu[:, 0] - .243, fu[:, 1] - .690) < .022; e = X[fi[q]]; s.ear = np.array([np.abs(e[:, 0]).max(), np.median(e[:, 1]), e[:, 2].max()]); print('ear', s.ear.round(3))       # where glasses hang
        for n, ks, mat in (('skin', (0,), 'face'), ('mouth', (2,), 'mouth'), ('lash', (3,), 'lash'), ('mane', (4,), 'mane'), ('hair', (5,), 'strand'), ('eyes', (1,), 'ball')):
            q = np.isin(kind, ks)
            if n == 'skin': q &= ~far[T].all(1)
            if not q.any(): continue
            t, uv = T[q], UV[q]; us, inv = np.unique(t, return_inverse=True); t = inv.reshape(-1, 3); v = X[us]; w = W[us]; F = [list(map(int, f)) for f in t]; FT = np.arange(len(t) * 3).reshape(-1, 3); nrm = HD_.normals(v, t); col = np.ones((len(v), 3)); bones = (nm, w)
            if n == 'skin' and who != 'dell': col = col * (1 - (.62 if who == 'josie' else .30) * sm(-.02, .045, v[:, 1]) * sm(.05, -.03, v[:, 2]))[:, None]      # it is dark under all that hair
            if n == 'eyes': l = v[:, 0] > 0; bones = (['eyeL', 'eyeR'], np.c_[l, ~l].astype(float))
            if n == 'mouth': col = np.repeat(np.clip(sm(.036, .005, v[:, 1] - v[:, 1].min()) ** 1.7, .010, 1)[:, None], 3, 1)     # it gets dark further in
            if n in ('mane', 'hair'):      # hair hangs from the head and trails a little behind it
                a = np.arctan2(v[:, 0], v[:, 1]); b = np.exp(-(a / .8) ** 2); h = np.clip((.045 - v[:, 2]) / .16, 0, 1) * (.80 if who in ('josie', 'tess') else .0); l = a > 0; bones = (['head', 'hairB', 'hairL', 'hairR'], np.c_[1 - h, h * b, h * (1 - b) * l, h * (1 - b) * ~l]); 
                for i in range(len(v)):       # and lies on her coat, not in it
                    if v[i, 2] > -.05: continue
                    for b_ in cl:
                        g = b_.find_nearest(Vector(v[i]), .06)
                        if g[0] is None: continue
                        c, m = np.array(g[0]), np.array(g[1]); m = m * np.sign(m @ (c - [0, .0, c[2]]) + 1e-9); e = (v[i] - c) @ m
                        if e < .006: v[i] += m * (.006 - e)
            HD_.Head.mesh(s, n, v + H, F, uv.reshape(-1, 2), FT, bones, s.P_ + mat, col, nrm if n != 'hair' else None)
            if n in ('skin', 'mouth', 'lash'):
                d = {a: b[us] for a, b in S.items() if np.abs(b[us]).max() > 1e-4}; s.parts[n] = (len(v), d, {a: HD_.normals(v + b, t) - nrm for a, b in d.items()})
    def hands(s):
        B = s.B; bf, bt = BF[BG['body']], BFT[BG['body']]; uv2, hit = paint.where(BT); lost = ~hit[bt].all(1); uv2 = np.vstack([HD_.warp(uv2), [.87, .90]]); low = B.v[bf][..., 2].max(1) < 1.1; q = low & ~lost; s.add('hands', B.v, bf[q], uv2, bt[q], (BONES, B.W), s.P_ + 'skin')
    save = HD_.Head.save
