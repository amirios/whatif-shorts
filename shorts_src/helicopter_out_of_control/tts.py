"""ElevenLabs lines -> audio/*.wav + timing.json. No inner-silence cutting, so word times returned by ElevenLabs stay exact (sentence starts below, in raw seconds)."""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 24000
CFG = {  # id: (tempo, lead-in, tail, [raw start of each sentence])
 "s0": (1.16, .03, .06, [.08]), "s1": (1.22, .06, .04, [.24, 1.44, 3.28]), "s2": (1.2, .04, .02, [.08, 1.28, 2.16, 2.88, 3.6]),
 "s3": (1.14, .05, .1, [.08, 1.2]), "s4": (1.22, .06, .25, [.08, 2.48]), "s5": (1.2, .3, .0, [.24, 1.52, 3.04, 4.4, 5.52]),
 "s6": (1.03, .05, .2, [.16, 1.84]), "s7": (1.14, .85, .1, [.16, 1.6, 3.2]), "s8": (1.1, .08, .95, [.16, 2.08, 4.08])}
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    tp, lead, tail, raw = CFG[s["id"]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atempo={tp}", "_t.wav"], check=True)
    a = sf.read("_t.wav")[0]
    if s["id"] == "s8":   # the quoted line comes out of the cockpit radio
        i, j = int(1.98 / tp * SR), int(3.92 / tp * SR); x = sosfilt(butter(4, [480, 2900], "band", fs=SR, output="sos"), a[i:j])
        x = np.tanh(x / np.abs(x).max() * 3.2) * .5; x += sosfilt(butter(2, [700, 3000], "band", fs=SR, output="sos"), np.random.default_rng(1).standard_normal(len(x))) * .02
        f = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / 400); a[i:j] = x * f * np.abs(a).max() * 1.1
    out = np.concatenate([np.zeros(int(SR * lead)), a, np.zeros(int(SR * tail))]); sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = len(out) / SR; s["cues"] = [round(lead + r / tp, 3) for r in raw]
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in s["cues"]]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
