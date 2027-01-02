"""paints over a head's photographs, so that it looks drawn by hand: calm skin, clean brows, a lash line, hair in ribbons. rocket.py calls it"""
import math, numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates, distance_transform_edt as edt, binary_opening, binary_dilation, binary_erosion, label
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
lum = lambda c: c @ [.3, .59, .11]
def ramp(l, stops): c = np.array([hx(s[1]) for s in stops]); return np.stack([np.interp(l, [s[0] for s in stops], c[:, k]) for k in range(3)], -1)
def blur(c, w, s): return np.dstack([gf(c[..., k] * w, s) for k in range(3)]) / np.maximum(gf(w, s), 1e-4)[..., None]
def dabs(c, r, sharp=10.):
    """short flat strokes of a brush: each dot takes the calmest patch next to it"""
    s = r * .55; m = np.dstack([gf(c[..., k], s) for k in range(3)]); l = lum(c); v = np.maximum(gf(l * l, s) - gf(l, s) ** 2, 0); o = np.zeros_like(c); W = np.zeros(l.shape)
    for a in np.arange(8) * np.pi / 4:
        d = (int(round(np.sin(a) * r)), int(round(np.cos(a) * r))); w = 1 / (1e-4 + np.roll(v, d, (0, 1)) * 40) ** (sharp / 4); o += np.roll(m, d, (0, 1)) * w[..., None]; W += w
    return o / W[..., None]
def flow(l, reach=16, wide=3.5, of=None):
    """smooths along the way the hair runs, never across it. of: something else, smoothed along that way"""
    q = gf(l, 1.2); gy, gx = np.gradient(q); a, b, c = gf(gx * gx, wide), gf(gy * gy, wide), gf(gx * gy, wide); t = .5 * np.arctan2(2 * c, a - b) + np.pi / 2; dx, dy = np.cos(t), np.sin(t); H, W = l.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); q = q if of is None else of; o = (l if of is None else of).copy(); n = 1.
    for sg in (1, -1):
        y, x, py, px = Y.copy(), X.copy(), dy * sg, dx * sg
        for i in range(reach // 2):
            y += py * 2; x += px * 2; iy, ix = np.clip(y, 0, H - 1).astype(int), np.clip(x, 0, W - 1).astype(int); w = np.exp(-(i / (reach * .3)) ** 2); o += q[iy, ix] * w; n += w / 1.; qy, qx = dy[iy, ix], dx[iy, ix]; s = np.sign(qy * py + qx * px); s[s == 0] = 1; py, px = qy * s, qx * s
    return o / n
def hair(l, mask, stops, lo_hi=None, fine=0.):
    """ribbons: a few tones, dark between them and light on top. fine: and single hairs in them"""
    f = flow(gf(l, 1.6), 26, 6); f = f + (f - gf(f, 11)) * .9; f = gf(f, 1.3); lo, hi = lo_hi or np.percentile(f[mask], (3, 98)); t = np.clip((f - lo) / (hi - lo), 0, 1); n = 4; q = t * n; s = (np.floor(q) + ss(.25, .75, q - np.floor(q))) / n; v = (t * .5 + s * .5) * .80 + .10
    if fine:
        h_ = l.shape[0] > 1100; l2 = l[::2, ::2] if h_ else l; k = l2.shape[0] / 1024; r = np.random.default_rng(7).random(l2.shape).astype(np.float32); r = flow(gf(l2, 2.2 * k), int(28 * k), 9 * k, gf(r, .55 * k)); r = r - gf(r, 6 * k)
        if h_: r = np.repeat(np.repeat(r, 2, 0), 2, 1)[:l.shape[0], :l.shape[1]]; r = gf(r, .8)
        r = r / (r[mask].std() + 1e-6); v = np.clip(.5 + (v - .5) * (1 - .45 * fine) + .115 * fine * np.clip(r, -2.5, 2.5), .03, .97)
    return ramp(v, stops)
def shape(n, pts):
    """a drawn outline on the sheet, and how far everything is from it: minus is inside"""
    from PIL import Image, ImageDraw; im = Image.new('L', (n * 2, n * 2)); ImageDraw.Draw(im).polygon([(x * n * 2, y * n * 2) for x, y in pts], fill=255); m = np.asarray(im.resize((n, n), Image.BOX)) > 127; return (edt(~m) - edt(m)) / n
def eyeline(P, sg):
    """the edge of the lids: [inner corner, outer corner, top, bottom] -> an almond. sg: which side"""
    (ix, iy), (ox, oy), up, lo = P; t = np.linspace(0, 1, 40); x = ix + (ox - ix) * t; y = iy + (oy - iy) * t; u = y - (up * np.sin(np.pi * t ** .92) ** .62); l = y + (lo * np.sin(np.pi * t ** 1.15) ** .80); return [(.5 + sg * a, b) for a, b in np.r_[np.c_[x, u], np.c_[x, l][::-1]]]
# where things are on a woman's sheet and on a man's: lids [inner, outer, up, down], mouth [half width, line, top, bottom, corner]
PLACE = {'f': dict(eye=((.0459, .2817), (.0935, .2837), .0112, .0108), mouth=(.0470, .4052, .3880, .4280, .4066), nose=(.3535, .342), brow=(.068, .245), arch=((.0225, .2545, .0062), (.0420, .2465, .0068), (.0660, .2425, .0056), (.0860, .2438, .0038), (.1040, .2492, .0006))),
         'm': dict(eye=((.0459, .2830), (.0940, .2840), .0106, .0106), mouth=(.0476, .4046, .3905, .4240, .4064), nose=(.3535, .342), brow=(.070, .247), arch=((.0300, .2500, .0085), (.0450, .2475, .0120), (.0640, .2462, .0125), (.0880, .2468, .0080), (.1080, .2550, .0010))),
         'o': dict(eye=((.0459, .2830), (.0940, .2845), .0096, .0100), mouth=(.0515, .4042, .3925, .4178, .4075), nose=(.3535, .342), brow=(.070, .247), arch=((.0300, .2500, .0070), (.0450, .2478, .0100), (.0640, .2462, .0100), (.0880, .2462, .0075), (.1100, .2540, .0015)))}
def lend(h, child):
    """between the brows and the chin the light on a young face comes from a child's sheet: no beard in it, and no thirty years of laughing"""
    import os, glob; from PIL import Image; n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; c = np.asarray(Image.open(glob.glob(os.environ.get('AV', '/tmp/rocketbox/Assets/Avatars') + f'/Children/{child}/Textures/*head_color.tga')[0]).convert('RGB').resize((n, n), Image.LANCZOS)) / 255.; ck = lambda q: lum(q)[np.hypot((x - .5) / .13, (y - .35) / .05) < 1].mean(); m = ss(1.12, .82, np.hypot((x - .5) / .175, (y - .36) / .140))[..., None]; return h * (1 - m) + np.clip(c * ck(h) / ck(c), 0, 1) * m
def skin(h, look, hair_=None):
    """h: the sheet. look: what this face is painted with"""
    yg = look.get('young'); h = lend(h, yg) if yg else h
    n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; L = lum(h); at = lambda cx, cy, rx, ry: np.hypot((x - cx) / rx, (y - cy) / ry); mir = np.abs(x - .5); Q = PLACE[look.get('sheet', 'f')] | look.get('place', {}); (ix, iy), (ox, oy), up_, lo_ = Q['eye']; ex, ey = (ix + ox) / 2, (iy + oy) / 2; em = lambda rx, ry, dx=0, dy=0: np.hypot((mir - ex - dx) / rx, (y - ey - dy) / ry)
    d = np.minimum(shape(n, eyeline(Q['eye'], 1)), shape(n, eyeline(Q['eye'], -1))); hw, ml, mt, mb, mc = Q['mouth']; ny, tip = Q['nose']; bx, by = Q['brow']
    brow_ = gf(np.clip((gf(L, look.get('wide', 26)) - L) * 7 - .30, 0, 1), 3.2) * ss(1.15, .9, np.hypot((mir - bx) / .062, (y - by) / .024)) * (y < by + .019); nos = ss(.32, .20, gf(L, 1.5)) * ss(1.1, .8, at(.5, ny, .030, .014))
    # the mouth, drawn: a soft bow on top, full underneath
    v = np.linspace(-1, 1, 81); line = ml + (mc - ml) * v ** 2; top = line - (line - mt) * (1 - np.abs(v) ** 2.0) ** .85 * (1 - .20 * np.exp(-(v / .13) ** 2)); bot = line + (mb - line) * (1 - np.abs(v) ** 2.3) ** .80; X = .5 + v * hw * 1.03; lipd = shape(n, list(zip(X, top)) + list(zip(X, bot))[::-1]); lip = ss(.0022, -.0034, lipd)
    feat = np.clip(ss(.012, .008, d) + brow_ * 3 + nos * 3 + ss(.006, .002, lipd), 0, 1); body = ((y > .10) & (L > .20)); w = (body * (1 - feat)).astype(float) * (1 if hair_ is None else ss(.25, .02, gf(hair_, 3)))
    # calm skin: the big tones stay, the pores go
    big = blur(h, w, .020 * n); mid = blur(h, w, .0070 * n); tone = hx(look['skin'])
    if yg or 'lines' in look:      # where the sheet has nothing but hair, the skin is like the skin further away; and no shade of a beard on jaw or neck
        k_ = ss(.30, .04, gf(w, .020 * n))[..., None]; big = big * (1 - k_) + blur(h, w, .070 * n) * k_; k_ = ss(.30, .04, gf(w, .0070 * n))[..., None]; mid = mid * (1 - k_) + big * k_; big = np.maximum(big, big[(at(.5, .33, .15, .10) < 1)].mean(0) * ((.90 if yg else .84) * np.maximum(ss(.20, .27, mir), ss(.425, .465, y)))[..., None])
    ev = (np.maximum(.85 * ss(.262, .215, y) * ss(.245, .20, mir), .70 * ss(.425, .465, y)) if yg else 0 * y)[..., None]; big = big * (1 - ev) + big[(at(.5, .33, .15, .10) < 1)].mean(0) * ev; base = tone * (lum(big) / lum(big)[(at(.5, .33, .15, .10) < 1)].mean())[..., None] ** (.34 if yg else .42); base = base * .70 + tone * .30; base = base * (1 + (lum(mid) / np.maximum(lum(big), .05) - 1) * (.30 if yg else .50))[..., None]
    if yg and hair_ is not None: a_ = hair_.astype(float); base = base * (1 - .30 * gf(a_, .012 * n) * (1 - a_) * ss(.42, .36, y))[..., None]      # a little shade under the hair
    if 'age' in look: fine = blur(h, w, .0020 * n); base = base * (1 + np.clip(lum(fine) / np.maximum(lum(mid), .05) - 1, -.30, .12) * look['age'] * (ss(.3, .9, gf(w, .0020 * n)) if 'lines' in look else 1))[..., None]      # the folds of an older face stay
    rnd = np.random.default_rng(3); q = lambda s: (lambda g: g / g.std())(gf(rnd.normal(size=(n, n)), s)); base = dabs(base * (1 + q(8) * .011 + q(30) * .010)[..., None], 9)
    wash = lambda c, a: base * (1 - a[..., None]) + hx(c) * a[..., None]; g = lambda *a: np.exp(-at(*a) ** 2); bl = look.get('blush', 1.)
    base = wash(look['cheek'], bl * (.30 * np.exp(-(np.hypot((mir - .112) / .062, (y - ny + .018) / .034)) ** 2) + .32 * g(.5, tip, .030, .018) + .08 * g(.5, mb + .034, .040, .018)))
    # the socket, soft; the fold above the eye; the lash line, heavier outward
    t = np.clip((mir - ix) / (ox - ix), -.3, 1.3); mid_ = iy + (oy - iy) * t; over = ss(.0030, -.0030, y - mid_ - .0016 * ss(.8, 1.1, t)); base = wash(look['shade'], (.20 if yg else .36) * np.exp(-em(.034, .017, 0, -.010) ** 2 * 1.1) + (.08 if yg else .16) * np.exp(-np.hypot((mir - ix + .008) / .012, (y - iy + .008) / .016) ** 2))
    fold = np.exp(-((d - .0125 + .0035 * (1 - np.clip(t, 0, 1))) / .0011) ** 2) * over * ss(-.05, .18, t) * ss(1.22, .95, t) * .55; base = wash(look['shade'], fold)
    lh = look.get('lash', 1.); th = (over * (.0011 + .0017 * np.clip(t, 0, 1.15)) + (1 - over) * (.0009 + .0010 * np.clip(t, 0, 1))) * (.35 + .65 * lh) * (1 - .80 * ss(1.0, 1.20, t)); base = wash('#26150f', ss(1.35, .70, d / th) * (over * (.60 + .36 * lh) + (1 - over) * (.22 + .40 * np.clip(t, 0, 1)) * lh)); base = wash('#6b3527', ss(.0004, -.0010, d) * .9)
    if 'liner' in look:      # black all round, longer outward, and smoke above it
        base = wash('#3c2a31', look['liner'] * .62 * np.exp(-em(.036, .0165, .003, -.0075) ** 2 * 1.15) * ss(-.0005, .0010, d)); wg = ss(.55, 1.0, t) * ss(1.17, 1.04, t); base = wash('#150f12', look['liner'] * ss(1.3, .75, d / (.0026 + .0016 * np.clip(t, 0, 1))) * (.55 + .45 * np.clip(t + over, 0, 1)) * ss(-.0016, .0002, d)); base = wash('#150f12', look['liner'] * wg * ss(.0022, .0008, np.abs(y - (iy + (oy - iy) * 1. - (t - 1) * .020 + .0005))) * ss(.86, .98, t) * .9)
    if 'shadow' in look: base = wash(look['shadow'][0], look['shadow'][1] * np.exp(-em(.033, .0140, .002, -.0090) ** 2 * 1.2) * ss(.0005, .0030, d) * over)      # blue, up to the brow: it is 1989
    # nose, mouth, brows
    base = wash('#5a2a1e', np.clip(gf(nos, 2.2) * .88, 0, 1)); u = np.clip((x - .5) / hw, -1, 1); ln = ml + (mc - ml) * u ** 2; low = ss(-.0008, .0012, y - ln); k = (y - ln) / (mb - ml); lc = hx(look['lip']) * (.90 + low * (.10 + .13 * np.exp(-((k - .45) / .26) ** 2 - (u / .55) ** 2) - .10 * ss(.7, 1.05, k)))[..., None]; a = (lip * .80)[..., None]; base = base * (1 - a) + lc * a
    base = wash('#45191a', np.exp(-((y - ln) / (.0012 + .0009 * np.abs(u))) ** 2) * ss(1.06, .96, np.abs(x - .5) / hw) * (.62 if yg else .88)); base = wash(look['shade'], .30 * g(.5, mb + .0065, .028, .0050) + .14 * g(.5, ny + .017, .007, .012))
    A = np.array(Q['arch'], float); au, at_, al_ = look.get('brow3', (0, 0, 1)); yb = A[:, 1].mean(); A[:, 1] = yb + (A[:, 1] - yb) * look.get('arch', (.55 if look.get('sheet', 'f') == 'f' else .8) if yg else 1); m_ = (A[:, 0] - A[0, 0]) / np.ptp(A[:, 0]); A[:, 0] = A[0, 0] + (A[:, 0] - A[0, 0]) * al_; A[:, 1] -= (au + at_ * (m_ - .5)) * .001; s_ = np.linspace(A[0, 0], A[-1, 0], 50); from scipy.interpolate import PchipInterpolator as PI; yc, tw = PI(A[:, 0], A[:, 1])(s_), PI(A[:, 0], A[:, 2])(s_) * look.get('thick', 1.); out = np.r_[np.c_[s_, yc - tw / 2], np.c_[s_, yc + tw / 2][::-1]]; e = np.minimum(*[shape(n, [(.5 + g * a, b) for a, b in out]) for g in (1, -1)]); e = e + (lambda r: r / r.std())(gf(rnd.normal(size=(n, n)), (2.6, 2.0))) * .00028; b = ss(.0016, -.0016, e) * (.30 + .70 * ss(A[0, 0] - .001, A[0, 0] + .013, mir)); base = wash(look['brow'], b * look.get('brows', .80))
    if 'freckles' in look:
        fr = np.zeros((n, n))
        for i in range(int(170 * look['freckles'])):
            sd = -1 if i % 2 else 1; fx, fy, r, k = .5 + sd * abs(rnd.normal(.060, .040)), .320 + rnd.normal(0, .020), rnd.uniform(.0007, .0015) * n, rnd.uniform(.14, .42); cx, cy = fx * n, fy * n; b0, b1 = int(cx - 8), int(cy - 8); yy, xx = np.mgrid[b1:b1 + 17, b0:b0 + 17]; fr[b1:b1 + 17, b0:b0 + 17] = np.maximum(fr[b1:b1 + 17, b0:b0 + 17], k * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) ** 1.5))
        base = wash('#a8623f', fr * ss(.008, .016, d) * ss(.85, 1.05, at(.5, ny, .030, .014)))
    if 'lines' in look:      # forty-four years: under the eyes, from the nose down, where he laughs and where he worries
        from scipy.interpolate import PchipInterpolator as PI
        def crease(P, w, a, under=.5):
            nonlocal base; P = np.array(P, float); t = np.linspace(0, 1, 60); i = np.linspace(0, 1, len(P)); q = np.c_[PI(i, P[:, 0])(t), PI(i, P[:, 1])(t)]; lo, hi = q.min(0) - w * 5, q.max(0) + w * 5; m = (mir > lo[0]) & (mir < hi[0]) & (y > lo[1]) & (y < hi[1]); D = np.hypot(mir[m][:, None] - q[:, 0], y[m][:, None] - q[:, 1]); j = D.argmin(1); k = np.zeros((n, n)); k[m] = np.exp(-(D.min(1) / w) ** 2) * np.sin(np.pi * np.clip(t[j], .06, .94)) ** .6 * a * look['lines']; base = wash(look['shade'], k); k2 = np.zeros((n, n)); k2[m] = np.exp(-(np.hypot(mir[m] - q[j, 0], y[m] - q[j, 1] - w * 2.1) / (w * 1.3)) ** 2) * np.sin(np.pi * np.clip(t[j], .06, .94)) * a * .10 * under; base = base * (1 + k2)[..., None]
        crease([(.044, .2985), (.058, .3080), (.076, .3085), (.094, .2995)], .0032, .42); crease([(.050, .3130), (.066, .3205), (.088, .3165)], .0040, .16); crease([(.031, .3480), (.046, .3640), (.060, .3880), (.068, .4150), (.066, .4300)], .0042, .46); crease([(.060, .4210), (.0655, .4330), (.064, .4440)], .0032, .22)
        for a0, b0, c0, d0 in ((.1005, .2810, .1180, .2700), (.1015, .2855, .1215, .2830), (.1005, .2900, .1185, .2965)): crease([(a0, b0), ((a0 + c0) / 2, (b0 + d0) / 2 + .0008), (c0, d0)], .0013, .34)
        for y0, w0 in ((.2120, .090), (.1940, .100), (.1765, .088)): crease([(.0, y0 + .0015), (w0 * .35, y0 - .0015), (w0 * .7, y0 + .0005), (w0, y0 + .0045)], .0017, .24)
        crease([(.0125, .2330), (.0100, .2440), (.0118, .2560)], .0018, .30)
    for sx, sy, sr in look.get('spots', ()): q_ = np.hypot(x - sx, y - sy) / sr; base = wash('#b4453a', .42 * np.exp(-q_ ** 2)); base = base + .05 * np.exp(-(np.hypot(x - sx + sr * .25, y - sy + sr * .3) / (sr * .4)) ** 2)[..., None]      # sixteen years old
    return base, dict(eye=d, lip=lip, brow=b, body=body)
# where hair ends and skin begins on a sheet that has both, one half of it: over the forehead, down before the ear, up and round behind it
EDGE = {'tess': [(.5, .108), (.45, .124), (.40, .140), (.365, .158), (.340, .182), (.322, .212), (.312, .245), (.314, .285), (.296, .325), (.278, .322), (.262, .300), (.225, .290), (.190, .297), (.150, .345), (.10, .385), (.05, .425), (0, .455)],
        'dell': [(.5, .112), (.45, .122), (.40, .138), (.36, .162), (.338, .195), (.322, .235), (.316, .285), (.306, .330), (.286, .362), (.274, .335), (.255, .300), (.215, .292), (.180, .325), (.165, .385), (.10, .412), (.05, .430), (0, .445)]}
def scalp(who, h):
    """0 on skin .. 1 on hair, and the edge between them breaks up along the strands"""
    n = h.shape[0]; L = lum(h); y, x = np.mgrid[0:n, 0:n] / n
    if who == 'zach': m = (gf(L, 3) < .31) & (y < .50) & ~((np.abs(x - .5) < .135) & (y > .215)); lb, k = label(m); sz = np.bincount(lb.ravel()); sz[0] = 0; return gf((sz[lb] > .01 * n * n).astype(float), 2.)
    if who not in EDGE: return np.zeros((n, n))
    P = EDGE[who]; e = shape(n, [(0, -.01)] + P[::-1] + [(1 - a, b) for a, b in P] + [(1, -.01)]); f = flow(L, 24, 5); f = f - gf(f, 9); f = f / f.std(); return ss(.0045, -.0045, e - f * .0030 * np.exp(-(e / .02) ** 2))
LOOK = {'josie': dict(young='Female_Child_01', skin='#e6b499', cheek='#d8745c', shade='#a3695a', lip='#c97f70', brow='#4a2c1f', blush=1.05, brow3=(-.6, 0, 1.), root=1.22),
        'tess': dict(young='Female_Child_01', skin='#ecbfa2', cheek='#dc7f66', shade='#a8735c', lip='#cc8677', brow='#74553a', freckles=1.5, brows=.66, brow3=(-.6, .6, 1.)),
        'zach': dict(young='Female_Child_01', place=dict(mouth=(.0468, .4046, .3890, .4262, .4062)), sheet='m', skin='#e2b294', cheek='#d2735c', shade='#9a6650', lip='#c48578', brow='#2c1d17', blush=.9, lash=.55, brows=.74, brow3=(.8, -.6, 1.), spots=((.437, .252, .0032), (.568, .443, .0036))),
        'dell': dict(sheet='o', skin='#e6baa2', cheek='#cf7360', shade='#8f5846', lip='#b27365', brow='#8d8680', blush=.9, lash=.40, brows=.72, age=.85)}
RIBBON = {'josie': [(0, '#1a110d'), (.25, '#30201a'), (.5, '#482f25'), (.78, '#664839'), (1, '#8c6a57')],
          'tess': [(0, '#33281f'), (.25, '#584838'), (.5, '#806c51'), (.78, '#a58f6d'), (1, '#cbb68f')],
          'zach': [(0, '#0f0b09'), (.25, '#1f1713'), (.5, '#33261f'), (.78, '#4c392d'), (1, '#6c5240')],
          'dell': [(0, '#3f3b39'), (.25, '#5f5a57'), (.5, '#86807b'), (.78, '#a9a39d'), (1, '#cdc7c0')]}
FINE = {'tess': .8}      # whose hair is painted hair by hair
def lower(X, i):
    """Josie's hair comes further down on her forehead than it was made. i: which points are hair"""
    q = X[i]; f = ss(-.005, -.060, q[:, 1]) * ss(.075, .120, q[:, 2]); X[i] = q + f[:, None] * [0, -.004, -.021]
def wisps(z, fit, n):
    """small hairs on the skin where a solid piece of hair begins -> how much hair, how much shade under it, and where it knows. z: the head; fit: its size and place on the body"""
    from PIL import Image, ImageDraw
    X = z['X'].astype(float) * fit[0] + fit[1]; T, UV, kind = z['T'], z['UV'].astype(float), z['kind']; lower(X, np.unique(T[kind >= 4])); import era; era.aside(X, T, kind, *era.ASIDE); R, G, Z0, Z1 = .078, 500, -.02, .20; A = 1.5; s = G / (2 * A * R)
    c = lambda p: np.stack([(np.arctan2(p[..., 0], -p[..., 1]) + A) * R * s, (Z1 - p[..., 2]) * s], -1); N_ = 28; ij = np.array([(i, j) for i in range(N_ + 1) for j in range(N_ + 1 - i)]) / N_; ba = np.c_[ij, 1 - ij.sum(1)]; H_ = int((Z1 - Z0) * s)
    def out(k_):      # how far out a thing reaches, seen from all round: hair that dips under the skin is not hair
        t = T[(kind == k_)]; t = t[X[t][..., 1].max(1) < .03]; p = np.einsum('bk,tkc->tbc', ba, X[t]).reshape(-1, 3); q = np.round(c(p)).astype(int); ok = (q >= 0).all(1) & (q[:, 0] < G) & (q[:, 1] < H_); g = np.zeros((H_, G)); np.maximum.at(g, (q[ok, 1], q[ok, 0]), np.hypot(p[ok, 0], p[ok, 1])); from scipy.ndimage import grey_closing; return grey_closing(g, 5)
    m = out(4) > out(0) + .0004; m = binary_opening(gf(m.astype(float), 1.) > .5, iterations=2); m = gf(m.astype(float), 3.) > .5; d = gf(edt(~m) - edt(m), 1.) / s
    import cloth; k = kind == 0; at, g = cloth.spread([type('P', (), dict(X=X, T=T[k], UV=UV[k]))], n); P = at[:n // 2, :, :3]; q = c(P); gx, gy = q[..., 0], q[..., 1]; ok = (np.abs(gx - G / 2) < G / 2 - 8) & (P[..., 1] < .03) & (gy > 0) & (gy < H_ - 1)
    # every small hair is a line of its own: out of the edge, forward and down, bent, and thinner towards its end
    Q = 4; im = Image.new('L', (G * Q, H_ * Q)); dr = ImageDraw.Draw(im); rnd = np.random.default_rng(8); ey, ex = np.nonzero(m & ~binary_erosion(m)); ny, nx = np.gradient(-gf(m.astype(float), 5.)); side = np.sign(G / 2 - ex)
    for i in rnd.integers(len(ey), size=len(ey) * 9):
        v = np.array([nx[ey[i], ex[i]], ny[ey[i], ex[i]]]); v = v / max(np.hypot(*v), 1e-6) + [side[i] * .25, .75]; t = math.atan2(v[1], v[0]) + rnd.normal(0, .30); L_ = (.0030 + .0095 * rnd.random() ** 2.6) * s * Q; bend = rnd.normal(0, .55); q = np.array([ex[i] + rnd.random(), ey[i] + rnd.random()]) * Q - np.array([math.cos(t), math.sin(t)]) * .0022 * s * Q; K = 9; dark = int(rnd.integers(120, 230))
        for k_ in range(K): r = q + np.array([math.cos(t), math.sin(t)]) * L_ / K; dr.line([tuple(q), tuple(r)], fill=int(dark * (1 - .55 * k_ / K)), width=max(1, round(3.2 * (1 - .8 * k_ / K)))); q = r; t += bend / K
    fine = gf(np.asarray(im).astype(float) / 255, .8)
    C = [np.clip(gy, 0, m.shape[0] - 1), np.clip(gx, 0, G - 1)]; e = np.where(ok, map_coordinates(d, C, order=1), 1.); f_ = map_coordinates(fine, [C[0] * Q, C[1] * Q], order=1) * ok; o = np.zeros((3, n, n)); o[0, :n // 2] = np.maximum(ss(.0018, -.0022, e), f_ * ss(.014, .006, e)); o[1, :n // 2] = np.exp(-np.maximum(e, 0) / .010) * ok; o[2, :n // 2] = ok; lobe = ss(.033, .041, P[..., 2]); o[0, :n // 2] = np.maximum(o[0, :n // 2], ss(1.36, 1.42, np.abs(gx / G - .5) * 2 * A) * (g[:n // 2] >= 0)) * lobe; o[1, :n // 2] *= ss(.030, .056, P[..., 2]); return o      # where her ears would be there is hair, and below that there is none
FIT = (1.02, (0, 0, -.014))      # Josie's, as in real.py
def sheet(who, h, piece, line, under, sure=None):
    """the whole head sheet. piece: what of it is hair in one piece; line: 0 on skin .. 1 on the scalp, for a painted hairline; under: the shade below it"""
    top = scalp(who, h); own = who in EDGE or who == 'zach'; a = np.maximum(gf(piece.astype(float), 1.), top); L = lum(h); n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n
    b, m = skin(h, LOOK[who], a if own else None); band = (gf(L, 4) < .14) & (a > .5) & (((np.abs(x - .5) > .39) & (y < .20)) | (y > .6)) if who == 'tess' else np.zeros((n, n), bool); hm = (a > .6) & ~band; t = hair(L, hm, RIBBON[who], fine=FINE.get(who, 0)); band = gf(band.astype(float), 2.)[..., None]; t = t * (1 - band) + (h * .8 + .012) * band
    root = hx(RIBBON[who][2][1]) * .92 * LOOK[who].get('root', 1); o = h.copy(); s = line[..., None]
    low = (np.abs(x - .5) < .20) & (y < .86) & ((x < .678 - (y - .722) * 1.24) | (who != 'tess'))      # the foot of the neck
    if own: sk = ((y < .70) | low) & ((y < .60) | (np.abs(x - .5) < .36)) & (gf(L, 3) > .16) | (top > .01)
    else: sk = np.clip((lum(gf(h, (3, 3, 0))) > .16) * (y > .11) + (line > 0), 0, 1).astype(bool) & ~piece
    if sure is not None: sk |= (sure > .5) & ~piece      # nothing of the old hairline stays
    o = np.where(sk[..., None], b, o)
    o = o * (1 - (under * .38)[..., None]) + o * hx(LOOK[who]['shade']) * (under * .38)[..., None]
    if line.any(): st = flow(np.clip(np.random.default_rng(5).random((n, n)) * .4 + L * .6, 0, 1), 10, 5); o = o * (1 - s) + (root * (1 + (st - st.mean())[..., None] * .8)) * s
    LAST[who] = (1 - a) * (1 - line); a = a[..., None]; return o * (1 - a) + t * a
LAST = {}      # how much of the sheet painted last is skin
def bleed(c, on):
    """colour runs on beyond the edge of every piece (on: where there are any), or the dark around them shines through the seams"""
    from scipy.ndimage import distance_transform_edt as edt, binary_erosion; e = binary_erosion(on, iterations=2, border_value=1); i = edt(~e, return_distances=False, return_indices=True); return np.where(e[..., None], c, c[i[0], i[1]])
def relief(own, child, skin_):
    """the normal map of a young face: eyes, nose, mouth and cheeks from a child's, ears and hair its own, and forehead, jaw and neck quite smooth. skin_: how much of it is skin"""
    n = own.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; m = np.abs(x - .5); f = ss(1.12, .84, np.hypot(m / .165, (y - .345) / .118))[..., None]; e = (ss(.186, .206, m) * ss(.262, .285, y) * ss(.450, .420, y))[..., None]; c = np.array([127.5, 127.5, 255.]) * (1 - np.maximum(f, e)) + child * f + own * np.maximum(e - f, 0); return own * (1 - skin_[..., None]) + c * skin_[..., None]
def strands(who, op, lash):
    a = op[..., 3]; c = op[..., :3]; l = lum(c); lash = lash if lash.shape == a.shape else np.zeros(a.shape, bool); w = (a > .08).astype(float); l = np.where(a > .08, l, gf(l * w, 6) / np.maximum(gf(w, 6), 1e-3)); t = hair(l, a > .5, RIBBON[who], fine=FINE.get(who, 0)); al = gf(a, 2.2); al = ss(.34, .60, al * .8 + a * .2) if who != 'dell' else a; al = np.where(lash, a, al); k = lash[..., None]; return np.dstack([np.where(k, c * .4, t), al])
