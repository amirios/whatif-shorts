"""PLANTS AWAKE counter: ticks up as more plants wake up; turns red when they hand you the note."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
# (scene, from, to, duration)
STEPS = [(0, 0, 15, 2.6), (1, 15, 17, 1.5), (2, 17, 18, 0.5), (3, 18, 41, 2.6), (4, 41, 46, 2.0), (6, 46, 47, 0.6)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 0
    for i, a, b, d in STEPS:
        if t >= S[i] + (0.25 if i == 0 else 0):
            v = a + (b - a) * sm((t - S[i] - (0.25 if i == 0 else 0)) / d)
    return v


def counter(t):
    return f"{int(round(val(t)))}", ""


def sinking(t):  # the note: counter turns angry red
    return t >= S[7] + 0.6
