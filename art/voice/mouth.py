"""phones -> what the mouth does. game/assets/voice/mouth.json {nr: [sounds, beats, words]}: sounds 'M12T18A25..' (letter, then hundredths since the last one, in base 36), beats and words in hundredths"""
import json; P = {k: v for f in ('part0', 'part1', 'fix', 'camp0', 'camp1', 'camp2', 'campfix', 'campfix2', 'campfix3', 'night2', 'yard13', 'races') for k, v in json.load(open(f + '.json')).items()}
V = dict(M='P B M', F='F V', H='TH DH', T='T D N L', S='S Z', C='SH ZH CH JH', K='K G NG HH', R='R ER', U='UW UH W', O='OW AO OY', A='AA AY AW', B='AH', E='AE EH', I='IY IH EY Y'); V = {p: k for k, s in V.items() for p in s.split()}; out = {}
D = '0123456789abcdefghijklmnopqrstuvwxyz'
for n, r in sorted(P.items(), key=lambda x: int(x[0])):
    s, last = '', 0; end = 0
    for i, (p, a, b) in enumerate(r['ph']):
        a, b = round(a * 100), round(b * 100)
        if a - end > 8: s += '_' + D[min(35, (end - last) // 1 if end - last < 36 else 35)]; last += min(35, end - last)
        while a - last > 35: s += '_z'; last += 35
        s += V[p] + D[max(0, a - last)]; last = max(last, a); end = b
        if p in ('AY', 'EY', 'OY'): h = (a + b * 2) // 3; s += 'I' + D[min(35, h - last)]; last = h
        if p in ('AW', 'OW'): h = (a + b * 2) // 3; s += 'U' + D[min(35, h - last)]; last = h
    while end - last > 35: s += '_z'; last += 35
    s += '_' + D[max(0, end - last)]; B = sorted(r['beats'], key=lambda q: -q[1]); keep = []
    for t, k in B:
        if k > .42 and all(abs(t - q[0]) > .32 for q in keep): keep.append((t, k))
    out[n] = [s, [[round(t * 100), round(k * 100)] for t, k in sorted(keep)[:14]], [round(w[1] * 100) for w in r['words']]]
# three the listening program got wrong, set by ear: (sound, when) ..., beats, words
def by_hand(q):
    s, last = '', 0
    for c, t in q:
        while t - last > 35: s += '_z'; last += 35
        s += c + D[t - last]; last = t
    return s
rest = lambda n, frm: [(c, t) for c, t in when(out[n][0]) if t >= frm]
def when(s):
    t, r = 0, []
    for i in range(0, len(s), 2): t += int(s[i + 1], 36); r.append((s[i], t))
    return r
out['61'] = [by_hand([('H', 2), ('B', 6), ('F', 20), ('T', 24), ('E', 27), ('K', 35), ('S', 39), ('_', 46)] + rest('61', 54)), [[28, 70]] + [b for b in out['61'][1] if b[0] > 50], [2, 20] + [w for w in out['61'][2] if w > 50]]
out['66'] = [by_hand([('O', 3), ('U', 10), ('K', 14), ('I', 19), ('_', 44), ('O', 208), ('U', 218), ('K', 224), ('I', 229), ('_', 262)]), [[5, 78], [230, 60]], [3, 208]]
out['110'] = [by_hand([('M', 0), ('U', 5), ('_', 26), ('M', 82), ('U', 90), ('_', 118)]), [[91, 90]], [0]]
json.dump(out, open('../../game/assets/voice/mouth.json', 'w'), separators=(',', ':')); print(len(out), len(json.dumps(out)) // 1000, 'KB', out['0'])
