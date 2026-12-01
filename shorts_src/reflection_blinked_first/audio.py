"""Calm, slightly mysterious lo-fi + ambience + soft SFX under the voice -> mix.wav and mix_nomusic.wav"""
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
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [52, 55, 59, 62]]  # Am7 Fmaj7 Cmaj7 Em7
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
    mel = [72, 69, 67, 71][b % 4]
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
amb += lp(noise, 300) * 0.12
def hiss(a, L=0.8, g=0.12):
    nz = rng.standard_normal(int(L * SR)); tt = np.arange(len(nz)) / SR
    place((nz - lp(nz, 3)) * np.minimum(1, tt / 0.05) * np.exp(-tt * 2.5), a, sfx, g)
def drone(a, b, f=55, g=0.08):
    i0, i1 = int(a * SR), min(N, int(b * SR)); tt = np.arange(i1 - i0) / SR
    e = np.clip(tt / (tt[-1] + 1e-6), 0, 1) ** 1.5 * np.minimum(1, (tt[-1] - tt) / 0.3)
    sfx[i0:i1] += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tt)) * e * g
def drip(a, g=0.05):
    L = 0.08; tt = np.arange(int(L * SR)) / SR
    place(np.sin(2 * np.pi * np.cumsum(900 + 1400 * tt / L) / SR) * np.exp(-tt * 60), a, sfx, g)
# L0 bathroom: dripping tap, room tone, a glassy chime each time the reflection blinks first
for k in np.arange(0.95, st("s2"), 1 / 0.7): drip(k, 0.05)
amb += lp(noise, 80) * 0.06 * seg_env(0, end("s1"))
chime(0.82, (1568, 2093), 0.045); chime(st("s1") + 1.85, (1568, 2093, 1319), 0.05)
drone(st("s1") + 1.9, st("s2"), 73, 0.05)
small_meow(st("s1") + 0.5, 820, 0.0)
# L1 hallway: soft footsteps on wood, a clock ticking, a chime when it waves
whoosh(st("s2") - 0.15, 0.18, 0.9)
for k in np.arange(st("s2") + 0.1, st("s2") + 2.6, 0.52): thump(k, 0.12); tick(k + 0.02, 0.03)
for k in np.arange(st("s2"), end("s2"), 1.0): tick(k + 0.5, 0.02)
chime(st("s2") + 1.9, (1047, 1319, 1568), 0.04)
# L2 café street: birds, traffic murmur, espresso machine, cup clink, door bell
amb += lp(noise, 40) * 0.18 * seg_env(st("s3"), end("s3"))
for k in np.arange(st("s3"), end("s3"), 0.3):
    if rng.random() < 0.5: chirp(k + rng.random() * 0.1, 0.03)
i0, i1 = int((st("s3") + 0.4) * SR), int((st("s3") + 2.0) * SR); tt = np.arange(i1 - i0) / SR
sfx[i0:i1] += (noise[i0:i1] - lp(noise[i0:i1], 4)) * 0.05 * np.sin(np.pi * tt / tt[-1])
beep(st("s3") + 2.4, 2600, 0.15, 0.03); beep(st("s3") + 2.47, 3100, 0.15, 0.025)
whoosh(st("s3") - 0.15, 0.18, 0.9)
# L3 bus: engine rumble, stop bell, a tense swell when it looks scared
i0, i1 = int(st("s4") * SR), int(end("s4") * SR); tt = np.arange(i1 - i0) / SR
amb[i0:i1] += (lp(noise[i0:i1], 120) * 6 + np.sin(2 * np.pi * 48 * tt) * 0.05) * np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.3)
beep(st("s4") + 1.0, 1200, 0.35, 0.05); beep(st("s4") + 1.4, 960, 0.4, 0.04)
drone(st("s4") + 2.6, end("s4"), 82, 0.06)
whoosh(st("s4") - 0.15, 0.18, 0.9)
# L4 night: crickets, the muffled rain that only exists in the puddle, a far thunder
for k in np.arange(st("s5"), end("s5"), 0.22):
    if rng.random() < 0.7: beep(k + rng.random() * 0.05, 4200, 0.04, 0.012)
amb += (noise - lp(noise, 6)) * 0.05 * seg_env(st("s5"), st("s5") + 3.6, 0.4)
for i in range(10): drip(st("s5") + 0.3 + rng.random() * 3.0, 0.02)
i0, i1 = int((st("s5") + 2.8) * SR), int((st("s5") + 4.6) * SR); tt = np.arange(i1 - i0) / SR
sfx[i0:i1] += lp(noise[i0:i1], 200) * 4 * np.minimum(1, tt / 0.2) * np.exp(-tt * 1.6)
# L5 bedroom: clock, the cat meows then hisses, heartbeat + drone + flickering lamp
for k in np.arange(st("s6") + 0.2, end("s7"), 1.0): tick(k, 0.03)
meow(st("s6") + 0.1, 0.1)
hiss(st("s6") + 0.75, 0.9, 0.14); hiss(st("s6") + 2.1, 0.7, 0.1)
drone(st("s6") + 3.2, end("s7") - 0.2, 55, 0.1)
for k in np.arange(st("s7") - 1.0, end("s7") - 0.3, 0.8): thump(k, 0.3); thump(k + 0.22, 0.2)
i0, i1 = int((st("s7") + 0.4) * SR), int((end("s7") - 0.4) * SR); tt = np.arange(i1 - i0) / SR
sfx[i0:i1] += np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.015 * ((np.sin(tt * 37 + st("s7") * 37) * np.sin(tt * 13 + st("s7") * 13)) > 0.25)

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
