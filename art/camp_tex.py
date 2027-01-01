"""What the camp needs that the street did not have: a branch of a pine, painted; numbers for the doors; and what somebody cut into the wall -> art/tex, game/assets/tex"""
from lib import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def spray(seed, W=1664, H=1024):
    """one branch, seen from above: a stem, twigs to both sides, needles on all of them. the tip is on the right"""
    r = np.random.default_rng(seed); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); wob = lambda t: H / 2 + H * .030 * math.sin(t * 3.1 + seed) + H * .012 * math.sin(t * 9 + seed); P = lambda t: np.array([W * (.01 + .95 * t), wob(t)])
    def col(k, j=.10): c = np.array([74, 96, 66]) * (.42 + .78 * k) * (1 + r.normal(0, j)) * (1 + r.normal(0, .035, 3)) + [10 * k, 8 * k, 0]; return tuple(int(v) for v in np.clip(c, 0, 255)) + (255,)
    def needles(a, b, n, L, k0, k1, w=5):
        a, b = np.array(a), np.array(b); u = (b - a) / (np.linalg.norm(b - a) + 1e-6); v = np.array([-u[1], u[0]])
        for i in sorted(range(n), key=lambda i: r.random()):
            t = (i + r.random()) / n; s = 1 if r.random() < .5 else -1; e = r.uniform(.42, .95); p = a + (b - a) * t; l = L * r.uniform(.7, 1.15) * (1 - .35 * max(0, t - .75) / .25); q = p + (u * math.cos(e) + v * s * math.sin(e)) * l; m = (p + q) / 2 + v * s * l * .05; d.line([tuple(p), tuple(m), tuple(q)], fill=col(k0 + (k1 - k0) * t), width=int(w * r.uniform(.75, 1.25)))
    d.line([tuple(P(t)) for t in np.linspace(0, .97, 40)], fill=(58, 46, 34, 255), width=17); T = np.linspace(.07, .93, 17)
    for layer in (0, 1, 2):
        for i, t in enumerate(T):
            for s in (1, -1):
                if (i + (s > 0) + layer) % 3 != 0 and layer < 2: continue
                env = (math.sin(math.pi * min(1, (t + .06) ** .80)) ** .7) * (1 - .50 * t) * 1.10; L = H * .46 * env * r.uniform(.80, 1.10); a = .95 - .30 * t + r.normal(0, .07); p = P(t); q = p + np.array([math.cos(a), s * math.sin(a)]) * L; m = (p + q) / 2 + np.array([-.03, s * .05]) * L; d.line([tuple(p), tuple(m), tuple(q)], fill=(62, 52, 36, 255), width=7); k = .22 + .20 * layer
                for aa, bb, ka, kb in ((p, m, k, k + .2), (m, q, k + .15, k + .48)): needles(aa, bb, int(L / 6.5), H * .085, ka, kb)
                for g in (.38, .66): c0 = p + (q - p) * g; b2 = a + s * 0 + (.55 if g < .5 else -.40); e = c0 + np.array([math.cos(b2), s * math.sin(b2)]) * L * .34; needles(c0, e, int(L / 15), H * .072, k + .1, k + .45)
        needles(P(.02), P(.97), 210, H * .075, .2 + .15 * layer, .55 + .15 * layer)
    needles(P(.90), P(.985), 60, H * .09, .7, .95); return im.resize((832, 512), Image.LANCZOS)
def pine():
    im = Image.new('RGBA', (1024, 1024), (40, 52, 36, 0))
    for i in (0, 1): im.paste(spray(3 + i * 4), (0, 512 * i))
    a = np.asarray(im).astype(float) / 255; al = a[..., 3]; rgb = a[..., :3].copy(); w = al[..., None]
    for _ in range(24): s = sum(np.roll(rgb * w, k, (0, 1)) for k in ((0, 1), (1, 0), (0, -1), (-1, 0))); q = sum(np.roll(w, k, (0, 1)) for k in ((0, 1), (1, 0), (0, -1), (-1, 0))); rgb = np.where(w > 0, rgb, s / np.maximum(q, 1e-3)); w = np.maximum(w, (q > 0) * 1.)       # colour runs on past the edge, so that no dark line shows round a needle
    b = np.asarray(Image.open(TEX + '/bark.png').convert('RGB').resize((512, 512), Image.LANCZOS)).astype(float) / 255; b = np.concatenate([b, b])[:, :176] * [.62, .55, .48]; rgb[:, 848:] = b; al[:, 848:] = 1; rgb[:, :840] = kuwahara(rgb[:, :840], 1); o = np.concatenate([rgb, al[..., None]], -1); o = np.clip(o, 0, 1); Image.fromarray((o * 255).astype(np.uint8)).save(ASSETS + '/tex/pine.webp', quality=84, method=6)
    Image.fromarray((o[:, :832] * 255).astype(np.uint8)).save(TEX + '/pinecard.png')
def numbers():
    f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; im = Image.new('RGB', (1280, 192), '#cfcaa8'); d = ImageDraw.Draw(im); F = ImageFont.truetype(f, 168); [d.text((64 + 128 * i, 98), str(i), font=F, fill='#3a3a30', anchor='mm') for i in range(10)]; a = np.asarray(im).astype(float) / 255; n = spectral(1280, 1.4, 6, 300, 5)[:192]; a = a * (.80 + .36 * n)[..., None]; a = np.where((n > .68)[..., None], a * .6 + .4 * np.array([.42, .34, .25]), a); save_img(TEX + '/numbers.png', a); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(ASSETS + '/tex/numbers.webp', quality=86)
def carving():
    """ELI 1979, with a pocket knife: every stroke goes a little too far. and a bird"""
    W, H = 1024, 580; r = np.random.default_rng(12); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    def cut(P, w=15):
        P = [np.array(p, float) + r.normal(0, 2.2, 2) for p in P]; P = [P[0] - (P[1] - P[0]) * .05] + P[1:-1] + [P[-1] + (P[-1] - P[-2]) * .07]
        for a, b in zip(P, P[1:]): n = max(2, int(np.hypot(*(b - a)) / 5)); [d.ellipse([*(c - q), *(c + q)], fill=255) for i in range(n + 1) for c, q in [(a + (b - a) * i / n, w / 2 * (.55 + .5 * math.sin(math.pi * min(1, i / n * .8 + .15))))]]
    x, y, h = 60, 62, 210; E = lambda x, y, *S: [cut([(x + a * h, y + b * h) for a, b in s]) for s in S]
    E(x, y, [(0, 0), (0, 1)], [(0, 0), (.50, .02)], [(0, .5), (.42, .48)], [(0, 1), (.52, .99)]); E(x + 190, y, [(0, 0), (.01, 1)], [(0, 1), (.5, 1.)]); E(x + 375, y, [(0, 0), (0, 1)], [(-.14, 0), (.15, 0)], [(-.14, 1), (.15, 1.)])
    x, y, h = 66, 348, 165; E(x, y, [(-.12, .2), (.06, 0), (.06, 1)]); E(x + 108, y, [(.5, .1), (.25, 0), (.05, .2), (.1, .45), (.35, .5), (.52, .3)], [(.52, .1), (.50, 1)]); E(x + 250, y, [(0, 0), (.52, 0), (.18, 1)]); E(x + 392, y, [(.5, .1), (.25, 0), (.05, .2), (.1, .45), (.35, .5), (.52, .3)], [(.52, .1), (.50, 1)])
    B = lambda *P: cut([(620 + a, 150 + b) for a, b in P], 12)       # the bird: a loon, if you know what a loon looks like
    B((20, 120), (70, 190), (170, 212), (262, 180), (318, 118), (236, 128), (150, 108), (112, 60), (116, 14), (86, -12), (54, 2), (48, 40), (40, 84), (20, 120)); B((52, 10), (2, 20), (50, 30)); B((118, 120), (190, 170), (276, 138)); B((140, 140), (200, 184)); B((-14, 232), (60, 246), (130, 232), (200, 247), (280, 232), (340, 244)); d.ellipse((694, 158, 706, 170), fill=255)
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(float) / 255; lit = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).transform((W, H), Image.AFFINE, (1, 0, -5, 0, 1, -6))).astype(float) / 255; lit = np.clip(lit - a, 0, 1); al = np.clip(np.maximum(a, lit * .9) * 1.2, 0, 1); n = spectral(1024, 1.2, 8, 300, 6)[:H]
    c = np.array([.115, .075, .045]) * (.8 + .5 * n)[..., None] * a[..., None] + np.array([.66, .50, .33]) * (lit * (1 - a))[..., None]; c = c / np.maximum(a + lit * (1 - a), .05)[..., None]; o = np.clip(np.concatenate([c, al[..., None]], -1), 0, 1); im = Image.fromarray((o * 255).astype(np.uint8)); im.save(TEX + '/carving.png'); im.resize((768, 435), Image.LANCZOS).save(ASSETS + '/tex/carving.webp', quality=88)
def textures(force=False):
    for n, f in dict(pinecard=pine, numbers=numbers, carving=carving).items():
        if force or not os.path.exists(f'{TEX}/{n}.png'): f()
if __name__ == '__main__': textures(True)
