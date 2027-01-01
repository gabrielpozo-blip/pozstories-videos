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
def bonk(t,v=1.):punch(t,1.1*v);ding(t,392,.05*v);add(t,noise(.03,.25*v,90,3))
def boing(t,d=.5,v=.08,f=180):
    e=q(d);g=f*(1+1.6*e/d)*(1+.13*np.sin(2*np.pi*17*e));p=2*np.pi*np.cumsum(g)/SR;add(t,fade(v*(np.sin(p)+.4*np.sin(2*p)),.01,.15))
def hops(t,d,per=.8,v=1.):
    for i in range(int(np.ceil(d/per))):
        if per*i<d-.1:bonk(t+per*i,.7*v);boing(t+per*i+.03,min(.55,per*.7),.065*v,150+15*(i%3))
run12=lambda t,d,v=.3:[step(t+.085*i,v) for i in range(int(d/.085))]
gulp=lambda t,v=.16:(slidew(t,500,120,.22,v),pops(t+.24,260,v),kick(1) is None)
sn=lambda t,d,v=.07:[(add(t+1.1*i,fade(noise(.5,v,0,26)*np.sin(np.pi*q(.5)/.5),.1,.15)),slidew(t+1.1*i+.6,700,500,.35,v*.35)) for i in range(max(1,int(d/1.1)))]
whoosh(0,.6,.3);hops(.02,b(1)-.1,.86,1.);crash(.06,.5);scream(.2,.6,.03);sad(b(1)+.3,.03);ding(b(1)+.06,1319,.07)
pops(b(2)+.1,500,.1);scr(b(2)+.5,.3,.04);cricket(en(2)+.03,1);roar(b(3)+.75,.5,.07);bubl(b(3)+.75,.4,3);slidew(b(4),180,420,.4,.06);[scr(b(4)+.5+.2*j,.1,.03) for j in range(3)]
bonk(b(5)+.45,1.2);hops(b(6),D(6),.78,1.1);clang(b(6)+.4,.05);crash(b(7)+.32,1.5);boom(b(7)+.34);ALM(b(7)+.7,.6,.03);quack(b(7)+1.0,.08,480)
run12(b(8),D(8),.35);hops(b(8),D(8),.8,.6);cheer(b(8),D(8),.03);hops(b(9),.8,.8,.5);whoosh(b(9)+.72,.3,.25);ding(b(9)+.85,784,.07);quack(b(9)+1.6,.03,600)
hops(b(10),b(13)-b(10)-1.2,.8,.4);cricket(en(12)+.05,2);bonk(b(13)+.62,1.5);boing(b(13)+.65,.9,.1,170);slidew(b(13)+.7,300,1500,D(13)-.8,.07);wind(b(13)+.7,D(13)-.7,.1)
slidew(b(14),1400,300,.34,.08);crash(b(14)+.02,.6);splat(b(14)+.35,1.);boing(b(14)+.37,.8,.11,130);[(bonk(b(15)+.78*j,.9),boing(b(15)+.78*j+.02,.7,.1+.01*j,130+40*j)) for j in range(3)];cheer(b(15)+.3,1.2,.03);crash(b(15)+1.9,.5)
birds(b(16),5,.03);[(whoosh(b(16)+.25+.66*j,.3,.15),scr(b(16)+.55+.66*j,.25,.08)) for j in range(4)];slidew(b(16)+1.9,1500,700,D(16)-1.9,.05);slidew(b(17),900,250,.36,.09);crash(b(17)+.38,1.5);[scr(b(17)+.45+.12*j,.12,.1) for j in range(5)];boom(b(17)+.4)
chord(b(18)+.05,(659,784,988,1319,1568),.07);[ding(b(18)+.8+.2*j,2093+200*(j%3),.03) for j in range(5)];run12(b(19),D(19),.35);[scr(b(19)+.2,.15,.05)];sn(b(20)+.05,D(20)+D(21),.09);hops(b(21),D(21),.8,.6)
hops(b(22),D(22),.8,.3);hops(b(23),D(23),.8,.25);ding(en(23)+.05,523,.05);cricket(en(24)+.1,2);rollr(b(25),D(25)+D(26),.07);honk(b(25)+.3,.09,260);honk(b(25)+.55,.09,300);bubl(b(26),D(26),5);[pops(b(26)+.15*j,900+80*(j%2),.05) for j in range(6)]
slidew(b(27),120,260,D(27),.06);roar(b(27)+.9,.6,.05);chomp=b(28)+.55;punch(chomp,1.5);gulp(chomp+.12);step(b(28)+.5,1.);munch(chomp+.25,2,.15);cricket(en(28)+.1,1);slidew(b(29),200,420,.25,.05);cricket(en(29)+.15,2)
hops(b(30),D(30),.8,.3);boom(b(31)+.03);slidew(b(31),90,160,D(31),.09);beat(b(31)+.35);beat(b(31)+1.0);beat(b(31)+1.55)
run12(b(32),.85,.5);scream(b(32)+.1,.7,.04);roar(b(32)+.2,.6,.08);[punch(b(32)+.25+.28*j,.8) for j in range(2)];punch(b(32)+.85,1.6);gulp(b(32)+.95,.2);[(pops(b(33)+.1*j,300+45*j,.13)) for j in range(12)];blow(b(33),1.2,.08);ding(b(33)+1.15,1319,.07)
boing(b(34)+.02,.6,.1,220);pops(b(34),600,.25);munch(b(34)+.9,1,.05);birds(b(35),2,.03);scr(b(35)+.6,.4,.08);rum(b(35)+.9,D(35)-.9,.12);slidew(b(35)+1.0,300,900,D(35)-1.,.06)
rum(b(36),b(40)-b(36),.13);run_(b(36),D(36),.13,.4);[splat(b(37)+.35+.22*j,.6) for j in range(3)];boing(b(38)+.05,.5,.08,240);clang(b(38)+.5,.05);honk(b(37)+.1,.06,330);honk(b(38)+.3,.05,290);crash(b(39)+.9,.4)
[step(b(40)+.13*j,.6) for j in range(7)];slidew(b(40)+.95,700,1400,.35,.08);slidew(b(40)+1.3,1400,300,.4,.08);splash(b(40)+1.75,1.6);boom(b(40)+1.76);sea_(b(40)+1.5,b(48)-b(40)-1.5,.05)
bubl(b(41)+.3,D(41)-.3,14);rum(b(41)+.5,D(41)-.5,.12);slidew(b(41)+.4,60,130,D(41)-.4,.12);boom(b(42)+.05);horn(b(42)+.1,65,1.1,.13);horn(b(42)+.15,98,1.0,.09);ding(en(43)+.05,392,.04)
cricket(en(44)+.15,3);cricket(en(45)+.15,3);slidew(b(47),150,700,.5,.09);[pops(b(47)+.07*j,300+40*j,.06) for j in range(7)];bang(b(47)+.5,1.3);blow(b(47)+.5,1.,.16);scream(b(47)+.6,.7,.04);[slidew(b(47)+.55+.09*j,500,1500,.2,.05) for j in range(8)]
wind(b(48),b(50)-b(48),.13);cheer(b(48),1.2,.03);[pops(b(48)+.1*j,600+30*j,.05) for j in range(14)];[ding(b(48)+1.45+.07*j,f,.08) for j,f in enumerate((523,554,622,587,740,698))];ding(b(48)+1.95,330,.1);quack(b(48)+2.3,.1,470);whoosh(b(49)+.2,.9,.3);quack(b(49)+.9,.05,500);slidew(b(49),500,900,D(49),.05)
crash(b(50)+.02,1.2);[punch(b(50)+.15+.07*i,.5) for i in range(12)];punch(b(50)+.55,1.);splat(b(50)+1.05,1.2);punch(b(50)+1.3,1.);pops(b(50)+1.45,500,.2);[clang(b(50)+.3+.3*j,.04) for j in range(3)];[ding(b(50)+1.6+.06*j,f,.05) for j,f in enumerate((392,370,466))]
[pops(b(52)+.1*j,700,.05) for j in range(8)];ding(b(52)+.9,1319,.07);bonk(b(53)+1.15,.9);punch(b(53)+.75,.9);fan(b(54)+.02,(523,659,784,1047,1319),.09);cheer(b(54),D(54),.05);claps(b(54)+.1,1.1,.05);hops(b(54),D(54),.52,.3)
scr(b(55)+.5,.5,.06);slidew(b(55)+.5,260,380,.9,.04);cricket(en(55)+.05,1);whoosh(b(56),.25,.15);ding(b(56)+.3,440,.07);ding(b(57)+.02,370,.07);boom(b(57)+.03);cricket(en(57)+.15,3)
punch(b(58)+.35,1.1);clang(b(58)+.36,.07);ding(en(59)+.03,523,.05);sn(b(60)+.05,1.1,.1);sn(b(61),1.3,.11);bonk(b(62)+.45,1.4);boing(b(62)+.5,.7,.1,170);hops(b(62)+1.05,N/SR-b(62)-1.2,.86,1.);crash(b(62)+.62,.6);whoosh(b(62)+.5,.5,.3)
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
for s in (12,24,29,44,45,57):gate(en(s)+.03,b(s+1),0)
gate(b(3),b(4),.45);gate(b(31),b(32),.0);gate(b(43),b(44),.35);gate(b(46),b(47)+.5,.2);gate(b(55),b(57),.5);gate(b(60),b(62)+.5,.25)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
