"""era.py: it is June 1989. what hair does, and what goes on a head or round a neck. the hair is the artists' own: teased, cut flat or borrowed from somebody else. hats and bands are made here"""
import os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def places(X): return np.unique(np.round(X, 4), axis=0, return_inverse=True)[1].ravel()
def roots(X, T, kind, hv, soft=.05):
    """0 where there is skin, 1 well inside the hair: nothing moves where hair begins"""
    from scipy.spatial import cKDTree
    g = places(X); h = (np.bincount(g, hv) / np.bincount(g))[g]; k0 = np.unique(T[kind == 0]); loose = np.unique(T[kind >= 4]); sk = k0[(h[k0] < .5) & (X[k0, 2] > -.03)]; r = ss(.002, soft, cKDTree(X[sk]).query(X)[0]); on = np.zeros(len(X), bool); on[k0[h[k0] >= .5]] = True; on[loose] = True; return r * on
def cards(X, T, kind):
    """loose locks, one by one"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; g = places(X); t = g[T[kind == 5]]
    if not len(t): return []
    n = g.max() + 1; l = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), directed=False)[1][g]; v = np.unique(T[kind == 5]); return [v[l[v] == k] for k in np.unique(l[v])]
def tease(X, T, kind, hv, top=0., side=0., back=0., hang=0., mess=0., soft=.05, seed=5):
    """combed the wrong way and sprayed: more of it on top, at the sides, behind; hang: further down"""
    r = roots(X, T, kind, hv, soft); c = np.array([0, .018, .070]); v = X - c; u = v / np.linalg.norm(v, axis=1, keepdims=True); up = np.clip(u[:, 2], 0, 1); a = r * (top * up ** 1.4 + side * np.abs(u[:, 0]) * (1 - up) ** .6 + back * np.clip(u[:, 1], 0, 1)) * ss(-.09, .03, X[:, 2])
    d = X * [1, 1, 0] - [0, .018, 0]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; X += u * a[:, None] + d * (r * hang * ss(.09, .01, X[:, 2]) * ss(-.24, -.10, X[:, 2]))[:, None]
    if mess:
        q = np.random.default_rng(seed)
        for i in cards(X, T, kind): p = X[i]; t = (p[:, 2].max() - p[:, 2]) / (np.ptp(p[:, 2]) + 1e-6); o = q.normal(size=3) * [1, 1, .5] * mess; X[i] += t[:, None] ** 1.3 * o * r[i][:, None]
def press(X, T, kind, hv, c, n, rad, wide=.030, by=1.):
    """a band pulls the hair in where it goes round. c, n: its plane. rad(angle): how far out it lies"""
    r = roots(X, T, kind, hv, .02); d = (X - c) @ n; a = np.arctan2(X[:, 0], -(X[:, 1] - c[1])); q = X - c - np.outer(d, n); L = np.linalg.norm(q, axis=1); k = np.exp(-(d / wide) ** 2 * 1.2) * r * by; X += q / np.maximum(L, 1e-6)[:, None] * (np.minimum(0, rad(a) - .002 - L) * k)[:, None]
ASIDE = (20, 7)      # how far Josie's hair swings back on her left, on her right
def aside(X, T, kind, left, right):
    """out of her face: the hair beside it swings back round the head, so many degrees, and falls forward again below the jaw. the parting stays where it is"""
    q = np.unique(T[kind >= 4]); v = X[q] - [0, .018, 0]; a = np.degrees(np.arctan2(v[:, 0], -v[:, 1])); z = v[:, 2]; d = np.radians(np.where(a > 0, left, -right) * ss(150, 45, np.abs(a)) * ss(.158, .092, z) * (.45 + .55 * ss(-.085, .0, z))); c, s = np.cos(d), np.sin(d); X[q] = np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, z] + [0, .018, 0]
BAND = dict(c=np.array([0, .018, .128]), tilt=.25)      # his bandana: high in front, low behind
def plane(b): t = b['tilt']; return b['c'], np.array([0, math.sin(t), math.cos(t)])
def ring(b, a): t = b['tilt']; e = np.array([0, math.cos(t), -math.sin(t)]); return np.outer(np.sin(a), [1, 0, 0]) - np.outer(np.cos(a), e)      # a: 0 in front, round by her left
_SK = {}
def SKULL(a):
    """how far out a head is under its hair, in the plane of the band: somebody with short hair was measured"""
    if not _SK:
        from mathutils import Vector; from mathutils.bvhtree import BVHTree; z = np.load(HERE + '/src/howard_head.npz'); t = BVHTree.FromPolygons([Vector(p) for p in z['X'].tolist()], z['T'][z['kind'] == 0].tolist()); c, n = plane(BAND); g = np.linspace(-math.pi, math.pi, 73); D = ring(BAND, g); r = []
        for d in D: h = t.ray_cast(Vector(c + d * .3), Vector(-d), .3); r.append(.3 - h[3])
        _SK['g'], _SK['r'] = g, np.array(r)
    return np.interp(a, _SK['g'], _SK['r']) + .002
def hairdo(who, X, T, UV, kind, hv):
    """called while a head is put on a body: X, in metres from the joint the head turns on, is changed in place"""
    if who == 'josie': aside(X, T, kind, *ASIDE)
    if who == 'paige': tease(X, T, kind, hv, top=.026, side=.030, back=.016, hang=.030, soft=.060)
    if who == 'wren': tease(X, T, kind, hv, top=.036, side=.026, back=.024, hang=.022, mess=.045, soft=.050)
    if who == 'amy': tease(X, T, kind, hv, top=.010, side=.012, back=.006, mess=.006)
    if who == 'mitch': tease(X, T, kind, hv, top=.006, side=.002, back=.004, soft=.035)
    if who == 'fitz': press(X, T, kind, hv, *plane(BAND), SKULL)
def fortyfour(z, a, n):
    """what the years do to a head, painted. a: what of the sheet is hair -> the same with what is left on top, what of it is grey, and his moustache (where, how light), and what of it is so thin that nothing of the old picture is left of it (the same)"""
    import brush, cloth as C; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc; q = z['kind'] == 0; at, g = C.spread([type('P', (), dict(X=z['X'].astype(float), T=z['T'][q], UV=z['UV'][q].astype(float)))], n); P = at[..., :3]; v = P - [0, .018, .080]; az = np.degrees(np.arctan2(v[..., 0], -v[..., 1])); el = np.degrees(np.arctan2(v[..., 2], np.hypot(v[..., 0], v[..., 1]))); rng = np.random.default_rng(44); y, x = np.mgrid[0:n, 0:n] / n
    def hairs(turn, seed):      # single hairs, all one way, in the room the head is in: they do not care about seams
        c, s_ = math.cos(turn), math.sin(turn); st = .0011; lo = np.array([-.13, -.14, -.16]); f = gf(np.random.default_rng(seed).normal(size=(236, 246, 346)).astype(np.float32), (16, .75, .75)); f /= f.std(); p = [P[..., 0] * c + P[..., 1] * s_, -P[..., 0] * s_ + P[..., 1] * c, P[..., 2]]; return mc(f, [(p[i] - lo[i]) / st for i in range(3)], order=1, mode='nearest')
    e0 = np.interp(np.abs(az), [0, 14, 30, 46, 64, 84, 180], [65, 68, 78, 74, 55, 42, 34]); D = ss(e0 - 1, e0 + 7, el); crown = np.degrees(np.arccos(np.clip((v @ np.array([0, .42, .91])) / np.linalg.norm(v, axis=-1).clip(1e-6), -1, 1))); D = D * (.62 - .44 * np.exp(-(crown / 24) ** 2)); hs = hairs(math.pi / 2, 1); top = ss(-.30, .50, .50 * hs + (D - .5) * 1.7) * ss(0, .12, D) * (g >= 0)
    full = ss(-5, 4, np.abs(az) - np.interp(el, [-40, -5, 8, 20, 38, 50, 62], [57, 57, 57, 55, 55, 66, 90]) + 2.5 * hs); bald = ss(0, 9, el - np.interp(np.abs(az), [0, 50, 75, 110, 150, 180], [40, 46, 48, 45, 42, 41]) + 2. * hs); a = np.maximum(a * full * (1 - bald), np.maximum(top * .95, .66 * ss(1, 15, el - e0) * (1 + .24 * np.clip(hs, -1.5, 1.5)) * (g >= 0)))      # and the scalp under it is brown as well, or it shines through like a fault
    w = gf(rng.normal(size=(n, n)), (n / 190, n / 1500)); w /= w.std(); grey = np.exp(-((np.abs(az) - 74) / 27) ** 2) * np.exp(-((el - 8) / 24) ** 2) * ss(-1.0, .9, w) * .60
    m = np.array([(0, .3672), (.014, .3640), (.030, .3685), (.046, .3795), (.060, .3950), (.0685, .4130), (.0590, .4165), (.050, .4050), (.032, .3985), (.012, .3965), (0, .3975)]); d = brush.shape(n, [(.5 + u, b) for u, b in m] + [(.5 - u, b) for u, b in m[::-1]]); r = np.hypot(x - .5, y - .338); th = np.arctan2(x - .5, y - .338); f = gf(rng.normal(size=(900, 60)), (.9, 1.6)); f /= f.std(); st = mc(f, [(th / 1.6 + 1) * 450, r / .10 * 60], order=1, mode='nearest'); k = ss(.0012, -.0026, d + .0011 * st); return a, grey, (k, np.clip(.30 + .13 * st + .10 * ss(.385, .41, y), .03, .9)), (bald, np.clip(.40 + .13 * hs, .05, .95))
# ---- hair that is drawn for somebody (hair.py): which locks, how high the strip is below the sheet of loose hair (1: there is nothing else on it), a number
GREY = [(0, '#352c25'), (.25, '#51473e'), (.5, '#72685d'), (.75, '#958c80'), (1, '#b8b0a4')]; TASH = [(0, '#2b1f17'), (.25, '#4b3829'), (.5, '#6d5643'), (.75, '#8f7962'), (1, '#b5a48f')]      # what the years do
LOCK = {'dex': (('fuzz',) * 8, 0, 12), 'mitch': (('spike', 'spike', 'spike', 'feather', 'feather', 'wave', 'wave', 'wisp'), 0, 13, .75), 'kim': (('curl', 'curl', 'curl', 'wave', 'feather', 'feather', 'feather', 'wisp'), .5, 14), 'paige': (('feather', 'feather', 'feather', 'feather', 'wave', 'wave', 'soft', 'wisp'), .5, 15, .55), 'amy': (('curl', 'curl', 'curl', 'curl', 'curl', 'wave', 'wave', 'wisp'), .5, 20), 'ray': (('feather', 'feather', 'feather', 'soft', 'soft', 'wave', 'spike', 'wisp'), 0, 17, .6), 'gus': (('curl', 'curl', 'curl', 'curl', 'wave', 'wave', 'curl', 'wisp'), 0, 18), 'luke': (('feather', 'feather', 'soft', 'soft', 'spike', 'wave', 'wisp', 'wisp'), 0, 19, .6), 'tess': (('feather', 'feather', 'soft', 'soft', 'wisp', 'wisp', 'wisp', 'spike'), .25, 16),
        'wren': (('feather', 'soft', 'feather', 'soft', 'feather', 'spike', 'wisp', 'wisp'), .5, 22, .55),
        'dad': (('feather', 'soft', 'feather', 'fine', 'fine', ('soft', GREY, .60), ('spike', TASH, .75), ('soft', GREY, .28)), 0, 24, .7)}
TIE, BALD = {}, ('mitch', 'ray', 'gus', 'luke')      # whose loose hair is all drawn here
DRAWN = (*LOCK, 'troy')      # whose hair is not (only) the artists'
def tail(who, X, T, kind):
    """a ponytail goes up: it is tied higher, stands off the head, and falls from there. X is changed in place"""
    if who not in ('tess', 'kim'): return
    q = np.unique(T[kind >= 4]); P = X[q]; up, soft, fat, long, push = dict(tess=(26, .12, 1.30, .95, -.006), kim=(22, .15, 1.10, 1.10, .014))[who]; hi = P[P[:, 2] > P[:, 2].max() - (.030 if who == 'tess' else .055)]; tie = np.array([0, hi[:, 1].min() + .010, hi[:, 2].mean()]); c = np.array([0, .018, .080]); rot = lambda v, a: np.stack([v[..., 0], v[..., 1] * np.cos(a) - v[..., 2] * np.sin(a), v[..., 1] * np.sin(a) + v[..., 2] * np.cos(a)], -1); a = math.radians(up); u = unit_(rot(tie - c, a)); new = c + u * (np.linalg.norm(tie - c) + push); v = P - tie; d = np.linalg.norm(v, axis=1); v = rot(v, a * (1 - ss(0, soft, d))); v[:, 0] *= 1 + (fat - 1) * ss(0, .05, d); v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * long, v[:, 2]); X[q] = new + v; TIE[who] = (new + u * (.012 if who == 'tess' else -.003), u); print('tie', tie.round(3), '->', new.round(3))
unit_ = lambda v: v / np.linalg.norm(v)
def mop(s, rng, pt, rows, end, L, h, w, cols, n0=20, m=6, curl=None, lean=0., fall=None, roll=.3, sw=None, rnd=.3):
    """a whole head of hair, from the crown down, row over row. end(az): where it is cut off; h(az, el): how far off the head it lies"""
    R = lambda a, b: a + (b - a) * rng.random()
    for el in rows:      # from below to the top: what is higher lies over it
        n = max(5, round(n0 * math.cos(math.radians(el)) ** .8))
        for i in range(n):
            az = -180 + 360 * (i + R(.15, .85)) / n; e_ = end(az)
            if el < e_ + 7: continue
            q = L * R(.85, 1.15); e1 = max(el - q, e_ + R(-3, 3)); last = e1 <= e_ + 5; az1 = az + lean * (el - e1) / 30 + R(-5, 5); H = lambda e: h(az, e) * R(.85, 1.2); k = R(.84, 1.08); f = fall(az) * R(.8, 1.2) if fall and last else 0.
            s.lay([(az, el, .002), (az + (az1 - az) * .3, el - (el - e1) * .30, H(el) * .9), (az + (az1 - az) * .7, el - (el - e1) * .70, H(e1)), (az1, e1, H(e1) * (.55 if not f else 1.))], w, int(rng.choice(cols)), pt, m=m + (3 if f > .03 else 0), tone=(.60 * k, k), flip=rng.random() < .5, roll=R(-roll, roll), curl=(curl[0], R(*curl[1]), R(0, 6)) if curl else (0, 0, 0), fall=f, out=(.18, .05), sw=sw if f > .03 else None, rnd=rnd)
def more(who, X, T, UV, kind, hv):
    """-> hair to add, or nothing. laid lock by lock: (az, el, height over the head), az 0 in front, 90 over her left ear; el 90 on top"""
    if who not in DRAWN: return None
    import hair; s = hair.Scalp(X, T, kind); _, pt, seed = LOCK.get(who, (0, 0, 11))[:3]; rng = np.random.default_rng(seed); pt = pt / (1 + pt) if pt else 1.; R = lambda a, b: a + (b - a) * rng.random(); dark = lambda: (lambda k: (.60 * k, k))(R(.84, 1.08))
    if who == 'troy':      # an inch long, and a level was held to it
        def cut(P, h): c = np.array([0, .000, .118]); v = P - c; H_ = np.array([.0800, .0950, .0985]); e_ = 8.; n = ((np.abs(v[:, 0]) / H_[0]) ** e_ + (np.abs(v[:, 1]) / H_[1]) ** e_ + (np.clip(v[:, 2], 0, 9) / H_[2]) ** e_) ** (1 / e_); e = c + v / np.maximum(n, 1e-6)[:, None]; e[:, 2] -= .08 * np.clip(e[:, 1] + .03, 0, 1); L = np.linalg.norm(v, axis=1); m = np.maximum(.0008, np.linalg.norm(e - c, axis=1) - L); k = ss(.35, .95, h) * ss(.118, .168, P[:, 2] - .30 * np.clip(P[:, 1] - .02, 0, .1)); return P + v / L[:, None] * (m * k + .0011 * rng.normal(size=len(P)) * k * .5)[:, None]
        s.shell(X, T, UV, kind, hv, cut, .12, 2)
    if who == 'dex': s.box(lambda a: .146 - .030 * ss(.95, 1.25, abs(a)) - .008 * ss(1.9, 2.7, abs(a)), .229, pt, (0, 4), edge=.014, lean=-.03, fuzz=.0011, dome=.003, back=.06, bump=.0014, cap=(4, 8), times=2, tone=(1., 1.25), v0=lambda a: .145 * ss(1.15, .9, abs(a)), rim=90)
    if who == 'mitch':      # short and choppy in front, and the rest of it behind
        for el, n, a0, a1, L, f_ in ((-16, 9, 128, 232, 8, .060), (2, 12, 118, 242, 24, .066), (18, 14, 112, 248, 38, .070), (34, 14, 112, 248, 50, .066), (50, 13, 110, 250, 60, .056), (66, 10, 112, 248, 70, .040)):
            for i in range(n): az = a0 + (a1 - a0) * (i + R(.2, .8)) / n; e1 = max(el - L, -24 + R(-3, 3)); az2 = 180 + (az - 180) * .80; s.lay([(az, el, .002), ((az + az2) / 2, el * .6 + e1 * .4, .010 + R(0, .006)), (az2 + R(-4, 4), e1, .010 + R(0, .005))], .032, rng.integers(2, 7), pt, m=7, tone=dark(), sw=.7, flip=rng.random() < .5, roll=R(-.3, .3), fall=f_ * R(.8, 1.25), out=(.25, .10))
        for el, n in ((36, 4), (26, 4)):
            for sd in (1, -1):
                for i in range(n): az = 62 + 17 * i + R(-4, 4); s.lay([(sd * az, el + 6, .001), (sd * (az + 14), el, .006), (sd * (az + 30), el - 10 + R(-3, 3), .006), (sd * (az + 42), el - 22, .004)], .034, rng.integers(3, 5), pt, m=5, tone=dark(), flip=sd > 0, roll=R(-.2, .2))
        for sd in (1, -1):      # tucked behind his ears, over the top of them
            for e0 in (24, 20, 16): s.lay([(sd * 57, e0 + 4, .001), (sd * 76, e0, .006), (sd * 94, e0 - 6, .005), (sd * 110, e0 - 16, .007), (sd * 124, e0 - 28, .006)], .030, rng.integers(3, 5), pt, m=8, tone=dark(), flip=sd > 0, roll=R(-.1, .1), rnd=.2)
        for el, n, a1, L, h in ((84, 11, 170, 25, .011), (75, 14, 130, 25, .014), (66, 15, 108, 24, .015), (58, 15, 90, 22, .015), (51, 15, 74, 19, .013), (45, 13, 60, 16, .010)):
            for i in range(n): az = -a1 + 2 * a1 * (i + R(.2, .8)) / n; q = L * R(.85, 1.2); s.lay([(az, el, .002), (az * .96, el - q * .30, h * R(.9, 1.5)), (az * .93 + R(-6, 6), el - q * .72, h * R(.9, 1.3)), (az * .90 + R(-9, 9), el - q, h * R(.35, .9))], .024, rng.integers(0, 6), pt, m=5, tone=dark(), flip=rng.random() < .5, roll=R(-.35, .35))
    if who == 'kim':      # bangs, teased and sprayed; the rest high up in a ring of cloth, and all curls
        for el, n, a1, h, e1 in ((62, 9, 58, .018, 33), (55, 11, 56, .021, 27), (48, 11, 52, .017, 22)):
            for i in range(n): az = -a1 + 2 * a1 * (i + R(.25, .75)) / n; j = R(.85, 1.15); s.lay([(az * .9, el, .001), (az * .94, el - 2, h * .9 * j), (az, el - 12, h * 1.1 * j), (az * 1.06 + R(-4, 4), e1 + 7 + R(-2, 4), h * .72 * j), (az * 1.08 + R(-7, 7), e1 + R(-4, 7), h * R(.25, .6))], .034, rng.integers(4, 7), pt, m=7, tone=dark(), flip=rng.random() < .5, roll=R(-.25, .25), rnd=.2)
        t0, u = TIE[who]; top = t0 + u * .020; back = np.array([0, 1., 0]); up = np.array([0, 0, 1.]); from scipy.interpolate import PchipInterpolator as I_
        for i in range(28):      # up and out of the ring, over, and down behind her
            a = 2 * math.pi * (i + R(.1, .9)) / 28; o = np.array([math.sin(a), math.cos(a) * (1 if math.cos(a) > 0 else .45), 0]); q = R(.80, 1.15); L = R(.105, .150); K = np.array([top + o * .010, top + u * .044 * q + o * .030 + back * .004, top + o * .058 * q + back * .030 + up * .022, top + o * .067 * q + back * .046 - up * .035, top + o * .054 * q + back * .050 - up * L]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
            s.ribbon(I_(t / t[-1], K)(np.linspace(0, 1, 10)), .036, rng.integers(0, 3), pt, dark(), .4, i % 2 == 0, (.006, R(1.6, 2.4), R(0, 6)), .2, R(-.5, .5), t0 + np.array([0, .03, -.01]), R(-.8, .8), clear=.010)
        for sd in (1, -1):
            for az, el, f_ in ((66, 27, .040), (72, 22, .052), (61, 31, .022)): s.lay([(sd * az, el, .001), (sd * (az + 1), el - 9, .007), (sd * (az + 3), 4, .008)], .020, rng.integers(0, 3), pt, m=8, tone=dark(), flip=sd > 0, fall=f_ * R(.9, 1.1), out=(.02, .05), curl=(.004, R(1.4, 2.), R(0, 6)), sw=.25)
    if who == 'paige':      # in front of the band it goes up, over, and off to the sides; and long waves over what there is behind it
        hr = hair.Scalp(X, T, kind, (0, 4))      # lies on the hair she has, and every lock goes all the way down
        for el, n, a0, h, f_ in ((24, 11, 94, .003, .165), (40, 13, 92, .006, .195), (54, 14, 92, .009, .190), (66, 12, 98, .010, .165)):
            for i in range(n): az = a0 + (360 - 2 * a0) * (i + R(.2, .8)) / n; b = 180 - az; k = .70 + .30 * ss(84, 130, 180 - abs(b)); g = R(.84, 1.14) * k; a_ = lambda m: 180 - b * m; hr.lay([(a_(1), el, -.003), (a_(.995), el - 12, h * .7), (a_(.97), el * .45, h * 1.1), (a_(.92), -6, h * 1.4)], .044, rng.integers(0, 7), pt, m=11, tone=(.90, R(.96, 1.05)), sw=.75, flip=rng.random() < .5, fall=f_ * g, out=(-.05, .03), curl=(.0075, R(1.1, 1.8), R(0, 6)), roll=R(-.16, .16), arch=.10, rnd=.14)
        s.join(hr)
        for el, n, a1, h, e1 in ((59, 15, 68, .025, 34), (54, 17, 66, .030, 29), (49, 17, 63, .026, 25), (45, 15, 58, .020, 21)):
            for i in range(n): az = -a1 + 2 * a1 * (i + R(.25, .75)) / n; j = R(.9, 1.1); o = np.sign(az) * (3 + 20 * ss(14, 60, abs(az))); k = 1 - .35 * ss(35, 62, abs(az)); s.lay([(az * .92, el, .001), (az * .96, el + 1, h * .62 * j * k), (az, el - 6, h * 1.0 * j * k), (az + o * .6, e1 + 9 + R(-2, 4), h * .95 * j * k), (az + o + R(-5, 5), e1 + R(-3, 7), h * R(.35, .8) * k)], .025, rng.integers(0, 7), pt, m=6, tone=(.78, R(.95, 1.06)), flip=rng.random() < .5, roll=R(-.2, .2), rnd=.16)
        for sd in (1, -1):      # and the sides are brushed back over the band, like wings
            for i in range(6): a = 50 + 5 * i + R(-2, 2); e0 = 40 - 5.5 * i; s.lay([(sd * a, e0, .004), (sd * (a + 9), e0 + 1, .011), (sd * (a + 20), e0 - 5, .013), (sd * (a + 31), e0 - 15, .010), (sd * (a + 38), e0 - 25, .008)], .038, rng.integers(0, 4), pt, m=7, tone=(.80, R(.96, 1.05)), flip=sd > 0, roll=R(-.15, .15), rnd=.16)
    if who == 'wren':      # long and straight, from the crown over her shoulders. what the artists had tied behind her neck is gone
        hr = hair.Scalp(X, T, kind, (0, 4)); q = X[T]; s.gone = np.nonzero((kind >= 4) & (q[:, :, 2].max(1) < -.030) & (q[:, :, 1].min(1) > .015))[0]
        for el, n, a0, h, f_ in ((6, 11, 104, .000, .190), (18, 10, 86, .004, .200), (36, 12, 82, .007, .225), (54, 12, 84, .010, .205), (69, 9, 96, .011, .170)):
            for i in range(n): az = a0 + (360 - 2 * a0) * (i + R(.25, .75)) / n; b = 180 - az; k = .72 + .28 * ss(88, 135, 180 - abs(b)); g = R(.84, 1.14) * k; a_ = lambda m: 180 - b * m; hr.lay([(a_(1), el, -.003), (a_(1), el - 10, h * .8), (a_(.99), el * .42, h * 1.15), (a_(.96), -8, h * 1.3)], .060, rng.integers(0, 6), pt, m=12, tone=(.88, R(.97, 1.03)), sw=.75, flip=rng.random() < .5, fall=f_ * g, out=(.0, .03), curl=(.004, R(.5, .9), R(0, 6)), roll=R(-.12, .12), arch=.08, rnd=.14)
        s.join(hr)
    around = lambda az, front, side, back: float(np.interp(abs(az), [0, 38, 62, 88, 112, 140, 180], [front, front, (front + side) / 2, side, (side + back) / 2, back, back]))
    if who == 'ray':
        for i in range(13): az = -54 + 9 * i; s.lay([(az, 56, -.002), (az, 44, .003), (az + R(-3, 3), 31 + R(-2, 2), .004)], .040, rng.integers(0, 3), pt, m=4, tone=(.55, .80), flip=i % 2 == 0, rnd=.18)      # no forehead between the others
        mop(s, rng, pt, (2, 14, 26, 38, 50, 61, 72, 83), lambda a: around(a, 29, 6, -12), 36, lambda a, e: .006 + .007 * ss(-10, 45, e), .046, (0, 1, 2, 3, 4), n0=31, lean=6, roll=.18, rnd=.18)      # a mop, last cut by his mother
    if who == 'gus': mop(s, rng, pt, (0, 11, 22, 32, 42, 52, 62, 72, 82), lambda a: around(a, 36, 14, -10), 19, lambda a, e: .010 + .018 * ss(0, 60, e), .034, (0, 1, 2, 3, 6), n0=26, m=7, curl=(.0065, (1.0, 1.9)), roll=.7)      # curls that do what they like
    if who == 'luke':      # it falls into his eyes, and over his collar
        mop(s, rng, pt, (-4, 8, 20, 32, 44, 55, 66, 78), lambda a: around(a, 30, -14, -20), 34, lambda a, e: .006 + .008 * ss(-10, 50, e), .042, (0, 1, 2, 3, 2), n0=27, roll=.2, rnd=.18, fall=lambda a: .035 * ss(70, 120, abs(a)), lean=3)
        for i in range(15): az = -52 + 104 * (i + R(.2, .8)) / 15; o = (10 if az > -18 else -8) + R(-3, 3); e1 = 15 + 16 * math.exp(-((az + 18) / 13) ** 2) + R(-4, 5); s.lay([(az * .55 - 9, 70, .004), (az * .75 - 5, 56, .020), (az, 40, .019), (az + o * .6, (40 + e1) / 2, .014), (az + o, e1, R(.004, .010))], .034, rng.integers(0, 5), pt, m=8, tone=dark(), flip=rng.random() < .5, roll=R(-.3, .3))
    if who == 'dad':      # full at the sides and behind, over the tops of his ears. on top it is combed back and the light comes through
        ends = lambda a: around(a, 74, 6, -21)
        for sd in (1, -1):      # the temples went first: single grey hairs among the brown ones, many over his ears, few further back, and none behind
            for az, el in ((58, 34), (62, 25), (65, 38), (68, 30), (72, 21), (75, 35), (79, 27), (84, 33), (88, 24), (93, 30), (98, 22), (104, 28), (112, 24), (70, 42), (84, 41), (98, 38), (110, 34), (120, 30)):
                q = R(11, 16); g = math.exp(-((az - 74) / 22) ** 2 - ((el - 26) / 13) ** 2); s.lay([(sd * az, el, .001), (sd * (az + 5), el - q * .5, .0085), (sd * (az + 11), el - q, .0075)], .026, 5 if g > R(.25, .75) else 7, pt, m=4, tone=(.66, R(.86, 1.)), flip=sd > 0, roll=R(-.15, .15), rnd=.16)
        mop(s, rng, pt, (-12, -3, 7, 17, 27, 35), ends, 22, lambda a, e: .003 + .009 * ss(-20, 12, e) * ss(52, 30, e), .032, (0, 1, 2), n0=27, m=5, lean=9, roll=.16, rnd=.18)
        for i in range(84):      # it thins out towards the crown, there is no edge
            az = 62 + (i + R(0, 1)) / 84 * 236; az = az if az < 180 else az - 360; el = R(36, 68 - 12 * ss(120, 70, abs(az))); q = R(15, 24); k = ss(70, 40, el)
            if el - q * .3 > 50 and abs(az) > 128 and rng.random() < .85: continue
            s.lay([(az, el, .0006), (az + R(0, 5), el - q * .5, .0022 + .0050 * k), (az + R(2, 9), el - q, .0024 + .0075 * k)], .032, int(rng.choice((3, 4, 3, 4, 1))), pt, m=5, tone=(.78, R(.88, 1.04)), flip=rng.random() < .5, roll=R(-.1, .1), rnd=.12)
        def back(x0, y0, side, L, h, w, col, tone, n=7):
            P = []
            for t in np.linspace(0, 1, n): x, y = x0 + side * t, y0 + L * t; u = unit_(np.array([x, y, math.sqrt(max(.0009, .102 ** 2 - x * x - y * y))])); P.append(hair.C0 + u * (float((s.hit(u)[0] - hair.C0) @ u) + h * math.sin(math.pi * (.03 + .80 * t)) ** .8 + .0004))
            s.ribbon(P, w, col, pt, tone, None, rng.random() < .5, (0, 0, 0), .05, R(-.10, .10), rnd=.12)
        for y0, n, xm, L, h, w, cols in ((.040, 8, .054, .048, .0016, .030, (3, 4)), (.014, 9, .058, .052, .0022, .032, (3, 4)), (-.012, 10, .062, .056, .0032, .032, (3, 4)), (-.034, 11, .058, .060, .0058, .030, (3, 4, 3, 1)), (-.050, 11, .045, .060, .0085, .026, (3, 4, 0)), (-.060, 10, .034, .054, .0090, .022, (3, 4))):
            for i in range(n):
                x = -xm + 2 * xm * (i + R(.1, .9)) / n; y = y0 + 5.0 * x * x + R(-.007, .007)
                if math.hypot(x, y + L * .5 - .046) < .037 and rng.random() < .88: continue      # there is not much left where his crown is
                back(x, y, -.012 - .008 * R(0, 1) + .10 * x, L * R(.8, 1.2), h * R(.7, 1.2), w, int(rng.choice(cols)), (.84, R(.92, 1.06)))
        top = unit_(np.array([.05, .42, .91])); e1 = unit_(np.cross([0, 1, 0], top)); e2 = np.cross(top, e1)
        for i in range(21):      # round his crown they lie every way, and across each other
            a0 = (i + R(0, .9)) / 21 * 2 * math.pi * 4; r0 = (-9 if i % 3 == 0 else 3) + R(0, 11); L = R(14, 23); w = R(.5, 1.1); P = []
            for t in np.linspace(0, 1, 6): r = math.radians(r0 + L * t); a = a0 + w * t; u = top * math.cos(r) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(r); P.append(hair.C0 + u * (float((s.hit(u)[0] - hair.C0) @ u) + .0008 + .0034 * math.sin(math.pi * (.05 + .7 * t))))
            s.ribbon(P, R(.015, .023), int(rng.choice((3, 4))), pt, (.84, R(.88, 1.04)), None, rng.random() < .5, (0, 0, 0), .05, R(-.08, .08), rnd=.10)
        s.tash(X, T, UV, kind, (6, 6), pt, rng, (.66, .98))
    if who == 'amy':      # a perm, and nobody has dared to brush it
        hr = hair.Scalp(X, T, kind, (0, 4))
        for el, n, a0 in ((-16, 13, 84), (-2, 15, 80), (13, 16, 74), (28, 15, 66), (43, 13, 56), (57, 10, 40), (71, 7, 20)):
            for i in range(n): az = a0 + (360 - 2 * a0) * (i + R(.1, .9)) / n; az = az if az < 180 else az - 360; q = R(17, 25); k = R(.86, 1.10); hr.lay([(az, el, .004), (az + R(-4, 4), el - q * .4, .020 * R(.8, 1.3)), (az + R(-7, 7), el - q, .018 * R(.6, 1.3))], .040, rng.integers(0, 5), pt, m=7, tone=(.66 * k, k), flip=rng.random() < .5, roll=R(-.6, .6), curl=(.0075, R(1.0, 1.9), R(0, 6)))
        for el, n, a1, h in ((74, 8, 58, .015), (63, 10, 60, .019), (53, 11, 56, .015)):      # and over her forehead
            for i in range(n): az = -a1 + 2 * a1 * (i + R(.1, .9)) / n; q = R(14, 21); k = R(.86, 1.10); hr.lay([(az * .9, el, .003), (az + R(-4, 4), el - q * .4, h * R(.8, 1.3)), (az * 1.08 + R(-6, 6), el - q, h * R(.5, 1.))], .036, rng.integers(0, 5), pt, m=7, tone=(.66 * k, k), flip=rng.random() < .5, roll=R(-.6, .6), curl=(.0070, R(1.0, 1.9), R(0, 6)))
        s.join(hr)
    if who == 'tess':      # what comes out of the ring, and what never stays in it
        t0, u = TIE[who]
        for i in range(11): a = 2 * math.pi * (i + R(.1, .9)) / 11; o = np.array([math.sin(a), math.cos(a) * (1 if math.cos(a) > 0 else .5), 0]); L = R(.05, .09); s.ribbon([t0 - u * .006 + o * .003, t0 + u * .012 + o * .008, t0 + u * .017 + o * .018 + np.array([0, .010, .002]), t0 + o * .030 + np.array([0, .028, -.006]), t0 + o * .034 + np.array([0, .036, -L * .6]), t0 + o * .032 + np.array([0, .034, -L])], .030, rng.integers(0, 4), pt, (.90, R(.94, 1.04)), .2, i % 2 == 0, (0, 0, 0), .2, R(-.3, .3), t0 + np.array([0, .02, -.03]), rnd=.14)
        for az, el, e1, h in ((-50, 42, -12, .006), (-43, 46, 10, .010), (48, 43, -6, .006), (40, 47, 16, .012), (54, 40, 8, .004)): s.lay([(az * .9, el, .001), (az * .95, el - 8, h), (az * 1.02, (el + e1) / 2, h * .8), (az * 1.06, e1, h * .8)], .015, rng.integers(2, 4), pt, m=7, tone=(.9, 1.05), flip=az > 0)
    return s.all()
# ---- what is worn on top
def extras(who, add, obs, H, body, hexc):
    """add: how people.py puts a piece on somebody. obs: what there is already. body: the clothes (a Part), for things to lie on"""
    from sculpt import tube, ball, outward; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from scipy.ndimage import gaussian_filter1d as g1
    TAU = 2 * math.pi; head1 = lambda v: (['head'], np.ones((len(v), 1)))
    def tree(names):
        V, F = [], []
        for o in obs:
            if o.name.split('.')[0] in names: n = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[i + n for i in p.vertices] for p in o.data.polygons]
        return BVHTree.FromPolygons(V, F)
    def put(n, p, W=None, mat='canvas'): add(n, p[0], p[1], np.asarray(p[2], float), W or head1(p[0]), mat, np.asarray(p[3]))
    def seen(t, c, D, far=.30):      # how far out the last thing lies, seen from all round
        o = []
        for d in D: h = t.ray_cast(Vector(c + d * far), Vector(-d), far); o.append(far - h[3] if h[0] is not None else np.nan)
        o = np.array(o); i = np.arange(len(o)); ok = ~np.isnan(o); return np.interp(i, i[ok], o[ok])
    def grid(P, F_, col, back=True):      # a sheet of something, both sides of it. P: rows x columns x 3; F_: how thick
        a, b = P.shape[:2]; V = P.reshape(-1, 3); f = np.array([(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]); n = np.zeros_like(V); q = np.cross(V[f[:, 2]] - V[f[:, 0]], V[f[:, 3]] - V[f[:, 1]]); [np.add.at(n, f[:, k], q) for k in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; u = np.stack(np.meshgrid(np.arange(b) / 8, np.arange(a) / 8), -1).reshape(-1, 2)
        V2, f2, u2 = np.vstack([V + n * F_ / 2, V - n * F_ / 2]), np.vstack([f, f[:, ::-1] + a * b]), np.vstack([u, u]); c = np.broadcast_to(col, (a * b, 3)) if np.ndim(col) == 1 else np.asarray(col).reshape(-1, 3); return V2, f2, u2[f2], np.vstack([c, c])
    near = lambda X: body.W[[int(((body.X - p) ** 2).sum(1).argmin()) for p in X]]
    def worn(X): from tailor import BONES; return BONES, near(X)
    if who == 'paige':      # a wide band, and her hair stands up behind it
        t = tree(('skin', 'mane', 'hair')); tl = -.36; c = H + [0, .036, .030]; a = np.radians(np.linspace(-104, 104, 45)); e = np.array([0, math.sin(tl), math.cos(tl)]); D = np.outer(np.sin(a), [1, 0, 0]) + np.outer(np.cos(a), e); nl = np.array([0, math.cos(tl), -math.sin(tl)]); r = g1(np.max([seen(t, c + nl * o, D) for o in (-.014, -.007, 0, .007, .014)], 0), 2.); P = c + D * (r - .0045 - .050 * ss(1.12, 1.62, np.abs(a)))[:, None]; w = np.interp(np.abs(a), [0, 1.2, 1.95], [.0150, .0140, .0080]); put('band', tube(P, np.c_[w, np.full(len(w), .0050)], 10, hexc('#c98592'), (5, 5), ex=np.array([0, math.cos(tl), -math.sin(tl)])))
    if who in TIE:      # a ring of gathered cloth
        c, d = TIE[who]; c = H + c; e1 = np.array([1., 0, 0]); e2 = np.cross(d, e1); r, t, k, col = dict(tess=(.0215, .0120, 9, '#9c4a35'), kim=(.0290, .0150, 9, '#d9b84a'))[who]; na, nb = 54, 9; V, F_, U_, K_ = [], [], [], []
        for i in range(na):
            a = i / na * TAU; q = .5 + .5 * math.sin(a * k + .7 * math.sin(a * 3)); rr = t * (.80 + .42 * q); o = e1 * math.cos(a) + e2 * math.sin(a)
            for j in range(nb): b = j / nb * TAU; V.append(c + o * (r + t * .55 + rr * math.cos(b)) + d * (rr * .95 * math.sin(b) + .0022 * math.sin(a * k * 2 + 1))); K_.append(hexc(col) * (.62 + .46 * q))
        idx = lambda i, j: (i % na) * nb + j % nb; F_ = [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for i in range(na) for j in range(nb)]; U_ = np.array([[(i * .25, j * .2), ((i + 1) * .25, j * .2), ((i + 1) * .25, (j + 1) * .2), (i * .25, (j + 1) * .2)] for i in range(na) for j in range(nb)]); put('band', (np.array(V), np.array(F_), U_, np.array(K_)))
    if who == 'fitz':      # a faded red bandana, tied behind his left ear
        c, n = plane(BAND); a = np.linspace(-math.pi, math.pi, 61)[:-1]; D = ring(BAND, a); t = tree(('skin',)); r = seen(t, H + c, D); r = np.minimum(np.where(np.abs(a) < 1.0, r, SKULL(a) + .006), SKULL(a) + .012); r = g1(r, 1.6, mode='wrap'); P = H + c + D * (r + .0030)[:, None]; P = np.vstack([P, P[:2]]); red = hexc('#9a4036'); k = np.arange(len(P)); put('band', tube(P, np.tile((.0165, .0032), (len(P), 1)), 10, np.array([red * (.94 + .07 * math.sin(i * 1.9) + .05 * math.sin(i * .7)) for i in k]), (5, 5), ex=n, capA=False, capB=False))
        i = int(np.abs(a - 2.25).argmin()); q, d = P[i], D[i]; put('band', tube([q + d * .002 + n * .011, q + d * .010, q + d * .002 - n * .011], [(.009, .007), (.012, .009), (.009, .007)], 8, red * .92, (5, 5)))
        for s, l in ((.5, .105), (-.6, .085)): v = np.linspace(0, 1, 8); side = np.cross(n, d); G = np.array([[q + d * (.010 + .016 * math.sin(min(1, x * 1.6) * 1.4)) - n * (x * l) + side * (s * .030 * x + y * (.006 + .012 * x) * (1 - ss(.82, 1.0, x) * .9)) for y in (-1, 0, 1)] for x in v]); put('band', grid(G, .0016, red * .96))
    def skin_(V):      # what lies on skin goes where the skin goes
        o = [o for o in obs if o.name.split('.')[0] == 'skin'][0]; Q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); gn = [g.name for g in o.vertex_groups]; i = [int(((Q - p) ** 2).sum(1).argmin()) for p in np.asarray(V, float)]; M_ = np.zeros((len(i), len(gn)))
        for a, j in enumerate(i):
            for g in o.data.vertices[j].groups: M_[a, g.group] = g.weight
        return gn, M_ / M_.sum(1, keepdims=True)
    if who == 'wren':      # a velvet ribbon round her neck, and a little silver moon on it
        t = tree(('skin',)); tl = .22; c = H + [0, .012, -.044]; a = np.linspace(-math.pi, math.pi, 41)[:-1]; e = np.array([0, math.cos(tl), math.sin(tl)]); D = np.outer(np.sin(a), [1, 0, 0]) - np.outer(np.cos(a), e); r = g1(seen(t, c, D, .2), 1.5, mode='wrap'); P = c + D * (r + .0020)[:, None]; P = np.vstack([P, P[:2]]); g = tube(P, np.tile((.0062, .0018), (len(P), 1)), 8, hexc('#1b191d'), (5, 5), ex=np.array([0, -math.sin(tl), math.cos(tl)]), capA=False, capB=False); put('ribbon', g, skin_(np.repeat(P, 8, 0)))
        q = P[int(np.abs(a).argmin())] + [0, -.003, -.0135]; b = np.linspace(.9, TAU - .9, 13) + math.pi / 2; g = tube(np.c_[q[0] + .0075 * np.cos(b), np.full(13, q[1]), q[2] + .0075 * np.sin(b)], np.interp(np.arange(13), [0, 6, 12], [.0004, .0022, .0004]), 6, hexc('#c6cace'), (8, 8)); put('ribbon', g, skin_(np.repeat(q[None], len(g[0]), 0)), 'metal')
    if who == 'howard':      # the hat of a ranger: a flat brim, four dents. nobody asked him to wear it
        tl = .07; c = np.array([0, .012, .156]); e = np.array([0, math.cos(tl), math.sin(tl)]); up = np.array([0, -math.sin(tl), math.cos(tl)]); N = 48; a = np.linspace(0, TAU, N + 1)[:-1]; D = np.outer(np.sin(a), [1, 0, 0]) - np.outer(np.cos(a), e); t = tree(('skin',)); r = np.max([seen(t, H + c + up * z, D) for z in (0, .015, .03)], 0); C_ = [np.ones(N), np.cos(a), np.cos(2 * a), np.cos(4 * a)]; A_ = np.stack(C_, 1); r = A_ @ np.linalg.lstsq(A_, r, rcond=None)[0] + .006; dent = np.cos(2 * (a - math.pi / 4)) ** 2 ** 1; dent = np.maximum(0, np.cos(4 * (a - math.pi / 4))) ** .8
        FE, LE = hexc('#8d7a52'), hexc('#4b3323'); prof = [(1.0, 0, 0), (1.0, .012, 0), (.985, .030, 0), (.965, .052, .03), (.94, .072, .10), (.89, .088, .20), (.78, .101, .30), (.60, .110, .36), (.36, .1145, .30), (.12, .1155, .1), (.01, .1155, 0)]; rows = [H + c + up * h + D * (r * k * (1 - dn * dent))[:, None] for k, h, dn in prof]
        br = [(0, .0008, 0), (.018, .0006, 0), (.045, .0010, 0), (.072, .0030, 0), (.0765, .0036, 0)]; topb = [H + c + up * (h + .0016 + .004 * np.cos(a)[:, None] ** 2 * (w / .076)) + D * (r + w)[:, None] for w, h, _ in br][::-1]; botb = [p - up * .0034 for p in topb][::-1]
        for nm, rr, col in (('hat', topb + rows, FE), ('hat', [rows[0] - D * .004 + up * .004] + botb + [topb[0]], FE * .82)): n_ = len(rr); V = np.vstack(rr); F = np.array([(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(n_ - 1) for j in range(N)]); L_ = np.r_[0, np.cumsum([np.linalg.norm(rr[i + 1][0] - rr[i][0]) for i in range(n_ - 1)])]; U = np.array([[(j / N * 3.2, L_[i] * 5), ((j + 1) / N * 3.2, L_[i] * 5), ((j + 1) / N * 3.2, L_[i + 1] * 5), (j / N * 3.2, L_[i + 1] * 5)] for i in range(n_ - 1) for j in range(N)]); q = V[F]; fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ce = q.mean(1); i_ = np.abs(fn).sum(1) > 1e-12; w_ = (ce - (H + c + up * (.03 if col is FE else .05))); flip = (fn[i_] * w_[i_]).sum() < 0; F, U = (F[:, ::-1], U[:, ::-1]) if flip else (F, U); put(nm, (V, F, U, np.tile(col, (len(V), 1))))
        P = H + c + up * .011 + D * (r * 1.0 + .0008)[:, None]; P = np.vstack([P, P[:2]]); put('hat', tube(P, np.tile((.0095, .0016), (len(P), 1)), 8, LE, (5, 5), ex=up, capA=False, capB=False))
    def lay(P, t, r, hold=.12, it=70, shut=True):      # a cord or a roll of cloth, taut, on top of whatever is there
        G = P.copy()
        for k in range(it):
            m = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2; m = m if shut else np.vstack([P[:1], m[1:-1], P[-1:]]); P = P + .5 * (m - P) + hold * (G - P); N_ = []
            for i, p in enumerate(P): co, no, _, _ = t.find_nearest(Vector(p)); co, no = np.array(co), np.array(no); no = no * np.sign(no @ (co - [H[0], H[1] + .018, co[2] - .05]) + 1e-9); d = (p - co) @ no; P[i] = p + no * (max(0, r - d) if k < it - 1 else r - d if abs(r - d) < .03 else max(0, r - d)); N_.append(no)
        return P, np.array(N_)
    front = lambda t, x, z: (lambda h: h[0][1] if h[0] is not None else H[1] - .09)(t.ray_cast(Vector((x, H[1] - .6, z)), Vector((0, 1, 0)), 1.)); behind = lambda t, x, z: (lambda h: h[0][1] if h[0] is not None else H[1] + .09)(t.ray_cast(Vector((x, H[1] + .6, z)), Vector((0, -1, 0)), 1.))
    if who == 'howard':      # and the neckerchief, rolled the way the book says
        t = tree(('body',)); a = np.linspace(0, TAU, 57)[:-1]; b = np.minimum(a, TAU - a); z = H[2] + np.interp(np.degrees(b), [0, 30, 62, 105, 180], [-.172, -.135, -.098, -.080, -.070]); G_, Y_ = hexc('#3f5a45'), hexc('#c39a45'); P = np.c_[H[0] + .080 * np.sin(a), H[1] + .018 - np.where(np.cos(a) > 0, .105, .080) * np.cos(a), z]; P, N_ = lay(P, t, .0075); k = np.arange(len(P) + 2); PP = np.vstack([P, P[:2]]); NN = np.vstack([N_, N_[:2]]); put('kerchief', tube(PP, np.c_[.0085 + .0008 * np.sin(k * 1.7), np.full(len(k), .0115)], 9, np.array([G_ * (1 + .10 * math.sin(i * 1.3)) for i in k]), (5, 5), ex=NN, capA=False, capB=False), worn(tube(PP, np.full(len(k), .01), 9, capA=False, capB=False)[0]))
        i0 = int(np.abs(a - math.pi).argmin()); nu, nv = 17, 12; u = np.linspace(-1, 1, nu); ia = np.interp(u, [-1, 1], [i0 - 11, i0 + 11]); Tt = np.stack([np.interp(ia, np.arange(len(P)), P[:, j]) for j in range(3)], 1); tip = H[2] - .290; G = np.zeros((nv, nu, 3)); col = np.zeros((nv, nu, 3))
        for r_, v in enumerate(np.linspace(0, 1, nv)):
            for j in range(nu): x = H[0] + (Tt[j, 0] - H[0]) * (1 - v * .985); z_ = (Tt[j, 2] - .004) * (1 - v) + tip * v; y = behind(t, x, z_) + .0045; y = y if v > .15 else max(y, Tt[j, 1] - .004) * v / .15 + Tt[j, 1] * (1 - v / .15); G[r_, j] = x, y, z_; col[r_, j] = Y_ if abs(u[j]) > .86 or v > .93 else G_
        g = grid(G, .0016, col); put('kerchief', g, worn(g[0]))
        q = P[0] + [0, 0, -.010]
        for s_ in (1, -1):
            v = np.linspace(0, 1, 11); G = np.zeros((11, 5, 3)); col = np.zeros((11, 5, 3))
            for r_, w in enumerate(v):
                cx, z_, hw = H[0] + s_ * (.005 + .030 * w), q[2] - .004 - .160 * w, (.007 + .021 * ss(0, .6, w)) * (1 - .86 * ss(.74, 1, w))
                for j, y_ in enumerate((-1, -.5, 0, .5, 1)): x = cx + y_ * hw; G[r_, j] = x, front(t, x, z_) - .0060 - .0055 * (1 - y_ * y_) * (1 - .5 * w) - (.0025 if s_ > 0 else 0), z_; col[r_, j] = Y_ if abs(y_) > .9 or w > .90 else G_ * (1 - .10 * (j == 2))
            g = grid(G, .0014, col); put('kerchief', g, worn(g[0]))
        b = np.linspace(0, TAU, 15); R_ = np.c_[q[0] + .0125 * np.sin(b), q[1] - .002 - .0095 * np.cos(b), np.full(15, q[2] - .006)]; g = tube(R_, np.tile((.0035, .0085), (15, 1)), 6, hexc('#5a3b26'), (5, 5), ex=np.c_[np.sin(b), -np.cos(b), 0 * b], capA=False, capB=False); put('kerchief', g, worn(g[0]))
    if who == 'kim':      # her whistle
        t = tree(('body',)); a = np.radians(np.linspace(-104, 104, 45)); z = H[2] + np.interp(np.abs(np.degrees(a)), [0, 12, 40, 75, 104], [-.262, -.225, -.150, -.100, -.078]); x = H[0] + np.sign(a) * np.interp(np.abs(np.degrees(a)), [0, 12, 40, 75, 104], [0, .012, .044, .064, .066]); P = np.c_[x, [front(t, i, k) - .004 for i, k in zip(x, z)], z]; back_ = np.abs(a) > 1.35; P[back_, 1] = np.interp(np.abs(a[back_]), [1.35, 1.82], [P[~back_][0, 1], H[1] + .01]); P, N_ = lay(P, t, .0030, hold=.35, it=30, shut=False); g = tube(P, np.full(len(P), .0026), 6, np.array([hexc('#e4dac2') * (1 if i % 4 < 2 else .80) for i in range(len(P))]), (5, 5)); put('whistle', g, worn(g[0]))
        q = P[len(P) // 2] + [0, -.006, -.016]; CH = hexc('#b9bec2'); W_ = lambda g: worn(np.repeat(q[None], len(g[0]), 0)); g = tube([q + [-.0085, 0, 0], q + [.0085, 0, 0]], [.0115, .0115], 14, CH, (8, 8)); put('whistle', g, W_(g), 'metal'); g = tube([q + [0, -.002, .008], q + [0, -.0075, .0265]], [(.0080, .0040), (.0072, .0030)], 8, CH, (8, 8), ex=(1, 0, 0)); put('whistle', g, W_(g), 'metal'); b = np.linspace(0, TAU, 11); R_ = np.c_[np.full(11, q[0]), q[1] + .003 + .005 * np.sin(b), q[2] + .0145 + .005 * np.cos(b)]; g = tube(R_, np.full(11, .0011), 5, CH * .9, (8, 8), capA=False, capB=False); put('whistle', g, W_(g), 'metal')
# ---- what is printed, dyed and worn out. e: everything paint() in kids.py knows about the sheet
FONT = lambda *n: [p for p in [f'/usr/share/fonts/{x}' for x in n] + ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(p)][0]
BLOCK, SLAB, TITLE = (lambda: FONT('opentype/inter/InterDisplay-Black.otf')), (lambda: FONT('truetype/dejavu/DejaVuSerif-Bold.ttf')), (lambda: FONT('truetype/crosextra/Caladea-Bold.ttf'))
def letters(w, h, items, font):
    """items: text, x, y, how big, how much room between letters, how far the middle stands higher (an arch), how wide"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for tx, cx, cy, sz, sp, arch, wide in items:
        ft = ImageFont.truetype(font, sz); ws = [ft.getlength(c) * wide + sp for c in tx]; tot = sum(ws) - sp; x0 = cx - tot / 2
        for c, w_ in zip(tx, ws):
            xm = x0 + (w_ - sp) / 2; u = (xm - cx) / (tot / 2 + 1e-6); g = Image.new('L', (int(sz * 1.6), int(sz * 1.6))); ImageDraw.Draw(g).text((sz * .8, sz * .8), c, font=ft, fill=255, anchor='mm'); g = g.resize((max(1, int(sz * 1.6 * wide)), int(sz * 1.6)), Image.LANCZOS).rotate(-u * arch / max(tot / 2, 1) * 2 * 57.3, Image.BICUBIC); im.paste(255, (int(xm - g.width / 2), int(cy - arch * (1 - u * u) - g.height / 2)), g); x0 += w_
    return np.asarray(im).astype(np.float32) / 255
def ink(e, o, pic, cx, zc, hw, hh, side, col, k=.9, crack=.30, where=None):
    """a print, laid on from the front (side -1) or from behind (1), old and a little cracked"""
    h_, w_ = pic.shape; s_ = -side; px = (s_ * (e.P[..., 0] - cx) + hw) / (2 * hw) * w_; py = (zc + hh - e.P[..., 2]) / (2 * hh) * h_; q = e.m & (side * (e.P[..., 1] - .012) > 0) & (side * e.Nr[..., 1] > .15) & (e.arm < .35) & (px > 1) & (px < w_ - 2) & (py > 1) & (py < h_ - 2); q = q if where is None else q & where
    v = (pic[py[q].astype(int), px[q].astype(int)] * k * (1 - crack * ss(.7, 1.7, e.w2[q])))[:, None]; o[q] = o[q] * (1 - v) + e.hx(col) * np.clip(e.f[q], .7, 1.3)[:, None] * v
RIB = lambda e: (np.hypot((e.x - .5) / .057, (e.y - .478) / .043) < 1) & e.m; LOGO = lambda e: (e.x > .40) & (e.x < .60) & (e.y > .50) & (e.y < .76) & e.m; CUFF = lambda e, a=.165: e.m & (e.arm > .5) & (e.down > a)
def plain_tee(e, col, trim=None, cuffs=True):
    e.fill(LOGO(e), e.i); o = e.cloth(col)
    if trim:
        for q in [RIB(e)] + ([CUFF(e)] if cuffs else []): o[q] = (e.hx(trim) * np.clip(e.f, .6, 1.3)[..., None])[q]
    return o
def manager(e, *a): o = plain_tee(e, '#d3c9af', '#8d362e'); ink(e, o, letters(1000, 620, [('TEAM', 500, 220, 250, 14, 60, 1.05), ('MANAGER', 500, 450, 190, 4, 0, .80)], SLAB()), 0, 1.290, .130, .081, -1, '#8d362e', .92); return o
def raglan(e, *a):
    o = plain_tee(e, '#d3c9af', '#8d362e', False); sl = e.m & ((e.x < .33) | (e.x > .67)) & (e.y > .42) & (e.y < .64); o[sl] = e.cloth('#8d362e')[sl]; n = letters(700, 600, [('22', 350, 300, 520, 14, 0, .95)], SLAB())
    ink(e, o, n, .0, 1.285, .085, .073, -1, '#8d362e', .92); ink(e, o, n, 0, 1.28, .135, .115, 1, '#8d362e', .92); return o
def jersey(e, *a):
    o = plain_tee(e, '#85302a', '#d3c9af', False) * (1 - .10 * (np.sin(e.x * e.n * 1.6) * np.sin(e.y * e.n * 1.6) > .55))[..., None]; n = letters(700, 600, [('54', 350, 300, 520, 14, 0, .95)], SLAB())
    for a0, b0 in ((.092, .110), (.126, .144)): q = e.m & (e.arm > .5) & (e.down > a0) & (e.down < b0); o[q] = (e.hx('#d3c9af') * np.clip(e.f, .6, 1.3)[..., None])[q]
    ink(e, o, n, 0, 1.270, .125, .107, -1, '#d3c9af', .95); ink(e, o, n, 0, 1.27, .145, .125, 1, '#d3c9af', .95); return o
def athletic(e, *a): o = e.cloth('#8f8d86') * (1 + .05 * e.w2)[..., None]; ink(e, o, letters(1000, 520, [('ATHLETIC', 500, 200, 176, 6, 34, .88), ('DEPT.', 500, 390, 190, 14, 0, .95)], SLAB()), 0, 1.300, .135, .070, -1, '#27344a', .90); return o
def leather(e, *a):      # black, worn, with light along every fold. and the tee under it stays white
    from scipy.ndimage import gaussian_filter as gf; src = e.src; L = e.L; wh = gf(((e.y < .125) & (e.x > .25) & (e.x < .75) & (L > .40)).astype(np.float32), 2.)[..., None]; l = gf(L, 3.2); f = l / np.maximum(gf(l, 30), .03); s_ = gf(L, 1.) / np.maximum(gf(L, 5), .03); t = np.clip(.15 + .30 * (f - 1) - .10 * ss(.92, .70, s_) + .006 * e.w2, .025, 1); hi = gf(ss(1.04, 1.42, f) ** 1.6 * .85, 1.2) * (1 + .10 * e.w2)
    o = e.hx('#6a615c') * t[..., None] * 1.25 + e.hx('#a9b0b8') * (hi * .34)[..., None]; br = ((src[..., 0] > src[..., 2] + .12) & (L > .45)); br = gf(br.astype(np.float32), 1.)[..., None]; o = o * (1 - br) + e.hx('#b3b6b8') * np.clip(L, .3, 1)[..., None] * br
    return o * (1 - wh) + e.hx('#ddd8cb') * np.clip(.42 + .62 * L, .4, 1.05)[..., None] * wh
def badge(e, o, at, r, c1, c2, kind):      # a round one, with something little in it
    q = at < r; o[q] = (e.hx(c1) * np.clip(e.f, .8, 1.2)[..., None])[q]; q = (at < r) & (at > r * .80); o[q] = (e.hx(c2) * np.clip(e.f, .8, 1.2)[..., None])[q]; q = at < r * (.34 if kind % 2 else .45); o[q] = (e.hx(c2) * np.clip(e.f, .8, 1.2)[..., None])[q]
def scout(e, *a):      # ironed
    o = e.hx('#b8a67e') * (np.clip(e.f, .78, 1.25) ** .8 * (1 + .015 * e.w1 + .01 * e.w2))[..., None]; X, Z = e.P[..., 0], e.P[..., 2]; fr = (e.P[..., 1] < .0) & (e.arm < .35) & e.m; bk = (e.P[..., 1] >= .0) & (e.arm < .35) & e.m; G_, Y_, R_ = '#3f5a45', '#c39a45', '#8d362e'
    lo = e.m & (e.arm < .35) & (Z < .985); o[lo] = (e.hx('#55593f') * np.clip(e.f, .6, 1.35)[..., None])[lo]; be = e.m & (e.arm < .35) & (Z > .982) & (Z < 1.018); o[be] = (e.hx('#4b3323') * np.clip(e.f, .7, 1.3)[..., None])[be]; bu = fr & (np.abs(X) < .024) & (np.abs(Z - 1.0) < .021); o[bu] = e.hx('#b9974f'); bu &= (np.abs(X) < .017) & (np.abs(Z - 1.0) < .013); o[bu] = e.hx('#7d6430')
    d = (X * .62 + (Z - 1.245) * .785); al = X * .785 - (Z - 1.245) * .62; w = .046      # the sash: from his right shoulder to his left hip
    for side, q, dd, aa in ((-1, fr, (-X) * .62 + (Z - 1.245) * .785 * -1, -X * .785 + (Z - 1.245) * .62), (1, bk, (-X) * .62 - (Z - 1.245) * .785, -X * .785 + (Z - 1.245) * .62)):
        q = q & (np.abs(dd) < w) & (Z > 1.02); o[q] = (e.hx(G_) * np.clip(e.f, .7, 1.3)[..., None])[q]; s = q & (np.abs(dd) > w - .005); o[s] = (e.hx(Y_) * np.clip(e.f, .7, 1.3)[..., None])[s]
        if side < 0:
            pal = [('#8d362e', '#d8cdb2'), ('#d8cdb2', '#35506b'), ('#35506b', '#c39a45'), ('#c39a45', '#4b3323'), ('#6f7f4e', '#d8cdb2'), ('#7a4a6a', '#d8cdb2')]; k = 0
            for r in range(-6, 7):
                for c in (-1, 0, 1): at = np.where(q, np.hypot(dd - c * .0255, aa - r * .0290), 9.); badge(e, o, at, .0108, *pal[(k * 5 + r) % 6], k); k += 1
    t = letters(900, 120, [('CAMP LOON LAKE', 450, 60, 92, 4, 0, .95)], BLOCK()); q = fr & (np.abs(X - .088) < .050) & (np.abs(Z - 1.338) < .0085); o[q] = e.hx(G_); ink(e, o, t, .088, 1.338, .048, .0064, -1, '#d8cdb2', 1., 0)
    for s in (1, -1):      # one on each sleeve
        q = e.m & (e.arm > .5) & (s * X > 0); u = e.rnd - np.median(e.rnd[q & (e.Nr[..., 0] * s > .8)]) if (q & (e.Nr[..., 0] * s > .8)).any() else e.rnd; at = np.where(q, np.hypot(u, e.down - .085), 9.); badge(e, o, at, .030, G_, Y_, 0)
    return o
def tiedye(e, *a):      # he did it himself, in a bucket
    from scipy.ndimage import gaussian_filter as gf; e.fill(LOGO(e), e.i); X, Y, Z = e.P[..., 0], e.P[..., 1], e.P[..., 2] - 1.235; wob = gf(np.random.default_rng(4).normal(size=(e.n, e.n)).astype(np.float32), 9, mode='wrap'); wob /= wob.std(); r = np.sqrt(X * X + Z * Z + np.maximum(0, np.abs(Y) - .09) ** 2); r = np.where(e.arm > .5, .20 + np.clip(e.down, 0, .3) * .9, r); an = np.arctan2(Z, X) * np.where(Y > .01, -1, 1); an = np.where(e.arm > .5, 0, an); ph = an / (2 * np.pi) * 6 + r * 15 + wob * .10; pal = [e.hx(c) for c in ('#a9503f', '#c9893f', '#cdb765', '#5f8f78', '#4d6d8c', '#7f5c83')]; k = np.floor(ph).astype(int) % 6; t = ph - np.floor(ph); P0 = np.array(pal)[k]; P1 = np.array(pal)[(k + 1) % 6]; m_ = ss(.62, 1., t)[..., None]; c = P0 * (1 - m_) + P1 * m_; wh = (np.exp(-((t - .5) / .10) ** 2) * .30 + .20 * ss(.5, 1.6, wob * np.sin(ph * 9 + wob * 2)))[..., None]; c = c * (1 - wh) + e.hx('#d9d0b8') * wh; c = c * .76 + c.mean(-1, keepdims=True) * .24; return c * (np.clip(e.f, .5, 1.5) * 1.02)[..., None]
def wind(e, *a):      # a windbreaker in four colours, thin and crinkled. everybody had one
    from scipy.ndimage import gaussian_filter as gf; L = e.L; l = gf(L, 1.); f = np.clip(l / np.maximum(gf(l, 24), .03), .5, 1.7); Z = e.P[..., 2] + .30 * np.abs(e.P[..., 0]) * (e.arm < .5); Z = np.where(e.arm > .5, 9, Z); c = np.zeros(e.src.shape, np.float32); PK, TL, PU, YE = '#b9587c', '#3c8083', '#54457c', '#cda24c'; c[:] = e.hx(PK); c[(Z > 1.372) & (Z < 8)] = e.hx(TL); c[Z < 1.135] = e.hx(PU); d = e.down; ar = e.arm > .5; c[ar] = e.hx(TL); c[ar & (d > .150)] = e.hx(YE); c[ar & (d > .225)] = e.hx(PK); c[e.m & (e.y > .80) & (e.x > .25) & (e.x < .75)] = e.hx(PU)
    for a0, q, v in ((1.372, e.arm < .5, Z), (1.135, e.arm < .5, Z), (.150, ar, d), (.225, ar, d)): s = q & (np.abs(v - a0) < .0048); c[s] = e.hx('#e2dac6')
    kn = e.m & ~ar & (e.P[..., 2] < 1.032); c[kn] = e.hx(PU) * .8; c = c * .80 + (c @ np.array([.3, .59, .11], np.float32))[..., None] * .20; o = c * (f ** 1.15 * (1 + .012 * e.w1))[..., None] + .09 * ss(1.15, 1.6, f)[..., None]; zi = gf(((np.abs(e.x - .5) < .006) & (e.y > .52) & (e.y < .74)).astype(np.float32), 1.)[..., None]; o = o * (1 - zi) + e.hx('#d8cfba') * np.clip(.5 + L, .5, 1.1)[..., None] * zi; dk = gf(((e.P[..., 2] < 1.012) & ~ar & (L < .09)).astype(np.float32), 1.5)[..., None]; return o * (1 - dk * .0)
def moon(w=800, h=900):      # the shirt of a band that nobody else at school has heard of
    from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter as gf; q = np.random.default_rng(12); a = Image.new('L', (w, h)); d = ImageDraw.Draw(a); d.ellipse((215, 60, 585, 430), fill=255); d.ellipse((290, 30, 640, 380), fill=0); t = Image.new('L', (w, h)); g = ImageDraw.Draw(t)
    def grow(x, y, an, ln, wd, n):
        x1, y1 = x + math.cos(an) * ln, y - math.sin(an) * ln; g.line((x, y, x1, y1), fill=255, width=max(6, int(wd)))
        if n: [grow(x1, y1, an + q.normal(s, .16), ln * q.uniform(.68, .86), wd * .66, n - 1) for s in (-.42, .40)]
    grow(400, 665, math.pi / 2 + .05, 130, 26, 5); b = np.maximum(np.asarray(a), np.asarray(t)).astype(np.float32) / 255; x = letters(w, h, [('PALE HOURS', 400, 800, 150, 6, 0, .86)], TITLE()); return np.clip(np.maximum(gf(b, 1.), x), 0, 1)
def band(e, *a):
    lo = (np.hypot((e.x - .5) / .062, (e.y - .545) / .075) < 1) & e.m; e.fill(lo, e.i); o = e.hx('#232226') * (np.clip(e.f, .5, 1.6) ** 1.2 * (1 + .06 * e.w2 + .05 * e.w1))[..., None]; ink(e, o, moon(), 0, 1.232, .126, .142, -1, '#cfc8b8', .95, .22); return o
def ripped(e, *a):      # black, washed to death, open at the knees
    from scipy.ndimage import gaussian_filter as gf; o = e.jeans(0); l = (o @ np.array([.3, .59, .11], np.float32)); o = e.ramp(np.clip((l - .22) / .5, 0, 1), [(0, '#151517'), (.35, '#212226'), (.7, '#35373d'), (1, '#5b5e66')]); X, Y, Z = e.P[..., 0], e.P[..., 1], e.P[..., 2]; skin = e.hx(e.tone)
    for cx, cz, rx, rz in ((.098, .485, .040, .016), (.088, .535, .030, .009), (-.100, .500, .042, .018), (-.092, .610, .028, .010), (.104, .690, .026, .009)):
        d = np.hypot((X - cx) / rx, (Z - cz) / rz) + .10 * e.w2 + .05 * e.w1; q = e.m & (Y < .02) & (e.Nr[..., 1] < .1); h = ss(1.05, .85, d) * q; ed = ss(1.5, 1.05, d) * q; th = (np.sin((Z - cz) * 2 * np.pi / .0042 + e.w1 * .7) > .25) * ss(.2, .6, np.abs(d)) ; o = o * (1 - .55 * ed[..., None]) + e.hx('#8b8d94') * (.55 * ed[..., None]); sk = skin * (.80 - .25 * ss(.5, 1., d))[..., None]; fl = sk * (1 - .75 * th[..., None]) + e.hx('#a9abb0') * (.75 * th[..., None]); o = o * (1 - h[..., None]) + fl * h[..., None]
    return o
def porch(e, *a):      # bought in 1979 and washed every week since: mustard, and brown stripes down it
    X, Y, Z = e.P[..., 0], e.P[..., 1], e.P[..., 2]; arm = e.arm > .5; th = np.linspace(0, math.pi, 240); L = np.r_[0, np.cumsum(np.hypot(.172 * np.diff(np.sin(th)), .114 * np.diff(np.cos(th))))]; u = np.interp(np.arctan2(np.abs(X) / .172, -(Y - .020) / .114), th, L); u = np.minimum(u, L[-1] - u); k = ss(1.35, 1.43, Z); u = np.where(arm, e.rnd * 1.45 + .012, u * (1 - k) + np.abs(X) * k); d = np.abs((u / .050) % 1 - .5) * .050 + .00025 * e.w2
    old = np.clip(.055 * e.w1 + .035 * e.w2, -.12, .14)[..., None]; col = e.hx('#a8895a') * (1 - .25 * old) + e.hx('#bda981') * .25 * old; s1 = np.maximum(ss(.0066, .0054, d), .75 * ss(.0019, .0011, np.abs(d - .0118)))[..., None]; nk = (e.m & (e.y > .855))[..., None]; s1 = s1 * (1 - nk); c = col * (1 - s1) + e.hx('#5f4531') * s1; c = np.where(nk, col * .96, c); return c * (np.clip(e.f, .6, 1.4) ** .70 * (1 + .03 * e.w1 + .02 * e.w2))[..., None]
def sweats(e, col):      # grey, with flecks in it, and ribs where it holds on to his legs
    from scipy.ndimage import gaussian_filter as gf; e.fill(e.m & (np.minimum(np.abs(e.x - .1415), np.abs(e.x - .8600)) < .016), e.i); r = np.random.default_rng(12).normal(size=(e.n, e.n)); q = gf(r, (1.6, .8)); q /= q.std(); w = gf(r, (5, 2.2)); w /= w.std(); o = e.hx(col) * (np.clip(.75 * gf(e.f, 13) + .25 * gf(e.f, 5), .6, 1.35) ** .80 * (1 + .045 * q + .030 * w + .02 * e.w1))[..., None]; X, Y, Z = e.P[..., 0], e.P[..., 1], e.P[..., 2]; t = np.arctan2(np.abs(X) - .114, Y - .030) * .052
    c = e.m & (Z < .243); o = np.where(c[..., None], e.hx(col) * (.93 * (1 + .10 * np.sin(t * 2 * np.pi / .0052)) * (1 - .30 * ss(.236, .243, Z)))[..., None], o); return o * (1 - .22 * (ss(.262, .243, Z) * ~c))[..., None]
def tube(e, col, st):      # white socks, a pack of six, two stripes at the top
    X, Y, Z = e.P[..., 0], e.P[..., 1], e.P[..., 2]; t = np.arctan2(np.abs(X) - .116, Y - .025) * .046; sh = ss(.070, .100, Z); o = e.hx(col) * (1 + .035 * e.w1 + .025 * e.w2 + sh * .075 * np.sin(t * 2 * np.pi / .0046))[..., None]
    for a0, b0 in ((.144, .156), (.165, .177)): q = (ss(a0 - .001, a0 + .001, Z) * ss(b0 + .001, b0 - .001, Z))[..., None]; o = o * (1 - q) + e.hx(st) * (1 + .03 * e.w1)[..., None] * q
    wr = np.exp(-((Z - .088 + .004 * e.w1) / .005) ** 2) + .7 * np.exp(-((Z - .112 + .004 * e.w2) / .004) ** 2); o = o * (1 - .16 * wr * (Y < .045))[..., None]; return o * (1 - .30 * ss(.016, .004, Z) - .10 * ss(.03, .0, Z))[..., None]      # he walks about the house in them
KINDS = dict(porch=porch, sweats=sweats, tube=tube, manager=manager, raglan=raglan, jersey=jersey, athletic=athletic, leather=leather, scout=scout, tiedye=tiedye, wind=wind, band=band, ripped=ripped)
def net(c, e, arms):
    """sleeves of a wide net, torn, with a band at the wrist"""
    s = .0150; u, v = e.rnd, e.down + .012 * e.w1 * .2; a, b = (u + v) / s, (u - v) / s; w = .15; ln = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))); k = ss(w + .07, w - .05, ln); hole = ss(1.0, 1.35, np.sin(u * 61 + 1.3) + np.sin(v * 37 + 2.1) + .25 * e.w1); k = k * (1 - hole); k = np.maximum(k, ss(.475, .480, v) * ss(.503, .498, v)); k = (k * ss(.505, .500, v) * arms * .94)[..., None]; return c * (1 - k) + e.hx('#17161a') * k
def big(top, J):
    """a shirt two sizes too large"""
    n = top.normals(); z = top.X[:, 2]; X = top.X + n * (.005 + .017 * ss(1.38, 1.12, z))[:, None] * (np.abs(top.X[:, 0]) < .20)[:, None]; X[:, 2] -= .050 * ss(1.12, .92, z) * (np.abs(X[:, 0]) < .20)
    for S in 'LR': u = J['farm' + S] - J['uarm' + S]; u = u / np.linalg.norm(u); sg = 1 if S == 'L' else -1; t = (top.X - J['uarm' + S]) @ u; k = (sg * top.X[:, 0] > .12) * ss(-.02, .09, t); X += k[:, None] * (u * .062 + n * .010)
    top.X = X
