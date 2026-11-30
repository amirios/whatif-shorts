"""DAY counter over time (ticks at each scene start)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
STEPS = [(S[2], 1, 7, 1.0), (S[3], 7, 30, 1.2), (S[4], 30, 90, 1.4), (S[5], 90, 300, 1.8), (S[6] + 0.5, 300, 365, 5.5)]


def y_at(t):
    v = 1
    for st, a, b, d in STEPS:
        if t >= st:
            u = min(1, (t - st) / d)
            u = 1 - (1 - u) ** 2
            v = a + (b - a) * u
    return v
