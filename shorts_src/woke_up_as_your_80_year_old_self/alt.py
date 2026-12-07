"""YOUR AGE counter: rolls from 24 to 80 in the hook, back to 24 when you wake up."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 24), (0.4, 24), (2.9, 80), (S[7], 80), (S[7] + 0.9, 24), (TOTAL + 1, 24)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            return round(va + (vb - va) * (t - a) / (b - a))
    return K[-1][1]


def counter(t):
    return str(val(t)), "years old"
