"""CLOCK counter: 11:59 PM -> 6:00 AM over the night with your cat."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
SIX = S[5] + 6.4
K = [[0, -1], [S[1] + 0.4, 0], [S[2], 72], [S[3], 160], [S[4], 290], [S[5], 340], [SIX, 360], [TOTAL + 5, 360]]


def minutes(t):
    i = 0
    while i < len(K) - 2 and t > K[i + 1][0]:
        i += 1
    u = min(1, max(0, (t - K[i][0]) / (K[i + 1][0] - K[i][0])))
    return K[i][1] + (K[i + 1][1] - K[i][1]) * u


def clock(t):
    m = int(minutes(t)) % 1440
    h, mm = divmod(m, 60)
    ap = "PM" if h >= 12 else "AM"
    h12 = h % 12 or 12
    return f"{h12}:{mm:02d}", ap
