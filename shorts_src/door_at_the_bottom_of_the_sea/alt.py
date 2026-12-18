"""DEPTH counter: sinks to 600 m, melts to 0 in the hallway, then climbs again when the sea knocks."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
IN = S[6] + 1.75; K0 = S[7] + 2.62


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    if t < S[1] + 1.3: return round(528 + 72 * sm(t / (S[1] + 1.3)))
    if t < S[4] + .3: return 600
    if t < IN: return round(600 * (1 - ((t - S[4] - .3) / (IN - S[4] - .3))) ** 1.1)
    if t < K0: return 0
    return min(600, round(600 * ((t - K0) / (TOTAL - .5 - K0)) ** 2.2))


def counter(t): return f"{val(t):,}", "m"
def label(t): return "D E P T H"


def color(t):
    if t >= K0: return (255, 120, 105)
    return (150, 255, 190) if t >= IN else (200, 235, 255)
