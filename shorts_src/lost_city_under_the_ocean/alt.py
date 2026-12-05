"""OXYGEN counter: drains while you explore, hits 0 in s6 (and you keep breathing)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
ZERO = S[6] + 1.5
K = [(0, 64), (S[5], 31), (S[6], 14), (ZERO, 0), (TOTAL + 1, 0)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), "%"
