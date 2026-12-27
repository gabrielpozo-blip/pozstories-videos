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
add(0,kick(1.2));whoosh(b(1),.3,.25);pops(b(1),420);cricket(en(4)+.1,2)
[step(b(5)+.12*j) for j in range(4)];[step(b(6)+.1*j) for j in range(3)];[step(b(7)+.09*j,.7) for j in range(4)];moo(en(7)-.02,.2);cricket(en(8)+.05,2)
whoosh(b(9),.8,.22);pops(b(10),300);add(b(10)+.05,noise(.25,.25,10,3))
cricket(en(12)+.3,3);add(b(13),kick(1.6));pops(b(15),500);pops(b(15)+.16,650)
[step(b(16)+.11*j) for j in range(4)];[ding(b(16)+o,f,.1) for o,f in((0,988),(.12,1318),(.24,988))];cricket(en(18)+.05,2);add(st(20,4)-.05,kick(1.4));ding(st(20,4)+.3,1568,.1)
cheer(b(21),en(22)-b(21)+.2,.2);[add(st(22)+.35*j,fade(sweep(620,380,.28,.07))) for j in range(3)]
[step(b(23)+.33*j,.7) for j in range(4)];cricket(en(24)+.05,1);cricket(en(25)+.05,1)
add(b(26)+.15,sweep(260,620,.4,.14));add(st(26,11)+.33,kick(1.5));add(st(26,11)+.33,noise(.07,.35,40,5))
[pops(b(27)+.12+.045*i,300+18*i,.12) for i in range(24)];cheer(b(27)+.3,en(28)-b(27)+.1,.22);[ding(b(28)+.07*j,f,.09) for j,f in enumerate((523,659,784,1046))]
add(b(29)+.45,kick(1.2));e=q(2.4);d=st(29,8)-.1;p=2*np.pi*np.cumsum(55+70*np.clip(e/2.4,0,1))/SR;add(d,fade((np.sign(np.sin(p))*.05+.07*np.sin(p*.5)+noise(2.4,.05,0,12))*np.exp(-e*.8),.1,.6));[ding(d+.02+.4*j,1200,.03) for j in range(3)]
pops(b(30),500);cricket(en(30)+.05,3);cricket(en(31)+.05,1);cricket(en(32)+.05,2)
[add(st(33,3)+.015*j,fade(sweep(250+45*j,190+35*j,.55,.05),.05,.2)) for j in range(6)]
[add(b(34)+.1+.23*j,fade(sweep(2600+300*(j%2),3300,.1,.05))) for j in range(5)];[add(st(34,4)+.16*j,kick(.7)) for j in range(2)]
[step(en(36)+1.15+.1*j,.6) for j in range(4)];moo(en(36)+1.55,.16)
fx=fx[:N]
# the first 30 seconds of the user's song on repeat; loop length moved to the best matching beat near 30 s
x,_=sf.read('music.wav');m=x.mean(1);env=lambda z:np.sqrt(np.convolve(z**2,np.ones(882)/882,'same'))[::441]
E_=env(m[:SR*36]);lead=np.argmax(E_>.05);ref=np.diff(E_[lead:lead+400]);best=max(range(2700,3200),key=lambda k:np.corrcoef(ref,np.diff(E_[lead+k:lead+k+400]))[0,1] if lead+k+401<len(E_) else -1);print('loop',best/100,'lead',lead/100)
i0=lead*441;n=best*441;cf=int(.03*SR);seg=x[i0:i0+n+cf].copy();r=np.linspace(0,1,cf)[:,None];mu=np.zeros((N+n+cf,2));p=0
while p<N:
    g=seg.copy();g[-cf:]*=1-r
    if p:g[:cf]*=r
    mu[p:p+len(g)]+=g[:len(mu)-p];p+=n
mu=mu[:N];rms=lambda y:np.sqrt((y**2).mean());mu*=rms(a[np.abs(a)>.01])/rms(mu)*10**(-13/20)
g=np.ones(N);X=np.arange(N)/SR
def gate(s,e,v=0):g[(X>=s)&(X<e)]=v
for s in (4,8,12,18,24,25,30,31,32):gate(en(s)+.03,b(s+1))
gate(b(13),b(14));gate(st(20,3)-.0,st(20,4)+.5,0);gate(b(24),b(26),0);gate(en(36)+.2,en(36)+1.1,0)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.45-.6*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.5*(1-.3*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
