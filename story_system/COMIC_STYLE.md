# @funteentitansgoclips3: plot-twist stories as animated comic-book panels (from Dec 13 2026)
Sam dropped blocky 3D on this account (it duplicates @funteentitansgo). @funteentitansgo stays blocky.

## Look
- 1080x1920, 24 fps, drawn in Python with skia (no Blender). Renders in minutes.
- Bright flat colors, thick black ink outlines, halftone dots, speed lines, white gutters.
- Original characters with expressive faces (eyes, brows, mouth change per panel), consistent outfits.
- Detailed backgrounds: at least 3 layers in every panel.

## Motion (never a still image for more than 1.5 s)
- A new panel every 2-3 s: slams or slides in, page flips, camera pushes and pans across a page.
- Inside panels: blinking, mouth movement, parallax, rain, sparks, shaking, zooming eyes.
- Big onomatopoeia (BANG, KNOCK) and speech bubbles for short character lines.
- The twist: full-page splash panel with a sting.

## Sound and captions
- am_adam via /home/claude/ep/tts.py at speed 1.0. Effects and music with sfx.py (original only).
- One-word captions as in compose.py (reuse words() and draw_caption; do NOT apply shader.py).
  Keep faces and bubbles clear of the caption band around y=1290.

## Check before publishing
- One still per panel on a contact sheet: no overlaps, cut-off text, broken faces or empty panels.
- Then open frames from the final mp4. Length 63-90 s.

## Built to spread (Sam, Dec 13 2026: "I want these videos to go VIRAL")
Views depend mostly on people staying. Past average watch time was only 8-26 s.
- Frame 1 shows the most shocking image of the story, already moving, with big text of 7 words or fewer. No intro.
- Line 1: something normal gone impossibly wrong, under 10 words.
- New surprise by second 3, again by second 10, then every 5-8 s. Cut any line that adds nothing.
- Keep to 63-75 s.
- The last panel flips the meaning of the first one, so people rewatch.
- A situation people would send to a friend (crush, mom, teacher, best friend).
- After each comic is 24 h old, compare views and watch time, and change one thing at a time (hook, genre or pacing).

## Engine
- story_system/comic/comic.py: characters, panels, captions, render. Example story: stories/c01/ (c01.py, audio.py, script.json).
- Order: tts.py <story dir> -> c01.py stills <dir> -> audio.py -> c01.py video <out.mp4> (about 1 minute).
