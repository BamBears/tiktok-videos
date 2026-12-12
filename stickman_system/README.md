# Stickman storytelling series: production playbook

TikTok **@funteentitansgoclips2**, posted through Buffer, **2 a day at 12:00 PM and 8:00 PM ET (Sam, Dec 11 2026; blocky animated stories stay 1 a day)**.
Read `STYLE.md` (series rules) before making anything. Topics: `TOPICS.md`. Post list: `queue.json`.
Finished videos live in the repo root as `smNN_<topic>.mp4` (branch `stickman-series`); Buffer pulls them from
`https://raw.githubusercontent.com/BamBears/tiktok-videos/stickman-series/<file>`.

## 0. Setup (fresh sandbox, ~5 min)
```bash
bash stickman_system/setup.sh        # pip libs, narrator voice, engine -> /home/claude/ep
```

## 1. Make one episode (N = next number, e.g. 5 -> ep05, sm05)
1. **Topic + research.** First unchecked topic in `TOPICS.md`. Search the web, verify every number/date/death toll
   in 2 sources. Write down the facts with sources before writing the script.
2. **Script** -> `/home/claude/epN/script.json` (format in `tts.py`): 14-18 natural, full sentences, gap 0, 65-80 s total (see NATURAL VOICE and PACING in STYLE.md).
   Line 1 is the hook. Gruesome but true. End on a twist line. Numbers that TTS misreads go in `"say"`.
   ```bash
   mkdir -p /home/claude/epN && python3 -I /home/claude/ep/tts.py /home/claude/epN
   ```
   Prints every word's start time. If TOTAL < 63 s, add a verified fact line and run again.
3. **Scenes** -> `/home/claude/epN/epNN.py`. Copy the structure of the newest episode in `episodes/`
   (header, `wt()`, scene functions `sX(cv, t)` that are pure functions of time, `SCENES`, `NO_CAPTIONS`, `frame()`).
   Load timings with `os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timings.json')`.
   2-3 clips (`SCENES` entries) per narration line, 30+ in total, 1.5-3 s each (STYLE.md: MORE CLIPS, MORE FUN);
   sync actions/stamps to words with `wt('word')` (n-th repeat: `wt('word', 1)`).
4. **Look before rendering** (fast, ~0.2 s per frame):
   ```bash
   EPDIR=/home/claude/epN EP=epNN python3 /home/claude/ep/stills.py 2,7,12,18,25,31,38,44,50,57,62 /home/claude/epN/sheet.png
   EPDIR=/home/claude/epN EP=epNN python3 /home/claude/ep/stills.py 25.5 /home/claude/epN/one.png full   # 1080x1920 frame
   ```
   Open the sheet AND a few full-size frames with Read. Fix: text overlapping captions (y 1260-1400), missing glyphs
   (boxes), things off-screen, figures facing the wrong way, empty-looking frames. Repeat until clean.
5. **Sound**: copy the newest `episodes/epXX/audio_mix.py`, change paths and the cue list (SFX at `wt()` times,
   score mood), run `python3 audio_mix.py` -> `mix.wav` (-14 LUFS).
6. **Render** (2 workers, ~6-8 min for 65 s). Run in the FOREGROUND with a long Bash timeout (max 600000 ms);
   split scenes across calls if needed (`render.py 0,1,2,3` then `render.py 4,5,6,7,8,9`).
   Background processes are killed a few minutes after a reply ends.
   ```bash
   EPDIR=/home/claude/epN EP=epNN python3 /home/claude/ep/render.py 0,1,2,3,4
   EPDIR=/home/claude/epN EP=epNN python3 /home/claude/ep/render.py 5,6,7,8,9
   bash /home/claude/ep/finish.sh /home/claude/epN smNN_topic.mp4     # concat + audio + check_sheet.png
   ```
   Open `check_sheet.png`. If a scene is wrong, fix it and re-render only that scene (+ the next one, which holds
   the crossfade from it), then run finish.sh again.
7. **Save**: copy `epNN.py`, `script.json`, `timings.json`, `audio_mix.py` to `stickman_system/episodes/epNN/`,
   the mp4 to the repo root, tick the topic in `TOPICS.md`, add the video to `queue.json` (status `ready`,
   with title + caption), then `git pull --rebase && git add -A && git commit && git push origin stickman-series`.
   Check the raw URL answers HTTP 200 before scheduling.

## 2. Schedule (Buffer connector)
- Organization `6b00ff141b0e893dcb26d0d8`, channel id **`6b022a34ece6dfde5f4d44cf`**. Buffer still shows this account under
  its OLD name "crazystorysfun3"; it IS @funteentitansgoclips2 (Sam confirmed, Dec 7 2026). Always use the id, never post
  to any other channel.
- Only videos **63 to 90 seconds** long may be scheduled (Sam's rule). Check with ffprobe; skip `too_short` ones.
- `list_posts` (channel, status scheduled) to see which slots are taken. Schedule the oldest `ready` video in the first free slot (12:00 PM or 8:00 PM ET, at least 30 min ahead). TWO posts per day max, one per slot.
- `create_post`: channelId, `schedulingType: "automatic"`, `mode: "customScheduled"`,
  `dueAt: "YYYY-MM-DDT14:00:00-05:00"` (or 20:00; -04:00 during daylight time), `text`: the caption,
  `assets: [{video: {url: <raw URL>}}]`, `metadata: {tiktok: {isAiGenerated: true, title: <title>}}`.
- Write `buffer_post_id`, `due_at` and `status: "scheduled"` into `queue.json`, commit, push.

## 3. Dashboard (Sam's "TikTok Command Center")
Artifact slug `7e801eb5-e7c9-4c50-b587-65faf0fbd85e` (claude-artifacts `db_write`, op `set`):
`data/cc/activity/<UTC YYYY-MM-DDTHH-MM>` = `{at: <ISO UTC>, status: "Making a video" | "Idle", detail: <one line>}`.
Write one row when starting ("Making a video: <topic>") and one when done ("Idle" + what was made/scheduled).

## Lessons learned (read these)
- Anton and Inter have no arrows or symbol glyphs: `→ ★ ✓` render as empty boxes. Use plain ASCII words, or draw shapes.
- Kokoro fp16 sometimes returns empty audio for a line; `tts.py` falls back to the q8 model automatically.
- Run TTS scripts with `python3 -I`; run the engine scripts (stills/render) without `-I` (they import stick.py).
- audio_mix.py writes mix_raw.wav; make mix.wav with `ffmpeg -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav`.
- `Fig.J` exists only after `draw()`; before drawing use `fig.joints()[0]`.
- Hex colors must be 6 digits (`'#333333'`, not `'#333'`).
- `rubble()` fills down to the screen bottom unless you pass `bottom=`.
- Keep stamps/labels away from the caption band (y 1260-1400) and from each other; check full-size frames.
- A scene file includes the crossfade from the previous scene: re-render scene N+1 after changing scene N.
