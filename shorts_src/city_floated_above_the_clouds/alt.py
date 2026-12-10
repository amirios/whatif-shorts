"""ALTITUDE counter: your floating city bobs at ~3,200 m, then your island sinks."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0


def drop(t):  # same formula as scene.html
    a, b = S[5] + 0.3, S[7] + 0.5
    if t < a: return 0.0
    if t < b: return 160 * ((t - a) / (b - a)) ** 1.5
    d = t - b
    return 160 + 7 * math.sin(d * 7) * math.exp(-d * 1.6) - 2 * min(d, 1.5)


def val(t):
    if t < S[3]: return 3200 + 2 * math.sin(t * 1.3)
    if t < S[4]: return 3200 + 60 * (t - S[3]) / (S[4] - S[3]) + 1.5 * math.sin(t * 1.1)
    return max(0.0, 3180 + math.sin(t) - 3140 * drop(t) / 160)


def counter(t):
    return f"{int(round(val(t))):,}", "M"


def sinking(t):
    return t > S[5] + 0.3
