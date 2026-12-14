"""Narration with ElevenLabs (Amir, 2026-12-12: replaces voice E, which glitched and was hard to understand).

Before running this script:
  1. For each scene of script.json, generate the line with the ElevenLabs connector:
     creative_generate_speech(prompt=<scene text>, model_id="eleven_v4",
                              voice_id="sCu4YJz4SIkvqnpzbD70" (Alex - YouTube Narrator & Storyteller),
                              generations_count=1, flow_id=<one flow for the whole video>)
     then poll creative_get_flow_run_status until all_completed; take media[0].url.
     ONE call per scene, never retry a generation (each call spends credits).
  2. Download each mp3 to audio_el/<id>.mp3 (curl). This needs elevenlabsusercontent.com
     to be allowed in the session's network settings.
Then: python3 tts.py  -> writes audio/<id>.wav (24 kHz mono, same format as before) and timing.json.
"""
import json, os, subprocess, numpy as np, soundfile as sf

SR = 24000
MIN_DUR = {"s7": 5.0}  # optional per-scene minimum durations, e.g. {"s7": 5.2}

scenes = json.load(open("script.json"))
os.makedirs("audio", exist_ok=True)
for s in scenes:
    src = f"audio_el/{s['id']}.mp3"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", str(SR),
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-40dB:stop_silence=0.2,atempo=1.17",
                    "/tmp/_el.wav"], check=True)
    a = sf.read("/tmp/_el.wav")[0]
    lead = 0.05 if s["id"] == "s0" else 0.1
    text = " ".join(t for _, t in s["parts"])
    out = np.concatenate([np.zeros(int(SR * lead)), a, np.zeros(int(SR * 0.15))])
    sf.write(f"audio/{s['id']}.wav", out, SR)
    s["dur"] = max(len(out) / SR, MIN_DUR.get(s["id"], 0))
    s["timed"] = [{"who": s["parts"][0][0], "text": text, "start": lead, "dur": len(a) / SR}]
    print(s["id"], round(len(out) / SR, 2), "->", round(s["dur"], 2))
json.dump(scenes, open("timing.json", "w"), indent=1)
print("total", round(sum(s["dur"] for s in scenes), 2))
