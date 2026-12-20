"""DRAMA mix for the broken safety line: score + SFX lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=126, seed=909); S, C = A.S, A.C; SNAP, THROW, HUSH, TI = A.SNAP, A.THROW, A.HUSH, A.TI; END = d.dur; i = lambda t: int(t * SR)
d.score(levels=[(0, 1), (S[1] - .01, .95), (S[1], .2), (SNAP, .25), (C[1][2], .45), (S[2], .7), (S[3], .9), (S[4] - .05, 1), (S[4], .5), (C[4][1], .35), (S[5], .55), (C[5][2], .75), (S[6], .9), (S[7], 1)], silence=(HUSH, TI - .03), hit=TI, resolve=S[8] + .05, root=40)
d.mus[i(S[1] - .02):i(SNAP)] *= .15; d.mus[i(SNAP + .1):i(C[1][2])] *= .35                # calm second, the snap, then almost nothing: "No sound."
d.impact(SNAP, .85); d.impact(C[4][1] + .75, .55); d.impact(THROW, .6); d.impact(C[8][3] + .28, .75); d.impact(C[9][2] + .35, .8); d.riser(SNAP, 1.0, .2); d.riser(HUSH, 1.7, .3); d.riser(C[8][3] + .25, 1.6, .2)
# breathing inside the helmet, all along
def breath(a, b, per, g):
    k, inn = a, True
    while k < b - .2:
        L = per * (.42 if inn else .5); t, e = d.seg(k, min(b, k + L), L * .4, L * .45); f = [500, 2600] if inn else [260, 1500]
        d.put(d.sfx, filt(d.noise(len(t)), f, "band") * e, k, g * (.8 if inn else 1)); k += per * .5; inn = not inn
breath(0, S[1], .8, .3); breath(S[1], SNAP, 1.7, .25); breath(SNAP + .5, S[3], 1.0, .32); breath(S[3], S[4], .75, .32); breath(S[4], S[6], 1.5, .34); breath(S[6], HUSH, .8, .34); breath(HUSH + .1, TI, 1.5, .55); breath(S[8], S[9], 1.5, .34); breath(S[9], END, 1.15, .34)
# suit alarm
d.alarm(.05, S[1], f=(932, 698), g=.07); d.alarm(C[3][2] + .7, S[4], f=(932, 698), g=.08); d.beeps(S[6], HUSH, 2, 8, 1650, .07); d.beeps(S[9] + .2, END - .3, 1.2, 2.2, 1650, .05)
# frame 1: whipping line, tumbling
d.whoosh(.12, .5, .8, .5); d.creak(.05, .8, .15); d.whoosh(.7, .5, .6, -.5); d.whoosh(1.35, .7, .9, .3); d.rush(0, S[1], .22, .4); d.whoosh(1.8, .5, .7, -.4)
# the snap
t = np.arange(int(.9 * SR)) / SR; d.put(d.sfx, sum(np.sin(2 * np.pi * np.cumsum(f * (1 - .25 * np.clip(t * 4, 0, 1))) / SR) * np.exp(-t * q) for f, q in ((392, 7), (1180, 12), (2500, 20))) * .6 + d.noise(len(t)) * np.exp(-t * 90), SNAP, .5); d.clunk(SNAP, 1.0); d.whoosh(SNAP + .2, .4, .9, .4); d.creak(S[1] + .05, .35, .12)
d.heartbeat(C[1][1] - .1, S[2], 88, .55)
# kick, reach, swim
for k in range(7): d.whoosh(S[2] + .12 + k * .35, .32, .32, (-.5, .5)[k % 2])
for k in range(3): d.whoosh(C[2][2] + .2 + k * .48, .45, .45, (.5, -.5)[k % 2])
d.whoosh(C[3][0], .6, .4); d.whoosh(C[3][1], .6, .5, .3)
# jetpack coughs and dies
for q, L, g in ((C[3][2] + .55, .24, .9), (C[3][2] + .85, .15, .8), (C[3][2] + 1.1, .06, .5)):
    t, e = d.seg(q, q + L, .008, .07); d.put(d.sfx, filt(d.noise(len(t)), [400, 6500], "band") * e, q, g); d.clunk(q + L, .35)
for k in range(5): d.clunk(C[3][2] + 1.3 + k * .13, .28)
d.whoosh(S[4], .8, .6)
t, e = d.seg(S[4], S[7], 1.2, .6); d.put(d.sfx, filt(d.noise(len(t)), [90, 420], "band") * e * (.6 + .4 * np.sin(2 * np.pi * .19 * t)), S[4], .25)              # the big empty
t = np.arange(int(2.2 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * np.cumsum(180 * 2 ** (-t * .9)) / SR) * np.clip(t / .5, 0, 1) * np.clip((2.2 - t) / .8, 0, 1), C[4][1], .16)   # the sun dies
d.heartbeat(C[4][1] + 1.2, S[6], 80, .45)
# toolbox
d.clunk(C[5][0] + .95, .5); d.clunk(C[5][1] + .35, .6); d.clunk(C[5][1] + .5, .3)
for k in range(5): q = C[5][2] + .12 + k * .33; t = np.arange(int(.06 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * (1300 if k < 2 else 1750) * t) * np.exp(-t * 45), q, .13)
d.whoosh(S[6] + .25, .6, .4); t = np.arange(int(.2 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 22), C[6][1] - .22, .14); d.whoosh(C[6][1] + .7, 1.3, .6); d.heartbeat(S[6], HUSH, 126, .6); d.clunk(C[6][2] + .05, .3)
# throw, then only the breath
d.whoosh(THROW - .02, .5, 1.2); d.clunk(THROW + .02, .8)
for k in range(6): d.clunk(THROW + .16 + k * .06, .25 * .85 ** k)
d.whoosh(TI - .95, .9, .35)
d.clunk(TI, 1.2); d.clunk(TI + .12, .9); d.creak(TI + .05, .8, .25); d.radio(TI + .2, .2, .07)
for k in range(4): d.clunk(TI + .25 + k * .1, .25 * .8 ** k)
# the line, the cut, the window
d.creak(C[8][1] + .1, .6, .1); d.heartbeat(C[8][1], S[9], 84, .55); t = np.arange(int(.5 * SR)) / SR
for q in (C[8][3] + .26, C[8][3] + .34): d.put(d.sfx, (np.sin(2 * np.pi * 3100 * t) + .6 * np.sin(2 * np.pi * 4650 * t)) * np.exp(-t * 16) + d.noise(len(t)) * np.exp(-t * 120) * .7, q, .16)   # snip
t, e = d.seg(S[9], END, .5, .3); d.put(d.sfx, np.tanh(np.sin(2 * np.pi * 60 * t) * 2 + .4 * np.sin(2 * np.pi * 181 * t)) * e, S[9], .06)
d.creak(S[9] + .7, 1.2, .16); d.heartbeat(S[9] + .6, END, 104, .6)
for k in range(2): d.clunk(C[9][1] + .46 + k * .449, .9)                      # knock, knock
d.creak(C[9][2] + .02, .9, .2); t = np.arange(int(.5 * SR)) / SR
for q in (C[9][2] + .72, C[9][2] + .95): d.put(d.sfx, (np.sin(2 * np.pi * 3100 * t) + .6 * np.sin(2 * np.pi * 4650 * t)) * np.exp(-t * 16) + d.noise(len(t)) * np.exp(-t * 120) * .7, q, .2)
d.mix(music=.52)
