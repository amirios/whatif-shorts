"""BELL IN counter: real seconds ticking down to the school bell (rings at the twist, s7)."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0


def val(t):
    return max(0, math.ceil(S[7] - t - 1e-6))


def counter(t):
    return str(val(t)), "sec"
