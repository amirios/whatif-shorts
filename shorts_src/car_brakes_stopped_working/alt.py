"""SPEED counter (mph), synced with the voice and the dashboard needle; then BEHIND YOU (ft) for the twist."""
import json
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
TI, TSM, STOP, SNAP = C[7][1] + 1.45, C[7][1] + .48, S[8] + .1, C[4][2] + .62   # same formulas as scene.html
K = [(0, 78), (S[1] - .01, 82), (S[1], 46), (S[2], 54), (C[2][2], 60), (C[2][3], 70), (C[2][4], 80), (S[3], 84), (S[4], 79), (C[4][0] + .8, 74), (C[4][1] + .5, 71), (SNAP, 66), (S[5], 72), (S[6], 82), (TI, 88)]
G = [(S[8], 90), (S[9], 46), (S[9] + 1.45, 14.5), (TOTAL, 14.5)]
def pl(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: return x + (y - x) * (t - a) / (b - a)
    return K[-1][1]
def counter(t):
    if t >= S[9]: return f"{int(round((pl(G, t) - 4.6) * 3.28))}", "ft"
    v = pl(K, t) if t < TI else 88 * (1 - (t - TI) / (STOP - TI)) ** 1.4 if t < STOP else 0
    return f"{int(round(v))}", "mph"
def label(t): return "B E H I N D   Y O U" if t >= S[9] else "S P E E D"
def color(t):
    hot = t < S[1] or C[2][4] < t < STOP or t >= S[9]
    if hot: return (255, 70, 60) if (t * 3.2) % 1 < .55 else (255, 170, 150)
    return (255, 170, 110) if C[2][2] < t < STOP else (235, 242, 255)
