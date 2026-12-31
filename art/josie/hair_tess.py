"""Tess's hair: brushed straight back by hand, no comb, into one loose braid over her left shoulder. short bits at the front that will not stay"""
import numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import BF, BG
from hair import nrm, sm, scalp, W_, NT
PT = .014                                                                   # where it parts, a little to her left
def build(B, over, seed=5):
    r = np.random.default_rng(seed); H = B.J['head']; C = np.array([0, -.008, .052]); f = np.array(BF[BG['body']]); v = B.v - H; f = f[(v[f][..., 2].min(1) > -.16) & (np.abs(v[f][..., 0]).max(1) < .12)]
    skull = [list(map(int, q)) for q in f if not (abs(v[q].mean(0)[0]) > .080 and abs(v[q].mean(0)[1]) < .03 and -.02 < v[q].mean(0)[2] < .05)]
    head = BVHTree.FromPolygons([Vector(x) for x in v], skull); coat = BVHTree.FromPolygons([Vector(x) for x in over[0] - H], [list(map(int, q)) for q in over[1]])
    q = v[f]; n = nrm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])); area = np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1) / 2; mid = q.mean(1); n *= np.sign((n * (mid - C)).sum(1))[:, None]; ok = (scalp(mid) > .6) & ((n * nrm(mid - C)).sum(1) > .3); q, n, area, mid = q[ok], n[ok], area[ok], mid[ok]
    G = np.array([.040, .088, -.040]); V, F, U, N, WT, D_ = [], [], [], [], [], []; nv = 0          # where it is gathered, behind her left ear
    def roots(K, want):
        p = area * want(mid); i = r.choice(len(mid), K * 14, p=p / p.sum()); a, b = r.random((2, K * 14, 1)); c = (q[i, 0] * (1 - a) + q[i, 1] * a) * (1 - b) + (q[i, 3] * (1 - a) + q[i, 2] * a) * b; keep = [0]; dm = np.linalg.norm(c - c[0], axis=1)
        while len(keep) < K: k = int(dm.argmax()); keep.append(k); dm = np.minimum(dm, np.linalg.norm(c - c[k], axis=1))
        return c[keep]
    def ribbon(pts, kind, wide, wt, tone, taper=(.75, 1., 1., .55), g0=1., g1=.45, arc=.004, norm=None, turn_=.16):
        nonlocal nv
        pts = np.asarray(pts); m = len(pts); tg = nrm(np.gradient(pts, axis=0)); ow = nrm(pts - (C + [0, .012, -.02])) if norm is None else norm; side = nrm(np.cross(tg, ow)); roll = r.normal(0, turn_); cn = nrm(np.cross(side, tg)); side = side * math.cos(roll) + cn * math.sin(roll); cn = nrm(np.cross(side, tg)); w = W_ * wide * np.interp(np.linspace(0, 1, m), (0, .2, .7, 1), taper); g = np.linspace(g0, g1, m)
        V.append(np.stack([pts - side * w[:, None] / 2 - cn * arc * .5, pts + cn * arc * .5, pts + side * w[:, None] / 2 - cn * arc * .5], 1).reshape(-1, 3)); u = [0, .5, 1.] if r.random() < .5 else [1, .5, 0.]; U.append(np.array([((kind + .015 + .97 * a) / NT, .004 + .992 * z) for z in g for a in u])); N.append(nrm(ow[:, None] * .8 + np.stack([cn - side * .5, cn, cn + side * .5], 1) * .35).reshape(-1, 3)); WT.append(np.repeat(np.array([wt(p, t) for p, t in zip(pts, np.linspace(0, 1, m))]), 3, 0)); D_.append(np.repeat(np.broadcast_to(tone, m), 3))
        for i in range(m - 1):
            for j in range(2): a = nv + i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
        nv += m * 3
    onhead = lambda p, t: (1, 0, 0, 0, 0)
    def comb(p, clear, wide, tone, kind, puff=0., first=.84, sg=None):
        """along her head to where it is gathered"""
        x = p.copy(); pts = [x.copy()]
        for k in range(60):
            d = G - x; L = np.linalg.norm(d)
            if L < .014: break
            h = head.find_nearest(Vector(x), .3); nn = nrm(np.array(h[0]) - C); d = d / L; sg = (1. if p[0] > PT else -1.) if sg is None else sg; fr_ = sm(.01, -.05, p[1]) * sm(.02, .09, p[2]); go = np.linalg.norm(x - p); back = np.array([0, 1., .15]) * sm(.10, .24, L) * 1.1 * (1 - fr_ * sm(.11, .05, go)) + np.array([sg * 1.5, .06, -.24]) * fr_ * sm(.115, .055, go) * 1.6 + np.array([sg * .25, 1.9, .12]) * sm(.045, -.02, x[1]) * sm(.058, .105, go) * (1.25 if sg < 0 else .7) * (fr_ > .02); d = d + back; d -= nn * (d @ nn); x = x + nrm(d) * min(.012, L); h = head.find_nearest(Vector(x), .3); hp = np.array(h[0]); out = nrm(hp - C); t = min(1, (k + 1) / 4); x = hp + out * (.0022 + (.0045 + clear) * t * (.62 + .38 * min(1, k / 10)) * (.55 + .45 * sm(0, .06, L)) + .006 * (1 - sm(0, .05, L))); pts.append(x.copy())
        pts.append(G + r.normal(0, .004, 3)); pts = np.array(pts); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; pts = np.stack([np.interp(np.linspace(0, s[-1], 18), s, pts[:, i]) for i in range(3)], 1)
        for _ in range(9): pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
        for q_ in range(1, len(pts) - 1):                    # evened out, but still on the outside of her head
            h = np.array(head.find_nearest(Vector(pts[q_]), .3)[0]); o_ = nrm(h - C); want = (.0014 if first > .9 else .0040) + (clear + (.0026 if first > .9 else 0)) * min(1, q_ / 4) + (.003 + puff * sm(.0, .06, h[2])) * math.sin(math.pi * min(1, q_ / 11)) ** .8; g_ = (pts[q_] - h) @ o_
            if g_ < want: pts[q_] += o_ * (want - g_)
        pts[2:-2] = (pts[1:-3] + pts[2:-2] * 2 + pts[3:-1]) / 4 + nrm(pts[2:-2] - C) * .0006
        ribbon(pts, kind, wide, onhead, tone * np.interp(np.arange(18), (0, 1, 4), (first, (first + 1) / 2, 1.)), (.62, 1., 1., .55), g1=max(.25, 1 - s[-1] / .36), turn_=.06)
    kd = lambda: int(r.choice((0, 1, 2, 3)))
    fr = lambda m: sm(-.045, -.085, m[:, 1]) + sm(.055, .068, np.abs(m[:, 0])) * (m[:, 1] < .02) * .8
    for p in roots(170, lambda m: 1. + 0 * m[:, 0]): comb(p, r.uniform(.000, .003), r.uniform(1.15, 1.5), .80, kd(), .004)
    for p in roots(230, lambda m: .5 + sm(-.02, -.10, m[:, 1])): comb(p, r.uniform(.003, .0065), r.uniform(.46, .84), r.uniform(.90, 1.06), kd(), .0065)
    # the edge of it, from one ear over her forehead to the other: every lock begins right where hair begins
    edge = []
    for a_ in np.linspace(-1.95, 1.95, 150):
        dr = np.array([math.sin(a_), -math.cos(a_), 0]); best = None
        for z in np.arange(.136, -.02, -.002):
            h = head.ray_cast(Vector(dr * .16 + [0, -.008, z]), Vector(-dr), .2)[0]
            if h is None: continue
            if scalp(np.array([h]) + [[0, 0, .009]])[0] < .35: break
            best = np.array(h)
        if best is not None: edge.append(best)
    for i, p in enumerate(edge):
        for k in range(2 if abs(p[0] - PT) > .022 else 4): sd_ = (1 if p[0] > PT else -1) if k < 2 else (-1 if p[0] > PT else 1); q0 = p + r.normal(0, .0018, 3) - [sd_ * .010 * (abs(p[0] - PT) < .024), 0, 0]; q0 = np.array(head.find_nearest(Vector(q0), .3)[0]); comb(q0, r.uniform(.001, .0055), r.uniform(.34, .60), r.uniform(.94, 1.06), int(r.choice((0, 1, 2, 3, 3, 6))), r.uniform(.004, .0085), .95, sd_)
    for i in range(150): y = -.118 + .095 * r.random() ** 1.3; sd_ = 1 if i % 2 else -1; x_ = PT + sd_ * r.uniform(-.009, .014); h = head.find_nearest(Vector((x_, y, .17 if y > -.05 else .14)), .3); comb(np.array(h[0]), r.uniform(.001, .005), r.uniform(.5, .8), r.uniform(.92, 1.04), kd(), r.uniform(.003, .007), .84, sd_)
    for i in range(64): y = -.100 + .135 * i / 63; sg = 1 if i % 2 else -1; h = head.find_nearest(Vector((PT - sg * .007, y, .17 if y > -.05 else .14)), .3); comb(np.array(h[0]), r.uniform(.002, .007), r.uniform(.5, .8), r.uniform(.94, 1.06), kd(), r.uniform(.005, .010), .80, sg)
    for i in range(70): p = edge[int(r.integers(len(edge)))] + r.normal(0, .003, 3); p = np.array(head.find_nearest(Vector(p), .3)[0]); comb(p, r.uniform(.005, .011), r.uniform(.30, .55), r.uniform(1., 1.12), int(r.choice((6, 7))), r.uniform(.005, .012), .95)
    # the braid: three strands, over and under, down over her shoulder and onto her jacket
    gd = np.array([G, G + [.024, .004, -.030], [.082, .070, -.095], [.100, .020, -.140], [.098, -.050, -.180], [.092, -.095, -.245], [.088, -.118, -.315], [.084, -.128, -.375]]); from scipy.interpolate import CubicSpline; t = np.linspace(0, 1, 230); c = CubicSpline(np.linspace(0, 1, len(gd)), gd)(t); nn_ = np.zeros_like(c)
    for _ in range(3):
        for i in range(len(c)):
            for tree, w in ((head, .020), (coat, .021)):
                h = tree.find_nearest(Vector(c[i]), .3)
                if h[0] is None: continue
                hp, hn = np.array(h[0]), np.array(h[1]); o = nrm(hp - (C if tree is head else np.array([0, -.02, hp[2]]))); hn = hn * np.sign(hn @ o + 1e-9); d = (c[i] - hp) @ hn
                if tree is coat: nn_[i] = hn
                if d < w: c[i] += hn * (w - d)
                elif tree is coat and t[i] > .5: c[i] -= hn * (d - w) * .7
        for _s in range(5): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    tg = nrm(np.gradient(c, axis=0)); up = nn_ * sm(.2, .5, t)[:, None] + nrm(c - C) * (1 - sm(.2, .5, t))[:, None]; up = nrm(up); 
    for _ in range(40): up[1:-1] = nrm(up[:-2] + 2 * up[1:-1] + up[2:])
    sd = nrm(np.cross(tg, up)); up = nrm(np.cross(sd, tg)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; print('braid', s[-1].round(3)); th = 2 * np.pi * s / .074; th -= .2 * np.sin(th * .13)
    fat = np.interp(t, (0, .06, .3, .8, 1), (.8, 1., 1.05, .86, .60)); wt = lambda z: (1 - sm(-.07, -.13, z), sm(-.07, -.13, z) * (1 - sm(-.13, -.18, z)), sm(-.07, -.13, z) * sm(-.13, -.18, z), 0, 0)
    for k in range(3):
        a = th + k * 2 * np.pi / 3; P = c + sd * (np.sin(a) * .0128 * fat)[:, None] + up * (np.sin(2 * a) * .0066 * fat)[:, None]; tk = nrm(np.gradient(P, axis=0)); m = 10; e1 = nrm(np.cross(tk, up)); e2 = nrm(np.cross(e1, tk)); q_ = np.arange(m + 1) * 2 * np.pi / m; sw_ = 1 + .16 * np.sin(2 * a); R1, R2 = .0118 * fat * sw_, .0098 * fat * sw_; ring = P[:, None] + e1[:, None] * (np.cos(q_)[None, :, None] * R1[:, None, None]) + e2[:, None] * (np.sin(q_)[None, :, None] * R2[:, None, None]); nr = nrm(e1[:, None] * (np.cos(q_)[None, :, None] / 1.2) + e2[:, None] * np.sin(q_)[None, :, None]); dp = .50 + .54 * sm(-.8, .7, np.sin(2 * a))[:, None] * np.ones(m + 1) - .30 * (1 - sm(-.9, .2, (nr * up[:, None]).sum(-1)))
        V.append(ring.reshape(-1, 3)); N.append(nr.reshape(-1, 3)); uu = np.abs(((np.arange(m + 1) / m) * 2) % 2 - 1) * .36 + .32; sa = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; vv = np.abs(((sa / .42 + k * .37) % 2) - 1) * .62 + .34; U.append(np.stack([np.broadcast_to((k % 2 + uu) / NT, (len(P), m + 1)), np.broadcast_to(vv[:, None], (len(P), m + 1))], -1).reshape(-1, 2)); WT.append(np.repeat(np.array([wt(z) for z in P[:, 2]]), m + 1, 0)); D_.append(dp.ravel())
        for i in range(len(P) - 1):
            for j in range(m): b = nv + i * (m + 1) + j; F.append((b, b + 1, b + m + 2, b + m + 1))
        nv += len(P) * (m + 1)
    for k in range(46): i = int(r.integers(12, len(c) - 14)); a = r.uniform(-1.4, 1.4); o = sd[i] * math.sin(a) + up[i] * math.cos(a) * .8; p0 = c[i] + o * .013 * fat[i]; L = r.uniform(.018, .042); pts = [p0 + (tg[i] * r.uniform(.75, 1.) + o * .42 * x) * L * x for x in np.linspace(0, 1, 6)]; ribbon(pts, 7, r.uniform(.10, .2), lambda p, t: wt(p[2]), r.uniform(.95, 1.15), (1., 1., .8, .5), .45, 0., norm=np.tile(o, (6, 1)))
    # a rubber band, and the end of it
    e, d = c[-1], nrm(c[-1] - c[-4]); q_ = np.arange(11) * 2 * np.pi / 10; ring = np.concatenate([e + d * z + (sd[-1] * np.cos(q_)[:, None] * 1.1 + up[-1] * np.sin(q_)[:, None]) * R_ for z, R_ in ((-.008, .009), (-.004, .0125), (.002, .0125), (.006, .009))]); V.append(ring); N.append(nrm(ring - e)); U.append(np.tile([.5 / NT, .8], (44, 1))); WT.append(np.tile(wt(e[2]), (44, 1)).astype(float)); D_.append(np.full(44, .30))
    for i in range(3):
        for j in range(10): b = nv + i * 11 + j; F.append((b, b + 1, b + 12, b + 11))
    nv += 44
    for k in range(9): a = r.uniform(0, 6.28); o = sd[-1] * math.cos(a) + up[-1] * math.sin(a) * .5; L = r.uniform(.05, .075); pts = [e + o * .004 + (d + o * r.uniform(.0, .22)) * L * x + np.array([0, 0, -.012]) * x * x for x in np.linspace(0, 1, 6)]; ribbon(pts, kd(), .34, lambda p, t: wt(p[2]), r.uniform(.9, 1.1), (1., 1.1, 1., .7), .28, 0., norm=np.tile(up[-1], (6, 1)))
    # what gets loose: a few long pieces down either side of her face, a soft fringe pushed over
    side = lambda s_: (lambda p, t: (1 - .7 * sm(.02, -.10, p[2]), 0, 0, *((.7 * sm(.02, -.10, p[2]), 0) if s_ > 0 else (0, .7 * sm(.02, -.10, p[2])))))
    def fall(p, d, L, clear, kind, wide, wt, segs=12, stiff=1., out=0., g1=0., bend=(0, 0)):
        x = p.copy(); d = nrm(np.array(d, float)); pts = [x.copy()]; ds = L / segs
        for k in range(segs):
            t = (k + 1) / segs; d = nrm(d + np.array([0, 0, -1.]) * (ds / .026) * sm(-.1, .25, t) / stiff + nrm(np.array([x[0], x[1], 0])) * out * (t > .6)); x = x + d * ds
            for tree, c_ in ((head, .003 + clear * sm(0, .4, t)), (coat, .012)):
                h = tree.find_nearest(Vector(x), .16)
                if h[0] is not None:
                    hp, hn = np.array(h[0]), np.array(h[1]); o = nrm(hp - C) if tree is head else hn; u = x - hp; dist = np.linalg.norm(u) * (1 if u @ (hp - C if tree is head else hn) > 0 else -1)
                    if dist < c_: x = x + o * (c_ - dist)
            x = pts[-1] + nrm(x - pts[-1]) * ds; d = nrm(d * .4 + nrm(x - pts[-1]) * .6); pts.append(x.copy())
        pts = np.array(pts); z = np.linspace(0, 1, len(pts))[:, None]; hz = nrm(np.cross(pts - C, [0, 0, 1.])); pts = pts + (hz * np.sin(z * 7 + bend[1]) + nrm(pts - C) * np.maximum(0, np.cos(z * 6 + bend[1]))) * bend[0] * z
        ribbon(pts, kind, wide, wt, r.uniform(.92, 1.14), (.7, 1., .9, .6), 1., g1)
    at = lambda x, y, z: (lambda h: np.array(h[0]))(head.find_nearest(Vector((x, y, z)), .3))
    # what has come loose at the front: a thin lock on either side of her face, and single hairs
    for sg in (1, -1):
        for i, (e_, L, wd, kn) in enumerate(((.30, .165, .26, 3), (.38, .150, .20, 1), (.22, .135, .20, 6), (.50, .175, .16, 7), (.62, .150, .22, 6), (.80, .125, .20, 3), (.14, .105, .13, 7), (.70, .17, .12, 7), (.44, .120, .15, 7))):
            e_ += r.uniform(-.05, .05); a = at(PT * (1 - e_) + sg * (.006 + .058 * e_), -.100 + .040 * e_, .128 - .040 * e_); o = nrm(a - C); d = np.array([sg * (1.15 - .5 * e_), -.10, -.05]); d -= o * (d @ o) * .95; fall(a, d, L * r.uniform(.92, 1.08), r.uniform(.002, .0055), kn, wd, side(sg), 18, r.uniform(1.0, 1.5), out=r.uniform(-.04, .06), bend=(r.uniform(.002, .005), r.uniform(0, 6.28)))
    for p in roots(10, lambda m: (m[:, 1] > .0) * 1.): fall(p, nrm(p - C) * .6 + [0, .4, -.6], r.uniform(.05, .08), .006, 7, r.uniform(.3, .45), onhead, 8, 1.2)
    V, U, N, WT, D_ = map(np.concatenate, (V, U, N, WT, D_)); return V + H, np.array(F), U, N, WT.astype(float), D_
