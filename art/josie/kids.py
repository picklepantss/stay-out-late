"""kids.py: everybody else at the camp. each of them is put together from what the artists made (Microsoft Rocketbox, MIT: all of theirs of one sex share one skeleton and one way
of laying out the sheet, so a head, a top, trousers and shoes from different people fit as they are) and painted the way our four are.
people.py does the rest: WHO=troy python3 people.py paint.   python3 kids.py heads [who..] reads the heads out"""
import os, sys, glob, numpy as np
from scipy.ndimage import gaussian_filter as gf, label
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); M, F = 'Male_Adult_', 'Female_Adult_'
# k: how tall; head; wear: which piece from whom, and how it is painted. pj: what the big ones sleep in
KIDS = {
 'troy':   dict(k=1.00, head=M + '16', wear=[('top', M + '10', 'letter'), ('legs', M + '16', ('jeans', 0)), ('feet', M + '10', ('keep', .8, 1.))], hands=M + '10', pj=('#cfc6b2', 'duck')),
 'mitch':  dict(k=.935, head=M + '02', wear=[('top', M + '16', 'manager'), ('legs', M + '11', ('jeans', 1)), ('feet', M + '11', ('keep', .8, 1.5))], hands=M + '16', pj=('#8d8f8c', 'stripe')),
 'dex':    dict(k=1.00, head=M + '12', wear=[('top', M + '16', 'raglan'), ('legs', M + '12', ('jeans', 0)), ('feet', M + '12', ('keep', .4, .85))], hands=M + '16', pj=('#a9a08c', 'green')),
 'ray':    dict(k=1.02, head=M + '11', wear=[('top', M + '20', 'athletic'), ('legs', M + '20', ('jeans', 2)), ('feet', M + '20', ('keep', .6, 1.3))], hands=M + '20', pj=('#6f7d86', 'blue')),
 'gus':    dict(k=.945, head=M + '20', wear=[('top', M + '16', 'jersey'), ('legs', M + '10', ('dye', '#4a4f57')), ('feet', M + '10', ('keep', .5, .95))], hands=M + '16', pj=('#a5533f', 'bear')),
 'luke':   dict(k=.965, up=.11, head=M + '06', wear=[('top', M + '12', 'leather'), ('legs', M + '06', ('jeans', 2)), ('feet', M + '06', ('keep', .7, .9))], hands=M + '12'),
 'howard': dict(k=.960, head=M + '08', wear=[('top', M + '11', 'scout'), ('legs', M + '01', ('dye', '#55593f')), ('feet', M + '01', ('keep', .6, .95))], hands=M + '11', socks='#8d362e', sock='#5b5f45'),
 'fitz':   dict(k=1.00, head=M + '04', wear=[('top', M + '16', 'tiedye'), ('legs', M + '04', ('keep', .8, 1.25)), ('feet', M + '04', ('keep', .12, .8))], hands=M + '16'),
 'paige':  dict(k=.955, head=F + '15', wear=[('top', F + '02', 'sweater'), ('legs', F + '17', ('jeans', 0)), ('feet', F + '17', ('keep', .8, 1.1))], hands=F + '02'),
 'kim':    dict(k=.990, head=F + '11', wear=[('top', F + '12', 'guard'), ('legs', F + '12', 'shorts'), ('feet', F + '12', ('keep', .05, 1.1))], hands=F + '12', socks='#e5ddca', shirt='#d6d0c2'),
 'wren':   dict(k=.915, head=F + '03', wear=[('top', F + '08', 'band'), ('legs', F + '08', 'ripped'), ('feet', F + '04', ('keep', .2, .9))], hands=F + '08', big=1, net=1, neck=1),
 'amy':    dict(k=.915, head='Female_Party_02', wear=[('top', F + '04', 'wind'), ('legs', F + '17', ('jeans', 0)), ('feet', F + '17', ('keep', .7, 1.1))], hands=F + '04', shirt='#ddd2bb'),
 'dana':   dict(k=.940, head=F + '14', wear=[('top', F + '14', ('keep', .9, .95)), ('legs', F + '14', ('jeans', 2)), ('feet', F + '14', ('keep', .9, 1.3))], hands=F + '14'),
 'tina':   dict(k=.955, head=F + '05', wear=[('top', F + '12', 'hood'), ('legs', F + '05', ('jeans', 1)), ('feet', F + '17', ('keep', .7, 1.))], hands=F + '12', shirt='#c2ac72'),
 'dad':    dict(k=.998, head=M + '14', wear=[('top', M + '11', 'porch'), ('legs', M + '10', ('sweats', '#8d8a85')), ('feet', 'Sports_Male_01', ('tube', '#ddd7c9', '#8d3a30'))], hands=M + '11', shirt='#dcd8cd', past=-.001, home=1)}      # at home, in his socks
# nobody is built like anybody else. k (above): how tall. bones: how much of the way from the bone before it is left (side, depth, height). wide: how much of its width (side, depth). belly: how far it comes forward
BUILD = {
 'dad':    dict(bones=dict(clav=(.97, 1, 1), uarm=(1.0, 1, 2.35), thigh=(1.06, 1, 1)), wide=dict(hips=(1.10, 1.13), spine=(1.17, 1.24), mid=(1.10, 1.15), chest=(1.05, 1.09), neck=1.06, clav=1.02, uarm=1.06, farm=1.02, hand=1.02, thigh=(1.10, 1.05), shin=1.04, foot=1.02), belly=.056),
 'troy':   dict(bones=dict(clav=(1.05, 1, 1), uarm=(1.06, 1, 1)), wide=dict(hips=(.95, .96), spine=(.95, .97), mid=(1.0, 1.0), chest=(1.06, 1.04), neck=1.04, clav=1.04, uarm=1.07, farm=1.05, thigh=1.02)),
 'mitch':  dict(bones=dict(clav=(.94, 1, 1), uarm=(.90, 1, 1), thigh=(.94, 1, .98), shin=(1, 1, .98)), wide=dict(hips=(.89, .90), spine=(.86, .88), mid=(.86, .87), chest=(.89, .87), neck=.86, clav=.92, uarm=.82, farm=.86, hand=.97, thigh=.85, shin=.88, foot=.98)),
 'dex':    dict(bones=dict(uarm=(.97, 1, 1), farm=(1.03, 1.03, 1.03), hand=(1.03, 1.03, 1.03), thigh=(.96, 1, 1), shin=(1, 1, 1.05), foot=(1, 1, 1.05)), wide=dict(hips=(.90, .92), spine=(.88, .90), mid=(.90, .90), chest=(.94, .91), neck=.90, clav=.95, uarm=.86, farm=.90, thigh=.87, shin=.90)),
 'ray':    dict(bones=dict(clav=(1.07, 1, 1), uarm=(1.10, 1, 1), farm=(.96, .96, .96), hand=(.96, .96, .96), thigh=(1.20, 1, 1)), wide=dict(hips=(1.28, 1.30), spine=(1.36, 1.44), mid=(1.32, 1.40), chest=(1.21, 1.26), neck=1.20, clav=1.16, uarm=1.38, farm=1.26, hand=1.05, thigh=(1.40, 1.13), shin=1.22, foot=1.08), belly=.060),
 'gus':    dict(bones=dict(clav=(1.01, 1, 1), uarm=(1.03, 1, 1), farm=(.97, .97, .97), hand=(.97, .97, .97), thigh=(1.07, 1, 1), shin=(1, 1, .93), foot=(1, 1, .93)), wide=dict(hips=(1.10, 1.12), spine=(1.14, 1.20), mid=(1.11, 1.16), chest=(1.07, 1.10), neck=1.03, clav=1.04, uarm=1.14, farm=1.09, hand=1.03, thigh=1.12, shin=1.08), belly=.024),
 'luke':   dict(bones=dict(clav=(.96, 1, 1), uarm=(.95, 1, 1), thigh=(.96, 1, 1)), wide=dict(hips=(.92, .92), spine=(.90, .90), mid=(.91, .90), chest=(.93, .90), neck=.90, clav=.95, uarm=.90, farm=.92, thigh=.90, shin=.92)),
 'howard': dict(bones=dict(clav=(.94, 1, 1), uarm=(.91, 1, 1), head=(1, 1, 1.10), thigh=(.97, 1, 1), shin=(1, 1, 1.03), foot=(1, 1, 1.03)), wide=dict(hips=(.97, .97), spine=(.93, .94), mid=(.91, .91), chest=(.91, .89), neck=.86, clav=.93, uarm=.86, farm=.88, thigh=.93, shin=.91)),
 'fitz':   dict(bones=dict(uarm=(1.01, 1, 1)), wide=dict(hips=(1.0, 1.02), spine=(1.01, 1.05), mid=(1.0, 1.0), chest=(1.0, .98), neck=.95, uarm=.95, farm=.95), belly=.010),
 'paige':  dict(bones=dict(uarm=(.97, 1, 1), shin=(1, 1, 1.03), foot=(1, 1, 1.03)), wide=dict(hips=(.97, .97), spine=(.92, .93), mid=(.95, .96), chest=(.97, .98), neck=.92, uarm=.92, farm=.93, thigh=.94, shin=.94)),
 'kim':    dict(bones=dict(clav=(1.05, 1, 1), uarm=(1.09, 1, 1)), wide=dict(hips=(.98, .99), spine=(.99, 1.0), mid=(1.04, 1.02), chest=(1.08, 1.05), neck=1.06, clav=1.06, uarm=1.14, farm=1.09, hand=1.03, thigh=(1.07, .98), shin=1.07)),
 'wren':   dict(bones=dict(clav=(.95, 1, 1), uarm=(.93, 1, 1), thigh=(.94, 1, 1)), wide=dict(hips=(.89, .90), spine=(.88, .89), mid=(.88, .89), chest=(.90, .89), neck=.86, clav=.92, uarm=.80, farm=.84, hand=.95, thigh=.82, shin=.85, foot=.96)),
 'amy':    dict(bones=dict(uarm=(.97, 1, 1), farm=(.97, .97, .97), hand=(.97, .97, .97), thigh=(1.03, 1, 1), shin=(1, 1, .96), foot=(1, 1, .96)), wide=dict(hips=(1.06, 1.06), spine=(1.07, 1.08), mid=(1.03, 1.04), chest=(1.0, 1.02), neck=.94, uarm=1.03, farm=1.0, hand=.96, thigh=1.06, shin=1.05, foot=.97))}
GUY, GIRL = dict(sheet='m', young='Female_Child_01', place=dict(mouth=(.0468, .4046, .3890, .4262, .4062)), cheek='#d8735c', shade='#a06a53', lip='#c9857a', blush=.95, lash=.5, brows=.74), dict(young='Female_Child_01', cheek='#db7d68', shade='#a87460', lip='#c97a6e', blush=1.05)
LOOK = {'troy': GUY | dict(skin='#e6b08c', brow='#93703f', lip='#cb8a7a', blush=1.05, brow3=(0, .8, 1.02)), 'mitch': GUY | dict(skin='#efc2a8', brow='#a1603a', cheek='#dc6f58', lip='#cf8677', blush=1.35, freckles=2.2, brows=.60, thick=.8, brow3=(2.2, -1.2, .92), spots=((.585, .437, .0042), (.433, .250, .0034))),
        'luke': GUY | dict(skin='#dfae90', brow='#2f2019', lip='#c27f74', thick=1.12, brow3=(-1.2, .6, 1.05), blush=.8), 'howard': GUY | dict(skin='#e9ba9f', brow='#5a4130', blush=1.15, thick=.85, brow3=(1.0, .2, .96), spots=((.436, .432, .0034),)),
        'fitz': GUY | dict(young=None, skin='#ad7c56', cheek='#a65a3d', shade='#5f3b29', lip='#9c6352', brow='#1d1512', blush=.55, beard=1), 'dex': GUY | dict(young='Male_Child_02', skin='#8a5f44', cheek='#8f4a33', shade='#4d3123', lip='#96615a', brow='#17110e', blush=.55, thick=.9, brow3=(1.2, 1.0, 1.0)),
        'ray': GUY | dict(skin='#e9bda5', brow='#6a4a34', cheek='#dd7760', lip='#cf887c', blush=1.25, thick=.95, brow3=(1.4, -1.6, 1.0), spots=((.560, .446, .0036),)), 'gus': GUY | dict(skin='#e2b596', brow='#2a1d16', blush=1.1, lip='#c8837a', thick=1.28, brow3=(3.0, -.4, 1.0), freckles=.35),
        'paige': GIRL | dict(skin='#f1c6a8', cheek='#e2827a', lip='#d9737c', brow='#957046', blush=.85, shadow=('#7f9fbd', .42), brow3=(.6, .6, 1.0)), 'kim': GIRL | dict(skin='#ddab85', cheek='#d27a5f', shade='#8f6048', lip='#bf786a', brow='#2b1f19', thick=1.15, brow3=(-.4, .8, 1.0)), 'wren': GIRL | dict(skin='#f2d6c7', cheek='#d69a8e', shade='#83615f', lip='#6a3340', brow='#1d1719', blush=.45, liner=.9, brow3=(-.6, 1.2, 1.0)),
        'amy': GIRL | dict(skin='#c18d66', cheek='#cb6a56', shade='#7d5139', lip='#bb6461', brow='#2a1d15', shadow=('#8a6aa0', .30), brow3=(1.0, 0, .95)), 'dana': GIRL | dict(skin='#e5b596', brow='#4c3625', freckles=1), 'tina': GIRL | dict(skin='#dcab8a', shade='#8f5e48', brow='#1e1613'),
        'dad': GUY | dict(young=None, place={}, sheet='o', skin='#dba78a', cheek='#c9674f', shade='#85523f', lip='#b0705f', brow='#33241a', blush=.85, lash=.35, brows=.78, thick=1.10, brow3=(.4, -3.0, 1.02), age=.75, lines=1.)}
R_ = lambda *c: list(zip((0, .25, .5, .78, 1), c))
RIBBON = {'troy': R_('#4a351f', '#7d5f38', '#a98a55', '#cdb079', '#e8d3a0'), 'mitch': R_('#3a1d10', '#66351d', '#95532e', '#b9774a', '#dba779'), 'luke': R_('#140d09', '#281a12', '#40291c', '#634430', '#8d6a4c'), 'howard': R_('#1e1510', '#37271c', '#543d2c', '#78593f', '#9c7a58'), 'fitz': R_('#0d0a09', '#1b1512', '#2c231e', '#43372f', '#5f5046'), 'dex': R_('#0a0706', '#1a1310', '#31251e', '#524036', '#7c6658'),
          'ray': R_('#1f130d', '#3a261a', '#573d2b', '#795a42', '#9d7d60'), 'gus': R_('#0f0b09', '#201813', '#35281f', '#4f3c2f', '#705845'), 'paige': R_('#4b3722', '#7c5f3c', '#a88757', '#ccb07f', '#ead6ac'), 'kim': R_('#0e0a08', '#1d1512', '#31241e', '#4a382f', '#6a5346'), 'wren': R_('#0b0b0d', '#161619', '#25252a', '#3b3c44', '#5c5f6a'), 'amy': R_('#150d09', '#2c1b12', '#4d3120', '#7d5435', '#b38154'), 'dana': R_('#20160f', '#3b2a1c', '#5d442e', '#866748', '#b08f67'), 'tina': R_('#0e0b0b', '#1b1516', '#2c2425', '#433839', '#635658'), 'dad': R_('#1b130e', '#35271d', '#4f3b2c', '#6f5744', '#957c66')}
CURLS = ('fitz', 'amy'); CROP = ('dex',); BIAS = {'howard': 1.0}
# where hair begins, drawn: from the middle of the forehead past the temple and the ear to the back, on the right half of the sheet. how far up it is clipped short: height over the joint, nothing there .. all of it
_R = [(.285, .318), (.262, .300), (.225, .288), (.190, .297), (.150, .345), (.10, .385), (.05, .42), (0, .445)]
EDGE = {'dex': [(.5, .134), (.41, .136), (.378, .140), (.368, .156), (.358, .214), (.340, .229), (.322, .234), (.315, .262), (.310, .318), (.294, .322)] + _R[1:], 'troy': [(.5, .126), (.43, .131), (.385, .150), (.360, .186), (.342, .224), (.325, .240), (.317, .300), (.300, .306)] + _R[1:],
        'paige': [(.5, .110), (.45, .118), (.40, .136), (.366, .162), (.344, .197), (.330, .231), (.320, .266), (.314, .302), (.302, .328)] + _R,
        'kim': [(.5, .114), (.45, .122), (.40, .139), (.366, .164), (.342, .196), (.326, .228), (.315, .262), (.311, .302), (.300, .330)] + _R, 'mitch': [(.5, .126), (.44, .133), (.39, .149), (.362, .178), (.340, .215), (.323, .245), (.315, .300), (.300, .322)] + _R}
EDGE |= {'howard': [(.5, .120), (.44, .127), (.39, .143), (.360, .174), (.340, .212), (.324, .240), (.317, .292), (.300, .300)] + _R[1:], 'ray': [(.5, .120), (.44, .128), (.39, .146), (.360, .176), (.338, .212), (.322, .240), (.314, .296), (.300, .320)] + _R, 'gus': [(.5, .118), (.44, .126), (.39, .144), (.358, .176), (.336, .214), (.322, .244), (.315, .300), (.300, .322)] + _R, 'luke': [(.5, .112), (.44, .120), (.39, .138), (.358, .170), (.336, .208), (.322, .240), (.314, .296), (.300, .322)] + _R}
EDGE['dad'] = EDGE['ray']
HANGS = {'paige': (.205, .32), 'mitch': (.275, .9), 'luke': (.275, .9)}      # some of it is in one piece with the head, before the ears or behind them
FADE = {'dex': (.070, .135), 'troy': (.045, .105), 'howard': (.015, .060)}
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def register():
    """so that the modules that made our four know these too"""
    import brush, real, rocket
    for w, d in KIDS.items(): girl = d['head'][0] == 'F'; brush.LOOK[w], brush.RIBBON[w] = LOOK[w], RIBBON[w]; real.FIT[w] = (1.015, (0, 0, -.008)) if girl else (1.0, (0, 0, -.004)); rocket.CAST[w] = 'Adults/' + d['head']; rocket.GAIN[w] = {'smile': 1.15 if girl else 1.4}
    brush.EDGE |= EDGE; brush.FINE |= {w: 1. for w in ('troy', 'mitch', 'kim', 'paige', 'ray', 'gus', 'luke', 'howard', 'wren')}
# ---- which pieces of a body are what
def pick(av, what):
    """top, legs, feet or hands of one of the artists' people: numbers of the pieces"""
    from tailor import BONES; b = [i for i, k in enumerate(av.z['mats'].tolist()) if 'body' in k][0]; o = []; male = av.name[0] == 'M'
    for i in range(av.isl.max() + 1):
        f = np.nonzero(av.isl == i)[0]
        if av.z['mi'][f[0]] != b: continue
        q = av.z['X'][av.z['T'][f]].reshape(-1, 3); ax = np.abs(q[:, 0]); lo, hi = q[:, 2].min(), q[:, 2].max()
        if lo > 1.50 and len(f) < 30: continue            # somebody's earrings
        k = 'feet' if hi < .215 else 'legs' if hi < 1.075 and lo < .66 else 'hands' if ax.max() > (.655 if male else .60) and len(f) > 600 else 'arms' if ax.min() > .15 and not male and len(f) > 200 and av.name[-2:] in ('17', '13', '08') else None if ax.min() > .40 else 'top'
        if k == 'arms': k = 'hands'                     # bare arms: skin, like the hands
        if k == what: o.append(i)
    return o
def tuck(top, legs):
    """under a hem trousers lie closer than they would by themselves"""
    from tailor import sm; b = top.X[(np.abs(top.X[:, 0]) < .20) & (top.X[:, 2] < 1.15)]; z0 = b[:, 2].min(); legs.X = legs.X - legs.normals() * (.016 * sm(z0 - .004, z0 + .022, legs.X[:, 2]))[:, None]
def higher(legs, up=.11):
    """a short jacket, and trousers from somebody who wears them low: they go on further up, where it covers them"""
    from tailor import Part; g = legs.seam(); T = g[legs.T]; z = np.zeros(g.max() + 1); z[g] = legs.X[:, 2]; seen = {}
    for f, t in enumerate(T):
        for k in range(3): seen.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append((f, k))
    top = z[np.unique(T)].max(); E_ = [v[0] for e, v in seen.items() if len(v) == 1 and e[0] != e[1] and min(z[e[0]], z[e[1]]) > top - .09]; mid = legs.X[legs.X[:, 2] > top - .05].mean(0); X, F, U, W_ = [], [], [], []
    for f, k in E_:
        i, j = legs.T[f, k], legs.T[f, (k + 1) % 3]; ui, uj = legs.UV[f, k], legs.UV[f, (k + 1) % 3]; n = len(X); lift = lambda p: np.array([mid[0] + (p[0] - mid[0]) * .96, mid[1] + (p[1] - mid[1]) * .96, top + up]); X += [legs.X[i], legs.X[j], lift(legs.X[j]), lift(legs.X[i])]; W_ += [legs.W[i], legs.W[j], legs.W[j], legs.W[i]]; F += [(n + 1, n, n + 3), (n + 1, n + 3, n + 2)]; U += [(uj, ui, ui), (uj, ui, uj)]
    return legs + Part(np.array(X), np.array(F), np.array(U), np.array(W_))
def pushed(p, J, hem=.200, r=(.048, .058)):
    """sweatpants, pushed up a little: a ribbed cuff close round the shin, and the cloth bags over it"""
    from tailor import BI; z = p.X[:, 2].copy(); z0 = z.min(); g = p.seam(); T = g[p.T]; e, n = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True); rim = np.isin(g, e[n == 1]) & (z < .18)
    for s, S in ((1, 'L'), (-1, 'R')):      # over a shoe the hem hangs lower behind than in front: here it goes round level
        on = (p.X[:, 0] * s > 0) & (z < .22); a = J['foot' + S]; w = np.arctan2(p.X[:, 1] - a[1] - .012, p.X[:, 0] - a[0]); q = on & rim; h = np.interp(w[on], w[q], z[q], period=2 * np.pi); z[on] = z0 + np.maximum(z[on] - h, 0) * (.22 - z0) / (.22 - h)
    new = np.interp(z, [z0, .062, .100, .140, .180, .245, .335, .47, .6], [hem, hem + .044, hem + .049, hem + .062, hem + .085, hem + .120, hem + .185, .47, .6]); new = np.where(z < .6, new, z)
    for s, S in ((1, 'L'), (-1, 'R')):
        on = (p.X[:, 0] * s > 0) & (z < .47); a, b = J['foot' + S], J['shin' + S]; t = (new - a[2]) / (b[2] - a[2]); ax = a[None, :2] + (b - a)[None, :2] * t[:, None] + [0, .020]; v = p.X[:, :2] - ax; L = np.hypot(v[:, 0], v[:, 1]) + 1e-6; u = v / L[:, None]; c = 1 / np.hypot(u[:, 0] / r[0], u[:, 1] / r[1]); k = ss(.064, .096, z); bag = ss(.50, .30, z) * .10; R = c * (1 - k) + L * (1 - bag) * k; p.X[on, :2] = (ax + u * R[:, None])[on]
    p.X[:, 2] = new; low = new < .36
    for S in 'LR':
        for b in ('foot', 'toe'): p.W[low, BI['shin' + S]] += p.W[low, BI[b + S]]; p.W[low, BI[b + S]] = 0
    return p
def socks(av, feet, ps, top=.262):
    """feet without toes, and the shins above them up to there. both shins share one place on the sheet"""
    low = ss(-.060, -.085, feet.X[:, 1]) * ss(.075, .050, feet.X[:, 2]); feet.smooth(low, .6, 14); sh = av.take(pick(av, 'legs'), lambda c, u: c[:, 2] < top); x, y, w, h = room(ps); z = sh.X[:, 2]; a, b = z.min(), z.max(); U = sh.UV; on = sh.X[sh.T][:, :, 0].mean(1) > 0
    for q in (on, ~on): u = U[q][..., 0]; U[q, :, 0] = x + (u - u.min()) / np.ptp(u) * w
    U[..., 1] = y + (sh.X[sh.T][..., 2] - a) / (b - a) * h; o = feet + sh; o.X = o.X + o.normals() * (.0022 + .0010 * (o.X[:, 2] > .10))[:, None]; return o
def shirt(top, neck, W, h, kind='shirt', box=None, skin=None, past=.007):
    """a wide collar shows what is under it. kind 'shirt': a plain one worn underneath, up to the neck, on its own strip of the sheet (box); 'skin': for a loose tee, the neck goes on.
    neck: her own, as a tree; W(point): what the neck hangs on there; h: the joint her head turns on"""
    from mathutils import Vector; from tailor import Part, BONES, BI; g = top.seam(); P = np.zeros((g.max() + 1, 3)); P[g] = top.X; Wg = np.zeros((len(P), len(BONES))); Wg[g] = top.W; T = g[top.T]; e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); e = e[e[:, 0] != e[:, 1]]; u, c = np.unique(e, axis=0, return_counts=True); nb = {}
    for i, j in u[c == 1]:
        if min(P[i][2], P[j][2]) > h[2] - .30 and max(abs(P[i][0]), abs(P[j][0])) < .15: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
    best = []
    for s0 in nb:            # round it goes, corner after corner
        if any(s0 in b for b in best): continue
        way = [s0]
        while True:
            q = [k for k in nb[way[-1]] if k not in way[-2:] and (k not in way or k == s0 and len(way) > 2)]
            if not q or q[0] == s0: break
            way.append(q[0])
        best.append(way)
    way = np.array(max(best, key=len)); ax = np.array([0, h[1] + .014, 0]); R = P[way]; a = np.arctan2(R[:, 0], ax[1] - R[:, 1]); up = .067 + .029 * np.cos(a) if kind == 'shirt' else .043 + .030 * np.cos(a); n = len(way); C_, WC = np.zeros((n, 3)), np.zeros((n, len(BONES))); d = np.c_[np.sin(a), -np.cos(a), 0 * a]
    for i in range(n):
        for k in range(12):      # some necks end higher than others: up, until it is there, and a little further
            o = ax + [0, 0, h[2] - up[i] + .005 * k]; q = neck.ray_cast(Vector(o), Vector(d[i]), .12)
            if q[0] is not None: break
        if k and q[0] is not None: o = o + [0, 0, .006]; q_ = neck.ray_cast(Vector(o), Vector(d[i]), .12); q = q_ if q_[0] is not None else q
        r = (np.array(q[0]) - o) @ d[i] if q[0] is not None else .056; C_[i] = o + d[i] * (r + (.0045 if kind == 'shirt' else .0016)); WC[i] = W(C_[i])
    for _ in range(2): k = C_ - ax * [1, 1, 0]; C_ = (np.roll(C_, 1, 0) + 2 * C_ + np.roll(C_, -1, 0)) / 4
    
    for i in np.nonzero((np.abs(R[:, 0]) < .02) & (R[:, 1] < ax[1] - .06))[0]: R[i, 1] = .4 * R[i, 1] + .6 * R[np.abs(R[:, 0]) < .036, 1].min()
    v = R - C_; v /= np.linalg.norm(v, axis=1, keepdims=True); nrm = np.zeros_like(P); tn = top.normals(); nrm[g] = tn; out = R + v * past - nrm[way] * .004; rows = [(out + (C_ - out) * t, Wg[way] * (1 - t) + WC * t, t * .78) for t in (0, .22, .48, .75, 1)]
    if kind == 'shirt':      # cloth goes straight across from edge to edge, it has no hollow in the middle
        f_ = R[R[:, 1] < ax[1] - .035]; q = f_[np.argsort(f_[:, 2])]; zz, yy = q[:, 2], np.minimum.accumulate(q[::-1, 1])[::-1]
        for k in (1, 2, 3): X_, W1, v_ = rows[k]; m_ = (X_[:, 1] < ax[1] - .02) & (X_[:, 2] < zz[-1]); s_ = ss(.45, 1., [0, .22, .48, .75][k]); X_[m_, 1] = np.minimum(X_[m_, 1], (np.interp(X_[m_, 2], zz, yy) - .001) * (1 - s_) + X_[m_, 1] * s_)
    if kind == 'shirt': lift = np.array([0, -.0025, .0115]); rows += [(C_ + d * .0022 + lift * .25, WC, .80), (C_ + d * .0022 + lift, WC, .96), (C_ - d * .007 + lift * 1.02, WC, 1.)]
    else: rows += [(C_ - d * .007 + [0, 0, .006], WC, 1.)]
    m = len(rows); X = np.concatenate([r[0] for r in rows]); W_ = np.concatenate([r[1] for r in rows]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R, R[:1]]), axis=0), axis=1))]; L /= L[-1]; F, U = [], []
    for j in range(m - 1):
        for i in range(n):
            i2 = (i + 1) % n; q = [(j * n + i, L[i], rows[j][2]), (j * n + i2, L[i + 1], rows[j][2]), ((j + 1) * n + i2, L[i + 1], rows[j + 1][2]), ((j + 1) * n + i, L[i], rows[j + 1][2])]
            for t in ((0, 1, 2), (0, 2, 3)): F.append([q[k][0] for k in t]); U.append([q[k][1:] for k in t])
    F, U = np.array(F), np.array(U, float); c = X[F].mean(1); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); mid = ax + [0, 0, 1] * np.array([h[2] - .2]); 
    if (fn * (c - (ax + np.c_[0 * c[:, 0], 0 * c[:, 0], c[:, 2] - .06]))).sum(1).mean() < 0: F, U = F[:, ::-1], U[:, ::-1]
    U = np.array(box[:2]) + U * np.array(box[2:]) if kind == 'shirt' else np.broadcast_to(skin, U.shape) + (U - .5) * .004; return Part(X, F.copy(), U.copy(), W_)
def calm(av, p):
    """a place on somebody's arm where skin is nothing but skin: not red, not in the shade. -> where on the sheet"""
    import cloth as C; im = C.gf(C.pic(av.name, 'body_color', 1024).astype(np.float32), (6, 6, 0)); u = p.UV.mean(1); c = im[np.clip(((1 - u[:, 1]) * 1024).astype(int), 0, 1023), np.clip((u[:, 0] * 1024).astype(int), 0, 1023)]; x = np.abs(p.X[p.T].mean(1)[:, 0]); k = (x > .30) & (x < .56); L = c.mean(1); return u[np.argmin(np.where(k, c[:, 0] - c[:, 1] + .6 * np.abs(L - np.percentile(L[k], 60)), 9))]
def room(parts, n=256):
    """an empty place on the sheet, as big as there is"""
    im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
    for p in parts:
        for t in p.UV * [n, -n] + [0, n]: d.polygon([tuple(q) for q in t], fill=1, outline=1)
    a = np.pad(np.cumsum(np.cumsum(np.asarray(im).astype(int), 0), 1), ((1, 0), (1, 0)))
    for w, h in ((.24, .085), (.20, .07), (.16, .06), (.13, .05), (.10, .04), (.08, .03)):
        W_, H_ = int(w * n) + 6, int(h * n) + 6; f = np.argwhere(a[H_:, W_:] - a[:-H_, W_:] - a[H_:, :-W_] + a[:-H_, :-W_] == 0)
        if len(f): y, x = f[0]; return (x + 3) / n, 1 - (y + H_ - 3) / n, w, h
def her_neck(who, h):
    """as it will sit on this body: the skin of the head, and what moves it"""
    import real; from tailor import BI, BONES; from mathutils import Vector; from mathutils.bvhtree import BVHTree; z = real.sized(who); X = z['X'] / KIDS[who]['k'] + h; T = z['T'][z['kind'] == 0]; i = np.unique(T); Wn = np.zeros((len(X), len(BONES))); [Wn.__setitem__((slice(None), BI[b]), z['W'][:, j]) for j, b in enumerate(('head', 'neck', 'chest'))]; Wn[:, BI['chest']] += z['W'][:, 3:].sum(1)
    return BVHTree.FromPolygons([Vector(q) for q in X], [list(map(int, t)) for t in T]), lambda p: Wn[i[((X[i] - p) ** 2).sum(1).argmin()]]
def bare_chest(av, ids):
    """the piece of a top that is not a top"""
    import cloth as C; im = C.pic(av.name, 'body_color', 1024); o = []
    for i in ids: f = av.isl == i; u = av.z['UV'][f].mean(1); c = im[np.clip(((1 - u[:, 1]) * 1024).astype(int), 0, 1023), np.clip((u[:, 0] * 1024).astype(int), 0, 1023)]; o += [i] if ((c[:, 0] - c[:, 2] > .13) & (c[:, 0] > .5) & (c[:, 1] > .46 * c[:, 0])).mean() > .5 else []
    return o
def dress(who):
    """-> skeleton, pieces, what is worn round the neck, as people.py wants it"""
    from tailor import Av, outside, tree, sm; import tailor; d = KIDS[who]; av = {}; A = lambda n: av.setdefault(n, Av(n)); take = lambda n, w: A(n).take([i for i in pick(A(n), w) if w != 'top' or 'shirt' not in d or i not in bare_chest(A(n), pick(A(n), w))]); ps = [take(n, w) for w, n, _ in d['wear']] + [take(d['hands'], 'hands')]; sk = A(d['wear'][0][1]).sk
    if 'big' in d: import era; era.big(ps[0], sk.J)
    if 'home' in d: ps[1] = pushed(ps[1], sk.J); ps[2] = socks(A(d['wear'][2][1]), ps[2], ps)
    if d['wear'][0][1] != d['wear'][1][1] or 'big' in d: tuck(ps[0], ps[1]); outside(ps[0], ps[1], .006, sm(1.10, 1.02, ps[0].X[:, 2]))      # the hem goes over trousers from somebody else
    if 'up' in d: ps[1] = higher(ps[1], d['up'])
    # as the artists made them, that is how they are painted
    d['names'] = [n for _, n, _ in d['wear']] + [d['hands']]; d['_'] = list(ps)
    if 'shirt' in d: nk, nw = her_neck(who, sk.J['head']); d['box'] = room(ps); d['_'].append(shirt(ps[0], nk, nw, sk.J['head'], box=d['box'], past=d.get('past', .007))); d['names'] += ['']
    if 'pj' in d: q = [A(M + '16').take(pick(A(M + '16'), 'top')), A(M + '10').take(pick(A(M + '10'), 'legs')), A(M + '16').take(pick(A(M + '16'), 'feet')), A(M + '16').take(pick(A(M + '16'), 'hands'))]; d['_pj'] = q; tuck(q[0], q[1]); outside(q[0], q[1], .006, sm(1.10, 1.02, q[0].X[:, 2]))
    # and as they are built
    sk, fit = built(who, sk); ps = [fit(p) for p in ps]; nk, nw = her_neck(who, sk.J['head'])
    if 'shirt' in d: ps.append(shirt(ps[0], nk, nw, sk.J['head'], box=d['box'], past=d.get('past', .007)))      # past: how far it goes on under the edge of what is worn over it
    body = ps[0]
    for p in ps[1:]: body = body + p
    if 'neck' in d: body = body + shirt(ps[0], nk, nw, sk.J['head'], 'skin', skin=calm(A(d['hands']), d['_'][3]))      # a wide neck shows her shoulders
    parts = {'body': (body, 'coat')}
    if 'pj' in d: q0 = d['_pj']; q = [fit(p) for p in q0]; p = q[0] + q[1] + q[2] + q[3] + shirt(q[0], nk, nw, sk.J['head'], 'skin', skin=calm(A(M + '16'), q0[3])); parts['pj'] = (p, 'tee')
    over = [q.copy() for q in [ps[0]] + ps[4:]]
    for q in over: q.X = q.X * d['k']      # as big as it will be when the neck goes into it
    return sk, parts, over
def built(who, sk):
    """-> somebody's own skeleton, and what makes a piece of clothing fit it. the feet stay on the ground"""
    import tailor; b = BUILD.get(who)
    if not b: return sk, lambda p: p
    n = tailor.slim(sk, **b['bones']); dz = sk.J['footL'][2] - n.J['footL'][2]
    for v in n.J.values(): v[2] += dz
    zb = n.J['hips'][2] + .125; by = b.get('belly', 0)
    def fit(p):
        q = tailor.refit(p, sk, n, {'*': 1} | b['wide'])
        if by: X = q.X; k = np.exp(-(X[:, 0] / .165) ** 2 - ((X[:, 2] - zb) / np.where(X[:, 2] > zb, .175, .150)) ** 2) * ss(.08, -.08, X[:, 1]); q.X = X - np.c_[0 * k, by * k, .10 * by * k]
        return q
    return n, fit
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
def bare(q):
    """of everything that has the colour of skin only the one piece that is skin: brown wool has flecks of it too"""
    from scipy.ndimage import label
    if not q.any(): return q
    l, k = label(gf(q.astype(np.float32), 2.) > .6); z = np.bincount(l.ravel()); z[0] = 0; return q & (gf((l == z.argmax()).astype(np.float32), 2.) > .05)
def paint(who, reach, pj=False):
    import cloth as C; n = 2048; d = KIDS[who]; hx = C.hx; parts = d['_pj'] if pj else d['_']; names = [M + '16', M + '10', M + '16', M + '16'] if pj else d['names']
    at, g, hit, src = C.sheet(parts, names, n, lambda g, q: np.c_[q.normals(), reach(q)]); plain = (g == 4) & ('shirt' in d) & (not pj); src[plain | ((g == 2) & ('home' in d))] = .6; L = C.lum(src); f, seam = C.folds(L); y, x = np.mgrid[0:n, 0:n] / n; w1, w2 = C.noise(n, 26, 1), C.noise(n, 7, 2); P, Nr, down, arm, rnd = at[..., :3], at[..., 3:6], at[..., 6], at[..., 7], at[..., 8]; c = src.copy(); sat = src.max(-1) - src.min(-1); flesh = (src[..., 0] - src[..., 2] > .13) & (src[..., 0] > .42) & (src[..., 0] > src[..., 1]) & (src[..., 1] > src[..., 2]) & (src[..., 1] > .46 * src[..., 0])
    cloth = lambda col, amp=1.1: hx(col) * (np.clip(f, .5, 1.5) ** amp * (1 + .035 * w1 + .02 * w2))[..., None]
    mute = lambda s, k: (lambda l: (l + (src - l) * s) * k)(L[..., None]); skin = np.zeros((n, n), bool); tidy = np.ones((n, n))
    def fill(m, i):         # a print goes, the cloth under it stays: as light as that piece mostly is, darker only where its big folds are
        nonlocal L; a = C.gf(C.nd_grow(m, 5).astype(np.float32), 4); own = (g == i) & ~C.nd_grow(m, 14); L = L * (1 - a) + np.median(L[own]) * a; f_, s_ = C.folds(np.where(hit, L, np.median(L[own]))); f[...] = f_; seam[...] = s_
    from types import SimpleNamespace as NS; import era
    class E_(NS): L = property(lambda s: L)
    e_ = E_(n=n, src=src, P=P, Nr=Nr, down=down, arm=arm, rnd=rnd, x=x, y=y, w1=w1, w2=w2, f=f, g=g, hx=hx, cloth=cloth, fill=fill, ramp=C.ramp, tone=LOOK[who]['skin']); e_.jeans = lambda kd: jeans(C, L, e_.m, kd)
    if pj:
        t, pat = d['pj']; fill((x > .40) & (x < .60) & (y > .50) & (y < .76) & (g == 0), 0); c[g == 0] = cloth(t)[g == 0]; pp = {'duck': ('#8c3f35', '#d9c27a'), 'bear': ('#4f6472', '#d6c5a2'), 'stripe': ('#c9c2b0', '#54677c'), 'green': ('#46584a', '#b9ad8a'), 'blue': ('#4c5f7a', '#c0bba8')}[pat]; a, b = np.arctan2(P[..., 0] - np.sign(P[..., 0]) * .095, -P[..., 1]) * .080, P[..., 2]; base = cloth(pp[0], .9)
        if pat in ('duck', 'bear'): im = picture(pat); s = .15; u = ((a / s) % 1 * 255).astype(int); v = ((1 - (b / s) % 1) * 255).astype(int); k = im[np.clip(v, 0, 255), np.clip(u, 0, 255)][..., None]; lg = base * (1 - k) + hx(pp[1]) * np.clip(f, .6, 1.3)[..., None] * k
        elif pat == 'stripe': q = (a / .052) % 1; k = (ss(.30, .36, q) * ss(.70, .64, q))[..., None]; lg = base * (1 - k) + hx(pp[1]) * np.clip(f, .6, 1.3)[..., None] * k
        else: lg = C.plaid(a, b, .085, pp[0], pp[1], ('#2c2f33', '#d8cdb4')) * np.clip(f, .6, 1.35)[..., None]
        c[g == 1] = lg[g == 1]; so = hx('#d9d3c4') * np.clip(.72 + .5 * C.gf(L, 3), .55, 1.1)[..., None]; c[g == 2] = so[g == 2]; skin = g == 3
    else:
        for i, (w, nm, how) in enumerate(d['wear']):
            m = g == i; k, a = (how, ()) if isinstance(how, str) else (how[0], how[1:]); own = m & flesh & (k in ('dye', 'guard', 'hood', 'shorts') or w == 'legs' and 'socks' in d) if w != 'feet' else m & flesh & (nm[0] == 'F'); own = own if not (w == 'legs' and 'socks' in d) else own & (src[..., 1] < .79 * src[..., 0]); und = m & flesh & (arm < .3) & (P[..., 1] < .02) & (P[..., 2] > 1.2) if 'under' in d and w == 'top' else np.zeros_like(m); und = bare(und); skin |= own & ~und
            if k in era.KINDS: e_.m, e_.i = m, i; o = era.KINDS[k](e_, *a)
            elif k == 'keep': o = mute(*a)
            elif k == 'dye': o = cloth(a[0])
            elif k == 'jeans': o = jeans(C, L, m, a[0])
            elif k == 'letter':    # the jacket of the team: red wool, sleeves of cream leather, his letter in front and his name behind
                sl = m & ((x < .32) | (x > .68)) & (y > .42) & (y < .86); z0 = P[..., 2][m & ~sl].min(); gr = C.gf((m & (sat < .20)).astype(np.float32), 1.)[..., None]; fill(((((x > .13) & (x < .175)) | ((x > .825) & (x < .87))) & sl) | (m & ~sl & (y > .435) & (y < .482)), i); wool = hx('#7a2826') * (np.clip(f, .5, 1.6) ** 1.1 * (1 + .05 * w2 + .03 * w1))[..., None]; lea = hx('#cbbd9b') * (np.clip(f, .45, 1.5) ** 1.5 * (1 + .02 * w1))[..., None]
                zip_ = m & ~sl & (y > .50) & (y < .83) & ((np.abs(x - .497) < .011) | (np.abs(x - .411) < .012) | (np.abs(x - .601) < .012)); gr = gr * zip_[..., None]; o = wool * (1 - sl[..., None]) + lea * sl[..., None]; o = o * (1 - gr) + hx('#d8cdb6') * np.clip(L * 1.25, .1, 1.05)[..., None] * gr
                def knit(q, v, hi):      # ribbed wool with two bands, where a jacket ends
                    nonlocal o; b_ = np.maximum(ss(.20, .24, v) * ss(.40, .36, v), ss(.60, .64, v) * ss(.80, .76, v))[..., None]; kn = (hx('#7a2826') * (1 - b_) + hx('#d8cdb6') * b_) * (np.clip(f, .7, 1.25) * (.90 + .10 * np.sin(hi)))[..., None]; o = np.where(q[..., None], kn, o)
                knit(sl & (y > .782), (y - .782) / .058, x * n * 1.1); wb = m & ~sl & (P[..., 2] < z0 + .062) & (((y > .5) & (y < .83)) | (y < .12)); knit(wb, (P[..., 2] - z0) / .062, x * n * 1.1)
                def sewn(pic_, px, py, where, c0, c1):      # thick letters with an edge, sewn on
                    h_, w_ = pic_.shape; q = m & where & (px > 1) & (px < w_ - 2) & (py > 1) & (py < h_ - 2); v = pic_[py[q].astype(int), px[q].astype(int)]; e_, i_ = ss(.15, .35, v)[:, None], ss(.60, .80, v)[:, None]; fl_ = (np.clip(f[q], .75, 1.25) * (1 + .07 * w2[q]))[:, None]; o[q] = o[q] * (1 - e_) + (hx(c1) * (1 - i_) + hx(c0) * i_) * fl_ * e_
                FN = [p_ for p_ in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p_)][0]
                def word(w_, h_, items):
                    a_, b_ = Image.new('L', (w_, h_)), Image.new('L', (w_, h_)); da, db = ImageDraw.Draw(a_), ImageDraw.Draw(b_)
                    for tx, cx, cy, sz, ed in items: ft = ImageFont.truetype(FN, sz); da.text((cx, cy), tx, font=ft, fill=128, anchor='mm', stroke_width=ed, stroke_fill=128); db.text((cx, cy), tx, font=ft, fill=255, anchor='mm', stroke_width=ed // 4, stroke_fill=255)
                    return np.maximum(np.asarray(a_), np.asarray(b_)).astype(np.float32) / 255
                up = lambda zc, hh, h_: (zc + hh - P[..., 2]) / (2 * hh) * h_; sewn(word(300, 300, [('M', 150, 150, 210, 20)]), (P[..., 0] - .088 + .062) / .124 * 300, up(1.335, .062, 300), (P[..., 1] < 0) & ~sl, '#d8cdb6', '#2c2a2e')
                sewn(word(1000, 800, [(c_, 500 + (i_ - 2.5) * 122, 196 - 38 * (1 - ((i_ - 2.5) / 2.5) ** 2), 126, 13) for i_, c_ in enumerate('MADDOX')] + [('1', 500, 500, 380, 26)]), (.155 - P[..., 0]) / .31 * 1000, up(1.270, .124, 800), (P[..., 1] > .03) & ~sl & (Nr[..., 1] > .2), '#d8cdb6', '#2c2a2e')
            elif k == 'camp':      # what every camper gets on the first day
                fill((x > .40) & (x < .60) & (y > .50) & (y < .76) & m, i); o = cloth('#cbc2aa'); im = Image.new('L', (1024, 760)); q = ImageDraw.Draw(im); FN = [p_ for p_ in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p_)]; ft = ImageFont.truetype(FN[0] if FN else HERE + '/../reenie-beanie.ttf', 150); q.text((512, 120), 'CAMP', font=ft, fill=255, anchor='mm'); q.text((512, 640), 'LOON LAKE', font=ft, fill=255, anchor='mm')
                for X0, H_ in ((330, 250), (512, 340), (694, 250)): [q.polygon([(X0, 540 - H_ + j * H_ * .22), (X0 - 46 - j * 22, 540 - H_ + (j + 1.6) * H_ * .25), (X0 + 46 + j * 22, 540 - H_ + (j + 1.6) * H_ * .25)], fill=255) for j in range(3)]
                pr = np.asarray(im).astype(np.float32) / 255; zt, zb, hw = 1.40, 1.19, .135; px, py = (P[..., 0] + hw) / (2 * hw) * 1024, (zt - P[..., 2]) / (zt - zb) * 760; q = m & (P[..., 1] < 0) & (Nr[..., 1] < -.25) & (arm < .3) & (px > 1) & (px < 1022) & (py > 1) & (py < 758); kk = pr[py[q].astype(int), px[q].astype(int)][:, None] * .88; o[q] = o[q] * (1 - kk) + hx('#3f5a45') * np.clip(f[q], .7, 1.3)[:, None] * kk; ed = m & (arm > .5) & (down > .165); o[ed] = (hx('#3f5a45') * np.clip(f, .6, 1.3)[..., None])[ed]
            elif k == 'polo': fill(m & (arm < .3) & (P[..., 2] < parts[i].X[:, 2].min() + .030), i); li = C.gf((L < .42).astype(np.float32), 1.)[..., None]; o = hx('#d3cab4') * np.clip(L * 1.22, .45, 1.06)[..., None] * (1 - li) + hx('#3f5a45') * np.clip(.75 + .8 * L, .6, 1.25)[..., None] * li
            elif k == 'fitz': bl = C.gf(((src[..., 2] > src[..., 0] + .10) | (src[..., 0] > src[..., 1] + .18)).astype(np.float32), 2.)[..., None]; li = C.gf((L > .42).astype(np.float32), 2.)[..., None] * (1 - bl); o = cloth('#5b5a45') * (1 - bl) * (1 - li) + hx('#b28a4a') * np.clip(f, .6, 1.3)[..., None] * bl + hx('#b3a98f') * np.clip(.3 + L, .5, 1.1)[..., None] * li
            elif k == 'sweater':     # cream, knitted, with bands across it: you would know it anywhere
                bl = C.gf(((np.abs(x - .5008) < .066 * np.sqrt(np.clip(1 - np.where(y < .43, (.43 - y) / .062, ((y - .43) / .122) ** .8) ** 2, 0, 1))) | (y > .745)).astype(np.float32), 1.5)[..., None]; kn = hx('#e0d5bd') * (np.clip(L / np.median(L[m]), .6, 1.15) ** 1.3 * np.clip(f, .7, 1.25))[..., None]; z = np.where(arm > .5, 1.37 - down, P[..., 2]); bd = [(1.262, 1.285, '#8c3a35'), (1.222, 1.254, '#3f5c5f'), (1.191, 1.214, '#8c3a35')]
                for a0, b0, co in bd: q = (ss(a0 - .0015, a0 + .0015, z) * ss(b0 + .0015, b0 - .0015, z))[..., None]; kn = kn * (1 - q) + hx(co) * (np.clip(L / np.median(L[m]), .6, 1.15) ** 1.5)[..., None] * q
                o = kn * (1 - bl) + hx('#839dbd') * np.clip(.35 + L * .8, .5, 1.1)[..., None] * bl
            elif k in ('guard', 'hood'):
                gr = C.gf(((src[..., 1] > src[..., 0] + .07) & (src[..., 1] > src[..., 2] + .05)).astype(np.float32), 1.2)[..., None]; lo = (x > .50) & (x < .62) & (y > .55) & (y < .655); fill(lo & C.nd_grow(sat > .045, 9) & m, i); zi = C.gf((L > .40).astype(np.float32), .8)[..., None] * (1 - gr) * ~lo[..., None]; co = '#96352c' if k == 'guard' else '#8f93ad'; e_.m, e_.i = m, i; o = cloth(co, 1.25) * (1 - gr) * (1 - zi) + hx('#ddd3bd') * np.clip(.6 + .6 * L, .5, 1.1)[..., None] * gr + hx('#b9b4a8') * L[..., None] * 1.3 * zi
                if k == 'guard':      # LIFE | GUARD, and once more right across her back, with the cross
                    ft = era.BLOCK(); era.ink(e_, o, era.letters(560, 200, [('LIFE', 280, 100, 150, 8, 0, .84)], ft), -.088, 1.200, .066, .0236, -1, '#e6dcc6', .95, .2); era.ink(e_, o, era.letters(560, 200, [('GUARD', 280, 100, 150, 2, 0, .74)], ft), .088, 1.200, .066, .0236, -1, '#e6dcc6', .95, .2)
                    bk = era.letters(1000, 760, [('LIFEGUARD', 500, 250, 190, 4, 50, .90)], ft); bk[400:700, 455:545] = 1; bk[505:595, 350:650] = 1; era.ink(e_, o, bk, 0, 1.240, .128, .097, 1, '#e6dcc6', .95, .2)
            elif k == 'goth': wo = ss(.02, .05, C.gf(src[..., 0] - src[..., 2], 3))[..., None]; o = hx('#232227') * (np.clip(f, .5, 1.6) ** 1.25 * (1 + .05 * w2 + .03 * w1))[..., None] * wo + mute(.5, 1.02) * (1 - wo)
            elif k == 'shorts': lt = C.gf(((P[..., 2] < .575) & ~flesh).astype(np.float32), 2.)[..., None]; o = jeans(C, L, m, 2) * (1 - lt) + hx('#d8cfba') * np.clip(.55 + .6 * L, .5, 1.1)[..., None] * lt
            c[m] = o[m]
            if und.any(): u_ = C.gf(C.nd_grow(und, 3).astype(np.float32), 1.2)[..., None] * m[..., None]; c = c * (1 - u_) + hx(d['under']) * (np.clip(C.gf(f, 6), .8, 1.1) * (1 + .03 * w1 + .02 * w2))[..., None] * u_
        skin |= g == len(d['wear'])
        if plain.any():      # the plain shirt under it: in the shade of the edge it comes out of, ribbed round the neck
            X0, Y0, W0, H0 = d['box']; v = (1 - y - Y0) / H0; u = (x - X0) / W0; rb = ss(.77, .80, v); o = hx(d['shirt']) * ((1 - .42 * ss(.16, .0, v)) * (1 + .035 * w1 + .025 * w2) * (1 - .10 * rb * (.5 + .5 * np.sin(u * 2 * np.pi * 74))) * (1 - .28 * np.exp(-((v - .785) / .016) ** 2)))[..., None]; k_ = (ss(.42, .34, v) * .96 if 'home' in d else 0 * v)[..., None]; o = o * (1 - k_) + hx('#6f5a38') * k_; c[plain] = o[plain]
    # skin is the same skin as the face
    w_ = skin & np.isin(g, [i for i, k in enumerate(names) if k == M + '16']) & (x > .74) & (y > .785) & (y < .855)      # nobody wears a watch in bed
    if w_.any(): a = C.gf(w_.astype(np.float32), 5); L = L * (1 - a) + np.median(L[skin & ~w_ & (x > .70) & (y > .70)]) * a; src = src * (1 - a[..., None]) + np.median(src[skin & ~w_ & (x > .70) & (y > .70)], 0) * a[..., None]
    r = C.gf(L, 2.5) / np.maximum(C.gf(L, 26), .05); fine = C.gf(L, .8) / np.maximum(C.gf(L, 4), .05); red = C.gf(src[..., 0] - src[..., 1], 5); q = red[skin] if skin.any() else red.ravel(); red = np.clip((red - np.percentile(q, 30)) / max(np.percentile(q, 97) - np.percentile(q, 30), 1e-3), 0, 1); tn, wm = hx(LOOK[who]['skin']), hx(LOOK[who]['cheek']); b = tn * .97 * (np.clip(r, .6, 1.25) ** .9 * np.clip(fine, .75, 1.15) ** .8)[..., None]; k = (red * .30)[..., None]; b = b * (1 - k) + wm * k * np.clip(r, .6, 1.2)[..., None]; s = C.gf(skin.astype(np.float32), 1.)[..., None]; c = c * (1 - s) + b * s
    if 'socks' in d and not pj:      # pulled all the way up
        z = P[..., 2]; top = .40 if who == 'howard' else .215; m = (g == 1) & (z < top + .002) & (np.abs(P[..., 0]) < .25); k = C.gf(m.astype(np.float32), .8)[..., None]; rib = .94 + .06 * np.sin(rnd * 2 * np.pi / .0065); so = hx(d.get('sock', '#dcd4c2')) * (np.clip(r, .8, 1.15) * rib)[..., None]
        for a0, b0 in ((top - .050, top - .034), (top - .026, top - .010)): q = (ss(a0 - .001, a0 + .001, z) * ss(b0 + .001, b0 - .001, z))[..., None]; so = so * (1 - q) + hx(d['socks'] if who == 'howard' else '#96352c') * q
        c = c * (1 - k) + so * k
    if 'net' in d: c = era.net(c, e_, (g == len(d['wear'])).astype(np.float32))
    c = C.brushed(C.bleed(c, hit).astype(np.float32), 3, 1.8) * np.where(skin, 1, 1 + (np.clip(seam, .55, 1.35) - 1) * (.30 if 'home' in d else 1) ** (g == 1))[..., None]; nm = 'tee' if pj else 'coat'; big = 1024 if who in ('troy', 'mitch', 'paige', 'kim', 'howard', 'luke', 'wren', 'dad') and not pj else 768; C.save(C.bleed(c, hit), f'{who}_{nm}', 86, big); rl = C.relief(g, names); rl[C.nd_grow(plain, 6) & ((g == 4) | (g < 0))] = (.5, .5, 1); rl[(g == 2) & ('home' in d)] = (.5, .5, 1); rl = np.where(((g == 1) & ('home' in d))[..., None], C.gf(rl, (9, 9, 0)) * .7 + np.array([.5, .5, 1]) * .3, rl).astype(np.float32); C.bumps(rl, f'{who}_{nm}_n', 512, 1.4, 1.)
# ---- heads
def hairline(who, h, n):
    """hair and skin tell themselves apart: by colour and by how restless they are. what is in the middle of a face is never hair, nor is a neck"""
    if who in EDGE: import brush; drawn = (brush.scalp(who, h) * (np.mgrid[0:n, 0:n][0] / n < .56)).astype(np.float32)
    if who in EDGE and who not in HANGS: return drawn
    y, x = np.mgrid[0:n, 0:n] / n; h = h.astype(np.float32); L = h @ [.3, .59, .11]; q = np.dstack([gf(np.log(h[..., c] + .03), n / 700) for c in range(3)]); sd = np.sqrt(np.maximum(gf(L * L, n / 250) - gf(L, n / 250) ** 2, 0)) / (gf(L, n / 250) + .05); q = np.dstack([q, sd * 3]); sk = ((np.abs(x - .5) < .13) & (np.abs(x - .5) > .035) & (y > .32) & (y < .39)) | ((np.abs(x - .5) < .07) & (y > .18) & (y < .22)); hr = (y > .05) & (y < .13) & (np.abs(x - .5) > .18) & (np.abs(x - .5) < .42)
    if who == 'wren': sk &= y > .3
    a, b = q[sk], q[hr]; m0, m1 = a.mean(0), b.mean(0); S = np.cov(a.T) + np.cov(b.T) + np.eye(4) * 2e-3; w = np.linalg.solve(S, m1 - m0); s = (q - (m0 + m1) / 2) @ w / np.sqrt(w @ S @ w); face = (np.hypot((x - .5) / .150, (y - .315) / .150) < 1) & ((y > .262 + .30 * np.maximum(x - .44, 0)) | (who != 'wren')); s = np.where(face, -3, s) - 4 * ss(.46, .52, y) * (np.abs(x - .5) < .30) - 4 * ss(.50, .56, y) + BIAS.get(who, 0)
    m = gf(s, n / 340) > 0
    for _ in range(2): lb, k = label(m); sz = np.bincount(lb.ravel()); sz[0] = 0; m = ~(sz[lb] > .004 * n * n)
    m = (m & (y < .56)).astype(np.float32); return np.maximum(drawn, m * ((np.abs(x - .5) > HANGS[who][0]) | (y > HANGS[who][1]))) if who in HANGS else m
def face(who):
    import brush, rocket; d = rocket.AV + '/' + rocket.CAST[who] + '/Textures/'; g = lambda k: [d + f for f in os.listdir(d) if f.endswith(k + '.tga')]; h = np.asarray(Image.open(g('head_color')[0]).convert('RGB')) / 255.; n = h.shape[0]; y, x = np.mgrid[0:n, 0:n] / n; look = LOOK[who]; L0 = brush.lum(h); z = np.load(f'{HERE}/src/{who}_head.npz')
    def mask(ks, grow=0): im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im); [dr.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t, k in zip(z['UV'], z['kind']) if k in ks]; return np.asarray(im) > 0
    piece = mask((4,)) & ~mask((0,)); hr = hairline(who, h, n); hr = np.clip(gf(hr, 1.4), 0, 1); a = np.maximum(gf(piece.astype(np.float32), 1.), hr); ck = L0[(np.hypot((x - .5) / .13, (y - .35) / .05) < 1)].mean()
    if who in FADE: import cloth as C; q = z['kind'] == 0; at, gi = C.spread([type('P', (), dict(X=z['X'].astype(float), T=z['T'][q], UV=z['UV'][q].astype(float)))], n); f0, f1 = FADE[who]; fine = gf(np.random.default_rng(4).random((n, n)), 1.1); fine = (fine - fine.mean()) / fine.std(); hg = np.where(gi >= 0, at[..., 2], 9); a = a * np.clip(ss(f0, f1, hg) * (1 + .16 * fine * ss(f1 + .01, f0, hg)), 0, 1)
    grey = None
    if who == 'dad': import era; a, grey, tash, top = era.fortyfour(z, a, n)
    lit = np.clip(h * (.56 / ck), 0, 1); b, m = brush.skin(lit, look, a if grey is None else np.maximum(a, gf(((L0 < ck * .74) & (np.abs(x - .5) > .125) & (y < .305)).astype(np.float32), 9.) > .12))
    if 'beard' in look: l = gf(L0, 2.); k = ss(.22, .10, l / ck * .25) * ss(.335, .37, y) * (y < .60) * (np.abs(x - .5) < .28) * (m['lip'] < .2) * (.30 + .70 * ss(.125, .085, np.abs(x - .5))) * ss(.19, .15, np.abs(x - .5)) * ss(.535, .49, y); br = brush.ramp(np.clip(gf(L0, 1.2) / ck * .6, 0, 1), RIBBON[who]); b = b * (1 - (k * .88)[..., None]) + br * (k * .88)[..., None]
    L = L0
    if who in CURLS: l = gf(L, 1.1); lo, hi = np.percentile(l[a > .6], (2, 98.5)); t = brush.dabs(brush.ramp(np.clip((l - lo) / (hi - lo), 0, 1) ** .9 * .9 + .05, RIBBON[who]), 4, 9.)
    elif who in CROP: rn = np.random.default_rng(6); N_ = lambda r: (lambda g: (g - g.mean()) / g.std())(gf(rn.normal(size=(n, n)), r * n / 1024)); t = brush.ramp(np.clip(.30 + .09 * N_(1.3) + .06 * N_(5), 0, 1), RIBBON[who])      # cut so short that only its grain is left
    else: t = brush.hair(L, a > .6, RIBBON[who], fine=brush.FINE.get(who, 0))
    if grey is not None: k = top[0][..., None]; t = t * (1 - k) + brush.ramp(top[1], RIBBON[who]) * k; t = t * (1 - grey[..., None]) + brush.ramp(np.clip(top[1] * .9 + .08, 0, 1), era.GREY) * grey[..., None]; k = tash[0][..., None]; b = b * (1 - k) + brush.ramp(tash[1], RIBBON[who]) * k
    low = (np.abs(x - .5) < .36) | (y < .62); sk = mask((0,)) & (((y < .78) & low) | (a > .01)); o = np.where(sk[..., None], b, h); o = o * (1 - a[..., None]) + t * a[..., None]
    from scipy.ndimage import distance_transform_edt as edt, binary_erosion, binary_dilation; ot = mask((0, 1, 2)); hm = mask((4,)) & ~ot
    if hm.any(): e = binary_erosion(hm, iterations=2); d_e, i_e = edt(~e, return_indices=True); go = (d_e > 0) & (d_e < 30) & ~binary_dilation(ot, iterations=3); o = np.where(go[..., None], o[i_e[0], i_e[1]], o)
    if 'under' in KIDS[who]:
        import cloth as C; q = z['kind'] == 0; p = type('P', (), dict(X=z['X'].astype(float), T=z['T'][q], UV=z['UV'][q].astype(float))); at, gi = C.spread([p], n); an = np.arctan2(at[..., 0], .018 - at[..., 1]); e = at[..., 2] - (-.067 - .029 * np.cos(an)); on = (gi >= 0) & (at[..., 2] < -.03) & (y > .5); k = (gf((on & (e < 0)).astype(np.float32), 1.2))[..., None]; rib = 1 - .16 * np.exp(-((e + .0125) / .0016) ** 2) - .10 * np.exp(-((e + .0005) / .0016) ** 2) + .05 * ((e > -.0125) & (e < 0)); cl = C.hx(KIDS[who]['under']) * (rib * (1 + .03 * C.noise(n, 26, 1)))[..., None]; o = o * (1 - k) + cl * k
    on = mask((0, 1, 2, 4)); o = brush.bleed(o, on)
    sv = lambda c, nm, s, q=88: (lambda im: (im.resize((s, s), Image.LANCZOS).save(rocket.TX + f'{who}_{nm}.webp', quality=q, method=6, exact=True), print(who, nm, s, os.path.getsize(rocket.TX + f'{who}_{nm}.webp') // 1000, 'KB')))(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))); sv(o, 'face', 1024); im = Image.open(g('head_normal')[0]).convert('RGB').resize((512, 512), Image.LANCZOS)
    if look.get('young'): c = np.asarray(Image.open(glob.glob(rocket.AV + f"/Children/{look['young']}/Textures/*head_normal.tga")[0]).convert('RGB').resize((512, 512), Image.LANCZOS)).astype(float); k = np.asarray(Image.fromarray(((1 - a) * mask((0,)) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)) / 255.; im = Image.fromarray(brush.relief(np.asarray(im).astype(float), c, k).astype(np.uint8))
    im = Image.fromarray(brush.bleed(np.asarray(im), np.asarray(Image.fromarray(on).resize((512, 512), Image.NEAREST)))); im.save(rocket.TX + f'{who}_face_n.webp', quality=88, method=6); loose(who)
def loose(who):
    """the sheet of loose hair: the artists' locks repainted, and below them those drawn for this head (hair.py)"""
    import brush, rocket, era, hair; d = rocket.AV + '/' + rocket.CAST[who] + '/Textures/'; f = [d + f for f in os.listdir(d) if f.endswith('opacity_color.tga')]; z = np.load(f'{HERE}/src/{who}_head.npz'); own = (z['kind'] == 5).any() and who not in era.BALD; lk = era.LOCK.get(who); n = 1024; op = None
    if f and own:
        im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im); [dr.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255, outline=255) for t, k in zip(z['UV'], z['kind']) if k == 3]; op = brush.strands(who, np.asarray(Image.open(f[0]).convert('RGBA').resize((n, n), Image.LANCZOS)) / 255., np.asarray(im) > 0)
    if lk: op = hair.under(op, RIBBON[who], *lk) if op is not None else hair.strip(RIBBON[who], lk[0], n, n // 2, lk[2], *lk[3:])
    if op is None: return
    s = n if lk or KIDS[who]['head'][0] == 'F' or who in ('mitch', 'luke') else 512; im = Image.fromarray((np.clip(op, 0, 1) * 255).astype(np.uint8)); im = im.resize((s, s * im.size[1] // n), Image.LANCZOS) if s != n else im; im.save(rocket.TX + f'{who}_strand.webp', **hair.SAVE); print(who, 'strand', im.size, os.path.getsize(rocket.TX + f'{who}_strand.webp') // 1000, 'KB')
register()
if __name__ == '__main__':
    import rocket; rocket.AV = os.environ.get('AV', '/tmp/rocketbox/Assets/Avatars'); act, who = sys.argv[1], sys.argv[2:] or list(KIDS)
    for w in who:
        if act != 'heads': (loose if act == 'loose' else face)(w); continue
        rocket.head(w, rocket.CAST[w]); f_ = HERE + f'/src/{w}_head.npz'; z = dict(np.load(f_)); d_ = glob.glob(rocket.AV + '/' + rocket.CAST[w] + '/Textures/*head_color.tga')[0]; im = np.asarray(Image.open(d_).convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255.; hr = gf(hairline(w, im, 1024), 2.); hv = np.zeros(len(z['X'])); cn = np.zeros(len(hv)); k0 = z['kind'] == 0; uv_ = z['UV'][k0].reshape(-1, 2); i_ = z['T'][k0].ravel(); np.add.at(hv, i_, hr[np.clip(((1 - uv_[:, 1]) * 1024).astype(int), 0, 1023), np.clip((uv_[:, 0] * 1024).astype(int), 0, 1023)]); np.add.at(cn, i_, 1); hv = hv / np.maximum(cn, 1); hv[np.unique(z['T'][z['kind'] >= 4])] = 1; np.savez_compressed(f_, **z, hv=hv.astype('f4')); print(w, 'hair on', int((hv > .5).sum()), 'of', len(hv), 'corners')
