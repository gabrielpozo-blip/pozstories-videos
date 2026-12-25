"""python3 series.py dungeon/01.txt out.mp4 [--stills] [--milo=recording.mp3]   One episode text file -> voiced one-minute video.
Line 1:  number | title
Then one line per scene:  place [night-flags: rain tense counter shake] [show=item] | narration (Milo) | cast ; cast
Cast:    who@x[<start_x] [mood] [act] [+item] ["spoken line"]
Voice model files kokoro.onnx and voices.bin sit in $KOKORO (default ../voice)."""
import sys, re, os, json, subprocess, zlib
import numpy as np
import make_video as M
from concurrent.futures import ProcessPoolExecutor
CAST = {
 'poor': dict(player=1, skin='#f2c08d', shirt='#8f8272', pants='#5a5f6e', hair='#4a2c1a', patch=1),
 'milo': dict(player=1, skin='#f2c08d', shirt='#e5403a', pants='#2f4c8f', hair='#4a2c1a'),
 'bo': dict(skin='#d79a6b', shirt='#3d8f5f', pants='#4a3a2c', hair='#e9e4da', hat='#6b4a8f', beard='#e9e4da', apron='#f0dfb8'),
 'vince': dict(skin='#f4d2b0', shirt='#23273a', pants='#171a28', hair='#e8c24a', suit=1),
 'nia': dict(skin='#8d5a3b', shirt='#f2a72e', pants='#5b3f8f', hair='#241812', long=1, apron='#fff3df'),
 'guard': dict(skin='#c99a74', shirt='#8792a6', pants='#5b6475', hair='#8792a6', plain=1, hat='#6d778b'),
 'mags': dict(skin='#b9805a', shirt='#7a4fa0', pants='#3d2f52', hair='#b8452f', long=1, apron='#e9d9a8'),
 'rattle': dict(skin='#ece8da', shirt='#ece8da', pants='#cfcab8', hair='#d9d4c4', ribs=1),
 'slime': dict(skin='#2a2036', slime=1, eyes=(1, .2, .12)),
 'gate': dict(skin='#6b6f7d', shirt='#4b4f5d', pants='#363a47', hair='#2b2e39', horns='#d8c9a0', plain=1, size=1.35, eyes=(1, .35, .1)),
 'kid': dict(skin='#e0ac7c', shirt='#e08a3c', pants='#4a5568', hair='#2a1c14', plain=1, size=.72),
 'chicken': dict(skin='#ffffff', chicken=1),
 'ren': dict(player=1, skin='#c98f63', shirt='#2f6fd0', pants='#23283a', hair='#17131a', plain=1),
 'sky': dict(player=1, skin='#f3cfae', shirt='#7a3fb0', pants='#2c2440', hair='#e8e4f2', long=1, plain=1),
 'a': dict(skin='#e0ac7c', shirt='#4fb3bf', pants='#39424e', hair='#8a3b1e'),
 'b': dict(skin='#6f4630', shirt='#9b6bd3', pants='#2f3b52', hair='#15110f'),
}
VOICE = dict(ren='am_michael', sky='af_bella', guard='am_onyx', mags='bf_emma', rattle='am_fenrir', slime='am_puck', gate='bm_lewis', kid='af_sky', milo='am_puck', poor='am_puck', bo='bm_george', vince='am_onyx', nia='af_heart', a='af_bella', b='am_michael')
SPEED = dict(ren=1.08, sky=1.08, guard=1.0, mags=1.05, rattle=1.12, slime=1, gate=.85, kid=1.1, milo=1.08, poor=1.12, bo=.98, vince=1.0, nia=1.08, a=1.1, b=1.1)
MOODS = {'sad', 'happy', 'shock', 'calm', 'scared', 'angry', 'blank'}; ACTS = {'run', 'idle', 'talk', 'give', 'cheer', 'jump', 'shake'}

def use_style(name):
    """Line 1 'number | title | style_x' draws the story with style_x.py (CAST, VOICE, SPEED, background, draw, render_scene, soundtrack) instead of Milo's look."""
    global M, CAST, VOICE, SPEED
    import importlib; M = importlib.import_module(name); CAST, VOICE, SPEED = M.CAST, M.VOICE, M.SPEED

def parse(path):
    if '+' in path:  # 'dungeon/03.txt+dungeon/04.txt@3' joins files into one episode numbered 3
        files, num = path.split('@'); S = [parse(f) for f in files.split('+')]; sc = [s for x in S for s in x['scenes']]
        for s in sc: s['badge'] = f'Episode {num}' if num.isdigit() else num  # '@The Title' shows the title: used for the full story
        return dict(title=S[0]['title'], num=num, cast=CAST, scenes=sc, counts=[len(x['scenes']) for x in S])
    L = [l.strip() for l in open(path) if l.strip() and not l.startswith('#')]; num, title, *style = [p.strip() for p in L[0].split('|')]; scenes = []
    if style: use_style(style[0])
    for l in L[1:]:
        place, cap, cast = [p.strip() for p in l.split('|')]; tone = re.match(r'\[[^\]]*\]\s*', cap); cap = cap[tone.end():] if tone else cap; p = place.split(); sc = dict(place=p[0], caption=cap, tone=tone[0].strip() if tone else '', cast=[], badge=f'Episode {num}' if num.isdigit() else num, tags=True)
        for f in p[1:]:
            if f.startswith('show='): sc['show'] = f[5:]
            elif f.startswith('close='): sc['close'] = int(f[6:])
            elif f.startswith('panel='): sc['panel'] = f[6:].replace('_', ' ')
            else: sc[f] = True
        for c in filter(None, (x.strip() for x in re.split(r';(?=(?:[^"]*"[^"]*")*[^"]*$)', cast))):
            say = re.search(r'"(.+)"', c); toks = re.sub(r'".*"', '', c).split(); m = re.match(r'(\w+)@(-?\d+)(?:<(-?\d+))?$', toks[0]); x = int(m[2]); d = dict(who=m[1], x=x, face=1 if x < 540 else -1)
            if m[3]: d['from'] = int(m[3])
            for t in toks[1:]:
                if t[0] == '+': d['hold'] = t[1:]
                elif t in MOODS: d['mood'] = t
                elif t in ACTS: d['act'] = t
                elif t.startswith('then:') and t[5:] in MOODS: d['then'] = t[5:]
                else: raise SystemExit(f'unknown word {t!r} in: {l}')
            if say: d['says'] = say[1]
            sc['cast'].append(d)
        scenes.append(sc)
    if any('tags' in l.split('|')[0].split() for l in L[1:]):  # tags only where asked, to save a reveal
        for sc, l in zip(scenes, L[1:]): sc['tags'] = 'tags' in l.split('|')[0].split()
    return dict(title=title, num=num, cast=CAST, scenes=scenes)

def tidy(c, tempo=float(os.environ.get('TEMPO', 1.1))):
    """Even out loudness, shorten long breaths inside a line, and pick up the pace a little."""
    f = f'silenceremove=stop_periods=-1:stop_duration=0.34:stop_threshold=-38dB,atempo={tempo},highpass=f=70,acompressor=threshold=-24dB:ratio=3.5:attack=5:release=90:makeup=2'
    y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-af', f, '-f', 'f32le', '-'], input=(c / np.abs(c).max() * .8).astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout, dtype=np.float32).copy()
    r = np.sqrt((y ** 2).mean()); y = np.tanh(y * .17 / r * .95); y[-600:] *= np.linspace(1, 0, 600); return y * min(1, .92 / np.abs(y).max())

def load_milo(path, n):
    """One recording of all of Milo's lines -> n clips, cut at the n-1 longest silences."""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32); hop = 441; out = []; cuts = path + '.cuts.json'
    if os.path.exists(cuts): c = json.load(open(cuts)); st = [int(a * 100) for a, b in c]; en = [int(b * 100) for a, b in c]
    else:
        e = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x) - hop, hop)]); loud = np.where(e > .03 * e.max())[0]
        gaps = [(b - a, a, b) for a, b in zip(loud[:-1], loud[1:])]; cut = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1]); st = [loud[0]] + [g[2] for g in cut]; en = [g[1] for g in cut] + [loud[-1]]
    for a, b in zip(st, en): c = x[max(0, a * hop - 1500):(b + 1) * hop + 3500].copy(); out.append(tidy(c))
    return out

def lips(a, SR=44100):
    """loudness of a clip, 30 values a second from 0 to 1: opens and closes the mouth"""
    n = SR // 30; e = np.array([np.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, max(1, len(a) - n), n)]); e = e / max(1e-6, np.percentile(e, 92)); e = np.where(e < .16, 0, e); return [float(v) for v in np.clip(np.convolve(e, (.25, .5, .25), 'same'), 0, 1)]

def cast_lines(path):
    """json {spoken line: [mp3 beside the json, start, end]} -> clips"""
    out = {}
    for t, (f, a, b) in json.load(open(path)).items():
        x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(os.path.dirname(path), f), '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, dtype=np.float32); out[t] = tidy(x, 1.1)
    return out

def speak(story, milo=None, cast=None):
    from kokoro_onnx import Kokoro
    d = os.environ.get('KOKORO', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../voice')); k = Kokoro(f'{d}/kokoro.onnx', f'{d}/voices.bin'); SR = 44100
    def tts(who, text):
        a, sr = k.create(text, voice=VOICE[who], speed=SPEED[who]); a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a); return a / np.abs(a).max() * .8
    clips = []; said = cast_lines(cast) if cast else {}
    lines = [c for f, n in zip(milo.split('+'), story.get('counts', [len(story['scenes'])])) for c in load_milo(f, n)] if milo else None
    for q, sc in enumerate(story['scenes']):
        a = lines[q] if lines else tts('milo', sc['caption']); sc['lips'] = lips(a); at = .12; end = at + len(a) / SR; sc['rate'] = len(sc['caption'].split()) / (end - .1); cl = [(at, a)]
        for c in sc['cast']:
            if c.get('says'): b = said[c['says']] if c['says'] in said else tts(c['who'], c['says']); c['lips'] = lips(b); c['says_at'] = end + .12; end = c['says_at'] + len(b) / SR; c['says_end'] = end; cl.append((c['says_at'], b))
        sc['seconds'] = end + (1.45 if sc.get('knock') else .28); clips.append(cl)
    pad = max(0, float(os.environ.get('MIN', 121)) - sum(s['seconds'] for s in story['scenes'])) / len(clips); t = 0; out = np.zeros(int(900 * SR))
    for sc, cl in zip(story['scenes'], clips):
        sc['seconds'] = round((sc['seconds'] + pad) * M.FPS) / M.FPS
        for at, a in cl: i = int((t + at) * SR); out[i:i + len(a)] += a
        t += sc['seconds']
    print("TOO LONG for YouTube Shorts: cut scenes until it is under 179s") if t > 179 else None; print(f"episode {story['num']}: {t:.1f}s, {len(clips)} scenes, {pad:.2f}s pause added per scene"); return out[:int(t * SR)]

if __name__ == '__main__':
    story = parse(sys.argv[1])
    if '--voice' in sys.argv: print('\n\n'.join((s['tone'] + ' ' + s['caption']).strip() + (' [long pause]' if s is not story['scenes'][-1] else '') for s in story['scenes'])); sys.exit()
    out = sys.argv[2]; w = out + '.parts'; os.makedirs(w, exist_ok=True)
    if '--stills' in sys.argv:
        for i, s in enumerate(story['scenes']):
            s['seconds'] = 5; s['lips'] = [.8] * 60
            for c in s['cast']: c['says_at'], c['says_end'], c['lips'] = 3, 9, [.8] * 99
            M.draw(s, CAST, M.background(s['place']), 4.6, i).write_to_png(f'{w}/{i:02}.png')
        sys.exit()
    milo = next((a[7:] for a in sys.argv if a.startswith('--milo=')), None); voice = speak(story, milo, next((a[7:] for a in sys.argv if a.startswith('--cast=')), None))
    with ProcessPoolExecutor() as ex: parts = list(ex.map(M.render_scene, [(story, i, f'{w}/{i:02}.mp4') for i in range(len(story['scenes']))]))
    open(f'{w}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts)); M.soundtrack(story, f'{w}/a.wav', voice)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{w}/list.txt', '-i', f'{w}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
