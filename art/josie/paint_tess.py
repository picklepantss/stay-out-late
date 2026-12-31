"""Tess's skin, eyes, hair and clothes. made by the same hands as Josie's, then changed"""
import os, sys, tempfile, numpy as np, paint
from paint import *
from PIL import Image, ImageFilter
REAL = paint.OUT; tmp = tempfile.mkdtemp() + '/'; paint.OUT = tmp
rd = lambda n, m='RGB': np.asarray(Image.open(tmp + n + '.webp').convert(m)).astype(float) / 255
sv = lambda a, n, q=90, **k: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(REAL + n + '.webp', quality=q, method=6, **k)
def skin():
    paint.skin(); a = rd('j_skin'); Y, X = np.mgrid[0:2048, 0:1536].astype(float); l = a.mean(-1, keepdims=True); keep = a[120:430, 1240:1430].copy(); a = l + (a - l) * 1.06; a = a * [1.035, 1.012, .985]
    r = np.random.default_rng(21); fr = np.zeros(l.shape[:2])                       # she has been outside all June
    for _ in range(330): x, y = r.normal(735, 42), r.normal(1026, 88); R = r.uniform(1.1, 2.7); x0, y0 = int(x), int(y); w = slice(max(0, y0 - 9), y0 + 10), slice(max(0, x0 - 9), x0 + 10); fr[w] = np.maximum(fr[w], np.exp(-((X[w] - x) ** 2 + (Y[w] - y) ** 2) / R ** 2) * r.uniform(.14, .42))
    a = a * (1 - fr[..., None]) + a * h_('#a8694a') / .72 * fr[..., None]; a[120:430, 1240:1430] = keep; sv(a, 't_skin', 92)
def eyes():
    paint.eyes(); a = rd('j_eye', 'RGBA'); c = a[..., :3]; sat = c.max(-1) - c.min(-1); k = sm(.07, .16, sat) * (c.max(-1) > .06); l = c.mean(-1); g = np.stack([np.interp(l, (0, .15, .35, .6, 1), [h_(q)[i] for q in ('#0a0c0c', '#2c3a38', '#667d74', '#9db0a2', '#dfe4dc')]) for i in range(3)], -1); a[..., :3] = c * (1 - k[..., None]) + g * k[..., None]; sv(a, 't_eye', 92)
def lashes(): paint.lashes(); a = rd('j_lash', 'RGBA'); a[:, :512, :3] = a[:, :512, :3] * [1.45, 1.42, 1.30]; a[:, :512, 3] *= .84; sv(a, 't_lash', 92, exact=True)
def hair():
    a = np.asarray(Image.open('../tex/straight_raw.png').convert('RGBA')).astype(float) / 255; al = a[..., 3]; l = a[..., :3].mean(-1) / np.maximum(al, .02); l = np.where(al > .1, a[..., :3].mean(-1), 0); lo, hi = np.percentile(l[al > .5], (4, 97)); t = np.clip((l - lo) / (hi - lo), 0, 1); c = np.stack([np.interp(t, (0, .35, .75, 1), [h_(q)[i] for q in ('#453323', '#7d5d3b', '#b08a5a', '#dcbd8c')]) for i in range(3)], -1); st = spec(2048, .6, 8, 300, 6, (1, .03)) - .5; c *= (1 + .5 * st)[..., None]; al = np.clip(al * 1.3, 0, 1); f = np.where((al > .12)[..., None], c, h_('#6b4e31')); sv(np.dstack([f, al]), 't_curls', 88, exact=True)
def clothes():
    """an army surplus jacket, washed until the pattern gave up, dark jeans, a rust tee"""
    paint.clothes(); p = D + 'clothes/male_casualsuit03/male_casualsuit03_'; n = 2048; op = lambda s, m: np.asarray(Image.open(p + s).convert(m).resize((n, n), Image.LANCZOS)).astype(float) / 255; a = op('diffuse.png', 'RGB'); ao = op('ao.png', 'L'); Y, X = np.mgrid[0:n, 0:n] / n
    jeans = ((Y < .593) & (X > .055) & (X < .825) & (a[..., 2] > a[..., 0] * 1.12)) | ((Y < .593) & (X > .15) & (X < .39)) | ((Y < .593) & (X > .53) & (X < .77)); jeans |= ((Y < .056) & (X > .525) & (X < .61)) | ((Y < .16) & (X > .06) & (X < .82))
    q = [spec(n, 1.5, 5, 90, 50 + i, (.75, 1.25)) for i in range(4)]; e = .006; L = lambda s, t: sm(np.quantile(s, t) - e, np.quantile(s, t) + e, s)[..., None]
    c = np.broadcast_to(h_('#6f7352'), (n, n, 3)).copy(); c = c * (1 - L(q[0], .62)) + h_('#8f8763') * L(q[0], .62); c = c * (1 - L(q[1], .70)) + h_('#5b4a37') * L(q[1], .70); c = c * (1 - L(q[2], .86)) + h_('#33352c') * L(q[2], .86); m = c.mean((0, 1)); c = m + (c - m) * .74; c = c * .90 + .055
    w1 = spec(n, .1, 260, 900, 61) - .5; wear = spec(n, 1.5, 3, 40, 62) - .5; rip = ((np.arange(n)[:, None] % 14 < 2) | (np.arange(n)[None] % 14 < 2)) * -.05; folds = spec(n, 2.0, 3, 26, 21); c *= (1 + .26 * w1 + .30 * wear + rip)[..., None]; c *= (.84 + .32 * sm(.25, .75, folds))[..., None]
    j = rd('j_coat'); d = j * h_('#9aa6b4') * 1.12; g_ = d.mean(-1, keepdims=True); d = g_ + (d - g_) * 1.15; o = np.where(jeans[..., None], d, c * (.80 + .20 * ao)[..., None]); sv(o, 't_coat', 90); import shutil; shutil.copy(tmp + 'j_coat_n.webp', REAL + 't_coat_n.webp'); shutil.copy(tmp + 'j_tee_n.webp', REAL + 't_tee_n.webp')
    t = rd('j_tee'); g = t.mean(-1, keepdims=True); sv(h_('#9a4f32') * (g / g.mean()) ** .8, 't_tee', 88)
    s = rd('j_shoes'); g = s.mean(-1, keepdims=True); Y, X = np.mgrid[0:1024, 0:1024] / 1024; sole = (Y < .28) | ((X > .76) & (Y > .845)); sv(np.where(sole[..., None], s, h_('#3a3c40') * (g / .62) ** 1.1 + .02), 't_shoes', 88)
for k in sys.argv[1:] or ('skin', 'clothes', 'eyes', 'lashes', 'hair'): print(k, flush=True); globals()[k]()
