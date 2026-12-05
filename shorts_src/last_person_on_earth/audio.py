"""Lo-fi keys + last-person-on-Earth SFX (all synthesised) -> mix.wav + mix_nomusic.wav"""
import json, math, numpy as np, soundfile as sf

SR = 24000
sc = json.load(open("timing.json"))
t0 = 0
for s in sc:
    s["n"] = int(round(s["dur"] * 30)); s["start"] = t0; t0 += s["n"] / 30
DUR = t0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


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
bpm = 74
beat = 60 / bpm
chords = [[45, 52, 55, 60], [41, 48, 52, 57], [48, 55, 59, 64], [43, 50, 55, 59]]  # Am7 Fmaj7 Cmaj7 G6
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
    mel = [72, 69, 71, 67][b % 4]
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
def pad(a, b, f0=110, g=0.05):  # airy space drone
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    sig = sum(np.sin(2 * np.pi * f0 * m * tt + m) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * m * tt)) / m for m in (1, 1.5, 2, 3.01))
    amb[i0:i1] += sig * g * seg_env(a, b, 1.0)[i0:i1]
def breath(a, b, g=0.05):  # helmet breathing
    k = a
    while k < b - 1.0:
        L = 1.1; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
        place(lp(nz, 6) - lp(nz, 40), k, amb, g * 1.0); k += 2.6
def twinkle(a, b, rate=4, g=0.02):
    k = a
    while k < b:
        f = rng.choice([2093, 2349, 2637, 3136, 3520]); tt = np.arange(int(0.6 * SR)) / SR
        place(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7), k, sfx, g * (0.5 + rng.random())); k += rng.exponential(1 / rate)
# music-box sparkle on top of the bed (original arpeggio)
for b in range(int(DUR / bar) + 2):
    ch = chords[b % 4]
    for j in range(8):
        m = ch[[0, 2, 1, 3, 2, 3, 1, 2][j]] + 24
        f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(int(0.9 * SR)) / SR
        place((np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 3.01 * tt)) * np.exp(-tt * 5) * np.minimum(1, tt / 0.003), b * bar + j * beat / 2, mus, 0.035)
mus *= np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
def big_meow(a, f=260, L=1.1, g=0.16):
    tt = np.arange(int(L * SR)) / SR
    f0 = f + 160 * np.sin(np.pi * tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 7)) * np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 5), a, sfx, g)
def ping(a, f=2600, g=0.05):  # glass tink
    for k, ff in enumerate((f, f * 1.51, f * 2.03)):
        tt = np.arange(int(1.6 * SR)) / SR; place(np.sin(2 * np.pi * ff * tt) * np.exp(-tt * (3 + k * 2)), a, sfx, g / (k + 1))
def chug(a, b, g=0.03):
    k = a
    while k < b:
        L = 0.09; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
        place((lp(nz, 3) - lp(nz, 20)) * np.exp(-tt * 30), k, amb, g); k += 0.23
def toot(a, g=0.035, L=0.6):
    tt = np.arange(int(L * SR)) / SR; e = np.minimum(1, tt / 0.04) * np.minimum(1, (L - tt) / 0.1)
    place((np.sin(2 * np.pi * 740 * tt) + np.sin(2 * np.pi * 932 * tt) + 0.3 * np.sin(2 * np.pi * 1480 * tt)) * e, a, sfx, g)
def wind(a, b, g=0.12):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    nz = lp(noise[i0:i1], 12) - lp(noise[i0:i1], 60)
    amb[i0:i1] += nz * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt) ** 2) * g * 5 * seg_env(a, b, 0.7)[i0:i1]
def swish(a, g=0.03):
    L = 0.5; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place((nz - lp(nz, 4)) * np.sin(np.pi * tt / L) ** 2, a, amb, g)
def zap(a, L=0.12, g=0.06):
    tt = np.arange(int(L * SR)) / SR; nz = rng.standard_normal(len(tt))
    place((np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.5 + (nz - lp(nz, 3)) * 0.5) * np.exp(-tt * 20), a, sfx, g)
def water(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = noise[i0:i1] - lp(noise[i0:i1], 5)
    amb[i0:i1] += lp(nz, 2) * g * seg_env(a, b, 0.3)[i0:i1] * 3
def vibrate(a, g=0.08):
    for k in range(2):
        i0 = int((a + k * 0.32) * SR); n = int(0.22 * SR); tt = np.arange(n) / SR
        place(lp(np.sign(np.sin(2 * np.pi * 150 * tt)), 8) * np.sin(np.pi * tt / 0.22), a + k * 0.32, sfx, g)

S0, S1, S2, S3, S4, S5 = [st(f"s{k}") for k in range(0, 6)]
def glitch(a, L=0.35, g=0.05):
    tt = np.arange(int(L * SR)) / SR; nz = rng.standard_normal(len(tt))
    gate = (np.sin(2 * np.pi * 37 * tt) > 0.2) * 1.0
    place(((np.sign(np.sin(2 * np.pi * 880 * tt + 3 * np.sin(2 * np.pi * 13 * tt))) * 0.4) + (nz - lp(nz, 3)) * 0.6) * gate * np.sin(np.pi * tt / L), a, sfx, g)
def shutter(a, g=0.12):
    for k, d in enumerate((0, 0.07)):
        tt = np.arange(int(0.05 * SR)) / SR; nz = rng.standard_normal(len(tt))
        place((nz - lp(nz, 3)) * np.exp(-tt * 90), a + d, sfx, g * (1 - 0.3 * k))
def tap(a, g=0.08):
    tt = np.arange(int(0.04 * SR)) / SR
    place(np.sin(2 * np.pi * 1200 * tt) * np.exp(-tt * 150), a, sfx, g)
def bark(a, g=0.08):
    for k in range(2):
        L = 0.16; tt = np.arange(int(L * SR)) / SR
        f0 = 420 + 260 * np.sin(np.pi * tt / L)
        ph = 2 * np.pi * np.cumsum(f0) / SR; nz = rng.standard_normal(len(tt))
        sig = (sum(np.sin(h * ph) / h for h in range(1, 7)) + 0.4 * (nz - lp(nz, 4))) * np.sin(np.pi * tt / L) ** 0.6
        place(lp(sig, 3), a + k * 0.22, sfx, g)
def laugh(a, b, g=0.04):
    k = a
    while k < b:
        L = 0.11; tt = np.arange(int(L * SR)) / SR; f = rng.uniform(180, 320)
        ph = 2 * np.pi * np.cumsum(f * (1 - 0.2 * tt / L)) / SR
        place(lp(sum(np.sin(h * ph) / h for h in range(1, 6)), 3) * np.sin(np.pi * tt / L), k, sfx, g)
        k += rng.uniform(0.13, 0.2)
def rain_amb(a, b, g=0.1):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = noise[i0:i1] - lp(noise[i0:i1], 3)
    amb[i0:i1] += lp(nz, 2) * g * seg_env(a, b, 0.25)[i0:i1] * 3
def thunder(a, g=0.4):
    tt = np.arange(int(2.5 * SR)) / SR; nz = rng.standard_normal(len(tt))
    place(lp(nz, 80) * (np.exp(-tt * 1.6) + 0.5 * np.exp(-((tt - 0.6) * 4) ** 2)) * 6, a, sfx, g)
    tt2 = np.arange(int(0.15 * SR)) / SR; nz2 = rng.standard_normal(len(tt2)); place((nz2 - lp(nz2, 2)) * np.exp(-tt2 * 30), a, sfx, g * 0.5)
def umbrella_open(a, g=0.1):
    L = 0.4; tt = np.arange(int(L * SR)) / SR; nz = rng.standard_normal(len(tt))
    place(lp(nz, 6) * (tt / L) ** 2, a, sfx, g); thump(a + L, g * 0.8)
def chatter(a, b, g=0.03):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    nz = lp(noise[i0:i1], 10) - lp(noise[i0:i1], 40)

# ===== last person on Earth =====
def steps(a, b, rate=1.7, g=0.05):
    k = a
    while k < b:
        tt = np.arange(int(0.08 * SR)) / SR; nz = rng.standard_normal(len(tt))
        place(lp(nz, 10) * np.exp(-tt * 45), k, sfx, g); k += 1 / rate
def hoof(a, b, g=0.03):
    k = a
    while k < b:
        tt = np.arange(int(0.05 * SR)) / SR; place(np.sin(2 * np.pi * 380 * tt) * np.exp(-tt * 80), k, sfx, g); k += 0.32 + 0.05 * rng.random()
def morse(a, pattern, g=0.04, f=1320):
    k = a
    for c in pattern:
        L = 0.12 if c == '.' else 0.3
        tt = np.arange(int(L * SR)) / SR; place(np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.01) * np.minimum(1, (L - tt) / 0.02), k, sfx, g); k += L + 0.1
def click(a, g=0.06):
    tt = np.arange(int(0.02 * SR)) / SR; place(np.sin(2 * np.pi * 3000 * tt) * np.exp(-tt * 300), a, sfx, g)
# HOOK: alarm ring, empty notification, wind through window
for k in range(10): tick(0.05 + k * 0.11, 0.03)
pad(0.0, S1 + 1, 90, 0.02); wind(0.0, S2, 0.04)
beep(1.6, 1400, 0.09, 0.03); beep(1.75, 1050, 0.12, 0.03)
# BED: creak, phone beeps, window, meow
creak(S1 + 0.3, 0.8, 130, 0.04); beep(S1 + 1.5, 880, 0.15, 0.03); steps(S1 + 2.9, S1 + 4.2, 1.8, 0.035)
swish(S1 + 3.2, 0.03)
for k in range(5): chirp(S1 + 3.4 + k * 0.5, 0.02)
meow(S1 + 4.6 + 0.9, 0.15); purr(S1 + 5.0, S2 + 0.6, 0.04)
# STREET: steps, wind, birds, door creak, traffic light ticks, cup clink, paper
whoosh(S2 - 0.4, 0.16, 0.8); wind(S2, S3, 0.08); steps(S2 + 0.1, S3 - 0.6, 1.8, 0.04)
for k in range(10): chirp(S2 + 0.3 + k * 0.55, 0.025)
creak(S2 + 2.1, 1.1, 110, 0.05)
for k in range(6): tick(S2 + 0.2 + k * 0.9, 0.025)
rustle_paper(S2 + 1.0, 0.5, 0.04); ping(S2 + 4.5, 2600, 0.04); ping(S2 + 4.62, 3100, 0.025); hiss(S2 + 4.3, 1.2, 0.03)
# WILD: birds, insects, leaves, deer hooves
whoosh(S3 - 0.4, 0.16, 0.8); rustle(S3, S4, 0.06); crickets(S3, S4, 0.008)
for k in range(14): chirp(S3 + 0.2 + k * 0.4, 0.028)
hoof(S3 + 0.5, S4 - 0.2, 0.03)
# ROOFTOP SUNSET: paint brush strokes, pigeons, wind
whoosh(S4 - 0.4, 0.16, 0.8); wind(S4, S5, 0.1)
for k in range(5): swish(S4 + 0.2 + k * 0.55, 0.04)
coo(S4 + 1.5, 0.04); coo(S4 + 3.9, 0.035)
# NIGHT: crickets, torch clicks, moon morse reply, riser + shimmer, small meow
whoosh(S5 - 0.4, 0.16, 0.8); crickets(S5, DUR, 0.012); pad(S5, DUR, 70, 0.03)
for a in (0.25, 0.5, 0.7, 0.95, 1.15, 1.4): click(S5 + a, 0.05)
morse(S5 + 1.45, '..-.-..', 0.03, 1560)
L = 2.0; nz = rng.standard_normal(int(L * SR)); tt2 = np.arange(len(nz)) / SR
place(lp(nz, 12) * (tt2 / L) ** 2, S5 + 4.5 - L, sfx, 0.12)
chime(S5 + 4.6, (659, 880, 1318, 1760), 0.05); twinkle(S5 + 4.6, DUR, 5, 0.015)
small_meow(S5 + 6.2, 640, 0.06)

voice = np.concatenate([np.pad(sf.read(f"audio/{s['id']}.wav")[0], (0, max(0, int(s["n"] / 30 * SR) - len(sf.read(f"audio/{s['id']}.wav")[0]))))[:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.35 * np.clip(venv / (venv.max() * 0.3), 0, 1)
fade = np.clip((DUR - t) / 0.6, 0, 1)
for name, m in (("mix.wav", 0.34), ("mix_nomusic.wav", 0.0)):
    mix = (voice + mus * m * duck + amb * 0.5 + sfx * 0.8) * fade
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
    sf.write(name, mix.astype(np.float32), SR)
print("mix ok", round(DUR, 2))
