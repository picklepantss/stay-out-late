"""the skin of a face, painted on the head itself: every dot of the sheet knows where on the face it is. -> tex/<w>_skin.webp, and <w>_rel.webp (its relief:
a: pores, lips, brows. r: lines of a raised brow. g: of a frown. b: of a smile)"""
from head import *
import time
def noise3(q, f, seed, n=64):
    """soft noise in space"""
    from scipy.ndimage import map_coordinates; r = np.random.default_rng(seed); return map_coordinates(r.normal(size=(n, n, n)), [(q[:, i] * f + 17.3 * (i + 1)) % n for i in range(3)], order=1, mode='grid-wrap')
class Face:
    def __init__(s, HD):
        t0 = time.time(); s.HD = HD; W, H = AT; s.at, s.hit = raster(HD.uv, tris(HD.F, HD.FT), np.c_[HD.v - HD.H, HD.n0, HD.inm], W, H); s.q = s.at[..., :3]; Y, X = np.mgrid[0:H, 0:W] + .5; s.ox, s.oy = unwarp(X, Y); s.face = s.hit & (s.q[..., 1] < -.02) & (np.abs(s.q[..., 0]) < .080) & (s.q[..., 2] > -.09) & (s.at[..., 6] < .05); print('rastered', round(time.time() - t0, 1), 's'); s.idx = np.argwhere(s.face); s.qf = s.q[s.face]; s.tree = cKDTree(s.qf)
        e = HD.eye; s.de = np.minimum(*[np.linalg.norm(s.qf - e[S], axis=1) - e['r'] for S in 'LR'])
    def mask(s, k): o = np.zeros(s.face.shape); o[s.face] = k; return o
    def stroke(s, ink, P, w, a):
        """a hair, drawn along points in space"""
        P = np.asarray(P); n = max(2, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .00010)); t = np.linspace(0, len(P) - 1, n); Q = np.stack([np.interp(t, np.arange(len(P)), P[:, i]) for i in range(3)], 1); d, i = s.tree.query(Q); f = np.linspace(0, 1, n); al = a * np.minimum(1, f * 6 + .35) * (1 - f ** 2.2 * .75)
        for (y, x), k, z in zip(s.idx[i], al, d):
            if z < .0025: ink[y, x] = max(ink[y, x], k); ink[y, x - 1] = max(ink[y, x - 1], k * w); ink[y - 1, x] = max(ink[y - 1, x], k * w)
def slit(HD, x, ax, z):
    """how far a spot is from where the eye shows, seen from the front"""
    from face import opening; from scipy.ndimage import distance_transform_edt as edt, map_coordinates as mc; e = HD.eye; P = HD.v - HD.H; T = HD.TR; out = np.full(len(x), .05)
    for S, k in (('L', 1), ('R', -1)): c = e[S]; m = opening(P, T[np.linalg.norm(P[T].mean(1) - c, axis=1) < .034], c, e['r'], .0004); d = edt(~m) * .0004; i = x * k > 0; out[i] = np.minimum(out[i], mc(d, [(z[i] - c[2] + .016) / .0004, (x[i] - c[0] + .022) / .0004], order=1, mode='nearest'))
    return out
def lipmask(o):
    """the red of the lips, by where it is on the open sheets"""
    z = np.asarray(Image.open(HERE + '/src/z_skin.webp').convert('RGB')).astype(float) / 255; d = z[..., 0] - z[..., 1] * 1.0; Y, X = np.mgrid[0:2048, 0:1536]; reg = (np.abs(X - 832) < 66) & (np.abs(Y - 1026) < 92); base = np.median(d[930:980, 700:760]); m = sm(.10, .19, d - base) * reg; from scipy.ndimage import gaussian_filter as gf, binary_fill_holes as fill; m = np.maximum(gf(m, 1.2), fill(m > .5) * 1.); return sample(gf(m, 1.4)[..., None], o.ox, o.oy)[..., 0]
def paint_face(HD, L):
    """L: brow (colour, thick, dense, long, lift, arch), lip, lipmix, freckles, blush, tone, age, beard"""
    o = Face(HD); w = HD.P_; src = np.asarray(Image.open(HERE + f'/src/{w}skin.webp').convert('RGB')).astype(float) / 255; from scipy.ndimage import gaussian_filter as gf; W, H = AT; a = sample(src, o.ox, o.oy); q = o.qf; x, y, z = q.T; ax = np.abs(x); e = HD.eye; F = o.face; r = np.random.default_rng(L.get('seed', 5)); lip = lipmask(o); lf = lip[F]; old = L.get('age', 0)
    G = lambda cx, cz, rx, rz, p=1.: np.exp(-(((ax - cx) / rx) ** 2 + ((z - cz) / rz) ** 2) ** p); ez = e['L'][2]; ex = e['L'][0]; c = a[F]; lum = c.mean(1, keepdims=True)
    if L.get('bald'):                                             # nothing grows up there any more. it catches the light, and the sun has been at it
        Q = o.q[o.hit]; t = np.clip(sm(.070, .092, Q[:, 2] + .25 * np.clip(-Q[:, 1] - .06, 0, .06)) , 0, 1); sk = np.median(c[(ax < .03) & (z > .055) & (z < .075)], 0); m3 = noise3(Q, 60, 21) * .5 + noise3(Q, 190, 22) * .35 + noise3(Q, 620, 23) * .25; col = sk * (1.02 + .055 * m3[:, None] * [.8, 1.1, 1.2]); sp_ = np.clip(noise3(Q, 150, 24) - 1.15, 0, .5)[:, None] * .8; col = col * (1 - sp_) + col * [.80, .66, .55] * sp_; A_ = a[o.hit]; a[o.hit] = A_ * (1 - t[:, None]) + col * t[:, None]; c = a[F]
    # what was drawn round the eyes on the open sheet goes, and so do its lips
    ref = np.median(c[(ax > .02) & (ax < .05) & (z > -.004) & (z < .012)], 0); k = np.clip(np.maximum(G(ex, ez + .003, .027, .021, 2) * L.get('clean', 1.), G(ex, ez + .004, .020, .012, 2) * sm(.0052, .0030, o.de)), 0, 1)[:, None]; low = gf(a, (6, 6, 0))[F]; c = c * (1 - k) + np.clip(ref * [.985, .955, .935] + (c - low) * .5, 0, 1) * k
    m = np.clip(gf(lip, 5)[F] * 1.4, 0, 1)[:, None]; c = c * (1 - m) + (ref * [.99, .955, .94] + (c - low) * .5) * m
    c = c * np.array(L.get('tone', (1, 1, 1))); g_ = c.mean(1, keepdims=True); c = g_ + (c - g_) * L.get('sat', 1.)
    # blood under it: nose, cheeks, ears, chin; and none over the bones
    b = L.get('blush', .5); red = b * (.55 * G(.036, .006, .020, .015) + .40 * G(0, -.004, .013, .010) + .22 * G(0, -.055, .014, .010) + .28 * sm(.060, .072, ax)) + .10 * noise3(q, 95, 3) * .5 + .05 * noise3(q, 260, 4); red = np.clip(red, -.1, 1)[:, None]; c = c * (1 - red) + c * [1.05, .80, .745] * red; pale = (.12 * G(0, .085, .040, .022) + .10 * G(0, .025, .006, .02) + .08 * G(.034, .020, .016, .006))[:, None]; c = c * (1 + pale * [.5, .55, .5])
    # under the eyes, the lids, the wet edge
    dn = L.get('tired', .16) * G(ex - .004, ez - .0155, .014, .0055)[:, None]; c = c * (1 - dn) + c * [.80, .68, .72] * dn; ud = np.clip(G(ex, ez + .0105, .017, .0055), 0, 1)[:, None] * L.get('lid', .16); c = c * (1 - ud) + c * [.86, .70, .66] * ud; d = o.de; near = (np.abs(ax - ex) < .022) & (np.abs(z - ez) < .016); od = slit(HD, x, ax, z); wet = (near * (1 - sm(.0004, .0016, d)) * (1 - sm(.0002, .0010, od)))[:, None]; c = c * (1 - wet * .75) + np.array([.80, .50, .45]) * wet * .75; line = (near * sm(.0004, .0009, od) * (1 - sm(.0012, .0028, od)) * sm(ez - .001, ez + .003, z))[:, None] * L.get('liner', .45) * .12; c = c * (1 - line) + h_('#3a2119') * line; line = (near * sm(.0004, .0009, od) * (1 - sm(.0010, .0022, od)) * sm(ez - .001, ez - .004, z))[:, None] * L.get('liner', .45) * .45; c = c * (1 - line) + h_('#6b4034') * line
    # lips: darker where they meet and towards the corners, fine creases
    seam = -.0265 - .000; ml = lf[:, None]; an = x / .00125 + .55 * noise3(q, 240, 9); cr = np.abs(((an + .35 * noise3(q, 900, 8)) % 1) - .5) * 2; crease = (1 - sm(.0, .34, cr)); lc = h_(L['lip']) * (1 + .09 * noise3(q, 420, 11)[:, None] - .13 * crease[:, None] - .20 * np.exp(-((z - HD.seam(x)) / .0016) ** 2)[:, None] - .10 * sm(.012, .024, ax)[:, None]); ml = np.clip(ml, 0, 1) * L.get('lipmix', .85); c = c * (1 - ml) + np.clip(lc, 0, 1) * ml
    # freckles and moles
    for n_, rr, al, box in ((L.get('freckles', 0), (.00022, .00062), (.10, .42), 1), (L.get('moles', 3), (.0005, .0009), (.45, .7), 2), (L.get('spots', 0), (.0015, .0042), (.10, .26), 3)):
        for _ in range(n_):
            if box == 1: px, pz = r.normal(0, .030), r.normal(.008, .013)
            else: px, pz = r.uniform(-.062, .062), r.uniform(-.055, .095)
            i = np.argmin((x - px) ** 2 + (z - pz) ** 2 + (y > -.05) * 1.)
            if lf[i] > .1 or o.de[i] < .003: continue
            R = r.uniform(*rr); j = o.tree.query_ball_point(q[i], R * 2.6); j = np.array(j); dd = np.linalg.norm(q[j] - q[i], axis=1) / R; k = (np.exp(-dd ** 2) * r.uniform(*al))[:, None]; c[j] = c[j] * (1 - k) + c[j] * np.array([.66, .46, .36]) * k
    if L.get('beard'):                                                    # a shadow where he shaves, or will
        bm = np.clip(sm(-.004, -.018, z) * (1 - lf) * sm(.075, .055, ax) * (1 - .85 * G(.0, -.030, .034, .013, 2) * (np.abs(z + .012) > .006)), 0, 1); ms = G(.012, -.0135, .015, .0045, 2); k = (L['beard'] * np.clip(bm * .8 + ms, 0, 1))[:, None] * (.75 + .5 * (r.random(len(x))[:, None] < .4)); c = c * (1 - k) + c * [.70, .72, .76] * k
    pore = spec(2048, .15, 240, 900, 31)[:, :1536][F] - .5; pm = (.55 + .8 * (G(0, .0, .022, .020) + .5 * G(.030, .004, .020, .02))); c = c * (1 + .085 * pore * pm)[:, None]; a[F] = np.clip(c, 0, 1)
    # ---- brows, a hair at a time
    ink = np.zeros((H, W)); bc = L['brow']; name = bc.get('from', 'eyebrow001'); bv, _, _, _ = HD.B.wear(D + f'eyebrows/{name}/{name}.mhclo'); bq = bv - HD.H
    for S, k in (('L', 1), ('R', -1)):
        p = bq[bq[:, 0] * k > 0]; t = p[:, 0] * k; lo, hi = np.percentile(t, 1), np.percentile(t, 99); u = (t - lo) / (hi - lo); mid = np.array([p[np.abs(u - g) < .13].mean(0) for g in np.linspace(0, 1, 9)]); th = np.array([np.ptp(p[np.abs(u - g) < .13][:, 2]) for g in np.linspace(0, 1, 9)]) * .5; mid[:, 2] += bc.get('lift', 0) + bc.get('arch', 0) * np.exp(-((np.linspace(0, 1, 9) - .62) / .28) ** 2) + bc.get('inner', 0) * (1 - np.linspace(0, 1, 9)) ** 2; at = lambda A, g: np.array([np.interp(g, np.linspace(0, 1, 9), A[:, i]) for i in range(3)])
        prof = lambda g: np.interp(g, (0, .08, .3, .62, .85, 1), (.62, .95, 1.05, .82, .46, .16)) * bc.get('thick', 1.) * .0040
        for _ in range(int(330 * bc.get('dense', 1.))):
            g = r.beta(1.05, 1.25); v = r.uniform(-1, 1); h = prof(g); root = at(mid, g) + [0, 0, v * h]; tang = at(mid, min(1, g + .06)) - at(mid, max(0, g - .06)); tang /= np.linalg.norm(tang) + 1e-9; upw = np.array([0, .25, 1.]); lean = np.interp(g, (0, .12, .35, .7, 1), (1.7, 1.05, .52, .10, -.10)) - v * np.interp(g, (0, .3, 1), (.05, .42, .30)) + r.normal(0, .14); dr = tang + upw * lean; dr /= np.linalg.norm(dr); ln = bc.get('long', 1.) * r.uniform(.0040, .0072) * np.interp(g, (0, .2, 1), (.8, 1.05, .85)); bend = tang * .5; pts = [root + dr * ln * s_ + (tang - upw * .45) * ln * .22 * s_ ** 2 for s_ in np.linspace(0, 1, 5)]; o.stroke(ink, pts, .45, r.uniform(.45, 1.) * bc.get('ink', .9))
    sh = gf(ink, 2.2) * 1.1; k = np.clip(np.maximum(ink * .92, sh * bc.get('under', .55)), 0, .96)[..., None]; a = a * (1 - k) + h_(bc['c']) * (.8 + .4 * gf(r.random((H, W)), 1.)[..., None]) * k
    # ---- its relief
    R = np.full((H, W, 4), .5); pr = spec(2048, .35, 150, 620, 41)[:, :1536][F] - .5; hgt = .22 * pr * pm * (1 - lf) + .30 * noise3(q, 700, 6) * .12 * (1 - lf) - .34 * crease * lf + .06 * lf; hgt = hgt + ink[F] * .30
    def ridge(P, wd, taper=1.):
        """a line pressed into the skin, along points; full of itself on either side"""
        P = np.asarray(P, float); n = 60; t = np.linspace(0, len(P) - 1, n); Q = np.stack([np.interp(t, np.arange(len(P)), P[:, i]) for i in range(2)], 1); 
        for _ in range(6): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        dd, i = cKDTree(Q).query(np.c_[x, z], distance_upper_bound=.006); ok = np.isfinite(dd); f = np.zeros(len(x)); u = i[ok] / (n - 1); en = np.minimum(1, np.minimum(u, 1 - u) * 5) ** .7; dd = dd[ok] / wd; f[ok] = en * (-np.exp(-dd ** 2) + .55 * np.exp(-((dd - 2.1) / 1.1) ** 2)); return f
    front_ = y < -.055; fl = 0; jit = lambda s_: r.normal(0, s_)
    for i, h in enumerate((.068, .0765, .0855, .0945)): fl = fl + ridge([(-.044, h - .004 + jit(.001)), (-.028, h + .002 + jit(.0008)), (-.012, h - .0003 + jit(.0006)), (0, h - .0012), (.012, h - .0003 + jit(.0006)), (.028, h + .002 + jit(.0008)), (.044, h - .004 + jit(.001))], .00085) * (1, .95, .8, .5)[i]
    fr = sum(ridge([(k * .0052, .045), (k * .0064, .053), (k * .0085, .063 + jit(.001))], .0009) for k in (1, -1)) + .6 * ridge([(-.007, .0385), (0, .0372), (.007, .0385)], .0009); mc = HD.corner; sl = 0
    for k in (1, -1): sl = sl + .9 * ridge([(k * .0165, .001), (k * .0215, -.005), (k * (mc[0] + .0065), -.016), (k * (mc[0] + .0090), mc[2] - .001), (k * (mc[0] + .0078), mc[2] - .010)], .0012) + .8 * ridge([(k * (ex + .0185), ez + .001), (k * (ex + .026), ez + .0055)], .0007) + .9 * ridge([(k * (ex + .0190), ez - .002), (k * (ex + .0275), ez - .0025)], .0007) + .7 * ridge([(k * (ex + .0180), ez - .005), (k * (ex + .025), ez - .0095)], .0007) + .75 * ridge([(k * (ex - .0135), ez - .0115), (k * (ex - .002), ez - .0165), (k * (ex + .0125), ez - .0130)], .0009)
    base = old * (.55 * fl + .55 * fr + .60 * sl)
    if old: base = base + old * .5 * sum(ridge([(k * .030, .001 + i * .004), (k * .040, -.010 + i * .003), (k * .043, -.028 + i * .003)], .0008) for k in (1, -1) for i in range(3)) + old * .25 * noise3(q, 420, 14)
    R[..., 3][F] = .5 + np.clip(hgt + base, -1, 1) * .5; [R[..., i].__setitem__(F, .5 + np.clip(f * front_, -1, 1) * .5) for i, f in enumerate((fl, fr, sl))]
    if old: a[F] *= (1 + .10 * np.clip(base, -1, .4))[:, None]
    a = np.clip(a, 0, 1); im = np.asarray(bleed(np.where(o.hit[..., None], a, a), np.ones((H, W), bool)) if False else Image.fromarray((a * 255 + .5).astype(np.uint8))).copy(); im[1740 * 0:0] = 0; Image.fromarray(im).save(TX + w + 'skin.webp', quality=92, method=6); Image.fromarray((R[:, :1106] * 255 + .5).astype(np.uint8), 'RGBA').resize((830, 1536), Image.LANCZOS).save(TX + w + 'rel.webp', quality=86, method=6, exact=True, alpha_quality=90); print('painted', w, round(os.path.getsize(TX + w + 'skin.webp') / 1000), round(os.path.getsize(TX + w + 'rel.webp') / 1000), 'KB'); return o
