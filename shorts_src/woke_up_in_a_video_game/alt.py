"""SCORE counter: +100 per coin, big bonus when you open the WAKE UP door."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
EV = [(S[1] + 3.35, 100)] + [(S[2] + d, 100) for d in (1.45, 2.0, 2.55, 3.1, 3.65, 4.2)] + [(S[5] + 1.6, 9299)]


def val(t):
    v = 0.0
    for te, amt in EV:
        L = 0.25 if amt <= 100 else 1.2
        v += amt * max(0.0, min(1.0, (t - te + 0.12) / L))
    return int(round(v))


def counter(t):
    return f"{val(t):,}", ""
