"""python3 render.py EPISODE.js WORK [--stills 1.0,2.8,...]   Films an episode frame by frame. WORK holds words.json and lips.json. Two browsers share the frames."""
import sys, os, json, base64, subprocess, time
from multiprocessing import Process
from playwright.sync_api import sync_playwright
ep, work = sys.argv[1], sys.argv[2]; FPS = 30; here = os.path.dirname(os.path.abspath(__file__)); TEMPO = 1.0   # assemble.py has already set the speed
def page(pw):
    b = pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); p = b.new_page(); p.on('pageerror', lambda e: print('ERR', e)); p.set_content('<body style="font-family:Lilita One">x</body>'); p.add_script_tag(path=f'{work}/bundle.js')
    return p, p.evaluate('([w,l,r]) => window.setup(w,l,r)', [json.load(open(f'{work}/words.json')), json.load(open(f'{work}/lips.json')), json.load(open(f'{work}/ref_words.json')) if os.path.exists(f'{work}/ref_words.json') else None])
def part(k, n):
    with sync_playwright() as pw:
        p, d = page(pw); N = round(d * FPS); a, z = N * k // n, N * (k + 1) // n
        f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv', '-threads', '1', f'{work}/p{k}.mp4'], stdin=subprocess.PIPE); t = time.time()
        for i in range(a, z):
            f.stdin.write(base64.b64decode(p.evaluate(f'frame({i})').split(',')[1]))
            if (i - a) % 60 == 0: print(k, i - a, z - a, round(time.time() - t), flush=True)
        f.stdin.close(); f.wait()
if __name__ == '__main__':
    subprocess.run([os.environ.get('ESBUILD', 'esbuild'), ep, '--bundle', '--format=iife', f'--outfile={work}/bundle.js', '--log-level=error'], check=True)
    if '--stills' in sys.argv:
        with sync_playwright() as pw:
            p, d = page(pw); os.makedirs(f'{work}/st', exist_ok=True)
            for q, s in enumerate(sys.argv[sys.argv.index('--stills') + 1].split(',')): t = time.time(); open(f'{work}/st/{q:02}.jpg', 'wb').write(base64.b64decode(p.evaluate(f'frame({round(float(s) / TEMPO * FPS)})').split(',')[1])); print(s, round(time.time() - t, 2))
        sys.exit()
    ps = [Process(target=part, args=(k, 2)) for k in range(2)]; [p.start() for p in ps]; [p.join() for p in ps]
    open(f'{work}/l.txt', 'w').write("file 'p0.mp4'\nfile 'p1.mp4'\n"); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', f'{work}/l.txt', '-c', 'copy', f'{work}/silent.mp4'], check=True)
    for a, o in [x for x in (('mix.wav', 'out.mp4'), ('mix-nomusic.wav', 'out-nomusic.mp4')) if os.path.exists(f'{work}/{x[0]}')]: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{work}/silent.mp4', '-i', f'{work}/{a}', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{work}/{o}'], check=True)
    print('DONE')
