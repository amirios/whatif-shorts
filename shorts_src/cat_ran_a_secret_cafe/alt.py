"""TIME counter: the clock ticks from 3:00 AM while you follow your cat."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
STEPS = [(1, 0, 0), (2, 0, 2), (3, 2, 5), (4, 5, 7), (5, 7, 9), (6, 9, 10), (7, 10, 11)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 0
    for i, a, b in STEPS:
        if t >= S[i]:
            v = a + (b - a) * sm((t - S[i]) / 1.1)
    return v


def counter(t):
    return f"3:{int(round(val(t))):02d}", "AM"


def sinking(t):  # the cats are staring: counter turns cat-eye green
    return t >= S[5] + 1.0
