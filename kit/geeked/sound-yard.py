import json,numpy as np,soundfile as sf,subprocess
a,SR=sf.read('voice.wav');N=len(a);W=json.load(open('words.json'));S={};[S.setdefault(w['s'],[]).append(w) for w in W]
rg=np.random.default_rng(3);fx=np.zeros(N+SR*4)
st=lambda s,w=0:S[s][w]['start'];en=lambda s:S[s][-1]['end'];b=lambda s:st(s)-.05
q=lambda d:np.arange(max(1,int(d*SR)))/SR
def add(t,w):
    i=max(0,int(t*SR));w=w[:len(fx)-i];fx[i:i+len(w)]+=w
def noise(d,v,dec=0,sm=1):
    t=q(d);return v*np.convolve(rg.normal(size=len(t)+sm),np.ones(sm)/sm,'same')[:len(t)]*sm**.5*np.exp(-t*dec)
def sweep(f0,f1,d,v):
    t=q(d);return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.sin(np.pi*np.clip(t/d,0,1))**.5
def kick(v):
    t=q(.24);return v*np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*14)
def fade(w,i=.05,o=.1):
    t=np.arange(len(w))/SR;return w*np.minimum(1,t/i)*np.minimum(1,(t[-1]+1e-3-t)/o)
def pops(t,f=600,v=.22):add(t,sweep(f*.5,f*1.5,.09,v))
def whoosh(t,d=.35,v=.18):add(t,noise(d,v,0,14)*np.sin(np.pi*q(d)/d)**2)
def ding(t,f,v=.12):x=q(.9);add(t,v*np.exp(-x*5)*(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2.76*f*x)))
def step(t,v=.4):add(t,kick(v));add(t,noise(.05,.1,60,8))
def moo(t,v=.2):
    x=q(.8);f=150+25*np.sin(np.pi*x/.8);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*(np.sin(p)+.6*np.sin(2*p)+.4*np.sin(3*p)+.25*np.sin(4*p)),.12,.25))
def cheer(t,d,v):
    e=q(d);add(t,fade(noise(d,1,0,9)*v*.35*(1+.4*np.sin(2*np.pi*3.1*e)),.15,.5));[add(t+rg.random()*d*.95,noise(.03,.24*v/.12,120,2)) for _ in range(int(40*d))]
def cricket(t,n):[add(t+.28*j+.035*i,fade(.05*np.sin(2*np.pi*4300*q(.022)),.004,.008)) for j in range(n) for i in range(3)]
def slidew(t,f0,f1,d,v): add(t,sweep(f0,f1,d,v))
def scream(t,d,v=.16):
    e=q(d);f=620+60*np.sin(2*np.pi*7*e)+140*np.sin(np.pi*e/d);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*(np.sin(p)+.5*np.sin(2*p)+.35*np.sin(3*p))*(1+.3*np.sin(2*np.pi*31*e)),.05,.12))
def quack(t,v=.2,f=330):
    e=q(.16);p=2*np.pi*np.cumsum(f*(1-.9*e))/SR;add(t,fade(v*np.tanh(2.5*np.sin(p)+1.5*np.sin(2*p)+np.sin(3*p)),.012,.06))
def wind(t,d,v=.2):
    e=q(d);add(t,fade(noise(d,1,0,50)*(.6+.4*np.sin(2*np.pi*.7*e))*v,.15,.25))
def flush(t,d=2.6,v=.4):
    e=q(d);add(t,fade(noise(d,1,0,16)*v*(.5+.5*np.sin(2*np.pi*(2+3*e)*e))+.12*np.sin(2*np.pi*(180-45*e)*e),.1,.5))
def splat(t,v=1):add(t,kick(1.5*v));add(t,noise(.1,.45*v,28,8));add(t+.04,sweep(300,120,.2,.2*v))
def knock(t):[(add(t+o,kick(1.1)),add(t+o,noise(.03,.4,90,3))) for o in(0,.2,.4)]
def boom(t):add(t,kick(2));add(t,noise(.6,.3,6,30))
chord=lambda t,n,v=.1:[ding(t+.07*j,f,v) for j,f in enumerate(n)]
def hiss(t,d,v=.12):
    e=q(d);add(t,fade(noise(d,v,0,2)*(.55+.45*np.sign(np.sin(2*np.pi*9*e))),.03,.08))
def heli(t,d,v=.16):
    e=q(d);add(t,fade(noise(d,v,0,40)*(np.abs(np.sin(np.pi*11*e))**3)*1.6+.4*v*np.sin(2*np.pi*70*e)*(np.abs(np.sin(np.pi*11*e))),.35,.3))
def deflate(t,d,v=.12):
    e=q(d);f=420-300*e/d+30*np.sin(2*np.pi*6*e);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(noise(d,v*.7,0,5)+.35*v*np.tanh(3*np.sin(p)),.1,.4))
def blow(t,d,v=.12):
    e=q(d);add(t,fade(noise(d,v*.8,0,9)*(.4+.6*e/d)+.3*v*np.sin(2*np.pi*(90+110*e/d)*e),.1,.2))
def birds(t,n,v=.035):[slidew(t+.31*i+.1*rg.random(),2400+500*(i%3),3300-300*(i%2),.09,v) for i in range(n)]
def sad(t,v=.1):[ding(t+.22*j,f,v) for j,f in enumerate((392,370,349,330))]
add(0,kick(1.4));birds(.3,9);whoosh(b(1)-.1,.45,.35);ding(b(1)+.35,196,.14);[step(b(2)+.17*j,.3) for j in range(6)];pops(b(3),500);slidew(st(4,3),500,1500,.3,.07);birds(en(4)+.05,2,.03)
slidew(b(5),200,700,1.0,.05);[step(b(5)+.28*j,.4) for j in range(4)];whoosh(b(6)-.05,.35,.3);chord(b(6)+.1,[523,659,784],.1);slidew(b(7),400,900,.4,.05);pops(st(8,2),700,.2);boom(b(9)+.02);ding(b(10)+.15,196,.13)
slidew(b(11),700,250,.7,.05);cricket(b(11)+.35,2);[ding(b(12)+.19*j,(1319,1047)[j%2],.05) for j in range(14)];cricket(en(15)+.05,2);whoosh(b(16)-.05,.6,.3);chord(b(16)+.2,[784,988,1175],.07)
hiss(st(17,2)-.05,1.1,.1);boom(b(18));hiss(b(18),en(18)-b(18)+.2,.13);hiss(b(19),en(19)-b(19)+.3,.13);splat(b(19)+.27,.6);pops(b(19)+.5,300)
[(add(t,kick(1.5)),add(t,noise(.07,.4,40,4))) for t in np.arange(b(20),b(22)-.1,.26)];hiss(b(20),b(22)-b(20),.07);splat(b(22)+.05);ding(b(22)+.2,1568,.15);ding(b(22)+.36,1568,.12)
e=q(1.3);add(b(23),fade(.16*np.sin(2*np.pi*55*e)+.08*np.sin(2*np.pi*82*e),.3,.4));[boom(b(i)) for i in (24,25)];chord(b(26),[523,659,784,1046,1318],.12);whoosh(b(27)-.05,.4,.25);[pops(b(28)+.18*j,500+60*(j%3),.08) for j in range(5)];cricket(en(29)+.05,3)
chord(st(30,5),[659,784,988],.09);chord(b(31),[523,659,784,1046],.12);add(st(32,7)-.02,noise(.04,.6,90,3));add(st(32,7),kick(1));slidew(st(32,7)+.05,400,60,.7,.1);deflate(b(33)+.2,b(35)-b(33)-.1,.13);sad(b(35)+.05,.09)
scream(b(36)+.1,b(37)-b(36)-.2,.15);scream(b(37)+.05,b(38)-b(37)-.1,.13);e=q(1.1);p=2*np.pi*np.cumsum(980+160*np.sin(2*np.pi*9*e))/SR;add(b(38)+.1,fade(.13*(np.sin(p)+.5*np.sin(2*p)),.05,.15));cricket(en(38)+.1,1);cricket(en(39)+.02,1)
[ding(b(40)+.45*j,f,.13) for j,f in enumerate((262,262,247))];pops(b(41)+.3,350,.2);splat(st(41,4),.35);cricket(en(41)+.1,1);chord(b(42),[392,330],.12);slidew(b(43),600,250,.5,.06)
e=q(1.1);add(b(44),fade(.12*np.sin(2*np.pi*58*e),.2,.2));boom(en(44)+.25);cricket(en(45)+.08,2);[add(b(46)+.24*j,noise(.09,.16,25,6)) for j in range(6)];slidew(b(47),300,900,.5,.07);cricket(en(49)+.08,2)
for i in (52,53,54): chord(b(i)+.25,[523+60*(i-52),659+60*(i-52),784+60*(i-52)],.09);cheer(b(i)+.3,.8,.13);whoosh(b(i),.3,.2)
e=q(1.2);add(b(55),fade(.05*(np.sin(2*np.pi*294*e)+np.sin(2*np.pi*440*e)),.2,.3));cheer(b(56),1.8,.17);[add(b(57)+o,kick(1.6)) for o in (0,.18)];chord(b(58),[392,523,659],.12);pops(b(59),350,.25);slidew(b(59)+.1,1200,400,.5,.09);[pops(b(60)+.2*j,900+100*(j%2),.08) for j in range(5)];[ding(b(61)+.09*j,1568+200*(j%3),.07) for j in range(11)]
heli(b(62)-.1,b(64)-b(62)+.2,.2);cheer(b(62)+.3,1.6,.13);[ding(b(63)+.13*j,(880,1175)[j%2],.06) for j in range(4)];[step(b(64)+.12*j,.45) for j in range(8)];ding(st(66,1),1047,.1);cricket(en(66)+.1,1);cricket(en(67)+.1,2)
slidew(b(68)+.1,400,1200,.3,.09);[pops(b(69)+.05+.3*j,500+150*j,.2) for j in range(3)];boom(b(70)+.52);boom(b(71)+.52);sad(b(72)+.05,.08);cheer(b(73),b(74)-b(73)-.15,.3);chord(b(73),[523,659,784,1046,1318],.14)
add(b(74)+.6,kick(2));add(b(74)+.6,noise(.08,.5,40,5));slidew(b(77),300,600,.9,.04);cricket(en(80)+.08,3);blow(b(81)+.35,1.9,.15);pops(b(81)+2.3,400,.2);e=q(.35);add(b(81)+2.45,fade(.07*np.sin(2*np.pi*(700+120*np.sin(2*np.pi*14*e))*e),.03,.08));boom(b(81)+3.05);slidew(b(81)+3.05,900,300,.5,.07)
fx=fx[:N]
# LOUDNESS GUARD: no effect may come near the voice. Loudness is measured like an ear hears it (high tones count more), then every loud moment is turned down.
from numpy.fft import rfft,irfft
_f=np.fft.rfftfreq(N,1/SR);_A=(12194**2*_f**4)/((_f**2+20.6**2)*np.sqrt((_f**2+107.7**2)*(_f**2+737.9**2))*(_f**2+12194**2)+1e-9)*1.26
aw=lambda y:irfft(rfft(y)*_A,N)
def lvl(y,ms=60):
    k=int(ms*SR/1000);return np.sqrt(np.maximum(np.convolve(y**2,np.ones(k)/k,'same'),1e-12))
_v=aw(a*.95);_vl=lvl(_v);VL=np.sqrt((_v[_vl>.25*np.percentile(_vl,95)]**2).mean())
_l=lvl(aw(fx*.55));CAP=VL*10**(-11/20)
def report(tag,l):
    d=20*np.log10(l/VL);out=[]
    for i in sorted(S): 
        x0=int(b(i)*SR);x1=int((b(i+1) if i+1 in S else N/SR)*SR);out.append((round(float(d[max(0,x0):x1].max()),1),i,' '.join(w['text'] for w in S[i])))
    print(tag,'loudest effects against the voice (dB):');[print('  ',*o) for o in sorted(out,reverse=True)[:12]]
report('before',_l)
_g=np.minimum(1,(CAP/_l)**.88);_k=int(.03*SR);_g=np.convolve(np.minimum.reduce([np.roll(_g,q) for q in (-_k,-_k//2,0,_k//2,_k)]),np.ones(_k)/_k,'same');fx=fx*_g
_pk=.95*np.percentile(np.abs(a),99.5)*.5/.55;fx=_pk*np.tanh(fx/_pk)
report('after',lvl(aw(fx*.55)))
# the first 30 seconds of the user's song on repeat; loop length moved to the best matching beat near 30 s
x,_=sf.read('music.wav');m=x.mean(1);env=lambda z:np.sqrt(np.convolve(z**2,np.ones(882)/882,'same'))[::441]
E_=env(m[:SR*36]);lead=np.argmax(E_>.05);ref=np.diff(E_[lead:lead+400]);best=max(range(2700,3200),key=lambda k:np.corrcoef(ref,np.diff(E_[lead+k:lead+k+400]))[0,1] if lead+k+401<len(E_) else -1);print('loop',best/100,'lead',lead/100)
i0=lead*441;n=best*441;cf=int(.03*SR);seg=x[i0:i0+n+cf].copy();r=np.linspace(0,1,cf)[:,None];mu=np.zeros((N+n+cf,2));p=0
while p<N:
    g=seg.copy();g[-cf:]*=1-r
    if p:g[:cf]*=r
    mu[p:p+len(g)]+=g[:len(mu)-p];p+=n
mu=mu[:N];rms=lambda y:np.sqrt((y**2).mean());mu*=rms(a[np.abs(a)>.01])/rms(mu)*10**(-8.5/20)
g=np.ones(N);X=np.arange(N)/SR
def gate(s,e,v=0):g[(X>=s)&(X<e)]=v
for s in (4,15,29,35,45,49,67,80):gate(en(s)+.03,b(s+1))
gate(b(32)+1.72,b(36),.12);gate(b(39),b(40));gate(b(40),b(41),.25);gate(b(44),b(45),.15);gate(b(74)+.6,b(78),.12);gate(b(78),b(81),.35);gate(b(66)+.9,b(67),0);gate(b(23),b(24),.4);gate(b(81),b(81)+3.05,.25)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
