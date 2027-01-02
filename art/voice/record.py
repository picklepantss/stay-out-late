"""python3 record.py outdir [part of] [parts]: records the lines that have no take yet (FROM=352: only from that one on), has another model listen, keeps the best one"""
import sys, os, json, re, difflib; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.environ.get('TTS', '.')); from tts import *; from lines import WHO, CAMP, L
O, a, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(O, exist_ok=True)
Q = '''This is one line recorded for a film-like video game. Direction: %s. Reply only as JSON: {"words": exact words heard, "acting": 0-10 how believable as a real person and how well it follows the direction, "clean": 0-10 (10 = no glitches, extra sounds or cut-off words)}'''
nm = lambda t: re.sub(r"[^a-z0-9 ]", '', t.lower().replace('nineteen eighty-two', '1982').replace('nineteen eighty two', '1982')).split()
def one(i):
    who, tx, how = L[i]; v, base = WHO[who + '~'] if i >= 198 and 'ROAD' in how and who else CAMP[who] if i >= 198 else WHO[who + '~' if 'ROAD' in how else who if 'LIVE' not in how and i < 54 or not who else who + '!']; how = how.replace('LIVE. ', '').replace('ROAD. ', '').replace('CAMP. ', ''); best = None
    for k in range(4):
        f = f'{O}/{i:02d}_{k}'; tts(tx, v, f'{base} This line: {how}.', f + '.pcm'); wav(f + '.pcm', f + '.wav')
        try: j = hear(f + '.wav', Q % how)
        except Exception as e: j = dict(words='', acting=0, clean=0)
        s = difflib.SequenceMatcher(None, nm(tx), nm(str(j['words']))).ratio(); sc = s * 10 + j['acting'] + .5 * j['clean']; best = max(best or (-1,), (sc, k, round(s, 2), j['acting'], j['clean'], j['words']))
        if k >= 1 and best[2] > .85 and best[3] >= 7: break
    return dict(i=i, take=best[1], match=best[2], acting=best[3], clean=best[4], heard=best[5], said=tx)
import glob; DONE = {(q['i'], q['said']) for f in glob.glob(O + '/r*.json') for q in json.load(open(f))}; I = [i for i in range(int(os.environ.get('FROM', 0)), len(L)) if (i, L[i][1]) not in DONE][a::n]
R = []; OUT = f'{O}/r{a}_{int(time.time())}.json'
def keep(i):
    try: R.append(one(i)); json.dump(R, open(OUT, 'w'))                         # kept as it goes, so that nothing is paid for twice
    except SystemExit as e: print('not recorded', i, str(e)[:160], flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(keep, I))
