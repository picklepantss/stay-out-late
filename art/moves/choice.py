"""which recordings are in the game, and what they are called there. f…: hers, m…: his"""
STAND = dict(idle6='idle_neutral_06', idle7='idle_neutral_07', idle8='idle_neutral_08', idle9='idle_neutral_09', wait1='idle_waiting_01', wait2='idle_waiting_02', calm='idle_breathe_02',
             hear1='gestic_listen_neutral_01', hear2='gestic_listen_neutral_02', hear3='gestic_listen_neutral_03', hearR='gestic_listen_relaxed_01', hearN='gestic_listen_nervous_01', hearA='gestic_listen_angry_01', hearS='gestic_listen_self-assured_01',
             tense1='idle_nervous_01', tense2='idle_nervous_02', sit1='sit_chair_idle_neutral_02', sit2='sit_chair_idle_relaxed_01', sitB='sit_chair_breathe_01')
# hers called 'relaxed' is somebody talking with both hands, which looks odd on a girl who says nothing: she listens like this instead
HERS = dict(hearR='gestic_listen_sad_01')
TALK = dict(talk1='gestic_talk_neutral_01', talk2='gestic_talk_neutral_02', talk3='gestic_talk_neutral_03', talk4='gestic_talk_neutral_04', talkR='gestic_talk_relaxed_01', talkS='gestic_talk_relaxed_02', talkX='gestic_talk_excited_01', talkN='gestic_talk_nervous_01', talkP='gestic_talk_self-assured_01', talkA='gestic_talk_angry_01')
ONCE = dict(laugh1='gestic_laugh_low', laugh2='gestic_laugh_loud', shrug1='gestic_shrug_01', shrug2='gestic_shrug_02', think='gestic_thoughtful_01', hair='idle_touch_hair_01', scratch='idle_scratch_head_01', crouch='crouch_in')
GAIT = dict(f=['walk_slow_01', 'walk_stroll_01', 'walk_neutral_01', 'walk_neutral', 'walk_fast_01', 'walk_fast_02', 'run_slow_01', 'run_neutral', 'run_fast_01'], m=['walk_slow_01', 'walk_neutral_01', 'walk_cool_01', 'walk_neutral', 'walk_neutral_02', 'walk_fast_01', 'walk_fast_02', 'run_slow_01', 'run_neutral', 'run_fast_01'])
def fill(P, sexes='fm'):
    import os, pack
    for s in sexes:
        has = lambda n: os.path.exists(pack.RB + f'{s}_{n}.npz') and f'{s}_{n}' or (os.path.exists(pack.RB + f'{s}_{n.replace("-", "_")}.npz') and f'{s}_{n.replace("-", "_")}')
        for D, o in ((STAND, dict(fps=10)), (TALK, dict(fps=15, beats=True)), (ONCE, dict(fps=15, loop=0))):
            for k, n in {**D, **{k: n for k, n in (HERS.items() if s == 'f' else ()) if k in D}}.items():
                if has(n): P.clip(s + '_' + k, has(n), **o)
                else: print('none for', s, k)
        for n in GAIT[s]: P.gait(f'{s}_{n}', f'{s}_{n}')
