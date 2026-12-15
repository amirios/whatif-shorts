"""ALTITUDE counter (ft), synced with the voice; then ON BOARD 2 -> 1 for the twist."""
import json
FPS = 30
sc = json.load(open("timing.json")); S, t0, C = [], 0.0, []
for s in sc:
    S.append(t0); C.append([t0 + c for c in s["cues"]]); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
KE = C[4][1] + 0.85
K = [(0, 1480), (S[1], 1340), (S[1] + .01, 1800), (S[2], 1760), (S[3], 1420), (S[4], 1210), (KE, 1050), (C[5][1], 960), (C[5][2], 800), (C[5][3], 400), (C[5][4], 210), (S[6], 150), (C[6][1], 38), (S[7], 0)]
EMPTY = C[7][2] + 0.45
def counter(t):
    if t >= S[7] + .9: return ("1" if t >= EMPTY else "2"), ""
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b: return f"{int(round(va + (vb - va) * (t - a) / (b - a))):,}", "ft"
    return "0", "ft"
def label(t): return "O N   B O A R D" if t >= S[7] + .9 else "A L T I T U D E"
def color(t):
    if t >= S[7] + .9: return (255, 70, 60) if t >= EMPTY else (235, 242, 255)
    return (255, 70, 60) if (t < S[1] or t > C[1][1]) and (t * 3.2) % 1 < .55 else (255, 170, 150) if t > C[1][1] or t < S[1] else (235, 242, 255)
