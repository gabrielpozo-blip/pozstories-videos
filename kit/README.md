# Video maker
**Posting times: TWO videos a day, 12:00 (noon) and 19:00 (7 pm) Puerto Rico time.** Every new queue entry gets post_at DATE T12:00:00-04:00 or DATE T19:00:00-04:00.

## NEW THEME: EVERY VIDEO IS "IN THIS TOWN" (the user's newest wish, Dec 26, 2026, 1:50 pm; it replaces the order, the sections, the hosts, the 3-part stories, the looks and the length written anywhere below, and in the scheduled task's text)
The user said: switch the theme of everything to "in this town" and use every different context there is; the same kind of animation; ALWAYS a "huss huss huss" in some part of the video, whatever the context; always the same voices; music like the trend's.
- FORMAT: the first words are "In this town," and one impossible, concrete rule that can be SEEN. Then two or three quick, funny examples of people living with it, the one person who is different (Milo), a problem, a turn, and a last twist that throws the rule back at him. Everything follows from the one rule. The strange thing is on the screen in frame 1.
- ONE rule per video, one part, finished in itself. No 3-part stories, no full story. Slug town-NAME, kind "town", with the rule in one line in stories.json. Never a rule, twist or ending we already had, and never one copied from another creator: search first what already exists. These are worn out: everybody parties, GTA 6, lies change your body, only a hundred words a day, vaping, inherit what you sit on.
- EVERY CONTEXT, a different one each time: school, jobs, money, food, animals, weather, time, sleep, sports, family, monsters, history, movies and anime (as a theme, no real characters), technology, luck, holidays. Never the same context twice in a row. Poppy, Professor Tick and Onzo may visit as guests; Milo is the hero.
- HUSS HUSS HUSS: in every video, three times in a row at least once, spoken by Milo in his own voice, where it fits the story (pulling, running, lifting, being scared, trying very hard), big and yellow in the caption, with the camera and the beat hitting on each one. At the end again if it makes the twist funnier.
- VOICE (the user, Dec 26, 2026, several times, never change it): the narrator of every video is ElevenLabs Adam, the stock voice of the famous videos (pNInz6obpgDQGcFmaJgB "Adam - Dominant, Firm"), model eleven_multilingual_v2, plain text without acting notes, one recording. It must sound like TWO TIMES SPEED, pitch and all, fast and chipmunky; only the voice, the animation keeps its own pace. kit/town/assemble.py does both. Milo tells the story in this voice. Never Jett, never another voice, never sound out of another creator's video.
- HOW THE HUSS SOUNDS: quick and breathy like panting, never slow or spoken like a word. Reuse kit/voices/huss-adam.mp3 as WORK/huss.mp3 (Adam, eleven_v4); assemble.py cuts single breaths out of it and sets them 0.23 seconds apart.
- LENGTH: 30 to 75 seconds of finished video, which is about 150 to 370 words at this speed (town-bighead has 100 words and is 20 seconds, too short for the next ones). This replaces 150 to 175 seconds and the weekly length test. Fast, no pause.
- LOOK: kit/town, our own blocky 3D town (three.js). Never the Roblox name in the picture, its avatars, logo, studs, maps or screenshots; the caption may use #roblox only as a topic tag. New town places, props, townspeople and camera ideas in every video.
- MUSIC (the user: the EXACT same music, no swaps): the famous song is "Numbers" by TEMPOREX (2017). It is copyrighted, so it can't be put into the file or posted through the connector; the user adds it himself from the sounds in the TikTok or Instagram app. So the finished video is WORK/out-nomusic.mp4 (voice and effects only). Until the user says otherwise: do NOT put it into queue.json and do not post it with another beat. Send him out-nomusic.mp4 with SendUserFile, with the caption ready to copy and one line: add the sound "Numbers" by TEMPOREX and keep the voice louder. Never replace the song silently with our own beat (out.mp4 has one; use it only if he asks for automatic posting).
- HOW: worked example kit/town/town-bighead.js. 1. script and flop check (README rules on facts, emotion and quality still hold; the check needs 13 of 16). 2. record; creative_get_flow_run_status gives every word's start and end: save them as WORK/raw_words.json [{"text","start","end"}] and the recording as WORK/raw.mp3, then `python3 assemble.py WORK 2.0` writes voice.wav and words.json. 3. copy town-bighead.js to town-NAME.js and write new shots; each shot is [from, to, (T, k, p, L) => ...] in the recording's own seconds; sound.py holds the effects of one video, so copy it to sound-NAME.py and set the times anew. 4. setup: `mkdir -p WORK; cd WORK; npm i three@0.170 esbuild; export NODE_PATH=$PWD/node_modules ESBUILD=$PWD/node_modules/.bin/esbuild; pip install --break-system-packages playwright soundfile numpy` and the font Lilita One (kit/setup.sh shows the link). 5. `python3 sound-NAME.py WORK/voice.wav WORK/words.json WORK/mix.wav WORK/lips.json 1.0`, then `python3 render.py town-NAME.js WORK --stills 0.1,3,6,...` and look at a contact sheet (nobody blocks the main person, faces are seen, the caption covers no face), then without --stills: about 5 minutes for 35 seconds. The tempo stays 1.0 everywhere after assemble.py. When a script is recorded again, give the word times the shots were written for as WORK/ref_words.json (last argument of sound.py). No trees or props between camera and street.
- CAPTION: "In this town, ..." with the rule, one question, and exactly 5 hashtags. The user wants the tags of the huss huss huss videos: #inthistown #husshusshuss #roblox #robloxstory #fyp. Check now and then which ones those videos use.
- Still valid from below: two videos a day at noon and 7 pm, no asking, voice credits, quality, strong emotions, no copycats, kit/lessons.md. The old list (numbers 4 to 13 and the sets of six) is on hold until the user wants it back. event-emu stays queued for Dec 26, 7 pm.

## TWO VIDEOS A DAY and the order (the user's newest wish, Dec 25, 2026; it replaces every "one a day", every date and every order written elsewhere, also in the scheduled task's own prompt)
- The making task runs twice a day, about 5:17 am for the noon slot and about 1:17 pm for the 7 pm slot. Each run makes exactly ONE video, for its own slot. Stop as "nothing to make" only if THIS slot already has an entry in queue.json, not because the other slot of the day has one.
- If the noon video is not ready by 11:45, or the 7 pm video by 18:45, it takes the next free slot. Nothing is skipped, everything after it moves back one slot. A full story after part 3 must be pushed before that same deadline.
- NO ASKING: the user does not want to be asked before a video is made or posted. Make it, check it, queue it.
- TELL HIM ABOUT VOICE CREDITS (the user asked on Dec 25, 2026): check account_get_usage at the start and the end of each run. When fewer than 25000 credits are left, begin the final message with it: "Voice credits are almost out: N left, about X more videos." Say it in every run until there are more. If there are too few to finish the next video, start no recording, make nothing, and say "Voice credits are out. No new videos until you add credits or connect another account." He connects accounts himself; never do it for him.
- Work down this list. The next video is the first one that is not in stories.json as done:
  1. movie-doomsday (moved by the user to Dec 25, 7 pm, ALREADY MADE and queued)
  2. FAMOUS person episode (Dec 26, noon)
  3. EVENT episode (Dec 26, 7 pm)
  4. to 6. the new 3-part story, parts 1, 2 and 3
  7. to 13. the seven pop culture episodes below, in their order: pop-top5-anime, pop-goku-dad, pop-video-303, pop-villain-right, pop-versus-shows, pop-weird-facts, pop-comments-pick
- AFTER number 13: SETS OF SIX VIDEOS, topics and order are free (the user, Dec 25, 2026: "you can decide whatever topic you want", in any order, but cover all topics within six videos). Every set of six holds:
  - one new 3-part story (3 videos, its parts directly after each other)
    NEVER INTERRUPT A STORY (the user insists, for every story, also numbers 4 to 6): after part 1 the very next video is part 2, and after that part 3. No history, anime, movie or other video in between, also when a part is late: then the story waits for its part and nothing else takes its place.
  - one ANIME video (in some sets Pokemon, games or cartoons instead)
  - one MOVIE or SHOW video (in some sets a famous person or another pop culture hot take instead)
  - one PROFESSOR TICK video: true HISTORY, a MYTH or FOLKLORE tale, ANIMALS, PLANTS or WHAT IF (take turns, never the same of these twice in a row; the first what-if comes in set 1 or 2)
  Choose the order anew for each set, so that it does not feel like a pattern. For each video look at the views of our own videos and at what is popular now, and take the idea with the best chance. Note "set" (1, 2, 3...) for each entry in stories.json, so that the next run sees what the set still needs.
- NO COPYCATS OF OUR OWN PAST VIDEOS (the user insists): before choosing, read all of stories.json and queue.json. A new video never reuses the topic, premise, hook, twist, main joke, setting, main character, narrator voice or look of an earlier one. Only parts of one story share these, and the sections with a fixed host (movies and rankings, history, anime, and the stories with Milo) keep the host, voice and look (see "One fixed host for each section"); their topics, jokes, places and endings are still new every time. If it feels like one we already made, drop it.

## One short test video a week (the user said yes on Dec 26, 2026; for this one video it replaces the 150 to 175 seconds)
- Once a week (Monday to Sunday) ONE single episode is 45 to 60 seconds long instead of 150 to 175. All others keep their usual length. Never a part of a 3-part story and never a full story. It takes a normal slot in the order; it is not an extra video.
- About 12 to 17 scenes: the twist in the first second, one idea only, no detours, a real ending or a question for the comments. Hosts, quality, emotions and all other rules stay the same. Always render it with MIN=0, because series.py otherwise stretches it to at least 121 seconds with pauses.
- Write "length_test": true and "week" (its Monday's date) in its stories.json entry. If an entry of this week already has it, make the normal length.
- In kit/lessons.md, compare it with the long videos on the same site once it is 48 hours old: views, share still watching after 5 seconds, average watch time, new followers. After 3 tests tell the user which length works better, with the numbers, and let him decide.

`sh kit/setup.sh` once, then, inside `kit/`:
1. `python3 series.py scripts/06.txt x.mp4 --voice` prints Milo's lines for ElevenLabs (over 40 lines or 3000 characters: record it in two halves and join the mp3 files with ffmpeg).
2. `python3 series.py scripts/06.txt ../out/06.mp4 --stills` draws every scene into ../out/06.mp4.parts/. Make a contact sheet with `montage` and look at it.
3. `python3 align.py scripts/06.txt milo06.mp3` matches the recording to the script. Every line must say ok.
4. `python3 series.py scripts/06.txt ../out/06.mp4 --milo=milo06.mp3` makes the video. Run it in the background and poll. Length: 150 to 175 seconds. Over 179 seconds YouTube no longer treats it as a Short, so cut scenes instead.
5. `python3 listen.py ../out/06.mp4` writes down what can be heard.

## High quality in EVERY video
The user asked for this on Dec 25, 2026: "do this for every post, I don't want bad quality vids". It holds for every episode: movie, Pokemon, famous person, event and every part of a series. No video goes into the queue before all of this is true:
- VOICES: every character that speaks has a natural ElevenLabs voice that fits, also the side characters in the speech bubbles. Never the robotic Kokoro voices in a finished video. Record all lines of one side character in one short request (it costs little), align and cut them like the narrator, and add what series.py still needs for this.
- MOUTHS move with the sound: whoever speaks opens and closes the mouth with the loudness of the recording, also the main character while telling the story.
- MOTION: smooth, 30 new drawings a second (STEP = 1), unless the style is meant to look like stop motion. Something always moves: camera, gestures, eyes, background. No scene is a still picture.
- DEPTH AND LIGHT: several layers that move at different speeds, light and shadow that fit the place, rich backgrounds, and pictures that show what is being said (props, small actions), not only characters standing there.
- SHARP: 1080x1920, encoded with -preset medium -crf 17 or 18 (under 95 MB), sound 192k, clear voice, music quieter than the voice.
- CHECK: look at 10 frames at full size and at one 3-second piece frame by frame, and listen to the whole video. Fix anything blurry, covered, jerky, robotic or boring. If time or credits run short, make fewer scenes, never worse ones.

## Strong emotions in EVERY video
The user asked for this on Dec 25, 2026: the emotions must be animated and edited into every video, so that it grabs the viewers' attention. Plan one clear feeling for each scene and show it in all of these at once:
- FACE AND BODY: big, exaggerated expressions that change within the scene; the whole body acts (jumps back, shakes, collapses, hugs, runs), never only the mouth.
- CAMERA AND CUTS: a fast zoom onto the face at the moment of the reaction, a cut to whoever speaks, a shake on an impact, a slow push-in for sadness or suspense, a wide shot for something big. A new picture or camera move every 2 to 3 seconds.
- LIGHT, COLOUR, EFFECTS: shock = flash, speed lines, big "!"; fear = cold and dark, trembling, heartbeat; sadness = blue, slow, tears, quiet; anger = red pulse, steam; joy = warm glow, confetti, bouncing; love = soft light, hearts. The change must be easy to see.
- SOUND: the music follows the feeling (stops before a shock, gets soft when sad, races in a chase), with a hit, a riser or a silence at the right moment. The voice really laughs, whispers, cries, screams.
- UPS AND DOWNS: the feeling changes at least every 3 or 4 scenes; the strongest one comes near the end.
- FIRST SECOND: open in the middle of the strongest picture, a huge face or something impossible, moving at once, with the most surprising words. No greeting, no slow start.
- CHECK: mute the video and look at 10 frames: is the feeling clear in each without the words? Is there any stretch of 4 seconds in which nothing surprising happens? Then fix it.

## A story with its own style
Line 1 of the script may be `number or badge | title | style_NAME`: series.py then draws with kit/style_NAME.py (see style_doomsday.py: CAST, VOICE, SPEED, background, draw, render_scene, soundtrack). style_doomsday.py already has what the quality and emotion rules ask for; reuse its engine and draw new characters, places and a new look: mouths that follow the sound (LIP), feelings acted with the whole body (character), a camera that cuts to reactions and speakers (camera), light and hits for each feeling (mood_light), far, ground and near layers (background), small shows for the words (shows, rain) and music that follows the feeling. In the script, `mood then:mood2` changes the feeling inside a scene, `hook` opens on a huge face, `late` shows the panel at the turn. Side characters: `--cast=voices/SLUG.cast.json` with {"spoken line": ["file.mp3", start, end]} (creative_get_flow_run_status gives the word times). A render takes about 20 minutes: run it in the background. Over 95 MB: two-pass ffmpeg at -b:v 4000k. Too long? Cut the weakest lines from the script and the cuts.json together, or set TEMPO=1.2 (the default is 1.1). Up to 47 scenes with several speech bubbles fit into 175 seconds.

A second worked example: style_tycho.py (ink and watercolour manuscript). It imports style_doomsday.py as D and replaces only what looks different: D.HOST = who tells the video (their mouth follows the narration), D.cut, D.limb, D.prop, D.DRAW, D.FACE, D.TOP, D.ZOOM, D.SIZE. Rendered with TEMPO=1.2, which now also sets the pace of the side voices. After align.py, check that no line starts or ends with a word of its neighbour, and correct the cuts.json by hand if it does. A whole render takes about 8 minutes.

A third worked example, for Professor Tick: style_emu.py (his paper look with people, animals, a truck and moving flocks). Useful scene flags there: `low` puts the panel under the faces and still lets the camera cut in, `now` shows the panel from the very first frame. For the first scene write `who@540<540`, so that the character already stands there in frame 1 and doesn't pop up from below. D.MARK lifts the ! and anger signs of tall characters off their face.

## Special requests for the first videos
(The order at the top replaces the dates in this part.)
The user asked for this on Dec 25, 2026: the video of Saturday, Dec 26, 2026 is a single MOVIE episode about Avengers: Doomsday, not Part 1 of a new story. Slug movie-doomsday. ALREADY MADE on Dec 25 and in the queue: do not make it again.
- Follow "Movie episodes" below. Search first: what is out, what people are talking about, and true, checked behind-the-scenes facts. Label theories as theories and rumours as rumours.
- NO SPOILERS for the new film: nothing about its plot turns, deaths, surprise appearances or ending. Use what the trailers and official announcements showed, the making of it, the earlier films, and what fans argue about.
- The usual rule stands: no Marvel character, costume, mask, logo or look-alike is drawn; our own host and cast act out the jokes.
- Then, as the user asked later the same day (this replaces the Pokemon episode first planned for Dec 27): Dec 27 is a FAMOUS person episode, Dec 28 an important EVENT episode, and Dec 29 starts a new 3-part story.
- If one of these videos could not be made on its day, make it the next day and move everything after it by one day.

## Pop culture episodes (numbers 7 to 13 of the order at the top)
The user asked for these seven single episodes on Dec 25, 2026. They come after the 3-part story, in this order:
- 1. slug pop-top5-anime: top five anime, a bold ranking to argue about. One Piece is NUMBER FIVE (the user's own choice). Suggested: 4 Death Note, 3 Attack on Titan, 2 Fullmetal Alchemist: Brotherhood, 1 Vinland Saga. Every place gets a real reason.
- 2. slug pop-goku-dad: hot take, "Goku is a terrible dad, and I can prove it".
- 3. slug pop-video-303: our own creepy story, light horror, clearly fiction: "Every night at 3:03 my phone gets a video of me sleeping. I live alone."
- 4. slug pop-villain-right: movie villains who had a point (Killmonger, Thanos, Magneto).
- 5. slug pop-versus-shows: Breaking Bad or Game of Thrones, you only keep one.
- 6. slug pop-weird-facts: weird true facts, starting with the jellyfish that can age backwards. Every fact checked in two good sources.
- 7. slug pop-comments-pick: rank what the comments of this week argued about most (read them with Windsor.ai; if there are too few, take the most argued-about pop culture topic of the week).
- In stories.json: kind "popculture", parts_total 1, no full_video. Badge "Hot Take" (pop-video-303: "Scary Story", pop-weird-facts: "It Really Happened").
- These episodes may say the names of the shows, movies and characters. All other rules stand: quality, emotions, length, a new voice and look each time, hot takes about the fiction and never insults about real people, and no character, costume, logo or look-alike drawn, no clips and no music from the shows. Our own cast acts it out.
- QUALITY (the user asked again on Dec 25, 2026): high quality in every one. Every emotion is animated in the face, the whole body and the camera, every scene has smooth, good animation, and sound effects and music that fit what happens. Do both checks, "High quality in EVERY video" and "Strong emotions in EVERY video", before queueing. A video that fails is fixed, not queued.

## The cast of a story
- Main character and narrator of every made-up story: Milo, with his own voice (see "One fixed host for each section"). This replaces the older wish for a new main character in every story.
- Everybody around him is new in every story: friends, enemies, animals, each with a fitting new ElevenLabs voice, kept for all 3 parts and saved in stories.json.
- Episodes without a fixed host (famous people, versus, Pokemon talk) get a new character and a new voice, never one already used in stories.json.

## One fixed host for each section
**Check this before writing any script, every time: HISTORY, MYTHS, ANIMALS, PLANTS and WHAT IF = Professor Tick. MOVIES = Poppy. ANIME = Onzo. STORIES (every 3-part story and every random made-up story, also the creepy ones) = MILO.** (The user repeated this on Dec 25, 2026: "he should always be the main character, because that's my main character".)
- MILO is the main character and the narrator of every made-up story, with his own voice (Jett, 6IwYbsNENZgAB1dtBZDp). Every story is completely new: other place, other events, other problem, other friends and enemies. It never continues or mentions the dungeon story, and Ren, Mags and Rattle do not come back. Each story starts fresh, as if nothing had happened before. He may have another job, other clothes over his red shirt, or live in another time, but he is always recognisable: brown hair, blocky head, red shirt with the white lightning bolt, brave mouth and bad luck.
- Each story still gets its own animation style, places and colours; Milo is redrawn in that style. Movement, mouths, light and emotions must be at the level of style_doomsday.py, not of the old Milo videos.
The user asked for this on Dec 25, 2026: the show has sections, and each has its own character. All three are on the profile picture. They are drawn in kit/hosts.py and style_doomsday.py (paper cut-out look).
- MOVIES and rankings: Poppy the popcorn (next part).
- HISTORY (every EVENT episode), myths and folklore, animals and plants, what-if videos (also pop-weird-facts, which opens with the jellyfish): Professor Tick, an old hourglass with an explorer's hat, a monocle and a huge white moustache. He was there for everything and is offended that nobody asked him.
- ANIME (every episode about anime: pop-goku-dad, and pop-top5-anime, where Onzo ranks instead of Poppy, badge "Hot Take"): Onzo, a tiny rice ball with a black seaweed belt, a red headband and blue flame hair, who believes he is the strongest fighter in the universe and shouts the names of his attacks. Never draw a real anime character.
- PROFESSOR TICK'S VOICE, chosen in his first episode (event-emu, Dec 26, 2026), keep it for ever: Gerald, fGIZlgPQ75MMlvQ6WxgY. He speaks slowly, so render with TEMPO=1.24.
- Tick and Onzo get their ElevenLabs voices in their first episode: choose a fitting one, write it into this part, and keep it for ever. Host, voice and paper look stay; topics, jokes, places, guests and endings are new every time. This beats the rule about a new character, voice and look for every video.
- Hosts may visit each other for a quick joke.
- Famous people, versus videos and Pokemon talk get new characters, as good as these.

## Poppy hosts the movies and the rankings
The user asked for this on Dec 25, 2026. This beats the rules below about a new character, voice and look for every video, but only for MOVIE episodes and RANKINGS ("top 5 ..." videos):
- Poppy the popcorn is always the main character and tells the video, with Gus and Chip as her friends. Same voices (Poppy FGY2WhTYpPnrIDTdsKH5, Gus N2lVS1w4EtoT3dr4eOWO, Chip o7bn7T3k6h58H9hn9j3y) and the same paper cut-out look (style_doomsday.py), so that people recognise the show. Badge "Movie Night", or "Poppy Ranks" for a ranking.
- Every episode still has new places, new guest characters, new jokes and another ending: never the vacuum ending twice in a row.
- A ranking counts down to number 1, keeps the most surprising one for the end, gives a true, checked reason or a clearly funny opinion for each place, and asks people to argue in the comments. All drawing rules for movies and Pokemon hold here too.
- From the pop culture list this means pop-villain-right and pop-comments-pick when it is a ranking: Poppy hosts them, with the badge "Poppy Ranks" for the rankings.

## Characters as good as Poppy, Milo, Gus and Chip
The user said this on Dec 25, 2026: Poppy, Milo and the others don't have to be the main characters, but every new character has to be as good as they are.
- Make new characters around Milo for every story, each with: a simple shape you know at once, even tiny; big, expressive eyes and a clear mouth; strong colours; one special thing (Poppy's 3D glasses, Gus's straw, Milo's red shirt); a funny personality in one sentence (Gus: a tired, flat soda; Chip: scared of everything); and a voice that fits.
- A group needs contrast: different shapes, sizes, colours and tempers that make each other funny.
- Test: put the new cast side by side with Poppy and Gus (style_doomsday.py). If they look plainer or duller, redraw them before going on.

## New animation style for every story
The user asked for this: change the animation in every story, not only the characters.
- Every new story gets its own animation style, clearly different at first glance from Milo's blocky dungeon look and from every earlier story. Change how the characters are built (for example round and soft, paper cut-outs, stick figures with big heads, pixel art, clay-like, comic-book ink, shadow puppets, chalk on a board), the colours and light, the backgrounds, the way they move (bouncy, snappy, floaty, stop-motion), the camera moves and scene changes, and the caption style.
- Write it as a separate drawing file for the story (kit/style_SLUG.py) that series.py uses, so that Milo's drawing code stays as it is. An original style only: never copy a known show, film, game, studio or artist.
- Within one story, all 3 parts keep the same style.
- Save it in stories.json as "look", and never repeat a look that is already listed there.
- Quality first: test the style on 6 stills and one 5-second moving clip before drawing the whole video. Faces must show clear emotions, captions must be easy to read, and nothing may flicker or overlap. If a style doesn't look good, simplify it or pick another one.

## Full story after part 3
The user asked for this: when a story finishes, he gets the whole story as one video and posts it on YouTube himself.
- After recording each part, save its recording and its .cuts.json as kit/voices/SLUG-N.mp3 and kit/voices/SLUG-N.mp3.cuts.json and commit them: the full story is built from them two days later.
- On the day of part 3, after part 3 is queued, also build the full story: `MIN=0 python3 series.py "scripts/SLUG-1.txt+scripts/SLUG-2.txt+scripts/SLUG-3.txt@Story Title" ../out/SLUG-full.mp4 --milo=voices/SLUG-1.mp3+voices/SLUG-2.mp3+voices/SLUG-3.mp3`. The badge then shows only the story title, never parts. Its "TOO LONG" note doesn't matter here. If it is over 90 MB, re-encode it with -crf 24.
- Check it like the others, copy it to SLUG-full.mp4 in the repository, and add "full_video": its raw.githubusercontent.com link to part 3's entry in queue.json. The posting task sends it to him; it is never posted automatically.
- If the full story fails, part 3 still goes out: say so.

## YouTube
The daily video also goes to YouTube Shorts. Only if a video is over 175 seconds, add a sped-up copy just for YouTube and put its link in the entry as "youtube_video".

## Order of episodes: lots of variety
(Older plan. The order at the top of this file replaces its rounds and days; its rules on variety and never repeating still hold.)
The user asked for this on Dec 25, 2026. One round is: three single episodes, one a day, then a new 3-part story. Then the next round, and so on.
- The three singles, in this order: 1 MOVIE, 2 FAMOUS person, 3 important EVENT. In every second round a POKEMON episode takes the movie's place. The first round (Dec 26, 2026) has the movie.
- Look at stories.json to see what is next. Copyright-free characters (see below) are used in the 3-part stories.
- Never repeat a topic, person, movie or event. Two videos in a row never share the same kind of joke, setting, mood or hook. Every single gets its own narrator voice and look, like a story.

## Story types for Milo's stories
Choose the one that fits what is popular now, and use a different type each time until most have had a turn (save it as "kind"):
- epic anime-style fights and tournaments with powers, rivals and a comeback; waking up inside a video game; time loops, time travel gone wrong, swapping bodies
- creepy rules to follow (night shift, empty hotel, strange babysitting job), light horror only; survival: desert island, zombies, a storm, lost in space
- "what if" worlds: no gravity for a day, everybody reads minds, animals talk; superheroes and villains we invent, with useless or ridiculous powers
- detectives, heists, impossible escapes; petty revenge and karma, crazy bosses, terrible jobs, nightmare neighbours; school and family disasters (nothing romantic with anyone under 18)
- pets with a secret life, monsters who are bad at being scary; robots, aliens and AI that take everything literally; sports underdogs, cooking contests, game shows
- made-up internet mysteries, clearly fiction; copyright-free characters from myths, fairy tales and classic books, checked as below
This is a start, not a limit. Never the same type twice in a row. Plan all 3 parts first: a hook and a disaster, a twist nobody expects, then the biggest action and a real ending. A life lesson may grow out of it, shown and never preached.

## Event episodes
The user asked for this: important events. Slug event-NAME, kind "event", one part, badge "It Really Happened", no full_video.
- One real, important or unbelievable event from history (a discovery, a first, an escape, a great mistake, a record, a strange day that changed the world), told funny and gripping, with a cliffhanger. One that fits the day's date is a bonus.
- Only true: check every fact, date and number in at least two good sources, invent nothing, show the year on a panel. No recent tragedies, current politics, elections or religious conflict, and no jokes about victims.
- Pictures: our own host and cast act it out. People from history may appear as simple cartoons in our style; living people aren't drawn.

## History, myths and folklore (the user's wish, Dec 25, 2026)
He said: anything from history, as long as it is entertaining, and also folklore and myths: Egyptians, Greeks "and everything".
- HISTORY: any time and any place (this widens "Event episodes"). Take only the most entertaining parts: the craziest moment, the strangest person, the plan that went wrong, the detail nobody believes. No school lesson, no list of dates. The first history video (number 3 of the order at the top) is a true event told this way. All facts checked as in "Event episodes".
- MYTHS AND FOLKLORE: Egyptian and Greek first, then Norse, Aztec, Maya, Taino and Caribbean, Japanese, African, Celtic and others, plus monsters, ghosts and legends from all over the world. Slug myth-NAME, kind "myth", one part (a big one may be a 3-part story), badge "Myth Time", no full_video for a single.
- Say clearly that it is a myth or a legend, never sell it as something that happened. Check in two good sources how the old story really goes; where versions differ, choose one and say so in a few words. When real history stands behind a myth, that makes a great twist.
- Draw gods, heroes and monsters in our own style from the old sources, never like a film, game, comic or show version. No gore, nothing sexual: skip or soften those parts. Be respectful: no jokes against a people or a faith, and leave out figures of religions that are widely followed today.
- WHEN: the fixed order at the top stays as it is. After number 13, one Professor Tick video in every set of six, see the top. Never the same culture twice in a row, never the same tale twice.

## Animals and plants with Professor Tick
The user asked for this on Dec 25, 2026: Professor Tick also tells stories about animals, facts about them and interesting things people might not know, and the same with plants. Slugs animal-NAME and plant-NAME, kind "animal" or "plant", one part, badge "Wild But True", no full_video.
- A STORY, not a list: one animal or plant (or one strange thing that a few of them do) with a hook, trouble, a surprise and an ending. For example an octopus that breaks out of its tank, a plant that counts before it bites, trees that warn each other. Tick was there, of course, and is offended.
- Only things most people don't know. Skip the facts everybody has heard. Everything is true: check every fact and number in at least two good sources (museums, universities, science magazines), and say so when scientists are not sure.
- Draw the animals and plants as our own characters with big feelings, but with the real body and colours, so that people recognise them. Not like a known cartoon animal. No gore: hunting and eating are shown funny or only hinted at.
- Never make a dangerous thing look safe to try: no touching wild animals, no eating or using wild plants, no home remedies.
- Never the same animal or plant twice.

## What if videos with Professor Tick
The user wants Professor Tick to host these. He is the referee and the commentator: he starts the race, explains what goes wrong and is offended that nobody asked him first.
The user asked for this on Dec 25, 2026: theoretical things that might happen, played out step by step. His example: your car races a cop car. Who is quicker? Yours is, but it burns all its gas, and then the police catches you. Slug whatif-TOPIC, kind "whatif", one part, badge "What If?", no full_video.
- The first one is his: whatif-car-vs-cop. Your car is faster, you pull away, you celebrate, the needle drops, the engine dies, and here comes the siren.
- HOW IT WORKS: one clear question in the first two seconds, two sides or one crazy choice, then it plays out like a race: who leads, what goes wrong, who leads now. The answer everybody expects turns out wrong because of a real thing nobody thought of (gas, heat, weight, sleep, hunger, radio). End with the winner and a question for the comments.
- The situation is made up, the reasons are true: speeds, fuel, distances, strength and time are checked in two good sources and shown on a panel. Say "in theory" and say what was assumed. Never invent a number.
- Kinds: car against anything, animal against animal, you against a thousand chickens, last one awake, stuck in a lift, the Earth stops for a second, a normal person in ancient Rome. Never the same kind twice in a row.
- Everything is a cartoon with our own cast. No real car brands or logos, no real people. Never a guide: no real tips for getting away from the police, breaking the law or doing something dangerous, and whoever does it pays for it in a funny way. No gore, nothing about real attacks, wars or disasters.

## Movie episodes
The user asked for this: one single episode that explains a very popular nerdy movie (Star Wars, Marvel and Avengers, Shrek and the like), funny, ending on a cliffhanger, and then back to the series.
- Order: see "Order of episodes". Slug movie-NAME, a single part, badge "Movie Night". In stories.json: kind "movie", parts_total 1, plus the movie's title. Never the same movie twice. Don't build a full_video for it.
- Pick a movie that is being talked about now (search first): a new release, a sequel or an anniversary, or an all-time favourite. Big, family-friendly blockbusters.
- It is a comedy talk ABOUT the movie, not a retelling of it. Our host gives wild true behind-the-scenes facts (each checked in two good sources), funny opinions, questions nobody asks, jokes about plot holes and odd choices, and what fans argue about. The premise in one or two sentences is enough; never walk through the plot or act out its scenes, and quote no lines.
- CLIFFHANGER: keep the craziest true fact for the end and stop right before it ("and what really happened on set that day..."). Last line: "Want to know? Say so in the comments", or a tease of the next story.
- PICTURES: everything drawn is our own. The host is an original character of ours, with original friends who react and act out the jokes, and generic places and props (space, a swamp, a city, a castle, popcorn, a cinema seat). Never draw the movie's characters, costumes, masks, weapons, ships, logos, title lettering or poster, also not in blocky, disguised, renamed or "very similar" form: a look-alike is still their character and can still bring a strike. No clips, no screenshots, no music or sound effects from the movie, no imitation of an actor's voice. The narrator says the names; the pictures show our own cast.
- The caption may name the movie and use its hashtag. Never suggest that the studio made or approved it. Jokes about the story, never insults about real actors.

## Famous people episodes
The user asked for this too: entertaining stories about famous people. For when, see "Order of episodes". Slug famous-NAME, one part, badge "True Story", kind "famous". Never the same person twice. No full_video.
- Only TRUE stories, told funny: the craziest thing that really happened to them, a wild failure before the success, a bet, an escape, an unbelievable coincidence. Check every fact, date and number in at least two good sources. If a tale is only a legend, say so in the video.
- Best choice: people from history (inventors, explorers, pirates, athletes, artists, kings and queens). A living star only for a harmless, well-documented story that they have told themselves or that was widely reported. No gossip, crime, health, love life, family, politics or religion, nothing embarrassing, and nobody who was under 18 at the time.
- Never invent words, thoughts or scenes for a real person, and never imitate a voice. Jokes come from our host's reactions and laugh with the person, not at them.
- Pictures: our own host tells it and acts it out with our own cast. A person from history may appear as a simple cartoon in our style. A living person isn't drawn: show the places, the things and the host's reactions.
- Same hook, length and cliffhanger rules as the movie episodes. Caption: may name the person; no wording that suggests they are part of it. "Should I finish it?" only if something is really left to tell.

## More single-episode ideas
The user asked for this on Dec 25, 2026. For when, see "Order of episodes".
- Movie episodes may also explain the movie: hidden meanings, clues people missed, what the ending could mean, fan theories. Say clearly what is a fact and what is only a theory. The movie rules above still apply: brief premise only, no scene-by-scene retelling, and none of its characters drawn.
- POKEMON episodes (slug pokemon-TOPIC, kind "pokemon", one part, badge "Poke Talk", no full_video). True, checked facts about the games, cards and show, funny questions, strange lore, fan theories (called theories). The narrator may say the names. Never draw a Pokemon, a trainer, a ball, a card design or the logo, also not renamed, disguised or look-alike; no game or show music, sounds or clips. The pictures show our own host and creatures we invent ourselves, clearly different from any real Pokemon.
- COPYRIGHT-FREE CHARACTERS: when planning a new 3-part story or a single episode, also look for characters in the public domain (old myths, fairy tales, legends, classic books) and use one when it makes a funnier or more gripping story. Before drawing one, check in two good sources that the original work is in the public domain in the United States, and note the work, its year and the sources in stories.json as "public_domain". Use only what is in that original work, drawn in our own style, never a later film or studio version (its costume, colours, names or songs). If it isn't clear, invent our own character. Don't use their names in a way that suggests an official product.

## Script file
Line 1: `number | title`. Then one scene per line: `place flags | [tone] what Milo says | who@x<start mood act +item "spoken line" ; next character`
- places: cell hall dark cave lava town(red moon) ruins(night, no moon) city market streetday street room shop village home
- flags: shake knock clang rain tense, tags (PLAYER/NPC labels; if used once, they show only where written), show=item, panel=WORDS_WITH_UNDERSCORES, close=x (close-up; the person must stand at that x)
- who: poor (Milo), milo (Milo in the red shirt), ren and sky (real players), mags rattle guard kid gate(boss) slime(shade) a b vince bo nia. x from 150 to 930, 250 apart; `<-150` walks in
- moods: calm happy sad shock scared angry, blank (NPC with glowing eyes and a smile). acts: idle talk give cheer jump shake
- items: fish key sword coin bread sandwich ring broom torch stick potion heart
- Keep Milo's line under 14 words, speech bubbles under 8 words. With the boss (gate) in the shot keep the caption to two lines and don't use close=.
- tone is an acting note for ElevenLabs, such as [terrified whisper] or [laughing, crying].
New places, characters and items are drawn in make_video.py; the cast and the voices are in series.py. Add at least one new thing every episode or two.
