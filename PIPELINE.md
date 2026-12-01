# What If Shorts — production pipeline

Channel: YouTube @whatifthathappeneddd (Windsor connector `youtube`, account `131810`).
One run = one new Short. 3 runs per day (11:13, 16:13, 21:13 Casablanca).
**Publishing pace (Amir, 2026-12-01): max 2-3 videos per day, ONE upload per run, never several at once** (8 Shorts made public within 2 minutes got 0 views).

## Pause (check FIRST, before any setup)
If `.github/pause_until` exists and contains a date (YYYY-MM-DD) that is today or later in Africa/Casablanca time: do NOT produce or publish anything this run. Just report in French "Pause jusqu'au <date> inclus, rien publié" and stop. Once the date is past, ignore the file.

## Style rules (from Amir — do not drift)
- **Rendered 3D**, three.js, like `template/fly3d` (sky shader, fog, lights, instanced city, shader clouds, low-poly cat).
- **First person**: the camera IS the viewer ("you"). No third-person shots of "you".
- English narration, 2nd person ("You wake up…"), calm and cinematic, 35–50 s.
- Relatable sci-fi "What if…" premise (see `topics.md`). Each step escalates; twist or emotional beat at the end; CTA question for comments.
- Overlay (see `compose.py`): serif title big for the hook, then small at the top; ONE ticking number with a spaced label (ALTITUDE, DAY, DEPTH, SECONDS LEFT, YEAR…); short italic serif captions sentence by sentence.
- Sound: calm lo-fi music (keys + soft kick, ducked under voice), soft SFX that match the action. **Keep the cat meow** (`meow()` in `audio.py`) — a cat appears in the story when it fits.
- Voice (Amir's choice, 2026-12-01 — always use it): **voice E** = Kokoro `am_echo` speed 1.1 + FX (pitch x1.08, compressor, treble), synthesised clause by clause with real pauses at commas (0.22 s), full stops (0.42 s) and "..." (0.6 s). Use `template/tts_voiceE.py` as tts.py. Write scripts with plenty of commas and full stops so the intonation breathes.
- Music: Amir adds trending sounds himself inside TikTok / YouTube Shorts (licensed there). Never download or embed copyrighted songs. Deliver TWO files per video: `<slug>.mp4` (calm original music bed + voice + SFX) and `<slug>_SANS_MUSIQUE.mp4` (voice + SFX only; see `template/audio_nomusic_example.py`). Publish the full version; commit both.

## Detail rules (Amir, 2026-11-29) — "lots of things to look at"
Not realism — visual richness. Every shot must be full of objects and small motion:
- Use `template/props.js` (copy next to scene.html, `import * as P from './props.js'`): bookshelf, desk+laptop, lamp, plant, mug, rug, frames, fairy lights, clock, sofa, bed, cat, tree, car, street lamp, bench, bird, house, planet, asteroid, hologram, dust, scatter(). See `template/props_demo.html` / `props_demo.jpg` for a dressed room.
- Each location: at least 15–25 distinct props, in foreground + midground + background layers. Rooms get shelves, plants, frames, fairy lights, a clock, scattered small objects. Outdoors gets trees, cars, lamps, benches, birds, houses, lit windows.
- Something always moves: dust/particles, blinking lights, birds, cars, steam, clouds, a cat's tail/head.
- Small storytelling details the viewer can spot (clock showing the story's time, sticky notes, photos, a mug, a cat reacting).
- 3–5 different locations or big visual changes per video. Bright, colourful palettes are welcome (not only dark night scenes).

## Theme rotation (avoid looking mass-produced)
Never two videos in a row from the same theme group, and vary palette, time of day, counter type and opening location. Groups: HOME (everyday life twisted), SPACE, NATURE/WEATHER, OCEAN, CITY/FUTURE, TIME, SIZE/BODY, ANIMALS. `topics.md` is already ordered to rotate — take the first unchecked line. When the list runs low, add new topics yourself following the rotation.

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
8. Publish. **GitHub Action first**: `.github/workflows/publish.yml` uploads the oldest "NOT published yet" video 3 times a day (one per run) with Amir's own YouTube API key (secrets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN) and updates topics.md itself.
   - If `.github/youtube_api_active` exists: do NOT publish from the routine (the Action does it) — just push the video.
   - Otherwise (Action not set up yet, or `.github/youtube_api_locked` exists = uploads forced private until Google's API audit): publish with Windsor as below.
   Windsor fallback: upload ONLY the single oldest "NOT published yet" video per run (never a second one, even if more are waiting). Windsor `execute_action` youtube `upload_video`, account `131810`, `video_url` = `https://raw.githubusercontent.com/amirios/whatif-shorts/main/videos/<slug>.mp4`, title `What if …? <emoji> #shorts` (≤100 chars), description (hook line + CTA + hashtags), tags, `category_id` "24", `made_for_kids` false, `privacy_status` "public".
   - If YouTube says "rate-limited": wait 2 minutes, retry once; if it fails again, stop and report — never loop (risk of duplicates).
9. Report in one short message: title + YouTube link.
