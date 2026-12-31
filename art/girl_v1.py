"""Josie, sixteen, June 1989. Denim jacket borrowed from nobody in particular, striped tee, brown cords,
red hi-tops, orange foam headphones, a mustard backpack with something in it."""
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
DEN, DEND = hexc('#86a6cc'), hexc('#5f7fa8'); GOLD = hexc('#c98f4a'); HAIR, HAIRL = hexc('#6b4124'), hexc('#c48a4c'); CREAM, BRICK = hexc('#f2e6cf'), hexc('#b8402f')
CORD, CORDD = hexc('#8a5a3c'), hexc('#6b4430'); RED = hexc('#c23a2e'); WHITE = hexc('#f4efe2'); MUS, SUEDE = hexc('#e0a030'), hexc('#7a4a2c'); ORANGE = hexc('#f0702a'); STEEL = hexc('#c9ced6'); YEL = hexc('#f2c21f'); BLK = hexc('#2b2a30')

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
    # ---- tee, tucked in
    sz = np.arange(.965, 1.362, .0125); st = np.array([BRICK if int((z - .96) / .025) % 2 else CREAM for z in sz])
    tx, ty = Pchip((.96, 1.03, 1.12, 1.20, 1.27, 1.31, 1.34, 1.365), (.128, .124, .134, .143, .143, .118, .078, .060)), Pchip((.96, 1.03, 1.12, 1.20, 1.27, 1.31, 1.34, 1.365), (.096, .092, .101, .108, .096, .078, .066, .058))
    body_w = P.seg_w([('hips', (0, 0, .88), (0, 0, .95)), ('spine', (0, .005, 1.01), (0, .005, 1.10)), ('chest', (0, .01, 1.17), (0, .01, 1.32))], 3)
    P.add(tube([(0, .010, z) for z in sz], np.c_[tx(sz), ty(sz)], 30, st, (6, 6), capA=False, capB=False, ex=(1, 0, 0)), 'knit', body_w)
    P.add(tube([(.060 * math.sin(a), .010 - .058 * math.cos(a), 1.363 + .010 * math.cos(a - math.pi)) for a in np.linspace(0, TAU + .2, 26)], [.0055] * 26, 6, BRICK, capA=False, capB=False), 'knit', body_w)
    # ---- cords
    leg = Clay(); leg.add(ell((0, .012, .935), (.140, .103, .095)), CORD); leg.add(ell((0, .008, 1.0), (.127, .094, .055)), CORD, .03); leg.cut(rbox((0, 0, 1.06), (.3, .3, .042)), .004)
    for s in (1, -1): leg.add(ell((s * .062, .052, .895), (.072, .066, .080)), CORD, .03)
    for s in (1, -1): leg.add(path([(s * .078, .004, .885), (s * .085, -.004, .68), (s * .087, -.008, .49), (s * .088, .002, .30), (s * .089, .008, .125)], [.083, .070, .056, .053, .053]), CORD, .018)
    rng = np.random.default_rng(3)
    for s in (1, -1):                                        # folds at the knee and where the leg meets the shoe
        for z, yy in ((.52, .045), (.47, .046), (.44, .040), (.20, -.040), (.165, -.044), (.55, -.05)): leg.cut(cap((s * .05, yy * 1.16, z - .008), (s * .12, yy * 1.16, z + .010), .005), .014)
    v, f, c = leg.mesh((-.2, -.14, .09), (.2, .16, 1.03), .0085, 5200)
    c = c * (1 - .18 * np.clip((.25 - v[:, 2]) / .2, 0, 1))[:, None]
    def leg_w(vv):
        o = {}; z = vv[:, 2]; L = np.clip(.5 + vv[:, 0] / .05, 0, 1)
        hip = np.clip((z - .80) / .16, 0, 1); hip = hip * hip * (3 - 2 * hip); shin = np.clip((.535 - z) / .12, 0, 1); shin = shin * shin * (3 - 2 * shin)
        for n, k in (('L', L), ('R', 1 - L)): o['thigh' + n] = k * (1 - hip) * (1 - shin); o['shin' + n] = k * shin
        o['hips'] = hip; return o
    P.add((v, f, uv_box(v, f, 6) , c), 'cord', leg_w)
    P.add(tube([(.1295 * math.sin(a), .008 - .0965 * math.cos(a), 1.004) for a in np.linspace(0, TAU, 41)], [(.017, .0045)] * 41, 6, SUEDE * .8, (6, 6), ex=(0, 0, 1)), 'canvas', 'hips')
    P.add(tube([(x, -.0935, 1.004 + z) for x, z in ((-.022, -.015), (.022, -.015), (.022, .015), (-.022, .015), (-.022, -.015))], [.0032] * 5, 6, hexc('#d9b45a')), 'metal', 'hips')
    # ---- jacket: boxy, open, waistband at the hip. th = angle from the front, towards her left
    Z = np.array([.890, .925, .935, 1.03, 1.13, 1.22, 1.285, 1.322, 1.346, 1.366]); JX = Pchip(Z, (.158, .160, .170, .169, .170, .172, .165, .140, .104, .073)); JY = Pchip(Z, (.123, .125, .133, .131, .130, .128, .115, .098, .083, .072))
    gap = lambda z: np.interp(z, (.89, 1.1, 1.3, 1.37), (.62, .52, .46, .55))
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
        rr = Pchip(kt, (.040, .0545, .0525, .0475, .046, .047))(t) * (1 + .045 * np.sin(np.arange(19) * 2.4 + s))
        P.add(tube(pp, np.c_[rr, rr * .97], 14, np.array([mix(DEN, DEND, .25 + .3 * (i % 2)) for i in range(19)]), (5, 5), capA=False, capB=False), 'denim', aw)
        o = mix(el, wr, .80); P.add(turned(o, d, [(.050, .040), (.050, .052), (.046, .056), (0, .057), (-.004, .053), (0, .050)], 16, [DEND * .5, DEN * 1.15, DEN * 1.2, DEN * 1.2, DEN * 1.1, DEND], (6, 6)), 'denim', 'farm' + n)
        P.add(stitches([o + d * .010 + rotm(0, 0, 0) @ np.array([math.cos(q) * .058, math.sin(q) * .058, -d[0] / d[2] * math.cos(q) * .058]) for q in np.linspace(0, TAU, 26)], 24, .0065, .0011, GOLD, jitter=.05), 'felt', 'farm' + n)
        fa = [mix(el, wr, .84), mix(el, wr, .95), wr, wr + d * .012]; P.add(tube(fa, [(.028, .032), (.024, .029), (.021, .027), (.021, .027)], 12, SKIN, (3, 3)), 'plaster', P.seg_w([('farm' + n, el, wr - d * .01), ('hand' + n, wr + d * .01, wr + d * .08)], 6))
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
    pack(P, jk, body_w); phones(P, jk, body_w)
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

def phones(P, jk, bw):
    a = np.linspace(-2.35, 2.35, 30); R = lambda q: np.array([math.sin(q) * .094, .020 + math.cos(q) * .088, 1.400 - .030 * (1 - math.cos(q)) * .55 - .004]); P.add(tube([R(q) for q in a], [(.0065, .0014)] * 30, 6, STEEL, ex=(0, 0, 1)), 'metal', bw)
    for s in (1, -1):
        e = R(s * 2.35) + [s * .004, -.004, -.012]; d = np.array([-s * .55, -.80, .18]); d /= np.linalg.norm(d); P.add(turned(e, d, [(-.014, .010), (-.013, .019), (-.004, .021), (-.002, .024)], 14, [BLK] * 4), 'metal', bw)
        P.add(turned(e, d, [(-.003, .024), (-.001, .031), (.007, .0335), (.014, .031), (.017, .022), (.0165, 0)], 16, [ORANGE * .8, ORANGE, ORANGE, ORANGE, ORANGE * .95, ORANGE * .9], (9, 9)), 'felt', bw)
    c = np.array([-.158, -.045, .965]); r = rotm(0, 0, -.35); wk = Clay(); wk.add(rbox(c, (.016, .042, .056), .009, r), YEL); wk.tint(rbox(c + [0, 0, .05], (.03, .06, .014), .002, r), BLK, .002); v, f, col = wk.mesh(c - .08, c + .08, .0055, 700); P.add((v, f, uv_box(v, f, 4), col), 'plaster', 'hips')
    P.add(tube([c + [-.017, -.006, .02] + r @ np.array([0, y, z]) for y, z in ((-.026, -.05), (.026, -.05), (.026, -.012), (-.026, -.012), (-.026, -.05))], [.0022] * 5, 5, BLK), 'plaster', 'hips')
    w = [c + [0, -.02, .055], (-.150, -.095, 1.05), (-.105, -.130, 1.15), (-.082, -.128, 1.26), R(-2.35) + [0, -.012, -.028]]; k = np.linspace(0, 1, 18); from scipy.interpolate import CubicSpline; P.add(tube(CubicSpline(np.linspace(0, 1, 5), w)(k), [.0021] * 18, 5, BLK), 'metal', bw)

def hair(P):
    hr = Clay(); top = HC + np.array([0, .02, .045]); hr.add(ell(top + [0, .004, -.004], (.131, .139, .121)), HAIR); hr.add(ell(HC + [0, .070, -.085], (.098, .062, .130)), HAIR * .8, .03)
    for c_, r_ in face.OPENING: hr.cut(ell(HC + c_, r_), .012, HAIR * .7)
    rng = np.random.default_rng(5)
    def lock(a, r0, r1, z1, w, seed, wave=.013, sh=.5):
        g = np.random.default_rng(seed); d = np.array([math.sin(a), math.cos(a), 0]); t = np.array([math.cos(a), -math.sin(a), 0]); q = np.linspace(0, 1, 9); ph = g.uniform(0, TAU); pts, rs = [], []
        for k in q:
            z = np.interp(k, (0, .16, 1), (.095, .035, z1)); r = np.interp(k, (0, .16, .5, .85, 1), (.095, r0, r0 * 1.03, r1, r1 * 1.01)); lat = wave * math.sin(ph + k * TAU * 1.35) * min(1, k * 2.5); rad = .4 * wave * math.cos(ph + k * TAU * 1.35) * min(1, k * 2.5)
            pts.append(HC + [0, .018, 0] + d * [r + rad, (r + rad) * 1.0, 0] + t * lat + [0, 0, z]); rs.append(w * np.interp(k, (0, .15, .6, .9, 1), (.75, 1, .95, .55, .12)))
        hr.add(path(pts, rs), mix(HAIR, HAIRL, float(np.clip(g.normal(sh, .30), .0, 1.))), .0055)
    for i in range(17): a = math.radians(-112 + 224 * i / 16); lock(a, .128, .128 - .012 * math.cos(a), -.235 + .02 * math.sin(i * 2.1) - .02 * math.cos(a), .030, i, sh=.22)
    for i in range(22): a = math.radians(-124 + 248 * i / 21) + rng.normal(0, .03); lock(a, .145, .150 + rng.uniform(-.012, .012), -.19 + rng.uniform(-.055, .055), .0195 + rng.uniform(-.003, .003), 40 + i, .021, .50)
    for i in range(13): a = math.radians(-116 + 232 * i / 12) + rng.normal(0, .06); lock(a, .154, .163 + rng.uniform(-.01, .016), -.13 + rng.uniform(-.06, .05), .0135, 80 + i, .024, .68)
    for s in (1, -1):                                       # what falls in front of the ear, on her chest
        for j, (x, y, z1, w) in enumerate(((.108, -.052, -.20, .019), (.120, -.025, -.235, .022), (.098, -.072, -.135, .013))):
            q = np.linspace(0, 1, 9); pts = [HC + [s * (np.interp(k, (0, .2, .5, 1), (.070, x, x * 1.10, x * .98)) + .010 * math.sin(k * 8 + j * 2)), np.interp(k, (0, .2, 1), (-.045, y, y - .012)) + .006 * math.cos(k * 8 + j), np.interp(k, (0, .2, 1), (.128, .055, z1))] for k in q]; hr.add(path(pts, [w * v for v in (.7, .9, 1, 1, .95, .9, .75, .5, .1)]), mix(HAIR, HAIRL, .45 + .15 * j), .008)
    px = .022                                               # parted a little to her left; the fringe swings away from it like curtains
    for s, xs in ((1, ((.046, .070, .012), (.074, .098, -.004), (.094, .112, -.030))), (-1, ((-.020, -.052, .034), (-.048, -.078, .014), (-.074, -.098, -.004), (-.092, -.112, -.032)))):
        for j, (xm, xe, ze) in enumerate(xs):
            b = 1 - .30 * (xm / .1) ** 2; pts = [HC + [px + s * .006, -.036, .152], HC + [mix(px, xm, .55), -.090 * b, .134], HC + [xm, -.122 * b, .098], HC + [mix(xm, xe, .6), -.121 * b, .055 + ze * .3], HC + [xe, -.108 * b, .015 + ze]]
            hr.add(path(pts, [.011, .017, .0170, .012, .003]), mix(HAIR, HAIRL, .38 + .13 * ((j * 2 + (s > 0)) % 3)), .008)
    tc = HC + [0, .176, .086]                                # half of it tied up at the back
    for i in range(7): a = TAU * i / 7; hr.add(path([tc + [0, -.03, 0], tc + [math.cos(a) * .018, .018, math.sin(a) * .016], tc + [math.cos(a) * .034, .034, math.sin(a) * .02 - .040], tc + [math.cos(a) * .036 + .008 * math.sin(i), .028, math.sin(a) * .012 - .105 - .02 * math.cos(i * 2)], tc + [math.cos(a) * .024, .022, -.155 - .015 * (i % 3)]], [.016, .020, .021, .017, .003]), mix(HAIR, HAIRL, .35 + .3 * (i % 3) / 2), .008)
    v, f, c = hr.mesh(HC - [.23, .22, .33], HC + [.23, .26, .22], .0056, 13000)
    along = lambda q: np.c_[(q - HC)[:, :2] / np.linalg.norm((q - HC)[:, :2], axis=1)[:, None] * .7 * np.clip((q[:, 2] - HC[2] - .05) / .06, 0, 1)[:, None], -np.ones(len(q))]
    u = uv_flow(v, f, along, np.arctan2(v[:, 0], -(v[:, 1] - HC[1])), 4, 5.2, 2.6, lambda q, n: (np.abs(q - HC) < [.09, .09, .1]).all(1))
    tip = np.clip((-.02 - (v[:, 2] - HC[2])) / .22, 0, 1)[:, None]; c = mix(c, HAIRL * 1.1, .35 * tip)
    def hw(vv):
        q = vv - HC; k = np.clip((-.035 - q[:, 2]) / .13, 0, 1) * .85; a = np.arctan2(q[:, 0], q[:, 1]); b = np.exp(-(a / .8) ** 2); l = np.where(a > 0, 1, 0) * (1 - b); r = np.where(a <= 0, 1, 0) * (1 - b); return {'head': 1 - k, 'hairB': k * b, 'hairL': k * l, 'hairR': k * r}
    P.add((v, f, u, c), 'hair', hw)
    sc = [tc + [math.cos(a) * .029, .006 + .005 * math.sin(a * 5), math.sin(a) * .027] for a in np.linspace(0, TAU + .25, 34)]; P.add(tube(sc, 0.0135 + .004 * np.sin(np.arange(34) * 2.2), 7, RED, (8, 8), capA=False, capB=False), 'felt', 'head')

if __name__ == '__main__':
    reset(); world_color((1, 1, 1), 1); P = build(); arm = P.build(ao_dist=.16, ao_floor=.40, soft={'face_josie': .55, 'eye_josie': .8})
    export_glb([arm], os.path.join(ASSETS, 'josie.glb'), export_skins=True)
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/josie.blend')
    L = dict(body=[((0, -3.4, 1.0), (0, 0, .82), 60), ((2.6, 2.3, 1.2), (0, 0, .82), 60), ((-3.4, 0, 1.0), (0, 0, .82), 60)], head=[((0, -1.2, 1.5), (0, 0, 1.44), 70), ((.85, -.85, 1.5), (0, 0, 1.44), 70), ((.5, 1.2, 1.6), (0, .05, 1.38), 60)])
    for k in L if len(sys.argv) < 2 else sys.argv[1:]:
        for i, (cam, look, lens) in enumerate(L[k]): studio(cam, look, lens, 600, 900 if k == 'body' else 640, f'{PREV}/{k}{i}.png', 20, '#6b7590')
