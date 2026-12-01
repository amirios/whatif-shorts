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
noise = rng.standard_normal(N)
amb = np.zeros(N)
def seg(a, b):
    return slice(int(a * SR), min(N, int(b * SR)))
def env(a, b, f=0.3):
    e = np.zeros(N); i = seg(a, b); n = i.stop - i.start
    if n > 0:
        tt = np.arange(n) / SR; e[i] = np.clip(tt / f, 0, 1) * np.clip((n / SR - tt) / f, 0, 1)
    return e
end = lambda k: S[k]["start"] + S[k]["n"] / 30
# street: soft wind + birds
amb += (lp(noise, 50) - lp(noise, 500)) * 0.25 * env(S["s2"]["start"], end("s2"))
sfx = np.zeros(N)
def chirp(st):
    L = 0.12; tt = np.arange(int(L * SR)) / SR
    f = 3000 + 1500 * np.sin(np.pi * tt / L) + rng.uniform(-400, 400)
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L), st, sfx, 0.05)
for st in rng.uniform(S["s2"]["start"] + 0.2, end("s2") - 0.3, 12):
    chirp(st); chirp(st + 0.16)
# supermarket: fluorescent hum
tt = t
amb += (np.sin(2 * np.pi * 120 * tt) * 0.4 + np.sin(2 * np.pi * 240 * tt) * 0.2) * 0.06 * env(S["s3"]["start"], end("s3"))
# night: crickets
cr = np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 18 * tt) > 0.6) * (np.sin(2 * np.pi * 0.9 * tt) > 0)
amb += cr * 0.03 * env(S["s5"]["start"], end("s6"))
# countdown ticks in the hook (fast then slowing)
k = 0.25
while k < 1.75:
    tk = np.arange(int(0.015 * SR)) / SR
    place(np.sin(2 * np.pi * 2600 * tk) * np.exp(-tk * 300), k, sfx, 0.12)
    k += 0.03 + 0.12 * ((k - 0.25) / 1.5) ** 2
def meow(st):
    L = 0.7; tt2 = np.arange(int(L * SR)) / SR
    f0 = 520 + 300 * np.sin(np.pi * tt2 / L) ** 1.5; ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(h * ph) / h for h in range(1, 6)) * np.sin(np.pi * tt2 / L) ** 0.8
    place(lp(sig, 4), st, sfx, 0.15)
meow(S["s4"]["start"] + S["s4"]["timed"][0]["dur"] * 0.85)
meow(0.9)  # the cat on your bed in the opening
def whoosh(st, g=0.25, L=0.9):
    nz = rng.standard_normal(int(L * SR)); tt2 = np.arange(len(nz)) / SR
    place(lp(nz, 25) * np.sin(np.pi * tt2 / L) ** 2, st - L / 2, sfx, g)
for k2 in ("s1", "s2", "s3", "s4", "s5"):
    whoosh(S[k2]["start"])
# riser into the window lighting up + warm chime
wl = S["s5"]["start"] + 2.6
L = 2.2; nz = rng.standard_normal(int(L * SR)); tt2 = np.arange(len(nz)) / SR
place(lp(nz, 12) * (tt2 / L) ** 2, wl - L, sfx, 0.18)
for j, f in enumerate((659, 880, 1318)):
    tt2 = np.arange(int(2.5 * SR)) / SR
    place(np.sin(2 * np.pi * f * tt2) * np.exp(-tt2 * 1.6), wl + j * 0.12, sfx, 0.08)

voice = np.concatenate([sf.read(f"audio/{s['id']}.wav")[0][:int(s["n"] / 30 * SR)] for s in sc])
voice = np.concatenate([np.pad(sf.read(f"audio/{s['id']}.wav")[0], (0, max(0, int(s["n"] / 30 * SR) - len(sf.read(f"audio/{s['id']}.wav")[0]))))[:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.4 * np.clip(venv / (venv.max() * 0.3), 0, 1)
mix = voice + amb + sfx * 0.85
mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
sf.write("mix_nomusic.wav", mix.astype(np.float32), SR)
print("mix ok", round(DUR, 2))
