"""python3 pack.py : the recordings (art/voice/mp3, one per line) go into the game 32 at a time, so that a phone asks for eleven files and not for hundreds.
in each: how many, how long each of them is, and then all of them one after the other"""
import glob, os, re, struct
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../../game/assets/voice'; F = {int(re.findall(r'(\d+)\.mp3$', f)[0]): f for f in glob.glob(H + '/mp3/*.mp3')}; N = 32
for f in glob.glob(O + '/*.bin'): os.remove(f)
for k in range(max(F) // N + 1):
    L = [open(F[i], 'rb').read() if i in F else b'' for i in range(N * k, min(N * k + N, max(F) + 1))]; b = struct.pack(f'<{len(L) + 1}I', len(L), *map(len, L)) + b''.join(L); open(f'{O}/{k}.bin', 'wb').write(b); print(k, len(L), len(b) // 1000, 'KB')
