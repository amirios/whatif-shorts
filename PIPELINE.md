# What If Shorts — production pipeline

Channel: YouTube @whatifthathappeneddd (Windsor connector `youtube`, account `131810`).
One run = one new Short, published publicly. 4 runs per day.

## Style rules (from Amir — do not drift)
- **Rendered 3D**, three.js, like `template/fly3d` (sky shader, fog, lights, instanced city, shader clouds, low-poly cat).
- **First person**: the camera IS the viewer ("you"). No third-person shots of "you".
- English narration, 2nd person ("You wake up…"), calm and cinematic, 35–50 s.
- Relatable sci-fi "What if…" premise (see `topics.md`). Each step escalates; twist or emotional beat at the end; CTA question for comments.
- Overlay (see `compose.py`): serif title big for the hook, then small at the top; ONE ticking number with a spaced label (ALTITUDE, DAY, DEPTH, SECONDS LEFT, YEAR…); short italic serif captions sentence by sentence.
- Sound: calm lo-fi music (keys + soft kick, ducked under voice), soft SFX that match the action. **Keep the cat meow** (`meow()` in `audio.py`) — a cat appears in the story when it fits.
- Voice: Kokoro `am_michael` speed 0.92 (narrator).

## Setup in a fresh session
```bash
git clone --depth 1 https://github.com/amirios/whatif-shorts /home/claude/whatif-shorts
mkdir -p /home/claude/tts && cd /home/claude/tts
curl -sL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
curl -sL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
pip install --break-system-packages -q kokoro-onnx soundfile playwright
mkdir -p /home/claude/work && cp /home/claude/whatif-shorts/template/fly3d/* /home/claude/work/ && cd /home/claude/work && npm install three@0.170.0
```
Chrome is at `/usr/bin/google-chrome` (capture.py uses SwiftShader WebGL; ~0.6 s/frame/worker, run 2 workers on different PORT values).

## Steps
1. Pick the first unchecked topic in `topics.md`.
2. Write `script.json` (scene ids s0..sN, parts `[["n", text]]`); run `tts.py`.
3. Write a new `scene.html` for the story: same structure as the template (`window.setup(starts,total)`, `window.renderAt(t)` returning a JPEG data URL, keyframed first-person camera K[] with Catmull-Rom position + smoothstep look target).
4. Preview 8–10 frames (`capture.py preview t1 t2 …`) and LOOK at them; fix darkness, clipping through geometry, empty frames, before the full render.
5. Render all frames (2 workers), write a matching counter in `alt.py` (or rename), adapt `audio.py` SFX timings and `compose.py` label, then `compose.py out.mp4`.
6. Check 4 frames of the final mp4 and the audio levels.
7. Copy to `videos/<slug>.mp4`, tick the topic in `topics.md`, commit, `git push`.
8. Publish: Windsor `execute_action` youtube `upload_video`, account `131810`, `video_url` = `https://raw.githubusercontent.com/amirios/whatif-shorts/main/videos/<slug>.mp4`, title `What if …? <emoji> #shorts` (≤100 chars), description (hook line + CTA + hashtags), tags, `category_id` "24", `made_for_kids` false, `privacy_status` "public".
   - If YouTube says "rate-limited": wait 2 minutes, retry once; if it fails again, stop and report — never loop (risk of duplicates).
9. Report in one short message: title + YouTube link.
