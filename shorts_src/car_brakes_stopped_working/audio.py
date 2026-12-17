"""DRAMA mix for the runaway car: score + SFX, every hit lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=150, seed=77); S, C = A.S, A.C; TI, TSM, STOP, SNAP = A.TI, A.TSM, A.STOP, A.SNAP; END = d.dur
d.score(levels=[(0, .85), (S[1], .35), (C[1][2], .5), (S[2], .72), (C[2][4], .95), (S[3], 1), (S[4], .85), (SNAP, 1), (S[5], .8), (S[6], .95), (TSM, 1)], silence=(TSM, TI - .04), hit=TI - .02, resolve=C[8][0] - .1, root=40)
i = lambda t: int(t * SR)
d.mus[i(STOP):i(C[8][0] - .1)] *= .12; d.impact(STOP, .8); d.impact(C[1][2] + .28, .5); d.impact(C[3][2] - .3, .5); d.impact(SNAP, .55); d.impact(C[6][1], .35); d.impact(C[6][2], .45); d.riser(C[2][4] + .45, 1.5, .25)
# engine follows the speed; wind and tyres on the road
for a, b, f0, f1, g in ((0, S[1], 92, 108, .2), (S[1], C[2][2], 58, 78, .14), (C[2][2], S[3], 78, 112, .2), (S[3], C[4][0] + .38, 108, 98, .2), (C[4][0] + .38, SNAP, 150, 138, .26), (SNAP, TSM, 136, 170, .22), (TI, STOP, 150, 36, .22)): d.engine(a, b, f0, f1, g)
d.rush(0, S[1], .22, .34); d.rush(S[1], S[3], .07, .32); d.rush(S[3], TSM, .28, .42); d.rush(TI, STOP, .5, .1)
# crisis at frame 1
d.screech(.02, .8, .12); d.alarm(.3, .75, f=(392, 494), rate=.01, g=.16); d.whoosh(.74, .6, .8, -.7); d.screech(1.0, .7, .08)
# dashboard light, pedal to the floor, pumping
for k in range(3): d.beeps(C[1][0] + .12 + k * .42, C[1][0] + .17 + k * .42, 3, 3, 1500, .12)
d.clunk(C[1][1] + .55, .35); d.creak(C[1][1] + .3, .6, .08); d.clunk(C[1][2] + .3, 1.0)
for k in range(3): d.clunk(S[2] + .12 + k * .3, .5)
d.whoosh(C[2][1] + .35, .5, .5, .6)
# tunnel: lamps whip past, then the truck horn and the near miss
for k in range(9): d.whoosh(C[2][2] + .3 + k * .2, .22, .2, (-.5, .5)[k % 2])
t, e = d.seg(C[2][4] - .25, C[2][4] + .95, .03, .25); u = t - .75; f = np.where(u < 0, 1.0, .84); d.put(d.sfx, filt(np.tanh(sum(np.sin(2 * np.pi * np.cumsum(h * f) / SR) for h in (233, 277, 349, 466)) * .9), 2600) * e * np.exp(-np.abs(u) * 1.4), C[2][4] - .25, .42, -.3)
d.whoosh(C[2][4] + .5, .9, 1.2, -.6)
# curve: tyres scream, rail tears off
d.screech(S[3] + .25, 1.5, .2); d.screech(C[3][1] + .1, 1.6, .2); d.creak(C[3][2] - .75, 1.5, .3); d.clunk(C[3][2] - .3, 1); d.glass(C[3][2] - .28, .2)
for k in range(5): d.clunk(C[3][2] - .1 + k * .19, .55)
# gear, handbrake, cable
d.clunk(C[4][0] + .36, .8); d.screech(C[4][0] + .4, .5, .08); d.creak(C[4][1] + .4, .9, .22); d.screech(C[4][1] + .6, .8, .14); d.clunk(SNAP, 1.2); d.glass(SNAP + .02, .3); d.whoosh(SNAP + .12, .35, .6, .4)
# ramp
d.whoosh(S[5] + .75, .6, .7, -.6); d.whoosh(C[5][0] + .6, .5, .5, .6); d.alarm(S[6], TSM, f=(980, 740), g=.05); d.beeps(S[6], TSM, 3, 15, 1800, .06)
t, e = d.seg(C[6][1], TSM, .04, .1); d.put(d.sfx, filt(np.tanh((np.sin(2 * np.pi * 415 * t) + np.sin(2 * np.pi * 523 * t)) * 1.5) * ((t % .42) < .26), 2400) * e, C[6][1], .09)     # you lean on the horn
d.screech(S[7] + .1, .9, .16)
# slow motion: a low breath, then gravel
d.whoosh(TSM + .45, 1.2, .5, -.8)
t, e = d.seg(TI, STOP + .25, .02, .3); g = np.stack([filt(d.noise(len(t)), [300, 5200], "band") * (.55 + .45 * (d.rng.random(len(t)) < .02).astype(float)) for _ in (0, 1)], 1); r = np.interp(t, np.arange(0, t[-1] + .03, .025), d.rng.uniform(.4, 1, len(np.arange(0, t[-1] + .03, .025)))); d.put(d.sfx, g * (e * r)[:, None], TI, .75)
for k in range(8): d.clunk(TI + .08 + k * .1, .5 * d.rng.uniform(.5, 1))
d.crash(STOP - .18, .9); d.creak(STOP + .35, 1.5, .2); d.heartbeat(STOP + .3, C[8][1] + .2, 84, .5)
for k in range(6): q = STOP + .5 + k * .17 + d.rng.uniform(0, .1); d.clunk(q, .12)
# phone buzz
def buzz(at, L=.38, g=.2):
    t, e = d.seg(at, at + L, .02, .05); d.put(d.sfx, np.tanh(np.sin(2 * np.pi * 172 * t) * 3) * e * .5 + np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 11) * .22 + np.sin(2 * np.pi * 3136 * np.maximum(0, t - .1)) * np.exp(-np.maximum(0, t - .1) * 12) * (t > .1) * .22, at, g * 2)
buzz(C[8][1] + .12); buzz(C[8][1] + .62, .25, .12); buzz(C[9][2] + .22, .42, .28); d.impact(C[9][2] + .24, .8)
# the black car arrives, engine idles, door, footsteps
t, e = d.seg(S[9], END, .5, .3); d.put(d.sfx, filt(d.noise(len(t)), [400, 3000], "band") * e * np.clip(1 - t / 1.5, 0, 1), S[9], .3); d.engine(S[9], END, 46, 38, .12); d.clunk(S[9] + 1.42, .8); d.creak(S[9] + 1.45, .5, .12)
for k in range(4): d.clunk(C[9][1] - .05 + k * .52, .28 + .1 * k)
d.heartbeat(C[9][1], END, 108, .6); d.clunk(C[9][1] + .85, .25)
d.mix(music=.5)
