"""DRAMA mix for the falling elevator: score + SFX lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=140, seed=131); S, C = A.S, A.C; TB, BR, STOPT, TSM, TI, TC = A.TB, A.BR, A.STOPT, A.TSM, A.TI, A.TC; END = d.dur; i = lambda t: int(t * SR)
d.score(levels=[(0, .9), (S[1] - .01, .9), (S[1], .25), (TB, .3), (C[1][2], .6), (S[2], .85), (C[2][3], 1), (S[3], .95), (BR, 1), (STOPT, 1), (STOPT + .1, .25), (S[5], .35), (S[6], .6), (C[6][1], .8), (S[7], 1)], silence=(TSM, TI - .03), hit=TI, resolve=S[8] + .05, root=41)
d.mus[i(S[1] - .02):i(TB)] *= .12; d.mus[i(STOPT):i(STOPT + .5)] *= np.linspace(.15, 1, i(STOPT + .5) - i(STOPT))[:, None]   # a calm second before the bang; a hole when it stops
d.impact(TB, .9); d.impact(BR, .8); d.impact(STOPT, .75); d.impact(C[5][1], .3); d.impact(C[6][1], .45); d.impact(C[6][2] + .35, .4); d.riser(BR, 1.3, .25); d.riser(TSM, 1.6, .3)
# falling: wind, alarm, rails whistling past
for a, b, g0, g1 in ((0, S[1], .3, .45), (TB + .15, BR, .08, .55), (BR, STOPT, .5, .12), (TI, TC, .3, .6)): d.rush(a, b, g0, g1)
d.alarm(.05, S[1], f=(880, 660), g=.08); d.alarm(C[1][1] + .15, BR, f=(880, 660), g=.08); d.alarm(BR, STOPT, f=(880, 660), g=.06); d.alarm(S[6] + .45, TSM, f=(880, 660), g=.07)
for k in range(10): d.whoosh(S[2] + .15 + k * .47, .3, .35, (-.6, .6)[k % 2])
# frame 1 crisis + cable
d.clunk(.02, 1.0); d.glass(.03, .3); d.creak(.3, 1.0, .2); d.whoosh(1.55, .6, .8, -.5); d.clunk(1.6, .7)
for k in range(5): d.whoosh(1.75 + k * .2, .22, .35, (-.7, .7)[k % 2])
# 80th floor: ding, hum, then the bang
t = np.arange(int(1.1 * SR)) / SR; d.put(d.sfx, (np.sin(2 * np.pi * 1318 * t) + .4 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4), S[1] + .0, .12)
d.crash(TB, .9); d.clunk(TB + .09, .9); d.clunk(TB + .17, .7); d.whoosh(TB + .3, .5, .8, .5); d.creak(TB + .25, 1.1, .2); d.radio(C[1][1] + .02, .25, .12); d.radio(C[1][1] + .35, .15, .08)
d.heartbeat(C[1][2], S[2], 120, .5); d.whoosh(C[1][2] + .5, 1.2, .4)
# buttons
for k in range(11):
    q = C[2][4] + .12 + k * .1; t = np.arange(int(.07 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * (1200 + 70 * (k % 4)) * t) * np.exp(-t * 45), q, .16); d.clunk(q, .12)
d.radio(C[2][5] + .1, .4, .14); d.clunk(C[2][5] + .1, .7)
for k in range(4): d.clunk(C[2][5] + .25 + k * .16, .4)
# brake: steel on steel, everything drops to the floor
d.clunk(BR, 1.2); d.glass(BR + .03, .35)
for k in range(9): d.clunk(BR + .27 + k * .035 + d.rng.uniform(0, .03), .35 * d.rng.uniform(.4, 1))
t, e = d.seg(BR, STOPT, .03, .06); u = t / t[-1]; f = (1500 - 700 * u) * (1 + .03 * filt(d.noise(len(t)), 60) * 8); x = sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR) / (1 + k) for k, r in enumerate((1, 1.51, 2.27, 3.1)))
d.put(d.sfx, (x * .28 + filt(d.noise(len(t)), [1500, 7000], "band") * .75) * e * (.8 + .2 * np.sin(2 * np.pi * 27 * t)), BR, .3)
t, e = d.seg(BR, STOPT, .05, .1); d.put(d.sfx, filt(d.noise(len(t)), [60, 420], "band") * e * 2.2, BR, .5)
# stop: groans, dangling handset, doors
d.clunk(STOPT, 1.2); d.creak(STOPT + .4, 1.4, .22); d.creak(C[4][1] + .8, 1.2, .16); d.heartbeat(STOPT + .5, S[6], 92, .55)
for k in range(5): d.radio(STOPT + .7 + k * .9, .07, .05)
d.creak(S[5] + .1, .8, .2)
t, e = d.seg(C[5][0] + .5, C[5][0] + 1.1, .05, .15); d.put(d.sfx, filt(d.noise(len(t)), [200, 1500], "band") * e, C[5][0] + .5, .35); d.clunk(C[5][0] + 1.08, .8)
# the brake slips, inch by inch
for q, g in ((S[6] + .5, 1), (C[6][1], .9), (C[6][2] + .35, .8), (S[7] + .3, .8)): d.clunk(q, g); d.screech(q - .02, .4, .16); d.creak(q + .1, .7, .22)
d.beeps(S[6] + .5, TSM, 3, 13, 1700, .07); d.heartbeat(S[6], TSM, 130, .6)
for k in range(4): d.clunk(S[7] + .08 + k * .24, .3)
# silence, then it lets go and falls twelve floors
d.creak(TSM + .5, .75, .16); d.clunk(TI, 1.3); d.whoosh(TI + .12, .4, 1.0); d.screech(TI + .05, .9, .14); d.crash(TC, 1.0); d.impact(TC + .02, .8)
for k in range(7): d.clunk(TC + .25 + k * .13 + d.rng.uniform(0, .08), .3 * .8 ** k)
t, e = d.seg(S[8], C[9][1], 1.0, .6); d.put(d.sfx, filt(d.noise(len(t)), [180, 700], "band") * e * (.6 + .4 * np.sin(2 * np.pi * .23 * t)), S[8], .1)          # wind in the open shaft
d.heartbeat(S[8] + .3, C[8][2], 88, .5)
for k in (2, 3): t = np.arange(int(.9 * SR)) / SR; d.put(d.sfx, (np.sin(2 * np.pi * (1046, 1174)[k - 2] * t) + .3 * np.sin(2 * np.pi * 2 * (1046, 1174)[k - 2] * t)) * np.exp(-t * 5), C[8][k] + .02, .13)
# floor 13: plaque, lights one by one, the door
d.impact(S[9] + .45, .5)
for k in range(5):
    q = C[9][1] + .35 + k * .26; d.clunk(q, .75); t, e = d.seg(q, END, .02, .3); d.put(d.sfx, np.tanh(np.sin(2 * np.pi * 120 * t) * 2) * e, q, .012)
d.creak(C[9][2] - .1, 1.5, .24); d.heartbeat(C[9][2], END, 112, .6); d.impact(C[9][3] + .25, .8); d.clunk(C[9][3] + .5, .4)
d.mix(music=.5)
