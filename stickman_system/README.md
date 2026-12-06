# Stickman storytelling series — production system

Vertical 1080x1920, 60 fps, 1:03–2:00 per episode (the first test, Stalingrad, is 31 s).
Posted to TikTok @funteentitansgoclips2 via Buffer, 2 a day (2 PM and 8 PM ET).

## Series identity (keep consistent)
- **Narrator:** Kokoro `am_michael`, speed 1.12 (young male, warm, American). Same voice every episode.
- **Characters:** `stick.py` `Fig` — round cream heads with ink outline, colored uniform limbs, IK arms,
  expressive eyes (`open/wide/tired/closed/dead`), mouths, brows, hollow cheeks. Hats/helmets per era.
- **Look:** layered parallax backgrounds, smoke/fire/embers/snow particles, explosions with flash+shockwave+debris,
  camera push/shake, vignette + color grade. Titles in Anton, captions in Inter Display Black
  (white, yellow active word, black stroke) at y=1330, 2–3 words at a time.
- **Sound:** narration on top, original synthesized score (drone + drums), synthesized SFX, loudnorm −14 LUFS.

## Make an episode
1. `bash setup.sh` (once per sandbox).
2. Research and verify every fact. Write `LINES` + `SAY` (pronunciations) in a copy of `narration.py`,
   run it → `narration.wav` + `timings.json` (word times drive all the sync).
3. Copy `ep01.py` → `epNN.py`; write scene functions `sN(cv, t)` (pure functions of time), `SCENES`, `NO_CAPTIONS`.
   Use `wt('word')` to sync actions to the narration.
4. Draw stills at the busiest moments (`stills.py`-style) and look before rendering.
5. `python3 render.py` (one mp4 per scene, 2 workers) → concat → mux with `audio_mix.py` output.
6. Commit the mp4 to this repo, post with Buffer using the raw URL, `isAiGenerated: true`.
