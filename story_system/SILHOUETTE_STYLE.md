# @funteentitansgoclips3: black-silhouette history, heroic last stands (from Dec 14 2026)
Sam, Dec 14 2026: "for the comic strips I want the characters to be black silhouette and it's about ancient times last stands", "make the videos heroic and match actual events in history", "just remove all the music we don't need it", "talk slower", reference: TikTok @outis.history (Yi Sun-sin). Replaces the comic-panel and blocky looks on this account.

## Topic
Last stands and impossible-odds battles of ancient and old history (see IDEAS_SILHOUETTE.md). Heroic tone: grand, respectful, a closing line that honors them. No jokes at their expense.

## TRUE HISTORY (mandatory)
Every name, date, number, quote and outcome must match the record. Research with web search and confirm each number in 2 reliable sources (encyclopedia plus a history/museum page). Where sources disagree (army sizes, casualties), leave the number out or say "about". Never invent quotes; attribute famous lines ("according to Herodotus"). Put the sources in the episode's script.json under "sources".

## Look (reference episode: story_system/silhouette/thermopylae.py + helpers.py, the posted video)
- 1080x1920, 60 fps via the engine in /home/claude/ep (skia; same as stickman). Characters are solid BLACK silhouettes, no faces: shapes tell them apart (plumed helmets, pointed hats, robes, shields, spears). Tiny accents only (red plume/sash, gold shield mark).
- Flat vector gradient skies (sunset, dawn, moonlit night, storm), a big pale sun or moon, 3+ layered hills/water/army silhouettes, cream sails and red/blue/gold flags, rain, embers, fire, steam, arrow volleys. A solid black ground band across the bottom ~20%; captions sit just above it.
- Gold counters that count up on screen for numbers (300, 700), typewriter place/date label at the start ("Thermopylae, 480 BC"), stamps for key words (white with a red underline, gold for numbers).
- Captions: engine captions() at y=1340 (white, key word yellow).
- A new scene every 2-3 s with a slow push-in or pull-back, whoosh on every cut, boom/sting on key beats, thuds on clashes. Something new on screen at least every 2 s.
- Helpers in helpers.py: gsky, sun, hills, cliff, band, hoplite, persian, horde, arrows, stars, counter, typed, push. Add new silhouettes (ships, horses, chariots, walls, towers) in the same style for other eras.

## Voice and sound
- Narrator Kokoro am_adam via /home/claude/ep/tts.py with "speed": 0.88 in script.json (slower, Sam Dec 14). Natural full sentences, 13-16 lines for 65-70 s, one fact per line, hook in line 1.
- NO MUSIC at all (no song, no generated music). Only the narration plus synthesized sound effects (sfx.py), music_gain 0. See story_system/silhouette/audio.py.

## Length and rules
- 63 to 90 s (aim 65-75). Complete story, hook first, no viewer questions, no "part 2", no "follow".
- Hook: line 1 is the most striking TRUE fact about the stand, then the odds, the turn, the last stand, what it meant.
- Check one still per scene (stills.py, open the sheet) before rendering; open check_sheet.png after finish.sh. Never publish visible glitches.

## Build steps (per video, N = next number)
1. mkdir /home/claude/kit-setup: `mkdir -p /home/claude/stories/kit && cp story_system/sfx.py story_system/kit.py story_system/compose.py /home/claude/stories/kit/` and `bash stickman_system/setup.sh` (voice + engine into /home/claude/ep).
2. Episode dir /home/claude/cN: copy story_system/silhouette/{helpers.py,thermopylae.py,audio.py} as helpers.py, cN.py, audio.py; write script.json (with "speed": 0.88, "say" for hard names); `python3 -I /home/claude/ep/tts.py /home/claude/cN` -> timings.json (total must be 61-88 s).
3. Rewrite cN.py scenes to the new story (copy the structure: scenes as (cv,t,a,b), SC list from line start times, wt('word') for sync). Edit audio.py cues. `python3 audio.py` -> mix.wav.
4. Stills: `EPDIR=/home/claude/cN EP=cN python3 /home/claude/ep/stills.py t1,t2,... sheet.png`; fix problems.
5. Render: `EPDIR=/home/claude/cN EP=cN python3 /home/claude/ep/render.py` in chunks (foreground, up to ~10 min), `bash /home/claude/ep/finish.sh /home/claude/cN cNN_slug.mp4`.
