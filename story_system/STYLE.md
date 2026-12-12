# Series rules: animated stories (TikTok @funteentitansgo)

## OPEN WORLD + HOOK (Sam, Dec 11 2026: "make the blocky animations more open world"; wants a thrilling first moment)
- Set stories in BIG outdoor worlds, not single small rooms: night village, hills, forest, lighthouse, cliff, beach, road, town, school grounds. Build with ground plane, path, tree boxes, houses, hills (scaled spheres), moon and stars. Reference: /home/claude/stories/t01/t01.py (test "lighthouse text", copied to stories/t01_reference/).
- Use wide shots and chase cameras (character runs across the map), then cut in close. Rooms are fine only for a beat or two.
- The very first second must hook: a thrilling or intriguing image/line (a creepy text, someone floating, a dare, a romantic-but-wrong moment). Kid-safe, no explicit content.
- Genres allowed: scary, thrilling, romantic-thriller, mystery. Keep 1 story a day at 2:00 PM ET.

## PACING (Sam, Dec 7 2026: "make them faster so there's more talking to keep the viewer engaged")
- Narrator speed **1.22** (tts.py default). Gaps between lines **0.1-0.15 s** (0.3 s max, only before the twist/ending).
- No dead air: the voice talks almost the whole video. More lines and more facts/beats to fill the same length.
- A new visual beat or cut every **2-3 seconds**. Hook in the first second.

- **Format:** vertical 1080x1920, 24 fps, 65 to 90 seconds, H.264 + AAC, no watermarks.
- **Look:** blocky 3D toy world: square heads with simple drawn faces (big dark eyes, blush), boxy bodies,
  bright cozy rooms (polka-dot or striped wallpaper, wood floors), soft lighting. Night = deep blue light.
  Keep characters on-model across shots. One clear action per shot; cut every 2-5 seconds.
- **Story:** first-person kid narrator ("My mom said...", "Every year..."), a weird rule or object, 3 escalating beats,
  a twist in the last two lines. Creepy or funny, never gory: this is a kid-friendly spooky series.
  Previous stories: the class photo, the 3 AM ice cream truck, the mannequins, don't open the door,
  the lake that gives things back, headcount, the diamond grain, my reflection is late, the extra step, the lunch swap. Don't repeat their twists.
- **Voice:** Kokoro **am_adam** (Sam picked it Dec 11 2026), base speed 1.22. See EXPRESSIVE below.
- **Captions:** one word at a time, Poppins Bold, white with a thick black outline, key words yellow, pop-in (compose.py).
- **Sound:** synthesized only (sfx.py): soft music box + pad, whooshes on cuts, foley for actions, a sting on the twist.
- **Caption text for TikTok:** 1-2 hook sentences with emojis, "Watch till the end 👀", a question to the viewer 👇,
  then `#storytime #animatedstory #3danimation #scarystory #creepystory #plottwist #horrorstory #fyp #foryou`
  plus 1-2 topic tags. `isAiGenerated: true`.
- **Schedule:** 1 post a day at 2:00 PM ET on funteentitansgo only.
