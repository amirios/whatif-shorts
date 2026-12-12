"""HOURS LEFT counter: counts down the day of upward rain; at midnight hits 0, then the forecast resets it to 24 in red."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
# (scene, offset, from, to, duration)
STEPS = [(0, 0.3, 24, 24, 0.1), (1, 0.2, 24, 17, 1.6), (2, 0.2, 17, 15, 2.5), (3, 0.2, 15, 12, 3.5), (4, 0.2, 12, 9, 3.0), (5, 0.2, 9, 5, 3.0), (6, 0.1, 5, 0, 0.9)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 24
    for i, o, a, b, d in STEPS:
        if t >= S[i] + o:
            v = a + (b - a) * sm((t - S[i] - o) / d)
    if t >= S[7] + 1.7:
        v = 24
    return v


def counter(t):
    return f"{int(round(val(t)))}", ""


def sinking(t):  # tomorrow's forecast: the counter resets to 24 in red
    return t >= S[7] + 1.7
