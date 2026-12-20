"""ElevenLabs lines -> audio/*.wav + timing.json. Each sentence is cut from the raw line (split at the middle of each pause, trimmed on energy) and placed again with a short gap; cues = exact sentence starts."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
CFG = {  # id: (tempo, lead-in, tail, split points in the raw line (middle of each pause), gap after each sentence)
 "s0": (1.14, .04, .12, [], []),
 "s1": (1.22, .10, .10, [1.30, 2.50], [.22, .24]),
 "s2": (1.24, .05, .08, [1.22, 2.48], [.22, .24]),
 "s3": (1.20, .04, .22, [.96, 1.74], [.16, .18]),
 "s4": (1.19, .08, .42, [1.60], [.34]),
 "s5": (1.23, .08, .10, [1.80, 3.14], [.16, .20]),
 "s6": (1.21, .05, .14, [1.02, 3.02, 3.82], [.16, .16, .16]),
 "s7": (1.05, .05, 2.45, [], []),
 "s8": (1.18, .34, .12, [1.36, 3.0, 4.30], [.36, .26, .22]),
 "s9": (1.16, .10, .55, [2.52, 3.96], [.26, .22])}
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    tp, lead, tail, cuts, gaps = CFG[s["id"]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atempo={tp}", "_t.wav"], check=True)
    a = sf.read("_t.wav")[0]; out = [np.zeros(int(SR * lead))]; cues = []
    w = int(.01 * SR); env = np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same")); th = .045 * env.max()
    b = [0] + [int(c / tp * SR) for c in cuts] + [len(a)]
    for k in range(len(b) - 1):
        on = np.where(env[b[k]:b[k + 1]] > th)[0]; i0 = max(b[k], b[k] + on[0] - int(.03 * SR)); i1 = min(b[k + 1], b[k] + on[-1] + int(.06 * SR))
        x = a[i0:i1].copy(); n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); m = int(.03 * SR); x[-m:] *= np.linspace(1, 0, m)
        cues.append(round(sum(map(len, out)) / SR + .03, 3)); out.append(x); print("   ", s["id"], k, round(i0 / SR * tp, 2), round(i1 / SR * tp, 2))
        if k < len(b) - 2: out.append(np.zeros(int(SR * gaps[k])))
    out = np.concatenate(out + [np.zeros(int(SR * tail))]); sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = len(out) / SR; s["cues"] = cues
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in cues]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
