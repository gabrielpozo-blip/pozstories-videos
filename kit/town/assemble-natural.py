"""python3 assemble-natural.py WORK   raw.mp3 + raw_words.json -> voice.wav, words.json, lips.json. Plays 1.65 times as fast and keeps the natural pauses.
WORK/extra.json: {"sentence number": seconds of silence after it}, "tail": seconds after the last word. Run huss.py afterwards."""
import sys,json,subprocess,numpy as np,soundfile as sf
K=sys.argv[1]+'/'; SP=1.65; SR=44100; X=json.load(open(K+'extra.json')); TAIL=X.get('tail',2.6)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+'raw.mp3','-ac','1','-af',f'aresample=44100,asetrate={int(SR*SP)},aresample=44100',K+'t.wav'],check=True); v,_=sf.read(K+'t.wav'); W=json.load(open(K+'raw_words.json')); S=[];c=[]
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
out=[];new=[];t=0.
for i,s in enumerate(S):
    a=0 if i==0 else (S[i-1][-1]['end']+s[0]['start'])/2; b=(s[-1]['end']+S[i+1][0]['start'])/2 if i+1<len(S) else len(v)/SR*SP
    g=v[int(a/SP*SR):int(b/SP*SR)].copy(); g[:260]*=np.linspace(0,1,260); g[-260:]*=np.linspace(1,0,260); new+=[dict(text=w['text'],start=round(t+(w['start']-a)/SP,3),end=round(t+(w['end']-a)/SP,3)) for w in s]; e=int(X.get(str(i),0)*SR); out+=[g,np.zeros(e)]; t+=(len(g)+e)/SR
T=new[-1]['end']+TAIL; o=np.concatenate(out+[np.zeros(SR*6)])[:int(T*SR)]; o*=.95/np.abs(o).max(); sf.write(K+'voice.wav',o,SR); json.dump(new,open(K+'words.json','w'))
r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(T*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open(K+'lips.json','w')); print('seconds',round(T,2))
for i,s in enumerate(S): print(i,' '.join(w['text'] for w in s))
