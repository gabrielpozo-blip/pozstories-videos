"""python3 assemble.py WORK [SPEED] [SECONDS]   raw.mp3 + raw_words.json (Adam, one recording, the huss included) -> voice.wav and words.json in finished-video time.
The voice plays SPEED times as fast, pitch and all, like the famous videos (they measure 170 to 213 Hz; Adam at 1.75 is about 207). The pauses are set so that the video lasts SECONDS."""
import sys, json, subprocess, numpy as np, soundfile as sf
K = sys.argv[1] + '/'; SP = float(sys.argv[2]) if len(sys.argv) > 2 else 1.75; LEN = float(sys.argv[3]) if len(sys.argv) > 3 else 60.; SR = 44100
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',K+'raw.mp3','-ac','1','-af',f'aresample=44100,asetrate={int(44100*SP)},aresample=44100',K+'t.wav'],check=True); v,_ = sf.read(K+'t.wav'); W = json.load(open(K+'raw_words.json'))
sent, cur = [], []
for w in W:
    cur.append(w)
    if w['text'][-1] in '.!?': sent.append(cur); cur = []
# cut in the middle of the pause between two sentences, so that no breath or word end is lost
raw = [(s[0]['start'], s[-1]['end']) for s in sent]; A = [max(0, a-min(.09, (a-raw[i-1][1])/2 if i else .05)) for i,(a,b) in enumerate(raw)]; B = [min(b+.14, (b+raw[i+1][0])/2 if i+1 < len(raw) else b+.3) for i,(a,b) in enumerate(raw)]
tot = sum(b-a for a,b in zip(A,B))/SP; gap = (LEN-.55-tot)/len(sent); print('speech', round(tot,1), 'pause', round(gap,3)); assert gap > -.05, 'too much text for this length'
out = np.zeros(int(SR*(LEN+5))); t = 0; new = []
for s,a,b in zip(sent,A,B):
    seg = v[int(a/SP*SR):int(b/SP*SR)].copy(); n = int(.006*SR); seg[:n] *= np.linspace(0,1,n); seg[-n:] *= np.linspace(1,0,n); i = int(t*SR); out[i:i+len(seg)] += seg
    new += [dict(text=w['text'], start=round(t+(w['start']-a)/SP,3), end=round(t+(w['end']-a)/SP,3)) for w in s]; t += (b-a)/SP + gap
new[-1]['end'] = round(LEN-.1,3); sf.write(K+'voice.wav', out[:int(LEN*SR)]/np.abs(out).max()*.95, SR); json.dump(new, open(K+'words.json','w')); print('seconds', LEN, 'words', len(new), 'per minute while speaking', round(len(new)/tot*60))
