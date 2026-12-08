"""STARS SINGING counter: 1 -> 2 -> 3 -> dozens -> millions -> 100 billion -> 0 (silence) -> 1 cat."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
def val(t):
    if t >= S[6] + 3.1: return 1
    if t >= S[5] + 0.45: return 0
    if t < S[2] + 2.0: return 1
    if t < S[2] + 3.3: return 2
    if t < S[2] + 4.0: return 3
    if t < S[3]: return min(46, 3 + int((t - S[2] - 4.0) * 30))
    if t < S[4]:
        u = (t - S[3]) / (S[4] - S[3]); return int(46 * (5e6 / 46) ** u)
    u = min(1.0, (t - S[4]) / (S[5] + 0.3 - S[4])); return int(5e6 * (2e4) ** u)
def counter(t):
    v = val(t)
    if t >= S[6] + 3.1: return "1", "cat"
    if v >= 1e9: return f"{v / 1e9:.0f}", "billion"
    if v >= 1e6: return f"{v / 1e6:.0f}", "million"
    return f"{v:,}", ""
