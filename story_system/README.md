# Animated story series: production playbook

TikTok **@funteentitansgo**, posted through Buffer, **1 a day at 2:00 PM ET**.
Look: blocky 3D toy characters (square heads with drawn faces) in cozy, colorful sets, rendered in Blender (Cycles).
Story: a short creepy-or-funny first-person tale (NOT only scary: rotate funny, wholesome, adventure, romantic, sci-fi, mystery) with a twist or payoff, 63 to 120 seconds, captions one word at a time.
Read `STYLE.md` first. Ideas: `IDEAS.md`. Post list: `queue.json`. Finished videos go in the repo root as `stNN_<slug>.mp4`
on branch `stickman-series` (Buffer pulls `https://raw.githubusercontent.com/BamBears/tiktok-videos/stickman-series/<file>`).

## 0. Setup (fresh sandbox, ~5 min)
```bash
bash stickman_system/setup.sh                         # narrator voice + tts.py in /home/claude/ep
pip install --break-system-packages -q bpy            # Blender 5.x as a Python module (Cycles CPU)
mkdir -p /home/claude/stories/kit && cp story_system/kit.py story_system/compose.py story_system/sfx.py story_system/shader.py story_system/hair.py /home/claude/stories/kit/
```
The scripts expect the kit in `/home/claude/stories/kit/` and each story in `/home/claude/stories/sNN/`.

## 1. Make one story (NN = next number)
1. **Story**: pick the first unused idea in `IDEAS.md` (or write a new one in the same spirit). 16-20 short lines with gaps of 0.1-0.15 s (see PACING in STYLE.md),
   first person, a hook in line 1, escalating weirdness, a twist in the last 2 lines. Keep it kid-safe: creepy, not gory.
2. **Voice**: write `/home/claude/stories/sNN/script.json` (same format as `stories/s01/script.json`), then
   `python3 -I /home/claude/ep/tts.py /home/claude/stories/sNN` -> narration.wav + timings.json. Aim for 70-110 s total (min 63, max 120).
3. **Staging**: copy `stories/s01/s01.py` to `sNN.py` and rewrite `build()` (set, props, characters, lights) and `stage()`
   (one `cam.shot()` per beat, actions keyed to `wt('word')`). Kit API (`kit.py`):
   - `Char(name, x, y, face_dir, skin, shirt, pants, hair=short|long|bun|spiky|curly|cap, hair_col, kid=True)`;
     front is -Y, `face_dir=pi` faces +Y. Actions: `place` (hard cut), `walk` (with leg swing), `move` (glide),
     `pose(f, arm_l=(fwd, side), arm_r, leg_l, leg_r, head=(nod, turn, tilt), torso=(lean, twist))`, `rest`, `wave`,
     `shiver`, `talk`, `blink`, `expr(f, neutral|talk|smile|happy|closed|scared|shock|angry|sad|smirk|creepy)`, `hide`.
     Every character keys its start state at frame 1; anything shown later must be `hide(1, True)` first.
   - Sets: `room()`, `bed()`, `door()` (returns the hinge to animate), `window()`, `lamp()`, `box()`, `plane()`,
     textures `tex_polka/tex_stripes/tex_planks/tex_bricks`, lights `sun()/area()` + `key_light()/key_world()`.
   - Camera: `cam.shot(f0, f1, pos0, target0, pos1, target1, lens)`; consecutive shots = hard cuts. Call `finalize()` last.
   - Visibility of props over time: key `hide_render` at frame 1 AND at the change (a single key holds for all frames).
4. **Look before rendering**: `python3 sNN.py still 25,145,300,...` (one frame per shot) -> `stills/`, open them with Read.
   Check: faces visible and facing the right way, nobody hidden by accident, camera not inside a wall or a head,
   no grey void (front wall exists), key action readable. Fix and repeat.
5. **Render** (~5 s per frame at samples=3; a 100 s story = about 3 h; the render resumes if interrupted): `python3 sNN.py render 1 <last frame>` writes `frames/f_####.png`
   and skips frames that already exist, so it can be re-run after an interruption. Run it in the background and keep
   working with tool calls (polling `ls frames | wc -l`); background processes die a few minutes after a reply ends.
6. **Sound**: copy `stories/s01/audio.py`, change the cues (whooshes on cuts, taps, steps, stings), run it -> mix.wav.
7. **Compose**: `python3 /home/claude/stories/kit/compose.py /home/claude/stories/sNN /home/claude/stories/sNN/final.mp4`
   (upscales to 1080x1920, burns in captions, adds audio). Check frames from the final mp4 before publishing.
8. **Save**: copy the story code to `story_system/stories/sNN/`, the mp4 to the repo root as `stNN_<slug>.mp4`, add it to
   `queue.json` (status `ready`, title, caption), mark the idea used, `git pull --rebase`, commit, push.

## 2. Schedule (Buffer connector)
Organization `6b00ff141b0e893dcb26d0d8`, channel **funteentitansgo** (id `6b00ff47ece6dfde5f3d5d94`).
One post per day at **2:00 PM ET**: `list_posts` (that channel, status scheduled) to find the first day without a post,
then `create_post` with `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt: "YYYY-MM-DDT14:00:00-05:00"`,
`text`: caption, `assets: [{video: {url: <raw URL>}}]`, `metadata: {tiktok: {isAiGenerated: true, title: <title>}}`.
Never touch posts on other channels. Record `buffer_post_id`/`due_at`/`status: "scheduled"` in `queue.json` and push.


## Look reference (Sam, Dec 12 2026)
All blocky stories must match the animation quality and style of stories/s02 (the stairs story): samples=4, detailed sets, real character acting, a cut every ~2.5 s, voice am_adam. See STYLE.md "ANIMATION LOOK".
