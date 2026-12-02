"""CANDLES counter: one more candle every birthday, then back to 1."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
BLOW = S[6] + 2.55
# (time, value) keyframes; values roll quickly between them
K = [(0, 20), (S[1] + 0.1, 20), (S[1] + 0.5, 21), (S[2], 21), (S[2] + 0.7, 25), (S[3], 25), (S[3] + 1.0, 60), (S[4], 60), (S[4] + 1.0, 90),
     (BLOW, 90), (S[6] + 3.05, 1), (TOTAL + 1, 1)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            return round(va + (vb - va) * u)
    return K[-1][1]


def counter(t):
    return str(val(t)), ""
