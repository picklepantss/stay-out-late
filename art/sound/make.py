"""make.py [name ...] : the sounds of things, put together from recorded ones (Kenney's "Impact Sounds" and "RPG Audio", CC0, kenney.nl; expected as .ogg files anywhere under /tmp/kenney, or set KENNEY) -> game/assets/sound
noises made up in code sounded like plain noise next to them. each is checked as the small speaker of a phone plays it, too: nothing below 400"""
import subprocess, glob, numpy as np, os, sys, json
KENNEY = os.environ.get('KENNEY', '/tmp/kenney'); sr = 48000; F = {os.path.basename(f)[:-4]: f for f in glob.glob(KENNEY + '/**/*.ogg', recursive=True)}; C = {}
def snd(n, sp=1., lo=None, hi=None):
    """one recorded sound. sp: played faster (and higher) or slower. lo, hi: only what lies between"""
    if n not in C: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', F[n], '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float); on = np.nonzero(np.abs(x) > .01 * np.abs(x).max())[0]; C[n] = x[max(0, on[0] - 48):on[-1] + 1] / np.abs(x).max()
    x = C[n]
    if sp != 1: x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
    if lo or hi:
        f = np.fft.rfftfreq(len(x) * 2, 1 / sr); X = np.fft.rfft(x, len(x) * 2); g = np.ones(len(f))
        if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 6)
        if hi: g *= 1 / np.sqrt(1 + (f / hi) ** 6)
        x = np.fft.irfft(X * g)[:len(x)]
    return x
def mix(T, *L):
    """[seconds, loudness, sound]"""
    o = np.zeros(int(T * sr))
    for t, g, x in L: i = int(t * sr); n = min(len(x), len(o) - i); o[i:i + n] += g * x[:n]
    m = int(.05 * sr); o[-m:] *= np.linspace(1, 0, m); return o
g = lambda n, s=1., **k: snd(n, s, **k)
def cut(x, a, b=None, fi=.006, fo=.03):
    x = x[int(a * sr):None if b is None else int(b * sr)].copy(); n, m = int(fi * sr), int(fo * sr); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def above(x, lo, k=4): X = np.fft.rfft(x, len(x) * 2); f = np.fft.rfftfreq(len(x) * 2, 1 / sr); return np.fft.irfft(X / np.sqrt(1 + (lo / np.maximum(f, 1)) ** k))[:len(x)]
V = {}
# a sash window goes up
V['window'] = mix(1.4, (0, .55, g('door_close_3', .85)), (.10, .95, cut(g('door_open_2', .95), .33)), (.34, .5, cut(g('door_close_2', .8), .05)), (.70, .9, g('door_close_4')), (.72, .22, g('impact_glass_light_001')), (.79, .10, g('impact_glass_light_000')))
# somebody runs into something, and something falls over
V['bump'] = above(mix(1.3, (0, .55, g('impact_plank_medium_001', 1.1)), (0, .5, g('door_close_4', 1.1, lo=250, hi=3000)), (.003, .9, g('impact_wood_light_000', .62)), (.006, .5, g('impact_plank_medium_004', 1.0, lo=350)), (.05, .2, g('impact_glass_light_002')), (.35, .55, g('book_place_2', .92)), (.47, .55, g('impact_generic_light_000', .9)), (.57, .34, g('impact_generic_light_002', 1.0)), (.64, .2, g('impact_generic_light_000', 1.15))), 20)
# a shoe on shingles
for i in range(3): V[f'roof{i}'] = above(mix(.3, (0, .9, g(f'footstep_carpet_00{i}', .8, hi=3000)), (.004, .22, g(f'impact_wood_light_00{(0, 2, 1)[i]}', .55, hi=1400)), (.008, .5, g(f'footstep_snow_00{i}', .8, lo=600)), (.06, .3, g(f'footstep_snow_00{i+1}', .85, lo=800))), 90)
V['cloth'] = mix(.7, (0, .9, g('cloth_3', 1., lo=250)), (.25, .5, g('cloth_2', .95, lo=250)))
# somebody lands on a lawn
V['fall'] = mix(.9, (0, 1., g('impact_punch_medium_002', .7, hi=700)), (0, .8, g('impact_soft_heavy_003', 1.8)), (0, .5, g('footstep_snow_002', .6)), (.06, .5, g('footstep_grass_003', .7)), (.13, .6, g('impact_soft_medium_003', 1.2)), (.14, .4, g('footstep_snow_004', .8)), (.24, .25, g('cloth_2')))
# a small stone on a window pane: hard and short, the pane answers, and the stone drops on the shingles
V['pebble'] = mix(.9, (0, 1., g('impact_glass_light_001', 1.15)), (0, .45, g('impact_glass_medium_003', 1.25)), (0, .35, g('impact_generic_light_002', 1.5)), (.33, .16, g('footstep_concrete_001', 1.7)), (.45, .10, g('footstep_concrete_002', 1.9)), (.52, .06, g('footstep_concrete_003', 2.0)))
if __name__ == '__main__':
    O = os.path.dirname(os.path.abspath(__file__)) + '/../../game/assets/sound'; os.makedirs(O, exist_ok=True); lv = lambda x: 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(int(.1 * sr)) / (.1 * sr), 'same')).max() + 1e-9)
    for k, x in V.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        e = np.sqrt(np.convolve(x * x, np.ones(int(.12 * sr)) / (.12 * sr), 'same')).max(); x = np.tanh(x / e * .12 * 1.1) / 1.1; print(k, 'loud', round(lv(x), 1), 'on a phone', round(lv(above(x, 400, 8)), 1))            # all equally loud
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', '-map_metadata', '-1', f'{O}/{k}.mp3'], input=x.astype('<f4').tobytes(), check=True)
    json.dump(list(V), open(O + '/list.json', 'w'))
