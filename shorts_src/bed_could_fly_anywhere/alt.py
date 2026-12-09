"""KM FLOWN counter: 0 in the room -> city -> ocean -> desert -> snow -> 40,075 (once around the Earth)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
KEYS = None
def keys():
    return [(0, 0), (S[2] + 1.2, 0), (S[3], 4), (S[3] + 0.4, 600), (S[4], 9800), (S[4] + 2.2, 17400), (S[5], 31200), (S[5] + 1.7, 40075)]
def val(t):
    k = keys()
    if t <= k[0][0]: return 0
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u) if vb - va < 1000 else u
            return int(va + (vb - va) * u)
    return 40075
def counter(t):
    return f"{val(t):,}", "km"
