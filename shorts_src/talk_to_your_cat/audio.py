"""Calm lo-fi music + night ambience + soft SFX, mixed under the voice -> mix.wav"""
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

# ambience: night hum + crickets (bedroom, rooftop), fridge hum (kitchen), birds (garden + sunrise)
hum = lp(noise, 300) * 0.5
lvl = np.where(t < st("s2"), 0.3, np.where(t < st("s3"), 0.5, np.where(t < st("s4"), 0.45, 0.3)))
amb += hum * lp(lvl, 4000)
def cricket(k, f=4300, g=0.012):
    tt = np.arange(int(0.08 * SR)) / SR
    place(np.sin(2 * np.pi * f * tt) * (np.sin(2 * np.pi * 60 * tt) > 0) * np.sin(np.pi * tt / 0.08), k, amb, g)
for k in np.arange(0.3, st("s2"), 0.55): cricket(k)
for k in np.arange(st("s3"), st("s4"), 0.6): cricket(k, 4100, 0.01)
i0, i1 = int(st("s2") * SR), int(st("s3") * SR); tt = np.arange(i1 - i0) / SR
amb[i0:i1] += np.sin(2 * np.pi * 60 * tt) * 0.02 + np.sin(2 * np.pi * 120 * tt) * 0.01   # fridge hum
for k in np.arange(st("s2") + 0.4, st("s3"), 1.25): tick(k, 0.03)                       # tap drip
for k in np.arange(st("s4") + 0.3, DUR, 0.33):
    if rng.random() < 0.6: chirp(k + rng.random() * 0.2, 0.035 if k < st("s5") else 0.02)

thump(st("s1") + 0.8)                                  # cat lands on the desk
chime(st("s1") + 5.3, (659, 784, 988), 0.03)           # she speaks
for k, x in enumerate([0.6, 1.2, 1.8]): tick(st("s2") + x, 0.015)  # paws on tiles
whoosh(st("s3") + 0.2, 0.25, 1.5)                      # out the window
for k, (x, f) in enumerate([(5.3, 760), (5.7, 620), (6.0, 880), (6.4, 690)]): small_meow(st("s3") + x, f, 0.05)  # the council turns
chime(st("s3") + 7.0, (523, 659, 784, 1047), 0.035)    # they voted
whoosh(st("s4") + 0.1, 0.18, 1.3)
purr(st("s5") + 1.2, st("s6") + 2.5, 0.07)
for k in range(4): chime(st("s5") + 6.4 + k * 0.5, (1047,), 0.04)   # the clock hits six
meow(st("s5") + 8.45, 0.3)                                 # ...meow.
meow(st("s6") + 2.9)

voice = np.concatenate([sf.read(f"audio/{s['id']}.wav")[0][:int(s["n"] / 30 * SR)] for s in sc])
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
venv = lp(np.abs(voice), int(0.3 * SR))
duck = 1 - 0.35 * np.clip(venv / (venv.max() * 0.3), 0, 1)
mix = voice + mus * 0.34 * duck + amb * 0.5 + sfx * 0.8
mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
sf.write("mix.wav", mix.astype(np.float32), SR)
print("mix ok", round(DUR, 2))
