"""draw.py: stick figures with the place around them: from the side (z to the right) and from in front"""
import numpy as np; from PIL import Image, ImageDraw; from rig import *
LINKS = [(IX[n], UP[IX[n]]) for n in BODY if UP[IX[n]] >= 0]
def sheet(r, out, times, lines=(), cols=10, size=(230, 250), views=('side', 'front'), mid=None, span=2.3, balls=None):
    """lines: [((x,y,z),(x,y,z))...] the place. mid: what is in the middle (a function of time or a point), span: metres across"""
    D = acc(r.q); P = r.R.fk(D, r.h); W, H = size; rows = (len(times) + cols - 1) // cols; im = Image.new('RGB', (W * cols, H * rows * len(views)), (22, 24, 28)); d = ImageDraw.Draw(im)
    for n, t in enumerate(times):
        i = min(r.n - 1, int(round(t * 60))); c = np.array(mid(t) if callable(mid) else mid if mid is not None else P[i, 0])
        for vi, v in enumerate(views):
            ox, oy = n % cols * W, (n // cols * len(views) + vi) * H; k = W / span; f = (lambda p: (ox + W / 2 + (p[2] - c[2]) * k, oy + H / 2 - (p[1] - c[1]) * k)) if v == 'side' else (lambda p: (ox + W / 2 + (p[0] - c[0]) * k, oy + H / 2 - (p[1] - c[1]) * k)) if v == 'front' else (lambda p: (ox + W / 2 + (p[0] - c[0]) * k, oy + H / 2 + (p[2] - c[2]) * k))
            def ln(a, b, col, w):
                a, b = f(a), f(b)
                if all(ox - 200 < q[0] < ox + W + 200 and oy - 200 < q[1] < oy + H + 200 for q in (a, b)): d.line([a, b], col, w)
            for a, b in (lines(i) if callable(lines) else lines): ln(a, b, (210, 190, 90) if callable(lines) else (90, 92, 96), 2 if callable(lines) else 1)
            for a, b in LINKS: nm = BODY[a]; ln(P[i, a], P[i, b], (255, 150, 90) if nm[-1] == 'L' else (110, 170, 255) if nm[-1] == 'R' else (235, 235, 225), 3)
            for S in 'LR': h = IX['hand' + S]; ln(P[i, h], P[i, h] + rotv(D[i, h], r.R.tip[S]), (255, 200, 150) if S == 'L' else (170, 205, 255), 3); tt = IX['toe' + S]; ln(P[i, tt], P[i, tt] + rotv(D[i, tt], np.array([0, .012, .055])), (255, 200, 150) if S == 'L' else (170, 205, 255), 3); ff = IX['foot' + S]; ln(P[i, ff], P[i, ff] + rotv(D[i, ff], np.array([0, -.088, -.04])), (255, 200, 150) if S == 'L' else (170, 205, 255), 2)
            hd = f(P[i, IX['head']] + rotv(D[i, IX['head']], np.array([0, .09, 0.]))); ra = .112 * k; d.ellipse([hd[0] - ra, hd[1] - ra, hd[0] + ra, hd[1] + ra], outline=(235, 235, 225)); ns = f(P[i, IX['head']] + rotv(D[i, IX['head']], np.array([0, .06, .14]))); d.line([hd, ns], (235, 235, 225), 1)
            if balls:
                for b, o, rr in balls: p = f(P[i, IX[b]] + rotv(D[i, IX[b]], np.asarray(o, float))); d.ellipse([p[0] - rr * k, p[1] - rr * k, p[0] + rr * k, p[1] + rr * k], outline=(70, 110, 80))
            d.rectangle([ox, oy, ox + W - 1, oy + H - 1], outline=(50, 52, 58)); d.text((ox + 4, oy + 2), f'{t:.2f} {v}', fill=(240, 230, 130))
    im.save(out); print(out, im.size)
