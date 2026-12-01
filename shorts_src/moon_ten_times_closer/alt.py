"""MOON DISTANCE counter: 384,400 km -> 38,440 km (ten times closer) -> back at dawn."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
FAR, NEAR = 384400, 38440


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def km(t):
    if t < S[1]:
        return FAR
    if t < S[5]:
        u = sm((t - S[1]) / (S[2] + 1 - S[1]))
        return FAR * (NEAR / FAR) ** u
    u = sm((t - S[5]) / (S[6] + 1.5 - S[5]))
    return NEAR * (FAR / NEAR) ** u


def counter(t):
    return f"{int(round(km(t) / 10) * 10):,}", "km"
