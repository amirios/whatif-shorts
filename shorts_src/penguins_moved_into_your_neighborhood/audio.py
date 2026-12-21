"""Penguins: playful calm music (pizzicato + soft keys) + snowy SFX, original synthesis.
Calm lo-fi music + room ambience + soft SFX, mixed under the voice -> mix.wav"""
import json, math, numpy as np, soundfile as sf

SR = 24000
sc = json.load(open("timing.json"))
t0 = 0
for s in sc:
    s["n"] = int(round(s["dur"] * 30)); s["start"] = t0; t0 += s["n"] / 30
DUR = t0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(1221)


def lp(x, k):  # cheap low-pass
    return np.convolve(x, np.ones(k) / k, mode="same")


def env_at(start, length, attack=0.01, decay=0.3):
    e = np.zeros(N)
    i0, n = int(start * SR), int(length * SR)
    if i0 >= N:
        return e
    n = min(n, N - i0)
    tt = np.arange(n) / SR
    e[i0:i0 + n] = np.minimum(1, tt / attack) * np.exp(-tt / decay)
    return e


def place(sig, start, out, gain=1.0):
    i0 = int(start * SR)
    if i0 >= N:
        return
    n = min(len(sig), N - i0)
    out[i0:i0 + n] += sig[:n] * gain


# ---------- music: lo-fi keys ----------
bpm = 92
beat = 60 / bpm
chords = [[43, 55, 59, 62], [40, 52, 55, 59], [36, 52, 55, 60], [38, 54, 57, 62]]  # G Em C D
mus = np.zeros(N)
bar = beat * 4
for b in range(int(DUR / bar) + 2):
    ch = chords[b % 4]
    for j, m in enumerate(ch):
        f = 440 * 2 ** ((m - 69) / 12)
        st = b * bar + j * 0.03
        L = bar + 0.5
        n = int(L * SR)
        tt = np.arange(n) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.1 * np.sin(6 * np.pi * f * tt))
        tone *= np.exp(-tt / 1.6) * np.minimum(1, tt / 0.02) * (1 + 0.15 * np.sin(2 * np.pi * 4.5 * tt))
        place(tone, st, mus, 0.18)
    # soft melody note on beat 3
    mel = [79, 76, 76, 78][b % 4]
    f = 440 * 2 ** ((mel - 69) / 12)
    tt = np.arange(int(1.2 * SR)) / SR
    place(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.6) * np.minimum(1, tt / 0.01), b * bar + beat * 2, mus, 0.12)
# drums: soft kick + brush
drum = np.zeros(N)
for k in range(int(DUR / beat) + 1):
    st = k * beat
    tt = np.arange(int(0.3 * SR)) / SR
    if k % 4 in (0, 2):
        place(np.sin(2 * np.pi * (50 + 50 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 12), st, drum, 0.5)
    if k % 4 in (1, 3):
        nz = rng.standard_normal(len(tt)) * np.exp(-tt * 25)
        place(nz - lp(nz, 8), st, drum, 0.08)
    nz = rng.standard_normal(int(0.08 * SR))
    place((nz - lp(nz, 4)) * np.exp(-np.arange(len(nz)) / SR * 60), st + beat / 2, drum, 0.03)
mus = lp(mus + drum, 5)
crackle = (rng.random(N) < 0.0006) * rng.standard_normal(N) * 0.25 + lp(rng.standard_normal(N), 30) * 0.02
mus = mus + crackle
mus *= np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)


S = {s["id"]: s for s in sc}
st = lambda k: S[k]["start"]
noise = rng.standard_normal(N)
sfx = np.zeros(N)
amb = np.zeros(N)

def meow(st, g=0.14):
    L = 0.7
    tt = np.arange(int(L * SR)) / SR
    f0 = 520 + 300 * np.sin(np.pi * tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 6))
    sig *= np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 4), st, sfx, g)

def whoosh(st, g=0.3, L=1.4):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place(lp(nz, 25) * np.sin(np.pi * tt / L) ** 2, st, sfx, g)

def chime(st, notes=(1318, 1568, 1976), g=0.05):
    for k, f in enumerate(notes):
        tt = np.arange(int(2.0 * SR)) / SR
        place(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.2), st + k * 0.18, sfx, g)

def beep(st, f=1800, L=0.09, g=0.04):
    tt = np.arange(int(L * SR)) / SR
    place(np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / L), st, sfx, g)

def chirp(st, g=0.03):
    L = 0.12; tt = np.arange(int(L * SR)) / SR
    f = 3200 + 1500 * np.sin(np.pi * tt / L)
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L), st, amb, g)

def buzz(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    e = np.minimum(1, tt / 1.0) * np.minimum(1, (tt[-1] - tt) / 0.5)
    sfx[i0:i1] += (np.sin(2 * np.pi * 180 * tt) * 0.5 + np.sign(np.sin(2 * np.pi * 360 * tt)) * 0.15) * e * g

def thump(st, g=0.25):
    tt = np.arange(int(0.25 * SR)) / SR
    place(np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 18), st, sfx, g)

def purr(a, b, g=0.06):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    e = np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt) / 0.8)
    rum = lp(rng.standard_normal(len(tt)), 40) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tt)) * (0.6 + 0.4 * (np.sin(2 * np.pi * 0.45 * tt) > 0))
    sfx[i0:i1] += rum / (np.abs(rum).max() + 1e-6) * e * g

def tick(st, g=0.02):
    tt = np.arange(int(0.03 * SR)) / SR
    place(np.sin(2 * np.pi * 2500 * tt) * np.exp(-tt * 200), st, sfx, g)

def small_meow(st, f=700, g=0.06):
    L = 0.45; tt = np.arange(int(L * SR)) / SR
    f0 = f + 250 * np.sin(np.pi * tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 5)) * np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 4), st, sfx, g)


def seg_env(a, b, f=0.4):
    e = np.zeros(N); i0, i1 = int(a * SR), min(N, int(b * SR)); n = i1 - i0
    if n > 0:
        tt = np.arange(n) / SR; e[i0:i1] = np.clip(tt / f, 0, 1) * np.clip((n / SR - tt) / f, 0, 1)
    return e
end = lambda k: S[k]["start"] + S[k]["n"] / 30
def rustle(a, b, g=0.06):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    nz = noise[i0:i1] - lp(noise[i0:i1], 6)
    e = (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * tt + 1) ** 2) * np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt) / 0.4)
    amb[i0:i1] += lp(nz, 3) * e * g
def creak(a, L=0.9, f=140, g=0.05):
    tt = np.arange(int(L * SR)) / SR
    ff = f * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * tt)) * (1 + 0.02 * rng.standard_normal(len(tt)))
    sig = np.sign(np.sin(2 * np.pi * np.cumsum(ff) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt))
    place(lp(sig, 12) * np.sin(np.pi * tt / L) ** 2, a, sfx, g)
def pop(a, g=0.04):
    tt = np.arange(int(0.06 * SR)) / SR
    place(np.sin(2 * np.pi * (900 + 1400 * np.exp(-tt * 60)) * tt) * np.exp(-tt * 70), a, sfx, g)
def horn(a, f0=620, f1=700, L=0.5, g=0.03):
    tt = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * tt / L
    sig = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR)
    place(lp(sig, 6) * np.minimum(1, tt / 0.03) * np.minimum(1, (L - tt) / 0.08), a, sfx, g)
def popper(a, g=0.3):
    tt = np.arange(int(0.5 * SR)) / SR; nz = rng.standard_normal(len(tt))
    place((nz - lp(nz, 3)) * np.exp(-tt * 18), a, sfx, g)
    thump(a, 0.25)
def boom(a, g=0.35):
    tt = np.arange(int(1.2 * SR)) / SR; nz = rng.standard_normal(len(tt))
    place(lp(nz, 60) * np.exp(-tt * 3) * 3 + np.sin(2 * np.pi * (45 + 30 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 4), a, sfx, g)
    for k in range(14): pop(a + 0.25 + rng.random() * 0.8, 0.02)
def dingdong(a, g=0.05):
    chime(a, (988,), g); chime(a + 0.35, (784,), g)
def crackle(a, b, g=0.03):
    i = slice(int(a * SR), min(N, int(b * SR))); n = i.stop - i.start
    amb[i] += (rng.random(n) < 0.002) * rng.standard_normal(n) * g * 4
def sq(f, tt):
    return np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt) * 0.5
def arp(a, notes, step=0.07, g=0.035, L=0.25):
    for k, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(int(L * SR)) / SR
        place(lp(np.sin(2 * np.pi * f * tt) + 0.3 * sq(f * 2, tt), 4) * np.minimum(1, tt / 0.004) * np.exp(-tt * 6), a + k * step, sfx, g)
# ================= animals-run-the-city SFX (all synthesised, original) =================
def rumble(a, b, g=0.25):
    amb[:] += lp(noise, 400) * g * seg_env(a, b, 0.4) * 6
def murmur(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = lp(noise[i0:i1], 20) - lp(noise[i0:i1], 80); tt = np.arange(i1 - i0) / SR
    amb[i0:i1] += nz * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * tt) * np.sin(2 * np.pi * 1.3 * tt)) * g * 6 * seg_env(a, b, 0.3)[i0:i1]
def coo(a, g=0.05):
    L = 0.55; tt = np.arange(int(L * SR)) / SR
    f = 330 + 60 * np.sin(np.pi * tt / L) - 40 * tt / L
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 18 * tt))
    place(lp(sig, 6) * np.sin(np.pi * tt / L) ** 1.5, a, sfx, g)
def quack(a, f=520, g=0.05):
    L = 0.17; tt = np.arange(int(L * SR)) / SR; ff = f * (1 - 0.25 * tt / L)
    ph = 2 * np.pi * np.cumsum(ff) / SR; sig = (ph / np.pi % 2 - 1) * 0.6 + np.sin(ph * 3) * 0.3
    place(lp(sig, 5) * np.minimum(1, tt / 0.01) * np.exp(-tt * 9), a, sfx, g)
def rustle_paper(a, L=0.5, g=0.07):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    e = (np.abs(np.sin(2 * np.pi * 9 * tt)) ** 3) * np.sin(np.pi * tt / L)
    place((nz - lp(nz, 3)) * e, a, sfx, g)
def hiss(a, L=0.8, g=0.08):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place(lp(nz - lp(nz, 2), 2) * np.exp(-tt * 3) * np.minimum(1, tt / 0.02), a, sfx, g)
def alarm(a, g=0.03):
    for k in range(3):
        for j in range(2): beep(a + k * 0.28 + j * 0.1, 2000, 0.07, g)
def claps(a, b, rate=40, g=0.03):
    k = a
    while k < b:
        L = 0.03; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
        place((nz - lp(nz, 3)) * np.exp(-tt * 160), k, amb, g * (0.5 + rng.random())); k += rng.exponential(1 / rate)
def cheer(a, b, g=0.06):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = lp(noise[i0:i1], 6) - lp(noise[i0:i1], 30); tt = np.arange(i1 - i0) / SR
    amb[i0:i1] += nz * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * tt)) * g * 4 * seg_env(a, b, 0.6)[i0:i1]
def typing(a, b, rate=11, g=0.025):
    k = a
    while k < b:
        tt = np.arange(int(0.025 * SR)) / SR; f = 2200 + rng.random() * 900
        place(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260) + rng.standard_normal(len(tt)) * np.exp(-tt * 300) * 0.4, k, sfx, g); k += rng.exponential(1 / rate)
def crickets(a, b, g=0.012):
    k = a
    while k < b:
        for j in range(3):
            tt = np.arange(int(0.03 * SR)) / SR; place(np.sin(2 * np.pi * 4300 * tt) * np.sin(np.pi * tt / 0.03), k + j * 0.045, amb, g)
        k += 0.55 + rng.random() * 0.5
def crunch(a, n=4, g=0.05):
    for k in range(n):
        L = 0.07; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
        place((nz - lp(nz, 4)) * np.exp(-tt * 40), a + k * 0.18 + rng.random() * 0.03, sfx, g)
def engine(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    sig = np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.3
    sfx[i0:i1] += lp(sig, 30) * g * seg_env(a, b, 0.5)[i0:i1]
S1, S2, S3, S4, S5, S6, S7 = [st(f"s{k}") for k in range(1, 8)]
def bark(a, g=0.07, f=420):
    L = 0.16; tt = np.arange(int(L * SR)) / SR; ff = f * (1 - 0.4 * tt / L)
    ph = 2 * np.pi * np.cumsum(ff) / SR; sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.4 * rng.standard_normal(len(tt))
    place(lp(sig, 4) * np.minimum(1, tt / 0.008) * np.exp(-tt * 14), a, sfx, g)
def rev(a, b, f0=45, f1=120, g=0.07):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR; u = tt / max(tt[-1], 1e-6)
    f = f0 + (f1 - f0) * (1 - (1 - u) ** 2); ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) + 0.35 * np.sign(np.sin(2 * ph)) + 0.2 * np.sin(3 * ph)
    sfx[i0:i1] += lp(sig, 20) * g * seg_env(a, b, 0.3)[i0:i1]
def wind(a, b, g=0.12):
    amb[:] += (lp(noise, 30) - lp(noise, 300)) * g * seg_env(a, b, 0.5) * 3
def squeak(a, g=0.025):
    L = 0.08; tt = np.arange(int(L * SR)) / SR; f = 2600 + 1800 * np.sin(np.pi * tt / L)
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L), a, sfx, g)
def oink(a, g=0.05):
    L = 0.22; tt = np.arange(int(L * SR)) / SR; f = 180 + 60 * np.sin(np.pi * tt / L)
    ph = 2 * np.pi * np.cumsum(f) / SR; sig = np.sign(np.sin(ph)) * 0.4 + np.sin(ph) + 0.3 * rng.standard_normal(len(tt))
    place(lp(sig, 8) * np.sin(np.pi * tt / L), a, sfx, g)
def whine(a, g=0.04):
    L = 0.6; tt = np.arange(int(L * SR)) / SR; f = 900 + 250 * np.sin(np.pi * tt / L * 1.5)
    place(lp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * tt)), 4) * np.sin(np.pi * tt / L), a, sfx, g)
def hum(a, b, f=110, g=0.03):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    sig = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.501 * tt) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt)
    sfx[i0:i1] += sig * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * tt)) * g * seg_env(a, b, 0.8)[i0:i1]
def riser(end_t, L=1.4, g=0.12):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place(lp(nz, 10) * (tt / L) ** 2, end_t - L, sfx, g)
def giant_meow(a, g=0.2):
    L = 1.5; tt = np.arange(int(L * SR)) / SR
    f0 = 150 + 110 * np.sin(np.pi * tt / L) ** 1.3
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h ** 0.8 for h in range(1, 9))
    sig *= np.sin(np.pi * tt / L) ** 0.7
    rev = np.zeros(len(sig) + int(0.6 * SR)); rev[:len(sig)] += sig
    for d, k in ((0.11, 0.4), (0.23, 0.25), (0.37, 0.15)): rev[int(d * SR):int(d * SR) + len(sig)] += sig * k
    place(lp(rev, 6), a, sfx, g)
S0 = 0.0
S0 = 0.0
# ================= giant-room SFX (all synthesised, original) =================
def bellring(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    tone = sum(np.sin(2 * np.pi * f * tt) * k for f, k in ((1180, 1.0), (2410, 0.5), (3530, 0.3), (5020, 0.15)))
    strike = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 17 * tt))
    sfx[i0:i1] += tone * strike * g * seg_env(a, b, 0.05)[i0:i1]
def ting(a, f=2350, g=0.05):
    tt = np.arange(int(1.6 * SR)) / SR
    place((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 3.5), a, sfx, g)
def step(a, g=0.05):
    tt = np.arange(int(0.12 * SR)) / SR; nz = rng.standard_normal(len(tt))
    place(lp(nz, 6) * np.exp(-tt * 45) + np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 40) * 0.5, a, sfx, g)
def giant_step(a, g=0.3):
    boom(a, g * 0.6); thump(a, g)

# ================= whale-in-the-pool SFX (all synthesised, original) =================
def splash(a, L=1.2, g=0.3):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place((lp(nz, 3) - lp(nz, 40)) * np.minimum(1, tt / 0.01) * np.exp(-tt * 3.5), a, sfx, g)
    for k in range(10): pop(a + 0.1 + rng.random() * L * 0.8, 0.015)
def blowhole(a, L=1.0, g=0.12):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place((lp(nz, 2) - lp(nz, 12)) * np.minimum(1, tt / 0.05) * np.exp(-tt * 2.5), a, sfx, g)
def gulp(a, g=0.1):
    L = 0.25; tt = np.arange(int(L * SR)) / SR; f = 220 - 120 * tt / L
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L), a, sfx, g)
def song(a, notes, g=0.05):
    k = a
    for f0, f1, L in notes:
        tt = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(np.pi * tt / L)); f = f * (1 + 0.01 * np.sin(2 * np.pi * 5 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR; sig = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
        sig *= np.sin(np.pi * tt / L) ** 0.6
        echo = np.zeros(len(sig) + int(0.9 * SR)); echo[:len(sig)] += sig
        for d, kk in ((0.3, 0.4), (0.6, 0.2)): echo[int(d * SR):int(d * SR) + len(sig)] += sig * kk
        place(lp(echo, 8), k, sfx, g); k += L * 0.85
def water(a, b, g=0.03):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    nz = lp(noise[i0:i1], 12) - lp(noise[i0:i1], 90)
    amb[i0:i1] += nz * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt) ** 2) * g * 6 * seg_env(a, b, 0.4)[i0:i1]
def waves(a, b, g=0.08):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    nz = lp(noise[i0:i1], 20)
    amb[i0:i1] += nz * (0.3 + 0.7 * np.sin(np.pi * ((tt * 0.25) % 1)) ** 3) * g * 4 * seg_env(a, b, 0.4)[i0:i1]
def rotor(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    chop = np.maximum(0, np.sin(2 * np.pi * 11 * tt)) ** 6
    sfx[i0:i1] += lp(noise[i0:i1], 30) * chop * g * 8 * seg_env(a, b, 0.6)[i0:i1]
def shutter(a, g=0.04):
    for d in (0, 0.05):
        tt = np.arange(int(0.02 * SR)) / SR; place(rng.standard_normal(len(tt)) * np.exp(-tt * 300), a + d, sfx, g)

S0 = 0.0
def bloop(a, g=0.05, f=600):
    L = 0.12; tt = np.arange(int(L * SR)) / SR; ff = f * (1 + 2.5 * tt / L)
    place(np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * tt / L) ** 2, a, sfx, g)
def sparkle_c(a, n=8, g=0.025):
    for k in range(n): ting(a + k * 0.06 + rng.random() * 0.03, 2200 + rng.random() * 2600, g)
def underwater(a, b, g=0.06):
    amb[:] += lp(noise, 150) * g * seg_env(a, b, 0.4) * 8
def glass_tap(a, g=0.12):
    tt = np.arange(int(0.5 * SR)) / SR
    place((np.sin(2 * np.pi * 1650 * tt) + 0.5 * np.sin(2 * np.pi * 3900 * tt)) * np.exp(-tt * 9) + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 30), a, sfx, g)
# ================= winter-bloom SFX (all synthesised, original) =================
def pops(a, b, n, g=0.035, f0=500, f1=1100):
    for k in range(n): bloop(a + (b - a) * (k / max(1, n - 1)) ** 1.4 + rng.random() * 0.04, g * (0.6 + 0.4 * rng.random()), f0 + rng.random() * (f1 - f0))
# ================= shrink-into-the-console SFX (all synthesised, original) =================
def sweep(a, L, f0, f1, g=0.04):
    tt = np.arange(int(L * SR)) / SR; f = f0 * (f1 / f0) ** (tt / L)
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L), a, sfx, g)
def coin(a, g=0.04): arp(a, [83, 88], 0.08, g, 0.35)
def click(a, g=0.06):
    tt = np.arange(int(0.02 * SR)) / SR; place(rng.standard_normal(len(tt)) * np.exp(-tt * 250), a, sfx, g); tick(a, 0.03)
def zap(a, g=0.03):
    L = 0.25; tt = np.arange(int(L * SR)) / SR; f = 1800 - 1400 * tt / L
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10), a, sfx, g); whoosh(a - 0.1, g * 2, 0.35)
# ================= tide-never-came-back SFX (all synthesised, original) =================
def gull(a, g=0.03):
    for k in range(3):
        L = 0.22; tt = np.arange(int(L * SR)) / SR; f = 1500 - 500 * tt / L + 120 * np.sin(2 * np.pi * 18 * tt)
        place(lp(np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR), 3) * np.sin(np.pi * tt / L), a + k * 0.24, sfx, g * (1 - 0.2 * k))
def flop(a, g=0.03):
    tt = np.arange(int(0.07 * SR)) / SR; nz = rng.standard_normal(len(tt)); place(lp(nz, 6) * np.exp(-tt * 70) + np.sin(2 * np.pi * 300 * tt) * np.exp(-tt * 60) * 0.5, a, sfx, g)
# ================= secret-cat-cafe SFX (all synthesised, original) =================
def clink(a, g=0.03): ting(a, 2600 + rng.random() * 900, g); ting(a + 0.01, 4100 + rng.random() * 500, g * 0.5)
def jingle(a, n=5, g=0.02):
    for k in range(n): ting(a + k * 0.07 + rng.random() * 0.02, 3200 + rng.random() * 1400, g)
# ================= upward-rain SFX (all synthesised, original) =================
def rainamb(a, b, g=0.05, k=2):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = noise[i0:i1] - lp(noise[i0:i1], k)
    amb[i0:i1] += lp(nz, 2) * g * 3 * seg_env(a, b, 0.4)[i0:i1]
def plinks(a, b, rate=6, g=0.02, f0=700, f1=1600):
    k = a
    while k < b:
        bloop(k, g * (0.5 + 0.5 * rng.random()), f0 + rng.random() * (f1 - f0)); k += rng.exponential(1 / rate)




# ===== WHAT IF PENGUINS MOVED INTO YOUR NEIGHBORHOOD? =====
TJ = json.load(open("timing.json")); _t0 = 0; CU = []
for x in TJ: CU.append([_t0 + c for c in x["cues"]]); _t0 += round(x["dur"] * 30) / 30
S1, S2, S3, S4, S5, S6, S7 = [st(f"s{k}") for k in range(1, 8)]
# pizzicato arpeggio on top of the keys (playful, quiet)
for k in range(int(DUR / (beat / 2)) + 1):
    ch = chords[int(k * beat / 2 / bar) % 4]; m = ch[1 + k % 3] + 12 + (12 if k % 8 == 7 else 0); f = 440 * 2 ** ((m - 69) / 12)
    tt = np.arange(int(0.35 * SR)) / SR; place((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 14) * np.minimum(1, tt / 0.004), k * beat / 2, mus, 0.05 * (1.2 if k % 2 == 0 else 0.8))
mus *= np.clip(t / 0.6, 0, 1)
def honk(a, f=420, g=0.05, L=0.22):
    tt = np.arange(int(L * SR)) / SR; ff = f * (1 + 0.12 * np.sin(np.pi * tt / L)) + 25 * np.sin(2 * np.pi * 28 * tt); ph = 2 * np.pi * np.cumsum(ff) / SR
    x = sum(np.sin(h * ph) / h ** 0.8 for h in range(1, 8)) * np.sin(np.pi * tt / L) ** 0.6; place(lp(x, 3), a, sfx, g)
def chatter(a, b, rate=5, g=0.03, f0=330, f1=560):
    k = a
    while k < b:
        honk(k, f0 + rng.random() * (f1 - f0), g * (0.5 + 0.5 * rng.random()), 0.12 + rng.random() * 0.15); k += rng.exponential(1 / rate)
def snowsteps(a, b, dt=0.5, g=0.05):
    for k in np.arange(a, b, dt): crunch(k, 3, g)
def snowamb(a, b, g=0.08): wind(a, b, g)
# 0. hook: tap tap on the glass, a honk
whoosh(0, 0.12, 0.7); glass_tap(0.86, 0.16); glass_tap(1.56, 0.14); honk(1.32, 470, 0.07, 0.28); chime(0.05, (1175, 1568), 0.025)
# 1. bedroom: clock, fairy lights, the cat, wind outside
for k in np.arange(0.2, S2 - 0.1, 0.5): tick(k, 0.018)
sparkle_c(S1 + 0.2, 8, 0.012); snowamb(0, S2, 0.05); small_meow(CU[1][1] + 0.9, 700, 0.045); honk(CU[1][1] + 1.3, 430, 0.04, 0.2)
# 2. street: door, snow steps, hundreds of penguins, gulls
creak(S2 - 0.05, 0.6, 170, 0.04); whoosh(S2 - 0.15, 0.16, 0.6); snowsteps(S2 + 0.25, S2 + 2.6, 0.5, 0.05); snowamb(S2, S4, 0.11)
chatter(S2 + 0.4, S3, 4, 0.03); chatter(CU[2][1] - 0.1, S3, 9, 0.025, 300, 520); gull(S2 + 1.2, 0.02); whoosh(CU[2][1] - 0.2, 0.14, 1.2)
# 3. bus stop, mailbox
chatter(S3, S4, 3, 0.025); honk(S3 + 0.5, 520, 0.05); honk(S3 + 0.75, 540, 0.045); whoosh(CU[3][1] - 0.12, 0.12, 0.4)
for k in np.arange(CU[3][1] + 0.05, S4 - 0.05, 0.24): thump(k, 0.05); flop(k + 0.11, 0.015)
honk(CU[3][1] + 0.6, 360, 0.03, 0.35)
# 4. kitchen: fridge hum, kettle, gulp, furious cat
hum(S4, S5, 60, 0.015); hiss(S4 + 0.1, 3.0, 0.006); whoosh(S4 - 0.12, 0.15, 0.5)
gulp(CU[4][1] + 0.35, 0.08); honk(CU[4][1] + 0.9, 500, 0.035, 0.16); squeak(CU[4][1] + 0.15, 0.02)
hiss(CU[4][2] + 0.15, 0.9, 0.09); meow(CU[4][2] + 1.05, 0.12)
# 5. park: cheering town, slide whoosh, bells
cheer(S5, S6, 0.05); claps(S5 + 0.5, S6 - 0.3, 18, 0.012); jingle(S5 + 0.3, 5, 0.012); chatter(S5, S6, 4, 0.02)
whoosh(S5 + 0.6, 0.12, 1.2); whoosh(CU[5][1] - 0.15, 0.3, 2.3); sweep(CU[5][1], 2.0, 300, 900, 0.012); honk(CU[5][1] + 0.6, 600, 0.04); honk(CU[5][1] + 1.1, 560, 0.035)
# 6. dusk shop street: steps, chatter, the reflection
snowamb(S6, DUR, 0.06); snowsteps(S6 + 0.15, CU[6][1] - 0.1, 0.42, 0.045); chatter(S6, DUR - 0.5, 3, 0.02); jingle(S6 + 0.2, 4, 0.01)
ting(CU[6][1] - 0.05, 1568, 0.03); ting(CU[6][1] + 0.1, 2093, 0.02); sparkle_c(CU[6][1], 10, 0.01)
squeak(CU[6][2] + 0.2, 0.02); squeak(CU[6][2] + 0.45, 0.02)
# 7. twist: the wave, the turn, the whole street honks hello
whoosh(S7 + 0.6, 0.08, 0.4); whoosh(CU[7][1] + 0.25, 0.2, 0.7)
chatter(CU[7][1] + 0.7, CU[7][1] + 2.2, 10, 0.03, 380, 640); chime(CU[7][1] + 0.6, (1047, 1319, 1568, 2093), 0.03); small_meow(CU[7][2] + 1.0, 680, 0.035)
# music: dip during the twist line, lift on the turn
level = 1 - 0.45 * seg_env(CU[6][1] - 0.2, CU[7][1] + 0.3, 0.3)
mus = mus * level
voice = np.concatenate([np.pad(sf.read(f"audio/{s['id']}.wav")[0], (0, max(0, int(s["n"] / 30 * SR) - len(sf.read(f"audio/{s['id']}.wav")[0]))))[:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.7 * np.clip(venv / (venv.max() * 0.3), 0, 1)
fade = np.clip((DUR - t) / 0.35, 0, 1)
for name, m in (("mix.wav", 0.2), ("mix_nomusic.wav", 0.0)):
    mix = (voice + mus * m * duck + (amb * 0.3 + sfx * 0.45) * (0.4 + 0.6 * duck)) * fade
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
    sf.write(name, mix.astype(np.float32), SR)
print("mix ok", round(DUR, 2))
