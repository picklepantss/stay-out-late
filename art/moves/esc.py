"""esc.py out.bin : what can be seen of the way out of the window: Tess sits on the sill with her legs outside, gets up, and the jump off the porch roof. all of it made by animators (mesh2motion, CC0): sitting-idle, sitting-exit, jump-start, jump-land.
what is added is only where it happens: the slope under her feet, how low the sill is, and how something falls"""
import sys, json; from win import *; import win; from cut import own; HERS = own(WHO)[:2]; HERS = (HERS[0], [(b, c, r + .012) for b, c, r in HERS[1]])      # her own body, for her own hands: a little thicker, for the jacket and the jeans
SEAT, HIPS = .06, SILL + .095; G_ = 9.81
def ground_(q, hip, h0, k=None, top=lambda z: roof(z), slope=SL, w=8):
    """feet where the roof is, hips where h0 says, the legs give what that takes"""
    F = Fit(R, q[:, :NB], hip, HZ, hips=w, smooth=.10); D0 = acc(q[:, :NB]); P0 = R.fk(D0, hip); t = ax([1, 0, 0], np.array(np.arctan(slope))); k = np.ones(len(q)) if k is None else k
    for S in 'LR':
        i = IX['toe' + S]; a = P0[:, i].copy(); low = np.clip(1 - (a[:, 1] - np.percentile(a[:, 1], 5)) / .10, 0, 1); to = a.copy(); to[:, 1] += top(a[:, 2]); ww = (.25 + .75 * low) * k; F.pin('toe' + S, [0, 0, 0], to, ww, 40); F.face('foot' + S, qm(np.broadcast_to(t, D0[:, i - 1].shape), D0[:, i - 1]), ww, 6)
    F.h0 = h0; F.apart(*HERS); r, D, h = F.run(8); o = q.copy(); o[:, :NB] = r; print('   feet off by', round(F.err * 1000, 1), 'mm, hips from where they should be', np.abs(h - h0).max(0).round(3)); return shod(o, h, top)
def seat(n):
    q, h, _ = quat(n); h = at(h, 0, 0, SEAT + .26); zf = .26 + SEAT + .26; k = (.79 + roof(zf) - HIPS) / (.79 - .51); h0 = h.copy(); h0[:, 1] = HIPS + (h[:, 1] - .51) * k; return ground_(q, h, h0)
OFF, UP0, ZR, ZL, XL = 2.6, 1.55, 2.34, 3.62, -.06      # she lets go of the roof (picture), how fast up (m/s), where she stands on the roof, where on the lawn
def leap(say=True):
    qa, ha, _ = quat('jump-start'); qb, hb, _ = quat('jump-land'); base = roof(ZR - .11); y0 = ha[8, 1]; drop = base + y0 - (hb[0, 1] + LAWN); T = (UP0 + np.sqrt(UP0 ** 2 + 2 * G_ * drop)) / G_; n = int(round(OFF + T * HZ)); i = np.arange(n + 1)
    tau = np.maximum(i - OFF, 0) / HZ; tau = tau * T / tau[-1]; e = UP0 * tau - G_ / 2 * tau ** 2; ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    k = ss(n - 11, n, i); q = qa[i] * np.where((qa[i] * qb[0]).sum(-1, keepdims=True) < 0, -1, 1); q = q * (1 - k[:, None, None]) + qb[0] * k[:, None, None]; q /= np.linalg.norm(q, axis=-1, keepdims=True); h = ha[i] * (1 - k[:, None]) + hb[0] * k[:, None]
    far = (ZL + hb[0, 2]) - (ZR + ha[8, 2]); v = far / T; go = np.where(i <= 1, 0, v * tau); h = h + np.stack([XL * tau / T, e, ZR + go], 1); h[:, 1] += base + (LAWN - 0) * k * 0
    # while she still stands there: feet on the slope
    m = 7; w = np.clip(1 - (i[:m] - 2.0) / 1.5, 0, 1); flat = ha[:m] + [0, 0, ZR]; o, hh = ground_(qa[:m], flat, h[:m], w); q[:m], h[:m] = o, hh
    # and the shoes push against the roof, not into it
    j = 12; q[:j], h[:j] = shod(q[:j], h[:j], roof)
    F = Fit(R, qb[:, :NB], hb, HZ, hips=30., smooth=.10); F.apart(*HERS); qb = np.concatenate([F.run(8)[0], qb[:, NB:]], 1); qb, hb = shod(qb, hb, lambda z: 0 * z)
    hb = hb + [XL, LAWN, ZL]; q = np.concatenate([q, qb[1:]]); h = np.concatenate([h, hb[1:]])
    if say: P_ = R.fk(acc(q[:, :NB]), h); print('leaves', round(OFF / HZ, 2), 'lands', round(n / HZ, 2), 's; in the air', round(T, 2), 'speed down', round(G_ * T - UP0, 1), 'm/s, forward', round(v, 2)); [print('  ', j, 'hips', h[j].round(2).tolist(), 'toeL', P_[j, IX['toeL']].round(2).tolist(), 'toeR', P_[j, IX['toeR']].round(2).tolist()) for j in [0, 1, 2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 24, 27, n - 2, n - 1, n, n + 1, n + 2, n + 4, n + 6, n + 10]]
    return q, h, n
if __name__ == '__main__':
    V = takes.every(takes.ALL); P = pack.Pack(); [P.take(takes.split(s)[2], *v[0], it=v[1]) for s, v in zip(takes.ALL, V)]; L = all_(P)
    for k, n in (('seat', 'sitting-idle'), ('getup', 'sitting-exit')): q, h = seat(n); put(P, L, 'tess_' + k, q, h); F = R.fk(acc(q[:, :NB]), h); print(k, 'hips', h[[0, -12, -1]].round(3).tolist(), 'head', F[[0, 12, -12], IX['head']].round(2).tolist(), 'toes', F[[0, -12], IX['toeL']].round(3).tolist())
    import climb as CL; q, h = CL.climb(say=False, belly=.02, legs=0.); put(P, L, 'tess_climb', q, h)
    # Josie: one step back
    D, H, hip = m2m.load('walk-backwards', 'josie'); q, f, h, v = m2m.walk(D, H, hip, 'josie', 2, -1.003); i = slice(7, 24); q, f, h = q[i], f[i], h[i]; h = h - [h[0, 0] * 0, 0, h[0, 2]]; put(P, L, 'josie_back', np.concatenate([rel(q), m2m.fingers(q, f)], 1), h); print('josie back', h[[0, -1]].round(2).tolist())
    q, h, n = leap(); put(P, L, 'tess_leap', q, h); L['lands'] = n / HZ
    with contextlib.redirect_stdout(io.StringIO()): choice.fill(P)
    P.write(sys.argv[1]); json.dump(L, open('/tmp/claude-0/s/117600526542/scratchpad/win/esc.json', 'w'))
