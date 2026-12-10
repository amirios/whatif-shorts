"""THE TIME counter: a clock that ticks forward and jumps back 10 minutes at every rewind."""
import json, math
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
FREEZE = S[5] + 2.2
# rewind windows (for the VHS overlay + SFX)
REW = [(S[1] + 2.5, S[1] + 4.2), (S[2] + 1.5, S[2] + 2.5), (S[3] + 2.0, S[3] + 2.8), (S[4] + 1.75, S[4] + 2.6), (S[7] + 1.8, TOTAL)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def keys():  # (time, minutes since midnight)
    return [(0, 462), (S[1] + 2.5, 462), (S[1] + 4.2, 452), (S[2] - 0.01, 453),
            (S[2], 478), (S[2] + 1.5, 480), (S[2] + 2.5, 470), (S[3] - 0.01, 471),
            (S[3], 615), (S[3] + 2.0, 617), (S[3] + 2.8, 607), (S[4] - 0.01, 608),
            (S[4], 990), (S[4] + 1.75, 992), (S[4] + 2.6, 982), (S[5], 983),
            (S[7] + 1.8, 1090), (TOTAL, 462)]


def val(t):
    if S[5] + 0.3 < t < FREEZE:  # the watch goes crazy
        k = (t - S[5] - 0.3) / (FREEZE - S[5] - 0.3)
        return 983 + 107 * k + 90 * math.sin(t * (8 + 40 * k))
    if FREEZE <= t < S[7] + 1.8:
        return 1090
    k = keys()
    if t <= k[0][0]: return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            u = (t - a) / max(b - a, 1e-6)
            if vb < va and b - a < 3:  # rewinds: smooth
                u = sm(u)
            if b == TOTAL:
                u = u ** 1.6
            return va + (vb - va) * u
    return k[-1][1]


def counter(t):
    m = int(val(t)) % 1440
    h, mm = divmod(m, 60)
    ap = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    colon = ":" if not (FREEZE <= t < S[7] + 1.8) or int(t * 2) % 2 == 0 else " "
    return f"{h12}{colon}{mm:02d}", ap


def rewinding(t):
    return any(a <= t <= b for a, b in REW)


def frozen(t):
    return FREEZE <= t < S[7] + 1.8
