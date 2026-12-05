"""MINUTES LATE counter: drops while the dog floors it, climbs at the squirrels and the drive-through, hits 0 at school."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 12), (S[2] + 1.6, 12), (S[3], 5), (S[3] + 1.0, 5), (S[4], 9), (S[4] + 1.0, 9), (S[5] - 0.01, 11), (S[5], 4), (S[5] + 2.6, 0), (TOTAL + 1, 0)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), "min"
