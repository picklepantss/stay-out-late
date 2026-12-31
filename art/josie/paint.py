"""her skin (face, neck and hands only), and her clothes in earth colours. -> game/assets/tex"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
from body import D
OUT = os.path.abspath('../../game/assets/tex') + '/'
h_ = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def spec(n, p, f0, f1, seed, asp=(1, 1)):
    r = np.random.default_rng(seed); k = np.hypot(np.fft.fftfreq(n)[:, None] * n * asp[1], np.fft.fftfreq(n)[None] * n * asp[0]); a = np.where((k >= f0) & (k <= f1), np.maximum(k, 1) ** -p, 0); x = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * a).real; x -= x.min(); return x / x.max()
# what is cut out of the big skin sheet: (left, top, right, bottom) in the old picture, and where it goes in the new one, 0..1 with v up
CUT = {'head': ((.635, .165, 1., .865), (0, 0, .72, 1.)), 'hands': ((.355, .795, .775, 1.), (.735, .60, 1., .74)), 'chest': ((.18, .0, .60, .16), (.735, .30, 1., .42))}
AT = (1536, 2048)
def where(uv):
    """old place on the sheet -> new place, by which piece it lies in"""
    u, v = uv[..., 0], 1 - uv[..., 1]; out = np.zeros_like(uv); hit = np.zeros(u.shape, bool)
    for k in ('head', 'hands', 'chest'):
        (a, b, c, d), (e, f, g, h) = CUT[k]; m = (u >= a) & (u <= c) & (v >= b) & (v <= d) & ~hit; out[m] = np.c_[e + (u[m] - a) / (c - a) * (g - e), 1 - (f + (v[m] - b) / (d - b) * (h - f))]; hit |= m
    return out, hit
def skin():
    s = Image.open(D + 'skins/textures/young_lightskinned_female_diffuse2.png').convert('RGB'); W, H = s.size; im = Image.new('RGB', AT, '#c99b80')
    for (a, b, c, d), (e, f, g, h) in CUT.values(): p = s.crop((round(a * W), round(b * H), round(c * W), round(d * H))).resize((round((g - e) * AT[0]), round((h - f) * AT[1])), Image.LANCZOS); im.paste(p, (round(e * AT[0]), round(f * AT[1])))
    a = np.asarray(im).astype(float) / 255; n = spec(2048, .2, 160, 700, 4)[:, :1536] - .5; m = spec(2048, 1.2, 6, 60, 5)[:, :1536] - .5; a *= (1 + .10 * n + .05 * m)[..., None]; l = a.mean(-1, keepdims=True); a = l + (a - l) * 1.02; a *= [1.0, .985, .965]
    # the scan came with its eyes made up: grey about the lids and dark lips. that goes, and she gets some colour of her own
    Yy, Xx = np.mgrid[0:2048, 0:1536].astype(float); blur = lambda z, s: np.asarray(Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float) / 255; ref = np.median(a[930:1130, 480:560].reshape(-1, 3), 0)
    low = blur(a, 9); gs = lambda x, y, rx, ry, p=1.: np.exp(-(((Xx - x) / rx) ** 2 + ((Yy - y) / ry) ** 2) ** p)
    for y in (916, 1132):
        w = gs(625, y, 150, 135, 2)[..., None] * .88; lid = 1 - gs(613, y, 22, 56, 2)[..., None] * .40; tone_ = ref * [.985, .955, .94]; a = a * (1 - w * lid) + np.clip(tone_ + (a - low) * .8, 0, 1) * w * lid
    lips = gs(832, 1026, 40, 64, 2)[..., None]; l = a.mean(-1, keepdims=True); lr_ = l[790:875, 975:1080].mean(); a = a * (1 - lips * .80) + np.clip(h_('#c4877a') * (.80 + .20 * l / lr_) * (1 - .22 * gs(829, 1026, 5, 60, 2)[..., None]), 0, 1) * lips * .80
    for y in (878, 1170): w = gs(712, y, 78, 62)[..., None] * .30; a = a * (1 - w) + a * [1.05, .80, .74] * w / .92
    w = gs(738, 1026, 34, 30)[..., None] * .12; a = a * (1 - w) + a * [1.05, .82, .78] * w
    # a few freckles over her nose and cheeks, faint, no two alike
    r = np.random.default_rng(8); Y, X = np.mgrid[0:2048, 0:1536]; fr = np.zeros((2048, 1536)); (ha, hb, hc, hd), (e, f, g, h) = CUT['head']
    for _ in range(170):
        t = r.normal(0, .034); q = r.normal(0, .010) + .895 - .35 * abs(t) * 0; u, v = .895 + r.normal(0, .010), .515 + r.normal(0, .036); x, y = (e + (u - ha) / (hc - ha) * (g - e)) * 1536, (f + (v - hb) / (hd - hb) * (h - f)) * 2048; R = r.uniform(1.0, 2.3); x0, y0 = int(x), int(y); w = slice(max(0, y0 - 8), y0 + 9), slice(max(0, x0 - 8), x0 + 9); fr[w] = np.maximum(fr[w], np.exp(-((X[w] - x) ** 2 + (Y[w] - y) ** 2) / R ** 2) * r.uniform(.12, .34))
    a[330:430, 1240:1430] = h_('#e6dccb')                        # teeth
    a[120:290, 1240:1430] = h_('#4a1c1a')                        # the inside of her mouth
    a = a * (1 - fr[..., None]) + a * h_('#a8694a') / .72 * fr[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + 'j_skin.webp', quality=92, method=6)
def nmap(h, k):
    """a bump map from heights"""
    dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.dstack([-dx * k, dy * k, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
def bleed(im, ok):
    """the edges run on outwards, so that no black creeps into the seams when it is small"""
    A = im * 255; w = ok.astype(float); lev = [(A * w[..., None], w)]
    while lev[-1][1].shape[0] > 4: q, k = lev[-1]; s = q.shape[0] // 2; lev.append((q.reshape(s, 2, s, 2, 3).sum((1, 3)), k.reshape(s, 2, s, 2).sum((1, 3))))
    f = lev[-1][0] / np.maximum(lev[-1][1], 1e-6)[..., None]
    for q, k in lev[-2::-1]: f = f.repeat(2, 0).repeat(2, 1); f = np.where((k > 0)[..., None], q / np.maximum(k, 1e-6)[..., None], f)
    return Image.fromarray(f.clip(0, 255).astype(np.uint8))
def sett(x):
    """the order of the threads across a flannel"""
    x = x % 1; c = np.broadcast_to(h_('#7f3525'), (*x.shape, 3)).copy(); e = .008
    for a, b, h in ((.00, .36, '#262d27'), (.155, .205, '#b98a43'), (.59, .625, '#d5c6a6'), (.72, .755, '#d5c6a6')): m = (sm(a - e, a + e, x) * (1 - sm(b - e, b + e, x)))[..., None]; c = c * (1 - m) + h_(h) * m
    return c
def clothes():
    """a brick and bottle-green flannel, soft from the wash, and light jeans"""
    p = D + 'clothes/male_casualsuit03/male_casualsuit03_'; n = 2048; op = lambda s, m: np.asarray(Image.open(p + s).convert(m).resize((n, n), Image.LANCZOS)).astype(float) / 255; a = op('diffuse.png', 'RGB'); ao = op('ao.png', 'L'); nm = op('normal.png', 'RGB'); Y, X = np.mgrid[0:n, 0:n] / n
    jeans = ((Y < .593) & (X > .055) & (X < .825) & (a[..., 2] > a[..., 0] * 1.12)) | ((Y < .593) & (X > .15) & (X < .39)) | ((Y < .593) & (X > .53) & (X < .77)); patch = (Y < .056) & (X > .525) & (X < .61); jeans |= patch | ((Y < .16) & (X > .06) & (X < .82))
    dead = a.max(-1) < .02; g = a.mean(-1, keepdims=True); wear = spec(n, 1.5, 3, 40, 2) - .5; w1 = spec(n, .1, 260, 900, 1) - .5
    r = .068; tw = ((np.arange(n)[:, None] + np.arange(n)[None]) // 2 % 3 == 0) * .16 + .42; warp = spec(n, 1.8, 2, 9, 11) - .5; weft = spec(n, 1.8, 2, 9, 12) - .5; c = sett((X + warp * .010) / r) * tw[..., None] + sett((Y + weft * .010) / r) * (1 - tw[..., None]); l = c.mean(-1, keepdims=True); c = (l + (c - l) * .86) * .90 + .045; c *= (1 + .34 * w1 + .26 * wear)[..., None]
    folds = spec(n, 2.0, 3, 26, 21); fine = spec(n, 1.6, 20, 90, 22); hgt = folds * 26 + fine * 7; fl = nmap(hgt + w1 * .5, .55); c *= (.86 + .28 * sm(.25, .75, folds))[..., None]
    d = (g + (a - g) * .60); d = d * .80 + .20 * h_('#c9d2d6'); d = np.clip(d * h_('#f1ebdf') * 1.06, 0, 1) * (1 + .16 * wear)[..., None]
    out = np.where(jeans[..., None], d, c) * np.where(jeans, .55 + .45 * ao, .84 + .16 * ao)[..., None]; ok = ~dead | (~jeans & (Y > 0)); bleed(np.clip(out, 0, 1), np.where(jeans, ~dead, True)).save(OUT + 'j_coat.webp', quality=90, method=6)
    Image.fromarray((np.where((jeans & (nm[..., 2] > .3))[..., None], nm, fl).clip(0, 1) * 255).astype(np.uint8)).save(OUT + 'j_coat_n.webp', quality=88, method=6)
    # a plain tee, oatmeal grey, with the neck gone a little soft
    p = D + 'clothes/male_casualsuit06/male_casualsuit06_'; m = 1024; nm = Image.open(p + 'normal.png').convert('RGB'); q = nm.size[0]; nm.crop((0, 0, q, int(q * .43))).resize((m, m), Image.LANCZOS).save(OUT + 'j_tee_n.webp', quality=88, method=6)
    try: a6 = np.asarray(Image.open(p + 'ao.png').convert('L').crop((0, 0, q, int(q * .43))).resize((m, m), Image.LANCZOS)).astype(float) / 255
    except Exception: a6 = np.ones((m, m))
    s = spec(m, .5, 60, 480, 31, (1, .16)) - .5; t = h_('#b4aca0') * (1 + .42 * s + .10 * (spec(m, 1.6, 2, 30, 32) - .5))[..., None] * (.6 + .4 * a6)[..., None]; Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)).save(OUT + 'j_tee.webp', quality=88, method=6)
    # sneakers: off-white, scuffed, with the stripes a tired green
    a = np.asarray(Image.open(D + 'clothes/shoes02/shoes02_diffuse.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; g = a.mean(-1); big = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(float) / 255; Y, X = np.mgrid[0:1024, 0:1024] / 1024; det = np.clip(.80 + (g - big) * 1.5, .22, 1.1); sf_ = np.asarray(Image.fromarray((np.clip(a[..., 0] - a[..., 2], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float) / 255; warm = sm(.09, .16, sf_) * (Y > .3) * (sm(.24, .27, np.abs(X - .5)) + sm(.72, .74, Y)).clip(0, 1); sock = (X > .76) & (Y > .845); tongue = (Y < .52) & (Y > .24) & (X > .28) & (X < .72) & (g > .5); sole = Y < .28
    w = h_('#c9c1b0') * (1 - warm[..., None]) + h_('#4f6152') * 1.1 * warm[..., None]; o = w * det[..., None]; lace = np.zeros_like(X) > 1; o = np.where(lace[..., None], h_('#ded8ca') * np.clip(1.15 - g * 1.9, .30, 1.)[..., None], o); o = np.where(tongue[..., None], h_('#b9b2a2') * (g / .62)[..., None], o); o = np.where(sole[..., None], (a * .5 + g[..., None] * .5) * 1.1, o); o = np.where(sock[..., None], h_('#ddd9d0') * (g / .72)[..., None], o); mud = sm(.62, .85, spec(1024, 1.3, 3, 120, 41)); o = o * (1 - .28 * mud[..., None]) + h_('#6d5a43') * .28 * mud[..., None]; Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(OUT + 'j_shoes.webp', quality=88, method=6)
def eyes():
    """warm brown, a little larger than the scan, and whites that have slept"""
    a = Image.open(D + 'eyes/materials/brown_eye.png').convert('RGBA').resize((1024, 1024), Image.LANCZOS); x = np.asarray(a).astype(float) / 255; Y, X = np.mgrid[0:1024, 0:1024].astype(float); out = x.copy(); R0 = 121.; R1 = 141.
    for cx, cy in ((722., 305.), (297., 727.)):
        dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); src = np.where(r < R1, r * R0 / R1, R0 + (r - R1) * (290 - R0) / (290 - R1)); m = r < 288; sx = np.clip(cx + np.cos(th) * src, 0, 1023).astype(int); sy = np.clip(cy + np.sin(th) * src, 0, 1023).astype(int); q = x[sy, sx, :3]; g = q.mean(-1)
        t = r / R1; fib = np.clip(g * 1.25, 0, .5); base = h_('#94683f') * (1 - sm(.35, .8, t))[..., None] + h_('#694629') * sm(.35, .8, t)[..., None]; iris = base * (.75 + 1.3 * fib)[..., None]; iris *= (1 + .42 * sm(.25, -.75, -dy / R1 * -1) )[..., None] if False else (1 + .45 * np.clip(dy / R1, 0, 1) - .22 * np.clip(-dy / R1, 0, 1))[..., None]; iris *= (1 - .66 * sm(.80, .99, t))[..., None]; pu = 1 - sm(.33, .38, t); iris = iris * (1 - pu[..., None]) + np.array([.018, .014, .012]) * pu[..., None]
        wh = h_('#d9d5cf') * (.90 + .10 * np.clip((g - .55) * 3, -1, 1))[..., None] * (1 - .30 * sm(1.15, 2.0, t))[..., None]; k = sm(.965, 1.035, t)[..., None]; out[m, :3] = (iris * (1 - k) + wh * k)[m]
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT + 'j_eye.webp', quality=92, method=6)
def lashes():
    """brows on the left half, lashes on the right"""
    b = Image.open(D + 'eyebrows/eyebrow001/eyebrow001.png').convert('RGBA'); l = Image.open(D + 'eyelashes/eyelashes01/eyelashes01.png').convert('RGBA'); im = Image.new('RGBA', (1024, 512)); im.paste(b.resize((512, 512), Image.LANCZOS), (0, 0)); im.paste(l.resize((512, 512), Image.LANCZOS), (512, 0)); a = np.asarray(im).astype(float) / 255; g = a[..., :3].mean(-1, keepdims=True); L = a.copy(); L[:, :512, :3] = h_('#46301f') * (.70 + g[:, :512]); L[:, 512:, :3] = h_('#1d1511') * (.8 + g[:, 512:]); L[:, :512, 3] *= .82; L[:270, 512:, 3] *= .92; L[270:, 512:, 3] *= .34; L[:270, 512:][:, :60, 3] *= np.linspace(.2, 1, 60)
    X_ = np.arange(512.); L[:256, :512, 3] *= sm(18, 95, X_) * .92 + .08; L[256:, :512, 3] *= (1 - sm(410, 486, X_)) * .92 + .08; Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).save(OUT + 'j_lash.webp', quality=92, method=6, exact=True)
def curls():
    a = np.asarray(Image.open('../tex/curls_raw.png').convert('RGBA')).astype(float) / 255; al = a[..., 3]; l = a[..., :3].mean(-1) / np.maximum(al, .02); print('lum', np.percentile(l[al > .5], (5, 50, 95))); lo, hi = np.percentile(l[al > .5], (4, 97)); t = np.clip((l - lo) / (hi - lo), 0, 1); c = np.stack([np.interp(t, (0, .35, .75, 1), [h_(q)[i] for q in ('#1e130c', '#3d2718', '#66452e', '#96704e')]) for i in range(3)], -1)
    al = np.clip(al * 1.25, 0, 1); w = (al > .25).astype(float); lev = [(c * w[..., None], w)]; H0, W0 = al.shape; f = c.copy()
    from PIL import ImageFilter as I; m = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); base = np.array(h_('#3c2417')); f = np.where((al > .12)[..., None], c, base); im = Image.fromarray((np.dstack([np.clip(f, 0, 1), al]) * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS); im.save(OUT + 'j_curls.webp', quality=88, method=6, exact=True); print('curls', os.path.getsize(OUT + 'j_curls.webp') // 1024, 'KB')
if __name__ == '__main__':
    for k in sys.argv[1:] or ('skin', 'clothes', 'eyes', 'lashes', 'curls'): globals()[k]()
