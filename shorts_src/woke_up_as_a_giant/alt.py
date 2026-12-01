"""YOUR HEIGHT counter: grows from 6 m to 850 m, then snaps back to 1.8 m when you wake up."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 6), (S[1], 6.5), (S[1] + 1, 11), (S[2] - 0.01, 12.5), (S[2], 19), (S[3] - 0.01, 23), (S[3], 34), (S[4] - 0.01, 38),
     (S[4], 92), (S[5] - 0.01, 105), (S[5] + 2.2, 780), (S[6] - 0.01, 850), (S[6], 1.8), (TOTAL + 1, 1.8)]


def h(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
            return math.exp(math.log(va) + (math.log(vb) - math.log(va)) * u)
    return K[-1][1]


def counter(t):
    v = h(t)
    return (f"{v:.1f}" if v < 10 else f"{int(round(v)):,}"), "m"
