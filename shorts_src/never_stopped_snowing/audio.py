"""Calm lo-fi music + rain ambience + soft SFX, mixed under the voice -> mix.wav"""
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
# soft snowy wind: low indoors, stronger in the deep snow, hushes when it stops
noise = rng.standard_normal(N)
wind = lp(noise, 60) - lp(noise, 600)
lvl = np.where(t < st("s2"), 0.25, 0.6) + np.where((t > st("s5")) & (t < st("s5") + 4.2), 0.5, 0)
lvl = lvl * np.where(t > st("s5") + 4.2, np.clip(1 - (t - st("s5") - 4.2) / 1.5, 0.15, 1), 1)
wind *= lp(lvl, 4000) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t))
sfx = np.zeros(N)

def meow(st):
    L = 0.7
    tt = np.arange(int(L * SR)) / SR
    f0 = 520 + 300 * np.sin(np.pi * tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 6))
    sig *= np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 4), st, sfx, 0.14)

def whoosh(st, g=0.3, L=1.4):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place(lp(nz, 25) * np.sin(np.pi * tt / L) ** 2, st, sfx, g)

def crunch(st, g=0.10):
    L = 0.16; nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    grains = (rng.random(len(nz)) < 0.08) * nz
    place(lp(grains, 3) * np.exp(-tt * 18), st, sfx, g)

def chime(st, notes=(1318, 1568, 1976), g=0.05):
    for k, f in enumerate(notes):
        tt = np.arange(int(2.0 * SR)) / SR
        place(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.2), st + k * 0.18, sfx, g)

def clink(st):
    tt = np.arange(int(0.6 * SR)) / SR
    place((np.sin(2 * np.pi * 2600 * tt) + 0.5 * np.sin(2 * np.pi * 3900 * tt)) * np.exp(-tt * 12), st, sfx, 0.05)

meow(st("s1") + 3.2)                       # cat on the sill
for a, b in [("s2", 5.8), ("s4", 7.8), ("s5", 5.5)]:
    x = st(a) + 0.2
    while x < st(a) + b:
        crunch(x); x += 0.52
whoosh(st("s3") + 2.2, 0.25, 1.4)         # climbing through the window
crunch(st("s3") + 3.6, 0.14); crunch(st("s3") + 4.1, 0.14)
whoosh(st("s4") + 2.0, 0.3, 1.6)          # skier glides past
clink(st("s4") + 5.6); clink(st("s4") + 5.9)
chime(st("s6") + 0.6)                     # sun breaks through
chime(st("s6") + 3.4, (1568, 1976, 2349), 0.035)
meow(st("s7") + 1.6)                      # your cat looks up at you

voice = np.concatenate([sf.read(f"audio/{s['id']}.wav")[0][:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.35 * np.clip(venv / (venv.max() * 0.3), 0, 1)
mix = voice + mus * 0.34 * duck + wind * 0.08 + sfx * 0.8
mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
sf.write("mix.wav", mix.astype(np.float32), SR)
print("mix ok", round(DUR, 2))
