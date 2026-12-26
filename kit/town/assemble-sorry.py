"""python3 assemble-sorry.py WORK   raw.mp3 (the story, one recording) + huss.mp3 (the same Adam voice, eleven_v4, out of breath, every huss different).
Plays both 1.65 times as fast, keeps the natural pauses, adds a short silence at the big moments. Writes voice.wav, words.json, lips.json."""
import sys,json,subprocess,numpy as np,soundfile as sf
K=sys.argv[1]+'/'; SP=1.65; SR=44100; TAIL=2.6; EXTRA={11:.12,14:.08,16:.15,22:.2,23:.1,24:.1,31:.1,36:.1,37:.15,39:.12,41:.35,42:.12,43:.1}
# huss.mp3: start and end of each group with its breaths, and the start of every huss in it
HUSS={11:(1.58,2.58,[2.02]),14:(5.10,6.52,[5.16,5.62,5.98]),16:(8.12,9.72,[8.19,8.72,9.14]),23:(11.14,12.86,[11.21,11.65,12.08]),37:(15.16,16.92,[15.23,15.62,16.15])}
def load(n):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+n,'-ac','1','-af',f'aresample=44100,asetrate={int(44100*SP)},aresample=44100',K+'t.wav'],check=True); return sf.read(K+'t.wav')[0]
v=load('raw.mp3'); h=load('huss.mp3'); W=json.load(open(K+'raw_words.json')); S=[];c=[]
loud=lambda x:np.percentile(np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same')),90); h*=loud(v)/loud(h)*1.05
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
def cut(x,a,b): s=x[int(a/SP*SR):int(b/SP*SR)].copy(); n=260; s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n); return s
out=[];new=[];t=0.
def put(x): global t; out.append(x); t+=len(x)/SR
for i,s in enumerate(S):
    a=0 if i==0 else (S[i-1][-1]['end']+s[0]['start'])/2; b=(s[-1]['end']+S[i+1][0]['start'])/2 if i+1<len(S) else len(v)/SR*SP
    said=s[:-1] if i==11 else [] if i in HUSS else s
    if said:
        if i==11: b=(said[-1]['end']+s[-1]['start'])/2
        new+=[dict(text=w['text'],start=round(t+(w['start']-a)/SP,3),end=round(t+(w['end']-a)/SP,3)) for w in said]; put(cut(v,a,b))
    if i in HUSS:
        a,b,on=HUSS[i]; ws=s[-len(on):]; new+=[dict(text=w['text'],start=round(t+(o-a)/SP,3),end=round(t+((on+[b])[j+1]-a)/SP-.02,3)) for j,(w,o) in enumerate(zip(ws,on))]; put(cut(h,a,b))
    put(np.zeros(int(EXTRA.get(i,0)*SR)))
T=new[-1]['end']+TAIL; o=np.concatenate(out); o=np.concatenate([o,np.zeros(SR*5)])[:int(T*SR)]; o/=np.abs(o).max()/.95; sf.write(K+'voice.wav',o,SR); json.dump(new,open(K+'words.json','w'))
r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(T*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open(K+'lips.json','w')); print('seconds',round(T,2))
