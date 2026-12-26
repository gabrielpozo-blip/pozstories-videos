"""python3 assemble-sorry.py WORK   One recording, 1.65 times as fast, its own natural pauses, plus a short silence at the big moments. Writes voice.wav, words.json, lips.json."""
import sys,json,subprocess,numpy as np,soundfile as sf
K=sys.argv[1]+'/'; SP=1.65; SR=44100; TAIL=3.1; EXTRA={11:.15,22:.22,24:.12,31:.1,36:.1,39:.12,41:.35,42:.12,43:.1}
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+'raw.mp3','-ac','1','-af',f'aresample=44100,asetrate={int(44100*SP)},aresample=44100',K+'t.wav'],check=True); v,_=sf.read(K+'t.wav'); W=json.load(open(K+'raw_words.json')); S=[];c=[]
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
out=[];new=[];t=0.
for i,s in enumerate(S):
    a=0 if i==0 else (S[i-1][-1]['end']+s[0]['start'])/2; b=(s[-1]['end']+S[i+1][0]['start'])/2 if i+1<len(S) else len(v)/SR*SP
    seg=v[int(a/SP*SR):int(b/SP*SR)].copy(); n=200; seg[:n]*=np.linspace(0,1,n); seg[-n:]*=np.linspace(1,0,n)
    new+=[dict(text=w['text'],start=round(t+(w['start']-a)/SP,3),end=round(t+(w['end']-a)/SP,3)) for w in s]; e=EXTRA.get(i,0); out+=[seg,np.zeros(int(e*SR))]; t+=len(seg)/SR+int(e*SR)/SR
T=new[-1]['end']+TAIL; o=np.concatenate(out); o=np.concatenate([o,np.zeros(SR*5)])[:int(T*SR)]; o/=np.abs(o).max()/.95; sf.write(K+'voice.wav',o,SR); json.dump(new,open(K+'words.json','w'))
r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(T*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open(K+'lips.json','w')); print('seconds',round(T,2))
