"""DISTANCE counter in metres (same curve as DK in scene.html), then the air that is left when you are back at the hatch."""
import json
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
SNAP, THROW, HUSH, TI = C[1][0] + .36, S[7] + .5, S[7] + 1.05, S[8] - .5
e = .04; c3 = C[3]
DK = [(0, 3), (S[1] - e - .001, 17), (S[1] - e, 1.75), (SNAP, 1.75), (C[1][2], 2.3), (S[2], 3.4), (C[2][1], 4.6), (C[2][2], 5.8), (S[3] - e, 7.6), (c3[0], 9.6), (c3[0] + .1, 10), (c3[1], 19.6), (c3[1] + .12, 20.6), (c3[2], 25), (c3[2] + .6, 29), (c3[2] + 1.2, 30), (S[4] - e - .001, 36), (S[4] - e, 48.6), (C[4][0] + .02, 50.1), (C[4][1], 53), (S[5], 59), (S[6], 67), (S[7], 73), (THROW, 75), (THROW + .25, 74), (HUSH + .1, 66), (TI - .85, 4), (TI, 0), (TOTAL, 0)]
def lin(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: return x + (y - x) * (t - a) / (b - a)
    return K[-1][1]
def counter(t):
    if t >= S[9]: return ("4" if t < S[9] + 2.4 else "3"), "%"
    return str(int(lin(DK, t))), "m"
def label(t): return "A I R   L E F T" if t >= S[9] else "D I S T A N C E"
def color(t):
    if S[8] - .5 <= t < S[9]: return (170, 255, 200)
    if t < S[3] or (S[4] <= t < S[6]): return (235, 242, 255)
    return (255, 70, 60) if (t * 3.2) % 1 < .55 else (255, 180, 160)
