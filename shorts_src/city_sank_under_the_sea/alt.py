"""DEPTH counter: bedroom 14 m under, street 21 m, swim up to 0 when you break the surface."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
BREAK = S[6] + 0.85
K = [(0, 14), (S[3], 14), (S[3] + 2.0, 21), (S[5], 21), (S[6], 3), (BREAK, 0), (TOTAL + 1, 0)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), "m"
