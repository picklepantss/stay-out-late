"""boys' hair, from the same strands as Tess's: Zach's mop, which he cuts himself, and what is left of Dell's"""
import numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import BF, BG
from hair import nrm, sm, NT
W_ = .052
def line(y): return np.interp(y, (-.115, -.095, -.07, -.045, -.030, -.012, .02, .05, .075), (.106, .099, .080, .060, .030, .026, .022, -.020, -.040))       # a boy's hairline: straighter, and down in front of his ears
def scalp(P): return sm(-.004, .010, P[:, 2] - line(P[:, 1]))
def build(B, over, who='zach', seed=9):
    r = np.random.default_rng(seed); H = B.J['head']; C = np.array([0, -.008, .052]); f = np.array(BF[BG['body']]); v = B.v - H; f = f[(v[f][..., 2].min(1) > -.12) & (np.abs(v[f][..., 0]).max(1) < .12)]
    full = [list(map(int, q)) for q in f]; ear = lambda m: abs(m[0]) > .066 and -.02 < m[1] < .045 and -.03 < m[2] < .055; skull = [q for q in full if not ear(v[q].mean(0))]
    head = BVHTree.FromPolygons([Vector(x) for x in v], skull); hard = BVHTree.FromPolygons([Vector(x) for x in v], full); coat = BVHTree.FromPolygons([Vector(x) for x in over[0] - H], [list(map(int, q)) for q in over[1]])
    f = np.array(skull); q = v[f]; n = nrm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])); area = np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1) / 2; mid = q.mean(1); n *= np.sign((n * (mid - C)).sum(1))[:, None]; ok = (scalp(mid) > .5) & ((n * nrm(mid - C)).sum(1) > .3)
    if who == 'dell': ok &= (mid[:, 2] < .098 - .5 * np.clip(-mid[:, 1], 0, .1)) | (mid[:, 1] > .062)
    q, n, area, mid = q[ok], n[ok], area[ok], mid[ok]; V, F, U, N, D_ = [], [], [], [], []; nv = 0; top = mid[:, 2].max(); WH = np.array([.012, .040, top + .01])
    def roots(K, want):
        p = area * want(mid); i = r.choice(len(mid), K * 14, p=p / p.sum()); a, b = r.random((2, K * 14, 1)); c = (q[i, 0] * (1 - a) + q[i, 1] * a) * (1 - b) + (q[i, 3] * (1 - a) + q[i, 2] * a) * b; keep = [0]; dm = np.linalg.norm(c - c[0], axis=1)
        while len(keep) < K: k = int(dm.argmax()); keep.append(k); dm = np.minimum(dm, np.linalg.norm(c - c[k], axis=1))
        return c[keep]
    def lock(p, d, L, clear, wide, tone, segs=7, grav=1., stiff=1., kind=None, g0=1., g1=0., curl=0., base=C):
        nonlocal nv
        kind = int(r.choice((0, 1, 2, 3, 3, 5))) if kind is None else kind; x = p.copy(); o = nrm(p - C); d = np.array(d, float); d -= o * (d @ o) * .8; d = nrm(d); pts = [x.copy()]; ds = L / segs; cv = r.normal(0, curl, 3)
        for k in range(segs):
            t = (k + 1) / segs; d = nrm(d + np.array([0, 0, -1.]) * (ds / .030) * grav * sm(0, .5, t) / stiff + cv * t); x = x + d * ds; want = .003 + clear * sm(0, .45, t)
            for tree, c_ in ((head if t < .5 else hard, want), (coat, .012)):
                h = tree.find_nearest(Vector(x), .16)
                if h[0] is not None:
                    hp = np.array(h[0]); out = nrm(hp - C) if tree is not coat else np.array(h[1]); u = x - hp; dist = np.linalg.norm(u) * (1 if u @ (hp - C if tree is not coat else out) > 0 else -1)
                    if dist < c_: x = x + out * (c_ - dist)
                    elif tree is not coat and t < .7 and dist > want + .006: x = x - out * (dist - want - .006) * .7
            x = pts[-1] + nrm(x - pts[-1]) * ds; d = nrm(d * .4 + nrm(x - pts[-1]) * .6); pts.append(x.copy())
        pts = np.array(pts); m = len(pts)
        for _ in range(3): pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
        tg = nrm(np.gradient(pts, axis=0)); ow = nrm(pts - (C + [0, .010, -.02])); side = nrm(np.cross(tg, ow)); roll = r.normal(0, .22); cn = nrm(np.cross(side, tg)); side = side * math.cos(roll) + cn * math.sin(roll); cn = nrm(np.cross(side, tg)); w = W_ * wide * np.interp(np.linspace(0, 1, m), (0, .2, .65, 1), (.75, 1., .95, .62)); arc = .005 * wide; g = np.linspace(g0, g1, m)
        V.append(np.stack([pts - side * w[:, None] / 2 - cn * arc * .5, pts + cn * arc * .5, pts + side * w[:, None] / 2 - cn * arc * .5], 1).reshape(-1, 3)); u = [0, .5, 1.] if r.random() < .5 else [1, .5, 0.]; U.append(np.array([((kind + .015 + .97 * a) / NT, .004 + .992 * z) for z in g for a in u])); N.append(nrm(ow[:, None] * .8 + np.stack([cn - side * .5, cn, cn + side * .5], 1) * .4).reshape(-1, 3))
        dep = np.array([head.find_nearest(Vector(x_), .5)[3] for x_ in pts]); D_.append(np.repeat(tone * np.interp(dep, (0, .005, .014, .030), (.34, .55, .95, 1.12)), 3))
        for i in range(m - 1):
            for j in range(2): a = nv + i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
        nv += m * 3
    if who == 'zach':
        def flow(p, wild=.25):
            a = p - WH; s = 1. if p[0] > -.012 else -1.; fr = sm(.005, -.055, p[1]); return nrm(a * [1, 1, 1.4]) + fr * np.array([s * (.30 + 5 * abs(p[0] + .012)), -.75, 0]) + r.normal(0, wild, 3) + [0, 0, -.2 * (p[2] < .08)]
        def length(p): fr = sm(-.02, -.08, p[1]); lo = sm(.10, .03, p[2]); return .094 - .030 * fr - .046 * lo + .010 * sm(.03, .07, p[1])
        for p in roots(190, lambda m: 1 + 0 * m[:, 0]): lock(p, flow(p, .12), length(p) * .95, r.uniform(.002, .006), r.uniform(.60, .85), .80, g1=.0)
        for p in roots(270, lambda m: .6 + sm(.04, .12, m[:, 2])): lock(p, flow(p), length(p) * r.uniform(.9, 1.15), r.uniform(.005, .012), r.uniform(.26, .48), r.uniform(.9, 1.08), curl=.05)
        for p in roots(190, lambda m: .1 + sm(.08, .14, m[:, 2])): lock(p, flow(p, .36), length(p) * r.uniform(.85, 1.2), r.uniform(.008, .017), r.uniform(.20, .38), r.uniform(1., 1.15), kind=int(r.choice((3, 5, 6))), curl=.09, stiff=1.2)
        # the fringe, which he looks out from under
        for i in range(76):
            x = -.058 + .116 * i / 75 + r.normal(0, .002); bk = r.uniform(0, 1); h = head.find_nearest(Vector((x, -.13 + .05 * bk, .125 + .030 * bk)), .3); p = np.array(h[0]); s = 1. if x > -.012 else -1.; lock(p, np.array([s * (.42 + 9 * abs(x + .012)) + r.normal(0, .18), -.7, -.22]), r.uniform(.030, .046) + .030 * bk + .024 * sm(.015, .055, abs(x + .012)), r.uniform(.005, .012), r.uniform(.18, .36), r.uniform(.98, 1.12), 9, 1.15, kind=int(r.choice((3, 3, 5, 6))), curl=.05)
        for i in range(30): s = 1 if i % 2 else -1; h = head.find_nearest(Vector((s * .12, -.050 + .0045 * (i // 2), .062 + r.uniform(0, .02))), .3); p = np.array(h[0]); lock(p, [s * .25, .12, -1], r.uniform(.034, .052), r.uniform(.003, .007), r.uniform(.22, .40), r.uniform(.9, 1.05), 9)
        for p in roots(4, lambda m: (m[:, 2] > .13) * (m[:, 1] > .01) * 1.): lock(p, nrm(p - C) * 1.2 + r.normal(0, .4, 3), r.uniform(.035, .05), .014, .20, 1.1, 8, 1.1, 1.3, kind=6, curl=.1)
    else:
        fl = lambda p: np.array([np.sign(p[0]) * .12, .55 * sm(.02, -.05, p[1]) + .25, -1.]) + r.normal(0, .16, 3)
        for p in roots(240, lambda m: 1 + 0 * m[:, 0]): lock(p, fl(p), r.uniform(.028, .040), r.uniform(.001, .003), r.uniform(.34, .52), .90, 6, g0=.55)
        for p in roots(260, lambda m: 1 + 0 * m[:, 0]): lock(p, fl(p), r.uniform(.026, .042), r.uniform(.002, .007), r.uniform(.15, .28), r.uniform(.95, 1.12), 6, g0=.5, kind=int(r.choice((3, 5, 6))))
        # and a moustache
        lip = B.moustache - H
        for i in range(190):
            t = r.uniform(-1, 1) if i < 150 else r.uniform(-.22, .22); x = t * .027; h = hard.ray_cast(Vector((x, -.3, lip[2] - .0005 - .0045 * t * t + r.uniform(-.0015, .003))), Vector((0, 1, 0))); p = np.array(h[0]) + [0, .0015, 0]; sd = np.sign(t) or 1; pts = p; e = nrm(np.array([sd * (.04 + 1.3 * abs(t)), -.35, -1.])); L = r.uniform(.009, .0145); P = np.array([p + e * L * k + np.array([0, -.0045 * math.sin(math.pi * min(1, k + .15)) - .002, 0]) for k in np.linspace(0, 1, 4)]); tg = nrm(np.gradient(P, axis=0)); ow = np.tile([0, -1., .1], (4, 1)); side = nrm(np.cross(tg, ow)); w = .0055 * np.array([.8, 1, .9, .4]); V.append(np.stack([P - side * w[:, None] / 2, P + [0, -.0012, 0], P + side * w[:, None] / 2], 1).reshape(-1, 3)); kd = int(r.choice((0, 1, 3, 5))); U.append(np.array([((kd + .02 + .96 * a) / NT, .004 + .5 * z) for z in (1, .7, .35, 0) for a in (0, .5, 1)])); N.append(np.tile(nrm(np.array([sd * .2, -1, .25])), (12, 1))); D_.append(np.full(12, r.uniform(.85, 1.1)))
            for a_ in range(3):
                for j in range(2): a = nv + a_ * 3 + j; F.append((a, a + 3, a + 4, a + 1))
            nv += 12
    V, U, N, D_ = map(np.concatenate, (V, U, N, D_)); return V + H, np.array(F), U, N, np.tile([1., 0, 0, 0, 0], (len(V), 1)), D_
