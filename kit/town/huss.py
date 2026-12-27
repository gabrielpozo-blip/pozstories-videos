"""python3 huss.py WORK   Run it after assemble.py and before the sound script. Puts the quick, breathy huss into the story.
Every sentence "Huss, huss, huss." in WORK/voice.wav is replaced by three quick ones: one every 0.2 seconds, then a short breath, like the clip the user sent (Dec 26, 2026).
The sound is our own: Adam's recordings in kit/voices/huss-take1-4.mp3, 1.4 times as fast. Each group uses different takes, so that no two sound the same. words.json, lips.json and voice.wav are rewritten; the video gets a little shorter.
python3 huss.py --demo OUT.wav   Only the groups, one after another."""
import sys,os,json,subprocess,tempfile,numpy as np,soundfile as sf
SR=44100; SP=1.4; STEP=(0,.215,.405); AFTER=.40; D=os.path.dirname(os.path.abspath(__file__))+'/../voices/huss-take'
GROUPS=[[(1,5.16),(1,5.62),(1,5.98)],[(4,5.81),(4,6.40),(4,6.75)],[(1,11.21),(1,11.65),(2,12.51)],[(3,5.64),(3,6.14),(3,6.53)],[(4,12.52),(4,12.94),(3,12.16)],[(2,5.56),(2,6.13),(2,6.46)]]
def load():
    o={}
    for i in range(1,5):
        t=tempfile.mktemp('.wav'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{D}{i}.mp3','-ac','1','-af',f'aresample=44100,asetrate={int(SR*SP)},aresample=44100',t],check=True); o[i]=sf.read(t)[0]; os.remove(t)
    return o
def group(T,n,last=.30):
    out=np.zeros(int((STEP[2]+last+.02)*SR))
    for j,(i,t) in enumerate(GROUPS[n%len(GROUPS)]):
        L=(STEP[j+1]-STEP[j]+.012) if j<2 else last; s=T[i][int((t-.005)/SP*SR):][:int(L*SR)].copy(); s/=np.abs(s).max(); a,b=int(.004*SR),int((.03 if j<2 else .12)*SR); s[:a]*=np.linspace(0,1,a); s[-b:]*=np.linspace(1,0,b)
        p=int(STEP[j]*SR); out[p:p+len(s)]+=s*(1,.94,1)[j]
    return out/np.abs(out).max()
if __name__=='__main__':
    T=load()
    if sys.argv[1]=='--demo': sf.write(sys.argv[2],np.concatenate([np.concatenate([group(T,n),np.zeros(int(AFTER*SR))]) for n in range(len(GROUPS))])*.9,SR); sys.exit()
    K=sys.argv[1]+'/'; v,_=sf.read(K+'voice.wav'); W=json.load(open(K+'words.json')); S=[];c=[]
    for w in W:
        c.append(w)
        if w['text'][-1] in '.!?': S.append(c); c=[]
    tail=len(v)/SR-W[-1]['end']; loud=lambda x: np.percentile(np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same')),95); lv=loud(v); out=[];new=[];pos=0;t=0.;n=0
    for i,s in enumerate(S):
        end=S[i+1][0]['start']-.05 if i+1<len(S) else len(v)/SR
        if len(s)==3 and all(w['text'].lower().startswith('huss') for w in s):
            out.append(v[int(pos*SR):int((s[0]['start']-.03)*SR)]); t+=len(out[-1])/SR; g=group(T,n); g*=lv/loud(g); n+=1
            new+=[dict(text=w['text'],start=round(t+STEP[j],3),end=round(t+STEP[j]+(.18 if j<2 else .3),3)) for j,w in enumerate(s)]; out+=[g,np.zeros(int((AFTER-.3)*SR))]; t+=len(g)/SR+int((AFTER-.3)*SR)/SR; pos=end
        else: new+=[dict(text=w['text'],start=round(t+w['start']-pos,3),end=round(t+w['end']-pos,3)) for w in s]
    out.append(v[int(pos*SR):]); o=np.concatenate(out); N=int((new[-1]['end']+tail)*SR); o=np.pad(o,(0,max(0,N-len(o))))[:N]; o*=.95/np.abs(o).max(); sf.write(K+'voice.wav',o,SR); json.dump(new,open(K+'words.json','w'))
    r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(N/SR*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open(K+'lips.json','w')); print('groups',n,'seconds',round(N/SR,2))
