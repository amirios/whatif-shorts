"""DRAMA mix: score + crisis SFX, every hit lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=138, seed=40); S, C, KE = A.S, A.C, A.KE; TD = C[1][1] + .35; NM = C[3][1] + 1.3; END = d.dur
d.score(levels=[(0, .8), (S[1], .45), (TD, .7), (S[2], .9), (NM, 1), (KE, 1), (C[5][1], .75), (C[5][3], 1)], silence=(KE + .02, C[5][1] - .05), hit=C[5][1] - .05, resolve=S[7] + 1.2, root=37)
i = lambda t: int(t * SR)
a, b = i(C[6][1] + .12), i(S[7]); d.mus[a:b] *= np.geomspace(1, .03, b - a)[:, None]        # the world holds its breath after "Pull!"
d.mus[b:i(S[7] + 1.2)] *= .12; d.impact(S[7], 1.0); d.riser(C[6][1], 1.6, .3); d.impact(TD, .5); d.impact(NM, .45)
# aircraft
d.rotor(0, KE + .1, rate=12, fail_at=TD + .3, g=.42); d.rotor(KE + .1, S[7], rate=6.5, g=.16); d.rotor(S[7] + .1, S[7] + 2.6, rate=4, fail_at=S[7], g=.18); d.engine(0, KE, 88, 120, .05); d.engine(KE, KE + 1.0, 120, 34, .08)
d.alarm(0, S[1], g=.07); d.alarm(S[1] + .22, TD, f=(1250, 1250), rate=3, g=.06); d.alarm(S[2], KE, g=.065); d.beeps(S[3] + .4, NM, 3, 16, 1900, .06); d.beeps(C[5][3], S[7] - .1, 3, 14, 1500, .05)
# s1: light, tail rotor, pilot
d.clunk(S[1] + .22, .4); d.clunk(TD, .9); d.glass(TD + .03, .16); d.creak(TD + .2, 1.3, .16); d.whoosh(TD + .3, .5, .5, .6); d.creak(C[1][2] + .5, .9, .05)
# spin: one whoosh per turn
for k in range(14):
    t = S[2] + .2 + sum(.62 * .86 ** j for j in range(k))
    if t < S[3]: d.whoosh(t, .5, .4, (-.7, .7)[k % 2])
for k in range(5): d.whoosh(S[4] + .2 + k * .42, .5, .36, (-.7, .7)[k % 2])
d.rush(0, S[1], .12, .16); d.rush(S[2], KE, .12, .28); d.rush(C[5][1], S[7] - .05, .08, .6)
# tower
d.whoosh(NM, .9, 1.1, .3); d.glass(NM + .02, .34); d.screech(NM - .05, .45, .1); d.clunk(NM, .7)
# lever, silence
d.clunk(KE, 1.0); d.whoosh(KE + .25, .9, .3)
# thunder follows each lightning flash
def thunder(t, g, delay=.18):
    n = int(2.6 * SR); u = np.arange(n) / SR; x = np.stack([filt(d.noise(n), [35, 420], "band") for _ in (0, 1)], 1) * (np.exp(-u * 1.5) * (1 + .6 * np.sin(2 * np.pi * 2.3 * u)) * np.clip(u / .02, 0, 1))[:, None]
    x[:, 0] += filt(d.noise(n), [600, 4000], "band") * np.exp(-u * 16) * .5; d.put(d.sfx, x, t + delay, g)
for t, g in ((.25, .35), (C[2][2] + .1, .3), (C[2][4] + .02, .6), (C[5][0] + .35, .45), (C[6][1] + .15, .4), (C[7][1] + .9, .4), (C[8][2] + .42, .95)): thunder(t, g)
# the crash, then rain on the cabin
d.crash(S[7], 1.0); d.screech(S[7] + .12, .7, .1); d.creak(S[7] + .9, 1.6, .16); d.heartbeat(S[7] + .6, S[8] + .3, 82, .55)
t, e = d.seg(S[7], END, .6, .1); r = np.stack([filt(d.noise(len(t)), [900, 6500], "band") for _ in (0, 1)], 1) * .035; r *= (1 + 2.2 * (d.rng.random(len(t)) < .0009) * 6)[:, None]; d.put(d.sfx, r * e[:, None], S[7])
for k in range(5): d.beeps(S[7] + 1.4 + k * .9, S[7] + 1.46 + k * .9, 3, 3, 1100, .03)
# radio
d.radio(C[8][1] - .28, .3, .16); d.radio(C[8][2] - .2, .22, .16); d.clunk(C[8][1] - .3, .25)
# the figure: closer
thunder(END - .82, 1.3, .0); d.impact(END - .82, .9); t, e = d.seg(END - .82, END, .005, .05); d.put(d.sfx, np.tanh(sum(np.sin(2 * np.pi * f * t) for f in (622, 659, 932, 1245))) * e * np.exp(-t * 1.5), END - .82, .16)
d.mix(music=.52)
