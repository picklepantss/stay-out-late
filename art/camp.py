"""Camp Loon Lake, half past eleven at night. x east, y north, z up. the hill they look down from is in the south, the lake in the north.
One picture of light holds three lights at once: red is the moon and the sky, green is the fire, blue is every lamp. the game mixes them, so a fire can burn down and a cabin can go dark.
usage: camp.py [look [which]]"""
import sys, json, time, ast, pickle
from kit import *
import kit
from corner import Face
from camp_tex import textures
LOOK = 'look' in sys.argv; T0 = time.time(); log = lambda *a: print('%5.0fs' % (time.time() - T0), *a, flush=True)
textures(); CARD.add('pinecard'); CARD.add('carving'); sculpt.GAIN.update(pinecard=1.5, carving=1., canvas=1.6, felt=1.6, plaster=1.45, metal=1.7)
reset(); K = Kit(); A = np.array; h_ = hexc; rng = np.random.default_rng(1409); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
MOON, FIRE, LAMP = A([1., 0, 0]), A([0, 1., 0]), A([0, 0, 1.])
GX0, GX1, GY0, GY1 = -80., 80., -84., 40.
# how high the ground is: the same sum as in game/src/camp.js
def gh(x, y): return .05 * np.sin(x * .31 + 1) * np.sin(y * .43) + .03 * np.sin(x * .83 + 2) * np.sin(y * .71 + 1) + 12.2 * ss(-27, -71, y) * (1 + .05 * np.sin(x * .09 + 1)) + .30 * np.sin(x * .23 + y * .17) * ss(-30, -42, y) - .80 * ss(26.5, 34, y)
g1 = lambda x, y: float(gh(A(float(x)), A(float(y))))
SPILL = []; FLOORS = []                                                     # where you stand on something: x0, x1, y0, y1, how high
CX = [-30., -17., -3.5, 10., 24.5]; CY = -15.8; C9 = (-48., -27.); FIREPIT = A([0., 13., 0.])
BROWN, CREAM, GREEN, DARK, WOODC, DECKC = h_('#7a5740'), h_('#cfcaa8'), h_('#40534a'), h_('#2a2420'), h_('#8a6a4a'), h_('#8a8072'); STEEL = h_('#c4c8cc'); WARMC = A([1, .70, .38])
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yard.py')).read().replace("K.add('near'", "K.add('camp'").replace("K.tube('near'", "K.tube('camp'").replace("K.box('near'", "K.box('camp'"); TRIM = h_('#eef0e8')
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('chair', 'bush', 'glowmat'): exec(compile(ast.Module([n], []), 'yard.py', 'exec'))
def rock(p, r, col=h_('#6f7370'), grp='camp', seed=None):
    q = np.random.default_rng(seed if seed is not None else rng.integers(1e9)); k = q.normal(0, 1, (5, 3)); r = A(r if np.ndim(r) else (r, r, r * .7), float); v, f, u, c = ball((0, 0, 0), 1., col, 12, 8, uvs=2); d = v / np.linalg.norm(v, axis=1, keepdims=True); s = 1 + .13 * np.sin(d @ k[0] * 2.2 + 1) + .10 * np.sin(d @ k[1] * 3.1) + .06 * np.sin(d @ k[2] * 5.3); K.add(grp, (d * s[:, None] * r + A(p), f, u, c * q.uniform(.8, 1.15)), 'plaster')
def log_(a, b, r, col=h_('#5b4a3a'), grp='camp', end=h_('#a88a62'), seg=9): a, b = A(a, float), A(b, float); d = (b - a) / np.linalg.norm(b - a); K.tube(grp, [a, a + (b - a) * .35 + [0, 0, r * .05], a + (b - a) * .7, b], [r, r * 1.04, r * .97, r * .92], 'bark', col, seg, (1.3, 1.3)); [K.add(grp, turned(p, d * s, (lambda q: [(0, q * .995), (.004, q * .6), (.005, 0)])(r if s < 0 else r * .92), seg, [end, end * .9, end * .75]), 'wood') for p, s in ((a, -1), (b, 1))]
# ------------------------------------------------------------------ cabins
class Hut:
    """front looks north when rot is 0. the roof runs on over the porch, as they did it everywhere that year"""
    def __init__(s, o, rot, W, D, zf=.42, hw=2.95, hr=4.55, porch=1.75, col=BROWN, trim=CREAM, roofc=GREEN, grp='camp', room=None, over=.42, t=.12, mat='siding'):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.R = rotm(0, 0, math.radians(rot)); s.o = A([o[0], o[1], 0.]); s.F = {k: Face(K, grp, s.p(x, y, 0)[:2], rot + phi, 0.) for k, (x, y, phi) in dict(n=(0, D / 2, 0), s=(0, -D / 2, 180), e=(W / 2, 0, -90), w=(-W / 2, 0, 90)).items()}; s.L = dict(n=W, s=W, e=D, w=D); s.open = {k: [] for k in 'nsew'}
    def p(s, x, y, z): return s.o + s.R @ A([x, y, z], float)
    def box(s, c, size, mat, col, rot=None, grp=None, **k): K.box(grp or s.grp, s.p(*c), size, mat, col, s.R if rot is None else s.R @ rot, **k)
    def quad(s, P, mat, col, sc=1., n=(1, 1), grp=None): K.quad(grp or s.grp, [s.p(*q) for q in P], mat, col, sc, n)
    def win(s, side, x, z0, w, h, kind='dark', mull=1):
        F = s.F[side]; x0, x1, z1, t = x - w / 2, x + w / 2, z0 + h, .09; B = lambda c, sz, k=1.: F.box(c, sz, 'wood', s.trim * k)
        F.holes.append((x0, x1, z0, z1)); s.open[side].append((x0, x1, z0, z1)); [B((q, .02, z0 + h / 2), (t, .06, h + .02)) for q in (x0 - t / 2, x1 + t / 2)]; B((x, .02, z1 + t / 2), (w + 2 * t, .06, t)); B((x, .05, z0 - .03), (w + .28, .17, .05)); [B((q, -.06, z0 + h / 2), (.04, .12, h), .9) for q in (x0 + .02, x1 - .02)]; [B((x, -.06, q), (w, .12, .04), .9) for q in (z0 + .02, z1 - .02)]
        for i in range(1, mull + 1): B((x0 + w * i / (mull + 1), -.06, z0 + h / 2), (.03, .04, h), .95)
        if kind == 'dark': F.quad([(x1, -.10, z0), (x0, -.10, z0), (x0, -.10, z1), (x1, -.10, z1)], 'plaster', h_('#1a2022')); F.quad([(x1, -.05, z0), (x0, -.05, z0), (x0, -.05, z1), (x1, -.05, z1)], 'glass', (1, 1, 1), grp='glass')
        elif kind == 'lit': SPILL.append((F.p(x, .05, z0 + h / 2), F.R @ A([0, 1., 0]), w, h)); F.glow(x0, x1, -.11, z0, z1, lambda u, v: A([1, .62, .28]) * (.30 + .42 * v) * (1 - .5 * float(np.clip(1.3 - min(u, 1 - u) * 6, 0, 1))), (9, 6))
        elif kind == 'boards':
            F.quad([(x1, -.11, z0), (x0, -.11, z0), (x0, -.11, z1), (x1, -.11, z1)], 'plaster', h_('#0c0f10')) if s.room is None else None
            z = z0 - .03; i = 0
            while z < z1: b = rng.uniform(.15, .21); F.box((x + rng.normal(0, .03), .055, z + b / 2), (w + .34, .025, b), 'boards2', h_('#8d8472') * rng.uniform(.75, 1.1), rotm(0, rng.normal(0, .045), 0)); z += b + rng.uniform(.015, .05); i += 1
    def door(s, side, x, w=.92, h=2.02, leaf=True, col=None):
        F = s.F[side]; z0 = s.zf; x0, x1, z1 = x - w / 2, x + w / 2, z0 + h; F.holes.append((x0, x1, z0, z1)); s.open[side].append((x0, x1, z0, z1)); B = lambda c, sz, k=1.: F.box(c, sz, 'wood', s.trim * k); [B((q, .0, z0 + h / 2), (.10, .20, h)) for q in (x0 - .05, x1 + .05)]; B((x, .0, z1 + .05), (w + .2, .20, .10)); F.box((x, -.02, z0 + .012), (w, .22, .025), 'boards2', DECKC * .8)
        if leaf: col = h_('#5d4a38') if col is None else col; F.box((x, -.04, z0 + h / 2 + .01), (w - .02, .045, h - .03), 'boards2', col, up=True); [F.box((x, -.012, z0 + q), (w - .1, .02, .11), 'boards2', col * .85) for q in (.3, h / 2 + .05, h - .25)]; K.add(s.grp, ball(F.p(x0 + .09, .02, z0 + .98), .03, h_('#9a8a5e')), 'metal')
        return F.p(x, 0, z0)
    def shell(s):
        W, D, hw, hr, t, e = s.W, s.D, s.hw, s.hr, s.t, s.over
        for k, F in s.F.items(): F.wall(s.L[k], -.3, hw, s.mat, s.col * (.96 if k in 'ew' else 1.), .9)
        for sg in (1, -1): v = A([s.p(-sg * W / 2, sg * D / 2, hw), s.p(sg * W / 2, sg * D / 2, hw), s.p(0, sg * D / 2, hr)]); K.add(s.grp, (v, A([[1, 0, 2]]), A([[(W, hw), (0, hw), (W / 2, hr)]]) * .9, s.col), s.mat, False); [s.box((sg * W / 2 + .0, q * D / 2, hw / 2), (.13, .13, hw + .3), 'wood', s.trim * .9) for q in (1, -1)]
        y0, y1 = -D / 2 - e, D / 2 + s.porch + .25; k = (hr - hw) / (W / 2); ze = hw - k * e; x = W / 2 + e; th = .07
        for sg in (1, -1):
            q = [(sg * x, y0, ze + th), (sg * x, y1, ze + th), (0, y1, hr + th), (0, y0, hr + th)]; q = q if sg > 0 else q[::-1]; s.quad(q, 'roof', s.roofc, .55, (1, 1)); q = [(sg * x, y0, ze), (sg * x, y1, ze), (0, y1, hr), (0, y0, hr)]; q = q[::-1] if sg > 0 else q; s.quad(q, 'boards2', WOODC * .8, .8); s.box((sg * x, (y0 + y1) / 2, ze + .0), (.05, y1 - y0, .16), 'wood', s.trim * .85); an = math.atan2(hr - ze, x)
            for y in (y0, y1): L = math.hypot(x, hr - ze); s.box((sg * x / 2, y, (ze + hr) / 2 + .0), (L + .02, .05, .17), 'wood', s.trim * .85, rotm(0, sg * an, 0))
            for y in np.arange(y0 + .5, y1, .95): s.box((sg * x / 2, y, (ze + hr) / 2 - .06), (math.hypot(x, hr - ze), .05, .10), 'wood', WOODC * .7, rotm(0, sg * an, 0))
        s.box((0, (y0 + y1) / 2, hr + .09), (.22, y1 - y0, .05), 'metal', s.roofc * .8)
        if s.porch:                                             # the porch: a deck, posts, a rail, two steps
            P = s.porch; y = D / 2 + P / 2; n = round(P / .145); [s.box((0, D / 2 + (i + .5) * P / n, s.zf - .03), (W, P / n - .012, .05), 'boards2', DECKC, jitter=.12) for i in range(n)]; s.box((0, D / 2 + P + .01, s.zf - .14), (W, .04, .20), 'wood', WOODC * .8); [s.box((sg * W / 2, y, s.zf - .14), (.04, P, .20), 'wood', WOODC * .8) for sg in (1, -1)]
            for px in (-W / 2 + .07, -.85, .85, W / 2 - .07): s.box((px, D / 2 + P - .08, (s.zf + hw + (k * (W / 2 - abs(px)))) / 2), (.11, .11, hw + k * (W / 2 - abs(px)) - s.zf), 'wood', WOODC)
            s.box((0, D / 2 + P - .08, hw + .0), (W, .10, .15), 'wood', WOODC)
            for a, b in ((-W / 2 + .07, -.85), (.85, W / 2 - .07)):
                [s.box(((a + b) / 2, D / 2 + P - .08, s.zf + z), (b - a, .05, .07), 'wood', WOODC) for z in (.80, .42)]
            for sg in (1, -1): [s.box((sg * (W / 2 - .07), y, s.zf + z), (.05, P, .07), 'wood', WOODC) for z in (.80, .42)]
            [s.box((0, D / 2 + P + .16 + .30 * i, s.zf - .14 * (i + 1) - .025), (1.5, .31, .05), 'boards2', DECKC * .95) for i in range(2)]; s.box((.72, D / 2 + P + .3, .12), (.05, .6, .24), 'wood', WOODC * .7); s.box((-.72, D / 2 + P + .3, .12), (.05, .6, .24), 'wood', WOODC * .7)
            s.floor(-W / 2, W / 2, D / 2 - .05, D / 2 + P + .02, s.zf); [s.floor(-.75, .75, D / 2 + P + .02 + .30 * i, D / 2 + P + .32 + .30 * i, s.zf - .14 * (i + 1)) for i in range(2)]
        if s.room is not None: s.inside()
        return s
    def floor(s, x0, x1, y0, y1, z): q = A([s.p(x0, y0, 0), s.p(x1, y1, 0)]); FLOORS.append([float(round(v, 3)) for v in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), z)])
    def inside(s):
        W, D, hw, hr, t, g, c = s.W, s.D, s.hw, s.hr, s.t, 'rooms', A(s.room, float); s.floor(-W / 2, W / 2, -D / 2, D / 2, s.zf); n = round((W - 2 * t) / .30); [s.quad([(-W / 2 + t, -D / 2 + t, s.zf), (W / 2 - t, -D / 2 + t, s.zf), (W / 2 - t, D / 2 - t, s.zf), (-W / 2 + t, D / 2 - t, s.zf)], 'boards2', h_('#8c6f50'), .8, grp=g)]
        for k, F in s.F.items():
            L = s.L[k]; K.wall(g, F.p(-L / 2 + t, -t, 0), F.R @ A([1., 0, 0]), L - 2 * t, s.zf, hw - .02, [(a + L / 2 - t, b + L / 2 - t, z0, z1) for a, b, z0, z1 in s.open[k]], 'panel', c, .8)
            for a, b, z0, z1 in s.open[k]: [F.quad(q, 'wood', c * .9, 1., grp=g) for q in ([(a, 0, z0), (b, 0, z0), (b, -t, z0), (a, -t, z0)], [(b, 0, z1), (a, 0, z1), (a, -t, z1), (b, -t, z1)], [(a, -t, z0), (a, -t, z1), (a, 0, z1), (a, 0, z0)], [(b, 0, z0), (b, 0, z1), (b, -t, z1), (b, -t, z0)])]
        kk = (hr - hw) / (W / 2); x = W / 2 - t
        for sg in (1, -1):
            v = A([s.p(-x, sg * (D / 2 - t), hw - .02), s.p(x, sg * (D / 2 - t), hw - .02), s.p(0, sg * (D / 2 - t), hr - .03)]); K.add(g, (v, A([[0, 1, 2]]) if sg > 0 else A([[1, 0, 2]]), A([[(0, hw), (W, hw), (W / 2, hr)]]) * .8, c), 'panel', False)
            q = [(sg * x, -D / 2 + t, hw - .02), (sg * x, D / 2 - t, hw - .02), (0, D / 2 - t, hr - .03), (0, -D / 2 + t, hr - .03)]; s.quad(q[::-1] if sg > 0 else q, 'boards2', c * .85, .8, grp=g); an = math.atan2(hr - hw, x); [s.box((sg * x / 2, y, (hw + hr) / 2 - .09), (math.hypot(x, hr - hw), .06, .11), 'wood', WOODC * .8, rotm(0, sg * an, 0), g) for y in np.arange(-D / 2 + .7, D / 2 - .3, 1.05)]
        [s.box((0, y, hw - .02), (W - 2 * t, .09, .15), 'wood', WOODC * .85, None, g) for y in np.arange(-D / 2 + 1.75, D / 2 - .5, 2.1)]; s.box((0, 0, hr - .12), (.10, D - 2 * t, .18), 'wood', WOODC * .8, None, g)
    def bunk(s, x, y, cols, flip=1, bare=False, grp='rooms'):
        """two beds on top of each other, along the wall"""
        z = s.zf; w, l = .86, 1.96; [s.box((x + a * (w / 2 - .03), y + b * (l / 2 - .03), z + .88), (.07, .07, 1.76), 'wood', WOODC, None, grp) for a in (1, -1) for b in (1, -1)]
        for i, zb in enumerate((.34, 1.34)):
            [s.box((x + a * (w / 2 - .02), y, z + zb), (.04, l, .14), 'wood', WOODC * .95, None, grp) for a in (1, -1)]; [s.box((x, y + b * (l / 2 - .02), z + zb), (w, .04, .14), 'wood', WOODC * .95, None, grp) for b in (1, -1)]
            if bare: [s.box((x, y - l / 2 + .15 + q * .24, z + zb + .0), (w - .06, .09, .02), 'wood', WOODC * .8, rotm(0, 0, rng.normal(0, .04)), grp) for q in range(8) if rng.random() < .8]; continue
            c = h_(cols[i]); s.box((x, y, z + zb + .10), (w - .08, l - .08, .13), 'canvas', h_('#cfc8b4'), None, grp); q = np.random.default_rng(int(abs(x * 91 + y * 17 + i) * 10)); k = q.uniform(0, 6, 4)
            K.add(grp, sheet(lambda u, v: s.p(x + (u - .5) * (w + .02), y - flip * (l / 2 - .06) + flip * v * (l * .66), z + zb + .185 + .035 * math.sin(u * 7 + k[0]) * math.sin(v * 9 + k[1]) + .02 * math.sin(u * 17 + v * 13 + k[2]) - .09 * max(0, abs(u - .5) * 2 - .82) / .18), 11, 15, c, (1.5, 2)) if flip > 0 else flip_((sheet(lambda u, v: s.p(x + (u - .5) * (w + .02), y - flip * (l / 2 - .06) + flip * v * (l * .66), z + zb + .185 + .035 * math.sin(u * 7 + k[0]) * math.sin(v * 9 + k[1]) + .02 * math.sin(u * 17 + v * 13 + k[2]) - .09 * max(0, abs(u - .5) * 2 - .82) / .18), 11, 15, c, (1.5, 2)))), 'canvas', False)
            K.add(grp, ball(s.p(x + .02, y + flip * (l / 2 - .28), z + zb + .22), (.27, .17, .075), h_('#e6e0d0'), 12, 8, s.R, uvs=2), 'canvas')
        [s.box((x - math.copysign(w / 2 + .02, x), y - flip * (l / 2 - .22 + q * 0), z + .35 + .3 * q), (.04, .34, .05), 'wood', WOODC, None, grp) for q in range(4)]
    def trunk(s, x, y, col, rot=0., sz=(.78, .42, .40), grp='rooms'): r = rotm(0, 0, rot); c = h_(col); s.box((x, y, s.zf + sz[2] / 2), sz, 'metal', c, r, grp); s.box((x, y, s.zf + sz[2] + .02), (sz[0] + .02, sz[1] + .02, .05), 'metal', c * .8, r, grp)
    def poster(s, side, x, z, w, h, cols, k=0):
        F = s.F[side]; c = [h_(q) for q in cols]; y = -s.t - .008; r = np.random.default_rng(k + 5); F.box((x, y, z), (w, .006, h), 'plaster', c[0], grp='rooms')
        for i in range(3): F.box((x + r.uniform(-.2, .2) * w, y - .004 - .002 * i, z + r.uniform(-.28, .28) * h), (w * r.uniform(.25, .7), .004, h * r.uniform(.06, .3)), 'plaster', c[1 + i % (len(c) - 1)], grp='rooms')
    def bulb(s, x, y, z, e, drop=.5, r=.045, k=3.2, grp='glow'): p = s.p(x, y, z); K.tube('bits', [p + [0, 0, r], p + [0, 0, r + drop]], .006, 'plaster', DARK, 4); K.add('bits', turned(p + [0, 0, r + .05], (0, 0, -1), [(-.03, .02), (.0, .05), (.06, .16), (.065, .155)], 12, [GREEN] * 4), 'metal'); K.add(grp, ball(p, r, lambda q: WARMC * k, 10, 8), 'glow'); K.lamp(p - [0, 0, .07], e, LAMP, .05)
flip_ = lambda q: (q[0], A(q[1])[:, ::-1], A(q[2])[:, ::-1], q[3])
log('cabins'); HUT = []
for i, cx in enumerate(CX):
    lit = i in (1, 2, 4); H = Hut((cx, CY), 0, 6.4, 5.6, room={1: h_('#b08a66'), 2: h_('#9a7a58'), 4: h_('#8f7050')}.get(i), col=BROWN * [.95, 1.06, .98, 1.04, .92][i]); HUT.append(H)
    H.win('s', 0, 1.42, 1.15, .86, 'open' if lit else 'dark'); [H.win(k, q, 1.42, .84, .80, 'open' if lit else 'dark') for k in 'ew' for q in ((.2,) if lit else (-1.1, 1.1))]; H.win('n', 1.9, 1.42, .84, .80, 'open' if lit else 'dark'); H.win('n', -1.9, 1.42, .84, .80, 'open' if lit else 'dark'); H.door('n', 0, leaf=i != 4)
    H.shell(); H.box((0, 2.86, 2.72), (.62, .03, .26), 'wood', CREAM); K.add('camp', (A([H.p(.13, 2.882, 2.60), H.p(-.13, 2.882, 2.60), H.p(-.13, 2.882, 2.84), H.p(.13, 2.882, 2.84)]), A([[0, 1, 2, 3]]), A([[(.1 * i + .1, .02), (.1 * i + .2, .02), (.1 * i + .2, .98), (.1 * i + .1, .98)]]), A([.9, .9, .9])), 'numbers', False)
H1, H2, H4 = HUT[1], HUT[2], HUT[4]
# ---- hers: a rug, a mirror, little lights, and a chair she brought from home
for x in (-1, 1): [H1.bunk(x * 2.68, y, c, 1) for y, c in ((-1.55, ('#c98a9a', '#d9c9a8') if x < 0 else ('#9a8ab8', '#c98a9a')), (.95, ('#8fb0a8', '#c9a0b0') if x < 0 else ('#d8b070', '#9ab0c8')))]
K.add('rooms', turned(H1.p(.1, -.3, H1.zf + .004), (0, 0, 1), [(0, 1.15), (.016, 1.12), (.017, .8), (.017, .4), (.017, 0)], 28, [h_('#b0687a'), h_('#b0687a'), h_('#e0cdb8'), h_('#b0687a'), h_('#e0cdb8')]), 'shag')
H1.trunk(1.2, 2.2, '#b9a0b8'); H1.trunk(-1.55, 2.25, '#6f8a9a', .1); H1.trunk(1.75, -2.35, '#a86a5a', .0, (.62, .40, .42)); K.add('rooms', turned(H1.p(1.75, -2.35, H1.zf + .47), (0, 0, 1), [(0, .09), (.02, .085), (.05, .02), (.22, .018)], 10, [h_('#c9a24a')] * 4), 'metal'); K.add('glow', turned(H1.p(1.75, -2.35, H1.zf + .70), (0, 0, 1), [(0, .15), (.20, .09)], 14, [A([1, .62, .36]) * 1.7, A([1, .62, .36]) * 1.2]), 'glow'); K.lamp(H1.p(1.75, -2.35, H1.zf + .86), 46, LAMP, .08)
H1.poster('n', .95, 1.95, .46, .62, ('#d9c7b0', '#a8485a', '#3a4a6a'), 1); H1.poster('n', -.95, 1.98, .44, .60, ('#3a4450', '#e0a03a', '#d8d0c0'), 2); H1.poster('e', -1.2, 2.55, .7, .46, ('#c9b0c0', '#7a3a5a', '#efe0d0'), 3); H1.poster('w', 1.3, 2.55, .6, .44, ('#e6dcc6', '#5a8a8a', '#c05a3a'), 4)
for i in range(26): t = i / 25; x = -2.95 + 5.9 * t; K.add('glow', ball(H1.p(x, 1.55, 2.82 - .16 * math.sin(math.pi * ((t * 3) % 1))), .018, A([(1, .66, .34), (1, .42, .42), (.62, .78, 1), (1, .8, .44)][i % 4]) * 3.0, 6, 5), 'glow')
K.tube('bits', [H1.p(-2.95 + 5.9 * t, 1.55, 2.85 - .16 * math.sin(math.pi * ((t * 3) % 1))) for t in np.linspace(0, 1, 40)], .004, 'plaster', DARK, 3); [K.lamp(H1.p(x, 1.5, 2.66), 9, LAMP, .1) for x in (-1.9, 0, 1.9)]; H1.bulb(0, -.2, 2.55, 62)
# ---- his: four beds and one bag
for x in (-1, 1): [H2.bunk(x * 2.68, y, c, 1) for y, c in ((-1.55, ('#6a7a5a', '#8a8a80')), (.95, ('#7a6a58', '#5a6a80')))]
H2.trunk(1.4, 2.25, '#5a6a5a'); H2.trunk(-1.2, 2.3, '#8a7a5a', -.15, (.6, .36, .3)); H2.poster('n', .98, 1.95, .62, .44, ('#a8b8b0', '#c9b07a', '#6a8a6a', '#b06a4a'), 6); H2.bulb(0, .2, 2.5, 70); H2.box((-.2, -.2, H2.zf + .01), (1.9, 1.3, .012), 'plaid', h_('#7a5a4a'), None, 'rooms')
# ---- theirs: everything they own is on the floor
for x in (-1, 1): [H4.bunk(x * 2.68, y, c, 1) for y, c in ((-1.55, ('#8a3a32', '#5a6a80')), (.95, ('#4a5a48', '#a08a5a') if x < 0 else ('#3f4f6a', '#8a3a32')))]
H4.trunk(1.25, 2.2, '#3a4a5a', .2); H4.trunk(-1.3, 2.25, '#7a2f28'); H4.bulb(0, -.1, 2.5, 80); H4.poster('n', 1.0, 2.0, .5, .68, ('#22262c', '#c23a2e', '#d8d0c0'), 7); H4.poster('w', -1.35, 2.5, .8, .36, ('#8a2f28', '#e6dcc6'), 8); H4.poster('e', 1.4, 2.5, .8, .36, ('#2f3f5a', '#e6c76a'), 9)
K.add('rooms', ball(H4.p(.95, -1.9, H4.zf + .11), (.10, .165, .10), h_('#8a5434'), 12, 8), 'felt'); K.tube('rooms', [H4.p(-1.3, -2.05, H4.zf + .09), H4.p(-.85, -2.0, H4.zf + .09)], .016, 'metal', STEEL, 6); [K.add('rooms', turned(H4.p(x, y, H4.zf + .09), H4.R @ A([1, .1, 0]), [(-.05, 0), (-.05, .09), (.05, .09), (.05, 0)], 12, [DARK * 1.4] * 4), 'metal') for x, y in ((-1.3, -2.05), (-.85, -2.0))]
for x, y, c, r in ((-.9, .6, '#b8b0a0', .5), (.7, 1.2, '#4a5a78', 1.2), (1.3, .1, '#8a3a32', 2.), (-.4, -1.4, '#cfc8b4', .1), (.2, 2.0, '#5a5a50', .7)):
    q = np.random.default_rng(int(abs(x * 77 + y * 31) * 9)); k = q.uniform(0, 6, 4); w = q.uniform(.26, .36); R_ = rotm(0, 0, r); K.add('rooms', sheet(lambda u, v: H4.p(*(A([x, y, H4.zf + .012]) + R_ @ A([(u - .5) * 2 * w * (1 + .2 * math.sin(v * 7 + k[0])), (v - .5) * 1.6 * w * (1 + .25 * math.sin(u * 6 + k[1])), (.05 + .035 * math.sin(u * 11 + k[2]) * math.cos(v * 9 + k[3])) * (1 - max(abs(u - .5), abs(v - .5)) * 2) ** .5]))), 10, 10, h_(c), (1.2, 1)), 'canvas', False)
K.tube('bits', [H4.p(.62, 2.66, H4.zf + 1.72), H4.p(.62, 2.58, H4.zf + 1.72), H4.p(.62, 2.56, H4.zf + 1.76)], .008, 'metal', STEEL, 5); JACKET = H4.p(.62, 2.56, H4.zf + 1.70)
# the door that somebody is going to open very slowly
def leaf(H, side, x, grp, col, w=.90, h=1.99):
    F = H.F[side]; z0 = H.zf + .015; F.box((x, -.04, z0 + h / 2), (w, .045, h), 'boards2', col, grp=grp, up=True)
    for y_ in (-.012, -.068): [F.box((x, y_, z0 + q), (w - .08, .016, .11), 'boards2', col * .85, grp=grp) for q in (.3, h / 2 + .05, h - .25)]
    [K.add(grp, ball(F.p(x - w / 2 + .09, y_, z0 + .97), .03, h_('#9a8a5e')), 'metal') for y_ in (.02, -.10)]; return F.p(x + w / 2, -.04, 0)          # the hinge
HINGE4 = leaf(H4, 'n', 0, 'door4', h_('#5d4a38'))
# ------------------------------------------------------------------ cabin 9, by itself in the trees. nobody has painted it since
OLD = h_('#6f6a60'); N9 = Hut(C9, -90, 7.2, 6.2, zf=.42, hw=2.9, hr=4.9, porch=1.5, col=OLD, trim=h_('#8c887a'), roofc=h_('#4a4a40'), grp='shell9', room=h_('#7d6a54'))
N9.win('s', 0, 1.35, 1.0, .9, 'boards'); N9.win('e', 0, 1.35, .9, .9, 'boards'); N9.win('w', .9, 1.35, .9, .9, 'boards'); N9.win('n', 2.2, 1.35, .9, .9, 'boards'); N9.win('n', -2.2, 1.35, .9, .9, 'boards'); N9.door('n', 0, leaf=False); N9.shell(); HINGE9 = leaf(N9, 'n', 0, 'door9', h_('#6a6050'))
N9.bunk(-3.05, -1.95, None, 1, True); N9.bunk(3.05, -1.95, None, 1, True)
N9.box((-.55, -2.2, N9.zf + .72), (1.5, .72, .045), 'wood', WOODC * .9, None, 'rooms'); [N9.box((-.55 + a * .66, -2.2 + b * .29, N9.zf + .35), (.06, .06, .70), 'wood', WOODC * .8, None, 'rooms') for a in (1, -1) for b in (1, -1)]; [N9.box((1.15, -2.1, N9.zf + .44), (.40, .38, .035), 'wood', WOODC, None, 'rooms')] + [N9.box((1.15 + a * .17, -2.1 + b * .16, N9.zf + .22), (.035, .035, .44), 'wood', WOODC, None, 'rooms') for a in (1, -1) for b in (1, -1)] + [N9.box((1.15 + a * .17, -2.28, N9.zf + .66), (.035, .03, .46), 'wood', WOODC, None, 'rooms') for a in (1, -1)] + [N9.box((1.15, -2.28, N9.zf + z), (.34, .02, .07), 'wood', WOODC, None, 'rooms') for z in (.70, .84)]
N9.box((-2.5, 2.35, N9.zf + .15), (.66, .42, .30), 'boards2', WOODC * .8, rotm(0, 0, .2), 'rooms'); N9.box((2.2, 2.55, N9.zf + .20), (.9, .35, .40), 'boards2', WOODC * .7, None, 'rooms'); N9.box((1.55, 2.90, N9.zf + 1.0), (.13, .03, 1.5), 'wood', h_('#a88a5a'), rotm(0, .06, 0), 'rooms'); K.add('rooms', ball(N9.p(1.60, 2.90, N9.zf + .24), (.10, .018, .28), h_('#a88a5a'), 12, 8, N9.R), 'wood')
for i in range(9): x, y = rng.uniform(-2.3, 2.3), rng.uniform(-1.2, 2.4); N9.box((x, y, N9.zf + .006), (rng.uniform(.04, .10), rng.uniform(.05, .12), .006), 'plaster', h_('#8a7a52') * rng.uniform(.6, 1.1), rotm(0, 0, rng.uniform(0, 3)), 'rooms')
CANDLE = N9.p(-.95, -2.2, N9.zf + .745); K.add('rooms', turned(CANDLE, (0, 0, 1), [(0, .055), (.006, .06), (.010, .05), (.012, .0)], 14, [h_('#9a9486')] * 4), 'metal'); K.add('rooms', turned(CANDLE + [0, 0, .010], (0, 0, 1), [(0, .030), (.02, .026), (.10, .024), (.115, .021), (.105, .008)], 12, [h_('#e6dcc0')] * 5), 'plaster'); K.tube('rooms', [CANDLE + [0, 0, .112], CANDLE + [.003, 0, .132]], .0022, 'plaster', DARK, 4); K.lamp(CANDLE + [0, 0, .20], 13, FIRE, .02)
LANTERN = N9.p(.55, -2.15, N9.zf + .745); K.lamp(LANTERN + [0, 0, .42], 62, LAMP, .10)
# who was here: cut into the post beside the bed with a pocket knife, and a little bird
q = N9.F['s']; zc = N9.zf + 1.32; CARVE = q.p(1.72, -.135, zc); K.add('decal', (A([q.p(1.72 - .30, -.128, zc - .17), q.p(1.72 + .30, -.128, zc - .17), q.p(1.72 + .30, -.128, zc + .17), q.p(1.72 - .30, -.128, zc + .17)]), A([[0, 1, 2, 3]]), A([[(0, 0), (1, 0), (1, 1), (0, 1)]], float), A([1., 1, 1])), 'carving', False)
F = N9.F['n']; F.box((0, .03, 2.66), (.5, .025, .30), 'wood', h_('#a8a290'), rotm(0, .05, 0)); K.add('shell9', (A([F.p(.10, .046, 2.53), F.p(-.10, .046, 2.53), F.p(-.10, .046, 2.79), F.p(.10, .046, 2.79)]), A([[0, 1, 2, 3]]), A([[(.998, .98), (.902, .98), (.902, .02), (.998, .02)]], float), A([.9, .9, .9])), 'numbers', False)          # a nine that lost its upper nail
# ------------------------------------------------------------------ mess hall, boathouse, dock
log('mess hall, lake'); M = Hut((-29., 15.), -90, 9., 12., zf=.42, hw=3.1, hr=5.4, porch=2.6, col=h_('#6a5a48'), over=.55); [M.win('n', x, 1.35, 1.1, 1.0, 'lit') for x in (-3.1, 3.1)]; [M.win(k, x, 1.35, 1.1, 1.0, 'lit') for k in 'ew' for x in (-4, -1.3, 1.4, 4.1)]; M.door('n', 0, 1.5, 2.1); M.shell(); M.box((0, 7.5 + 1.3 - 2.6 + 2.66, 3.28), (3.2, .05, .46), 'wood', h_('#5a4330'))
for x in (-3.3, -1.7, 1.7, 3.3): M.box((x, 7.2, .86), (1.1, .40, .05), 'wood', WOODC); [M.box((x + a * .42, 7.2, .63), (.07, .34, .44), 'wood', WOODC * .8) for a in (1, -1)]
B = Hut((27.5, 31.6), 90, 5.2, 6.6, zf=.30, hw=2.7, hr=4.2, porch=0, col=h_('#8a4a3a'), trim=h_('#d8d2bc'), roofc=h_('#4a4e50')); B.win('w', 1.2, 1.35, .9, .8); B.win('e', 0, 1.35, .9, .8); B.win('n', 1.75, 1.4, .8, .75); DB = B.door('n', -.2, 1.5, 2.05, col=h_('#d8d2bc') * .8); B.shell(); F = B.F['n']; p = F.p(.95, .24, 2.48); K.tube('bits', [F.p(.95, .0, 2.62), F.p(.95, .18, 2.70), F.p(.95, .24, 2.62)], .012, 'metal', DARK, 5); K.add('bits', turned(p + [0, 0, .10], (0, 0, -1), [(-.02, .02), (.0, .06), (.05, .15), (.055, .14)], 12, [GREEN] * 4), 'metal'); K.add('glow', ball(p + [0, 0, .03], .045, WARMC * 3.2, 10, 8), 'glow'); K.lamp(p - [0, 0, .05], 70, LAMP, .06)
for i in range(3): F.tube([(1.55 + .16 * i, .05, .35), (1.50 + .16 * i, .03, 1.95)], .014, 'wood', h_('#a8885a'), 6); K.add('camp', ball(F.p(1.55 + .16 * i, .05, .52), (.02, .075, .22), h_(['#a8885a', '#b04a3a', '#a8885a'][i]), 10, 7, F.R), 'wood')
K.add('camp', turned(F.p(-1.75, .05, 1.55), F.R @ A([0, 1, 0]), [(0, .20), (.05, .24), (.10, .28), (.10, .36), (.05, .40), (0, .36), (0, .20)], 20, [h_('#e0dac8')] * 7), 'canvas')
WATER = -.34; DX = 19.; [K.box('camp', (DX + rng.normal(0, .01), y, .12), (1.9, .185, .045), 'boards2', DECKC * rng.uniform(.8, 1.12)) for y in np.arange(28.4, 46, .2)]; [K.box('camp', (DX + a * .8, 37.2, .05), (.10, 17.6, .12), 'wood', WOODC * .7) for a in (1, -1)]; [K.tube('camp', [(DX + a * .98, y, -2.), (DX + a * .98, y, .62 if k % 2 else .30)], .075, 'bark', h_('#6b5f52'), 7) for a in (1, -1) for k, y in enumerate((29.5, 33.5, 37.5, 41.5, 45.6))]; FLOORS.append([DX - .95, DX + .95, 28.3, 46., .143])
def canoe(o, rot, tilt, col, L=4.6, W=.84, H=.36):
    R = rotm(0, 0, math.radians(rot)) @ rotm(0, math.radians(tilt), 0); o = A(o, float); w = lambda t: W / 2 * (1 - abs(t) ** 2.3) ** .75 + .012; rise = lambda t: .20 * abs(t) ** 3.2; q = lambda t, a, k: o + R @ A([w(t) * math.sin(a) * k, t * L / 2, -H * k * abs(math.cos(a)) ** .75 + H + rise(t) * (1 - .5 * abs(math.cos(a)))])
    K.add('camp', flip_(sheet(lambda u, v: q(v * 2 - 1, (u - .5) * math.pi, 1.), 11, 19, h_(col), (1, 3))), 'metal', False); K.add('camp', sheet(lambda u, v: q(v * 2 - 1, (u - .5) * math.pi, .95), 11, 19, h_(col) * .8, (1, 3)), 'metal', False)
    for s in (1, -1): K.tube('camp', [q(t, s * math.pi / 2, 1.) for t in np.linspace(-.98, .98, 15)], .018, 'wood', WOODC, 5)
    for t in (-.55, 0, .5): K.tube('camp', [q(t, -math.pi / 2, .98) - R @ A([0, 0, .03]), q(t, math.pi / 2, .98) - R @ A([0, 0, .03])], .028, 'wood', WOODC, 5)
RK = A([16.6, 24.2, 0]); [K.tube('camp', [RK + [x, y, -.2], RK + [x, y, 1.62]], .06, 'bark', h_('#6b5f52'), 7) for x in (-1.4, 1.4) for y in (-.5, .5)]; [K.tube('camp', [RK + [x, -.62, z], RK + [x, .62, z]], .05, 'bark', h_('#6b5f52'), 7) for x in (-1.4, 1.4) for z in (.52, 1.18)]; canoe(RK + [0, 0, .98], 90, 180, '#9a3a2e'); canoe(RK + [0, 0, 1.64], 90, 180, '#3f5f4a'); canoe((11.8, 27.6, g1(11.8, 27.6) + .06), 24, 0, '#b0b4b4'); canoe((9.6, 27.9, g1(9.6, 27.9) + .05), 12, 176, '#c9a24a'); canoe((23.0, 34.5, WATER - .10), 8, 2, '#9a3a2e')
LG = A([-9., 27.5, 0]); LZ = g1(-9, 27.5); [K.box('camp', LG + [a * .55, b * .5, LZ + 1.2], (.09, .09, 2.5), 'wood', h_('#e0dccb'), rotm(b * .10, -a * .06, 0)) for a in (1, -1) for b in (1, -1)]; K.box('camp', LG + [0, 0, LZ + 2.0], (1.05, .95, .06), 'wood', h_('#e0dccb')); K.box('camp', LG + [0, -.42, LZ + 2.55], (1.0, .05, .8), 'wood', h_('#e0dccb'), rotm(.15, 0, 0)); [K.box('camp', LG + [0, .56, LZ + .4 + .4 * i], (.95, .05, .08), 'wood', h_('#e0dccb')) for i in range(4)]; K.add('camp', turned(LG + [.62, .1, LZ + 1.5], (1, 0, .0), [(0, .18), (.05, .22), (.10, .25), (.10, .33), (.05, .37), (0, .33), (0, .18)], 18, [h_('#c0483a')] * 7), 'canvas')
# ------------------------------------------------------------------ the fire, and where they sit
fp = lambda a, r, z=0.: FIREPIT + A([r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), z]); SEAT = {}
for i in range(13): a = i * 360 / 13 + rng.normal(0, 4); q = fp(a, .86); rock([q[0], q[1], g1(*q[:2]) + .07], (.19, .15, .15), seed=40 + i)
for i in range(6): a = i * 60 + 20; q = fp(a, .42, .03); log_(q, fp(a + 180, .06, .46), .052, h_('#2a221c'), end=h_('#3a2a20'))
K.add('camp', turned(FIREPIT + [0, 0, .0], (0, 0, 1), [(0, .72), (.05, .5), (.07, .2), (.07, 0)], 18, [h_('#3a3633'), h_('#4a4642'), h_('#2a2624'), h_('#1a1614')]), 'dirt')
for a, l in ((0, 2.5), (52, 2.1), (102, 2.3), (-50, 2.1), (-104, 2.3)): m = fp(a, 3.15); d = A([math.cos(math.radians(a)), -math.sin(math.radians(a)), 0]); z = g1(*m[:2]); log_(m - d * l / 2 + [0, 0, z + .24], m + d * l / 2 + [0, 0, z + .24], .235, h_('#6a5544'), seg=12); SEAT[str(a)] = [float(round(v, 3)) for v in (m[0], m[1], z + .475)]
CH = fp(-26, 3.3); chair((CH[0], CH[1], g1(*CH[:2])), math.radians(-26 + 180) * -1 + math.pi, h_('#b04a6a'), h_('#f3e6cf'))
K.lamp(FIREPIT + [0, 0, .62], 560, FIRE, .22)
GU = fp(128, 3.7); rock([GU[0], GU[1], 0.], .3)
# wood for it
for i in range(38):
    r_, k = divmod(i, 10) if i < 20 else (2 + (i - 20) // 9, (i - 20) % 9); x = 12.6 - 1.02 + .215 * k + .1 * (r_ % 2); z = .10 + .185 * r_; log_((x, -.95 + rng.normal(0, .03), z), (x + rng.normal(0, .02), -.05 + rng.normal(0, .03), z), rng.uniform(.085, .105), h_('#5b4a3a') * rng.uniform(.8, 1.2), end=h_('#b8965f') * rng.uniform(.75, 1.1), seg=7)
for x in (11.35, 13.85): K.tube('camp', [(x, -.5, -.2), (x, -.5, 1.0)], .05, 'bark', h_('#6b5f52'), 6)
def picnic(x, y, rot):
    R = rotm(0, 0, math.radians(rot)); z = g1(x, y); q = lambda c: A([x, y, z]) + R @ A(c, float); b = lambda c, s, r=None: K.box('camp', q(c), s, 'boards2', h_('#8a7a62') * rng.uniform(.9, 1.08), R if r is None else R @ r)
    [b((0, -.30 + .15 * i, .74), (1.9, .14, .04)) for i in range(5)]; [b((0, s * (.66 + .0), .44), (1.9, .25, .04)) for s in (1, -1)]; [b((a * .7, 0, .40), (.05, 1.5, .09)) for a in (1, -1)]; [b((a * .7, s * .33, .36), (.05, .09, .86), rotm(s * .45, 0, 0)) for a in (1, -1) for s in (1, -1)]
picnic(-13.5, 5.5, 12); picnic(-10.5, 1.4, -20); picnic(-16.8, .8, 75)
FL = A([8.6, 3.2, 0]); K.tube('camp', [FL + [0, 0, -.2], FL + [0, 0, 4], FL + [0, 0, 8.6]], [.07, .055, .035], 'metal', h_('#c8c8c0'), 9); K.add('camp', ball(FL + [0, 0, 8.64], .07, h_('#c9a24a')), 'metal'); K.box('camp', FL + [0, -.10, 3.75], (.22, .14, .22), 'metal', h_('#8a9088')); K.add('bits', turned(FL + [0, -.15, 3.75], (-.12, -1, -.06), [(0, .05), (.10, .07), (.24, .13), (.36, .25), (.37, .26), (.34, .22), (.20, .10), (.1, .03)], 16, [h_('#9aa098')] * 8), 'metal'); SPEAKER = FL + [-.05, -.5, 3.7]; K.box('camp', FL + [0, 0, .12], (.5, .5, .3), 'concrete', h_('#a9aaa4'))
NB = A([-13., -6.8, 0]); [K.box('camp', NB + [s * .8, 0, 1.05], (.09, .09, 2.3), 'wood', WOODC) for s in (1, -1)]; K.box('camp', NB + [0, 0, 1.55], (1.5, .05, .95), 'boards2', WOODC * .8); [K.box('camp', NB + [-.5 + .33 * i, .034, 1.5 + .16 * math.sin(i * 2.3)], (.22, .008, .29), 'plaster', h_(c), rotm(0, .05 * (i - 1.5), 0)) for i, c in enumerate(('#e6dcc6', '#d8b86a', '#cfd8d0', '#e0a890'))]; [K.box('camp', NB + [0, s * .17, 2.24], (1.95, .42, .04), 'roof', GREEN, rotm(-s * .45, 0, 0)) for s in (1, -1)]
CANS = [(18.0, -9.3), (18.72, -9.15), (19.3, -9.5)]
for i, (x, y) in enumerate(CANS): z = g1(x, y); K.add('camp', turned((x, y, z), (0, 0, 1), [(0, .0), (0, .23), (.55, .27), (.56, .285), (.60, .285), (.61, .28)] + ([(.66, .24), (.70, .08), (.70, 0)] if i != 1 else [(.60, .26), (.12, .22), (.12, 0)]), 16, [h_('#9aa09c')] * 7 + [h_('#9aa09c') if i != 1 else DARK] * 2), 'metal')
K.add('camp', turned((19.05, -8.55, g1(19.05, -8.55) + .02), (.1, .1, 1), [(0, .29), (.05, .28), (.09, .24), (.12, .08), (.12, 0)], 16, [h_('#9aa09c')] * 5), 'metal')
# little lights from the mess hall to two poles
PL = [A([-19.9, 19.2, 3.1]), A([-9.5, 19.0, 3.9]), A([-10.2, 9.0, 3.8]), A([-19.9, 10.8, 3.1])]; [K.tube('camp', [(p[0], p[1], -.2), (p[0], p[1], p[2] + .1)], [.07, .05], 'bark', h_('#6b5f52'), 7) for p in PL[1:3]]
for a, b in zip(PL, PL[1:]):
    w = lambda t: a * (1 - t) + b * t - A([0, 0, 4 * t * (1 - t) * .75]); K.tube('bits', [w(t) for t in np.linspace(0, 1, 21)], .007, 'plaster', DARK, 3); n = int(np.linalg.norm(b - a) / .62)
    for i in range(1, n): p = w(i / n); K.add('glow', ball(p - [0, 0, .06], .034, WARMC * 2.6, 7, 6), 'glow'); K.add('bits', turned(p, (0, 0, -1), [(0, .012), (.035, .016)], 5, [DARK] * 2), 'plaster')
    [K.lamp(w(t) - [0, 0, .12], 26, LAMP, .05) for t in (.17, .5, .83)]
# ------------------------------------------------------------------ up on the hill
z = g1(.6, -65.4); log_((-1.35, -65.1, z + .24), (2.5, -65.7, g1(2.5, -65.7) + .22), .30, h_('#5b4a3a'), seg=13); K.tube('camp', [(1.3, -65.5, z + .4), (1.45, -65.3, z + .75), (1.52, -65.2, z + 1.0)], [.06, .04, .02], 'bark', h_('#5b4a3a'), 6)
for x, y, r_ in ((-4.4, -66.2, .55), (-5.1, -65.6, .35), (5.2, -64.6, .6), (12, -52, .8), (-12, -48, .7), (18, -41, .9), (-7, -38, .5), (30.5, 27.5, .7), (33, 26.3, 1.), (-31, 27.6, .8), (-33, 28.4, .6), (-16, 28.3, .4), (2.5, 29.2, .5), (-41, -33, .5), (-52, -20.4, .6)): rock([x, y, g1(x, y) + r_ * .2], r_)
# ------------------------------------------------------------------ trees
PN = h_('#3c4f3a'); half = lambda y: 13.5 + np.clip((y + 70) / 44, 0, 1) * 22; r = np.random.default_rng(93); PATHS = dict(row=([(-37, -9.6), (30, -9.6)], .95), fire=([(-3.5, -9.6), (-1, 0), (0, 9)], .8), mess=([(-1, 9.5), (-12, 12.5), (-19, 15)], .8), dock=([(3, 15), (12, 21), (18.6, 26.6), (19, 29)], .8), boat=([(18.6, 26.6), (23.6, 31.5)], .7), back=([(-41.5, -26.5), (-37, -23.6), (-33, -21.3), (-10, -21.5), (20, -21.3), (30.5, -21), (30.6, -10)], .55), hill=([(-.5, -69), (-6, -69), (-15, -65), (-26, -57), (-36, -46), (-42.3, -36), (-42.4, -29), (-43, -27)], .6), **{f'd{i}': ([(c, -9.6), (c, -11)], .7) for i, c in enumerate(CX)})
def away(X, Y, P): d = np.full(np.shape(X), 1e9); [np.minimum(d, np.hypot(X - a[0] - (u := np.clip(((X - a[0]) * (b[0] - a[0]) + (Y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1)) * (b[0] - a[0]), Y - a[1] - u * (b[1] - a[1])), out=d) for a, b in zip(P, P[1:])]; return d
def pine(x, y, H, near, grp, seed):
    q = np.random.default_rng(seed); z0 = g1(x, y); lean = q.normal(0, .012, 2); at = lambda t: A([x + lean[0] * H * t, y + lean[1] * H * t, z0 + H * t]); K.tube('wood', [at(-.03), at(.18), at(.55), at(.98)], [.11 + H * .011, .10 + H * .008, .05 + H * .004, .015], 'bark', h_('#57493d') * q.uniform(.8, 1.15), 7 if near else 5, (1.2, 1.2), capA=False, capB=False); lo = q.uniform(.09, .20) if near else q.uniform(.05, .15); w = H * q.uniform(.17, .23); n = int((H * 3.2 if near else H * 2.1)); a = q.uniform(0, TAU); tint = PN * q.uniform(.75, 1.2) * (1 + q.normal(0, .05, 3))
    for i in range(n):
        t = lo + (1 - lo) * (i / n) ** .92; m = 4 if near else 3
        for j in range(m): a_ = a + j * TAU / m + i * 1.1 + q.normal(0, .22); R = ((1 - t) ** .78 * w + .22) * q.uniform(.72, 1.12); el = -.18 - .42 * (1 - t) + .55 * t ** 3 + q.normal(0, .08); BR.append((at(t), a_, el, R, R * q.uniform(.50, .66), q.uniform(-.55, .55), tint * q.uniform(.75, 1.2), near, grp, q.integers(2)))
    for j in range(3): BR.append((at(.93), a + j * 2.1, 1.25, H * .075, H * .035, 0., tint, near, grp, 0))
BR = []; TREES = []; tries = 0
def ok(x, y, d):
    if y > 25.5 - max(0, abs(x) - 50) * .1 or abs(x) < 34.5 + (4 if y > 8 else 0) and y > -27 or abs(x) < half(y) and -73 < y <= -24: return False
    if math.hypot(x - C9[0], y - C9[1]) < 7.2 or x > C9[0] and x < -39 and abs(y - C9[1]) < 4.2 or -46 < x < -34 and abs(y - 4) < 2.5: return False
    return float(away(A([x]), A([y]), PATHS['hill'][0])[0]) > 1.5 and float(away(A([x]), A([y]), PATHS['back'][0])[0]) > 1.6 and all(math.hypot(x - a, y - b) > d for a, b, *_ in TREES)
while tries < 9000:
    tries += 1; x, y = r.uniform(-79, 79), r.uniform(-83.5, 26); nearw = min(float(away(A([x]), A([y]), PATHS['hill'][0])[0]), math.hypot(x - C9[0], y - C9[1]) - 5, abs(abs(x) - 38) if y > -24 else 99, abs(abs(x) - half(y)) if -72 < y < -24 else 99); d = 2.9 if nearw < 7 else 4.4
    if ok(x, y, d): TREES.append((x, y, r.uniform(11, 19) if nearw > 2.5 else r.uniform(8, 16), nearw < 9))
for x, y, H in ((-8.6, -66.5, 17), (9.4, -67.5, 19), (-11.5, -69.5, 15), (12.6, -64.6, 14), (-37.8, 24.2, 15), (36.8, 22.6, 17), (40, 25, 14), (-41, 21, 18)): TREES.append((x, y, H, True))
for x, y, H in ((-33.5, -26.2, 3.6), (-22.6, -27.2, 2.8), (-10, -26.6, 3.3), (4.2, -27.4, 2.6), (17.5, -26.4, 3.4), (30.5, -26.8, 3.9), (13.5, -28.2, 2.4), (-16.5, -28.6, 3.), (24, -29., 3.2)): TREES.append((x, y, H, True))
for i, (x, y, H, near) in enumerate(TREES): pine(x, y, H, near, 'leaves' + ('W' if x < -14 else 'E' if x > 14 else 'M') + ('S' if y < -40 else 'N'), 2000 + i)
BR = [b for b in BR if not (abs(b[0][0]) < 10.5 and -78 < b[0][1] < -58 and b[0][2] < 16.9)]        # up on the hill they have no low branches: that is where everybody stands, and looks
log('trees', len(TREES), 'branches', len(BR)); DC = h_('#4a5f40'); rng = np.random.default_rng(31); nc = len(K.cards)
for x in np.arange(-36, 37, 2.1): bush(x + rng.uniform(-.6, .6), -25.2 + rng.uniform(-.7, .5), rng.uniform(.7, 1.2), .7, rng.uniform(.7, 1.5), 34, DC * rng.uniform(.8, 1.1), .62)
for x, y, w, h in ((-35.6, -18.2, .7, 1.1), (-23.6, -18.0, .7, 1.0), (-10.2, -18.3, .8, 1.15), (3.2, -18.2, .7, 1.1), (17.2, -18.0, .8, 1.2), (30.4, -25.0, .8, 1.3), (15.2, 2.2, .8, .9), (11.0, 1.6, .6, .8), (20.6, 22.8, .8, 1.0), (13.0, 23.4, .7, .9), (-44.6, -33.6, 1., 1.3), (-52.6, -33, 1.1, 1.4), (-44.4, -20.6, .9, 1.2), (-6.6, -67.4, .8, .9), (7.2, -66.6, .9, 1.0), (-36, 9, 1.2, 1.4), (-37, 1, 1.2, 1.3), (35, 8, 1.3, 1.4), (36, 0, 1.2, 1.3), (35, -8, 1.1, 1.4), (35.6, 16, 1.2, 1.2)): bush(x, y, w, w, h, 46, DC * rng.uniform(.85, 1.15), .58)
K.cards[nc:] = [(p + [0, 0, g1(p[0], p[1])], s, c, n, g) for p, s, c, n, g in K.cards[nc:]]
# ---- the far shores are drawn in the game (camp.js)
K.add('flat', ball((-74, 232, 3.2), .28, A([1, .62, .28]) * .55, 8, 6), 'plaster')                # somebody lives over there, and is still up
log('built', {k: len(v) for k, v in K.g.items()}, 'cards', len(K.cards))
# ------------------------------------------------------------------ ground
NX, NY = 161, 125; gx_, gy_ = np.meshgrid(np.linspace(GX0, GX1, NX), np.linspace(GY0, GY1, NY)); gz = gh(gx_, gy_)
for x0, x1, y0, y1, z_ in FLOORS: gz = np.where((gx_ > x0 - .2) & (gx_ < x1 + .2) & (gy_ > y0 - .2) & (gy_ < y1 + .2) & (z_ > .2), np.minimum(gz, -.02), gz)
GV = np.stack([gx_, gy_, gz], -1).reshape(-1, 3); GF = A([(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]); GR = fast_mesh('ground', GV, GF, np.tile(A([.30, .30, .30]), (len(GV), 1))); GR.data.materials.append(vcol_material('groundm')); uv = (GV[:, :2] - [GX0, GY0]) / [GX1 - GX0, GY1 - GY0]; l_ = GR.data.uv_layers.new(name='LM'); l_.data.foreach_set('uv', uv[GF.ravel()].ravel().astype(np.float32))
if not LOOK:
    RM = 1024; X, Y = np.meshgrid(np.linspace(GX0, GX1, RM), np.linspace(GY1, GY0, RM)); n1 = spectral(RM, 1.6, 16, 420, 8, (.5, .65)) - .5; n2 = spectral(RM, 2.2, 3, 60, 9, (.5, .65)) - .5; dirt = 0 * X
    for k, (P, w) in PATHS.items(): dirt = np.maximum(dirt, (1.25 if k not in ('back', 'hill') else 1.0) * np.exp(-(away(X, Y, P) / w) ** 4))
    R_ = np.hypot(X - FIREPIT[0], Y - FIREPIT[1]); dirt = np.maximum(dirt, 1.3 * np.exp(-(R_ / 4.4) ** 6)); dirt = np.maximum(dirt, 1.2 * np.exp(-(np.hypot(X - C9[0] - 1.5, Y - C9[1]) / 6.4) ** 6)); [np.maximum(dirt, .9 * np.exp(-(np.hypot(X - x, Y - y) / w) ** 4), out=dirt) for x, y, w in ((-13.5, 5.5, 1.4), (-10.5, 1.4, 1.4), (18.6, -9.2, 1.5), (12.6, -1.4, 1.3), (0, -66.6, 2.3), (22.8, 29, 2.2))]; under = ((np.abs(X) > half(Y) + 1) & (Y < -24)) | ((np.abs(X) > 36) & (Y > -26)); dirt = np.maximum(dirt, .72 * np.asarray(ss(-2, 3, np.where(Y < -24, np.abs(X) - half(Y), np.abs(X) - 36.5)))); sand = ss(26.0, 27.6, Y + 1.6 * n2) * ss(40, 34, np.abs(X) + 4 * n2)
    save_img(ASSETS + '/camp_mask.webp', np.stack([np.clip((dirt + n1 * 1.3 - .45) * 3.2, 0, 1), np.clip(.5 + n2 * 2.2, 0, 1), np.clip(sand, 0, 1)], -1), 82)
# ------------------------------------------------------------------ light
S = bpy.context.scene; world_color(tuple(A([.55, .62, .74]) * .35) if LOOK else (.34, 0, 0), 1.); SUN = sun((-.24, -.78, -.58), (.72, .84, 1.) if LOOK else tuple(MOON), 3.5, .6)
for p, e_, c, r_ in K.lamps: l = bpy.data.lights.new('p', 'POINT'); l.energy = e_; l.color = (tuple(A([1, .50, .18])) if c[1] else tuple(WARMC)) if LOOK else tuple(c); l.shadow_soft_size = r_; o = bpy.data.objects.new('p', l); o.location = [float(x) for x in p]; S.collection.objects.link(o)
for p, n, w, h in SPILL: l = bpy.data.lights.new('w', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = 9; l.color = tuple(WARMC) if LOOK else tuple(LAMP); o = bpy.data.objects.new('w', l); o.location = [float(v) for v in p]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(n).to_track_quat('-Z', 'Y'); S.collection.objects.link(o)
OB = {n: K.object(n) for n in K.g}
for n in ('glow', 'flat'): glowmat(OB[n]); OB[n].visible_shadow = False; OB[n].visible_diffuse = False
if 'glass' in OB: OB['glass'].hide_render = True
OB['decal'].visible_shadow = False; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.transparent_max_bounces = 12; S.cycles.sample_clamp_indirect = 3; S.render.use_persistent_data = True
# branches: a flat spray of needles, bent once in the middle
CH_ = {}
for p, a, el, L, w, ro, c, near, g, v in BR:
    d = A([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); d2 = A([math.cos(a) * math.cos(el - .28), math.sin(a) * math.cos(el - .28), math.sin(el - .28)]); sd = np.cross(d, [0, 0, 1.]); sd /= np.linalg.norm(sd); n = np.cross(sd, d); s_ = sd * math.cos(ro) + n * math.sin(ro); m = p + d * L * .5; e = m + d2 * L * .5; o = CH_.setdefault(g, [[], [], [], []]); k = sum(len(q) for q in o[0]); v0, v1 = (0., .5) if v else (.5, 1.)
    if near: o[0].append(A([p - s_ * w * .5, p + s_ * w * .5, m - s_ * w * .5, m + s_ * w * .5, e - s_ * w * .5, e + s_ * w * .5])); o[1] += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]; o[2] += [[(0, v0), (0, v1), (.5, v1), (.5, v0)], [(.5, v0), (.5, v1), (1, v1), (1, v0)]]; o[3].append(np.tile(c, (6, 1)))
    else: o[0].append(A([p - s_ * w * .55, p + s_ * w * .55, e - s_ * w * .55, e + s_ * w * .55])); o[1].append((k, k + 1, k + 3, k + 2)); o[2].append([(0, v0), (0, v1), (1, v1), (1, v0)]); o[3].append(np.tile(c, (4, 1)))
for g, o in CH_.items(): OB[g] = K.object(g, [(np.concatenate(o[0]), A(o[1]), A(o[2], float), np.concatenate(o[3]), 'pinecard', False)])
cv, cf, cu_, cc_ = [], [], [], []
for i, (p, sz, col, n, grp) in enumerate(K.cards): R = np.array(Euler(rng.uniform(0, TAU, 3)).to_matrix()); cv.append(A([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]) * sz @ R.T + p); cf.append(np.arange(4) + 4 * i); cu_.append([(0, 0), (1, 0), (1, 1), (0, 1)]); cc_.append(np.tile(col, (4, 1)))
OB['leaves'] = K.object('leaves', [(np.concatenate(cv), A(cf), A(cu_, float), np.concatenate(cc_), 'leafcard', False)]); log('meshes', {n: len(o.data.polygons) for n, o in OB.items()})
VIEWS = dict(hill=((.2, -69.5, g1(.2, -69.5) + 1.9), (0, 10, 0), 27), row=((-38, -23.5, 1.7), (-18, -20, 1.6), 24), fire=((1.2, 4.5, 1.7), (-.5, 16, 1.0), 26), guys=((24.5, -21.2, 1.75), (24.5, -13, 1.3), 26), paige=((-17, -21.2, 1.75), (-17, -13, 1.3), 26), nine=((-37.5, -24, 1.7), (-48, -27.5, 2.2), 26), nine_in=((-50.4, -24.4, 2.2), (-47.0, -28.6, 1.3), 20), boat=((15.8, 22.6, 1.2), (24, 31, 1.4), 28), porch=((18, -4, 1.7), (24.5, -13, 1.6), 30), lake=((3, 18, 1.7), (14, 60, 2.), 24))
if LOOK:
    W_ = sys.argv[2].split(',') if len(sys.argv) > 2 else VIEWS
    for k in W_:
        c, l, ln = VIEWS[k]; cd = bpy.data.cameras.new('c'); cd.lens = ln; o = bpy.data.objects.new('c', cd); S.collection.objects.link(o); S.camera = o; o.location = c; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l) - Vector(c)).to_track_quat('-Z', 'Y'); S.view_settings.exposure = .2; OB['shell9'].hide_render = k == 'nine_in'; render_to_array(f'{PREV}/camp_{k}.png', 800, 450, 20); log('photo', k)
    sys.exit()
for n in ('camp', 'rooms', 'shell9'): unwrap(OB[n], .0012); log('unwrapped', n)
log('spill', len(SPILL)); bpy.ops.wm.save_as_mainfile(filepath='/tmp/camp.blend'); pickle.dump(dict(BR=BR, cards=K.cards), open('/tmp/camp.pkl', 'wb'))
V_ = lambda p: [round(float(v), 3) for v in p]
json.dump(dict(floors=FLOORS, cabins=CX, seats=SEAT, chair=V_(CH), hinge4=V_(HINGE4), hinge9=V_(HINGE9), jacket=V_(JACKET), candle=V_(CANDLE), lantern=V_(LANTERN), carve=V_(CARVE), speaker=V_(SPEAKER), cans=[V_(c) for c in CANS], lamps=[dict(p=V_(p), e=e_, k='fire' if c[1] else 'lamp') for p, e_, c, r_ in K.lamps]), open(ASSETS + '/camp.json', 'w')); log('saved for baking')
