"""Nell's face. One soft skin with real almond openings in it; shallow eyes sit behind the skin, and the upper lids
slide out from under a fold, the way a good puppet's do. The skin is cut along the lines that matter (lids, fold,
lips), wrapped onto a clay head, and painted flat like an old console face map: art/tex/face_josie.png.

All measurements are metres from HC, the middle of her head. x is her left, -y is forward, z is up."""
from sculpt import *
from mathutils.geometry import delaunay_2d_cdt
from PIL import Image

HC = np.array([0, -.002, 1.295]); C0 = np.array([0, 0, -.010])          # C0: where the skin is wrapped from
OLD = hexc('#d9a27e'); TONE = hexc('#efc4ab') / OLD; SKIN, BLUSH = OLD * TONE, hexc('#e08f7c'); LASH = hexc('#1c1110')
OX, EX, EY, EZ = .0440, .0385, -.0725, -.0010                            # middle of the opening; middle of the (mostly hidden) eye. it sits nose-ward, so the outer corner falls back
RE, RL, RF = .0365, .0381, .0399                                         # eye, lid, skin
A1, E0, E1 = 2.05, -1.40, .98                                            # how far round the skin goes

# ------------------------------------------------------------------ the shapes that make it her
def almond(t):
    """opening of her left eye, from inner corner (t=-1) to outer (t=1): x, upper z, lower z"""
    x = .0238 * t + .0004; b = -.0021 + .0052 * (t * .5 + .5)               # the outer corner sits a little higher
    up = .0156 * (1 - np.abs(t - .02 * (1 - t * t)) ** 2.2) ** .78; lo = .0088 * (1 - np.abs(t - .10 * (1 - t * t)) ** 2.1) ** .95
    return x, b + up, b - lo
def margin(t):
    """edge of the resting upper lid: a strip of lid shows above it"""
    x, u, l = almond(t); return u - .0032 * (1 - np.abs(t) ** 2.4) - .0003
CLOSED = .575                                                             # the same number as in nell.js
def follow(t):
    """how far each part of the lid travels when it shuts, so that its edge lands along the lower lid from corner to corner"""
    t = np.clip(t, -1, 1); x, u, l = almond(t); z = margin(t); rho2 = RL * RL - (x + OX - EX) ** 2
    down = z * math.cos(CLOSED) - np.sqrt(rho2 - z * z) * math.sin(CLOSED); return np.clip((z - l - .0036 * (1 - t * t) ** .6 - .0002) / (z - down), 0, 1)
def lipline(x):
    """a private smile: her left corner is up, and the middle dips"""
    q = x / .0272; return -.0692 + .0011 * np.cos(np.clip(q, -1, 1) * math.pi * 1.0) * -1 * .55 + .0024 * q * q + .0013 * np.clip(q, -1, 1) ** 3 + .0006
UPPER = np.array([(-.0268, -.0002), (-.0165, .0040), (-.0066, .0064), (-.0024, .0066), (.0, .0057), (.0024, .0066), (.0066, .0064), (.0165, .0042), (.0273, .0002)])
LOWER = np.array([(-.0268, -.0004), (-.0165, -.0056), (-.0075, -.0086), (.0, -.0093), (.0075, -.0086), (.0165, -.0056), (.0273, -.0002)])
def lip_top(x): return lipline(x) + np.interp(x, UPPER[:, 0], UPPER[:, 1])
def lip_bot(x): return lipline(x) + np.interp(x, LOWER[:, 0], LOWER[:, 1])
BROW = np.array([(.0190, .0392), (.0280, .0412), (.0400, .0435), (.0525, .0436), (.0630, .0396), (.0710, .0338)])

OPENING = [((0, -.135, -.035), (.1040, .112, .115)), ((0, -.135, .012), (.097, .108, .074))]    # what the hair leaves uncovered (nell.py cuts it, paint() shades it)
def clay():
    h = Clay()
    h.add(ell([0, .012, .043], (.124, .131, .115)), SKIN)                          # skull: the crown is where it was, so the hair still fits
    h.add(ell([0, -.0269, -.0379], (.0730, .0900, .0610)), SKIN, .042)              # middle of the face
    # from the cheekbones down: one soft curve in to a small round chin, and a line under the jaw that climbs to the ear
    h.add(ell([0, -.0458, -.0568], (.0670, .0185, .0438)), SKIN, .040)
    h.add(ell([0, -.0872, -.1042], (.0235, .0285, .0150)), SKIN, .030)
    for s in (1, -1): h.add(ell([s * .0530, -.0720, -.0360], (.0225, .0290, .0230)), SKIN, .032)     # cheeks
    for s in (1, -1): h.add(ell([s * .0325, -.0790, -.0850], (.0120, .0099, .0085)), SKIN, .036)     # and what fills in between a cheek and the chin
    for s in (1, -1):
        h.cut(ell([s * .043, -.139, .004], (.032, .022, .021)), .026)              # sockets
        h.add(ell([s * .043, -.100, .040], (.036, .016, .012)), SKIN, .024)        # brow bone
        h.cut(ell([s * .103, -.082, .050], (.015, .034, .034)), .024)              # corners of the forehead
        h.cut(ell([s * .078, -.121, .000], (.0125, .022, .015)), .020)             # outer corners and temples
        h.cut(ell([s * .0215, -.129, -.001], (.0085, .018, .011)), .012)              # inner corners
        h.add(ell([s * EX, EY, EZ], (RF,) * 3), SKIN, .007)                        # the eye pushes the lids out
    h.add(path([[0, -.108, .026], [0, -.1130, .000], [0, -.1240, -.025]], [.0092, .0070, .0080]), SKIN, .018)
    h.add(ell([0, -.1290, -.0325], (.0104, .0112, .0098)), SKIN, .010)             # tip
    for s in (1, -1): h.add(ell([s * .0092, -.1190, -.0370], (.0060, .0090, .0058)), SKIN, .007)
    h.add(ell([0, -.0975, -.0700], (.036, .0165, .024)), SKIN, .026)               # the lips have something to sit on
    return h
H = clay()
def dirs(a, e): return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)
def angles(p): d = np.asarray(p, float) - C0; return np.stack([np.arctan2(d[..., 0], -d[..., 1]), np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1]))], -1)
def g(x, s): return np.exp(-(x / s) ** 2)
def detail(p):
    """small things pressed in with a thumb"""
    x, z = p[..., 0], p[..., 2]; front = np.clip((-p[..., 1] - .06) / .03, 0, 1); q = np.clip(1 - (np.abs(x) / .0283) ** 4, 0, 1); l = lipline(x); up, lo = lip_top(x), lip_bot(x); d = 0 * x
    tu = np.clip((z - l) / (up - l + 1e-5), 0, 1); tl = np.clip((l - z) / (l - lo + 1e-5), 0, 1); d += q * .0024 * np.sin(np.pi * np.where(z > l, tu, 0)) ** .8 + q * .0028 * np.sin(np.pi * np.where(z < l, tl, 0)) ** .8
    d -= .0034 * g(z - l, .0017) * np.clip(1 - (np.abs(x) / .0294) ** 6, 0, 1)
    for s, k in ((1, 1.), (-1, .8)): d -= .0016 * k * g(np.hypot(x - s * .0297, z - lipline(s * .0283)), .0042)
    d -= .0011 * g(x, .0032) * g(z + .0555, .0060); d -= .0022 * g(x, .016) * g(z + .0855, .0042)
    return d * front
def wrap(a, e, extra=True):
    """send a thread out from C0 until it meets the clay"""
    D = dirs(np.asarray(a, float), np.asarray(e, float)); lo = np.full(D.shape[:-1], .02); hi = np.full(D.shape[:-1], .21)
    for _ in range(26):
        m = (lo + hi) / 2; ins = H.eval(C0 + D * m[..., None]) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    p = C0 + D * lo[..., None]
    return p + D * detail(p)[..., None] if extra else p
def onface(x, z, off=0.):
    """the point of the skin that is seen at (x, z) from in front"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); lo = np.full(x.shape, -.22); hi = np.full(x.shape, -.02)
    for _ in range(26):
        m = (lo + hi) / 2; ins = H.eval(np.stack([x, m, z], -1)) < 0; hi = np.where(ins, m, hi); lo = np.where(ins, lo, m)
    return np.stack([x, lo - off, z], -1)
WK = 1.05
def uvof(a, e): return np.stack([.5 + .5 * np.tanh(a * WK) / math.tanh(2.1 * WK), (e - E0) / (E1 - E0)], -1)

# ------------------------------------------------------------------ skin
def ring(k, n=26, s=1):
    """loop round the eye. k<0 inside the opening, k>0 out over the lids (metres)"""
    t = np.cos(np.linspace(math.pi, 0, n // 2 + 1)); x, u, l = almond(t); P = np.concatenate([np.stack([x, u], -1), np.stack([x, l], -1)[-2:0:-1]])
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.stack([-T[:, 1], T[:, 0]], -1); N /= np.linalg.norm(N, axis=1)[:, None]; P = P + N * k * np.where(np.abs(N[:, :1]) > .8, .8, 1)
    return np.c_[P[:, 0] * s + OX * s, P[:, 1] + EZ]
def inside(p, poly):
    x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool); X, Y = poly[:, 0], poly[:, 1]; j = len(poly) - 1
    for i in range(len(poly)): r ^= ((Y[i] > y) != (Y[j] > y)) & (x < (X[j] - X[i]) * (y - Y[i]) / (Y[j] - Y[i] + 1e-12) + X[i]); j = i
    return r
def on_eye(xz, R, s): y = EY - np.sqrt(np.maximum(R * R - (xz[:, 0] - s * EX) ** 2 - (xz[:, 1] - EZ) ** 2, 1e-6)); return np.c_[xz[:, 0], y, xz[:, 1]]

def skin():
    pts, edges = [], []; opening = {}; second = {}
    def loop(q, closed=True):
        k = len(pts); pts.extend(map(tuple, q)); n = len(q); edges.extend((k + i, k + (i + 1) % n) for i in range(n if closed else n - 1)); return np.arange(k, k + n)
    for s in (1, -1):
        rim = angles(on_eye(ring(0, s=s), RF, s)); opening[s] = (loop(rim), rim)
        loop(angles(on_eye(ring(.0019, s=s), RF + .0004, s))); second[s] = pts[-26:]
        for k in (.0042, .0074): xz = ring(k, 24, s); loop(angles(onface(xz[:, 0], xz[:, 1])))
    x = np.linspace(-.0283, .0283, 19); ml = onface(x, lipline(x)); loop(angles(ml), False)
    x = np.linspace(-.0236, .0240, 13); loop(angles(onface(x, lip_top(x))), False); loop(angles(onface(x, lip_bot(x))), False)
    for k, n in ((.0040, 20), (.0095, 18)):                       # two rounds of support outside the lips, so that their shape dies away softly into the cheek
        t = np.linspace(0, TAU, n, endpoint=False); x, z = np.cos(t) * (.0290 + k), -.0698 + .0012 * np.cos(t) + np.sin(t) * np.where(np.sin(t) > 0, .0082 + k, .0108 + k); loop(angles(onface(x, z)))
    # the rest is scattered, close together where the face is busy, and the same on both sides
    fixed = np.array(pts); rng = np.random.default_rng(4)
    def room(q):
        a, e = np.abs(q[..., 0]), q[..., 1]; x, z = np.sin(a) * np.cos(e) * .12, C0[2] + np.sin(e) * .12
        eye = np.hypot((x - OX) / 1.4, z - EZ); m = np.hypot(x / 1.35, z + .070); n = np.hypot(x * 1.2, z + .032)
        r = np.where(np.abs(np.hypot(a - .1, (e + .15) * 1.1) - .95) < .42, .082, .112); r = np.where((e < -.18) & (e > -1.15) & (a < 1.55), .058, r); r = np.minimum(r, .040 + np.maximum(eye - .020, 0) * 3.4); r = np.minimum(r, .026 + np.maximum(m - .012, 0) * 3.6); r = np.minimum(r, .032 + np.maximum(n - .014, 0) * 3.8); return r
    keep = np.zeros((0, 2)); allp = fixed.copy(); cand = np.c_[rng.uniform(0, A1, 26000), rng.uniform(E0, E1, 26000)]; mid = np.c_[np.zeros(90), np.linspace(E0, E1, 90)]
    edge = [(q, E0) for q in np.linspace(0, A1, 9)] + [(q, E1) for q in np.linspace(0, A1, 14)] + [(A1, q) for q in np.linspace(E0, E1, 14)]; cand = np.concatenate([np.array(edge), mid, cand]); rr = room(cand); new = []
    lines = np.concatenate([fixed[i] + (fixed[j] - fixed[i]) * q for q in np.linspace(.1, .9, 9)[:, None] for i, j in [np.array(edges).T]])     # and nothing may fall beside a drawn line, or a splinter is left between them
    for c, r in zip(cand, rr):
        sc = np.array([max(.35, math.cos(c[1])), 1]); d = np.abs(allp - c) * sc
        if (np.hypot(d[:, 0], d[:, 1]) < r * .86).any() or (0 < c[0] < r * .42): continue
        if any(inside(c[None], opening[1][1])): continue
        if min(np.hypot(*(np.abs(lines - c * k) * sc).T).min() for k in ([1, 1], [-1, 1])) < r * .5: continue
        two = [c] if c[0] == 0 else [c, c * [-1, 1]]; new += two; allp = np.vstack([allp, two])
    pts += [tuple(c) for c in new]
    from mathutils import Vector as V2
    vo, _, fo, ov, _, _ = delaunay_2d_cdt([V2(p) for p in pts], edges, [], 0, 1e-7); vo = np.array([tuple(v) for v in vo]); fo = np.array([tuple(f) for f in fo]); back = np.full(len(pts), -1)
    for i, o in enumerate(ov):
        for k in o: back[k] = i
    mid_ = vo[fo].mean(1); drop = inside(mid_, opening[1][1]) | inside(mid_, opening[-1][1]); fo = fo[~drop]
    P = wrap(vo[:, 0], vo[:, 1]); uv = uvof(vo[:, 0], vo[:, 1])
    A_, B_, C_ = P[fo[:, 0]], P[fo[:, 1]], P[fo[:, 2]]; flipd = np.einsum('ij,ij->i', np.cross(B_ - A_, C_ - A_), A_ - C0) < 0; fo[flipd] = fo[flipd][:, ::-1]
    A_, B_, C_ = P[fo[:, 0]], P[fo[:, 1]], P[fo[:, 2]]; thin = np.max([((q - w) ** 2).sum(1) for q, w in ((A_, B_), (B_, C_), (C_, A_))], 0) / np.linalg.norm(np.cross(B_ - A_, C_ - A_), axis=1); assert thin.max() < 30, 'a splinter in her face: %.0f' % thin.max()
    F = [(*f, f[2]) for f in fo]
    # turn the edge of each opening inward so that it has a thickness
    for s in (1, -1):
        o = back[opening[s][0]]; n = len(o); xz = ring(0, s=s); up = np.arange(n) <= n // 2; q = ring(-.0007, s=s); deep = on_eye(q, RL + .0002, s); low = on_eye(q, RE + .0001, s); w = np.where(up[:, None], deep, low)
        P[o] = on_eye(xz, RF, s); k = len(P); a2 = angles(w); c2 = uvof(*angles(on_eye(ring(-.0016, s=s), RF, s)).T); P = np.vstack([P, w]); uv = np.vstack([uv, c2])
        for i in range(n):
            j = (i + 1) % n; f = (o[i], o[j], k + j, k + i); a, b, c = P[o[i]], P[o[j]], P[k + j]; N = np.cross(b - a, c - a); mid3 = np.array([s * EX, a[1], EZ]); F.append(f if N @ (mid3 - a) > 0 else f[::-1])
    F = np.array(F); return P, F, uv[F], np.ones((len(P), 3))

def weights(P):
    """what moves when she does: corners of the mouth, cheeks, lower lids"""
    o = {}; x, z, y = P[:, 0], P[:, 2], P[:, 1]; fr = y < -.03
    for s, n in ((1, 'L'), (-1, 'R')):
        cx, cz = s * .0283, lipline(s * .0283); d = np.hypot((x - cx) / 1.15, z - cz); o['smile' + n] = fr * .92 * np.exp(-(d / .0125) ** 2)
        d = np.hypot((x - s * .058) / 1.2, z + .036); o['cheek' + n] = fr * .75 * np.exp(-(d / .020) ** 2)
        lx, u, l = almond(np.clip((x * s - OX) / .0238, -1, 1)); below = np.clip(((EZ + l + .0035) - z) / .003, 0, 1) * np.exp(-np.maximum(EZ + l - z, 0) / .0040) * (np.abs(x * s - OX) < .0275) * (np.abs(z - EZ) < .03); o['low' + n] = fr * below
    T = sum(o.values()); k = np.where(T > 1, 1 / np.maximum(T, 1e-6), 1); o = {n: w * k for n, w in o.items()}; o['head'] = 1 - np.minimum(T, 1); return o

# ------------------------------------------------------------------ parts
def bones(B):
    for s, n in ((1, 'L'), (-1, 'R')):
        e = HC + [s * EX, EY, EZ]; B('eye' + n, e, 'head'); B('lid' + n, e, 'head'); B('low' + n, e, 'head')
        B('brow' + n, HC + [0, .01, .022], 'head'); m = onface(s * .043, .041); B('tilt' + n, HC + m, 'brow' + n)
        B('smile' + n, HC + onface(s * .0283, lipline(s * .0283)), 'head'); B('cheek' + n, HC + onface(s * .058, -.036), 'head')

def build(P, HAIR, HAIRL):
    v, f, u, c = skin(); P.add((v + HC, f, u, c), 'face_josie', lambda w: weights(w - HC))
    for s, n in ((1, 'L'), (-1, 'R')):
        E_ = HC + [s * EX, EY, EZ]
        # eye: only the front of it was ever made. u runs 0..1 for her left eye and 2..3 for her right
        nx, nz = 15, 11; D_ = OX - EX; gx, gz = np.meshgrid(s * D_ + np.linspace(-.0262, .0262, nx), np.linspace(-.0190, .0190, nz)); q = np.stack([gx, -np.sqrt(np.maximum(RE * RE - gx * gx - gz * gz, 1e-6)), gz], -1).reshape(-1, 3)
        fc = np.array([(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]); uv = np.stack([(q[:, 0] - s * D_) / .06 + .5 + (0 if s > 0 else 2), q[:, 2] / .06 + .5], -1)
        P.add((q + E_, fc, uv[fc], np.ones((len(q), 3))), 'eye_josie', 'head')
        # upper lid: a shell that lives inside her forehead and comes down to blink
        nu, nv = 15, 9; tt = np.linspace(-1.16, 1.14, nu); V = []               # the first row is the edge of the lid, turned in to touch the eye
        for j in (0, *range(nv - 1)):
            for t in tt:
                R_ = RE + .0002 if len(V) < nu else RL
                x, up, lo = almond(np.clip(t, -1, 1)); x = .0238 * t + .0004; z = margin(np.clip(t, -1, 1)) - max(0, abs(t) - 1) * .02; x += D_; rho = math.sqrt(max(R_ * R_ - x * x, 1e-6)); ph = math.asin(np.clip(z / rho, -1, 1)) + 1.25 * (j / (nv - 2)) ** 1.5; V.append((s * x, -rho * math.cos(ph), rho * math.sin(ph)))
        V = np.array(V); fc = np.array([(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]); fc = fc if s > 0 else fc[:, ::-1]
        col = np.array([LASH * 1.15 if j < 0 else mix(SKIN * np.array([.84, .70, .66]), SKIN * np.array([.95, .85, .81]), min(1, j / 2)) * (1 - np.array([.36, .30, .29]) * np.clip((j + .4) / 3.6, 0, 1) ** .8) for j in range(-1, nv - 1) for _ in tt]); go = np.tile(follow(tt), nv); P.add((V + E_, fc, V[fc][..., [0, 2]] * 3, col), 'plaster', lambda q, go=go, n=n: {'lid' + n: go, 'head': 1 - go}, shade=0.)
        L = []; W = []; tl_ = np.linspace(-.98, 1.10, 17)
        for t in tl_:
            x = .0238 * t + .0004; z = margin(np.clip(t, -1, 1)) + max(0, t - 1) * .010; R_ = RL + .0005; x += D_; rho = math.sqrt(max(R_ * R_ - x * x, 1e-6)); ph = math.asin(np.clip(z / rho, -1, 1)); L.append(E_ + [s * x, -rho * math.cos(ph), rho * math.sin(ph)]); k = (t + .98) / 2.08; W.append((.0008 + .0017 * math.sin(math.pi * k ** 1.5) ** .8, .0009 + .0008 * math.sin(math.pi * k)))
        go = follow(tl_); go = np.concatenate([np.repeat(go, 6), go[[0, -1]]]); P.add(tube(L, W, 6, LASH, ex=(0, 0, 1)), 'hair', lambda q, go=go, n=n: {'lid' + n: go, 'head': 1 - go}, shade=0.)
        for i in range(17):
            t = -.80 + 1.86 * i / 16; x = .0238 * min(t, 1.04) + .0004; z = margin(np.clip(t, -1, 1)); x += D_; rho = math.sqrt(max((RL + .0006) ** 2 - x * x, 1e-6)); ph = math.asin(np.clip(z / rho, -1, 1)); b = E_ + [s * x, -rho * math.cos(ph), rho * math.sin(ph)]; ln = .0050 + .0052 * max(0, (t + .5) / 1.55) ** 1.2; dr = np.array([s * (.10 + .62 * max(0, t)), -.80, .30]); dr /= np.linalg.norm(dr); g1 = float(follow(np.array([t]))[0])
            P.add(tube([b, b + dr * ln * .55 + [0, 0, .0004], b + dr * ln + [0, 0, .0030]], [.00075, .00055, .00008], 4, LASH), 'hair', {'lid' + n: g1, 'head': 1 - g1} if 0 else (lambda q, g1=g1, n=n: {'lid' + n: np.full(len(q), g1), 'head': np.full(len(q), 1 - g1)}), shade=0.)
        # eyebrow: one soft auburn stroke, with the hairs at its top edge left a little untidy
        rng = np.random.default_rng(21); t = np.linspace(0, 1, len(BROW)); AUB, AUBL = mix(HAIR, SKIN, .10), mix(mix(HAIR, HAIRL, .30), SKIN, .12)
        at = lambda k, dz=0., off=.0003: HC + onface(s * np.interp(k, t, BROW[:, 0]), np.interp(k, t, BROW[:, 1]) + dz, off); wd = lambda k: .0027 * np.interp(k, (0, .10, .32, .62, .86, 1), (.55, .92, 1, .80, .46, .14))
        kk = np.linspace(0, 1, 17); P.add(tube([at(k) for k in kk], [(wd(k), .0008) for k in kk], 8, np.array([mix(AUB, AUBL, .25 + .35 * k) for k in kk]), (9, 9), ex=(0, 0, 1)), 'felt', 'tilt' + n)
        for i in range(34):
            k0 = .0 + .026 * i; w = wd(k0); ln = rng.uniform(.10, .15); a_ = w * rng.uniform(-.9, .75)
            P.add(tube([at(k0, a_, .0007), at(k0 + ln * .5, a_ + .0009, .0009), at(k0 + ln, a_ + .0016 * (1 - k0), .0003)], [(.0008, .0004), (.0008, .0005), (.0002, .0002)], 5, mix(AUB, AUBL, .25 + .35 * k0), ex=(0, 0, 1)), 'felt', 'tilt' + n)

# ------------------------------------------------------------------ paint
def paint(n=1024):
    g_ = lambda f: srgb  # noqa
    m = n // 2; uu, vv = np.meshgrid((np.arange(m) + .5) / m, 1 - (np.arange(m) + .5) / m); a = np.arctanh((uu - .5) * 2 * math.tanh(2.1 * WK)) / WK; e = E0 + vv * (E1 - E0)
    Q = np.concatenate([wrap(a[i:i + 32], e[i:i + 32], False) for i in range(0, m, 32)]); up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((n, n), Image.BICUBIC)); x, y, z = (up(Q[..., i]) for i in range(3)); fr = np.clip((-y - .035) / .03, 0, 1); ax = np.abs(x); rng = np.random.default_rng(8)
    wob = up(spectral(m, 2.2, 2, 30, 5)) - .5; wob2 = up(spectral(m, 1.6, 5, 60, 6)) - .5; im = np.tile(OLD, (n, n, 1)).astype(float); X = x + wob2 * .0014; Z = z + wob * .0014
    nq = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0)); nq /= np.linalg.norm(nq, axis=2)[..., None] + 1e-12; nq *= np.sign((nq * (Q - C0)).sum(2))[..., None]; under = up(np.clip(-nq[..., 2] - .30, 0, 1)); low = np.clip((-.030 - z) / .030, 0, 1)
    def lay(c, k): nonlocal im; im = mix(im, c, np.clip(k, 0, 1)[..., None])
    lay(hexc('#e6b58f'), .30 * g(np.hypot(x / 1.5, z - .045), .045) * fr); lay(hexc('#cd8a6a'), .28 * np.clip((ax - .080) / .04, 0, 1)); lay(hexc('#b8694c'), .60 * under * low)      # lit forehead, turned sides, and a warm shade wherever the jaw turns under
    lay(hexc('#cf8764'), .30 * (1 - .7 * low) * np.clip(wob * 2.4, 0, 1)); lay(hexc('#ecbb96'), .26 * (1 - .7 * low) * np.clip(-wob * 2.4, 0, 1))                                                                        # dabs of a warmer and a paler mix
    for s in (1, -1):
        d = np.hypot((X - s * .060) / 1.25, Z + .037 + .12 * (ax - .060)); lay(hexc('#dc8470'), .36 * g(d, .0275) * (1 + wob * .2) * fr); lay(hexc('#dc7a70'), .12 * g(d, .015) * fr)                              # cheeks
        ex, ez = x - s * OX, z - EZ; t = np.clip(ex * s / .0238, -1.25, 1.25); tc = np.clip(t, -1, 1); _, U, L = almond(tc); near = np.clip(1.22 - np.abs(t), 0, .22) / .22
        lay(hexc('#a8685e'), .36 * g(np.hypot(ex / 1.45, ez - .010), .019) * fr); lay(hexc('#8a5450'), .34 * g(np.hypot((ex * s - .012) / 1.5, ez - .012), .0095) * fr)                                                                                                      # warm lids and socket
        lay(hexc('#9a5848'), .40 * g(ez - U - .0008, .0020) * near * fr); lay(hexc('#744036'), .50 * g(ez - U + .0002, .0010) * near * fr)                                              # the fold over the lid
        lay(hexc('#a65f50'), .34 * g(ez - L + .0012, .0022) * near * fr); lay(hexc('#3a201c'), .72 * g(ez - L + .0002, .0011) * np.clip(t * .8 + .45, 0, 1) * near * fr)                        # lower lid, darker outside
        lay(hexc('#b8705c'), .10 * g(ez - L + .0088 + .003 * tc, .0026) * g(t + .25, .75) * fr)                                                                                      # a little tiredness
        ins = (ez < U - .0002) & (ez > L + .0002) & (np.abs(t) < 1.02); lay(hexc('#7d4a3b'), ins * (ez > (U + L) / 2) * .95); lay(hexc('#dc9a86'), ins * (ez <= (U + L) / 2) * .95)                # cut edge: dark above, wet below
        lay(hexc('#c9705e'), .7 * g(np.hypot(ex + s * .0238, ez + .0022), .0024) * fr)
        lay(hexc('#7d4236'), .52 * g(np.hypot((X - s * .0062) / 1.5, (Z + .0432)), .0023) * fr); lay(hexc('#b46b56'), .40 * g(np.hypot(x - s * .0155, z + .036), .0042) * fr)                    # nostrils
    lay(hexc('#cd7c66'), .09 * g(np.hypot(X / 1.15, Z + .033), .0125) * fr); lay(hexc('#efc3a0'), .34 * g(np.hypot(x / .7, z + .0265), .0062) * fr); lay(hexc('#b06d57'), .26 * g(np.hypot(x / 2.1, z + .0475), .0052) * fr)   # nose: pink, lit, shaded under
    lay(hexc('#b3705a'), .30 * g(np.hypot(x / 2.6, z + .0868), .0052) * fr); lay(hexc('#de9376'), .30 * g(np.hypot(x / 1.4, z + .102), .013) * fr)
    l = lipline(x); T_, B_ = lip_top(x), lip_bot(x); q = np.clip((.0282 - ax) / .0045, 0, 1) * fr; s_ = lambda d, w: np.clip(.5 + d / w, 0, 1)
    lay(hexc('#b9524f'), .80 * s_(T_ + wob2 * .0012 - z, .0022) * s_(z - l, .0008) * q); lay(hexc('#cc6660'), .80 * s_(z - B_ + wob2 * .0012, .0026) * s_(l - z, .0008) * q); lay(hexc('#eba59a'), .55 * g(np.hypot((x - .001) / 2.6, z - l + .0052), .0020) * q)
    lay(hexc('#6b2c28'), .80 * g(z - l, .00085) * np.clip((.0302 - ax) / .003, 0, 1) * fr); lay(hexc('#8d4a3c'), .34 * sum(g(np.hypot(x - s * .0292, (z - lipline(s * .0283)) / 1.1), .0030) for s in (1, -1)) * fr)
    spots = [(-.071, -.027), (-.062, -.021), (-.058, -.032), (-.050, -.024), (-.044, -.033), (-.036, -.0245), (-.029, -.031), (-.0205, -.0235), (-.012, -.0185), (-.0045, -.0225), (.006, -.0165), (.0135, -.0225), (.0215, -.0275), (.0285, -.0225), (.0345, -.0325), (.0415, -.0255), (.049, -.0310), (.0555, -.0225), (.0605, -.0300), (.069, -.0245), (.0745, -.0315), (-.0665, -.0375), (.053, -.0385)]
    fk = 0 * x
    for fx, fz in spots:                                                                                                                                                              # freckles, a few, each a dab of thin paint
        fx += rng.normal(0, .0014); fz += rng.normal(0, .0012); r = rng.uniform(.0007, .00125); an = rng.uniform(0, 3); dx, dz = x - fx, z - fz; d = np.hypot((dx * math.cos(an) + dz * math.sin(an)) / 1.25, dz * math.cos(an) - dx * math.sin(an)) + wob2 * .0010; k = np.clip(1.35 - d / r, 0, 1) * fr; fk = np.maximum(fk, k); lay(hexc('#93543a'), rng.uniform(.14, .30) * k)
    hl = np.minimum(*(ell(*o)(np.stack([x, y, z], -1)) for o in OPENING)) + .0060 * wob; k = np.clip((hl + .0130) / .0190, 0, 1); lay(hexc('#7a4a36'), .62 * k * k * np.clip(.35 + z / .05, .15, 1))                # shade at the roots of her hair
    grain = np.asarray(Image.open(os.path.join(TEX, 'plaster.png')).convert('RGB').resize((n // 2, n // 2), Image.LANCZOS)).astype(float) / 255; grain = lin(grain); mean = grain.mean((0, 1)); gr = grain / mean; gr = (gr @ np.array([.35, .5, .15]))[..., None]; k_ = np.exp(-(np.fft.fftfreq(n // 2)[:, None] ** 2 + np.fft.fftfreq(n // 2)[None] ** 2) * 2 * (math.pi * 14) ** 2); big = np.fft.ifft2(np.fft.fft2(gr[..., 0]) * k_).real[..., None]; gr = np.tile(gr / big ** .85, (2, 2, 1)); im = im * TONE * (mean * 1.45) * np.array([1.12, 1.07, 1.03]) * mix(1, gr, .45) * (1 + (.05 * wob + .04 * wob2)[..., None] * (1 - .5 * low[..., None]))          # the same skin as her hands: its grain, without its stains
    out = srgb(im); out = mix(out, kuwahara(out, 3), .8 * np.clip(1 - 1.6 * fk, 0, 1)[..., None]); save_img(os.path.join(TEX, 'face_josie.png'), out); save_img(os.path.join(ASSETS, 'tex', 'face_josie.webp'), out, 90); print('TEX face_josie')

def paint_eye(n=512):
    """brown, with amber let in from below. the map is 60 mm across"""
    Y, X = np.meshgrid(np.linspace(30, -30, n), np.linspace(-30, 30, n), indexing='ij'); r = np.hypot(X, Y); a = np.arctan2(Y, X); rg = np.random.default_rng(3); ph = rg.uniform(0, TAU, 40); fib = sum(np.sin(a * k + ph[k] + .25 * r) / (1 + .05 * k) for k in range(7, 40)) / 9
    RI, RP = 14.4, 6.1; im = mix(hexc('#f3e8dc'), hexc('#cfa898'), np.clip((r - RI) / 13, 0, 1)[..., None]); t = np.clip(r / RI, 0, 1); ed = lambda d, w: np.clip(.5 - d / w, 0, 1)[..., None]
    c = mix(hexc('#8a5a34'), hexc('#4a2a18'), np.clip(t * 1.15 - .15 + fib * .30, 0, 1)[..., None]); c = mix(c, hexc('#c98a48'), (np.clip(-Y / RI - .05, 0, 1) * np.clip(t * 1.7 - .55, 0, 1) * (.62 + .3 * fib))[..., None]); c = c * (1 - .50 * np.clip(Y / RI + .15, 0, 1))[..., None]; c = mix(c, hexc('#1a0e0a'), np.clip((t - .80) / .20, 0, 1)[..., None] ** 1.4 * .92)
    im = mix(im, c, ed(r - RI, 1.5)); im = mix(im, hexc('#0d0706'), ed(r - RP + fib * .25, 1.3)); im = kuwahara(srgb(im), 3); im = down(im, 2); save_img(os.path.join(TEX, 'eye_josie.png'), im); save_img(os.path.join(ASSETS, 'tex', 'eye_josie.webp'), im, 92); print('TEX eye_josie')

if __name__ == '__main__':
    import sys
    if 'eye' in sys.argv or len(sys.argv) < 2: paint_eye()
    if 'face' in sys.argv or len(sys.argv) < 2: paint()
