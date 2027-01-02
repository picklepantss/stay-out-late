"""hair.py: hair that is not on any of the artists' heads. locks are drawn on a strip below somebody's sheet of loose hair and set on the head one by one: bangs, spikes, curls, a fringe.
and hair that was cut with clippers and a ruler: a box. era.py says who wears what"""
import math, numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); C0 = np.array([0, .018, .080]); COLS = 8; SAVE = dict(quality=70, alpha_quality=50, method=6, exact=True)      # a sheet full of hair weighs a lot, and nobody sees the difference
# ---- drawn: eight locks side by side, roots up. or something that fills its place: bristles, fuzz
def strip(stops, kinds, w, h, seed=1, calm=1.):
    """-> h x w x 4, 0..1. calm: how much one hair differs from the next"""
    import brush; from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
    q = 3; rng = np.random.default_rng(seed); cw = w // COLS; im = Image.new('RGBA', (w * q, h * q), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); tone = lambda t: tuple(int(c * 255) for c in np.clip(brush.ramp(np.array([t]), st)[0], 0, 1)) + (255,); i = 0; st = stops
    while i < COLS:
        k, other, share = kinds[i] if isinstance(kinds[i], tuple) else (kinds[i], stops, 0); x0 = i * cw * q; n = 1      # salt and pepper: (kind, other colours, how many of the hairs have them)
        while i + n < COLS and k in ('fuzz', 'bristle') and kinds[i + n] == k: n += 1
        W, H = cw * q * n, h * q; i += n
        if k == 'bristle':      # seen from the side: short, straight, all the way up; the tips are lighter
            dr.rectangle([x0, 0, x0 + W, H], fill=tone(.16))
            for y0, y1, l in ((0, H, .30),):
                for _ in range(int(26 * n * h / 14)): x, y = x0 + rng.random() * W, H * (rng.random() * 1.16 - .1); ln = H * .13 * (.6 + rng.random()); t = .20 + .55 * (1 - (y + ln * .5) / H) + rng.normal() * .13; dr.line([(x, y + ln), (x + rng.normal() * 3 * q, y + ln * .4), (x + rng.normal() * 5 * q, y)], fill=tone(np.clip(t, .05, .98)), width=int(1.3 * q))
        elif k == 'fuzz':      # very tight curls, with lighter and darker places, or from two steps away it is a black box. below, where it starts on the skin, they get fewer
            e_ = .84 * H; m = lambda r: (lambda g: np.clip(.5 + .22 * (g - g.mean()) / g.std(), 0, 1))(gf(rng.normal(size=(H // q + 1, W // q + 1)), r)); big, fine_ = m(9), m(3.2); dr.rectangle([x0, 0, x0 + W, e_ - 8 * q], fill=tone(.07)); n_ = int(W * H / (q * q) / 4.5); xy = rng.random((n_, 2)) * [W, H]; xy = xy[rng.random(n_) < (1 - ss(e_ - 9 * q, H, xy[:, 1])) ** 1.6]; i_ = (xy // q).astype(int); t = .04 + .42 * big[i_[:, 1], i_[:, 0]] + .34 * fine_[i_[:, 1], i_[:, 0]] - .14 + .30 * rng.random(len(xy)) ** 2.5; o = np.argsort(t + rng.normal(size=len(t)) * .12)
            for i_ in o: x, y = xy[i_]; r = q * (1.5 + 2.4 * rng.random()); a = rng.random() * 360; dr.arc([x0 + x - r, y - r, x0 + x + r, y + r], a, a + 230, fill=tone(np.clip(t[i_], .02, .98)), width=max(1, int(1.2 * q)))
        else:      # a lock is a handful of strands. each has its own way, its own length and its own colour, and ends in a point; and a few hairs belong to nobody
            N, G, wob, turns, lmin, thin = {'soft': (300, 7, .035, .8, .74, .75), 'feather': (280, 8, .040, .7, .58, .9), 'spike': (240, 5, .020, .5, .60, 1.), 'wisp': (26, 6, .060, .9, .50, 1.), 'wave': (300, 7, .075, 2.1, .70, .8), 'curl': (230, 6, .110, 3.2, .66, .9), 'fine': (120, 17, .030, .6, .50, .9)}[k]; u = np.linspace(0, 1, 30); ph = rng.random() * 6.3; lean = rng.normal() * .035; hairs = []; lane = np.linspace(-.36, .36, G) + rng.normal(size=G) * .025; La = lmin + (1 - lmin) * rng.random(G); La[rng.integers(0, G)] = 1.; La *= 1 - .16 * np.abs(lane / .36) ** 2; col = rng.normal(size=G) * .085 * calm
            own = [(rng.random() * 6.3, rng.uniform(.5, 1.3), rng.uniform(.010, .030)) for _ in range(G)]; way = lambda g, v: lane[g] * (1 - .16 * ss(.15, 0, v)) + wob * np.sin(ph + v * turns * 6.283 + g * .22) * ss(0, .22, v) + own[g][2] * np.sin(own[g][0] + v * own[g][1] * 6.283) * ss(.1, .6, v) + lean * v
            for i_ in range(N):
                g = int(rng.integers(0, G)); r = np.clip(rng.normal() * .55, -1, 1); L = La[g] * (1 - .30 * rng.random() ** 2.2); y0 = .10 * rng.random() ** 1.5 if k != 'fine' else .02 + .55 * L * rng.random() ** .9; v = y0 + u * (L - y0); w_ = (.100 if k != 'wisp' else .050) * (.7 if k == 'fine' else 1) * (1 - .90 * np.clip(v / La[g], 0, 1) ** (1.9 if k != 'spike' else 1.2)); x = way(g, v) + r * w_ + rng.normal() * .010 * v; hairs.append((.47 + col[g] + (.105 * rng.normal() - .12 * abs(r)) * calm, x, v))
            for i_ in range(9 if k != 'wisp' else 4): g = int(rng.integers(0, G)); L = lmin + (1.02 - lmin) * rng.random(); v = .03 + u * (L - .03); hairs.append((.55 + .16 * rng.normal() * calm, way(g, v) + np.clip(rng.normal(), -1.3, 1.3) * .060 * ss(.1, .9, v) + .030 * np.sin(rng.random() * 6.3 + v * 7) * v, v))
            hairs.sort(key=lambda a: a[0] + rng.normal() * .13)
            for t, x, y in hairs:
                st = other if share and rng.random() < share else stops
                P = np.c_[x0 + (np.clip(x, -.485, .485) + .5) * W, y * H * .99]; n_ = len(P); e_ = np.linspace(0, 1, n_)
                for a in range(n_ - 1):
                    if abs(x[a + 1]) > .475: break
                    sh = -.20 * (1 - ss(0, .30, y[a])) + .17 * ss(.35, 1., y[a]) + .07 * math.sin(ph + y[a] * turns * 6.283 + 1.2) * (turns > 1); dr.line([tuple(P[a]), tuple(P[a + 1])], fill=tone(np.clip(t + sh, .02, .98)), width=max(1, int(round((1.55 if k != 'wisp' else 1.25) * q * thin * (1 - .62 * e_[a] ** 1.5)))))
    a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; c = a[..., :3] * al[..., None]; f = lambda m: m.reshape(h, q, w, q, -1).mean((1, 3)); A = f(al)[..., 0]; c = f(c) / np.maximum(A, 1e-3)[..., None]; i_ = edt(A < .5, return_distances=False, return_indices=True); c = np.where((A < .5)[..., None], c[i_[0], i_[1]], c); return np.dstack([c, ss(.10, .75, A)])
def under(sheet, stops, kinds, part=.5, seed=1, calm=1.):
    """somebody's loose hair, and the strip below it. part: how high the strip is, of the sheet"""
    n = sheet.shape[1]; return np.vstack([sheet, strip(stops, kinds, n, int(n * part), seed, calm)]) if part else strip(stops, kinds, n, n // 2, seed, calm)
# ---- set on a head
class Scalp:
    """a head to set hair on. X: metres from the joint it turns on"""
    def __init__(s, X, T, kind, own=(0,)):
        from mathutils import Vector; from mathutils.bvhtree import BVHTree; s.V = Vector; s.t = BVHTree.FromPolygons([Vector(p) for p in X.tolist()], T[np.isin(kind, own)].tolist()); s.X, s.T, s.UV, s.tone, s.sw, s.k, s.N = [], [], [], [], [], [], []; s.n = 0; s.gone = np.zeros(0, int); s.as_ = 5
    def hit(s, u, c=C0, far=.5):
        h = s.t.ray_cast(s.V(c + u * far), s.V(-u), far); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (c + u * .1, u)
    def out(s, p, by):
        """not in the head: at least that far outside"""
        g = s.t.find_nearest(s.V(p), .2)
        if g[0] is None: return p
        c, n = np.array(g[0]), np.array(g[1]); e = (p - c) @ n; return p + n * (by - e) if e < by else p
    def put(s, P, T, UV, tone=1., sw=None, kind=5, nrm=None): P = np.asarray(P, float); s.N.append(np.full(P.shape, np.nan) if nrm is None else nrm); s.X.append(P); s.T.append(np.asarray(T) + s.n); s.UV.append(np.asarray(UV, float)); s.tone.append(np.broadcast_to(np.asarray(tone, float).reshape(-1, 1) if np.ndim(tone) else tone, (len(P), 3)).copy()); s.sw.append(np.full(len(P), np.nan) if sw is None else np.broadcast_to(np.asarray(sw, float), (len(P),)).copy()); s.k.append(np.full(len(T), kind)); s.n += len(P)
    def far(s, az, el, c=C0):
        """how far out the head is, that way"""
        k = (round(az, 1), round(el, 1)); s.r_ = getattr(s, 'r_', {})
        if k not in s.r_: u = look(az, el); s.r_[k] = float((s.hit(u, c)[0] - c) @ u)
        return s.r_[k]
    def lay(s, keys, w, col, part, m=6, tone=(.62, 1.), sw=None, flip=False, fall=0., out=(0, 0), curl=(0, 0, 0), arch=.16, roll=0., c=C0, twist=0., rnd=.30):
        """one lock, laid like a shingle. keys: (az, el, height over the head) from its root to its tip. fall: and then that far straight down, drifting by out (sideways away from the head, back). curl: (how wide, turns, where it starts). the light on it is the light on all of the hair, more than its own"""
        from scipy.interpolate import PchipInterpolator as I; K = np.asarray(keys, float); t = np.r_[0, np.cumsum(np.hypot(np.hypot(np.diff(K[:, 0]) * np.cos(np.radians((K[1:, 1] + K[:-1, 1]) / 2)), np.diff(K[:, 1])) * .0018, np.diff(K[:, 2])) + 1e-5)]; Lk = t[-1]; L = Lk + fall; mk = max(2, round(m * Lk / L)) if fall else m; q = I(t / Lk, K)(np.linspace(0, 1, mk + 1)); P = [c + look(a, e) * (s.far(a, e, c) + h) for a, e, h in q]
        if fall:
            d = unit(P[-1] - P[-2]); o = unit((P[-1] - c) * [1, 1, 0]); n = m - mk
            for i in range(n): d = unit(d * .5 + np.array([0, 0, -1.]) * .7 + o * out[0] + np.array([0, out[1], 0])); P.append(P[-1] + d * fall / n)
        s.ribbon(np.array(P), w, col, part, tone, sw, flip, curl, arch, roll, c, twist, rnd=rnd)
    def ribbon(s, P, w, col, part, tone=(.62, 1.), sw=None, flip=False, curl=(0, 0, 0), arch=.16, roll=0., c=C0, twist=0., clear=None, rnd=.30):
        """a lock along points. clear: not nearer to the head than that. rnd: how much the light makes of its own roundness"""
        P = np.asarray(P, float); n_ = len(P); f = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f /= f[-1]; D = unit(np.gradient(P, axis=0)); N = unit(P - c); N[P[:, 2] < .02] = unit((P - c) * [1, 1, .2])[P[:, 2] < .02]; S = unit(np.cross(D, N)); U = unit(np.cross(S, D)); a = roll + twist * f; S, U = S * np.cos(a)[:, None] + U * np.sin(a)[:, None], U * np.cos(a)[:, None] - S * np.sin(a)[:, None]
        if curl[0]: a = curl[2] + f * curl[1] * 2 * math.pi; k = curl[0] * ss(0, .3, f); P = P + S * (np.cos(a) * k)[:, None] + U * (np.sin(a) * k)[:, None] * .8
        if clear is not None: P = np.array([s.out(p_, clear * min(1, g_ * 6)) for p_, g_ in zip(P, f)])
        W = w * (.70 + .30 * ss(0, .35, f)) * (1 - .15 * ss(.6, 1, f)); G = np.stack([P - S * W[:, None] / 2, P + U * (W * arch)[:, None], P + S * W[:, None] / 2], 1); nr = np.stack([unit(N * .8 + U * .2 - S * rnd), unit(N * .8 + U * .2), unit(N * .8 + U * .2 + S * rnd)], 1).reshape(-1, 3); G = G.reshape(-1, 3); F = []
        for i in range(n_ - 1):
            for j in (0, 1): a, b = i * 3 + j, i * 3 + j + 1; F += [(a, b, b + 3), (a, b + 3, a + 3)]
        F = np.array(F); x = np.array([.03, .5, .97]); x = x[::-1] if flip else x; uv = np.stack([np.broadcast_to((col + x) / COLS, (n_, 3)), np.broadcast_to((part * (1 - f * .995))[:, None], (n_, 3))], -1).reshape(-1, 2)
        if (np.cross(G[F[:, 1]] - G[F[:, 0]], G[F[:, 2]] - G[F[:, 0]]) * nr[F[:, 0]]).sum() < 0: F = F[:, [0, 2, 1]]
        s.put(G, F, uv[F], np.repeat(np.interp(f, [0, .5, 1], [tone[0], tone[1], tone[1]]), 3), None if sw is None else np.repeat(np.clip(sw * f, 0, 1), 3), kind=s.as_, nrm=nr)
    def tash(s, X, T, UV, kind, cols, part, rng, tone=(.75, 1.)):
        """a moustache, lock by lock: out from under the nose, down and to the sides, and over the edge of the lip. places are places on the sheet (mir: from the middle, y: from the top)"""
        k = kind == 0; U = UV[k]; Q = X[T[k]]; fn = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])); s.as_ = 6
        def skin(u, y):
            p = np.array([u, 1 - y]); a, b, c = U[:, 0], U[:, 1], U[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(np.abs(d) < 1e-12, 1e-12, d); w1 = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[1] - a[:, 1])) / d; w2 = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (p[0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; j = np.minimum(np.minimum(1 - w1 - w2, w1), w2).argmax(); w = np.clip([1 - w1[j] - w2[j], w1[j], w2[j]], 0, 1); w /= w.sum(); return w @ Q[j], fn[j]
        for y0, n, m0, L, h, l0 in ((.3860, 15, .060, .0125, .0036, .7), (.3775, 15, .055, .0165, .0052, .8), (.3695, 13, .044, .0190, .0060, .9)):      # from the lip up: what is higher lies over it
            for i in range(n):
                m = -m0 + 2 * m0 * (i + rng.uniform(.25, .75)) / n; a_ = abs(m) / .060; sg = np.sign(m); y = y0 + .0190 * a_ ** 2.1; ln = L * rng.uniform(.85, 1.15); sl = .25 + .95 * a_; d = np.array([sg * sl, 1.]) / math.hypot(sl, 1.); p0, n0 = skin(.5 + m, y); p1, n1 = skin(.5 + m + d[0] * ln * .9, min(y + d[1] * ln * .9, .3965 + .016 * a_ ** 2)); v = unit(p1 - p0); nn = unit(n0 + n1 + np.array([0, -1.2, 0])); g = np.array([sg * .30 * a_, -.10, -1.]); g = unit(g); R = float(np.linalg.norm(p1 - p0)) + .0015
                P = np.array([p0 + nn * .0006, p0 + v * R * .30 + nn * h * .80, p0 + v * R * .62 + nn * h * 1.05, p0 + v * R * .90 + nn * h * .95, p0 + v * R * .98 + g * .0042 + nn * h * .70]); s.ribbon(P, .0088 * rng.uniform(.85, 1.15), int(rng.choice(cols)), part, (tone[0], tone[1] * rng.uniform(.86, 1.08)), None, rng.random() < .5, (0, 0, 0), .22, rng.uniform(-.2, .2), rnd=.25)
        s.as_ = 5
    def shell(s, X, T, UV, kind, hv, fn, z=.10, sub=2):
        """the painted part of the head, but finer, and then pushed into a shape: fn(points, how much hair there is) -> points. what it was made of goes"""
        t = np.nonzero((kind == 0) & (hv[T].max(1) > .05) & (X[T][:, :, 2].max(1) > z))[0]; P, Q, H = X[T[t]], UV[t], hv[T[t]]; s.gone = t
        for _ in range(sub): mid = lambda A: np.stack([(A[:, 0] + A[:, 1]) / 2, (A[:, 1] + A[:, 2]) / 2, (A[:, 2] + A[:, 0]) / 2], 1); cut = lambda A, M: np.concatenate([np.stack([A[:, 0], M[:, 0], M[:, 2]], 1), np.stack([M[:, 0], A[:, 1], M[:, 1]], 1), np.stack([M[:, 2], M[:, 1], A[:, 2]], 1), np.stack([M[:, 0], M[:, 1], M[:, 2]], 1)]); P, Q, H = cut(P, mid(P)), cut(Q, mid(Q)), cut(H, mid(H))
        V = np.round(np.c_[P.reshape(-1, 3), Q.reshape(-1, 2)], 5); V, i = np.unique(V, axis=0, return_inverse=True); h = np.zeros(len(V)); h[i.ravel()] = H.ravel(); s.put(fn(V[:, :3], h), i.reshape(-1, 3), V[:, 3:][i.reshape(-1, 3)], kind=0)
    def box(s, line, top, part, cols=(0, 4), edge=.008, lean=0., fuzz=.0008, dome=.004, back=0., bump=0., n=56, seed=3, tone=(.70, 1.), times=3, cap=None, v0=lambda a: 0., rim=0):
        """cut with a ruler. line(a): where it begins (height), all round; a: 0 in front, round by her left. it follows the head up to where that is widest, and from there it goes straight up.
        top: how high; edge: how round the edge is; cap: which drawn ones are on top; v0(a): how thick it is where it begins, 0: single curls, .16: all there; rim: so many little ones along the edge"""
        from scipy.ndimage import gaussian_filter1d as g1; a = np.linspace(-math.pi, math.pi, n + 1); rng = np.random.default_rng(seed); ax = np.array([0, .012, 0.]); z0 = np.array([line(x) for x in a]); round_ = lambda q, w: (lambda m: np.r_[m, m[:1]])(g1(q[:-1], w, axis=0, mode='wrap'))
        ray = lambda x, z: float(np.linalg.norm((s.hit(np.array([math.sin(x), -math.cos(x), 0.]), ax + [0, 0, z], .25)[0] - ax)[:2])); f = np.array([0, .07, .15, .25, .37, .5, .64, .8, 1.]); tp = lambda y: top - lean * (y + .09); bk = back * ss(0, 1, -np.cos(a)); zt = tp(-.085 * np.cos(a)) - edge
        Z = z0[None] + (zt - z0)[None] * f[:, None]; rs = np.array([[ray(x, min(z, .150)) for x, z in zip(a, q)] for q in Z]); rs = np.maximum.accumulate(rs, 0); rs = np.array([round_(q, 1.) for q in rs]); R = (rs + .0006 + .0012 * ss(0, .2, f)[:, None]) * (1 - bk * f[:, None] ** 1.5); V0 = np.array([v0(x) for x in a]); rows = [(r, z) for r, z in zip(R, Z)]; V = [V0 + (.80 - V0) * t for t in f]; R1 = R[-1]
        for b in (30, 60, 90): b_ = math.radians(b); rows.append((R1 - edge * (1 - math.cos(b_)), tp(-R1 * np.cos(a)) - edge * (1 - math.sin(b_)))); V.append(np.full(n + 1, .80 + .20 * b / 90))
        nw = len(rows)
        for t in (.86, .66, .42, .18, .0): r = (R1 - edge) * t; rows.append((r, tp(-r * np.cos(a)) + dome * (1 - t * t))); V.append(np.zeros(n + 1))
        P = np.array([np.c_[r * np.sin(a), ax[1] - r * np.cos(a), z] for r, z in rows]); j = rng.normal(size=P.shape) * fuzz; an = a[None, :, None]; zz = P[..., 2:3]; j = j + (P - [0, .012, .16]) / .09 * (np.sin(an * 7 + zz * 90) * np.sin(zz * 160 + an * 4 + 1) * .7 + np.sin(an * 13 + 2 + zz * 210) * .5) * bump; j[:3] *= np.array([0, .2, .5])[:, None, None]; j[:, -1] = j[:, 0]; P = P + j; V = np.array(V); u0, u1 = (cols[0] + .04) / COLS, (cols[1] - .04) / COLS; tri = lambda x: np.abs((x % 2) - 1); F, UV = [], []; idx = lambda i, j: i * (n + 1) + j; c0, c1 = ((cap[0] + .05) / COLS, (cap[1] - .05) / COLS) if cap else (u0, u1)
        def uv(i, j, flat):
            if flat: x, y = P[i, j, 0] / .24 + .5, (P[i, j, 1] - .01) / .24 + .5; return (c0 + (c1 - c0) * np.clip(x, 0, 1), part * (.20 + .78 * np.clip(y, 0, 1)))
            return (u0 + (u1 - u0) * tri(a[j] / math.pi * times), part * (.01 + .97 * V[i, j]))
        for i in range(len(rows) - 1):
            fl = i >= nw - 1
            for j_ in range(n): q = [(i, j_), (i, j_ + 1), (i + 1, j_ + 1), (i + 1, j_)]; F += [[idx(*q[0]), idx(*q[1]), idx(*q[2])], [idx(*q[0]), idx(*q[2]), idx(*q[3])]]; w = [uv(*x, fl) for x in q]; UV += [[w[0], w[1], w[2]], [w[0], w[2], w[3]]]
        tn = np.repeat(np.r_[np.interp(f, [0, .5, 1], [tone[0], .5 * (tone[0] + tone[1]), tone[1]]), np.full(len(rows) - len(f), tone[1])], n + 1); s.put(P.reshape(-1, 3), F, UV, tn)
        for i in range(rim):      # its outline is not a line
            x = (i + rng.random()) / rim * n; j0 = int(x) % n; k = rng.integers(nw - 4, nw); p = P[k, j0] + (P[k, j0 + 1] - P[k, j0]) * (x % 1); b_ = math.radians((0, 30, 60, 90)[k - nw + 4] + rng.normal() * 8); o = np.array([math.sin(a[j0]), -math.cos(a[j0]), 0]) * math.cos(b_) + np.array([0, 0, 1.]) * math.sin(b_); t = np.array([math.cos(a[j0]), math.sin(a[j0]), 0]); w = .008 + .004 * rng.random(); h = .0045 + .0030 * rng.random(); G = np.array([p - t * w - o * .002, p + t * w - o * .002, p + t * w + o * h, p - t * w + o * h]); c_ = (rng.integers(cols[0], cols[1]) + .1 + .4 * rng.random()) / COLS; e = .4 / COLS; U = np.array([(c_, part * .17), (c_ + e, part * .17), (c_ + e, part * .01), (c_, part * .01)]); Q = np.array([(0, 1, 2), (0, 2, 3)]); s.put(G, Q, U[Q], tone[1], nrm=np.tile(o, (4, 1)))
    def join(s, o): [getattr(s, k).extend(getattr(o, k)) for k in ('X', 'UV', 'tone', 'sw', 'k', 'N')]; s.T += [t + s.n for t in o.T]; s.n += o.n
    def all(s): return dict(gone=s.gone, X=np.vstack(s.X), T=np.vstack(s.T), UV=np.vstack([u.reshape(-1, 3, 2) for u in s.UV]), tone=np.vstack(s.tone), sw=np.concatenate(s.sw), nrm=np.vstack(s.N), kind=np.concatenate(s.k)) if s.X else None
def look(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])      # az: 0 in front, 90 her left. el: 90 straight up
