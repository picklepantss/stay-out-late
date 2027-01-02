"""The street corner: a sage-green clapboard house with a wraparound porch, a shop with a striped awning, a wet road between them.
Everything is built against a wall: x runs to the left of somebody facing it, y comes out towards them, z is up."""
from kit import *
A = np.array; h_ = hexc
SAGE, WHITE_, SLATE, IRON = h_('#8ea08c'), h_('#eef0e8'), h_('#565a58'), h_('#23262a'); CONC = h_('#a9aaa4'); BRK = h_('#84655a'); WARM = A([1, .70, .40]); GLASS_D = h_('#1c2424'); DECK = h_('#7f8784')
OPEN = 'open'                      # a door of glass with a room behind it that is really there
class Face:
    """one side of a building. phi=0 looks north, -90 east, 180 south, 90 west"""
    def __init__(s, K, grp, o, phi, base=0.): s.K, s.g, s.o, s.R = K, grp, A([o[0], o[1], base], float), rotm(0, 0, math.radians(phi)); s.holes = []
    def p(s, x, y, z): return s.o + s.R @ A([x, y, z], float)
    def box(s, c, size, mat, col, rot=None, **k): s.K.box(k.pop('grp', s.g), s.p(*c), size, mat, col, s.R if rot is None else s.R @ rot, **k)
    def quad(s, P, mat, col, sc=1., n=(1, 1), grp=None): s.K.quad(grp or s.g, [s.p(*q) for q in P], mat, col, sc, n)
    def tube(s, P, R, mat, col, seg=8, grp=None, **k): s.K.tube(grp or s.g, [s.p(*q) for q in P], R, mat, col, seg, **k)
    def glow(s, x0, x1, y, z0, z1, fn, n=(8, 6)): s.K.add('glow', sheet(lambda u, v: s.p(x1 + (x0 - x1) * u, y, z0 + (z1 - z0) * v), *n, fn), 'glow', False)
    def wall(s, w, z0, z1, mat, col, sc=.95, y=0.): s.K.wall(s.g, s.p(w / 2, y, 0) * [1, 1, 0], s.R @ A([-1., 0, 0]), w, z0 + s.o[2], z1 + s.o[2], [(w / 2 - b, w / 2 - a, c + s.o[2], d + s.o[2]) for a, b, c, d in s.holes], mat, col, sc)
    def window(s, cx, z0, w, h, lit=None, trim=WHITE_, mull=1, head=True, drape=h_('#d8c8a4')):
        """a sash window: a proper hole, a sill that throws a shadow, and somebody home or not"""
        x0, x1, z1, t = cx - w / 2, cx + w / 2, z0 + h, .11; s.holes.append((x0, x1, z0, z1)); B = lambda c, sz, k=1.: s.box(c, sz, 'plaster', trim * k)
        for x in (x0 - t / 2, x1 + t / 2): B((x, .02, z0 + h / 2), (t, .07, h + .02))
        B((cx, .02, z1 + t / 2), (w + 2 * t, .07, t)); B((cx, .05, z0 - .035), (w + .34, .16, .06))
        if head: B((cx, .05, z1 + t + .03), (w + .36, .14, .06))
        for x in (x0 + .025, x1 - .025): B((x, -.07, z0 + h / 2), (.05, .10, h), .92)
        for z in (z0 + .03, z0 + h / 2, z1 - .03): B((cx, -.07, z), (w, .07, .06), .95)
        for i in range(1, mull + 1): B((x0 + w * i / (mull + 1), -.07, z0 + h / 2), (.028, .05, h), .95)
        if lit is None: s.quad([(x1, -.12, z0), (x0, -.12, z0), (x0, -.12, z1), (x1, -.12, z1)], 'plaster', GLASS_D)
        else:
            L = A(lit); s.glow(x0, x1, -.16, z0, z1, lambda u, v: L * (.50 + .62 * v) * (1 - .45 * float(np.clip(1.4 - min(u, 1 - u) * 7, 0, 1))) * (.90 + .10 * math.sin(u * 60) * (min(u, 1 - u) < .24)), (15, 8))
        s.quad([(x1, -.055, z0), (x0, -.055, z0), (x0, -.055, z1), (x1, -.055, z1)], 'glass', (1, 1, 1), grp='glass')
    def door(s, cx, z0, w, h, col, lit=None, trim=WHITE_, glazed=.55):
        x0, x1, z1 = cx - w / 2, cx + w / 2, z0 + h; s.holes.append((x0, x1, z0, z1)); B = lambda c, sz, k=1., cc=trim: s.box(c, sz, 'plaster', cc * k)
        for x in (x0 - .06, x1 + .06): B((x, .02, z0 + h / 2), (.12, .08, h))
        B((cx, .03, z1 + .07), (w + .30, .11, .14)); g0 = z0 + h * (1 - glazed); B((cx, -.06, (z0 + g0) / 2), (w, .05, g0 - z0), 1, col); B((cx, -.06, z1 - .06), (w, .05, .12), 1, col); [B((x, -.06, (g0 + z1) / 2), (.11, .05, z1 - g0), 1, col) for x in (x0 + .055, x1 - .055)]; B((cx, -.035, (z0 + g0) / 2), (w * .62, .02, (g0 - z0) * .66), .86, col); B((cx, -.055, (g0 + z1) / 2), (.03, .03, z1 - g0), 1, col)
        if lit is None: s.quad([(x1, -.10, g0), (x0, -.10, g0), (x0, -.10, z1), (x1, -.10, z1)], 'plaster', GLASS_D)
        elif lit is not OPEN: s.glow(x0 + .1, x1 - .1, -.13, g0, z1 - .1, lambda u, v: A(lit) * (.5 + .6 * v), (4, 6))      # (OPEN: one sees what is behind it)
        s.quad([(x1, -.045, g0), (x0, -.045, g0), (x0, -.045, z1), (x1, -.045, z1)], 'glass', (1, 1, 1), grp='glass'); s.K.add(s.g, ball(s.p(x0 + .09, .0, z0 + 1.0), .032, h_('#c9a24e')), 'metal')
    def column(s, x, y, z0, z1, r=.095, col=WHITE_):
        s.box((x, y, z0 + .10), (.27, .27, .20), 'plaster', col); s.box((x, y, z0 + .215), (.31, .31, .03), 'plaster', col); s.tube([(x, y, z0 + .22), (x, y, z0 + .9), (x, y, z1 - .22)], [r * 1.12, r * 1.08, r * .90], 'plaster', col, 14); s.box((x, y, z1 - .20), (.25, .25, .04), 'plaster', col); s.box((x, y, z1 - .09), (.29, .29, .18), 'plaster', col)
    def rail(s, x0, x1, y, z, h=.82, col=WHITE_, along='x', step=.125):
        L = abs(x1 - x0); m = (x0 + x1) / 2; P = (lambda t, dz: (t, y, z + dz)) if along == 'x' else (lambda t, dz: (y, t, z + dz)); S_ = (lambda a, b, c: (a, b, c)) if along == 'x' else (lambda a, b, c: (b, a, c))
        s.box(P(m, h), S_(L, .09, .05), 'plaster', col); s.box(P(m, h - .05), S_(L, .045, .05), 'plaster', col); s.box(P(m, .10), S_(L, .055, .06), 'plaster', col); n = max(1, round(L / step))
        for i in range(n): s.box(P(min(x0, x1) + (i + .5) * L / n, (h + .10) / 2), S_(.036, .036, h - .18), 'plaster', col, skip='z+z-')
    def brackets(s, x0, x1, y, z, step, k=1., col=WHITE_):
        """scrolls under the eaves, sawn out of a plank by somebody with patience"""
        n = max(1, round(abs(x1 - x0) / step))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; s.box((x, y + .13 * k, z - .045 * k), (.075, .30 * k, .09 * k), 'plaster', col); s.box((x, y + .05 * k, z - .20 * k), (.075, .11 * k, .26 * k), 'plaster', col); s.tube([(x - .037, y + .13 * k, z - .13 * k), (x + .037, y + .13 * k, z - .13 * k)], .058 * k, 'plaster', col, 10)
    def globe(s, x, y, z, e=26, r=.125, hang=.0, k=3.0):
        if hang: s.tube([(x, y, z + r), (x, y, z + r + hang)], .010, 'metal', IRON, 6)
        s.K.add(s.g, turned(s.p(x, y, z + r - .02), (0, 0, 1), [(0, .06), (.03, .055), (.05, .02), (.06, .0)], 12, [IRON] * 4), 'metal'); s.K.add('glow', ball(s.p(x, y, z), r, lambda q: A([1, .72, .42]) * k * (.78 + .22 * abs(float(q[2]))), 26, 18), 'glow'); s.K.lamp(s.p(x, y, z - r - .03), e, WARM, .13)
def shed(F, x0, x1, y1, zw, ze, roofc=SLATE, y0=0., ends=(1, 1), ceil=True):
    """a lean-to roof out from the wall, boarded underneath"""
    F.quad([(x1, y1, ze), (x0, y1, ze), (x0, y0, zw), (x1, y0, zw)], 'roof', roofc, .55, (8, 2)); F.box(((x0 + x1) / 2, y1 - .01, ze - .06), (x1 - x0 + .04, .05, .14), 'plaster', WHITE_); F.box(((x0 + x1) / 2, y1 + .05, ze - .02), (x1 - x0 + .08, .10, .08), 'metal', WHITE_ * .95)
    if ceil: F.quad([(x0, y1 - .03, ze - .12), (x1, y1 - .03, ze - .12), (x1, y0, ze - .12), (x0, y0, ze - .12)], 'panel', h_('#c9d6cf') , .8, (8, 2))
    for x, on in ((x0, ends[0]), (x1, ends[1])):
        if on: v = A([F.p(x, y0, ze - .12), F.p(x, y1, ze - .12), F.p(x, y1, ze), F.p(x, y0, zw)]); f = [0, 1, 2, 3] if x == x1 else [3, 2, 1, 0]; F.K.add(F.g, (v, A([f]), (v[:, [0, 2]] * .9)[None][:, f], np.tile(WHITE_ * .96, (4, 1))), 'plaster', False)

# ------------------------------------------------------------------ signs: one sheet of paint for all of them
SIGNS = dict(gifts=(0, 0, 512, 320), corner=(0, 320, 1024, 480), maple=(512, 0, 1024, 100), third=(512, 100, 1024, 200), hours=(512, 200, 700, 320), mail=(700, 200, 1024, 320), milk=(0, 480, 340, 760), soda=(340, 480, 680, 760), film=(680, 480, 1024, 760), paper=(0, 760, 340, 1024), ice=(340, 760, 1024, 1024))
def paint_signs():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (1024, 1024), '#d8d6cc'); d = ImageDraw.Draw(im); fd = '/usr/share/fonts/truetype/dejavu/'; ft = lambda n, s: ImageFont.truetype(fd + n + '.ttf', s); SB, S_, SC = 'DejaVuSerif-Bold', 'DejaVuSerif', 'DejaVuSans-Bold'
    def tx(k, x, y, s, f, sz, c): X0, Y0, X1, Y1 = SIGNS[k]; d.text((X0 + (X1 - X0) * x, Y0 + (Y1 - Y0) * y), s, font=ft(f, sz), fill=c, anchor='mm')
    def bg(k, c, line=None, m=10): b = SIGNS[k]; d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), fill=c); line and d.rectangle((b[0] + m, b[1] + m, b[2] - m, b[3] - m), outline=line, width=5)
    bg('gifts', '#ece9dc', '#3c5a4a'); tx('gifts', .5, .27, 'MARLOW', SB, 78, '#2f4a3e'); tx('gifts', .5, .54, 'HOUSE', SB, 66, '#2f4a3e'); tx('gifts', .5, .80, 'gifts & old things', S_, 36, '#7a3a2e')
    bg('corner', '#30453c', '#d9c79a', 9); tx('corner', .5, .5, "DELL'S CORNER STORE", SB, 66, '#efe4c4')
    bg('maple', '#2d6a50', '#e8ece4', 5); tx('maple', .5, .5, 'MAPLE ST', SC, 66, '#f2f4ee'); bg('third', '#2d6a50', '#e8ece4', 5); tx('third', .5, .5, '3RD AVE', SC, 66, '#f2f4ee')
    bg('hours', '#efece0'); tx('hours', .5, .25, 'HOURS', SB, 36, '#7a2a22'); tx('hours', .5, .55, '7 to 10', S_, 34, '#222'); tx('hours', .5, .80, 'closed Sun', S_, 25, '#222'); bg('mail', '#2b4a86'); tx('mail', .5, .5, 'U.S. MAIL', SC, 60, '#f2f2ee')
    bg('milk', '#e8e4d4', '#b0392c'); tx('milk', .5, .28, 'MILK', SB, 74, '#b0392c'); tx('milk', .5, .60, '1.89', SB, 86, '#22334f'); tx('milk', .5, .86, 'a gallon', S_, 34, '#22334f'); bg('soda', '#b0392c'); tx('soda', .5, .30, 'COLD', SB, 78, '#f2ead2'); tx('soda', .5, .62, 'POP', SB, 110, '#f2ead2'); tx('soda', .5, .88, '40 cents', S_, 36, '#f2ead2')
    bg('film', '#e9b83c'); tx('film', .5, .26, 'FILM', SB, 82, '#7a2a1e'); tx('film', .5, .55, '1 HOUR', SB, 60, '#7a2a1e'); tx('film', .5, .80, 'PHOTOS', SB, 60, '#7a2a1e')
    bg('paper', '#efece2'); tx('paper', .5, .13, 'LOST', SB, 58, '#222'); d.ellipse((90, 850, 250, 950), fill='#6a5a48'); d.polygon([(110, 870), (120, 820), (160, 855)], fill='#6a5a48'); d.polygon([(230, 870), (220, 820), (180, 855)], fill='#6a5a48'); tx('paper', .5, .82, '"Biscuit"', S_, 38, '#222'); tx('paper', .5, .94, '555-0142', S_, 32, '#222')
    bg('ice', '#dfe8ea', '#4a7a9a', 12); tx('ice', .5, .5, 'ICE', SB, 190, '#3a6a94')
    a = np.asarray(im).astype(float) / 255; g = spectral(1024, 1.2, 4, 200, 9)[..., None] - .5; g2 = spectral(1024, 2.2, 1, 14, 10)[..., None] - .5; save_img(os.path.join(TEX, 'signs.png'), np.clip(a * (.94 + .30 * g + .24 * g2), 0, 1))
def sign(F, k, x, y, z, w, h=None, rot=None, both=False, thick=.03):
    a = SIGNS[k]; h = h or w * (a[3] - a[1]) / (a[2] - a[0]); R = np.eye(3) if rot is None else rot; q = [(w / 2, -h / 2), (-w / 2, -h / 2), (-w / 2, h / 2), (w / 2, h / 2)]; u = A([(a[0], 1024 - a[3]), (a[2], 1024 - a[3]), (a[2], 1024 - a[1]), (a[0], 1024 - a[1])], float) / 1024
    for sd in ((1, -1) if both else (1,)): V = A([F.p(*(A([x, y, z]) + R @ A([sd * a_, sd * (thick / 2 + .004), b_]))) for a_, b_ in q]); F.K.add(F.g, (V, A([[0, 1, 2, 3]]), u[None], np.ones((4, 3))), 'signs', False)
    if thick: F.box((x, y, z), (w + .03, thick, h + .03), 'wood', h_('#4a4a42'), R)

def paint_goods():
    """sixty-four packets, tins and bottles nobody ever sold"""
    from PIL import Image, ImageDraw, ImageFont
    r_ = np.random.default_rng(7); im = Image.new('RGB', (1024, 1024), '#444'); d = ImageDraw.Draw(im); P = ['#a5372b', '#d8a53a', '#35607e', '#e9e0c8', '#4c7450', '#c0602f', '#7c4152', '#24405e', '#efe9da', '#8c9a5a', '#d9c08a', '#5a3a2c']; W_ = ['SUDS', 'OATS', 'BEANS', 'PEAS', 'CORN', 'SOUP', 'TEA', 'RICE', 'SALT', 'JAM', 'CHIPS', 'BRAN', 'GUM', 'MILK', 'COCOA', 'FIZZ']
    for i in range(64):
        x, y = (i % 8) * 128, (i // 8) * 128; a, b, c = [P[k] for k in r_.choice(12, 3, replace=False)]; d.rectangle((x, y, x + 127, y + 127), fill=a); k = i % 5; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 26); lum = lambda h: sum(int(h[j:j + 2], 16) for j in (1, 3, 5)) / 3
        if k == 0: d.rectangle((x, y + 34, x + 127, y + 92), fill=b); q = b
        elif k == 1: d.ellipse((x + 10, y + 22, x + 117, y + 98), fill=b); q = b
        elif k == 2: d.polygon([(x, y + 127), (x + 127, y + 60), (x + 127, y + 127)], fill=c); d.rectangle((x + 8, y + 26, x + 119, y + 66), fill=b); q = b
        elif k == 3: d.rectangle((x, y, x + 127, y + 26), fill=c); d.rectangle((x, y + 104, x + 127, y + 127), fill=c); q = a
        else: [d.rectangle((x + j * 32, y, x + j * 32 + 15, y + 127), fill=c) for j in range(4)]; d.rectangle((x + 6, y + 38, x + 121, y + 86), fill=b); q = b
        d.text((x + 64, y + (46 if k == 2 else 62)), W_[r_.integers(16)], font=f, fill='#1c1c1c' if lum(q) > 130 else '#f0ead8', anchor='mm'); [d.line((x + 34, y + z_, x + 94, y + z_), fill='#1c1c1c' if lum(a) > 130 else '#e6dfcc', width=2) for z_ in (100, 108)]
        if i % 3 == 0: [d.line((x + j, y, x + j, y + 127), fill=None) for j in ()]
    a = np.asarray(im).astype(float) / 255; g = spectral(1024, 1.2, 4, 200, 9)[..., None] - .5; save_img(os.path.join(TEX, 'goods.png'), np.clip(a * (.92 + .25 * g), 0, 1))
def shelf(K, p, d, L, depth, hmax=.36):
    """fills a shelf from p along d (level). what faces out is to the right of d"""
    p = A(p, float); d = A(d, float); n = A([d[1], -d[0], 0]); x = .02
    while x < L - .25:
        w, h = [(.085, .115), (.17, .26), (.085, .24), (.20, .30), (.13, .17), (.07, .20), (.24, .20)][rng.integers(7)]; h = min(h, hmax); k = rng.integers(64); u0, v0 = (k % 8) / 8 + .004, 1 - (k // 8) / 8 - .121; many = rng.integers(2, 6)
        for _ in range(many):
            if x + w > L: break
            o = p + d * x + n * rng.normal(0, .010); c = np.ones(3) * rng.uniform(.82, 1.05); q = [o, o + d * w * .97, o + d * w * .97 + [0, 0, h], o + [0, 0, h]]; uv = A([(u0, v0), (u0 + .117, v0), (u0 + .117, v0 + .117), (u0, v0 + .117)]); K.add('street', (A(q), A([[0, 1, 2, 3]]), uv[None], np.tile(c, (4, 1))), 'goods', False)
            q2 = [q[3], q[2], q[2] - n * depth, q[3] - n * depth]; K.add('street', (A(q2), A([[0, 1, 2, 3]]), np.tile(uv[:1] + .004, (1, 4, 1)), np.tile(c * .8, (4, 1))), 'goods', False)
            for e, f in ((0, 3), (1, 2)): V = [q[e], q[e] - n * depth, q[f] - n * depth, q[f]]; V = V if e else V[::-1]; K.add('street', (A(V), A([[0, 1, 2, 3]]), np.tile(uv[:1] + .004, (1, 4, 1)), np.tile(c * .7, (4, 1))), 'goods', False)
            x += w
        x += rng.uniform(.0, .07)
def green(K):
    """the house on the corner. its porch goes round two sides"""
    G = 'street'; x1, y1, W, D_, H1, H2, dp, zf = -9.0, -34.1, 13.0, 11.0, 3.55, 6.75, 2.5, .42; N = Face(K, G, (x1 - W / 2, y1), 0); E_ = Face(K, G, (x1, y1 - D_ / 2), -90); Y1, Y2 = A([1, .64, .30]) * 1.25, A([1, .76, .46]) * .95
    # ground floor, then upstairs
    for x, lit in ((5.0, None), (3.1, Y2), (-1.4, Y1), (-4.6, Y1)): N.window(x, zf + .75, 1.15, 1.75, lit)
    N.door(.85, zf, 1.05, 2.45, h_('#e8eae2'), Y1); N.door(-2.95, zf, .95, 2.35, h_('#dfe2da'), None)
    for x, lit in ((3.6, Y1), (.2, Y1), (-3.4, None)): E_.window(x, zf + .75, 1.15, 1.75, lit)
    E_.door(-1.55, zf, 1.0, 2.4, h_('#e8eae2'), Y1)
    for x, lit in ((4.7, None), (1.6, None), (-1.6, None), (-4.7, Y2 * .8)): N.window(x, H1 + 1.05, 1.0, 1.65, lit)
    for x, lit in ((3.6, None), (.2, None), (-3.3, None)): E_.window(x, H1 + 1.05, 1.0, 1.65, lit)
    for F, w in ((N, W), (E_, D_)):
        F.wall(w, 0, H2, 'siding', SAGE, .92); [F.box((s * (w / 2 - .03), .02, H2 / 2), (.20, .07, H2), 'plaster', WHITE_) for s in (1, -1)]; F.box((0, .03, H1 + .62), (w, .06, .10), 'plaster', WHITE_)
        F.box((0, .05, H2 - .24), (w + .1, .10, .46), 'plaster', WHITE_); F.box((0, .33, H2 + .04), (w + .74, .74, .10), 'plaster', WHITE_); F.box((0, .72, H2 + .12), (w + 1.5, .10, .12), 'plaster', WHITE_); F.brackets(-w / 2 + .2, w / 2 - .2, .10, H2 - .01, .82, 1.25)
    for o, ph, w in (((x1 - W / 2, y1 - D_), 180, W), ((x1 - W, y1 - D_ / 2), 90, D_)): Face(K, G, o, ph).wall(w, 0, H2, 'siding', SAGE * .97, .92)
    e = .77; c = [(x1 + e, y1 + e), (x1 - W - e, y1 + e), (x1 - W - e, y1 - D_ - e), (x1 + e, y1 - D_ - e)]; t = [(x1 - 4.2, y1 - 4.0), (x1 - W + 4.2, y1 - 4.0), (x1 - W + 4.2, y1 - D_ + 4.0), (x1 - 4.2, y1 - D_ + 4.0)]     # a low hipped roof, flat on top
    for i in range(4): j = (i + 1) % 4; K.quad(G, [(*c[i], H2 + .16), (*c[j], H2 + .16), (*t[j], H2 + 1.75), (*t[i], H2 + 1.75)], 'roof', SLATE, .55, (4, 2))
    K.quad(G, [(*q, H2 + 1.75) for q in (t[0], t[1], t[2], t[3])], 'roof', SLATE, .55); K.box(G, (x1 - 8.6, y1 - 5.5, H2 + 2.2), (.8, .8, 1.9), 'brick', BRK, sc=1.3)
    # the porch: floor, steps, columns, rail, a roof that turns the corner
    px, py = x1 + dp, y1 + dp; K.box(G, (x1 - W / 2 + dp / 2, y1 + dp / 2, zf - .05), (W + dp, dp, .10), 'boards2', DECK, sc=.8); K.box(G, (x1 + dp / 2, y1 - D_ / 2, zf - .05), (dp, D_, .10), 'boards2', DECK, sc=.8); K.box(G, (x1 - W / 2 + dp / 2, py - .06, (zf - .1) / 2), (W + dp, .05, zf - .1), 'plaster', WHITE_ * .85); K.box(G, (px - .06, y1 - D_ / 2 + dp / 2, (zf - .1) / 2), (.05, D_ + dp, zf - .1), 'plaster', WHITE_ * .85)
    zc, ye = zf + 2.72, dp - .20; xs = [-W / 2 + .1 + i * (W + dp - .30) / 6 for i in range(7)]; ys = [ye - i * (D_ + dp - .5) / 5 for i in range(6)]
    for i, x in enumerate(xs): N.column(x, ye, zf, zc)
    for i, q in enumerate(ys[1:]): N.column(W / 2 + ye, q, zf, zc)
    for a, b in zip(xs, xs[1:]):
        if not (a < .85 < b): N.rail(a + .13, b - .13, ye, zf)
    for a, b in zip(ys, ys[1:]):
        if not (b < -D_ / 2 + 1.55 < a): N.rail(b + .13, a - .13, W / 2 + ye, zf, along='y')
    N.box((dp / 2, ye, zc + .16), (W + dp - .1, .20, .32), 'plaster', WHITE_); N.box((W / 2 + ye, -(D_ - dp) / 2, zc + .16), (.20, D_ + dp - .3, .32), 'plaster', WHITE_); N.brackets(-W / 2 + .2, W / 2 + ye, ye + .08, zc + .34, .60, .72); E2 = Face(K, G, (x1, y1), -90); E2.brackets(-ye, D_ - .2, ye + .08, zc + .34, .60, .72)
    zr, zw, yo = zc + .40, zc + 1.02, dp + .28; g_ = lambda P: K.quad(G, P, 'roof', SLATE, .55, (8, 2)); g_([(x1 + yo, y1 + yo, zr), (x1 - W, y1 + yo, zr), (x1 - W, y1, zw), (x1, y1, zw)]); g_([(x1 + yo, y1 - D_, zr), (x1 + yo, y1 + yo, zr), (x1, y1, zw), (x1, y1 - D_, zw)])
    K.box(G, (x1 - W / 2 + yo / 2, y1 + yo - .02, zr - .05), (W + yo, .06, .13), 'plaster', WHITE_); K.box(G, (x1 + yo - .02, y1 - D_ / 2 + yo / 2, zr - .05), (.06, D_ + yo, .13), 'plaster', WHITE_); K.quad(G, [(x1 - W, y1 + yo - .04, zc + .30), (x1 + yo - .04, y1 + yo - .04, zc + .30), (x1 + yo - .04, y1, zc + .30), (x1 - W, y1, zc + .30)], 'panel', h_('#c9d6cf'), .8, (8, 2)); K.quad(G, [(x1, y1, zc + .30), (x1 + yo - .04, y1, zc + .30), (x1 + yo - .04, y1 - D_, zc + .30), (x1, y1 - D_, zc + .30)], 'panel', h_('#c9d6cf'), .8, (2, 8))
    for i in range(3): N.box((.85, dp + .16 + .30 * (2 - i), zf - .14 * (3 - i) + .02), (2.1, .32, .08), 'boards2', DECK * 1.05); N.box((.80, dp + .16 + .30 * (2 - i) - .1, (zf - .14 * (3 - i)) / 2), (2.1, .04, max(.02, zf - .14 * (3 - i))), 'plaster', WHITE_ * .8)
    for i in range(3): E_.box((-1.55, dp + .16 + .30 * (2 - i), zf - .14 * (3 - i) + .02), (2.0, .32, .08), 'boards2', DECK * 1.05)
    # warm round lamps, hung in the bays
    for x in (5.2, 1.95, -.3, -3.9): N.globe(x, 1.15, zf + 2.36, 16, hang=.42)
    for x in (2.0, -.6, -3.6): E_.globe(x, 1.15, zf + 2.36, 16, hang=.42)
    N.globe(W / 2 + 1.2, 1.2, zf + 2.36, 18, hang=.42)
    # a sign hung out from the frieze, a bench, a rocking chair, a notice nobody has taken down
    N.tube([(W / 2 + 1.05, ye + .1, zc + .1), (W / 2 + 1.05, ye + 1.0, zc + .1)], .018, 'metal', IRON, 6); S2 = Face(K, G, N.p(W / 2 + 1.05, ye + .58, 0)[:2], -90); sign(S2, 'gifts', 0, 0, zc - .34, 1.0, both=True); [S2.tube([(q, 0, zc + .1), (q, 0, zc - .04)], .006, 'metal', IRON, 4) for q in (.38, -.38)]
    N.box((-1.35, .38, zf + .44), (1.5, .42, .05), 'boards2', h_('#5a6a5c')); N.box((-1.5, .16, zf + .74), (1.5, .04, .42), 'boards2', h_('#5a6a5c'), rotm(-.12)); [N.box((-1.5 + q, .36, zf + .21), (.05, .36, .42), 'wood', h_('#4c5a4e')) for q in (.66, -.66)]
    for x, y in ((-3.6, 1.9), (2.2, 1.95), (5.6, 1.9)): K.add(G, turned(N.p(x, y, zf), (0, 0, 1), [(0, .13), (.22, .18), (.27, .20), (.27, .16), (.22, .0)], 12, [h_('#9a5a40')] * 4 + [h_('#3c3024')]), 'plaster'); [K.card(N.p(x, y, zf + .36) + rng.normal(0, .09, 3), .34, h_('#6f8a52') * rng.uniform(.7, 1.2), A([rng.normal(), rng.normal(), 1.]) / 1.7) for _ in range(12)]
    return dict(N=N, E=E_)

def shop(K):
    """Dell's: up four steps, a striped awning, a neon sign that says OPEN whether it is or not"""
    G = 'street'; x0, y1, W, D_, H, zf = 5.6, -31.6, 10.5, 9.0, 3.95, .60; CR = h_('#cfcabb'); N = Face(K, G, (x0 + W / 2, y1), 0); Wt = Face(K, G, (x0, y1 - D_ / 2), 90)
    # the front: a big window either side of the door
    wa, wb = (1.05, 4.55, zf + .62, zf + 2.55), (-4.35, -1.35, zf + .62, zf + 2.55); N.holes += [wa, wb]; N.door(-.15, zf, 1.0, 2.35, h_('#3c5348'), OPEN, glazed=.68)
    for a, b, c, d in (wa, wb):
        m = (a + b) / 2; T = h_('#3c5348'); [N.box((x, -.02, (c + d) / 2), (.10, .14, d - c + .2), 'plaster', T) for x in (a - .02, b + .02)]; [N.box((m, -.02, z), (b - a + .14, .14, .11), 'plaster', T) for z in (c - .02, d + .02)]; N.box((m, -.02, c + 1.42), (b - a, .07, .05), 'plaster', T); N.box((m, -.02, (c + d) / 2), (.05, .07, d - c), 'plaster', T); N.box((m, .02, (zf + c) / 2 - .1), (b - a, .05, c - zf - .22), 'plaster', T * .9); N.quad([(b, -.03, c), (a, -.03, c), (a, -.03, d), (b, -.03, d)], 'glass', (1, 1, 1), grp='glass')
    N.wall(W, 0, H + .55, 'siding', CR, .92); Wt.window(1.8, zf + .8, 1.1, 1.5, None); Wt.window(-1.9, zf + .8, 1.1, 1.5, A([1, .7, .4]) * .8); Wt.wall(D_, 0, H, 'siding', CR * .97, .92); Face(K, G, (x0 + W, y1 - D_ / 2), -90).wall(D_, 0, H, 'siding', CR * .97, .92); Face(K, G, (x0 + W / 2, y1 - D_), 180).wall(W, 0, H, 'siding', CR * .97, .92)
    for s in (1, -1): N.box((s * (W / 2 - .02), .02, H / 2 + .2), (.18, .07, H + .5), 'plaster', WHITE_ * .95)
    N.box((0, .10, H + .58), (W + .3, .34, .14), 'plaster', WHITE_ * .95); N.brackets(-W / 2 + .3, W / 2 - .3, .04, H + .50, .75, .9); K.quad(G, [(x0 + W, y1, H + .5), (x0, y1, H + .5), (x0, y1 - D_, H - .2), (x0 + W, y1 - D_, H - .2)], 'roof', SLATE, .5, (4, 4)); Wt.box((0, .02, H + .05), (D_ + .1, .06, .24), 'plaster', WHITE_ * .95); sign(N, 'corner', .3, .06, H + .10, 5.4)
    # what you can see inside
    IN = h_('#e6d3a8'); a0, a1 = x0 + .15, x0 + W - .15; yb = y1 - 4.2; K.wall(G, (a1, yb, 0), (-1, 0, 0), a1 - a0, zf, 3.6, [], 'plaster', IN, 1); K.wall(G, (a0, yb, 0), (0, 1, 0), 4.05, zf, 3.6, [], 'plaster', IN, 1); K.wall(G, (a1, y1 - .15, 0), (0, -1, 0), 4.05, zf, 3.6, [], 'plaster', IN, 1); K.quad(G, [(a0, yb, zf), (a1, yb, zf), (a1, y1 - .15, zf), (a0, y1 - .15, zf)], 'slabs', h_('#cfc4a6'), .8); K.quad(G, [(a0, y1 - .15, 3.6), (a1, y1 - .15, 3.6), (a1, yb, 3.6), (a0, yb, 3.6)], 'plaster', IN)
    cols = [h_(c) for c in ('#b0392c', '#d9a93c', '#3f6a8a', '#e4dcc4', '#4f7a52', '#c9673a', '#8a4a5a', '#ece6d4')]
    for z in (.45, .95, 1.45, 1.95): K.box(G, (x0 + W / 2, yb + .22, zf + z), (W - .6, .40, .04), 'wood', h_('#a58a62')); xx = a0 + .3; 
    for z in (.47, .97, 1.47, 1.97): shelf(K, (a1 - .3, yb + .40, zf + z), (-1, 0, 0), a1 - a0 - .6, .25)
    for sx, y_, d_ in ((a0 + .38, y1 - 3.85, 1), (a1 - .38, y1 - 1.05, -1)):
        for z in (.45, .95, 1.45, 1.95): K.box(G, (sx - d_ * .18, y1 - 2.45, zf + z), (.38, 2.9, .04), 'wood', h_('#a58a62')); shelf(K, (sx, y_, zf + z + .02), (0, d_, 0), 2.8, .25)
    K.box(G, (x0 + 4.0, y1 - 2.6, zf + .5), (2.2, .6, 1.0), 'wood', h_('#7a5a3c')); K.box(G, (x0 + 4.0, y1 - 2.6, zf + 1.02), (2.3, .7, .05), 'plaster', h_('#d8cdb0')); K.box(G, (x0 + 4.6, y1 - 2.6, zf + 1.18), (.42, .38, .28), 'metal', h_('#6a6e70'))
    for (a, b, c, d), m in ((wa, 0), (wb, 1)):                      # the window display: a pyramid of tins, a stack of soap
        N.box(((a + b) / 2, -.42, c - .06), (b - a, .66, .06), 'wood', h_('#8a6a48')); p0 = N.p(b - .25, -.22, c - .03)
        for lv in range(3): shelf(K, p0 + [-.0 - lv * .10, 0, .24 * lv], (-1, 0, 0), 1.15 - .22 * lv, .3, .24)
        shelf(K, N.p(a + 1.05, -.30, c - .03), (-1, 0, 0), .95, .3, .30)
    sign(N, 'milk', wa[1] - .42, -.045, wa[2] + 1.02, .38, thick=0); sign(N, 'film', wb[1] - .36, -.045, wb[2] + .34, .36, thick=0); sign(N, 'hours', -.15, -.05, zf + 1.25, .26, thick=0)
    for x in (2.8, -2.8): p = N.p(x, -2.0, 3.35); K.box('glow', p, (1.5, .22, .05), 'glow', A([1, .86, .62]) * 2.0); K.lamp(p - [0, 0, .15], 34, A([1, .82, .56]), .25)
    # neon, bent by hand: OPEN
    RED = A([1, .055, .022]) * 2.5; nz, nx, s = wa[3] - .50, -3.05, .27; LT = dict(O=[[(math.cos(q) * .36 + .4, .5 + math.sin(q) * .5) for q in np.linspace(0, TAU, 17)]], P=[[(0, 0), (0, 1), (.45, 1), (.68, .86), (.68, .62), (.45, .48), (0, .48)]], E=[[(.64, 1), (0, 1), (0, 0), (.64, 0)], [(0, .5), (.5, .5)]], N=[[(0, 0), (0, 1), (.66, 0), (.66, 1)]]); cx = 0.
    for ch in 'OPEN':
        for st in LT[ch]: N.tube([(nx + .62 - (cx + a) * s * 1.05, -.14, nz + b * s) for a, b in st], .014, 'glow', RED, 6, grp='glow')
        cx += 1.0 if ch == 'O' else .92
    N.tube([(nx + .62 + .12 - q[0], -.14, nz - .12 + q[1]) for q in ((0, 0), (1.42, 0), (1.42, .56), (0, .56), (0, 0))], .010, 'glow', A([.10, .36, 1]) * 1.3, 6, grp='glow'); K.lamp(N.p(nx, .25, nz + .1), 16, A([1, .14, .08]), .2)
    # awning, striped, scalloped along the edge
    for a, b in ((.75, 4.85), (-4.65, -1.05)):
        n = 48; st = lambda u: h_('#a8463a') if int(u * (b - a) / .22) % 2 else h_('#e2d8c4')
        for i in range(int((b - a) / .22) + 1):
            u0, u1 = a + i * .22, min(b, a + (i + 1) * .22)
            if u1 - u0 < .01: continue
            c = h_('#b04a3c') if i % 2 else h_('#e6dcc8'); zt, zb, yo = zf + 3.05, zf + 2.42, 1.35; f = lambda x, t, u0=u0, u1=u1: (u1 + (u0 - u1) * x, .03 + yo * t, zt + (zb - zt) * t - .05 * math.sin(math.pi * t)); K.add('double', sheet(lambda x, t: N.p(*f(x, t)), 2, 7, c, (.22, 1.5)), 'canvas', False); K.add('double', sheet(lambda x, t: N.p(u1 + (u0 - u1) * x, .03 + yo + .01 * t, zb - t * (.13 + .07 * math.sin(math.pi * x))), 7, 3, c, (.22, .2)), 'canvas', False)
        for x in (a + .02, b - .02): N.tube([(x, .03, zf + 2.42), (x, 1.37, zf + 2.40)], .012, 'metal', IRON, 6); N.tube([(x, .03, zf + 3.02), (x, 1.37, zf + 2.42)], .012, 'metal', IRON, 6)
        N.tube([(a, 1.37, zf + 2.41), (b, 1.37, zf + 2.41)], .012, 'metal', IRON, 6)
    N.box((-.15, .16, zf + 2.86), (.12, .16, .10), 'metal', IRON); N.globe(-.15, .30, zf + 2.72, 34, .10)
    # a landing, four steps, iron rails
    LY, SW_ = 1.45, 2.4; N.box((-.15, LY / 2, zf / 2), (SW_, LY, zf), 'concrete', CONC, sc=.5)
    for i in range(3): N.box((-.15, LY + .17 + .34 * i, (zf - .15 * (i + 1)) / 2), (SW_, .34, zf - .15 * (i + 1)), 'concrete', CONC * .97, sc=.5)
    for sg in (1, -1):
        x = -.15 + sg * (SW_ / 2 - .06); top = [(x, .06, zf + .92), (x, LY, zf + .92), (x, LY + 1.05, zf + .42), (x, LY + 1.18, zf + .34)]; N.tube(top, .019, 'metal', IRON, 7); N.tube([(x, .06, zf + .12), (x, LY, zf + .12), (x, LY + 1.05, zf - .36)], .012, 'metal', IRON, 6)
        for i in range(17): t = i / 16; y = .08 + (LY + 1.0) * t; k = max(0, y - LY); N.tube([(x, y, zf + .10 - .455 * k), (x, y, zf + .92 - .476 * k)], .008 if i % 8 else .016, 'metal', IRON, 5)
        N.tube([(x, LY + 1.18, zf + .34), (x, LY + 1.18, 0)], .017, 'metal', IRON, 6)
    # an ice chest, a paper box, a bench of brick with something growing in it
    N.box((3.6, .42, .62), (1.5, .74, 1.22), 'plaster', h_('#dfe2e0')); sign(N, 'ice', 3.6, .80, .72, 1.1, thick=0); N.box((3.6, .42, 1.26), (1.54, .78, .06), 'metal', STEEL_); N.box((-3.1, .55, .28), (2.9, .75, .56), 'brick', BRK, sc=1.3); N.box((-3.1, .55, .57), (3.0, .85, .06), 'concrete', CONC)
    for _ in range(70): o = A([rng.uniform(-1.3, 1.3), rng.uniform(-.28, .28), rng.uniform(0, .42)]); K.card(N.p(-3.1 + o[0], .55 + o[1], .64 + o[2]), .30, h_('#66804a') * rng.uniform(.7, 1.2), A([o[0] * .3, 1., 1.]) / 1.45)
    return N
STEEL_ = h_('#b9bec0')
def hydrant(K, x, y, z, col=h_('#a83a2c')):
    K.add('street', turned((x, y, z), (0, 0, 1), [(0, .17), (.05, .17), (.06, .115), (.44, .105), (.45, .145), (.49, .145), (.50, .115), (.60, .095), (.66, .05), (.70, .03), (.72, .0)], 14, [col * .8, col * .8] + [col] * 9), 'plaster'); [K.add('street', turned((x + s * .10, y, z + .36), (s, 0, 0), [(0, .055), (.07, .055), (.075, .068), (.11, .068), (.12, .03), (.14, .0)], 10, [col] * 4 + [h_('#d9d4c4')] * 2), 'plaster') for s in (1, -1)]; K.add('street', turned((x, y + .10, z + .34), (0, 1, 0), [(0, .07), (.07, .07), (.075, .085), (.11, .085), (.12, .03), (.14, .0)], 10, [col] * 4 + [h_('#d9d4c4')] * 2), 'plaster')
def mailbox(K, x, y, z, phi):
    F = Face(K, 'street', (x, y), phi, z); B = h_('#2f4f8f'); [F.box((a * .20, b * .17, .16), (.05, .05, .32), 'metal', B * .8) for a in (1, -1) for b in (1, -1)]; F.box((0, 0, .72), (.52, .46, .82), 'plaster', B); prof = [(math.cos(q) * .23, 1.13 + math.sin(q) * .24) for q in np.linspace(0, math.pi, 13)]
    F.K.add('street', sheet(lambda u, v: F.p(.52 * v - .26, *prof[round(u * 12)]), 13, 2, B, (.8, .5)), 'plaster')
    for s in (1, -1): V = A([F.p(s * .26, *q) for q in prof]); ff = A([(0, i, i + 1) for i in range(1, 12)]); ff = ff if s < 0 else ff[:, ::-1]; F.K.add('street', (V, ff, V[ff][..., [0, 2]], np.tile(B * .95, (13, 1))), 'plaster', False)
    F.box((0, .235, 1.17), (.40, .03, .15), 'metal', B * .7); sign(F, 'mail', 0, .234, .86, .40, thick=0)
def bin_(K, x, y, z):
    """a barrel of slats, for litter"""
    for i in range(16): q = TAU * i / 16; K.box('street', (x + .255 * math.cos(q), y + .255 * math.sin(q), z + .42), (.03, .085, .80), 'wood', h_('#6b4438') * rng.uniform(.8, 1.15), rotm(0, 0, q))
    [K.tube('street', [(x + .275 * math.cos(q), y + .275 * math.sin(q), z + h) for q in np.linspace(0, TAU, 25)], .012, 'metal', IRON, 5) for h in (.16, .70)]; K.add('street', turned((x, y, z + .80), (0, 0, 1), [(0, .27), (.03, .28), (.05, .24), (.03, .16), (-.1, .15), (-.2, 0)], 16, [IRON] * 6), 'metal')
def signpost(K, x, y, z):
    K.tube('street', [(x, y, z), (x, y, z + 2.95)], .028, 'metal', h_('#7a807c'), 8)
    for k, ph, dz in (('maple', 0, 2.62), ('third', -90, 2.86)): F = Face(K, 'street', (x, y), ph, z); sign(F, k, 0, 0, dz, .86, both=True, thick=.014)
