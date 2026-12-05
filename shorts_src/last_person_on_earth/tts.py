"""Narration with the channel voice (voice E): Kokoro am_echo, made brighter and punchier,
with real pauses at commas, full stops and '...'. Writes audio/<id>.wav and timing.json."""
import json, re, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
VOICE, SPEED, SR = "am_echo", 1.1, 24000
PAUSE = {",": 0.22, ".": 0.42, "!": 0.42, "?": 0.45, "…": 0.6, ";": 0.3, ":": 0.3}
FX = "asetrate=24000*1.08,aresample=24000,atempo=0.97,acompressor=threshold=-18dB:ratio=4:attack=5:release=60,treble=g=3:f=4000"
RATE = 1.08 * 0.97  # how much FX speeds the audio up
MIN_DUR = {"s0": 2.6, "s5": 7.2}  # optional per-scene minimum durations, e.g. {"s0": 3.3}


def trim(a):
    idx = np.where(np.abs(a) > 0.01)[0]
    return a[max(idx[0] - 300, 0): idx[-1] + 600] if len(idx) else a


def speak(text):
    """Synthesise clause by clause so every comma / full stop gets a real pause."""
    text = text.replace("...", "…")
    pieces = re.findall(r"[^,.!?…;:]+[,.!?…;:]*", text)
    out = []
    global CL; CL = []
    for p in pieces:
        words = p.strip()
        if not re.search(r"[A-Za-z0-9]", words):
            continue
        CL.append((words, sum(len(o) for o in out) / SR / RATE))
        a, _ = k.create(words, voice=VOICE, speed=SPEED, lang="en-us")
        out.append(trim(np.asarray(a, dtype=np.float64)))
        end = words[-1]
        out.append(np.zeros(int(SR * PAUSE.get(end, 0.15))))
    return np.concatenate(out)


def fx(a):
    sf.write("/tmp/_in.wav", a, SR)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/_in.wav", "-af", FX, "-ar", str(SR), "/tmp/_out.wav"], check=True)
    return sf.read("/tmp/_out.wav")[0]


scenes = json.load(open("script.json"))
for s in scenes:
    lead = 0.05 if s["id"] == "s0" else 0.12
    chunks, timed, t = [np.zeros(int(SR * lead))], [], lead
    for who, text in s["parts"]:
        a = fx(speak(text))
        timed.append({"who": who, "text": text, "start": t, "dur": len(a) / SR, "cl": [(w, round(t + c, 2)) for w, c in CL]})
        chunks += [a, np.zeros(int(SR * 0.25))]
        t += len(a) / SR + 0.25
    a = np.concatenate(chunks)
    sf.write(f"audio/{s['id']}.wav", a, SR)
    s["dur"] = max(len(a) / SR, MIN_DUR.get(s["id"], 0))
    s["timed"] = timed
    print(s["id"], round(len(a) / SR, 2), "->", round(s["dur"], 2))
json.dump(scenes, open("timing.json", "w"), indent=1)
print("total", round(sum(s["dur"] for s in scenes), 2))
