"""Camera height over time, mirroring the keyframes in scene.html (for the HUD and the wind sound)."""
import json, math
import numpy as np

FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
# (time, camera y) - same order and values as the K array in scene.html
K = [(0.0, 33.05), (S[1] + 0.3, 33.1), (S[1] + 2.5, 33.9), (S[2] + 0.2, 34.4), (S[2] + 3.5, 34.5),
     (S[3] + 0.8, 34.0), (S[3] + 3.6, 33.9), (S[4] + 1.8, 45), (S[5] - 0.2, 85), (S[5] + 3.0, 230),
     (S[6], 320), (S[6] + 3.5, 780), (S[7], 1000), (S[8], 1080), (TOTAL + 1, 1110)]


def cr(p0, p1, p2, p3, u):
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def y_at(t):
    i = 0
    while i < len(K) - 2 and t > K[i + 1][0]:
        i += 1
    u = min(1, max(0, (t - K[i][0]) / (K[i + 1][0] - K[i][0])))
    g = lambda j: K[max(0, min(len(K) - 1, j))][1]
    return cr(g(i - 1), g(i), g(i + 1), g(i + 2), u)


TT = np.arange(0, TOTAL + 0.5, 1 / FPS)
ALT = np.array([y_at(x) for x in TT])
