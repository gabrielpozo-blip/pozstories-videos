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
crash(.02,1.1);run_(.15,2.6,.24,.6);cluck(.5,.1);flaps(.1,1.4,.1);cluck(1.9,.08)
brrr(b(1),D(1),.06);honk(b(1)+.5,.08,260);boom(b(2)+.1);ding(b(2)+.2,784,.08)
fan(b(3)+.1,(523,659,784),.07);horn(st(3,2),330,.3,.08);cheer(b(3),D(3),.05);cluck(b(4)+.7,.16)
pops(b(5)+.1,420);slidew(b(6),900,300,.4,.07);pops(b(6)+.45,260,.3);honk(b(6)+.5,.06,500)
whoosh(b(7),.4,.2);cricket(en(7)-.05,1);ding(b(8)+.02,1319,.1);cricket(en(9)+.12,3)
[step(b(10)+.25*j,.25) for j in range(3)];ding(b(10)+.5,988,.09);ding(b(10)+.65,784,.09)
brrr(b(11),D(11),.1);cluck(b(11)+.5,.07);run_(b(11),D(11),.18,.3)
run_(b(12),.8,.17,.7);crash(b(12)+.75,1.2);cluck(b(12)+1.0,.09)
run_(b(13),D(13),.24,.6);[(slidew(b(13)+.1+.13*j,300,900,.35,.05),pops(b(13)+.7+.13*j,300+50*j,.14)) for j in range(9)]
cheer(b(14),D(14),.09);drums(b(14),D(14),.5);fan(b(14)+.1,(523,659,784,1047),.08)
drums(b(15),D(15),.4);ding(b(15)+.5,988,.1);ding(b(15)+.65,784,.1);cheer(b(15),D(15),.05)
siren(b(16),D(16),.07);run_(b(16),.9,.13,.5);drums(b(17),D(17),.25);pops(b(17)+1.0,700,.25);claps(b(17)+1.1,1.0,.12)
siren(b(18),.7,.04);[slidew(b(18)+.15+.3*j,300,800,.35,.07) for j in (0,1)];[pops(b(18)+.65+.3*j,300) for j in (0,1)];drums(b(18),D(18),.4)
drums(b(19),st(19,3)-b(19),.7);oom(b(19),2);run_(b(19),D(19),.2,.6);t9=st(19,3);punch(t9,1.2);clang(t9+.08,.16);clang(t9+.2,.12);[slidew(t9+.1*j,400+90*j,1300,.5,.05) for j in range(4)];[splat(t9+1.0+.1*j,.3) for j in range(3)]
oom(b(20),5,.13);drums(b(20),D(20),.35);drums(b(21),D(21),.3);ding(st(21,3),988,.12);ding(st(21,3)+.15,1319,.12)
add(b(22)+.2,noise(.3,.09,4,3));drums(b(22),D(22),.2);add(b(23),noise(.25,.08,4,3));pops(b(24),500);cricket(en(25)+.12,3)
fan(b(26)+.1,(784,988,1175),.08);[pops(st(26,5)+.2+.1*j,350+80*j,.18) for j in range(3)];cheer(st(26,5)+.5,.8,.05)
run_(b(27),.5,.24,.6);slidew(b(27)+.55,1300,500,.6,.12);scr(b(27)+.55,.6,.12);[pops(b(27)+.75+.08*j,300,.12) for j in range(4)]
slidew(b(28)+.3,180,320,1.0,.1);scr(b(28)+.3,1.0,.05);boom(b(28)+1.25);cricket(en(29)-.02,1);cricket(en(30)+.12,3)
slidew(b(31)+.35,900,250,.6,.08);clang(b(31)+1.0,.14);cluck(b(32)+.5,.18,380);flaps(b(32)+.3,1.0,.12);cheer(b(32),D(32),.05)
boom(b(33)+.1);beat(b(33)+.3,1.);beat(b(33)+.95,1.);cluck(b(34)+.1,.14);run_(b(34),D(34),.12,.8);whoosh(b(34),.6,.3)
[(step(b(35)+.13*j,.6),add(b(35)+.13*j,noise(.03,.12,90,2))) for j in range(int((b(38)-b(35))/.13))];slidew(b(35),200,700,1.4,.06);wind(b(36),D(36),.06);bubl(b(37)+.4,.5,3)
whoosh(b(38)+.05,.8,.35);slidew(b(38)+.05,300,1100,.8,.08);flaps(b(38)+.3,D(38)-.3,.12);cluck(b(38)+.3,.08)
flaps(b(39),D(39),.13);wind(b(39),b(44)-b(39),.05);fan(b(39)+.1,(523,659,784,1047),.07);bang(b(40)+.1,.5);flaps(b(40),D(40),.09);fan(b(41)+.1,(784,988,1175,988,1175,1319),.05);flaps(b(41),D(41),.09)
flaps(b(42),.7,.12);coo(b(42)+.75,.14);ding(b(42)+1.1,988,.09);birds(b(43),5);fan(b(43)+.2,(659,784,988,1319),.06);flaps(b(44),D(44),.07)
flaps(b(45),.4,.08);cricket(en(45)+.15,2);slidew(en(45)+.75,700,500,.2,.06)
slidew(b(46),1300,350,D(46),.09);wind(b(46),D(46),.12);cluck(b(46)+.2,.12,520);scream(b(46)+.4,.6,.05);slidew(b(47),1200,400,D(47),.07);wind(b(47),D(47),.12);[pops(b(47)+.1+.13*j,700-60*j,.12) for j in range(8)]
t8=st(48,6)+.1;slidew(b(48),1000,300,t8-b(48),.08);drums(b(48),t8-b(48),.3);boom(t8);slidew(t8,120,420,.5,.16);slidew(t8+.5,320,160,.4,.08)
pops(b(49)+.05,300,.2);[slidew(b(49)+.4+.14*j,900+90*(j%2),760,.11,.06) for j in range(4)]
slidew(b(50)+.4,420,130,.7,.12);[slidew(b(50)+.5+.12*j,820,700,.1,.05) for j in range(5)];cluck(b(50)+1.2,.07)
hiss(b(51),b(53)-b(51),.1);[slidew(b(51)+.13*j,700+80*(j%3),600,.12,.05) for j in range(9)];deflate(b(52),D(52),.17);horn(st(52,3),92,.45,.1,.2)
jet(b(53),b(55)-b(53),.12);deflate(b(53),b(55)-b(53),.1);slidew(b(53),300,900,1.1,.07);whoosh(b(54),.9,.35);cluck(b(53)+.8,.08)
t7=st(55,4);slidew(b(55),300,900,t7-b(55),.07);crash(t7,1.3);deflate(t7+.2,.9,.12);cluck(t7+.7,.07);deflate(b(56),.9,.07);pops(b(56)+.45,450);ding(b(56)+.3,784,.07)
ding(b(57),988,.13);ding(b(57)+.15,784,.13);cricket(en(58)-.02,1);munch(b(60),3,.13);munch(en(60)+.1,3,.12);cricket(en(60)+.3,2)
run_(b(61),D(61),.27,.35);oom(b(61)+.2,3,.05);whoosh(b(62),1.4,.25);birds(b(62)+.3,4);coo(en(62)-.1,.08)
[(boom(b(63)+.5*j),add(b(63)+.5*j+.1,noise(.2,.12,12,8))) for j in range(3)];[(boom(b(64)+.5*j)) for j in range(4)];quack(en(64)+.05,.07,700)
boom(b(65)+.3);boom(b(65)+.8);cricket(en(65)+.1,2);t6=b(65)+1.55;crash(t6,1.3);cluck(t6+.4,.15);run_(t6+.2,2.2,.2,.6);flaps(t6,1.8,.1);quack(t6+1.2,.07,700)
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
for s in (9,25,30,45,60):gate(en(s)+.03,b(s+1),0)
gate(b(37),b(38),.5);gate(b(49),b(50),.35);gate(en(65)+.05,b(65)+1.5,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
