"""ElevenLabs lines -> audio/*.wav + timing.json. Each sentence is cut out with the word times returned by ElevenLabs, trimmed, sped up a little and re-spaced with chosen gaps (room for the knocks)."""
import json, subprocess, numpy as np, soundfile as sf
SR = 24000; TEMPO = 1.23
CFG = {  # id: (lead-in, [(raw start, raw end, gap after), ...])
 "s0": (.03, [(0, 3.0, .12)]),
 "s1": (.05, [(0, 1.75, .16), (4.08, 6.6, .25)]),
 "s2": (.05, [(0, 1.7, .72), (1.8, 3.7, 1.05)]),
 "s3": (.05, [(0, 1.3, .3), (1.36, 3.12, .1), (3.14, 5.44, .2)]),
 "s4": (.08, [(0, 2.45, .1), (2.48, 5.14, .4)]),
 "s5": (.05, [(0, 2.98, .12), (3.0, 4.28, .12), (4.28, 5.64, .12), (5.64, 7.54, .25)]),
 "s6": (.05, [(0, 1.7, .4), (1.75, 3.4, .35)]),
 "s7": (.1, [(.2, 1.95, .25), (2.0, 3.4, 1.25), (4.72, 7.47, .6)])}
sc = json.load(open("script.json")); t0 = 0
for s in sc:
    lead, segs = CFG[s["id"]]
    out = [np.zeros(int(SR * lead))]; s["cues"] = []; s["ends"] = []; n = len(out[0])
    for a, b, gap in segs:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR), "-af", f"atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={TEMPO}", "_t.wav"], check=True)
        x = sf.read("_t.wav")[0]; e = np.convolve(np.abs(x), np.ones(240) / 240, "same"); ok = np.where(e > e.max() * .02)[0]
        x = x[max(0, ok[0] - 480):ok[-1] + 1200]; f = 160; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        s["cues"].append(round(n / SR, 3)); n += len(x); s["ends"].append(round(n / SR, 3)); g = np.zeros(int(SR * gap)); n += len(g); out += [x, g]
    y = np.concatenate(out); sf.write(f"audio/{s['id']}.wav", y, SR); s["dur"] = len(y) / SR
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in s["cues"]], [round(t0 + c, 2) for c in s["ends"]]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
