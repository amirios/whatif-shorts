"""PENGUINS counter: 1 at your window, hundreds in the street, 1,203 in the park... +1 when you see your reflection."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, CU, t0 = [], [], 0.0
for s in sc:
    S.append(t0); CU.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
YOU = CU[6][1]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    if t < S[1]: return 1
    if t < S[2]: return 1 + round(39 * sm((t - S[1] - 1.2) / 2.5))          # the yard fills up
    if t < S[3]: return 40 + round(307 * sm((t - S[2]) / (S[3] - S[2])))     # hundreds
    if t < S[4]: return 347 + round(65 * sm((t - S[3]) / (S[4] - S[3])))
    if t < S[5]: return 412
    if t < S[6]: return 412 + round(791 * sm((t - S[5]) / (S[6] - S[5] - 0.3)))
    if t < YOU: return 1203
    return 1204


def counter(t): return f"{val(t):,}", ""
def label(t): return "P E N G U I N S"


def color(t):
    if t >= YOU: return (255, 160, 70)
    return (235, 245, 255)
