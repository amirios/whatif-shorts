"""MINUTES LATE counter: 23 in the jam, melts to 0 once the bus flies, then turns into DAYS and finally 40 YEARS LATE."""
import json
FPS = 30
sc = json.load(open("timing.json"))
S, t0 = [], 0.0
for s in sc:
    S.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
D0 = S[5] + 1.5   # minutes -> days
Y0 = S[6] + 1.7   # days -> years
Y1 = S[6] + 4.0   # "forty"


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def val(t):
    if t < S[2]: return 23 + int(max(0, t - S[1]) / 1.6), "min", "M I N U T E S   L A T E"
    if t < S[5]: return round(26 * (1 - sm((t - S[2]) / (S[4] + 0.9 - S[2])))), "min", "M I N U T E S   L A T E"
    if t < D0: return round(1439 * ((t - S[5]) / (D0 - S[5])) ** 2), "min", "M I N U T E S   L A T E"
    if t < Y0: return 1 + round(363 * ((t - D0) / (Y0 - D0)) ** 1.6), "days", "D A Y S   L A T E"
    return 1 + round(39 * sm((t - Y0) / (Y1 - Y0))), "years", "Y E A R S   L A T E"


def counter(t):
    v, u, _ = val(t)
    return f"{v:,}", u


def label(t):
    return val(t)[2]


def color(t):
    v, u, _ = val(t)
    return (255, 120, 110) if u == "years" or t < S[2] else (150, 255, 190) if t < S[5] and v == 0 else (200, 235, 255)
