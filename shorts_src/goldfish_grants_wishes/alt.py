"""WISHES LEFT counter: 3 -> 2 -> 1 -> spins up to 1,000,000 -> 0 at the twist."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def val(t):
    if t >= S[6] + 1.6: return 0
    if t < S[2] + 0.35: return 3
    if t < S[3]: return 2
    if t < S[4] + 2.6: return 1
    u = (t - S[4] - 2.6) / 1.6
    return int(round(1 + 999999 * min(1.0, u) ** 3)) if u < 1 else 1000000
def counter(t):
    return f"{val(t):,}", ""
