# smaller copies of the heaviest pictures, for phones: what a phone can't show anyway only fills its memory. python3 art/small.py
# the game takes name_s.webp in place of name.webp when it runs on something you touch (SMALL in game/src/world.js has the same names)
import os, sys; from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/assets/')
SIZE = {'tex/j_face': 1024, 'tex/t_face': 1024, 'tex/z_face': 1024, 'tex/d_face': 1024, 'tex/t_strand': 1024, 'tex/j_strand': 1536, 'tex/t_coat': 1536, 'tex/z_coat': 1536, 'tex/d_coat': 1536,
        'tex/dex_face': 512, 'tex/ray_face': 512, 'tex/gus_face': 512, 'tex/amy_strand': 512, 'tex/kim_strand': 512, 'tex/mitch_strand': 768,
        'tex/mitch_face': 768, 'tex/amy_face': 768, 'tex/luke_face': 768, 'tex/kim_face': 768, 'tex/howard_face': 768, 'tex/fitz_face': 768, 'tex/dad_face': 768, 'tex/dad_coat': 768, 'tex/dad_strand': 512, 'tex/wren_face': 512, 'tex/wren_coat': 512, 'tex/wren_strand': 512,
        'camp_out': 1024, 'camp_rooms': 1024, 'camp_ground': 1536}
was = now = 0
for n, s in SIZE.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    im = Image.open(f'{A}{n}.webp'); w, h = im.size; to = (s, s * h // w)
    # colour and see-through apart, or thin hair gets dark edges
    if im.mode == 'RGBA': r, g, b, a = im.split(); c = Image.merge('RGB', (r, g, b)).resize(to, Image.LANCZOS); o = Image.merge('RGBA', (*c.split(), a.resize(to, Image.LANCZOS)))
    else: o = im.convert('RGB').resize(to, Image.LANCZOS)
    o.save(f'{A}{n}_s.webp', quality=93 if n.startswith('camp') else 76 if 'strand' in n else 90, alpha_quality=60 if 'strand' in n else 100, method=6, exact=True); was += w * h; now += to[0] * to[1]; print(n, (w, h), '->', to, os.path.getsize(f'{A}{n}_s.webp') // 1000, 'KB')
print(f'{was * 16 / 3 / 1048576:.0f} MB -> {now * 16 / 3 / 1048576:.0f} MB on the graphics card')
