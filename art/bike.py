"""Josie's bike, in pieces that turn. forward is -y here, which is +z in the game -> game/assets/bike.glb"""
from kit import *
reset(); K = Kit(); rng_ = np.random.default_rng(4); A = np.array; h_ = hexc; kb = h_('#2e2c30'); ST = h_('#c4c8cc'); FR = h_('#2f9fa8'); WH = h_('#efe6d2'); P0 = dict(frame=(0, 0), fork=(.355, .64), wheel=(0, 0), crank=(-.08, .30), pedal=(0, 0))
def on(g): return lambda f, z, l=0.: A([l, -(f - P0[g][0]), z - P0[g][1]], float)
def T(g, P, r, c, s=8): q = on(g); K.tube(g, [q(*p) for p in P], r, 'plaster', c, s)
ring = lambda R, n: [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, TAU, n)]
T('wheel', ring(.315, 41), .021, kb, 8); T('wheel', ring(.285, 37), .010, ST, 6); [T('wheel', [(0, 0, .02 * (-1) ** i), (.285 * math.cos(a), .285 * math.sin(a))], .0016, ST, 3) for i, a in enumerate(np.arange(20) * TAU / 20)]; T('wheel', [(0, 0, -.05), (0, 0, .05)], .022, ST); K.box('wheel', on('wheel')(.24, 0, .012), (.012, .05, .02), 'plaster', h_('#e8892f'))
bb, st, hd, hb, ra = (-.08, .30), (-.24, .74), (.33, .76), (.355, .64), (-.50, .335); [T('frame', p, .017, FR) for p in ([bb, st], [st, hd], [bb, hb])]; [T('frame', [(*ra, s * .045), (*q, s * .02)], .010, FR) for s in (1, -1) for q in (bb, st)]; T('frame', [hb, hd], .024, FR, 10); T('frame', [st, (-.27, .86)], .013, ST)
sd = Clay(); sd.add(ell((0, .31, .885), (.085, .13, .035)), kb); sd.add(ell((0, .14, .89), (.03, .10, .026)), kb, .04); v, f, c = sd.mesh((-.12, .0, .82), (.12, .48, .95), .013, 500); K.add('frame', (v, f, uv_box(v, f, 3), c), 'plaster')
T('frame', [(-.66 + .02 * i, .40 + .335 * math.sin(q), 0) for i, q in ((0, .4),)] + [(-.52, .70, 0), (-.36, .72, 0)], .012, ST) if False else None
for a0, a1, cx in ((.6, 2.9, ra[0]),): K.add('frame', sheet(lambda u, v: on('frame')(cx + .352 * math.cos(a0 + (a1 - a0) * v), ra[1] + .352 * math.sin(a0 + (a1 - a0) * v), (u - .5) * .055), 4, 15, ST * .9), 'plaster')
K.add('frame', ball(on('frame')(-.86, .50), (.022, .012, .022), h_('#d02a1e') * 1.4, 10, 6), 'plaster'); T('frame', [ra, (-.86, .48)], .006, ST, 5)
K.box('frame', on('frame')(-.29, .335, -.062), (.012, .48, .085), 'plaster', FR * .8)                   # chain guard
[T('fork', [(.36, .70, s * .02), (.40, .60, s * .045), (.47, .42, s * .045), (.52, .335, s * .045)], .012, FR) for s in (1, -1)]; T('fork', [hb, (.30, .90), (.33, 1.0)], .014, ST)
T('fork', [(.06, .985, -.33), (.17, 1.01, -.28), (.33, 1.02, -.09), (.33, 1.0, 0), (.33, 1.02, .09), (.17, 1.01, .28), (.06, .985, .33)], .011, ST); [T('fork', [(.14, 1.003, s * .292), (.04, .98, s * .338)], .017, h_('#f2c21f')) for s in (1, -1)]; [T('fork', [(.04, .98, s * .338), (.0 - .03 * k, .85 - .02 * k, s * (.34 + .02 * k))], .003, [h_('#e58aa8'), WH, h_('#f2c21f')][k], 4) for s in (1, -1) for k in range(3)]
BK_ = os.environ.get('BASKET', '1') == '1'                  # Zach took his basket off, on principle
N0 = len(K.g['fork'])
WK = h_('#c79a5c'); q = on('fork'); bw = lambda z, k: [q(.475 + k * x * .10, z, k * y * .15) for x, y in ((-1, -.8), (-1, .8), (-.8, 1), (.8, 1), (1, .8), (1, -.8), (.8, -1), (-.8, -1), (-1, -.8))]
for i in range(8): z = .775 + .026 * i; k = .84 + .16 * i / 7; K.tube('fork', bw(z, k), .0085 if i < 7 else .013, 'plaster', WK * (.80 + .22 * (i % 2)) * (1.12 if i == 7 else 1), 5)      # wicker
for a, b in zip(bw(.775, .84), bw(.957, 1.)[:]): pass
lo, hi = np.array(bw(.770, .85)), np.array(bw(.957, 1.01)); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hi, axis=0), axis=1))]
for t in np.linspace(0, per[-1], 31)[:-1]: a, b = [np.array([np.interp(t, per, L[:, i]) for i in range(3)]) for L in (lo, hi)]; K.tube('fork', [a, b], .006, 'plaster', WK * rng_.uniform(.7, 1.0), 4)
K.box('fork', q(.475, .772), (.23, .155, .012), 'plaster', WK * .6); [T('fork', [(.33, .93, s * .05), (.385, .93, s * .05)], .006, ST, 5) for s in (1, -1)]; T('fork', [(.345, .72, 0), (.47, .765, 0)], .007, ST, 5)
if not BK_: K.g['fork'] = K.g['fork'][:N0]
q = on('fork'); K.add('fork', turned(q(.40, .70), (0, -1, 0), [(0, .0), (0, .03), (.05, .042), (.055, .04)], 14, [ST] * 4), 'plaster')          # a lamp
T('crank', [(-.08, .30, -.07), (-.08, .30, .07)], .026, ST); q = on('crank'); K.tube('crank', [q(-.08 + .095 * math.cos(a), .30 + .095 * math.sin(a), -.05) for a in np.linspace(0, TAU, 24)], .007, 'plaster', ST, 5); [T('crank', [(-.08, .30, s * .07), (-.08 + s * .155, .30, s * .078)], .010, ST) for s in (1, -1)]; [T('crank', [(-.08, .30, -.05), (-.08 + .09 * math.cos(a), .30 + .09 * math.sin(a), -.05)], .005, ST, 4) for a in np.arange(5) * TAU / 5]
K.box('pedal', (0, 0, 0), (.085, .085, .022), 'plaster', kb); [K.box('pedal', (0, s * .044, 0), (.07, .006, .012), 'plaster', h_('#e8892f')) for s in (1, -1)]
OB = [K.object(n) for n in P0]; [bake_ao(o, .10, .55) for o in OB[:2]]
export_glb(OB, ASSETS + ('/bike.glb' if BK_ else '/bike2.glb'))
