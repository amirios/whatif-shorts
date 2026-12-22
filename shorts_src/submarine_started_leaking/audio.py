"""DRAMA mix for the leaking submarine: score + SFX lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=118, seed=4242); S, C = A.S, A.C; PULL, HUSH, TI = A.PULL, A.HUSH, A.TI; END = d.dur; i = lambda t: int(t * SR)
d.score(levels=[(0, 1), (S[1] - .01, .95), (S[1], .22), (C[1][1], .3), (S[2], .55), (C[2][1] + .3, .8), (S[3], .85), (S[4], .9), (S[5], .65), (S[6], .85), (S[7], 1)], silence=(HUSH, TI - .03), hit=TI, resolve=S[8] + .05, root=36)
d.mus[i(S[1] - .02):i(C[1][1])] *= .3                                        # the calm "before": almost no music
def band(a, b, f, g, mod=0, rate=3.0, fin=.05, fout=.15, pan=0):
    t, e = d.seg(a, b, fin, fout); x = filt(d.noise(len(t)), f, "band") * e * (1 + mod * np.sin(2 * np.pi * rate * t + 3 * filt(d.noise(len(t)), 3))); d.put(d.sfx, x, a, g, pan)
def jet(a, b, g, fin=.04): band(a, b, [700, 7500], g, .25, 9, fin); band(a, b, [90, 500], g * .9, .3, 5, fin)
def ping(a, g=.12, f=1180):
    t = np.arange(int(1.6 * SR)) / SR; x = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) * np.clip(t / .004, 0, 1); d.put(d.sfx, d.verb(np.repeat(x[:, None], 2, 1), .5), a, g)
def plip(a, g=.25):
    t = np.arange(int(.18 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-t * 14) + 500) / SR) * np.exp(-t * 26), a, g)
def motor(a, b, die=None, g=.12):
    t, e = d.seg(a, b, .3, .3); f = np.full(len(t), 48.0)
    if die is not None: u = np.clip((t + a - die) / 1.2, 0, 1); f = 48 * (1 - .7 * u); e = e * (1 - u) ** 1.5
    p = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * p * h) / h for h in (1, 2, 3, 5, 8)) + .3 * filt(d.noise(len(t)), [200, 900], "band"); d.put(d.sfx, x * e, a, g)
def gull(a, g=.06, pan=0):
    t = np.arange(int(.5 * SR)) / SR; f = 1700 - 700 * t / .5 + 120 * np.sin(2 * np.pi * 18 * t); d.put(d.sfx, np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * np.sin(np.pi * t / .5) ** .6, a, g, pan)
def groan(a, L, g):
    t, e = d.seg(a, a + L, .2, .5); f = 62 * (1 + .25 * np.sin(2 * np.pi * .7 * t)); x = (np.cumsum(f) / SR % 1) * 2 - 1; d.put(d.sfx, d.verb(np.repeat((filt(x, [60, 900], "band") * e)[:, None], 2, 1), .4), a, g)
# ---- s0: frame 1 is the crisis
d.alarm(.02, S[1] - .02, f=(880, 660), g=.08); jet(0, S[1] - .02, .3, .01); d.creak(.3, 1.2, .2); groan(.1, 1.6, .25); ping(.05, .08)
d.whoosh(1.25, .5, .5, .4); d.clunk(S[1] - .03, .5); d.impact(S[1] - .04, .4)
# ---- s1: 300 m, calm: pings, motor hum, the hiss, the drip
for k in range(3): ping(S[1] + .15 + k * 1.55, .11)
motor(S[1], C[3][2] + 1.8, die=C[3][2] + .3, g=.11)
band(C[1][1] - .05, S[2], [2800, 9000], .12, .2, 6, .3, .1)
plip(C[1][2] + .62, .35); d.clunk(C[1][2] + .64, .15); d.heartbeat(C[1][2] + .2, S[2] + .4, 92, .45)
# ---- s2: the rag, the blast
band(S[2] + .05, S[2] + .6, [400, 3000], .18, .4, 12); jet(S[2] + .2, C[2][1] + .3, .14, .3)
jet(C[2][1] + .3, TI, .3, .01); d.impact(C[2][1] + .3, .7); d.whoosh(C[2][1] + .45, .6, .7, -.5); d.clunk(C[2][1] + .32, .4); d.alarm(C[2][1] + .35, S[4], f=(880, 660), g=.07)
# ---- s3: flicker buzz, water at the ankles, the motor dies
t, e = d.seg(S[3] - .02, C[3][1]); buzz = np.tanh(np.sin(2 * np.pi * 100 * t) * 3) * (np.repeat(d.rng.random(int(len(t) / 1600) + 1) > .5, 1600)[:len(t)]) * e; d.put(d.sfx, filt(buzz, [100, 4000], "band"), S[3] - .02, .1)
band(C[3][1] - .1, TI, [120, 900], .16, .5, .7, .4, .2); d.clunk(C[3][2] + .2, .5); d.clunk(C[3][2] + .33, .45); d.clunk(C[3][2] + .48, .3)
# ---- s4: sinking
groan(S[4], 2.6, .32); d.creak(C[4][1] - .1, 1.0, .22); d.creak(C[4][2], 1.2, .25); d.whoosh(S[4] + .1, .8, .5); d.beeps(S[4] + .2, S[5] + .3, 2, 7, 1650, .07); d.heartbeat(S[4] + .3, S[6], 104, .5)
# ---- s5: the lever, the rescue radio
d.clunk(C[5][0] + .75, .5); d.creak(C[5][1] + .2, .8, .12); d.radio(C[5][2] - .1, .35, .12); ping(C[5][2] + .4, .06, 880); d.radio(C[5][2] + .9, .2, .1)
# ---- s6: the hull groans, two more leaks, heartbeat
groan(S[6] + .05, 1.6, .5); d.impact(S[6] + .1, .55); d.creak(S[6] + .2, 1.4, .3); jet(S[6] + .15, TI, .14, .02); d.clunk(S[6] + .3, .35); d.heartbeat(S[6] + .3, HUSH, 128, .65); d.beeps(S[6], HUSH, 5, 12, 1650, .07)
# ---- s7: you pull it: air blast, then only bubbles + heartbeat, then the breach
d.clunk(PULL, 1.0); d.clunk(PULL + .05, .6); d.impact(PULL, .8); band(PULL, HUSH + .1, [60, 2500], .9, .2, 4, .01, .3); band(PULL, HUSH + .1, [2500, 9000], .35, .2, 6, .01, .3); d.rush(PULL + .2, HUSH + .1, .3, .6)
for k in range(46):
    q = PULL + .2 + k * (TI - PULL - .3) / 46 + d.rng.uniform(0, .05); tt = np.arange(int(.06 * SR)) / SR; f0 = d.rng.uniform(300, 900); d.put(d.sfx, np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * tt / .06)) / SR) * np.exp(-tt * 50), q, .08 if q < HUSH else .035, d.rng.uniform(-.6, .6))
d.whoosh(TI - .25, .6, .5); d.impact(TI, 1.0); band(TI, TI + 1.4, [150, 6000], .9, .3, 8, .005, 1.0); band(TI + .1, TI + 2.0, [2000, 9000], .3, .3, 10, .05, 1.2)
for k in range(14): plip(TI + .7 + k * .37 + d.rng.uniform(0, .2), .12)
# ---- s8: the surface: waves, gulls, a far ship horn; then the hole, the tooth
band(TI + .2, END, [100, 1400], .18, .6, .35, .8, .5)
for q, p in ((S[8] + .4, -.5), (S[8] + 1.1, .4), (S[8] + 2.6, -.2), (C[8][2] + .5, .6), (S[9] + .6, -.4)): gull(q, .07, p)
t, e = d.seg(C[8][1] + .1, C[8][1] + 1.9, .3, .6); d.put(d.sfx, filt(np.tanh(sum(np.sin(2 * np.pi * 98 * h * t) / h for h in (1, 2, 3)) * 1.5), 900) * e, C[8][1] + .1, .07)
d.creak(C[8][3] + .1, .9, .12); d.impact(C[8][4] + .1, .55); d.heartbeat(C[8][3], END, 84, .5)
# ---- s9: the sonar says it's coming up
k = S[9] + .05
while k < END - .6: ping(k, .1 + .05 * (k - S[9]) / (END - S[9])); k += max(.32, .9 - .18 * (k - S[9]))
groan(C[9][1] - .2, 2.2, .3); d.whoosh(C[9][1] + .2, 1.0, .4); d.riser(C[9][2] + .2, 1.2, .2)
d.mix(music=.5)
