# Tiny Village Experiments: crazystorysfun3 (TikTok)

Sam's series: a "god" experiments on a cute tiny 3D civilization on a floating island. Each video = one new experiment.
Buffer channel **crazystorysfun3**, id `6b022a34ece6dfde5f4d44cf` (org `6b00ff141b0e893dcb26d0d8`). Post ONLY there.

## Sam's rules (his words, Dec 15-18 2026)
- 3D, "video gamey", cute expressive little people, god's-eye POV, "bigger world".
- "use less gui": no banners, no HUD bars, no day badges. Only short subtitles (top) and at most ONE small counter.
- "don't do the part 2 thing at the end": no "follow for part 2", no "next experiment" teaser, no viewer questions in the video.
- Voice = **Fable** (Sam chose it Dec 20 2026, option 8 of 12; he did not like Marcus): `engine/tts_fable.py` (Kokoro bm_fable, British, base speed 1.08). Never another voice. He talks ~25% slower than Marcus did: plan longer line slots, or run `e05_cat/fit.py` to fit speeds (keep them under ~1.35).
- "make it more interesting" / "make more interesting things happening": EVERY video must have:
  1. A **main character** (Bob, yellow tunic; best friend Tim, blue tunic; recurring) with name tags the first time.
  2. A **cold open**: the craziest moment in slow motion, white flash, "3 HOURS EARLIER..." card.
  3. **Fast hard cuts** (a new shot every 2-4 s), close-ups on faces, little slow drifting.
  4. **A new funny/surprising beat every 3-5 seconds** (meteor episode: boot on the fishing line, house launched "without Mike", the guy who keeps chopping, close call, Tim trips, Tim roasts a marshmallow on a burning house, hair on fire -> dives into a barrel).
  5. A **twist** (meteor -> egg -> baby dragon) and a **comedic button** at the end (callback gag + narrator one-liner).
- Length: **63-120 seconds** (Sam, Dec 19: "They are supposed to be 1:03 to 2:00 long"). Plan 70-100 s: more beats and gags, not slower pacing. 1080x1920, 30 fps.
- Don't repost old videos: never upload any mp4 made in the Dec 15 chat (zombie, tsunami, meteor 30s/60s). Every post is a brand-new render of a new experiment.

## Natural narration (Sam, Dec 19: "make the talking more natural")
Write like a guy telling a friend a funny story, not a documentary:
- Contractions and casual words: "So", "Okay", "Yeah", "Turns out", "Look", "Honestly". Short sentences; vary the length.
- Reactions and asides: "Yeah. That's a boot." / "Mike's house left. Mike did not." / "This guy? Did not care. At all."
- No "..." stalls (use a comma or a new sentence), no ALL-CAPS words in lines.json (caps are for subtitles only), no stiff phrases like "Within minutes" or "the village was".
- Give every line a "mood" in lines.json: hook, story, excited, deadpan, dramatic, soft, punchline. tts_fable.py sets speed from it, trims dead air and evens loudness. Punchlines are deadpan/punchline; action is excited; reveals are dramatic.
- Leave 0.2-0.5 s between lines (no long gaps, no overlaps; the script warns on overlaps).

## Music (Sam, Dec 19: "Add music or something too")
A continuous background score under the WHOLE video: `engine/music.py` -> `score(sections, total, seed)` with moods
happy, goofy, mystery, tense, epic, wonder, sad (change mood with the story: calm intro -> mystery/tense -> epic -> wonder at the twist -> goofy for the ending gag).
Mix (Sam, Dec 19: "increase the voice volume"): voice peak-normalized to 1.0, `mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice`, normalize peak to 0.95 (not lower), then mux with ffmpeg `-af loudnorm=I=-11.5:TP=-1:LRA=8`. The voice must always be clearly louder than music and SFX. Never a silent stretch; original synthesized music only.

## Reference episode
`episodes/e01_meteor/` (60 s, the best one so far, NOT to be posted): `sim_met2.py` (crowd + scripted heroes + events -> met2.json),
`met2.js` (whole scene: engine part copied from `engine/main.js` + episode effects, gags, shots, overlay), `audio_met2.py` (synth SFX/music + narration ducking), `lines.json` (narration with start times).

### How a page is built
`met2.js` = [engine scene from main.js: renderer, island, paths, pond, field, trees (TREEINST for hiding), props, 45 log houses, faces, 150 villagers]
+ [episode: effect pools, gags, `shot(t, st)` hard-cut camera list, CAP subtitles, `drawOverlay`, `update(st,t)`, `hideOccluders`, `window.renderFrame(f)`].
Copy met2.js/met2.html to a new name, keep the engine half, rewrite the episode half. `window.renderFrame(f)` must be deterministic (no Math.random at runtime; use the seeded `rnd`).

### Build steps
1. `bash village_system/setup.sh` -> /home/claude/village (engine + three.js), /home/claude/tts (voice).
2. Write `episodes/eNN_slug/lines.json` (13-20 lines, hook first). `cd /home/claude/village && python3 tts_fable.py <lines.json> eNN` -> durations; set start times so lines never overlap.
3. Write `sim_<slug>.py` (import layout from sim3.py; `make_layout(random.Random(2))` = same island). Script the heroes with explicit timed functions; crowd = state machine. Save JSON next to the page. Runs ~5-10 min in Python for 60 s: run with a long timeout.
4. Write the page. Test stills: `PAGE=x.html PORT=88xx python3 cap.py still 1.5 6 9 ...` then Read the jpgs (make a contact sheet with cv2.hconcat at 300x533). Check EVERY shot.
5. Full render in 4 chunks of 450 frames, 2 at a time (each pair ~6-7 min): `PAGE=x.html PORT=8831 python3 cap.py render 0 450 q1.mp4 & PAGE=x.html PORT=8832 python3 cap.py render 450 900 q2.mp4 & wait`, then 900-1350, 1350-1800.
6. Audio script (copy audio_met2.py: thump/boom/chirp/pluck/trombone/giggle SFX helpers for events) + the music.py score as the bed + narration, ducked -> wav; concat chunks with `-c copy`, mux AAC 192k. Check ffprobe duration and pull 10-12 frames from the final mp4 and look at them.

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

- **e03_volcano is the best template now** (88 s, 42 shots, all 1080p): everything lives in `(s, l, height)` = (screen right, toward camera, up); props go in group `G`; the crowd is pure functions of time with phases that only teleport on hard cuts (no sim, loads in seconds). Audio = music.py score + SFX helpers in `audio_volcano.py`. Shaders: lava discards past `uCut`, keep it 99 on the pool.
- A disaster with a FACE (volcano: sleepy, puffed, burp, chew, sick) gives a gag in every shot. Reuse the trick, not the character.
- Quick check of all cuts: render one still 0.05 s after and 0.1 s before every cut, 7 per row.
- `episodes/e03_volcano/pops.py` + `window.visSet` lists every villager/house/tree that appears or vanishes mid-shot (6 s run). Run it BEFORE the full render; it must print nothing. If only a few shots change after the render, render just those frames and splice (final encode crf 22, file must stay under 100 MB).
- White popcorn on a white background vanishes: raise the camera so small props sit on grass.

- **e04_gravity is now the best template** (99 s, 43 shots, first stills to final in ~1.5 h): `build.py` glues the engine half of volcano.js + `episode.js`, so only the episode half is stored. `hidden(n)` decides ONCE per shot which houses/trees/villagers block the camera (sampled over the whole shot), so nothing pops mid-shot. `sheet.py` makes labelled contact sheets. Render = two background workers, ~25 min for 99 s.
- Reusable from e04: sheep, fish, bed, boots, fishing rod, ON/OFF wall switch with god hand, water blob shader, balloon cluster with strings.
- Keep dock posts, props and extra villagers out from in front of Bob; stars/Zzz sprites draw through walls, so never give them to crowd members behind a house.

- **e05_cat** (72.8 s, ~25 min from script to final stills, ~14 min render): poseable giant cat rig (poses sit/crouch/leap/dangle/sleep, 18 face textures, tail curve), mouse, cheese, sign, rake, hairball. `build.py` pulls looks/sheep/hand/poses straight from e04, so only new code is written. `catTop()` gives the height of the sleeping cat's back for putting things on it.

## Caption (Buffer post text) - ALWAYS description + hashtags
One punchy sentence that teases the experiment without spoilers + 1-2 emojis, blank line, then 6-8 hashtags:
`#animation #3danimation #simulation #tinyworld #godsimulator #funny #fyp` + 1-2 topic tags.
Example: `I made it rain meteors on a tiny village... Bob was NOT ready ☄️😭` then the tags. No questions to viewers.

## Posting
Two posts per day at **2:00 PM and 8:00 PM ET** (Sam, Dec 20 2026: "for this account only post 2 videos a day"). Never two in one slot, never more than 2 a day. These slots replace the old 12 PM / 7 PM ones.
`metadata.tiktok.isAiGenerated: true`. Upload via raw.githubusercontent.com URL pinned to the commit SHA.
