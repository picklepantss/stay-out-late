"""a try: whole recordings on our people, one automatic step for all of them. nothing is put anywhere by hand"""
from cut import *
FLOOR = boxes([], [(np.array([0, 1., 0]), 0, lambda p: p[:, 1] > -1)])
ARMS = [(n + S, o, r) for S in 'LR' for n, o, r in (('farm', (0, 0, 0), .045), ('farm', (0, -.12, 0), .04), ('hand', (0, -.05, 0), .018), ('hand', (0, -.11, 0), .014))]
LEGS = [(n + S, o, r) for S in 'LR' for n, o, r in (('thigh', (0, -.2, 0), .072), ('shin', (0, 0, .01), .06), ('shin', (0, -.1, -.01), .05), ('shin', (0, -.3, -.01), .045), ('foot', (0, -.068, -.03), .03), ('toe', (0, .015, .045), .015))]
BODY_ = [('head', (0, .09, 0), .112), ('chest', (.06, .09, -.06), .115), ('chest', (-.06, .09, -.06), .115), ('spine', (0, .03, -.02), .115), ('hips', (.07, 0, -.03), .088), ('hips', (-.07, 0, -.03), .088)]
def straight_on(rec, a, b, who, fist=.6):
    T = b - a; r = Reel(who, T); r.lay(rec, [(a, 0), (b, T)], (a, 0, 0, 0)); F = r.fit(); F.keep(ARMS + LEGS + BODY_, FLOOR); steps(r, F, 0, T, lambda x, z: 0.); r.grip((0, fist, fist)); return r.solve(10)
L = dict(tess_creep=('77_34', 1.0, 6.6), josie_torch=('77_25', 1.4, 5.5), zach_crawl=('133_01', 2.6, 6.6), zach_duck=('77_09', 1.2, 4.6), zach_chicken=('18_15', .2, 6.4), zach_flex=('79_94', 1.6, 7.0), tess_bow=('111_02', .4, 3.45), josie_laugh=('79_70', .6, 5.8), zach_slip=('90_17', 1.5, 4.6))
for n_, v_ in L.items(): globals()[n_] = (lambda n_, v_: lambda: straight_on(*v_, n_.split('_')[0]))(n_, v_)
