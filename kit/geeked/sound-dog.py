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
def pop3(t,v=.09):[pops(t+.09*j,450+70*j,v) for j in range(3)]
add(0,kick(1.4));jet(.05,st(0,13)-.1,.13);pops(st(0,8),600);slidew(st(0,13)-.05,600,1200,.4,.06);ding(b(1)+.2,1047,.12);jet(b(2),en(2)-b(2)+.2,.2);whoosh(b(2),.5,.25);[slidew(b(3)+.4*j,500+100*j,700+100*j,.25,.05) for j in range(3)]
pops(b(4),500);pops(b(5),350);[(clang(b(6)+.25*j,.06),pops(b(6)+.12+.25*j,250,.08)) for j in range(5)];cricket(en(6)+.12,2);ding(st(7,4),392,.1);whoosh(st(7,2)+.3,.4,.25);slidew(st(7,2)+.4,400,1100,.35,.07)
add(b(8)+.28,kick(1.8));add(b(8)+.28,noise(.35,.4,12,10));[add(b(8)+.35+.07*j,noise(.04,.2,60,4)) for j in range(9)];whoosh(b(8)+.1,.8,.25);add(b(9)+.15,kick(1.8));add(b(9)+.15,noise(.35,.4,12,10));[add(b(9)+.2+.07*j,noise(.04,.2,60,4)) for j in range(8)]
[pops(b(10)+.22*j,700+90*(j%4),.07) for j in range(6)];quack(b(10)+.9,.12);splat(b(11)+.05,.5);whoosh(b(11),.6,.25);pops(b(12),450);ding(st(12,5)+.1,880,.08);pops(b(13),380);cricket(en(13)+.08,1)
flush(b(14),1.6,.2);[pops(b(14)+.1*j,600+250*(j%5),.06) for j in range(14)];chord(b(15)+.1,[784,988,1175,1568],.1);whoosh(b(16),.6,.22);moo(b(16)+.5,.12);clang(b(16)+.25,.08);slidew(b(17)+.1,900,350,.5,.08);splat(b(17)+.6,.5);pops(b(18),300);cricket(en(18)+.06,1)
flaps(b(19),en(19)-b(19),.1);[slidew(b(19)+.25*j,900+60*j,1300,.2,.05) for j in range(5)];[ding(b(20)+.17*j,(1319,1047)[j%2],.08) for j in range(4)];jet(b(21),1.7,.05);ding(b(21)+.1,784,.08);pops(b(22),420);scream(b(23)+.05,.9,.1);whoosh(b(23),.6,.25)
brrr(b(24),1.0,.09);[step(b(24)+.12*j,.3) for j in range(8)];jet(b(25),b(27)-b(25),.22);slidew(b(25),200,1400,1.1,.1);boom(b(25));whoosh(b(27),.9,.28);brrr(b(28),b(29)-b(28)-.1,.12);birds(b(28)+.2,3,.03);whoosh(b(29),.6,.2);types(b(30),1.7);ding(st(30,7)+.1,1568,.12)
chord(b(31),[262,392,523,784],.13);[ding(b(32)+.2*j,(988,1175,1319,1568)[j%4],.06) for j in range(7)];chord(b(33)+.1,[523,659,784],.09);jet(b(34)+.3,.9,.2);[add(b(34)+.35+.09*j,noise(.05,.15,40,6)) for j in range(9)];boom(b(35));slidew(b(35),160,110,.8,.16);pops(b(36),500);add(st(36,3),kick(1.5))
[(add(b(37)+.27*j,kick(1.6)),add(b(37)+.27*j,noise(.06,.2,40,12))) for j in range(int((b(39)-b(37))/.27))];jet(b(37),b(39)-b(37),.1);pops(b(39),500);whoosh(st(40,3)-.05,.5,.3);slidew(st(40,3),500,1500,.5,.1);slidew(st(40,3)+.5,1500,400,.6,.08);splat(b(41)+.55,.8);ding(b(41)+.6,1047,.1)
splat(b(42)+.3,.6);[pops(b(42)+.13*j,500+200*(j%4),.06) for j in range(12)];quack(b(43)+.1,.14);chord(b(43)+.1,[392,523,659],.1);deflate(b(44)+.1,1.3,.14);[add(b(44)+o,noise(.12,.3,20,14)) for o in (.2,.55,.95)];cricket(b(45)+.6,3)
boom(st(46,3)-.02);quack(st(46,3)+.02,.25,240);quack(st(46,3)+.2,.12,200);ding(st(47,3),523,.12);slidew(b(48)+.35,1500,250,1.2,.1);whoosh(b(49),1.2,.2);slidew(b(49)+.1,900,300,.8,.06);[cheer(b(50)+.1,1.6,.08)];[(add(st(51,j)-.02,kick(1.5)),ding(st(51,j),(523,587,659)[j],.12)) for j in range(3)];pops(b(52),400);cheer(b(53),.6,.08)
slidew(b(54),1600,300,st(54,4)-b(54),.09);splat(st(54,4)+.04,1);ding(st(54,4)+.15,220,.2);boom(st(54,4)+.05)
[(add(b(55)+o,kick(1.7)),add(b(55)+o+.02,noise(.5,.22,7,3)),slidew(b(55)+o-.28,500,1800,.28,.05)) for o in (.1,.5,.85,1.3,1.7)];cheer(b(55)+.2,1.6,.14);[ding(b(56)+.17*j,(784,988,1175,1319)[j%4],.08) for j in range(6)];[(add(b(56)+o,kick(1.2)),add(b(56)+o,noise(.4,.12,8,3))) for o in (.3,.9)];pops(b(57)+.65,900,.25);chord(b(57)+.7,[659,784,988],.11)
[step(b(58)+.3*j,.5) for j in range(5)];sad(b(58)+.3,.05);brrr(b(59)+.3,.5,.05);ding(b(60),784,.12);[step(b(60)+.1*j,.2) for j in range(8)];pops(b(61),500);sad(b(62)+.3,.09);boom(b(63));boom(b(64));boom(st(65,3)-.02)
e=q(.6);f=520+260*np.sin(np.pi*e/.6);p=2*np.pi*np.cumsum(f)/SR;add(st(65,3)+.02,fade(.12*(np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p)),.08,.2));cricket(en(65)+1.1,2)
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
for s in (6,13,18,45,62):gate(en(s)+.03,b(s+1),0)
gate(b(45),st(46,3)-.05,0);gate(st(46,3)-.05,b(47),.0);gate(b(44)+.7,b(45),.25);gate(b(62),b(65),.25);gate(b(63),st(65,3)+.75,0);gate(st(54,4)-.02,b(55),0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
