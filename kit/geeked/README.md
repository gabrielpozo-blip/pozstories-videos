# The geeked show: how to make one
Worked example: THE LINE (geeked-line.js, 66 seconds). All commands run inside a work folder WORK.
1. Script in WORK/script.txt WITHOUT quotation marks (the recording's prompt has them), one ElevenLabs recording as WORK/raw.mp3.
2. Setup: `npm i three@0.170 esbuild`, `pip install soundfile numpy pocketsphinx`, font Lilita One. Copy kit/town/engine.js, kit/town/render.py and the files of this folder into WORK.
3. `python3 words.py .` (add unknown words to its list), extra.json = extra silence after each sentence number, `python3 assemble-geeked.py` (1.34 times as fast, natural pitch) -> voice.wav, words.json, lips.json.
4. Copy geeked-line.js to geeked-NAME.js. Keep everything except PLAN and UP. H() = the blue guy, K() = Kevin, Pn(folk[i]) = round people, CW() = cow, night() / dawn() = light. Both heroes keep the red veiny eyes, half closed (open .34 to .5, only a shock .9).
5. sound-line.py: change the effects and the gates (music off in the silent stares). It needs WORK/music.wav: a stereo wav of the music.
6. `python3 render.py geeked-NAME.js . --stills ...`, check a contact sheet, then the full render in the background, about 20 minutes. Keep it under 95 MB.
