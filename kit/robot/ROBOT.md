# The robot presenter (owner's decision 2027-01-02: every video from now on)
Look: trials/robot-trial-number-in-head-4k.mp4. The robot is the channel's own design: white and violet, screen face, golden Arabic question mark on its head, golden puzzle piece on its chest, two floating hands. Never change the design, never copy a known mascot.
Backgrounds: bright violet, pink, blue, orange; gold neon arch, halftone dots, white clouds. Not dark. Hands are always open palms: never a single raised finger. Look at the movement from start to end, not only at the end pose.

## Make one (about 3 hours, mostly waiting)
Work in a copy outside the repo: `cp -r kit/robot ~/rb`.
1. Tools: `python3.13 -m venv v && v/bin/pip install bpy pillow fonttools brotli soundfile`; `npm i three esbuild puppeteer-core @fontsource/cairo @fontsource/baloo-bhaijaan-2`. Turn the fonts into L.ttf (cairo-latin-900) and B.ttf (baloo-bhaijaan-2-arabic-800) with fontTools for the screen symbols.
2. Voice: vidIQ `vidiq_voiceover_generate`, voice "Haytham" IES4nrmZdUBHByLBde0P, `scriptLines` with full tashkeel, `output: url_and_audio` (the sound arrives with the answer). About 14 credits; claim the free daily credits first; never buy. Then `voice.py` (pitch +3 half tones, a little faster, light robot colour) writes voice.wav and timing.json: set ids, line starts and gaps there. Without vidIQ: kit/narrate.py voice 1 with the same robot colour, and say so. Transcribe every line.
3. `anim.py`: state(t) gives pose, hands, eyes, mouth (from the loudness of voice.wav) and screen content (face, countdown, a number). Write new keys for every video; keep the helpers.
4. Preview: `robot.py pv 0 FRAMES 12 260 5`, look at the sheet. Faces must change from frame to frame.
5. Final frames: `robot.py fr 0 FRAMES 1 900 12` in the background (about 6 s a frame; it continues where it stopped). Wait with sleep calls of under 10 minutes; do not end the turn.
6. `m.js`: new scenes for the day's game (3D objects, captions); bundle with esbuild to b.js. Stills: `FD=pf FS=12 node render.js s 0,3,7`.
7. 4K: `Q=2 node render.js r FROM TO out.mp4` in pieces of 100 frames, ONE at a time (two at once run out of memory), then join with mix.wav from `mix.py`. Under 100 MB.
8. Final check of GUIDE.md on the finished file.
TikTok gets a 1080x1920 copy.
