"""DEPTH counter in metres (same curve as DEPK in scene.html), then the CONTACT distance on the sonar."""
import json
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
PULL = S[7] + .35; HUSH = PULL + .75; TI = S[8] - .4
DK = [(0, 468), (S[1] - .001, 474), (S[1], 300), (S[4], 303), (C[4][0] + .3, 318), (C[4][1], 400), (C[4][2], 450), (S[5], 462), (S[6], 471), (S[7], 476), (PULL, 478), (PULL + .5, 455), (HUSH, 390), (TI - .6, 110), (TI, 0), (TOTAL, 0)]
def lin(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: return x + (y - x) * (t - a) / (b - a)
    return K[-1][1]
def contact(t): return lin([(S[9], 140), (S[9] + 3, 30), (TOTAL + 1, 30)], t)
def counter(t):
    if t >= S[9]: return str(int(round(contact(t)))), "m"
    return str(int(lin(DK, t))), "m"
def label(t): return "C O N T A C T" if t >= S[9] else "D E P T H"
def color(t):
    if TI <= t < S[9]: return (170, 255, 200)
    if t < S[1] or lin(DK, t) >= 400 or t >= S[9]: return (255, 70, 60) if (t * 3.2) % 1 < .55 else (255, 180, 160)
    return (235, 242, 255)
