"""Several voices: cast.txt (SPEAKER|sentence per line), one take per speaker raw-X.mp3 with all of his lines in order -> voice.wav, words.json, lips.json"""
import json,os,re,subprocess,sys,numpy as np,soundfile as sf
SR=44100;SP=json.load(open('speed.json'));C=[l.rstrip('\n').split('|') for l in open('cast.txt') if '|' in l];X=json.load(open('extra.json'));T={}
for k in dict(C):
    os.makedirs('t'+k,exist_ok=True);open(f't{k}/script.txt','w').write(' '.join(s for q,s in C if q==k));subprocess.run(['ffmpeg','-y','-v','error','-i',f'raw-{k}.mp3','-af','apad=pad_dur=1','-b:a','192k',f't{k}/raw.mp3'],check=True)
    r=subprocess.run([sys.executable,'words.py',f't{k}'],capture_output=True,text=True);assert os.path.exists(f't{k}/raw_words.json'),r.stdout[-300:]+r.stderr[-300:]
    subprocess.run(f'ffmpeg -y -v error -i t{k}/raw.mp3 -ac 1 -af rubberband=tempo={SP[k]}:pitch=1:formant=preserved,aresample={SR} t{k}/t.wav || ffmpeg -y -v error -i t{k}/raw.mp3 -ac 1 -af atempo={SP[k]},aresample={SR} t{k}/t.wav',shell=True)
    v,_=sf.read(f't{k}/t.wav');S=[];c=[]
    for w in json.load(open(f't{k}/raw_words.json')):
        c.append(w)
        if w['text'][-1] in '.!?':S.append(c);c=[]
    e=np.sqrt(np.convolve(v**2,np.ones(2205)/2205,'same'));T[k]=dict(v=v/np.sqrt((v[e>.02]**2).mean())*.12,S=S,i=0)
def tight(g,keep=.13,mx=.26):
    h=441;n=len(g)//h;r=np.sqrt((g[:n*h].reshape(n,h)**2).mean(1));q=r<.012;cut=[];i=0
    while i<n:
        j=i
        while j<n and q[j]==q[i]:j+=1
        if q[i]:
            l=(j-i)/100;k=.04 if i==0 else keep if l>mx else l
            if l>k:cut.append((i*h+int(k*SR/2),j*h-int(k*SR/2)))
        i=j
    m=np.ones(len(g),bool)
    for a,b in cut:m[a:b]=False
    c=np.concatenate([[0],np.cumsum(m)])/SR
    return g[m],lambda x:float(c[min(len(g),max(0,int(x*SR)))])
out=[];new=[];t=0
for i,(k,s) in enumerate(C):
    q=T[k];a=q['S'];n=q['i'];q['i']+=1;w=a[n];p=SP[k];A=max(a[n-1][-1]['end'] if n else 0,w[0]['start']-.12);B=min(w[-1]['end']+.22,a[n+1][0]['start']-.02) if n+1<len(a) else w[-1]['end']+.3
    g=q['v'][int(A/p*SR):int(B/p*SR)].copy();g,mp=tight(g);g[:200]*=np.linspace(0,1,200);g[-400:]*=np.linspace(1,0,400);new+=[dict(text=x['text'],start=round(t+mp((x['start']-A)/p),3),end=round(t+mp((x['end']-A)/p),3),s=i) for x in w]
    e=int(X.get(str(i),.12)*SR);out+=[g,np.zeros(e)];t+=(len(g)+e)/SR
N=new[-1]['end']+X['tail'];o=np.concatenate(out+[np.zeros(SR*6)])[:int(N*SR)];o*=.95/abs(o).max();sf.write('voice.wav',o,SR);json.dump(new,open('words.json','w'))
r=np.array([np.sqrt((o[int(i*SR/30):int((i+1)*SR/30)]**2).mean()) for i in range(int(N*30))]);json.dump([round(float(x),2) for x in np.clip(r/np.percentile(r,92),0,1)],open('lips.json','w'));print('T',N)
for i in range(len(C)):q=[w for w in new if w['s']==i];print(i,C[i][0],q[0]['start'],q[-1]['end'],C[i][1])
