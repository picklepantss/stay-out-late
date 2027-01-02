"""more.py : who people are, in how they stand, talk and walk. recordings of Microsoft Rocketbox (MIT) again, added by add.py. (name, recording, from, to)"""
SAY = dict(m=dict(talkC='gestic_talk_cool', talkQ='gestic_talk_self_assured_02', talkZ='gestic_talk_excited_02', talkM='moderate_01', talkB='gestic_talk_angry_02'), f=dict(talkC='gestic_talk_cool', talkQ='gestic_talk_self-assured_02', talkZ='gestic_talk_excited_02', talkV='gestic_talk_neutral_04', talkW='gestic_talk_neutral_05'))
BE = dict(m=dict(hips=('idle_angry_01', 12.0, 20.4), hearX=('gestic_listen_excited_01',), nerv=('idle_nervous_03',), look4=('idle_neutral_04',), look5=('idle_neutral_05',), sad=('gestic_listen_sad_01',)), f=dict(hip1=('idle_angry_01', 8.6, 21.4), hearX=('gestic_listen_excited_01',), look4=('idle_neutral_04',), look5=('idle_neutral_05',), nerv=('idle_nervous_03',)))
DO = dict(m=dict(loosen='idle_shake_arms_01', neck='idle_roll_head_01', dust='idle_dust_01', glasses='idle_touch_face_01', palm='idle_touch_face_02', legs='idle_shake_leg_01', yawn='idle_yawn_01', cheer2='cheer_02', cheer5='cheer_05', clap='claphands_01', dance='dancing_silly', wave2='wave_02', round='idle_look_around_03'), f=dict(nail='idle_finger_nail_01', foot='idle_move_leg_01', cheek='idle_touch_face_01', stretch='idle_stretch_arms_01', legs='idle_shake_leg_01', laugh3='gestic_laugh_extreme', clap='claphands_01', cheer2='cheer_02', round='idle_look_around_01'))
GAIT = dict(m=['walk_cool_02', 'walk_funny_01', 'run_funny_02'], f=['walk_self-assured', 'walk_cool_01', 'run_funny_01'])
# out of a seat and into one, down on the heels and up again, and somebody who writes on what he holds. 0: counted from where the hips are at the beginning, -1: from where they are at the end (that is the middle of the seat)
CHANGE = dict(m=dict(rise=('sit_stand_up_chair_01', .2, 2.05, 0), down=('sit_down_chair_01', .1, 2.3, -1), crin=('crouch_in', .8, 2.8, 0), crout=('crouch_out', .95, 2.95, 0), note=('documents_note', 3.2, 8.6, 0)), f=dict(rise=('sit_stand_up_chair_01', .7, 2.95, 0), down=('sit_down_chair_01', .9, 4.2, -1), crin=('crouch_in', .3, 2.3, 0), crout=('crouch_out', .15, 2.1, 0)))
def change(P):
    for s in 'mf': [P.clip(f'{s}_{k}', f'{s}_{n}', a, b, loop=0, fps=20, zero=z) for k, (n, a, b, z) in CHANGE[s].items()]
def names(): return [s + '_' + k for s in 'mf' for T in (SAY, BE, DO) for k in T[s]]
def fill(P):
    for s in 'mf':
        for k, n in SAY[s].items(): P.clip(f'{s}_{k}', f'{s}_{n}', fps=15, beats=True)
        for k, (n, *ab) in BE[s].items(): P.clip(f'{s}_{k}', f'{s}_{n}', *ab, fps=10, loop=0 if ab else 1)
        for k, n in DO[s].items(): P.clip(f'{s}_{k}', f'{s}_{n}', fps=15, loop=0)
        for n in GAIT[s]:
            if f'{s}_{n}' not in P.w: P.gait(f'{s}_{n}', f'{s}_{n}')
