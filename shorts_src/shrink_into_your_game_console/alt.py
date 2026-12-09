"""YOUR HEIGHT counter: 175 cm -> a few mm on the TV stand -> micrometres inside the console."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
def keys():  # (time, height in mm) interpolated in log space
    return [(0, 1750), (0.6, 1750), (S[1] - 0.2, 12), (S[2] - 0.6, 9), (S[2] + 0.2, 2), (S[3], 0.4), (S[4] - 0.3, 0.05), (S[4] + 0.6, 0.008), (TOTAL, 0.008)]
def val(t):
    k = keys()
    if t <= k[0][0]: return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return math.exp(math.log(va) + (math.log(vb) - math.log(va)) * u)
    return k[-1][1]
def counter(t):
    v = val(t)
    if v >= 10: return str(int(round(v / 10))), "cm"
    if v >= 1: return f"{v:.1f}", "mm"
    return str(int(round(v * 1000))), "µm"
