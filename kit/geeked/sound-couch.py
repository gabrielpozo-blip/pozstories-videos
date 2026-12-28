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
def siren(t,d,v=.06):
    e=q(d);f=np.where(np.floor(e*2.6)%2==0,620.,830.);add(t,fade(v*np.sin(2*np.pi*np.cumsum(f)/SR),.05,.15))
def munch(t,n,v=.2):[add(t+.19*i,noise(.07,v,35,4)) for i in range(n)]
def bang(t,v=1):add(t,kick(1.9*v));add(t,noise(.45,.35*v,9,10))
def tape(t,d,v=.07):
    e=q(d);add(t,fade(v*np.sign(np.sin(2*np.pi*(900+500*np.sin(2*np.pi*14*e))*e))*.5+noise(d,v,0,2),.03,.06))
add(0,kick(1.5));jet(0,b(1),.13);whoosh(st(0,6)-.1,.5,.25);ding(st(0,15),784,.1);jet(b(1),1.5,.07);munch(b(2)+.2,5);whoosh(b(3)+.1,1.5,.35);brrr(b(3)+.1,1.6,.12);pops(b(4),500);pops(b(5),380);ding(b(6)+.1,1047,.12);ding(b(6)+.3,1319,.1);cricket(en(6)+.12,2)
siren(b(7),b(10)-b(7)-.1,.09);brrr(b(8),1.2,.07);quack(b(9)+.3,.08,420);siren(b(10),1.6,.03);pops(b(11),350);boom(st(11,4)+.35);cricket(en(11)+.45,2);slidew(b(12)+.1,1300,300,1.1,.1);whoosh(b(12),1.0,.3);siren(b(12)+.2,1.0,.03);[ding(b(13)+.3*j,(523,494,440,392,349)[j],.08) for j in range(5)];add(b(13),fade(.12*np.sin(2*np.pi*55*q(1.5)),.3,.4))
splat(b(14)+.02,1);flush(b(14)+.05,1.4,.18);[pops(b(14)+.35+.13*j,300+140*(j%5),.06) for j in range(12)];[pops(b(15)+.2+.3*j,260+90*(j%4),.06) for j in range(7)];slidew(b(15),200,420,.7,.07);munch(b(16)+.1,8,.28);pops(b(17),200,.25);[pops(b(18)+.35*j,320+80*(j%3),.05) for j in range(4)]
slidew(b(19)+.1,250,900,st(19,3)-b(19)-.15,.09);bang(st(19,3),1.1);flush(st(19,3),1.0,.35);jet(st(19,3)+.1,.9,.2);scream(b(20)+.1,.9,.08);slidew(b(20),400,1500,.9,.08);whoosh(b(20),1,.3);slidew(b(21)-.05,1500,400,.5,.07);bang(b(21)+.5,.9);moo(b(21)+.8,.12);[(step(b(21)+.75+.2*j,.35)) for j in range(9)]
e=q(.9);[add(b(22)+.05,fade(.06*np.sin(2*np.pi*f*e),.05,.2)) for f in (311,370,466)];[(step(b(22)+.17*j,.3)) for j in range(7)];boom(b(22)+1.0);jet(b(22)+.95,1.2,.12);[pops(b(23)+.23*j,130+50*(j%3),.16) for j in range(6)];slidew(b(24),700,220,1.1,.09);[pops(b(24)+.3+.22*j,900-90*j,.07) for j in range(5)];[pops(b(25)+.4*j,600-60*j,.06) for j in range(5)]
boom(b(26));e=q(1.4);add(b(26)+.1,fade(.2*np.sin(2*np.pi*(38+10*e)*e)*(1+.4*np.sin(2*np.pi*13*e)),.2,.3));[clang(b(26)+.5+.45*j,.12) for j in range(3)];boom(b(27)+.1);clang(b(27)+.6,.14);pops(b(28),450);whoosh(st(29,3)-.1,.5,.3);slidew(st(29,3)-.05,600,1400,.8,.08);bang(st(29,3)+.76,.6);quack(st(29,3)+.8,.16,500)
sad(b(30)+.1,.1);sad(b(31)+.2,.08);brrr(b(32)+.1,.6,.08);clang(b(32)+.6,.1);chord(b(32)+.9,[523,659,784],.07);[pops(b(33)+.13*j,700+60*(j%2),.06) for j in range(8)];ding(st(34,3),1568,.1);pops(b(35)+.4,300)
add(b(36)+.1,kick(1.9));slidew(b(36)+.05,900,60,.4,.16);[add(b(i),noise(.03,.4,90,3)) for i in (37,38,39)];[pops(b(i),200,.12) for i in (37,38,39)];cricket(b(40)+.7,3);pops(b(41),350);deflate(b(42)+.1,.6,.1);splat(b(42)+.75,.7);tape(b(42)+1.0,.5,.08);tape(b(43),b(46)-b(43),.05);slidew(b(43),300,1600,b(44)-b(43),.07);siren(b(43)+.1,.7,.04);[whoosh(b(i)+.15,.7,.3) for i in (44,45,46,47)];[slidew(b(i)+.15,1500,500,.6,.06) for i in (44,45,46,47)];tape(b(46),b(49)-b(46)-.1,.035);[ding(b(48)+.25*j,(659,622)[j%2],.07) for j in range(5)]
slidew(b(49),1200,300,.35,.1);bang(b(49)+.35,1.2);[add(b(49)+.4+.07*j,noise(.04,.2,60,4)) for j in range(10)];bang(b(49)+1.05,.7);cheer(b(50),en(50)-b(50)+.7,.2);chord(b(51),[523,659,784,1046,1318],.13);cheer(b(51)+.2,1.0,.1);sad(b(52)+.3,.06);quack(b(52)+.8,.07,480);[step(b(53)+.28*j,.4) for j in range(4)];ding(b(54)+.3,392,.09);cricket(en(54)+.08,1);splat(b(55)+.45,.6)
add(b(56)+.8,noise(.05,.4,60,3));add(b(56)+.8,fade(.05*np.sin(2*np.pi*1500*q(.5)),.02,.3));boom(b(57));cricket(en(58)+.1,1);boom(b(59));slidew(b(60)+.2,300,500,.8,.04);boom(st(61,3)-.02);ding(en(61)+.75,196,.14);boom(en(61)+.75);cricket(en(61)+1.1,2)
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
for s in (6,54,58):gate(en(s)+.03,b(s+1),0)
gate(st(11,4)+.3,b(12),0);gate(b(13),b(14),.35);gate(b(14),b(19),.7);gate(b(36)+.12,b(42)+.95,0);gate(b(49),b(49)+.35,.2);gate(b(56),b(56)+.8,.2);gate(b(59),st(61,3)-.05,.3);gate(en(61)+.75,N/SR,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.6*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.6*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.6*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
