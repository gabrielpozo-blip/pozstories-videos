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
run_(.02,3.1);whoosh(.0,.5,.3);clang(.05,.08);[slidew(.3+.8*j,700,900,.16,.05) for j in range(3)]
run_(b(1),D(1));run_(b(2),D(2),.25,.8);pops(b(2)+.1,600)
pops(b(3),350);slidew(st(3,3)-.45,300,800,.45,.08);clang(st(3,3)+.1,.12);ding(st(3,3)+.14,1319,.12);boom(st(3,3)+.3)
ALM(b(4),D(4),.035);run_(b(4),D(4),.3,.35);ALM(b(5),1.45,.035);cricket(en(5)+.1,3)
flaps(b(6),1.4,.1);run_(b(6),D(6),.3,.3);sad(en(6)-.2,.05)
scr(b(7)+.1,1.5,.09);pops(b(7),420);slidew(b(8),900,300,.5,.07);splat(b(8)+.55,.6);ding(b(8)+.62,1047,.1);cheer(b(8)+.6,.7,.08)
run_(b(9),D(9),.27,.7);whoosh(b(9),.8,.3);moo(st(9,6),.12)
rollr(b(10),D(10),.08);horn(b(10)+.05,330,.35,.09);horn(b(10)+.05,415,.35,.07);run_(b(10),.4,.2);slidew(st(10,1)-.15,250,900,.9,.08);whoosh(st(10,1),.9,.3)
slidew(b(11),1300,300,st(11,1)+.45-b(11),.08);splat(st(11,1)+.45,1.4);add(st(11,1)+.47,noise(.5,.4,8,12));[pops(st(11,1)+.6+.1*j,300+70*j,.14) for j in range(6)];fan(b(11),(523,523,523,698),.05)
scr(b(12)+.5,.9,.12);slidew(b(12)+.5,700,350,1.,.06);[splat(b(12)+1.35+.09*j,.35) for j in range(5)];scr(b(13)+.3,.9,.12);slidew(b(13)+.3,350,700,1.,.06);[splat(b(13)+1.2+.09*j,.35) for j in range(5)]
run_(b(14),D(14),.3,.3);cricket(en(15)+.12,3)
ding(b(16)+.1,784,.05);blow(b(16)+.7,1.0,.05);scr(b(17)+.05,.9,.09);clang(en(17)+.05,.05)
[add(b(18)+.09*j,noise(.02,.22,110,2)) for j in range(10)];[ding(b(18)+.95+.22*j,523,.11) for j in range(3)]
crowd_(b(19),D(19),.09);[(ding(b(19)+.72*j,660,.11),add(b(19)+.72*j,kick(.9))) for j in range(3)];ding(b(19)+2.16,1319,.13);cheer(b(19)+2.1,1.6,.11)
slidew(b(20),1100,500,1.7,.06);fan(b(20)+.2,(1568,1319,1175,988,784),.05);[bang(b(20)+.3+.5*j,.35) for j in range(3)]
whoosh(st(21,3)-.25,.35,.4);punch(st(21,3)+.08,1.4);bang(st(21,3)+.08,1.1);slidew(st(21,3)+.1,400,1700,.7,.1)
wind(b(22),D(22),.08);slidew(b(22),900,1300,.8,.05);slidew(b(22)+.8,1300,900,.8,.05);birds(b(22)+.4,3);quack(b(22)+.9,.08,420)
sea_(b(23),b(26)-b(23),.08);slidew(b(23),1500,350,st(23,4)+.12-b(23),.08);punch(st(23,4)+.12,1.3);splash(st(23,4)+.12,.8);[slidew(st(24,2)+.1+.13*j,900+90*(j%2),760,.11,.07) for j in range(6)];pops(b(25),260,.2)
scr(b(26)+.1,.8,.07);ding(en(26),988,.07);run_(b(26),D(26),.3,.25);boom(st(27,3));cricket(en(27)+.04,1);quack(en(28)+.08,.13);cricket(en(28)+.22,1)
ALM(b(29),D(29),.055);run_(b(29),D(29),.14,.4);boom(b(29)+.05);brrr(b(29),.8,.05)
sea_(b(30),b(32)-b(30),.09);brrr(b(30),1.0,.07);horn(b(30)+.1,147,.6,.12);birds(b(31),4);fan(b(31)+.5,(523,659,784),.07);coo(en(31)-.1,.1)
sea_(b(32),D(32),.12);slidew(b(32)+.25,90,240,1.3,.12);splash(b(32)+.4,1);splash(b(32)+1.0,.8);[add(b(32)+1.1+.13*j,noise(.05,.15,50,4)) for j in range(5)]
[(add(b(33)+.31*j,kick(1.8)),splat(b(33)+.31*j,.6)) for j in range(int(D(33)/.31))];sea_(b(33),b(36)-b(33),.12);scream(b(33)+.2,.6,.04)
[(add(b(34)+.5*j,kick(1.9)),splat(b(34)+.5*j,.7)) for j in range(3)];slidew(b(34)+.1,180,320,.5,.12);slidew(b(34)+.65,320,170,.6,.12)
brrr(b(35),D(35),.16);slidew(b(35),120,330,.9,.07);horn(en(35)-.35,494,.15,.09);horn(en(35)-.15,494,.25,.09)
run_(b(36),D(36),.27,.3);run_(b(37),D(37),.27,.3);fan(st(37,4)-.1,(784,988,1175,1568),.09);splat(st(37,4),.3);run_(b(38),D(38),.27,.3)
whoosh(st(39,1)-.05,.8,.35);slidew(st(39,1),400,1100,.7,.08);splat(st(39,1)+.82,.9);[add(b(39)+.33*j,kick(1.1)) for j in range(4)]
bubl(b(40),D(40),30);[slidew(b(40)+.3*j,300,620,.25,.07) for j in range(5)];bubl(b(41),1.8,40);slidew(b(41)+.2,200,1500,1.5,.11);add(b(41)+.2,fade(noise(1.5,.16,0,10),.3,.15));pops(b(41)+1.75,240,.4)
boom(b(42)+.1);slidew(b(42)+.1,140,80,1.1,.1);cricket(en(42)-.05,1)
rollr(b(43),b(46)-b(43),.12);[add(b(43)+.45*j,kick(1.9)) for j in range(int((b(46)-b(43))/.45))];run_(b(43),D(43),.25,.5);run_(b(44),D(44),.15,.6);whoosh(b(44),.8,.35);munch(b(44)+.4,4,.13);run_(b(45),D(45),.24,.8);[slidew(b(45)+.24*j,1500,1200,.06,.04) for j in range(6)]
slidew(b(46)+.15,900,1500,.3,.09);slidew(b(46)+.45,1500,400,.8,.08);whoosh(b(46)+.3,.8,.35);slidew(b(47),1000,250,st(47,2)+.15-b(47),.08);splat(st(47,2)+.15,1.5);deflate(st(47,2)+.2,.7,.1);bubl(st(47,2)+.2,.8,12)
bang(b(48)+.05,1.4);splash(b(48),1.6);splash(b(48)+.6,1.3);splash(b(48)+1.25,1.3);sea_(b(48),D(48),.2);slidew(b(48)+.2,170,420,.9,.1)
sea_(b(49),b(53)-b(49),.07);horn(b(49)+.1,165,.8,.12);[splat(b(49)+.24*j,.3) for j in range(8)];birds(b(49)+.6,3)
slidew(b(50)+.1,150,320,.8,.09);bubl(b(50)+.2,1.2,12);clang(en(50)+.05,.04);pops(st(51,6),380,.2);[slidew(st(51,6)+.3+.11*j,850,740,.09,.05) for j in range(4)];splat(b(52)+.05,.3);cricket(en(52)+.08,1)
cheer(b(53),D(53),.12);fan(b(53)+.05,(523,659,784,1047),.1);[bang(b(53)+.4+.45*j,.4) for j in range(3)]
flaps(b(54),1.6,.12);types(b(54),1.6);[ding(b(54)+.3*j,1568,.04) for j in range(5)]
cheer(b(55),D(55),.1);fan(st(55,2),(784,988,1175,1568),.1);claps(b(55),1.5,.1);claps(b(56),1.0,.1);fan(b(56)+.6,(523,659,784),.06)
sad(st(57,6)+.1,.07);cricket(en(57)+.15,2);munch(b(58)-.05,2,.1);cricket(en(58)+.15,3)
fan(b(59)+.05,(523,659,784,1047),.09);claps(b(59),1.5,.1);slidew(st(60,2)-.25,300,800,.45,.08);clang(st(60,2)+.25,.12);ding(st(60,2)+.3,1319,.12);boom(st(60,2)+.5)
ALM(b(61),1.25,.035);t9=b(61)+1.35;slidew(t9,120,420,.5,.12);clang(t9+.5,.08);run_(t9+.6,1.9,.24,.7);whoosh(t9+.55,.6,.3)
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
for s in (5,15,28,57,58):gate(en(s)+.03,b(s+1),0)
gate(b(16),b(17),.4);gate(st(24,0),b(26),.25);gate(b(36),st(37,4),.35);gate(st(61,1)+.75,b(61)+1.4,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
