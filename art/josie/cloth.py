"""cloth.py: paints clothes. the folds and seams come from the artists' own pictures (Rocketbox, MIT); the colours, patterns and brush strokes are ours, so that cloth and faces belong together"""
import os, glob, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, map_coordinates
from brush import dabs, flow, hx, lum, ramp, ss
AVD = os.environ.get('AV', '/tmp/rocketbox/Assets/Avatars') + '/'; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.abspath(HERE + '/../../game/assets/tex') + '/'
def pic(name, kind, n=2048): return np.asarray(Image.open(glob.glob(f'{AVD}*/{name}/Textures/*{kind}.tga')[0]).convert('RGB').resize((n, n), Image.LANCZOS)).astype(np.float32) / 255
def spread(parts, n, extra=None, pad=6.):
    """for every dot of a sheet: which part it is on, and what is known there (place, and whatever extra gives for each corner)"""
    # near: how many dots outside the nearest piece
    at = None; gid = np.full((n, n), -1, np.int16); near = np.full((n, n), 9., np.float32)
    for g, p in enumerate(parts):
        A = np.c_[p.X, extra(g, p)] if extra else p.X
        if at is None: at = np.zeros((n, n, A.shape[1]), np.float32)
        q = p.UV * [n, -n] + [0, n]; q0 = np.floor(q.min(1) - pad).astype(int); q1 = np.ceil(q.max(1) + pad).astype(int) + 1
        for t in range(len(p.T)):
            x0, y0 = np.maximum(q0[t], 0); x1, y1 = np.minimum(q1[t], n)
            if x1 <= x0 or y1 <= y0: continue
            a, b, c = q[t]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; hh = [abs(d) / max(np.hypot(*(s_ - t_)), 1e-6) for s_, t_ in ((a, c), (a, b), (b, c))]; e = -np.minimum(np.minimum(u * hh[0], v * hh[1]), (1 - u - v) * hh[2]); m = (e < pad) & (e < near[y0:y1, x0:x1])
            if m.any(): at[y0:y1, x0:x1][m] = np.clip(np.stack([1 - u - v, u, v], -1)[m], -.5, 1.5) @ A[p.T[t]]; gid[y0:y1, x0:x1][m] = g; near[y0:y1, x0:x1][m] = np.maximum(e[m], 0)
    return at, gid
def bleed(c, hit):
    """colour goes on a little past the edge, so that no seam shows"""
    i = edt(~hit, return_distances=False, return_indices=True); return c[i[0], i[1]]
def nd_grow(m, r): return edt(~m) <= r if m.any() else m
def noise(n, s, seed): g = gf(np.random.default_rng(seed).normal(size=(n, n)).astype(np.float32), s, mode='wrap'); return g / g.std()
def folds(L, big=46):
    """light and dark of the cloth. first: the soft folds, next: what somebody would draw with a thin brush, seams and creases, buttons and pockets"""
    b = gf(L, big); m = gf(L, 5.5); return np.clip(m / np.maximum(b, .04), .3, 2.), np.clip(gf(L, .8) / np.maximum(gf(L, 5.5), .04), .4, 1.8)
def brushed(c, r=5, again=2.2): return dabs(dabs(c, r, 9.), again, 7.)
def grade(f, lo, hi, g=1.): return lo + (hi - lo) * np.clip(f, 0, 1) ** g
def plaid(a, b, P, ground, band, thin, w=(.34, .30)):
    """a: along one thread, b: along the other, in metres. two dyed bands and two fine lines, woven: where bands cross they are full, elsewhere half"""
    def th(x):
        q = (x / P) % 1; e = .012; bd = ss(.5 - w[0] / 2 - e, .5 - w[0] / 2 + e, q) * ss(.5 + w[0] / 2 + e, .5 + w[0] / 2 - e, q); t = sum(ss(.017, .009, np.abs(q - c)) for c in (.10, .90)); s = ss(.016, .008, np.abs(q - .5)); return bd, t, s
    A, B = th(a), th(b); c = np.broadcast_to(hx(ground), a.shape + (3,)).copy(); k = (A[0] + B[0]) / 2; k = k + .12 * np.sin(np.pi * k); c = c * (1 - k[..., None]) + hx(band) * k[..., None]
    for col, i, s in ((thin[0], 1, .62), (thin[1], 2, .50)): t = np.maximum(A[i], B[i]) * s; c = c * (1 - t[..., None]) + hx(col) * t[..., None]
    return c
def sheet(parts, names, n, extra=None):
    """several garments on one sheet, each with the artists' own picture under it"""
    at, g = spread(parts, n, extra); src = np.zeros((n, n, 3), np.float32)
    for k in dict.fromkeys(k for k in names if k): p = pic(k, 'body_color', n); m = np.isin(g, [i for i, q in enumerate(names) if q == k]); src[m] = p[m]
    hit = g >= 0; return at, g, hit, bleed(src, hit)
def relief(g, names, n=2048):
    c = np.zeros((n, n, 3), np.float32); c[...] = (.5, .5, 1)
    for k in dict.fromkeys(k for k in names if k): p = pic(k, 'body_normal', n); m = np.isin(g, [i for i, q in enumerate(names) if q == k]); c[m] = p[m]
    return bleed(c, g >= 0)
def cloud(P, size, seed, step=.012):
    """soft noise in the room itself, so that a pattern runs on over every seam. size: how big its blots are, side, depth, height"""
    lo, hi = np.array([-.75, -.3, -.05]), np.array([.75, .35, 1.75]); d = np.ceil((hi - lo) / step).astype(int); v = gf(np.random.default_rng(seed).normal(size=d).astype(np.float32), [q / step for q in size]); v /= v.std(); return map_coordinates(v, [((P[..., i] - lo[i]) / step) for i in range(3)], order=1, mode='nearest')
def blots(k, least=64, roundest=.62):
    """no polka dots: a blot is big and ragged or it is not there"""
    from scipy import ndimage as nd; lab, n = nd.label(k > .35)
    if not n: return k
    area = nd.sum_labels(np.ones_like(k), lab, np.arange(1, n + 1)); box = nd.find_objects(lab); d = np.array([max(b[0].stop - b[0].start, b[1].stop - b[1].start) for b in box]); bad = (area < np.pi * (least / 2) ** 2) | ((area / (np.pi * (d / 2) ** 2) > roundest) & (d < 170)); return k * ~np.r_[False, bad][lab]
def camo(P, cols=('#8d866e', '#60644f', '#5d4e40', '#383630')):
    """woodland, washed often: sand, green, brown, black"""
    w = np.stack([cloud(P, (.011, .011, .009), 40 + i) for i in range(3)], -1) * .0065; Q = P + w; a, b, c = cloud(Q, (.052, .05, .030), 1), cloud(Q, (.050, .05, .027), 2), cloud(Q, (.040, .04, .017), 3); e = .05; o = np.broadcast_to(hx(cols[0]), P.shape[:-1] + (3,)).copy()
    for k, h in ((ss(-.32 - e, -.32 + e, a), cols[1]), (blots(ss(.30 - e, .30 + e, b)), cols[2]), (blots(ss(.90 - e, .90 + e, c)), cols[3])): o = o * (1 - k[..., None]) + hx(h) * k[..., None]
    return o
def save(c, name, q=88, size=None): im = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize((size, size), Image.LANCZOS) if size else im; im.save(TX + name + '.webp', quality=q, method=6); print(name, im.size, os.path.getsize(TX + name + '.webp') // 1000, 'KB')
def bumps(name, out, size=1024, soft=1.2, k=1., calm=None, most=.62):
    """the artists' own relief, a little softer. (blue is up; green the way three.js wants it)"""
    c = (pic(name, 'body_normal') if isinstance(name, str) else name) * 2 - 1; c = np.dstack([gf(c[..., i], soft) for i in range(3)]); t = np.linalg.norm(c[..., :2], axis=-1, keepdims=True); c[..., :2] *= k * np.where(t > most * .6, (most * .6 + most * .4 * np.tanh((t - most * .6) / (most * .4))) / np.maximum(t, 1e-6), 1); c[..., :2] *= 1 if calm is None else (1 - calm)[..., None]; c /= np.linalg.norm(c, axis=-1, keepdims=True) + 1e-6; save(c * .5 + .5, out, 86, size)
def hands(name, out, tone, warm, size=512, box=(.83, .76, .995, .995)):
    """her left hand's piece of the sheet: calm skin, darker between the fingers, warm at knuckles and tips"""
    c = pic(name, 'body_color'); n = c.shape[0]; x0, y0, x1, y1 = [int(round(v * n)) for v in (box[0], 1 - box[3], box[2], 1 - box[1])]; c = c[y0:y1, x0:x1]; hit = lum(c) > .12; c = bleed(c, hit); L = lum(c); r = gf(L, 2.5) / gf(L, 26); fine = gf(L, .8) / gf(L, 4); red = gf(c[..., 0] - c[..., 1], 5); red = np.clip((red - np.percentile(red, 30)) / (np.percentile(red, 97) - np.percentile(red, 30)), 0, 1); b = hx(tone) * (np.clip(r, .6, 1.25) ** .9 * np.clip(fine, .75, 1.15) ** .8)[..., None]; k = (red * .34)[..., None]; b = b * (1 - k) + hx(warm) * k * np.clip(r, .6, 1.2)[..., None]; b = dabs(b, 3.2, 8.); save(b, out, 88, size)
