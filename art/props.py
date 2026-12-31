"""what they carry -> game/assets/props.glb: the mask, his camera, the duffel bag, Dell's flashlight. forward is -y here, which is +z in the game"""
from kit import *
reset(); K = Kit(); h_ = hexc; A = np.array; ST = h_('#b9bcc0'); BK = h_('#26272b')
# ---- the mask. somebody at the school made it for a play, a long time ago, and made it well
BO, SH, IN = h_('#e4d8bd'), h_('#8f7a5c'), h_('#4a3a2c'); m = Clay(); sy = lambda f: (lambda p: f(np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)))
m.add(ell((0, .010, .018), (.092, .082, .118)), BO); m.add(ell((0, -.012, -.070), (.055, .055, .050)), BO, .045)                                   # brow and chin
m.add(sy(ell((.050, -.050, -.018), (.034, .026, .028))), BO, .022)                                                                              # cheeks, pushed up by the grin
m.add(path(A([(0, -.066, .052), (0, -.084, .022), (0, -.092, .000)]), [.009, .013, .016]), BO, .016); m.add(sy(ell((.013, -.082, -.004), (.011, .012, .010))), BO, .008)
m.add(sy(path(A([(.012, -.076, .060), (.036, -.074, .076), (.066, -.052, .070), (.078, -.034, .056)]), [.007, .009, .0075, .004])), BO, .014)      # brows, up
m.add(path(A([(-.066, -.052, -.026), (-.050, -.066, -.058), (0, -.074, -.076), (.050, -.066, -.058), (.066, -.052, -.026)]), [.006, .009, .010, .009, .006]), BO, .010); m.add(path(A([(-.066, -.052, -.024), (-.040, -.072, -.034), (0, -.080, -.038), (.040, -.072, -.034), (.066, -.052, -.024)]), [.005, .007, .008, .007, .005]), BO, .008)       # lips
m.cut(ell((0, .026, .016), (.083, .092, .110)), .004, IN); m.cut(rbox((0, .160, 0), (.3, .13, .3), .002), .004, IN)                              # hollow, open behind
arc = lambda x0, x1, z0, up, n=9: [(x, -.2 + .0 * x, z0 + up * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)) for x in np.linspace(x0, x1, n)]
def slot(P, R):                                                                                                                                 # a shape cut straight through from the front
    P = A(P)[:, [0, 2]]
    def f(p):
        q = np.stack([np.abs(p[..., 0]), p[..., 2]], -1); d = np.full(q.shape[:-1], 9.)
        for i in range(len(P) - 1): a, b = P[i], P[i + 1]; ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[..., None] * ab, axis=-1) - (R[i] + (R[i + 1] - R[i]) * t))
        return np.maximum(d, p[..., 1] - .02)
    return f
m.cut(slot(arc(.018, .062, .024, .016), [.0015, .0045, .0065, .0075, .008, .0075, .0065, .0045, .0015]), .004, SH); m.cut(slot([(0, 0, -.0545), (.020, 0, -.0525), (.040, 0, -.046), (.052, 0, -.036), (.060, 0, -.026)], [.0105, .0105, .0085, .005, .001]), .004, SH)
for f, s in ((slot(arc(.014, .066, .022, .018), [.012] * 9), .02), (slot([(0, 0, -.054), (.040, 0, -.046), (.062, 0, -.025)], [.017, .014, .005]), .018)): m.tint(f, SH * 1.15, s)
crack = path(A([(.030, -.2, .136), (.024, -.2, .110), (.034, -.2, .094), (.027, -.2, .078), (.040, -.2, .060), (.036, -.2, .044)]), [.0016, .0014, .0014, .0012, .001, .0006]); m.tint(lambda p: crack(np.stack([p[..., 0], p[..., 1] * 0 - .2, p[..., 2]], -1)), h_('#2a2018'), .0016); m.tint(sy(ell((.052, -.075, -.014), (.020, .020, .016))), h_('#c08a6c'), .06)
v, f, c = m.mesh((-.105, -.115, -.130), (.105, .040, .145), .0021, 9000); r_ = np.random.default_rng(3); c = c * (1 - .10 * (np.sin(v[:, 0] * 90 + 2 * np.sin(v[:, 2] * 40)) * np.sin(v[:, 2] * 70 + 1)).clip(0, 1)[:, None]); K.add('mask', (v, f, uv_box(v, f, 6), c), 'plaster')
RD = h_('#9e2a24')
for s in (1, -1):
    P = [(s * .086, .024, .028), (s * .096, .050, .020), (s * .094, .075, -.010), (s * .104, .085, -.055), (s * .096, .080, -.105), (s * .108, .090, -.150)]; t = np.linspace(0, 1, 14); q = A([np.interp(t, np.linspace(0, 1, 6), A(P)[:, i]) for i in range(3)]).T; q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; K.add('ribbon', tube(q, np.c_[np.full(14, .008), np.full(14, .0011)], 6, RD, ex=(0, 0, 1) if False else (.2, 1, 0)), 'plaster'); K.add('mask', ball((s * .086, .024, .028), .006, h_('#6d5a34'), 8, 6), 'plaster')
# ---- his camera: a grey brick with a handle, his mother's
G1, G2 = h_('#3c3e44'), h_('#2b2c31'); K.box('cam', (0, .02, 0), (.085, .23, .13), 'plaster', G1); K.box('cam', (.046, .03, -.005), (.012, .17, .10), 'plaster', G2); K.add('cam', turned((-.002, -.095, .005), (0, -1, 0), [(0, .046), (.03, .046), (.032, .040), (.075, .040), (.078, .044), (.105, .044), (.108, .036), (.085, .030), (.080, 0)], 20, [G2] * 6 + [BK] * 3), 'plaster'); K.add('cam', ball((-.002, -.177, .005), (.029, .008, .029), h_('#3a4560') * 1.2, 14, 6), 'plaster')
K.tube('cam', [(0, -.055, .066), (0, -.060, .098), (0, .0, .104), (0, .075, .100), (0, .085, .066)], .011, 'plaster', G2, 7); K.add('cam', tube([(0, -.050, .108), (0, -.130, .112)], [.013, .012], 10, BK), 'plaster'); K.add('cam', tube([(-.058, .10, .040), (-.058, .045, .040), (-.058, -.02, .040)], [.017, .018, .018], 10, G2), 'plaster'); K.add('cam', tube([(-.058, .10, .040), (-.058, .130, .042)], [.019, .023], 12, BK), 'plaster'); K.box('cam', (.0535, .04, .012), (.003, .11, .055), 'plaster', h_('#54575e')); K.box('cam', (.055, .035, -.036), (.002, .09, .010), 'plaster', h_('#a8502f')); K.add('rec', ball((-.030, -.098, .050), .0055, (1, 1, 1), 8, 6), 'plaster')
for g in ('cam', 'rec'): K.g[g] = [(v * [-1, 1, 1], f[:, ::-1] if not (f[:, 2] == f[:, 3]).any() else f, u, c, m, sm) for v, f, u, c, m, sm in K.g[g]]
# ---- the duffel: army surplus, more marshmallows than it was made for
OL = h_('#5b5c3e'); t = np.linspace(-1, 1, 21); P = A([(0, .30 * a, .165 + .012 * math.sin(a * 4)) for a in t]); R = np.c_[.165 * (1 - .28 * np.abs(t) ** 5) + .006 * np.sin(t * 19), .150 * (1 - .20 * np.abs(t) ** 5) + .005 * np.cos(t * 15)]; v, f, u, c = tube(P, R, 28, OL, ex=(1, 0, 0)); v[:, 2] = np.where(v[:, 2] < .03, .012 + v[:, 2] * .4, v[:, 2]); fo = .010 * np.sin(v[:, 1] * 34 + 3 * np.sin(np.arctan2(v[:, 0], v[:, 2] - .16) * 2)); d = v - A([0, 0, .165]); d[:, 1] = 0; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; v += d * fo[:, None] * (v[:, 2:] > .04); K.add('duffel', (v, f, u, c * (1 + 7 * fo[:, None])), 'plaster')
K.add('duffel', tube([(0, -.26, .322), (0, 0, .332), (0, .26, .322)], [(.008, .004)] * 3, 6, h_('#8a7f58')), 'plaster')
for s in (1, -1): q = [(s * .150, s_ * .11, z) for s_, z in ((-1, .06), (-1, .24))] + [(s * .10, -.09, .36), (s * .05, 0, .40), (s * .10, .09, .36)] + [(s * .150, .11, .24), (s * .150, .11, .06)]; K.add('duffel', tube(A(q), [(.014, .0035)] * 7, 6, h_('#77704a'), ex=(0, 1, 0)), 'plaster')
r_ = np.random.default_rng(5)
for i in range(46): a = r_.uniform(-1, 1, 2); p = A([.02 + a[0] * .085, -.205 + a[1] * .10, .315 + .040 * (1 - a[0] ** 2) * (1 - a[1] ** 2) + r_.uniform(0, .02)]); K.add('duffel', ball(p, (.020, .020, .017), h_('#efe6d6') * r_.uniform(.88, 1.02), 8, 5, rotm(*r_.uniform(0, 3, 3))), 'plaster')
q = [(.02 + .125 * math.cos(a), .13 + .075 * math.sin(a), .325 + .010 * (a / TAU)) for a in np.linspace(0, TAU * 3.4, 70)]; K.tube('duffel', q, .009, 'plaster', h_('#a98f5e'), 6)                       # the rope
# ---- the flashlight, long and heavy, older than any of them
K.add('torch', turned((0, .13, 0), (0, -1, 0), [(0, 0), (0, .017), (.012, .018), (.17, .018), (.185, .021), (.215, .032), (.25, .034), (.252, .029), (.238, .026), (.232, 0)], 16, [BK] * 3 + [h_('#8c9096')] * 4 + [h_('#d8cfa8')] * 3), 'plaster'); K.box('torch', (0, .015, .019), (.012, .030, .008), 'plaster', h_('#b0372a'))
for i in (0, 1): K.add('cells', tube([(i * .036 - .018, .032, 0), (i * .036 - .018, -.026, 0)], [.0165, .0165], 14, [h_('#1f2024'), h_('#b5763a')]), 'plaster'); K.add('cells', tube([(i * .036 - .018, -.026, 0), (i * .036 - .018, -.033, 0)], [.006, .006], 8, ST), 'plaster')
OB = [K.object(n) for n in ('mask', 'ribbon', 'cam', 'rec', 'duffel', 'torch', 'cells')]; [bake_ao(o, .06 if o.name != 'duffel' else .14, .55) for o in OB if o.name not in ('ribbon', 'rec')]; export_glb(OB, ASSETS + '/props.glb')
