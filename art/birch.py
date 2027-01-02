"""Tess's street, a little after ten. x east, y north, z up. the road runs along y=0, and her house stands near the end of it.
usage: birch.py [look [which]] - look only takes photographs"""
import sys, json, time, ast, pickle
from kit import *
import corner; from corner import Face, shed, WHITE_, IRON, SLATE, DECK
LOOK = 'look' in sys.argv; T0 = time.time(); log = lambda *a: print('%5.0fs' % (time.time() - T0), *a, flush=True)
reset(); K = Kit(); A = np.array; h_ = hexc; rng = np.random.default_rng(77); kb = h_('#2e2c30'); STEEL = h_('#c4c8cc'); CONC = h_('#a9aaa4'); TRIM = h_('#eef0e8'); FEN = h_('#8f867a'); WARM, WARM2 = A([1, .60, .26]), A([1, .70, .40]); RZ = -.075
gh = lambda x, y: np.where(np.abs(y) > 7.2, .035 * np.sin(x * .31 + 1) * np.sin(y * .43) * np.clip((np.abs(y) - 7.2) / 2, 0, 1), 0)
# a few things are built the way they were built in the yard
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yard.py')).read().replace("FR = h_('#2f9fa8')", 'FR = BIKE'); BIKE = h_('#a8432c'); WH = h_('#efe6d2')
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('bike', 'tree', 'bush', 'wagon', 'glowmat'): exec(compile(ast.Module([n], []), 'yard.py', 'exec'))
def pave(c, size, mat='concrete', col=CONC, sc=.4): K.box('pave', c, size, mat, col, sc=sc)
X0, X1 = -160., 60.; L_ = X1 - X0; XM = (X0 + X1) / 2
K.quad('road', [(X0, -3.62, RZ), (X1, -3.62, RZ), (X1, 3.62, RZ), (X0, 3.62, RZ)], 'asphalt', h_('#5c5e60'), .3, (44, 3))
DRV = {1: [13.1, -16.5, -33.5, -50.8, -68, -86, -103, -121], -1: [-6, -24.5, -42, -59.5, -77, -94.5, -112, 11.5]}
for s in (1, -1):
    pave((XM, s * 6.1, 0), (L_, 1.4, .08)); [pave((x, s * 6.1, .041), (.02, 1.4, .003), col=CONC * .42) for x in np.arange(X0, X1, 1.5)]
    d = sorted(DRV[s]); e = [X0] + [q for x in d for q in (x - 1.7, x + 1.7)] + [X1]; [pave(((a + b) / 2, s * 3.71, -.035), (b - a, .18, .17), col=CONC * 1.1) for a, b in zip(e[::2], e[1::2])]
    for x in d: pave((x, s * 4.6, -.02), (3.0, 1.62, .06)); pave((x, s * 3.71, -.06), (3.4, .18, .11), col=CONC * 1.1)        # and where a drive comes out the kerb dips
    for x in d:
        if not (s > 0 and x > 0): pave((x, s * 11.3, 0), (2.9, 9.0, .06))
# ------------------------------------------------------------------ the houses you ride past
def cottage(cx, s, w, d, two, col, roofc, lit, porch=None, trim=TRIM, fy=15., shut=None, seed=0):
    """s=1: on the north side, looking south"""
    r = np.random.default_rng(seed); g = 'row'; F = Face(K, g, (cx, s * fy), 180 if s > 0 else 0); H = 5.5 if two else 3.0; col, roofc = h_(col), h_(roofc); it = iter(lit); W = lambda *a, **k: F.window(*a, lit=(lambda q: None if q is None else A(q))(next(it, None)), trim=trim, mull=0, head=False, **k)
    dx = r.choice([-1, 1]) * w * .08; F.door(dx, .42, .95, 2.1, h_(['#7a2f28', '#3c5348', '#5a4a3a', '#34465a'][seed % 4]), next(it, None), trim=trim, glazed=.32); xs = [-w * .31, w * .31]
    for x in xs: W(x, 1.15, 1.5, 1.35)
    if two: [W(x, 3.65, 1.05, 1.3) for x in (-w * .33, 0, w * .33)]
    if shut:
        for x in xs: [F.box((x + q * 1.08, .03, 1.82), (.36, .04, 1.42), 'wood', h_(shut)) for q in (1, -1)]
    F.wall(w, -.1, H, 'siding', col, .92); [F.box((q * (w / 2 - .04), .02, H / 2), (.15, .06, H), 'plaster', trim) for q in (1, -1)]
    for q, o in ((-1, -1), (1, 1)):
        x = cx + q * w / 2; Face(K, g, (x, s * (fy + d / 2)), -90 if q > 0 else 90).wall(d, -.1, H, 'siding', col * .97, .92)
    e, rise = .42, d * .30; y0, y1, ym = s * (fy - e), s * (fy + d + e), s * (fy + d / 2); Rr = H + rise; q = [(cx + s * (w / 2 + e), y0, H - .13), (cx - s * (w / 2 + e), y0, H - .13), (cx - s * (w / 2 + e), ym, Rr), (cx + s * (w / 2 + e), ym, Rr)]; K.quad(g, q[::-1] if s > 0 and False else [q[1], q[0], q[3], q[2]], 'roof', roofc, .55, (4, 2)); K.quad(g, [(cx + s * (w / 2 + e), y1, H - .13), (cx - s * (w / 2 + e), y1, H - .13), (cx - s * (w / 2 + e), ym, Rr), (cx + s * (w / 2 + e), ym, Rr)], 'roof', roofc, .55, (2, 1))
    for q in (1, -1): v = A([(cx + q * w / 2, s * fy, H - .02), (cx + q * w / 2, s * (fy + d), H - .02), (cx + q * w / 2, ym, Rr - .06)]); v = v if q * s > 0 else v[[1, 0, 2]]; K.add(g, (v, A([[0, 1, 2]]), v[None][..., [1, 2]] * .9, col), 'siding', False)
    F.box((0, e, H - .16), (w + 2 * e, .05, .18), 'plaster', trim); F.box((0, e + .06, H - .10), (w + 2 * e, .10, .09), 'metal', trim * .95); K.box(g, (cx + w * .22, ym + s * .5, Rr + .25), (.7, .6, 1.3), 'brick', h_('#84655a'), sc=1.3)
    if porch:
        a, b, dp, on = porch; zf = .42; shed(F, a - .12, b + .12, dp + .28, 3.15, 2.72, roofc); F.box(((a + b) / 2, dp / 2, zf - .05), (b - a, dp, .10), 'boards2', DECK, sc=.8); F.box(((a + b) / 2, dp - .05, zf / 2 - .05), (b - a, .05, zf - .1), 'plaster', trim * .85); n = max(1, round((b - a) / 2.6)); ps = [a + .12 + (b - a - .24) * i / n for i in range(n + 1)]; [F.column(x, dp - .16, zf, 2.60, .075, trim) for x in ps]; F.box(((a + b) / 2, dp - .16, 2.62), (b - a - .1, .14, .20), 'plaster', trim)
        for p, q in zip(ps, ps[1:]):
            if not (p < dx < q): F.rail(p + .1, q - .1, dp - .16, zf, .75, trim, step=.17)
        for i in range(2): F.box((dx, dp + .16 + .28 * (1 - i), .14 * (i + 1)), (1.4, .32, .07), 'boards2', DECK * 1.05)
        if on: F.globe(dx + .8, .9, 2.25, on, hang=.22, r=.10)
    else:
        for i in range(2): F.box((dx, .35 + .3 * (1 - i), .15 * (i + 1)), (1.4, .5, .14), 'concrete', CONC)
        F.box((dx + .8, .06, 2.0), (.10, .10, .2), 'metal', kb); K.add('glow', ball(F.p(dx + .8, .14, 1.96), .07, WARM2 * 3), 'glow'); K.lamp(F.p(dx + .8, .35, 1.95), 20, WARM, .07)
    for x in (-w * .33, w * .33, w * .12):
        if abs(x - dx) > 1.0 and not (porch and porch[0] < x < porch[1]): bush(cx + (-s) * x, s * (fy - .6), .85, .45, .7, 34, h_('#5f7a48') * r.uniform(.8, 1.1), .46)
    y_ = 7.2
    while y_ < fy - (porch[2] if porch else .3) - .5: pave((cx - s * dx, s * (y_ + .45), 0), (1.05, .86, .06)); y_ += .92
Y1, Y2, BL, PK = A([1, .64, .30]) * 1.2, A([1, .76, .46]) * .95, A([.30, .46, .95]) * .75, A([1, .5, .42]) * .9
ST = [(-8.6, 1, 9.5, 8, 1, '#8fa39c', '#565a58', [None, Y2, None, None, None, Y1], (-4.4, 1.6, 2.1, 0), '#2f4038'), (-25.5, 1, 11, 7.5, 0, '#b98f72', '#4f4a4a', [None, None, Y1], None, None), (-42.5, 1, 9.5, 8, 1, '#c9c4b2', '#5a504c', [Y1, None, None, PK, None, None], (-4.5, 4.5, 2.2, 18), None), (-59.5, 1, 11, 7.5, 0, '#8c9a80', '#565a58', [None, BL, None], (-2.6, 2.6, 1.8, 14), '#39463a'), (-77, 1, 10, 8, 1, '#a9a4ae', '#4c4a50', [None, None, Y2, None, Y1, None], None, '#4a3a44'), (-94.5, 1, 11, 7.5, 0, '#c2b48e', '#5a504c', [Y2, None, None], (-4.8, 1.5, 2.0, 16), None), (-112, 1, 9.5, 8, 1, '#7f949e', '#565a58', [None, Y1, None, None, None, None], (-4.4, 4.4, 2.2, 16), None), (-130, 1, 11, 7.5, 0, '#b0a08a', '#4f4a4a', [None, None, BL], None, '#4a3a30'),
      (2.6, -1, 10, 8, 1, '#9a8f86', '#4c4a50', [None, None, BL, None, None, None], (-4.6, 4.6, 2.1, 14), None), (-15.2, -1, 11, 7.5, 0, '#93a5a8', '#565a58', [Y1, Y2, None], (-2.4, 2.4, 1.8, 18), '#33424a'), (-33, -1, 9.5, 8, 1, '#b5a27e', '#5a504c', [None, None, None, None, None, Y1], None, '#4a4030'), (-51, -1, 11, 7.5, 0, '#a7b0a0', '#565a58', [None, None, None], (-5, 1.4, 2.0, 12), None), (-68.2, -1, 9.5, 8, 1, '#a88478', '#4f4a4a', [Y1, None, Y1, None, None, None], (-4.4, 4.4, 2.2, 20), None), (-86, -1, 11, 7.5, 0, '#c8c6b8', '#4c4a50', [None, Y2, None], None, '#5a2f28'), (-103.4, -1, 9.5, 8, 1, '#87987c', '#565a58', [None, None, None, BL, None, None], (-4.4, 1.6, 2.1, 15), None), (-121, -1, 11, 7.5, 0, '#a99c98', '#5a504c', [Y1, None, None], (-2.6, 2.6, 1.8, 14), None), (21, -1, 11, 7.5, 0, '#b3a88c', '#4f4a4a', [None, None, Y2], None, None), (27, 1, 9.5, 8, 1, '#94867c', '#565a58', [None, Y1, None, None, None, None], (-4.4, 4.4, 2.2, 14), None)]
for i, (cx, s, w, d, two, c, rc, lit, porch, sh) in enumerate(ST): cottage(cx, s, w, d, two, c, rc, lit, porch, shut=sh, seed=i)
log('houses')
# ------------------------------------------------------------------ her house. a little tired, a little yellow
g = 'near'; HX, HY, HW, HD, HH = 6., 15., 9.2, 8., 5.5; F = Face(K, g, (HX, HY), 180); YEL = h_('#c4b07c'); TR = h_('#e6e3d4'); w2l = lambda x: HX - x; TWX = 3.6
F.window(w2l(8.3), 1.12, 1.9, 1.38, BL * 1.15, trim=TR, mull=1); F.window(w2l(2.75), 1.2, 1.0, 1.3, None, trim=TR, mull=0); F.window(w2l(8.4), 3.65, 1.0, 1.25, None, trim=TR, mull=0); F.door(w2l(5.1), .32, .95, 2.05, h_('#54694f'), None, trim=TR, glazed=.36)
a = w2l(8.3); F.glow(a - .95, a + .95, -.15, 1.12, 2.50, lambda u, v: A([1, .66, .34]) * 1.5 * (.55 + .6 * v) * (1 - .45 * float(np.clip(1.4 - min(u, 1 - u) * 7, 0, 1)))); K.g['momlamp'] = [K.g['glow'].pop()]
tz0, tw, thh, low = 3.55, 1.12, 1.56, .92; tl = w2l(TWX); F.holes.append((tl - tw / 2, tl + tw / 2, tz0, tz0 + thh)); B = lambda c, sz, k=1.: F.box(c, sz, 'plaster', TR * k)     # her window, a real hole with a real room behind it. the part that slides up is the bigger one: somebody has to get out of there
for x in (tl - tw / 2 - .055, tl + tw / 2 + .055): B((x, .02, tz0 + thh / 2), (.11, .07, thh + .02))
B((tl, .02, tz0 + thh + .055), (tw + .22, .07, .11)); B((tl, .06, tz0 - .035), (tw + .30, .18, .06)); [B((x, -.07, tz0 + thh / 2), (.05, .12, thh), .92) for x in (tl - tw / 2 + .025, tl + tw / 2 - .025)]
for z in (tz0 + low, tz0 + thh - .03): B((tl, -.05, z), (tw, .04, .06), .95)
sash = K.g.pop('near'); [B((tl + q, -.09, tz0 + low / 2), (.05, .04, low), .97) for q in (-tw / 2 + .06, tw / 2 - .06)]; [B((tl, -.09, tz0 + q), (tw - .08, .04, .06), .97) for q in (.03, low - .02)]; K.g['sash'] = K.g.pop('near'); K.g['near'] = sash
F.wall(HW, -.1, HH, 'siding', YEL, .92); [F.box((q * (HW / 2 - .04), .02, HH / 2), (.15, .06, HH), 'plaster', TR) for q in (1, -1)]
for q in (1, -1): Face(K, g, (HX + q * HW / 2, HY + HD / 2), -90 if q > 0 else 90).wall(HD, -.1, HH, 'siding', YEL * .97, .92)
Face(K, g, (HX, HY + HD), 0).wall(HW, -.1, HH, 'siding', YEL * .95, .92); e = .45; Rr = HH + 2.5; ym = HY + HD / 2
for sg in (1, -1): y0 = ym - sg * (HD / 2 + e); q = [(HX - sg * (HW / 2 + e), y0, HH - .13), (HX + sg * (HW / 2 + e), y0, HH - .13), (HX + sg * (HW / 2 + e), ym, Rr), (HX - sg * (HW / 2 + e), ym, Rr)]; K.quad(g, q, 'roof', SLATE * .9, .55, (5, 3)); K.box(g, (HX, y0, HH - .16), (HW + 2 * e, .05, .18), 'plaster', TR); K.box(g, (HX, y0 - sg * .06, HH - .10), (HW + 2 * e, .10, .09), 'metal', TR * .95)
K.quad(g, [(HX + HW / 2 + e, HY - e + .02, HH - .24), (HX - HW / 2 - e, HY - e + .02, HH - .24), (HX - HW / 2 - e, HY, HH - .24), (HX + HW / 2 + e, HY, HH - .24)], 'panel', h_('#c9d6cf'), .8, (4, 1))
for q in (1, -1): x = HX + q * HW / 2; v = A([(x, HY, HH - .02), (x, HY + HD, HH - .02), (x, ym, Rr - .06)]); v = v if q > 0 else v[[1, 0, 2]]; K.add(g, (v, A([[0, 1, 2]]), v[None][..., [1, 2]] * .9, YEL * .97), 'siding', False)
K.box(g, (HX - 2.4, ym + .6, Rr + .2), (.75, .65, 1.6), 'brick', h_('#84655a'), sc=1.3)
# porch: low, so that somebody could sit on the edge of its roof
PD, zf, zc = 2.4, .32, 2.40; pa, pb = -HW / 2 + .1, HW / 2 - .1; shed(F, pa - .12, pb + .12, PD + .32, 3.28, 2.76, SLATE * .92); F.box(((pa + pb) / 2, PD / 2, zf - .05), (pb - pa, PD, .10), 'boards2', DECK * .95, sc=.8); F.box((0, PD - .05, zf / 2 - .05), (pb - pa, .05, zf - .1), 'plaster', TR * .8); ps = [pa + .12, -1.5, w2l(5.1) - .85, w2l(5.1) + .85, pb - .12]; [F.column(x, PD - .16, zf, zc, .078, TR) for x in ps]; F.box((0, PD - .16, zc + .10), (pb - pa - .1, .15, .26), 'plaster', TR)
for p, q in zip(ps, ps[1:]):
    if not (p < w2l(5.1) < q): F.rail(p + .1, q - .1, PD - .16, zf, .74, TR, step=.15)
for i in range(2): F.box((w2l(5.1), PD + .16 + .28 * (1 - i), .105 * (i + 1)), (1.5, .32, .07), 'boards2', DECK)
F.globe(w2l(5.1) + .75, .8, 2.02, 13, hang=.20, r=.09)
F.box((-2.5, .55, .62), (1.6, .62, .20), 'plaid', h_('#8a7a4a'), sc=2.2); F.box((-2.5, .28, .92), (1.6, .18, .58), 'plaid', h_('#8a7a4a'), sc=2.2); [F.box((-2.5 + q * .88, .52, .72), (.18, .66, .44), 'plaid', h_('#7a6a3e'), sc=2.2) for q in (1, -1)]                      # a couch that used to be indoors
for x, y, r_ in ((3.0, 1.9, .16), (3.45, 1.75, .12), (-4.1, 1.9, .17), (1.6, 2.0, .13)): K.add(g, turned(F.p(x, y, zf), (0, 0, 1), [(0, r_ * .7), (r_ * 1.3, r_), (r_ * 1.55, r_ * 1.1), (r_ * 1.5, r_ * .9), (r_ * 1.3, 0)], 12, [h_('#9a5a40')] * 4 + [h_('#3c3024')]), 'plaster'); [K.card(F.p(x, y, zf + .38) + rng.normal(0, .08, 3), .30, h_('#6f8a52') * rng.uniform(.7, 1.2), A([rng.normal(), rng.normal(), 1.]) / 1.7) for _ in range(9)]
K.box(g, F.p(w2l(5.1), .45, zf + .012), (.8, .45, .022), 'shag', h_('#7b6a4a'), sc=2)
# her room
def room(x0, x1, y0, y1, z0, z1, wc, fc, hole):
    K.wall(g, (x0, y1, 0), (1, 0, 0), x1 - x0, z0, z1, [], 'plaster', wc, 1); K.wall(g, (x0, y0, 0), (0, 1, 0), y1 - y0, z0, z1, [], 'plaster', wc, 1); K.wall(g, (x1, y1, 0), (0, -1, 0), y1 - y0, z0, z1, [], 'plaster', wc, 1); K.wall(g, (x1, y0, 0), (-1, 0, 0), x1 - x0, z0, z1, [(x1 - hole[1], x1 - hole[0], hole[2], hole[3])], 'plaster', wc, 1); K.quad(g, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], 'shag', fc, 1); K.quad(g, [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], 'plaster', TRIM * .9, .8, (4, 4))
room(1.9, 5.5, 15.14, 18.6, 2.95, 5.36, h_('#7f9a96'), h_('#6a5a4a'), (TWX - tw / 2, TWX + tw / 2, tz0, tz0 + thh))
for x, z, w, hh, a_, b_ in ((2.55, 4.55, .62, .86, '#c9a24a', '#2b2a2a'), (3.35, 4.7, .7, .5, '#2f3a4a', '#d0603a'), (4.3, 4.5, .60, .84, '#e6dcc6', '#7a2f3a'), (5.05, 4.72, .42, .56, '#3a5a4a', '#e0c060')): K.box(g, (x, 18.57, z), (w, .02, hh), 'plaster', h_(a_)); K.box(g, (x, 18.555, z + .06), (w * .6, .02, hh * .45), 'plaster', h_(b_), rotm(0, .12, 0))
K.box(g, (2.1, 17.2, 3.9), (.35, 1.1, 1.9), 'wood', h_('#7a5a3a')); K.box(g, (4.9, 17.6, 3.3), (1.1, 1.8, .55), 'plaid', h_('#8a4a3a'), sc=2); K.lamp((2.75, 17.3, 4.35), 34, WARM2, .12); K.add('glow', turned((2.55, 17.9, 4.0), (0, 0, 1), [(0, .15), (.2, .10)], 14, [A([1, .66, .34]) * 2.6, A([1, .56, .26]) * 1.6]), 'glow')
for i in range(13): t = i / 12; K.add('glow', ball((TWX - .66 + 1.32 * t, 15.22, 5.02 - .07 * math.sin(math.pi * ((t * 2) % 1))), .015, A([(1, .72, .34), (1, .5, .3), (1, .85, .5)][i % 3]) * 3, 6, 4), 'glow')
for x0_, x1_ in ((TWX - .68, TWX - .47), (TWX + .47, TWX + .68)): K.add(g, sheet(lambda u, v: (x1_ + (x0_ - x1_) * (1 - u), 15.20 + .02 * math.sin(u * 22), tz0 - .1 + (thh + .15) * v), 14, 3, h_('#a8583c'), (2, 2)), 'canvas'); K.add(g, flip(sheet(lambda u, v: (x1_ + (x0_ - x1_) * (1 - u), 15.205 + .02 * math.sin(u * 22), tz0 - .1 + (thh + .15) * v), 14, 3, h_('#a8583c'), (2, 2))), 'canvas')
# the drive: gravel, her mother's car, the letterbox, the bins
r = np.random.default_rng(3)
for _ in range(620): x, y = r.normal(13.1, 1.0), r.uniform(6.9, 18.5); k = r.uniform(.016, .042); K.add(g, ball((x, y, float(gh(x, y)) + .008), (k, k * r.uniform(.7, 1), k * .6), h_(['#8f8a80', '#a39c8e', '#76726c', '#b0a898'][r.integers(4)]) * r.uniform(.8, 1.1), 5, 3), 'plaster')
for _ in range(60): x, y = r.normal(11.75, .16), r.normal(9.0, .30); k = r.uniform(.02, .05); K.add(g, ball((x, y, float(gh(x, y)) + .02 * r.random()), (k, k * .85, k * .7), h_(['#8f8a80', '#a39c8e', '#c2baa8'][r.integers(3)]), 5, 3), 'plaster')
wagon((13.3, 13.4, .02), h_('#5d6d78'), h_('#5d6d78'), 90)
K.box(g, (10.6, 4.6, .52), (.09, .09, 1.1), 'wood', h_('#7a6a55')); K.box(g, (10.6, 4.45, 1.14), (.20, .46, .16), 'metal', h_('#8f979a')); K.add(g, turned((10.6, 4.22, 1.22), (0, 1, 0), [(0, 0), (0, .10), (.46, .10), (.46, 0)], 12, [h_('#8f979a')] * 4), 'metal'); K.box(g, (10.715, 4.52, 1.12), (.012, .03, .20), 'plaster', h_('#b83a2c'), rotm(.95)); K.box(g, (10.715, 4.62, 1.03), (.012, .10, .06), 'plaster', h_('#b83a2c'), rotm(.95))
for x, y in ((11.15, 16.2), (11.2, 15.5)): K.add(g, turned((x, y, 0), (0, 0, 1), [(0, .23), (.55, .27), (.56, .285), (.60, .285), (.61, .28), (.66, .24), (.70, .08), (.70, 0)], 18, [h_('#7d8288')] * 8, (2, 2)), 'metal')
# a big old tree with a tyre on a rope. her bicycle, dropped where she got off it
TX, TY = -1.6, 10.4; tree((TX, TY, 0), 10.5, 1.2, 14, 620, 1.05, h_('#5f7a42'), trunk=.36, big=((-.35, .22, 3.6, 3.4), (2.6, .3, 3.9, 3.0))); tp = A([.95, 9.45, .74]); K.add(g, turned(tp + A([0, -.09, 0]), (0, 1, 0), [(0, .19), (0, .30), (.03, .335), (.15, .335), (.18, .30), (.18, .19), (.12, .22), (.06, .22), (0, .19)], 26, [kb * .9] * 9), 'plaster'); K.tube(g, [tp + [0, 0, .32], tp + [.02, .02, 2.2], tp + [-.02, .05, 4.5]], .014, 'webbing', h_('#a08a62'), 6)
# (the bicycle itself is Tess's real one, put there by the game)
pave((5.1, 9.45, 0), (1.05, .86, .05)); [pave((5.1 + .05 * math.sin(i * 2), 7.4 + .98 * i, 0), (1.0, .84, .05)) for i in (0, 1, 3, 4)]
for x, w in ((9.4, .8), (7.7, .9), (2.0, .6)): bush(x, 12.05, w, .40, .62, 60, h_('#5f7a48') * rng.uniform(.85, 1.1), .40, h_('#d8d0e8') if x > 9 else None)
for y in np.arange(8.2, 22, 1.15): n_ = len(K.cards); bush(-6.0, y, .55, .75, 1.35, 46, h_('#4f6a3e') * rng.uniform(.85, 1.1), .52); K.cards[n_:] = K.cards[n_:] if y < 12.3 else []        # the hedge stops where the neighbours' porch begins
def picket(p, q, h=1.7):
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; n = int(L / .15); an = math.atan2(d[1], d[0])
    for i in range(n): c = p + d * (i + .5) * L / n; K.box(g, c + [0, 0, h / 2 + rng.normal(0, .01)], (.138, .02, h), 'wood', FEN * rng.uniform(.8, 1.1), rotm(0, rng.normal(0, .01), an))
picket((10.7, 18.6, 0), (16.6, 18.6, 0)); picket((16.6, 18.6, 0), (16.6, 9.5, 0), 1.5); picket((-5.6, 19.5, 0), (1.3, 19.5, 0))
log('her house')
# ------------------------------------------------------------------ the street: lamps, trees, cars, wires
def lampost(x, s): K.tube('far', [(x, s * 4.35, 0), (x, s * 4.35, 6.0), (x, s * 4.1, 6.7), (x, s * 2.9, 6.95)], [.09, .06, .055, .05], 'metal', h_('#6a6a66'), 8); K.box('far', (x, s * 2.6, 6.94), (.26, .7, .14), 'metal', h_('#6a6a66')); K.box('glow', (x, s * 2.58, 6.85), (.2, .5, .06), 'glow', A([1, .74, .44]) * 3); K.lamp((x, s * 2.58, 6.7), 420, A([1, .66, .34]), .25)
LP = [(-138, 1), (-114, -1), (-90, 1), (-66, -1), (-42, 1), (-19, -1), (9.2, -1), (32, 1)]; [lampost(*p) for p in LP]
TN = h_('#4f6640'); i = 0
for s in (1, -1):
    for x in np.arange(-146, 50, 13.6):
        x = x + rng.uniform(-2, 2) + (6 if s < 0 else 0)
        if min(abs(x - q) for q in DRV[s]) < 2.4 or (s > 0 and -4 < x < 17) or min([abs(x - p) for p, q in LP if q == s] + [99]) < 2.2: continue
        i += 1; tree((x, s * 4.75, 0), rng.uniform(9, 11.5), 1.12, 300 + i, 230, 1.55, TN * rng.uniform(.8, 1.18), obj='far', trunk=.20, depth=2)
for i, (x, y, H) in enumerate(((-20, 27, 14), (-3, 28, 15), (9, 27.5, 13), (20, 27, 14), (-37, 27, 14), (-55, 28, 13), (-73, 27, 15), (-92, 28, 14), (-110, 27, 14), (-24, -27, 14), (-6, -28, 14), (12, -27, 14), (-42, -28, 14), (-60, -27, 13), (-79, -28, 14), (-96, -27, 14), (42, 3, 13), (46, -7, 14), (44, 12, 14), (37, -12, 12), (38, 19, 13), (54, 2, 15))): tree((x, y, 0), H, 1.1, 400 + i, 210, 2.1, h_('#43583a') * rng.uniform(.85, 1.1), obj='far', trunk=.28, depth=2)
for x, y, c, t in ((-33.5, 11.5, '#6d2f28', 90), (-86, 11.2, '#8a8676', 90), (-6, -11.4, '#3f5548', 90), (-59.5, -11.3, '#5a7086', 90), (-94, -2.5, '#7a7468', 0), (-49, 2.5, '#4a4038', 0), (-112, -11.3, '#6a5040', 90)): wagon((x, y, .03 if abs(y) > 4 else RZ), h_(c), h_(c), t)
for x, s in ((-14.4, 1), (-31.4, 1), (-48.6, 1), (-66, 1), (-83.8, 1), (-101, 1), (-8.2, -1), (-26.6, -1), (-44.2, -1), (-61.6, -1), (-79, -1), (-96.6, -1), (-114, -1), (13.8, -1)): K.box('row', (x, s * 4.6, .5), (.08, .08, 1.05), 'wood', h_('#7a6a55')); K.box('row', (x, s * 4.5, 1.14), (.18, .44, .22), 'metal', h_(['#3a4048', '#8f979a', '#e0dccc'][int(abs(x)) % 3]))
WIRE = h_('#2a2e30'); P_ = [(x, -20.) for x in np.arange(-155, 60, 31)]
P_ = [(x, 5.0 + 19) for x in np.arange(-150, 60, 34)]
for x, y in P_: K.tube('far', [(x, y, 0), (x, y, 8.6)], [.13, .10], 'wood', h_('#5a4636'), 8); K.box('far', (x, y, 8.0), (.10, 2.0, .11), 'wood', h_('#5a4636'))
for (xa, ya), (xb, yb) in zip(P_, P_[1:]):
    for dy, z, sg in ((-.9, 8.12, .8), (.9, 8.12, .85), (0, 6.6, .55)): K.tube('flat', [(xa + (xb - xa) * t, ya + dy, z - sg * 4 * t * (1 - t)) for t in np.linspace(0, 1, 13)], .016, 'flat', WIRE, 3, capA=False, capB=False)
for y in (36., -36.):                                      # woods behind the back gardens, and at both ends
    n = 2600; xs = np.linspace(-230, 130, n); rr = np.random.default_rng(int(y) + 90); z = np.full(n, 5.5)
    for _ in range(170):
        a0 = rr.uniform(-235, 135); H_ = rr.uniform(8.5, 14.5); W_ = H_ * rr.uniform(.3, .42)
        for _ in range(18): u = rr.uniform(-1, 1); r_ = rr.uniform(.25, 1) * W_ * .38; zc_ = H_ * (.55 + .45 * math.sqrt(1 - u * u) * rr.uniform(.75, 1)) - r_; w_ = xs - a0 - u * W_; m = np.abs(w_) < r_; z[m] = np.maximum(z[m], zc_ + np.sqrt(r_ ** 2 - w_[m] ** 2))
    z += np.random.default_rng(4).normal(0, .10, n); V = np.concatenate([np.c_[xs, np.full(n, y), np.full(n, -2.)], np.c_[xs, np.full(n, y), z]]); c = h_('#2f3833'); K.add('flat', (V, A([(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]), np.zeros((n - 1, 4, 2)), np.concatenate([np.tile(c * .75, (n, 1)), np.tile(c, (n, 1))])), 'flat', False)
for x in (-172., 64.):                                                   # and trees where the road goes out of sight
    n = 900; ys = np.linspace(-60, 60, n); rr = np.random.default_rng(int(-x) + 300); z = np.full(n, 6.)
    for _ in range(70):
        a0 = rr.uniform(-62, 62); H_ = rr.uniform(9, 16); W_ = H_ * rr.uniform(.3, .42)
        for _ in range(18): u = rr.uniform(-1, 1); r_ = rr.uniform(.25, 1) * W_ * .38; zc_ = H_ * (.55 + .45 * math.sqrt(1 - u * u) * rr.uniform(.75, 1)) - r_; w_ = ys - a0 - u * W_; m = np.abs(w_) < r_; z[m] = np.maximum(z[m], zc_ + np.sqrt(r_ ** 2 - w_[m] ** 2))
    z += rr.normal(0, .08, n); V = np.concatenate([np.c_[np.full(n, x), ys, np.full(n, -2.)], np.c_[np.full(n, x), ys, z]]); c = h_('#38423d'); K.add('flat', (V, A([(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]), np.zeros((n - 1, 4, 2)), np.concatenate([np.tile(c * .75, (n, 1)), np.tile(c, (n, 1))])), 'flat', False)
GX0, GX1, GY0, GY1 = -140., 36., -34., 34.; [K.quad('land', p, 'grass', A([.62, .66, .60]), .25, (8, 6)) for p in ([(-240, -120, -.10), (140, -120, -.10), (140, GY0, -.10), (-240, GY0, -.10)], [(-240, GY1, -.10), (140, GY1, -.10), (140, 120, -.10), (-240, 120, -.10)], [(-240, GY0, -.10), (GX0, GY0, -.10), (GX0, GY1, -.10), (-240, GY1, -.10)], [(GX1, GY0, -.10), (140, GY0, -.10), (140, GY1, -.10), (GX1, GY1, -.10)])]
log('built', {k: len(v) for k, v in K.g.items()}, 'cards', len(K.cards))
# ------------------------------------------------------------------ ground
NX, NY = 265, 137; gx_, gy_ = np.meshgrid(np.linspace(GX0, GX1, NX), np.linspace(GY0, GY1, NY)); GV = np.stack([gx_, gy_, gh(gx_, gy_) - .16 * (np.abs(gy_) < 3.7)], -1).reshape(-1, 3); GF = A([(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]); GR = fast_mesh('ground', GV, GF, np.tile(A([.10, .13, .045]) * 1.4, (len(GV), 1))); GR.data.materials.append(vcol_material('groundm')); uv = (GV[:, :2] - [GX0, GY0]) / [GX1 - GX0, GY1 - GY0]; l_ = GR.data.uv_layers.new(name='LM'); l_.data.foreach_set('uv', uv[GF.ravel()].ravel().astype(np.float32))
RM = 2048; X, Y = np.meshgrid(np.linspace(GX0, GX1, RM), np.linspace(GY1, GY0, RM)); n1 = spectral(RM, 1.7, 8, 500, 8, (.4, 1)) - .5; n2 = spectral(RM, 2.2, 2, 40, 9, (.4, 1)) - .5; gs = lambda x, y, a, b: np.exp(-((X - x) / a) ** 2 - ((Y - y) / b) ** 2); dr = np.exp(-((X - 13.1) / 1.45) ** 4) * (Y > 5.2) * (Y < 18.6) * 1.3 + 1.2 * gs(.95, 9.45, .7, .8) + .9 * gs(TX, TY, .9, .9) + .8 * (np.abs(Y - 12.1) < .45) * (np.abs(X - 6) < 4.6) * (np.abs(X - 5.1) > 1) * (np.abs(X - 3.6) > .9) + .5 * gs(11.7, 9, .5, .8); edge = .35 * np.exp(-((np.abs(Y) - 5.3) / .18) ** 2)
if not LOOK: save_img(ASSETS + '/birch_mask.webp', np.stack([np.clip((dr + edge + n1 * 1.3 - .45) * 3.2, 0, 1), np.clip(.5 + n2 * 2.2, 0, 1), np.ones_like(X)], -1), 86)
# ------------------------------------------------------------------ light: the same evening, half an hour on
S = bpy.context.scene; world_color((1, 1, 1), 1.); nt = S.world.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(TEX + '/sky.png'); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .46; sun((.42, -.79, -.62), (1., .93, .82), .05, 1.2); sun((-.25, .30, -.92), (.80, .92, 1.), .16, .8)
for p, e_, c, r_ in K.lamps: l = bpy.data.lights.new('p', 'POINT'); l.energy = e_; l.color = tuple(c); l.shadow_soft_size = r_; o = bpy.data.objects.new('p', l); o.location = [float(x) for x in p]; S.collection.objects.link(o)
# what falls out of her window onto the porch roof
OB = {n: K.object(n) for n in K.g}
for n in ('glow', 'flat', 'momlamp'): glowmat(OB[n]); OB[n].visible_shadow = False; OB[n].visible_diffuse = False
OB['momlamp'].hide_render = True; OB['glass'].hide_render = True; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.transparent_max_bounces = 10; S.cycles.sample_clamp_indirect = 3; S.render.use_persistent_data = True
cv, cf, cu_, cc_ = [], [], [], []
for i, (p, sz, col, n, grp) in enumerate(K.cards): R = np.array(Euler(rng.uniform(0, TAU, 3)).to_matrix()); cv.append(A([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]) * sz @ R.T + p); cf.append(np.arange(4) + 4 * i); cu_.append([(0, 0), (1, 0), (1, 1), (0, 1)]); cc_.append(np.tile(col, (4, 1)))
K.object('leaves', [(np.concatenate(cv), A(cf), A(cu_, float), np.concatenate(cc_), 'leafcard', False)]); log('meshes', {n: len(o.data.polygons) for n, o in OB.items()})
if LOOK:
    for i, (c, l, ln) in enumerate((((1.2, 5.2, 1.7), (5.6, 15, 2.7), 24), ((-60, .6, 1.8), (-30, 2.0, 2.4), 26), ((-24, -1.2, 1.7), (3, 9, 2.6), 28), ((3.6, 8.6, 1.6), (3.6, 15, 3.9), 30), ((9, 3.0, 1.7), (-8, 14, 2.6), 24), ((-128, 0, 1.8), (-90, 1, 2.6), 26))):
        if len(sys.argv) > 2 and str(i) not in sys.argv[2]: continue
        cd = bpy.data.cameras.new('c'); cd.lens = ln; o = bpy.data.objects.new('c', cd); S.collection.objects.link(o); S.camera = o; o.location = c; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l) - Vector(c)).to_track_quat('-Z', 'Y'); S.view_settings.exposure = 1.3; render_to_array(f'{PREV}/birch{i}.png', 800, 450, 24); log('photo', i)
    sys.exit()
for n in ('near', 'far', 'row'): unwrap(OB[n]); log('unwrapped', n)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/birch.blend'); json.dump([dict(p=[round(float(x), 3) for x in p], e=e_, c=[float(x) for x in c]) for p, e_, c, r_ in K.lamps], open(ASSETS + '/birch_lamps.json', 'w')); pickle.dump(dict(cards=[(p, s, c, n) for p, s, c, n, g_ in K.cards]), open('/tmp/birch.pkl', 'wb')); log('saved for baking')
