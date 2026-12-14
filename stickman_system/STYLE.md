# Series rules: stickman storytelling (TikTok @funteentitansgoclips2)

## MORE CLIPS, MORE FUN (Sam, Dec 7 2026 evening: "make the stickman videos more entertaining next time you make them, add more clips")
Episodes 2-5 had only 10-11 scenes in ~75 s (about 7 s per picture; the Cannae map sat on screen for 19 s). Too slow. From now on:
- **30+ clips per video** (30+ entries in `SCENES`). Every clip **1.5-3 s**, never longer than 3.5 s (end card excepted).
- **2-3 clips per narration line.** Show exactly what the line says, while it says it.
- **Never the same picture twice in a row.** If a scene function is reused, change the framing hard (wide -> close-up -> map -> face).
- **Mix clip types:** wide shot, close-up face reaction, action (charge, crash, explosion, chase), animated map with arrows,
  big number counter or stamp, x-ray/cutaway diagram, zoom into a detail, before/after, split screen, POV.
- **Something moves in every clip:** camera push, whip or shake, figures running or falling, particles. No still pictures.
- **Make it fun:** a funny or relatable stickman moment about every 10 s (side-eye, panic run, "nope" face, tiny guy holding
  a sign), "but it gets worse..." cliffhanger lines, a surprise moment in the middle.
- **Snappy hard cuts** (`SCENES` kind `None`) with a sound hit on most cuts (whoosh, boom, thud, ding). Crossfade only for time jumps.
- Keep each clip simple and cheap to draw: many fast, varied clips beat a few polished ones.

## NEW LOOK = BLACK SILHOUETTE HISTORY (Sam, Dec 14 2026: "make the videos like this", reference outis.history Yi Sun-sin video). Overrides the old white-stick-figure look for every new stickman video.
TOPIC: ancient last stands and "insane" underdog battles/feats (Thermopylae, Masada, Hannibal, Boudica, Yi Sun-sin style stories). Complete story, hook first, true facts.
CHARACTERS: solid BLACK silhouettes, no faces. Distinct shapes tell them apart: pointed hats, plumed helmets, long robes/armor coats, swords, banners. Tiny color accents only (red sash or plume, gold armor dots). Posed, readable arms (point, raise sword, kneel, fall). Armies and fleets are rows of black shapes.
BACKGROUND: flat vector gradient skies, not plain colors. Sunset (orange to maroon with a big pale sun), moonlit night, grey rainy storm, fire-lit stone arch with torches. Layered silhouettes: far hills/ships/army, mid water or field, black foreground. Cream sails and flags (red/blue/gold) on ships. Add rain, embers, smoke, fire, ripples.
FRAMING: vertical 1080x1920. Action in the upper 70%. A solid black ground/hill band across the bottom ~20% with the caption sitting just above it.
GRAPHICS: huge gold counters that count up fast for numbers (e.g. 26 -> 52 -> 133), typewriter place/date label at the start ("Myeongnyang, 1597").
CAPTIONS: 2-3 words at a time, bold wide white sans-serif with black outline, the key word in RED. Centered in the lower third.
CAMERA: slow push-ins, pull-backs to show scale, cuts every ~2-3 s, shake on impacts.
All earlier rules (talk speed 0.88, detail layers, always something new every 2 s, no viewer questions) still apply.

## SONG + HEROIC + TRUE HISTORY (Sam, Dec 14 2026: "just play that song in the videos and make the videos heroic and match actual events in history")
MUSIC: use stickman_system/music/crucified_song.m4a (64 s, the "Crucified" slowed/reverb track Sam chose; Sam accepted the copyright takedown risk) as the ONLY background music for every stickman video, instead of the generated music. Mix it LOUD under the narration (music gain 0.60 in sfx.mix, which ducks it ~50% while the narrator speaks; Sam, Dec 14: "play the music louder"). START THE SONG AT 0:20 (skip the first 20 s; Sam, Dec 14) and loop back to 0:20 with a 2 s crossfade if the video is longer than 64 s, fade out at the end. Keep the sfx hits (whoosh, boom, thud) on top. Do not use it on the blocky story videos.
SECOND SONG (Sam, Dec 14: "for some of the videos use this song but don't use a song for all of the videos"): stickman_system/music/song2.m4a (same mixing rules; start at 0:00 unless the video's big moment fits a later start). SONG ROTATION for stickman videos, by video number NN: NN%3==0 -> crucified_song.m4a (start 0:20); NN%3==1 -> song2.m4a; NN%3==2 -> NO song, use the generated music (music_box + pad) as before. Check queue.json / existing smNN files to find the next NN.
HEROIC TONE: each story is about someone who stood and fought against impossible odds. Narration builds in grandeur: epic stakes, a climactic moment, a closing line that honors them (what they did and what it meant). No jokes at their expense.
TRUE HISTORY: every claim (names, dates, numbers, outcome, last words) must match the real record. Before writing, check at least 2 reliable sources (encyclopedia plus a history or museum page) and use the numbers they agree on; if sources disagree, say "about" or "estimates say". Never invent quotes. Note the sources in the episode's script.json under "sources".

## NATURAL VOICE (Sam, Dec 12 2026: "talk normally", "like your pausing between each phrase"). Beats any older voice or line-length rule below.
- Write it the way a person tells a friend a crazy story: full, flowing sentences joined with "and", "so", "but".
- No choppy fragments ("Sparks. Fire."), no "..." or dashes, no ALL-CAPS words in the script (stamps on screen can stay in caps).
- One steady, slower speed (0.88; Sam, Dec 14: "talk slower, you're talking too fast") with only a short natural pause (max 0.25 s) between sentences; tts.py enforces it and trims the model's own pauses.
- Still energetic: the energy comes from the facts, the visuals and the sound.

## DETAIL IN THE BACKGROUND (Sam, Dec 11 2026: "i mean like detail in the background")
- No scene is a flat color with one figure. Every scene needs 3+ background layers: sky (stars/moon/clouds/glow), far mountains or skyline, mid-ground (forests, tents, army silhouettes, buildings, aqueducts, smoke, distant fires), and a textured ground (stones, tracks, grass lines, footprints, dropped props).
- Match the place and era: tents + torches for a camp, columns + roofs for Rome, snow-capped ridges + pines for the Alps, ruins + smoke for war.
- Add small moving touches in the background (flags, snow, flickering fire, drifting smoke).
- Reference: /home/claude/t02/t02.py helpers `ridge`, `forest`, `tent`, `army_sil`, `arches`, `ground_detail` (copied into episodes/t02_reference/).

## PACING (Sam, Dec 13 2026: "for all the videos just do the talking and pacing normally" - replaces the Dec 7 fast-talking rule)
- Narrator speed **0.88** (tts.py default; Sam, Dec 14: "talk slower"). Do NOT speed it up. Plan fewer lines per video (about 12-18 for 63-90 s) since each line now takes longer, and keep every sentence short and clear.
- Visual cuts stay every 2-3 s so the picture is always moving.
- A new visual beat or cut every **2-3 seconds**. Hook in the first second.

## ENERGY (Sam, Dec 8 2026: wants every video "more energetic", "more talking", like the Stalingrad/Hitler sample: "entertaining and good", and "add more stuff so the whole thing doesn't seem dull")
- Write like the ep01 Stalingrad script: shocking one-line hook, then full flowing sentences, one fact or beat per line, a fun/dark nickname or "wait for it" turn, a twist last line.
- Aim for 14-20 lines in 65-80 s. Narrator talks nearly nonstop; no slow or empty stretches.
- Add MORE STUFF on screen: a new visual every 2 s, camera zooms/shakes on big moments, a big number counter or label popping in for each key stat, bonus gags (props, reactions, little stick characters panicking), sound effects on every beat, music that builds.
- Never a static or talky-only scene. If a shot would feel dull, cut it or add motion.

Set by the account owner (Sam). Every episode follows all of these.

## Format
- Vertical 9:16, **1080x1920, 60 fps**, H.264 + AAC, no watermarks.
- **1:03 to 1:30 (63 to 90 seconds). Sam's rule, no exceptions.** Never schedule anything outside it
  (TikTok's Creator Rewards also only pays for videos over 1 minute).
- Hook in the first 2 seconds (a shocking claim or image), payoff/twist line at the end, end card with the title.

## Content
- Categories, rotated: **ancient history**, **intense science**, **unbelievable true events**, **war history**.
- **Every fact researched and verified** (2 sources for numbers, dates, death tolls). No myths stated as fact:
  say "legend says" / "scientists think" when it is not certain.
- Sam asked for **gruesome detail**: say what really happened to people's bodies. Keep the visuals cartoon-stylized
  (stick figures, no realistic blood or wounds, no real photos), so it stays within TikTok's graphic-content rules.
- No real person's likeness drawn as a portrait, no copyrighted characters, no imitating other creators.

## Look (stick.py)
- `Fig` stick figures: round cream heads with ink outline, colored limbs, expressive eyes/brows/mouths,
  era-correct hats/helmets. Flat layered backgrounds with parallax, particles (smoke, fire, embers, snow, ash).
- Titles/stamps in **Anton**; captions in **Inter Display Black**, white with yellow active word and black stroke,
  at y=1330, 2-3 words at a time (`captions()`); keep other text and key action out of y 1260-1400.
- Camera push/shake on impacts, crossfades between scenes (0.25 s), vignette.

## Sound
- Narrator: Kokoro **am_michael, speed 1.0** (young male, American). Same voice every episode.
- Music and SFX are synthesized in numpy (`audio_mix.py`): original, royalty-free. **Never** use downloaded or
  copyrighted music. Duck music under the voice; loudnorm to -14 LUFS, true peak -1.5 dB.

## Post
- Caption: 1-2 punchy hook sentences + an emoji or two + question to the viewer + 6-8 hashtags
  (`#history #stickman #animation #historytok #fyp` plus topic tags).
- Buffer `create_post`: `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt` in America/New_York,
  `metadata.tiktok.isAiGenerated: true`, `metadata.tiktok.title` = short title.
- Slot: **8:00 PM ET, 1 post a day** (Sam, Dec 7: save tokens).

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
