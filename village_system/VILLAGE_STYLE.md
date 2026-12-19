# Tiny Village Experiments: crazystorysfun3 (TikTok)

Sam's series: a "god" experiments on a cute tiny 3D civilization on a floating island. Each video = one new experiment.
Buffer channel **crazystorysfun3**, id `6b022a34ece6dfde5f4d44cf` (org `6b00ff141b0e893dcb26d0d8`). Post ONLY there.

## Sam's rules (his words, Dec 15-18 2026)
- 3D, "video gamey", cute expressive little people, god's-eye POV, "bigger world".
- "use less gui": no banners, no HUD bars, no day badges. Only short subtitles (top) and at most ONE small counter.
- "don't do the part 2 thing at the end": no "follow for part 2", no "next experiment" teaser, no viewer questions in the video.
- Voice = **Marcus** (Sam chose it): `engine/tts_marcus.py` (am_michael*0.6 + am_fenrir*0.4). Never another voice.
- "make it more interesting" / "make more interesting things happening": EVERY video must have:
  1. A **main character** (Bob, yellow tunic; best friend Tim, blue tunic; recurring) with name tags the first time.
  2. A **cold open**: the craziest moment in slow motion, white flash, "3 HOURS EARLIER..." card.
  3. **Fast hard cuts** (a new shot every 2-4 s), close-ups on faces, little slow drifting.
  4. **A new funny/surprising beat every 3-5 seconds** (meteor episode: boot on the fishing line, house launched "without Mike", the guy who keeps chopping, close call, Tim trips, Tim roasts a marshmallow on a burning house, hair on fire -> dives into a barrel).
  5. A **twist** (meteor -> egg -> baby dragon) and a **comedic button** at the end (callback gag + narrator one-liner).
- Length: **63-120 seconds** (Sam, Dec 19: "They are supposed to be 1:03 to 2:00 long"). Plan 70-100 s: more beats and gags, not slower pacing. 1080x1920, 30 fps.
- Don't repost old videos: never upload any mp4 made in the Dec 15 chat (zombie, tsunami, meteor 30s/60s). Every post is a brand-new render of a new experiment.

## Reference episode
`episodes/e01_meteor/` (60 s, the best one so far, NOT to be posted): `sim_met2.py` (crowd + scripted heroes + events -> met2.json),
`met2.js` (whole scene: engine part copied from `engine/main.js` + episode effects, gags, shots, overlay), `audio_met2.py` (synth SFX/music + narration ducking), `lines.json` (narration with start times).

### How a page is built
`met2.js` = [engine scene from main.js: renderer, island, paths, pond, field, trees (TREEINST for hiding), props, 45 log houses, faces, 150 villagers]
+ [episode: effect pools, gags, `shot(t, st)` hard-cut camera list, CAP subtitles, `drawOverlay`, `update(st,t)`, `hideOccluders`, `window.renderFrame(f)`].
Copy met2.js/met2.html to a new name, keep the engine half, rewrite the episode half. `window.renderFrame(f)` must be deterministic (no Math.random at runtime; use the seeded `rnd`).

### Build steps
1. `bash village_system/setup.sh` -> /home/claude/village (engine + three.js), /home/claude/tts (voice).
2. Write `episodes/eNN_slug/lines.json` (13-20 lines, hook first). `cd /home/claude/village && python3 tts_marcus.py <lines.json> eNN` -> durations; set start times so lines never overlap.
3. Write `sim_<slug>.py` (import layout from sim3.py; `make_layout(random.Random(2))` = same island). Script the heroes with explicit timed functions; crowd = state machine. Save JSON next to the page. Runs ~5-10 min in Python for 60 s: run with a long timeout.
4. Write the page. Test stills: `PAGE=x.html PORT=88xx python3 cap.py still 1.5 6 9 ...` then Read the jpgs (make a contact sheet with cv2.hconcat at 300x533). Check EVERY shot.
5. Full render in 4 chunks of 450 frames, 2 at a time (each pair ~6-7 min): `PAGE=x.html PORT=8831 python3 cap.py render 0 450 q1.mp4 & PAGE=x.html PORT=8832 python3 cap.py render 450 900 q2.mp4 & wait`, then 900-1350, 1350-1800.
6. Audio script (copy audio_met2.py: thump/boom/chirp/pluck/trombone/giggle helpers, then events, then narration with ducking) -> wav; concat chunks with `-c copy`, mux AAC 192k. Check ffprobe duration and pull 10-12 frames from the final mp4 and look at them.

### Lessons (things that broke before)
- Close shots get blocked by houses/trees/crowd: use `hideOccluders` (houses, villagers, tree instances along the camera ray) and higher pitch (35-60 deg). Hide villagers standing on props (barrel) and near the camera.
- Cold open: fov 70 to fit hero + meteor; restore fov 38 after.
- Giant impacts: keep dust small near the camera; whiteout > 0.5 s looks broken.
- The ground slab and dirt box must not be coplanar (z-fighting). Thin rings: TorusGeometry tube must be tiny if you scale x/y.
- `logarithmicDepthBuffer: true` for far ocean/sky shots.
- Captions: two short lines, y=320/395, size x0.7, pop-in. Name tags via `nameTag()`.

- e02_cookie is a faster template: `layout_*.py` only writes the island layout (1 s); the crowd is simulated in JS at page load (deterministic) and heroes are explicit functions of time (`hero(i,t)`), so a story change needs no Python sim. `cookie.js` = engine half (first 474 lines) + episode half.
- Portrait frame is narrow: at fov 38 the visible width is ~0.39 x camera distance. Two characters side by side need distance >= 30.
- `window.visSet(f)` (cookie.js) lists hidden/visible houses+trees per frame: loop it to catch scenery popping mid-shot.
- The engine's 'scared' face looks angry; e02 redefines FACES.scared with raised brows. Copy that.

## Caption (Buffer post text) - ALWAYS description + hashtags
One punchy sentence that teases the experiment without spoilers + 1-2 emojis, blank line, then 6-8 hashtags:
`#animation #3danimation #simulation #tinyworld #godsimulator #funny #fyp` + 1-2 topic tags.
Example: `I made it rain meteors on a tiny village... Bob was NOT ready ☄️😭` then the tags. No questions to viewers.

## Posting
Two posts per day at **12:00 PM ET** and **7:00 PM ET**, starting Dec 19 2026. Never two in one slot, never more than 2 a day.
`metadata.tiktok.isAiGenerated: true`. Upload via raw.githubusercontent.com URL pinned to the commit SHA.
