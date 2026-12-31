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
def brrr(t,d,v=.12):
    e=q(d);f=95+22*np.sin(2*np.pi*1.3*e);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.tanh(2*np.sin(p)+np.sin(2*p))*(.55+.45*np.sign(np.sin(2*np.pi*24*e))),.05,.12))
def ring(t,v=.1):[add(t+.09*i,fade(v*np.sin(2*np.pi*(1320 if i%2 else 1050)*q(.085)),.004,.01)) for i in range(7)]
def beep(t,d,v=.07):[add(t+.55*i,fade(v*np.sin(2*np.pi*1000*q(.3)),.01,.02)) for i in range(int(d/.55))]
def coo(t,v=.12):
    e=q(.5);f=330+50*np.sin(2*np.pi*4*e);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.sin(p)*(.7+.3*np.sin(2*np.pi*24*e)),.06,.12))
def clang(t,v=.2):x=q(.6);add(t,v*np.exp(-x*7)*sum(np.sin(2*np.pi*f*x) for f in (310,523,790,1130))/2);add(t,kick(1))
def types(t,d):[add(t+rg.random()*d,noise(.02,.09,120,2)) for _ in range(int(9*d))]
def sad(t,v=.1):[ding(t+.22*j,f,v) for j,f in enumerate((392,370,349,330))]
def scr(t,d,v=.12):
    e=q(d);add(t,fade(noise(d,v,0,4)*(.5+.5*np.sin(2*np.pi*7*e)),.03,.06))
def flaps(t,d,v=.12):[add(t+.09*i,noise(.05,v,30,10)) for i in range(int(d/.09))]
def jet(t,d,v=.14):
    e=q(d);add(t,fade(noise(d,v,0,30)*(.8+.2*np.sin(2*np.pi*9*e))+.25*v*np.sin(2*np.pi*(70+12*np.sin(2*np.pi*3*e))*e),.1,.2))
def bang(t,v=1):add(t,kick(1.9*v));add(t,noise(.45,.35*v,9,10))
def munch(t,n,v=.2):[add(t+.19*i,noise(.07,v,35,4)) for i in range(n)]
def punch(t,v=1):add(t,kick(1.5*v));add(t,noise(.06,.4*v,45,5))
def fan(t,n,v=.1):[ding(t+.13*j,f,v) for j,f in enumerate(n)]
def sea_(t,d,v=.07):
    e=q(d);add(t,fade(noise(d,v,0,26)*(.6+.4*np.sin(2*np.pi*.6*e)),.3,.4))
def laser(t,d,v=.1):
    e=q(d);add(t,fade(v*np.tanh(2*np.sin(2*np.pi*(410+30*np.sin(2*np.pi*31*e))*e))+noise(d,v*.4,0,3),.02,.08))
def crowd_(t,d,v):cheer(t,d,v)
def honk(t,v=.16,f=300):quack(t,v,f)
def claps(t,d,v=.16):[add(t+rg.random()*d,noise(.03,v,110,2)) for _ in range(int(45*d))]
def horn(t,f,d,v=.12,b=0):
    e=q(d);g=f*(1+.012*np.sin(2*np.pi*5.5*e)*np.clip(e/.15,0,1))*(1-.12*np.exp(-e*28))*(1+b*e/d);p=2*np.pi*np.cumsum(g)/SR;br=.35+.65*np.exp(-e*4);add(t,fade(v*sum(np.sin(n*p)*(.8**n)*(br if n>3 else 1) for n in range(1,9))/1.9,.018,.05))
def riff(t,n,v=.12,u=.15):
    for s,l in n:
        if s is not None:horn(t,440*2**(s/12),u*l*.92,v)
        t+=u*l
def zipp(t,d,v=.14):
    m=int(d*70);[add(t+d*j/m,noise(.012,v*(.7+.6*j/m),160,2)) for j in range(m)];slidew(t,500,1500,d,v*.3)
def siren(t,d,v=.07):
    e=q(d);f=np.where(np.floor(e*3)%2>0,740,560);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.tanh(1.6*np.sin(p)),.1,.25))
def beat(t,v=1.):add(t,kick(1.1*v));add(t+.16,kick(.75*v))
def rollr(t,d,v=.07):
    e=q(d);add(t,fade(noise(d,v,0,22)*(.7+.3*np.sin(2*np.pi*13*e)),.1,.12))
def bubl(t,d,n):[slidew(t+rg.random()*d,350+400*rg.random(),700+500*rg.random(),.07,.05) for _ in range(n)]
run_=lambda t,d,r=.27,v=.6:[(step(t+r*i,v),slidew(t+r*i,190,300,.1,.03)) for i in range(int(d/r))]
def splash(t,v=1):add(t,kick(1.3*v));add(t,fade(noise(1.2,.28*v,2.5,9),.02,.3));bubl(t+.1,1,10)
D=lambda s:b(s+1)-b(s)
ALM=lambda t,d,v=.05:siren(t,d,v)
def cluck(t,v=.12,f=420):
    for o,d,g in((0,.07,1),(.13,.07,1),(.26,.07,1.05),(.4,.26,1.5)):
        e=q(d);p=2*np.pi*np.cumsum(f*g*(1+.18*np.sin(np.pi*e/d)))/SR;add(t+o,fade(v*np.tanh(2*np.sin(p)+.8*np.sin(2*p)+.4*np.sin(3*p)),.01,.04))
def crash(t,v=1):bang(t,1.2*v);[add(t+.05+rg.random()*.7,noise(.07,.22*v,40,6)) for _ in range(16)];clang(t+.1,.06*v)
def drums(t,d,v=.5,r=.36):
    for i in range(int(d/r)):
        step(t+r*i,v);add(t+r*i+r/2,noise(.05,.12*v,50,2));add(t+r*i+r*.75,noise(.04,.08*v,60,2))
oom=lambda t,n,v=.12:[horn(t+.36*i,(98,147)[i%2],.2,v) for i in range(n)]
rum=lambda t,d,v=.09:(rollr(t,d,v),wind(t,d,v*.35))
rum(.0,b(2),.1);run_(.05,b(1),.21,.5);whoosh(.02,.6,.3);slidew(.05,300,800,.7,.07);boom(.05)
run_(b(1),D(1),.17,.45);slidew(b(1)+.1,400,1200,.8,.07);[pops(b(1)+.3*j,300+60*j,.12) for j in range(4)]
slidew(b(2),1400,300,.32,.12);crash(b(2)+.32,1.2);ding(b(2)+.8,784,.08);rum(b(2)+.4,D(2)-.4,.09)
[(pops(b(3)+.39*j,260,.2),step(b(3)+.39*j+.3,.4)) for j in range(3)];rum(b(3),D(3),.05)
slidew(b(4)+.1,500,1300,1.0,.06);sad(b(4)+.35,.06);bubl(b(5)+.1,.4,3);splash(b(5)+.45,.45);pops(b(5)+.46,300,.25);bubl(b(5)+.6,.8,8)
bubl(b(6),D(6),9);fan(b(6)+.4,(784,988,1175,1568),.06)
step(b(7)+.3,.7);punch(b(7)+.3,.7);flaps(b(7)+.4,D(7)-.4,.08);flaps(b(8),D(8),.1);[pops(b(8)+.3+.2*j,700,.09) for j in range(3)];quack(en(8)+.05,.06,480)
rum(b(9),D(9),.08);flaps(b(9)+.75,.5,.12);whoosh(b(9)+.7,.35,.3);clang(b(9)+1.0,.2);punch(b(9)+1.0,1.);slidew(b(9)+1.05,900,250,.55,.07);slidew(b(9)+1.6,250,900,.5,.07);boom(b(9)+2.1)
scr(b(10)+.35,.4,.1);slidew(b(10)+.35,200,420,.45,.08);step(b(10)+.8,.6);brrr(b(11)+.1,.6,.05);[step(b(11)+.2+.2*j,.4) for j in range(3)]
boom(b(12)+.05);cricket(en(12)+.05,1);ding(b(14)+.05,988,.09);add(b(14)+.1,noise(.3,.08,4,3));boom(b(15));cricket(en(15)+.15,2);bubl(en(15)+.3,.6,3)
whoosh(b(16),.35,.25);punch(b(16)+.35,.5);add(b(16)+.05,noise(.3,.1,4,3));rum(b(16),D(16),.06)
pops(b(17)+.1,500);bubl(b(17)+.3,.8,3);add(b(18)+.05,noise(.25,.08,4,3));punch(b(18)+1.0,.8);sad(b(18)+1.1,.06)
rum(b(19),.55,.12);bang(b(19)+.55,1.2);clang(b(19)+.55,.14);slidew(b(19)+.6,900,200,.7,.09);slidew(b(20),300,700,.5,.08);bang(b(20)+.5,1.1);clang(b(20)+.5,.14);slidew(b(20)+.55,1000,250,.6,.09)
slidew(b(21),600,300,.7,.07);[step(b(21)+.78+.08*j,.5) for j in range(4)];[step(b(21)+1.05+.08*j,.4) for j in range(4)];fan(b(21)+1.1,(659,784,988,1319),.09);claps(b(22)+.3,.5,.06)
rum(b(23),D(23),.12);run_(b(23),D(23),.2,.4);slidew(b(23),300,900,1.2,.07);beep(b(24),D(24),.05);[pops(b(24)+.4+.5*j,900,.06) for j in range(4)]
bubl(b(25)+.5,.8,4);cricket(en(25)+.25,2);[clang(b(26)+.15+.27*j,.06) for j in range(4)];[pops(b(26)+.1+.21*j,350+60*j,.14) for j in range(5)]
pops(b(27)+.1,500);slidew(b(27)+.5,300,700,.35,.08);step(b(27)+.9,.6);clang(b(28)+.3,.1);step(b(28)+.3,.8);slidew(b(28)+.8,900,120,.35,.1)
fan(b(29),(523,659,784,1047,1319),.09);drums(b(29),b(31)-b(29),.55,.484);cheer(b(29)+.1,1.6,.05);[ding(b(29)+.242*j,(1047,1319,1568,1319)[j%4],.035) for j in range(14)]
blow(b(31),D(31),.12);wind(b(31),b(33)-b(31),.1);jet(b(31),b(33)-b(31),.08);whoosh(b(31),.5,.3);[add(b(32)+rg.random()*D(32),noise(.03,.12,90,3)) for _ in range(22)]
slidew(b(33),1300,250,.62,.1);wind(b(33),.62,.12);t1=b(33)+.62;crash(t1,1.4);boom(t1+.05);boom(t1+.63);ALM(t1+.4,.9,.04);[honk(t1+.3+.25*j,.05,280+40*j) for j in range(3)]
cheer(b(34),D(34),.09);[add(b(34)+.37*j,noise(.05,.2,60,2)) for j in range(4)];rum(b(34),b(36)-b(34),.08);cheer(b(35),D(35),.03)
rum(b(36),.75,.16);t2=b(36)+.62;splat(t2,.9);deflate(t2+.1,.6,.06);slidew(b(37),150,700,.4,.1);[slidew(b(37)+.45+.16*j,500,420,.12,.06) for j in range(4)];cricket(en(37)+.2,2)
crash(b(38)+.3,1.2);rum(b(38)+.4,D(38)-.4,.13);t3=b(39)+.18;crash(t3,1.1);[clang(t3+.05*j,.07) for j in range(5)];[step(t3+.1+.09*j,.5) for j in range(6)];fan(t3+.4,(523,659,784,1047),.09);cheer(t3+.3,.9,.06)
ding(b(40)+.02,1319,.1);cricket(en(40)+.05,1);[step(b(41)+.35*j,.4) for j in range(4)];fan(b(41)+.2,(784,988,1175),.05)
[slidew(b(42)+.16*j,900+200*(j%3),600,.12,.07) for j in range(9)];run_(b(42),D(42),.09,.35)
rum(b(43),D(43),.15);run_(b(43),D(43),.1,.4);[(honk(b(43)+.6+.33*j,.06,300+40*j),bang(b(43)+.75+.33*j,.5)) for j in range(4)];slidew(b(43),300,900,1.8,.06)
rum(b(44),D(44),.05);pops(b(44)+.55,900,.2);ding(b(44)+.6,1319,.09);quack(b(44)+.75,.08,560);flaps(b(45),D(45),.05);fan(b(45)+.2,(659,784,988,1319,1568),.05)
rum(b(46),b(48)-b(46),.12);run_(b(46),b(48)-b(46),.13,.5);[quack(b(46)+.5+.8*j,.08,520) for j in range(2)];[ding(b(47)+.2*j,784+60*j,.05) for j in range(6)]
whoosh(b(48),.45,.3);t4=b(48)+.45;punch(t4,1.3);boom(t4);[slidew(t4+.12*j,260,200,.1,.07) for j in range(4)];cricket(t4+.8,2)
quack(b(50)+.02,.0,500);[scr(b(51)+.21*j,.14,.09) for j in range(6)];quack(b(51)+.2,.07,260);quack(b(51)+.9,.07,250);run_(b(52),D(52),.24,.45);birds(b(52)+.2,3);oom(b(52),3,.05)
[scr(b(53)+.18*j,.12,.12) for j in range(8)];[step(b(53)+.18*j+.09,.3) for j in range(8)];boom(b(53)+1.5);[step(b(54)+.196*j*2+.2,.8) for j in range(4)];[pops(b(54)+.39*j+.2,260,.1) for j in range(4)]
boom(b(55)+.05);cricket(en(55)+.05,2);wind(b(56),D(56),.06);sad(b(56)+.3,.07);[pops(b(57)+.3+.3*j,500,.08) for j in range(4)];slidew(b(58)+.4,500,300,.3,.07);cricket(en(58)+.25,2);bubl(en(58)+.4,.5,3)
whoosh(b(60),.5,.3);slidew(b(60),300,1100,.6,.1);fan(b(60)+.7,(523,659,784,1047,1319),.09);cheer(b(60)+.7,1.0,.06);moo(b(61)+.45,.14);slidew(b(61)+.1,400,900,.7,.05);fan(b(61)+.9,(988,1175,1568),.05);cricket(b(62)+.2,2)
[(step(b(63)+.1+.25*j,.9),add(b(63)+.1+.25*j,noise(.03,.3,90,3))) for j in range(3)];boom(b(64)+.05);cricket(en(65)+.1,2);bubl(en(65)+.3,.5,3);scr(b(65)+1.5,.4,.08);step(b(65)+1.95,.6);bubl(b(65)+2.3,.8,5)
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
lead=int(np.argmax(env(m[:SR*5])>.05));n0=1365693;print('music',len(x)/SR,'lead',lead/100)
i0=lead*441;n=min(n0,len(x)-i0-int(.03*SR));cf=int(.03*SR);seg=x[i0:i0+n+cf].copy();r=np.linspace(0,1,cf)[:,None];mu=np.zeros((N+n+cf,2));p=0
while p<N:
    g=seg.copy();g[-cf:]*=1-r
    if p:g[:cf]*=r
    mu[p:p+len(g)]+=g[:len(mu)-p];p+=n
mu=mu[:N];rms=lambda y:np.sqrt((y**2).mean());mu*=rms(a[np.abs(a)>.01])/rms(mu)*10**(-10.5/20)
g=np.ones(N);X=np.arange(N)/SR
def gate(s,e,v=0):g[(X>=s)&(X<e)]=v
for s in (15,25,37,58):gate(en(s)+.03,b(s+1),0)
gate(b(48)+.75,b(49),0);gate(b(28)+.8,b(29),0);gate(b(29),b(31),1.45);gate(b(55),b(56),.35);gate(b(63),b(64),.4);gate(en(65)+.03,b(65)+1.5,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
