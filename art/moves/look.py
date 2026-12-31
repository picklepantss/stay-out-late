import sys, numpy as np; from bvh import *
# where the hands are, second by second: height over the hips and how far in front, L and R; hips drift
for f in sys.argv[1:]:
    O, P, yaw, s = turn(f, face=.5); n = len(yaw); H = P['Hips']; r = []; Y = rx(-yaw, 'Y')
    for t in range(0, n, 60):
        l, q = [(Y[t] @ (P[k][t] - H[t])) for k in ('LeftHand', 'RightHand')]; r.append('%d/%d' % (l[1] * 100, q[1] * 100))
    v = np.linalg.norm(np.diff(H[::60, [0, 2]], axis=0), axis=1) * 2; print(f, '%.1fs' % (n / 120), ' '.join(r)[:900], '| v', ' '.join('%.1f' % x for x in v)[:260])
