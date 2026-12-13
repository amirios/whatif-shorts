"""DISTANCE TO PHONE counter (cm): ticks down as you cross the giant room, hits 0 at the phone."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
# (scene, offset, from, to, duration)
STEPS = [(1, 0.0, 300, 300, 0.1), (2, 0.2, 300, 245, 2.4), (3, 0.0, 245, 238, 3.5), (4, 0.4, 238, 110, 4.4), (5, 0.2, 110, 0, 3.2)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 300
    for i, o, a, b, d in STEPS:
        if t >= S[i] + o:
            v = a + (b - a) * sm((t - S[i] - o) / d)
    return v


def counter(t):
    return f"{int(round(val(t)))}", "cm"


def sinking(t):  # turns red when you reach the phone
    return val(t) < 0.5
