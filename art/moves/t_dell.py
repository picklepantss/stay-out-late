"""Dell's front step: Zach lowers his camera and sits there with it, Dell locks up, turns round, knocks on the door behind him, and gives away the batteries of his own flashlight ; Josie takes them, Tess waves. everybody in their own space: they stand (or sit) at 0 and look along z"""
import sys; from cut import *; from draw import sheet; from t_yard import RX, RY, RZ, aim, hang, feet, FLOOR; from t_swing import limb
PI_ = np.pi; STILL = dict(spine=6, mid=6, chest=6, neck=4, head=4, clavL=2.2, clavR=2.2); s3 = lambda a, b, t: ss((np.asarray(t, float) - a) / (b - a)); col = lambda *v: np.stack(np.broadcast_arrays(*[np.asarray(x, float) for x in v]), -1)
def mixq(K, t):
    """from one way of holding it to the next: K = [(t, quaternion)...], softly, resting at each"""
    o = np.broadcast_to(K[0][1], (len(t), 4)).copy()
    for (a, p), (b, q) in zip(K[:-1], K[1:]): o = slerp(o, np.broadcast_to(np.asarray(q), o.shape), s3(a, b, t))
    return o
def path(K, t):
    """places a hand goes through: [(t, x, y, z)...]"""
    return keys(K, t)
def arm(r, F, S, p, q, k, pole, o=None, w=30, wf=2.4, we=5, guess=True):
    """a hand has to be there (its fist, or o), turned like that, the elbow towards pole"""
    o = r.R.fist[S] if o is None else np.asarray(o, float); k = np.asarray(k, float); el = limb(r, ('uarm' + S, 'farm' + S, 'hand' + S), p - rotv(q, np.broadcast_to(o, p.shape)), q, pole, np.convolve(np.pad(k, 12, 'edge'), np.hanning(25) / np.hanning(25).sum(), 'valid')) if guess else None
    return lambda F: (F.pin('hand' + S, o, p, k, w), F.face('hand' + S, q, k, wf), el is not None and F.pin('farm' + S, [0, 0, 0], el, k, we))
def stand(r, name='m_idle_neutral_01', a=.5): r.lay(name, [(a, 0), (a + r.t[-1], r.t[-1])], (a, 0, 0, 0)); return r
# ---- Zach. he sits on the third step, his feet two steps down. his camera is strapped to his right hand
SEAT, STEP, SIT = .45, .15, 5.6; HIPS = np.array([0, SEAT + .108, -.01]); CAM = np.array([.068, .01, .055]); LAP = np.array([.0, .575, .505]); LAPQ = qm(RY(.30), qm(RX(.34), RZ(-.12))); SITS = 'm_sit_chair_idle_waiting_02'
def legs(r, F, k=1.):
    for S, x, z, t in (('L', .165, .735, .16), ('R', -.150, .700, -.20)):
        q = np.broadcast_to(RY(t), (r.n, 4)); toe = np.broadcast_to(np.array([x, STEP + .012, z]), (r.n, 3)); limb(r, ('thigh' + S, 'shin' + S, 'foot' + S), toe - rotv(q, np.broadcast_to(r.R.off[IX['toe' + S]] + [0, 0, .02], (r.n, 3))), q, [.34 if S == 'L' else -.34, .9, .5], np.full(r.n, k)); r.q[:, IX['toe' + S]] = [0, 0, 0, 1]
        F.append((S, toe, q))
def lean(r, K): return r.bend('hips', [(t, a * .4, 0, 0) for t, a in K]).bend('spine', [(t, a * .6, 0, 0) for t, a in K])
def camera(r, c, q):
    """the camera is there: where his hands are. gives both"""
    qr = qm(q, np.broadcast_to(RX(-1.5), q.shape)); ql = qm(q, np.broadcast_to(qm(RZ(.95), RX(-1.30)), q.shape)); return (c - rotv(q, np.broadcast_to(CAM, c.shape)), qr), (c + rotv(q, np.broadcast_to(np.array([.040, -.050, .085]), c.shape)), ql)
def sat(r, say, c, q, k, elbows, smooth=.14, high=None):
    L = []; legs(r, L); (pr, qr), (pl, ql) = camera(r, c, q); hi = np.zeros(r.n) if high is None else high; po = lambda s_: un(np.array([s_ * .55, -.45, -.25]) * (1 - hi)[:, None] + np.array([s_ * .42, -1., .12]) * hi[:, None]); A = [arm(r, None, 'R', pr, qr, np.ones(r.n), po(-1), o=(0, 0, 0), we=.1), arm(r, None, 'L', pl, ql, k, po(1), we=.1)]; F = r.fit(smooth=smooth, hips=12, stiff=STILL)
    for S, toe, q_ in L: F.pin('toe' + S, [0, 0, .02], toe, 1., 40); F.face('foot' + S, q_, 1., 3)
    for a in A: a(F)
    # the elbows on his thighs, a hand's breadth above the knees
    P = r.X(); D = acc(r.q)
    for S in 'LR': hp, kn = P[:, IX['thigh' + S]], P[:, IX['shin' + S]]; up = un(np.array([0, 1., -.25])); F.pin('farm' + S, [0, 0, 0], hp + (kn - hp) * .80 + up * .098 + [(.012 if S == 'L' else -.012), 0, 0], elbows, 14)
    r.solve(12, say); say and F.tell(r.t); return r
def sway(r, k=.5): P = r.X(); m = (P[:, IX['chest']]); return (m - m.mean(0)) * k
def sit(say=False):
    r = loop(SITS, 'zach', SIT, SIT + 7.0, .9, (SIT, 0, HIPS[2], 0), y=HIPS[1]); r.h[:] = HIPS + (r.h - r.h.mean(0)) * .5; lean(r, [(0, -.16)]); aim(r, [(0, .0, -.06, .85)]); d = sway(r, .55); sat(r, say, LAP + d, qm(np.broadcast_to(LAPQ, (r.n, 4)), RX(d[:, 2] * 1.2)), np.ones(r.n), np.ones(r.n)); r.grip((0, 1.1, 1.5)); return r
def down(say=False):
    T = 3.1; r = Reel('zach', T); r.lay(SITS, [(2.2, 0), (2.7, .7), (3.6, 1.45), (SIT, T)], (SIT, 0, HIPS[2], 0), y=HIPS[1]); h = r.h - r.h[-1:]; r.h[:] = HIPS + h * .6; lean(r, [(0, .05), (.8, .05), (2.6, -.16)]); aim(r, [(0, 0, .02, .9), (.5, 0, .04, .9), (1.1, .02, .30, .9), (1.7, .02, .25, .85), (2.5, 0, -.06, .85)])
    P = r.X(); D = acc(r.q); hq = D[:, IX['head']]; eye = P[:, IX['head']] + rotv(hq, np.broadcast_to(np.array([-.089, .008, .290]), (r.n, 3))); e = sit(); i = IX['handR']; De = acc(e.q); Pe = e.X(); qe = qm(De[0, i], RX(1.5)); ce = Pe[0, i] + rotv(qe, CAM); u, v = s3(.35, 1.35, r.t), s3(1.35, 2.75, r.t); mid = np.array([-.03, .84, .40]); mq = qm(RY(.18), RX(.22)); c = eye + (mid - eye) * u[:, None]; c = c + (ce - c) * v[:, None]; c[:, 2] += .05 * np.sin(PI_ * u); q = slerp(slerp(hq, np.broadcast_to(mq, hq.shape), u), np.broadcast_to(qe, hq.shape), v)
    sat(r, say, c, q, np.ones(r.n), s3(1.7, 2.6, r.t) * (r.t > 1.7), high=1 - s3(1.5, 2.5, r.t)); r.grip((0, 1.1, 1.5)); return r
# ---- Tess waves back
def wave(say=False):
    T = 2.7; r = Reel('tess', T); r.lay('f_idle_neutral_01', [(.5, 0), (.5 + T, T)], (.5, 0, 0, 0)); r.lay('f_wave_01', [(.42, 0), (3.12, T)], (.42, 0, 0, 0), fade=.25, out=.5, only=UPPER); F = r.fit(smooth=.15); feet(r, F); r.grip((0, .6, .6), (.4, .6, .3), (.9, .6, .12), (1.8, .6, .12), (2.3, .6, .6)); r.solve(5, say); return r
# ---- Dell. he stands at his door with the key in the lock
DOOR, KNOB, TURNED, NOW = (10.52, -31.10), np.array([-.215, 1.0, .442]), (10.56, -31.12), 2.60; KEYQ = qm(RY(.22), RX(-PI_ / 2 + .10))
def key(r, tw, pull, k): q = qm(np.broadcast_to(KEYQ, (r.n, 4)), RY(tw)); p = KNOB + np.array([.02, .005, -1.]) * np.asarray(pull)[:, None]; return arm(r, None, 'R', p, q, k, un(np.array([-.45, -.85, -.25])), we=3)
def lock(say=False):
    r = loop('m_idle_neutral_02', 'dell', 2.0, 9.5, 1., (2.0, 0, 0, 0)); t = r.t; tw = -.75 * (s3(1.0, 1.35, t) - s3(1.75, 2.2, t)) + .55 * (s3(3.6, 3.9, t) - s3(4.5, 5.0, t)) ; pull = .022 * np.sin(PI_ * np.clip((t - 2.45) / .8, 0, 1)) ** 2 * np.sin((t - 2.45) * 24); r.bend('chest', [(0, .07, 0, 0)]); aim(r, [(0, -.38, .42, .9), (2.2, -.38, .42, .9), (3.0, -.32, .36, .9), (5.6, -.40, .44, .9), (r.t[-1], -.38, .42, .9)]); a = key(r, tw, pull, np.ones(r.n)); F = r.fit(smooth=.12, stiff=STILL, hips=6); feet(r, F); a(F); r.grip((0, 1.35, 1.7)); r.solve(10, say); say and F.tell(r.t); return r
def turn(say=False):
    T = 2.6; r = Reel('dell', T); D, h, f = whole('m_turn_left_180', 'dell'); all_ = float(np.unwrap(yaw(D))[-1] - yaw(D)[0]); y = np.unwrap(yaw(D)); tt = np.linspace(0, 2.43, 60); dt = .17; K = [(0., 0.)] + [(float(a + dt), float((np.interp(a * f, np.arange(len(y)), y) - y[0]) / all_ * (NOW - all_))) for a in tt]; a0 = (-.0, .0); r.lay('m_turn_left_180', [(0, 0), (0.0001, dt), (2.43, T)], (0, *a0, 0), turn=K); l = lock(); i = Reel('dell', .4); w = 1 - s3(.05, .75, r.t)
    for b in UPPER: r.q[:, IX[b]] = slerp(r.q[:, IX[b]], np.broadcast_to(l.q[0, IX[b]], (r.n, 4)), w * (1. if b[-1] in 'LR' else .9))
    x = TURNED[0] - DOOR[0], -(TURNED[1] - DOOR[1]); e = r.h[-1, [0, 2]]; r.h[:, [0, 2]] += (np.array(x) - e) * s3(.3, 1.9, r.t)[:, None]; aim(r, [(0, -.38, .42, .9), (.25, .1, .30, .8), (.5, .6, .15, .5), (.9, 0, 0, 0)]); a = key(r, np.zeros(r.n), np.zeros(r.n), r.on((0, .16))); F = r.fit(smooth=.12, hips=3); [F.pin('toe' + S, [0, 0, .02], l.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), r.on((0, .12)), 40) for S in 'LR']; steps(r, F, .12, T, FLOOR, say=say); a(F); r.grip((0, 1.35, 1.7), (.18, 1.35, .9), (.6, 1.35, .6)); r.solve(10, say); say and (F.tell(r.t), print('ends', r.h[-1].round(3), yaw(acc(r.q))[-1].round(3), 'all', round(all_, 3))); return r
LEFT, FWD = np.array([np.cos(NOW), np.sin(NOW)]), np.array([np.sin(NOW), -np.cos(NOW)]); own = lambda x, y, h: np.array([(np.array([x, y]) - TURNED) @ LEFT, h - .6, (np.array([x, y]) - TURNED) @ FWD])
PANE, HIT = own(10.185, -31.540 + .008, 1.40), .60                   # the frame of the door, behind his left shoulder ; he hits it with the end of the flashlight
def knock(say=False):
    T = 1.9; r = stand(Reel('dell', T)); TAIL = TORCH + [0, 0, -.125]; b = r.pt('handL', TAIL); t = r.t; r.bend('chest', [(0, 0, 0, 0), (.34, .03, -.12, 0), (HIT, -.05, .42, .06), (.78, -.02, .26, .03), (1.5, 0, 0, 0)]); r.bend('hips', [(0, 0, 0, 0), (HIT, -.05, .16, 0), (1.5, 0, 0, 0)]); r.shift([(0, 0, 0, 0), (.34, 0, 0, .01), (HIT, .012, -.006, -.045), (.9, .006, -.003, -.02), (1.5, 0, 0, 0)]); aim(r, [(0, 0, .02, 0), (.3, -.04, .03, .9), (1.0, -.04, .03, .9), (T, 0, 0, 0)])
    hb = acc(r.q)[0, IX['handL']]; p = path([(0, *b[0]), (.10, *b[0]), (.36, .25, .90, .10), (HIT, *PANE), (HIT + .05, *(PANE + [0, 0, .004])), (.80, *(PANE + [.03, .0, .17])), (1.35, *b[0]), (T, *b[0])], t); w1, w2 = qm(RY(.05), RX(-.38)), qm(RY(.10), RX(.52)); q = mixq([(0, hb), (.08, hb), (.35, w1), (.38, w1), (HIT - .03, w2), (.70, w2), (1.35, hb)], t)
    a = arm(r, None, 'L', p, q, r.on((.14, 1.2)), un(np.array([.62, -.55, -.55])), o=TAIL, we=.6, wf=1.6); F = r.fit(smooth=.085, stiff=STILL, hips=3.5); feet(r, F); a(F); r.grip((0, 1.4, .6)); r.solve(10, say); say and F.tell(r.t); return r
# ---- the batteries. TORCH: how it lies in his left hand, LENS: its thick end, which comes off. Q up: the lens points at the ceiling
TORCH, LENS = np.array([-.028, -.092, .02]), np.array([-.028, -.092, .125]); OFFER = np.array([-.045, 1.115, .500]); OFFERQ = qm(RY(.12), qm(RZ(-1.15), RX(-PI_ / 2 + .12))); UPQ = qm(RY(-.62), RX(-PI_ / 2 - .10)); POUR = qm(RZ(1.95), UPQ); CUP = np.array([-.115, .985, .315]); CUPQ = qm(RY(.75), qm(RZ(1.25), RX(-PI_ / 2 + .05)))
def cells(say=False):
    T = 5.0; r = stand(Reel('dell', T)); t = r.t; D0 = acc(r.q); ha, hb = D0[0, IX['handL']], D0[0, IX['handR']]; r.lay('13_07', [(.25, 0), (.62, .45), (1.1, .9), (3.2, 2.6), (3.35, 2.9)], (.25, 0, 0, 0), fade=.4, out=.5, only=['spine', 'mid', 'chest', 'neck', 'head']); aim(r, [(0, 0, 0, 0), (.3, 0, .2, .6), (.6, .0, .50, .9), (3.5, -.05, .52, .9), (4.0, 0, .05, .7), (T, 0, .05, .6)])
    bl, br = r.pt('handL', TORCH), r.pt('handR', r.R.fist['R']); up = np.array([.015, 1.075, .315]); pour = CUP + [.0, .075, .0]
    ql = mixq([(0, ha), (.08, ha), (.72, UPQ), (2.62, UPQ), (3.0, POUR), (3.50, POUR), (4.25, ha)], t); ql = qm(RZ(.10 * np.sin((t - 3.0) * 30) * np.sin(PI_ * np.clip((t - 3.0) / .42, 0, 1))), ql); off = rotv(ql, np.broadcast_to(LENS - TORCH, (r.n, 3))); le = path([(0, 0, 0, 0), (2.62, 0, 0, 0), (3.0, 1, 1, 1), (3.5, 1, 1, 1), (3.9, 0, 0, 0)], t); tip = pour - off; pl = path([(0, *bl[0]), (.08, *bl[0]), (.72, *up), (2.62, *up), (3.0, *up), (3.5, *up), (4.25, *bl[-1]), (T, *bl[-1])], t); pl = pl + (tip - pl) * le; tw = .62 * np.interp(t, [0, .95, 1.35, 1.55, 1.95, 2.15, 2.5, T], [-1, -1, 1, -1, 1, -1, 1, 1]); tw = np.convolve(np.pad(tw, 7, 'edge'), np.hanning(15) / np.hanning(15).sum(), 'valid')
    lens = pl + off; OVER = qm(RY(.95), qm(RZ(-1.25), RX(-PI_ / 2 - .05))); qr = qm(RY(tw * r.on((.9, 2.58))), np.broadcast_to(OVER, (r.n, 4))); qr = mixq([(0, hb), (.1, hb), (.85, OVER)], t) * 0 + np.where((t < .9)[:, None], mixq([(0, hb), (.1, hb), (.88, qm(RY(-.62), OVER))], t), np.where((t < 2.5)[:, None], qr, mixq([(2.5, qm(RY(.62), OVER)), (2.53, qm(RY(.62), OVER)), (2.95, CUPQ), (3.5, CUPQ), (4.15, OFFERQ)], t)))
    w = s3(.12, .88, t)[:, None]; pr = br[:1] * (1 - w) + (lens + [0, .012, 0]) * w; pr[:, 1] += .03 * np.sin(PI_ * w[:, 0]); g = s3(2.52, 2.95, t)[:, None]; pr = pr * (1 - g) + CUP * g; g = s3(3.5, 4.2, t)[:, None]; pr = pr * (1 - g) + OFFER * g; re = np.interp(t, [0, 1.35, 1.45, 1.55, 1.95, 2.05, 2.15, T], [0, 0, 1, 0, 0, 1, 0, 0]); pr[:, 1] += .012 * np.convolve(np.pad(re, 4, 'edge'), np.hanning(9) / np.hanning(9).sum(), 'valid')
    A = [arm(r, None, 'L', pl, ql, r.on((.1, 4.2)), un(np.array([.62, -.75, -.25])), o=TORCH, we=4), arm(r, None, 'R', pr, qr, r.on((.14, T)), un(np.array([-.62, -.75, -.25])), we=4)]; F = r.fit(smooth=.085, stiff=STILL, hips=5); feet(r, F); [a(F) for a in A]
    r.grip((0, 1.35, .6), (.5, 1.35, .6), (.86, 1.35, 1.25), (1.35, 1.35, 1.25), (1.45, 1.35, .9), (1.55, 1.35, 1.25), (1.95, 1.35, 1.25), (2.05, 1.35, .9), (2.15, 1.35, 1.25), (2.5, 1.35, 1.25), (2.9, 1.35, .75), (3.4, 1.35, .75), (3.7, 1.35, 1.5), (T, 1.35, 1.5)); r.solve(12, say); say and F.tell(r.t); return r
def offer(say=False):
    r = loop('m_idle_neutral_01', 'dell', .5 + 5.0, .5 + 8.6, .8, (.5, 0, 0, 0)); c = cells(); d = r.pt('chest'); d = (d - d.mean(0)) * .6; aim(r, [(0, 0, .05, .6)]); q = np.broadcast_to(OFFERQ, (r.n, 4)); a = arm(r, None, 'R', OFFER + d, q, np.ones(r.n), un(np.array([-.62, -.75, -.25])), we=4); F = r.fit(smooth=.12, stiff=STILL, hips=5); [F.pin('toe' + S, [0, 0, .02], c.pt('toe' + S, [0, 0, .02])[:1] * np.ones((r.n, 1)), 1., 40) for S in 'LR']; a(F); r.grip((0, 1.35, 1.5)); r.solve(8, say); say and F.tell(r.t); return r
def gives(say=False):
    T = 2.4; r = stand(Reel('dell', T)); o = offer(); t = r.t; b = r.pt('handR', r.R.fist['R']); hb = acc(r.q)[0, IX['handR']]; e = o.pt('handR', r.R.fist['R'])[0]; aim(r, [(0, 0, .05, .6), (.35, -.05, .34, .8), (1.0, -.05, .30, .8), (1.7, 0, 0, 0)]); p = path([(0, *e), (.12, *e), (.42, *(e + [0, -.012, .004])), (.66, *(e + [0, .004, 0])), (1.55, *b[-1]), (T, *b[-1])], t); q = mixq([(0, OFFERQ), (.1, OFFERQ), (.40, qm(RZ(-.25), OFFERQ)), (.7, qm(RZ(-.25), OFFERQ)), (1.55, hb)], t); a = arm(r, None, 'R', p, q, r.on((0, 1.3)), un(np.array([-.62, -.75, -.25])), we=4); F = r.fit(smooth=.1, stiff=STILL, hips=5); feet(r, F); a(F); r.grip((0, 1.35, 1.5), (.28, 1.35, 1.45), (.46, 1.35, .25), (.9, 1.35, .25), (1.5, 1.35, .6)); r.solve(10, say); say and F.tell(r.t); return r
# ---- Josie holds out her hand, palm up, and closes it round them. she stands here, and looks at him
JO = (11.05, -30.29); D_ = np.array(TURNED) - JO; JYAW = float(np.arctan2(D_[0], -D_[1])); JL, JF = np.array([np.cos(JYAW), np.sin(JYAW)]), np.array([np.sin(JYAW), -np.cos(JYAW)]); W_ = np.array(TURNED) + LEFT * OFFER[0] + FWD * OFFER[2] - JO; PALM_ = np.array([W_ @ JL - .004, OFFER[1] - .088, W_ @ JF + .004]); PALMQ = qm(RY(-.22), qm(RZ(1.42), RX(-PI_ / 2 + .06))); GETS = 1.50
def takes(say=False):
    T = 4.0; r = stand(Reel('josie', T), 'f_idle_neutral_01'); t = r.t; b = r.pt('handR', r.R.fist['R']); hb = acc(r.q)[0, IX['handR']]; aim(r, [(0, 0, 0, 0), (.4, 0, .30, .85), (1.7, 0, .36, .9), (2.3, -.05, .46, .9), (2.9, 0, .02, .7), (T, 0, 0, 0)]); near = np.array([-.035, 1.085, .285]); p = path([(0, *b[0]), (.10, *b[0]), (.92, *PALM_), (GETS, *(PALM_ - [0, .004, 0])), (GETS + .08, *(PALM_ - [0, .016, 0])), (GETS + .35, *PALM_), (2.35, *near), (2.65, *near), (3.5, *b[-1]), (T, *b[-1])], t); q = mixq([(0, hb), (.1, hb), (.9, PALMQ), (1.9, PALMQ), (2.4, qm(RY(.35), qm(RZ(.95), RX(-PI_ / 2 - .25)))), (2.7, qm(RY(.35), qm(RZ(.95), RX(-PI_ / 2 - .25)))), (3.5, hb)], t); a = arm(r, None, 'R', p, q, r.on((.16, 3.3)), un(np.array([-.55, -.80, -.20])), we=4); F = r.fit(smooth=.09, stiff=STILL, hips=5); feet(r, F); a(F)
    r.grip((0, .6, .6), (.5, .6, .35), (.9, .6, .42), (GETS, .6, .42), (GETS + .30, .6, 1.35), (3.2, .6, 1.35), (3.8, .6, .8)); r.solve(10, say); say and F.tell(r.t); return r
if __name__ == '__main__':
    import time
    ST = [((-.6, .6, -.20), (.6, .6, -.20)), ((-.3, .45, -.2), (-.3, .45, .15)), ((-.3, .45, .15), (-.3, .30, .15)), ((-.3, .30, .15), (-.3, .30, .50)), ((-.3, .30, .50), (-.3, .15, .50)), ((-.3, .15, .50), (-.3, .15, .85)), ((-.3, .15, .85), (-.3, 0, .85))]
    for n in sys.argv[1:] or ['sit', 'down', 'wave', 'lock', 'turn', 'knock', 'cells', 'offer', 'gives', 'takes']:
        a = time.time(); r = globals()[n](True); print(n, round(time.time() - a, 1), 's'); D = acc(r.q); P = r.R.fk(D, r.h)
        def L_(i):
            o = []; hr, hl = IX['handR'], IX['handL']
            if n in ('sit', 'down'): q = qm(D[i, hr], RX(1.5)); c = P[i, hr] + rotv(q, CAM); o = ST + [(c + rotv(q, np.array([0, 0, -.13])), c + rotv(q, np.array([0, 0, .2]))), (c + rotv(q, np.array([0, -.06, 0])), c + rotv(q, np.array([0, .12, 0])))]
            elif r.who == 'dell': o = [(P[i, hl] + rotv(D[i, hl], TORCH + [0, 0, -.13]), P[i, hl] + rotv(D[i, hl], TORCH + [0, 0, .12]))] + ([((-.8, h, .535), (.8, h, .535)) for h in (0, .74, 1.0)] if n in ('lock', 'turn') else []) + ([((PANE[0] - .03, 0, PANE[2] - .03), (PANE[0] - .03, 2, PANE[2] - .03))] if n == 'knock' else [])
            elif n == 'takes': o = [(PALM_ - [.04, 0, 0], PALM_ + [.04, 0, 0])]
            return o
        sheet(r, 'o_d_' + n + '.png', np.linspace(0, r.t[-1], 24), L_, 12, (160, 220), ('side', 'front'), lambda t: (0, .62, .2) if n in ('sit', 'down') else (0, .87, .1), 1.7 if n in ('sit', 'down') else 2.0)
