"""OXYGEN counter: 100% at home, drains outside, crashes to 7% (beeps), refills at home."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 100), (S[2] + 2.2, 100), (S[3], 97), (S[4], 89), (S[5], 64), (S[5] + 0.4, 21), (S[5] + 1.0, 9), (S[6], 7), (S[6] + 0.6, 7), (S[6] + 1.6, 100), (TOTAL, 100)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b:
            return va + (vb - va) * max(0.0, (t - a) / (b - a))
    return K[-1][1]


def counter(t):
    return f"{int(round(val(t)))}", "%"
