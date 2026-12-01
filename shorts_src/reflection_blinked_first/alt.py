"""REFLECTION AHEAD counter: how far ahead in time your reflection is. Ends with a countdown."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 0.0), (S[1] + 1.6, 0.0), (S[1] + 2.0, 0.4), (S[2] - 0.01, 0.8), (S[2], 1.0), (S[3] - 0.01, 5), (S[3], 6), (S[4] - 0.01, 45),
     (S[4], 60), (S[4] + 3.0, 3600), (S[5] - 0.01, 3700), (S[5], 3720), (S[6] - 0.01, 10800), (S[6], 10.0), (TOTAL, 0.0), (TOTAL + 1, 0.0)]


def v(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return va + (vb - va) * u
    return K[-1][1]


def counter(t):
    x = v(t)
    if x < 60:
        return f"{x:.1f}", "s"
    if x < 3600:
        return f"{x / 60:.1f}", "min"
    return f"{x / 3600:.2f}", "h"
