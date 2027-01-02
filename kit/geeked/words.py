"""python3 words.py WORK   Finds the start and end of every word: WORK/raw.mp3 + WORK/script.txt -> WORK/raw_words.json (for recordings that come without word times)."""
import sys, json, re, subprocess, numpy as np
from pocketsphinx import Decoder, Config
K=sys.argv[1]+'/'; x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',K+'raw.mp3','-ac','1','-ar','16000','-f','s16le','-'],stdout=subprocess.PIPE).stdout,np.int16)
words=open(K+'script.txt').read().split(); norm=lambda w: re.sub(r"[^a-z']",'',w.lower())
d=Decoder(Config(samprate=16000,beam=1e-80,wbeam=1e-60,pbeam=1e-80))
for w,p in (('poz','P AA Z'),('sup','S AH P'),("kevin's",'K EH V IH N Z'),('geeked','G IY K T'),('roblox','R OW B L AA K S'),('slaughterhouse','S L AO T ER HH AW S'),('scarecrow','S K EH R K R OW'),('scarecrows','S K EH R K R OW Z'),('snowmen','S N OW M EH N'),('snowman','S N OW M AE N'),('huss','HH AH S'),('pinhead','P IH N HH EH D'),('milo','M AY L OW'),('toaster','T OW S T ER'),('okay','OW K EY'),('thor','TH AO R'),('copilot','K OW P AY L AH T'),('nuggets','N AH G AH T S'),('tuba','T UW B AH'),('hamster','HH AE M S T ER'),('getaway','G EH T AH W EY'),('zookeeper','Z UW K IY P ER'),('fishbowl','F IH SH B OW L'),('disco','D IH S K OW'),('coupon','K UW P AA N'),('downtown','D AW N T AW N'),("thor's",'TH AO R Z'),('tvs','T IY V IY Z'),('fruitcake','F R UW T K EY K'),('jekyll','JH EH K AH L'),('hyde','HH AY D'),('kale','K EY L'),('baguettes','B AE G EH T S')): d.add_word(w,p,True) if d.lookup_word(w) is None else None
miss=[w for w in words if d.lookup_word(norm(w)) is None]; print('missing',miss)
d.set_align_text(' '.join(norm(w) for w in words)); d.start_utt(); d.process_raw(x.tobytes(),full_utt=True); d.end_utt()
seg=[(re.sub(r'\(\d+\)','',s.word),s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if not s.word.startswith('<') and not s.word.startswith('[')and not s.word.startswith('+')]

N=[norm(w) for w in words]; G=[x[0] for x in seg]
i=next((i for i,(a,b) in enumerate(zip(N,G)) if a!=b),len(G)); print('first difference',i,N[i-2:i+3],seg[i-2:i+3])
if len(N)>1 and len(G)==len(N)-1 and G==N[:i]+N[i+1:]:
    a=seg[i-1][2]; b=seg[i][1] if i<len(seg) else a+.5
    if b-a<.15: a=(seg[i-1][1]+seg[i-1][2])/2; seg[i-1]=(seg[i-1][0],seg[i-1][1],a)
    seg.insert(i,(N[i],a,b))
if len(words)==1: seg=[(N[0],.1,.85)]   # a single word is placed by hand
print(len(words),len(seg)); assert [s[0] for s in seg]==[norm(w) for w in words]
json.dump([dict(text=w,start=round(a,3),end=round(b,3)) for w,(_,a,b) in zip(words,seg)],open(K+'raw_words.json','w'))
