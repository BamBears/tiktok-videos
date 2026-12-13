# Series rules: animated stories (TikTok @funteentitansgo)

## BRIGHT + SHADERS (Sam, Dec 13 2026: "make these videos brighter and add shaders")
- compose.py runs every frame through shader.py (brighter, vivid color, bloom, sun rays, soft background, vignette). Never skip it.
- Light every scene bright: sunny day by default, storm/night scenes still clearly readable. Check stills after shade() (from shader import shade).

## HAIR, HEADS, SHADOWS (Sam, Dec 13 2026: "make the hair more realistic, heads a little rounder, tone down the shadows a little")
- Characters use strand hair (hair.py, built in by kit.py) and rounder heads. Do not go back to block hair.
- Soft shadows: keep kit.py's extra fill light and the shadow lift in shader.py. Hats must sit on top of the hair, not inside it (check stills).

## OPEN WORLD + HOOK (Sam, Dec 11 2026: "make the blocky animations more open world"; wants a thrilling first moment)
- Set stories in BIG outdoor worlds, not single small rooms: night village, hills, forest, lighthouse, cliff, beach, road, town, school grounds. Build with ground plane, path, tree boxes, houses, hills (scaled spheres), moon and stars. Reference: /home/claude/stories/t01/t01.py (test "lighthouse text", copied to stories/t01_reference/).
- Use wide shots and chase cameras (character runs across the map), then cut in close. Rooms are fine only for a beat or two.
- The very first second must hook: a thrilling or intriguing image/line (a creepy text, someone floating, a dare, a romantic-but-wrong moment). Kid-safe, no explicit content.
- Genres allowed: scary, thrilling, romantic-thriller, mystery. Keep 1 story a day at 2:00 PM ET.

## VARIETY + QUALITY (Sam, Dec 11 2026: "do more topics, something unique", "increase the quality", "1:03 to 2:00")
- NOT only scary. Rotate genres every video: funny, wholesome, adventure, romantic, sci-fi, mystery, thriller, weird-world (see IDEAS.md VARIETY RULE). At most 1 scary story in every 4. Unique high-concept hooks, e.g. "Everything in this town is tall but I was born super short".
- Length 63-120 s: plan about 16-26 lines at normal pace 1.0. Longer stories need 4+ beats and a real payoff; every 15 s something visually new (new location, new character, big event).
- QUALITY: render at samples=3 (not 2), richer sets (props on every surface, decorated walls, lights with warm/cool contrast, sky and horizon in every outdoor shot), 2-3 supporting characters with different colors/hair, varied camera moves (chase, crane/pull-back, close-up, over-the-shoulder), expressive faces on every line, scale gags (tall vs short, giant vs tiny).
- Check stills for EVERY shot before the full render; fix dark/empty shots (light faces with an extra area light), characters hidden or off-screen, and floating props.
- Voice: am_adam, expressive (CAPS words, per-line speeds).

## ANIMATION LOOK = THE STAIRS STORY (Sam, Dec 12 2026: "make the blocky animations like the one you made with the stairs, I liked how that was animated, and use the new voice we chose")
Reference: stories/s02/s02.py ("The Extra Step"). This is now THE standard for every blocky story, on both accounts. It overrides the lighter t01 test look. Copy its approach:
- Render at samples=4 (as s02 does), not 2-3. Use the same kit (kit.py, compose.py, sfx.py) and its helpers (go/climb walking and running, door_anim, lights modes, vis).
- Rich, fully built sets: patterned walls, plank floors, props on every surface, a clearly shaped location per beat (bedroom, stair hall, landing) with real depth. Outdoor/open-world scenes get the same density (ground, path, trees, houses, sky) while keeping the s02 character and camera quality.
- Characters actually ACT in 3D: walking up/down, running, climbing, opening doors, turning, reacting. Not floating or static. Feet and hands move, faces change per line.
- Lots of cuts: s02 has about 24 cuts in 66 s (one every ~2.5 s). Each cut has its own camera angle: wide, chase, over-the-shoulder, close-up on a prop or face. Cut times tied to words in timings.json (the wt()/LS() pattern in s02.py).
- Lighting changes tell the story (warm to cold, lights flicker or go out, one bright door in the dark).
- Sound built the same way as stories/s02/audio.py: foley on every action, whoosh on cuts, sting on the twist.
- Voice: ALWAYS Kokoro am_adam (the chosen voice) with per-line speeds, never the old voice. Check tts.py output is am_adam before rendering.
- Before the full render, render stills of every shot and compare to s02 quality. If a shot looks flatter than s02, rebuild it.

## PACING (Sam, Dec 13 2026: "for all the videos just do the talking and pacing normally" - replaces the Dec 7 fast-talking rule)
- Narrator speed **1.0** (tts.py default), normal conversational pace, natural short pauses between sentences (max 0.25 s). Do NOT speed it up.
- Fewer lines per video, since each takes longer. Visual cuts stay every 2-3 s.
- A new visual beat or cut every **2-3 seconds**. Hook in the first second.

- **Format:** vertical 1080x1920, 24 fps, **63 to 120 seconds (1:03 to 2:00; Sam, Dec 11 2026)**, H.264 + AAC, no watermarks.
- **Look:** blocky 3D toy world: square heads with simple drawn faces (big dark eyes, blush), boxy bodies,
  bright cozy rooms (polka-dot or striped wallpaper, wood floors), soft lighting. Night = deep blue light.
  Keep characters on-model across shots. One clear action per shot; cut every 2-5 seconds.
- **Story:** first-person kid narrator ("My mom said...", "Every year..."), a weird rule or object, 3 escalating beats,
  a twist in the last two lines. Creepy or funny, never gory: this is a kid-friendly spooky series.
  Previous stories: the class photo, the 3 AM ice cream truck, the mannequins, don't open the door,
  the lake that gives things back, headcount, the diamond grain, my reflection is late, the extra step, the lunch swap. Don't repeat their twists.
- **Voice:** Kokoro **am_adam** (Sam picked it Dec 11 2026), base speed 1.0. See EXPRESSIVE below.
- **Captions:** one word at a time, Poppins Bold, white with a thick black outline, key words yellow, pop-in (compose.py).
- **Sound:** synthesized only (sfx.py): soft music box + pad, whooshes on cuts, foley for actions, a sting on the twist.
- **Caption text for TikTok:** 1-2 hook sentences with emojis, "Watch till the end 👀", a question to the viewer 👇,
  then `#storytime #animatedstory #3danimation #scarystory #creepystory #plottwist #horrorstory #fyp #foryou`
  plus 1-2 topic tags. `isAiGenerated: true`.
- **Schedule:** 1 post a day at 2:00 PM ET on funteentitansgo only.

## READ VIRAL_PLAYBOOK.md BEFORE WRITING ANY STORY (Sam, Dec 12 2026)
Follow its hook templates, "stakes in 3 seconds", micro-twist every 5-8 s, tiny cast, and cliffhanger + A/B question ending. The thrilling/enticing first second is mandatory. Account @funteentitansgoclips3 stories come from IDEAS_CLIPS3.md; @funteentitansgo stories from IDEAS.md.

## NO VIEWER QUESTIONS (Sam, Dec 12 2026: "dont ask the views questions, just make normal story animations")
Never end a video or caption by asking the audience anything (no "A or B", "comment", "would you...", "what do you think", "part 2 tomorrow", "follow for more"). Every story is a complete, normal animated story with a beginning, middle and a satisfying twist ending. Captions are plain statements of the premise + hashtags.

## ALWAYS ENTERTAINING + HIGHER QUALITY (Sam, Dec 12 2026: "more entertaining", "always something to keep the viewer engaged", "increase the quality of the stickman videos")
ENGAGEMENT (every video, both series):
- Something new on screen or in the audio at least every 2 seconds: new visual, camera move, zoom/shake, stamp/counter, sound hit, expression change, gag, or reaction. Never hold one still image or a talking-only stretch longer than 2 s.
- Open with the wildest, most surprising fact or moment in the first 2 seconds, then deliver bigger and weirder beats as it goes (escalation). The last 10 seconds must hit hardest.
- Add humor and personality: deadpan one-liners, absurd comparisons ("that's 40 school buses"), stick-figure reactions (wide eyes, panic, facepalm, running), running gags, silly sound effects. Dark topics stay true but told with energy and wit.
- Use varied devices through the video: counters, maps, timelines, size comparisons, before/after, zoom-ins, split screens, fast montages, slow-mo on the key moment.
- Music always building or changing; sound effects on every beat; a bass drop or sting on the big reveals.
STICKMAN QUALITY (raise the bar):
- 28-40 distinct scenes for a 63-90 s video (a new scene every ~2-2.5 s). Each scene gets 3+ detailed background layers (see DETAIL IN THE BACKGROUND), foreground props and 2+ characters or objects doing something.
- Better acting: every character has facial expressions that change with the narration, full-body poses (not just standing), walk/run/fall/fight/panic animations, and crowds with individual reactions.
- Cinematic camera: pushes, pull-backs, pans, shakes on impacts, dutch-angle on tension, cutaway close-ups on key objects.
- Polished visuals: consistent palette per video, light/shadow gradients, particle effects (dust, smoke, sparks, snow, blood-free cartoon impact stars), glow on key numbers, clean text with outline and shadow, no overlap with captions.
- Check stills for EVERY scene before rendering; reject any scene that looks flat, empty or cluttered. Keep the Hannibal test (episodes/t02_reference) as the minimum level, aim higher.
