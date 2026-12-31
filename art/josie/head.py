"""a head that can act: finer skin, round eyes, teeth, a tongue, a jaw on a hinge, and what every muscle does to them -> <who>.face
used by build.py (the girls) and boys.py"""
import os, json, math, numpy as np, scipy.sparse as sp, bpy
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree; from PIL import Image
from face import *; import body as BD, paint
from paint import h_, spec, bleed; from body import BF, BFT, BG, BT, BV, BONES, D
HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.abspath(HERE + '/../../game/assets/tex') + '/'; GA = os.path.abspath(HERE + '/../../game/assets') + '/'
# ---- the sheet: her face gets most of it, what is under her hair the least
AT = (1536, 2048); HX, HY = .72 * AT[0], AT[1]
def _cum(d): c = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2)]; return c / c[-1]
_t = np.linspace(0, 1, 2049); _b = lambda a, b, s, t=_t: sm(a - s, a + s, t) * (1 - sm(b - s, b + s, t))
CX = _cum(.42 + 1.0 * _b(.33, .97, .05)); CY = _cum(.30 + 1.9 * _b(.355, .650, .035))
def warp(uv):
    """old place on the sheet (0..1, v up) -> new"""
    u, v = uv[:, 0] / .72, 1 - uv[:, 1]; m = uv[:, 0] < .72; o = uv.copy(); o[m, 0] = np.interp(u[m], _t, CX) * .72; o[m, 1] = 1 - np.interp(v[m], _t, CY); return o
def unwarp(x, y):
    """new dots -> old dots"""
    m = x < HX; return np.where(m, np.interp(x / HX, CX, _t) * HX, x), np.where(m, np.interp(y / HY, CY, _t) * HY, y)
def sample(im, x, y):
    x, y = np.clip(x - .5, 0, im.shape[1] - 1.001), np.clip(y - .5, 0, im.shape[0] - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[..., None], (y - j)[..., None]; return (im[j, i] * (1 - a) + im[j, i + 1] * a) * (1 - b) + (im[j + 1, i] * (1 - a) + im[j + 1, i + 1] * a) * b
def raster(uv, tris, at, W, H):
    """what lies under every dot"""
    O_ = np.zeros((H, W, at.shape[1])); hit = np.zeros((H, W), bool); p = uv * [W, -H] + [0, H]
    for vi, ti in tris:
        q = p[list(ti)]; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); b = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; c = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; m = (b > -.06) & (c > -.06) & (b + c < 1.06); w = np.stack([1 - b - c, b, c], -1); O_[y0:y1, x0:x1][m] = w[m] @ at[list(vi)]; hit[y0:y1, x0:x1] |= m
    return O_, hit
def tris(F, FT):
    for f, t in zip(F, FT):
        for i in range(1, len(f) - 1): yield (f[0], f[i], f[i + 1]), (t[0], t[i], t[i + 1])
def normals(v, T): n = np.zeros_like(v); q = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); [np.add.at(n, T[:, i], q) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def stick(v, base, T):
    """hangs corners on the skin: which three of its corners, and how much of each"""
    t = BVHTree.FromPolygons([Vector(x) for x in base], [list(map(int, q)) for q in T]); r, c, w = [], [], []
    for i, p in enumerate(v):
        h = t.find_nearest(Vector(p)); a, b, d = base[T[h[2]]]; q = np.array(h[0]); e0, e1, e2 = b - a, d - a, q - a; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; k = d00 * d11 - d01 * d01 + 1e-18; y = (d11 * d20 - d01 * d21) / k; z = (d00 * d21 - d01 * d20) / k
        for j, x in zip(T[h[2]], (1 - y - z, y, z)): r.append(i); c.append(int(j)); w.append(x)
    return sp.coo_matrix((w, (r, c)), shape=(len(v), len(base))).tocsr()
class Head:
    def __init__(s, B, who, hide, add, scalp, mother, lens):
        B.v = B.v + shut(B)
        if who == 'dell': B.v = B.v + clear(B, eyes(B))
        """add: the sheet-metal of the other script. scalp: P -> how much of it is under hair. lens: colours and habits of this face"""
        s.B, s.who, s.P_ = B, who, who[0] + '_'; H = s.H = B.J['head']; bf, bt = BF[BG['body']], BFT[BG['body']]; ok = np.array([not all(x in hide for x in q) for q in bf]); bf, bt = bf[ok], bt[ok]
        uv2, hit = paint.where(BT); P = B.v - H; lost = ~hit[bt].all(1); mouth = lost & (P[bf][..., 2].mean(1) > -.075); uv2 = np.vstack([warp(uv2), [.87, .90]]); bt[mouth] = len(uv2) - 1; lost &= ~mouth; isH = B.v[bf][..., 2].max(1) < 1.1
        add('hands', B.v, bf[isH & ~lost], uv2, bt[isH & ~lost], (BONES, B.W), s.P_ + 'skin'); k = ~isH & ~lost; bf, bt, mouth = bf[k], bt[k], mouth[k]
        pick = front(P)[bf].min(1) > 0; S, F, T, FT = fine(bf, bt, pick, len(BV), len(uv2)); s.S = S; v = S @ B.v; uv = T @ uv2; W = np.asarray(S @ B.W); W /= np.maximum(W.sum(1, keepdims=True), 1e-9); TR = np.array([a for a, b in tris(F, FT)])
        # shapes: on the coarse head first
        hp = eyes(B); X = shapes(B); X |= lids(P, X, hp, None, np.array([a for a, b in tris(bf, bt)])); s.eye = hp; s.X = {n: S @ d for n, d in X.items()}; s.v, s.F, s.FT, s.uv, s.TR, s.W = v, F, FT, uv, TR, W; s.J = S @ jawW()
        used = np.unique(TR); s.used = used; n0 = normals(v, TR); s.N = {n: normals(v + d, TR) - n0 for n, d in s.X.items()}; s.n0 = n0; s.parts = {}; s.keep = {}
        # colour under the paint: dark roots under her hair; the inside of a mouth gets darker further in
        q = v - H; col = scalp(q); inn = np.zeros(len(BV), bool); inn[bf[mouth].ravel()] = True; inm = np.asarray(S @ inn.astype(float)); dp = np.clip((q[:, 1] + .094) / .035, 0, 1) * inm; col = col * (1 + .9 * inm[:, None]) * (1 - .45 * dp[:, None]); s.inm = inm
        BW = np.c_[W, s.J]; ih = BONES.index('head'); BW[:, ih] = np.maximum(BW[:, ih] - s.J, 0); BW[:, :-1] *= ((1 - s.J) / np.maximum(BW[:, :-1].sum(1), 1e-9))[:, None]
        s.add = add; s.obs = s.mesh('skin', v, F, uv, FT, (BONES + ['jaw'], BW), s.P_ + 'skin', col); s.parts['skin'] = (len(v), s.X, s.N)
        q0 = B.v - H; s.corner = np.abs(q0[[7186, 7203]]).mean(0) * [1, 1, 0] + [0, 0, q0[7186, 2]]; zc = q0[7186, 2]; z0 = q0[520, 2]; xc = s.corner[0]; s.seam = lambda x: z0 + (zc - z0) * np.clip(np.abs(x) / xc, 0, 1.2) ** 2
        s.brows = lens or {}; s.balls(); s.lashes(); s.bite()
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
    def balls(s):
        """round eyes. u,v: how far from the middle of the pupil, in eyeballs"""
        V, F, U, W, N = [], [], [], [], []; R, Q = 15, 28; b = 0; s.R = s.eye['r']
        for k, S in enumerate('LR'):
            c = s.H + s.eye[S]; th = np.linspace(0, 1, R) ** 1.05 * 1.75; ph = np.linspace(0, 2 * np.pi, Q, endpoint=False); d = np.array([[math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a)] for t in th for a in ph]); bulge = 1 + .035 * np.repeat(np.clip(1 - (np.sin(th) / .50) ** 2, 0, 1), Q) * (np.repeat(th, Q) < 1); V.append(c + d * s.R * bulge[:, None]); N.append(d); U.append(np.c_[d[:, 0] * .5 + .5, d[:, 2] * .5 + .5]); w = np.zeros((R * Q, 2)); w[:, k] = 1; W.append(w)
            F += [(b + i * Q + j, b + i * Q + (j + 1) % Q, b + (i + 1) * Q + (j + 1) % Q, b + (i + 1) * Q + j) for i in range(R - 1) for j in range(Q)]; b += R * Q
        V, U, W, N = map(np.concatenate, (V, U, W, N)); F = [f[::-1] for f in F]; s.keep['eyes'] = (V, F, '#cfcac4', {}, None); s.mesh('eyes', V, F, U, F, (['eyeL', 'eyeR'], W), s.P_ + 'eye', np.ones(3), N)
    def rooted(s, v, fv, M, root=None, top=None):
        """a lash goes where its root goes, all of it, and swings down and forward as the lid shuts"""
        if root is None:
            from scipy.sparse.csgraph import connected_components; e = np.concatenate([fv[:, [i, (i + 1) % 4]] for i in range(4)]); l = connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(len(v),) * 2), False)[1]; root = np.arange(len(v)); top = np.zeros(len(v))
            for c in range(l.max() + 1):
                i = np.nonzero(l == c)[0]; S = 'L' if v[i, 0].mean() > s.H[0] else 'R'; mv = np.linalg.norm(M[i] @ s.X['low' + S], axis=1); b = np.linalg.norm(v[i] - (s.H + s.eye[S]), axis=1)
                for j in i: d = np.abs(v[i, 0] - v[j, 0]); root[j] = i[np.argmin(d / .0012 + b / .0012)]
        M = M[root]; X = {n: M @ d for n, d in s.X.items() if n[:-1] in ('blink', 'mid', 'wide', 'low', 'slit', 'cheek', 'browDown', 'sneer')}; o = v - v[root]; front = np.clip(np.linalg.norm(o, axis=1) / .0012, 0, 1) * top
        def turn(a): a = a * front; c, n = np.cos(a), np.sin(a); return np.c_[o[:, 0], o[:, 1] * c - o[:, 2] * n, o[:, 1] * n + o[:, 2] * c]
        for S in 'LR': k = ((v[:, 0] > s.H[0]) == (S == 'L'))[:, None]; f = turn(1.15); X['blink' + S] = X['blink' + S] + (f - o) * k; X['mid' + S] = X['mid' + S] + (turn(.575) - (f + o) / 2) * k
        return M, X
    def lashes(s):
        """lashes of her own on the upper lid: a dark root all along its edge, and strands that sweep out and up. the lower ones are the open head's"""
        from face import opening; L = s.brows.get('lash', {}); full, reach_ = L.get('full', 1.), L.get('long', 1.)
        v, W, _, _ = s.B.wear(D + 'eyelashes/eyelashes01/eyelashes01.mhclo'); fv, uv, fu = BD.npz(D + 'eyelashes/eyelashes01/eyelashes01.npz'); from scipy.sparse.csgraph import connected_components; e = np.concatenate([fv[:, [i, (i + 1) % 4]] for i in range(4)]); l = connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(len(v),) * 2), False)[1]; low = np.array([v[l == c, 2].mean() < (s.H + s.eye['L'])[2] for c in range(l.max() + 1)])[l]; k = low[fv].all(1) & (uv[fu][..., 0].min(1) > .505); fv, fu = fv[k], fu[k]; used, inv = np.unique(fv, return_inverse=True); fv = inv.reshape(fv.shape); v = v[used]; M = stick(v, s.v, s.TR); M, X = s.rooted(v, fv, M)
        V, U, F, root, b0 = [v], [uv], [list(dict.fromkeys(map(int, f))) for f in fv], [], len(v); FT = [[int(t[list(f).index(i)]) for i in g] for f, t, g in zip(fv, fu, F)]; bu = len(uv); N, rows = 34, ((0, -.05, -.02), (.22, .0, .02), (.50, .10, .05), (.76, .30, .10), (.92, .58, .16)); tv, tr, fl_ = [], [], []
        for S, k in (('L', 1), ('R', -1)):
            c = s.eye[S]; P = s.v - s.H; near = np.linalg.norm(P[s.TR].mean(1) - c, axis=1) < .034; st = .0002; m = opening(P, s.TR[near], c, s.eye['r'], st); t = BVHTree.FromPolygons([Vector(p) for p in P], [list(map(int, q)) for q in s.TR[near]]); cols = np.nonzero(m.any(0))[0]; xs = np.linspace(cols.min() + 1, cols.max() - 1, N); zz = np.array([np.nonzero(m[:, int(round(x))])[0].max() * st - .016 if m[:, int(round(x))].any() else np.nan for x in xs]); ok = np.isfinite(zz); zz = np.interp(xs, xs[ok], zz[ok])
            for _ in range(5): zz[1:-1] = (zz[:-2] + 2 * zz[1:-1] + zz[2:]) / 4
            x_ = xs * st - .022; R_ = []
            for x, z in zip(x_, zz):
                h = None
                for up in (.0003, .0006, .0010, .0016, .0024):
                    h = t.ray_cast(Vector((c[0] + x, c[1] - .06, c[2] + z + up)), Vector((0, 1, 0)), .08)[0]
                    if h is not None and h[1] < c[1] - .001: break
                R_.append(np.array(h) if h is not None else np.array([c[0] + x, np.nan, c[2] + z]))
            R_ = np.array(R_); ok = np.isfinite(R_[:, 1]); R_[:, 1] = np.interp(x_, x_[ok], R_[ok, 1]); 
            for _ in range(3): R_[1:-1] = (R_[:-2] + 2 * R_[1:-1] + R_[2:]) / 4
            g = (x_ - x_[0]) / (x_[-1] - x_[0]); g = g if k > 0 else 1 - g; f = R_ - c; f[:, 2] *= .35; f /= np.linalg.norm(f, axis=1, keepdims=True); f[:, 0] += k * np.interp(g, (0, .35, 1), (-.22, .0, .55)); f /= np.linalg.norm(f, axis=1, keepdims=True); ln = reach_ * np.interp(g, (0, .12, .45, .82, 1), (.0024, .0040, .0060, .0076, .0058))
            o0 = b0 + sum(len(a) for a in tv)
            for a, up, sd in rows: tv.append(s.H + R_ + f * (ln * a)[:, None] + np.c_[0 * g, 0 * g, ln * up]); tr.append(o0 + np.arange(N))
            for r in range(len(rows)): U.append(np.c_[.010 + .470 * g, np.full(N, 1 - (.480 - .455 * r / (len(rows) - 1)))])
            for r in range(len(rows) - 1):
                for i in range(N - 1): q = [o0 + r * N + i, o0 + r * N + i + 1, o0 + (r + 1) * N + i + 1, o0 + (r + 1) * N + i]; F.append(q); FT.append([bu + a - b0 for a in q])
            li = ((-.00035, .0001), (.0004, .00045), (.0012, .0004), (.0021, .0002)); o0 = b0 + sum(len(a) for a in tv); th = np.interp(g, (0, .15, .6, 1), (.35, .8, 1.05, 1.25)) * L.get('liner', 1.); out_ = (R_ - c) / np.linalg.norm(R_ - c, axis=1, keepdims=True)
            for up, of in li: tv.append(s.H + R_ + out_ * of + np.c_[0 * g, 0 * g, up * th]); tr.append(o0 + np.arange(N))
            for r in range(len(li)): U.append(np.c_[.010 + .470 * g, np.full(N, 1 - (.980 - .40 * r / (len(li) - 1)))])
            for r in range(len(li) - 1):
                for i in range(N - 1): q = [o0 + r * N + i, o0 + r * N + i + 1, o0 + (r + 1) * N + i + 1, o0 + (r + 1) * N + i]; F.append(q); FT.append([bu + a - b0 for a in q])
            fl_.append((o0 - b0, len(li) * N))
        nv = np.vstack(tv); v = np.vstack([v, nv]); uv = np.vstack(U); root = np.concatenate(tr) - b0; M2 = stick(nv, s.v, s.TR); tp = np.ones(len(nv)); [tp.__setitem__(slice(a, a + n), .25) for a, n in fl_]; M2, X2 = s.rooted(nv, None, M2, root, tp); X = {n: np.vstack([X[n], X2[n]]) for n in X}
        T = np.array([a for a, b in tris(F, F)]); n0 = normals(v, T); s.keep['lash'] = (v, F, '#1c1310', X, None); s.mesh('lash', v, F, uv, FT, (['head'], np.ones((len(v), 1))), s.P_ + 'lash', np.ones(3)); s.parts['lash'] = (len(v), X, {n: normals(v + d, T) - n0 for n, d in X.items()}); s.lashpaint(full)
    def lashpaint(s, full):
        """the strands themselves, drawn one by one. the lower ones stay as they were"""
        from PIL import ImageDraw; im = Image.open(HERE + '/src/lash.webp').convert('RGBA'); W, H = im.size; k = 4; r = np.random.default_rng(7); A = Image.new('L', (W // 2 * k, H // 2 * k), 0); d = ImageDraw.Draw(A); w, h = W // 2 * k, H // 2 * k; bot = h * .96; tall = h * .91; x0, x1 = .02 * w, .96 * w
        for i in range(int(150 * full)):                                       # they stand in small groups, thick at the root, gone at the tip
            g = (i + r.uniform(-.4, .4)) / (150 * full); g = np.clip(g, .004, .996); cl_ = np.sin(g * 95) * .0045; a = r.uniform(.60, 1.) * (1 if i % 3 else .66); sw = np.interp(g, (0, .4, 1), (-.02, .012, .05)) + r.normal(0, .006); wd = r.uniform(3.0, 4.8) * k; p = [(x0 + (x1 - x0) * (g + cl_ * t * 2.2 + sw * t ** 1.5), bot - tall * a * t) for t in np.linspace(0, 1, 14)]
            for j in range(13): t = j / 13; q = wd * (1 - t) ** .75 + .25 * k; d.line([p[j], p[j + 1]], fill=int(255 * (1 - .25 * t)), width=max(1, int(round(q))))
        al = np.asarray(A.resize((W // 2, H // 2), Image.LANCZOS)).astype(float) / 255; y = (np.arange(H // 2) + .5) / (H // 2); g = (np.arange(W // 2) + .5) / (W // 2); band = sm(.80, .88, y)[:, None] * np.interp(g, (.02, .10, .5, .9, .96), (0, .75, 1, 1, .0))[None]; al = np.maximum(al, band * .97); out = np.asarray(im).copy(); out[:, :W // 2] = 0; out[:H // 2, W // 2:] = np.where(np.zeros((H // 2, W - W // 2, 1), bool), 0, out[:H // 2, W // 2:]); out[:H // 2, :W // 2, 3] = np.clip(al * 255, 0, 255); lb = np.zeros((H - H // 2, W // 2)); y2 = (np.arange(H - H // 2) + .5) / (H - H // 2); lb[:] = (sm(.14, .62, y2)[:, None] ** 1.3) * np.interp(g, (.02, .12, .5, .92, .965), (0, .7, 1, 1, .0))[None]; out[H // 2:, :W // 2, 3] = np.clip(lb * 242, 0, 255); out[:, :W // 2, :3] = 20; Image.fromarray(out).save(TX + s.P_ + 'lash.webp', quality=92, alpha_quality=95, method=6)
    def bite(s):
        """teeth, upper and lower, and a tongue"""
        v, W, _, _ = s.B.wear(D + 'teeth/teeth_base/teeth_base.mhclo'); fv, uv, fu = BD.npz(D + 'teeth/teeth_base/teeth_base.npz'); tx = np.asarray(Image.open(D + 'teeth/materials/teeth.png').convert('RGB')).astype(float) / 255; hh, ww = tx.shape[:2]; tc = np.zeros((len(v), 3)); tn = np.zeros(len(v))
        for a, b in zip(fv, fu): c = tx[np.clip(((1 - uv[b, 1]) * hh).astype(int), 0, hh - 1), np.clip((uv[b, 0] * ww).astype(int), 0, ww - 1)]; np.add.at(tc, a, c); np.add.at(tn, a, 1)
        tc /= np.maximum(tn, 1)[:, None]; tc = (tc / np.percentile(tc.mean(1), 95)).clip(0, 1); low = teethlow(v, fv); q = v - s.H; q0 = q.copy(); dp = np.clip((q[:, 1] - q[:, 1].min()) / .034, 0, 1); gum = np.clip((tc[:, 0] - tc[:, 1]) * 5 - .35, 0, 1)[:, None]; tc = (tc ** 1.5 * h_('#efe4d2') * (1 - gum) + h_('#8d4038') * gum * (.55 + .6 * tc.mean(1, keepdims=True))) * (1 - .86 * dp ** .8)[:, None]
        keep = (q[:, 1] < .030 + q[:, 1].min() + .018)[fv].all(1); F = [list(dict.fromkeys(map(int, f))) for f in fv[keep]]; UV = np.array([[.87, .8685]]); # her gums and the roof of her mouth are one piece: what is above the bite stays with her head
        fr = np.abs(q[:, 0]) < .006; pt = teethpart(fv, len(v)); big = pt == np.bincount(pt).argmax(); low = ((pt >= 1) & (pt <= 16)).astype(float); up_ = (low < .5) & ~big; yf = q[up_, 1].min(); edge = q[up_ & fr & (q[:, 1] < yf + .008), 2].min(); yb = q[up_, 1].max(); back = q[up_ & (q[:, 1] > yb - .010), 2].min(); plane = np.interp(q[:, 1], (yf + .006, yb - .005), (edge + .0012, back + .0008)); low = np.where(big, (q[:, 2] < plane).astype(float), low)
        # where they belong: the upper ones show a little under the lip, the lower ones close behind them, and they are as wide as she smiles
        z0, y0 = lipline(s.B); lf = q[(low > .5) & ~big & fr]; ltop, lfr = lf[lf[:, 1] < lf[:, 1].min() + .008, 2].max(), lf[:, 1].min(); du, dl = np.array([0, y0 + .0126 - yf, z0 - .0016 - edge]), np.array([0, y0 + .0152 - lfr, z0 + .0002 - ltop]); print('bite: lips meet at', z0.round(4), y0.round(4), 'upper moved', (du * 1000).round(1), 'lower', (dl * 1000).round(1)); wd = 1.10 - .10 * sm(yf + .030, yf + .004, q[:, 1]); s.dl = dl; v = s.H + np.c_[q[:, 0] * wd, q[:, 1:]] + np.where(low[:, None] > .5, dl, du); s.keep['teeth'] = (v, F, '#e9e0cf', {}, low); s.mesh('teeth', v, F, UV, [[0] * len(f) for f in F], (['head', 'jaw'], np.c_[1 - low, low]), s.P_ + 'teeth', tc)
        v, W, _, _ = s.B.wear(D + 'tongue/tongue01/tongue01.mhclo'); fv, uv, fu = BD.npz(D + 'tongue/tongue01/tongue01.npz'); q = v - s.H; F = [list(dict.fromkeys(map(int, f))) for f in fv]; T = np.array([a for a, b in tris(F, F)]); t = sm(-.040, q[:, 1].min(), q[:, 1]); X = {'tUp': np.c_[0 * t, -.0012 * t, .0085 * t ** 1.4], 'tOut': np.c_[-q[:, 0] * .25 * t, -.0115 * t, .0032 * t], 'tBack': np.c_[0 * t, .004 * t, .0075 * np.exp(-((q[:, 1] + .048) / .014) ** 2)]}; n0 = normals(v, T); mid = np.exp(-(q[:, 0] / .0022) ** 2); q = v - s.H; tz = q[:, 2].min(); v = s.H + np.c_[q[:, 0] * .94, q[:, 1] + .0050, tz + (q[:, 2] - tz) * .80 - .0042]
        s.keep['tongue'] = (v, F, '#a8574f', X, np.ones(len(v))); s.mesh('tongue', v, F, np.array([[.87, .8685]]), [[0] * len(f) for f in F], (['jaw'], np.ones((len(v), 1))), s.P_ + 'teeth', h_('#8f443f') * (1 - .75 * np.clip((q[:, 1] - q[:, 1].min()) / .045, 0, 1) - .10 * mid)[:, None]); s.parts['tongue'] = (len(v), X, {n: normals(v + d, T) - n0 for n, d in X.items()})
    def save(s):
        """who.face: how long the notes are, the notes (json), then for every shape: which corners, how far (2 thousandths of a mm), and how their light turns"""
        g3 = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]; blob = bytearray(); info = {'q': 2e-6, 'parts': {}, 'eye': {S: np.round(g3((s.H + s.eye[S])[None])[0], 5).tolist() for S in 'LR'}, 'r': round(float(s.R), 5)}
        for p, (n, X, N) in s.parts.items():
            e = info['parts'][p] = {'n': int(n), 's': {}}
            for k, d in X.items():
                d, m = g3(d), g3(N[k]); i = np.nonzero((np.abs(d).max(1) > 1.2e-5) | (np.abs(m).max(1) > .02))[0]; e['s'][k] = [len(blob), len(i)]; blob += i.astype('<u2').tobytes() + np.clip(np.round(d[i] / 2e-6), -32767, 32767).astype('<i2').tobytes() + np.clip(np.round(m[i] * 63), -127, 127).astype('i1').tobytes()
                if len(blob) % 2: blob += b'\0'
        j = json.dumps(info, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(GA + s.who + '.face', 'wb').write(np.uint32(len(j)).tobytes() + j + bytes(blob)); print('face', round((4 + len(j) + len(blob)) / 1000), 'KB,', len(s.X), 'shapes')
def eyes(B):
    """where her eyeballs are, from her head's joint, and how big"""
    v, _, _, _ = B.wear(D + 'eyes/high-poly/high-poly.mhclo'); q = v - B.J['head']; o = {}
    for S, k in (('L', 1), ('R', -1)): p = q[q[:, 0] * k > 0]; lo, hi = p.min(0), p.max(0); r = (hi[0] - lo[0] + hi[2] - lo[2]) / 4; o[S] = np.array([(lo[0] + hi[0]) / 2, lo[1] + r, (lo[2] + hi[2]) / 2]); o['r'] = r
    return o
