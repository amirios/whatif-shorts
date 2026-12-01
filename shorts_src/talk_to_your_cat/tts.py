"""Multi-voice TTS: narrator (n) and cat (c). Writes audio/<id>.wav and timing.json with part offsets."""
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
VOICES = {"n": ("am_michael", 0.92), "c": ("af_sky", 0.95)}
scenes = json.load(open("script.json"))
SR = 24000


def trim(a):
    idx = np.where(np.abs(a) > 0.01)[0]
    return a[max(idx[0] - 600, 0): idx[-1] + 900]


for s in scenes:
    chunks, parts_t, t = [], [], 0.25 if s["id"] != "s0" else 0.1
    chunks.append(np.zeros(int(SR * t)))
    for part in s["parts"]:
        who, text = part[0], part[1]
        v, sp = VOICES[who]
        a, sr = k.create(text, voice=v, speed=sp, lang="en-us")
        a = trim(np.asarray(a, dtype=np.float64))
        if who == "c":
            a = a * 0.95
        parts_t.append({"who": who, "text": text, "start": t, "dur": len(a) / SR})
        chunks.append(a)
        t += len(a) / SR
        gap = part[2] if len(part) > 2 else 0.45
        chunks.append(np.zeros(int(SR * gap)))
        t += gap
    a = np.concatenate(chunks)
    sf.write(f"audio/{s['id']}.wav", a, SR)
    s["dur"] = len(a) / SR
    s["timed"] = parts_t
    print(s["id"], round(s["dur"], 2))
json.dump(scenes, open("timing.json", "w"), indent=1)
print("total", round(sum(s["dur"] for s in scenes), 2))
