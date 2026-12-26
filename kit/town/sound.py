"""python3 sound.py voice.mp3 words.json out.wav lips.json TEMPO [ref_words.json]   out.wav has our beat, out-nomusic.wav only voice and effects. TEMPO raises the pitch with the speed (tape style), like the trend. ref_words = the word times the shots were written for.
Our own dreamy beat and effects, mixed with the voice; also writes the mouth curve."""
import sys, json, subprocess, numpy as np, soundfile as sf
v, wj, out, lj, TEMPO = sys.argv[1:5] + [float(sys.argv[5])]; REF = sys.argv[6] if len(sys.argv) > 6 else None; SR = 44100
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-af',f'aresample=44100,asetrate={int(44100*TEMPO)},aresample=44100','-ar',str(SR),'-ac','1','/tmp/v.wav'],check=True)
a,_ = sf.read('/tmp/v.wav'); a = a/np.abs(a).max()*.9; W = json.load(open(wj)); n = int((W[-1]['end']+.1)/TEMPO*SR); N = n+4*SR; mus = np.zeros((N,2)); fx = np.zeros(N); rg = np.random.default_rng(3)
r = np.array([np.sqrt((a[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) if (i+1)*SR/30 < len(a) else 0 for i in range(int(n/SR*30)+2)]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)], open(lj,'w'))
R = json.load(open(REF)) if REF else W; kn = sorted({(o[k], w[k]) for o, w in zip(R, W) for k in ('start','end')}); XO=[0]+[k[0] for k in kn]; XN=[0]+[k[1] for k in kn]
T = lambda x: float(np.interp(x, XO, XN))/TEMPO
q = lambda d: np.arange(int(d*SR))/SR
hz = lambda m: 440*2**((m-69)/12)
def add(b, at, w, p=0):
    i = int(at*SR); w = w[:max(0,len(b)-i)]
    if b.ndim == 2: b[i:i+len(w),0] += w*(1-max(0,p)); b[i:i+len(w),1] += w*(1+min(0,p))
    else: b[i:i+len(w)] += w
def gtr(m,d,v): t=q(d); f=hz(m); vib=1+.003*np.sin(2*np.pi*4.6*t); return v*np.exp(-t*2.6)*np.minimum(1,t*200)*sum(k*np.sin(2*np.pi*f*j*t*vib+.4*np.sin(2*np.pi*.8*t)) for j,k in ((1,1),(2,.42),(3,.16),(4,.06)))
def bass(m,d,v): t=q(d); f=hz(m); return v*np.exp(-t*2.2)*np.minimum(1,t*120)*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))
def kick(v): t=q(.24); return v*np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*14)
def noise(d,v,dec,sm=1): t=q(d); return v*np.convolve(rg.normal(size=len(t)),np.ones(sm)/sm,'same')*sm**.5*np.exp(-t*dec)
def sweep(f0,f1,d,v): t=q(d); return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.sin(np.pi*np.clip(t/d,0,1))**.5
# original loop: Fmaj7 Em7 Dm7 Cmaj7, own lead line
b=60/104; ch=[(53,57,60,64),(52,55,59,62),(50,53,57,60),(48,52,55,59)]; lead=[76,None,72,None,69,72,None,74, 71,None,None,67,None,71,74,None, 72,None,69,None,65,None,69,72, None,67,None,64,67,None,None,None]
quiet=[(T(17.42),T(19.64))]; stop=[(T(34.7),T(36.02))]
for k in range(int(n/SR/(b/2))+1):
    at=k*b/2; c=ch[(k//8)%4]
    if any(x<=at<y for x,y in stop): continue
    ql=any(x<=at<y for x,y in quiet)
    if k%2==1: [add(mus,at+.012*j,gtr(m+12,.8,.055),.35) for j,m in enumerate(c)]
    if k%8 in (0,3,6): add(mus,at,bass(c[0]-12,.75,.2))
    if lead[k%32] and k>=16 and not ql: add(mus,at,gtr(lead[k%32],1.1,.085),-.35)
    if not ql:
        if k%8 in (0,5): add(mus,at,kick(.42))
        if k%4==2: add(mus,at,noise(.16,.085,22)); add(mus,at,bass(50,.08,.08))
        add(mus,at,noise(.03,.03,110),.4)
t=np.arange(N)/SR
for i in range(1,4): mus[int(.29*i*SR):] += mus[:-int(.29*i*SR)]*.16*.6**i          # soft echo
inflate=lambda: np.concatenate([sweep(180,900,.45,.3)*(1+.4*np.sin(2*np.pi*22*q(.45)))])
for x in (2.52,5.72,11.27,34.78): add(fx,T(x),inflate()); add(fx,T(x)+.42,sweep(700,240,.16,.3)); add(fx,T(x),kick(.7))
for j in range(4): add(fx,T(6.45+(.42+j)/1.45),kick(1)); add(fx,T(6.45+(.42+j)/1.45),noise(.08,.4,40,6)); add(fx,T(6.45+(.42+j)/1.45)+.02,sweep(320,140,.25,.22))
d=T(12.75)-T(8.85); e=q(d); add(fx,T(8.85),.07*np.sign(np.sin(2*np.pi*(62+8*np.sin(2*np.pi*.7*e))*e))*np.minimum(1,e*4)*np.minimum(1,(d-e)*6)); [add(fx,T(9)+o,.13*np.sign(np.sin(2*np.pi*392*q(.13)))*np.exp(-q(.13)*6)) for o in (0,.19)]
add(fx,T(15.85),sweep(1100,300,.28,.25))
d=T(27.6)-T(17.6); e=q(d); w=np.convolve(rg.normal(size=len(e)),np.ones(60)/60,'same')*7.7; add(fx,T(17.9),w*(.10+.07*np.sin(2*np.pi*.6*e)+.04*np.sin(2*np.pi*1.7*e))*np.minimum(1,e*1.5)*np.minimum(1,(d-e)*2))
for j in range(7): add(fx,T(19.7)+.11*j,sweep(300+60*j,900+110*j,.5,.1))
for j in range(3): at=T(R[[i for i,w in enumerate(R) if 'uss' in w['text']][j]]['start']); add(fx,at,kick(1.1)); add(fx,at,noise(.12,.3,25,10)); add(fx,at,sweep(900,260,.3,.16))
d=T(31.5)-T(27.6); e=q(d); cr=np.convolve(rg.normal(size=len(e)),np.ones(9)/9,'same')*3; add(fx,T(27.6),cr*.12*np.minimum(1,e*5)*np.minimum(1,(d-e)*1.4)*(1+.4*np.sin(2*np.pi*3.1*e))); [add(fx,T(27.65)+rg.random()*3.2,noise(.03,.2,120,2)) for _ in range(90)]; [add(fx,T(27.7)+.35*j,sweep(700+rg.random()*500,1300,.28,.05)) for j in range(9)]
add(fx,T(32.72),sweep(1400,2600,.2,.16)); e=q(T(34.76)-T(34)); add(fx,T(34),.35*np.sin(2*np.pi*44*e+4*np.sin(2*np.pi*19*e))*e/e[-1])
HU=[w['start'] for w in R if 'uss' in w['text']]
for j in range(3): add(fx,T(HU[3+j]),sweep(260,560,.2,.2)); add(fx,T(HU[3+j]),kick(.6))
env=np.zeros(N); aa=np.abs(a); k=int(.12*SR); s=np.convolve(aa,np.ones(k)/k,'same')[:N]; env[:len(s)]=np.clip(s/.12,0,1); duck=1-.45*env
for M, name in ((mus, out), (mus*0, out.replace('.wav','-nomusic.wav'))):
    m=M*duck[:,None]*1.0+(fx*.5*(1-.25*env))[:,None]; m[:min(len(a),N)]+=a[:N,None]*.95; m=m[:n]; m=np.tanh(m*1.1); m/=np.abs(m).max()/.96; sf.write(name,m,SR)
print('seconds',n/SR)
