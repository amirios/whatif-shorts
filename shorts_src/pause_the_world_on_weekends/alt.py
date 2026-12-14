"""WEEKEND LEFT counter (HH:MM): Saturday 9:00 = 39:00 left; ticks down while you play, 00:01 on Sunday 23:59, 00:00 at the end."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
# (scene, offset, from, to, duration) in minutes left
STEPS = [(3, 0.0, 39 * 60, 31 * 60 + 20, 4.4), (4, 0.0, 31 * 60 + 20, 14 * 60 + 5, 5.2), (5, 0.0, 14 * 60 + 5, 1, 1.2), (7, 3.6, 1, 0, 0.1)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 39 * 60
    for i, o, a, b, d in STEPS:
        if t >= S[i] + o:
            v = a + (b - a) * sm((t - S[i] - o) / d)
    return v


def counter(t):
    m = int(round(val(t)))
    return f"{m // 60:02d}:{m % 60:02d}", "h"


def sinking(t):  # red in the last minute of the weekend
    return val(t) < 1.5
