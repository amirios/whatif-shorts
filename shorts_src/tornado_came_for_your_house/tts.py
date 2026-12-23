"""ElevenLabs lines -> audio/*.wav + timing.json. Sentences are cut at the middle of the pause between the
ElevenLabs word timings (words.json), trimmed on energy, and placed again with a short gap; cues = exact sentence starts."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
W = json.load(open("words.json"))
CFG = {  # id: (tempo, lead-in, tail, gap after each sentence)
 "s0": (1.15, .04, .1, .2),
 "s1": (1.24, .06, .08, .16),
 "s2": (1.27, .05, .08, .14),
 "s3": (1.22, .05, .1, .18),
 "s4": (1.25, .05, .1, .18),
 "s5": (1.2, .05, .14, .2),
 "s6": (1.1, .05, 2.25, .2),
 "s7": (1.25, .22, .08, .2),
 "s8": (1.2, .08, .4, .22)}
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    tp, lead, tail, gap = CFG[s["id"]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atempo={tp}", "_t.wav"], check=True)
    a = sf.read("_t.wav")[0]
    ws = [w for w in W[s["id"]] if not w["text"].startswith("[")]
    cuts = []
    for w, nx in zip(ws, ws[1:]):
        if w["text"].rstrip('"')[-1] in ".?!": cuts.append((w["end"] + nx["start"]) / 2)
    w = int(.01 * SR); env = np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same")); th = .045 * env.max()
    b = [0] + [int(c / tp * SR) for c in cuts] + [len(a)]
    out = [np.zeros(int(SR * lead))]; cues = []
    for k in range(len(b) - 1):
        on = np.where(env[b[k]:b[k + 1]] > th)[0]; i0 = max(b[k], b[k] + on[0] - int(.03 * SR)); i1 = min(b[k + 1], b[k] + on[-1] + int(.07 * SR))
        x = a[i0:i1].copy(); n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); m = int(.03 * SR); x[-m:] *= np.linspace(1, 0, m)
        cues.append(round(sum(map(len, out)) / SR + .03, 3)); out.append(x)
        if k < len(b) - 2: out.append(np.zeros(int(SR * gap)))
    out = np.concatenate(out + [np.zeros(int(SR * tail))]); sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = len(out) / SR; s["cues"] = cues
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in cues]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
