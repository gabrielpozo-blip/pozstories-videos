# The geeked show: the user's rules and how to make one (Dec 27, 2026, evening)
Since tonight the channel posts ONLY geeked videos, two a day: 7:00 am and 1:00 pm Puerto Rico time. No huss, no "In this town".

## What the user wants
- THE THEME IS ALWAYS THAT THEY ARE GEEKED (the user, Dec 27, 2026: "remember, you have to follow the theme of them being geeked"). In EVERY video, the Reddit ones too: both of them geeked from the first to the last picture, and the story is funny BECAUSE they are geeked: they notice things far too late, misunderstand everything, take the stupidest idea seriously and find it all normal. A story that would work the same with two normal people is not ready.
- NAMES: the blue guy is called POZ (the user chose it), the cone is KEVIN. The narrator says "you" for Poz; other characters may call him Poz.
- "Entertaining as fuck", over-exaggerated geeked: big red veiny eyes that drift in different directions, slow blinks out of step, swaying, double vision at the craziest moments (fx.trip, table TRIP).
- The blue guy ("you") and Kevin the cone are BOTH the main characters and both equally geeked. Lots of really stupid things happen to them. Never a story in a line of people again. About 2 minutes.
- VOICE: Mark - Dynamic (3jR9BuQAOPMWUjWpi0ll), eleven_v4, 1.12 times as fast, natural pitch. THE VOICE OF "THE FALL" (geeked-fall) IS THE ONE HE WANTS (Dec 28, 2026): the prompt begins with "[casually telling a friend a story, deadpan]", a little energy on "You're so fucking geeked", the story a bit slower and calm. NEVER SCREAMING: a take with excited tags, capitals and exclamation marks was "too much emotion". He rejected Adam ("sounds like a robot") and Tom.
- MIX: the voice is the loudest, then the sound effects, then the music. Falling and wind noises almost not there. NO LOUD EFFECTS (the user, Dec 27, 2026, night: "some sound effects are really loud"): cheering, slams, booms, screams and sprinklers were up to 13 dB louder than the voice. Always start from sound-yard.py, keep its LOUDNESS GUARD, and check its printed list: after it, no effect may be louder than 8 dB under the voice.

- LOTS OF ACTION (the user, Dec 28, 2026, about THE SPEAKER: "really dumb", "he's just a trash bin", "get better ideas for real"; about THE FALL: "stupid but really entertaining", "at least he was falling", "it has to have a lot of action"): ONE BIG PHYSICAL DISASTER runs through the whole video from the first picture to the last (falling, flying, being dragged, chased, rolling) and gets bigger and faster. The two hardly notice. Talking happens WHILE it goes on. Never a story where they mostly stand, sit or talk. An idea of the list below that is only talk or waiting must get such a disaster first, or be skipped.

- THE FALL IS THE MODEL (the user, Dec 28, 2026: "one of the best videos we made", "I like all those details, all those things that were happening make part of the story", "have some variety"): lots of strange little things happen around them all the time and belong to the story (hot dogs raining upwards, a fish walking a guy). New ones in every video; never the same trick again and again ("the moon does this, the sun does that").
- When he writes while a video is being made, answer him and KEEP MAKING IT in the background (Dec 28, 2026).

## How
Worked example: THE FALL (geeked-fall.js, 112 seconds). Everything runs inside a work folder. Newest example: THE YARD (geeked-yard.js, sound-yard.py, yard.script.txt), with a yard, a house, a night, an inside, a snowman and a raccoon to use again.
1. script.txt WITHOUT quotation marks (the recording's prompt has them), one recording as raw.mp3 with 1 second of silence added at the end.
2. Setup: `npm i three@0.170 esbuild`, `pip install soundfile numpy pocketsphinx`, font Lilita One. Copy kit/town/engine.js, kit/town/render.py and this folder.
3. `python3 words.py .` (add unknown words to its list), extra.json = extra silence after each sentence number, `python3 assemble-geeked.py` -> voice.wav, words.json, lips.json.
4. Copy geeked-fall.js to geeked-NAME.js. Keep the characters and helpers: H() the blue guy, K() Kevin, Pn(folk[i]) people, CWm() cow, DK() ducks, MO() moon, FI() fish, MP() mop, night() / weird() / tunnel() / room() places. Write a new PLAN, new places and props.
5. sound-yard.py (not sound-fall.py, it has no loudness guard): change the effects and the gates (music off in the silent stares). It needs music.wav, a stereo wav of kit/geeked/music-goofy.m4a.
6. `python3 render.py geeked-NAME.js . --stills ...`, look at a contact sheet: two people in one picture need a camera distance of 8.5 or more. Then `python3 render2.py geeked-NAME.js .` (with the dot, and ESBUILD set) in the background: it films in pieces and goes on after a stop. About 20 minutes. Then join silent.mp4 and mix.wav at about 2800k, under 45 MB.

## Rules of the show (the scheduled task works from this file)
- FIRST WORDS, always: "You're so fucking geeked!" with the exclamation mark, also in the caption (in script.txt keep a comma there, so it stays one sentence), and then the stupid situation, which is already happening in the first picture. The first two seconds must stop people from scrolling.
- A new stupid event every 4 to 6 seconds, really stupid ACTIONS, each dumber than the last. The two just take it. Everybody treats it as completely normal. The end comes back to something from the beginning.
- NOBODY EXPLAINS WHY they are like that. Never say or show drugs, smoke, a joint, a pipe, pills or alcohol, and never the words high, stoned or weed, also not in captions. TikTok makes videos that discuss drugs 18+ and keeps them out of the For You feed.
- Second person, present time, dead calm, never loud (see VOICE): "You go, ... He goes, ..." Short sentences, 310 to 360 words, 105 to 130 seconds. Light swearing one to three times, captions write F*CK. No insults against groups, nothing sexual.
- After the dumbest lines half a second to a second of silence without music, just two red-eyed faces staring.
- Captions: one word at a time, capital letters, white, what somebody says in yellow, never over a face or a mouth.
- Music in every video: kit/geeked/music-goofy.m4a, our own goofy beat (the user chose it on Dec 28, 2026; before that kit/town/music-user.m4a). Never a commercial song in a scheduled video.
- Everything drawn is our own: no character, logo or brand of somebody else. Never copy a story, joke or character of @foggedkev, @yougeekedagain or anybody else.
- EVENTS OF RIGHT NOW: one web search, then put ONE thing people celebrate or talk about on the posting day into the story (New Year's, Three Kings Day on January 6, the season, a big final, a known meme), seen in the picture and used for a joke. True, still on, funny without knowing it. Never deaths, disasters, crimes, wars, politics or real persons. Never the same event joke twice.

## ONE FROM REDDIT, ONE NEW (the user, Dec 27, 2026: "do one from Reddit and one new, keep the hype")
- 7:00 AM SLOT = A HYPE VIDEO INSPIRED BY REDDIT (the user, Dec 27, 2026, night: "it has to be like some really crazy ass high stories", "take inspiration from Reddit. Don't use the exact same story", "use some of your stories and use some of Reddit's"). Search the web for the CRAZIEST, funniest things people told on Reddit about what they did while completely out of it. Take only the spark, one crazy situation or misunderstanding, and build OUR OWN story from it: other events, another order, our own jokes, twist and ending. Somebody who knows the post must not recognize it as the same story. A mild or merely awkward spark is not enough: if it isn't unhinged from the first second, look for another one. The spark may come from a story about being high, but the video follows the rule above: they are simply geeked, and drugs are never shown, named or explained, also not in captions.
  It is a full hype video exactly like THE FALL and the 1 pm ones: the music, the effects, the crazy eyes, the silent stares. It must never feel like somebody reading out a post. Never copy sentences, never show or name the user, the post or a real person, no private details, no screenshots or Reddit logo, and never say it is a true story or from Reddit. If Reddit itself can't be opened, use articles about funny Reddit stories. No sparks about death, abuse, illness, sex, crimes, somebody's children, driving while out of it, or anybody getting hurt or overdosing. In stories.json: "kind": "geeked", "source": "reddit", the link in "sources" and an honest premise, no "geeked_idea". Never the same spark twice.
- 1:00 PM SLOT = A NEW ONE of ours, the next number of IDEAS.
- Everything else is the same for both: "You are so fucking geeked", the hype, the crazy eyes, two minutes, Mark's voice, one event of right now if it fits.

## IDEAS for the 1 pm slot (in this order; an idea may move forward if it fits the event much better; "geeked_idea" in stories.json)
Made and posted Dec 27: 1 THE LINE (deleted again), 1b THE FALL (geeked-fall, posted at 7:45 pm). Each is only the start: build it up until everything is out of hand. Search first whether a known video already tells it.
2. (MADE, NEVER POSTED, the user found it dumb: no action) THE SPEAKER: you two order food, on foot, and the speaker is a trash can. It answers. Kevin climbs in to talk to the manager.
3. THE ELEVATOR: nobody pressed a button. People move in, somebody has a birthday, there is an elevator mayor. Then somebody presses a button.
4. THE PIZZA: the delivery guy sits down on your couch and waits for the pizza with you two. Then his boss comes to look for him, and sits down too.
5. THE LOST PHONE: the whole city helps you look for your phone, with a helicopter. You are on the phone with Kevin the whole time.
6. THE NICE HOUSE: your friend's house is a furniture store. A family buys the couch you are on, and takes you home.
7. THE STARING CONTEST: against a shop window dummy, with Kevin as the referee. It gets into the world championship.
8. HIDE AND SEEK: hiding for three hours, nobody is looking for you. Then somebody else is in the closet.
9. THE FRIDGE: you look into the fridge for so long that you work in the supermarket now. Kevin becomes the manager. You don't.
10. THE WRONG WEDDING: you two came in for the toilet, and now you give the speech and Kevin is the priest.
When two are left, write ten new ones here and tell the user the list. Worn out, never retell: pulled over by a cop without a car, a cop who is geeked too, strangers who are roommates, a stop sign that should turn green, fifty nuggets by mistake.
