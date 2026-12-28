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
jet(0,b(1),.15);whoosh(st(0,4)-.1,.5,.25);fan(st(1,3)-.05,(523,659,784,1047),.13);pops(b(2),350);deflate(b(3)+.1,1.0,.1);whoosh(b(4)+.1,.4,.2);cricket(en(4)+.08,2);ring(b(5)+.05,.1);ring(b(5)+.75,.1)
brrr(b(6),2.2,.06);clang(b(6)+.4,.05);[add(b(6)+.3*j,noise(.09,.1,25,6)) for j in range(7)];jet(b(7),b(8)-b(7),.22);slidew(b(7),300,1100,.8,.07);jet(b(8),1.0,.12);[pops(b(8)+.12*j,700-60*j,.07) for j in range(6)];splat(b(9)+.05,.8);flush(b(9)+.05,1.2,.2);fan(b(9)+.85,(659,784,988),.11);creak=0;pops(b(10),400);cricket(en(10)+.02,1);flush(b(11),1.7,.06)
[step(b(12)+.2*j,.35) for j in range(6)];slidew(b(12)+.1,300,200,1.0,.05);bang(st(13,2)+.05,1.1);[add(st(13,2)+.12+.07*j,noise(.04,.2,60,4)) for j in range(9)];add(st(13,2)+.5,kick(1.6));boom(b(14));cricket(en(14)+.05,1);pops(b(15),420);pops(b(16)+.4,520);ding(b(17)+.1,1319,.12);ding(b(17)+.25,1568,.1);types(b(18),1.0);fan(st(18,8)-.1,(523,659,784,1047,1319),.12);ding(st(18,10)+.1,2093,.1)
brrr(b(19),b(21)-b(19)-.1,.08);[whoosh(b(19)+.5*j,.35,.15) for j in range(3)];boom(b(21)+.9);[step(b(21)+.3*j,.4) for j in range(4)];e=q(1.6);add(b(22),fade(.13*np.sin(2*np.pi*48*e)*(1+.3*np.sin(2*np.pi*5*e)),.2,.4));[whoosh(b(22)+.62*j,.35,.2) for j in range(4)]
[punch(b(23)+.175*j,.75) for j in range(int((b(24)-b(23)-.1)/.175))];[punch(b(24)+.12*j,.45) for j in range(int((en(24)+.35-b(24))/.12))];munch(b(24)+.2,5,.1);ding(en(24)+.3,784,.12);boom(b(25));cricket(en(25)+.05,1);splat(b(26)+.1,.6);ding(b(26)+.25,392,.12);ding(b(26)+.25,1568,.08)
e=q(1.5);[add(b(27),fade(.05*np.sin(2*np.pi*f*e),.3,.4)) for f in (262,330,392,523)];whoosh(b(27),1.3,.3);boom(b(28)+.05);boom(b(28)+.9);e=q(1.8);[add(b(28),fade(.06*np.sin(2*np.pi*f*e),.2,.5)) for f in (98,117,147)];[clang(b(28)+.5+.35*j,.05) for j in range(4)];ding(b(29)+.1,1047,.08);pops(b(30),500);[ding(b(30)+.5+.18*j,(1319,1047)[j%2],.05) for j in range(4)]
e=q(3.2);add(b(31),fade(.1*np.sin(2*np.pi*41*e),.2,.5));jet(b(32),b(33)-b(32),.24);slidew(b(32),200,1800,1.5,.08);whoosh(b(33)+.1,.6,.35);slidew(b(33)+.1,1500,300,.6,.08);pops(b(33)+.55,250,.12);jet(b(34),1.0,.1);slidew(b(34),300,900,.8,.05);whoosh(b(35)+.1,.6,.35);slidew(b(35)+.1,1500,300,.6,.08);pops(b(35)+.55,250,.12);sad(b(35)+.4,.05)
laser(st(37,3)-.1,b(38)-st(37,3),.1);laser(b(38),b(39)-b(38)-.1,.05);[add(b(38)+.25*j,noise(.1,.12,20,3)) for j in range(6)];ding(b(39),2093,.16);add(b(39),kick(1.3));fan(b(39)+.12,(1047,1319,1568),.08);boom(b(40));pops(b(41),450);munch(b(42)+.1,9,.24);sad(b(42)+.5,.06);slidew(b(43),1300,200,.9,.1);whoosh(b(43),.9,.25)
bang(b(44)+.02,1.3);flush(b(44)+.05,1.6,.3);[sea_(b(i),b(i+1)-b(i),.05) for i in (45,46,47,48,54,55)];slidew(b(45)+.15,900,500,.4,.06);pops(b(45)+.5,300);cricket(en(45)+.25,1);cricket(en(46)+.1,2);whoosh(b(47)+.3,.9,.2);fan(b(48),(784,988,1175,1568),.1);[ding(b(48)+.3+.11*j,1800+300*(j%4),.04) for j in range(9)];boom(b(49));cheer(b(50),en(50)-b(50)+.5,.18);fan(b(50),(523,659,784,1047),.12)
ring(b(51)+.05,.1);ring(b(51)+.75,.1);flush(b(52),2.4,.12);brrr(b(52),2.4,.06);[pops(b(52)+.3*j,300+80*(j%4),.07) for j in range(8)];boom(b(53));cricket(en(53)+.1,2);slidew(b(54)+.1,400,650,.4,.05);boom(b(55)+.1);e=q(1.2);add(b(55)+.2,fade(.05*np.sin(2*np.pi*(120-30*e)*e),.2,.4));sea_(b(56),en(56)+3.0-b(56),.05)
Z=st(56,6)+.55;slidew(Z,500,120,1.0,.08);bang(Z+.95,1.0);flush(Z+.95,1.2,.25);[pops(Z+1.7+.22*j,260+90*j,.1) for j in range(4)];cricket(Z+2.0,1)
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
for s in (4,10,14,24,25,45,46,53):gate(en(s)+.03,b(s+1),0)
gate(b(6),b(7),.25);gate(b(31),b(32),.2);gate(b(28),b(30),.5);gate(b(40),b(42),.35);gate(b(51),b(54),.3);gate(b(54),N/SR,.12)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
