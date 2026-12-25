"""python3 align.py dungeon/01.txt milo01.mp3 -> milo01.mp3.cuts.json. Matches the recording to the script by listening to it."""
import os, sys, re, json, subprocess, difflib, functools, numpy as np, sherpa_onnx as so, series as S
D=os.path.dirname(os.path.abspath(__file__))+'/../voice/sherpa-onnx-whisper-base.en/base.en-'; rec=so.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',num_threads=2)
lines=[s['caption'] for s in S.parse(sys.argv[1])['scenes']]; x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[2],'-ac','1','-ar','16000','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,dtype=np.float32)
hop=160; e=np.array([np.abs(x[i:i+hop]).max() for i in range(0,len(x)-hop,hop)]); L=np.where(e>.025*e.max())[0]; seg=[]; a=L[0]
for p,q in zip(L[:-1],L[1:]):
    if q-p>22: seg.append((a,p)); a=q
seg.append((a,L[-1])); m,n=len(seg),len(lines); num={'365':'three hundred sixty five','275':'two hundred seventy five','12':'twelve','20':'twenty','41':'forty one','99':'ninety nine','90':'ninety','40':'forty','4000':'four thousand','6':'six','1':'one','10':'ten','9':'nine','8':'eight','7':'seven'}
norm=lambda t: ' '.join(num.get(w,w) for w in re.sub(r"[^a-z0-9' ]",' ',re.sub(r'\$([\d.]+) (million|billion)',r'\1 \2 dollars',t.lower().replace(',',''))).split())
@functools.lru_cache(None)
def hear(i,j):
    z=rec.create_stream(); z.accept_waveform(16000,np.concatenate([x[max(0,seg[i][0]*hop-1200):seg[j][1]*hop+1600],np.zeros(6000,np.float32)])); rec.decode_stream(z); return norm(z.result.text)
sim=lambda k,i,j: difflib.SequenceMatcher(None,norm(lines[k]),hear(i,j)).ratio()
@functools.lru_cache(None)
def best(k,i):
    if k==n: return (0,()) if i==m else (-9,())
    o=(-99,())
    for j in range(i,min(m-(n-k-1),i+7)):
        d=(seg[j][1]-seg[i][0])*.01; w=len(lines[k].split())
        if d>w*.95+2.2 or d<w*.12: continue
        r=best(k+1,j+1); v=sim(k,i,j)+r[0]
        if v>o[0]: o=(v,((i,j),)+r[1])
    return o
sys.setrecursionlimit(9999); bad=0
# quick way: cut at the longest pauses; only search if a line does not match
g=sorted(sorted(range(m-1),key=lambda i:seg[i][1]-seg[i+1][0])[:n-1]); st=[0]+[i+1 for i in g]; en=g+[m-1]; cut=list(zip(st,en))
def finer(gap):
    """Second quick way: hear every small piece once, then group the pieces so that their joined words fit the lines."""
    global seg,m; g=[]; a=L[0]
    for p,q in zip(L[:-1],L[1:]):
        if q-p>gap: g.append((a,p)); a=q
    g.append((a,L[-1])); seg=g; m=len(seg); hear.cache_clear(); T=[hear(i,i) if seg[i][1]-seg[i][0]>9 else '' for i in range(m)]; W=[norm(l) for l in lines]
    if m<n: return []
    F=np.full((n+1,m+1),-1e9); F[0,0]=0; P={}
    for k in range(n):
        for i in range(k,m):
            if F[k,i]<-1e8: continue
            for j in range(i,min(m,i+14)):
                t=' '.join(T[i:j+1]).split(); v=F[k,i]+difflib.SequenceMatcher(None,W[k],' '.join(t)).ratio()*(len(W[k])+20)
                if v>F[k+1,j+1]: F[k+1,j+1]=v; P[k+1,j+1]=i
    o=[]; j=m
    for k in range(n,0,-1):
        if (k,j) not in P: return []
        o.append((P[k,j],j-1)); j=P[k,j]
    return o[::-1]
for gap in (22,14,9,6):
    if len(cut)==n and all(sim(k,i,j)>=.8 for k,(i,j) in enumerate(cut)): break
    cut=finer(gap)
for k,(i,j) in enumerate(cut):
    s=sim(k,i,j)
    if s<.8 and k:  # short shouted lines can be misheard alone: listen again together with the line before
        s=max(s,difflib.SequenceMatcher(None,norm(lines[k-1]+' '+lines[k]),hear(cut[k-1][0],j)).ratio()-.05)
    bad+=s<.8; print('ok ' if s>=.8 else 'BAD',k,lines[k],'|',hear(i,j))
if len(cut)!=n or bad: raise SystemExit('recording does not match the script')
json.dump([[float(seg[i][0]*.01),float((seg[j][1]+1)*.01)] for i,j in cut],open(sys.argv[2]+'.cuts.json','w'))
