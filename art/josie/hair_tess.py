"""Tess's hair: brushed straight back by hand, no comb, into one loose braid over her left shoulder. short bits at the front that will not stay"""
import numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import BF, BG
from hair import nrm, sm, scalp, W_, NT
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
    def ribbon(pts, kind, wide, wt, tone, taper=(.75, 1., 1., .55), g0=1., g1=.45, arc=.004, norm=None):
        nonlocal nv
        pts = np.asarray(pts); m = len(pts); tg = nrm(np.gradient(pts, axis=0)); ow = nrm(pts - (C + [0, .012, -.02])) if norm is None else norm; side = nrm(np.cross(tg, ow)); roll = r.normal(0, .16); cn = nrm(np.cross(side, tg)); side = side * math.cos(roll) + cn * math.sin(roll); cn = nrm(np.cross(side, tg)); w = W_ * wide * np.interp(np.linspace(0, 1, m), (0, .2, .7, 1), taper); g = np.linspace(g0, g1, m)
        V.append(np.stack([pts - side * w[:, None] / 2 - cn * arc * .5, pts + cn * arc * .5, pts + side * w[:, None] / 2 - cn * arc * .5], 1).reshape(-1, 3)); u = [0, .5, 1.] if r.random() < .5 else [1, .5, 0.]; U.append(np.array([((kind + .015 + .97 * a) / NT, .004 + .992 * z) for z in g for a in u])); N.append(nrm(ow[:, None] * .8 + np.stack([cn - side * .5, cn, cn + side * .5], 1) * .35).reshape(-1, 3)); WT.append(np.repeat(np.array([wt(p, t) for p, t in zip(pts, np.linspace(0, 1, m))]), 3, 0)); D_.append(np.repeat(np.broadcast_to(tone, m), 3))
        for i in range(m - 1):
            for j in range(2): a = nv + i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
        nv += m * 3
    onhead = lambda p, t: (1, 0, 0, 0, 0)
    def comb(p, clear, wide, tone, kind):
        """along her head to where it is gathered"""
        x = p.copy(); pts = [x.copy()]
        for k in range(60):
            d = G - x; L = np.linalg.norm(d)
            if L < .014: break
            h = head.find_nearest(Vector(x), .3); nn = nrm(np.array(h[0]) - C); d = d / L; back = np.array([0, 1., .15]) * sm(.10, .24, L) * 1.1 + np.array([0, .1, .5]) * sm(.02, -.05, p[1]) * sm(.19, .26, L) * .5; d = d + back; d -= nn * (d @ nn); x = x + nrm(d) * min(.012, L); h = head.find_nearest(Vector(x), .3); hp = np.array(h[0]); out = nrm(hp - C); t = min(1, (k + 1) / 4); x = hp + out * (.0022 + (.0045 + clear) * t * (.62 + .38 * min(1, k / 10)) * (.55 + .45 * sm(0, .06, L)) + .006 * (1 - sm(0, .05, L))); pts.append(x.copy())
        pts.append(G + r.normal(0, .004, 3)); pts = np.array(pts); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; pts = np.stack([np.interp(np.linspace(0, s[-1], 18), s, pts[:, i]) for i in range(3)], 1)
        for _ in range(9): pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
        for q_ in range(1, len(pts) - 1):                    # evened out, but still on the outside of her head
            h = np.array(head.find_nearest(Vector(pts[q_]), .3)[0]); o_ = nrm(h - C); want = .0040 + clear * min(1, q_ / 4) + .003 * math.sin(math.pi * q_ / 17); g_ = (pts[q_] - h) @ o_
            if g_ < want: pts[q_] += o_ * (want - g_)
        pts[2:-2] = (pts[1:-3] + pts[2:-2] * 2 + pts[3:-1]) / 4 + nrm(pts[2:-2] - C) * .0006
        ribbon(pts, kind, wide, onhead, tone * np.interp(np.arange(18), (0, 1, 4), (.84, .92, 1.)), (.62, 1., 1., .55), g1=max(.25, 1 - s[-1] / .36))
    kd = lambda: int(r.choice((0, 1, 2, 3)))
    fr = lambda m: sm(-.045, -.085, m[:, 1]) + sm(.055, .068, np.abs(m[:, 0])) * (m[:, 1] < .02) * .8
    for p in roots(170, lambda m: 1. + 0 * m[:, 0]): comb(p, r.uniform(.000, .003), r.uniform(1.15, 1.5), .80, kd())
    for p in roots(250, lambda m: .5 + sm(-.02, -.10, m[:, 1])): comb(p, r.uniform(.003, .008), r.uniform(.42, .80), r.uniform(.86, 1.10), kd())
    for p in roots(90, lambda m: .02 + fr(m)): comb(p, r.uniform(.002, .010), r.uniform(.55, .85), r.uniform(.95, 1.12), int(r.choice((3, 6, 6, 7))))
    # the braid: three strands, over and under, down over her shoulder and onto her jacket
    gd = np.array([G, G + [.024, .004, -.030], [.082, .070, -.095], [.100, .020, -.140], [.098, -.050, -.180], [.092, -.095, -.245], [.088, -.118, -.315], [.084, -.128, -.375]]); from scipy.interpolate import CubicSpline; t = np.linspace(0, 1, 110); c = CubicSpline(np.linspace(0, 1, len(gd)), gd)(t); nn_ = np.zeros_like(c)
    for _ in range(3):
        for i in range(len(c)):
            for tree, w in ((head, .020), (coat, .021)):
                h = tree.find_nearest(Vector(c[i]), .3)
                if h[0] is None: continue
                hp, hn = np.array(h[0]), np.array(h[1]); o = nrm(hp - (C if tree is head else np.array([0, -.02, hp[2]]))); hn = hn * np.sign(hn @ o + 1e-9); d = (c[i] - hp) @ hn
                if tree is coat: nn_[i] = hn
                if d < w: c[i] += hn * (w - d)
                elif tree is coat and t[i] > .5: c[i] -= hn * (d - w) * .7
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    tg = nrm(np.gradient(c, axis=0)); up = nn_ * sm(.2, .5, t)[:, None] + nrm(c - C) * (1 - sm(.2, .5, t))[:, None]; up = nrm(up); 
    for _ in range(8): up[1:-1] = nrm(up[:-2] + 2 * up[1:-1] + up[2:])
    sd = nrm(np.cross(tg, up)); up = nrm(np.cross(sd, tg)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; print('braid', s[-1].round(3)); th = 2 * np.pi * s / .074; th -= .2 * np.sin(th * .13)
    fat = np.interp(t, (0, .06, .3, .8, 1), (.8, 1., 1.05, .86, .60)); wt = lambda z: (1 - sm(-.07, -.13, z), sm(-.07, -.13, z) * (1 - sm(-.13, -.18, z)), sm(-.07, -.13, z) * sm(-.13, -.18, z), 0, 0)
    for k in range(3):
        a = th + k * 2 * np.pi / 3; P = c + sd * (np.sin(a) * .0135 * fat)[:, None] + up * (np.sin(2 * a) * .0062 * fat)[:, None]; tk = nrm(np.gradient(P, axis=0)); m = 10; e1 = nrm(np.cross(tk, up)); e2 = nrm(np.cross(e1, tk)); q_ = np.arange(m + 1) * 2 * np.pi / m; R1, R2 = .0128 * fat, .0092 * fat; ring = P[:, None] + e1[:, None] * (np.cos(q_)[None, :, None] * R1[:, None, None]) + e2[:, None] * (np.sin(q_)[None, :, None] * R2[:, None, None]); nr = nrm(e1[:, None] * (np.cos(q_)[None, :, None] / 1.2) + e2[:, None] * np.sin(q_)[None, :, None]); dp = .62 + .44 * sm(-.6, .9, np.sin(2 * a))[:, None] * np.ones(m + 1) - .30 * (1 - sm(-.9, .2, (nr * up[:, None]).sum(-1)))
        V.append(ring.reshape(-1, 3)); N.append(nr.reshape(-1, 3)); uu = np.abs(((np.arange(m + 1) / m) * 2) % 2 - 1) * .36 + .32; vv = np.abs(((s / .30 + k * .31) % 2) - 1) * .66 + .28; U.append(np.stack([np.broadcast_to((k % 2 + uu) / NT, (len(P), m + 1)), np.broadcast_to(vv[:, None], (len(P), m + 1))], -1).reshape(-1, 2)); WT.append(np.repeat(np.array([wt(z) for z in P[:, 2]]), m + 1, 0)); D_.append(dp.ravel())
        for i in range(len(P) - 1):
            for j in range(m): b = nv + i * (m + 1) + j; F.append((b, b + 1, b + m + 2, b + m + 1))
        nv += len(P) * (m + 1)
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
    # what has come loose at the front: a few locks to her cheekbone and her chin, each one bending its own way; and single hairs between them
    for sg in (1, -1):
        for i in range(30):
            e_ = r.random() ** .8; a = at(sg * (.012 + .046 * e_), -.098 + .036 * e_, .134 - .036 * e_); o = nrm(a - C); d = np.array([sg * (1.25 - .55 * e_), -.40 + .26 * e_, .12]); d -= o * (d @ o) * .8; fine_ = i % 3 == 0; fall(a, d, r.uniform(.11, .165) * (1.10 - .2 * e_) if i % 5 else r.uniform(.17, .20), r.uniform(.003, .012), int(r.choice((6, 7))) if fine_ else int(r.choice((0, 1, 2, 3, 5))), r.uniform(.34, .5) if fine_ else r.uniform(.20, .34), side(sg), 14, r.uniform(.8, 1.3), out=r.uniform(-.05, .16), bend=(r.uniform(.002, .006), r.uniform(0, 6.28)))
    for i in range(12): x = -.026 + .048 * i / 11; sg = 1 if x > .004 else -1; a = at(x, -.104, .130); o = nrm(a - C); d = np.array([sg * r.uniform(.8, 1.3), -.5, .05]); d -= o * (d @ o) * .75; fall(a, d, r.uniform(.055, .095), r.uniform(.003, .008), int(r.choice((3, 6, 7))), r.uniform(.22, .40), onhead, 10, 1., bend=(.003, r.uniform(0, 6)))
    for p in roots(10, lambda m: (m[:, 1] > .0) * 1.): fall(p, nrm(p - C) * .6 + [0, .4, -.6], r.uniform(.05, .08), .006, 7, r.uniform(.3, .45), onhead, 8, 1.2)
    V, U, N, WT, D_ = map(np.concatenate, (V, U, N, WT, D_)); return V + H, np.array(F), U, N, WT.astype(float), D_
