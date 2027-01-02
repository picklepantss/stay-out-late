"""The back yard at 9:52 on a June evening. x east, y north, z up; the back wall of the house stands on y=0.
usage: yard.py [draft] [look] - draft bakes roughly; look only takes photographs"""
import sys, json, time
from kit import *
import corner; from corner import Face, shed, WHITE_, SAGE, DECK, IRON, SLATE
DRAFT = 'draft' in sys.argv; LOOK = 'look' in sys.argv; T0 = time.time(); log = lambda *a: print('%5.0fs' % (time.time() - T0), *a, flush=True)
reset(); K = Kit(); A = np.array; h_ = hexc
SIDE, TRIM, ROOF, SHUT = SAGE, h_('#eef0e8'), SLATE, h_('#34493f'); FEN, CONC = h_('#8f867a'), h_('#a9aaa4'); WARM, WARM2 = A([1, .60, .26]), A([1, .70, .40]); STEEL = h_('#c4c8cc')
def gh(x, y): return .045 * np.sin(x * .55 + 1) * np.sin(y * .47) * np.clip((y - 3.5) / 3, 0, 1) - .05 * np.exp(-((x + 3.7) / 1.9) ** 2 - ((y - 9.6) / 1.0) ** 2)
def onback(x0, x1, z0, z1): return (6.5 - x1, 6.5 - x0, z0, z1)
# ------------------------------------------------------------------ the house
H1, H2 = 2.85, 5.45
SL, KD, KW, LW = (-1.3, 1.1, .30, 2.40), (2.45, 3.40, .30, 2.42), (4.15, 5.60, 1.25, 2.25), (-5.3, -3.7, 1.0, 2.25); JW, BW, PW = (-4.8, -3.3, 3.65, 4.95), (-.5, .2, 3.95, 4.85), (2.7, 4.3, 3.65, 4.95)
K.wall('near', (6.5, 0, 0), (-1, 0, 0), 13, .28, H2, [onback(*w) for w in (SL, KD, KW, LW, JW, BW, PW)], 'siding', SIDE, .95)
K.wall('near', (6.5, .03, 0), (-1, 0, 0), 13, -.1, .28, [onback(-1.3, 1.1, .2, .28)], 'brick', h_('#c98f78'), 1.4)
for x, d in ((-6.5, -1), (6.5, 1)):                                # side walls and gables
    o, dr = ((x, 0, 0), (0, -1, 0)) if d < 0 else ((x, -8.5, 0), (0, 1, 0)); K.wall('near', o, dr, 8.5, -.1, H2, [], 'siding', SIDE * .97, .95)
    p = [(x, 0, H2), (x, -8.5, H2), (x, -4.25, 7.75)] if d < 0 else [(x, -8.5, H2), (x, 0, H2), (x, -4.25, 7.75)]; v = A(p, float); K.add('near', (v, A([[0, 1, 2]]), v[None][..., [1, 2]] * .95, SIDE * .97), 'siding', False)
FF = Face(K, 'street', (0, -8.5), 180)
FY1, FY2 = A([1, .64, .30]) * 1.25, A([1, .76, .46]) * .9
FF.window(-4.3, 1.15, 1.7, 1.5, FY2, mull=2); FF.door(-1.5, .42, 1.0, 2.15, h_('#7a2f28'), FY1, glazed=.35); FF.window(1.7, 1.15, 1.1, 1.5, None); FF.window(4.4, 1.15, 1.1, 1.5, FY1)
for x, l_ in ((-4.3, None), (-1.5, None), (1.7, FY2 * .7), (4.4, None)): FF.window(x, 3.6, 1.05, 1.35, l_)
FF.wall(13, -.1, H2, 'siding', SIDE, .95); [FF.box((sg * 6.47, .02, H2 / 2), (.16, .06, H2), 'plaster', WHITE_) for sg in (1, -1)]
for sg in (1, -1):                                                 # roof, with a ragged thickness, gutters
    e, r = A([0, -4.25 + sg * 4.70, H2 - .13]), A([0, -4.25, 7.82]); q = [(6.95, e[1], e[2]), (-6.95, e[1], e[2]), (-6.95, r[1], r[2]), (6.95, r[1], r[2])]; q = q if sg > 0 else [(-a, b, c) for a, b, c in q]; K.quad('near', q, 'roof', ROOF, .55, (6, 4))
    lo = [(a, b, c - .09) for a, b, c in q]; K.quad('near', lo[::-1], 'plaster', TRIM * .8)
    K.box('near', (0, e[1] + sg * .02, e[2] - .05), (13.9, .05, .20), 'plaster', TRIM); K.box('near', (0, e[1] + sg * .10, e[2] + .01), (13.9, .12, .10), 'metal', TRIM * .95)
    for x in (-6.95, 6.95): m = (e + r) / 2; ln = math.hypot(e[1] - r[1], e[2] - r[2]); K.box('near', (x, m[1], m[2] - .06), (.05, ln, .20), 'plaster', TRIM, rotm(-sg * math.atan2(r[2] - e[2], abs(e[1] - r[1]))))
K.quad('near', [(-6.5, 0, H2 - .02), (6.5, 0, H2 - .02), (6.5, .45, H2 - .13), (-6.5, .45, H2 - .13)][::-1], 'plaster', TRIM * .85)
for x in (-6.40, 6.40): K.tube('near', [(x, .50, H2 - .1), (x, .42, H2 - .3), (x, .07, H2 - .55), (x, .07, .35), (x, .25, .18)], .045, 'metal', TRIM * .95)
K.box('near', (4.6, -5.2, 7.7), (1.0, .7, 2.0), 'brick', h_('#c08a74'), sc=1.4); K.box('near', (4.6, -5.2, 8.74), (1.12, .82, .1), 'concrete', CONC); K.box('near', (-6.47, .03, 2.9), (.12, .1, 5.2), 'plaster', TRIM); K.box('near', (6.47, .03, 2.9), (.12, .1, 5.2), 'plaster', TRIM)
an = A([2.0, -4.25, 7.8]); K.tube('near', [an, an + [0, 0, 2.1]], .02, 'metal', STEEL)      # tv aerial
for i, (z, w) in enumerate(((2.05, .5), (1.85, .62), (1.65, .75), (1.45, .9))): K.tube('near', [an + [-w, .25 * i - .4, z], an + [w, .25 * i - .4, z]], .010, 'metal', STEEL, 5)
K.tube('near', [an + [0, -.45, 1.75], an + [0, .5, 1.75]], .012, 'metal', STEEL, 5)
K.clay('near', Clay().add(ell((-3.2, -1.3, 6.62), (.13, .13, .025), rotm(-.45)), h_('#e8573e')), (-3.4, -1.5, 6.4), (-3.0, -1.1, 6.8), .02, 160, 'plaster')   # somebody's frisbee, since about 1986

def window(w, mull=(1, 1), shut=None, open_=0., sill=True, glass=.0):
    x0, x1, z0, z1 = w; cx, cz, W, Hh = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; t = .10
    for x in (x0 - t / 2, x1 + t / 2): K.box('near', (x, .015, cz), (t, .07, Hh + 2 * t), 'plaster', TRIM)
    K.box('near', (cx, .015, z1 + t / 2), (W, .07, t), 'plaster', TRIM); K.box('near', (cx, .03, z1 + t + .02), (W + .3, .11, .05), 'plaster', TRIM)
    if sill: K.box('near', (cx, .05, z0 - .03), (W + .3, .15, .06), 'plaster', TRIM)
    for x in (x0 + .02, x1 - .02): K.box('near', (x, -.07, cz), (.04, .12, Hh), 'plaster', TRIM * .9)
    for z in (z0 + .02, z1 - .02): K.box('near', (cx, -.07, z), (W, .12, .04), 'plaster', TRIM * .9)
    if open_ == 0: K.box('near', (cx, -.05, cz), (W, .05, .055), 'plaster', TRIM)
    else: K.box('near', (cx, -.05, cz), (W, .05, .055), 'plaster', TRIM); K.box('near', (cx, -.08, z0 + open_), (W, .04, .055), 'plaster', TRIM)
    for i in range(1, mull[0] + 1): K.box('near', (x0 + W * i / (mull[0] + 1), -.05, cz + (Hh / 4 if open_ else 0)), (.025, .03, Hh / 2 if open_ else Hh), 'plaster', TRIM)
    if shut is not None:
        for sg in (1, -1):
            sx = cx + sg * (W / 2 + t + .24); K.box('near', (sx, .02, cz), (.42, .05, Hh + .16), 'wood', shut)
            for z in np.linspace(z0 + .08, z1 - .08, 11): K.box('near', (sx, .05, z), (.30, .02, .07), 'wood', shut * .85, rotm(.5), skip='y-')
    K.quad('glass', [(x1, -.045, z0), (x0, -.045, z0), (x0, -.045, z1), (x1, -.045, z1)], 'glass', (1, 1, 1))
window(LW, (1, 1), SHUT); window(KW, (1, 1)); window(JW, (1, 1), SHUT, .45); window(BW, (0, 0)); window(PW, (1, 1), SHUT)
# sliding door: aluminium, one leaf half open, a screen nobody has fixed
x0, x1, z0, z1 = SL
for x in (x0, x1, -.1): K.box('near', (x, -.03, (z0 + z1) / 2), (.07, .12, z1 - z0), 'metal', STEEL * .9)
for z in (z0, z1): K.box('near', ((x0 + x1) / 2, -.03, z), (x1 - x0, .14, .07), 'metal', STEEL * .9)
K.quad('glass', [(-.1, -.03, z0), (x0, -.03, z0), (x0, -.03, z1), (-.1, -.03, z1)], 'glass', (1, 1, 1)); K.box('near', (-.17, .05, 1.35), (.03, .04, .24), 'metal', h_('#3a3836'))
for i in range(7): x = x1 - .06 - i * .055; K.quad('near', [(x, -.16 - .05 * (i % 2), z0 + .05), (x - .055, -.16 - .05 * ((i + 1) % 2), z0 + .05), (x - .055, -.16 - .05 * ((i + 1) % 2), z1 - .04), (x, -.16 - .05 * (i % 2), z1 - .04)], 'canvas', h_('#c9874e'), 1, (1, 3))
for i in range(6): x = x0 + .36 - i * .055; K.quad('near', [(x, -.16 - .05 * (i % 2), z0 + .05), (x - .055, -.16 - .05 * ((i + 1) % 2), z0 + .05), (x - .055, -.16 - .05 * ((i + 1) % 2), z1 - .04), (x, -.16 - .05 * (i % 2), z1 - .04)], 'canvas', h_('#c9874e'), 1, (1, 3))
# kitchen door: she has left it on the latch. glass above, a panel below, a mat, the porch light and its moths
x0, x1, z0, z1 = KD; DR = h_('#e4e8e0'); cx = (x0 + x1) / 2
for x in (x0 - .05, x1 + .05): K.box('near', (x, .015, (z0 + z1) / 2), (.11, .08, z1 - z0 + .1), 'plaster', TRIM)
K.box('near', (cx, .02, z1 + .06), (x1 - x0 + .22, .10, .13), 'plaster', TRIM)
K.box('near', (cx, -.05, .82), (x1 - x0, .05, 1.04), 'plaster', DR); K.box('near', (cx, -.05, 2.33), (x1 - x0, .05, .17), 'plaster', DR); [K.box('near', (x, -.05, 1.80), (.13, .05, .92), 'plaster', DR) for x in (x0 + .065, x1 - .065)]
K.box('near', (cx, -.018, .78), (.58, .02, .62), 'plaster', DR * .93)
[K.box('near', (cx + q, -.05, 1.80), (.022, .03, .92), 'plaster', DR) for q in (-.11, .11)]; [K.box('near', (cx, -.05, q), (.7, .03, .022), 'plaster', DR) for q in (1.65, 1.95)]
K.quad('glass', [(x1 - .13, -.05, 1.34), (x0 + .13, -.05, 1.34), (x0 + .13, -.05, 2.26), (x1 - .13, -.05, 2.26)], 'glass', (1, 1, 1)); K.add('near', ball((x0 + .07, .02, 1.22), .032, h_('#d9b25a')), 'metal')
K.quad('near', [(x1 - .14, -.09, 1.95), (x0 + .14, -.09, 1.95), (x0 + .14, -.09, 2.27), (x1 - .14, -.09, 2.27)], 'plaid', h_('#e0705a'), 3, (6, 1))
K.box('near', (cx, .32, .19), (1.5, .62, .16), 'concrete', CONC); K.box('near', (cx, .38, .283), (.8, .42, .022), 'shag', h_('#7b8a4a'), sc=2)
pl = A([3.78, .13, 2.18]); K.box('near', pl + [0, -.09, .05], (.12, .04, .22), 'metal', h_('#4a4038')); K.tube('near', [pl + [0, -.08, .12], pl + [0, .02, .20], pl + [0, .05, .14]], .012, 'metal', h_('#4a4038')); K.add('near', turned(pl + [0, .05, .13], (0, 0, -1), [(-.03, 0), (0, .075), (.02, .08), (.02, .05)], 10, [h_('#4a4038')] * 4), 'metal'); K.add('glow', ball(pl + [0, .05, .02], (.058, .058, .085), WARM2 * 3.4), 'glow')
K.lamp(pl + [0, .22, -.02], 48, WARM, .07)
# ------------------------------------------------------------------ rooms you can see into
def room(x0, x1, y0, z0, z1, wallm, wallc, floorm, floorc, y1=-.13, sc=1., back=None, inner=()):
    K.wall('near', (x1, y0, 0), (-1, 0, 0), x1 - x0, z0, z1, [], *(back or (wallm, wallc)), sc); K.wall('near', (x0, y0, 0), (0, 1, 0), y1 - y0, z0, z1, [], wallm, wallc, sc); K.wall('near', (x1, y1, 0), (0, -1, 0), y1 - y0, z0, z1, [], wallm, wallc, sc)
    K.wall('near', (x0, y1, 0), (1, 0, 0), x1 - x0, z0, z1, [(w[0] - x0, w[1] - x0, w[2], w[3]) for w in inner], wallm, wallc, sc)
    K.quad('near', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], floorm, floorc, 1); K.quad('near', [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], 'plaster', TRIM * .9)
room(-6.3, 1.75, -5.0, .30, 2.70, 'plaster', h_('#d8b98a'), 'shag', h_('#b8683a'), back=('panel', h_('#a5703f')), inner=(SL, LW))
room(1.9, 6.35, -4.2, .30, 2.70, 'wallpaper', h_('#f2cf7a'), 'slabs', h_('#e8dcc0'), inner=(KD, KW), sc=1.6)
room(-5.9, -1.9, -3.6, 3.0, 5.35, 'plaster', h_('#c79ac0'), 'shag', h_('#6f8fb8'), inner=(JW,)); room(-.8, .6, -1.5, 3.0, 5.35, 'plaster', h_('#9cc8bc'), 'slabs', TRIM, inner=(BW,)); room(2.2, 5.6, -2.5, 3.0, 5.35, 'plaster', h_('#7d86a0'), 'shag', h_('#8a8078'), inner=(PW,))
# living room: Dad, the couch with its back to us, and the ball game
SOF = h_('#b08040'); K.box('near', (-.35, -2.25, .705), (2.1, .24, .79), 'plaid', SOF, sc=2.2); K.box('near', (-.35, -2.64, .50), (2.1, .68, .36), 'plaid', SOF, sc=2.2); [K.box('near', (-.35 + s * 1.1, -2.5625, .58), (.22, .835, .54), 'plaid', SOF * .9, sc=2.2) for s in (1, -1)]
tv = A([-.35, -4.55, .30]); K.box('near', tv + [0, 0, .42], (1.25, .55, .84), 'wood', h_('#7a4a2a')); K.box('near', tv + [-.12, .285, .46], (.86, .03, .66), 'plaster', h_('#2a2624')); K.quad('tv', [tv + [.26, .305, .19], tv + [-.50, .305, .19], tv + [-.50, .305, .73], tv + [.26, .305, .73]], 'tv', (1, 1, 1))
for z in (.62, .50): K.add('near', turned(tv + [.46, .28, z], (0, 1, 0), [(0, .045), (.03, .04), (.03, 0)], 10, [STEEL] * 3), 'metal')
for s in (1, -1): K.tube('near', [tv + [0, -.05, .86], tv + [s * .32, -.05, 1.45]], .006, 'metal', STEEL, 5)
K.box('near', tv + [.35, 0, .87], (.42, .28, .08), 'plaster', h_('#34302e')); K.lamp(tv + [-.12, .55, .5], 45, A([.42, .62, 1.]), .3)
fl = A([-2.15, -4.3, .3]); K.tube('near', [fl, fl + [0, 0, 1.5]], .016, 'metal', h_('#b8923f')); K.add('near', turned(fl, (0, 0, 1), [(0, .16), (.03, .15), (.04, .0)], 14, [h_('#b8923f')] * 3), 'metal'); K.add('glow', turned(fl + [0, 0, 1.38], (0, 0, 1), [(0, .24), (.32, .15)], 16, [A([1, .62, .28]) * 2.6, A([1, .52, .2]) * 1.6]), 'glow'); K.lamp(fl + [0, .1, 1.42], 95, WARM, .12)
for x, z, w, hh, cc in ((-1.6, 1.95, .5, .4, '#7f9a8a'), (.75, 1.9, .34, .44, '#a87858'), (1.25, 1.75, .26, .34, '#c9b48a'), (.98, 2.32, .3, .22, '#6f7fa0'), (-3.4, 1.85, .9, .6, '#c07850')): K.box('near', (x, -4.96, z), (w, .04, hh), 'wood', h_('#5d3b22')); K.box('near', (x, -4.93, z), (w - .07, .02, hh - .07), 'plaster', h_(cc))
K.box('near', (-4.6, -4.7, 1.1), (1.3, .4, 1.6), 'wood', h_('#7a4a2a')); [K.box('near', (-5.15 + .09 * i, -4.45, 1.25 + .5 * (i % 2)), (.06, .16, .24 + .05 * (i % 3)), 'canvas', h_(c)) for i, c in enumerate(('#a8402f', '#3a5a7a', '#d9b45a', '#4a6a4a', '#8a5a7a', '#c97a3a', '#e0d8c0', '#5a3a2a', '#a8402f', '#3a5a7a', '#d9b45a'))]
dad = Clay(); SK, HR, SH_ = h_('#c98f6c'), h_('#4a3426'), h_('#7c9a86'); dc = A([-.72, -2.55, 1.22]); dad.add(ell(dc + [0, 0, -.42], (.25, .15, .26)), SH_); dad.add(cap(dc + [-.2, 0, -.27], dc + [.2, 0, -.27], .085), SH_, .05); dad.add(cap(dc + [0, 0, -.2], dc + [0, 0, -.05], .058), SK, .02); dad.add(cap(dc + [.2, 0, -.28], dc + [.42, .20, -.32], .065, .05), SH_, .04); dad.add(cap(dc + [.42, .20, -.32], dc + [.55, .12, -.30], .042, .035), SK, .02)
# (his body is not built any more: a real person sits there now, game/src/dad.js. his head stays, because the game asks where it was)
hd = Clay(); hd.add(ell((0, -.005, .07), (.085, .105, .12)), SK); hd.add(ell((0, .025, .10), (.092, .098, .108)), HR, .008); hd.cut(ell((0, -.13, .04), (.09, .1, .1)), .01, SK); hd.cut(ell((0, .05, .20), (.045, .05, .03)), .01, SK * .95); [hd.add(ell((s * .09, .0, .06), (.014, .024, .034)), SK, .008) for s in (1, -1)]; hd.add(ell((0, -.11, .05), (.016, .025, .02)), SK, .01)
v, f, c = hd.mesh((-.15, -.18, -.08), (.15, .16, .24), .011, 900); K.g['dadhead'] = [(v, np.c_[f, f[:, 2]], np.concatenate([uv_box(v, f, 4)] * 2, 1)[:, [0, 1, 2, 2]], c, 'plaster', True)]; DADH = dc
# kitchen
K.box('near', (3.9, -3.95, .75), (3.6, .5, .9), 'wood', h_('#b5824a')); K.box('near', (3.9, -3.93, 1.23), (3.6, .56, .05), 'plaster', h_('#e8d9b0')); K.box('near', (3.9, -4.02, 2.2), (3.6, .34, .72), 'wood', h_('#b5824a')); [K.box('near', (2.35 + i * .62, -3.84, 2.2), (.5, .03, .6), 'wood', h_('#c08c52')) for i in range(6)]
K.box('near', (5.98, -3.2, 1.2), (.72, .8, 1.75), 'plaster', h_('#d8c27a')); K.tube('near', [(4.6, -2.2, 2.7), (4.6, -2.2, 2.2)], .008, 'metal', h_('#4a4038'), 5); K.add('glow', turned((4.6, -2.2, 2.22), (0, 0, -1), [(0, .05), (.05, .14), (.16, .22)], 14, [A([1, .5, .2]) * 1.4, A([1, .62, .3]) * 2.2, A([1, .7, .38]) * 3.2]), 'glow'); K.lamp((4.6, -2.0, 1.95), 85, A([1, .74, .44]), .1)
K.box('near', (4.6, -2.2, 1.02), (1.2, .8, .04), 'wood', h_('#c08c52')); [K.quad('near', [(x + .45 * s, -.10, 1.75), (x, -.10, 1.75), (x, -.10, 2.22), (x + .45 * s, -.10, 2.22)][::s], 'plaid', h_('#e0705a'), 3, (4, 1)) for x, s in ((4.17, 1), (5.58, -1))]; K.add('near', turned((5.2, -.02, 1.28), (0, 0, 1), [(0, .05), (.11, .065), (.11, .0)], 10, [h_('#c0623f')] * 3), 'clay' if 0 else 'plaster')
# her room: fairy lights, posters, the ceiling she has looked at all spring
for i in range(15): t = i / 14; p = A([-4.72 + 1.34 * t, -.17, 4.86 - .10 * math.sin(math.pi * ((t * 3) % 1))]); K.add('glow', ball(p, .017, A([(1, .35, .3), (1, .75, .3), (.4, .9, .6), (.45, .6, 1), (1, .45, .8)][i % 5]) * 3.4, 6, 4), 'glow')
for x, z, w, hh, a, b in ((-4.75, 4.45, .62, .84, '#2b2a4a', '#e0567a'), (-3.95, 4.55, .5, .7, '#f0c24a', '#3a3a3a'), (-3.2, 4.4, .66, .9, '#3a8a94', '#f3e6cf'), (-2.4, 4.6, .4, .56, '#e9e2d0', '#b8402f')): K.box('near', (x, -3.57, z), (w, .02, hh), 'plaster', h_(a)); K.box('near', (x + .02, -3.555, z + .08), (w * .55, .02, hh * .42), 'plaster', h_(b), rotm(0, .1, 0)); K.box('near', (x, -3.555, z - hh * .33), (w * .7, .02, hh * .07), 'plaster', h_(b))
K.lamp((-3.6, -1.6, 4.3), 34, A([1, .52, .42]), .15); K.lamp((-.1, -.7, 5.0), 5, A([.8, .9, .8]), .1); K.quad('near', [(.2, -.12, 3.95), (-.5, -.12, 3.95), (-.5, -.12, 4.85), (.2, -.12, 4.85)], 'canvas', h_('#dfe8e0'))
cu = lambda x0_, x1_, z0_, z1_, col, y=-.14: K.add('near', sheet(lambda u, v: (x1_ + (x0_ - x1_) * u, y + .018 * math.sin(u * 26), z0_ + (z1_ - z0_) * v), 18, 3, col, (2, 2)), 'canvas')
cu(-5.32, -4.92, 1.0, 2.25, h_('#c9874e')); cu(-4.08, -3.68, 1.0, 2.25, h_('#c9874e')); cu(2.68, 3.35, 3.65, 4.95, h_('#8a90a8')); cu(3.6, 4.32, 3.65, 4.95, h_('#8a90a8')); cu(-4.82, -4.55, 3.65, 4.95, h_('#e8a0b8')); cu(-3.52, -3.28, 3.65, 4.95, h_('#e8a0b8'))
# ------------------------------------------------------------------ porches, front and back
for F_, x0_, x1_, dp, zf, posts, open_ in ((Face(K, 'near', (0, 0), 0), -2.78, 4.5, 3.12, .105, (-2.62, -.45, 1.75, 4.34), (2,)), (FF, -6.4, 6.4, 2.2, .42, (-6.2, -3.6, -.55, 1.7, 3.95, 6.2), (1,))):
    back = F_ is not FF; ye = dp - .16; zc = 2.66 if back else 2.98; shed(F_, x0_ - .15, x1_ + .15, dp + .32, zc + .74, zc + .30); F_.box(((x0_ + x1_) / 2, ye, zc + .10), (x1_ - x0_ - .1, .18, .26), 'plaster', WHITE_); F_.brackets(x0_ + .12, x1_ - .12, ye + .08, zc + .19, .62, .62)
    if back: F_.box(((x0_ + x1_) / 2, dp / 2 + .02, .055), (x1_ - x0_, dp - .02, .10), 'boards2', DECK, sc=.8)
    else:
        F_.box(((x0_ + x1_) / 2, dp / 2, zf - .05), (x1_ - x0_, dp, .10), 'boards2', DECK, sc=.8); F_.box(((x0_ + x1_) / 2, dp - .05, (zf - .1) / 2), (x1_ - x0_, .05, zf - .1), 'plaster', WHITE_ * .85); [F_.box((-2.08, dp + .15 + .30 * (2 - i), zf - .14 * (3 - i) + .02), (2.3, .32, .08), 'boards2', DECK * 1.05) for i in range(3)]
    for x in posts: F_.column(x, ye, zf, zc)
    for i, (a_, b_) in enumerate(zip(posts, posts[1:])):
        if i not in open_: F_.rail(a_ + .13, b_ - .13, ye, zf)
    F_.rail(.12, ye - .13, posts[0], zf, along='y')
    if not back: F_.rail(.12, ye - .13, posts[-1], zf, along='y'); F_.tube([(posts[0], .06, zf), (posts[0], .06, zc)], .06, 'plaster', WHITE_, 8)
    for x in ((-1.55, .65, 3.05) if back else (-4.9, -2.1, 2.8)): F_.globe(x, 1.95 if back else 1.2, zc - .42, 24 if back else 30, hang=.36 if back else .40)
K.globe_y = None
for sg in (0,): Face(K, 'near', (0, 0), 0).brackets(-6.3, 6.3, .05, H2 - .10, .80, 1.05); Face(K, 'street', (0, -8.5), 180).brackets(-6.3, 6.3, .05, H2 - .10, .80, 1.05)
# ------------------------------------------------------------------ patio
def chair(c, r, w1, w2):
    R = rotm(0, 0, r); q = lambda x, y, z: A(c) + R @ A([x, y, z]); AL = STEEL * 1.05
    for s in (1, -1): K.tube('near', [q(s * .27, -.30, .02), q(s * .27, -.26, .40), q(s * .27, .18, .36), q(s * .27, .36, .92)], .013, 'metal', AL, 6); K.tube('near', [q(s * .27, .34, .02), q(s * .27, -.20, .60), q(s * .27, .26, .60)], .013, 'metal', AL, 6); K.box('near', q(s * .27, .02, .62), (.05, .42, .025), 'plaster', TRIM, R)
    K.tube('near', [q(-.27, -.30, .02), q(.27, -.30, .02)], .013, 'metal', AL, 6); K.tube('near', [q(-.27, .36, .92), q(.27, .36, .92)], .013, 'metal', AL, 6); K.tube('near', [q(-.27, .34, .02), q(.27, .34, .02)], .013, 'metal', AL, 6)
    for i in range(5):
        x = -.21 + .105 * i; cc = w1 if i % 2 else w2; pr = [(-.26, .395), (-.04, .355), (.18, .365), (.27, .64), (.355, .91)]; K.add('double', sheet(lambda u, v: q(x + (u - .5) * .085, *[np.interp(v * 4, range(5), [p[k] for p in pr]) for k in (0, 1)]), 2, 9, cc, (.6, 6)), 'webbing', False)
    for i in range(4): y = -.18 + .11 * i; K.add('double', sheet(lambda u, v: q((u - .5) * .52, y + (v - .5) * .08, .372 + .006 * math.sin(u * 15)), 7, 2, w2 if i % 2 else w1, (4, .6)), 'webbing', False)
    for i in range(4): z = .50 + .12 * i; K.add('double', sheet(lambda u, v: q((u - .5) * .52, .222 + (z - .5) * .34 + (v - .5) * .02, z + (v - .5) * .08), 7, 2, w2 if i % 2 else w1, (4, .6)), 'webbing', False)
chair((-1.55, 2.3, .105), 2.75, h_('#e8892f'), h_('#f3e6cf')); chair((-.22, 2.50, .105), 3.4, h_('#3a8a6a'), h_('#f3e6cf'))
tb = A([-.92, 2.75, .105]); K.box('near', tb + [0, 0, .40], (.42, .42, .03), 'plaster', TRIM); [K.box('near', tb + [a * .17, b * .17, .2], (.03, .03, .4), 'plaster', TRIM) for a in (1, -1) for b in (1, -1)]
[K.add('near', turned(tb + p + [0, 0, .415], (0, 0, 1), [(0, .031), (.01, .033), (.11, .033), (.122, .027), (.12, 0)], 12, [STEEL, h_(c), h_(c), STEEL, STEEL * .8]), 'metal') for p, c in ((A([.08, .1, 0]), '#c23a2e'), (A([-.02, .13, 0]), '#c23a2e'))]; K.box('near', tb + [-.05, -.07, .425], (.20, .27, .012), 'plaster', h_('#d8d2c4'), rotm(0, 0, .3))
g = A([5.55, 1.75, 0]); kb = h_('#2e2c30'); K.add('near', turned(g + [0, 0, .62], (0, 0, 1), [(0, .02), (.03, .15), (.12, .26), (.22, .285), (.225, .30), (.24, .29), (.36, .22), (.43, .10), (.45, .02)], 18, [kb] * 3 + [kb * 1.6] * 2 + [kb] * 4), 'metal'); [K.tube('near', [g + [.18 * math.cos(q), .18 * math.sin(q), .7], g + [.33 * math.cos(q), .33 * math.sin(q), .02]], .014, 'metal', STEEL, 6) for q in (.4, 2.5, 4.6)]; K.tube('near', [g + [-.05, 0, 1.07], g + [-.05, 0, 1.12], g + [.05, 0, 1.12], g + [.05, 0, 1.07]], .012, 'wood', h_('#8a5a34'), 6)
K.box('near', (-2.20, .62, .30), (.62, .36, .36), 'plaster', h_('#c23a2e')); K.box('near', (-2.20, .62, .52), (.64, .38, .10), 'plaster', TRIM)     # cooler
for i, (x, y) in enumerate(((4.05, .62), (4.18, .75))): K.box('near', (x, y, .115), (.09, .25, .02), 'plaster', h_('#e58aa8'), rotm(0, 0, .3 + .8 * i))
for x, y, r, c in ((-2.36, 2.70, .17, '#b8623f'), (4.26, 2.54, .2, '#b8623f'), (3.97, 2.90, .13, '#a8583a')): K.add('near', turned((x, y, .10), (0, 0, 1), [(0, r * .7), (.0, r * .72), (r * 1.25, r), (r * 1.5, r * 1.08), (r * 1.5, r * .9), (r * 1.35, .0)], 14, [h_(c)] * 5 + [h_('#4a3626')]), 'plaster')
zp = A([-3.0, 3.35, 0]); K.tube('near', [zp, zp + [0, 0, 2.25], zp + [.12, 0, 2.42], zp + [.36, 0, 2.38], zp + [.38, 0, 2.28]], .014, 'metal', h_('#3a3836'), 6); zb = zp + [.38, 0, 1.98]     # bug zapper
K.add('near', turned(zb + [0, 0, .28], (0, 0, -1), [(-.05, .0), (0, .10), (.03, .105), (.03, 0)], 10, [kb] * 4), 'metal'); K.add('near', turned(zb, (0, 0, -1), [(0, 0), (0, .10), (.03, .10), (.05, 0)], 10, [kb] * 4), 'metal'); [K.tube('near', [zb + [.09 * math.cos(q), .09 * math.sin(q), 0], zb + [.09 * math.cos(q), .09 * math.sin(q), .26]], .004, 'metal', kb, 4) for q in np.arange(10) * TAU / 10]; [K.tube('glow', [zb + [x, 0, .01], zb + [x, 0, .25]], .016, 'glow', A([.62, .42, 1.]) * 3.6, 6) for x in (-.03, .03)]; K.lamp(zb + [0, 0, .12], 20, A([.45, .25, 1.]), .12)
# hose: from the tap along the wall and out over the grass
K.add('near', turned((5.95, .06, .55), (0, 1, 0), [(0, .03), (.05, .03), (.05, 0)], 8, [h_('#b8923f')] * 3), 'metal'); th = np.linspace(0, 1, 60); hp = [(5.95 - .05 * math.sin(a), .16 + .02 * i / 10, .55) for i, a in enumerate((0,))] + [(5.97, .22, .3), (5.9, .5, .03)] + [(5.7 - 3.1 * t + .5 * math.sin(t * 9), 3.4 + 3.5 * t + .45 * math.cos(t * 7), .02 + gh(5.7 - 3.1 * t, 3.4 + 3.5 * t)) for t in th]
from scipy.interpolate import CubicSpline; hp = A(hp, float); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hp, axis=0), axis=1))]; K.tube('near', CubicSpline(s_, hp)(np.linspace(0, s_[-1], 110)), .013, 'plaster', h_('#3f8a4a'), 5)
# ------------------------------------------------------------------ yard things
def fence(p, q, hgt=1.78, gapat=(), lean=.012, front=1):
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; n = A([d[1], -d[0], 0]) * front; n_ = int(L / .152); ang = math.atan2(d[1], d[0])
    for i in range(n_):
        if i in gapat: continue
        c = p + d * (i + .5) * L / n_ + n * .02; z = gh(c[0], c[1]) if c[1] > 3 else 0; hh = hgt + rng.normal(0, .010); w = .142; R = rotm(0, rng.normal(0, lean), 0); R = rotm(0, 0, ang) @ R; tone = FEN * rng.uniform(.78, 1.12) * (1 + rng.normal(0, .02, 3)); u0 = rng.uniform(0, 1, 2)
        pr = A([(-w / 2, .03), (w / 2, .03), (w / 2, hh - .045), (w / 2 - .035, hh), (-w / 2 + .035, hh), (-w / 2, hh - .045)]); pr[:, 0] += 0
        for sd in (1, -1):
            y = -sd * .009; v = np.c_[pr[:, 0], np.full(6, y), pr[:, 1]] @ R.T + c + [0, 0, z]; idx = [(0, 1, 2, 5), (5, 2, 3, 4)]; idx = idx if sd > 0 else [f[::-1] for f in idx]; col = np.tile(tone, (6, 1)); col[:2] *= .62; col[2:] *= 1.06; K.add('near', (v, A(idx), A([[pr[k] * .9 + u0 for k in f] for f in idx]), col), 'wood', False)
        for (a, b) in ((1, 2), (5, 0), (2, 3), (3, 4), (4, 5)): v = A([(pr[a][0], -.009, pr[a][1]), (pr[a][0], .009, pr[a][1]), (pr[b][0], .009, pr[b][1]), (pr[b][0], -.009, pr[b][1])]) @ R.T + c + [0, 0, z]; K.add('near', (v, A([[0, 1, 2, 3]]), A([[(0, 0), (.02, 0), (.02, 1), (0, 1)]]) + u0, tone * .9), 'wood', False)
    for z in (.42, 1.38):
        m = (p + q) / 2 - n * .012; K.box('near', m + [0, 0, z * hgt / 1.78], (L, .04, .09), 'wood', FEN * .8, rotm(0, 0, ang))
    for t in np.arange(0, L + .1, 2.44): c = p + d * min(t, L) - n * .06; K.box('near', c + [0, 0, hgt / 2 + .02], (.095, .095, hgt + .06), 'wood', FEN * .75, rotm(0, 0, ang))
W_, E_, N_ = -11.6, 11.2, 17.2
fence((W_, N_, 0), (E_, N_, 0), front=1, gapat=(61,)); fence((W_, -2.6, 0), (W_, N_, 0), front=1); fence((E_, N_, 0), (E_, -1.0, 0), front=1); fence((E_, -1., 0), (6.55, -1., 0), front=1)
GX = (-9.35, -8.15); fence((-6.55, -2.6, 0), (GX[1], -2.6, 0)); fence((GX[0], -2.6, 0), (W_, -2.6, 0))
for x in (GX[0] - .06, GX[1] + .06): K.box('near', (x, -2.6, .95), (.13, .13, 1.98), 'wood', FEN * .8); K.box('near', (x, -2.6, 1.96), (.17, .17, .05), 'wood', FEN)
# the gate is a separate thing, so that it can open. its hinge is at the west post
gp = []; keep = K.g.pop('near'); 
for i in range(9): x = .07 + i * .128; hh = 1.28 + .10 * math.cos((i - 4) / 4 * 1.4); K.box('near', (x, 0, hh / 2 + .06), (.085, .02, hh), 'wood', TRIM * .86, jitter=.06)
for z in (.35, 1.05): K.box('near', (.6, -.03, z), (1.16, .035, .09), 'wood', TRIM * .8)
K.box('near', (.6, -.03, .70), (.09, .03, 1.28), 'wood', TRIM * .8, rotm(0, 1.02, 0)); K.box('near', (1.12, .03, 1.02), (.10, .03, .05), 'metal', kb * 1.5); K.g['gate'] = K.g.pop('near'); K.g['near'] = keep
# swing set: candy stripes, a slide, dirt worn bare by nine summers
sx, sy, top = -3.7, 9.6, 2.32; RD, WH, TL = h_('#c9402f'), h_('#efe6d2'), h_('#2f8f8f')
def striped(p, q, r=.028, n=9):
    p, q = A(p, float), A(q, float)
    for i in range(n): K.tube('near', [p + (q - p) * i / n, p + (q - p) * (i + 1) / n], r, 'metal', RD if i % 2 else WH, 9, capA=False, capB=False)
for x in (sx - 2.0, sx + 1.7):
    for s in (1, -1): striped((x, sy, top), (x + (.12 if x > sx else -.12), sy + s * 1.02, -.04))
    K.tube('near', [(x, sy - .50, 1.14), (x, sy + .50, 1.14)], .02, 'metal', TL, 8)
K.tube('near', [(sx - 2.06, sy, top), (sx + 1.76, sy, top)], .034, 'metal', TL, 10)
SW = {'swingA': (sx - 1.15, .0), 'swingB': (sx + .25, .02)}
for n, (x, _) in SW.items():
    keep = K.g.pop('near'); L = top - .47
    for s in (1, -1):
        for i in range(40): z0_, z1_ = -.06 - i * L / 41, -.06 - (i + 1.15) * L / 41; a = .008 if i % 2 else 0; b = .008 - a; w = lambda q, z: (s * .23 + a * q, b * q, z); K.tube('near', [w(1, z0_), w(1, z1_), w(-1, z1_), w(-1, z0_), w(1, z0_)], .0028, 'metal', STEEL * .9, 3, capA=False, capB=False)
    sd = lambda u, v: A([(u - .5) * .48, (v - .5) * .17, -L - .055 * math.sin(math.pi * u) + .0]); K.add('near', sheet(sd, 11, 3, h_('#2f6fa8'), (1, .4)), 'plaster'); K.add('near', flip(sheet(lambda u, v: sd(u, v) - [0, 0, .018], 11, 3, h_('#245a8a'), (1, .4))), 'plaster'); K.tube('near', [sd(t, 0) - [0, 0, .009] for t in np.linspace(0, 1, 11)], .010, 'plaster', h_('#2f6fa8'), 6); K.tube('near', [sd(t, 1) - [0, 0, .009] for t in np.linspace(0, 1, 11)], .010, 'plaster', h_('#2f6fa8'), 6); K.g[n] = K.g.pop('near'); K.g['near'] = keep
sl = A([sx + 2.35, sy, 0])                                        # slide
for s in (1, -1): K.tube('near', [sl + [s * .20, .95, 0], sl + [s * .20, .52, 1.42], sl + [s * .20, .40, 1.72], sl + [s * .20, .15, 1.62], sl + [s * .20, 0, 1.36]], .018, 'metal', TL, 7); 
for i in range(5): K.box('near', sl + [0, .90 - .085 * i, .26 + .27 * i], (.40, .10, .03), 'metal', WH)
prof = [(.42, 1.40), (.12, 1.36), (-.3, 1.10), (-.9, .66), (-1.4, .34), (-1.75, .24), (-1.95, .24)]; sp = lambda v: [np.interp(v * 6, range(7), [p[k] for p in prof]) for k in (0, 1)]; K.add('double', sheet(lambda u, v: sl + [(u - .5) * .42, sp(v)[0], sp(v)[1] + .07 * (2 * abs(u - .5)) ** 6], 9, 19, h_('#d9b23f'), (1, 4)), 'metal')
for s in (1, -1): K.tube('near', [sl + [s * .21, *(A(sp(v)) + [0, .07])] for v in np.linspace(0, 1, 15)], .014, 'metal', RD, 6)
[K.tube('near', [sl + [s * .2, -1.5, .30], sl + [s * .2, -1.5, -.02]], .016, 'metal', TL, 6) for s in (1, -1)]
# paddling pool, with the day's grass cuttings in it
pc = A([2.3, 7.6, 0]); PB = h_('#4aa8cf'); K.add('near', turned(pc + [0, 0, .01], (0, 0, 1), [(0, .80), (.05, .84), (.13, .85), (.20, .84), (.245, .88), (.255, .84), (.22, .79), (.05, .76), (.045, 0)], 40, [PB, PB * .9, h_('#f0c84a'), PB, WH, WH, PB, PB * .9, PB * .9]), 'plaster'); K.add('water', turned(pc + [0, 0, .17], (0, 0, 1), [(0, .79), (.0, .0)], 40, [(1, 1, 1)] * 2), 'water')
for i in range(12): q = i * TAU / 12; K.add('near', ball(pc + [.845 * math.cos(q), .845 * math.sin(q), .13], (.05, .05, .035), [h_('#f08a4a'), WH, h_('#e8607a')][i % 3], 7, 5), 'plaster')
dk = Clay(); dk.add(ell((0, 0, .03), (.045, .06, .035)), h_('#f2c21f')); dk.add(ell((0, -.045, .085), .028), h_('#f2c21f'), .02); dk.add(ell((0, -.078, .082), (.014, .016, .007)), h_('#e8702a'), .004); v, f, c = dk.mesh((-.08, -.12, -.03), (.08, .1, .14), .009, 500); K.g['duck'] = [(v, np.c_[f, f[:, 2]], np.concatenate([uv_box(v, f, 4)] * 2, 1)[:, [0, 1, 2, 2]], c, 'plaster', True)]
# washing line
for y in (2.7, 8.7): K.tube('near', [(9.2, y, 0), (9.2, y, 2.02)], .032, 'metal', TRIM * .85, 8); K.tube('near', [(8.55, y, 1.98), (9.85, y, 1.98)], .026, 'metal', TRIM * .85, 8)
for x in (8.7, 9.7): K.tube('near', [(x, 2.7 + 6 * t, 1.98 - .10 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)], .005, 'metal', TRIM, 4)
def hang(x, y0, y1, l, col, cut=None, mat='canvas'):
    f = lambda u, v: (x + .05 * math.sin(u * 14 + x) * v + .02 * math.sin(u * 31), y0 + (y1 - y0) * u, 1.90 - .10 * math.sin(math.pi * ((y0 + (y1 - y0) * u) - 2.7) / 6) + .09 - v * l); K.add('cloth', sheet(f, 21, 11, col, (2.2 * (y1 - y0), 2.2 * l)), mat)
    for u in (.02, .5, .98): K.box('near', A(f(u, 0)) + [0, 0, .01], (.018, .012, .07), 'wood', h_('#c9a46a'))
hang(8.7, 3.1, 4.7, 1.35, lambda u, v: h_('#8fb8d8') if int(u * 10) % 2 else WH); hang(8.7, 5.2, 6.0, .95, lambda u, v: h_('#e8892f') if .2 < v < .3 or .7 < v < .8 else h_('#f0d9a0'), mat='knit'); hang(9.7, 3.4, 5.2, 1.40, lambda u, v: mix(h_('#f0b8b0'), h_('#e07a86'), .5 + .5 * math.sin(u * 40) * math.sin(v * 34))); hang(9.7, 6.0, 6.9, .8, h_('#7a8aa8')); [hang(8.7, 6.5 + i * .26, 6.62 + i * .26, .34, h_(c), mat='knit') for i, c in enumerate(('#efe6d2', '#efe6d2', '#c23a2e'))]
# two flamingos and a gnome who has seen things
for x, y, r, dn in ((-10.2, 12.6, .6, 0), (-9.6, 13.3, -.4, 1)):
    fc = Clay(); PK = h_('#f07a92'); fc.add(ell((0, 0, .62), (.09, .19, .11), rotm(.15)), PK); nk = [(0, -.15, .66), (0, -.25, .76), (0, -.22, .92), (0, -.25, 1.03), (0, -.31, 1.03)] if not dn else [(0, -.15, .66), (0, -.27, .70), (0, -.33, .55), (0, -.34, .36), (0, -.38, .30)]; fc.add(path(nk, [.04, .028, .022, .03, .026]), PK, .02); e = A(nk[-1]); fc.add(cap(e, e + [0, -.05, -.05], .018, .006), kb, .004); fc.add(cap((0, .15, .64), (0, .26, .60), .05, .015), PK, .03); R = rotm(0, 0, r); v, f, c = fc.mesh((-.14, -.48, .2), (.14, .32, 1.12), .016, 900); z = gh(x, y); K.add('near', (v @ R.T + [x, y, z], f, uv_box(v, f, 3), c), 'plaster'); [K.tube('near', [A([x, y, z]) + R @ A([s * .03, .02, .55]), A([x, y, z]) + R @ A([s * .03, .02, -.03])], .006, 'metal', STEEL, 5) for s in (1, -1)]
gn = Clay(); gx = A([-5.95, .55, 0]); gn.add(ell((0, 0, .16), (.10, .09, .15)), h_('#3f6fa8')); gn.add(ell((0, -.01, .32), (.07, .07, .07)), h_('#d99a78'), .02); gn.add(cap((0, .0, .36), (.01, .03, .58), .075, .008), h_('#c23a2e'), .006); gn.add(ell((0, -.065, .25), (.065, .04, .085)), WH, .01); gn.add(ell((0, -.085, .325), .016), h_('#d9806a'), .004); [gn.add(ell((s * .05, -.05, .03), (.04, .07, .03)), h_('#5a3a22'), .006) for s in (1, -1)]; v, f, c = gn.mesh((-.16, -.18, -.02), (.16, .16, .62), .014, 1100); R = rotm(0, 0, math.pi - .4); K.add('near', (v @ R.T + gx, f, uv_box(v, f, 3), c), 'plaster')
def ballon(p, r, cols, mat='plaster'): K.add('near', ball(p, r, lambda q: cols[int((math.atan2(q[2], q[0]) + math.pi) / TAU * len(cols)) % len(cols)], 18, 12), mat)
ballon(A([.6, 11.2, .12 + gh(.6, 11.2)]), .13, [h_('#d9702f')] * 2, 'canvas'); ballon(A([-7.6, 5.2, .15 + gh(-7.6, 5.2)]), .16, [h_('#c23a2e'), WH, h_('#3f6fa8'), h_('#f2c21f'), WH, h_('#3a8a6a')])
bt = A([-1.6, 5.4, .05]); K.add('near', turned(bt, (.95, .3, .02), [(0, .02), (.02, .022), (.2, .016), (.35, .02), (.6, .034), (.78, .034), (.8, 0)], 10, [h_('#f2c21f')] * 7), 'plaster')
# her bike, leaning against the house by the gate
def bike(o, r, lean):
    R = rotm(0, 0, r) @ rotm(0, lean, 0) if 0 else rotm(0, 0, r) @ np.array(Euler((lean, 0, 0)).to_matrix()); q = lambda x, z, y=0.: A(o) + R @ A([x, y, z]); FR = h_('#2f9fa8'); T_ = lambda P, rr, c, m='metal', s=8: K.tube('near', [q(*p) for p in P], rr, m, c, s)
    for x in (-.50, .52):
        T_([(x + .315 * math.cos(a), .335 + .315 * math.sin(a)) for a in np.linspace(0, TAU, 33)], .021, kb, 'plaster', 7); T_([(x + .285 * math.cos(a), .335 + .285 * math.sin(a)) for a in np.linspace(0, TAU, 29)], .010, STEEL, 'metal', 5); [T_([(x, .335), (x + .285 * math.cos(a), .335 + .285 * math.sin(a))], .0016, STEEL, 'metal', 3) for a in np.arange(18) * TAU / 18]; T_([(x, .335, -.05), (x, .335, .05)], .022, STEEL)
    bb, st, hd_, hb = (-.08, .30), (-.24, .74), (.33, .76), (.355, .64); [T_(p, .017, FR) for p in ([bb, st], [st, hd_], [bb, hb], [(-.50, .335, .03), bb], [(-.50, .335, .03), st])]; [T_([(.40, .60, s * .045), (.47, .42, s * .045), (.52, .335, s * .045)], .012, FR) for s in (1, -1)]; T_([hb, hd_, (.30, .90)], .020, FR); T_([(.30, .90), (.33, 1.0)], .013, STEEL)
    T_([(.10, .99, -.30), (.17, 1.01, -.26), (.33, 1.02, -.09), (.33, 1.0, 0), (.33, 1.02, .09), (.17, 1.01, .26), (.10, .99, .30)], .011, STEEL); [T_([(.12, .995, s * .285), (.02, .975, s * .33)], .017, h_('#f2c21f'), 'plaster') for s in (1, -1)]; [T_([(.02, .975, s * .33), (.0 - .03 * k, .84 - .02 * k, s * (.33 + .02 * k))], .003, [h_('#e58aa8'), WH, h_('#f2c21f')][k], 'felt', 4) for s in (1, -1) for k in range(3)]
    T_([st, (-.27, .86)], .013, STEEL); sd_ = Clay(); sd_.add(ell((-.31, 0, .885), (.13, .085, .035)), kb); sd_.add(ell((-.14, 0, .89), (.10, .03, .026)), kb, .04); v, f, c = sd_.mesh((-.48, -.12, .82), (0, .12, .95), .013, 500); K.add('near', (v @ R.T + o, f, uv_box(v, f, 3), c), 'canvas')
    T_([(bb[0], bb[1], -.06), (bb[0], bb[1], .06)], .03, STEEL); T_([(bb[0] + .10 * math.cos(a), bb[1] + .10 * math.sin(a), .045) for a in np.linspace(0, TAU, 20)], .006, STEEL, 'metal', 5); [(T_([bb + (s * .06,), (bb[0] + s * .12, bb[1] - s * .11, s * .07)], .009, STEEL), K.box('near', q(bb[0] + s * .12, bb[1] - s * .11, s * .12), (.09, .09, .02), 'plaster', kb, R)) for s in (1, -1)]
    bs = Clay(); bs.add(rbox((.50, 0, .86), (.11, .15, .10), .03), h_('#d8b078')); bs.cut(rbox((.50, 0, .92), (.095, .135, .12), .02), .003, h_('#8a6438')); v, f, c = bs.mesh((.36, -.2, .72), (.64, .2, 1.0), .012, 900); K.add('near', (v @ R.T + o, f, uv_box(v, f, 6), c), 'webbing')
# (it is not built into the yard any more: she takes it out herself, game/src/wheel.js. birch.py borrows the function)
for i, x in enumerate((-10.9, -10.15)): K.add('near', turned((x, -2.05 + .1 * i, 0), (0, 0, 1), [(0, .23), (.55, .27), (.56, .285), (.60, .285), (.61, .28), (.66, .24), (.70, .08), (.70, 0)], 18, [h_('#8d9298')] * 8, (2, 2)), 'metal')
# ------------------------------------------------------------------ out the front, as seen through the gate
def pave(c, size, mat='concrete', col=CONC, sc=.4): K.box('pave', c, size, mat, col, sc=sc)
RZ = -.075                                                          # the road lies a little lower than everything else
pave((-9.3, -9.87, .0), (3.6, 14.5, .07), sc=.35); pave((0, -18.055, .0), (80, 1.81, .08)); pave((-9.3, -18.95, -.03), (3.4, .5, .07)); pave((-2.08, -14.0, .0), (1.3, 6.3, .06))
for x in np.arange(-38, 38, 1.5): pave((x, -18.0, .041), (.02, 1.7, .003), col=CONC * .42)
for y in np.arange(-16.5, -3, 2.4): pave((-9.3, y, .036), (3.6, .02, .003), col=CONC * .42)
pave((-56, -19.05, -.035), (88.9, .18, .17), col=CONC * 1.1); pave((43.0, -19.05, -.035), (101.2, .18, .17), col=CONC * 1.1)      # kerbs, with a drop for the drive
CX = 4.2                                                             # the cross street runs south between -CX and CX
for sg in (1, -1):
    pave((sg * (CX + 1.1 + 24), -29.15, .0), (48, 1.9, .09)); pave((sg * (CX + .64), -29.15, .0), (.92, 1.9, .09)); pave((sg * (CX + 24.0), -27.85, -.03), (48, .18, .18), col=CONC * 1.1); pave((sg * (CX + .09), -60, -.03), (.18, 64, .18), col=CONC * 1.1); pave((sg * (CX + 1.0), -60.12, .0), (1.65, 60, .09))
    [pave((sg * (CX + 1.1 + .4 + 1.5 * i), -29.15, .047), (.02, 1.9, .003), col=CONC * .42) for i in range(18)]; [pave((sg * (CX + 1.0), -30.9 - 1.5 * i, .047), (1.65, .02, .003), col=CONC * .42) for i in range(16)]
K.quad('road', [(-110, -27.8, RZ), (110, -27.8, RZ), (110, -19.1, RZ), (-110, -19.1, RZ)], 'asphalt', h_('#5c5e60'), .3, (40, 3)); K.quad('road', [(-CX, -120, RZ), (CX, -120, RZ), (CX, -27.8, RZ), (-CX, -27.8, RZ)], 'asphalt', h_('#5c5e60'), .3, (3, 30))
GN_ = corner.green(K); SN_ = corner.shop(K)
corner.hydrant(K, 6.1, -28.15, .04); corner.mailbox(K, -5.75, -28.3, .045, 0); corner.bin_(K, 7.35, -28.55, .045); corner.signpost(K, 5.05, -28.2, .04); corner.hydrant(K, -12.2, -17.05, .0, h_('#b8a23a'))
def wagon(o, BODY=h_('#6d2f28'), WOOD=h_('#8a6038'), turn=90):
    """a big old station wagon. x is forwards"""
    R = rotm(0, 0, math.radians(turn)); T = lambda p: A(o) + R @ A(p, float); GL = h_('#20262c'); ar = (-1.45, 1.5); parts = []
    low = lambda x: max([.40] + [.36 + math.sqrt(.41 ** 2 - (x - a) ** 2) for a in ar if abs(x - a) < .41]); half = lambda x: .92 - .07 * max(0, (abs(x) - 2.30) / .21) ** 2; top = lambda x: .985 - (.05 * ((x - .9) / 1.6) ** 2 if x > .9 else 0) - .03 * max(0, (abs(x) - 2.40) / .11) ** 2
    def skin(rows, col, mid, to):          # rows of points, turned so that they look away from the middle
        P = A(rows, float); n, m = P.shape[:2]; F = []
        for i in range(n - 1):
            for j in range(m - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; x = A([P[k] for k in q]); N = np.cross(x[1] - x[0], x[2] - x[0]) + np.cross(x[2] - x[0], x[3] - x[0])
                if np.linalg.norm(N) < 1e-7: continue
                F.append([k * m + l for k, l in (q if N @ (x.mean(0) - mid(x.mean(0))) > 0 else q[::-1])])
        v = P.reshape(-1, 3); to.append((v, A(F), uv_box(v, A(F), 1), np.tile(A(col, float), (len(v), 1))))
    X = sorted({round(x, 4) for x in [-2.51, -2.485, -2.42, -2.30, -.5, .4, .9, 2.25, 2.40, 2.485, 2.51] + [a + .41 * math.cos(t) for a in ar for t in np.linspace(0, math.pi, 11)]}); core = lambda c: A([np.clip(c[0], -2.3, 2.3), 0, .9]); J = {}
    for x in X: h, b, t = half(x), low(x), top(x); J[x] = [(h - .015, b), (h, max(b, .54)), (h + .006, max(b, .70)), (h, .85), (h - .012, t - .045), (h - .06, t - .004), (h * .5, t + .008), (0, t + .012)]
    for s in (1, -1): [skin([[(x, s * y, z) for y, z in J[x][i:j]] for x in X], c, core, parts) for i, j, c in ((0, 2, BODY), (1, 4, WOOD), (3, 8, BODY))]
    skin([[(x, s * J[x][0][0], J[x][0][1]) for s in (1, -1)] for x in X], kb, core, parts); [skin([[(x, s * y, z) for s in (1, -1)] for y, z in J[x]], BODY, core, parts) for x in (X[0], X[-1])]; v, f, u, c = merge(parts); K.add('far', (v @ R.T + A(o), f, u, c), 'plaster')
    # glass all round, with posts between, and a roof
    parts = []; lo, hi = A([(-2.40, .80, .97), (.98, .80, .97)]), A([(-2.20, .70, 1.46), (.42, .70, 1.46)]); inn = lambda c: A([np.clip(c[0], -1.8, .2), 0, 1.15]); M = A([1, -1, 1])
    def panes(p, q, r, t, cuts): [skin([[(p + (q - p) * u) * (1 - v) + (t + (r - t) * u) * v for v in (v0, v1)] for u in (u0, u1)], GL if g and g2 else BODY, inn, parts) for u0, u1, g in cuts for v0, v1, g2 in ((0, .06, 0), (.06, .91, 1), (.91, 1, 0))]
    for m in (A([1, 1, 1]), M): panes(lo[0] * m, lo[1] * m, hi[1] * m, hi[0] * m, [(0, .05, 0), (.05, .36, 1), (.36, .40, 0), (.40, .655, 1), (.655, .695, 0), (.695, .965, 1), (.965, 1, 0)])
    for i in (0, 1): panes(lo[i], lo[i] * M, hi[i] * M, hi[i], [(0, .04, 0), (.04, .96, 1), (.96, 1, 0)])
    skin([[(x, y * .70, 1.46 if i in (0, 5) or abs(y) == 1 else z) for y, z in ((-1, 0), (-.95, 1.496), (-.5, 1.51), (0, 1.515), (.5, 1.51), (.95, 1.496), (1, 0))] for i, x in enumerate((-2.20, -2.16, -1.5, -.4, .38, .42))], BODY, inn, parts); v, f, u, c = merge(parts); K.add('far', (v @ R.T + A(o), f, u, c), 'plaster', False)
    # wheels, lights, chrome
    for x in ar:
        for s in (1, -1): K.add('far', turned(T([x, s * .80, .36]), R @ A([0, s, 0]), [(-.12, .33), (.09, .34), (.10, .22), (.12, .18), (.12, 0)], 18, [kb, kb, kb, STEEL, STEEL]), 'plaster')
    bx = lambda c, size, mat, col: K.box('far', T(c), size, mat, col, R)
    for x in (2.56, -2.56): bx([x, 0, .50], (.10, 1.80, .12), 'metal', STEEL)
    bx([2.513, 0, .73], (.02, .98, .22), 'metal', STEEL); bx([2.520, 0, .73], (.02, .92, .17), 'plaster', kb); bx([-2.515, 0, .76], (.02, .32, .16), 'plaster', h_('#a8a594'))
    for s in (1, -1):
        bx([2.513, s * .67, .73], (.02, .30, .20), 'metal', STEEL); bx([2.522, s * .67, .73], (.03, .25, .15), 'plaster', h_('#b9b6a6')); bx([-2.515, s * .72, .74], (.03, .18, .24), 'plaster', h_('#a8221a')); bx([.03, s * .928, .535], (2.0, .012, .03), 'metal', STEEL); bx([.70, s * .93, 1.03], (.09, .13, .09), 'metal', STEEL); bx([-1.15, s * .56, 1.565], (1.9, .03, .03), 'metal', STEEL)
        for x in (.28, -.72): bx([x, s * .925, .905], (.15, .025, .03), 'metal', STEEL)
    for x in (-2.0, -1.43, -.87, -.30): bx([x, 0, 1.565], (.03, 1.12, .03), 'metal', STEEL); [bx([x, s * .56, 1.535], (.04, .03, .05), 'metal', STEEL) for s in (1, -1) if x in (-2.0, -.30)]
wagon((-8.75, -9.4, .035)); wagon((3.0, -41.0, RZ), h_('#5a7086'), h_('#5a7086'), 90); wagon((-24, -26.6, RZ), h_('#c8c2b0'), h_('#c8c2b0'), 0)
def house(cx, cy, w, d, h, face, sc_, rc, wins, seed=0, garage=False):
    """face +1: we see its south side"""
    sc_ = mix(sc_, A([.30, .33, .30]), .45); y = cy; K.box('far', (cx, y, h / 2), (w, d, h), 'siding', sc_, sc=.8, skip='z+z-', up=True); r = d * .34; e = .4
    for s in (1, -1): q = [(cx + w / 2 + e, y + s * (d / 2 + e), h - .15), (cx - w / 2 - e, y + s * (d / 2 + e), h - .15), (cx - w / 2 - e, y, h + r), (cx + w / 2 + e, y, h + r)]; K.quad('far', q if s > 0 else [(2 * cx - a, b, c) for a, b, c in q], 'roof', rc, .5); K.box('far', (cx, y + s * (d / 2 + e), h - .2), (w + 2 * e, .06, .2), 'plaster', TRIM * .9)
    for s in (1, -1): v = A([(cx + s * w / 2, y - s * d / 2, h - .02), (cx + s * w / 2, y + s * d / 2, h - .02), (cx + s * w / 2, y, h + r)], float); K.add('far', (v, A([[0, 1, 2]]), v[None][..., [1, 2]] * .8, sc_), 'siding', False)
    for a, z, ww, hh, col in wins:
        fy = y - face * (d / 2 + .02); X = cx + a; q = [(X - ww / 2, fy, z), (X + ww / 2, fy, z), (X + ww / 2, fy, z + hh), (X - ww / 2, fy, z + hh)]; q = q if face > 0 else [q[1], q[0], q[3], q[2]]
        if col is None: K.quad('far', q, 'plaster', h_('#2a3040'))
        else: K.add('glow', sheet(lambda u, v: (A(q[0]) * (1 - u) + A(q[1]) * u) * (1 - v) + (A(q[3]) * (1 - u) + A(q[2]) * u) * v, 6, 4, lambda u, v: A(col) * (.55 + .75 * v) * (.62 if (u < .19 or u > .81) else 1)), 'glow', False)
        K.box('far', (X, fy - face * .02, z + hh / 2), (.05, .05, hh), 'plaster', TRIM); K.box('far', (X, fy - face * .02, z + hh / 2), (ww, .05, .05), 'plaster', TRIM)
        for s in (1, -1): K.box('far', (X + s * (ww / 2 + .04), fy - face * .02, z + hh / 2), (.09, .06, hh + .16), 'plaster', TRIM); K.box('far', (X, fy - face * .02, z + hh / 2 + s * (hh / 2 + .04)), (ww, .06, .09), 'plaster', TRIM)
Y1, Y2, BL, PKW = A([1, .62, .27]) * 2.0, A([1, .74, .42]) * 1.7, A([.42, .62, 1.]) * 1.2, A([1, .5, .45]) * 1.4
house(-17.5, 31, 12, 8, 5.4, 1, h_('#9ab0b8'), h_('#5a5560'), [(-3.6, 3.5, 1.3, 1.2, Y1), (0, 3.6, .9, 1.1, None), (3.6, 3.5, 1.3, 1.2, None), (-3.4, .9, 1.6, 1.3, Y2), (.2, .3, 1.1, 2.1, None), (3.5, .9, 1.6, 1.3, BL)])
house(-1.5, 33, 11, 8, 3.0, 1, h_('#c98f70'), h_('#4f4a4a'), [(-3.4, .9, 1.7, 1.2, Y1), (.0, .3, 1.8, 2.1, Y2), (3.4, .95, 1.2, 1.1, None)])
house(14.5, 31.5, 12, 8, 5.4, 1, h_('#d8d0bc'), h_('#6a4a44'), [(-3.6, 3.5, 1.2, 1.2, None), (.2, 3.6, 1.2, 1.2, PKW), (3.8, 3.5, 1.2, 1.2, None), (-3.4, .9, 1.6, 1.3, None), (0, .3, 1.8, 2.1, Y1), (3.6, .9, 1.6, 1.3, Y1)]); house(33, 30, 11, 8, 5.4, 1, h_('#8fa088'), h_('#54505a'), [(-3, 3.5, 1.3, 1.2, Y2), (2.6, .9, 1.6, 1.3, Y1)])
house(22.5, -4.5, 10, 9, 5.4, -1, h_('#b8a4b0'), h_('#54505a'), [(3.2, 3.5, 1.3, 1.2, Y1), (0, 3.5, .8, 1.0, None), (-3.2, .9, 1.7, 1.3, Y2), (1, .9, 1.6, 1.3, None)]); house(-22, -4, 10, 9, 5.4, -1, h_('#a8b890'), h_('#5a4a44'), [(3.2, 3.5, 1.3, 1.2, None), (-3.2, 3.5, 1.3, 1.2, Y2), (-3, .9, 1.6, 1.3, None), (2.8, .9, 1.6, 1.3, Y1)])
for cx, c1, c2 in ((-37, '#c9b08a', Y1), (27, '#b8c0a0', BL), (45, '#a8c0c8', Y2)): house(cx, -38, 12, 8, 5.4, -1, h_(c1), h_('#544a4c'), [(-3.6, 3.5, 1.3, 1.2, c2), (0, 3.6, .9, 1.1, None), (3.6, 3.5, 1.3, 1.2, None), (-3.4, .9, 1.6, 1.3, None), (0, .2, 1.0, 2.1, h_('#6a3020') if 0 else None), (3.5, .9, 1.7, 1.3, Y1)]); K.lamp((cx + .9, -33.7, 2.3), 45, WARM, .1); K.add('glow', ball((cx + .8, -33.9, 2.3), .09, WARM2 * 3.4, 8, 6), 'glow')
K.lamp((1.6, 28.6, 2.2), 34, WARM, .1); K.add('glow', ball((1.45, 28.9, 2.25), .08, WARM2 * 3.4, 8, 6), 'glow'); K.lamp((-16.4, 26.4, 2.2), 24, WARM, .1); K.add('glow', ball((-16.4, 26.75, 2.25), .08, WARM2 * 3.4, 8, 6), 'glow')
def street(x, y, s): K.tube('far', [(x, y, 0), (x, y, 6.2), (x, y + s * .3, 6.9), (x, y + s * 1.6, 7.15)], [.09, .06, .055, .05], 'metal', h_('#6a6a66'), 8); K.box('far', (x, y + s * 1.9, 7.14), (.26, .7, .14), 'metal', h_('#6a6a66')); K.box('glow', (x, y + s * 1.92, 7.05), (.2, .5, .06), 'glow', A([1, .74, .44]) * 3); K.lamp((x, y + s * 1.92, 6.9), 520, A([1, .66, .34]), .25)
street(-15.5, -18.75, -1); street(19, -18.75, -1); street(-40, -18.75, -1); street(24.5, 22, 1)
# poles and wires down the back easement, a water tower, the edge of town
WIRE = h_('#2a2e30') ; P_ = [(-34, 20.2), (-13.6, 20.2), (9.4, 20.2), (32, 20.2)]
for x, y in P_: K.tube('far', [(x, y, 0), (x, y, 8.6)], [.13, .10], 'wood', h_('#5a4636'), 8); K.box('far', (x, y, 8.0), (.10, 2.0, .11), 'wood', h_('#5a4636')); K.add('far', turned((x + .24, y, 6.7), (0, 0, 1), [(0, 0), (0, .19), (.8, .19), (.85, 0)], 10, [h_('#7a8088')] * 4), 'metal')
for (xa, ya), (xb, yb) in zip(P_, P_[1:]):
    for dy, z, sg in ((-.9, 8.12, .8), (0, 8.12, .75), (.9, 8.12, .85), (0, 6.6, .55), (.05, 6.2, .6)): K.tube('flat', [(xa + (xb - xa) * t, ya + dy, z - sg * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)], .014 if z > 7 else .02, 'flat', WIRE, 3, capA=False, capB=False)
K.tube('flat', [A([-13.6, 20.2, 7.2]) * (1 - t) + A([-6.3, .05, 5.35]) * t - [0, 0, 2.4 * t * (1 - t)] for t in np.linspace(0, 1, 15)], .012, 'flat', WIRE, 3)
fog = h_('#8f9894'); wt = A([-46, 100, 0]); FC = h_('#858e8c'); K.add('flat', turned(wt + [0, 0, 21], (0, 0, 1), [(-2.6, .6), (-1.5, 3.4), (0, 5.2), (2.6, 5.4), (4.8, 4.2), (6.2, 1.6), (6.6, .1)], 22, [FC * .7, FC * .7, FC * .8, FC * .95, FC, FC * 1.1, FC * 1.1]), 'flat'); [K.tube('flat', [wt + [4.6 * math.cos(q), 4.6 * math.sin(q), 21], wt + [5.8 * math.cos(q), 5.8 * math.sin(q), -1]], .22, 'flat', FC * .7, 5) for q in np.arange(6) * TAU / 6 + .3]; K.tube('flat', [wt, wt + [0, 0, 20]], .6, 'flat', FC * .7, 8); K.add('glow', ball(wt + [0, 0, 28], .28, A([4, .3, .2]), 6, 4), 'glow'); K.anchor['beacon'] = (wt + [0, 0, 28]).tolist()
for R_, base, amp, cc, sd in ((150, 11., 6.0, '#7e8582', 5), (104, 7.0, 5.0, '#4c5450', 9)):
    n = 6000; q_ = np.arange(n) * TAU / n; rr = np.random.default_rng(sd); zt = np.full(n, base * .62) + .5 * np.sin(q_ * 5 + sd)
    for k in range(300):                                              # a wood on the horizon, one tree at a time, each a heap of leafy lumps
        a0 = rr.uniform(0, TAU); H_ = base * rr.uniform(.75, 1.05) + amp * rr.uniform(0, 1) ** 1.8; W_ = H_ * rr.uniform(.28, .42)
        for _ in range(26):
            u = rr.uniform(-1, 1); r_ = rr.uniform(.25, 1.0) * W_ * .38; zc_ = H_ * (.55 + .45 * math.sqrt(1 - u * u) * rr.uniform(.75, 1)) - r_; w_ = np.angle(np.exp(1j * (q_ - a0 - u * W_ / R_))) * R_; near_ = np.abs(w_) < r_; zt[near_] = np.maximum(zt[near_], zc_ + np.sqrt(r_ ** 2 - w_[near_] ** 2))
    zt += (spectral(n, .4, 200, 2800, sd)[0] - .5) * .9; a = np.arange(n) * TAU / n; V = np.concatenate([np.c_[R_ * np.cos(a), R_ * np.sin(a), np.full(n, -3.)], np.c_[R_ * np.cos(a), R_ * np.sin(a), zt]]); F = A([(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); sun_ = np.exp(-(np.angle(np.exp(1j * (a - math.radians(118)))) / .7) ** 2)[:, None]; c = mix(h_(cc), mix(h_(cc), h_('#a9aa9c'), .28), sun_); K.add('flat', (V, F, np.zeros((n, 4, 2)), np.concatenate([c * .8, c])), 'flat', False)
q = 34.; ql = -42.; qh = 26.; [K.quad('land', p, 'grass', A([.62, .66, .60]), .25, (6, 6)) for p in ([(-120, -120, -.10), (120, -120, -.10), (120, ql, -.10), (-120, ql, -.10)], [(-120, qh, -.06), (120, qh, -.06), (120, 120, -.06), (-120, 120, -.06)], [(-120, ql, -.10), (-q, ql, -.10), (-q, qh, -.10), (-120, qh, -.10)], [(q, ql, -.10), (120, ql, -.10), (120, qh, -.10), (q, qh, -.10)])]
# ------------------------------------------------------------------ trees. the maple first: rungs, a platform, a secret
def tree(base, H, spread, seed, n, size, tint, grp='leaves', trunk=.30, mat='bark', lean=(0, 0), obj='near', depth=3, big=()):
    r = np.random.default_rng(seed); base = A(base, float); tips = []
    def grow(p, d, L, rad, k):
        pts, rs = [p], [rad]; q = p.copy(); dd = d.copy()
        for i in range(5): dd = dd + r.normal(0, .11, 3) + [0, 0, .05 * (k > 0)]; dd /= np.linalg.norm(dd); q = q + dd * L / 5; pts.append(q.copy()); rs.append(rad * (1 - .42 * (i + 1) / 5))
        if k == 0: rs[0] = rad * 1.55; rs[1] = rad * 1.05
        K.tube(obj, pts, A(rs), mat, h_('#5f564b'), max(5, 11 - 2 * k), (1.2, 1.2), capB=False)
        if k >= depth: tips.append(q); return
        if k > 0: tips.append(pts[3])
        m = (4 if k == 0 else 3); ph = r.uniform(0, TAU)
        for i in range(m): a = ph + TAU * i / m + r.normal(0, .3); el = r.uniform(.35, .85) if k == 0 else r.uniform(.05, .75); nd = A([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]) * [spread, spread, 1] + dd * .45; grow(pts[-1] if i or k else pts[-1], nd / np.linalg.norm(nd), L * r.uniform(.60, .82), rs[-1] * .80, k + 1)
    for a, el, z, L in big: d = A([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); grow(base + [0, 0, z], d, L, trunk * .55, 1)
    grow(base - [0, 0, .1], A([lean[0], lean[1], 1.]) / math.hypot(1, *lean), H * .40, trunk, 0); tips = A(tips); q_ = np.linalg.norm(tips - np.median(tips, 0), axis=1); near_ = np.sort(np.linalg.norm(tips[:, None] - tips[None], axis=2), 1)[:, min(4, len(tips) - 1)]; tips = tips[(q_ < np.median(q_) * 1.75) & (near_ < np.median(near_) * 1.7)] if obj != 'near' else tips; cen = tips.mean(0)
    # every bunch of leaves hangs on its twig, next to other leaves: none of them by itself in the sky
    L = [(tips[r.integers(len(tips))], np.clip(r.normal(0, 1, 3), -1.5, 1.5) * size * .55 * [1, 1, .75], size * r.uniform(.75, 1.25), A(tint) * r.uniform(.72, 1.25) * (1 + r.normal(0, .05, 3))) for i in range(n)]; T = A([l[0] for l in L]); D_ = A([l[1] for l in L])
    for _ in range(4): nn = np.sort(np.linalg.norm((T + D_)[:, None] - (T + D_)[None], axis=2), 1)[:, min(3, n - 1)]; D_[nn > size * .62] *= .6
    for (t, _, z, c), d in zip(L, D_): p = t + d; o = p - cen; o /= np.linalg.norm(o) + 1e-6; K.card(p, z, c, o, grp)
MP = A([6.9, 12.3, 0]); tree(MP, 9.5, 1.25, 7, 1150, .95, h_('#7a9048'), trunk=.34, big=((3.5, .32, 2.9, 3.3), (5.2, .25, 3.1, 2.7)))
pz = 2.75
for i in range(7): K.box('near', MP + [-.62 + i * .21 - .1, -1.0, pz], (.19, 1.7, .035), 'wood', h_('#b08a5a'), jitter=.15)
K.box('near', MP + [-.1, -1.75, pz - .07], (1.6, .07, .10), 'wood', h_('#94704a')); K.box('near', MP + [-.1, -.35, pz - .07], (1.6, .07, .10), 'wood', h_('#94704a'))
for x, y in ((-.85, -1.82), (.65, -1.82), (-.85, -.3), (.65, -.3)): K.box('near', MP + [x, y, pz + .42], (.06, .06, .95), 'wood', h_('#94704a'))
for i in range(9): K.box('near', MP + [-.82 + i * .18, -1.84, pz + .42], (.13, .022, .78 + .06 * (i * 7 % 3)), 'wood', h_('#b08a5a'), rotm(0, rng.normal(0, .03), 0), jitter=.2)
for i in range(8): K.box('near', MP + [-.87, -1.7 + i * .19, pz + .42], (.022, .14, .74 + .05 * (i * 5 % 3)), 'wood', h_('#b08a5a'), jitter=.2)
K.box('near', MP + [-.05, -1.87, pz + .46], (.66, .02, .30), 'wood', h_('#e9dcc0'), rotm(0, -.06, 0)); K.anchor['sign'] = (MP + [-.05, -1.885, pz + .46]).tolist()
for i in range(8): K.box('near', MP + [-.15 + .05 * (i % 2), -.36 + .012 * i, .35 + i * .31], (.44, .05, .085), 'wood', h_('#a8845a'), rotm(0, rng.normal(0, .06), 0), jitter=.15)
ln = MP + [.35, -1.65, pz + .16]; K.add('near', turned(ln, (0, 0, 1), [(0, 0), (0, .06), (.03, .06), (.03, .045)], 10, [h_('#a8402f')] * 4), 'metal'); K.add('glow', turned(ln, (0, 0, 1), [(.03, .045), (.09, .055), (.15, .045)], 10, [WARM2 * 2.4, WARM2 * 3.2, WARM2 * 2]), 'glow'); K.add('near', turned(ln, (0, 0, 1), [(.15, .05), (.18, .05), (.21, .02), (.21, 0)], 10, [h_('#a8402f')] * 4), 'metal'); K.lamp(ln + [0, -.02, .10], 14, WARM, .05)
TN = h_('#60764a')
for i, (x, y, H, sp) in enumerate(((-15, 22.5, 9, 1.0), (-7.4, 23.8, 7.5, 1.1), (4.8, 24.5, 9.5, 1.0), (20, 22, 10, 1.1), (15.4, 13.5, 8.5, 1.1), (15.8, 3.5, 7.5, 1.0), (-15.6, 13, 8, 1.1), (-16.2, 5, 6.5, 1.0), (-25, 21, 10, 1.1), (29, 14, 10, 1.1), (-15.4, -13.0, 9.5, 1.1), (12.5, -13.4, 10, 1.1), (-24.5, -31, 9, 1.1), (19.5, -31.5, 10, 1.1))): tree((x, y, 0), H, sp, 20 + i, 210, 1.75, TN * rng.uniform(.8, 1.15), obj='far', trunk=.2, depth=2)
# and the big old ones that make it dark under there, across the road and down the side street
for i, (x, y, H, sp, n, tk) in enumerate(((-26, -40, 17, .95, 420, .34), (-15, -50, 19, .9, 460, .36), (-7.2, -52, 17, .9, 420, .34), (-8.0, -66, 20, .9, 380, .36), (8.2, -47, 17, .9, 420, .34), (8.6, -62, 20, .9, 380, .36), (19, -46, 18, .95, 420, .36), (-7.5, -82, 20, .9, 300, .36), (8, -80, 20, .9, 300, .36), (0, -104, 20, 1.2, 420, .36), (-31, -14, 15, 1., 300, .32), (31, -15, 15, 1., 300, .32), (-21, -14.8, 13, 1., 300, .3), (-42, -14.6, 16, 1., 300, .32), (-38, -31.4, 15, 1., 300, .32), (-52, -31.5, 17, 1.1, 300, .34), (-55, -14.8, 17, 1.1, 300, .34), (38, -31.6, 16, 1., 300, .32), (46, -14.8, 16, 1.1, 300, .32))): tree((x, y, 0), H, sp, 60 + i, n, 1.95, h_('#4c6240') * rng.uniform(.82, 1.12), obj='far', trunk=tk, depth=2)
tree((-7.3, -29.3, 0), 7.2, .85, 91, 420, .62, h_('#6c8450'), obj='street', trunk=.12, depth=3)                    # the young one at the kerb, in front of the porch
def bush(x, y, w, d, h, n, tint, size=.45, flower=None):
    for i in range(n):
        a, el, k = rng.uniform(0, TAU), rng.uniform(.05, 1.45), rng.uniform(.72, 1.0); o = A([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); p = A([x, y, .06]) + o * [w * k, d * k, h * k]; K.card(p, size * rng.uniform(.8, 1.2), A(tint) * rng.uniform(.75, 1.2), o)
        if flower is not None and i % 4 == 0: K.add('near', ball(p + o * .10, .055 * rng.uniform(.7, 1.3), A(flower) * rng.uniform(.8, 1.15), 7, 5), 'felt')
for x, w, fl_ in ((-5.2, .75, '#9a8ad8'), (-3.6, .62, None), (4.9, .6, '#e89ab0')): bush(x, .62, w, .42, .75, 70, h_('#6f8f4f'), .42, None if fl_ is None else h_(fl_))
for x, w in ((-5.6, .7), (-4.4, .8), (-3.7, .6), (.2, .8), (1.7, .9), (3.4, .8), (4.9, .9)): bush(x, -11.35, w * .8, .42, .72, 60, h_('#5f7a48') * rng.uniform(.85, 1.1), .40)
for x, w in ((-9.8, 1.1), (-5.2, .8), (1.2, 1.0), (3.6, .8), (9.9, 1.0)): bush(x, 16.55, w, .5, rng.uniform(.8, 1.3), 80, h_('#6f8a48') * rng.uniform(.8, 1.1), .5)
for y, h in ((3.8, .9), (7.5, .7), (15.3, 1.2)): bush(-11.05, y, .45, .9, h, 60, h_('#5f8048'), .45)
bush(10.7, 11.5, .4, 1.1, 1.0, 60, h_('#6a8a4a'), .45, h_('#f0e6c8')); bush(10.6, -.3, .5, .4, .9, 50, h_('#5f8048'), .45)
log('built', {k: len(v) for k, v in K.g.items()}, 'cards', len(K.cards))

# ------------------------------------------------------------------ ground
G0, G1, GN = -34., 34., 171; GY = -8.; gx_, gy_ = np.meshgrid(np.linspace(G0, G1, GN), np.linspace(G0, G1, GN) + GY); GV = np.stack([gx_, gy_, gh(gx_, gy_) - .10 * ((gy_ < -19.0) & ((gy_ > -27.9) | (np.abs(gx_) < 4.3)))], -1).reshape(-1, 3); GF = A([(j * GN + i, j * GN + i + 1, (j + 1) * GN + i + 1, (j + 1) * GN + i) for j in range(GN - 1) for i in range(GN - 1)])
GR = fast_mesh('ground', GV, GF, np.tile(A([.10, .13, .045]) * 1.4, (len(GV), 1))); GR.data.materials.append(vcol_material('groundm')); uv = (GV[:, :2] - [G0, G0 + GY]) / (G1 - G0); l_ = GR.data.uv_layers.new(name='LM'); l_.data.foreach_set('uv', uv[GF.ravel()].ravel().astype(np.float32))
RM = 1024; X, Y = np.meshgrid(np.linspace(G0, G1, RM), np.linspace(G1 + GY, G0 + GY, RM)); j1 = (spectral(RM, 1.7, 8, 260, 8) - .5); j2 = spectral(RM, 2.2, 2, 40, 9) - .5; gs = lambda x, y, a, b: np.exp(-((X - x) / a) ** 2 - ((Y - y) / b) ** 2)
dirt = 1.25 * gs(-4.85, 9.6, .42, 1.0) + 1.25 * gs(-3.45, 9.6, .42, 1.0) + .9 * gs(-1.35, 7.5, .4, .6) + .55 * gs(-3.7, 9.6, 2.2, 1.3) + .8 * gs(6.6, 11.4, 1.0, 1.0); path_ = np.exp(-((X + 8.6 - .3 * np.sin(Y)) / .55) ** 2) * (Y < 3) * (Y > -4) * .7 + .6 * np.exp(-((Y - 3.4) / .4) ** 2) * (X > -3) * (X < 4.6); bed = .9 * (np.abs(Y - .55) < .5) * (np.abs(X) < 6.6) + .8 * (np.abs(Y + 11.35) < .5) * (np.abs(X) < 6.4) * (np.abs(X + 2.08) > .9) + .8 * np.clip((Y - 16.2) / .4, 0, 1) * (Y < 17.4); dm = np.clip((dirt + path_ + bed + j1 * 1.3 - .45) * 3.2, 0, 1); dry = np.clip(.5 + j2 * 2.2, 0, 1); pud = 0 * X; save_img(ASSETS + '/ground_mask.webp', np.stack([dm, dry, np.clip((np.abs(X) > 11.4) | (Y > 17) | (np.abs(Y + 2.7) < .5), 0, 1) * 1.], -1), 88)

# ------------------------------------------------------------------ light
S = bpy.context.scene; world_color((1, 1, 1), 1.); nt = S.world.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(TEX + '/sky.png'); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .62
sun((.42, -.79, -.62), (1., .93, .82), .10, 1.2)                          # what is left of the day, from the north-west
sun((-.15, .10, -.98), (.86, .95, 1.), .12, 1.5)                          # and what there is of the night
for p, e, c, r in K.lamps: l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = tuple(c); l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); o.location = [float(x) for x in p]; S.collection.objects.link(o)
for n in ('duck', 'dadhead'): K.g[n] = [(p[0], *outward(*p[:3]), *p[3:]) for p in K.g[n]]
OB = {n: K.object(n) for n in K.g}
def glowmat(o):
    for i, m in enumerate(o.data.materials):
        nm = m.name; g_ = bpy.data.materials.get(nm + '_e') or bpy.data.materials.new(nm + '_e'); g_.use_nodes = True; n = g_.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission'); a = n.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; ou = n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(a.outputs['Color'], e.inputs[0]); n.links.new(e.outputs[0], ou.inputs[0]); o.data.materials[i] = g_
for n in ('glow', 'flat', 'tv'): glowmat(OB[n]); OB[n].visible_shadow = False; OB[n].visible_diffuse = False
for n in ('glass', 'water'): OB[n].hide_render = True
if LOOK: pass
PIV = dict(gate=(GX[0], -2.6, 0), swingA=(SW['swingA'][0], sy, top), swingB=(SW['swingB'][0], sy, top), duck=(2.55, 7.4, .165), dadhead=tuple(DADH + [0, 0, -.02]))
for n, p in PIV.items(): OB[n].location = [float(q) for q in p]
S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.transparent_max_bounces = 10; S.cycles.sample_clamp_indirect = 3; S.render.use_persistent_data = True
# leaves
cv, cf, cu_, cc_, cn = [], [], [], [], []
for i, (p, sz, col, n, grp) in enumerate(K.cards):
    R = np.array(Euler(rng.uniform(0, TAU, 3)).to_matrix()); q = A([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]) * sz @ R.T + p; cv.append(q); cf.append(np.arange(4) + 4 * i); cu_.append([(0, 0), (1, 0), (1, 1), (0, 1)]); cc_.append(np.tile(col, (4, 1))); cn.append(n)
LV = K.object('leaves', [(np.concatenate(cv), A(cf), A(cu_, float), np.concatenate(cc_), 'leafcard', False)]); log('meshes', {n: len(o.data.polygons) for n, o in OB.items()})
if LOOK:
    for i, (c, l, ln) in enumerate((((11.6, -27.2, 1.9), (-6.0, -32.6, 2.9), 26), ((-9.3, -17.5, 1.7), (-3.0, -32, 2.3), 24), ((-3.5, 11.5, 1.8), (.8, 0, 2.3), 24), ((3.2, -21.5, 1.8), (-2.0, -9, 2.6), 24), ((-1.0, -28.5, 1.7), (8.5, -32, 2.2), 26), ((-6.5, 6.5, 1.7), (-9, -12, 1.5), 28))):
        if len(sys.argv) > 2 and sys.argv[2].isdigit() and str(i) not in sys.argv[2]: continue
        cd = bpy.data.cameras.new('c'); cd.lens = ln; o = bpy.data.objects.new('c', cd); S.collection.objects.link(o); S.camera = o; o.location = c; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l) - Vector(c)).to_track_quat('-Z', 'Y'); S.view_settings.exposure = 1.3; a = render_to_array(f'{PREV}/yard{i}.png', 960, 540, 40); log('photo', i)
    sys.exit()
for n in ('near', 'far', 'street'): unwrap(OB[n]); log('unwrapped', n)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/yard.blend')
# k: how much of it falls on people. the bug zapper must not dye anybody's hair
import pickle; json.dump([dict(p=[float(x) for x in p], e=e, c=[float(x) for x in c], **({'k': .28} if c[2] == 1 and e == 20 else {})) for p, e, c, r in K.lamps], open(ASSETS + '/lamps.json', 'w')); pickle.dump(dict(cards=[(p, s, c, n) for p, s, c, n, g in K.cards], anchor=K.anchor, piv=PIV), open('/tmp/yard.pkl', 'wb'))
log('saved for baking'); [print(n, float(np.prod([1]))) for n in ()]
