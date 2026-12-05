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
bpm = 70
beat = 60 / bpm
chords = [[62, 66, 69, 73], [59, 62, 66, 69], [55, 59, 62, 66], [57, 61, 64, 66]]  # Dmaj7 Bm7 Gmaj7 A6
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
    mel = [78, 74, 74, 76][b % 4]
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
# ================= sea story SFX =================
BREAK = st("s6") + 0.85
def blub(a, f=420, g=0.05):
    L = 0.09; tt = np.arange(int(L * SR)) / SR
    place(np.sin(2 * np.pi * np.cumsum(f * (1 + 2.5 * tt / L)) / SR) * np.sin(np.pi * tt / L) ** 2, a, sfx, g)
def bubbly(a, b, rate=4, g=0.04):
    k = a
    while k < b:
        blub(k, 300 + rng.random() * 500, g * (0.5 + rng.random() * 0.6)); k += rng.exponential(1 / rate)
def rumble(a, b, g=0.25):
    amb[:] += lp(noise, 400) * g * seg_env(a, b, 0.4) * 6
def whale_song(a, L=2.6, f0=230, f1=130, g=0.06):
    tt = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * (tt / L) + 25 * np.sin(2 * np.pi * 0.8 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR; sig = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * np.sin(np.pi * tt / L) ** 1.5
    place(lp(sig, 8), a, sfx, g)
def splash(a, g=0.4):
    tt = np.arange(int(1.0 * SR)) / SR; nz = rng.standard_normal(len(tt))
    place((nz - lp(nz, 4)) * np.exp(-tt * 5) * np.minimum(1, tt / 0.02), a, sfx, g); thump(a, 0.25)
    for k in range(10): blub(a + 0.05 + rng.random() * 0.6, 500 + rng.random() * 700, 0.04)
def glass_tap(a, g=0.08):
    thump(a, 0.14); chime(a, (2637,), 0.025); chime(a + 0.01, (3520,), 0.015)
def big_meow(a, g=0.22):
    L = 1.1; tt = np.arange(int(L * SR)) / SR
    f0 = 190 + 110 * np.sin(np.pi * tt / L) ** 1.5; ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 8)) * np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 6), a, sfx, g)
# underwater bed everywhere, softer inside the house
H0, H1 = st("s3"), st("s6")
rumble(0, H0, 0.2); rumble(H0, H1, 0.08); rumble(H1, DUR, 0.2)
amb += np.sin(2 * np.pi * 55 * t) * 0.015 * (seg_env(0, H0, 0.5) + seg_env(H1, DUR, 0.5))
bubbly(0.0, H0, 3, 0.04); bubbly(H0, H1, 1.2, 0.025); bubbly(H1, DUR, 3.5, 0.04)
# hook: dive bubbles burst + whoosh down
for k in range(10): blub(0.02 + k * 0.045, 320 + k * 70, 0.07)
whoosh(0.2, 0.25, 1.8)
# s1: flashlight click, golden glint
tick(st("s1") + 0.55, 0.12); tick(st("s1") + 0.6, 0.08)
chime(st("s1") + 2.9, (1568, 1976, 2637), 0.05)
# s2: reveal shimmer
chime(st("s2") + 0.3, (784, 988, 1175, 1568), 0.045); whoosh(st("s2"), 0.2, 2.2)
# s3: door creak, the clock still ticking
creak(st("s3") + 0.05, 0.8, 120, 0.05)
for k in np.arange(math.ceil(st("s3")), st("s6"), 1.0): tick(k, 0.07); tick(k + 0.5, 0.03)
# s4: the cat in a helmet meows (keep the meow)
meow(st("s4") + 0.95, 0.15); small_meow(st("s4") + 2.0, 760, 0.06)
for k in range(5): blub(st("s4") + 1.1 + k * 0.12, 600 + k * 90, 0.04)
# s5 -> s6: low-oxygen alarm + heartbeat, then silence and a deep breath
ZERO = st("s6") + 1.5
for k in np.arange(st("s5") + 0.4, ZERO, 0.6): beep(k, 1320, 0.1, 0.03)
for k in np.arange(st("s5") + 0.2, ZERO, 0.8): thump(k, 0.12); thump(k + 0.18, 0.08)
nz = rng.standard_normal(int(1.4 * SR)); tt = np.arange(len(nz)) / SR
place(lp(nz, 18) * np.sin(np.pi * tt / 1.4) ** 2, ZERO + 0.6, sfx, 0.18)
# the city lights up and everyone waves
chime(ZERO + 0.1, (988, 1318, 1568, 1976, 2637), 0.05)
for k in range(12): chime(ZERO + 0.4 + k * 0.17, (2000 + (k % 5) * 300,), 0.015)
whale_song(st("s6") + 3.4, 2.4, 220, 140, 0.06)
# s7: rising bubbles, distant whale
whale_song(st("s7") + 0.3, 2.2, 190, 120, 0.05)
for k in np.arange(st("s7"), DUR - 0.3, 0.15): blub(k + rng.random() * 0.1, 400 + (k - st("s7")) * 150, 0.03)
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
