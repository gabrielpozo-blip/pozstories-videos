"""python3 sound-sorry.py WORK   Voice, effects and our own bouncy music for town-sorry. The music stops at the big moments. Writes mix.wav (music) and mix-nomusic.wav."""
import sys, json, subprocess, numpy as np, soundfile as sf
K=sys.argv[1]+'/'; a,SR=sf.read(K+'voice.wav'); N=len(a); W=json.load(open(K+'words.json')); rg=np.random.default_rng(3); fx=np.zeros(N+SR*4); S=[]; c=[]
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
st=lambda s,w=0: S[s][w]['start']; en=lambda s: S[s+1][0]['start'] if s+1<len(S) else N/SR
q=lambda d: np.arange(max(1,int(d*SR)))/SR
def add(t,w): i=max(0,int(t*SR)); w=w[:len(fx)-i]; fx[i:i+len(w)]+=w
def noise(d,v,dec=0,sm=1): t=q(d); return v*np.convolve(rg.normal(size=len(t)+sm),np.ones(sm)/sm,'same')[:len(t)]*sm**.5*np.exp(-t*dec)
def sweep(f0,f1,d,v): t=q(d); return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.sin(np.pi*np.clip(t/d,0,1))**.5
def kick(v): t=q(.24); return v*np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*14)
def fade(w,i=.3,o=.4): t=np.arange(len(w))/SR; return w*np.minimum(1,t/i)*np.minimum(1,(t[-1]+1e-3-t)/o)
def inflate(t,v=1): w=sweep(170,950,.42,.32*v); add(t,w*(1+.4*np.sin(2*np.pi*22*q(.42)[:len(w)]))); add(t+.4,sweep(700,240,.16,.3*v)); add(t,kick(.8*v))
def bonk(t): add(t,kick(1)); add(t,noise(.08,.4,40,6)); add(t+.02,sweep(320,140,.25,.22))
def whoosh(t,d=.35,v=.16): w=noise(d,v,0,14); add(t,w*np.sin(np.pi*q(d)/d)**2)
def ding(t,f,v=.12): x=q(.9); add(t,v*np.exp(-x*5)*(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2.76*f*x)))
def wind(t,d,v=.2): e=q(d); add(t,fade(noise(d,1,0,60)*(.55+.35*np.sin(2*np.pi*.6*e)+.2*np.sin(2*np.pi*1.7*e))*v,.5,.5))
def cheer(t,d,v=.12): e=q(d); add(t,fade(noise(d,1,0,9)*v*.35*(1+.4*np.sin(2*np.pi*3.1*e)),.15,.5)); [add(t+rg.random()*d*.9,noise(.03,.2,120,2)) for _ in range(int(24*d))]; [add(t+.25*j,sweep(700+rg.random()*500,1350,.26,.05)) for j in range(int(d/.25))]
def laugh(t,n=5): [add(t+.11*j,sweep(620-30*j,430-20*j,.09,.13)) for j in range(n)]
def huss(s): [(add(S[s][j]['start'],kick(1.0)),add(S[s][j]['start'],noise(.1,.22,28,10))) for j in range(3)]
def boing(t,v=.3,f=260): x=q(.32); add(t,v*np.sin(2*np.pi*(f*x+f*1.3*x*x/.32/2)+3*np.sin(2*np.pi*17*x)*np.exp(-x*9))*np.exp(-x*8))
def kickhit(t): whoosh(t-.12,.2,.3); bonk(t); add(t,noise(.12,.45,25,4)); add(t+.05,sweep(500,1700,.6,.13))
def step(t,v=.5): add(t,kick(v)); add(t,noise(.05,.12,60,8))
def moo(t,v=.16): x=q(.75); f=150+25*np.sin(np.pi*x/.75); p=2*np.pi*np.cumsum(f)/SR; add(t,fade(v*(np.sin(p)+.6*np.sin(2*p)+.4*np.sin(3*p)+.25*np.sin(4*p)),.12,.25))
def crowdoh(t): [add(t+.02*j,sweep(300+60*j,230+50*j,.35,.05)) for j in range(5)]
hop3=lambda s,f=240: [(add(S[s][j]['start'],kick(.8)),boing(S[s][j]['start']-.02,.26,f+40*j)) for j in range(3)]
[step(st(0)+.35*j,.3) for j in range(6)]; whoosh(st(0,10)-.1,.4); ding(st(0,10),988,.08)
bonk(.12+st(1)); ding(st(1,5),1318); add(st(2),fade(.035*np.sin(2*np.pi*330*q(1.2))*(1+np.sin(2*np.pi*6*q(1.2))),.3,.3)); ding(st(2,2),1760,.07)
moo(st(3,6)-.05); ding(st(4,7),523,.1); add(st(4,7),sweep(400,200,.4,.14)); [ding(st(4,9)+.09*j,[784,988,1318][j]) for j in range(3)]
bonk(st(5,2)); ding(st(5,8),880); [step(st(6)+.3*j,1.0) for j in range(5)]
bonk(st(7)+.18); whoosh(st(8,3)-.1,.25); boing(st(8,3),.2,420)
add(st(9,2),noise(.12,.35,22,6)); add(st(9,2),sweep(600,180,.3,.25)); ding(st(11)+.23,1568,.08); boing(st(11,7),.35); [ding(st(12,3)+.08*j,[1046,1318,1568][j],.09) for j in range(3)]
[boing(st(13)+.385*j,.14,330) for j in range(3)]; hop3(14); add(st(15)-.02,sweep(220,420,.35,.08)); hop3(16,300); [bonk(S[16][j]['start']) for j in range(3)]
[step(st(17)+.42*j,1.3) for j in range(3)]; crowdoh(st(17)+.2); kickhit(st(18,1)+.05); add(st(18,6),noise(.03,.2,90,3)); add(st(18,6)+.2,noise(.03,.2,90,3))
kickhit(st(19,1)+.08); ding(st(19,1)+.1,1900,.15); kickhit(st(20,1)+.06); moo(st(20,1)+.12,.2)
[add(st(21)+.25*j,kick(.8)) for j in range(3)]; kickhit(st(22,1)+.05); kickhit(st(22,1)+.05)
wind(st(23),en(23)-st(23),.2); hop3(23,360); add(st(24),sweep(500,160,.45,.12)); add(st(25),fade(.16*np.sin(2*np.pi*55*q(.8)),.4,.1))
[step(st(26)+.185*j,.45) for j in range(12)]; [boing(st(26)+.55+.62*j,.18,380) for j in range(4)]; [boing(st(s,1)+o,.3,f) for s,o,f in((27,.05,240),(28,.05,300),(29,.35,150))]; add(st(29,2)+.1,kick(1.3))
[add(st(30,2)+.143+.286*j,noise(.04,.3,70,4)) for j in range(4)]; [step(st(31)+.03+.0*j,1.2) for j in range(1)]; whoosh(st(31,3)-.05); whoosh(st(31,5)-.05); moo(st(31,6)); add(st(31,8),kick(1.6)); add(st(31,8),fade(.12*np.sign(np.sin(2*np.pi*58*q(.9))),.05,.5))
[add(st(32)+.11*j,noise(.02,.16,120,2)) for j in range(12)]; kick2=add(st(32,7)-.05,kick(1.2)); cheer(st(33,3)-.1,.9,.1); [step(st(34)+.17*j,.8) for j in range(8)]; laugh(st(34)+.4,6); laugh(st(34)+1.1,5)
add(st(36)-.1,sweep(1900,500,st(36,2)+.12-st(36)+.1,.12)); bonk(st(36,2)+.12); boing(st(36,2)+.14,.35,200); hop3(37); cheer(st(37)-.05,en(37)-st(37),.13)
bonk(st(38,7)+.1); add(st(38,7)+.12,sweep(400,1500,.7,.13)); bonk(st(39,1)+.05); ding(st(39,1)+.05,392,.25); ding(st(39,1)+.06,587,.18)
[ding(st(40)+.6*j,2093,.02) for j in range(2)]; d=N/SR-st(44); e=q(d); add(st(44),fade((.05+.17*e/d)*(np.sin(2*np.pi*(41*e+3*e*e/d))+.4*np.sin(2*np.pi*(62*e+4*e*e/d))),.4,.3)); [add(st(44)+.5*j,kick(.7+.12*j)) for j in range(int(d/.5))]; add(S[44][-1]['end']+.15,kick(1.6)); [ding(S[44][-1]['end']+.15+.08*j,[523,659,784,1046][j],.12) for j in range(4)]
# ---- music: our own tune, plucks, bass, claps ----
B=60/132; mu=np.zeros(N+SR*2); hz=lambda n: 440*2**((n-69)/12)
def put(t,w): i=int(t*SR); w=w[:len(mu)-i] if i<len(mu) else w[:0]; mu[i:i+len(w)]+=w
def pluck(n,v): x=q(.38); f=hz(n); return v*np.exp(-x*11)*(np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*9)+.2*np.sin(8*np.pi*f*x)*np.exp(-x*25))
def bass(n,v): x=q(.3); f=hz(n); return v*np.exp(-x*6)*(np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))
CH=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]; MEL=[[76,None,79,76,None,72,74,None],[76,None,74,72,None,69,72,None],[77,None,81,77,None,76,74,None],[74,76,None,79,None,83,79,None]]
for b in range(int(N/SR/B)+1):
    c=CH[(b//4)%4]; t=b*B; put(t,bass(c[0]-24,.34)); put(t+B/2,bass(c[0]-12 if b%2 else c[2]-24,.2)); put(t,.55*kick(1) if b%2==0 else noise(.09,.16,38,3)); put(t+B/2,noise(.03,.05,120,1))
    [put(t+B/2,pluck(n,.055)) for n in c]
    if (b//16)%2 or b<16:
        for h in (0,1):
            n=MEL[(b//4)%4][(b%4)*2+h]; n and put(t+h*B/2,pluck(n,.12))
g=np.ones(len(mu)); X=np.arange(len(mu))/SR
def mute(a,b): g[(X>=a-.02)&(X<b)]=0
mute(st(8,3)-.35,st(8,3)); mute(st(11)-.1,st(12)); mute(st(17)-.1,st(18)); mute(st(21)-.05,st(26)); mute(st(30),st(31,3)); mute(st(31,8)-.1,st(33)); mute(st(35),st(37)); mute(st(39,1),N/SR+2)
r=int(.03*SR); g=np.convolve(g,np.ones(r)/r,'same'); mu=(mu*g)[:N]
fx=fx[:N]; k=int(.12*SR); env=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1)
# WORK/music.wav: a track the user chose, from START to END seconds, sped up (pitch and all) so that it lasts exactly as long as the video
import os
T=N/SR; stereo=lambda x: np.stack([x,x],1)
if os.path.exists(K+'music.wav'):
    START,END=.9,77.7; x,_=sf.read(K+'music.wav'); x=x[int(START*SR):int(END*SR)]; p=np.linspace(0,len(x)-1,N); mu2=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in (0,1)],1); print('music speed',round((END-START)/T,3))
    rms=lambda y: np.sqrt((y**2).mean()); mu2*=rms(a)/rms(mu2)*10**(-9/20); g=np.ones(N); X=np.arange(N)/SR; mute(st(21)-.03,st(22,1)+.05); mute(st(42)-.1,st(44)); r=int(.04*SR); g=np.convolve(g,np.ones(r)/r,'same')[:N]; mu2*=(g*(1-.38*env))[:,None]
else: mu2=stereo(mu*.62*(1-.45*env))
fo=np.ones(N); fo[-int(.5*SR):]=np.linspace(1,0,int(.5*SR))
for nm,mv in (('mix.wav',1),('mix-nomusic.wav',0)):
    m=stereo(a*.95+fx*.4*(1-.35*env))+mu2*mv; m=np.tanh(m*1.1)*fo[:,None]; m/=np.abs(m).max()/.96; sf.write(K+nm,m,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+nm,'-af','volume=3.2dB,alimiter=limit=0.89:level=0','-ar','44100',K+'x.wav'],check=True); os.replace(K+'x.wav',K+nm)
print('ok',T)
