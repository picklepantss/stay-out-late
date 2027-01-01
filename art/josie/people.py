"""people.py: Josie, Tess, Zach and Dell -> game/assets/<who>.glb and <who>.face.  WHO=josie python3 people.py [paint]
bodies and clothes: artists' work from Microsoft Rocketbox (MIT), taken apart, tailored and painted (tailor.py, cloth.py). heads: rocket.py, real.py, brush.py"""
import sys, os, math, json, struct; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']; WHO = os.environ.get('WHO', 'josie'); PAINT = 'paint' in sys.argv; FOUR = WHO in ('josie', 'tess', 'zach', 'dell'); P_ = (WHO[0] if FOUR else WHO) + '_'
from tailor import *; import tailor as TL
import kids
K = {'josie': .940, 'tess': .955, 'zach': .955, 'dell': .975}[WHO] if FOUR else kids.KIDS[WHO]['k']          # how tall: the artists' people are all of one size
ARM_ = [BI[n + S] for S in 'LR' for n in ('uarm', 'farm', 'hand')]; TRUNK = [BI[n] for n in ('hips', 'spine', 'mid', 'chest', 'neck')]; LEGS = [BI[n + S] for S in 'LR' for n in ('thigh', 'shin', 'foot', 'toe')]
def girth(z, a, X, W, c, z0, half=.03):
    """how wide somebody is at one height, all the way round -> for any angle"""
    r = X[:, :2] - c; A = np.arctan2(r[:, 0], -r[:, 1]); R = np.linalg.norm(r, axis=1); q = (np.abs(X[:, 2] - z0) < half) & (W[:, TRUNK].sum(1) > .85); o = np.argsort(A[q]); A_, R_ = A[q][o], R[q][o]; R_ = np.convolve(np.pad(np.r_[R_, R_, R_], 4, mode='edge'), np.ones(9) / 9, 'valid'); return np.interp(a, np.r_[A_ - 2 * np.pi, A_, A_ + 2 * np.pi], R_)
def hang(j, z0, zn, flare, tail=0., c=(0, .022), ring=1.235, legs=.66, soft=6):
    """below z0 it hangs from the shoulders instead of following the waist, and is let down until the hem is at zn (a touch lower in front and behind: tail)"""
    X = j.X; body = j.W[:, TRUNK + LEGS].sum(1); z = X[:, 2].copy(); c = np.array(c); k = np.clip(body * 1.5 - .5, 0, 1); r = X[:, :2] - c; a = np.arctan2(r[:, 0], -r[:, 1]); R = np.linalg.norm(r, axis=1)
    g = j.seam(); e = np.sort(g[np.concatenate([j.T[:, [0, 1]], j.T[:, [1, 2]], j.T[:, [2, 0]]])], 1); u, cn = np.unique(e, axis=0, return_counts=True); u = u[cn == 1]; P = np.zeros((g.max() + 1, 3)); P[g] = X; K_ = np.zeros(g.max() + 1); K_[g] = k; d = P[u[:, 0]] - P[u[:, 1]]; flat = np.abs(d[:, 2]) < .5 * np.linalg.norm(d, axis=1); u = u[flat & (P[u[:, 0], 2] < z0 - .08) & (K_[u[:, 0]] > .6)]; q = np.unique(u.ravel()); aq = np.arctan2(P[q, 0] - c[0], -(P[q, 1] - c[1])); o = np.argsort(aq); aq, zq = aq[o], P[q, 2][o]
    zb = np.interp(a, np.r_[aq - 2 * np.pi, aq, aq + 2 * np.pi], np.r_[zq, zq, zq]); t = np.clip((z0 - z) / (z0 - zb), 0, 1.05); tg = girth(z, a, X, j.W, c, ring) * (1 + flare * t); ks = k * sm(0, .22, t); R2 = np.maximum(R, tg); X[:, :2] = c + r * (1 + (R2 / R - 1) * ks)[:, None]; end = zn - tail * (.5 + .5 * np.cos(2 * a)); X[:, 2] = np.where(z < z0, z * (1 - k) + k * (z0 - (z0 - zb) * t - (zb - end) * t * (.45 + .55 * t)), z)
    zz = X[:, 2]; zm = zb.mean(); h = sm(zm + .10, zm - .02, zz) * k; l = sm(zm - .01, zn - .02, zz) * legs * k; sd = sm(-.09, .09, X[:, 0]); T_ = np.zeros_like(j.W); T_[:, BI['hips']] = 1 - l; T_[:, BI['thighL']] = l * sd; T_[:, BI['thighR']] = l * (1 - sd); j.W = j.W * (1 - h)[:, None] + T_ * h[:, None]; j.X = X; j.smooth(k * sm(z0 + .05, z0 - .10, zz) * .9, .5, soft); return k
def behind(p, o, gap):
    """seen from the front, p stays that far behind o"""
    from mathutils import Vector; t = tree(o)
    for i, x in enumerate(p.X):
        h = [q[0][1] for q in (t.ray_cast(Vector((x[0] + a, -.5, x[2] + b)), Vector((0, 1, 0)), .6) for a in (-.008, 0, .008) for b in (-.008, 0, .008)) if q[0] is not None]
        if h and max(h) < .04: p.X[i, 1] = max(x[1], max(h) + gap)
HANDS = [0, 0, 1, 1]                                                            # where on the artists' sheet the left hand is
def mirror_hands(p): u = p.UV; r = u[..., 0].mean(1) < .5; u = u.copy(); u[r, :, 0] = 1 - u[r, :, 0]; lo, hi = u.reshape(-1, 2).min(0) - .004, u.reshape(-1, 2).max(0) + .004; HANDS[:] = [*np.clip(lo, 0, 1), *np.clip(hi, 0, 1)]; p.UV = (u - HANDS[:2]) / (np.array(HANDS[2:]) - HANDS[:2]); return p
# ---- who wears what
def josie():
    """an open flannel two sizes too big, a grey tee, loose light jeans, white sneakers"""
    F, M = Av('Female_Adult_08'), Av('Male_Adult_12'); wide = {'*': 1, 'hips': (.93, .90), 'spine': (.92, .90), 'mid': (.90, .88), 'chest': (.88, .88), 'clav': .88, 'uarm': .88, 'farm': .93, 'hand': .92, 'thigh': .91, 'shin': .94, 'foot': .90, 'toe': .90}
    to = lambda ids, ok=None: refit(M.take(ids, ok), M.sk, F.sk, wide); jac = fine(to([2, 3, 5, 6, 7, 8])); jea = fine(to([0, 1], lambda c, u: c[:, 2] < .985)); sho = fine(to([9, 10, 11, 12]), .4); tee = fine(F.take([0], lambda c, u: (c[:, 1] < .02) & (np.abs(c[:, 0]) < np.where(c[:, 2] > 1.30, .105, .145)))); hd = mirror_hands(F.take([12, 14]))
    v = jea.X; cov = sm(.80, .87, v[:, 2]) * np.maximum(sm(.055, .10, np.abs(v[:, 0])), sm(.0, .05, v[:, 1])); jea.X = v - jea.normals() * (.013 * cov)[:, None]
    k = hang(jac, 1.19, .815, .12, .020); low = sm(1.10, 1.00, tee.X[:, 2]); tee.X[:, 1] -= .010 * low; outside(tee, jea, .010, low); und = tee + jea
    for _ in range(2): outside(jac, und, .008 + .006 * k, sm(1.34, 1.24, jac.X[:, 2]) * k)
    return F.sk, dict(coat=(jac, 'coat'), jeans=(jea, 'coat'), shoes=(sho, 'coat'), tee=(tee, 'tee'), hands=(hd, 'skin')), [jac, tee]
def paint_josie(parts):
    import cloth as C; n = 2048; src = C.pic('Male_Adult_12', 'body_color'); p = [parts[k][0] for k in ('coat', 'jeans', 'shoes')]; J = SK.J
    def more(g, q):       # down an arm, how far; how much of it is arm
        o = np.zeros((len(q.X), 3))
        for S in 'LR': u = J['hand' + S] - J['uarm' + S]; u = u / np.linalg.norm(u); w = q.W[:, [BI[b + S] for b in ('uarm', 'farm', 'hand')]].sum(1); o[:, 0] += w * ((q.X - J['uarm' + S]) @ u); o[:, 1] += w
        return o
    at, g = C.spread(p, n, more); hit = g >= 0; src = C.bleed(src, hit); L = C.lum(src); f, seam = C.folds(L); y, x = np.mgrid[0:n, 0:n] / n; w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2)
    arm = at[..., 4] > .5; wob = .0010 * C.noise(n, 60, 3), .0010 * C.noise(n, 60, 4); a = np.where(arm, x * 1.02, x * 1.17) + wob[0]; b = np.where(arm, at[..., 3], at[..., 2] * 1.03) + wob[1]; fl = C.plaid(a, b, .098, '#74483b', '#2f3c35', ('#c4b392', '#99804f')) * (np.clip(f, .45, 1.5) ** 1.15 * (1 + .04 * w1 + .025 * w2))[..., None]
    fly = (g == 1) * sm(.115, .075, np.abs(at[..., 0])) * sm(.70, .76, at[..., 2]) * sm(.10, .06, at[..., 1]); L = L + (np.maximum(L, .40 + (L - .30) * .22) - L) * C.gf(fly.astype(np.float32), 5)
    lo = C.gf(np.where(g == 1, L, 0), 60) / np.maximum(C.gf((g == 1) * 1., 60), .02); t = np.clip((C.gf(L, 1.6) * np.clip(.42 / np.maximum(lo, .08), .85, 2.2) ** .75 - .14) / .62, 0, 1); je = C.ramp(t * .90 + .05 + .008 * w2, [(0, '#34414e'), (.30, '#566c7d'), (.62, '#8b9ea8'), (1, '#c9d1d0')]); sh = C.ramp(np.clip(C.lum(src), 0, 1), [(0, '#5a554c'), (.18, '#948c7d'), (.5, '#c3bba9'), (1, '#ebe5d6')])
    c = np.where((g == 0)[..., None], C.brushed(fl, 4, 2.), np.where((g == 1)[..., None], C.brushed(je, 4, 2.), C.brushed(sh, 3, 1.6))); c = c * np.where(g == 0, np.clip(seam, .55, 1.35) ** 1.2, np.where(g == 1, np.clip(seam, .55, 1.4) ** 1.0, np.clip(seam, .6, 1.3)))[..., None]; C.save(C.bleed(c, hit), 'j_coat', 90); C.bumps('Male_Adult_12', 'j_coat_n', 1024, 1.0, 1., .85 * C.gf(((g == 1) * sm(.135, .085, np.abs(at[..., 0])) * sm(.62, .70, at[..., 2])).astype(np.float32), 8))
    shirt('j', parts['tee'][0], '#a3a098', 1024); C.hands('Female_Adult_08', 'j_skin', '#e0ad91', '#cf7f66', 512, HANDS)
def tess():
    """a hooded jacket in camouflage, a rust-coloured tee that shows at the neck and under the hem, jeans, sneakers"""
    A4, A1, A12, A8 = (Av('Female_Adult_' + k) for k in ('04', '01', '12', '08')); wide = {'*': 1, 'hips': (.93, .92), 'spine': (.96, .95), 'mid': (.97, .93), 'chest': (.97, .90), 'clav': .97, 'uarm': 1.10, 'farm': 1.10, 'hand': .94, 'thigh': .95, 'shin': 1.10, 'foot': .97, 'toe': .97}
    to = lambda a, ids, ok=None, w=wide: refit(a.take(ids, ok), a.sk, A4.sk, w); jac = fine(to(A4, [7, 10, 2, 8, 1, 5, 3])); hem = fine(to(A4, [0, 6])); tee = fine(to(A8, [0], lambda c, u: (c[:, 1] < .02) & (np.abs(c[:, 0]) < .085) & (c[:, 2] > 1.27))); jea = fine(to(A1, [26, 29])); sho = fine(to(A12, [14, 15, 17, 18, 16, 19, 31, 33]), .4); hd = mirror_hands(to(A4, [20, 21, 22, 23]))
    m = hem.X[hem.T].mean(1); n = np.cross(hem.X[hem.T[:, 1]] - hem.X[hem.T[:, 0]], hem.X[hem.T[:, 2]] - hem.X[hem.T[:, 0]]); hem = hem.only(n[:, 0] * m[:, 0] + n[:, 1] * (m[:, 1] - .025) > .15 * np.linalg.norm(n, axis=1) * np.hypot(m[:, 0], m[:, 1] - .025))      # not the inside of it
    tr = jac.W[:, TRUNK].sum(1); z = jac.X[:, 2]; c = np.array([0, .025]); jac.X[:, :2] = c + (jac.X[:, :2] - c) * (1 + .10 * tr * sm(1.31, 1.17, z) * sm(1.030, 1.080, z))[:, None]      # it bags over its knitted hem
    outside(hem, jea, .007); outside(jac, hem, .008, sm(1.2, 1.1, jac.X[:, 2]) * tr); behind(tee, jac, .009)
    return A4.sk, dict(coat=(jac, 'coat'), hem=(hem, 'coat'), tee=(tee, 'tee'), jeans=(jea, 'coat'), shoes=(sho, 'coat'), hands=(hd, 'skin')), [jac, tee]
def reach_(q, J=None):
    """down an arm, how far; how much of it is arm; how far round the body or the arm"""
    J = J or SK.J; o = np.zeros((len(q.X), 3)); tr = 1 - q.W[:, ARM_].sum(1); o[:, 2] = np.arctan2(q.X[:, 0], -(q.X[:, 1] - .03)) * .15 * (tr > .5)
    for S in 'LR': u = J['hand' + S] - J['uarm' + S]; L_ = np.linalg.norm(u); u = u / L_; w = q.W[:, [BI[b + S] for b in ('uarm', 'farm', 'hand')]].sum(1); d = q.X - J['uarm' + S]; t = d @ u; e = np.cross(u, [0, 1., 0]); e /= np.linalg.norm(e); f = np.cross(u, e); o[:, 0] += w * t; o[:, 1] += w; o[:, 2] += (w > .5) * np.arctan2(d @ e, d @ f) * .045
    return o
def shirt(p_, part, col, size):
    """the plain tee of Female_Adult_08 in another colour"""
    import cloth as C; n = 2048; y, x = np.mgrid[0:n, 0:n] / n; at, g = C.spread([part], n); hit = g >= 0; a = C.bleed(C.pic('Female_Adult_08', 'body_color'), hit); L = C.lum(a); k = C.gf((a[..., 0] - a[..., 2] > .10).astype(np.float32), 2.5); L = L * (1 - k) + np.median(L[hit & (k < .01)]) * k; q = (np.hypot((x - .5) / .062, (y - .575) / .075) < 1); L = np.where(C.gf(q * 1., 6) > .02, C.gf(np.where(q, np.maximum(L, .56), L), 14), L); f, seam = C.folds(L, 60); c = C.hx(col) * (np.clip(f, .5, 1.4) ** 1.2 * (1 + .03 * C.noise(n, 26, 1) + .02 * C.noise(n, 7, 2)))[..., None]; c = C.brushed(c, 5, 2.4) * np.clip(seam, .7, 1.2)[..., None]; C.save(C.bleed(c, hit), p_ + '_tee', 86, size); C.bumps('Female_Adult_08', p_ + '_tee_n', size, 1.4, 1.)
def paint_tess(parts):
    import cloth as C; n = 2048; names = ['Female_Adult_04', 'Female_Adult_04', 'Female_Adult_01', 'Female_Adult_12']; p = [parts[k][0] for k in ('coat', 'hem', 'jeans', 'shoes')]; at, g, hit, src = C.sheet(p, names, n, lambda g, q: reach_(q)); L = C.lum(src); f, seam = C.folds(L); w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2); P = at[..., :3]; z = P[..., 2]; La = np.linalg.norm(SK.J['handL'] - SK.J['uarmL'])
    y, x = np.mgrid[0:n, 0:n] / n; f = np.where(g == 0, C.gf(f, 3), f); c = C.camo(P) * (np.clip(f, .5, 1.22) ** .85 * (1 + .03 * w1 + .02 * w2))[..., None]
    # knitted cuffs and hem, olive; the zip
    cuff = (at[..., 4] > .5) * sm(La - .062, La - .056, at[..., 3]); hem = (at[..., 4] < .5) * sm(1.052, 1.046, z) * (g == 0); rib = np.maximum(cuff, hem) * (g == 0); kn = C.hx('#4a4d38') * ((.80 + .28 * (.5 + .5 * np.sin(np.where(cuff > 0, y, x) * 1.2 * 2 * np.pi / .0062))) * np.clip(f, .6, 1.4))[..., None]; c = c * (1 - rib[..., None]) + kn * rib[..., None]
    sat = src.max(-1) - src.min(-1); met = (g == 0) * sm(.10, .03, sat) * sm(.30, .55, L) * (np.abs(P[..., 0]) < .03) * (P[..., 1] < .05); c = c * (1 - met[..., None]) + C.hx('#a59c86') * (L * 1.2)[..., None] * met[..., None]
    jl = np.where(g == 2, L, 0); lo = C.gf(jl, 60) / np.maximum(C.gf((g == 2) * 1., 60), .02); t = np.clip((C.gf(L, 1.6) * np.clip(.40 / np.maximum(lo, .08), .85, 1.6) ** .6 - .10) / .62, 0, 1); je = C.ramp(t * .92 + .04 + .008 * w2, [(0, '#2b323b'), (.30, '#4c5a66'), (.62, '#7f8f98'), (1, '#bcc5c8')])
    ru = C.hx('#7d5140') * (1 + .16 * (np.clip(C.gf(f, 14), .75, 1.2) - 1) + .012 * w1 + .010 * w2)[..., None]
    gr = np.clip((src[..., 1] - src[..., 0]) * 4, 0, 1); ls = np.clip(L + gr * .35, 0, 1); sh = C.ramp(ls, [(0, '#2a2322'), (.16, '#4a3630'), (.42, '#a5977f'), (1, '#e8e0cf')])
    c = C.brushed(np.choose(np.clip(g, 0, 3)[..., None], [c, ru, je, sh]).astype(np.float32), 4, 2.); k = np.choose(np.clip(g, 0, 3), [np.clip(seam, .6, 1.12) ** .9, np.clip(C.gf(seam, 2), .9, 1.06) ** .5, np.clip(seam, .55, 1.4), np.clip(seam, .6, 1.3)]); C.save(C.bleed(c * k[..., None], hit), 't_coat', 90); C.bumps(C.relief(g, names), 't_coat_n', 1024, 1.0, 1., C.gf((g == 1).astype(np.float32), 4) * .8); C.hands('Female_Adult_04', 't_skin', '#e6b59b', '#d3866c', 512, HANDS); shirt('t', parts['tee'][0], '#80503d', 512)
def collar(p, z0, by, uv):
    """the knitted band round the neck of a tee: by: how far in it goes, and up"""
    lp = edge(p, lambda x: (x[:, 2] > z0) & (np.hypot(x[:, 0], x[:, 1]) < .16)); c = p.X[lp].mean(0); inn = lambda x: (lambda d: d / np.linalg.norm(d, axis=1, keepdims=True))((c - x) * [1, 1, 0]); w, h = by
    return band(p, lp, [lambda x: x - inn(x) * .0028 + [0, 0, .001], lambda x: x + inn(x) * (w * .45 - .002) + [0, 0, h * .60], lambda x: x + inn(x) * w + [0, 0, h], lambda x: x + inn(x) * (w + .004) + [0, 0, h * .80]], uv)
def print_():
    """STARLITE DRIVE-IN, monsters all night, 1982: a hand comes up out of the lake. washed often"""
    from PIL import Image, ImageDraw, ImageFont; import cloth as C
    pw, ph = 1040, 1200; im = Image.new('RGBA', (pw, ph)); dr = ImageDraw.Draw(im); FN = [q for q in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(q)]; F_ = lambda s: ImageFont.truetype(FN[0] if FN else HERE + '/../reenie-beanie.ttf', s); GR, BN, OR = '#7fae6a', '#e2d9bd', '#c9562c'; dr.ellipse((180, 190, 860, 870), fill=BN); [dr.ellipse((x_, y_, x_ + s_2, y_ + s_2 * .8), fill='#cdc19c') for x_, y_, s_2 in ((290, 300, 110), (620, 260, 80), (700, 420, 90), (260, 560, 70))]
    def limb(P, w0, w1, col):
        P = np.array(P, float); t = np.linspace(0, 1, 40); q_ = np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)]).T; q_[1:-1] = (q_[:-2] + 2 * q_[1:-1] + q_[2:]) / 4
        for (x_, y_), w in zip(q_, np.linspace(w0, w1, 40)): dr.ellipse((x_ - w, y_ - w, x_ + w, y_ + w), fill=col)
    for col, g in (('#1b1c1b', 13), (GR, 0)):
        dr.polygon([(420 - g, 900), (640 + g, 900), (690 + g, 640), (640, 560 - g), (400, 570 - g), (370 - g, 660)], fill=col)
        for P in ([(400, 640), (330, 560), (290, 470), (330, 400)], [(430, 590), (410, 450), (400, 340), (430, 270)], [(520, 570), (530, 410), (540, 290), (560, 210)], [(610, 590), (650, 460), (680, 350), (670, 270)], [(660, 680), (770, 620), (820, 540), (800, 470)]): limb(P, 42 + g, 27 + g, col)
    for x_, y_, dx in ((330, 400, 16), (430, 270, 12), (560, 210, 6), (670, 270, -8), (800, 470, -14)): dr.polygon([(x_ - 22, y_ + 6), (x_ + 22, y_ + 6), (x_ + dx, y_ - 66)], fill=BN)
    for a, b in (((455, 640), (600, 625)), ((450, 700), (620, 690)), ((455, 760), (625, 755))): dr.line([a, b], fill='#4f7a48', width=9)
    for i in range(5): y_ = 850 + i * 26; dr.line([(x_, y_ + 11 * math.sin(x_ / 34 + i * 1.7)) for x_ in range(170 + i * 22, 880 - i * 22, 8)], fill=['#3d6d73', '#4b8087', '#3d6d73', '#2f565c', '#2f565c'][i], width=20 - i * 2)
    dr.text((pw / 2, 90), 'STARLITE', font=F_(178), fill=OR, anchor='mm'); dr.text((pw / 2, 1015), 'DRIVE-IN', font=F_(120), fill=OR, anchor='mm'); dr.text((pw / 2, 1115), 'MONSTERS ALL NIGHT · 1982', font=F_(56), fill=BN, anchor='mm'); a = np.asarray(im).astype(np.float32) / 255; w = C.noise(1200, 1.6, 77)[:ph, :pw] * .6 + C.noise(1200, 9, 78)[:ph, :pw] * .5; return np.dstack([a[..., :3], a[..., 3] * (.34 + .58 * sm(-.9, .1, w))])
CUFF = (.34, .90, .66, .93)                                                   # an empty spot on the sheet
def off_neck(p, sk, lp):
    """a collar lies round the neck, not in it. lp: the edge it was sewn to; its own corners are the last five rows"""
    import real; from mathutils import Vector; from mathutils.bvhtree import BVHTree; z = np.load(f'{HERE}/src/{WHO}_head.npz'); k, mv = real.FIT[WHO]; h_ = sk.J['head']; X = (z['X'].astype(float) * k + mv) / K + h_; T = z['T'][z['kind'] == 0]; b = BVHTree.FromPolygons([Vector(x) for x in X], [list(map(int, t)) for t in T]); n = len(lp); B = len(p.X) - 5 * n; c = np.array([0, h_[1] + .018]); D = np.zeros(len(p.X)); u = p.X[:, :2] - c; L = np.linalg.norm(u, axis=1); u /= L[:, None]
    for r, gap in enumerate((.0060, .0085, .0058, .0030, .0008)):
        q = np.arange(B + r * n, B + r * n + n); h = [b.ray_cast(Vector((*c, p.X[i, 2])), Vector((*u[i], 0)), .2)[3] or 0 for i in q]; d = np.maximum(0, np.array(h) + gap - L[q])
        for _ in range(3): d = np.maximum(d, (np.roll(d, 1) + 2 * d + np.roll(d, -1)) / 4)
        D[q] = d
    D[lp] = D[B:B + n]; g = p.seam(); G_ = np.zeros(g.max() + 1); np.maximum.at(G_, g[lp], D[lp]); t = p.T[(p.T < B).all(1)]; e = np.unique(np.sort(g[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])], 1), axis=0); e = e[e[:, 0] != e[:, 1]]
    for _ in range(10): m = np.zeros(len(G_)); [np.maximum.at(m, e[:, i], G_[e[:, 1 - i]]) for i in (0, 1)]; G_ = np.maximum(G_, m * .80 - .0002)      # what is next to it gives way too
    D[:B] = G_[g[:B]]; D[B:B + n] = G_[g[lp]]; p.X[:, :2] += u * D[:, None]; print('collar let out by up to', round(D.max() * 1000, 1), 'mm')
    p.rim = np.arange(B + 3 * n, B + 4 * n)
    # and it bends as his neck does
    K_ = np.zeros(g.max() + 1); K_[g[lp]] = 1
    for _ in range(7): m = np.zeros(len(K_)); [np.maximum.at(m, e[:, i], K_[e[:, 1 - i]]) for i in (0, 1)]; K_ = np.maximum(K_, m * .72)
    K_ = np.r_[K_[g[:B]], np.ones(5 * n)]; WS = np.zeros((len(X), p.W.shape[1])); WS[:, BI['head']], WS[:, BI['neck']], WS[:, BI['chest']] = z['W'][:, 0], z['W'][:, 1], z['W'][:, 2:].sum(1)
    for i in np.nonzero(K_ > .08)[0]:
        h = b.find_nearest(Vector(p.X[i])); t = T[h[2]]; A_ = np.linalg.lstsq(np.vstack([X[t].T, np.ones(3)]), np.r_[np.array(h[0]), 1], rcond=None)[0].clip(0); p.W[i] = p.W[i] * (1 - K_[i]) + (A_ / A_.sum()) @ WS[t] * K_[i]
def zach():
    """a big black tee from the old drive-in over a striped long sleeve, brown cords, skate shoes"""
    M = Av('Male_Adult_09'); wide = {'*': 1, 'hips': (.94, .94), 'spine': (.93, .92), 'mid': (.92, .90), 'chest': (.93, .89), 'neck': (.93, .93), 'clav': .95, 'uarm': .86, 'farm': .90, 'hand': .96, 'thigh': .90, 'shin': .94, 'foot': .94, 'toe': .94}; SK_ = slim(M.sk, uarm=(.88, 1, 1), clav=(.92, 1, 1), farm=(.98, .98, .98), hand=(.97, .97, .97)); J = SK_.J; J0 = M.sk.J
    to = lambda ids, ok=None, w=wide: refit(M.take(ids, ok), M.sk, SK_, w); ul = {S: (J['hand' + S] - J['farm' + S]) / np.linalg.norm(J['hand' + S] - J['farm' + S]) for S in 'LR'}; past = lambda c: np.where(c[:, 0] > 0, (c - J['handL']) @ ul['L'], (c - J['handR']) @ ul['R'])
    tee = fine(to([2, 1, 3])); jea = fine(to([0, 46])); sho = fine(to([6, 7, 8, 9]), .4); arm = to([10, 11]); sl = fine(cut(arm, .012 - past(arm.X))); hd = mirror_hands(cut(arm, past(arm.X) + .035)); t = past(sl.X); ax = np.where((sl.X[:, 0] > 0)[:, None], J['handL'] + t[:, None] * ul['L'], J['handR'] + t[:, None] * ul['R']); ro = sl.X - ax; ro /= np.linalg.norm(ro, axis=1, keepdims=True); k = sm(-.080, -.045, t)[:, None]; sl.X = sl.X + (sl.normals() * (1 - k) + ro * k) * (.0045 + .0025 * sm(-.10, -.02, t))[:, None]      # the sleeve: a little off the arm; at the wrist straight out from it, so that the cuff ends evenly
    for S in 'LR': f_ = [BI[f'{n}{i}{S}'] for n in FING for i in (1, 2, 3)]; sl.W[:, BI['hand' + S]] += sl.W[:, f_].sum(1); sl.W[:, f_] = 0      # a cuff does not follow a thumb
    t = past(hd.X); hx = np.where((hd.X[:, 0] > 0)[:, None], J['handL'] + t[:, None] * ul['L'], J['handR'] + t[:, None] * ul['R']); hd.X = hd.X - (hd.X - hx) / np.linalg.norm(hd.X - hx, axis=1, keepdims=True) * (.0040 * sm(.013, .004, t))[:, None]      # his wrist is well inside it
    for S in 'LR':                                                              # and the cuff is turned in
        s_ = 1 if S == 'L' else -1; lp = edge(sl, lambda x: (x[:, 0] * s_ > 0) & (np.abs((x - J['hand' + S]) @ ul[S] - .012) < .004)); c = sl.X[lp].mean(0); inn = lambda x: (lambda d: d / np.linalg.norm(d, axis=1, keepdims=True))((c - x) - ((c - x) @ ul[S])[:, None] * ul[S]); sl = sl + band(sl, lp, [lambda x: x + inn(x) * .0008 + ul[S] * .0014, lambda x: x + inn(x) * .0026 + ul[S] * .0012, lambda x: x + inn(x) * .0036 - ul[S] * .004, lambda x: x + inn(x) * .0036 - ul[S] * .014], CUFF)
    hang(tee, 1.30, .835, .03, 0., (0, .0), 1.32, .60); a = tee.W[:, [BI['uarmL'], BI['uarmR']]].sum(1)
    for S in 'LR': u = J['farm' + S] - J['uarm' + S]; La = np.linalg.norm(u); u /= La; d = tee.X - J['uarm' + S]; t = d @ u; rad = d - t[:, None] * u; w = tee.W[:, BI['uarm' + S]] * sm(.0, .12, t); tee.X += rad * (.16 * w)[:, None] + u * (.045 * w)[:, None]      # a size too big: the sleeves too
    k = sm(1.02, .92, tee.X[:, 2]) * (1 - a); outside(tee, jea, .010, k); outside(tee, sl, .008, np.clip(a * 1.5, 0, 1))
    lp = edge(tee, lambda x: (x[:, 2] > 1.40) & (np.hypot(x[:, 0], x[:, 1]) < .16)); tee = tee + collar(tee, 1.40, (.012, .014), (.02, .955, .30, .985)); off_neck(tee, SK_, lp)
    return SK_, dict(tee=(tee, 'tee'), sleeves=(sl, 'coat'), jeans=(jea, 'coat'), shoes=(sho, 'coat'), hands=(hd, 'skin')), [tee]
def paint_zach(parts):
    import cloth as C; n = 2048; A = 'Male_Adult_09'; names = [A] * 3; at, g, hit, src = C.sheet([parts[k][0] for k in ('sleeves', 'jeans', 'shoes')], names, n, lambda g, q: reach_(q)); L = C.lum(src); f, seam = C.folds(L); w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2); P = at[..., :3]; La = np.linalg.norm(SK.J['handL'] - SK.J['uarmL']); y, x = np.mgrid[0:n, 0:n] / n
    # stripes, round the arm: bottle green on cream, and a thin rust one
    f2 = C.gf(np.where(g == 0, C.noise(n, 18, 5) * .5 + C.noise(n, 40, 6) * .5, 0), 2); s = at[..., 3]; q = (s / .046) % 1; e = .025; k = C.ss(.0, e, q) * C.ss(.46 + e, .46, q); th = C.ss(.68, .68 + e, q) * C.ss(.76 + e, .76, q); st = C.hx('#cfc4a8') * (1 - k[..., None]) + C.hx('#3a4c42') * k[..., None]; st = st * (1 - th[..., None]) + C.hx('#9c5235') * th[..., None]; cu = C.ss(La - .050, La - .046, s)[..., None]; st = st * (1 - cu) + C.hx('#3a4c42') * (.86 + .16 * np.sin(x * 1.1 * 2 * np.pi / .0055))[..., None] * cu; st = st * (1 + .055 * f2 + .02 * w2)[..., None]
    # corduroy
    ax = np.sign(P[..., 0]) * .095; an = np.arctan2(P[..., 0] - ax, -(P[..., 1] - .0)); ri = .5 + .5 * np.sin(an * 2 * np.pi * .075 / .0050); lo = C.gf(np.where(g == 1, L, 0), 60) / np.maximum(C.gf((g == 1) * 1., 60), .02); t = np.clip((C.gf(L, 2.2) * np.clip(.40 / np.maximum(lo, .08), .8, 1.6) ** .8 - .12) / .60, 0, 1); co = C.ramp(t * .85 + .06, [(0, '#3d3124'), (.35, '#65523a'), (.70, '#8a7452'), (1, '#b09a74')]) * (.90 + .12 * ri + .02 * w2)[..., None]
    ls = np.clip(L * 1.1, 0, 1); sh = C.ramp(ls, [(0, '#262320'), (.12, '#3a342e'), (.30, '#6a5441'), (.62, '#cdc1a6'), (1, '#e6dcc6')])
    c = np.choose(np.clip(g, 0, 2)[..., None], [C.brushed(st.astype(np.float32), 3, 1.6), C.brushed(co.astype(np.float32), 3, 1.6), C.brushed(sh, 3, 1.6)]); k = np.choose(np.clip(g, 0, 2), [np.ones_like(L), np.clip(seam, .55, 1.3), np.clip(seam, .6, 1.3)]); C.save(C.bleed(c * k[..., None], hit), 'z_coat', 90); C.bumps(C.relief(g, names), 'z_coat_n', 1024, 1.0, 1., (g == 0) * .75)
    # the tee
    p = parts['tee'][0]; at, g, hit, src = C.sheet([p], [A], n, lambda g, q: np.c_[q.normals(), reach_(q)]); nb = (x > .01) & (x < .31) & (y < .055); src[nb] = np.median(src[hit & ~nb], 0); L = C.lum(src); base = np.median(L[hit])
    for x0, y0, x1, y1 in ((.435, .53, .585, .68), (.535, .775, .615, .84)): m = C.gf(((x > x0) & (x < x1) & (y > y0) & (y < y1)).astype(np.float32), 6); L = L * (1 - m) + np.minimum(L, base * 1.12) * m; src = src * (1 - m[..., None]) + L[..., None] * m[..., None]
    f, seam = C.folds(L); w = C.noise(n, 1.2, 9); c = C.hx('#393834') * (np.clip(f, .55, 1.5) ** 1.1 * (1 + .03 * w1 + .02 * w2 + .012 * w))[..., None]; c = np.where(nb[..., None], C.hx('#33322e') * (.88 + .20 * (.5 + .5 * np.sin(x * 2 * np.pi * 95)) - .35 * sm(.020, .014, y))[..., None], C.brushed(c, 5, 2.4)); PR = print_(); ph, pw = PR.shape[:2]; zt, zb, hw = 1.415, 1.120, .124; px, py = (at[..., 0] + hw) / (2 * hw) * pw, (zt - at[..., 2]) / (zt - zb) * ph; m = (at[..., 1] < 0) & (at[..., 7] < .3) & (at[..., 4] < -.2) & (px > 1) & (px < pw - 2) & (py > 1) & (py < ph - 2) & hit; q = PR[py[m].astype(int), px[m].astype(int)]; c[m] = c[m] * (1 - q[:, 3:]) + q[:, :3] * .88 * q[:, 3:] * np.clip(f[m][:, None], .7, 1.25); C.save(C.bleed(c * np.clip(seam, .6, 1.3)[..., None], hit), 'z_tee', 88, 1536); C.bumps(A, 'z_tee_n', 1024, 1.2, 1.); C.hands(A, 'z_skin', '#dcab8e', '#c97b62', 512, HANDS)
def dell():
    """a checked shirt, brown trousers, a bit of a stomach, and the apron he has worn since the store was his father's"""
    M = Av('Male_Adult_14'); wide = {'*': 1, 'hips': (1.0, 1.02), 'spine': (1.0, 1.04), 'mid': (.98, 1.0), 'chest': (.96, .97), 'clav': .97, 'uarm': .97, 'thigh': 1.0, 'shin': 1.0}; SK_ = slim(M.sk, uarm=(.95, 1, 1)); to = lambda ids, ok=None: refit(M.take(ids, ok), M.sk, SK_, wide)
    sh = fine(to([7, 2, 4, 5, 6, 8, 9])); tr = fine(to([3, 14])); sho = fine(to([10, 11, 12, 13]), .4); hd = mirror_hands(to([15, 16]))
    for p, k in ((sh, .040), (tr, .030)): x, y, z = p.X.T; b = np.exp(-((z - 1.105) / .115) ** 2) * sm(.17, .03, np.abs(x)) * sm(.02, -.06, y) * p.W[:, TRUNK + [BI['thighL'], BI['thighR']]].sum(1); p.X[:, 1] -= k * b
    outside(tr, sh, .003, sm(.94, .98, tr.X[:, 2])); return SK_, dict(coat=(sh, 'coat'), trousers=(tr, 'coat'), shoes=(sho, 'coat'), apron=(apron(sh, tr), 'tee'), hands=(hd, 'skin')), [sh]
def apron(sh, tr, zt=1.395, zb=.655, zw=1.120):
    from mathutils import Vector; import sculpt; b = sh + tr; T = tree(b); ab = b.W[:, ARM_].sum(1); T2 = tree(b.only(ab[b.T].max(1) < .25)); nu, nz = 19, 36; G = np.zeros((nz, nu, 3)); near = lambda A: b.W[[np.argmin(((b.X - p) ** 2).sum(1) + 9 * (ab > .3)) for p in A]].copy()
    for i in range(nz):
        z = zt - (zt - zb) * i / (nz - 1); hw = np.interp(z, (zb, 1.02, 1.105, 1.17, zt), (.215, .197, .184, .170, .116))
        for j in range(nu): x = (j / (nu - 1) - .5) * 2 * hw; h = T2.ray_cast(Vector((x, -.6, max(z, .83))), Vector((0, 1, 0))); G[i, j] = (x, h[0][1] if h[0] is not None else np.nan, z)
    for i in range(nz): y = G[i, :, 1]; ok = ~np.isnan(y); G[i, :, 1] = np.interp(np.arange(nu), np.nonzero(ok)[0], y[ok]) if ok.any() else G[i - 1, :, 1]
    y = G[..., 1].copy()
    for i in range(1, nz): y[i] = np.minimum(y[i], y[i - 1] + (.0035 if G[i, 0, 2] > .98 else .0006))      # it hangs off his stomach
    for _ in range(6): y[:, 1:-1] = np.minimum(y[:, 1:-1], .25 * y[:, :-2] + .5 * y[:, 1:-1] + .25 * y[:, 2:] + .0004); y[1:-1] = np.minimum(y[1:-1] + .0006, .25 * y[:-2] + .5 * y[1:-1] + .25 * y[2:])
    q = np.linspace(-1, 1, nu); G[..., 1] = y - .009 - .009 * sm(1.24, 1.08, G[..., 2]) - .007 * np.sin(q * 7 + 1) * np.linspace(0, 1, nz)[:, None] ** 2; A = G.reshape(-1, 3); F = np.array([t for i in range(nz - 1) for j in range(nu - 1) for a, c, d, e in [(i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j + 1, i * nu + j + 1)] for t in ((a, c, d), (a, d, e))]); uv = np.array([(j / (nu - 1), 1 - i / (nz - 1)) for i in range(nz) for j in range(nu)]); W = near(A); up = W[:, LEGS + ARM_].sum(1); W[:, LEGS + ARM_] = 0; W[:, BI['hips']] += up; z = A[:, 2]; lw = .78 * sm(.99, .78, z); lf = sm(-.13, .13, A[:, 0]); W *= (1 - lw)[:, None]; W[:, BI['thighL']] += lw * lf; W[:, BI['thighR']] += lw * (1 - lf); out = Part(A, F, uv[F].astype(float), W)
    def string(P, n, w=.0105, lift=.005, on=True):
        P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], n); q = np.array([np.interp(t, L, P[:, i]) for i in range(3)]).T
        for _ in range(2): q[1:-1] = (q[:-2] + q[1:-1] + q[2:]) / 3
        if on:
            for i in range(n):                                                  # flat on his shirt, all the way round
                c = np.array([0, .0, q[i][2]]); d = q[i] - c; d /= np.linalg.norm(d) or 1; h = T2.ray_cast(Vector(c + d * .5), Vector(-d)) if q[i][2] < 1.36 else T.find_nearest(Vector(q[i])); hp = np.array(h[0] if h[0] is not None else q[i]); hn = np.array(h[1]) if h[0] is not None else d; hn = hn * (np.sign(hn @ (hp - c)) or 1); q[i] = hp + hn * lift
            for _ in range(2): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        a, f = sculpt.tube(q, np.c_[np.full(n, w), np.full(n, .0022)], 6, (1, 1, 1))[:2]; f = np.array([t for u in f for t in ((u[0], u[1], u[2]), (u[0], u[2], u[3])) if len(set(map(int, t))) == 3]); a = np.asarray(a); W = near(a); W[:, ARM_] = 0; W[W.sum(1) < .01, BI['spine']] = 1; return Part(a, f, np.full((len(f), 3, 2), .05), W / W.sum(1, keepdims=True))
    r_ = int(round((zt - 1.128) / (zt - zb) * (nz - 1)))
    for s, p in ((-1, G[r_, 0]), (1, G[r_, -1])): a = np.linspace(np.arctan2(abs(p[0]), -p[1]), math.pi, 14); out = out + string([(s * math.sin(k) * .2, -math.cos(k) * .2, p[2] + (zw - p[2]) * sm(0, .5, (k - a[0]) / (math.pi - a[0]))) for k in a], 26) + string([(s * .112, G[0, -1 if s > 0 else 0, 1], zt - .006), (s * .108, -.03, 1.52), (s * .086, .05, 1.555), (0, .075, 1.560)], 20)
    h = T2.ray_cast(Vector((0, .5, zw)), Vector((0, -1, 0))); by = (h[0][1] if h[0] is not None else .12) + .008
    for s in (1, -1): out = out + string([(0, by, zw), (s * .022, by + .008, zw + .016), (s * .050, by + .010, zw + .014), (s * .060, by + .010, zw - .004), (s * .040, by + .008, zw - .012), (0, by + .002, zw)], 14, .007, on=False) + string([(0, by + .002, zw), (s * .014, by + .008, zw - .030), (s * (.022 if s > 0 else .030), by + .006, zw - (.105 if s > 0 else .080))], 10, .008, on=False)      # and a bow, tied by feel
    return out
def paint_dell(parts):
    import cloth as C; from PIL import Image, ImageDraw, ImageFont; n = 2048; A = 'Male_Adult_14'; names = [A] * 3; at, g, hit, src = C.sheet([parts[k][0] for k in ('coat', 'trousers', 'shoes')], names, n, lambda g, q: reach_(q)); L = C.lum(src); f, seam = C.folds(L); w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2); P = at[..., :3]; y, x = np.mgrid[0:n, 0:n] / n
    arm = at[..., 4] > .5; col_ = (P[..., 2] > 1.47) & (g == 0); a = x * np.where(arm, 1.05, 1.16) + .0006 * C.noise(n, 60, 3); b = np.where(arm, at[..., 3], np.where(col_, y * 1.1, P[..., 2])) + .0006 * C.noise(n, 60, 4); ln = lambda q, p, w: np.exp(-(((q / p) % 1 - .5) * p / w) ** 2); k1, k2 = np.maximum(ln(a, .046, .0016), ln(b, .046, .0016)), np.maximum(ln(a + .023, .046, .0013), ln(b + .023, .046, .0013))
    sh = C.hx('#bab5a6') * np.ones((n, n, 1)); sh = sh * (1 - .62 * k1[..., None]) + C.hx('#4f6272') * .62 * k1[..., None]; sh = sh * (1 - .50 * k2[..., None]) + C.hx('#8a5a44') * .50 * k2[..., None]; sh = sh * (np.clip(f, .5, 1.4) ** 1.1 * (1 + .03 * w1 + .02 * w2))[..., None]
    lo = C.gf(np.where(g == 1, L, 0), 60) / np.maximum(C.gf((g == 1) * 1., 60), .02); t = np.clip((C.gf(L, 1.6) / np.maximum(lo, .1) - .55) / .85, 0, 1); tr = C.ramp(t * .9 + .05 + .01 * w2, [(0, '#2f271f'), (.40, '#51443a'), (.75, '#6b5c4d'), (1, '#8a7a66')]); belt = C.gf(((g == 1) & (P[..., 2] > .985) & (L < .27)).astype(np.float32), 1.0)[..., None]; tr = tr * (1 - belt) + C.hx('#2d211a') * (.7 + 1.6 * L)[..., None] * belt
    so = C.ramp(np.clip(L * 1.7, 0, 1), [(0, '#1d1613'), (.35, '#46332a'), (.75, '#755845'), (1, '#a5886d')]); c = C.brushed(np.choose(np.clip(g, 0, 2)[..., None], [sh, tr, so]).astype(np.float32), 3, 1.8); k = np.choose(np.clip(g, 0, 2), [np.clip(seam, .55, 1.3), np.clip(seam, .55, 1.3), np.clip(seam, .6, 1.3)]); C.save(C.bleed(c * k[..., None], hit), 'd_coat', 90); C.bumps(C.relief(g, names), 'd_coat_n', 1024, 1.0, 1.); C.hands(A, 'd_skin', '#d9a88f', '#c27a66', 512, HANDS)
    m = 1024; im = Image.new('RGB', (m, m), '#46574a'); dr = ImageDraw.Draw(im); dr.rectangle((8, 8, m - 9, m - 9), outline='#334036', width=6); dr.rectangle((210, 560, 815, 860), outline='#36443a', width=7); dr.line((512, 560, 512, 860), fill='#36443a', width=6); dr.text((512, 190), "Dell's", font=ImageFont.truetype(HERE + '/../reenie-beanie.ttf', 150), fill='#d8cfb4', anchor='mm'); c = np.asarray(im).astype(np.float32) / 255; q = np.clip(C.noise(m, 22, 51) * .5 - .1, 0, 1)[..., None]; c = c * (1 - .07 * q) + C.hx('#8a7a5c') * .07 * q; fo = 1 + .022 * C.noise(m, 40, 54) + .015 * C.noise(m, 14, 55); h_ = .40 * C.noise(m, 46, 54) + .08 * C.noise(m, 16, 55) + .02 * C.noise(m, 1.2, 56); c = C.brushed(c * fo[..., None], 3, 1.6); C.save(c, 'd_tee', 86); gy, gx = np.gradient(h_); nn = np.dstack([-gx * 9, gy * 9, np.ones((m, m))]); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); C.save(nn * .5 + .5, 'd_tee_n', 80, 512)
SK, PARTS, OVER = globals()[WHO]() if FOUR else kids.dress(WHO)
if PAINT: globals()['paint_' + WHO](PARTS) if FOUR else [kids.paint(WHO, reach_, p) for p in (False, True) if not p or 'pj' in kids.KIDS[WHO]]
# ---- the rest is the same for everybody: size, bones, head
for p in {id(p): p for p, _ in PARTS.values()}.values(): p.X = p.X * K
J = {n: v * K for n, v in SK.J.items()}; H = J['head']
from sculpt import *; import real; from mathutils.bvhtree import BVHTree; from scipy.interpolate import CubicSpline
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new('w'); armt = bpy.data.armatures.new('rig'); A = bpy.data.objects.new('rig', armt); bpy.context.collection.objects.link(A); OB = []
def link(o): o.parent = A; md = o.modifiers.new('a', 'ARMATURE'); md.object = A; OB.append(o)
def add(n, v, faces, uv, W, mat, col=None, nrm=None):
    """uv: for each corner of each face"""
    ck = [[i for i in range(len(q)) if q[i] not in q[:i]] for q in np.asarray(faces).tolist()]; faces = [[int(q[i]) for i in k] for q, k in zip(np.asarray(faces).tolist(), ck)]; uv = np.concatenate([np.asarray(u, float)[k] for u, k in zip(uv, ck)])
    me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(), [], faces); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, np.float32).reshape(-1)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes = True; me.materials.append(m)
    c = np.ones((len(v), 3)) if col is None else np.broadcast_to(np.asarray(col, float), (len(v), 3)); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if not b.inputs['Base Color'].links: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    for k, bn in enumerate(W[0]):
        w = W[1][:, k]; i = np.nonzero(w > .01)[0]
        if len(i): g = o.vertex_groups.new(name=bn); [g.add([int(x)], float(w[x]), 'REPLACE') for x in i]
    if nrm is not None: me.normals_split_custom_set_from_vertices(np.asarray(nrm).tolist())
    link(o); print(f'{n:8} {len(v)} corners, {sum(len(p.vertices) - 2 for p in me.polygons)} tris'); return o
add.link = link
def twisty(W, X):
    """an arm turns about itself little by little: the top of it hardly, the wrist all the way"""
    n = BONES + ['shoL', 'shoR', 'ftwL', 'ftwR']; W = np.c_[W, np.zeros((len(W), 4))]
    for i, S in enumerate('LR'):
        for a, b, k, own, up in (('uarm', 'farm', (.75, .10), len(BONES) + i, 1), ('farm', 'hand', (.20, .85), len(BONES) + 2 + i, 0)): d = J[b + S] - J[a + S]; t = ((X - J[a + S]) @ d) / (d @ d); s = sm(k[1], k[0], t) if up else sm(k[0], k[1], t); s = 1 - sm(k[1], k[0], t) if up else s; w = W[:, BI[a + S]].copy(); W[:, own] = w * s; W[:, BI[a + S]] = w * (1 - s)
    return n, W
for n, (p, mat) in PARTS.items(): add(n, p.X, p.T, p.UV, twisty(p.W, p.X), P_ + mat, p.col, p.normals())
class Body_: pass
def rim_(p):
    if not hasattr(p, 'rim'): return None
    q = p.X[p.rim] - H; a = np.arctan2(q[:, 0], .018 - q[:, 1]); o = np.argsort(a); a, z = a[o], q[o, 2]; return lambda x: np.interp(x, np.r_[a - TAU, a, a + TAU], np.r_[z, z, z])
B = Body_(); B.J = J; HD = real.Head(B, WHO, add, [(p.X, p.T) for p in OVER], rim_(OVER[0])); HD.save(); eye = {S: H + HD.eye[S] for S in 'LR'}; back, sh = .10, J['uarmL'][2]
if WHO == 'josie':                                                            # her backpack: olive canvas, worn leather
    cv = PARTS['coat'][0]; tq = cv.W[:, TRUNK + [BI['clavL'], BI['clavR']]].sum(1); tr = cv.only(tq[cv.T].min(1) > .35); tree_ = tree(tr); OLV, LEA, INK, BRS = hexc('#6d6448'), hexc('#5e3c25'), hexc('#2a241e'), hexc('#a8884e'); zc = J['chest'][2] - .070
    hitb = lambda x, z: tree_.ray_cast(Vector((x, .6, z)), Vector((0, -1, 0)))[0][1]; up, lo = np.mean([hitb(x, zc + .13) for x in (-.07, 0, .07)]), np.mean([hitb(x, zc - .14) for x in (-.07, 0, .07)]); back = max(hitb(x, zc + z) for x in (-.08, 0, .08) for z in (-.12, 0, .12)); tilt = np.clip(math.atan2(up - lo, .27) * .35, -.12, .12); print('back', round(back, 3), 'tilt', round(math.degrees(tilt), 1))
    c0 = np.array([0, back + .050, zc]); G = Puppet('pack'); bg = Clay(); bg.add(rbox(c0, (.120, .058, .158), .045), OLV); bg.add(ell(c0 + [0, .024, -.02], (.115, .058, .137)), OLV, .03); bg.tint(rbox(c0 + [0, 0, -.134], (.3, .3, .044)), LEA, .004); bg.add(rbox(c0 + [0, .064, -.056], (.088, .028, .070), .024), OLV * .92, .008); bg.add(rbox(c0 + [0, .032, .112], (.113, .060, .053), .03), OLV * .96, .004)
    for x in (-.048, .048): bg.add(rbox(c0 + [x, .093, .052], (.011, .008, .050), .004), LEA, .003)
    v, f, c = bg.mesh(c0 - [.17, .11, .21], c0 + [.17, .15, .21], .0085, 3000); G.add((v, f, uv_box(v, f, 6), c), 'canvas', 'pack')
    for x in (-.048, .048): y = max(p[1] for p in v if abs(p[0] - c0[0] - x) < .012 and abs(p[2] - c0[2] - .018) < .012); G.add(tube([[x + a_, y + .003, c0[2] + .016 + b_] for a_, b_ in ((-.012, -.009), (.012, -.009), (.012, .009), (-.012, .009), (-.012, -.009))], [.0022] * 5, 5, BRS), 'metal', 'pack')
    G.add(tube([c0 + p for p in ([-.022, -.01, .150], [-.019, -.006, .170], [0, -.004, .176], [.019, -.006, .170], [.022, -.01, .150])], [(.007, .003)] * 5, 6, LEA, ex=(0, 1, 0)), 'canvas', 'pack')
    Rt = rotm(-tilt, 0, 0); tip = lambda q: (np.asarray(q) - c0) @ Rt.T + c0; w3 = np.maximum(cv.W[:, ARM_].sum(1), 0); ENDS = []
    def on(o, d): h = tree_.ray_cast(Vector(o), Vector(d)); return np.array(h[0]) if h[0] is not None else None
    for s in (1, -1):                                                         # a strap is a taut band: it lies on the shoulder, runs down the chest, and goes back under the arm to the foot of the pack
        gd = [tip([s * .062, back + .012, zc + .135])]
        for a in np.radians(np.arange(28, 212, 6)): u = np.array([0, np.cos(a), np.sin(a)]); x = s * np.interp(a, [.5, 1.3, 2.2, 3.6], [.078, .102, .106, .100]); q = on(np.array([x, .035, sh - .045]) + u * .4, -u); gd += [q] if q is not None else []
        for k in np.linspace(.12, 1, 16): a = np.interp(k, [0, .45, 1], [math.radians(38), math.radians(88), math.radians(150)]); u = np.array([s * np.sin(a), -np.cos(a), 0]); z = np.interp(k, [0, 1], [gd[-1][2] if k < .13 else z0, zc - .118]); z0 = gd[-1][2] if k < .13 else z0; q = on(np.array([0, .015, z]) + u * .5, -u); gd += [q] if q is not None else []
        gd.append(tip([s * .104, back + .022, zc - .125])); gd = np.array(gd); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(gd, axis=0), axis=1))]; t = np.linspace(0, 1, 56); g0 = np.stack([np.interp(t * L[-1], L, gd[:, i]) for i in range(3)], 1); pts = g0.copy(); top = int(np.argmin(np.abs(np.arange(56) - 30)))
        for it in range(260):
            pts[1:-1] += .5 * ((pts[:-2] + pts[2:]) / 2 - pts[1:-1]); pts[1:-1, 0] += .25 * (g0[1:-1, 0] - pts[1:-1, 0]) * (t[1:-1] < .55); pts[1:-1, 2] += .15 * (g0[1:-1, 2] - pts[1:-1, 2]) * (t[1:-1] >= .5); ups = []
            for i in range(56): h = tree_.find_nearest(Vector(pts[i])); o, n = np.array(h[0]), np.array(h[1]); n = n * np.sign(n @ (o - [0, .02, o[2] - .06]) or 1); d = (pts[i] - o) @ n; pts[i] += n * max(0, .0042 - d) if 1 < i < 54 else 0; ups.append(n)
        ups = np.array(ups); far = max((pts[i] - np.array(tree_.find_nearest(Vector(pts[i]))[0])) @ ups[i] for i in range(4, 50)); print('strap lies', round(far * 1000, 1), 'mm off at most')
        for _ in range(3): ups[1:-1] = ups[:-2] + 2 * ups[1:-1] + ups[2:]; ups /= np.linalg.norm(ups, axis=1, keepdims=True)
        w = np.interp(t, [0, .56, .62, 1], [.0165, .0165, .0085, .0085]); G.add(tube(pts, np.c_[w, np.where(t < .59, .0036, .0024)], 8, np.array([OLV * .9 if q < .59 else LEA for q in t]), (6, 6), ex=np.cross(ups, np.gradient(pts, axis=0))), 'canvas', 'STRAP'); G.parts[-1] = tuple(G.parts[-1]); ENDS.append(pts[[0, -1]])
    for v, f, u, c, m, w, *_ in G.parts:
        if 'STRAP' in w: ii = np.array([np.argmin(((cv.X - p) ** 2).sum(1) + 9 * (w3 > .5)) for p in v]); W_ = cv.W[ii].copy(); W_[:, ARM_] = 0; W_ /= W_.sum(1, keepdims=True); e = np.min([np.linalg.norm(v - q, axis=1) for E_ in ENDS for q in E_], axis=0); k = sm(.075, .015, e)[:, None]; WW = (BONES + ['pack'], np.c_[W_ * (1 - k), k])   # its ends are sewn to the pack
        else: WW = (['pack'], np.ones((len(v), 1))); v = tip(v)
        add(m, v, f, np.asarray(u, float), WW, m, np.asarray(c))
if WHO in ('zach', 'dell'):                                                    # glasses: big square ones for him, little round ones low on the nose for the other
    Z = WHO == 'zach'; P = HD.P; nose = P[P[:, 1].argmin()]; RG = 24; q_ = np.linspace(0, TAU, RG + 1)[:-1]; et = H + np.array([0, HD.ear[1] - .004, HD.ear[2] - .004]); ex = HD.ear[0] - .010; FC = hexc('#3a2417') if Z else hexc('#8f8258'); th = (.0030, .0024) if Z else (.0012, .0012); hx, hz_ = (.0285, .0225) if Z else (.0205, .0165); pw_ = 3.4 if Z else 2.2; dr_ = -.004 if Z else -.011; YF = H[1] + nose[1] + (.012 if Z else .008)
    def ring(s): sg = 1 if s == 'L' else -1; c = np.cos(q_); d = np.sin(q_); x = np.sign(c) * np.abs(c) ** (2 / pw_) * hx; z = np.sign(d) * np.abs(d) ** (2 / pw_) * hz_; x = x * (1 + .05 * np.sign(z) * (np.abs(z) / hz_)); X = eye[s][0] + sg * .0015 + x; return np.c_[X, YF + .55 * (np.abs(X) - .018).clip(0) ** 1.35 * 1.6, eye[s][2] + dr_ + z]
    addh = lambda n, p, m: add(n, p[0], p[1], np.full((len(p[1]), len(p[1][0]), 2), .3), (['head'], np.ones((len(p[0]), 1))), m, np.asarray(p[3]))
    for s, sg in (('L', 1), ('R', -1)):
        R_ = ring(s); Rc = np.vstack([R_, R_[:2]]); addh('frame', tube(Rc, np.tile(th, (len(Rc), 1)), 6, FC, capA=False, capB=False), 'metal'); cen = R_.mean(0) + [0, -.0012, 0]; lv = np.vstack([R_, cen]); lf = np.array([(i, (i + 1) % RG, RG) for i in range(RG)]); luv = np.c_[(lv[:, 0] - cen[0]) / hx * .5 + .5, (lv[:, 2] - cen[2]) / hz_ * .5 + .5]; add('lens', lv, lf, luv[lf], (['head'], np.ones((len(lv), 1))), 'lens')
        o = R_[np.argmax(R_[:, 0] * sg + .25 * (R_[:, 2] - R_[:, 2].mean()))]; E_ = np.array([sg * (ex + .004), et[1], et[2] - (0 if Z else .004)]); addh('frame', tube(np.array([o, o + [sg * .004, .008, .001], o * .5 + E_ * .5 + [sg * .0045, 0, .001], E_, E_ + [-sg * .001, .014, -.010], E_ + [-sg * .003, .020, -.024]]), np.array([(.0020, .0030)] * 6 if Z else [(.0011, .0011)] * 6), 6, FC), 'metal')
    a, b = ring('R'), ring('L'); br = np.array([a[np.argmax(a[:, 0])], [0, YF - .0025, eye['L'][2] + dr_ + .004], b[np.argmin(b[:, 0])]]); addh('frame', tube(np.array([np.interp(np.linspace(0, 1, 7), (0, .5, 1), br[:, i]) for i in range(3)]).T, np.tile((.0016, .0026) if Z else (.0011, .0011), (7, 1)), 6, FC), 'metal')
if not FOUR: import era; era.extras(WHO, add, list(OB), H, PARTS['body'][0], hexc)      # hats, bands, what hangs round a neck
# ---- soft shade where things meet
for o in OB: o.hide_render = o.name.split('.')[0] in real.LOOSE
for o in OB:
    n = o.name.split('.')[0]
    if n in real.LOOSE: continue
    for q in OB: q.hide_render = q.name.split('.')[0] in real.LOOSE + (('body',) if n == 'pj' else ('pj',))      # two sets of clothes: each is shaded without the other
    md = o.modifiers[0]; md.show_render = md.show_viewport = False; real.shade(o, bake_ao, H, .16 if n in ('skin', 'hands') else .26, .62 if n in ('skin', 'hands') else .50); md.show_render = md.show_viewport = True
for o in OB: o.hide_render = False
# ---- bones: where the artists had them, lying as the artists laid them, so that their animations fit
par = dict(PAR) | {'hips': 'root', 'pack': 'chest', 'hairL': 'head', 'hairR': 'head', 'hairB': 'head', 'eyeL': 'head', 'eyeR': 'head', 'jaw': 'head'}
for S in 'LR': par |= {'sho' + S: 'clav' + S, 'ftw' + S: 'farm' + S}
JO = dict(J) | {'root': np.zeros(3), 'jaw': H + real.HINGE, 'pack': np.array([0, back, sh]), 'hairL': H + [.085, 0, .02], 'hairR': H + [-.085, 0, .02], 'hairB': H + [0, .08, .02], 'eyeL': eye['L'], 'eyeR': eye['R']}; RO = {n: np.eye(3) for n in JO} | dict(SK.R)
for S in 'LR': JO['sho' + S], RO['sho' + S] = JO['uarm' + S], RO['uarm' + S]; JO['ftw' + S], RO['ftw' + S] = JO['farm' + S], RO['farm' + S]
bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT')
for n, p in JO.items(): b = armt.edit_bones.new(n); b.head = Vector(p); b.tail = Vector(p) + Vector((0, .05, 0)); m = Matrix(RO[n].tolist()).to_4x4(); m.translation = Vector(p); b.matrix = m; b.length = .05
for n, p in par.items(): armt.edit_bones[n].parent = armt.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); out = os.path.abspath(HERE + '/../../game/assets/' + WHO + '.glb'); export_glb([A], out, export_morph=False, export_attributes=True, export_skins=True, export_influence_nb=4)
import stand; stand.stand(out, J, SK, par, JO, RO, WHO)
