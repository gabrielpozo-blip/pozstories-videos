"""python3 assemble.py WORK [SPEED]   Builds the final narration from raw.mp3 + raw_words.json (Adam, plain text) and huss.mp3 (Adam, quick breathy panting).
The voice plays SPEED times as fast, pitch and all, like speeding up a tape; short breaths between sentences leave the animation its time. Writes voice.wav and words.json in finished-video time (TEMPO 1.0)."""
import sys, json, subprocess, numpy as np, soundfile as sf
K = sys.argv[1] + '/'; SP = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0; SR = 44100; PACE = 1.62; HS = 1.6; STEP = .23
def fast(f, k): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+f,'-ac','1','-af',f'aresample=44100,asetrate={int(44100*k)},aresample=44100',K+'t.wav'],check=True); a,_=sf.read(K+'t.wav'); return a/np.abs(a).max()
v = fast('raw.mp3', SP); W = json.load(open(K+'raw_words.json')); h = fast('huss.mp3', HS)
# single breaths of the huss recording
f = int(.02*SR); e = np.array([np.sqrt((h[i:i+f]**2).mean()) for i in range(0,len(h)-f,f)]); e = np.convolve(e,np.ones(2)/2,'same'); pk = [i for i in range(2,len(e)-2) if e[i]==e[i-2:i+3].max() and e[i]>.45*e.max()]
top = []
for i in pk:
    if not top or i-top[-1] > 4: top.append(i)
    elif e[i] > e[top[-1]]: top[-1] = i
print('breaths', len(top), [round(i*.02,2) for i in top]); cut = [h[max(0,i*f-int(.055*SR)):i*f+int(.15*SR)].copy() for i in top]
for c in cut: n=int(.012*SR); c[:n]*=np.linspace(0,1,n); m=int(.05*SR); c[-m:]*=np.linspace(1,0,m)
cut = cut[-6:]
sent, cur = [], []
for w in W:
    cur.append(w)
    if w['text'][-1] in '.!?': sent.append(cur); cur = []
out = np.zeros(SR*90); t = .03; new = []; hc = 0
def put(a, at): i=int(at*SR); out[i:i+len(a)] += a
for si, s in enumerate(sent):
    if 'uss' in s[0]['text'].lower():
        c = cut[hc % len(cut)]; put(c*.95, t); new.append(dict(text=s[0]['text'], start=round(t+.02,3), end=round(t+STEP-.01,3))); hc += 1; t += STEP
        if si+1 < len(sent) and 'uss' not in sent[si+1][0]['text'].lower(): t += .22
        continue
    a, b = s[0]['start'], s[-1]['end']; i, j = int(max(0,a-.03)/SP*SR), int((b+.1)/SP*SR); seg = v[i:j].copy(); n=int(.006*SR); seg[:n]*=np.linspace(0,1,n); seg[-n*3:]*=np.linspace(1,0,n*3); put(seg*.9, t)
    for w in s: new.append(dict(text=w['text'], start=round(t+(w['start']-max(0,a-.03))/SP,3), end=round(t+(w['end']-max(0,a-.03))/SP,3)))
    t += (b-a)/PACE + .07
new[-1]['end'] = round(new[-1]['end']+.55,3); n = int((new[-1]['end']+.1)*SR); sf.write(K+'voice.wav', out[:n]/np.abs(out).max()*.95, SR); json.dump(new, open(K+'words.json','w')); print('seconds', n/SR, 'words', len(new))
