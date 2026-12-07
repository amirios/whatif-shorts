"""YOUR HEIGHT counter (cm): quietly shrinks the whole video, the clue to the twist."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
K = [(0, 170), (S[1], 170), (S[2], 120), (S[3], 60), (S[4], 25), (S[5], 12), (S[6], 6), (S[6] + 3.4, 3), (TOTAL + 1, 3)]


def val(t):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if a <= t < b:
            return round(va + (vb - va) * (t - a) / (b - a))
    return K[-1][1]


def counter(t):
    return str(val(t)), "cm"
