"""SNOWFLAKES counter: ticks up gently, explodes when the globe is shaken."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 1204317), (S[4] + 0.6, 1204317 + int((S[4] + 0.6) * 911)), (S[4] + 2.6, 6800000), (S[5] + 1.5, 9870000), (S[6], 9874120), (TOTAL, 9874120 + int((TOTAL - S[6]) * 911))]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b:
            u = max(0.0, (t - a) / (b - a))
            return va + (vb - va) * u
    return K[-1][1]


def counter(t):
    v = int(val(t)) + int(t * 37) % 7
    return f"{v:,}", ""
