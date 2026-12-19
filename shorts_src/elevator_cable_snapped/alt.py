"""FLOOR counter (same curve as scene.html), then the GAP in inches while the brake slips, then the floor that does not exist."""
import json, math
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
TB, BR, STOPT, TSM = C[1][0] + .36, C[3][0] + .95, S[4] + .12, S[7] + 1.02
TI = TSM + 1.25; TC = TI + 1.14
K = [(0, 79), (S[1] - .03, 63), (S[1] - .02, 80), (TB, 80), (TB + .6, 79.5), (TB + 1.2, 78), (S[2], 75.5), (C[2][1], 70.4), (C[2][2], 60.4), (C[2][3], 50.4), (C[2][4], 47), (S[3], 43.5), (BR, 42.6), (C[3][3], 40.4), (C[3][4], 30.4), (C[3][5], 20.4), (S[4] - .1, 13.4), (STOPT, 12.671)]
def lin(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: return x + (y - x) * (t - a) / (b - a)
    return K[-1][1]
def hsh(n): v = math.sin(n * 127.1 + 311.7) * 43758.5453; return v - math.floor(v)   # same flicker as the display in the car
def sm(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def slip(t): return .14 * sm((t - S[6] - .5) / .14) + .09 * sm((t - C[6][1] - .02) / .12) + .07 * sm((t - C[6][2] - .35) / .12) + .05 * sm((t - S[7] - .3) / .1) + .14 * max(0, min(1, (t - TSM) / (TI - TSM))) ** 2
def gap(t): return (2.12 + (12.671 * 3.5 - 3.5) - slip(t) - 42) * 39.37
def counter(t):
    if t < STOPT: return str(int(lin(K, t))), ""
    if t < C[5][1]: return ("12" if hsh(math.floor((t - STOPT) * 7)) > .5 else "14"), ""
    if t < TI: return str(int(round(gap(t)))), "in"
    if t < S[9] + .5: return "?", ""
    return "13", ""
def label(t): return "T H E   G A P" if C[5][1] <= t < TI else "F L O O R"
def color(t):
    hot = t < S[1] or TB < t < STOPT or S[6] + .5 < t < TI
    if hot: return (255, 70, 60) if (t * 3.2) % 1 < .55 else (255, 170, 150)
    return (255, 205, 110) if t >= TI else (235, 242, 255)
