"""Tess's window. x from its middle, y up, z towards the street, from the outside of the wall"""
import sys; from cut import *; from draw import sheet
FL, SILL, TOP = 2.95, 3.545, 4.44; SL = .1912; roof = lambda x, z: 3.28 - z * SL; UPW = .86
WIN = [((-.56, SILL, .15), (.56, SILL, .15)), ((-.56, SILL, -.14), (.56, SILL, -.14)), ((0, SILL, -.14), (0, SILL, .15)), ((0, SILL, .15), (0, SILL - .06, .15)), ((0, SILL, -.14), (0, FL, -.14)), ((0, FL, -2), (0, FL, -.14)), ((0, TOP, -.03), (0, TOP, -.11)), ((0, TOP, -.07), (0, TOP + .5, -.07)), ((0, 3.28, 0), (0, roof(0, 2.75), 2.75)), ((0, 2.78, 2.75), (0, 2.78, 2.82)), ((0, 2.78, 2.82), (0, 2.66, 2.82)), ((-.51, SILL, -.07), (-.51, TOP, -.07)), ((.51, SILL, -.07), (.51, TOP, -.07)), ((-.51, TOP, -.07), (.51, TOP, -.07)), ((0, 0, 2), (0, 0, 5))]
NR = np.array([0, 1, SL]); nr = np.linalg.norm(NR)
WALL = [(-3, 3, FL - .5, SILL, -.14, 0, '+y-z'), (-.7, .7, 3.2, SILL, 0, .15, '+y+z'), (-3, 3, 4.46, 6, -.14, 0, '-y-z+z'), (-3, -.51, SILL, 6, -.14, 0, '+x'), (.51, 3, SILL, 6, -.14, 0, '-x'), (-.72, -.56, SILL, 6, 0, .07, '+x+z'), (.56, .72, SILL, 6, 0, .07, '-x+z'), (-3, 3, 2, FL, -3, -.14, '+y')]
ROOF = [(NR, 3.28 / nr, lambda p: (p[:, 2] > 0) & (p[:, 2] < 2.78) & (p[:, 1] > 2.5))]; EDGE = [(-3, 3, 2.5, 2.78, 2.6, 2.82, '+y+z')]; LY = -.03; LAWN = [(np.array([0, 1., 0]), LY, lambda p: p[:, 2] > 2.85)]
BOX = boxes(WALL + [(-3, 3, TOP, 6, -.11, -.03, '-y-z+z')] + EDGE, ROOF + LAWN)
TB = [('head', (0, .09, 0), .112), ('head', (0, .05, -.10), .085), ('chest', (.06, .09, -.06), .115), ('chest', (-.06, .09, -.06), .115), ('mid', (0, .05, -.02), .115), ('spine', (0, .03, -.02), .115)]
LEGS = [(n + S, o, r) for S in 'LR' for n, o, r in (('thigh', (0, -.1, 0), .075), ('thigh', (0, -.2, 0), .072), ('thigh', (0, -.3, 0), .064), ('shin', (0, 0, .01), .06), ('shin', (0, -.1, -.01), .05), ('shin', (0, -.2, -.01), .05), ('shin', (0, -.3, -.01), .045), ('foot', (0, -.068, -.03), .03), ('foot', (0, -.02, .0), .04), ('toe', (0, .02, .01), .02), ('toe', (0, .015, .045), .015))]
ARMS = [(n + S, o, r) for S in 'LR' for n, o, r in (('farm', (0, 0, 0), .045), ('farm', (0, -.12, 0), .04), ('uarm', (0, -.14, 0), .05), ('hand', (0, -.05, 0), .018), ('hand', (0, -.11, 0), .014))]
SEAT = [('hips', (k * .07, -.0, -.03), .088) for k in (-1, 1)]
# a hand that lies on something: palm down; out: how far its fingers point to the side (or back), slope of what it lies on
LIE = lambda S, out=0., up=0.: qm(eul(up, (1 if S == 'L' else -1) * out, 0), FLAT(1 if S == 'L' else -1))
POST = qm(ax([1, 0, 0], np.array(.5)), qm(ax([0, 0, 1], np.array(np.pi)), ax([0, 0, 1], np.array(0.))))      # a right hand against what is at her right: palm to it, fingers up, leaning out a little
def done(r, F, say, n=12): r.solve(n, say); say and F.tell(r.t); return r
def lean(say=False):
    r = Reel('tess', 3.0); r.lay('f_idle_neutral_01', [(1, 0), (1.5, .5)], (1, 0, -.50, 0), up=FL); r.lay('56_08', [(3.0, .0), (3.55, .45), (3.75, .62), (4.5, 1.32), (4.53, 1.9)], (3.9, 0, -.52, 0), fade=.35, up=FL)
    r.lay('22_18', [(.55, 1.22), (1.3, 2.0), (2.3, 3.0)], (2.0, 0, -.40, 0), fade=.62, up=FL); F = r.fit(); on = r.on; s = UPW * ss((r.t - .55) / .72); r.sash = s
    sb = TOP - UPW + s; F.keep(TB + ARMS, lambda p, rad: boxes(WALL)(p, rad) + np.where(((np.abs(p[:, 2] + .07) < .04 + rad) & (p[:, 1] > sb - rad) & (p[:, 1] < sb + .5))[:, None], np.stack([0 * sb, np.minimum(0, sb - rad - p[:, 1]), 0 * sb], -1), 0)); F.keep(LEGS, BOX)
    w = on((.50, 1.30))
    for S, k in (('L', 1), ('R', -1)):
        # fingertips under the rail of the window; afterwards flat on the sill
        F.pin('hand' + S, r.R.mid1[S] * 1.5, np.stack([np.full(r.n, k * .24), sb + .01, np.full(r.n, -.115)], -1), w, 25); F.pin('hand' + S, [0, 0, 0], [k * .25, SILL + PALM, .03], on((2.02, 3)), 30); F.face('hand' + S, LIE(S, .15), on((2.02, 3)), 5)
    steps(r, F, 0, 3.0, lambda x, z: FL, say=say, fix={('L', 1): (.20, -.36), ('L', 2): (.19, -.33), ('R', 1): (-.14, -.50)}); r.grip((0, .6, .6), (.3, .6, .6), (.48, 1.5, 1.5), (1.3, 1.5, 1.5), (1.6, .5, .5), (2.0, .15, .15)); return done(r, F, say)
def out(say=False):
    r = Reel('tess', 11.9)
    # one leg over, and the other one; up from the sill; down the roof, bent low; down on the edge, a hand behind her, one leg over it and then the other
    r.lay('01_08', [(8.9, 0), (9.25, .5), (9.8, 1.2), (10.3, 1.8), (10.6, 2.2), (11.5, 3.2), (11.9, 3.7)], (10.5, 0, .02, 0), y=SILL + .10)
    r.lay('75_19', [(4.9, 3.3), (5.1, 3.65), (5.75, 4.5), (5.9, 4.8)], (5.05, 0, .08, 0), fade=.4, up=roof(0, .5))
    r.lay('136_09', [(1.45, 4.0), (5.2, 7.0)], (1.45, 0, .55, 0), fade=.5, up=roof, pace=1.05)
    r.lay('114_16', [(2.9, 6.6), (3.7, 7.25), (4.36, 7.8), (4.95, 8.35), (6.9, 9.1), (7.6, 9.75), (8.5, 10.6), (9.3, 11.2)], (4.95, 0, 2.40, 0), fade=.5, up=roof)
    r.lay('14_29', [(17.5, 10.7), (18.7, 11.9)], (18, 0, 2.53, 0), fade=1.0, y=2.885)
    for S, k in (('L', 1), ('R', -1)): r.bend('uarm' + S, [(4.1, 0, 0, 0), (4.8, -.10, 0, k * .24), (6.3, -.10, 0, k * .24), (7.0, 0, 0, 0)])
    r.bend('spine', [(2.5, 0, 0, 0), (3.1, .17, 0, 0), (3.65, .17, 0, 0), (4.15, 0, 0, 0)])
    r.shift([(0, 0, .28, 0), (.9, 0, .27, 0), (1.3, 0, .18, 0), (1.85, 0, 0, 0), (9.6, 0, 0, 0), (10.7, 0, 0, .1)]); F = r.fit(); on = r.on; dip = .045 * (ss((r.t - 8.2) / .4) - ss((r.t - 9.4) / .45)); F.keep(TB, BOX); F.keep(SEAT + LEGS[:3] + LEGS[11:14], lambda p, rad: BOX(p + np.stack([0 * dip, dip, 0 * dip], -1), rad)); F.keep([b for b in LEGS if b[0][:5] != 'thigh'], BOX); F.keep(ARMS, BOX)
    F.pin('toeR', [0, 0, .02], [-.20, FL + .002, -.42], on((0, 1.72))); F.pin('toeL', [0, 0, .02], [.12, FL + .002, -.30], on((0, .12)))
    F.pin('toeL', [0, 0, .02], [.20, roof(0, .40) + .002, .40], on((1.5, 4.15))); F.pin('toeR', [0, 0, .02], [-.13, roof(0, .44) + .002, .44], on((3.0, 4.0)))
    F.pin('handR', [0, 0, 0], [-.51 + PALM, 3.98, -.085], on((1.9, 2.35)), 20); F.face('handR', POST, on((1.9, 2.35)), 4); F.pin('handR', [0, 0, 0], [-.335, SILL + PALM, .0], on((.25, 1.52)), 20); F.pin('handR', [0, 0, 0], [-.335, SILL + PALM - .004, .0], on((2.95, 4.0)), 32); F.face('handR', LIE('R', .9), on((0, 1.52), (2.95, 4.0)), 4); r.via('handR', [0, 0, 0], [(0, -.33, 3.84, -.17), (.1, -.335, 3.72, -.08)], 20); F.pin('handL', [0, 0, 0], [.355, SILL + PALM, .0], on((.3, 2.5)), 20); F.pin('handL', [0, 0, 0], [.345, SILL + PALM - .004, .0], on((3.0, 4.0)), 32); F.face('handL', LIE('L', .9), on((.3, 2.5), (3.0, 4.0)), 4)
    F.pin('hips', [0, 0, 0], r.pt('hips') * [1, 0, 1] + [0, SILL + .098, 0], on((1.85, 3.6)), 20)
    r.via('toeL', [0, 0, 0], [(.55, .20, 3.50, -.34), (.80, .24, SILL + .10, -.10), (1.0, .26, SILL + .10, .14), (1.2, .25, 3.44, .34)]); r.via('toeR', [0, 0, 0], [(2.05, -.34, 3.42, -.40), (2.35, -.34, SILL + .12, -.14), (2.6, -.24, SILL + .09, .16), (2.8, -.16, 3.42, .38)])
    steps(r, F, 4.3, 6.9, roof, say=say); tilt(r, F, on((1.5, 9.2)), NR)
    # down on the edge
    for S, k, z in (('L', 1, 2.66), ('R', -1, 2.60)): F.pin('toe' + S, [0, 0, .02], [k * .13, roof(0, z) + .004, z], on((7.15, 9.35 if S == 'L' else 10.15)), 30)
    F.pin('hips', [0, 0, 0], r.pt('hips') * [1, 0, 1] + np.stack([0 * r.t, roof(0, r.pt('hips')[:, 2]) + .092 - dip, 0 * r.t], -1), on((8.3, 11.9)), 20)
    F.pin('handL', [0, 0, 0], [.34, roof(0, 2.12) + PALM, 2.12], on((7.8, 9.6)), 25); F.pin('handR', [0, 0, 0], [-.32, roof(0, 2.16) + PALM, 2.16], on((8.95, 10.3)), 25); F.pin('handR', [0, 0, 0], [-.27, roof(0, 2.66) + PALM + .02, 2.66], on((7.65, 8.45)), 25); r.via('handR', [0, 0, 0], [(8.7, -.46, 3.06, 2.40)])
    for S, k, a, b in (('L', 1, 7.8, 9.6), ('R', -1, 8.95, 10.3)): F.face('hand' + S, LIE(S, 2.0, -.19), on((a, b)), 4); F.face('hand' + S, LIE(S, .7, .19), on((10.9, 11.9) if S == 'R' else (10.45, 11.9)) + (on((7.65, 8.45)) if S == 'R' else 0), 4)
    F.pin('handL', [0, 0, 0], [.27, roof(0, 2.60) + PALM, 2.60], on((10.5, 11.9)), 25); F.pin('handR', [0, 0, 0], [-.27, roof(0, 2.60) + PALM, 2.60], on((11.0, 11.9)), 25)
    r.via('toeL', [0, 0, 0], [(9.75, .14, 2.93, 2.80), (9.95, .13, 2.84, 3.02)]); r.via('toeR', [0, 0, 0], [(10.5, -.14, 2.93, 2.80), (10.72, -.13, 2.82, 3.04)])
    r.grip((0, .6, .5), (.3, .2, .15), (2.4, .2, .15), (2.7, .5, .15), (3.0, .2, .15), (3.75, .2, .15), (4.1, .7, .6), (7.4, .8, .8), (7.8, .2, .7), (8.9, .2, .2), (11.9, .2, .2)); return done(r, F, say)
def sill(say=False):
    """leaning there, for as long as they talk"""
    r = loop('22_18', 'tess', 1.25, 3.75, .7, (2.0, 0, -.40, 0), up=FL); F = r.fit(smooth=.3); on = np.ones(r.n); F.keep(LEGS, BOX); a = at_end('lean')
    for S in 'LR': F.pin('hand' + S, [0, 0, 0], a[0]['hand' + S], on, 30); F.pin('toe' + S, [0, 0, .02], a[1]['toe' + S], on, 30); F.face('hand' + S, LIE(S, .15), on, 5)
    r.grip((0, .15, .15)); return shut(done(r, F, say))
def edge(say=False):
    """sitting on the edge, her legs swinging"""
    r = loop('14_29', 'tess', 17.2, 20.2, .8, (18, 0, 2.53, 0), y=2.885); F = r.fit(smooth=.3); on = np.ones(r.n); F.keep(LEGS + SEAT, BOX); F.pin('hips', [0, 0, 0], [0, 2.89, 2.53], on, 20)
    for S, k in (('L', 1), ('R', -1)): F.pin('hand' + S, [0, 0, 0], [k * .27, roof(0, 2.60) + PALM, 2.60], on, 30); F.face('hand' + S, LIE(S, .7, .19), on, 5)
    r.grip((0, .2, .2)); return shut(done(r, F, say))
def shut(r):
    """a round: the last moment is the first one again"""
    q, h = r.q, r.h; n = min(18, r.n // 4); w = (1 - ss(np.arange(n) / n))
    for i in range(NB): d = qm(q[-1:, i], inv(q[:1, i])); q[:n, i] = slerp(q[:n, i], qm(np.broadcast_to(d, (n, 4)), q[:n, i]), w)
    h[:n] += (h[-1] - h[0]) * w[:, None]; return r
def at_end(n):
    r = globals()[n](); return {b: r.pt(b)[-1] for b in ('handL', 'handR')}, {b: r.pt(b, (0, 0, .02))[-1] for b in ('toeL', 'toeR')}
def back(say=False):
    """down again, in, and away from the window"""
    r = Reel('tess', 1.5); r.lay('22_18', [(1.3, 0), (.72, .62)], (1.3, 0, -.40, 0), up=FL); r.lay('f_turn_left_120_to_walk', [(.25, .30), (1.45, 1.5)], (.25, 0, -.60, 0), fade=.55, up=FL); F = r.fit(); on = r.on; F.keep(TB, BOX); F.keep(LEGS, BOX); a = at_end('lean')
    for S in 'LR': F.pin('hand' + S, [0, 0, 0], a[0]['hand' + S], on((0, .14)), 30); F.pin('toe' + S, [0, 0, .02], a[1]['toe' + S], on((0, .45 if S == 'R' else .35)), 30)
    r.grip((0, .15, .15), (.5, .7, .7)); return done(r, F, say)
LEFT, LANDS = .74, 1.42
def jump(say=False):
    """she slides off, falls, and the ground takes her down into a squat. there she stays for a moment, hands on her knees, and then she gets up"""
    r = Reel('tess', 4.5); r.lay('14_29', [(18.0, 0), (18.9, .9)], (18, 0, 2.53, 0), y=2.885)
    # (they had their hands up there, on a bar. her arms come from the edge, where they push her off, and go straight out to her sides)
    r.lay('01_07', [(37.80, .0), (38.14, .36), (38.46, .74), (38.75, 1.15)], (38.10, 0, 2.53, 0), fade=.34, y=2.885, only=[n for n in BODY if n[:4] not in ('clav', 'uarm', 'farm', 'hand')])
    r.lay('82_04', [(2.10, LEFT), (2.605, LANDS), (2.84, LANDS + .24), (3.05, LANDS + .65)], (2.65, -.06, 3.72, 0), fade=.42, sweep=True, up=LY); r.lay('f_crouch_out', [(.0, LANDS + .14), (.27, LANDS + .60), (.42, LANDS + 1.0), (2.67, LANDS + 3.25)], (.27, -.045, 3.84, 0), fade=.42, up=LY); r.lay('f_idle_neutral_02', [(.5, 3.7), (2.0, 5.2)], (.5, -.05, 3.84, -.05), fade=.7, up=LY); hp = r.pt('hips'); i = int(round(LANDS * HZ)); o, v0, v1 = arc(r, LEFT, LANDS, [0, 2.93, 2.90], hp[i]); print('leaves at', v0.round(2), 'lands at', v1.round(2), hp[i].round(2)) if say else 0
    F = r.fit(); on = r.on; F.keep(TB + ARMS + SEAT, BOX); F.keep(LEGS, BOX); F.pin('hips', [0, 0, 0], r.h + o, on((LEFT, LANDS)), 40); F.pin('hips', [0, 0, 0], [0, 2.885, 2.53], on((0, .34)), 30)
    for S, k in (('L', 1), ('R', -1)): F.pin('hand' + S, [0, 0, 0], [k * .27, roof(0, 2.60) + PALM, 2.60], on((0, .68)), 30); F.face('hand' + S, LIE(S, .7, .19), on((0, .6)), 5)
    steps(r, F, LANDS - .02, 4.5, lambda x, z: LY, say=say); r.grip((0, .2, .2), (.7, .2, .2), (1.1, .5, .5), (1.5, .3, .3), (2.1, .55, .55), (3.4, .7, .7)); return done(r, F, say)
if __name__ == '__main__':
    import time
    for n, T, mid in (('lean', 24, lambda t: (0, 3.7, -.2)), ('out', 48, lambda t: (0, 3.7, .1) if t < 4 else (0, 3.4, 1.9)), ('sill', 12, lambda t: (0, 3.7, -.2)), ('edge', 12, lambda t: (0, 2.9, 2.5)), ('back', 12, lambda t: (0, 3.7, -.3)), ('jump', 36, lambda t: (0, 2.9, 2.7) if t < .9 else (0, 1.0, 3.6))):
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        t0 = time.time(); r = globals()[n](True); print(n, round(time.time() - t0, 1), 's'); sheet(r, f'o_{n}.png', np.linspace(0, r.t[-1], T), WIN, 12, size=(190, 200), mid=mid, span=2.4)
