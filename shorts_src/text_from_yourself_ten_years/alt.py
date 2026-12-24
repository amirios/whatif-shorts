"""BATTERY counter: 23 % at midnight, drains to 1 % on the train; on the last message it turns into YEARS AHEAD 10 -> 30."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
Y0 = S[6] + 0.3   # battery -> years ahead
Y1 = S[6] + 2.4   # "twenty years"


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def batt(t):
    if t < S[5]: return round(23 + (9 - 23) * t / S[5])
    return max(1, round(9 + (1 - 9) * sm((t - S[5]) / 2.4)))


def val(t):
    if t < Y0: return batt(t), "%", "B A T T E R Y"
    if t < Y1: return 10, "years", "Y E A R S   A H E A D"
    return 10 + round(20 * sm((t - Y1) / 1.2)), "years", "Y E A R S   A H E A D"


def counter(t):
    v, u, _ = val(t)
    return f"{v}", u


def label(t):
    return val(t)[2]


def color(t):
    v, u, _ = val(t)
    if u == "years": return (255, 200, 120)
    return (255, 90, 90) if v <= 5 else (255, 200, 90) if v <= 15 else (150, 255, 190)
