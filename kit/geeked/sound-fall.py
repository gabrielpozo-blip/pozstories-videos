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
add(0,kick(1.2));slidew(0,1500,500,1.3,.02);wind(0,b(9),.03);slidew(b(3),900,400,.7,.025);moo(b(6)+.1,.16);slidew(b(6),1100,350,1,.025);slidew(en(8)+.1,700,200,.5,.03)
slidew(b(9)-.3,1400,500,.5,.04);splat(b(9)+.42);splat(b(9)+.6,.8);chord(b(10),[523,622,740],.08)
[step(b(11)+.2*j,.35) for j in range(9)];[pops(b(12)+.13*j,350+60*(j%6),.12) for j in range(16)];slidew(b(13),300,1300,.6,.12);scream(b(14)+.05,en(14)-b(14)+.25);scream(b(15),en(15)-b(15),.07)
cricket(en(17)+.05,2)
[step(b(18)+.26*j,.8) for j in range(4)];pops(b(19),500);chord(b(20),[392,392,523,659],.13);[ding(st(23,3)+.02,1046,.1)];pops(b(24),420)
[add(b(25)+.28*j,kick(1.5)) for j in range(9)];[add(b(25)+.14*j,noise(.05,.16,50,2)) for j in range(9)];[quack(b(26)+o,.22,300+40*i) for i,o in enumerate((.1,.35,.8))]
ding(b(27)+.1,1760,.14);ding(b(28)+.1,2637,.09);e=q(1.4);add(b(29),fade(noise(1.4,.22,0,30)*(1+.6*np.sin(2*np.pi*17*e)),.1,.2));[quack(b(29)+.9,.2)]
[add(b(31)+.12*j,noise(.04,.12,60,4)) for j in range(8)];slidew(b(32),200,520,.4,.12);whoosh(st(32,8)-.12,.5,.45);slidew(st(32,8),500,1500,.6,.12)
splat(st(33,2));quack(st(33,2)+.12,.34,170);cricket(b(35)+.1,3);[quack(b(36)+.25+.07*i,.1,280+20*i) for i in range(6)];slidew(b(36)+.5,500,220,.6,.1)
chord(b(37),[523,659,784,1046,1318],.14);cheer(b(37)+.2,en(37)-b(37)+.3,.2);boom(b(38));chord(b(38)+.3,[659,784,1046],.1);pops(b(39),420);[add(st(40,4)+.35*j,noise(.09,.3,22,3)) for j in range(4)]
[ding(b(41)+.1*j,900+(j%2)*200,.05) for j in range(10)];[ding(b(42)+.3*j,f,.12) for j,f in enumerate((523,698,698,698))];chord(b(43)+.1,[784,988,1175,1568],.09);[pops(b(44)+.2*j,700+60*j,.09) for j in range(5)]
scream(b(46)+.25,en(46)-b(46)-.1,.2);add(st(47,2)+.05,noise(.05,.5,60,3));flush(st(47,2)+.15,b(53)-st(47,2)-.2,.45);[quack(b(49)+.16*j,.16,300+50*(j%3)) for j in range(4)]
wind(b(53),b(56)-b(53),.03);moo(b(54)+.05,.12);slidew(b(56)-.3,1400,400,.5,.04);splat(b(56)+.35);[(slidew(b(57)+o,500,1500,.3,.03),add(b(57)+o+.3,noise(.35,.16,9,10))) for o in(0,.8)];pops(b(58),500)
cricket(en(60)+.1,2);knock(st(61,2)-.02);knock(st(61,2)+.75);e=q(.5);add(b(62)+.15,fade(.07*np.sin(2*np.pi*(260+90*np.sin(2*np.pi*3*e))*e)*(1+np.sin(2*np.pi*40*e)),.05,.1));chord(b(63),[784,988,1175],.09);pops(b(64),650);ding(b(65),1568,.12);cricket(en(65)+.03,1);add(st(67,3)-.03,kick(1.8))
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
for s in (17,34,35,60,65,66):gate(en(s)+.03,b(s+1))
gate(b(35),b(36));gate(b(16),b(17),.35);gate(st(47,2),b(48),.2);gate(b(61),b(64),0);gate(b(67),st(67,3)+.9,0);gate(b(14),b(15),.4);gate(b(46),b(47),.3)
r=int(.02*SR);g=np.convolve(g,np.ones(r)/r,'same')
k=int(.12*SR);ev=np.clip(np.convolve(np.abs(a),np.ones(k)/k,'same')/.12,0,1);mus=mu*(g*(1.25-.4*ev))[:,None]
fo=np.ones(N);fo[-int(.25*SR):]=np.linspace(1,0,int(.25*SR));st2=lambda y:np.stack([y,y],1)
lv=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);vm=ev>.6;print('while he talks: voice %.1f  effects %.1f  music %.1f dB'%(lv(a[vm]*.95),lv((fx*.55*(1-.45*ev))[vm]),lv(mus[vm])))
fm=np.abs(fx)>.03;print('effects when they play %.1f dB, music %.1f dB'%(lv((fx*.55*(1-.45*ev))[fm]),lv(mus[g>.5])))
for nm,mm in(('mix',mus),('mix-nomusic',0)):
    o=np.tanh((st2(a*.95+fx*.55*(1-.45*ev))+mm)*1.1)*fo[:,None];o/=abs(o).max()/.96;sf.write('m0.wav',o,SR)
    subprocess.run(['ffmpeg','-y','-v','error','-i','m0.wav','-af','volume=2.5dB,alimiter=limit=0.89:level=0','-ar','44100',nm+'.wav'])
