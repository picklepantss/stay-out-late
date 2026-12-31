"""a whole girl -> game/assets/<who>.glb.  WHO=josie python3 build.py (in this folder)"""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from sculpt import *; from body import *; import body as BD, paint, importlib; WHO = os.environ.get('WHO', 'josie'); P_ = WHO[0] + '_'; hair = importlib.import_module('hair' if WHO == 'josie' else 'hair_' + WHO)
from mathutils.bvhtree import BVHTree
from scipy.interpolate import CubicSpline
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new('w')
B = Body(); H = B.J['head']
import head as HDM, skin2, faces
armt = bpy.data.armatures.new('josie_rig'); A = bpy.data.objects.new('josie_rig', armt); bpy.context.collection.objects.link(A); bpy.context.view_layer.objects.active = A; OB = []
def add(n, v, faces, uv, fuv, W, mat, col=None, keys=None, normals=None):
    """faces may use only some of the corners; the rest are dropped"""
    faces = np.asarray(faces); used, inv = np.unique(faces, return_inverse=True); f = inv.reshape(faces.shape); v = v[used]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], [list(dict.fromkeys(map(int, q))) for q in f]); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[np.concatenate([[a for i, a in enumerate(t) if q[i] not in q[:i].tolist()] for q, t in zip(f, np.asarray(fuv))])].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes = True; me.materials.append(m)
    c = np.ones((len(BV) if col is None else len(col), 3)) if col is None else col; c = np.ones((len(used), 3)) if col is None else c[used]; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
    if 'Bake' not in me.color_attributes: pass
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if not b.inputs['Base Color'].links: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    for k, bn in enumerate(W[0]):
        w = W[1][used, k]; i = np.nonzero(w > .02)[0]
        if len(i): g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(w[x]), 'REPLACE') for x in i]
    if keys:
        o.shape_key_add(name='Basis')
        for kn, d in keys.items(): s = o.shape_key_add(name=kn); s.data.foreach_set('co', (v + d[used]).astype(np.float32).ravel()); s.value = 0
    if normals is not None: me.normals_split_custom_set_from_vertices(normals[used].tolist())
    o.parent = A; md = o.modifiers.new('a', 'ARMATURE'); md.object = A; OB.append(o); print(f'{n:8} {len(v)} corners, {sum(len(p.vertices) - 2 for p in me.polygons)} tris'); return o
def link(o): o.parent = A; md = o.modifiers.new('a', 'ARMATURE'); md.object = A; OB.append(o)
add.link = link
# ---- clothes: an open flannel two sizes too big, a tee, light jeans, old sneakers
hide = set(); CL = D + 'clothes/'; P3, P6 = (CL + f'male_casualsuit0{i}/male_casualsuit0{i}' for i in (3, 6)); bi = BONES.index
def pick(v, f, uv, fu, W, ok):
    """only these faces, and only the corners they use"""
    f, fu = f[ok], fu[ok]; u, inv = np.unique(f, return_inverse=True); return v[u], inv.reshape(f.shape), uv, fu, W[u]
sv, sW, dele, _ = B.wear(P3 + '.mhclo'); sf, su, sfu = npz(P3 + '.npz'); hide |= set(dele); ce = su[sfu].mean(1); up = np.array([sW[q][:, [bi(n) for n in BONES if n.startswith(('thigh', 'shin', 'foot'))]].sum() < .9 for q in sf])
import scipy.sparse as sp; ed = np.concatenate([sf[:, [i, (i + 1) % 4]] for i in range(4)]); lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(ed)), ed.T), shape=(len(sv),) * 2), False)[1] if hasattr(sp, 'csgraph') else None
if lab is None: from scipy.sparse.csgraph import connected_components; lab = connected_components(sp.coo_matrix((np.ones(len(ed)), ed.T), shape=(len(sv),) * 2), False)[1]
top = lab == lab[sv[:, 2].argmax()]; jv, jf, ju, jfu, jW = pick(sv, sf, su, sfu, sW, ~top[sf[:, 0]])
def vn(v, f): n = np.zeros_like(v); q = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); [np.add.at(n, f[:, i], q) for i in range(4)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
n = vn(jv, jf); jv = jv + n * (.004 + .007 * np.clip((.80 - jv[:, 2]) / .15, 0, 1))[:, None] * [1, 1, .2]; add('jeans', jv, jf, ju, jfu, (BONES, jW), P_ + 'coat')
tv, tW, dele, _ = B.wear(P6 + '.mhclo'); tf6, tu, tfu = npz(P6 + '.npz'); hide |= set(dele); legs = [bi(n) for n in BONES if n.startswith(('thigh', 'shin', 'foot'))]; ed = np.concatenate([tf6[:, [i, (i + 1) % 4]] for i in range(4)]); from scipy.sparse.csgraph import connected_components; lab = connected_components(sp.coo_matrix((np.ones(len(ed)), ed.T), shape=(len(tv),) * 2), False)[1]; tt = lab == lab[tv[:, 2].argmax()]; arm_ = tW[:, arm('L', False) + arm('R', False)].sum(1)
tu = np.c_[tu[:, 0], 1 - (1 - tu[:, 1]) / .43]; ev, ef, eu, efu, eW = pick(tv, tf6, tu, tfu, tW, tt[tf6[:, 0]] & (arm_[tf6].max(1) < .30))
q_ = np.sort(np.concatenate([ef[:, [i, (i + 1) % 4]] for i in range(4)]), 1); e1, cn = np.unique(q_, axis=0, return_counts=True); ring = np.unique(e1[cn == 1]); ring = ring[(np.abs(ev[ring, 0]) < .085) & (ev[ring, 2] > 1.30)]; dn = np.sqrt(((ev[:, None] - ev[ring][None]) ** 2).sum(-1)).min(1); print('neck', len(ring)); band = 1 - np.clip((dn - .015) / .003, 0, 1); ev = ev + vn(ev, ef) * (.0022 * band)[:, None]
add('tee', ev, ef, eu, efu, (BONES, eW), P_ + 'tee', (1 - .34 * band)[:, None] * np.ones(3))
# the flannel. cut out, made fine enough to hang, then opened
fv, ff, fu_, ffu, fW = pick(sv, sf, su, sfu, sW, top[sf[:, 0]]); me = bpy.data.meshes.new('f'); me.from_pydata(fv.tolist(), [], ff.tolist()); l = me.uv_layers.new(); l.data.foreach_set('uv', fu_[ffu].astype(np.float32).ravel()); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o)
for q, bn in enumerate(BONES):
    g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(fW[x, q]), 'REPLACE') for x in np.nonzero(fW[:, q] > .001)[0]]
md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1; dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); cv = np.array([x.co for x in m2.vertices]); cf = np.array([list(p.vertices) for p in m2.polygons]); cu = np.array([x.uv for x in m2.uv_layers[0].data]); cfu = np.arange(len(cu)).reshape(-1, 4); cW = np.zeros((len(cv), len(BONES)))
for x in m2.vertices:
    for g in x.groups: cW[x.index, g.group] = g.weight
cW /= cW.sum(1, keepdims=True); body_ = cW[:, [bi(x) for x in TRUNK] + legs].sum(1); vu = np.zeros((len(cv), 2)); vu[cf.ravel()] = cu; side = np.where((vu[:, 0] > .79) & (vu[:, 1] > .43), 1., np.where((vu[:, 0] < .29) & (vu[:, 0] > .105) & (vu[:, 1] < .38), -1., 0.)); s0 = np.sign([cv[(side == q) & (cv[:, 2] < 1.1), 0].mean() for q in (1., -1.)]); side = np.where(side > 0, s0[0], np.where(side < 0, s0[1], 0)); print('panels', (side > 0).sum(), (side < 0).sum())
n = vn(cv, cf); smo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); z = cv[:, 2].copy(); nk = smo(1.36, 1.29, z) if False else 1 - smo(1.30, 1.37, z); cv = cv + n * (.004 + .012 * nk)[:, None]
tz = 1.17; bw = body_ * (1 - smo(1.10, 1.24, z)); c_ = np.array([0, -.022]); rel = cv[:, :2] - c_; ang = np.arctan2(rel[:, 0], -rel[:, 1]); R = np.linalg.norm(rel, axis=1); ring = (np.abs(z - tz) < .035) & (body_ > .9); oa = np.argsort(ang[ring]); A_, Rr = ang[ring][oa], R[ring][oa]; tgt = np.interp(ang, np.r_[A_ - 2 * np.pi, A_, A_ + 2 * np.pi], np.r_[Rr, Rr, Rr]) * (1.0 + .10 * smo(1.1, .8, z)[...] if False else 1.0 + .10 * (1 - smo(.8, 1.1, z))); R2 = np.maximum(R, tgt * .985 - .012); cv[:, :2] = c_ + rel * (1 + (R2 / R - 1) * np.clip(bw, 0, 1))[:, None]        # it falls from her shoulders, not in at the waist
cv[:, 2] = np.where(z < 1.05, z - (1.05 - z) * .34 * body_, z)
op = (.012 + .040 * (1 - smo(1.20, 1.36, z)) + .024 * (1 - smo(.80, 1.20, z))) * np.where(side > 0, 1.08, .94); X0 = .150; m = side != 0; xs = cv[:, 0] * side; k_ = np.clip(1 - xs / X0, 0, 1.1); cv[m, 0] = (side * (xs + op * k_ ** 1.15))[m]
und = np.vstack([ev, jv]); uf = np.vstack([ef, jf + len(ev)]); T0 = BVHTree.FromPolygons([Vector(x) for x in und], [list(map(int, q)) for q in uf]); un = vn(und, uf); 
for i in np.nonzero(body_ > .6)[0]:                                          # and it lies on what is under it, never in it
    h = T0.find_nearest(Vector(cv[i]), .2)
    if h[0] is None: continue
    c, hn = np.array(h[0]), np.array(h[1]); hn = hn * np.sign(hn @ un[uf[h[2]]].mean(0)); dd = (cv[i] - c) @ hn; want = .007 + .006 * nk[i]
    if dd < want: cv[i] += hn * (want - dd)
hem = 1 - smo(.74, .98, cv[:, 2]); a_ = np.arctan2(cv[:, 0], -cv[:, 1]); wob = np.sin(a_ * 7 + 1.3) * .6 + np.sin(a_ * 11 + cv[:, 2] * 9) * .4; rad = np.c_[cv[:, 0], cv[:, 1] + .02, np.zeros(len(cv))]; rad /= np.linalg.norm(rad, axis=1, keepdims=True); cv += rad * (np.maximum(wob, -.3) * .0075 * hem * body_)[:, None]
e_ = np.sort(np.concatenate([cf[:, [i, (i + 1) % 4]] for i in range(4)]), 1); nb = sp.coo_matrix((np.ones(len(e_) * 2), np.r_[e_, e_[:, ::-1]].T), shape=(len(cv),) * 2).tocsr(); dg_ = np.asarray(nb.sum(1)).ravel(); eg, cn = np.unique(e_, axis=0, return_counts=True); rim = np.zeros(len(cv), bool); rim[eg[cn == 1].ravel()] = True; mid_ = ~rim & (body_ > .6) & (z < 1.33)
for _ in range(3): cv[mid_] = .5 * cv[mid_] + .5 * (nb @ cv / dg_[:, None])[mid_]
lw = cW[:, legs].sum(1); cW[:, legs] *= .55; cW[:, bi('hips')] += lw * .45; add('coat', cv, cf, cu, cfu, (BONES, cW), P_ + 'coat')
sv, sW, dele, _ = B.wear(CL + 'shoes02/shoes02.mhclo'); sf, su, sfu = npz(CL + 'shoes02/shoes02.npz'); hide |= set(dele); print('soles at', sv[:, 2].min().round(3)); add('shoes', sv, sf, su, sfu, (BONES, sW), P_ + 'shoes')
# ---- skin
uv2, hit = paint.where(BT); bf, bt = BF[BG['body']], BFT[BG['body']]; e = np.zeros(len(B.v), bool)      # ears lie flat under all that hair
for y0_, y1_ in ((500, 668), (1392, 1535)): px, py = uv2[:, 0] * 1536, (1 - uv2[:, 1]) * 2048; in_ = hit & (px > 556) & (px < 748) & (py > y0_) & (py < y1_); q = np.zeros(len(B.v), bool); q[bf[in_[bt]]] = True; ax = np.abs(B.v[q, 0]); x_ = np.percentile(ax, 12); B.v[q, 0] = np.sign(B.v[q, 0]) * np.minimum(ax, x_ - .0015 + (ax - x_) * .03); e |= q; print('ear', q.sum(), x_.round(3), ax.max().round(3))
dark = np.array([.09, .11, .10] if WHO == 'josie' else [.20, .24, .21])
HD = HDM.Head(B, WHO, hide, add, lambda q: 1 - hair.scalp(q)[:, None] * (q[:, 2:] > -.08) * (1 - dark), None, faces.LENS[WHO]); HD.save(); eye = {S: H + HD.eye[S] for S in 'LR'}
if not os.environ.get('NP'): skin2.paint_face(HD, faces.LENS[WHO])
# ---- hair
torso = cW[:, [BONES.index(n) for n in TRUNK]].sum(1); tf = cf[torso[cf].min(1) > .5]
v, f, uv, nn, T, dk = hair.build(B, (cv, cf))
if WHO == 'josie': f = np.asarray(f); hl = connected_components(sp.coo_matrix((np.ones(f.shape[0] * (f.shape[1] - 1)), (np.repeat(f[:, 0], f.shape[1] - 1), f[:, 1:].ravel())), shape=(len(v),) * 2), False)[1]; thr = (np.abs(v[:, 0]) < .056) & (v[:, 1] < .012) & (v[:, 2] < 1.385); bad = np.isin(hl, np.unique(hl[thr])); print('strands over her throat', len(np.unique(hl[thr])), 'of', hl.max() + 1)
if WHO == 'josie': f = f[~bad[f[:, 0]]]; u_, iv = np.unique(f, return_inverse=True); f = iv.reshape(f.shape); v, uv, nn, T, dk = (np.asarray(x)[u_] for x in (v, uv, nn, T, dk))
q = v - H; k = np.clip((.03 - q[:, 2]) / .20, 0, 1) * .85 * np.clip((T if np.ndim(T) == 1 else T[:, 0]) * 3, 0, 1); a = np.arctan2(q[:, 0], q[:, 1]); b = np.exp(-(a / .8) ** 2); lf = (a > 0) * (1 - b); rt = (a <= 0) * (1 - b)
HW = (['head', 'hairB', 'hairL', 'hairR'], np.c_[1 - k, k * b, k * lf, k * rt]) if WHO == 'josie' else (['head', 'neck', 'chest', 'hairL', 'hairR'], T)
add('hair', v, f, uv, f, HW, P_ + 'curls', np.clip(np.c_[dk, dk ** 1.06, dk ** 1.12], 0, 1.2), None, nn)
back, sh = .10, B.J['uarmL'][2]
if WHO == 'josie':                                                            # her backpack: olive canvas, worn leather
    tree = BVHTree.FromPolygons([Vector(x) for x in cv], [list(map(int, q)) for q in tf])
    OLV, LEA, INK, BRS = hexc('#6d6448'), hexc('#5e3c25'), hexc('#2a241e'), hexc('#a8884e'); zc = B.J['chest'][2] + .012; back = max(tree.ray_cast(Vector((x, .6, zc + z)), Vector((0, -1, 0)))[0][1] for x in (-.08, 0, .08) for z in (-.12, 0, .12)); print('back', round(back, 3), 'at', round(zc, 3), {n: np.round(p, 3).tolist() for n, p in B.J.items() if n in ('chest', 'neck', 'uarmL', 'head')})
    c0 = np.array([0, back + .062, zc]); G = Puppet('pack'); bg = Clay(); bg.add(rbox(c0, (.128, .064, .168), .045), OLV); bg.add(ell(c0 + [0, .026, -.02], (.122, .062, .145)), OLV, .03); bg.tint(rbox(c0 + [0, 0, -.142], (.3, .3, .046)), LEA, .004); bg.add(rbox(c0 + [0, .070, -.058], (.092, .030, .074), .024), OLV * .92, .008); bg.add(rbox(c0 + [0, .036, .118], (.120, .066, .056), .03), OLV * .96, .004)
    for x in (-.05, .05): bg.add(rbox(c0 + [x, .102, .055], (.011, .008, .052), .004), LEA, .003)
    v, f, c = bg.mesh(c0 - [.17, .11, .21], c0 + [.17, .15, .21], .0085, 3000); G.add((v, f, uv_box(v, f, 6), c), 'canvas', 'pack')
    for x in (-.05, .05): y = tree and max(p[1] for p in v if abs(p[0] - c0[0] - x) < .012 and abs(p[2] - c0[2] - .018) < .012); G.add(tube([[x + a_, y + .003, c0[2] + .016 + b_] for a_, b_ in ((-.012, -.009), (.012, -.009), (.012, .009), (-.012, .009), (-.012, -.009))], [.0022] * 5, 5, BRS), 'metal', 'pack')
    G.add(tube([c0 + p for p in ([-.022, -.01, .160], [-.019, -.006, .180], [0, -.004, .186], [.019, -.006, .180], [.022, -.01, .160])], [(.007, .003)] * 5, 6, LEA, ex=(0, 1, 0)), 'canvas', 'pack')
    sh = B.J['uarmL'][2]
    for s in (1, -1):
        gd = [(.060, back - .004, zc + .145), (.072, back - .03, sh + .055), (.086, .035, sh + .10), (.094, -.02, sh + .10), (.100, -.09, sh + .03), (.103, -.16, sh - .06), (.112, -.17, sh - .14), (.150, -.12, sh - .215), (.185, -.02, sh - .27), (.165, .08, sh - .31), (.115, back + .01, zc - .125)]
        pts = []
        for p in gd: h = tree.find_nearest(Vector((s * p[0], p[1], p[2]))); pts.append(np.array(h[0]) + np.array(h[1]) * .006 * (1 if (np.array(h[1]) @ (np.array([s * p[0], p[1], p[2]]) - np.array(h[0]))) > 0 else -1))
        pts[0] = np.array([s * .060, back + .012, zc + .15]); pts[-1] = np.array([s * .112, back + .02, zc - .13]); t = np.linspace(0, 1, 44); pts = CubicSpline(np.linspace(0, 1, len(pts)), pts)(t); ups = []
        for i, p in enumerate(pts):
            h = tree.find_nearest(Vector(p)); o = np.array(h[0]); n = np.array(h[1]); n = n * np.sign(n @ (p - [0, .0, p[2] - .06]) or 1); d = (p - o) @ n; pts[i] = p + n * max(0, .0055 - d) if 2 < i < 41 else p; ups.append(n)
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4; ups = np.array(ups); ups[1:-1] = ups[:-2] + 2 * ups[1:-1] + ups[2:]; w = np.where(t < .60, .0150, .0095); G.add(tube(pts, np.c_[w, np.where(t < .60, .0060, .0028)], 8, np.array([OLV * .9 if q < .60 else LEA for q in t]), (6, 6), ex=np.cross(ups, np.gradient(pts, axis=0))), 'canvas', 'STRAP')
    for v, f, u, c, m, w, *_ in G.parts:
        if 'STRAP' in w: ii = np.array([np.argmin(((cv - p) ** 2).sum(1) + 9 * (torso < .5)) for p in v]); WW = (BONES, cW[ii])
        else: WW = (['pack'], np.ones((len(v), 1)))
        u = np.asarray(u, float); add(m, v, f, u.reshape(-1, 2), np.arange(len(u) * u.shape[1]).reshape(u.shape[:2]), WW, m, np.asarray(c))
# ---- soft shade where things meet
for o in OB:
    n = o.name.split('.')[0]
    if n in ('hair', 'lash', 'eyes', 'teeth', 'tongue'): o.hide_render = True
for o in OB:
    n = o.name.split('.')[0]
    if o.hide_render: continue
    md = o.modifiers[0]; md.show_render = md.show_viewport = False; bake_ao(o, .16 if n in ('skin', 'hands') else .28, .62 if n in ('skin', 'hands') else .42); md.show_render = md.show_viewport = True
for o in OB: o.hide_render = False
# ---- bones
BN = {n: (B.J[n], None) for n in BONES}; par = {'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck', 'pack': 'chest', 'hairL': 'head', 'hairR': 'head', 'hairB': 'head', 'eyeL': 'head', 'eyeR': 'head'}
par['jaw'] = 'head'
for S in 'LR': par |= {'clav' + S: 'chest', 'sho' + S: 'clav' + S, 'ftw' + S: 'farm' + S, 'uarm' + S: 'clav' + S, 'farm' + S: 'uarm' + S, 'hand' + S: 'farm' + S, 'thigh' + S: 'hips', 'shin' + S: 'thigh' + S, 'foot' + S: 'shin' + S, 'toe' + S: 'foot' + S} | {f'{f}{i}{S}': f'{f}{i - 1}{S}' if i > 1 else 'hand' + S for f in FING for i in (1, 2, 3)}
JO = dict(B.J) | {'jaw': H + HDM.HINGE, 'pack': np.array([0, back, sh]), 'hairL': H + [.085, 0, .02], 'hairR': H + [-.085, 0, .02], 'hairB': H + [0, .08, .02], 'eyeL': eye['L'], 'eyeR': eye['R']}
bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT')
for n, p in JO.items(): b = armt.edit_bones.new(n); b.head = Vector(p); b.tail = Vector(p) + Vector((0, 0, .05)); b.roll = 0
for n, p in par.items(): armt.edit_bones[n].parent = armt.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/' + WHO + '.glb')); export_glb([A], out, export_morph=False, export_attributes=True, export_skins=True, export_influence_nb=4)
