"""ElevenLabs lines (audio_el/<id>.mp3 + <id>.words.json) -> audio/<id>.wav + timing.json.
Each line is cut from its first to last word, sped up a little (TEMPO) and padded; sentence starts
(from the ElevenLabs word times) are stored as `cues` (seconds from the scene start) for the cuts."""
import json, os, subprocess, numpy as np, soundfile as sf
SR = 24000; TEMPO = 1.3; GAP = 0.16
LEAD = {"s0": 0.04}; TAIL = {"s0": 0.12, "s7": 0.75}
sc = json.load(open("script.json")); os.makedirs("audio", exist_ok=True); t0 = 0
for s in sc:
    w = [x for x in json.load(open(f"audio_el/{s['id']}.words.json")) if x.get("type", "word") == "word"]
    groups = [[]]
    for i, x in enumerate(w):
        groups[-1].append(x)
        if x["text"].rstrip()[-1:] in ".?!" and i < len(w) - 1: groups.append([])
    lead = LEAD.get(s["id"], 0.1); tail = TAIL.get(s["id"], 0.22)
    out = [np.zeros(int(SR * lead))]; n = len(out[0]); cues = []; ends = []; words = []
    for gi, g in enumerate(groups):
        a, b = max(0, g[0]["start"] - 0.03), g[-1]["end"] + 0.1
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"audio_el/{s['id']}.mp3", "-ac", "1", "-ar", str(SR),
                        "-af", f"atrim={a}:{b},asetpts=PTS-STARTPTS,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,atempo={TEMPO},apad=pad_dur=0.05", "_t.wav"], check=True)
        x = sf.read("_t.wav")[0]; f = 120; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        cues.append(round(n / SR, 3)); words += [[q["text"], round(n / SR + (q["start"] - a) / TEMPO, 3), round(n / SR + (q["end"] - a) / TEMPO, 3)] for q in g]
        out.append(x); n += len(x); ends.append(round(n / SR, 3))
        if gi < len(groups) - 1: gap = np.zeros(int(SR * GAP)); out.append(gap); n += len(gap)
    out.append(np.zeros(int(SR * tail))); y = np.concatenate(out); sf.write(f"audio/{s['id']}.wav", y, SR)
    s["cues"] = cues; s["ends"] = ends; s["words"] = words
    s["dur"] = len(y) / SR
    s["timed"] = [{"who": "n", "text": s["parts"][0][1], "start": lead, "dur": n / SR - lead}]
    print(s["id"], round(t0, 2), round(s["dur"], 2), [round(t0 + c, 2) for c in cues]); t0 += round(s["dur"] * 30) / 30
json.dump(sc, open("timing.json", "w"), indent=1); print("total", round(t0, 2))
