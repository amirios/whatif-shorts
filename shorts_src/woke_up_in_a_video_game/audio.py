"""Calm lo-fi music + underwater ambience + soft SFX, mixed under the voice -> mix.wav"""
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
bpm = 72
beat = 60 / bpm
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 64]]  # Am7 Fmaj7 Cmaj7 G6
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
    mel = [76, 72, 71, 74][b % 4]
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
# ================= video-game story SFX (all synthesised, original) =================
def rumble(a, b, g=0.25):
    amb[:] += lp(noise, 400) * g * seg_env(a, b, 0.4) * 6
def sq(f, tt):
    return np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt) * 0.5
def blip(a, f=880, L=0.07, g=0.03):
    tt = np.arange(int(L * SR)) / SR
    place(lp(sq(f, tt), 3) * np.minimum(1, tt / 0.004) * np.exp(-tt * 25), a, sfx, g)
def coin_ding(a, g=0.06):
    for f, d, L in ((988, 0.0, 0.07), (1319, 0.07, 0.35)):
        tt = np.arange(int(L * SR)) / SR
        place(lp(sq(f, tt), 3) * np.minimum(1, tt / 0.003) * np.exp(-tt * 9), a + d, sfx, g)
def arp(a, notes, step=0.07, g=0.035, L=0.25):
    for k, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(int(L * SR)) / SR
        place(lp(sq(f, tt), 4) * np.minimum(1, tt / 0.004) * np.exp(-tt * 10), a + k * step, sfx, g)
def sweep(a, L, f0, f1, g=0.05, square=True):
    tt = np.arange(int(L * SR)) / SR; f = f0 * (f1 / f0) ** (tt / L); ph = 2 * np.pi * np.cumsum(f) / SR
    sig = (np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5) if square else np.sin(ph)
    place(lp(sig, 4) * np.minimum(1, tt / 0.01) * np.minimum(1, (L - tt) / 0.05), a, sfx, g)
def sizzle(a, L=1.0, g=0.12):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place((nz - lp(nz, 3)) * np.exp(-tt * 3) * np.minimum(1, tt / 0.01), a, sfx, g)
def lava_bubbles(a, b, rate=3, g=0.05):
    k = a
    while k < b:
        L = 0.12; tt = np.arange(int(L * SR)) / SR; f = 120 + rng.random() * 120
        place(np.sin(2 * np.pi * np.cumsum(f * (1 + 2 * tt / L)) / SR) * np.sin(np.pi * tt / L) ** 2, k, amb, g); k += rng.exponential(1 / rate)
def murmur(a, b, g=0.05):
    i0, i1 = int(a * SR), min(N, int(b * SR)); nz = lp(noise[i0:i1], 20) - lp(noise[i0:i1], 80); tt = np.arange(i1 - i0) / SR
    amb[i0:i1] += nz * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * tt) * np.sin(2 * np.pi * 1.3 * tt)) * g * 6 * seg_env(a, b, 0.3)[i0:i1]
def water(a, b, g=0.02):
    i = slice(int(a * SR), min(N, int(b * SR))); amb[i] += (noise[i] - lp(noise[i], 4)) * g * seg_env(a, b, 0.3)[i]
S1, S2, S3, S4, S5, S6, S7 = [st(f"s{k}") for k in range(1, 8)]
# hook: game boot jingle + coin shimmer, block-cat meow
arp(0.05, [72, 76, 79, 84], 0.08, 0.03)
for k in np.arange(0.6, S1 + 3.2, 0.9): chime(k, (2637,), 0.008)
small_meow(S1 + 1.2, 760, 0.07)
coin_ding(S1 + 3.35, 0.07); blip(S1 + 3.0, 660, 0.05, 0.015)
whoosh(S2 - 0.35, 0.2, 0.8)
# meadow: footsteps, big boing jump, coins, landing
for k in np.arange(S2 + 0.1, S2 + 1.0, 0.3): thump(k, 0.06)
sweep(S2 + 1.0, 0.45, 220, 880, 0.04)
whoosh(S2 + 1.2, 0.25, 2.4)
for d in (1.45, 2.0, 2.55, 3.1, 3.65, 4.2): coin_ding(S2 + d, 0.06)
thump(S2 + 4.8, 0.3)
for k in range(10): chirp(S2 + 0.3 + rng.random() * 5, 0.025)
whoosh(S3 - 0.35, 0.2, 0.8)
# town: crowd, fountain, every bubble pops with the same text blips
murmur(S3, S4, 0.04); water(S3, S4, 0.015)
for i in range(7):
    a = S3 + 0.2 + i * 0.18
    pop(a, 0.03)
    for j in range(4): blip(a + 0.05 + j * 0.06, 520 + (j % 2) * 140, 0.04, 0.012)
for k in range(6): chirp(S3 + rng.random() * 4, 0.02)
# lava: rumble + bubbles, jump, falling whistle, sizzle, respawn arpeggio
rumble(S4, S5, 0.18); lava_bubbles(S4, S5, 3.5, 0.06)
sweep(S4 + 0.1, 0.35, 260, 700, 0.035)
sweep(S4 + 0.55, 0.85, 1400, 300, 0.035, square=False)
sizzle(S4 + 1.4, 0.9, 0.14); thump(S4 + 1.4, 0.2)
arp(S4 + 1.5, [67, 71, 74, 79, 83], 0.06, 0.035)
for k in range(5): chime(S4 + 1.55 + k * 0.12, (2093 + k * 200,), 0.008)
whoosh(S5 - 0.35, 0.2, 0.8)
# castle: torches crackle, fireworks, door creak, level-complete fanfare, light swell
crackle(S5, S6, 0.03)
for k in np.arange(S5 + 0.3, S6, 0.65): pop(k + rng.random() * 0.2, 0.025)
creak(S5 + 1.0, 1.2, 120, 0.06)
arp(S5 + 1.7, [72, 76, 79, 84, 88], 0.09, 0.035, 0.4)
L = S6 - (S5 + 1.8); nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
place(lp(nz, 12) * (tt / L) ** 2, S5 + 1.8, sfx, 0.1)
# home: morning birds, cat meow + purr, NPC tag blip, continue menu
for k in range(10): chirp(S6 + 0.3 + rng.random() * (DUR - S6 - 0.6), 0.03)
meow(S6 + 1.25, 0.14)
purr(S6 + 2.2, DUR - 0.2, 0.03)
blip(S6 + 3.0, 1320, 0.06, 0.03); blip(S6 + 3.08, 1760, 0.08, 0.03)
blip(S7 + 0.2, 880, 0.05, 0.03); blip(S7 + 0.28, 1320, 0.07, 0.03)
for k in np.arange(S7 + 0.8, DUR - 0.3, 0.7): tick(k, 0.04)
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
