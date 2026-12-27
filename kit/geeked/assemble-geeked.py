import json,subprocess,numpy as np,soundfile as sf
SP=1.34;SR=44100
subprocess.run(f'ffmpeg -y -v error -i raw.mp3 -ac 1 -af rubberband=tempo={SP}:pitch=1.03:formant=preserved,aresample={SR} t.wav || ffmpeg -y -v error -i raw.mp3 -ac 1 -af atempo={SP},aresample={SR} t.wav',shell=True)
v,_=sf.read('t.wav'); W=json.load(open('raw_words.json')); S=[];c=[]
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c);c=[]
X=json.load(open('extra.json'));out=[];new=[];t=0
for i,s in enumerate(S):
    a=0 if i==0 else max(S[i-1][-1]['end'],s[0]['start']-.12); b=min(s[-1]['end']+.2,S[i+1][0]['start']-.02) if i+1<len(S) else len(v)/SR*SP
    if i+1<len(S): b=max(b,s[-1]['end'])
    g=v[int(a/SP*SR):int(b/SP*SR)].copy(); g[:200]*=np.linspace(0,1,200); g[-400:]*=np.linspace(1,0,400)
    new+=[dict(text=w['text'],start=round(t+(w['start']-a)/SP,3),end=round(t+(w['end']-a)/SP,3),s=i) for w in s]
    e=int(X.get(str(i),.10)*SR); out+=[g,np.zeros(e)]; t+=(len(g)+e)/SR
T=new[-1]['end']+X['tail']; o=np.concatenate(out+[np.zeros(SR*6)])[:int(T*SR)]; o*=.95/abs(o).max(); sf.write('voice.wav',o,SR); json.dump(new,open('words.json','w'))
r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(T*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open('lips.json','w'))
print('T',T)
for i in range(len(S)): q=[w for w in new if w['s']==i]; print(i,q[0]['start'],q[-1]['end'],' '.join(w['text'] for w in q))
