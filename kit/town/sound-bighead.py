"""python3 sound-bighead.py WORK   Voice and effects of town-bighead (no music: the user adds the famous song in the app). Copy it for a new video and change EV. Also writes lips.json."""
import sys, json, numpy as np, soundfile as sf
K=sys.argv[1]+'/'; a,SR=sf.read(K+'voice.wav'); N=len(a); W=json.load(open(K+'words.json')); rg=np.random.default_rng(3); fx=np.zeros(N+SR*4); S=[]; c=[]
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
st=lambda s,w=0: S[s][w]['start']; en=lambda s: S[s+1][0]['start'] if s+1<len(S) else N/SR
r=np.array([np.sqrt((a[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(N/SR*30))]); json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open(K+'lips.json','w'))
q=lambda d: np.arange(max(1,int(d*SR)))/SR
def add(t,w): i=max(0,int(t*SR)); w=w[:len(fx)-i]; fx[i:i+len(w)]+=w
def noise(d,v,dec=0,sm=1): t=q(d); return v*np.convolve(rg.normal(size=len(t)+sm),np.ones(sm)/sm,'same')[:len(t)]*sm**.5*np.exp(-t*dec)
def sweep(f0,f1,d,v): t=q(d); return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.sin(np.pi*np.clip(t/d,0,1))**.5
def kick(v): t=q(.24); return v*np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*14)
def fade(w,i=.3,o=.4): t=q(len(w)/SR); return w*np.minimum(1,t/i)*np.minimum(1,(t[-1]+1e-3-t)/o)
def inflate(t,v=1): w=sweep(170,950,.42,.32*v); add(t,w*(1+.4*np.sin(2*np.pi*22*q(.42)[:len(w)]))); add(t+.4,sweep(700,240,.16,.3*v)); add(t,kick(.8*v))
def bonk(t): add(t,kick(1)); add(t,noise(.08,.4,40,6)); add(t+.02,sweep(320,140,.25,.22))
def whoosh(t,d=.35,v=.16): w=noise(d,v,0,14); add(t,w*np.sin(np.pi*q(d)/d)**2)
def ding(t,f,v=.12): x=q(.9); add(t,v*np.exp(-x*5)*(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2.76*f*x)))
def wind(t,d,v=.2): e=q(d); add(t,fade(noise(d,1,0,60)*(.55+.35*np.sin(2*np.pi*.6*e)+.2*np.sin(2*np.pi*1.7*e))*v,.5,.5))
def cheer(t,d,v=.12): e=q(d); add(t,fade(noise(d,1,0,9)*v*.35*(1+.4*np.sin(2*np.pi*3.1*e)),.15,.5)); [add(t+rg.random()*d*.9,noise(.03,.2,120,2)) for _ in range(int(24*d))]; [add(t+.25*j,sweep(700+rg.random()*500,1350,.26,.05)) for j in range(int(d/.25))]
def laugh(t,n=5): [add(t+.11*j,sweep(620-30*j,430-20*j,.09,.13)) for j in range(n)]
def huss(s): [(add(S[s][j]['start'],kick(1.0)),add(S[s][j]['start'],noise(.1,.22,28,10))) for j in range(3)]
for t in (st(0,9),st(1,7)+.15,st(5,4)-.1,st(8,1),st(10,6),st(34,5),st(42,0),st(44,7),st(45,0)): inflate(t)
[bonk(st(2)+.25+.55*j) for j in range(3)]
[add(st(3,6)+.0+.45*j,sweep(95,60,.4,.16)) for j in range(2)]; whoosh(st(3,5)-.3); add(st(3,5),noise(.2,.25,18,8))
d=en(5)-st(4); e=q(d); add(st(4),fade(.07*np.sign(np.sin(2*np.pi*(62+8*np.sin(2*np.pi*.7*e))*e)),.2,.3)); [add(st(4)+.2+o,.11*np.sign(np.sin(2*np.pi*392*q(.12)))*np.exp(-q(.12)*6)) for o in (0,.17)]
add(st(6),fade(noise(en(6)-st(6),.05,0,2),.2,.3)); [add(st(6)+rg.random()*(en(6)-st(6)),sweep(900+rg.random()*900,500,.04,.05)) for _ in range(40)]
[ding(st(8,5)+.13*j,1250,.1) for j in range(4)]
[add(st(11)+.3*j,sweep(150,175,.22,.1)) for j in range(5)]
for s in (13,28,30,43): huss(s)
[add(st(13,j),sweep(260,700,.2,.2)) for j in range(3)]; [add(st(43,j),sweep(260,560,.2,.2)) for j in range(3)]
add(st(16,4),sweep(1100,300,.28,.25)); add(st(17,3)-.05,sweep(500,1500,.12,.22)); laugh(st(18)+.1,6); laugh(st(18,4),7); add(st(19),sweep(420,260,.7,.12))
wind(st(20,3)-.2,en(28)-st(20,3),.22); [add(st(21,4)+.09*j,sweep(300+60*j,900+110*j,.5,.1)) for j in range(7)]
for s in (22,23,24): whoosh(st(s)-.05,.45,.22); add(st(s),sweep(400,1200,.45,.14))
[add(st(25,1)+o,sweep(520,300,.09,.35)) for o in (0,.16)]; inflate(st(25,7)); add(st(25,8),sweep(400,1300,.6,.14))
whoosh(st(27,2)); [add(st(29)+.32*j,sweep(130,100,.12,.14)) for j in range(4)]; [add(st(29)+rg.random()*(en(30)-st(29)),sweep(4200,4300,.05,.03)) for _ in range(12)]
cheer(st(31),en(33)-st(31)); [ding(st(33,4)+.1*j,[784,988,1175,1568][j]) for j in range(4)]; laugh(st(34,6),4)
[add(st(36)+.36*j+o,kick(.6-.2*(o>0))) for j in range(int((en(36)-st(36))/.36)) for o in (0,.13)]; add(st(36),fade(.06*np.sin(2*np.pi*220*q(en(36)-st(36))),.6,.1))
ding(st(37),1046); cheer(st(39)-.1,1.1,.14); add(st(41),sweep(1400,2600,.2,.16)); d=st(42)-st(41,4); e=q(d); add(st(41,4),.3*np.sin(2*np.pi*44*e+4*np.sin(2*np.pi*19*e))*e/d)
whoosh(st(44)-.05,.5); add(st(45),fade(.2*np.sin(2*np.pi*48*q(.8)),.05,.3)); fx=fx[:N]
k=int(.12*SR); env=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1); m=a*.95+fx*.5*(1-.3*env); m=np.tanh(m*1.1); m/=np.abs(m).max()/.96; sf.write(K+'mix-nomusic.wav',m,SR); print('ok',N/SR)
