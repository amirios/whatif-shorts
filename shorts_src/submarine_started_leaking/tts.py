"""ElevenLabs lines -> audio/*.wav + timing.json. Each sentence is cut from the raw line (split at the middle of each pause, trimmed on energy) and placed again with a short gap; cues = exact sentence starts."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
CFG = {  # id: (tempo, lead-in, tail, split points in the raw line (middle of each pause), gap after each sentence)
 "s0": (1.14, .04, .12, [], []),
 "s1": (1.25, .08, .08, [2.10, 3.62], [.24, .22]),
 "s2": (1.25, .05, .10, [1.76], [.22]),
 "s3": (1.25, .05, .12, [1.15, 2.40], [.20, .20]),
 "s4": (1.2, .05, .26, [1.75, 3.0], [.30, .30]),
 "s5": (1.25, .06, .12, [1.12, 3.26], [.18, .18]),
 "s6": (1.2, .05, .16, [1.70, 2.70], [.30, .22]),
 "s7": (1.05, .05, 2.5, [], []),
 "s8": (1.17, .34, .12, [1.32, 2.64, 4.38, 5.5], [.24, .30, .22, .26]),
 "s9": (1.16, .08, .55, [2.5, 3.72], [.30, .20])}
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
