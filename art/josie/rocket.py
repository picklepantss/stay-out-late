"""rocket.py <folder with the avatars>  : heads sculpted by people who can, from Microsoft Rocketbox (MIT) -> src/<who>_head.npz and their pictures.
get them with: git clone --filter=blob:none https://github.com/microsoft/Microsoft-Rocketbox ; the folder is Assets/Avatars in there"""
import sys, os, numpy as np, bpy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import brush
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.abspath(HERE + '/../../game/assets/tex') + '/'
CAST = {'josie': 'Adults/Female_Party_01', 'tess': 'Adults/Female_Adult_01', 'zach': 'Adults/Male_Adult_01', 'dell': 'Adults/Male_Adult_03'}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def ramp(l, stops): c = np.array([hx(s[1]) for s in stops]); return np.stack([np.interp(l, [s[0] for s in stops], c[:, k]) for k in range(3)], -1)
# ---- the shapes: what the game calls a muscle, and which of the artist's shapes it is made of. LR: one for each side
SIDE = {'browOut': [('BrowOuterUp', 1)], 'browDown': [('BrowDown', 1)], 'blink': [('EyeBlink', 1)], 'wide': [('EyeWide', 1)], 'slit': [('EyeSquint', 1)], 'cheek': [('CheekSquint', .8)], 'smile': [('*LipCornerPuller', 1.25)], 'grin': [('MouthUpperUp', .95), ('MouthLowerDown', .55)], 'dimple': [('MouthDimple', 1)], 'frown': [('MouthFrown', 1)], 'stretch': [('MouthStretch', 1)], 'upper': [('MouthUpperUp', 1)], 'sneer': [('NoseSneer', 1)]}
BOTH = {'jaw': [('JawOpen', .86)], 'laugh': [('MouthUpperUpLeft', .5), ('MouthUpperUpRight', .5), ('MouthLowerDownLeft', .4), ('MouthLowerDownRight', .4)], 'pucker': [('MouthPucker', 1)], 'funnel': [('MouthFunnel', 1)], 'pout': [('MouthShrugLower', 1)], 'part': [('LipsPart', 1)], 'press': [('MouthPressLeft', 1), ('MouthPressRight', 1)], 'roll': [('PP', 1)], 'fv': [('FF', 1)], 'lower': [('MouthLowerDownLeft', 1), ('MouthLowerDownRight', 1)], 'shrug': [('ChinRaiser', 1)], 'shift': [('MouthLeft', 1)], 'puff': [('CheekPuff', 1)], 'flare': [('NosetrilInflated', 1)]}
TONGUE = {'tUp': 'nn', 'tOut': 'TH', 'tBack': 'KK'}
GAIN = {'josie': {'smile': 1.12}, 'tess': {'smile': 1.15}, 'zach': {'smile': 1.5, 'browIn': .85}, 'dell': {'smile': 1.35}}
def short(n): return '_'.join(n.split('_')[2:]) if n[:2] in ('AK', 'AU', 'HB') else '_'.join(n.split('_')[3:]) if n[:2] == 'AA' else n
def islands(T, L, uv, mi):
    key = {}; par = list(range(len(T)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in range(len(T)):
        for c in range(3):
            k = (T[t, c], round(uv[L[t, c], 0], 4), round(uv[L[t, c], 1], 4), mi[t])
            if k in key: par[fd(t)] = fd(key[k])
            else: key[k] = t
    return np.unique([fd(t) for t in range(len(T))], return_inverse=True)[1]
def head(who, path):
    n = path.split('/')[1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{AV}/{path}/Export/{n}_facial.fbx'); o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; a = [a for a in bpy.data.objects if a.type == 'ARMATURE'][0]; m = o.data; M = np.array(o.matrix_world); go = lambda c: c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    uv = np.empty(len(m.loops) * 2); m.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2); T = np.array([p.vertices[:] for p in m.polygons]); L = np.array([list(p.loop_indices) for p in m.polygons]); mi = np.array([p.material_index for p in m.polygons]); X = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', X); X = go(X)
    J = lambda b: np.array(a.matrix_world @ a.data.bones['Bip01 ' + b].head_local); H = J('Head'); D = {}
    for k in m.shape_keys.key_blocks[1:]: c = np.empty(len(X) * 3); k.data.foreach_get('co', c); D.setdefault(short(k.name), go(c) - X)
    # whose bones hold what
    W = np.zeros((len(X), 7)); gi = {g.index: g.name.replace('Bip01 ', '') for g in o.vertex_groups}; to = lambda s: 1 if s == 'Neck' else 2 if s.startswith('Spine') or s == 'Pelvis' else 3 if s == 'L Clavicle' else 4 if s == 'R Clavicle' else 5 if s.startswith('L ') else 6 if s.startswith('R ') else 0
    for v in m.vertices:
        for g in v.groups: W[v.index, to(gi[g.group])] += g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); ix = islands(T, L, uv, mi); kind = np.full(len(T), -1)
    # what is what: 0 skin, 1 eyes, 2 mouth, 3 lashes, 4 hair in one piece, 5 loose locks
    for i in range(ix.max() + 1):
        f = np.nonzero(ix == i)[0]; mt = m.materials[mi[f[0]]].name; u = uv[L[f]].reshape(-1, 2); q = X[T[f]].reshape(-1, 3) - H; c0, c1 = u.min(0), u.max(0)
        if 'body' in mt: continue
        if 'head' in mt: k = 1 if c0[0] > .19 and c1[0] < .33 and c1[1] < .15 and len(f) == 126 else 2 if c1[0] < .2 and c1[1] < .38 and 0 < q[:, 2].min() and q[:, 2].max() < .05 and np.abs(q[:, 0]).max() < .05 else 0 if len(f) > 1200 else 4
        else: k = 3 if np.ptp(q, 0).max() < .045 else 5
        if who == 'josie' and k == 4 and len(f) < 46 and q[:, 2].max() < .07 and c1[0] < .23: k = -1             # her earrings
        kind[f] = k
    ok = kind >= 0; T, L, kind = T[ok], L[ok], kind[ok]; us, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); X = X[us] - H; W = W[us]; D = {k: v[us] for k, v in D.items()}; mouth = np.zeros(len(X), bool); mouth[T[kind == 2]] = True; S = {}
    l = ss(-.010, .010, X[:, 0])[:, None]; side = {'L': l, 'R': 1 - l}
    for k, a_ in SIDE.items():
        for s, nm in (('L', 'Left'), ('R', 'Right')): S[k + s] = sum(D[b.replace('*', s + '_') if b[0] == '*' else b + nm] * w for b, w in a_)
    for s in 'LR': S['browIn' + s] = D['BrowInnerUp'] * side[s]
    for k, a_ in BOTH.items(): S[k] = sum(D[b] * w for b, w in a_)
    tg = mouth & (X[:, 1] > X[mouth, 1].min() + .004) & (np.abs(X[:, 0]) < .022)
    for k, b in TONGUE.items(): S[k] = (D[b] - D['JawOpen'] * float((D[b][mouth] * D['JawOpen'][mouth]).sum() / (D['JawOpen'][mouth] ** 2).sum())) * tg[:, None]
    eye = {s: J(s + 'Eye') - H for s in 'LR'}; r = {}
    for s, k in (('L', 1), ('R', -1)):
        q = X[np.unique(T[kind == 1])]; q = q[q[:, 0] * k > 0]; A = np.c_[2 * q, np.ones(len(q))]; c = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; r[s] = np.sqrt(c[3] + c[:3] @ c[:3]); print(who, 'eye', s, 'joint', eye[s].round(4), 'round about', c[:3].round(4), 'r', r[s].round(4)); eye[s] = c[:3]
        # a lid goes over the ball, not through it; and the lower one has a life of its own
        b = S['blink' + s]; h = X + b * .5 - c[:3]; d = np.linalg.norm(h, axis=1); mv = np.linalg.norm(b, axis=1) > .0004; mv[np.unique(T[(kind == 1) | (kind == 2)])] = False; S['mid' + s] = np.where(mv[:, None], h / d[:, None] * np.maximum(0, r[s] + .0007 - d)[:, None], 0); S['low' + s] = S['slit' + s] * ss(c[2] + .001, c[2] - .003, X[:, 2])[:, None]
    for k in S: S[k] = S[k] * GAIN.get(who, {}).get(k.rstrip('LR'), 1)
    np.savez_compressed(f'{HERE}/src/{who}_head.npz', X=X.astype('f4'), T=T.astype('i4'), UV=uv[L].astype('f4'), kind=kind.astype('i1'), W=W.astype('f4'), eyeL=eye['L'], eyeR=eye['R'], r=(r['L'] + r['R']) / 2, names=list(S), S=np.array([S[k] for k in S], 'f4'))
    print(who, len(X), 'corners', len(T), 'tris', np.bincount(kind), 'neck joint', (J('Neck') - H).round(3), os.path.getsize(f'{HERE}/src/{who}_head.npz') // 1000, 'KB')
# ---- their pictures
AUB = [(0, '#080504'), (.25, '#1c110c'), (.5, '#3d261b'), (.75, '#6b4a36'), (1, '#a98566')]
BLOND = [(0, '#2a1d12'), (.25, '#5b4329'), (.5, '#917048'), (.75, '#bd9a66'), (1, '#e0c592')]
def pictures(who, path):
    d = f'{AV}/{path}/Textures/'; g = lambda k: [d + f for f in os.listdir(d) if f.endswith(k + '.tga')][0]; h = np.asarray(Image.open(g('head_color')).convert('RGB')) / 255.; n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; lum = lambda c: c @ [.3, .59, .11]; op = np.asarray(Image.open(g('opacity_color')).convert('RGBA')) / 255. if any('opacity_color' in f for f in os.listdir(d)) else None
    if who == 'josie':         # fair hair goes auburn, wherever on the sheet it is
        dye = lambda c: ramp(np.clip((lum(c) - .26) / .64, 0, 1) ** 1.25, AUB); q = np.hypot((x - .5) / .205, (y - .375) / .243); k = ss(.97, 1.10, q) * ss(.34, .27, y); d_ = dye(h); d_ = d_ + (ramp(np.clip((lum(h) - .10) / .60, 0, 1) ** .75, AUB) - d_) * (ss(.97, 1.10, q) * ss(1.55, 1.25, q) * ss(.34, .27, y) * ss(.42, .26, lum(h)) * .8)[..., None]; z = np.load(f'{HERE}/src/josie_head.npz'); from PIL import ImageDraw; im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im); [dr.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t in z['UV'][z['kind'] == 4]]; from PIL import ImageFilter; k = np.maximum(k, np.asarray(im.filter(ImageFilter.MaxFilter(9))) / 255.); h = h * (1 - k[..., None]) + d_ * k[..., None]
        nk = (y > .575) & (y < .80) & (x > 0) & (x < 1); w_ = np.zeros((n, n)); ch = np.interp(x[0], (0, .13, .28, .36, .43, .49, .56, .64, .75, .87, 1), (.598, .601, .625, .650, .688, .715, .690, .655, .622, .604, .597)); w_ = ss(.016, .007, np.abs(y - ch)) + ss(1.25, .95, np.hypot((x - .492) / .034, (y - .750) / .042)); w_ = (np.clip(w_, 0, 1) * (y > .56))[..., None]     # and her necklace
        from scipy.ndimage import gaussian_filter as gf; keep = 1 - np.clip(w_ * 1.6, 0, 1); sig = .012 * n; fill = np.dstack([gf(h[..., c] * keep[..., 0], sig) for c in range(3)]) / np.maximum(gf(keep[..., 0], sig), 1e-4)[..., None]; h = h * (1 - w_) + fill * w_; lash = ((y > .92) & (x > .36) & (x < .58)) | ((y > .32) & (y < .52) & (x > .94)); op = op.copy(); op[..., :3] = np.where(lash[..., None], op[..., :3] * .5, dye(op[..., :3]))
    if who == 'tess':          # her ponytail is redder than the rest of her
        lash = ((y > .92) & (x > .36) & (x < .58)) | ((y > .32) & (y < .52) & (x > .94)); op = op.copy(); l = lum(op[..., :3]); sat = np.ptp(op[..., :3], -1); lo, hi = np.percentile(l[(op[..., 3] > .5) & (sat > .12)], (3, 97)); op[..., :3] = np.where(lash[..., None], op[..., :3], ramp(np.clip((l - lo) / (hi - lo), 0, 1), BLOND) * .75 + op[..., :3] * .25)
    if who in brush.LOOK:      # and then the whole of it is painted over
        from PIL import ImageDraw; z = np.load(f'{HERE}/src/{who}_head.npz'); im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im); [dr.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t in z['UV'][z['kind'] == 4]]; lash = ((y > .92) & (x > .36) & (x < .58)) | ((y > .32) & (y < .52) & (x > .94))
        w, s, kn = brush.wisps(z, brush.FIT, n) if who == 'josie' else np.zeros((3, n, n)); h = brush.sheet(who, h, np.asarray(im) > 0, np.maximum(w, ss(1.10, 1.16, np.hypot((x - .5) / .205, (y - .375) / .243)) * ss(.30, .24, y)) if who == 'josie' else w, s, kn); op = brush.strands(who, op, lash)
    # hair runs on a little past the edge of its pieces, or the skin next to them shines through every seam
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt as edt, binary_erosion, binary_dilation; z = np.load(f'{HERE}/src/{who}_head.npz'); m = [Image.new('L', (n, n)) for _ in range(2)]; [ImageDraw.Draw(m[int(q != 4)]).polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t, q in zip(z['UV'], z['kind']) if q in (0, 1, 2, 4)]; hr, ot = [np.asarray(i) > 0 for i in m]; hr = hr & ~ot
    if hr.any(): e = binary_erosion(hr, iterations=2); d_e, i_e = edt(~e, return_indices=True); go = (d_e > 0) & (d_e < 30) & ~binary_dilation(ot, iterations=3); h = np.where(go[..., None], h[i_e[0], i_e[1]], h)
    if brush.LOOK.get(who, {}).get('young'): h = brush.bleed(h, hr | ot)
    P = who[0] + '_'; sv = lambda a, nm, **k: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(TX + P + nm + '.webp', **(dict(quality=88, method=6, exact=True) | k)); sv(h, 'face'); nm = np.asarray(Image.open(g('head_normal')).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float); yg = brush.LOOK.get(who, {}).get('young')
    if yg: c = np.asarray(Image.open([f'{AV}/Children/{yg}/Textures/' + f for f in os.listdir(f'{AV}/Children/{yg}/Textures') if f.endswith('head_normal.tga')][0]).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float); im = Image.new('L', (1024, 1024)); dr = ImageDraw.Draw(im); [dr.polygon([(u * 1024, (1 - v) * 1024) for u, v in t], fill=255) for t in z['UV'][z['kind'] == 0]]; k = (np.asarray(im) > 0).astype(float); k = k * np.asarray(Image.fromarray((np.clip(brush.LAST[who], 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.; nm = brush.bleed(brush.relief(nm, c, k), np.asarray(Image.fromarray(hr | ot).resize((1024, 1024), Image.NEAREST)))      # no folds in it
    Image.fromarray(nm.astype(np.uint8)).save(TX + P + 'face_n.webp', quality=90, method=6)
    import era, hair
    if op is not None:
        sv(hair.under(op, brush.RIBBON[who], *era.LOCK[who]) if who in era.LOCK else op, 'strand', **(hair.SAVE if who in era.LOCK else {}))
        if who == 'zach': im = Image.open(TX + P + 'strand.webp'); im.resize((1024, 1024), Image.LANCZOS).save(TX + P + 'strand.webp', quality=90, method=6, exact=True)
    print(who, [(f, os.path.getsize(TX + P + f + '.webp') // 1000) for f in ('face', 'face_n', 'strand') if os.path.exists(TX + P + f + '.webp')])
if __name__ == '__main__':
    AV = sys.argv[1]
    for w in sys.argv[2:] or CAST: head(w, CAST[w]); pictures(w, CAST[w])
