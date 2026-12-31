"""County Road 9: one stretch of it, 96 metres, which the game lays end to end; and the sign for the camp -> game/assets/road.glb. x runs along the road, y across it"""
import sys, ast, time; from kit import *; from PIL import Image, ImageDraw, ImageFont
T0 = time.time(); reset(); K = Kit(); A = np.array; h_ = hexc; L_ = 96.; r = np.random.default_rng(9)
for n in ast.parse(open(os.path.dirname(os.path.abspath(__file__)) + '/yard.py').read()).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('tree', 'bush'): exec(compile(ast.Module([n], []), 'yard.py', 'exec'))
def gh(x, y):
    a = np.abs(y); h = np.where(a < 3.3, 0, np.where(a < 4.5, -.05 * (a - 3.3) / 1.2, np.where(a < 8.1, -.05 - .55 * np.sin(np.pi * np.clip((a - 4.5) / 3.6, 0, 1)) ** 2 + .15 * np.clip((a - 6.3) / 1.8, 0, 1), .10))); k = np.clip((a - 6) / 5, 0, 1) * np.sin(np.pi * np.clip(x / L_, 0, 1)) ** .5; return h + k * (.16 * np.sin(x * TAU / L_ * 5 + y * .5) + .12 * np.sin(x * TAU / L_ * 9 + 1 - y * .8) + .012 * np.clip(a - 10, 0, 40))
# ---- the ground
X, Y = np.meshgrid(np.linspace(0, L_, 97), np.r_[np.linspace(-62, -14, 17), np.linspace(-12.5, -5, 11), np.linspace(-4.5, 4.5, 13), np.linspace(5, 12.5, 11), np.linspace(14, 62, 17)]); V = np.stack([X, Y, gh(X, Y)], -1).reshape(-1, 3); m, n = X.shape; F = A([(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]); GR = fast_mesh('ground', V, F, np.ones((len(V), 3)) * .55, True); GR.data.materials.append(vcol_material('groundm'))
# ---- trees: a wall of them, except where there is a field
PN = h_('#33452f'); DC = h_('#43583a')
def pine(x, y, H, seed):
    q = np.random.default_rng(seed); z0 = float(gh(A(x), A(y))); K.tube('wood', [(x, y, z0 - .3), (x + q.normal(0, .1), y, z0 + H * .5), (x + q.normal(0, .15), y + q.normal(0, .1), z0 + H * .97)], [.15 + H * .008, .10, .02], 'bark', h_('#4d443b'), 6, (1.2, 1.2), capB=False); lo = q.uniform(.10, .26)
    n = int(H * 8.5)
    for i in range(n):
        t = lo + (1 - lo) * (i / n) ** .85; R = (1 - t) ** .8 * H * .19 + .15; a = i * 2.4 + q.normal(0, .3); d = R * q.uniform(.35, .95); p = A([x + math.cos(a) * d, y + math.sin(a) * d, z0 + H * t - d * .32]); K.card(p, (1.05 + 1.05 * (1 - t)) * q.uniform(.8, 1.2), PN * q.uniform(.7, 1.2), A([math.cos(a) * .8, math.sin(a) * .8, .6]))
def wood(x, y, H, s): tree((x, y, float(gh(A(x), A(y)))), H, 1.0, s, 150, 2.0, DC * r.uniform(.8, 1.15), obj='wood', trunk=.22, depth=2)
FIELD = lambda x, y: y < 0 and 27 < x < 75
i = 0
for s in (1, -1):
    for row, (y0, st) in enumerate(((9.6, 6.2), (14.5, 6.0), (21., 7.0))):
        for x in np.arange(3, L_ - 1, st):
            i += 1; x_, y_ = x + r.uniform(-1.6, 1.6), s * (y0 + r.uniform(-1.0, 1.8))
            if FIELD(x_, y_) or r.random() < (.10, .15, .25)[row]: continue
            (pine if r.random() < (.62 if s > 0 else .5) else wood)(np.clip(x_, 1.5, L_ - 1.5), y_, r.uniform(10, 17) if row else r.uniform(8.5, 14), 900 + i)
for x in np.arange(26, 78, 4.6): i += 1; pine(x + r.uniform(-1, 1), -56 + r.uniform(-3, 3), r.uniform(9, 14), 900 + i)     # the far side of the field
for x in np.arange(2, L_, 2.9):
    for s in (1, -1):
        if FIELD(x, -1) and s < 0: continue
        if r.random() < .75: bush(x, s * r.uniform(8.0, 9.4), r.uniform(.8, 1.5), .8, r.uniform(.6, 1.4), 26, DC * r.uniform(.8, 1.1), .95)
# ---- poles and their wires, a fence, reflectors
for k in range(2):
    x = 24 + 48 * k; y = 7.6; z = float(gh(A(x), A(y))); K.tube('wood', [(x, y, z - .3), (x + .05, y, 8.6)], [.15, .11], 'bark', h_('#5b5046'), 8, (1, 1)); K.box('wood', (x + .04, y, 8.0), (.10, 2.1, .12), 'bark', h_('#5b5046')); [K.add('wood', ball((x + .04, y + d, 8.13), .055, h_('#7a8c88'), 7, 5), 'plaster') for d in (-.95, 0, .95)]
for d in (-.95, 0, .95):
    for x0, x1 in ((-24, 24), (24, 72), (72, 120)): q = np.linspace(max(x0, 0), min(x1, L_), 9); K.tube('wire', [(x, 7.6 + d, 8.17 - .9 * (1 - ((x - (x0 + x1) / 2) / 24) ** 2)) for x in q], .012, 'plaster', h_('#2a2c2e'), 3)
for x in np.arange(26.5, 77, 2.9): z = float(gh(A(x), A(-9.2))); K.tube('wood', [(x, -9.2, z - .2), (x + r.normal(0, .05), -9.2 + r.normal(0, .05), z + 1.15)], .055, 'bark', h_('#6b5f52'), 6)
for h in (.45, .78, 1.05): K.tube('wire', [(x, -9.2, float(gh(A(x), A(-9.2))) + h - .03 * math.sin(math.pi * ((x - 26.5) / 2.9 % 1))) for x in np.arange(26.5, 76, 1.45)], .008, 'plaster', h_('#4a4a46'), 3)
for x in (12, 36, 60, 84):
    for s in (1, -1): z = float(gh(A(x), A(4.2))); K.box('wood', (x, s * 4.2, z + .42), (.05, .09, .90), 'plaster', h_('#a9a698')); K.box('eyes', (x - .03, s * 4.2, z + .74), (.012, .07, .11), 'plaster', h_('#d8742a'))
# ---- the sign. somebody nailed a board across it, and somebody else pulled most of the nails
W_, H_ = 1536, 768; im = Image.new('RGB', (W_, H_ + 256), '#5a4330'); d = ImageDraw.Draw(im); FB = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
for i in range(1, 4): d.line((0, H_ * i / 4, W_, H_ * i / 4), fill='#33251a', width=7)
Y_ = '#e6cf8f'; d.rounded_rectangle((22, 22, W_ - 23, H_ - 23), 40, outline=Y_, width=12); d.text((W_ / 2, 178), 'CAMP', font=FB(150), fill=Y_, anchor='mm'); d.text((W_ / 2, 376), 'LOON LAKE', font=FB(222), fill=Y_, anchor='mm'); d.text((W_ / 2 + 235, 622), '4 MI.', font=FB(130), fill=Y_, anchor='mm')
P = [(240, 640), (300, 672), (420, 684), (540, 668), (610, 632), (560, 634), (500, 622), (430, 606), (384, 596), (372, 560), (366, 536), (340, 522), (312, 530), (262, 548), (310, 552), (328, 566), (332, 600), (300, 628)]; d.polygon(P, fill=Y_); d.ellipse((330, 536, 342, 548), fill='#5a4330'); d.line([(210, 700), (650, 700)], fill=Y_, width=8)
d.rectangle((0, H_, W_, H_ + 256), fill='#8d8168'); d.text((W_ / 2, H_ + 132), 'CLOSED', font=FB(200), fill='#7c1f18', anchor='mm'); a = np.asarray(im).astype(float) / 255; g = spectral(1536, 1.2, 4, 300, 5, (.12, 1))[0][:H_ + 256] if False else np.random.default_rng(2).normal(0, 1, (H_ + 256, 1)) * .03 + 1; w_ = np.random.default_rng(3).random((128, 192)); w_ = np.asarray(Image.fromarray((w_ * 255).astype(np.uint8)).resize((W_, H_ + 256), Image.BICUBIC)).astype(float) / 255; a = a * g[..., None] * (.80 + .35 * w_)[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(ASSETS + '/tex/campsign.webp', quality=88)
def panel(c, w, h, uv, tilt, y, obj='sign'):
    R = rotm(tilt, 0, 0) if False else rotm(0, tilt, 0); P = [A(c) + R @ A([0, 0, 0]) for _ in range(4)]; q = A([(-w / 2, y, -h / 2), (w / 2, y, -h / 2), (w / 2, y, h / 2), (-w / 2, y, h / 2)]) @ R.T + A(c); u0, v0, u1, v1 = uv; K.add(obj, (q, A([[0, 1, 2, 3]]), A([[(u0, v1), (u1, v1), (u1, v0), (u0, v0)]]), A([.62, .62, .62])), 'campsign', False); K.box('signpost', A(c) + [0, y + .035, 0], (w, .05, h), 'bark', h_('#5a4330'), R)
SC = H_ / (H_ + 256); panel((0, 0, 1.95), 2.7, 1.35, (0, 0, 1, SC), .0, -.03); panel((.18, 0, 1.52), 1.55, .26, (.02, SC + .01, .98, .99), -.15, -.10)
for s in (1, -1): K.tube('signpost', [(s * 1.05, .06, -.9), (s * 1.05, .06, 2.85)], .085, 'bark', h_('#5b4a3a'), 8)
K.box('signpost', (0, .06, 2.78), (2.95, .34, .06), 'bark', h_('#4a3b2e'), rotm(.18, 0, 0))
# ---- light: an even sky and nothing else. what the lamps do, the game does
S = bpy.context.scene; world_color((.92, .97, 1.), 1.); S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 2; S.cycles.transparent_max_bounces = 6
OB = {n: K.object(n) for n in K.g}; ps = A([c[0] for c in K.cards]); print('cards', len(ps), {n: len(o.data.polygons) for n, o in OB.items()})
cv, cf, cu, cc = [], [], [], []
for i, (p, sz, col, nn, g) in enumerate(K.cards): R = np.array(Euler(r.uniform(0, TAU, 3)).to_matrix()); cv.append(A([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)]) * sz @ R.T + p); cf.append(np.arange(4) + 4 * i); cu.append([(0, 0), (1, 0), (1, 1), (0, 1)]); cc.append(np.tile(col, (4, 1)))
LV = K.object('leaves', [(np.concatenate(cv), A(cf), A(cu, float), np.concatenate(cc), 'leafcard', False)])
def mul(o, L): n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at = o.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * L, 0, 1); at.data.foreach_set('color', c.ravel())
e = .07; oc = A([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * e; fc = A([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); PV = (ps[:, None] + oc[None]).reshape(-1, 3); PF = (fc[None] + np.arange(len(ps))[:, None, None] * 6).reshape(-1, 3); px = mesh_obj('proxy', PV, PF, np.ones((len(PV), 3)), mat=vcol_material('pm')); px.visible_shadow = False; px.visible_diffuse = False
B = bake_vertex(px, 'DIFFUSE', 10, pass_filter={'DIRECT', 'INDIRECT'}).reshape(-1, 6, 3).mean(1); bpy.data.objects.remove(px); B = B * .8 + .06; mul(LV, np.repeat(B, 4, 0)); print('leaf light', B.mean(0).round(3), round(time.time() - T0), 's', flush=True)
for n in ('ground', 'wood'): o = GR if n == 'ground' else OB[n]; b = bake_vertex(o, 'DIFFUSE', 24, pass_filter={'DIRECT', 'INDIRECT'}); mul(o, b if n != 'ground' else b / .55); print(n, b.mean(0).round(3), round(time.time() - T0), 's', flush=True)
for n in ('sign', 'signpost', 'wire', 'eyes'): mul(OB[n], A([.8, .8, .8]))
export_glb([GR, LV] + [OB[n] for n in ('wood', 'wire', 'eyes', 'sign', 'signpost')], ASSETS + '/road.glb')
