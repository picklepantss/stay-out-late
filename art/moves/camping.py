"""camping.py: what people at the camp do, made by animators, each of it whole (mesh2motion, CC0, and Rocketbox, MIT): sitting, squatting, sneaking, folded arms, a guitar. kept like everything in pack.py, so it fits anybody.
seen: middle of the seat is where somebody is put who sits"""
import numpy as np, pack, m2m, rig as RG; from rig import *
BODY_, HAND = pack.BODY, pack.HAND
def near(t0, q, t): return pack.near(t0, q, t)
def theirs(n, who, a=0, b=None):
    """one of mesh2motion's, as far as every bone has turned from the one it hangs on; hips in lengths of our leg, counted from standing"""
    D, H, hip = m2m.load(n, who, a, b); R = RG.rig(who); return np.concatenate([rel(D), m2m.fingers(D, H)], 1), (hip - [0, R.H, 0]) / R.H, D, H, hip
def still(q, h, loop):
    """recordings of somebody who sways begin and end nearly alike: what is left of the difference goes over the last half second"""
    if not loop: return q, h
    n = len(q); m = min(15, n // 4); k = np.zeros(n); k[-m:] = np.linspace(0, 1, m + 1)[1:] ** 2 * (3 - 2 * np.linspace(0, 1, m + 1)[1:]); d = (q[-1] * q[0]).sum(-1, keepdims=True); e = q[0] * np.where(d < 0, -1, 1); q = q * (1 - k[:, None, None]) + e * k[:, None, None]; return q / np.linalg.norm(q, axis=-1, keepdims=True), h * (1 - k[:, None]) + h[0] * k[:, None]
def put(P, name, q, h, fps0=30, loop=1, fps=15, feet=None, centre=False):
    T = (len(q) - 1) / fps0; n = int(round(T * fps)) + 1; t0 = np.arange(len(q)) / fps0; t = np.linspace(0, T, n); q = near(t0, q, t); h = np.stack([np.interp(t, t0, h[:, c]) for c in range(3)], 1); q = q * np.where(q[..., 3:] < 0, -1, 1)
    if centre: h = h - [h[:, 0].mean(), 0, h[:, 2].mean()]
    on = np.ones((n, 2)) if feet is None else feet; ff = 2; g = q[::ff, len(BODY_):, :3]; P.c[name] = [P.body(np.concatenate([q[:, :len(BODY_), :3].reshape(n, -1), h / 2, on], 1)), n, int(loop), round((n - 1) / T, 4), P.hands(g.reshape(len(g), -1)), len(g), ff]
def of_m2m(P, name, src, who, a=0, b=None, loop=1, fps=15, centre=False): q, h, *_ = theirs(src, who, a, b); q, h = still(q, h, loop); put(P, name, q, h, 30, loop, fps, centre=centre)
def of_rb(P, name, src, a=0, b=None, loop=1, fps=10, centre=False):
    q, p, f = pack.load(src); o = pack.turned(q, src[0]); L = pack.LEGH[src[0]]; h = (p[:, 0] - [0, L, 0]) / L; i0 = int(a * f); i1 = len(o) if b is None else int(b * f) + 1; o, h = o[i0:i1], h[i0:i1]; o, h = still(o, h, loop and (a or b is not None)); put(P, name, o, h, f, loop, fps, centre=centre)
def gait(P, name, src, who, v=None):
    """one whole stride, begun when the left heel comes down, walking on the spot"""
    R = RG.rig(who); D, H, hip = m2m.load(src, who); n0 = len(D); q, f, h, v = m2m.walk(D, H, hip, who, 3, v); L = (len(q) - 1) // 3; i = slice(L, 2 * L); W = R.fk(q, h); toe = W[:, [IX['toeL'], IX['toeR']]]; foot = W[:, [IX['footL'], IX['footR']]]; sp = np.linalg.norm(np.gradient(toe, axis=0), axis=-1) * 30; on = (sp < max(.35, .35 * v)) & (toe[..., 1] < toe[..., 1].min(0) + .035)
    on = np.stack([pack.calm(on[i][:, k]) for k in (0, 1)], 1); k = next(j for j in range(L) if on[j, 0] and not on[j - 1, 0]); go = v * L / 30; z = h[:, 2] - v * np.arange(len(h)) / 30; h = np.stack([h[:, 0], h[:, 1] - R.H, z], 1)[i]; h[:, 2] -= (foot[i][:, :, 2] - (v * np.arange(len(q)) / 30)[i][:, None]).mean(); r = np.concatenate([rel(q), m2m.fingers(q, f)], 1)[i]; r, h, on = np.roll(r, -k, 0), np.roll(h, -k, 0), np.roll(on, -k, 0); r = r * np.where(r[..., 3:] < 0, -1, 1)
    g = r[:, len(BODY_):, :3].mean(0, keepdims=True); P.w[name] = [P.body(np.concatenate([r[:, :len(BODY_), :3].reshape(L, -1), h / R.H / 2, on.astype(float)], 1)), L, round(go / R.H, 4), 30.0, P.hands(g.reshape(1, -1))]; print(f'{name:18} {L} frames, stride {go:.2f} m, {v:.2f} m/s, down', ''.join('L' if a and not b else 'R' if b and not a else '2' if a else '.' for a, b in on))
def guitar(P, name):
    """he sits and has it on his knee: legs and hips of somebody who sits back, the rest of somebody who plays"""
    a, h, *_ = theirs('guitar-playing', 'zach'); a, h = still(a, h, 1); q, p, f = pack.load('m_sit_chair_idle_relaxed_01'); o = pack.turned(q, 'm'); L = pack.LEGH['m']; j = int(3 * f); k = [i for i, n in enumerate(BODY_) if n == 'hips' or n[:-1] in ('thigh', 'shin', 'foot', 'toe')]; a = a.copy(); a[:, k] = o[j, k]; g = (p[j, 0] - [0, L, 0]) / L; put(P, name, a, np.broadcast_to(g, h.shape).copy(), centre=True)
def all_(P):
    for s, w in (('f', 'josie'), ('m', 'zach')):
        of_rb(P, s + '_crouch0', s + '_crouch_idle'); of_rb(P, s + '_crouchsay', s + '_crouch_gestic'); of_m2m(P, s + '_arms', 'idle-foldarms', w); of_m2m(P, s + '_floor', 'sit-ground-idle', w, centre=True); gait(P, s + '_sneak', 'walk-stealth', w)
        for n, x in dict(seat1='neutral_02', seat2='relaxed_01', seat3='waiting_01').items(): of_rb(P, f'{s}_{n}', f'{s}_sit_chair_idle_{x}', b=14, centre=True)
    of_m2m(P, 'f_seatsay', 'sitting-talking', 'tess', centre=True); of_rb(P, 'm_seat4', 'm_sit_chair_idle_nervous_01', b=14, centre=True); of_rb(P, 'm_laugh3', 'm_gestic_laugh_extreme', loop=0, fps=15); of_m2m(P, 'm_torch', 'idle-torch', 'zach'); guitar(P, 'm_guitar'); of_rb(P, 'm_cheer4', 'm_cheer_04', loop=0, fps=15); of_m2m(P, 'm_cheer1', 'cheer-one-arms', 'zach', centre=True); of_rb(P, 'f_seathair', 'f_sit_chair_idle_touch_hair', loop=0, centre=True); P.gait('m_run_fast_02', 'm_run_fast_02')
if __name__ == '__main__':
    import sys, choice, io, contextlib; P = pack.Pack()
    with contextlib.redirect_stdout(io.StringIO()): choice.fill(P)
    all_(P); P.write(sys.argv[1])
