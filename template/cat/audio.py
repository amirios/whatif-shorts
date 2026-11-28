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

# ---------- rain ambience (night sets) ----------
rain_gain = np.zeros(N)
for s in sc:
    g = 1.0 if s["set"] in ("window", "chest") else (0.5 if s["set"] == "phone" else 0.0)
    rain_gain[int(s["start"] * SR):int((s["start"] + s["n"] / 30) * SR)] = g
rain_gain = lp(rain_gain, int(0.6 * SR))
noise = rng.standard_normal(N)
rain = lp(noise, 6) - lp(noise, 60)
drops = np.zeros(N)
for st in rng.uniform(0, DUR, int(DUR * 7)):
    tt = np.arange(int(0.03 * SR)) / SR
    place(np.sin(2 * np.pi * rng.uniform(1800, 4000) * tt) * np.exp(-tt * 200), st, drops, rng.uniform(0.05, 0.15))
rain = (rain * 0.5 + drops) * rain_gain

# ---------- SFX ----------
sfx = np.zeros(N)
S = {s["id"]: s for s in sc}


def meow(st):
    L = 0.7
    tt = np.arange(int(L * SR)) / SR
    f0 = 520 + 300 * np.sin(np.pi * tt / L) ** 1.5
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 6))
    sig *= np.sin(np.pi * tt / L) ** 0.8
    place(lp(sig, 4), st, sfx, 0.12)


def clink(st):
    tt = np.arange(int(0.6 * SR)) / SR
    sig = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((1850, 9), (2730, 12), (4120, 16)))
    place(sig, st, sfx, 0.09)


def tick(st):
    tt = np.arange(int(0.02 * SR)) / SR
    place(np.sin(2 * np.pi * 3000 * tt) * np.exp(-tt * 300), st, sfx, 0.12)


def ping(st):
    tt = np.arange(int(0.8 * SR)) / SR
    place((np.sin(2 * np.pi * 1318 * tt) + 0.5 * np.sin(2 * np.pi * 1976 * tt)) * np.exp(-tt * 6), st, sfx, 0.07)


def shutter(st):
    nz = rng.standard_normal(int(0.05 * SR))
    place((nz - lp(nz, 3)) * np.exp(-np.arange(len(nz)) / SR * 80), st, sfx, 0.18)


def whoosh(st):
    L = 0.8
    nz = rng.standard_normal(int(L * SR))
    tt = np.arange(len(nz)) / SR
    place(lp(nz, 20) * np.sin(np.pi * tt / L) ** 2, st - 0.4, sfx, 0.25)


# meow before the cat speaks
cat1 = S["s1"]["timed"][1]["start"] + S["s1"]["start"]
meow(cat1 - 0.95)
clink(S["s2"]["start"] + 0.5); clink(S["s2"]["start"] + 3.2)
for k in range(int(S["s3"]["dur"])):
    tick(S["s3"]["start"] + 0.3 + k)
ping(S["s4"]["start"] + 0.4)
s5 = S["s5"]
fr = 0.0
while fr < s5["dur"]:
    if 0.3 * s5["dur"] < fr < 0.6 * s5["dur"] and int(fr * 9) % 3 == 0 and int((fr - 1 / 30) * 9) % 3 != 0:
        shutter(s5["start"] + fr)
    fr += 1 / 30
# purr under the chest scenes
pst, pend = S["s6"]["start"], S["s7"]["start"] + S["s7"]["dur"]
i0, i1 = int(pst * SR), int(pend * SR)
tt = t[i0:i1] - pst
purr = lp(rng.standard_normal(i1 - i0), 40) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.45 * tt))
purr *= np.clip(tt / 1.0, 0, 1) * np.clip((pend - pst - tt) / 1.0, 0, 1)
sfx[i0:i1] += purr * 0.9
prev = None
for s in sc:
    if prev and s["set"] != prev:
        whoosh(s["start"])
    prev = s["set"]

voice = np.concatenate([np.pad(sf.read(f"audio/{s['id']}.wav")[0], (0, 0))[:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
# duck the music a little under the voice
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.35 * np.clip(venv / (venv.max() * 0.3), 0, 1)
mix = voice * 1.0 + mus * 0.36 * duck + rain * 0.11 + sfx * 0.8
mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
sf.write("mix.wav", mix.astype(np.float32), SR)
print("mix", round(DUR, 2), "peak ok")
