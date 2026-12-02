"""TREE HEIGHT counter: grows with the story, 1 m an hour, then day ten above the clouds."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 1.1), (S[1], 1.9), (S[1] + 1.3, 2.7), (S[2] - 0.01, 3.2), (S[2], 14), (S[3] - 0.01, 18), (S[3], 22), (S[4] - 0.01, 34),
     (S[4], 41), (S[5] - 0.01, 49), (S[5], 236), (S[6] - 0.01, 244), (S[6], 245), (S[7], 250), (TOTAL + 1, 251)]


def h(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return math.exp(math.log(va) + (math.log(vb) - math.log(va)) * u)
    return K[-1][1]


def counter(t):
    v = h(t)
    return (f"{v:.1f}" if v < 10 else f"{int(v)}"), "m"
