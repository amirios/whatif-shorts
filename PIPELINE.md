# What If Shorts — production pipeline

Channel: YouTube @whatifthathappeneddd (Windsor connector `youtube`, account `131810`).
One run = one new Short. **1 run per day (11:13 Casablanca) = 1 video per day** (Amir, 2026-12-12).
**Publishing pace (Amir, 2026-12-01): max 2-3 videos per day, ONE upload per run, never several at once** (8 Shorts made public within 2 minutes got 0 views).

## Pause (check FIRST, before any setup)
If `.github/pause_until` exists and contains a date (YYYY-MM-DD) that is today or later in Africa/Casablanca time: do NOT produce or publish anything this run. Just report in French "Pause jusqu'au <date> inclus, rien publié" and stop. Once the date is past, ignore the file.

## READY VIDEO (check right after the pause check)
Amir sometimes asks to see a video the day before. If `videos/READY.json` exists and its `publish_date` is today or earlier (Africa/Casablanca):
do NOT produce a new video this run (no ElevenLabs generation). Publish the one described in the file (title, description, tags, category 24, made_for_kids false, public, `video_url` = raw.githubusercontent link of `videos/<slug>.mp4`) with the usual one-upload rule, then delete `videos/READY.json`, put the YouTube link in its topics.md line, commit, push, and send the usual final message (link, SANS MUSIQUE link, comment to pin from the file).
If `"hold": true`, publish nothing and tell Amir his video is waiting for his OK. If `publish_date` is in the future, ignore the file.

## DRAMA MODE (Amir, 2026-12-15) — for every topic tagged [DRAMA]. Overrides the "calm" rules below.
Amir: "plus dramatique" (helicopter out of control, car brakes failing…), with dramatic music and everything that goes with it. Channel data agrees (small sample, 2026-12-15): danger topics kept ~40 % of viewers past the first seconds (sun went out, rain upwards) vs ~28 % for the cute ones (cat cafe), and "sun went out" brought the most subscribers.
- **Story** (28-35 s, ~450-520 characters of script): s0 = the title question, with the picture ALREADY in the crisis at frame 1 (never a calm intro). Then: how it starts (one concrete detail breaks: a red light, a dead pedal) -> it gets worse, 3 times, each in a new place / new obstacle -> an impossible choice with seconds left -> SILENCE (~1 s) -> impact or escape -> twist -> question. Very short sentences, present tense, "you". The question must split viewers ("Jump, or stay?").
- **Believable**: real reactions and real physics (brakes fail = pump the pedal, shift down, handbrake, look for a ramp). Viewers correct mistakes in the comments, so get it right. No gore, no visible death or injury, no real brands, people, places of real accidents, or recent tragedies. YOU survive or the twist cuts away.
- **Camera**: still strictly first person, YOUR hands visible on the controls. Shake that grows with danger, hard banking, whip looks, FOV widening with speed (70 -> 95), near misses a few centimetres away, 8-10 shots instead of 8, one slow-motion moment right before the climax.
- **Picture**: high contrast, storm / dusk / night city / fire-orange + steel-blue palettes, but never too dark to read on a phone. Flashing red warning lights, sparks, smoke, rain on glass, cracks, debris, loose objects flying in the cabin, speed streaks, flickering lights. Detail rules still apply (15-25+ props per place).
- **Overlay**: countdown that matters (SECONDS LEFT, ALTITUDE, SPEED, DISTANCE TO THE EDGE), turning red and pulsing at the end, on the dark rounded panel (see `shorts_src/your_bus_could_fly/compose.py`). Captions punchy, one sentence at a time.
- **Voice**: same ElevenLabs voice (Alex) and same credit rules. eleven_v4 accepts direction tags: start tense scenes with `[tense]` or `[urgent]`, the twist with `[whispering]` or `[softly]`. Tags go ONLY in the generation prompt, never in script.json (captions). Check the durations / transcript words returned so no tag is read aloud.
- **Sound**: `template/drama_audio.py` (copy next to the scene, read its header). Original score: chase ostinato + drums + brass hits, dead silence with heartbeat, impact, fragile piano for the twist. SFX: rotor, alarm, beeps, engine, screech, rush, whoosh, clunk, creak, glass, radio, crash, heartbeat. Line every hit up with the picture. `mix()` keeps the voice >= 9 dB over the background in every scene: do not lower that target. Cat meow only if a cat really is in the story. Still no copyrighted music.
- **Reference**: `shorts_src/helicopter_out_of_control` (2026-12-15) is the quality bar: shots cut on the exact word (sentence start times from the ElevenLabs word timings, `cues` in timing.json), motion blur by sub-frames (`sub` per shot), one-word captions in big type, a clue hidden in the picture that makes people rewatch. `tts.py` there also shows the radio filter for a quoted line.
- **Render time / size**: with motion blur, allow ~35 min for the frames (2 workers, in the background). Rain + grain make huge files: re-encode at ~11 Mbps so each mp4 stays under 60 MB (hard limit 100 MB). Loudness about -13 LUFS, true peak under -1 dB (a limiter, no extra gain).
- **Do not copy-paste**: change bpm, root note, seed, palette, counter and twist from one DRAMA video to the next. No "it was a dream" and no "older you" twist again before 10 videos.
- **Compare**: when topics run low, read the YouTube stats (Windsor `get_data`: views, engaged_views, average_view_percentage, subscribers_gained per video) and order the next topics by what really holds viewers.

## Style rules (from Amir — do not drift)
- **Rendered 3D**, three.js, like `template/fly3d` (sky shader, fog, lights, instanced city, shader clouds, low-poly cat).
- **First person**: the camera IS the viewer ("you"). No third-person shots of "you".
- English narration, 2nd person ("You wake up…"), calm and cinematic, 35–50 s.
- Relatable sci-fi "What if…" premise (see `topics.md`). Each step escalates; twist or emotional beat at the end; CTA question for comments.
- Overlay (see `compose.py`): serif title big for the hook, then small at the top; ONE ticking number with a spaced label (ALTITUDE, DAY, DEPTH, SECONDS LEFT, YEAR…); short italic serif captions sentence by sentence.
- Sound (non-DRAMA topics only): calm lo-fi music (keys + soft kick, ducked under voice), soft SFX that match the action. **Keep the cat meow** (`meow()` in `audio.py`) — a cat appears in the story when it fits.
- Voice (Amir, 2026-12-12 — replaces voice E, which glitched and viewers could not understand it): **ElevenLabs** via the ElevenLabs connector, voice **Alex – YouTube Narrator & Storyteller** (`voice_id` `sCu4YJz4SIkvqnpzbD70`), model `eleven_v4`, `generations_count` 1, one call per scene, all on one flow (`creative_create_flow` first). Poll `creative_get_flow_run_status`, download each `media[0].url` to `audio_el/<id>.mp3`, then run `template/tts_elevenlabs.py` as tts.py. Never retry a generation call (it charges again). Write natural sentences (no forced commas — ElevenLabs phrases well on its own). Voice E (Kokoro) is NO LONGER used.
  - **Check first, before generating anything**: `curl -s -o /dev/null -w "%{http_code}" https://elevenlabsusercontent.com/` must not fail with a proxy 403, and the ElevenLabs tools must be loaded (ToolSearch "elevenlabs"). If either fails: produce and publish NOTHING this run, and notify Amir in French that ElevenLabs is not reachable (domain `elevenlabsusercontent.com` to allow under Settings > Capabilities, or connector to reconnect). Never fall back to voice E.
  - Credits (Amir, 2026-12-12: "tell me when I have no more credits"): call `account_get_usage` before generating; remaining = character_limit - character_count. A Short costs ~1 credit per character of script (~400; estimate with `estimate_only`).
    - If remaining < the cost of this video: produce and publish NOTHING, notify Amir in French: "Plus de crédits ElevenLabs (X restants, reset le <date of next_character_count_reset_unix>)" + the subscription_url.
    - Otherwise make the video, and AFTER it, if remaining credits are below ~1200 (about 3 videos), add one line to the final notification: "Crédits ElevenLabs bas : X restants (≈N vidéos), reset le <date>".
- Music: Amir adds trending sounds himself inside TikTok / YouTube Shorts (licensed there). Never download or embed copyrighted songs. Deliver TWO files per video: `<slug>.mp4` (original music bed, calm or DRAMA score + voice + SFX) and `<slug>_SANS_MUSIQUE.mp4` (voice + SFX only; see `template/audio_nomusic_example.py`). Publish the full version; commit both.

## Detail rules (Amir, 2026-11-29) — "lots of things to look at"
Not realism — visual richness. Every shot must be full of objects and small motion:
- Use `template/props.js` (copy next to scene.html, `import * as P from './props.js'`): bookshelf, desk+laptop, lamp, plant, mug, rug, frames, fairy lights, clock, sofa, bed, cat, tree, car, street lamp, bench, bird, house, planet, asteroid, hologram, dust, scatter(). See `template/props_demo.html` / `props_demo.jpg` for a dressed room.
- Each location: at least 15–25 distinct props, in foreground + midground + background layers. Rooms get shelves, plants, frames, fairy lights, a clock, scattered small objects. Outdoors gets trees, cars, lamps, benches, birds, houses, lit windows.
- Something always moves: dust/particles, blinking lights, birds, cars, steam, clouds, a cat's tail/head.
- Small storytelling details the viewer can spot (clock showing the story's time, sticky notes, photos, a mug, a cat reacting).
- 3–5 different locations or big visual changes per video. Bright, colourful palettes are welcome (not only dark night scenes).

## Theme rotation (avoid looking mass-produced)
Never two videos in a row from the same theme group, and vary palette, time of day, counter type and opening location. Groups: HOME (everyday life twisted), SPACE, NATURE/WEATHER, OCEAN, CITY/FUTURE, TIME, SIZE/BODY, ANIMALS. `topics.md` is already ordered to rotate — take the first unchecked line. When the list runs low, add new topics yourself following the rotation.

## Setup in a fresh session (the Kokoro download below is no longer needed: voice = ElevenLabs)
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
