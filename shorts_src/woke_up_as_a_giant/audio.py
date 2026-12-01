"""Calm lo-fi music + day ambience + soft SFX, mixed under the voice -> mix.wav"""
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
chords = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]  # Fmaj7 Em7 Dm7 Cmaj7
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
    mel = [72, 71, 69, 67][b % 4]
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
amb += lp(noise, 300) * 0.15
# L0 morning: birds; the roof cracks
for k in np.arange(0.2, st("s2"), 0.45):
    if rng.random() < 0.55: chirp(k + rng.random() * 0.2, 0.025)
i0, i1 = int(0.0 * SR), int(st("s1") * SR); tt = np.arange(i1 - i0) / SR
sfx[i0:i1] += np.sin(2 * np.pi * 45 * tt) * 0.06 * np.minimum(1, tt / 0.5)
small_meow(1.3, 760, 0.06)                                   # the little cat looks up at you
crash = st("s1") + 0.3
nz = rng.standard_normal(int(0.9 * SR)); tt = np.arange(len(nz)) / SR
place(lp(nz, 3) * np.exp(-tt * 5) * 0.6, crash, sfx, 0.5)
thump(crash, 0.5); thump(crash + 0.12, 0.35)
for k in range(14): tick(crash + 0.25 + rng.random() * 1.6, 0.06)   # tiles clattering
whoosh(crash + 0.1, 0.3, 1.6)
# L1 toy town: soft traffic hum + tiny toy horns + a bell
amb += lp(noise, 60) * 0.25 * seg_env(st("s2"), end("s2"))
for k in (1.2, 3.4): beep(st("s2") + k, 1250, 0.12, 0.03); beep(st("s2") + k + 0.16, 1250, 0.12, 0.03)
chime(st("s2") + 2.6, (1047, 1319), 0.03)                     # the neighbour waves
whoosh(st("s2"), 0.22, 1.0)
# L2 park: lots of birds, fountain, flutters as they land on you
amb += (lp(noise, 4) - lp(noise, 20)) * 0.08 * seg_env(st("s3"), end("s3"))
for k in np.arange(st("s3"), end("s3"), 0.18):
    if rng.random() < 0.6: chirp(k + rng.random() * 0.1, 0.035)
for i in range(4):
    a = st("s3") + 0.8 + i * 0.45
    nz = rng.standard_normal(int(0.35 * SR)); tt = np.arange(len(nz)) / SR
    place((nz - lp(nz, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * tt)) * np.sin(np.pi * tt / 0.35), a, sfx, 0.05)
whoosh(st("s3"), 0.22, 1.0)
# L3 sea: waves, gulls, a far ship horn
i0, i1 = int(st("s4") * SR), int(end("s4") * SR); tt = np.arange(i1 - i0) / SR
wv = lp(noise[i0:i1], 12) * (0.35 + 0.65 * np.sin(np.pi * ((tt * 0.45) % 1)) ** 4)
amb[i0:i1] += wv / (np.abs(wv).max() + 1e-6) * 0.18 * np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.3)
def gull(a, g=0.03):
    L = 0.35; tt = np.arange(int(L * SR)) / SR; f = 1400 - 500 * tt / L
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L) ** 2, a, amb, g)
for k in (0.4, 0.75, 1.9): gull(st("s4") + k)
tt = np.arange(int(1.4 * SR)) / SR
place((np.sin(2 * np.pi * 110 * tt) + 0.5 * np.sin(2 * np.pi * 165 * tt)) * np.minimum(1, tt / 0.15) * np.minimum(1, (1.4 - tt) / 0.3), st("s4") + 1.3, sfx, 0.05)
whoosh(st("s4"), 0.22, 1.0)
# L4 sky: wind + the airliner passing in front of you
amb += lp(noise, 40) * 0.5 * seg_env(st("s5"), end("s5"))
i0, i1 = int(st("s5") * SR), int(end("s5") * SR); tt = np.arange(i1 - i0) / SR; L = tt[-1]
pk = 0.55 * L
jet = lp(noise[i0:i1], 9) * np.exp(-((tt - pk) / (0.3 * L)) ** 2) + np.sin(2 * np.pi * (220 - 60 * np.tanh((tt - pk) * 2)) * tt) * 0.15 * np.exp(-((tt - pk) / (0.25 * L)) ** 2)
sfx[i0:i1] += jet * 0.5
whoosh(st("s5"), 0.3, 1.4)
# L5 wake up: alarm, then the giant cat
for k in range(3): beep(st("s6") + 0.35 + k * 0.22, 2000, 0.1, 0.04)
rise = st("s6") + 3.0
i0, i1 = int(rise * SR), int((rise + 1.4) * SR); tt = np.arange(i1 - i0) / SR
sfx[i0:i1] += np.sin(2 * np.pi * 38 * tt) * 0.25 * np.minimum(1, tt / 0.4) * np.exp(-tt * 1.2)
thump(rise + 0.9, 0.45)
chime(st("s6") + 4.2, (392, 466, 587), 0.04)
purr(st("s6") + 4.5, end("s7") - 0.2, 0.05)
for k in np.arange(st("s7") + 0.6, st("s7") + 2.2, np.pi / 9):
    thump(k, 0.22); tick(k, 0.05)                              # the giant paw taps on your window
def big_meow(a, g=0.3):
    L = 1.0; tt = np.arange(int(L * SR)) / SR
    f0 = 300 + 180 * np.sin(np.pi * tt / L) ** 1.5; ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 7)) * np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 5), a, sfx, g)
big_meow(st("s7") + 2.45)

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
