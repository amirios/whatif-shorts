"""DAY counter - same scene timing as scene.html."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def dark(t):
    return False


def day(t):
    if t < S[3]:
        return 1
    if t < S[4]:
        return 1 + round(89 * sm((t - S[3]) / 1.6))
    if t < S[5]:
        return 90 + round(210 * sm((t - S[4]) / 1.6))
    return 300 + round(65 * sm((t - S[5]) / 1.4))


def counter(t):
    return str(day(t)), ""


def label(t):
    return "D A Y"
