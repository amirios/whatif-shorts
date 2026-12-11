"""DISTANCE counter: km left to get home, frozen at the bus stop, then dropping fast on the star."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
LABEL = "K M   T O   H O M E"


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    if t < S[4] + 0.6:
        return 12.4
    if t < S[5]:
        return 12.4 - 4.2 * sm((t - S[4] - 0.6) / (S[5] - S[4] - 0.6)) ** 1.3
    if t < S[6]:
        return 8.2 - 6.9 * ((t - S[5]) / (S[6] - S[5]))
    return max(0.0, 1.3 * (1 - sm((t - S[6]) / 3.0)))


def counter(t):
    return f"{val(t):.1f}", "km"


def sinking(t):  # arrived: counter turns green
    return val(t) <= 0.001
