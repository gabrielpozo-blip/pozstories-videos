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
def trump(t,v=.1):
    e=q(.75);f=(430+260*np.sin(np.pi*np.clip(e/.6,0,1)))*(1+.03*np.sin(2*np.pi*23*e));p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.tanh(2.2*np.sin(p)+1.1*np.sin(2*p)+.6*np.sin(3*p)),.05,.2))
def roar(t,d,v=.1):
    e=q(d);f=95+25*np.sin(np.pi*e/d);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.tanh(2*np.sin(p)+np.sin(2*p))*(.6+.4*np.sin(2*np.pi*27*e))+noise(d,v*.5,0,10),.1,.3))
def skid(t,d,v=.09):
    e=q(d);f=900-250*e/d+40*np.sin(2*np.pi*31*e);p=2*np.pi*np.cumsum(f)/SR;add(t,fade(v*np.sin(p)+noise(d,v*.8,0,3),.03,.2))
gal=lambda t,d,r=.26,v=.6:[(step(t+r*i,v),step(t+r*i+.09,v*.6)) for i in range(int(d/r))]
gal(.02,b(3),.26,.6);trump(.1,.09);whoosh(.02,.6,.3);rum(0,b(3),.07);flaps(b(1),D(1),.07);trump(b(2)+.45,.06)
bang(b(3)+.05,.8);[clang(b(3)+.1+.2*j,.05) for j in range(3)];gal(b(3)+.2,D(3)-.2,.2,.4);quack(b(3)+.7,.1,420);sad(en(3)+.02,.05)
gal(b(4),b(7)-b(4),.26,.5);trump(b(4)+.6,.07);[pops(b(5)+.3*j,400+50*j,.08) for j in range(4)];cricket(en(6)+.02,1)
gal(b(7),.75,.24,.6);skid(b(7),.4,.04);crash(b(7)+.75,1.2);crash(b(8)+.05,.9);gal(b(8)+.1,.8,.26,.5);fan(b(8)+.7,(523,659,784),.05)
chord(b(9)+.05,(523,659,784,1047),.06);ding(b(9)+.6,1568,.1);birds(b(9)+.4,3,.03);claps(b(9)+.8,.6,.05)
gal(b(10),D(10),.22,.7);rum(b(10),D(10),.12);trump(b(10)+.2,.07);roar(b(10)+.8,.6,.06);[quack(b(10)+.5+.33*j,.06,500+40*j) for j in range(4)]
run_(b(11),.4,.12,.4);slidew(b(11)+.4,500,200,.4,.07);splat(b(11)+.87,.7);[step(b(12)+.25*j,.4) for j in range(int(D(12)/.25))];honk(b(12)+.9,.07,300);honk(b(12)+1.15,.07,300);ding(b(12)+.1,1175,.07)
skid(b(13),.9,.09);rum(b(13),.6,.08);whoosh(b(14)-.05,.4,.35);wind(b(14),D(14),.1);slidew(b(14),400,1200,D(14),.07);quack(b(14)+.5,.08,480)
splat(b(15)+.42,1.1);clang(b(15)+.42,.1);brrr(b(15),D(15),.05);[scr(b(15)+1.0+.35*j,.2,.07) for j in range(2)]
brrr(b(16),b(24)-b(16),.035);honk(b(16)+.7,.07,240);ding(b(17)+.02,1047,.1);cricket(en(17)+.02,1);pops(b(18)+.1,500,.15);cricket(en(18)+.02,1);pops(b(19)+.05,300,.1)
slidew(b(20),900,400,.4,.06);pops(b(20)+.5,900,.2);ding(b(20)+.55,1568,.08);cricket(b(20)+1.2,1);[add(b(21)+.25*j,noise(.02,.12,120,2)) for j in range(5)]
slidew(b(22),300,700,.6,.07);slidew(b(22)+.7,700,300,.6,.07);wind(b(22),b(24)-b(22),.1);[scr(b(22)+.5*j,.15,.05) for j in range(4)];slidew(b(23)+.35,1100,200,b(24)-b(23)-.2,.09);honk(b(23)+.5,.08,260)
crash(b(24)+.3,1.4);boom(b(24)+.35);ALM(b(24)+.6,.7,.04);[clang(b(24)+.5+.1*j,.05) for j in range(4)];types(b(25),D(25));[ding(b(25)+.2+.3*j,1319,.05) for j in range(3)];slidew(b(25),700,300,D(25),.04)
quack(en(27)+.02,.07,560);cricket(en(28)+.1,2);bubl(en(28)+.35,.4,3)
add(b(29)+.05,noise(.25,.08,4,3));punch(b(29)+.55,1.);boom(b(29)+.56);slidew(b(30)-.02,1200,300,.4,.08);boom(b(30)+.4);step(b(30)+.4,1.);fan(b(30)+.6,(523,659,784,1047),.07)
scr(b(31)+.2,.4,.07);slidew(b(31)+.2,300,160,.5,.07);birds(b(32)+.1,2,.03);scr(b(32)+.9,.5,.09);cricket(en(32)+.05,1)
wind(b(33),D(33),.14);scr(b(33),D(33),.05);slidew(b(33),400,1400,D(33),.06);[bang(b(33)+.45+.35*j,.45) for j in range(3)];moo(b(33)+.8,.08);honk(b(33)+.6,.06,320)
slidew(b(34),1300,300,.72,.09);splash(b(34)+.75,1.);[(splash(b(35)+.35+.42*j,.3),slidew(b(35)+.05+.42*j,400,900,.25,.04)) for j in range(6)];cheer(b(35),D(35),.05);sea_(b(34),b(38)-b(34),.03)
bubl(b(36)+.2,.4,3);scr(b(36)+.6,.12,.04);cricket(en(37)+.05,1)
trump(b(38)+.05,.09);slidew(b(38)+.3,400,1500,.5,.07);slidew(b(38)+.8,1500,250,.55,.09);splash(b(38)+1.35,1.5);boom(b(38)+1.36);boom(b(38)+1.5)
rum(b(39),D(39),.14);sea_(b(39),b(41)-b(39),.16);slidew(b(39),90,200,D(39),.12);flush(b(40),D(40),.25);cheer(b(40),D(40),.03);trump(b(40)+.7,.06);honk(b(40)+.4,.05,260);bubl(b(40),D(40),8)
slidew(b(41),1300,250,.95,.09);punch(b(41)+.95,1.);clang(b(41)+.96,.06);boom(b(41)+.97);roar(b(41)+.1,.7,.05);roar(b(42)+.1,.7,.06);cricket(en(42)+.1,3)
[step(b(44)+.2+.06*j,1.) for j in range(5)];boom(b(44)+.3);scr(b(45),.7,.1);boom(b(45)+.8);fan(b(45)+.85,(523,659,784,1047,1319),.08);cheer(b(45)+.8,.8,.04)
sea_(b(46),.5,.03);quack(en(46)+.02,.07,480);ding(b(47)+.02,784,.07);roar(en(47)+.02,.5,.07)
gal(b(48),D(48),.16,.7);roar(b(48)+.1,.8,.08);scream(b(48)+.3,.8,.04);rum(b(48),b(51)-b(48),.1);run_(b(49),D(49),.13,.5);scream(b(49)+.2,.7,.04);cheer(b(49),D(49),.04);run_(b(50),D(50),.08,.5);slidew(b(50),400,1500,D(50),.07)
[step(b(51)+.28*j,.9) for j in range(4)];clang(b(51)+1.0,.2);punch(b(51)+1.0,1.);trump(b(51)+1.2,.05);scr(b(52),.5,.08);clang(b(52)+.55,.16);step(b(52)+.55,.8)
fan(b(53)+.05,(659,784,988,1319,1568),.09);cheer(b(53)+.1,.9,.05);[pops(b(54)+.111*j,700,.05) for j in range(int(D(54)/.111))];punch(b(55)+.4,.7);ding(b(55)+.45,1319,.08)
slidew(b(56),300,140,.8,.09);boom(b(56)+.95);sad(en(56)+.03,.07);munch(en(57)+.02,3,.12);[ding(b(58)+.1+.24*j,(1568,2093)[j%2],.07) for j in range(4)];cheer(b(58),D(58),.03);trump(en(58)-.1,.04)
[clang(b(59)+.2+.24*j,.05) for j in range(4)];[clang(b(60)+.15+.2*j,.05) for j in range(4)];slidew(b(60)+.1,200,320,.7,.05);[(clang(b(61)+.1+.18*j,.07),step(b(61)+.1+.18*j,.5)) for j in range(6)];rum(b(61),D(61),.06)
wind(b(62),D(62),.08);cricket(b(62)+.4,2);[clang(b(62)+.3+.6*j,.025) for j in range(2)];whoosh(b(63),.8,.2);boom(b(63)+1.05);ding(en(63)+.05,523,.08)
cricket(en(64)+.12,2);[step(b(64)+1.6+.13*j,.25) for j in range(3)];scr(b(64)+1.9,.4,.09);quack(b(64)+2.3,.12,480);[step(b(64)+2.35+.13*j,.25) for j in range(5)];clang(b(64)+3.15,.12)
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
for s in (6,17,28,32,42,56):gate(en(s)+.03,b(s+1),0)
gate(b(27),b(28),.7);gate(b(43),b(44),0);gate(b(38)+1.35,b(39),.3);gate(b(63),b(64),.4);gate(en(64)+.03,b(64)+1.55,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
