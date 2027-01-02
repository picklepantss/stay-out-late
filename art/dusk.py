"""The sky over town, three times: eight minutes to ten, with the day still glowing in the north-west, twelve minutes past, and an hour later. x runs the way it does in sky.webp.
usage: dusk.py [out folder]"""
import sys, math, numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else 'game/assets'; W, H = 2048, 1024
v, u = np.mgrid[0:H, 0:W]; az = -(((u + .5) / W) - .5) * 2 * math.pi; el = (.5 - (v + .5) / H) * math.pi; e = np.degrees(el); ad = np.degrees(np.abs(np.angle(np.exp(1j * (az - math.radians(136))))))        # where the sun went, at this time of the year and this far north
n = np.stack([np.cos(el) * np.cos(az), np.sin(el), -np.cos(el) * np.sin(az)], -1)
def h(i, j, s): x = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return x - np.floor(x)
def vn(x, y, s):
    i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10); return (h(i, j, s) * (1 - a) + h(i + 1, j, s) * a) * (1 - b) + (h(i, j + 1, s) * (1 - a) + h(i + 1, j + 1, s) * a) * b
def fbm(x, y, o, s):
    c, d = math.cos(.6), math.sin(.6); r = np.zeros_like(x); k = .5; t = 0
    for i in range(o): r += k * vn(x, y, s + i * 13); t += k; x, y = (x * c - y * d) * 2.03 + 11.3, (x * d + y * c) * 2.03 + 5.1; k *= .52
    return r / t
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); col = lambda stops: np.stack([np.interp(e, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], -1)
# clouds hang under a lid, and get closer together towards the edge of the world. a few long ones, lit from underneath where the day is
q = 1 / (np.maximum(n[..., 1], 0) + .10); qx, qy = n[..., 0] * q, n[..., 2] * q; r = math.radians(-46); qx, qy = qx * math.cos(r) - qy * math.sin(r), qx * math.sin(r) + qy * math.cos(r)
w1 = fbm(qx * .55 + 3, qy * 1.5, 6, 3); c = fbm(qx * .62 + w1 * 1.1, qy * 1.9 + w1 * .9, 7, 41); edge = fbm(qx * .62 + w1 * 1.1 + .05, qy * 1.9 + w1 * .9 + .10, 7, 41)        # edge: the same a little nearer to the sun
def sky(far, near, wide, cover, under, top, dark):
    g = np.exp(-(ad / wide) ** 2)[..., None] * np.exp(-np.maximum(e, 0) / 60)[..., None]; im = col(far) * (1 - g) + col(near) * g; k = ss(*cover, c) * ss(1.5, 9, e); lit = np.clip((c - edge) * 9 + .35, 0, 1) * np.exp(-(ad / (wide * 1.1)) ** 2) * np.exp(-np.maximum(e, 0) / 17)
    cl = np.array(dark) * (.75 + .5 * (1 - k))[..., None] + np.array(under) * lit[..., None] + np.array(top) * np.exp(-np.maximum(e, 0) / 26)[..., None]; return im * (1 - .86 * k[..., None]) + cl * .86 * k[..., None]
dusk = sky([(-90, (.030, .036, .048)), (-2, (.050, .062, .086)), (3, (.075, .094, .140)), (12, (.060, .084, .150)), (30, (.030, .050, .112)), (60, (.016, .028, .074)), (90, (.011, .020, .060))],
           [(-90, (.050, .044, .046)), (-2, (.30, .150, .090)), (1, (.78, .330, .130)), (5, (.70, .330, .180)), (10, (.42, .250, .210)), (17, (.200, .165, .220)), (30, (.066, .078, .158)), (60, (.022, .034, .086)), (90, (.011, .020, .060))], 62, (.50, .66), (.62, .20, .145), (.040, .040, .060), (.020, .026, .046))
night = sky([(-90, (.008, .010, .014)), (-2, (.012, .016, .022)), (4, (.018, .024, .036)), (20, (.011, .017, .032)), (60, (.0055, .009, .021)), (90, (.004, .007, .018))],
            [(-90, (.008, .010, .014)), (-2, (.020, .022, .028)), (3, (.052, .050, .058)), (10, (.032, .037, .053)), (25, (.013, .019, .036)), (60, (.0055, .009, .021)), (90, (.004, .007, .018))], 55, (.50, .68), (.020, .016, .020), (.006, .007, .010), (.0070, .0090, .0135))
blue = sky([(-90, (.016, .020, .027)), (-2, (.027, .034, .047)), (3, (.041, .052, .078)), (12, (.032, .046, .083)), (30, (.017, .028, .062)), (60, (.009, .016, .042)), (90, (.0065, .012, .035))],
           [(-90, (.020, .020, .024)), (-2, (.090, .058, .048)), (1, (.235, .110, .060)), (5, (.170, .098, .078)), (11, (.088, .070, .083)), (20, (.042, .047, .082)), (34, (.021, .030, .064)), (60, (.010, .017, .044)), (90, (.0065, .012, .035))], 55, (.50, .67), (.120, .048, .046), (.014, .015, .024), (.011, .014, .024))
rng = np.random.default_rng(1)
for name, im in (('sky_dusk', dusk), ('sky_blue', blue), ('sky_night', night)):
    im = im / .62; s = np.where(im <= .0031308, im * 12.92, 1.055 * np.clip(im, 0, None) ** (1 / 2.4) - .055); Image.fromarray((np.clip(s + (rng.random(s.shape) - .5) / 255, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/{name}.webp', quality=94, method=6)
