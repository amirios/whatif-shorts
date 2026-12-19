"""ElevenLabs lines -> audio/*.wav + timing.json. Each sentence is cut from the raw line (its silences are removed) and placed again with a short gap; cues = exact sentence starts."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
CFG = {  # id: (tempo, lead-in, tail, [raw (start, end) of each sentence], gap after each sentence in seconds)
 "s0": (1.2, .04, .06, [(0.10, 3.36)], []),
 "s1": (1.21, .12, .10, [(0.13, .96), (1.45, 2.50), (2.90, 4.52)], [.34, .16]),
 "s2": (1.24, .04, .06, [(0.03, .86), (1.07, 1.72), (2.02, 2.70), (3.04, 3.66), (3.94, 5.33), (5.49, 6.24)], [.12, .12, .12, .14, .13]),
 "s3": (1.24, .04, .10, [(0.03, 1.80), (2.08, 2.74), (2.83, 3.47), (3.86, 4.40), (4.64, 5.22), (5.48, 6.12)], [.14, .10, .14, .14, .14]),
 "s4": (1.18, .14, .12, [(0.12, .87), (1.23, 3.48)], [.22]),
 "s5": (1.21, .06, .10, [(0.13, 1.50), (1.90, 2.70), (3.13, 4.48)], [.18, .18]),
 "s6": (1.21, .04, .12, None, [.16, .16]),
 "s7": (1.1, .03, 2.35, [(0.10, 1.16)], []),
 "s8": (1.16, .48, .10, [(0.12, .95), (1.35, 2.98), (3.32, 3.84), (4.30, 4.92)], [.22, .16, .16]),
 "s9": (1.18, .10, .55, [(0.14, 1.98), (2.46, 4.40), (4.86, 5.79), (6.06, 6.74)], [.22, .24, .22])}
CFG["s6"] = (1.21, .04, .12, json.load(open("s6.json")), [.16, .16])
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    tp, lead, tail, segs, gaps = CFG[s["id"]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atempo={tp}", "_t.wav"], check=True)
    a = sf.read("_t.wav")[0]; out = [np.zeros(int(SR * lead))]; cues = []
    for k, (g0, g1) in enumerate(segs):
        x = a[int(g0 / tp * SR):int(g1 / tp * SR)].copy(); n = int(.012 * SR); x[:n] *= np.linspace(0, 1, n); m = int(.03 * SR); x[-m:] *= np.linspace(1, 0, m)
        cues.append(round(sum(map(len, out)) / SR + .03, 3)); out.append(x)
        if k < len(segs) - 1: out.append(np.zeros(int(SR * gaps[k])))
    out = np.concatenate(out + [np.zeros(int(SR * tail))]); sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = len(out) / SR; s["cues"] = cues
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in cues]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
