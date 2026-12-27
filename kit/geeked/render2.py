"""python3 render2.py EPISODE.js   (inside the work folder) Films in pieces of 90 frames; start it again after a stop and it goes on where it was."""
import sys,os,subprocess,base64,json,time
from multiprocessing import Process
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.'); import render
ep=sys.argv[1]; C=90; os.makedirs('ch',exist_ok=True)
def work(k):
    with sync_playwright() as pw:
        p,d=render.page(pw); N=round(d*30); n=-(-N//C); open('ch/n','w').write(str(n))
        for c in (range(n) if k==0 else range(n-1,-1,-1)):
            o=f'ch/{c:03}.mp4'; l=f'ch/{c:03}.lock'
            if os.path.exists(o): continue
            try: os.close(os.open(l,os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=in_range=pc:out_range=tv','-threads','1','-f','mp4',o+'.t'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
            for i in range(c*C,min(N,(c+1)*C)): f.stdin.write(base64.b64decode(p.evaluate(f'frame({i})').split(',')[1]))
            f.stdin.close(); f.wait(); os.rename(o+'.t',o); print(k,c,n,time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':
    [os.remove('ch/'+x) for x in os.listdir('ch') if x.endswith(('.lock','.t'))]
    subprocess.run([os.environ['ESBUILD'],ep,'--bundle','--format=iife','--outfile=./bundle.js','--log-level=error'],check=True)
    render.work='.'
    P=[Process(target=work,args=(k,)) for k in (0,1)]; [x.start() for x in P]; [x.join() for x in P]
    n=int(open('ch/n').read()); assert all(os.path.exists(f'ch/{c:03}.mp4') for c in range(n))
    open('l.txt','w').write(''.join(f"file 'ch/{c:03}.mp4'\n" for c in range(n))); subprocess.run('ffmpeg -y -loglevel error -f concat -i l.txt -c copy silent.mp4',shell=True,check=True); print('DONE',flush=True)
