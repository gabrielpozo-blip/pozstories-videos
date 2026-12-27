"""python3 words.py WORK   Finds the start and end of every word: WORK/raw.mp3 + WORK/script.txt -> WORK/raw_words.json (for recordings that come without word times)."""
import sys, json, re, subprocess, numpy as np
from pocketsphinx import Decoder, Config
K=sys.argv[1]+'/'; x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',K+'raw.mp3','-ac','1','-ar','16000','-f','s16le','-'],stdout=subprocess.PIPE).stdout,np.int16)
words=open(K+'script.txt').read().split(); norm=lambda w: re.sub(r"[^a-z']",'',w.lower())
d=Decoder(Config(samprate=16000,beam=1e-80,wbeam=1e-60,pbeam=1e-80))
for w,p in (('geeked','G IY K T'),('roblox','R OW B L AA K S'),('slaughterhouse','S L AO T ER HH AW S'),('scarecrow','S K EH R K R OW'),('scarecrows','S K EH R K R OW Z'),('snowmen','S N OW M EH N'),('snowman','S N OW M AE N'),('huss','HH AH S'),('pinhead','P IH N HH EH D'),('milo','M AY L OW')): d.add_word(w,p,True) if d.lookup_word(w) is None else None
miss=[w for w in words if d.lookup_word(norm(w)) is None]; print('missing',miss)
d.set_align_text(' '.join(norm(w) for w in words)); d.start_utt(); d.process_raw(x.tobytes(),full_utt=True); d.end_utt()
seg=[(re.sub(r'\(\d+\)','',s.word),s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if not s.word.startswith('<') and not s.word.startswith('[')and not s.word.startswith('+')]
print(len(words),len(seg)); assert [s[0] for s in seg]==[norm(w) for w in words]
json.dump([dict(text=w,start=round(a,3),end=round(b,3)) for w,(_,a,b) in zip(words,seg)],open(K+'raw_words.json','w'))
