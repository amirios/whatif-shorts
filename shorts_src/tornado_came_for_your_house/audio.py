"""DRAMA mix for the tornado: score + storm SFX lined up with the picture (see template/drama_audio.py)."""
from drama_audio import *
import alt as A
d = Drama(bpm=126, seed=7311); S, C = A.S, A.C; DIVE, HUSH, TI = A.DIVE, A.HUSH, A.TI; END = d.dur; i = lambda t: int(t * SR)
d.score(levels=[(0, 1), (S[1] - .01, .95), (S[1], .35), (S[2], .55), (C[2][1], .7), (S[3], .8), (S[4], .7), (S[5], .95), (S[6], 1)], silence=(HUSH, TI - .03), hit=TI, resolve=S[7] + .2, root=40)
def band(a, b, f, g, mod=0, rate=3.0, fin=.05, fout=.15, pan=0):
    t, e = d.seg(a, b, fin, fout); x = filt(d.noise(len(t)), f, "band") * e * (1 + mod * np.sin(2 * np.pi * rate * t + 3 * filt(d.noise(len(t)), 3))); d.put(d.sfx, x, a, g, pan)
def ramp(a, b, f, g0, g1, mod=.3, rate=2.0):        # a noise band whose level ramps from g0 to g1
    t, e = d.seg(a, b, .2, .3); u = t / t[-1]; x = filt(d.noise(len(t)), f, "band") * e * (g0 + (g1 - g0) * u ** 1.6) * (1 + mod * np.sin(2 * np.pi * rate * t + 4 * filt(d.noise(len(t)), 2))); d.put(d.sfx, np.stack([x, np.roll(x, 900)], 1), a, 1.0)
def thunder(a, g=.5, far=1.0):
    t = np.arange(int(3.5 * SR)) / SR; x = filt(d.noise(len(t)), 160 if far > .5 else 420) * (np.exp(-t * 1.1) * (1 + .8 * np.sin(2 * np.pi * 3.3 * t) * np.exp(-t))) + filt(d.noise(len(t)), 2400) * np.exp(-t * 18) * (1 - far) * 1.5
    d.put(d.sfx, d.verb(np.repeat(np.tanh(x * 1.6)[:, None], 2, 1), .5), a, g)
def alert(a, b, g=.11):                               # phone emergency tone (generic two-tone, not the broadcast one)
    t, e = d.seg(a, b, .01, .05); q = np.where((t * 4) % 1 < .5, 1046, 784); gate = ((t * 4) % .5 < .42); d.put(d.sfx, np.tanh(np.sin(2 * np.pi * np.cumsum(q) / SR) * 1.5) * e * gate, a, g, .2)
def hail(a, b, rate, g=.12):
    k = a
    while k < b:
        tt = np.arange(int(.03 * SR)) / SR; f0 = d.rng.uniform(2500, 6000); d.put(d.sfx, (np.sin(2 * np.pi * f0 * tt) + d.noise(len(tt)) * .6) * np.exp(-tt * 160), k, g * d.rng.uniform(.4, 1), d.rng.uniform(-.7, .7)); k += d.rng.exponential(1 / rate)
def chirp(a, g=.06, pan=0):
    for k in range(d.rng.integers(2, 5)):
        t = np.arange(int(.09 * SR)) / SR; f = 3600 + 1400 * np.sin(np.pi * t / .09) + d.rng.uniform(-300, 300); d.put(d.sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .09), a + k * .13, g, pan)
def creakwood(a, g=.25):
    t = np.arange(int(.6 * SR)) / SR; f = 140 + 60 * np.sin(2 * np.pi * 3 * t); x = ((np.cumsum(f) / SR % 1) * 2 - 1) * np.exp(-t * 4); d.put(d.sfx, filt(x, [100, 1800], "band"), a, g)
# ---- the storm bed: rain + wind, rising; the freight-train roar from S5; dead stop at HUSH
ramp(0, HUSH, [900, 7000], .05, .12, .2, 1.3)                              # rain
ramp(0, HUSH, [120, 900], .06, .32, .5, .7)                                 # wind
ramp(S[4], HUSH, [30, 180], .05, .55, .3, 6.0)                              # the roar (freight train)
ramp(S[5], HUSH, [180, 700], .02, .25, .4, 9.0)
band(0, S[1] - .02, [30, 200], .35, .3, 6.0, .01, .05)                     # the hook is already loud
d.rush(0, S[1] - .02, .2, .4)
# ---- s0/s1: phone alert, thunder, TV
alert(.02, 1.6, .1); alert(S[1] + .02, C[1][1] - .1, .12)
for a in (.35, 1.7, S[1] + .9, C[2][0] + .15, C[2][2] + .6, S[3] + .9, C[3][2], S[4] + .5, S[5] + .3, C[5][1] + .4): thunder(a + .15, .45, .7)
t_, e_ = d.seg(C[1][1], S[3]); d.put(d.sfx, filt(np.sign(np.sin(2 * np.pi * 60 * t_)) * .2 + d.noise(len(t_)) * .3, [200, 3000], "band") * e_, C[1][1], .03)   # TV hum
d.beeps(C[1][1] + .05, C[1][1] + 1.0, 3, 3, 1050, .06)
# ---- s2: the funnel: low rumble swell, a whoosh on the zoom
d.whoosh(S[2] + .3, .8, .4); band(C[2][1], S[3], [40, 220], .25, .4, 4.0, .4, .3); d.riser(C[2][2] + .3, 1.6, .18)
# ---- s3: power dies (thunk + hum stops), hail, the crack, ears pop
d.clunk(S[3] + .05, .5); d.clunk(S[3] + .2, .25); hail(S[3], HUSH, 14, .1); d.glass(C[3][1] + .05, .55); d.impact(C[3][1] + .05, .35)
t_ = np.arange(int(.5 * SR)) / SR; d.put(d.sfx, np.sin(2 * np.pi * 70 * t_) * np.exp(-t_ * 9), C[3][2] + .25, .5)      # pop
d.heartbeat(C[3][2], S[4] + .4, 100, .4)
# ---- s4: back door (wind gust, swing set creak), bathroom (curtain rustle)
d.whoosh(S[4] + .1, .9, .5, .4); creakwood(S[4] + .7, .2); creakwood(S[4] + 1.4, .16); d.whoosh(C[4][1] + .05, .7, .45, -.4)
for k in range(6): d.whoosh(S[4] + .4 + k * .55, .4, .2, d.rng.uniform(-.8, .8))
# ---- s5: the freight train; the barn torn apart; five seconds; the choice (slow motion)
d.impact(S[5] + .02, .5); d.heartbeat(S[5], HUSH, 128, .6); d.beeps(C[5][1], HUSH, 2, 9, 1500, .06)
for k in range(10): creakwood(C[5][1] + .1 + k * .12, .22); d.clunk(C[5][1] + .2, .5); d.crash(C[5][1] + .35, .45)
for k in range(9): d.whoosh(S[5] + .2 + k * .35, .35, .3, d.rng.uniform(-.9, .9))
d.whoosh(C[5][2] + .02, .6, .5, .5); d.whoosh(C[5][2] + .5, .6, .5, -.5)
# ---- s6: dive, mattress, the roar peaks, then nothing
d.whoosh(S[6] + .3, .8, .6); d.clunk(DIVE, .7); d.impact(DIVE, .35); band(S[6] + .3, DIVE + .3, [200, 1200], .12, .3, 9, .1, .1)
for k in range(12): d.clunk(DIVE + .1 + k * .045, .1 * d.rng.uniform(.5, 1.2)); d.glass(DIVE + .3, .3); d.crash(DIVE + .45, .4)
t_, e_ = d.seg(HUSH, TI - .05, .02, .05); d.put(d.sfx, filt(d.noise(len(t_)), 120) * e_, HUSH, .07)   # pressure, almost nothing
d.impact(TI, 1.0); d.crash(TI + .05, .8); band(TI, TI + 2.6, [40, 2000], .55, .4, 7, .005, 2.2); d.glass(TI + .1, .4)
for k in range(10): d.clunk(TI + .5 + k * .2 + d.rng.uniform(0, .1), .12 * (1 - k / 10))
# ---- s7/s8: after: soft breeze, drips, birds, the meow
band(TI + 1.5, END, [200, 1500], .05, .5, .3, 1.5, 1.0)
for q, p in ((S[7] + 1.6, -.5), (C[7][2] + .3, .4), (C[7][3] + .2, -.2), (C[7][4] + .5, .6), (S[8] + .3, -.4), (C[8][2] + .9, .3)): chirp(q, .05, p)
d.heartbeat(C[7][4], S[8] + .3, 92, .45)
d.meow(C[8][1] - .3, .3); d.clunk(C[8][1] + .95, .25); d.meow(C[8][2] + .55, .26); d.meow(C[8][3] + 1.2, .2)
d.mix(music=.5)
