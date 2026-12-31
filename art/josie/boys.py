"""Zach, sixteen, and Dell, who was sixteen once -> game/assets/<who>.glb and their paint in game/assets/tex.  WHO=zach python3 boys.py [look]"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']; WHO = os.environ['WHO']; Z = WHO == 'zach'; os.environ['WHO'] = 'none'
from sculpt import *; from body import *; import body as BD, paint, hair_boys as HB; from paint import spec, h_, bleed, nmap, sm; from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils.bvhtree import BVHTree; from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp
TX = os.path.abspath(HERE + '/../../game/assets/tex') + '/'; P_ = WHO[0] + '_'
def male(y, c, o, fat, thin, mus='averagemuscle'):
    d = {}
    for a, k in (('young', y), ('child', c), ('old', o)):
        if k:
            d[f'macrodetails/caucasian-male-{a}'] = k; av = 1 - fat - thin
            for n, w in (('averageweight', av), ('maxweight', fat), ('minweight', thin)):
                if w: d[f'macrodetails/universal-male-{a}-{mus}-{n}'] = k * w
    return d
BD.SHAPE.clear(); BD.FACE.clear()
if Z: BD.SHAPE.update(male(.58, .42, 0, 0, .72)); BD.SHAPE.update({'torso/torso-scale-horiz-decr': .55, 'measure/measure-shoulder-dist-decr': .5, 'armslegs/l-upperarm-shoulder-muscle-decr': .5, 'armslegs/r-upperarm-shoulder-muscle-decr': .5}); BD.FACE.update({"head/head-oval": .35, "head/head-fat-decr": .5, "eyes/%s-eye-scale-incr": .42, "eyes/%s-eye-corner2-up": .1, "nose/nose-scale-horiz-decr": .22, "nose/nose-point-up": .12, "nose/nose-scale-vert-decr": .10, "mouth/mouth-angles-up": .35, "mouth/mouth-scale-horiz-incr": .28, "mouth/mouth-lowerlip-volume-decr": .2, "ears/%s-ear-scale-incr": .10, "chin/chin-width-decr": .3, "chin/chin-jaw-drop-decr": .15, "neck/neck-scale-horiz-decr": .45, "cheek/%s-cheek-bones-incr": .3, "eyebrows/eyebrows-trans-up": .15})
else: BD.SHAPE.update(male(.22, 0, .78, .42, 0)); BD.FACE.update({"nose/nose-scale-horiz-incr": .25, "nose/nose-volume-incr": .25, "ears/%s-ear-scale-incr": .35, "eyes/%s-eye-corner2-down": .3, "mouth/mouth-angles-up": .12, "eyebrows/eyebrows-angle-up": .25, "head/head-fat-incr": .15})
BD.FACE = {k: w for k, w in BD.FACE.items() if all('targets/' + (k % s if '%s' in k else k) + '.index' in TZ.files for s in 'lr') or print('no such shape', k)}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new('w'); B = Body(1.75 if Z else 1.74); H = B.J['head']; t_ = lambda n: target('expression/units/caucasian/' + n)
import head as HDM, skin2, faces
armt = bpy.data.armatures.new('rig'); AR = bpy.data.objects.new('rig', armt); bpy.context.collection.objects.link(AR); OB = []; bi = BONES.index; CL = D + 'clothes/'
def add(n, v, faces, uv, fuv, W, mat, col=None, keys=None, normals=None):
    faces = np.asarray(faces); used, inv = np.unique(faces, return_inverse=True); f = inv.reshape(faces.shape); v = v[used]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], [list(dict.fromkeys(map(int, q))) for q in f]); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); uv = np.asarray(uv, float)
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[np.concatenate([[a for i, a in enumerate(t) if q[i] not in q[:i].tolist()] for q, t in zip(f, np.asarray(fuv))])].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes = True; me.materials.append(m)
    c = np.ones((len(used), 3)) if col is None else np.broadcast_to(np.asarray(col, float), (len(inv.ravel()) and int(faces.max()) + 1 if np.ndim(col) == 1 else len(col), 3))[used]; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if not b.inputs['Base Color'].links: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    for k, bn in enumerate(W[0]):
        w = W[1][used, k]; i = np.nonzero(w > .02)[0]
        if len(i): g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(w[x]), 'REPLACE') for x in i]
    if keys:
        o.shape_key_add(name='Basis')
        for kn, d in keys.items(): s = o.shape_key_add(name=kn); s.data.foreach_set('co', (v + d[used]).astype(np.float32).ravel()); s.value = 0
    if normals is not None: me.normals_split_custom_set_from_vertices(normals[used].tolist())
    o.parent = AR; md = o.modifiers.new('a', 'ARMATURE'); md.object = AR; OB.append(o); print(f'{n:8} {len(v)} corners, {sum(len(p.vertices) - 2 for p in me.polygons)} tris'); return o
def link(o): o.parent = AR; md = o.modifiers.new('a', 'ARMATURE'); md.object = AR; OB.append(o)
add.link = link
def vn(v, f): n = np.zeros_like(v); q = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); [np.add.at(n, f[:, i], q) for i in range(4)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def edges(f): return np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)])
def isles(f, n): e = edges(f); return connected_components(sp.coo_matrix((np.ones(len(e)), e.T), shape=(n,) * 2), False)[1]
def soft(v, f, m, k):
    e = edges(f); a = sp.coo_matrix((np.ones(len(e) * 2), np.r_[e, e[:, ::-1]].T), shape=(len(v),) * 2).tocsr(); d = np.maximum(np.asarray(a.sum(1)).ravel(), 1)
    for _ in range(k): v = v + ((a @ v) / d[:, None] - v) * m[:, None] * .5
    return v
def wear(n): v, W, dele, _ = B.wear(CL + n + '/' + n + '.mhclo'); f, u, fu = npz(CL + n + '/' + n + '.npz'); return v, W, f, u, fu, set(dele)
def pick(v, W, f, u, fu, ok): f, fu = f[ok], fu[ok]; k, inv = np.unique(f, return_inverse=True); return v[k], W[k], inv.reshape(f.shape), u, fu
ARM = [bi(x) for x in ARMS]; LEG = [bi(n) for n in BONES if n.startswith(('thigh', 'shin', 'foot', 'toe'))]; TOR = [bi(x) for x in TRUNK]
def place(v, f, uv, fu, n, at):
    """what lies where: for every dot of a picture, the place on him it will be stuck to (and whatever else is known at the corners)"""
    O_ = np.zeros((n, n, at.shape[1])); hit = np.zeros((n, n), bool)
    for q, t in zip(f, fu):
        for tri in ((0, 1, 2), (0, 2, 3)):
            i = [q[k] for k in tri]; p = uv[[t[k] for k in tri]] * [n, -n] + [0, n]; x0, y0 = np.floor(p.min(0)).astype(int) - 1; x1, y1 = np.ceil(p.max(0)).astype(int) + 2; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, n), min(y1, n); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
            X, Y_ = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); b = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y_ - p[0, 1])) / d; c = ((p[1, 0] - p[0, 0]) * (Y_ - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; m = (b > -.08) & (c > -.08) & (b + c < 1.08); w = np.stack([1 - b - c, b, c], -1); O_[y0:y1, x0:x1][m] = w[m] @ at[i]; hit[y0:y1, x0:x1] |= m
    return O_, hit
def save(c, n, hit=None, q=90): c = np.clip(c, 0, 1); (bleed(c, hit) if hit is not None else Image.fromarray((c * 255).astype(np.uint8))).save(TX + P_ + n + '.webp', quality=q, method=6)
def sheet_of(parts, n):
    """several garments on one picture, side by side: gives each its own column"""
    k = len(parts); return [(np.c_[(np.clip(u[:, 0], .001, .999) + i) / k, u[:, 1]]) for i, u in enumerate(parts)]
hide = set(); smo = sm
def hang(v, W, f, tz, flare, drop, puff, hem=.006, lo=1.05):
    """falls from the shoulders, not in at the waist"""
    n = vn(v, f); v = v + n * puff; bd = W[:, TOR + LEG].sum(1); z = v[:, 2].copy(); bw = bd * (1 - smo(tz - .06, tz + .08, z)); c_ = np.array([0, -.022]); rel = v[:, :2] - c_; an = np.arctan2(rel[:, 0], -rel[:, 1]); R = np.linalg.norm(rel, axis=1); ring = (np.abs(z - tz) < .04) & (bd > .9); oa = np.argsort(an[ring]); A_, Rr = an[ring][oa], R[ring][oa]; tg = np.interp(an, np.r_[A_ - TAU, A_, A_ + TAU], np.r_[Rr, Rr, Rr]) * (1 + flare * (1 - smo(.85, tz, z))); R2 = np.maximum(R, tg * .97 - .006); v[:, :2] = c_ + rel * (1 + (R2 / R - 1) * np.clip(bw, 0, 1))[:, None]; v[:, 2] = np.where(z < lo, z - (lo - z) * drop * bd, z); a_ = np.arctan2(v[:, 0], -v[:, 1]); wob = np.sin(a_ * 6 + .8) * .6 + np.sin(a_ * 10 + z * 9) * .4; rad = np.c_[v[:, 0], v[:, 1] + .02, 0 * z]; rad /= np.linalg.norm(rad, axis=1, keepdims=True); return v + rad * (np.maximum(wob, -.4) * hem * (1 - smo(tz - .35, tz, z)) * bd)[:, None]
def off(v, f, under, want, m):
    """it lies on what is under it, never in it"""
    T = BVHTree.FromPolygons([Vector(x) for x in under[0]], [list(map(int, q)) for q in under[1]]); un = vn(*under)
    for i in np.nonzero(m)[0]:
        h = T.find_nearest(Vector(v[i]), .035)
        if h[0] is None: continue
        c, hn = np.array(h[0]), np.array(h[1]); hn = hn * np.sign(hn @ un[under[1][h[2]]].mean(0)); d = (v[i] - c) @ hn
        w = want[i] if np.ndim(want) else want
        if d < w: v[i] += hn * (w - d)
    return v
def up2(v, W, f, u, fu):
    """twice as fine, so that it can hang"""
    me = bpy.data.meshes.new('f'); me.from_pydata(v.tolist(), [], f.tolist()); l = me.uv_layers.new(); l.data.foreach_set('uv', u[fu].astype(np.float32).ravel()); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o)
    for q, bn in enumerate(BONES): g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(W[x, q]), 'REPLACE') for x in np.nonzero(W[:, q] > .001)[0]]
    md = o.modifiers.new('s', 'SUBSURF'); md.levels = 1; dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); cv = np.array([x.co for x in m2.vertices]); cf = np.array([list(p.vertices) for p in m2.polygons]); cu = np.array([x.uv for x in m2.uv_layers[0].data]); w = np.zeros((len(cv), len(BONES)))
    for x in m2.vertices:
        for g in x.groups: w[x.index, g.group] = g.weight
    return cv, w / w.sum(1, keepdims=True), cf, cu, np.arange(len(cu)).reshape(-1, 4)
along = lambda v, W, S: np.where(W[:, [bi('farm' + S), bi('ftw' + S), bi('hand' + S)]].sum(1) > .5, np.linalg.norm(B.J['farm' + S] - B.J['uarm' + S]) + np.linalg.norm(v - B.J['farm' + S], axis=1), np.linalg.norm(v - B.J['uarm' + S], axis=1))
fold = lambda n, k: (.86 + .28 * sm(.25, .75, spec(n, 2.0, 3, 26, k)))[..., None]
if Z:
    # cords, a little short. a striped long sleeve. over it a big black tee from the old drive-in
    v, W, f, u, fu, d = wear('male_casualsuit06'); hide |= d; lab = isles(f, len(v)); tt = lab == lab[v[:, 2].argmax()]; low = v[:, 2] < 1.0; jl = (~tt) & (W[:, LEG].sum(1) > -1); jv, jW, jf, ju, jfu = pick(v, W, f, u, fu, ~tt[f[:, 0]]); n = vn(jv, jf); jv = jv + n * (.006 + .012 * smo(.75, .45, jv[:, 2]))[:, None] * [1, 1, .15]; tv, tW, tf, tu, tfu = pick(v, W, f, u, fu, tt[f[:, 0]])
    v, W, f, u, fu, d = wear('male_casualsuit02'); hide |= d; lab = isles(f, len(v)); tt = lab == lab[v[:, 2].argmax()]; a_ = W[:, ARM].sum(1); neck = np.linalg.norm((v - B.J['neck'])[:, :2], axis=1) < .115; ok = tt[f[:, 0]] & ((a_[f].max(1) > .2) | (neck[f].any(1) & (v[f][..., 2].min(1) > B.J['neck'][2] - .13))); lv, lW, lf, lu, lfu = pick(v, W, f, u, fu, ok); ln = vn(lv, lf); lv = lv + ln * (.0015 + .003 * lW[:, ARM].sum(1))[:, None]
    arm_ = tW[:, ARM].sum(1); tv = hang(tv, tW, tf, 1.24, .03, .42, .006)
    for S, k in (('L', 1), ('R', -1)): m = np.clip(tW[:, arm(S, False)].sum(1), 0, 1); ax = B.J['farm' + S] - B.J['uarm' + S]; La = np.linalg.norm(ax); ax /= La; r_ = tv - B.J['uarm' + S]; t = r_ @ ax; rad = r_ - t[:, None] * ax; g = m * smo(.02, .16, t); tv += rad * (.22 * g)[:, None] + ax * (.050 * g)[:, None]        # sleeves for somebody bigger
    WANT = .007 + .017 * smo(1.06, .92, tv[:, 2])
    tv = off(tv, tf, (np.vstack([lv, jv]), np.vstack([lf, jf + len(lv)])), WANT, np.ones(len(tv), bool)); tv = soft(tv, tf, smo(1.36, 1.28, tv[:, 2]) * smo(.45, .2, tW[:, ARM].sum(1)), 7); tv = off(tv, tf, (np.vstack([lv, jv]), np.vstack([lf, jf + len(lv)])), .75 * WANT, np.ones(len(tv), bool))
    lw = tW[:, LEG].sum(1); tW[:, LEG] *= .84; tW[:, bi('hips')] += lw * .16
    def tight(u, fu): k = np.unique(fu); a, b = u[k].min(0) - .004, u[k].max(0) + .004; return (u - a) / (b - a)          # no paint wasted on what nobody wears
    ju, lu, tu = tight(ju, jfu), tight(lu, lfu), tight(tu, tfu); N_ = 1024
    # cords
    w_ = spec(N_, 1.5, 3, 40, 2) - .5; at, hit = place(jv, jf, ju, jfu, N_, np.c_[jv, jv[:, 0] * 0]); x = np.where(at[..., 0] > 0, at[..., 0] - .10, at[..., 0] + .10); an = np.arctan2(x, -at[..., 1]); ri = .5 + .5 * np.sin(np.arctan2(at[..., 0] - np.sign(at[..., 0]) * .09, -(at[..., 1] - .01)) * 58); knee = np.exp(-((at[..., 2] - .50) / .08) ** 2) * (at[..., 1] < 0); c = h_('#7d6a4b') * (.80 + .20 * ri + .30 * w_ + .10 * knee)[..., None] * fold(N_, 31); cords = bleed(np.clip(c, 0, 1), hit)
    # stripes: round the body by height, round the arm by how far down it is
    st = np.c_[lv, along(lv, lW, 'L'), along(lv, lW, 'R'), lW[:, arm('L')].sum(1), lW[:, arm('R')].sum(1)]; at, hit = place(lv, lf, lu, lfu, N_, st); s = np.where(at[..., 5] > .5, at[..., 3], np.where(at[..., 6] > .5, at[..., 4], 1.6 - at[..., 2])); q = (s / .046) % 1; e = .03; k = sm(.0, e, q) * (1 - sm(.46, .46 + e, q)); th = sm(.68, .68 + e, q) * (1 - sm(.76, .76 + e, q)); c = h_('#cfc4a8') * (1 - k[..., None]) + h_('#35493f') * k[..., None]; c = c * (1 - th[..., None]) + h_('#a8502f') * th[..., None]; end = np.maximum(at[..., 3] * (at[..., 5] > .5), at[..., 4] * (at[..., 6] > .5)); cu_ = sm(end.max() - .055, end.max() - .050, end) if end.max() > .3 else 0 * end; c = c * (1 - cu_[..., None]) + h_('#35493f') * .9 * cu_[..., None]; c *= (1 + .22 * (spec(N_, .1, 200, 480, 5) - .5) + .2 * w_)[..., None] * fold(N_, 33); sl = bleed(np.clip(c, 0, 1), hit)
    # the shirt: STARLITE DRIVE-IN, all night, 1982
    pw, ph = 1040, 1200; im = Image.new('RGBA', (pw, ph)); dr = ImageDraw.Draw(im); ft = lambda n_, s: ImageFont.truetype(n_, s); FN = [q for q in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(q)]; RB = HERE + '/../reenie-beanie.ttf'; F_ = lambda s: ft(FN[0], s) if FN else ft(RB, s)
    GR, BN, OR = '#7fae6a', '#e2d9bd', '#c9562c'; dr.ellipse((180, 190, 860, 870), fill=BN); [dr.ellipse((x_, y_, x_ + s_2, y_ + s_2 * .8), fill='#cdc19c') for x_, y_, s_2 in ((290, 300, 110), (620, 260, 80), (700, 420, 90), (260, 560, 70))]
    def limb(P, w0, w1, col): 
        P = np.array(P, float); t = np.linspace(0, 1, 40); q_ = np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)]).T; q_[1:-1] = (q_[:-2] + 2 * q_[1:-1] + q_[2:]) / 4
        for (x_, y_), w in zip(q_, np.linspace(w0, w1, 40)): dr.ellipse((x_ - w, y_ - w, x_ + w, y_ + w), fill=col)
    for col, g in (('#1b1c1b', 13), (GR, 0)):                                   # a hand comes up out of the lake
        dr.polygon([(420 - g, 900), (640 + g, 900), (690 + g, 640), (640, 560 - g), (400, 570 - g), (370 - g, 660)], fill=col)
        for P in ([(400, 640), (330, 560), (290, 470), (330, 400)], [(430, 590), (410, 450), (400, 340), (430, 270)], [(520, 570), (530, 410), (540, 290), (560, 210)], [(610, 590), (650, 460), (680, 350), (670, 270)], [(660, 680), (770, 620), (820, 540), (800, 470)]): limb(P, 42 + g, 27 + g, col)
    for x_, y_, dx in ((330, 400, 16), (430, 270, 12), (560, 210, 6), (670, 270, -8), (800, 470, -14)): dr.polygon([(x_ - 22, y_ + 6), (x_ + 22, y_ + 6), (x_ + dx, y_ - 66)], fill=BN)
    for a, b in (((455, 640), (600, 625)), ((450, 700), (620, 690)), ((455, 760), (625, 755))): dr.line([a, b], fill='#4f7a48', width=9)
    for i in range(5): y_ = 850 + i * 26; dr.line([(x_, y_ + 11 * math.sin(x_ / 34 + i * 1.7)) for x_ in range(170 + i * 22, 880 - i * 22, 8)], fill=['#3d6d73', '#4b8087', '#3d6d73', '#2f565c', '#2f565c'][i], width=20 - i * 2)
    dr.text((pw / 2, 90), 'STARLITE', font=F_(178), fill=OR, anchor='mm'); dr.text((pw / 2, 1015), 'DRIVE-IN', font=F_(120), fill=OR, anchor='mm'); dr.text((pw / 2, 1115), 'MONSTERS ALL NIGHT · 1982', font=F_(56), fill=BN, anchor='mm'); a = np.asarray(im).astype(float) / 255; k = spec(1200, .7, 40, 500, 77)[:ph, :pw]; k2 = spec(1200, 1.4, 4, 40, 78)[:ph, :pw]; al = a[..., 3] * (.30 + .62 * sm(.30, .52, k * .6 + k2 * .5)); PR = np.dstack([a[..., :3], al]); print('print ready', FN[:1])
    n_ = vn(tv, tf); N2 = 2048; at, hit = place(tv, tf, tu, tfu, N2, np.c_[tv, n_, tW[:, ARM].sum(1)]); wv = spec(N2, .1, 260, 900, 1) - .5; w2 = spec(N2, 1.5, 3, 40, 12) - .5; c = np.broadcast_to(h_('#34332f'), (N2, N2, 3)) * (1 + .5 * wv + .35 * w2)[..., None] * fold(N2, 35); zt, zb, hw = 1.362, 1.085, .118; px = ((at[..., 0] + hw) / (2 * hw) * pw); py = (zt - at[..., 2]) / (zt - zb) * ph; m = (at[..., 1] < -.035) & (at[..., 6] < .5) & (px > 1) & (px < pw - 2) & (py > 1) & (py < ph - 2) & hit; s = PR[py[m].astype(int), px[m].astype(int)]; c[m] = c[m] * (1 - s[:, 3:] * .92) + s[:, :3] * .86 * s[:, 3:] * .92 * (.86 + .3 * fold(N2, 35)[m][:, :1] - .2); tee = bleed(np.clip(c, 0, 1), hit)
    im = Image.new('RGB', (3072, 1024)); [im.paste(q_.resize((1024, 1024), Image.LANCZOS), (i * 1024, 0)) for i, q_ in enumerate((cords, sl))]; im = im.crop((0, 0, 2048, 1024)); im.save(TX + 'z_coat.webp', quality=90, method=6); tee.resize((1536, 1536), Image.LANCZOS).save(TX + 'z_tee.webp', quality=88, method=6)
    ff = lambda s_: Image.fromarray((nmap(spec(1024, 2.0, 3, 26, s_) * 13 + spec(1024, 1.6, 20, 90, s_ + 1) * 3.5, .55).clip(0, 1) * 255).astype(np.uint8)); nm = Image.new('RGB', (2048, 1024)); nm.paste(ff(31), (0, 0)); nm.paste(ff(33), (1024, 0)); nm.save(TX + 'z_coat_n.webp', quality=88, method=6); Image.fromarray((nmap(spec(1024, 2.0, 3, 26, 35) * 13 + spec(1024, 1.6, 20, 90, 36) * 3, .55).clip(0, 1) * 255).astype(np.uint8)).save(TX + 'z_tee_n.webp', quality=88, method=6)
    U2 = sheet_of([ju, lu], 0); add('jeans', jv, jf, U2[0], jfu, (BONES, jW), 'z_coat'); add('long', lv, lf, U2[1], lfu, (BONES, lW), 'z_coat'); add('tee', tv, tf, tu, tfu, (BONES, tW), 'z_tee'); cv, cf = tv, tf; OUTER = (np.vstack([tv, lv]), np.vstack([tf, lf + len(tv)]))
else:
    # a checked shirt, brown trousers, and the apron he has worn since the store was his father's
    v, W, f, u, fu, d = wear('male_casualsuit01'); hide |= d; n = vn(v, f); v = v + n * (.003 + .006 * smo(.8, .5, v[:, 2]))[:, None] * [1, 1, .2]; ims = [q for q in os.listdir(CL + 'male_casualsuit01') if 'diffuse' in q]; N2 = 2048; old = np.asarray(Image.open(CL + 'male_casualsuit01/' + ims[0]).convert('RGB').resize((N2, N2), Image.LANCZOS)).astype(float) / 255; g = old.mean(-1)
    at, hit = place(v, f, u, fu, N2, np.c_[v, along(v, W, 'L'), along(v, W, 'R'), W[:, arm('L')].sum(1), W[:, arm('R')].sum(1), W[:, LEG].sum(1)]); big = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))).astype(float) / 255; det = np.clip(1 + (g - big) * 2.2, .55, 1.4)[..., None]; pants = (at[..., 2] < 1.0) & (at[..., 5] < .5) & (at[..., 6] < .5); belt = (at[..., 2] >= .985) & (at[..., 2] < 1.03) & (at[..., 5] < .5) & (at[..., 6] < .5) & (g < .28)
    q3 = np.stack([np.abs(at[..., 0]), at[..., 1], at[..., 2]], -1); ju_, jh = B.J['uarmL'], B.J['handL']; ax = (jh - ju_) / np.linalg.norm(jh - ju_); e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); r_ = q3 - ju_; ROUND = np.arctan2(r_ @ e2, r_ @ e1)
    s = np.where(at[..., 5] > .5, at[..., 3], np.where(at[..., 6] > .5, at[..., 4], at[..., 2])); t = np.where((at[..., 5] > .5) | (at[..., 6] > .5), ROUND * .045, at[..., 0]); L_ = lambda q, p_, w: (np.abs((q / p_) % 1 - .5) < w / p_ / 2).astype(float); c = np.broadcast_to(h_('#c9c4b2'), (N2, N2, 3)).copy(); k = np.clip(L_(s, .024, .0022) + L_(t, .024, .0022), 0, 1)[..., None] * .5; c = c * (1 - k) + h_('#5d6f7c') * k; c = np.where(pants[..., None], h_('#5a4a3a'), c); c = np.where(belt[..., None], h_('#33261c'), c); w_ = spec(N2, 1.5, 3, 40, 2) - .5; c = c * det * (1 + .22 * w_ + .25 * (spec(N2, .1, 260, 900, 1) - .5))[..., None] * fold(N2, 41); bleed(np.clip(c, 0, 1), hit).save(TX + 'd_coat.webp', quality=90, method=6); nq = [q for q in os.listdir(CL + 'male_casualsuit01') if 'normal' in q]; Image.open(CL + 'male_casualsuit01/' + nq[0]).convert('RGB').resize((1024, 1024), Image.LANCZOS).save(TX + 'd_coat_n.webp', quality=88, method=6) if nq else Image.fromarray((nmap(spec(1024, 2, 3, 26, 41) * 13, .55).clip(0, 1) * 255).astype(np.uint8)).save(TX + 'd_coat_n.webp', quality=88, method=6)
    add('coat', v, f, u, fu, (BONES, W), 'd_coat'); cv, cf = v, f; OUTER = (v, f); T = BVHTree.FromPolygons([Vector(x) for x in v], [list(map(int, q)) for q in f]); nu, nz = 19, 34; G_ = np.zeros((nz, nu, 3))
    for i in range(nz):
        z = 1.335 - (1.335 - .60) * i / (nz - 1); hw = np.interp(z, (.60, .98, 1.06, 1.12, 1.335), (.205, .188, .176, .165, .115))
        for j in range(nu):
            a = (j / (nu - 1) - .5) * 2; x = a * hw * (.93 if z < 1.06 else 1); h = T.ray_cast(Vector((x, -.6, max(z, .80))), Vector((0, 1, 0)))
            y = (h[0][1] if h[0] is not None else np.nan); G_[i, j] = (x, y, z)
    for i in range(nz): y = G_[i, :, 1]; ok = ~np.isnan(y); G_[i, :, 1] = np.interp(np.arange(nu), np.nonzero(ok)[0], y[ok]) if ok.any() else G_[i - 1, :, 1]
    y = G_[..., 1].copy()
    for i in range(1, nz): y[i] = np.minimum(y[i], y[i - 1] + (.0035 if i < 18 else .0004))                # it hangs off his stomach
    for _ in range(6): y[:, 1:-1] = np.minimum(y[:, 1:-1], .25 * y[:, :-2] + .5 * y[:, 1:-1] + .25 * y[:, 2:] + .0004); y[1:-1] = np.minimum(y[1:-1] + .0006, .25 * y[:-2] + .5 * y[1:-1] + .25 * y[2:])
    xx = np.linspace(-1, 1, nu); G_[..., 1] = y - .012 - .010 * smo(1.2, 1.05, G_[..., 2]) - .006 * np.sin(xx * 7 + 1) * np.linspace(0, 1, nz)[:, None] ** 2; av = G_.reshape(-1, 3); af = np.array([(i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j + 1, i * nu + j + 1) for i in range(nz - 1) for j in range(nu - 1)]); au = np.array([(j / (nu - 1), 1 - i / (nz - 1)) for i in range(nz) for j in range(nu)]); k = np.array([np.argmin(((v - p) ** 2).sum(1)) for p in av]); aW = W[k].copy(); aW[:, LEG] = 0; aW[:, ARM] = 0; zz = av[:, 2]; lw = .80 * smo(.96, .74, zz); L_w = smo(-.12, .12, av[:, 0]); aW[:, bi('hips')] = smo(1.08, .98, zz) * (1 - lw); aW[:, bi('spine')] = smo(1.2, 1.08, zz) * smo(.98, 1.08, zz); aW[:, bi('chest')] = smo(1.08, 1.2, zz); aW[:, bi('thighL')] = lw * L_w; aW[:, bi('thighR')] = lw * (1 - L_w); aW[:, [bi('neck'), bi('root')]] = 0; aW /= aW.sum(1, keepdims=True)
    m = 1024; c = np.broadcast_to(h_('#3f5344'), (m, m, 3)).copy(); im = Image.fromarray((c * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); dr.rectangle((8, 8, m - 9, m - 9), outline='#2c3a30', width=6); dr.rectangle((210, 560, 815, 860), outline='#2f3f34', width=7); dr.line((512, 560, 512, 860), fill='#2f3f34', width=6); dr.text((512, 190), "Dell's", font=ImageFont.truetype(HERE + '/../reenie-beanie.ttf', 150), fill='#d8cfb4', anchor='mm'); c = np.asarray(im).astype(float) / 255; stn = sm(.62, .8, spec(m, 1.4, 3, 60, 51)); c = c * (1 - .22 * stn[..., None]) + h_('#8a7a5c') * .22 * stn[..., None]; c *= (1 + .3 * (spec(m, .1, 150, 480, 52) - .5) + .3 * (spec(m, 1.5, 3, 40, 53) - .5))[..., None] * fold(m, 54); save(c, 'tee'); Image.fromarray((nmap(spec(m, 2.0, 3, 26, 54) * 13, .55).clip(0, 1) * 255).astype(np.uint8)).save(TX + 'd_tee_n.webp', quality=88, method=6); add('apron', av, af, au, af, (BONES, aW), 'd_tee')
    ab = W[:, ARM].sum(1); T2 = BVHTree.FromPolygons([Vector(x) for x in v], [list(map(int, q)) for q in f if ab[q].max() < .25])
    def string(P, n, w=.011, lift=.006, on=True):
        P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], n); q = np.array([np.interp(t, L, P[:, i]) for i in range(3)]).T
        for _ in range(2): q[1:-1] = (q[:-2] + q[1:-1] + q[2:]) / 3
        if on:
            for i in range(n):                                                  # flat on his shirt, all the way round
                c_ = np.array([0, -.01, q[i][2]]); d_ = q[i] - c_; r_ = np.linalg.norm(d_); d_ /= r_ or 1; h = T2.ray_cast(Vector(c_ + d_ * .5), Vector(-d_)) if q[i][2] < 1.3 else T.find_nearest(Vector(q[i])); hp = np.array(h[0] if h[0] is not None else q[i]); hn = np.array(h[1]) if h[0] is not None else d_; hn = hn * (np.sign(hn @ (hp - c_)) or 1); q[i] = hp + hn * lift
            for _ in range(2): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        a, b, c, d_ = tube(q, np.c_[np.full(n, w), np.full(n, .0025)], 6, h_('#33453a')); k = np.array([np.argmin(((v - p) ** 2).sum(1)) for p in a]); wt = W[k].copy(); wt[:, ARM] = 0; wt[wt.sum(1) < .01, bi('spine')] = 1; wt /= wt.sum(1, keepdims=True); add('string', a, b, np.array([[.05, .05]]), np.zeros_like(b), (BONES, wt), 'd_tee', np.full((len(a), 3), .95))
    ys = [G_[12, 0 if s < 0 else -1] for s in (-1, 1)]; an0 = [np.arctan2(p[0], -(p[1] + .01)) for p in ys]; zt = 1.075
    for s, p in zip((-1, 1), ys):
        an = np.linspace(np.arctan2(abs(p[0]), -(p[1] + .01)), math.pi, 14); string([(s * math.sin(q) * .2, -.01 - math.cos(q) * .2, p[2] + (zt - p[2]) * smo(0, .5, (q - an[0]) / (math.pi - an[0]))) for q in an], 26)
        string([(s * .112, G_[0, -1 if s > 0 else 0, 1], 1.33), (s * .105, .0, 1.50), (s * .07, .07, 1.50), (s * .0, .085, 1.505)], 20)
    h = T2.ray_cast(Vector((0, .5, zt)), Vector((0, -1, 0))); by = (h[0][1] if h[0] is not None else .12) + .010
    for s in (1, -1):                                                           # and a bow, tied by feel
        string([(0, by, zt), (s * .022, by + .008, zt + .016), (s * .050, by + .010, zt + .014), (s * .060, by + .010, zt - .004), (s * .040, by + .008, zt - .012), (0, by + .002, zt)], 14, .007, on=False); string([(0, by + .002, zt), (s * .014, by + .008, zt - .030), (s * (.022 if s > 0 else .030), by + .006, zt - (.105 if s > 0 else .080))], 10, .008, on=False)
SH = 'shoes02' if Z else 'shoes01'; v, W, f, u, fu, d = wear(SH); hide |= d; add('shoes', v, f, u, fu, (BONES, W), P_ + 'shoes'); q = [x for x in os.listdir(CL + SH) if 'diffuse' in x][0]; a = np.asarray(Image.open(CL + SH + '/' + q).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; g = a.mean(-1, keepdims=True); Y_, X_ = np.mgrid[0:1024, 0:1024] / 1024; sole = (Y_ < .28)[..., None]; sock = ((X_ > .76) & (Y_ > .845))[..., None]; save(np.where(sock, h_('#cfc9ba') * g / .72, np.where(sole, h_('#cfc7b2') * (g / .5) ** .6, h_('#2a2a2c') * (g / .45) ** .9 + .01)) if Z else (a.mean(-1, keepdims=True) * .6 + a * .4) * h_('#8a6f5c') * .95, 'shoes', None, 88)
# ---- skin
paint.OUT = TX; T = D + 'skins/textures/'; s = Image.open(T + ('young_lightskinned_male_diffuse.png' if Z else 'old_lightskinned_male_diffuse.png')).convert('RGB'); w0, h0 = s.size; im = Image.new('RGB', paint.AT, '#c99b80')
for (a, b, c, d), (e, f_, g, h) in paint.CUT.values(): p = s.crop((round(a * w0), round(b * h0), round(c * w0), round(d * h0))).resize((round((g - e) * 1536), round((h - f_) * 2048)), Image.LANCZOS); im.paste(p, (round(e * 1536), round(f_ * 2048)))
a = np.asarray(im).astype(float) / 255; a *= (1 + .10 * (spec(2048, .2, 160, 700, 4)[:, :1536] - .5) + .05 * (spec(2048, 1.2, 6, 60, 5)[:, :1536] - .5))[..., None]; l = a.mean(-1, keepdims=True); a = l + (a - l) * (1.02 if Z else .92); a *= [1.0, .985, .965] if Z else [1.03, .99, .955]; a[330:430, 1240:1430] = h_('#e6dccb' if Z else '#cfc0a0'); a[120:290, 1240:1430] = h_('#4a1c1a'); 
P = B.v - H; dark = np.array([.06, .05, .042])
HD = HDM.Head(B, WHO, hide, add, (lambda q: 1 - HB.scalp(q)[:, None] * (q[:, 2:] > -.05) * (1 - dark)) if Z else (lambda q: np.ones((len(q), 3))), None, faces.LENS[WHO]); HD.save(); eye = {S: H + HD.eye[S] for S in 'LR'}; skinT = BVHTree.FromPolygons([Vector(x) for x in B.v], [list(map(int, q)) for q in BF[BG['body']]])
if not os.environ.get('NP'): skin2.paint_face(HD, faces.LENS[WHO])
# ---- hair
fb = np.array(BF[BG['body']]); pv = P[(np.abs(P[:, 0]) < .004) & (P[:, 1] < -.06) & (P[:, 2] < .04) & (P[:, 2] > -.06)]; nose = pv[pv[:, 1].argmin()]; B.moustache = H + np.array([0, nose[1] + .012, nose[2] - .0205]); print('nose', nose.round(3))
v, f, uv, nn, T, dk = HB.build(B, OUTER, WHO); add('hair', v, f, uv, f, (['head', 'neck', 'chest', 'hairL', 'hairR'], T), P_ + 'curls', np.clip(np.c_[dk, dk ** 1.05, dk ** 1.1], 0, 1.2), None, nn)
a = np.asarray(Image.open(HERE + '/../tex/straight_raw.png').convert('RGBA')).astype(float) / 255; al = a[..., 3]; l = np.where(al > .1, a[..., :3].mean(-1), 0); lo, hi = np.percentile(l[al > .5], (4, 97)); t = np.clip((l - lo) / (hi - lo), 0, 1); ramp = ('#17100c', '#33231a', '#5a4030', '#8a6a50') if Z else ('#6b6862', '#a09c94', '#cac6bc', '#efece2'); c = np.stack([np.interp(t, (0, .35, .75, 1), [h_(q)[i] for q in ramp]) for i in range(3)], -1); al = np.clip(al * 1.3, 0, 1); ff_ = np.where((al > .12)[..., None], c, h_(ramp[1])); Image.fromarray((np.dstack([ff_, al]) * 255).clip(0, 255).astype(np.uint8)).save(TX + P_ + 'curls.webp', quality=86, method=6, exact=True)
# ---- glasses: big square ones for him, little round ones low on the nose for the other
RG = 24; EC = {s: eye[s] for s in 'LR'}; q_ = np.linspace(0, TAU, RG + 1)[:-1]; ears = P[(np.abs(P[:, 0]) > .068) & (P[:, 1] > -.02) & (P[:, 1] < .05) & (P[:, 2] > .0)]; et = H + np.array([0, ears[ears[:, 2].argmax()][1] - .006, ears[:, 2].max() - .012]); ex = np.abs(ears[:, 0]).min(); FC = h_('#3a2417') if Z else h_('#8f8258'); th = (.0030, .0024) if Z else (.0012, .0012); hx, hz_ = (.0285, .0225) if Z else (.0205, .0165); pw_ = 3.4 if Z else 2.2; drop = -.004 if Z else -.011; YF = H[1] + nose[1] + (.012 if Z else .008)
def rim(s):
    sg = 1 if s == 'L' else -1; c = np.cos(q_); d = np.sin(q_); x = np.sign(c) * np.abs(c) ** (2 / pw_) * hx; z = np.sign(d) * np.abs(d) ** (2 / pw_) * hz_; x = x * (1 + .05 * np.sign(z) * (np.abs(z) / hz_)); X = EC[s][0] + sg * .0015 + x; return np.c_[X, YF + .55 * (np.abs(X) - .018).clip(0) ** 1.35 * 1.6, EC[s][2] + drop + z]
hd = (['head'], None); addh = lambda n, p, m, uv0: add(n, p[0], p[1], np.array([[.3, .3]]) if uv0 is None else uv0, np.zeros_like(p[1]) if uv0 is None else p[1], (['head'], np.ones((len(p[0]), 1))), m, p[3] if len(p) > 3 else None)
for s, sg in (('L', 1), ('R', -1)):
    R_ = rim(s); Rc = np.vstack([R_, R_[:2]]); addh('frame', tube(Rc, np.tile(th, (len(Rc), 1)), 6, FC, capA=False, capB=False), 'metal', None); cen = R_.mean(0) + [0, -.0012, 0]; lv = np.vstack([R_, cen]); lf = np.array([(i, (i + 1) % RG, RG, RG) for i in range(RG)]); luv = np.c_[(lv[:, 0] - cen[0]) / hx * .5 + .5, (lv[:, 2] - cen[2]) / hz_ * .5 + .5]; add('lens', lv, lf, luv, lf, (['head'], np.ones((len(lv), 1))), 'lens')
    o = R_[np.argmax(R_[:, 0] * sg + .25 * (R_[:, 2] - R_[:, 2].mean()))]; E = np.array([sg * (ex + .004), et[1], et[2] - (0 if Z else .004)]); pts = [o, o + [sg * .004, .008, .001], o * .5 + E * .5 + [sg * .0045, 0, .001], E, E + [-sg * .001, .014, -.010], E + [-sg * .003, .020, -.024]]; addh('frame', tube(np.array(pts), np.array([(.0020, .0030)] * 6 if Z else [(.0011, .0011)] * 6), 6, FC), 'metal', None)
br_ = np.array([rim('R')[np.argmax(rim('R')[:, 0])], [0, YF - .0025, EC['L'][2] + drop + .004], rim('L')[np.argmin(rim('L')[:, 0])]]); addh('frame', tube(np.array([np.interp(np.linspace(0, 1, 7), (0, .5, 1), br_[:, i]) for i in range(3)]).T, np.tile((.0016, .0026) if Z else (.0011, .0011), (7, 1)), 6, FC), 'metal', None)
if Z:                                                                          # a digital watch
    hw = B.J['handR']; fw = B.J['farmR']; ax = (hw - fw) / np.linalg.norm(hw - fw); c = hw - ax * .035; m = lv; q = np.linspace(0, TAU, 15); e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); rr = [np.linalg.norm((np.array(skinT.ray_cast(Vector(c + (e1 * math.cos(a) + e2 * math.sin(a)) * .08), Vector(-(e1 * math.cos(a) + e2 * math.sin(a))))[0] or Vector(c)) - c)) + .0065 for a in q]; ring = np.array([c + (e1 * math.cos(a) + e2 * math.sin(a)) * r_ for a, r_ in zip(q, rr)]); p = tube(ring, np.tile((.009, .0018), (15, 1)), 6, h_('#1c1d20'), ex=ax, capA=False, capB=False); add('watch', p[0], p[1], np.array([[.3, .3]]), np.zeros_like(p[1]), (['farmR'], np.ones((len(p[0]), 1))), 'metal', p[3])
# ---- soft shade where things meet
for o in OB: o.hide_render = o.name.split('.')[0] in ('hair', 'lash', 'eyes', 'lens', 'frame', 'teeth', 'tongue')
for o in OB:
    if o.hide_render: continue
    sk = o.name.split('.')[0] in ('skin', 'hands'); md = o.modifiers[0]; md.show_render = md.show_viewport = False; bake_ao(o, .16 if sk else .28, .62 if sk else .42); md.show_render = md.show_viewport = True
for o in OB: o.hide_render = False
par = {'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck', 'pack': 'chest', 'hairL': 'head', 'hairR': 'head', 'hairB': 'head', 'eyeL': 'head', 'eyeR': 'head'}
par['jaw'] = 'head'
for S in 'LR': par |= {'clav' + S: 'chest', 'sho' + S: 'clav' + S, 'ftw' + S: 'farm' + S, 'uarm' + S: 'clav' + S, 'farm' + S: 'uarm' + S, 'hand' + S: 'farm' + S, 'thigh' + S: 'hips', 'shin' + S: 'thigh' + S, 'foot' + S: 'shin' + S, 'toe' + S: 'foot' + S} | {f'{f}{i}{S}': f'{f}{i - 1}{S}' if i > 1 else 'hand' + S for f in FING for i in (1, 2, 3)}
JO = dict(B.J) | {'jaw': H + HDM.HINGE, 'pack': np.array([0, .10, B.J['uarmL'][2]]), 'hairL': H + [.085, 0, .02], 'hairR': H + [-.085, 0, .02], 'hairB': H + [0, .08, .02], 'eyeL': eye['L'], 'eyeR': eye['R']}; bpy.context.view_layer.objects.active = AR; bpy.ops.object.mode_set(mode='EDIT')
for n, p in JO.items(): b = armt.edit_bones.new(n); b.head = Vector(p); b.tail = Vector(p) + Vector((0, 0, .05)); b.roll = 0
for n, p in par.items(): armt.edit_bones[n].parent = armt.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); print({n: np.round(B.J[n], 3).tolist() for n in ('hips', 'thighL', 'shinL', 'footL', 'uarmL', 'head')}); export_glb([AR], os.path.abspath(HERE + '/../../game/assets/' + WHO + '.glb'), export_morph=False, export_attributes=True, export_skins=True, export_influence_nb=4)
