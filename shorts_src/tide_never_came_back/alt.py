"""DAY counter: days since the tide went out (ticks up at every time skip)."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
STEPS = [(1, 1, 1), (2, 1, 10), (3, 10, 40), (4, 40, 90), (5, 90, 97), (6, 97, 97), (7, 97, 97)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    v = 1
    for i, a, b in STEPS:
        if t >= S[i]:
            v = a + (b - a) * sm((t - S[i]) / 1.1)
    return v


def counter(t):
    return f"{int(round(val(t)))}", ""


def sinking(t):
    return t >= S[6]
