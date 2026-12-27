"""python3 stitch.py EPISODE.js WORK FIRST:COUNT[,FIRST:COUNT]   After new sentences were put into a finished video: reuses the old frames and films only the new shots.
WORK/old holds words.json and silent.mp4 of the old version; FIRST:COUNT = where the new sentences stand in the new script. A plain number = the first sentence of an old shot that is filmed again. Then adds WORK/mix.wav -> WORK/out.mp4."""
import sys,json,base64,subprocess,io,numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
import render
ep,W=sys.argv[1],sys.argv[2]; ins=[tuple(map(int,x.split(':'))) for x in sys.argv[3].split(',') if ':' in x]; again={int(x) for x in sys.argv[3].split(',') if ':' not in x}; isnew=lambda s:any(a<=s<a+n for a,n in ins); toold=lambda s:s-sum(n for a,n in ins if a<=s)
S=[];c=[]
for w in json.load(open(W+'/old/words.json')):
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c=[]
subprocess.run([render.os.environ.get('ESBUILD','esbuild'),ep,'--bundle','--format=iife',f'--outfile={W}/bundle.js','--log-level=error'],check=True)
w,h=1080,1920; rd=subprocess.Popen(['ffmpeg','-loglevel','error','-i',W+'/old/silent.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); wr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-i',W+'/mix.wav','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',W+'/out.mp4'],stdin=subprocess.PIPE)
cur=-1;buf=None;made=0
with sync_playwright() as pw:
    p,d=render.page(pw); sh=p.evaluate('starts()'); old0=lambda s:0 if s==0 else S[s][0]['start']-.05
    for i in range(round(d*30)):
        V=i/30; k=[x for x in sh if V<x[2]][0]; s,t0,_=k
        if isnew(s) or s in again: f=base64.b64decode(p.evaluate(f'frame({i})').split(',')[1]); wr.stdin.write(np.asarray(Image.open(io.BytesIO(f)).convert('RGB')).tobytes()); made+=1; continue
        o=old0(toold(s)); j=max(int(np.ceil(o*30-1e-6)),round((o+V-t0)*30)); nx=[x[0] for x in sh if x[0]>s]
        if nx:
            nn=toold(nx[0]) if not isnew(nx[0]) else toold(s)+(1 if s!=12 else 2); 
            if nn<len(S): j=min(j,int(np.ceil(old0(nn)*30-1e-6))-1)
        while cur<j:
            b=rd.stdout.read(w*h*3)
            if len(b)<w*h*3: break
            buf=b;cur+=1
        wr.stdin.write(buf)
        if i%300==0: print(i,flush=True)
wr.stdin.close();wr.wait();rd.kill();print('DONE new frames',made)
