"""her hair: locks from ../tex/curls.png, rooted in her real hairline, lifted a little, then let fall over her head and collar"""
import numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import BF, BG
W_, L_, NT = .052, .36, 8
def nrm(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def line(y): return np.interp(y, (-.115, -.095, -.07, -.035, -.012, .02, .05, .075), (.104, .097, .076, .056, .052, .030, -.012, -.030))     # the hairline, seen from the side: how high it is at each depth
def scalp(P): return sm(-.004, .010, P[:, 2] - line(P[:, 1]))
PART = .018                                                                 # where it parts, a little to her left
def build(B, over, seed=3):
    r = np.random.default_rng(seed); H = B.J['head']; C = np.array([0, -.008, .052]); f = np.array(BF[BG['body']]); v = B.v - H; f = f[(v[f][..., 2].min(1) > -.075) & (np.abs(v[f][..., 0]).max(1) < .12)]
    skull = [list(map(int, q)) for q in f if not (abs(v[q].mean(0)[0]) > .080 and abs(v[q].mean(0)[1]) < .03 and -.02 < v[q].mean(0)[2] < .05)]      # not her ears
    head = BVHTree.FromPolygons([Vector(x) for x in v], skull); coat = BVHTree.FromPolygons([Vector(x) for x in over[0] - H], [list(map(int, q)) for q in over[1]])
    q = v[f]; n = nrm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])); area = np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]), axis=1) / 2; mid = q.mean(1); n *= np.sign((n * (mid - C)).sum(1))[:, None]; ok = (scalp(mid) > .6) & ((n * nrm(mid - C)).sum(1) > .3); q, n, area, mid = q[ok], n[ok], area[ok], mid[ok]
    def roots(N, want):
        """evenly spread, where they are wanted"""
        p = area * want(mid); i = r.choice(len(mid), N * 14, p=p / p.sum()); a, b = r.random((2, N * 14, 1)); c = (q[i, 0] * (1 - a) + q[i, 1] * a) * (1 - b) + (q[i, 3] * (1 - a) + q[i, 2] * a) * b; keep = [0]; dm = np.linalg.norm(c - c[0], axis=1)
        while len(keep) < N: k = int(dm.argmax()); keep.append(k); dm = np.minimum(dm, np.linalg.norm(c - c[k], axis=1))
        return c[keep], n[i[keep]]
    V, F, U, N, T, D_ = [], [], [], [], [], []
    def hang(p, nn, L, lift, clear, flow, kind, wide, stiff=1., tone=1., free=False, segs=14):
        s_ = 1. if p[0] > PART else -1.; fl = np.array(flow(p, s_), float); fl -= nn * (fl @ nn); d = nrm(nrm(fl) + nn * lift); ds = L / segs; pts = [p.copy()]; x = p.copy()
        for k in range(segs):
            t = (k + 1) / segs; rad = np.array([x[0], x[1] - .01, 0]); d = nrm(d - rad / (np.linalg.norm(rad) + 1e-6) * .16 * sm(.03, -.05, x[2]) + np.array([0, 0, -1.]) * (ds / .055) * sm(.0, .35, t + .12) / stiff); x = x + d * ds; want = clear * sm(0, .38, t) + .004
            for tree, c in ((head, want), (coat, min(want, .016))):
                hit = tree.find_nearest(Vector(x), .16)
                if hit[0] is not None:
                    h, hn = np.array(hit[0]), np.array(hit[1]); u = x - h; inside = u @ (h - C if tree is head else hn) < 0; dist = np.linalg.norm(u) * (-1 if inside else 1)
                    if tree is head and x[2] > .07 and dist > want + .007: x = x - nrm(h - C) * (dist - want - .007) * .9      # nothing stands up on its own
                    if dist < c: out = nrm(h - C) if tree is head else hn; x = x + out * (c - dist) * (.85 if tree is head else 1)
            if not free and x[2] < .085 and x[1] < -.045: lim = .082 + .006 * sm(.06, -.03, x[2]); x[0] = s_ * max(abs(x[0]), lim)      # it frames her face, and leaves it clear
            if not free and x[2] < .06 and x[1] < -.030: x[1] += (-.030 - x[1]) * .45      # and goes back, over her ears
            x = pts[-1] + nrm(x - pts[-1]) * ds; d = nrm(d * .35 + nrm(x - pts[-1]) * .65); pts.append(x.copy())
        pts = np.array(pts); z_ = (pts[:, 2] > .03) & (pts[:, 1] < -.040)
        if not free and (np.linalg.norm(pts[z_] - C, axis=1) > .116).any(): return False      # it buckled over her forehead
        if ((pts[:, 2] < .050) & (pts[:, 2] > -.06) & (np.abs(pts[:, 0]) < .066) & (pts[:, 1] < -.055)).any(): return False      # it would hang in her eyes
        tg = nrm(np.gradient(pts, axis=0)); 
        for _ in range(2): tg[1:-1] = nrm(tg[:-2] + 2 * tg[1:-1] + tg[2:])
        ow = nrm(pts - (C + [0, .012, -.02]) * [1, 1, 1] - np.outer(np.clip(pts[:, 2] * -1, 0, 1), [0, 0, -1.])); side = nrm(np.cross(tg, ow)); roll = r.normal(0, .30); cn = nrm(np.cross(side, tg)); side = side * math.cos(roll) + cn * math.sin(roll); cn = nrm(np.cross(side, tg)); w = W_ * wide * np.interp(np.linspace(0, 1, segs + 1), (0, .15, .6, 1), (.62, .95, 1.06, 1.0)); flip = r.random() < .5; b0 = len(V) and sum(map(len, V)); g = np.linspace(1. if not free else min(1, L / L_ * 1.45), 0, segs + 1); arc = .0055 * wide
        P = np.stack([pts - side * w[:, None] / 2 - cn * arc * .5, pts + cn * arc * .5, pts + side * w[:, None] / 2 - cn * arc * .5], 1).reshape(-1, 3); V.append(P); u = np.array([0, .5, 1.]) if not flip else np.array([1, .5, 0.]); U.append(np.array([((kind + .015 + .97 * a) / NT, .004 + .992 * z) for z in g for a in u])); nn_ = nrm(ow[:, None] * .80 + np.stack([cn - side * .5, cn, cn + side * .5], 1) * .35).reshape(-1, 3); N.append(nn_)
        for i in range(segs):
            for j in range(2): a = b0 + i * 3 + j; F.append((a, a + 3, a + 4, a + 1))
        dep = np.array([head.find_nearest(Vector(x_), .5)[3] for x_ in pts]); T.append(np.repeat(np.linspace(0, 1, segs + 1), 3)); D_.append(np.repeat(tone * np.interp(dep, (0, .006, .018, .036), (.26, .42, .92, 1.14)), 3))
        return True
    down = lambda p, s: (s * (.75 if p[2] > .09 else .12), .42 if p[2] > .06 else .10, -.55 if p[2] > .09 else -1)
    face = lambda p, s: (s * 1., .42, -.12)
    pick = lambda *k: int(r.choice(k))
    # next to her head, close and dark, so that no skin shows through
    for p, nn in zip(*roots(100, lambda m: .4 + 1.2 * (m[:, 2] < .09))): tip = r.uniform(-.235, -.15); L = np.clip(p[2] - tip + .04, .20, .40); hang(p, nn, L, .35, r.uniform(.004, .011), down, pick(0, 1, 3, 5), r.uniform(1.0, 1.25), tone=.78)
    # what gives it its shape
    for p, nn in zip(*roots(88, lambda m: .25 + sm(.03, .11, m[:, 2]))): tip = r.uniform(-.235, -.12); L = np.clip(p[2] - tip + .06, .22, .42); hang(p, nn, L, r.uniform(.12, .34), r.uniform(.008, .020), down, pick(0, 1, 1, 2, 3, 3), r.uniform(.72, .98), 1.0, tone=r.uniform(.9, 1.1))
    # along the parting, over the top
    for i in range(44): y = -.082 + .150 * i / 43 + r.normal(0, .002); s = 1 if i % 2 else -1; hit = head.find_nearest(Vector((PART + s * .0025, y, .16 if y > -.05 else .13)), .2); p, nn = np.array(hit[0]), nrm(np.array(hit[0]) - C); hang(p, nn, r.uniform(.33, .43), r.uniform(.05, .20), r.uniform(.008, .017), (face if y < -.03 else down), pick(0, 1, 2, 3, 1), r.uniform(.70, .92), 1.05, tone=1.05)
    # the crown: from where the parting ends they go back and down, side by side, and close it
    crown = lambda p, s: ((p[0] - PART) * 9. + r.normal(0, .10), .95, -.55 if p[2] < .10 else -.15)
    for i in range(52): a = r.uniform(-1.15, 1.15); k = math.sqrt(r.uniform(.0, 1.)); hit = head.find_nearest(Vector((PART + math.sin(a) * .050 * k, .030 + .052 * k * math.cos(a) + r.uniform(0, .022), .150 - .028 * k)), .2); p, nn = np.array(hit[0]), nrm(np.array(hit[0]) - C); hang(p, nn, r.uniform(.30, .40), r.uniform(.03, .16), r.uniform(.009, .019), crown, pick(0, 1, 1, 2, 3), r.uniform(.72, 1.0), 1.0, tone=r.uniform(.95, 1.12))
    # the front of the parting, laid close, so that it closes over
    done = 0
    while done < 46: x, y = r.uniform(-.044, .062), r.uniform(-.100, -.030); hit = head.find_nearest(Vector((x, y, .15)), .2); p, nn = np.array(hit[0]), nrm(np.array(hit[0]) - C); done += hang(p, nn, r.uniform(.30, .40), r.uniform(.02, .10), r.uniform(.006, .014), face, pick(0, 1, 3, 5), r.uniform(.7, .95), 1.1, tone=1.02)
    # the short ones at the front: curls that fall on her forehead and out to the sides
    for i in range(84): x = -.062 + .134 * i / 83 + r.normal(0, .002); bk = (i % 3) * r.uniform(.3, .5); hit = head.find_nearest(Vector((x, -.135 + .035 * bk, .130 + .022 * bk)), .2); p, nn = np.array(hit[0]), nrm(np.array(hit[0]) - C); far = abs(x - PART) / .06; L0 = r.uniform(.064, .094) + .026 * bk + .034 * min(1.2, far) ** 1.6; any(hang(p, nn, L0 * .90 ** k_, r.uniform(.05, .24), r.uniform(.004, .012), lambda p, s: (s * (.12 + .80 * abs(p[0] - PART) / .05) + r.normal(0, .26), -.25, -.75), pick(1, 3, 1, 3, 6, 2), r.uniform(.24, .40), .9, free=True, segs=10, tone=r.uniform(.98, 1.14)) for k_ in range(9))      # cut shorter until it is out of her eyes
    # over her ears
    for i in range(16): sd = 1 if i % 2 else -1; hit = head.find_nearest(Vector((sd * .16, -.036 + .010 * (i // 2), r.uniform(.070, .088))), .3); p, nn = np.array(hit[0]), nrm(np.array(hit[0]) - C); hang(p, nn, r.uniform(.25, .33), .15, r.uniform(.012, .018), lambda p, s: (s * .3, .12, -1), pick(0, 0, 2), r.uniform(.9, 1.1), 1.0, tone=1.)
    # and the few that never lie down
    for p, nn in zip(*roots(8, lambda m: (m[:, 2] < .10) * (m[:, 1] > .01) * 1.)): hang(p, nn, r.uniform(.26, .36), .3, r.uniform(.016, .026), down, 7 if r.random() < .6 else 6, r.uniform(.8, 1.1), 1.4, tone=1.1)
    V, U, N, T, D_ = map(np.concatenate, (V, U, N, T, D_)); return V + H, np.array(F), U, N, T, D_
