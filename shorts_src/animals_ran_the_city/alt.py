"""TIME counter: the clock of your one strange day (06:58 -> 22:00), spinning fast at each cut."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 418), (S[1], 420), (S[2] - 0.15, 434), (S[2] + 0.35, 490), (S[3] - 0.15, 496), (S[3] + 0.35, 630), (S[4] - 0.15, 636),
     (S[4] + 0.35, 780), (S[5] - 0.15, 786), (S[5] + 0.35, 1305), (TOTAL, 1320)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b:
            return va + (vb - va) * max(0.0, (t - a) / (b - a))
    return K[-1][1]


def counter(t):
    m = int(val(t))
    return f"{m // 60:02d}:{m % 60:02d}", ""
