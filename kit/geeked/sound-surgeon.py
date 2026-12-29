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
JZ=[(0,1),(3,1),(5,1),(6,1),(7,2),(10,1),(7,1),(12,3)]
for j in range(4):slidew(.12+.85*j,240,520,.3,.09);whoosh(.12+.85*j,.3,.14)
ding(st(0,4),988,.09);ding(b(1)+.1,784,.07);pops(b(2),350);cricket(en(1)+.08,1)
bubl(b(3),1.5,16);add(b(3),fade(noise(b(4)-b(3),.07,0,4),.1,.1));[splat(st(4,1)+.42+.07*j,.4) for j in(0,1)];cricket(en(4)+.08,2)
beep(b(5),1.0,.03);boom(st(6,6));ding(st(6,6),1319,.12);pops(b(7),500,.3);horn(st(7,1),587,.3,.1);slidew(b(8),200,900,.7,.09);bang(b(8)+.75,.7);pops(b(9),420)
clang(st(10,2)+.35,.16);add(st(10,2)+.35,kick(1.2));rollr(b(11),st(12,3)-b(11),.09);[slidew(b(11)+.35*j,1500,1900,.09,.025) for j in range(6)];whoosh(b(12),.8,.3)
[(add(st(12,3)+.135*j,kick(1.1)),clang(st(12,3)+.135*j,.05)) for j in range(6)];bang(st(12,7)-.05,1.1);[add(st(12,7)+.05*j,noise(.05,.2,60,3)) for j in range(6)]
wind(b(13),b(17)-b(13)+1.2,.09);rollr(b(13),b(17)-b(13)+1.2,.05);cricket(en(14)+.1,2);whoosh(b(15),.6,.3);slidew(b(15)+.2,500,900,.5,.05);zipp(b(16)+.2,.7,.2);slidew(b(17),1300,250,1.2,.09);pops(b(17)+1.2,300,.3);splat(b(18)+.52,.9)
fan(b(18)+.7,(392,494,587),.06);fan(b(19)+.1,(784,988,1175,1568),.09);ding(en(19)+.1,2093,.07);boom(b(20));pops(st(20,6),900,.12);pops(b(21),300);sad(b(22)+.5,.06);pops(b(23),420);cricket(en(24)+.1,3)
wind(b(25),b(29)-b(25),.09);rollr(b(25),b(29)-b(25),.05);honk(b(25)+.9,.09,260);[slidew(b(26)+.4+.45*j,700,500,.16,.03) for j in range(3)];siren(b(27),b(28)-b(27)+.7,.06);whoosh(b(28)+.25,.7,.35);slidew(b(28)+.25,300,1300,.7,.08);add(b(28)+1.0,sweep(420,90,.28,.4));add(b(28)+1.02,kick(1.6));siren(b(29),1.1,.05);rollr(b(29),1.1,.08)
[beat(b(30)+.38*j,1.3) for j in range(5)];[add(b(30)+.2+.23*j,noise(.05,.15,50,4)) for j in range(6)];[beat(b(31)+.42*j,1.) for j in range(3)];brrr(b(32),b(33)-b(32),.04);[step(b(32)+.21*j,.45) for j in range(7)];fan(b(33)+.1,(659,784,988,1319),.09);clang(b(33)+.8,.08);[beat(b(33)+.45*j,.8) for j in range(3)];[beat(b(34)+.55*j,.8) for j in range(2)]
deflate(b(35),.9,.08);beat(b(35)+1.0,.5);clang(st(36,4)-.1,.12);slidew(st(36,4),500,60,.8,.08);cricket(en(36)+.1,2);beep(b(37)+.2,.6,.03);slidew(b(37)+1,300,180,.9,.05);cricket(en(37)+.05,1)
riff(b(38)+.12,JZ,.13,.135);riff(b(39)+.05,[(12,1),(10,1),(7,1),(6,1),(5,1),(3,1),(0,2),(None,1),(7,1),(10,1),(12,2),(15,2),(12,2)],.1,.13);[beat(b(39)+.39*j,.9) for j in range(6)]
riff(b(40)+.05,[(0,1),(0,1),(3,1),(5,2),(3,1),(5,1),(7,2),(5,1),(3,1),(0,2)],.08,.14);[(step(b(40)+.39*j,.6),slidew(b(40)+.39*j,250,420,.14,.06)) for j in range(6)];rollr(b(41),1.0,.09);slidew(b(41)+1.1,400,1400,.9,.08);whoosh(b(41)+1.1,.9,.3);slidew(b(42),1200,300,.4,.09);splat(b(42)+.4,1.3);add(b(42)+.42,noise(1.1,.3,3,9));sea_(b(42),b(44)-b(42)+.5,.1);bubl(b(42)+.6,3,18);birds(b(43)+.1,4)
scream(st(44,3)+.05,.7,.05);add(st(44,3)-.1,fade(noise(b(45)-st(44,3)+.1,.22,0,12),.1,.15));slidew(b(45),350,900,st(45,3)-b(45),.05);bang(st(45,3)+.12,1.4);add(st(45,3)+.12,noise(.5,.5,7,3))
[(whoosh(b(j)+.05,.5,.35),slidew(b(j),500,1200,.4,.07)) for j in(46,47,48,49)];siren(b(48),1.1,.05);[pops(b(49)+.13*j,400+60*j,.12) for j in range(9)]
slidew(b(50),1300,400,.7,.07);[(add(b(50)+.68+.07*j,kick(1.3)),add(b(50)+.68+.07*j,noise(.05,.25,50,5))) for j in range(9)];bang(b(50)+.72,1.2);slidew(b(50)+1.0,1100,400,.65,.07);pops(b(50)+1.7,260,.3)
zipp(b(51)+.1,.7,.2);cricket(en(52)+.05,1);cricket(en(53)+.12,2);pops(b(54),400);ding(en(55)+.15,1047,.09);cricket(en(55)+.3,1);[add(b(57)+.2*j,noise(.02,.35,120,2)) for j in range(5)];ding(en(57)+.05,1319,.08)
horn(st(58,2)-.05,440,.22,.1);horn(st(58,2)+.25,523,.4,.1);[horn(b(59)+.35*j,[440,523,587,440,392][j],.24,.09) for j in range(5)];fan(b(60)+.05,(784,988,1175),.06);riff(en(60)+.55,[(0,1),(3,1),(5,1),(6,1),(7,3)],.1,.15);cricket(en(60)+1.75,1)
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
for s in (4,14,24,35,37,53,55):gate(en(s)+.03,b(s+1),0)
gate(b(20),b(21),.35);gate(st(36,4),b(38)+1.2,0);gate(b(38),b(41),.3);gate(st(58,2),b(60),.15);gate(en(60)+.1,N/SR,.12)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
