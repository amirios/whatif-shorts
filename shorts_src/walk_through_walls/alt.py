"""WALLS PASSED counter: +1 each time you go through a wall (same crossing times as scene.html)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
CA, CB, CC = S[2] - 0.75, S[3] - 0.3, S[4] - 0.3
RUN0, RUN1, CA2 = S[5] + 0.05, S[5] + 2.5, S[5] + 2.95
CROSS = [CA, CB, CC] + [RUN0 + (1 + 3 * k) / 26.6 * (RUN1 - RUN0) for k in range(1, 9)] + [CA2]


def dark(t):
    return False


def counter(t):
    return str(sum(1 for c in CROSS if t >= c)), ""
