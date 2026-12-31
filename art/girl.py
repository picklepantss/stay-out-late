"""Josie, sixteen, June 1989. Big auburn curls and curly bangs, a denim vest with the sleeves cut off, a pink satin shirt,
stonewashed jeans turned up at the ankle, red hi-tops, a mustard backpack with something in it."""
import sys
from sculpt import *
from scipy.interpolate import PchipInterpolator as Pchip
import face
from face import SKIN, BLUSH
HC = face.HC; HN = np.array([0, -.006, 1.482]); SC = np.array([.775, .80, .83])
def H(p):
    """from the space the face was sculpted in, onto a longer, older head"""
    q = np.asarray(p, float) - HC; z = q[..., 2]; z = np.where(z < -.02, -.02 + (z + .02) * 1.07, z); return HN + np.stack([q[..., 0], q[..., 1], z], -1) * SC
class Girl(Puppet):
    hm = False
    def bone(s, n, head, parent=None): super().bone(n, H(head) if s.hm else head, parent)
    def add(s, part, mat, w, **k):
        super().add(part, mat, w, **k)
        if s.hm: p = s.parts[-1]; s.parts[-1] = (H(p[0]), *p[1:])
DEN, DEND = hexc('#5b7390'), hexc('#34465c'); GOLD = hexc('#c98f4a'); HAIR, HAIRL = hexc('#3d2018'), hexc('#8a5236'); PINK, PINKD = hexc('#f7b6b4'), hexc('#d3808a'); FRAY = hexc('#dfe6ea'); CREAM, BRICK = hexc('#f2e6cf'), hexc('#b8402f')
CORD, CORDD = hexc('#86a0ba'), hexc('#5a7592'); RED = hexc('#c23a2e'); WHITE = hexc('#f4efe2'); MUS, SUEDE = hexc('#a98550'), hexc('#7a4a2c'); ORANGE = hexc('#f0702a'); STEEL = hexc('#c9ced6'); YEL = hexc('#f2c21f'); BLK = hexc('#2b2a30')

def build(name='josie'):
    P = Girl(name); B = P.bone
    B('root', (0, 0, 0)); B('hips', (0, 0, .90), 'root'); B('spine', (0, .005, 1.00), 'hips'); B('chest', (0, .01, 1.15), 'spine'); B('neck', (0, .02, 1.345), 'chest'); B('head', (0, .014, 1.395), 'neck')
    for s, n in ((1, 'L'), (-1, 'R')):
        B('uarm' + n, (s * .146, .012, 1.312), 'chest'); B('farm' + n, (s * .200, .016, 1.075), 'uarm' + n); B('hand' + n, (s * .232, -.008, .862), 'farm' + n)
        B('thigh' + n, (s * .080, 0, .885), 'hips'); B('shin' + n, (s * .086, -.006, .475), 'thigh' + n); B('foot' + n, (s * .088, .010, .085), 'shin' + n); B('toe' + n, (s * .092, -.085, .022), 'foot' + n)
    B('pack', (0, .12, 1.25), 'chest')
    P.hm = True; face.bones(B)
    for n, x, y in (('hairL', .115, .0), ('hairR', -.115, .0), ('hairB', 0, .12)): B(n, HC + [x, y, -.055], 'head')
    # ---- head
    h = Clay(); h.add(ell(HC + [0, .037, .040], (.113, .102, .106)), SKIN)
    for s in (1, -1): h.add(ell(HC + [s * .106, .014, -.012], (.012, .020, .030), rotm(0, 0, s * .4)), mix(SKIN, BLUSH, .35), .012)
    v, f, c = h.mesh(HC - [.17, .17, .15], HC + [.17, .17, .18], .0068, 900); P.add((v, f, uv_box(v, f, 3), c), 'plaster', 'head')
    face.build(P, HAIR, HAIRL)
    hair(P)
    P.hm = False
    # ---- neck
    zz = np.array([1.27, 1.31, 1.34, 1.36, 1.38, 1.40, 1.42, 1.45]); nr = np.interp(zz, (1.27, 1.33, 1.38, 1.45), (.075, .054, .048, .050))
    P.add(tube([(0, .022 - .010 * (z - 1.27) / .18, z) for z in zz], nr, 16, np.array([SKIN * (.93 if z < 1.39 else .80) for z in zz]), (3, 3)), 'plaster', P.seg_w([('chest', (0, .02, 1.2), (0, .02, 1.31)), ('neck', (0, .02, 1.345), (0, .015, 1.385)), ('head', (0, .014, 1.41), (0, .01, 1.5))], 4))
    # ---- satin shirt, tucked in and a little too big
    sz = np.r_[np.arange(.965, 1.30, .012), np.arange(1.30, 1.35, .008)]
    tx, ty = Pchip((.96, 1.0, 1.05, 1.12, 1.20, 1.27, 1.31, 1.34, 1.365), (.126, .134, .137, .138, .146, .144, .120, .084, .066)), Pchip((.96, 1.0, 1.05, 1.12, 1.20, 1.27, 1.31, 1.34, 1.365), (.094, .103, .105, .105, .112, .099, .082, .072, .064))
    body_w = P.seg_w([('hips', (0, 0, .88), (0, 0, .95)), ('spine', (0, .005, 1.01), (0, .005, 1.10)), ('chest', (0, .01, 1.17), (0, .01, 1.32))], 3)
    def sh(th, z, off=0.):
        fo = .0042 * math.sin(th * 9 + z * 30 + 1.5 * math.sin(z * 24)) * np.clip((1.24 - z) / .16, 0, 1) + .0022 * math.sin(th * 17 - z * 60); fo *= .35 + .65 * min(1, abs(th) / .16) if abs(th) < 3 else 1
        return np.array([math.sin(th) * (tx(z) + off + fo), .010 - math.cos(th) * (ty(z) + off + fo), z])
    vn = lambda z: .50 * np.clip((z - 1.288) / .050, 0, 1)
    P.add(sheet(lambda u, v: (lambda z: sh(vn(z) + (TAU - 2 * vn(z)) * u, z))(np.interp(v, np.linspace(0, 1, len(sz)), sz)), 73, len(sz), lambda u, v: mix(PINK, PINKD, float(np.clip(.22 + .30 * math.sin(u * TAU * 9 + v * 11), 0, 1))), (4, 2)), 'satin', body_w)
    P.add(sheet(lambda u, v: (lambda z, th: [math.sin(th) * (tx(z) - .007), .010 - math.cos(th) * (ty(z) - .007), z])(1.20 + .165 * v, (u - .5) * 1.9), 13, 12, lambda u, v: SKIN * (.96 - .10 * (abs(u - .5) > .3)), (.4, .5)), 'plaster', body_w)
    for sg in (1, -1): P.add(tube([sh(sg * vn(z), z, .0015) for z in np.linspace(1.282, 1.346, 12)], [.0042] * 14, 6, PINK), 'satin', body_w)
    pz = np.linspace(.968, 1.292, 26); P.add(sheet(lambda u, v: sh((u - .5) * .21, np.interp(v, np.linspace(0, 1, 26), pz), .0035 - .0030 * abs(2 * u - 1) ** 6), 7, 26, PINK * 1.06, (.5, 3)), 'satin', body_w)
    for sg in (1, -1): P.add(stitches([sh(sg * .085, z, .0040) for z in pz], 44, .0055, .0007, PINKD, jitter=.03), 'felt', body_w)
    for z in np.linspace(1.0, 1.278, 6): q = sh(0, z, .0032); P.add(turned(q, (0, -1, .05), [(0, .0062), (.0022, .0062), (.0030, .0048), (.0022, .0030), (.0022, 0)], 12, [hexc('#f6e3df')] * 5), 'plaster', body_w)
    # its collar, laid out over the vest's
    for sg in (1, -1):
        def cl_(u, v, d=0.):
            th = .30 + (math.pi - .30) * u; pt = np.clip(1 - u / .30, 0, 1); w = v; r_ = np.interp(w, (0, .22, .42, 1), (.056, .059, .068, .098 + .020 * pt)); z = np.interp(w, (0, .22, .42, 1), (1.350, 1.392, 1.400, 1.374 - .046 * pt)) - .034 * max(0, math.cos(th)) ** 1.5
            t2 = th + sg * 0 + (.30 * pt * w); return np.array([sg * math.sin(t2) * r_ * 1.05, .012 - math.cos(t2) * r_ * 1.0, z - d])
        a_ = sheet(cl_, 22, 7, lambda u, v: mix(PINK, PINKD, .10 + .35 * (v < .3)), (2, .6)); b_ = flip(sheet(lambda u, v: cl_(u, v, .0035), 22, 7, PINKD, (2, .6))); a_, b_ = (a_, b_) if sg > 0 else (flip(a_), flip(b_)); P.add(a_, 'satin', body_w); P.add(b_, 'satin', body_w)
        P.add(tube([cl_(q, 1., .0015) for q in np.linspace(0, 1, 26)] , [.0026] * 26, 5, PINK * .96), 'satin', body_w); P.add(tube([cl_(0, q, .0015) for q in np.linspace(.3, 1, 7)], [.0026] * 7, 5, PINK * .96), 'satin', body_w)
    # ---- jeans, stonewashed
    leg = Clay(); leg.add(ell((0, .012, .935), (.140, .103, .095)), CORD); leg.add(ell((0, .008, 1.0), (.127, .094, .055)), CORD, .03); leg.cut(rbox((0, 0, 1.06), (.3, .3, .042)), .004)
    for s in (1, -1): leg.add(ell((s * .062, .052, .895), (.072, .066, .080)), CORD, .03)
    for s in (1, -1): leg.add(path([(s * .078, .004, .885), (s * .085, -.004, .68), (s * .087, -.008, .49), (s * .088, .002, .30), (s * .089, .008, .125)], [.083, .070, .056, .053, .053]), CORD, .018)
    rng = np.random.default_rng(3)
    for s in (1, -1):                                        # folds at the knee and where the leg meets the shoe
        for z, yy in ((.52, .045), (.47, .046), (.44, .040), (.20, -.040), (.165, -.044), (.55, -.05)): leg.cut(cap((s * .05, yy * 1.16, z - .008), (s * .12, yy * 1.16, z + .010), .005), .014)
    v, f, c = leg.mesh((-.2, -.14, .09), (.2, .16, 1.03), .0085, 5200)
    c = mix(c, CORDD, np.clip(.55 * np.abs(v[:, 0:1]) / .13 - .10 + .25 * np.sin(v[:, 2:3] * 70 + v[:, 0:1] * 40) * (v[:, 2:3] < .56), 0, .8)); c = mix(c, hexc('#c3d2de'), .42 * np.exp(-((v[:, 2:3] - .66) / .15) ** 2) * np.clip(-v[:, 1:2] / .06, 0, 1))
    def leg_w(vv):
        o = {}; z = vv[:, 2]; L = np.clip(.5 + vv[:, 0] / .05, 0, 1)
        hip = np.clip((z - .80) / .16, 0, 1); hip = hip * hip * (3 - 2 * hip); shin = np.clip((.535 - z) / .12, 0, 1); shin = shin * shin * (3 - 2 * shin)
        for n, k in (('L', L), ('R', 1 - L)): o['thigh' + n] = k * (1 - hip) * (1 - shin); o['shin' + n] = k * shin
        o['hips'] = hip; return o
    P.add((v, f, uv_box(v, f, 6) , c), 'denim', leg_w)
    for s in (1, -1):
        o = np.array([s * .089, .008, .128]); P.add(turned(o, (0, 0, 1), [(.050, .050), (.050, .0585), (.044, .0615), (.004, .0625), (-.002, .0590), (.002, .050)], 18, [CORDD * .6, hexc('#c8d8e6'), hexc('#d3e0ea'), hexc('#c8d8e6'), hexc('#b9ccdc'), CORDD], (5, 5)), 'denim', 'shin' + ('L' if s > 0 else 'R'))
    P.add(tube([(.1295 * math.sin(a), .008 - .0965 * math.cos(a), 1.004) for a in np.linspace(0, TAU, 41)], [(.017, .0045)] * 41, 6, SUEDE * .8, (6, 6), ex=(0, 0, 1)), 'canvas', 'hips')
    P.add(tube([(x, -.0935, 1.004 + z) for x, z in ((-.022, -.015), (.022, -.015), (.022, .015), (-.022, .015), (-.022, -.015))], [.0032] * 5, 6, hexc('#d9b45a')), 'metal', 'hips')
    # ---- vest: a jacket that lost its sleeves to the kitchen scissors. open, waistband at the hip. th = angle from the front, towards her left
    Z = np.array([.890, .925, .935, 1.03, 1.13, 1.22, 1.285, 1.322, 1.346, 1.366]); JX = Pchip(Z, (.152, .154, .163, .161, .162, .163, .160, .140, .106, .075)); JY = Pchip(Z, (.119, .121, .129, .127, .127, .127, .116, .100, .086, .076))
    gap = lambda z: np.interp(z, (.89, 1.1, 1.3, 1.37), (.74, .60, .52, .66))
    def jk(th, z, off=0.):
        fo = .0045 * math.sin(th * 7 + z * 22) * np.clip((1.30 - z) / .2, 0, 1) + .003 * math.sin(th * 13 - z * 40) * np.clip((1.12 - z) / .1, 0, 1); 
        if z < .93: fo *= .3
        return np.array([math.sin(th) * (JX(z) + off + fo), .012 - math.cos(th) * (JY(z) + off + fo) + .022 * max(0, -math.cos(th)) * np.clip((1.02 - z) / .1, 0, 1), z])
    zs = np.array([.890, .908, .926, .936, .96, 1.0, 1.04, 1.08, 1.12, 1.16, 1.20, 1.235, 1.265, 1.29, 1.31, 1.328, 1.342, 1.355, 1.366])
    def js(off): return lambda u, v: (lambda z: jk(gap(z) + (TAU - 2 * gap(z)) * u, z, off))(np.interp(v, np.linspace(0, 1, len(zs)), zs))
    def jc(u, v):
        z = np.interp(v, np.linspace(0, 1, len(zs)), zs); th = u * TAU; w = .30 * (z < .93) + .25 * (.5 + .5 * math.sin(th * 7 + z * 22)); worn = .35 * math.exp(-((z - 1.33) / .02) ** 2); return mix(mix(DEN, DEND, w), DEN * 1.25, worn)
    P.add(sheet(js(0), 56, len(zs), jc, (7, 3.2)), 'denim', body_w)
    P.add(flip(sheet(js(-.006), 46, len(zs), DEND * .75, (7, 3.2))), 'denim', body_w)
    for e in (0, 1):                                        # front bands with copper buttons
        ed = [js(.002)(e, v) for v in np.linspace(0, 1, 24)]; P.add(tube(ed, [.0062] * 24, 6, DEND * .9), 'denim', body_w)
        s = 1 if e == 0 else -1
        for z in np.linspace(.91, 1.30, 6): q = jk(s * (gap(z) + .10), z, .004); nrm = q - [0, .012, z]; nrm /= np.linalg.norm(nrm); P.add(turned(q, nrm, [(0, .0075), (.0035, .0075), (.005, .005), (.0045, 0)], 9, [GOLD] * 4), 'metal', body_w)
        P.add(stitches([jk(s * (gap(z) + .19), z, .0025) for z in np.linspace(.94, 1.33, 40)], 44, .0065, .0011, GOLD, jitter=.05), 'felt', body_w)
        for dz in (0, 1):                                   # chest pocket: flap and a stitched outline
            c0 = s * (.50 + .52)
            P.add(flip(sheet(lambda u, v: jk(c0 + (u - .5) * .50, 1.222 - v * (.030 + .012 * (1 - abs(2 * u - 1))), .0055 + .004 * v), 9, 4, mix(DEN, DEND, .3), (.6, .3))), 'denim', body_w) if dz == 0 else P.add(stitches([jk(c0 + a * .22, z, .0025) for a, z in [(-1, 1.215), (-.92, 1.12), (0, 1.095), (.92, 1.12), (1, 1.215)] for _ in (0,)], 34, .0065, .0011, GOLD, jitter=.05), 'felt', body_w)
        P.add(stitches([jk(s * (gap(z) + .85 - .25 * (1.21 - z)), z, .0025) for z in np.linspace(.94, 1.09, 14)], 18, .0065, .0011, GOLD, jitter=.05), 'felt', body_w)
    for z in (.931, 1.262):
        a0 = gap(z) + .2 if z < 1 else gap(z) + .15; P.add(stitches([jk(a, z, .0025) for a in np.linspace(a0, TAU - a0, 60)], 84, .0065, .0011, GOLD, jitter=.05), 'felt', body_w)
    # collar
    def col(u, v):
        th = .50 + (TAU - 1.0) * u; pt = 1 - abs(2 * u - 1); w = np.interp(v, (0, .35, .5, 1), (0, .5, .62, 1)); 
        r = np.interp(v, (0, .3, .5, .75, 1), (.069, .070, .080, .100, .112 + .012 * (pt < .16))); z = np.interp(v, (0, .3, .5, .75, 1), (1.356, 1.384, 1.389, 1.374, 1.350 - .022 * max(0, 1 - pt / .2))) - .018 * max(0, math.cos(th)); return np.array([math.sin(th) * r * 1.02, .014 - math.cos(th) * r * .98, z])
    P.add(sheet(col, 34, 7, lambda u, v: mix(DEN, DEND, .1 + .5 * (v < .4)), (3, .5)), 'denim', body_w); P.add(flip(sheet(lambda u, v: col(u, v) - [0, 0, .004], 34, 7, DEND * .8, (3, .5))), 'denim', body_w)
    # ---- sleeves, turned back once, and hands
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, wr = np.array([s * .138, .012, 1.312]), np.array([s * .200, .016, 1.075]), np.array([s * .232, -.008, .862]); d = (wr - el) / np.linalg.norm(wr - el)
        aw = P.seg_w([('chest', (s * .06, .01, 1.30), (s * .105, .01, 1.315)), ('uarm' + n, sh + [s * .012, 0, -.02], el), ('farm' + n, el, wr)], 7)
        t = np.linspace(0, 1, 19); key = np.array([sh + [-s * .035, 0, .012], sh + [-s * .006, 0, -.004], mix(sh, el, .5), el, mix(el, wr, .5), mix(el, wr, .86)]); kt = (0, .10, .33, .60, .82, 1); pp = np.stack([Pchip(kt, key[:, k])(t) for k in range(3)], -1)
        ts = np.linspace(0, 1, 27); pp = np.stack([Pchip(kt, key[:, k])(ts) for k in range(3)], -1); cutn = int(np.searchsorted(ts, .755)); pp = pp[:cutn]; q_ = np.arange(cutn)
        rr = Pchip(kt, (.036, .0480, .0500, .0470, .0480, .050))(ts[:cutn])
        def fold(i, a): return .0032 * math.sin(a * 5 + i * .9 + s) + .0026 * math.sin(a * 3 - i * 1.7) + .0030 * math.sin(i * 2.3 + a)
        T_, N_, B_ = frames(pp); P.add(sheet(lambda u, v: (lambda i, a: pp[i] + (N_[i] * math.cos(a) + B_[i] * math.sin(a)) * (rr[i] + fold(i, a) * min(1, i / 4)))(round(v * (cutn - 1)), u * TAU), 22, cutn, lambda u, v: mix(PINK, PINKD, float(np.clip(.22 + 60 * -fold(round(v * (cutn - 1)), u * TAU), 0, 1))), (1.6, 2), closed=True), 'satin', aw)
        o = mix(el, wr, .36)                                 # rolled up, and the roll is coming undone
        P.add(sheet(lambda u, v: (lambda a, k: o + d * np.interp(k, range(9), (-.006, -.026, -.030, -.022, -.002, .018, .030, .030, .022)) + (N_[-1] * math.cos(a) + B_[-1] * math.sin(a)) * (np.interp(k, range(9), (.046, .049, .054, .0575, .0585, .0580, .054, .046, .036)) + .0022 * math.sin(a * 4 + k * .8 + s) + .0014 * math.sin(a * 9 - k)) + d * .004 * math.sin(a + s))(u * TAU, v * 8), 24, 9, lambda u, v: mix(PINK * 1.05, PINKD, float(np.clip(.15 + .35 * math.sin(u * TAU * 4 + v * 7 + s), 0, 1)) if v < .8 else .8), (1.6, .5), closed=True), 'satin', 'farm' + n)
        # the armhole of the vest: a rough edge, whitened, with threads hanging from it
        def rim(a, off=0., dn=0.): 
            c_ = mix(sh, el, .10) + [-s * .004, 0, .006]; dd = np.array([s * .80, 0, -.60]); e1 = np.array([0, 1., 0]); e2 = np.cross(dd, e1); return c_ + e1 * math.cos(a) * (.0635 + off) + e2 * math.sin(a) * (.0655 + off) + dd * (.004 * math.sin(a * 3) + dn)
        aw2 = P.seg_w([('chest', (s * .05, .01, 1.22), (s * .115, .01, 1.325)), ('uarm' + n, sh + [s * .035, 0, -.05], el)], 6); an = np.linspace(0, TAU, 33)
        P.add(sheet(lambda u, v: rim(u * TAU, .003 * math.sin(v * math.pi) - .004 * (1 - v), -.030 + .036 * v), 32, 4, lambda u, v: mix(DEN, DEND, .5 - .5 * v), (3, .4), closed=True), 'denim', aw2); P.add(tube([rim(a, .001, .006) for a in an], [(.0032 + .0010 * math.sin(i * 2.7)) for i in range(33)], 6, mix(DEN, FRAY, .65), capA=False, capB=False), 'denim', aw2)
        rg_ = np.random.default_rng(31 + int(s)); th_ = []
        for _ in range(70): a = rg_.uniform(0, TAU); b = rim(a, .001, .006); ln = rg_.uniform(.004, .013); dr = np.array([s * .8, 0, -.7]) + rg_.normal(0, .45, 3); th_.append(tube([b, b + dr * ln * .5, b + dr * ln + [0, 0, -.25 * ln]], [.0007, .0006, .0003], 3, FRAY * rg_.uniform(.7, 1)))
        P.add(merge(th_), 'felt', aw2)
        fa = [mix(el, wr, .30), mix(el, wr, .48), mix(el, wr, .68), mix(el, wr, .86), wr, wr + d * .012]; P.add(tube(fa, [(.0345, .037), (.033, .036), (.0285, .033), (.0235, .029), (.021, .027), (.021, .027)], 14, SKIN, (3, 3)), 'plaster', P.seg_w([('farm' + n, el, wr - d * .01), ('hand' + n, wr + d * .01, wr + d * .08)], 6))
        hd = Clay(); hc = wr + d * .050; sk2 = mix(SKIN, BLUSH, .22)
        hd.add(ell(hc, (.0145, .034, .044)), SKIN); hd.add(cap(wr - d * .006, hc, .0165, .018), SKIN, .016)
        for i, y in enumerate((-.0255, -.0085, .0085, .0245)):
            L = (.066, .075, .070, .054)[i]; a = hc + d * .030 + [0, y, 0]; b = a + d * L * .42 + [-s * .004, y * .08, 0]; e = b + d * L * .33 + [-s * .012, 0, 0]; g_ = e + d * L * .22 + [-s * .013, 0, 0]
            hd.add(path([a, b, e, g_], [.0092, .0086, .0077, .0064]), sk2, .005)
        hd.add(path([hc + [0, -.022, .020], hc + [-s * .008, -.045, -.004], hc + [-s * .013, -.052, -.028], hc + [-s * .015, -.050, -.045]], [.0125, .0108, .0090, .0072]), sk2, .008)
        v, f, c = hd.mesh(hc - [.06, .09, .14], hc + [.06, .06, .08], .0042, 1300); P.add((v, f, uv_box(v, f, 3), c), 'plaster', 'hand' + n)
        if s < 0:                                           # a watch, and friendship bracelets on the other wrist
            P.add(tube([wr - d * .004 + rotm(0, 0, 0) @ np.array([math.cos(q) * .0245, math.sin(q) * .0300, -d[0] / d[2] * math.cos(q) * .0245]) for q in np.linspace(0, TAU + .2, 20)], [(.007, .0026)] * 20, 6, BLK, capA=False, capB=False, ex=(0, 0, 1)), 'canvas', 'farm' + n); P.add(ball(wr - d * .004 + [s * .026, 0, 0], (.004, .012, .012), hexc('#9fd0c0'), 12, 6), 'metal', 'farm' + n)
        else:
            for k, cc in enumerate(('#e2574a', '#f2c84b', '#3fa7a0')): P.add(tube([wr - d * (.010 - .008 * k) + np.array([math.cos(q) * .0238, math.sin(q) * .0294, -d[0] / d[2] * math.cos(q) * .0238 + .002 * math.sin(q * 2 + k)]) for q in np.linspace(0, TAU + .2, 20)], [.0028] * 20, 5, hexc(cc), capA=False, capB=False), 'felt', 'farm' + n)
        shoe(P, s, n)
    k0 = len(P.parts); pack(P, jk, body_w); c0 = np.array([0, .160, 1.180])
    for i in range(k0, len(P.parts)):
        q = P.parts[i]
        if 'pack' in q[5]: P.parts[i] = (c0 + (q[0] - [0, .140, 1.180]) * [.84, .80, .84], *q[1:])
    walkman(P)
    return P

def shoe(P, s, n):
    fx = s * .090; up = Clay(); up.add(ell((fx, .018, .050), (.036, .046, .046)), RED); up.add(cap((fx, .012, .055), (fx, .016, .150), .038, .041), RED, .016); up.add(ell((fx + s * .003, -.070, .040), (.0385, .082, .032)), RED, .026)
    up.add(ell((fx + s * .003, -.118, .034), (.0365, .036, .026)), WHITE, .003); up.cut(cap((fx, .014, .150), (fx, .014, .2), .034), .004, WHITE * .7); up.cut(rbox((fx, 0, -.02), (.2, .3, .034), .001), .002)
    up.add(ell((fx, -.018, .120), (.017, .030, .050), rotm(-.5)), WHITE * .95, .006)
    def fw(v):
        t = np.clip((-.055 - v[:, 1]) / .05, 0, 1); k = np.clip((v[:, 2] - .085) / .05, 0, 1); return {'toe' + n: t, 'shin' + n: k * .8, 'foot' + n: np.clip(1 - t - k * .8, 0, 1)}
    v, f, c = up.mesh((fx - .06, -.17, -.0), (fx + .06, .08, .165), .0052, 2200); P.add((v, f, uv_box(v, f, 6), c), 'canvas', fw)
    so = Clay(); so.add(rbox((fx, .012, .016), (.0385, .054, .0155), .010), WHITE); so.add(ell((fx + s * .002, -.080, .016), (.0425, .080, .020)), WHITE, .02); so.cut(rbox((fx, 0, -.05), (.2, .3, .050), .001), .001); so.cut(rbox((fx, 0, .080), (.2, .3, .050), .001), .002)
    v, f, c = so.mesh((fx - .06, -.18, -.004), (fx + .06, .08, .05), .0055, 900); c = np.where((np.abs(v[:, 2] - .021) < .0035)[:, None], RED, c); P.add((v, f, uv_box(v, f, 4), c), 'plaster', fw)
    for i in range(5):                                      # laces, crossing
        y = -.090 + i * .017; z = .073 + i * .0155 + max(0, i - 2) * .006; w = .017 - i * .0008; P.add(tube([(fx - w, y, z - .006), (fx, y - .003, z + .0035), (fx + w, y + .004, z - .005)], [.0028] * 3, 5, WHITE), 'felt', fw)
    P.add(turned((fx + s * .0385, .004, .120), (s, 0, 0), [(-.002, .016), (.0025, .016), (.003, .012), (.003, 0)], 14, [WHITE, WHITE, hexc('#34538c'), hexc('#34538c')]), 'canvas', 'shin' + n)

def pack(P, jk, bw):
    c0 = np.array([0, .218, 1.135]); bg = Clay(); bg.add(rbox(c0, (.148, .078, .195), .055), MUS); bg.add(ell(c0 + [0, .030, -.02], (.140, .072, .165)), MUS, .03); bg.tint(rbox(c0 + [0, 0, -.165], (.3, .3, .055)), SUEDE, .004)
    bg.add(rbox(c0 + [0, .082, -.065], (.108, .034, .088), .028), MUS * .94, .008); bg.tint(rbox(c0 + [0, .1, -.150], (.3, .1, .022)), SUEDE, .004)
    for z in (.075, .062): bg.cut(cap(c0 + [-.12, .105, z], c0 + [.12, .105, z], .0035), .006)
    v, f, c = bg.mesh(c0 - [.18, .12, .23], c0 + [.18, .17, .23], .0085, 3600); rng = np.random.default_rng(1); P.add((v, f, uv_box(v, f, 6), c), 'canvas', 'pack')
    zp = [c0 + [math.sin(a) * .149 * .9, .010 + .020 * abs(math.cos(a)), .10 + math.cos(a) * .102] for a in np.linspace(-1.9, 1.9, 26)]; P.add(tube(zp, [.0042] * 26, 6, BLK), 'metal', 'pack')
    P.add(tube([c0 + [x, .120, -.012] for x in np.linspace(-.085, .085, 9)], [.0036] * 9, 6, BLK), 'metal', 'pack'); P.add(path_tab(c0 + [.075, .124, -.014]), 'metal', 'pack')
    P.add(tube([c0 + [-.030, -.02, .185], c0 + [-.028, -.015, .225], c0 + [0, -.012, .236], c0 + [.028, -.015, .225], c0 + [.030, -.02, .185]], [(.010, .004)] * 5, 6, SUEDE, ex=(0, 1, 0)), 'canvas', 'pack')
    pins = [((-.055, .1125, -.045), .017, '#e5e0d2', '#c23a2e'), ((-.020, .1165, -.052), .012, '#3aa39b', '#f2e6cf'), ((.030, .1165, -.075), .015, '#2b2a30', '#f2c21f'), ((.065, .1100, .045), .016, '#e58aa8', '#fff3da')]
    for p, r, a, b in pins: P.add(turned(c0 + p, (0, 1, .02), [(-.004, r), (.0025, r), (.0042, r * .62), (.0046, 0)], 14, [hexc(a), hexc(a), hexc(b), hexc(b)]), 'plaster', 'pack')
    kc = c0 + [.10, .118, -.03]; P.add(tube([kc, kc + [.004, .006, -.03], kc + [.006, .004, -.055]], [.002] * 3, 5, STEEL), 'metal', 'pack'); P.add(ball(kc + [.007, .004, -.070], (.016, .014, .017), hexc('#e58aa8'), 10, 8), 'felt', 'pack')   # a troll, near enough
    P.add(tube([kc + [.007, .004, -.056], kc + [.004, .002, -.040], kc + [.0, .0, -.022]], [.010, .012, .001], 7, hexc('#3fd0d8')), 'hair', 'pack')
    for s in (1, -1):
        pa = [(2.72, 1.322), (2.45, 1.352), (1.95, 1.361), (1.40, 1.357), (1.02, 1.332), (.86, 1.29), (.80, 1.23), (.82, 1.16), (.95, 1.09), (1.25, 1.035), (1.7, 1.005), (2.2, .99), (2.6, .985)]
        from scipy.interpolate import CubicSpline; t = np.linspace(0, 1, 40); k = np.linspace(0, 1, len(pa)); A, Zz = CubicSpline(k, [p[0] for p in pa])(t), Pchip(k, [p[1] for p in pa])(t)
        pts = np.array([jk(s * a, z, .010) for a, z in zip(A, Zz)]); cen = np.array([[0, .012, z - .06 * (z > 1.3)] for z in Zz]); up = pts - cen; w = np.where(t < .62, .021, .0115)
        T_ = np.gradient(pts, axis=0); ex = np.cross(up, T_); P.add(tube(pts, np.c_[w, np.where(t < .62, .0075, .003)], 8, np.array([MUS * .92 if q < .62 else BLK * 1.6 for q in t]), (6, 6), ex=ex), 'canvas', bw)
        P.add(tube(pts[23:27], [(.024, .009)] * 4, 6, BLK, ex=ex[23:27]), 'metal', bw)
def path_tab(p): return tube([p, p + [0, .004, -.012], p + [0, .003, -.022]], [(.003, .002), (.005, .002), (.004, .002)], 6, STEEL)

def walkman(P):
    c = np.array([-.158, -.045, .965]); r = rotm(0, 0, -.35); wk = Clay(); wk.add(rbox(c, (.016, .042, .056), .009, r), YEL); wk.tint(rbox(c + [0, 0, .05], (.03, .06, .014), .002, r), BLK, .002); v, f, col = wk.mesh(c - .08, c + .08, .0055, 700); P.add((v, f, uv_box(v, f, 4), col), 'plaster', 'hips')
    P.add(tube([c + [-.017, -.006, .02] + r @ np.array([0, y, z]) for y, z in ((-.026, -.05), (.026, -.05), (.026, -.012), (-.026, -.012), (-.026, -.05))], [.0022] * 5, 5, BLK), 'plaster', 'hips')

def hair(P):
    """what is under it: one dark shape, close to the head. what you see: some three hundred locks of strands, each one curled"""
    hr = Clay(); top = HC + np.array([0, .02, .045]); hr.add(ell(top + [0, .006, -.002], (.134, .138, .124)), HAIR); hr.add(ell(HC + [0, .070, -.085], (.112, .066, .130)), HAIR * .7, .03)
    for s in (1, -1): hr.add(ell(HC + [s * .118, .020, -.070], (.030, .055, .105)), HAIR * .7, .03)
    for c_, r_ in face.OPENING: hr.cut(ell(HC + c_, r_), .012, HAIR * .5)
    v, f, c = hr.mesh(HC - [.23, .22, .30], HC + [.23, .26, .22], .0085, 3000)
    along = lambda q: np.c_[(q - HC)[:, :2] / np.linalg.norm((q - HC)[:, :2], axis=1)[:, None] * .7 * np.clip((q[:, 2] - HC[2] - .05) / .06, 0, 1)[:, None], -np.ones(len(q))]
    u = uv_flow(v, f, along, np.arctan2(v[:, 0], -(v[:, 1] - HC[1])), 4, 5.2, 2.6, lambda q, n: (np.abs(q - HC) < [.09, .09, .1]).all(1))
    def hw(vv):
        q = vv - HC; k = np.clip((-.035 - q[:, 2]) / .13, 0, 1) * .85; a = np.arctan2(q[:, 0], q[:, 1]); b = np.exp(-(a / .8) ** 2); l = np.where(a > 0, 1, 0) * (1 - b); r = np.where(a <= 0, 1, 0) * (1 - b); return {'head': 1 - k, 'hairB': k * b, 'hairL': k * l, 'hairR': k * r}
    P.add((v, f, u, c * .62), 'hair', hw)
    rng = np.random.default_rng(12); out = []
    def lock(pts, w, curl, turns, col, n=15, roll=0., tipup=0.):
        """a ribbon of strands along pts, wound round that line more and more towards its end"""
        k = np.linspace(0, 1, len(pts)); q = np.linspace(0, 1, n); C_ = Pchip(k, np.array(pts, float), axis=0)(q); T = np.gradient(C_, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O = C_ - (HC + [0, .015, .0]); O[:, 2] = np.where(O[:, 2] > 0, O[:, 2] * 1.0, O[:, 2] * .2); O -= T * (O * T).sum(1)[:, None]; O /= np.linalg.norm(O, axis=1)[:, None]; S_ = np.cross(T, O); ph = rng.uniform(0, TAU); sg = rng.choice((-1, 1)); a = ph + sg * turns * TAU * q ** 1.15; amp = curl * np.clip(q * 1.9, 0, 1) * (1 - .25 * q); L = C_ + S_ * (np.cos(a) * amp)[:, None] + O * ((np.sin(a) * amp * .85) + tipup * q ** 3)[:, None]
        r_ = roll + .32 * np.cos(a) * np.clip(q * 2, 0, 1); X = S_ * np.cos(r_)[:, None] - O * np.sin(r_)[:, None]; ww = w * np.interp(q, (0, .12, .5, 1), (.72, 1, 1, .82)); col4 = rng.integers(4); bulge = O * (.16 * w); V = np.stack([L - X * ww[:, None] / 2, L + bulge, L + X * ww[:, None] / 2], 1).reshape(-1, 3); F, U = [], []; m0, m1 = (1 - .985 * q), 0
        for i in range(n - 1):
            for j in (0, 1): F.append((3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3)); x0, x1 = (col4 + .02 + .48 * j) / 4, (col4 + .02 + .48 * (j + 1)) / 4; U.append([(x0, m0[i]), (x1, m0[i]), (x1, m0[i + 1]), (x0, m0[i + 1])])
        dep = np.clip((np.linalg.norm((L - HC)[:, :2], axis=1) - .13) / .06, 0, 1); cc = np.repeat(np.array([mix(col * .78, mix(col, HAIRL, .45), k_) for k_ in np.clip(q * .9 + .15 * np.sin(a), 0, 1)]), 3, 0); out.append((V, np.array(F), np.array(U), cc))
    dirn = lambda a: np.array([math.sin(a), math.cos(a), 0.])          # 0 is the back of her head
    tone = lambda m, sd=.22: mix(HAIR, HAIRL, float(np.clip(rng.normal(m, sd), 0, 1)))
    # three rounds of long hair, each fuller and shorter than the one under it
    for n, r0, r1, z1, sp, w, cu, m, lift in ((36, .136, .166, -.255, .030, .060, .016, .06, .02), (62, .152, .198, -.215, .055, .046, .023, .34, .050), (72, .164, .214, -.130, .070, .038, .026, .55, .075)):
        for i in range(n):
            a = math.radians(-132 + 264 * i / (n - 1)) + rng.normal(0, .06); fr = max(0, -math.cos(a)); d = dirn(a); side = abs(math.sin(a)); R1 = r1 * rng.uniform(.92, 1.10) * (1 - .10 * (1 - side)); R0 = r0 * rng.uniform(.97, 1.04); c0 = HC + [0, .018, 0]; start = c0 + d * rng.uniform(.015, .070) + [0, 0, .172 + lift * .30]; zt = z1 + rng.uniform(-sp, sp) - .03 * (1 - side)
            t_ = np.array([math.cos(a), -math.sin(a), 0]) * rng.normal(0, .018); lock([start, c0 + d * R0 * .90 + [0, 0, .105 + lift * .5], c0 + d * R0 * 1.06 + [0, 0, .030], c0 + d * (R0 * .35 + R1 * .68) + [0, 0, mix(.03, zt, .45)] + t_ * .5, c0 + d * R1 + [0, 0, mix(.03, zt, .78)] + t_, c0 + d * R1 * rng.uniform(.90, 1.10) + [0, 0, zt] + t_ * 1.5], w * rng.uniform(.8, 1.2), cu * rng.uniform(.6, 1.35), rng.uniform(1.1, 2.1), tone(m), 25, tipup=rng.uniform(-.004, .018))
    for i in range(80):                                      # the crown, teased up and let fall every way
        a = rng.uniform(-math.pi, math.pi); d = dirn(a); c0 = HC + [0, .018, 0]; e = rng.uniform(.125, .165); lock([c0 - d * rng.uniform(.0, .05) + [0, 0, .190], c0 + d * .050 + [0, 0, .197 + rng.uniform(-.004, .012)], c0 + d * .122 + [0, 0, .150], c0 + d * (e + .014) + [0, 0, .075 + rng.uniform(-.02, .02)]] if math.cos(a) > -.55 else [c0 - d * .03 + [0, 0, .190], c0 + d * .05 + [0, 0, .194], c0 + d * .10 + [0, 0, .152], c0 + d * .132 + [0, 0, .105]], .036 * rng.uniform(.8, 1.2), .015, rng.uniform(.8, 1.5), tone(.42), 17, tipup=.010)
    for s in (1, -1):                                        # what frames her face and falls on her collar
        for j in range(20):
            k = j / 19; x = .100 + .042 * k + rng.uniform(-.006, .006); y = -.082 + .085 * k; z1 = -.235 + .10 * rng.uniform(0, 1) - .02 * k; lock([HC + [s * .040, -.045 + .03 * k, .162], HC + [s * .088, -.070 + .06 * k, .118], HC + [s * x * 1.04, y, .035], HC + [s * x * 1.12, y - .004, -.060], HC + [s * x * 1.16, y - .022, mix(-.06, z1, .6)], HC + [s * x * rng.uniform(1.0, 1.22), y - .030, z1]], .034 * rng.uniform(.75, 1.2), .019 * rng.uniform(.7, 1.3), rng.uniform(1.2, 2.0), tone(.48), 25, tipup=.010)
    for s in (1, -1):                                        # and the corner between the two, swept back off her temple
        for j in range(15):
            k = j / 14; a = math.pi - s * math.radians(38 + 46 * k + rng.normal(0, 4)); d = dirn(a) * [s * s, 1, 1]; c0 = HC + [0, .018, 0]; z1 = rng.uniform(-.17, .0); lock([c0 + d * .020 + [0, 0, .168], c0 + d * .085 + [0, 0, .176 - .012 * k], c0 + d * .148 + [0, 0, .122], c0 + d * .172 + [s * .012, .010, .045], c0 + d * .176 + [s * .030, .020, mix(.045, z1, .6)], c0 + d * .170 + [s * .044, .026, z1]], .036 * rng.uniform(.75, 1.2), .017 * rng.uniform(.7, 1.3), rng.uniform(1.0, 1.8), tone(.50), 23, tipup=.012)
    # curly bangs: they start back at the crown, come over in a puff, and each ends in a curl of its own
    for lay, (n, zz, puff, wd, m) in enumerate(((15, .058, .0, .030, .15), (20, .048, .012, .024, .42), (20, .054, .026, .021, .62), (11, .036, .018, .016, .55))):
        for i in range(n):
            u_ = -1 + 2 * i / (n - 1) + rng.normal(0, .05); x = .096 * u_; b = math.sqrt(max(.05, 1 - (x / .150) ** 2)); ze = zz - .006 + rng.uniform(-.018, .016) - .022 * abs(u_) ** 3; xe = x * 1.06 + rng.normal(0, .010); yf = -.128 * b - puff * .8
            lock([HC + [x * .45, .022, .188 - 1.6 * x * x], HC + [x * .75, -.060 * b, .186 + puff * .7 - 5.0 * x * x], HC + [x * .95, -.118 * b - puff * .7, .146 + puff * .4 - 2.4 * x * x], HC + [mix(x, xe, .5), yf - .004, .095], HC + [xe, yf - .003, ze]], wd * rng.uniform(.8, 1.2), rng.uniform(.012, .021), rng.uniform(1.2, 2.1), tone(m), 24, tipup=rng.uniform(.004, .020))
    for i in range(16):                                      # and the ones that never did as they were told
        a = rng.uniform(-2.0, 2.0); d = dirn(a); z = rng.uniform(-.10, .13); R_ = .165 if z < .08 else .13; c0 = HC + [0, .018, 0]; lock([c0 + d * R_ * .85 + [0, 0, z + .05], c0 + d * R_ * 1.08 + [0, 0, z + .03], c0 + d * R_ * 1.26 + [0, 0, z - .02], c0 + d * R_ * 1.28 + [0, 0, z - .07]], .022, .012, 1.4, tone(.7), 11, tipup=.012)
    v, f, u, c = merge(out); P.add((v, f, u, c), 'haircard', hw)
def comb(ob):
    """light the locks as one head of hair: each leaf's normal leans towards the outside of the whole"""
    me = ob.data; k = [i for i, m in enumerate(me.materials) if m.name == 'haircard'][0]; n = len(me.vertices); N = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3).astype(float); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); m = np.zeros(n, bool)
    for p in me.polygons:
        if p.material_index == k: m[list(p.vertices)] = True
    O = V[m] - (HN + [0, .01, .0]); O[:, 2] *= .7; O /= np.linalg.norm(O, axis=1)[:, None]; q = N[m]; q *= np.sign((q * O).sum(1))[:, None]; q = q * .55 + O * .75; N[m] = q / np.linalg.norm(q, axis=1)[:, None]; me.normals_split_custom_set_from_vertices([tuple(x) for x in N])

if __name__ == '__main__':
    reset(); world_color((1, 1, 1), 1); P = build(); arm = P.build(ao_dist=.16, ao_floor=.40, soft={'face_josie': .55, 'eye_josie': .8, 'haircard': .45, 'satin': .2}); comb(P.ob)
    export_glb([arm], os.path.join(ASSETS, 'josie.glb'), export_skins=True)
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/josie.blend')
    L = dict(body=[((0, -3.4, 1.0), (0, 0, .82), 60), ((2.6, 2.3, 1.2), (0, 0, .82), 60), ((-3.4, 0, 1.0), (0, 0, .82), 60)], head=[((0, -1.2, 1.5), (0, 0, 1.44), 70), ((.85, -.85, 1.5), (0, 0, 1.44), 70), ((.5, 1.2, 1.6), (0, .05, 1.38), 60)], face=[((.12, -.75, 1.50), (0, 0, 1.475), 85)])
    for k in L if len(sys.argv) < 2 else sys.argv[1:]:
        for i, (cam, look, lens) in enumerate(L[k]): studio(cam, look, lens, 600, 900 if k == 'body' else 640, f'{PREV}/{k}{i}.png', 20, '#6b7590')
