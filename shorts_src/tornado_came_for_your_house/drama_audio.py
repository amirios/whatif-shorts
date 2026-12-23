"""Cinematic DRAMA sound kit (Amir, 2026-12-15): original tension score + crisis SFX, 48 kHz stereo, all synthesised.

Use in a video's audio.py:
    from drama_audio import Drama
    d = Drama()                       # reads timing.json + audio/<id>.wav in the current folder
    S = d.starts                      # {"s0": 0.0, "s1": ...}
    d.score(levels=[(0, .55), (S["s2"], .75), (S["s4"], 1.0)],   # intensity 0..1 of the chase music, rising
            silence=(S["s6"] - 0.9, S["s6"] + 0.35),             # everything cuts out: heartbeat only
            hit=S["s6"] + 0.35,                                  # the huge impact when sound comes back
            resolve=S["s7"])                                     # emotional piano + pad for the twist / question
    d.alarm(1.0, 4.0); d.rotor(0, 9, fail_at=3.2); d.screech(5, 1.2) ...     # SFX on d.sfx
    d.mix()                           # -> mix.wav + mix_nomusic.wav; background is ducked until the voice is clear in EVERY scene
Listen / measure before the final render: d.mix() prints the voice-to-background ratio per scene (target >= 9 dB).
"""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 48000
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)


def filt(x, f, kind="low", order=2):
    f = np.atleast_1d(np.asarray(f, float)) / (SR / 2)
    return sosfilt(butter(order, f if len(f) > 1 else f[0], kind, output="sos"), x, axis=0)


class Drama:
    def __init__(self, dur=None, seed=7, bpm=132):
        self.rng = np.random.default_rng(seed); self.scenes, self.starts = [], {}
        if dur is None:
            t0 = 0.0
            for s in json.load(open("timing.json")):
                d = int(round(s["dur"] * 30)) / 30; self.starts[s["id"]] = t0; self.scenes.append((s["id"], t0, d)); t0 += d
            dur = t0
        self.dur, self.N, self.bpm = dur, int(dur * SR), bpm
        self.mus, self.sfx = np.zeros((self.N, 2)), np.zeros((self.N, 2))
        n = int(2.6 * SR); t = np.arange(n) / SR
        ir = self.rng.standard_normal((n, 2)) * np.exp(-t * 2.6)[:, None]; ir = filt(filt(ir, 5200), 180, "high")
        self.ir = ir / np.sqrt((ir ** 2).sum(0))

    # ---------- helpers ----------
    def noise(self, n): return self.rng.standard_normal(n)
    def put(self, bus, sig, at, g=1.0, pan=0.0):
        i = int(at * SR)
        if i < 0: sig, i = sig[-i:], 0
        n = min(len(sig), self.N - i)
        if n <= 0: return
        l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        bus[i:i + n] += (sig[:n, None] * [l, r] if sig.ndim == 1 else sig[:n]) * g
    def verb(self, x, wet):
        return x + fftconvolve(x, self.ir, axes=0)[:len(x)] * wet
    def seg(self, a, b, fin=0.05, fout=0.15):
        a, b = max(0, a), min(self.dur, b); t = np.arange(max(1, int((b - a) * SR))) / SR
        return t, np.clip(t / fin, 0, 1) * np.clip((t[-1] - t) / fout, 0, 1)

    # ---------- instruments ----------
    def string(self, m, L, bright=2600, att=0.006, rel=0.09):
        t = np.arange(int(L * SR)) / SR; x = np.zeros((len(t), 2)); f = mtof(m)
        for k, det in enumerate((-.11, -.04, .05, .12)):
            ph = (f * 2 ** (det / 12) * t + k * .27) % 1; x[:, k % 2] += 2 * ph - 1
        return filt(x, min(bright, 9000)) * (np.clip(t / att, 0, 1) * np.clip((L - t) / rel, 0, 1))[:, None] * .25
    def taiko(self, g=1.0, f=58):
        t = np.arange(int(1.3 * SR)) / SR
        body = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-t * 32))) / SR) * np.exp(-t * 5.2)
        return np.tanh((body * 1.3 + np.sin(2 * np.pi * f * 2.9 * t) * np.exp(-t * 15) * .6 + filt(self.noise(len(t)), [300, 3200], 'band') * np.exp(-t * 30) * 1.5) * 1.6) * g
    def braam(self, m=26, L=2.6):
        t = np.arange(int(L * SR)) / SR; x = np.zeros((len(t), 2))
        for i, (mm, a) in enumerate(((m, 1), (m + 12, .8), (m + 19, .45), (m + 24, .3), (m + 13, .12))):
            for c in (0, 1): ph = (mtof(mm) * (1 + .003 * (c - .5)) * t + .31 * i) % 1; x[:, c] += a * (2 * ph - 1)
        bite = filt(x, 3400) * np.exp(-t * 1.1)[:, None] * 1.5 + filt(x, 480) * .6
        return np.tanh(bite * .9) * (np.clip(t / .025, 0, 1) * np.exp(-t * .75) * np.clip((L - t) / .5, 0, 1))[:, None]
    def impact(self, at, g=.9):
        t = np.arange(int(3.2 * SR)) / SR
        sub = np.sin(2 * np.pi * np.cumsum(30 + 62 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.5)
        x = np.stack([np.tanh(sub * 1.7 + filt(self.noise(len(t)), 900) * np.exp(-t * 9) * 1.6 + filt(self.noise(len(t)), 2500, "high") * np.exp(-t * 26) * .35) for _ in (0, 1)], 1)
        self.put(self.mus, self.verb(x, .35), at, g)
    def riser(self, end, L=2.4, g=.35):
        t = np.arange(int(L * SR)) / SR; u = t / L; f = 180 * 8 ** u
        x = np.stack([filt(self.noise(len(t)), [500, 7000], "band") * u ** 2.6 * .9 + np.sin(2 * np.pi * np.cumsum(f * (1 + .004 * c)) / SR) * u ** 2 * .22 for c in (-1, 1)], 1)
        self.put(self.mus, x * (1 + .5 * np.sin(2 * np.pi * np.cumsum(4 + 14 * u) / SR))[:, None], end - L, g)
    def heartbeat(self, a, b, bpm=104, g=.9, bus=None):
        bus = self.sfx if bus is None else bus; k = a
        while k < b - .1:
            for d, q in ((0, 1), (.17, .7)):
                t = np.arange(int(.3 * SR)) / SR; self.put(bus, np.tanh(np.sin(2 * np.pi * np.cumsum(44 + 45 * np.exp(-t * 34)) / SR) * np.exp(-t * 13) * 2), k + d, g * q * .6)
            k += 60 / bpm
    def piano(self, m, L=3.0):
        t = np.arange(int(L * SR)) / SR; f = mtof(m)
        return sum(np.sin(2 * np.pi * f * h * (1 + .00035 * h * h) * t) * a * np.exp(-t * (1.1 + .75 * h)) for h, a in enumerate((1, .5, .24, .12, .06), 1)) * np.clip(t / .004, 0, 1) * np.clip((L - t) / .4, 0, 1)

    # ---------- the score ----------
    def score(self, levels, silence=None, hit=None, resolve=None, root=38):
        """D minor chase (ostinato + taikos + braams) -> dead silence -> impact -> fragile piano ending."""
        beat = 60 / self.bpm; s16 = beat / 4; stop = silence[0] if silence else (resolve or self.dur)
        lev = lambda t: float(np.interp(t, [x for x, _ in levels], [y for _, y in levels]))
        prog = [0, -4, -7, -2]                                  # i  VI  iv  VII
        third = [3, 4, 3, 4]; bus = np.zeros_like(self.mus); dr = np.zeros_like(self.mus)
        def phrase(a, b, gate=1.0):
            k = 0
            while a + k * s16 < b:
                t = a + k * s16; e = lev(t) * gate; bar = int(k // 16); r = root + prog[(bar // 2) % 4]; th = third[(bar // 2) % 4]; step = k % 16
                pat = [0, 7, 12, 7, 12 + th, 12, 7, 12][k % 8]; acc = 1 if step % 4 == 0 else .62
                self.put(bus, self.string(r + 12 + pat, s16 * .92, 900 + 3600 * e * acc), t, .62 * acc * (.45 + .55 * e))
                if e > .7 and k % 2 == 0: self.put(bus, self.string(r + 36 + [0, 0, 1, 0, th, 0, 1, 0][(k // 2) % 8], s16 * 1.5, 5200), t, .24 * e)
                if step == 0: self.put(bus, filt(self.string(r - 0, beat * 4, 420, .03, .2), 300), t, .4)
                hits = {0: 1, 6: .55, 10: .7} if e < .7 else {0: 1, 3: .5, 6: .75, 8: .8, 11: .55, 14: .75, 15: .5}
                if step in hits: self.put(dr, self.taiko(hits[step], 62 if step % 8 else 50), t, .5 * (.4 + .6 * e), (-.25, .25)[k % 2])
                if k % 2 == 0: n = int(.035 * SR); self.put(dr, filt(self.noise(n), 6000, "high") * np.exp(-np.arange(n) / SR * 130), t, .1 * (.4 + .6 * e), .35)
                if k % 32 == 0: self.put(bus, self.braam(r - 12), t, .3 + .28 * e)
                k += 1
        phrase(0, stop)
        n = int(.02 * SR); i = int(stop * SR); bus[i:] = 0; dr[i:] = 0; bus[max(0, i - n):i] *= np.linspace(1, 0, min(n, i))[:, None]
        if hit is not None and resolve is not None and resolve - hit > 1.2: phrase(hit, resolve, 1.0)
        if resolve is not None:
            j = int(resolve * SR); f = int(.35 * SR); bus[j:j + f] *= np.linspace(1, 0, len(bus[j:j + f]))[:, None] ** 2; bus[j + f:] = 0; dr[j:] = 0
            end = np.zeros_like(self.mus); L = self.dur - resolve; t = np.arange(int(L * SR)) / SR
            for m in (root, root + 7, root + 12, root + 15, root + 19): self.put(end, self.string(m + 12, L, 900, 1.4, .9), resolve, .13)
            for q, m in enumerate((77, 76, 74, 69, 70, 69, 65, 62, 64, 62)):
                if resolve + .15 + q * .62 < self.dur - .5: self.put(end, self.piano(m), resolve + .15 + q * .62, .34, .15 * (-1) ** q)
            bus += end
        m = self.verb(bus, .22) + self.verb(dr, .18); self.mus += m - .6 * filt(m, 130)   # most viewers listen on a phone: keep the energy above 150 Hz
        if silence: i0, i1 = int(silence[0] * SR), int(silence[1] * SR); self.mus[i0:i1] *= np.geomspace(1, .02, i1 - i0)[:, None]; self.heartbeat(silence[0] + .08, silence[1], 96, 1.0); self.riser(silence[0], 2.6)
        if hit is not None: self.impact(hit)
        self.impact(0, .55)

    # ---------- crisis SFX (bus = self.sfx) ----------
    def alarm(self, a, b, f=(980, 740), rate=2.6, g=.12):           # cockpit / dashboard warning
        t, e = self.seg(a, b); q = np.where((t * rate) % 1 < .5, f[0], f[1]); self.put(self.sfx, np.tanh(np.sin(2 * np.pi * np.cumsum(q) / SR) * 2.2) * e, a, g)
    def beeps(self, a, b, r0=2, r1=9, f=1900, g=.1):                  # accelerating proximity beeps
        k = a
        while k < b: t = np.arange(int(.05 * SR)) / SR; self.put(self.sfx, np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / .05), k, g); k += 1 / (r0 + (r1 - r0) * (k - a) / (b - a))
    def rotor(self, a, b, rate=11.5, fail_at=None, g=.5):             # helicopter; after fail_at the blades slow and stumble
        t, e = self.seg(a, b, .2, .3); f = np.full(len(t), rate)
        if fail_at is not None: u = np.clip((t + a - fail_at) / 2.5, 0, 1); f = rate * (1 - .5 * u) * (1 + .22 * u * np.sin(2 * np.pi * 1.7 * t))
        p = np.cumsum(f) / SR % 1; chop = np.exp(-p * 7); self.put(self.sfx, (filt(self.noise(len(t)), [60, 900], "band") * chop * 2.4 + np.sin(2 * np.pi * 62 * t) * chop * .8 + filt((np.cumsum(f * 37) / SR % 1) * 2 - 1, 2200) * .05) * e, a, g)
    def engine(self, a, b, f0=70, f1=170, g=.3):                      # car engine revving up
        t, e = self.seg(a, b); u = t / t[-1]; p = np.cumsum(f0 + (f1 - f0) * u ** .8) / SR; x = sum(np.sin(2 * np.pi * p * h + h) / h ** .8 for h in (1, 2, 3, 4, 6, 8)); self.put(self.sfx, filt(np.tanh(x * 1.3) * (.85 + .15 * np.sin(np.pi * p * 2)), 1500) * e, a, g)
    def screech(self, a, L=1.1, g=.16):                               # tyres
        t, e = self.seg(a, a + L, .03, .25); f = 1150 + 180 * np.sin(2 * np.pi * 5 * t) - 260 * t / L; x = sum(np.sin(2 * np.pi * np.cumsum(f * r + 30 * filt(self.noise(len(t)), 90) * 8) / SR) for r in (1, 1.34, 2.02)); self.put(self.sfx, (x * .4 + filt(self.noise(len(t)), [1200, 5200], "band") * .7) * e, a, g, .2)
    def rush(self, a, b, g0=.1, g1=.5):                               # wind getting louder = speed / falling
        t, e = self.seg(a, b, .3, .2); u = t / t[-1]; x = np.stack([filt(self.noise(len(t)), [150, 1400], "band") + filt(self.noise(len(t)), [1400, 5000], "band") * u * .5 for _ in (0, 1)], 1); self.put(self.sfx, x * (e * (g0 + (g1 - g0) * u) * (1 + .25 * np.sin(2 * np.pi * .9 * t)))[:, None], a)
    def whoosh(self, a, L=.7, g=.5, pan=0):                           # something passes very close (a = moment it passes)
        t = np.arange(int(L * SR)) / SR; u = t / L; self.put(self.sfx, filt(self.noise(len(t)), [250, 3600], "band") * np.exp(-((u - .5) / .16) ** 2), a - L / 2, g, pan)
    def clunk(self, a, g=.6):                                         # dead pedal, switch, part breaking
        t = np.arange(int(.45 * SR)) / SR; self.put(self.sfx, (np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((612, 28), (1370, 36), (2210, 48))) * .3 + self.noise(len(t)) * np.exp(-t * 150) * .6), a, g)
    def creak(self, a, L=1.2, g=.22):                                 # stressed metal
        t, e = self.seg(a, a + L, .1, .3); f = 190 * (1 + .35 * np.sin(2 * np.pi * .9 * t) + .05 * np.sin(2 * np.pi * 13 * t)); x = (np.cumsum(f) / SR % 1) * 2 - 1; self.put(self.sfx, self.verb(np.repeat((filt(x, [380, 2600], "band") * (.5 + .5 * np.sin(2 * np.pi * 21 * t)) * e)[:, None], 2, 1), .3), a, g)
    def glass(self, a, g=.3):
        x = np.zeros(int(1.2 * SR)); t = np.arange(len(x)) / SR; x += filt(self.noise(len(t)), 3000, "high") * np.exp(-t * 30)
        for _ in range(26): i = int(self.rng.exponential(.16) * SR); f = self.rng.uniform(2600, 8200); n = max(0, len(x) - i); x[i:] += np.sin(2 * np.pi * f * t[:n]) * np.exp(-t[:n] * 32) * self.rng.uniform(.1, .4)
        self.put(self.sfx, x, a, g)
    def radio(self, a, L=.5, g=.14):                                  # static burst before / after a radio line
        t, e = self.seg(a, a + L, .01, .04); self.put(self.sfx, filt(self.noise(len(t)), [700, 3200], "band") * (.6 + .4 * np.sign(np.sin(2 * np.pi * 23 * t))) * e, a, g)
    def crash(self, a, g=.9): self.impact(a, g); self.clunk(a, .8); self.glass(a + .04, .35); self.creak(a + .3, 1.4, .25)
    def meow(self, a, g=.2):
        t = np.arange(int(.7 * SR)) / SR; p = np.cumsum(520 + 300 * np.sin(np.pi * t / .7) ** 1.5) / SR; self.put(self.sfx, filt(sum(np.sin(2 * np.pi * h * p) / h for h in range(1, 6)), 3800) * np.sin(np.pi * t / .7) ** .8, a, g)

    # ---------- final mix: the voice always wins ----------
    def mix(self, music=.5, target_db=9.5, out=("mix.wav", "mix_nomusic.wav")):
        voice = np.zeros(self.N)
        for sid, st, d in self.scenes:
            x, r = sf.read(f"audio/{sid}.wav"); x = resample_poly(x, SR // 1000, r // 1000); i = int(st * SR); n = min(len(x), int(d * SR), self.N - i); voice[i:i + n] += x[:n]
        act = voice[np.abs(voice) > .02]; voice *= .13 / (np.sqrt((act ** 2).mean()) + 1e-9) if len(act) else 1
        w = int(.18 * SR); env = fftconvolve(np.abs(voice), np.hanning(w) / np.hanning(w).sum(), "same"); talk = np.clip(env / .035, 0, 1)
        carve = lambda x: x - .5 * filt(x, [1100, 3800], "band") * talk[:, None]           # leave room for consonants
        for path, m in zip(out, (music, 0.0)):
            bg = filt(carve(self.mus * m * .5 + self.sfx * .55), 38, "high"); gain = np.ones(self.N); rep = []
            for sid, st, d in self.scenes:
                a, b = int(st * SR), min(self.N, int((st + d) * SR)); on = talk[a:b] > .5
                if on.sum() < SR * .2: continue
                r = 20 * np.log10(np.sqrt((voice[a:b][on] ** 2).mean()) / (np.sqrt((bg[a:b][on] ** 2).mean()) + 1e-9)); cut = min(1, 10 ** ((r - target_db) / 20)); gain[a:b] = 1 - (1 - cut) * talk[a:b]; rep.append(f"{sid} {max(r, target_db):.1f}")
            gain = fftconvolve(gain, np.hanning(w) / np.hanning(w).sum(), "same"); y = voice[:, None] + bg * gain[:, None]
            f = int(.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; y = np.tanh(y * 1.5 / max(.5, np.percentile(np.abs(y), 99.9))); y *= .93 / np.abs(y).max()
            sf.write(path, y.astype(np.float32), SR); print(path, "voice/background dB:", ", ".join(rep))
