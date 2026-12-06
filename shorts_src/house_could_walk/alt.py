"""KM FROM HOME counter: the walking house keeps going, freezes when it reaches the ocean, then the herd sets off."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 0), (S[1], 1), (S[2], 3), (S[3], 9), (S[4], 46), (S[5], 128), (S[6], 262), (S[6] + 1.9, 318), (S[7] + 1.4, 318), (TOTAL + 1, 341)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), "km"
