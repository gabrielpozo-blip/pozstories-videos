# The geeked show: the user's rules and how to make one (Dec 27, 2026, evening)
Since tonight the channel posts ONLY geeked videos, two a day: 7:00 am and 1:00 pm Puerto Rico time. No huss, no "In this town".

## What the user wants
- "Entertaining as fuck", over-exaggerated geeked: big red veiny eyes that drift in different directions, slow blinks out of step, swaying, double vision at the craziest moments (fx.trip, table TRIP).
- The blue guy ("you") and Kevin the cone are BOTH the main characters and both equally geeked. Lots of really stupid things happen to them. Never a story in a line of people again. About 2 minutes.
- VOICE: Mark - Dynamic (3jR9BuQAOPMWUjWpi0ll), eleven_v4, the prompt begins with "[casually telling a friend a story, deadpan]". 1.12 times as fast, natural pitch. He rejected Adam ("sounds like a robot") and Tom.
- MIX: the voice is the loudest, then the sound effects, then the music. Falling and wind noises almost not there.

## How
Worked example: THE FALL (geeked-fall.js, 112 seconds). Everything runs inside a work folder.
1. script.txt WITHOUT quotation marks (the recording's prompt has them), one recording as raw.mp3 with 1 second of silence added at the end.
2. Setup: `npm i three@0.170 esbuild`, `pip install soundfile numpy pocketsphinx`, font Lilita One. Copy kit/town/engine.js, kit/town/render.py and this folder.
3. `python3 words.py .` (add unknown words to its list), extra.json = extra silence after each sentence number, `python3 assemble-geeked.py` -> voice.wav, words.json, lips.json.
4. Copy geeked-fall.js to geeked-NAME.js. Keep the characters and helpers: H() the blue guy, K() Kevin, Pn(folk[i]) people, CWm() cow, DK() ducks, MO() moon, FI() fish, MP() mop, night() / weird() / tunnel() / room() places. Write a new PLAN, new places and props.
5. sound-fall.py: change the effects and the gates (music off in the silent stares). It needs music.wav, a stereo wav of the music.
6. `python3 render.py geeked-NAME.js . --stills ...`, look at a contact sheet: two people in one picture need a camera distance of 8.5 or more. Then `python3 render2.py geeked-NAME.js` in the background: it films in pieces and goes on after a stop. About 20 minutes. Then join silent.mp4 and mix.wav at about 2800k, under 45 MB.
