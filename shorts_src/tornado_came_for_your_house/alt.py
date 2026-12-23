"""DISTANCE counter: metres between the tornado and your house (same DKF curve as scene.html), then it moves away."""
import json
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
DIVE = S[6] + 1.05; HUSH = S[6] + 1.75; TI = S[7] - 0.4
DK = [(0, 560), (S[1] - .001, 520), (S[1], 1600), (S[2], 1300), (C[2][1], 1100), (C[2][2], 900), (S[3], 720), (S[4], 520), (S[5], 330), (C[5][1], 230), (C[5][2], 150), (S[6], 110), (DIVE, 60), (TI, 0), (TOTAL, 0)]
def lin(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: return x + (y - x) * (t - a) / (b - a)
    return K[-1][1]
def away(t): return 0 if t < TI else int(min(900, 60 + (t - TI) * 75))
def counter(t):
    if t >= TI: return str(away(t)), "m"
    return str(int(lin(DK, t))), "m"
def label(t): return "M O V I N G   A W A Y" if t >= S[7] else "D I S T A N C E"
def color(t):
    if t >= TI: return (170, 255, 200)
    d = lin(DK, t)
    if t < S[1] or d < 400: return (255, 70, 60) if (t * 3.2) % 1 < .55 else (255, 180, 160)
    return (235, 242, 255)
