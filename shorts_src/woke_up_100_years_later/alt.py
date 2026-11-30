"""YEAR counter: 2026, then rolls to 2126 when you wake up."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0


def y_at(t):
    if t < S[2] + 0.3:
        return 2026
    u = min(1, (t - S[2] - 0.3) / 2.6)
    u = 1 - (1 - u) ** 3
    return 2026 + 100 * u
