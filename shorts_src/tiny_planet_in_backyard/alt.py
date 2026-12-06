"""THEIR YEAR counter: one of your seconds is a year on the tiny planet; it reaches 2026 when you find the tiny you."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 1), (S[2] + 1.4, 12), (S[3], 640), (S[4], 980), (S[5] + 1.3, 1500), (S[5] + 5.2, 2026), (TOTAL + 1, 2026)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), ""
