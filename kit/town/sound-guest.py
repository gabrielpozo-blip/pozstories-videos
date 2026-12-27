"""python3 sound-guest.py WORK   Voice, effects and the user's track for town-guest. The music stops at the bridge, for the List and before the twist."""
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
def slap(t,f=210,v=1): add(t,noise(.07,.5*v,38,3)); add(t,sweep(f*1.5,f*.7,.09,.34*v)); add(t+.05,noise(.16,.13*v,16,2))
def drip(t): add(t,sweep(700+rg.random()*300,1500,.05,.09))
def splash(t,v=.3): add(t,noise(.3,v,13,3))
def stamp(t): add(t,kick(1.3)); add(t,noise(.06,.45,45,5)); [add(t+.03+o,fade(.13*np.sign(np.sin(2*np.pi*f*q(.13))),.01,.03)) for o,f in ((0,170),(.13,120))]
def flip(t,v=.25): add(t,noise(.14,v,12,1)*np.linspace(.2,1,int(.14*SR))[:len(q(.14))])
def clack(t,v=.2): add(t,noise(.02,v,150,2)); add(t,sweep(900+rg.random()*500,500,.03,v*.6))
chord=lambda t,n,v=.12: [ding(t+.07*j,f,v) for j,f in enumerate(n)]
b=lambda s: st(s)-.05
# the hook: the List stomps, slippers fly, guests run past the camera
sting(.02,.13); [(add(.02+.39*j,kick(1.7)),add(.02+.39*j,noise(.14,.3,18,14))) for j in range(4)]; crowdoh(.08); crowdoh(.55); crowdoh(1.0); [slap(.1+.13*j,240,.35) for j in range(9)]; [whoosh(.95+.16*j,.35,.2) for j in range(5)]
[pops(b(1)+.1*j,360+60*j) for j in range(4)]; crowdoh(st(1,3)); [(clack(b(2)+.03*j,.16),add(b(2)+.03*j,kick(.35))) for j in range(18)]; boing(b(2)+.62,.3); [laugh(b(2)+.7,3)]
chord(b(3)+.15,[1046,1568]); pops(st(4),620); [boing(st(4)+.35*j,.12,200) for j in range(3)]; laugh(st(4)+.1,5); [add(b(5)+.63*j,fade(noise(.45,.3,0,30)*(1+.8*np.sin(2*np.pi*24*q(.45))),.15,.15)) for j in range(2)]; [add(b(5)+.4+.63*j,sweep(500,900,.2,.05)) for j in range(2)]
[pops(b(6)+.15+.18*j,440+90*j) for j in range(4)]; add(b(7),noise(.8,.10,1.5,1)); add(b(7),sweep(1500,1150,.7,.10)); whoosh(b(7),.6,.25); cheer(b(7)+.1,.8,.12)
chord(st(8,3),[784,1046,1318]); [step(b(9)+.35*j,.35) for j in range(4)]; [pops(b(s),f) for s,f in ((10,600),(11,660),(12,520),(13,440))]; [bonk(b(13)+.1+.09*j) for j in range(5)]
t=st(14,4)-.15; add(st(14,2),sweep(420,240,.7,.09)); [(pops(t+.06*j,700-70*j),add(t+.06*j,noise(.2,.15,14,5))) for j in range(5)]
[boing(b(15)+.36*j,.15,300) for j in range(2)]; ding(st(15,6),1500,.05); [tick(st(15,8)+.1*j,.14) for j in range(2)]
wind(b(16),st(18)-b(16),.09); slap(st(16),230,1.2); slap(st(17),180,1.2); [drip(st(16)+.2+.3*j) for j in range(4)]; hopq(18); [splash(st(18,j)+.14,.22) for j in range(3)]
[tick(b(19)+o,.2) for o in (.05,.45)]; boing(b(19)+.02,.12,420); [drip(b(20)+.12*j) for j in range(9)]; add(b(20),kick(.9)); chord(b(21)+.05,[659,784,1046],.09); splash(b(21),.12); [boing(b(21)+.36*j,.12,320) for j in range(3)]
pops(st(22),500); whoosh(b(23),.3,.14); add(st(24),sweep(420,210,.5,.16)); drone(b(25),b(28),.17); [add(b(25)+.35+.3*j,kick(1.2+.15*j)) for j in range(4)]; add(b(25)+.35,sweep(60,190,.95,.18)); sting(b(26)+.02,.24)
kickhit(b(27)+.22); add(b(27)+.25,sweep(600,2400,.4,.12)); [tick(b(28)+.1*j,.28) for j in range(7)]; crowdoh(b(28))
[chord(b(s)+.05,[880],.06) for s in (29,31,33,35)]; [stamp(st(s)) for s in (30,32,34,36)]; stamp(st(37)-.04); [boing(st(s)+.14,.16,240) for s in (36,37)]; moo(st(33),.14); laugh(st(30)+.05,3)
[stamp(b(38)+.2+.2*j) for j in range(4)]; add(st(38,5),sweep(400,200,.5,.12))
drone(b(39),b(43),.17); [(add(b(39)+.17*j,kick(1.5)),add(b(39)+.17*j,noise(.15,.3,14,30))) for j in range(7)]; add(b(40),sweep(170,60,.95,.25)); add(b(40)+.75,kick(1.7)); heartb(b(41),st(42)-.06,.5,1.0); sting(st(42)-.03,.26); heartb(st(42)+.35,b(43)-.1,.38,.7)
whoosh(st(43,2),.55,.35); add(st(43,2),sweep(300,1100,.5,.13)); add(st(43,2)+.62,kick(1.5)); [clack(st(43,2)+.62+.03*j,.3) for j in range(6)]; hopq(44,340); [clack(st(44)+.045*j,.28) for j in range(17)]
flip(b(45)+.15); flip(b(46)); [flip(st(47)-.06+.09*j,.2) for j in range(9)]; [tick(st(45,3)+.12*j,.1) for j in range(6)]
chord(b(48)+.02,[523,659,784,1046,1318],.14); add(b(48),kick(1.4)); pops(b(48),600); cheer(b(49),1.2,.2); chord(st(49,2),[784,988,1175,1568],.1); pops(st(49,2),640)
ding(st(50,5),1568,.12); ding(st(50,5)+.08,2093,.09); slap(st(50,7),230,.7); slap(st(50,7)+.15,230,.7); add(st(50,7)+.5,sweep(420,230,.45,.13)); laugh(st(50,8),6)
wind(b(51),st(54)-b(51),.13); [slap(st(52,j),[230,180][j%2],.7+.12*j) for j in range(6)]; [[tick(st(52,j)+.02*i,.1) for i in range(1+j)] for j in range(6)]; heartb(st(53),st(54)-.2,.5,.8); [tick(st(53)+rg.random()*1.2,.1) for _ in range(9)]
chord(st(54)-.12,[523,659,784,1046],.13); add(st(54)-.12,kick(1.2)); cheer(b(55),1.5,.18); [slap(b(55)+.13*j,200+rg.random()*60,.35) for j in range(10)]; [pops(st(56,3)+.07*j,420+50*j) for j in range(6)]
hopq(57,360); [clack(st(57)+.05*j,.22) for j in range(int((N/SR-st(57)-.4)/.05))]; [boing(en(56)+1.1+.29*j,.1,320) for j in range(8)]; [flip(st(57)+.33*j,.12) for j in range(10)]; cheer(st(57)+.9,2.3,.14)
fx=fx[:N]; k=int(.12*SR); env=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1); stereo=lambda x: np.stack([x,x],1); X=np.arange(N)/SR; g=np.ones(N)
import os
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',os.path.dirname(os.path.abspath(__file__))+'/music-user.m4a','-ac','2','-ar',str(SR),K+'mu.wav'],check=True); x,_=sf.read(K+'mu.wav'); p=np.arange(N)*1.224; mu=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in (0,1)],1); rms=lambda y: np.sqrt((y**2).mean()); mu*=rms(a)/rms(mu)*10**(-9/20)
gate=lambda a,b,v: g.__setitem__((X>=a)&(X<b),v)
gate(0,st(1)-.05,.55); gate(st(14)-.05,st(15)-.05,.5); gate(st(16)-.12,st(18)-.06,0); gate(st(19)-.05,st(21)-.05,.3); gate(st(25)-.05,st(28)-.05,0); gate(st(39)-.05,st(43)-.05,0); gate(st(45)-.05,st(48)-.05,.4); gate(st(51)-.05,st(54)-.1,0)
r=int(.05*SR); g=np.convolve(g,np.ones(r)/r,'same')[:N]; mu*=(g*(1-.38*env))[:,None]
fo=np.ones(N); fo[-int(.4*SR):]=np.linspace(1,0,int(.4*SR)); m=stereo(a*.95+fx*.5*(1-.35*env))+mu; m=np.tanh(m*1.1)*fo[:,None]; m/=np.abs(m).max()/.96; sf.write(K+'m0.wav',m,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+'m0.wav','-af','volume=2dB,alimiter=limit=0.89:level=0','-ar','44100',K+'mix.wav'],check=True); print('ok',N/SR)
