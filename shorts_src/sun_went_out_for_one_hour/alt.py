"""TIME WITHOUT SUN counter: 00:00 until the blackout, ticks up to 60:00 when the sun comes back."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
CLICK, BACK = S[2] - 0.6, S[6] + 2.2
K = [(0, 0), (CLICK, 0), (S[4] + 0.3, 20 * 60), (S[6] + 0.3, 55 * 60), (BACK, 3600), (TOTAL + 1, 3600)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b:
            u = max(0.0, (t - a) / (b - a))
            return va + (vb - va) * u
    return K[-1][1]


def dark(t):
    return CLICK <= t < BACK


def counter(t):
    v = int(val(t))
    return f"{v // 60:02d}:{v % 60:02d}", ""
