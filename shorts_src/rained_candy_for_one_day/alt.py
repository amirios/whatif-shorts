"""CANDY DEPTH counter (cm): rises all day, jumps at midnight (same keys as scene.html DK)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 0), (S[1], 1), (S[2], 3), (S[3], 8), (S[4], 26), (S[5], 41), (S[6], 58), (S[6] + 2.2, 127), (TOTAL + 1, 127)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            return round(va + (vb - va) * (t - a) / (b - a))
    return K[-1][1]


def counter(t):
    return str(val(t)), "cm"
