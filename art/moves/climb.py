"""climb.py: Tess climbs out of her window. 'ledge-climb-up' (mesh2motion, CC0), from where she leans over the edge to where she squats on it.
the edge is her window sill. fingertips and shoes lie on the sill and do not slide; belly: her thighs stay out of her own stomach (the recording was made for somebody thinner)
it is seen from the lawn, where the porch roof is in front of everything below the sill. so legs=0: her legs move as the animator made them and a knee goes through the wall down there, where nobody can look.
legs=80 takes them over the wall instead, and that is what looked wrong from close up: it twists her legs and pushes a thigh up into her stomach"""
import sys, json; import clm2; from clm2 import *; import fit
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1)); A, B, SILLZ = .55, 2.2, .02
def tips(q, h):
    """where the tips of her middle fingers are"""
    D = acc(q[:, :NB]); P = R.fk(D, h); o = {}
    for S in 'LR':
        r, p, last = D[:, IX['hand' + S]], P[:, IX['hand' + S]], 'hand' + S
        for i in (1, 2, 3): b = f'middle{i}{S}'; p = p + rotv(r, R.W[b] - R.W[last]); r = qm(r, q[:, NB + pack.HAND.index(b)]); last = b
        o[S] = p + rotv(r, (R.W['middle3' + S] - R.W['middle2' + S]) * .8)
    return o, P
FLOORED = boxes(WALL + [(-3, 3, 4.41, 6, -.11, -.03, '-y-z+z')] + EDG, ROOF + LW)
def climb(edge=-.33, stiff={}, hips=3., smooth=.18, legs=80., n=20, say=True, tip=.008, floor=False, thick=.012, over=(.18, .54), arc=.022, fingers=.045, belly=None, back=None, grip=30.):
    clm2.A, clm2.B = A, B; q0, h0 = raw(edge); t = np.arange(len(q0)) / HZ; F = Fit(R, q0[:, :NB], h0, HZ, hips=hips, smooth=smooth, stiff=stiff); on = lambda a, b, e=.10: ss((t - a + e) / e) * ss((b + e - t) / e); T, P0 = tips(q0, h0); D0 = acc(q0[:, :NB]); a = A - .87
    for S in 'LR':
        # her fingertips: they hold the inner edge first, go over to the top of the sill close above the wood while she pushes herself up, and lie there until she squats (.80, counted from .87 of the recording)
        w, f = P0[:, IX['hand' + S]], T[S]; k = (t + a > .40) & (t + a < .76); i0 = int(round(over[0] * HZ)); u = ss((t - over[0]) / (over[1] - over[0])); go = np.stack([f[i0, 0] + (f[k, 0].mean() - f[i0, 0]) * u, np.maximum(f[i0, 1], SILL) * (1 - u) + (SILL + tip) * u + arc * np.sin(np.pi * u) ** 2, f[i0, 2] + (SILLZ - f[i0, 2]) * u], -1)
        on_ = on(over[0], .79 - a); F.pin('hand' + S, [0, 0, 0], w - f + go, on_, 30); F.face('hand' + S, D0[:, IX['hand' + S]], on_, 2)
    for S, at_ in (('R', .66), ('L', 1.10)):
        i = IX['toe' + S]; m = t + a >= at_; to = np.broadcast_to(P0[m, i].mean(0), P0[:, i].shape).copy(); to[:, 1] = SILL + R.W['toe' + S][1] + .004; to[:, 2] = np.minimum(to[:, 2], .07); F.pin('toe' + S, [0, 0, 0], to, on(at_ - a, 9), 30)
    F.keep(LEGS, FLOORED if floor else PLACE, legs); F.keep(TB, PLACE); F.keep(SEAT, PLACE, legs); F.apart(*own(WHO)[:2])
    if thick: F.apart([(x + S, o, r) for S in 'LR' for x, o, r in (('farm', (0, -.06, 0), .045), ('farm', (0, -.14, 0), .04), ('farm', (0, -.20, 0), .035), ('hand', (0, -.03, 0), fingers), ('hand', (0, -.09, 0), fingers))], [(x + S, o, r + thick) for S in 'LR' for x, o, r in (('thigh', (0, -.22, 0), .07), ('thigh', (0, -.30, 0), .066), ('thigh', (0, -.38, .01), .062), ('shin', (0, -.06, 0), .055))])
    if belly is not None: F.apart([(x + S, (0, y, 0), r) for S in 'LR' for x, y, r in (('thigh', -.22, .07), ('thigh', -.30, .066), ('thigh', -.38, .062), ('shin', -.02, .058), ('shin', -.10, .055), ('shin', -.18, .05), ('shin', -.26, .046))], [(b, c, r - belly) for b, c, r in own(WHO)[1] if b in ('spine', 'mid', 'chest')])
    r, D, h = F.run(n); q = q0.copy(); q[:, :NB] = r
    if say:
        tell(f'edge {edge} hips {hips} smooth {smooth}', q, h); print('   bent (most, usually):', bent(q, q0)); print('   hips moved', np.abs(h - h0).max(0).round(3), 'pins off', round(F.err * 1000), 'mm, still inside', round(F.worst * 1000), 'mm')
        T1, P = tips(q, h); J = lambda X: np.linalg.norm(np.diff(X, n=2, axis=0), axis=-1).max() * HZ * HZ; print('   hardest jolt now/before:', {n: (round(float(J(P[8:, IX[n]]))), round(float(J(P0[8:, IX[n]])))) for n in ('head', 'chest', 'hips', 'handL', 'handR', 'shinL', 'shinR', 'footL', 'footR')})
        for i in range(6, len(q), 3): print('   %4.2f' % t[i], 'tips', *[f"{(T1[S][i, 1] - SILL) * 100:5.1f} z{T1[S][i, 2]:+.2f}" for S in 'LR'], ' toes', *[f"{(P[i, IX['toe' + S], 1] - SILL) * 100:6.1f} z{P[i, IX['toe' + S], 2]:+.2f}" for S in 'RL'], ' head %.2f z%+.2f' % (P[i, IX['head'], 1], P[i, IX['head'], 2]), 'knees', *[f"{(P[i, IX['shin' + S], 1] - SILL) * 100:5.0f} z{P[i, IX['shin' + S], 2]:+.2f}" for S in 'RL'])
    return q, h
if __name__ == '__main__': climb()
