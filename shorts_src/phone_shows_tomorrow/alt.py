"""Clock counter (time of day) - same scene timing as scene.html."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
BASE = [(0, 7 * 60), (S[2], 8 * 60 + 12), (S[3], 10 * 60 + 45), (S[4], 16 * 60 + 20)]


def dark(t):
    return False


def minutes(t):
    if t >= S[5]:
        return 23 * 60 + 59 if t < S[5] + 0.35 else 24 * 60 + int((t - S[5] - 0.35) / 2.5)
    b = [x for x in BASE if x[0] <= t][-1]
    return b[1] + int((t - b[0]) / 1.2)


def counter(t):
    m = minutes(t) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}", ""


def label(t):
    return "T O M O R R O W" if t >= S[5] + 0.35 else "T O D A Y"
