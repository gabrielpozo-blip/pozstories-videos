"""python3 sound-doe.py WORK   Voice, effects and the user's track for town-doe. The music stops when the lights go out and comes back with the wave."""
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

def tick(t,v=.25): add(t,noise(.012,v,300,1)); add(t,sweep(2400,2000,.02,v*.5))
def zap(t,d=.25,v=.12): x=q(d); add(t,fade(v*np.sign(np.sin(2*np.pi*(70+60*rg.random())*x))*(rg.random(len(x))>.35),.01,.05))
def drone(a_,b_,v=.12): d=b_-a_; e=q(d); add(a_,fade(v*(np.sin(2*np.pi*49*e)+.7*np.sin(2*np.pi*51.7*e)+.35*np.sin(2*np.pi*73.4*e*(1+.002*np.sin(2*np.pi*.4*e))))+noise(d,.03,0,40)[:len(e)],.4,.35))
def sting(t,v=.22): e=q(1.3); add(t,kick(1.6)); add(t,v*np.exp(-e*2.6)*sum(np.sin(2*np.pi*f*e*(1+.004*np.sin(2*np.pi*6*e))) for f in (311,330,466,494))/2.2)
def heartb(a_,b_,s=.62,v=.8):
    t=a_
    while t<b_: add(t,kick(v)); add(t+.15,kick(v*.6)); t+=s
def buzz(t): [add(t+o,fade(.2*np.sign(np.sin(2*np.pi*150*q(.18))),.01,.03)) for o in (0,.26)]
def pops(t,f=700): add(t,sweep(f*.5,f*1.5,.09,.25))
hopq=lambda s,f=280: [(add(S[s][j]['start'],kick(.7)),boing(S[s][j]['start']-.01,.16,f+50*j)) for j in range(3)]
[tick(st(14)+.3+.12*j,.12) for j in range(4)]; add(st(14,7),fade(.09*np.sign(np.sin(2*np.pi*120*q(.8))),.05,.3)); [zap(st(14,7)+.12*j,.1,.12) for j in range(6)]; add(st(14,7)+.7,noise(.3,.3,10,8)); whoosh(st(15),.3); add(st(15)+.42,noise(.1,.3,40,4)); ding(st(15)+.44,1200,.12); [tick(st(15,6)+.07*j,.12) for j in range(8)]; whoosh(st(17),.5,.12); ding(st(17,5),1318,.14); add(st(17,5),kick(1.2)); [ding(st(17,5)+.1*j,[659,784,1046][j],.09) for j in range(3)]
sting(.02,.16); drone(0,st(4),.1); crowdoh(.15); crowdoh(.6); [zap(t) for t in (.9,st(1)+.3,st(2)+.05,st(3)+.05)]; sting(st(2),.18); sting(st(3),.2); pops(st(4,2),500); pops(st(4,6),620)
[pops(st(5)+.18+.06*j,420+45*j) for j in range(10)]; zap(st(6)+.4,.15,.07); ding(st(7,2),1500,.05); pops(st(8,5),700); [add(st(8,5)+.07*n,sweep(500,300,.18,.06)) for n in range(5)]
buzz(st(9)); [add(st(9,5)+.28*j,sweep(620,880,.13,.12)) for j in range(3)]; add(st(10)+.08,noise(.25,.16,12,10)); add(st(10)+.12,fade(.05*np.sin(2*np.pi*110*q(.9)),.05,.2)); [add(st(10,3)+.05*j,noise(.02,.12,140,2)) for j in range(9)]
add(st(11,2)+.1,sweep(900,120,.35,.25)); zap(st(11,2)+.1,.3,.16); [tick(st(12,2)+.1*j,.2) for j in range(8)]; [ding(st(13)+.1*j,[784,1175][j]) for j in range(2)]; whoosh(st(18)-.05,.3); [step(st(19)+.31*j,.5) for j in range(4)]; hopq(20)
[ding(st(21)+.45*j,196,.32) for j in range(2)]; [zap(st(22)+.2+.13*j,.08,.1) for j in range(3)]; add(st(22,3)+.02,sweep(700,40,.55,.35)); add(st(22,3)+.02,kick(1.8)); B0=st(22,3)
drone(B0,st(33),.17); heartb(st(23),st(24)-.1); sting(st(24)-.04,.3); sting(st(25)-.04,.34); zap(st(24)+.15,.3); zap(st(25)+.15,.3); add(st(29,1),sweep(600,200,.3,.16)); heartb(st(30),st(31),.7,.6); d=st(33)-st(31); e=q(d); add(st(31),fade(.13*np.sin(2*np.pi*(110*e+90*e*e/d/2)),.5,.03)); heartb(st(31),st(33)-.35,.42,.9)
[ding(st(33)+.07*j,[523,659,784,1046,1318][j],.13) for j in range(5)]; add(st(33),sweep(400,1500,.3,.12)); pops(st(35),500); ding(st(35,2),1046,.08); [boing(st(36)+.1+.87*j,.2,300) for j in range(3)]; pops(st(36,4),560); [ding(st(36,13)+.09*j,[988,1318][j]) for j in range(2)]
add(st(37),sweep(420,240,.8,.12)); crowdoh(st(37)+.1); [boing(st(38)+.37*j,.16,300) for j in range(4)]; add(st(38,8),kick(.7)); ding(st(38,8),1318,.1); hopq(39); [ding(st(39)+.1*j,[1046,1318,1568,2093][j],.08) for j in range(4)]
wind(st(40),en(40)-st(40),.12); buzz(st(41,3)-.1); [ding(st(42)+.1*j,[880,1174][j],.12) for j in range(2)]; [add(st(s,1),sweep(300,170,.22,.3)) for s in (43,44)]; [zap(st(s,1),.1,.08) for s in (43,44)]; E1=st(45)-.1; drone(E1,N/SR,.17); heartb(st(45),st(46)-.05,.5,.9); sting(st(46)-.03,.34); zap(st(46)+.2,.4,.13); hopq(47,360)
d=N/SR-st(47); e=q(d); add(st(47),fade(.2*np.sin(2*np.pi*(34*e+4*e*e/d))+noise(d,.05,0,60)[:len(e)],.5,.4)); sting(S[47][-1]['end']+.3,.36); [step(st(47)+.95+.2*j,.35*.8**j) for j in range(7)]
fx=fx[:N]; k=int(.12*SR); env=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1); stereo=lambda x: np.stack([x,x],1); X=np.arange(N)/SR; g=np.ones(N)
import os
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',os.path.dirname(os.path.abspath(__file__))+'/music-user.m4a','-ac','2','-ar',str(SR),K+'mu.wav'],check=True); x,_=sf.read(K+'mu.wav'); p=np.arange(N)*1.224; mu=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in (0,1)],1); rms=lambda y: np.sqrt((y**2).mean()); mu*=rms(a)/rms(mu)*10**(-9/20)
g[X<st(5)]=.45; g[(X>=B0-.02)&(X<st(33))]=0; g[(X>=st(37))&(X<st(38))]=.4; g[X>=E1]=0; r=int(.05*SR); g=np.convolve(g,np.ones(r)/r,'same')[:N]; mu*=(g*(1-.38*env))[:,None]
fo=np.ones(N); fo[-int(.4*SR):]=np.linspace(1,0,int(.4*SR)); m=stereo(a*.95+fx*.5*(1-.35*env))+mu; m=np.tanh(m*1.1)*fo[:,None]; m/=np.abs(m).max()/.96; sf.write(K+'m0.wav',m,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+'m0.wav','-af','volume=2dB,alimiter=limit=0.89:level=0','-ar','44100',K+'mix.wav'],check=True); print('ok',N/SR)
