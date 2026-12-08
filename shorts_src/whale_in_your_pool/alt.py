"""WHALE LENGTH counter: grows 4 -> 12 m, resets to 1 m at the twist (the babies)."""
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
    if t >= S[7] + 1.2: return 1
    if t < S[3]: return 4
    if t < S[4]: return round(4 + 5 * sm((t - S[3]) / (S[4] - S[3])))
    return round(9 + 3 * sm((t - S[4]) / 1.5))
def counter(t):
    return str(val(t)), "m"
