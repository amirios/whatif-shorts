"""ElevenLabs lines -> audio/*.wav + timing.json. Word times returned by ElevenLabs stay exact: raw sentence starts below, `cut` = raw seconds removed at the start."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
CFG = {  # id: (tempo, cut, lead-in, tail, [raw start of each sentence], [silent raw ranges removed])
 "s0": (1.17, .16, .03, .0, [.24], []), "s1": (1.2, .18, .06, .0, [.24, 1.6, 2.88], [(1.15, 1.45)]), "s2": (1.2, .1, .03, .0, [.16, 1.2, 2.08, 2.96, 3.84], []),
 "s3": (1.16, .06, .03, .05, [.13, .88, 2.24], []), "s4": (1.18, .04, .04, .2, [.08, 1.12, 2.44], []), "s5": (1.22, .18, .05, .0, [.24, 1.52, 3.28], [(1.15, 1.4)]),
 "s6": (1.17, .1, .03, .0, [.16, 1.52, 2.4], []), "s7": (1.12, .04, .03, 1.6, [.08, 1.28], []), "s8": (1.14, .1, .75, .1, [.16, 1.68, 3.3], [(1.25, 1.6)]), "s9": (1.18, .18, .06, .45, [.24, 3.28, 4.7], [(2.9, 3.15)])}
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    tp, cut, lead, tail, raw, gaps = CFG[s["id"]]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(cut), "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atempo={tp},afade=t=in:d=0.02", "_t.wav"], check=True)
    a = sf.read("_t.wav")[0]
    for g0, g1 in reversed(gaps):   # shorten pauses (10 ms cross-fade)
        i, j = int((g0 - cut) / tp * SR), int((g1 - cut) / tp * SR); print("gap level", np.abs(a[i:j]).max().round(3)); n = 240; f = np.linspace(0, 1, n); a = np.concatenate([a[:i], a[i:i + n] * (1 - f) + a[j:j + n] * f, a[j + n:]])
    raw = [r - sum(g1 - g0 for g0, g1 in gaps if g1 <= r) for r in raw]
    out = np.concatenate([np.zeros(int(SR * lead)), a, np.zeros(int(SR * tail))]); sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = len(out) / SR; s["cues"] = [round(lead + (r - cut) / tp, 3) for r in raw]
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in s["cues"]]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
