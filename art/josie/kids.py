"""kids.py: everybody else at the camp. each of them is put together from what the artists made (Microsoft Rocketbox, MIT: all of theirs of one sex share one skeleton and one way
of laying out the sheet, so a head, a top, trousers and shoes from different people fit as they are) and painted the way our four are.
people.py does the rest: WHO=troy python3 people.py paint.   python3 kids.py heads [who..] reads the heads out"""
import os, sys, glob, numpy as np
from scipy.ndimage import gaussian_filter as gf, label
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); M, F = 'Male_Adult_', 'Female_Adult_'
# k: how tall; head; wear: which piece from whom, and how it is painted. pj: what the big ones sleep in
KIDS = {
 'troy':   dict(k=.985, head=M + '16', wear=[('top', M + '10', 'track'), ('legs', M + '16', ('jeans', 0)), ('feet', M + '10', ('keep', .8, 1.))], hands=M + '10', pj=('#cfc6b2', 'duck')),
 'mitch':  dict(k=.970, head=M + '11', wear=[('top', M + '11', ('dye', '#9c7a3a')), ('legs', M + '11', ('jeans', 1)), ('feet', M + '11', ('keep', .8, 1.5))], hands=M + '11', pj=('#8d8f8c', 'stripe')),
 'dex':    dict(k=.990, head=M + '12', wear=[('top', M + '12', ('keep', .55, 1.15)), ('legs', M + '12', ('jeans', 0)), ('feet', M + '12', ('keep', .4, .85))], hands=M + '12', pj=('#a9a08c', 'green')),
 'ray':    dict(k=1.00, head=M + '20', wear=[('top', M + '20', ('dye', '#83817a')), ('legs', M + '20', ('jeans', 2)), ('feet', M + '20', ('keep', .6, 1.3))], hands=M + '20', pj=('#6f7d86', 'blue')),
 'gus':    dict(k=.960, head=M + '02', wear=[('top', M + '16', 'camp'), ('legs', M + '10', ('dye', '#4a4f57')), ('feet', M + '10', ('keep', .5, .95))], hands=M + '16', pj=('#a5533f', 'bear')),
 'luke':   dict(k=.975, head=M + '06', wear=[('top', M + '06', ('dye', '#55706f')), ('legs', M + '06', ('jeans', 2)), ('feet', M + '06', ('keep', .7, .9))], hands=M + '06'),
 'howard': dict(k=.965, head=M + '08', wear=[('top', M + '01', 'polo'), ('legs', M + '01', ('keep', .9, .9)), ('feet', M + '01', ('keep', .6, .95))], hands=M + '01', socks='#3f5a45'),
 'fitz':   dict(k=.995, head=M + '04', wear=[('top', M + '04', 'fitz'), ('legs', M + '04', ('keep', .8, 1.25)), ('feet', M + '04', ('keep', .12, .8))], hands=M + '04'),
 'paige':  dict(k=.965, head=F + '15', wear=[('top', F + '02', 'sweater'), ('legs', F + '17', ('jeans', 0)), ('feet', F + '17', ('keep', .8, 1.1))], hands=F + '02'),
 'kim':    dict(k=.980, head=F + '11', wear=[('top', F + '12', 'guard'), ('legs', F + '12', 'shorts'), ('feet', F + '12', ('keep', .05, 1.1))], hands=F + '12', socks='#e5ddca', under='#d6d0c2'),
 'wren':   dict(k=.925, head=F + '03', wear=[('top', F + '09', ('keep', .8, .80)), ('legs', F + '09', ('dye', '#33343a')), ('feet', F + '09', ('keep', .8, .9))], hands=F + '09', under='#a39c92'),
 'amy':    dict(k=.950, head=F + '13', wear=[('top', F + '17', ('dye', '#b58a80')), ('legs', F + '17', ('jeans', 1)), ('feet', F + '17', ('keep', .7, 1.))], hands=F + '17', under='#d5ccb8'),
 'dana':   dict(k=.940, head=F + '14', wear=[('top', F + '14', ('keep', .9, .95)), ('legs', F + '14', ('jeans', 2)), ('feet', F + '14', ('keep', .9, 1.3))], hands=F + '14'),
 'tina':   dict(k=.955, head=F + '05', wear=[('top', F + '12', 'hood'), ('legs', F + '05', ('jeans', 1)), ('feet', F + '17', ('keep', .7, 1.))], hands=F + '12', under='#c2ac72')}
GUY, GIRL = dict(sheet='m', cheek='#d0705a', shade='#94604b', lip='#bd8070', blush=.7, lash=.5, brows=.78), dict(cheek='#db7d68', shade='#a06a55', lip='#c6766a', blush=.95)
LOOK = {'troy': GUY | dict(skin='#e2ab88', brow='#8a6840', lip='#c08272', blush=.9), 'mitch': GUY | dict(skin='#e6b197', brow='#563624', blush=1.15), 'luke': GUY | dict(skin='#dba888', brow='#38261b'), 'howard': GUY | dict(skin='#e3b297', brow='#4a3424', blush=.9),
        'fitz': GUY | dict(skin='#ad7c56', cheek='#a65a3d', shade='#5f3b29', lip='#9c6352', brow='#1d1512', blush=.55, beard=1), 'dex': GUY | dict(skin='#835a40', cheek='#86452f', shade='#40281d', lip='#84524a', brow='#15100d', blush=.5), 'ray': GUY | dict(skin='#e1b19a', brow='#33231b', blush=.8), 'gus': GUY | dict(skin='#dfb093', brow='#241a14', blush=.8),
        'paige': GIRL | dict(skin='#efc0a0', cheek='#dd7c68', lip='#c8665f', brow='#86603a'), 'kim': GIRL | dict(skin='#d9a67f', cheek='#cd7358', shade='#8a5b42', lip='#b86f60', brow='#251b16'), 'wren': GIRL | dict(skin='#ecc7b0', cheek='#d28c7b', shade='#93695a', lip='#b4746a', brow='#211917', blush=.7),
        'amy': GIRL | dict(skin='#edc1a4', brow='#a17e50'), 'dana': GIRL | dict(skin='#e5b596', brow='#4c3625', freckles=1), 'tina': GIRL | dict(skin='#dcab8a', shade='#8f5e48', brow='#1e1613')}
R_ = lambda *c: list(zip((0, .25, .5, .78, 1), c))
RIBBON = {'troy': R_('#4a351f', '#7d5f38', '#a98a55', '#cdb079', '#e8d3a0'), 'mitch': R_('#2a170f', '#4a2b1b', '#6b432c', '#8f6244', '#b58a68'), 'luke': R_('#1b120c', '#352419', '#543c29', '#7b5c42', '#a3825f'), 'howard': R_('#1e1510', '#37271c', '#543d2c', '#78593f', '#9c7a58'), 'fitz': R_('#0d0a09', '#1b1512', '#2c231e', '#43372f', '#5f5046'), 'dex': R_('#0a0807', '#14100e', '#201a17', '#322a25', '#473d37'),
          'ray': R_('#17100d', '#2b1e18', '#443028', '#624a3e', '#86695a'), 'gus': R_('#0f0b09', '#201813', '#35281f', '#4f3c2f', '#705845'), 'paige': R_('#4b3722', '#7c5f3c', '#a88757', '#ccb07f', '#ead6ac'), 'kim': R_('#0e0a08', '#1d1512', '#31241e', '#4a382f', '#6a5346'), 'wren': R_('#0b0b0d', '#161619', '#25252a', '#3b3c44', '#5c5f6a'), 'amy': R_('#5a4630', '#947850', '#c2a676', '#e0cb9f', '#f3e6c6'), 'dana': R_('#20160f', '#3b2a1c', '#5d442e', '#866748', '#b08f67'), 'tina': R_('#0e0b0b', '#1b1516', '#2c2425', '#433839', '#635658')}
CURLS = ('luke', 'fitz', 'dex', 'gus'); BIAS = {'howard': 1.0}; YOUNG = {'mitch': ((0, .05, .10, .135, .155, .172), (.134, .132, .142, .172, .212, .262))}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def register():
    """so that the modules that made our four know these too"""
    import brush, real, rocket
    for w, d in KIDS.items(): girl = d['head'][0] == 'F'; brush.LOOK[w], brush.RIBBON[w] = LOOK[w], RIBBON[w]; real.FIT[w] = (1.015, (0, 0, -.008)) if girl else (1.0, (0, 0, -.004)); real.STYLE[w] = (.13, .09, .07) if girl else (.09, .06, .05); rocket.CAST[w] = 'Adults/' + d['head']; rocket.GAIN[w] = {'smile': 1.15 if girl else 1.4}
# ---- which pieces of a body are what
def pick(av, what):
    """top, legs, feet or hands of one of the artists' people: numbers of the pieces"""
    from tailor import BONES; b = [i for i, k in enumerate(av.z['mats'].tolist()) if 'body' in k][0]; o = []; male = av.name[0] == 'M'
    for i in range(av.isl.max() + 1):
        f = np.nonzero(av.isl == i)[0]
        if av.z['mi'][f[0]] != b: continue
        q = av.z['X'][av.z['T'][f]].reshape(-1, 3); ax = np.abs(q[:, 0]); lo, hi = q[:, 2].min(), q[:, 2].max()
        k = 'feet' if hi < .215 else 'legs' if hi < 1.075 and lo < .66 else 'hands' if ax.max() > (.655 if male else .60) and len(f) > 600 else 'arms' if ax.min() > .15 and not male and len(f) > 200 and av.name[-2:] in ('17', '13') else None if ax.min() > .40 else 'top'
        if k == 'arms': k = 'hands'                     # bare arms: skin, like the hands
        if k == what: o.append(i)
    return o
def tuck(top, legs):
    """under a hem trousers lie closer than they would by themselves"""
    from tailor import sm; b = top.X[(np.abs(top.X[:, 0]) < .20) & (top.X[:, 2] < 1.15)]; z0 = b[:, 2].min(); legs.X = legs.X - legs.normals() * (.016 * sm(z0 - .004, z0 + .022, legs.X[:, 2]))[:, None]
def dress(who):
    """-> skeleton, pieces, what is worn round the neck, as people.py wants it"""
    from tailor import Av, outside, tree, sm; import tailor; d = KIDS[who]; av = {}; A = lambda n: av.setdefault(n, Av(n)); take = lambda n, w: A(n).take(pick(A(n), w)); ps = [take(n, w) for w, n, _ in d['wear']] + [take(d['hands'], 'hands')]; sk = A(d['wear'][0][1]).sk
    if d['wear'][0][1] != d['wear'][1][1]: tuck(ps[0], ps[1]); outside(ps[0], ps[1], .006, sm(1.10, 1.02, ps[0].X[:, 2]))      # the hem goes over trousers from somebody else
    d['_'] = ps; d['names'] = [n for _, n, _ in d['wear']] + [d['hands']]; body = ps[0]
    for p in ps[1:]: body = body + p
    parts = {'body': (body, 'coat')}
    if 'pj' in d: q = [A(M + '16').take(pick(A(M + '16'), 'top')), A(M + '10').take(pick(A(M + '10'), 'legs')), A(M + '16').take(pick(A(M + '16'), 'feet')), A(M + '16').take(pick(A(M + '16'), 'hands'))]; d['_pj'] = q; tuck(q[0], q[1]); outside(q[0], q[1], .006, sm(1.10, 1.02, q[0].X[:, 2])); p = q[0] + q[1] + q[2] + q[3]; parts['pj'] = (p, 'tee')
    return sk, parts, [ps[0]]
# ---- cloth
def jeans(C, L, m, kind):
    lo = C.gf(np.where(m, L, 0), 60) / np.maximum(C.gf(m * 1., 60), .02); t = np.clip((C.gf(L, 1.6) * np.clip(.42 / np.maximum(lo, .05), .85, 3.4) ** .8 - .14) / .62, 0, 1)
    return C.ramp(t * .9 + .05, [[(0, '#34414e'), (.30, '#566c7d'), (.62, '#8b9ea8'), (1, '#c9d1d0')], [(0, '#27323f'), (.30, '#43586b'), (.62, '#6c8496'), (1, '#a9b9c0')], [(0, '#1c2128'), (.30, '#2f3842'), (.62, '#4a5661'), (1, '#77838a')]][kind])
def picture(kind, n=256):
    """little things printed all over pajamas"""
    im = Image.new('L', (n * 4, n * 4)); d = ImageDraw.Draw(im); s = n * 4 / 100; E_ = lambda x, y, a, b: d.ellipse([(x - a) * s, (y - b) * s, (x + a) * s, (y + b) * s], fill=255)
    if kind == 'duck': E_(26, 30, 13, 8); E_(37, 20, 6.5, 6.5); d.polygon([(42 * s, 18 * s), (50 * s, 21 * s), (42 * s, 24 * s)], fill=255); d.polygon([(12 * s, 22 * s), (20 * s, 28 * s), (14 * s, 32 * s)], fill=255); E_(74, 80, 13, 8); E_(63, 70, 6.5, 6.5); d.polygon([(58 * s, 68 * s), (50 * s, 71 * s), (58 * s, 74 * s)], fill=255); d.polygon([(88 * s, 72 * s), (80 * s, 78 * s), (86 * s, 82 * s)], fill=255)
    else:
        for x, y in ((28, 28), (74, 76)): E_(x, y, 11, 10); E_(x - 9, y - 9, 4.5, 4.5); E_(x + 9, y - 9, 4.5, 4.5)
    return np.asarray(im.resize((n, n), Image.LANCZOS)).astype(np.float32) / 255
def paint(who, reach, pj=False):
    import cloth as C; n = 2048; d = KIDS[who]; hx = C.hx; parts = d['_pj'] if pj else d['_']; names = [M + '16', M + '10', M + '16', M + '16'] if pj else d['names']
    at, g, hit, src = C.sheet(parts, names, n, lambda g, q: np.c_[q.normals(), reach(q)]); L = C.lum(src); f, seam = C.folds(L); y, x = np.mgrid[0:n, 0:n] / n; w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2); P, Nr, down, arm, rnd = at[..., :3], at[..., 3:6], at[..., 6], at[..., 7], at[..., 8]; c = src.copy(); sat = src.max(-1) - src.min(-1); flesh = (src[..., 0] - src[..., 2] > .13) & (src[..., 0] > .42) & (src[..., 0] > src[..., 1]) & (src[..., 1] > src[..., 2]) & (src[..., 1] > .46 * src[..., 0])
    cloth = lambda col, amp=1.1: hx(col) * (np.clip(f, .5, 1.5) ** amp * (1 + .035 * w1 + .02 * w2))[..., None]
    mute = lambda s, k: (lambda l: (l + (src - l) * s) * k)(L[..., None]); skin = np.zeros((n, n), bool); tidy = np.ones((n, n))
    def fill(m, i):         # a print goes, the cloth under it stays: as light as that piece mostly is, darker only where its big folds are
        nonlocal L; a = C.gf(C.nd_grow(m, 5).astype(np.float32), 4); own = (g == i) & ~C.nd_grow(m, 14); L = L * (1 - a) + np.median(L[own]) * a; f_, s_ = C.folds(np.where(hit, L, np.median(L[own]))); f[...] = f_; seam[...] = s_
    if pj:
        t, pat = d['pj']; fill((x > .40) & (x < .60) & (y > .50) & (y < .76) & (g == 0), 0); c[g == 0] = cloth(t)[g == 0]; pp = {'duck': ('#8c3f35', '#d9c27a'), 'bear': ('#4f6472', '#d6c5a2'), 'stripe': ('#c9c2b0', '#54677c'), 'green': ('#46584a', '#b9ad8a'), 'blue': ('#4c5f7a', '#c0bba8')}[pat]; a, b = np.arctan2(P[..., 0] - np.sign(P[..., 0]) * .095, -P[..., 1]) * .080, P[..., 2]; base = cloth(pp[0], .9)
        if pat in ('duck', 'bear'): im = picture(pat); s = .15; u = ((a / s) % 1 * 255).astype(int); v = ((1 - (b / s) % 1) * 255).astype(int); k = im[np.clip(v, 0, 255), np.clip(u, 0, 255)][..., None]; lg = base * (1 - k) + hx(pp[1]) * np.clip(f, .6, 1.3)[..., None] * k
        elif pat == 'stripe': q = (a / .052) % 1; k = (ss(.30, .36, q) * ss(.70, .64, q))[..., None]; lg = base * (1 - k) + hx(pp[1]) * np.clip(f, .6, 1.3)[..., None] * k
        else: lg = C.plaid(a, b, .085, pp[0], pp[1], ('#2c2f33', '#d8cdb4')) * np.clip(f, .6, 1.35)[..., None]
        c[g == 1] = lg[g == 1]; so = hx('#d9d3c4') * np.clip(.72 + .5 * C.gf(L, 3), .55, 1.1)[..., None]; c[g == 2] = so[g == 2]; skin = g == 3
    else:
        for i, (w, nm, how) in enumerate(d['wear']):
            m = g == i; k, a = (how, ()) if isinstance(how, str) else (how[0], how[1:]); own = m & flesh & (k in ('dye', 'guard', 'hood', 'shorts') or w == 'legs' and 'socks' in d) if w != 'feet' else m & flesh & (nm[0] == 'F'); own = own if not (w == 'legs' and 'socks' in d) else own & (src[..., 1] < .79 * src[..., 0]); und = m & flesh & (arm < .3) & (P[..., 1] < .02) & (P[..., 2] > 1.2) if 'under' in d and w == 'top' else np.zeros_like(m); skin |= own & ~und
            if k == 'keep': o = mute(*a)
            elif k == 'dye': o = cloth(a[0])
            elif k == 'jeans': o = jeans(C, L, m, a[0])
            elif k == 'track': red = C.gf((sat > .20).astype(np.float32), 1.)[..., None]; o = hx('#7f2b28') * (np.clip(f, .5, 1.6) ** 1.15 * (1 + .03 * w1))[..., None] * red + hx('#d8cdb6') * np.clip(L * 1.25, .1, 1.05)[..., None] * (1 - red)
            elif k == 'camp':      # what every camper gets on the first day
                fill((x > .40) & (x < .60) & (y > .50) & (y < .76) & m, i); o = cloth('#cbc2aa'); im = Image.new('L', (1024, 760)); q = ImageDraw.Draw(im); FN = [p_ for p_ in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p_)]; ft = ImageFont.truetype(FN[0] if FN else HERE + '/../reenie-beanie.ttf', 150); q.text((512, 120), 'CAMP', font=ft, fill=255, anchor='mm'); q.text((512, 640), 'LOON LAKE', font=ft, fill=255, anchor='mm')
                for X0, H_ in ((330, 250), (512, 340), (694, 250)): [q.polygon([(X0, 540 - H_ + j * H_ * .22), (X0 - 46 - j * 22, 540 - H_ + (j + 1.6) * H_ * .25), (X0 + 46 + j * 22, 540 - H_ + (j + 1.6) * H_ * .25)], fill=255) for j in range(3)]
                pr = np.asarray(im).astype(np.float32) / 255; zt, zb, hw = 1.40, 1.19, .135; px, py = (P[..., 0] + hw) / (2 * hw) * 1024, (zt - P[..., 2]) / (zt - zb) * 760; q = m & (P[..., 1] < 0) & (Nr[..., 1] < -.25) & (arm < .3) & (px > 1) & (px < 1022) & (py > 1) & (py < 758); kk = pr[py[q].astype(int), px[q].astype(int)][:, None] * .88; o[q] = o[q] * (1 - kk) + hx('#3f5a45') * np.clip(f[q], .7, 1.3)[:, None] * kk; ed = m & (arm > .5) & (down > .165); o[ed] = (hx('#3f5a45') * np.clip(f, .6, 1.3)[..., None])[ed]
            elif k == 'polo': fill(m & (arm < .3) & (P[..., 2] < parts[i].X[:, 2].min() + .030), i); li = C.gf((L < .42).astype(np.float32), 1.)[..., None]; o = hx('#d3cab4') * np.clip(L * 1.22, .45, 1.06)[..., None] * (1 - li) + hx('#3f5a45') * np.clip(.75 + .8 * L, .6, 1.25)[..., None] * li
            elif k == 'fitz': bl = C.gf(((src[..., 2] > src[..., 0] + .10) | (src[..., 0] > src[..., 1] + .18)).astype(np.float32), 2.)[..., None]; li = C.gf((L > .42).astype(np.float32), 2.)[..., None] * (1 - bl); o = cloth('#5b5a45') * (1 - bl) * (1 - li) + hx('#b28a4a') * np.clip(f, .6, 1.3)[..., None] * bl + hx('#b3a98f') * np.clip(.3 + L, .5, 1.1)[..., None] * li
            elif k == 'sweater':     # cream, knitted, with bands across it: you would know it anywhere
                bl = C.gf(((np.abs(x - .5008) < .066 * np.sqrt(np.clip(1 - np.where(y < .43, (.43 - y) / .062, ((y - .43) / .122) ** .8) ** 2, 0, 1))) | (y > .745)).astype(np.float32), 1.5)[..., None]; kn = hx('#e0d5bd') * (np.clip(L / np.median(L[m]), .6, 1.15) ** 1.3 * np.clip(f, .7, 1.25))[..., None]; z = np.where(arm > .5, 1.37 - down, P[..., 2]); bd = [(1.262, 1.285, '#8c3a35'), (1.222, 1.254, '#3f5c5f'), (1.191, 1.214, '#8c3a35')]
                for a0, b0, co in bd: q = (ss(a0 - .0015, a0 + .0015, z) * ss(b0 + .0015, b0 - .0015, z))[..., None]; kn = kn * (1 - q) + hx(co) * (np.clip(L / np.median(L[m]), .6, 1.15) ** 1.5)[..., None] * q
                o = kn * (1 - bl) + hx('#c9a7a0') * np.clip(.35 + L * .8, .5, 1.1)[..., None] * bl
            elif k in ('guard', 'hood'):
                gr = C.gf(((src[..., 1] > src[..., 0] + .07) & (src[..., 1] > src[..., 2] + .05)).astype(np.float32), 1.2)[..., None]; lo = (x > .50) & (x < .62) & (y > .55) & (y < .655); fill(lo & (sat > .06) & m, i); zi = C.gf((L > .40).astype(np.float32), .8)[..., None] * (1 - gr) * ~lo[..., None]; co = '#96352c' if k == 'guard' else '#8f93ad'; o = cloth(co, 1.25) * (1 - gr) * (1 - zi) + hx('#ddd3bd') * np.clip(.6 + .6 * L, .5, 1.1)[..., None] * gr + hx('#b9b4a8') * L[..., None] * 1.3 * zi
                if k == 'guard': cx, cz = .075, 1.265; u, v = np.abs(P[..., 0] - cx), np.abs(P[..., 2] - cz); q = m & (P[..., 1] < 0) & (arm < .3) & (((u < .009) & (v < .027)) | ((v < .009) & (u < .027))); q = C.gf(q.astype(np.float32), 1.2)[..., None]; o = o * (1 - q) + hx('#e6dcc6') * np.clip(f, .7, 1.2)[..., None] * q
            elif k == 'shorts': lt = C.gf(((P[..., 2] < .575) & ~flesh).astype(np.float32), 2.)[..., None]; o = jeans(C, L, m, 2) * (1 - lt) + hx('#d8cfba') * np.clip(.55 + .6 * L, .5, 1.1)[..., None] * lt
            c[m] = o[m]
            if und.any(): u_ = C.gf(C.nd_grow(und, 3).astype(np.float32), 1.2)[..., None] * m[..., None]; c = c * (1 - u_) + hx(d['under']) * (np.clip(C.gf(f, 6), .8, 1.1) * (1 + .03 * w1 + .02 * w2))[..., None] * u_
        skin |= g == len(d['wear'])
    # skin is the same skin as the face
    w_ = skin & np.isin(g, [i for i, k in enumerate(names) if k == M + '16']) & (x > .74) & (y > .785) & (y < .855)      # nobody wears a watch in bed
    if w_.any(): a = C.gf(w_.astype(np.float32), 5); L = L * (1 - a) + np.median(L[skin & ~w_ & (x > .70) & (y > .70)]) * a; src = src * (1 - a[..., None]) + np.median(src[skin & ~w_ & (x > .70) & (y > .70)], 0) * a[..., None]
    r = C.gf(L, 2.5) / np.maximum(C.gf(L, 26), .05); fine = C.gf(L, .8) / np.maximum(C.gf(L, 4), .05); red = C.gf(src[..., 0] - src[..., 1], 5); q = red[skin] if skin.any() else red.ravel(); red = np.clip((red - np.percentile(q, 30)) / max(np.percentile(q, 97) - np.percentile(q, 30), 1e-3), 0, 1); tn, wm = hx(LOOK[who]['skin']), hx(LOOK[who]['cheek']); b = tn * .97 * (np.clip(r, .6, 1.25) ** .9 * np.clip(fine, .75, 1.15) ** .8)[..., None]; k = (red * .30)[..., None]; b = b * (1 - k) + wm * k * np.clip(r, .6, 1.2)[..., None]; s = C.gf(skin.astype(np.float32), 1.)[..., None]; c = c * (1 - s) + b * s
    if 'socks' in d and not pj:      # pulled all the way up
        z = P[..., 2]; top = .40 if who == 'howard' else .215; m = (g == 1) & (z < top + .002) & (np.abs(P[..., 0]) < .25); k = C.gf(m.astype(np.float32), .8)[..., None]; rib = .94 + .06 * np.sin(rnd * 2 * np.pi / .0065); so = hx('#dcd4c2') * (np.clip(r, .8, 1.15) * rib)[..., None]
        for a0, b0 in ((top - .050, top - .034), (top - .026, top - .010)): q = (ss(a0 - .001, a0 + .001, z) * ss(b0 + .001, b0 - .001, z))[..., None]; so = so * (1 - q) + hx(d['socks'] if who == 'howard' else '#96352c') * q
        c = c * (1 - k) + so * k
    c = C.brushed(C.bleed(c, hit).astype(np.float32), 3, 1.8) * np.where(skin, 1, np.clip(seam, .55, 1.35))[..., None]; nm = 'tee' if pj else 'coat'; big = 1024 if who in ('troy', 'mitch', 'paige', 'kim', 'howard', 'luke', 'wren') and not pj else 768; C.save(C.bleed(c, hit), f'{who}_{nm}', 86, big); C.bumps(C.relief(g, names), f'{who}_{nm}_n', 512, 1.4, 1.)
# ---- heads
def hairline(who, h, n):
    """hair and skin tell themselves apart: by colour and by how restless they are. what is in the middle of a face is never hair, nor is a neck"""
    y, x = np.mgrid[0:n, 0:n] / n; h = h.astype(np.float32); L = h @ [.3, .59, .11]; q = np.dstack([gf(np.log(h[..., c] + .03), n / 700) for c in range(3)]); sd = np.sqrt(np.maximum(gf(L * L, n / 250) - gf(L, n / 250) ** 2, 0)) / (gf(L, n / 250) + .05); q = np.dstack([q, sd * 3]); sk = ((np.abs(x - .5) < .13) & (np.abs(x - .5) > .035) & (y > .32) & (y < .39)) | ((np.abs(x - .5) < .07) & (y > .18) & (y < .22)); hr = (y > .05) & (y < .13) & (np.abs(x - .5) > .18) & (np.abs(x - .5) < .42)
    if who == 'wren': sk &= y > .3
    a, b = q[sk], q[hr]; m0, m1 = a.mean(0), b.mean(0); S = np.cov(a.T) + np.cov(b.T) + np.eye(4) * 2e-3; w = np.linalg.solve(S, m1 - m0); s = (q - (m0 + m1) / 2) @ w / np.sqrt(w @ S @ w); face = (np.hypot((x - .5) / .150, (y - .315) / .150) < 1) & ((y > .262 + .30 * np.maximum(x - .44, 0)) | (who != 'wren')); s = np.where(face, -3, s) - 4 * ss(.46, .52, y) * (np.abs(x - .5) < .30) - 4 * ss(.50, .56, y) + BIAS.get(who, 0)
    if who in YOUNG: dx = np.abs(x - .5); s = np.where((y < np.interp(dx, *YOUNG[who]) + .004 * gf(np.random.default_rng(3).normal(size=(n, n)), n / 160) * n / 45) & (y > .05) & (dx < .175), 3, s)
    m = gf(s, n / 340) > 0
    for _ in range(2): lb, k = label(m); sz = np.bincount(lb.ravel()); sz[0] = 0; m = ~(sz[lb] > .004 * n * n)
    return (m & (y < .56)).astype(np.float32)
def face(who):
    import brush, rocket; d = glob.glob(rocket.AV + '/Adults/' + KIDS[who]['head'] + '/Textures/')[0]; g = lambda k: [d + f for f in os.listdir(d) if f.endswith(k + '.tga')]; h = np.asarray(Image.open(g('head_color')[0]).convert('RGB')) / 255.; n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; look = LOOK[who]; L0 = brush.lum(h); z = np.load(f'{HERE}/src/{who}_head.npz')
    if who in YOUNG: dx = np.abs(x - .5); k = gf(((y < np.interp(dx, *YOUNG[who])) & (dx < .175)).astype(np.float32), 9) * ss(.26, .20, dx); q = np.clip(((.5 + np.sign(x - .5) * (dx + .115)) * n).astype(int), 0, n - 1); L0 = L0 * (1 - k) + L0[np.arange(n)[:, None], q] * k
    def mask(ks, grow=0): im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im); [dr.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t, k in zip(z['UV'], z['kind']) if k in ks]; return np.asarray(im) > 0
    piece = mask((4,)) & ~mask((0,)); hr = hairline(who, h, n); hr = np.clip(gf(hr, 1.4), 0, 1); a = np.maximum(gf(piece.astype(np.float32), 1.), hr); ck = L0[(np.hypot((x - .5) / .13, (y - .35) / .05) < 1)].mean(); lit = np.clip(h * (.56 / ck), 0, 1); b, m = brush.skin(lit, look, a)
    if 'beard' in look: l = gf(L0, 2.); k = ss(.22, .10, l / ck * .25) * ss(.335, .37, y) * (y < .60) * (np.abs(x - .5) < .28) * (m['lip'] < .2); br = brush.ramp(np.clip(gf(L0, 1.2) / ck * .6, 0, 1), RIBBON[who]); b = b * (1 - (k * .88)[..., None]) + br * (k * .88)[..., None]
    L = L0
    if who in CURLS: l = gf(L, 1.1); lo, hi = np.percentile(l[a > .6], (2, 98.5)); t = brush.dabs(brush.ramp(np.clip((l - lo) / (hi - lo), 0, 1) ** .9 * .9 + .05, RIBBON[who]), 4, 9.)
    else: t = brush.hair(L, a > .6, RIBBON[who])
    low = (np.abs(x - .5) < .36) | (y < .62); sk = mask((0,)) & (((y < .78) & low) | (a > .01)); o = np.where(sk[..., None], b, h); o = o * (1 - a[..., None]) + t * a[..., None]
    from scipy.ndimage import distance_transform_edt as edt, binary_erosion, binary_dilation; ot = mask((0, 1, 2)); hm = mask((4,)) & ~ot
    if hm.any(): e = binary_erosion(hm, iterations=2); d_e, i_e = edt(~e, return_indices=True); go = (d_e > 0) & (d_e < 30) & ~binary_dilation(ot, iterations=3); o = np.where(go[..., None], o[i_e[0], i_e[1]], o)
    if 'under' in KIDS[who]:
        import cloth as C; q = z['kind'] == 0; p = type('P', (), dict(X=z['X'].astype(float), T=z['T'][q], UV=z['UV'][q].astype(float))); at, gi = C.spread([p], n); an = np.arctan2(at[..., 0], .018 - at[..., 1]); e = at[..., 2] - (-.067 - .029 * np.cos(an)); on = (gi >= 0) & (at[..., 2] < -.03) & (y > .5); k = (gf((on & (e < 0)).astype(np.float32), 1.2))[..., None]; rib = 1 - .16 * np.exp(-((e + .0125) / .0016) ** 2) - .10 * np.exp(-((e + .0005) / .0016) ** 2) + .05 * ((e > -.0125) & (e < 0)); cl = C.hx(KIDS[who]['under']) * (rib * (1 + .03 * C.noise(n, 26, 1)))[..., None]; o = o * (1 - k) + cl * k
    sv = lambda c, nm, s, q=88: (lambda im: (im.resize((s, s), Image.LANCZOS).save(rocket.TX + f'{who}_{nm}.webp', quality=q, method=6, exact=True), print(who, nm, s, os.path.getsize(rocket.TX + f'{who}_{nm}.webp') // 1000, 'KB')))(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))); sv(o, 'face', 1024); im = Image.open(g('head_normal')[0]).convert('RGB').resize((512, 512), Image.LANCZOS); im.save(rocket.TX + f'{who}_face_n.webp', quality=88, method=6)
    if g('opacity_color'): op = np.asarray(Image.open(g('opacity_color')[0]).convert('RGBA').resize((1024, 1024), Image.LANCZOS)) / 255.; n = 1024; y, x = np.mgrid[0:n, 0:n] / n; op = brush.strands(who, op, mask((3,)));
    if g('opacity_color') and who == 'tina': op = op.copy(); op[(x > .48) & (x < .945) & (y > .755) & (y < .845), 3] = 0      # one strand that hung right across her nose
    if g('opacity_color'): sv(op, 'strand', 1024 if KIDS[who]['head'][0] == 'F' else 512)
register()
if __name__ == '__main__':
    import rocket; rocket.AV = os.environ.get('AV', '/tmp/rocketbox/Assets/Avatars'); act, who = sys.argv[1], sys.argv[2:] or list(KIDS)
    for w in who: rocket.head(w, rocket.CAST[w]) if act == 'heads' else face(w)
