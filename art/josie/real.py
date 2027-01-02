"""puts one of the heads in src/ (see rocket.py) on a body: the skin down to under the collar, eyes on their bones, a mouth, lashes, hair -> the same <who>.face as before"""
import os, json, numpy as np, bpy
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import brush
HERE = os.path.dirname(os.path.abspath(__file__)); GA = os.path.abspath(HERE + '/../../game/assets') + '/'; HINGE = np.array([0, -.016, .004]); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# how big the head is on this body, and how it sits: right, back, up
FIT = {'josie': (1.02, (0, 0, -.014)), 'tess': (1.02, (0, 0, -.012)), 'zach': (.97, (0, 0, -.010)), 'dell': (1.0, (0, 0, -.004))}
UNDER = {'josie': .62, 'tess': .30, 'zach': .30, 'paige': .45, 'wren': .40, 'tina': .40, 'dana': .30, 'amy': .40, 'mitch': .30}; LONG = ('josie', 'tess', 'paige', 'wren', 'mitch')      # how dark it is under somebody's hair; whose hair swings
LOOSE = ('hair', 'mane', 'lash', 'eyes', 'lens', 'frame', 'mouth')      # what throws no soft shade
def shade(o, bake, H, *a):
    """the soft shade where things meet; on a face there is some in the picture already, so there it only counts under the collar"""
    me = o.data; at = me.color_attributes['Col']; b0 = np.empty(len(at.data) * 4, 'f4'); at.data.foreach_get('color', b0); b0 = b0.reshape(-1, 4)[:, :3].copy(); bake(o, *a)
    if o.name.split('.')[0] != 'skin': return
    at = me.color_attributes['Col']; c = np.empty(len(at.data) * 4, 'f4'); at.data.foreach_get('color', c); c = c.reshape(-1, 4); z = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', z); z = z.reshape(-1, 3)[:, 2] - H[2]; k = sm(-.055, -.10, z)
    if at.domain == 'CORNER': v = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', v); k = k[v]
    c[:, :3] = b0 * (1 + (c[:, :3] / np.maximum(b0, 1e-3) - 1) * k[:, None]); at.data.foreach_set('color', c.ravel())
_Z = {}
def sized(who):
    """somebody's head with the face it has here (young.py), as big as it is on this body. -> X, S, eye, r and the rest of what is in src/"""
    if who in _Z: return _Z[who]
    import young; k, mv = FIT[who]; mv = np.array(mv)
    if who in young.FACES: z = young.face(who); k = k * z['big']; z['X'] = z['X'] * k + mv; z['S'] = {a: b * k for a, b in z['S'].items()}; z['eye'] = {a: b * k + mv for a, b in z['eye'].items()}; z['r'] = z['r'] * k
    else:      # an old man stays as he was made; only his eyes are drawn a little larger
        z = np.load(f'{HERE}/src/{who}_head.npz'); z = {a: z[a] for a in z.files}; X = z['X'].astype(float) * k + mv; S = dict(zip(z['names'].tolist(), z['S'].astype(float) * k)); e = {a: z['eye' + a] * k + mv for a in 'LR'}
        for a in 'LR':
            f = .05 * sm(.046, .0185, np.linalg.norm((X - e[a]) * (1, .7, 1), axis=1))[:, None]; X[:] = X + (X - e[a]) * f
            for q in S: S[q] = S[q] * (1 + f)
        z |= dict(X=X, S=S, eye=e, r=float(z['r']) * k * 1.05)
    _Z[who] = z; return z
def normals(v, T): n = np.zeros_like(v); q = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); [np.add.at(n, T[:, i], q) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
class Head:
    def __init__(s, B, who, add, over, rim=None):
        """over: [(corners, faces)...] of what is worn: the neck goes inside it. rim: the upper edge of a collar, if it has one that lies close"""
        s.B, s.who, s.P_, s.add = B, who, (who[0] if who in ('josie', 'tess', 'zach', 'dell') else who) + '_', add; H = s.H = B.J['head']; z = sized(who); X = z['X'].copy(); T, UV, kind = z['T'], z['UV'].astype(float), z['kind']; on = (who != 'paige') | (kind != 4) | (UV[:, :, 0].max(1) > .078); import era; on &= (kind < 4) | (who not in era.BALD); T, UV, kind = T[on], UV[on], kind[on]; S = {a: b.copy() for a, b in z['S'].items()}; s.eye = dict(z['eye']); s.R = s.eye['r'] = z['r']; s.X = S; s.parts = {}
        l = kind == 3; lo = np.array([X[t].mean(0)[2] < s.eye['L'][2] - .002 for t in T]); ok = ~(l & lo); T, UV, kind = T[ok], UV[ok], kind[ok]      # no lower lashes hair by hair: those are painted
        if who == 'josie':    # her hair comes further down on her forehead
            brush.lower(X, np.unique(T[kind >= 4]))
        hv = z['hv'].astype(float) if 'hv' in z else np.zeros(len(X)); fr = era.hairdo(who, X, T, UV, kind, hv) if 'hv' in z or who == 'josie' else None; fr = np.zeros(len(X), bool) if fr is None else fr      # it is 1989. fr: hair that hangs over a collar, not in it
        era.tail(who, X, T, kind); s.tone, s.sw, s.nr = np.ones((len(X), 3)), np.full(len(X), np.nan), np.full((len(X), 3), np.nan); g = era.more(who, X, T, UV, kind, hv)
        if who in era.LOCK and np.isin(kind, (3, 5)).any(): q = np.isin(kind, (3, 5)); pt = era.LOCK[who][1]; UV[q, :, 1] = (UV[q, :, 1] + pt) / (1 + pt)
        if g: ok = ~np.isin(np.arange(len(T)), g['gone']); T, UV, kind = T[ok], UV[ok], kind[ok]; n0, n1 = len(X), len(g['X']); z0 = lambda a: np.concatenate([a, np.zeros((n1,) + a.shape[1:], a.dtype)]); X, T, UV, kind = np.vstack([X, g['X']]), np.vstack([T, g['T'] + n0]), np.vstack([UV, g['UV']]), np.r_[kind, g['kind']]; S = s.X = {a: z0(b) for a, b in S.items()}; hv, fr = z0(hv), z0(fr); s.tone, s.sw, s.nr = np.vstack([s.tone, g['tone']]), np.r_[s.sw, g['sw']], np.vstack([s.nr, g['nrm']]); z = dict(z, W=z0(z['W'])); z['W'][n0:, 0] = 1      # hair of its own
        if g and (kind == 6).any():      # what grows on a lip goes where the lip goes: the upper one
            from scipy.spatial import cKDTree; u_ = np.full((len(X), 2), 9.); k_ = kind == 0; u_[T[k_].ravel()] = UV[k_].reshape(-1, 2); up = np.nonzero((np.abs(u_[:, 0] - .5) < .11) & (1 - u_[:, 1] > .345) & (1 - u_[:, 1] < .4035))[0]; q = np.unique(T[kind == 6]); d_, j_ = cKDTree(X[up]).query(X[q], k=6); w_ = np.exp(-(d_ ** 2 - d_[:, :1] ** 2) / .006 ** 2); w_ /= w_.sum(1, keepdims=True)
            for a in S: S[a][q] = (S[a][up][j_] * w_[..., None]).sum(1)
        # under a collar, inside a shirt
        cl = [BVHTree.FromPolygons([Vector(x) for x in v - H], [list(map(int, q)) for q in f]) for v, f in over]; far = np.zeros(len(X), bool); dp = .006 if rim is None else .018      # when he turns his head his neck turns inside the collar: there has to be room
        for i in np.setdiff1d(np.unique(T[kind == 0]), np.nonzero(fr)[0]):
            p = X[i]; t = sm(-.060, -.085, p[2]) if rim is None else (lambda e: sm(e + .001, e - .008, p[2]))(rim(np.arctan2(p[0], .018 - p[1])))
            if t <= 0: continue
            c = np.array([0, .018, p[2] - .02]); d = p - c; L = np.linalg.norm(d); d /= L; hit = [h[3] for h in (b.ray_cast(Vector(c), Vector(d), .5) for b in cl) if h[0] is not None]
            if hit and min(hit) < L + dp: X[i] = c + d * (L + (min(hit) - dp - L) * t); far[i] = L > min(hit) + .02 or p[2] < -.12
        for i in np.setdiff1d(np.unique(T[kind == 0]), np.nonzero(fr)[0]):        # shoulders stay under the coat: nothing of them above it
            p = X[i]; t = sm(.050, .074, abs(p[0])) * sm(-.055, -.075, p[2]) * sm(-.050, -.022, p[1])
            if t <= 0: continue
            top = [h[0][2] for h in (b.ray_cast(Vector((p[0], p[1], .02)), Vector((0, 0, -1)), .6) for b in cl) if h[0] is not None]
            if top and p[2] > max(top) - .008: X[i, 2] += (max(top) - .008 - p[2]) * t
        # behind, her neck ends inside the collar: nothing of it outside
        cv = over[0][0] - H; ax = np.array([0, .018]); rc = np.linalg.norm(cv[:, :2] - ax, axis=1); q = (rc < .118) & (cv[:, 2] > -.22); cv, rc = cv[q], rc[q]; ac = np.arctan2(cv[:, 0], cv[:, 1] - .018); wrap = lambda a: np.abs((a + np.pi) % (2 * np.pi) - np.pi)
        for i in np.setdiff1d(np.unique(T[kind == 0]), np.nonzero(fr)[0]):
            p = X[i]; a = np.arctan2(p[0], p[1] - .018)
            if p[2] > -.060 or (wrap(a) > 1.9 and who != 'zach'): continue
            m = wrap(ac - a) < .30; top = cv[m, 2].max() if m.any() else -9
            if p[2] < top - .012: X[i, :2] = ax + (p[:2] - ax) * min(1, (rc[m & (np.abs(cv[:, 2] - p[2]) < .03)].min(initial=.075) - .008) / max(np.linalg.norm(p[:2] - ax), 1e-6)); far[i] |= p[2] < top - .045
        for i in np.nonzero(fr & (X[:, 2] < -.045))[0]:      # that hair lies on the shirt
            for b in cl:
                g = b.find_nearest(Vector(X[i]), .08)
                if g[0] is None: continue
                c, m = np.array(g[0]), np.array(g[1]); m = m * np.sign(m @ (c - [0, .0, c[2] - .03]) + 1e-9); e = (X[i] - c) @ m
                if e < .009: X[i] += m * (.009 - e)
        W = z['W']; nm = ['head', 'neck', 'chest', 'clavL', 'clavR', 'uarmL', 'uarmR']; W = np.c_[W[:, :3], W[:, 3:].sum(1) * 0]; W[:, 2] += z['W'][:, 3:].sum(1); W = W[:, :3]; nm = nm[:3]
        s.P = X[np.unique(T[kind == 0])]; fu = UV[kind == 0].reshape(-1, 2); fi = T[kind == 0].ravel(); q = np.hypot(fu[:, 0] - .243, fu[:, 1] - .690) < .022; e = X[fi[q]]; s.ear = np.array([np.abs(e[:, 0]).max(), np.median(e[:, 1]), e[:, 2].max()]); print('ear', s.ear.round(3))       # where glasses hang
        for n, ks, mat in (('skin', (0,), 'face'), ('mouth', (2,), 'mouth'), ('lash', (3,), 'lash'), ('mane', (4,), 'mane'), ('hair', (5,), 'strand'), ('tash', (6,), 'strand'), ('eyes', (1,), 'ball')):
            q = np.isin(kind, ks)
            if n == 'skin': q &= ~far[T].all(1)
            if not q.any(): continue
            t, uv = T[q], UV[q]; us, inv = np.unique(t, return_inverse=True); t = inv.reshape(-1, 3); v = X[us]; w = W[us]; F = [list(map(int, f)) for f in t]; FT = np.arange(len(t) * 3).reshape(-1, 3); nrm = normals(v, t); col = np.ones((len(v), 3)); bones = (nm, w)
            if n == 'mane': g_ = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel(); a_ = np.zeros((g_.max() + 1, 3)); np.add.at(a_, g_, nrm); nrm = (a_ / (np.linalg.norm(a_, axis=1, keepdims=True) + 1e-9))[g_]      # one light over all its pieces
            if n == 'skin' and who in era.DRAWN:
                g_ = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel(); g_ = np.where(v[:, 1] > -.02, g_, np.arange(len(v)) + g_.max() + 1) if who != 'troy' else np.where((v[:, 1] > -.02) | (v[:, 2] > .115), g_, np.arange(len(v)) + g_.max() + 1)
                def weld(n_): a_ = np.zeros((g_.max() + 1, 3)); np.add.at(a_, g_, n_); return (a_ / (np.linalg.norm(a_, axis=1, keepdims=True) + 1e-9))[g_]
                nrm = weld(nrm)
            else: weld = lambda n_: n_
            if n == 'skin' and who in UNDER: col = col * (1 - UNDER[who] * (1 - .85 * hv[us]) * sm(-.02, .045, v[:, 1]) * sm(.05, -.03, v[:, 2]))[:, None]      # it is dark under all that hair
            if n == 'tash': col = col * s.tone[us]
            if n == 'eyes': l = v[:, 0] > 0; bones = (['eyeL', 'eyeR'], np.c_[l, ~l].astype(float))
            if n == 'mouth': col = np.repeat(np.clip(sm(.036, .005, v[:, 1] - v[:, 1].min()) ** 1.7, .010, 1)[:, None], 3, 1)     # it gets dark further in
            if n in ('mane', 'hair'):      # hair hangs from the head and trails a little behind it
                a = np.arctan2(v[:, 0], v[:, 1]); b = np.exp(-(a / .8) ** 2); h = np.clip((.045 - v[:, 2]) / .16, 0, 1) * (.80 if who in LONG else .0); l = a > 0; h = np.where(np.isnan(s.sw[us]), h, s.sw[us]); col = col * s.tone[us]; bones = (['head', 'hairB', 'hairL', 'hairR'], np.c_[1 - h, h * b, h * (1 - b) * l, h * (1 - b) * ~l]); 
                v0 = v.copy()
                for i in range(len(v)):       # and lies on her coat, not in it
                    if v[i, 2] > -.05: continue
                    for b_ in cl:
                        g = b_.find_nearest(Vector(v[i]), .06)
                        if g[0] is None: continue
                        c, m = np.array(g[0]), np.array(g[1]); m = m * np.sign(m @ (c - [0, .0, c[2]]) + 1e-9); e = (v[i] - c) @ m
                        if e < .006: v[i] += m * (.006 - e)
                dv = v - v0
                if np.abs(dv).max() > .004 and who in LONG:      # what is next to it gives way too, so that nothing tears
                    from scipy.spatial import cKDTree; dl = np.linalg.norm(dv, axis=1); i_ = np.nonzero(dl > .002)[0]; d_, j_ = cKDTree(v0[i_]).query(v0, k=min(12, len(i_))); w_ = np.exp(-(d_ / .022) ** 2); sf = (dv[i_][j_] * w_[..., None]).sum(1) / np.maximum(w_.sum(1, keepdims=True), 1e-6) * np.minimum(1, w_.max(1, keepdims=True)); k_ = np.linalg.norm(sf, axis=1) > dl; v[k_] = v0[k_] + sf[k_]
            s.mesh( n, v + H, F, uv.reshape(-1, 2), FT, bones, s.P_ + mat, col, np.where(np.isnan(s.nr[us]), nrm, s.nr[us]) if n in ('hair', 'tash') and not np.isnan(s.nr[us]).all() else nrm if n != 'hair' else None)
            if n == 'tash': s.parts[n] = (len(v), {a: b[us] for a, b in S.items() if np.abs(b[us]).max() > 1e-4}, {a: 0 * b[us] for a, b in S.items()})
            if n in ('skin', 'mouth', 'lash'):
                d = {a: b[us] for a, b in S.items() if np.abs(b[us]).max() > 1e-4}; s.parts[n] = (len(v), d, {a: weld(normals(v + b, t)) - nrm for a, b in d.items()})
    def mesh(s, n, v, F, uv, FT, W, mat, col, nrm=None):
        """like add(), for any faces, and with every corner numbered"""
        used = np.unique(np.concatenate([np.asarray(f) for f in F])); inv = np.full(len(v), -1); inv[used] = np.arange(len(used)); me = bpy.data.meshes.new(n); me.from_pydata(v[used].tolist(), [], [[int(inv[i]) for i in f] for f in F]); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[np.concatenate([np.asarray(t) for t in FT])].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes = True; me.materials.append(m); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.broadcast_to(col, (len(v), 3))[used], np.ones(len(used))].astype(np.float32).ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0; a = me.attributes.new('_SID', 'FLOAT', 'POINT'); a.data.foreach_set('value', used.astype(np.float32))
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        if not b.inputs['Base Color'].links: q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'Col'; nt.links.new(q.outputs[0], b.inputs['Base Color'])
        for k, bn in enumerate(W[0]):
            w = W[1][used, k]; i = np.nonzero(w > .015)[0]
            if len(i): g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(w[x]), 'REPLACE') for x in i]
        if nrm is not None: me.normals_split_custom_set_from_vertices(nrm[used].tolist())
        s.add.link(o); print(f'{n:8} {len(used)} corners, {sum(len(p.vertices) - 2 for p in me.polygons)} tris'); return o
    def save(s):
        """who.face: how long the notes are, the notes (json), then for every shape: which corners, how far (2 thousandths of a mm), and how their light turns"""
        g3 = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]; blob = bytearray(); info = {'q': 2e-6, 'parts': {}, 'eye': {S: np.round(g3((s.H + s.eye[S])[None])[0], 5).tolist() for S in 'LR'}, 'r': round(float(s.R), 5)}
        for p, (n, X, N) in s.parts.items():
            e = info['parts'][p] = {'n': int(n), 's': {}}
            for k, d in X.items():
                d, m = g3(d), g3(N[k]); i = np.nonzero((np.abs(d).max(1) > 1.2e-5) | (np.abs(m).max(1) > .02))[0]; e['s'][k] = [len(blob), len(i)]; blob += i.astype('<u2').tobytes() + np.clip(np.round(d[i] / 2e-6), -32767, 32767).astype('<i2').tobytes() + np.clip(np.round(m[i] * 63), -127, 127).astype('i1').tobytes()
                if len(blob) % 2: blob += b'\0'
        j = json.dumps(info, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(GA + s.who + '.face', 'wb').write(np.uint32(len(j)).tobytes() + j + bytes(blob)); print('face', round((4 + len(j) + len(blob)) / 1000), 'KB,', len(s.X), 'shapes')
