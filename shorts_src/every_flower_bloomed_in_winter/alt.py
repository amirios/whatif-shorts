"""TEMPERATURE OUTSIDE counter: -12 C in winter -> +24 C when everything has bloomed."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
def keys():
    return [(0, -12), (S[2] + 4.8, -12), (S[3], -5), (S[4], 2), (S[5], 11), (S[6], 21), (TOTAL, 24)]
def val(t):
    k = keys()
    if t <= k[0][0]: return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return int(round(va + (vb - va) * u))
    return k[-1][1]
def counter(t):
    v = val(t)
    return (f"+{v}" if v > 0 else str(v).replace("-", "−")), "°C"
