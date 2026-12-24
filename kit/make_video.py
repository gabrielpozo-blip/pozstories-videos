"""Block-world story video maker.  python3 make_video.py story.json out.mp4 [--stills]
Needs: ffmpeg, pip install cairocffi numpy.  Every look and character here is original artwork."""
import sys, json, math, random, subprocess, os, wave
from concurrent.futures import ProcessPoolExecutor
import cairocffi as C
import numpy as np

W, H, FPS = 1080, 1920, 30
FLOOR = 1430
FONT = 'Poppins'

def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
def shade(h, k): return tuple(min(1, max(0, v * k)) for v in rgb(h))
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x): x = min(1, max(0, x)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2

def block(g, x, y, w, h, col, d=18):
    """A box seen slightly from the upper right: front, top and side."""
    g.set_source_rgb(*rgb(col)); g.rectangle(x, y, w, h); g.fill()
    g.set_source_rgb(*shade(col, 1.22)); g.move_to(x, y); g.line_to(x + d, y - d); g.line_to(x + w + d, y - d); g.line_to(x + w, y); g.fill()
    g.set_source_rgb(*shade(col, .7)); g.move_to(x + w, y); g.line_to(x + w + d, y - d); g.line_to(x + w + d, y + h - d); g.line_to(x + w, y + h); g.fill()

def rrect(g, x, y, w, h, r):
    g.new_sub_path()
    for cx, cy, a in ((x+w-r, y+r, -.5), (x+w-r, y+h-r, 0), (x+r, y+h-r, .5), (x+r, y+r, 1)): g.arc(cx, cy, r, a*math.pi, (a+.5)*math.pi)
    g.close_path()

def item(g, kind, x, y, s=1):
    g.save(); g.translate(x, y); g.scale(s, s)
    if kind == 'fish':
        g.set_source_rgb(*rgb('#3fa7e0')); g.move_to(-62, 0); g.curve_to(-30, -46, 30, -46, 50, 0); g.curve_to(30, 46, -30, 46, -62, 0); g.fill()
        g.set_source_rgb(*rgb('#2a7fb5')); g.move_to(44, 0); g.line_to(88, -36); g.line_to(88, 36); g.fill()
        g.set_source_rgb(1, 1, 1); g.arc(-34, -8, 10, 0, 7); g.fill(); g.set_source_rgb(0, 0, 0); g.arc(-36, -8, 5, 0, 7); g.fill()
    elif kind == 'key':
        g.set_source_rgb(*rgb('#ffc928')); g.set_line_width(18); g.arc(-34, 0, 26, 0, 7); g.stroke(); g.rectangle(-8, -9, 92, 18); g.rectangle(46, 0, 14, 34); g.rectangle(70, 0, 14, 28); g.fill()
    elif kind == 'sword':
        g.rotate(-.5); g.set_source_rgb(*rgb('#dfe8f2')); g.rectangle(-11, -150, 22, 140); g.fill(); g.set_source_rgb(*rgb('#7a4a24')); g.rectangle(-34, -14, 68, 16); g.rectangle(-9, 0, 18, 44); g.fill()
    elif kind in ('bread', 'sandwich'):
        for k in ((0,) if kind == 'bread' else (30, -26)): g.set_source_rgb(*rgb('#d9964a')); rrect(g, -72, -28 + k, 144, 50, 24); g.fill(); g.set_source_rgb(*rgb('#f4cd8b')); [g.rectangle(q, -18 + k, 12, 22) for q in (-40, -6, 28)]; g.fill()
        if kind == 'sandwich': g.set_source_rgb(*rgb('#6cc24a')); g.rectangle(-78, 10, 156, 12); g.fill(); g.set_source_rgb(*rgb('#3fa7e0')); g.rectangle(-70, 0, 140, 12); g.fill()
    elif kind == 'ring':
        g.set_source_rgb(*rgb('#ffc928')); g.set_line_width(14); g.arc(0, 14, 40, 0, 7); g.stroke(); g.set_source_rgb(*rgb('#59e0ff')); g.move_to(0, -10); g.line_to(-28, -42); g.line_to(-14, -60); g.line_to(14, -60); g.line_to(28, -42); g.fill()
    elif kind == 'broom':
        g.set_source_rgb(*rgb('#9a6533')); g.rectangle(-8, -170, 16, 260); g.fill(); g.set_source_rgb(*rgb('#e8c25a')); g.move_to(-20, 80); g.line_to(20, 80); g.line_to(48, 160); g.line_to(-48, 160); g.fill()
    elif kind == 'torch':
        g.set_source_rgb(*rgb('#7a4a24')); g.rectangle(-10, -40, 20, 100); g.fill(); g.set_source_rgb(*rgb('#ff8a2a')); g.arc(0, -62, 32, 0, 7); g.fill(); g.set_source_rgb(*rgb('#fff0a0')); g.arc(0, -56, 16, 0, 7); g.fill()
    elif kind == 'stick': g.set_source_rgb(*rgb('#8a5a30')); g.rotate(-.4); g.rectangle(-9, -120, 18, 160); g.fill(); g.rectangle(0, -70, 40, 12); g.fill()
    elif kind == 'potion':
        g.set_source_rgb(*rgb('#d8f3ff')); g.rectangle(-14, -62, 28, 40); g.fill(); g.set_source_rgb(*rgb('#ff4d6d')); g.arc(0, 10, 42, 0, 7); g.fill(); g.set_source_rgb(*rgb('#8a5a30')); g.rectangle(-18, -76, 36, 18); g.fill()
    elif kind == 'heart': g.set_source_rgb(*rgb('#ff3b52')); [g.rectangle(*q) for q in ((-60, -40, 50, 50), (10, -40, 50, 50), (-60, -10, 120, 30), (-40, 20, 80, 22), (-20, 42, 40, 22))]; g.fill()
    elif kind == 'coin':
        g.set_source_rgb(*rgb('#ffc928')); g.arc(0, 0, 40, 0, 7); g.fill(); g.set_source_rgb(*rgb('#d99a00')); g.set_line_width(8); g.arc(0, 0, 28, 0, 7); g.stroke()
    g.restore()

def drop(g, x, y, k, col):
    g.set_source_rgba(*rgb(col), .95); g.move_to(x, y - 20 * k); g.curve_to(x + 16 * k, y, x + 12 * k, y + 14 * k, x, y + 14 * k); g.curve_to(x - 12 * k, y + 14 * k, x - 16 * k, y, x, y - 20 * k); g.fill()

def still_face(g, hy, look, mood, act, t, face):
    """NPC: painted-on dots, never blinks. 'blank' is when the light comes on behind the eyes."""
    ox = 10 * face; ink = look.get('eyes', (.09, .08, .14)); talking = act == 'talk' and math.sin(t * 18) > 0
    g.set_line_width(10); g.set_line_cap(C.LINE_CAP_ROUND)
    for ex in (-36, 36):
        if mood == 'blank':
            for rad, a in ((44, .18), (30, .35), (17, 1)): g.set_source_rgba(.85, .97, 1, a); g.arc(ex + ox, hy + 66, rad, 0, 7); g.fill()
        else:
            g.set_source_rgb(*ink); g.arc(ex + ox, hy + 66, 17 if mood == 'shock' else 13, 0, 7); g.fill()
            if mood in ('sad', 'shock'): k = 1 if ex < 0 else -1; g.move_to(ex + ox - 16, hy + 36 + 7 * k); g.line_to(ex + ox + 16, hy + 36 - 7 * k); g.stroke()
    g.set_source_rgb(*ink); my = hy + 112
    if talking or mood == 'shock': g.arc(ox, my + 6, 15, 0, 7); g.fill()
    elif mood == 'blank': g.save(); g.translate(ox, my - 12); g.scale(1, .55); g.arc(0, 0, 52, .05, math.pi - .05); g.close_path(); g.restore(); g.set_source_rgb(.05, .02, .05); g.fill(); g.set_source_rgb(.95, .93, .85); [g.rectangle(ox - 42 + 14 * k, my - 9, 11, 9) for k in range(6)]; g.fill()
    elif mood == 'happy': g.arc(ox, my - 12, 28, .3, math.pi - .3); g.stroke()
    elif mood == 'sad': g.arc(ox, my + 22, 24, math.pi * 1.15, math.pi * 1.85); g.stroke()
    else: g.move_to(ox - 18, my); g.line_to(ox + 18, my); g.stroke()

def alive_face(g, hy, mood, act, t, face):
    ink = (.09, .07, .13); ox = 10 * face; g.set_line_cap(C.LINE_CAP_ROUND); fear = mood in ('scared', 'shock')
    if mood == 'scared': g.set_source_rgba(.75, .85, 1, .3); g.rectangle(-84, hy + 24, 168, 136); g.fill()
    if mood == 'angry': g.set_source_rgba(1, .15, .1, .2 + .08 * math.sin(t * 9)); g.rectangle(-84, hy + 24, 168, 136); g.fill()
    if mood in ('sad', 'happy'):
        g.set_source_rgba(1, .35, .35, .3)
        for ex in (-60, 60): g.arc(ex + ox * .6, hy + 100, 15, 0, 7); g.fill()
    opening = min(1, t * 7); rh = {'shock': 29, 'scared': 27, 'sad': 17, 'angry': 15, 'happy': 22}.get(mood, 21) * (.35 + .65 * opening if fear else 1)
    blink = (t * .8 + .4) % (1.7 if mood in ('sad', 'scared') else 2.6) < .13
    # eyes dart when afraid, sink when sad, drift when calm
    dx = (math.copysign(8, math.sin(t * 5.3)) if mood == 'scared' else 3 * math.sin(t * 1.4) + 4 * face); dy = 7 if mood == 'sad' else -1 if mood == 'shock' else 2 * math.sin(t * .9); pr = {'shock': 7, 'scared': 8}.get(mood, 12)
    for ex in (-38, 38):
        cx, cy = ex + ox, hy + 68
        if blink or (mood == 'happy' and act in ('cheer', 'jump')):
            g.set_source_rgb(*ink); g.set_line_width(9)
            if mood == 'happy': g.arc(cx, cy + 6, 17, math.pi, 0)
            else: g.move_to(cx - 18, cy); g.line_to(cx + 18, cy)
            g.stroke(); continue
        g.save(); g.translate(cx, cy); g.scale(22, rh); g.arc(0, 0, 1, 0, 7); g.restore(); g.set_source_rgb(1, 1, 1); g.fill_preserve(); g.set_source_rgb(*ink); g.set_line_width(4); g.stroke()
        g.arc(cx + dx, cy + dy, pr, 0, 7); g.fill(); g.set_source_rgb(1, 1, 1); g.arc(cx + dx + 4, cy + dy - 4, 3.5, 0, 7); g.fill()
        if mood == 'sad': g.set_source_rgba(.55, .8, 1, .75); g.save(); g.translate(cx, cy + rh - 3); g.scale(18, 5); g.arc(0, 0, 1, 0, 7); g.restore(); g.fill()
    q = 1.5 * math.sin(t * 13) if mood in ('sad', 'scared') else 0; g.set_source_rgb(*ink); g.set_line_width(10)
    tilt, lift = {'sad': (11, 34), 'scared': (12, 27), 'shock': (4, 20), 'angry': (-13, 42), 'happy': (3, 28)}.get(mood, (0, 34))
    for ex, k in ((-38, 1), (38, -1)): g.move_to(ex + ox - 20, hy + lift + tilt * k + q); g.line_to(ex + ox + 20, hy + lift - tilt * k + q); g.stroke()
    my = hy + 122; talk = act == 'talk' and math.sin(t * 18) > 0
    if mood == 'shock' or talk: g.save(); g.translate(ox, my + 4); g.scale(17, 21 * (.6 + .4 * opening)); g.arc(0, 0, 1, 0, 7); g.restore(); g.fill()
    elif mood == 'scared':
        g.set_line_width(8); [g.line_to(ox - 28 + 8 * k, my + (6 if k % 2 else -4) + 2 * math.sin(t * 30 + k)) for k in range(8)]; g.stroke()
    elif mood == 'angry': g.rectangle(ox - 28, my - 8, 56, 22); g.fill(); g.set_source_rgb(1, 1, 1); [g.rectangle(ox - 25 + 13 * k, my - 5, 11, 16) for k in range(4)]; g.fill()
    elif mood == 'sad': g.arc(ox + q, my + 22, 23, math.pi * 1.15, math.pi * 1.85); g.stroke()
    elif mood == 'happy': g.arc(ox, my - 14, 27, .2, math.pi - .2); g.close_path(); g.fill()
    else: g.move_to(ox - 15, my); g.line_to(ox + 15, my - 2); g.stroke()
    if mood == 'sad':
        for ex, ph in ((-44, 0), (46, .55)):
            f = (t * .9 + ph) % 1.1
            if f < 1: drop(g, ex + ox, hy + 92 + 120 * f * f, 1, '#6cc6ff')
    if fear:
        for ex, ph in ((-74, .1), (72, .6)):
            f = (t * .8 + ph) % 1.2
            if f < 1: drop(g, ex, hy + 26 + 80 * f, .8, '#9fdcff')

def slime(g, x, look, mood, act, t, face):
    j = abs(math.sin(t * 5)); w = 190 + 26 * (1 - j); h = 150 + 40 * j; y = FLOOR - h - (60 * j if act in ('jump', 'walk') else 0)
    g.set_source_rgba(0, 0, 0, .25); g.save(); g.translate(x, FLOOR); g.scale(1, .16); g.arc(0, 0, 120, 0, 7); g.restore(); g.fill()
    block(g, x - w / 2, y, w, h, look['skin'], 26); g.set_source_rgba(1, 1, 1, .35); g.rectangle(x - w / 2 + 16, y + 16, 40, 18); g.fill()
    g.set_source_rgb(*look.get('eyes', (.06, .1, .08)))
    for ex in (-36, 36): g.arc(x + ex + 8 * face, y + 62, 13, 0, 7); g.fill()
    if not look.get("eyes"): g.set_line_width(9); g.arc(x + 8 * face, y + (74 if mood != 'sad' else 116), 20, *((.3, 2.8) if mood != 'sad' else (3.6, 5.8))); g.stroke()

def chicken(g, x, t):
    j = abs(math.sin(t * 7)); y = FLOOR - 70 * j; g.save(); g.translate(x, y)
    for k in (-60, 50): block(g, k, -110, 26, 110, '#ff9a2e', 8)
    block(g, -170, -420, 330, 320, '#fbf7ee', 34); block(g, -230, -380, 70, 190, '#e9e2d2', 16)
    block(g, 40, -610, 200, 210, '#fbf7ee', 28); block(g, 90, -680, 90, 70, '#e5312f', 16); block(g, 236, -540, 90, 50, '#ffb02e', 12); block(g, 200, -470, 44, 70, '#e5312f', 8)
    g.set_source_rgb(.95, .1, .1); g.arc(170, -540, 20, 0, 7); g.fill(); g.set_source_rgb(0, 0, 0); g.arc(174, -540, 9, 0, 7); g.fill(); g.set_line_width(12); g.move_to(130, -585); g.line_to(205, -560); g.stroke()
    g.rotate(-.5 * j); block(g, -110, -330, 200, 110, '#e9e2d2', 14); g.restore()

def character(g, x, look, mood, act, t, face=1, s=1.0, hold=None):
    if look.get('chicken'): return chicken(g, x, t)
    if look.get('slime'): return slime(g, x, look, mood, act, t, face)
    s = look.get('size', s)
    walk = act == 'walk'
    sw = math.sin(t * 10) * .5 if walk else 0
    bob = abs(math.sin(t * 10)) * 10 if walk else math.sin(t * 2.6) * 4
    if act == 'jump': bob = abs(math.sin(t * 6)) * 90
    shake = math.sin(t * 45) * 4 if act == 'shake' or (look.get('player') and mood == 'scared') else 0
    if look.get('player') and not walk and act != 'jump': bob = {'scared': 7 * abs(math.sin(t * 6.5)), 'sad': 5 * abs(math.sin(t * 4)), 'shock': 34 * max(0, 1 - t * 4) * math.sin(min(1, t * 4) * 3.1) + 4 * math.sin(t * 5), 'angry': 6 * abs(math.sin(t * 7))}.get(mood, bob)
    elif not look.get('player') and act not in ('jump', 'walk'): bob = 0
    g.save(); g.translate(x + shake, FLOOR);
    g.set_source_rgba(0, 0, 0, .25); g.save(); g.scale(1, .16); g.arc(8, 0, 130 * s, 0, 7); g.restore(); g.fill()
    g.scale(s, s); skin, shirt, pants, hair = look['skin'], look['shirt'], look['pants'], look['hair']
    for i, sx in enumerate((-72, 4)):
        g.save(); g.translate(sx + 34, -150 - bob * .4); g.rotate(sw * (1 if i else -1)); block(g, -34, 0, 68, 150 + (0 if act == 'jump' else bob * .4), pants, 14); g.restore()
    g.translate(0, -bob)
    if look.get('long'): block(g, -100, -510, 200, 250, hair, 18)
    def arm(side):
        a = -sw * side
        if act == 'give' and side == face: a = -1.35 * side
        if act == 'cheer' or act == 'jump': a = (-2.7 + math.sin(t * 12) * .2) * side
        if act == 'talk' and side == face: a = (-.6 + math.sin(t * 7) * .25) * side
        g.save(); g.translate(side * 106 , -322); g.rotate(a); block(g, -30, 0, 60, 92, shirt, 12); block(g, -30, 92, 60, 76, skin, 12)
        if hold and side == face: item(g, hold, 0, 196, .95)
        g.restore()
    arm(-1)
    block(g, -76, -330, 152, 184, shirt, 18)
    if look.get('patch'): g.set_source_rgb(*shade(shirt, .7)); g.rectangle(-46, -290, 40, 40); g.rectangle(14, -220, 34, 34); g.fill()
    elif look.get('ribs'): g.set_source_rgb(.12, .11, .15); [g.rectangle(-54, -306 + 36 * q, 108, 14) for q in range(4)]; g.fill()
    elif look.get('plain'): g.set_source_rgb(*shade(shirt, .75)); g.rectangle(-76, -190, 152, 24); g.fill()
    elif look.get('suit'): g.set_source_rgb(1, 1, 1); g.move_to(-30, -330); g.line_to(30, -330); g.line_to(0, -230); g.fill(); g.set_source_rgb(*rgb('#d92b3a')); g.rectangle(-7, -322, 14, 76); g.fill()
    elif look.get('apron'): block(g, -52, -280, 104, 150, look['apron'], 0)
    else: g.set_source_rgba(1, 1, 1, .85); g.move_to(12, -300); g.line_to(-26, -232); g.line_to(-2, -232); g.line_to(-14, -182); g.line_to(28, -250); g.line_to(4, -250); g.fill()
    arm(1)
    hy = -500; g.save()
    if look.get('player'): g.translate(0, -330); g.rotate({'sad': .07 + .02 * math.sin(t * 4), 'scared': .03 * math.sin(t * 8), 'calm': .025 * math.sin(t * 1.3)}.get(mood, 0) * face); g.translate(0, 330 + (8 if mood == 'sad' else 0))
    block(g, -84, hy, 168, 160, skin, 22); block(g, -90, hy - 26, 180, 50, hair, 24)
    if look.get('hat'): block(g, -112, hy - 34, 224, 24, look['hat'], 26); block(g, -70, hy - 110, 140, 80, look['hat'], 22)
    if look.get('horns'): block(g, -110, hy - 90, 34, 90, look['horns'], 14); block(g, 76, hy - 90, 34, 90, look['horns'], 14)
    if look.get('beard'): block(g, -84, hy + 112, 168, 62, look['beard'], 0)
    if look.get('player') and mood != 'blank': alive_face(g, hy, mood, act, t, face)
    else: still_face(g, hy, look, mood, act, t, face)
    g.restore(); g.restore()

def sky(g, a, b):
    p = C.LinearGradient(0, 0, 0, FLOOR); p.add_color_stop_rgb(0, *rgb(a)); p.add_color_stop_rgb(1, *rgb(b)); g.set_source(p); g.paint()
def ground(g, top, side, seed):
    r = random.Random(seed); n = 120
    for row in range(5):
        for i in range(-1, 10):
            c = top if row == 0 else side; k = r.uniform(.93, 1.07); g.set_source_rgb(*shade(c, k * (1 - row * .05))); g.rectangle(i * n + (row % 2) * 0, FLOOR - 50 + row * n, n + 1, n + 1); g.fill()
def tree(g, x, y, s, leaf):
    g.save(); g.translate(x, y); g.scale(s, s); block(g, -26, -170, 52, 170, '#7a5230', 14); block(g, -120, -330, 240, 170, leaf, 26); block(g, -76, -430, 152, 100, leaf, 24); g.restore()
def house(g, x, y, wall, roof, lit=False):
    block(g, x, y - 400, 480, 400, wall, 40)
    for i in range(4): block(g, x - 50 + i * 55, y - 450 - i * 52, 580 - i * 110, 54, roof, 40)
    block(g, x + 180, y - 230, 120, 230, '#6d4426', 6); w = '#ffe58a' if lit else '#a9dcf5'
    for wx in (45, 345): block(g, x + wx, y - 300, 95, 95, w, 6)

def background(kind):
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); r = random.Random(kind)
    if kind == 'shop':
        g.set_source_rgb(*rgb('#8a5a35')); g.paint()
        for row in range(24):
            for i in range(-1, 6): g.set_source_rgb(*shade('#a06a3e', r.uniform(.9, 1.06))); g.rectangle(i * 230 + (row % 2) * 115, row * 62, 226, 58); g.fill()
        for sy in (800, 1010):
            block(g, 60, sy, 960, 26, '#5f3b20', 24)
            for i in range(8):
                c = r.choice(['#e5533d', '#4fb3bf', '#f2b632', '#7bc043', '#9b6bd3']); h = r.randint(60, 120); block(g, 95 + i * 115, sy - h, 66, h, c, 14)
        ground(g, '#c79a63', '#b0844f', 1)
        for lx in (220, 860): g.set_source_rgb(.2, .13, .08); g.rectangle(lx - 4, 0, 8, 600); g.fill(); block(g, lx - 42, 600, 84, 76, '#ffe07a', 16)
    elif kind == 'dark':
        g.set_source_rgb(.02, .02, .04); g.paint()
    elif kind in ('cell', 'hall', 'lava', 'cave'):
        base, lit = {'cell': ('#20232e', '#2f3442'), 'hall': ('#241e1c', '#362d28'), 'lava': ('#241214', '#3a1a1c'), 'cave': ('#0f1f26', '#183039')}[kind]
        g.set_source_rgb(*shade(base, .6)); g.paint()
        for row in range(17):
            for i in range(-1, 8): g.set_source_rgb(*shade(lit, r.uniform(.82, 1.05))); g.rectangle(i * 170 + (row % 2) * 85, row * 86, 164, 80); g.fill()
        if kind == 'cell':
            block(g, 620, FLOOR - 620, 330, 570, '#1a1e28', 20)
            for q in range(5): block(g, 640 + q * 66, FLOOR - 620, 20, 570, '#7d879b', 8)
        if kind == 'hall':
            block(g, 370, FLOOR - 640, 340, 590, '#15110f', 30)
            for x in (40, 890): block(g, x, 560, 130, FLOOR - 600, '#6b5c4e', 26)
        if kind == 'cave':
            for q in range(9): x = q * 130 - 20; h = r.randint(90, 260); g.set_source_rgb(*shade(base, .8)); g.move_to(x, 0); g.line_to(x + 120, 0); g.line_to(x + 60, 420 + h); g.fill()
            for q in range(7): x = 40 + q * 150; h = r.randint(70, 200); block(g, x + 26, FLOOR - 50 - h, 24, h, '#d8e8d8', 6); block(g, x - 10, FLOOR - 90 - h, 100, 46, r.choice(['#35d6c0', '#6f8cff', '#b46cff']), 16)
        if kind == 'lava':
            block(g, 300, FLOOR - 760, 480, 720, '#2b171b', 40); [block(g, x, FLOOR - 900, 60, 860, '#5c3033', 20) for x in (230, 790)]
        if kind != 'cave':
            for x in (190, 850) if kind != 'cell' else (300,):
                p = C.RadialGradient(x, 800, 10, x, 800, 330); c = rgb('#ff9a3c' if kind != 'lava' else '#ff4a2c'); p.add_color_stop_rgba(0, *c, .6); p.add_color_stop_rgba(1, *c, 0); g.set_source(p); g.paint()
                block(g, x - 12, 830, 24, 110, '#6d4426', 6); block(g, x - 26, 780, 52, 52, '#ffb62e', 10); block(g, x - 14, 752, 28, 30, '#fff0a0', 6)
        ground(g, *{'cell': ('#3a3f4d', '#252935'), 'hall': ('#443a32', '#2a231f'), 'lava': ('#ff6a2a', '#5a2622'), 'cave': ('#1d4542', '#122a2e')}[kind], 6)
    elif kind in ('door', 'dawn'):
        p = C.LinearGradient(0, 0, 0, FLOOR); a, b = (((.04, .04, .12), (.16, .13, .32)) if kind == 'door' else ((1, .66, .38), (1, .93, .7))); p.add_color_stop_rgb(0, *a); p.add_color_stop_rgb(1, *b); g.set_source(p); g.paint()
        for i in range(14): h = r.randint(80, 300); g.set_source_rgb(*(shade('#1d1a3a', r.uniform(.9, 1.2)) if kind == 'door' else shade('#d98a55', r.uniform(.95, 1.1)))); g.rectangle(i * 84 - 20, FLOOR - 50 - h, 85, h); g.fill()
        p = C.RadialGradient(540, 960, 60, 540, 960, 640); p.add_color_stop_rgba(0, 1, 1, .9, .95); p.add_color_stop_rgba(1, 1, .95, .7, 0); g.set_source(p); g.paint()
        block(g, 330, FLOOR - 760, 420, 720, '#3a3560' if kind == 'door' else '#8a5a35', 40); g.set_source_rgb(1, 1, .93); g.rectangle(375, FLOOR - 715, 330, 675); g.fill()
        ground(g, *(('#3d3a62', '#25233f') if kind == 'door' else ('#8fc46a', '#7a5a35')), 8)
    elif kind == 'town':
        p = C.LinearGradient(0, 0, 0, FLOOR); p.add_color_stop_rgb(0, .05, .03, .08); p.add_color_stop_rgb(1, .36, .09, .11); g.set_source(p); g.paint()
        p = C.RadialGradient(790, 760, 90, 790, 760, 420); p.add_color_stop_rgba(0, 1, .2, .12, .6); p.add_color_stop_rgba(1, 1, .2, .12, 0); g.set_source(p); g.paint()
        g.set_source_rgb(*rgb('#e8432f')); g.arc(790, 760, 120, 0, 7); g.fill(); g.set_source_rgb(*rgb('#c22f22')); [(g.arc(a, b, c, 0, 7), g.fill()) for a, b, c in ((750, 730, 24), (825, 790, 32), (800, 700, 14))]
        for x, h in ((20, 380), (330, 540), (700, 420)):
            block(g, x, FLOOR - 50 - h, 290, h, '#2f2836', 30); [block(g, x - 26 + k * 48, FLOOR - 94 - h - k * 60, 342 - k * 96, 62, '#1a1520', 30) for k in range(3)]
            for wx in (40, 180): block(g, x + wx, FLOOR - h, 62, 80, '#d8622b' if r.random() < .6 else '#120e18', 6)
            block(g, x + 100, FLOOR - 220, 90, 170, '#150f16', 6)
        for x in (60, 985): block(g, x, FLOOR - 560, 26, 520, '#120d14', 8); [(g.set_source_rgb(.07, .05, .08), g.set_line_width(14), g.move_to(x + 12, FLOOR - q), g.line_to(x + 12 + w, FLOOR - q - 110), g.stroke()) for q, w in ((300, 110), (400, -120), (500, 80))]
        ground(g, '#3d3340', '#251d29', 7)
    elif kind == 'room':
        g.set_source_rgb(*rgb('#5f7fa8')); g.paint()
        for i in range(10): g.set_source_rgb(*shade('#6d8db6', r.uniform(.96, 1.05))); g.rectangle(i * 110, 0, 106, FLOOR); g.fill()
        block(g, 640, 760, 250, 250, '#e8e2d2', 14); g.set_source_rgb(*rgb('#1f2b57')); g.rectangle(660, 780, 210, 210); g.fill(); g.set_source_rgb(1, 1, .8); g.arc(800, 850, 34, 0, 7); g.fill()
        ground(g, '#b98a5a', '#97693f', 3); block(g, 560, FLOOR - 150, 480, 110, '#7a4a28', 40); block(g, 560, FLOOR - 200, 480, 60, '#e5533d', 40); block(g, 900, FLOOR - 250, 130, 60, '#ffffff', 30)
    elif kind in ('street', 'streetday', 'city', 'market'):
        night = kind == 'street'
        sky(g, *{'street': ('#141a3a', '#4a4f86'), 'streetday': ('#4aa8ee', '#d3f1ff'), 'city': ('#5cb4f0', '#e8f7ff'), 'market': ('#ffb04a', '#fff0c4')}[kind])
        cols = ['#2b3160', '#343b70', '#252a54'] if night else ['#8fb3d1', '#a5c3dc', '#7fa3c4'] if kind != 'market' else ['#e6a45f', '#dc9550', '#efb473']
        for i in range(7):
            h = r.randint(420, 760); x = i * 165 - 40; block(g, x, FLOOR - 50 - h, 150, h, r.choice(cols), 16)
            for wy in range(FLOOR - h, FLOOR - 120, 70):
                for wx in (24, 86): g.set_source_rgb(*(rgb('#ffd76a') if night and r.random() < .5 else shade(cols[0], 1.35 if not night else .7))); g.rectangle(x + wx, wy, 38, 40); g.fill()
        if kind == 'city':
            block(g, 330, FLOOR - 950, 420, 910, '#26334f', 44)
            for wy in range(FLOOR - 900, FLOOR - 300, 80):
                for wx in range(360, 720, 90): g.set_source_rgb(*rgb('#79d0ff')); g.rectangle(wx, wy, 62, 48); g.fill()
            block(g, 450, FLOOR - 250, 180, 210, '#c79a2e', 10)
        if kind == 'market':
            for x, c in ((60, '#e5533d'), (590, '#3c7fd0')):
                block(g, x, FLOOR - 220, 420, 180, '#9a6533', 26); [block(g, x + q, FLOOR - 520, 22, 310, '#7a4a28', 6) for q in (10, 388)]
                for k in range(6): block(g, x - 20 + k * 77, FLOOR - 580, 77, 80, c if k % 2 else '#fff6e6', 24)
                for k in range(5): block(g, x + 28 + k * 76, FLOOR - 268, 54, 46, r.choice(['#d9964a', '#e5533d', '#7bc043', '#f2b632']), 12)
        ground(g, '#70737f' if not night else '#454a66', '#4f525e' if not night else '#30344c', 5)
        if night: block(g, 60, FLOOR - 210, 270, 170, '#b98a55', 40); g.set_source_rgb(*shade('#b98a55', .35)); g.rectangle(85, FLOOR - 180, 220, 140); g.fill(); block(g, 930, FLOOR - 640, 20, 600, '#20243f', 6); block(g, 890, FLOOR - 700, 100, 60, '#ffe58a', 14)
    elif kind in ('village', 'ruins', 'home'):
        night = kind == 'ruins'
        sky(g, *{'village': ('#3aa0ec', '#c9efff'), 'ruins': ('#1d2238', '#59617c'), 'home': ('#ff8a4c', '#ffe2a0')}[kind])
        for i in range(6):
            cx, cy = r.randint(-60, 950), r.randint(620, 860); col = '#ffffff' if not night else '#3a4159'
            g.set_source_rgba(*rgb(col), .85); g.rectangle(cx, cy, 230, 50); g.rectangle(cx + 50, cy - 40, 120, 42); g.fill()
        for i in range(12): h = r.randint(120, 330); g.set_source_rgb(*shade({'village': '#79c58c', 'ruins': '#3c4560', 'home': '#d98a55'}[kind], r.uniform(.94, 1.04))); g.rectangle(i * 100 - 20, FLOOR - 50 - h, 101, h); g.fill()
        leaf = '#4a5a55' if night else '#3f9d4c'
        tree(g, 110, FLOOR - 40, .9, leaf); tree(g, 1000, FLOOR - 40, 1.05, leaf)
        if kind == 'village': house(g, 300, FLOOR - 40, '#e8cfa4', '#c8503c')
        if kind == 'home': house(g, 300, FLOOR - 40, '#fff1d6', '#3c7fd0', True); block(g, 455, FLOOR - 400, 170, 100, '#8a5a35', 8); g.set_source_rgb(*rgb('#fff8e6')); g.rectangle(465, FLOOR - 390, 150, 80); g.fill(); item(g, 'fish', 530, FLOOR - 350, .75)
        ground(g, '#59606a' if night else '#62bd4f', '#4b4038' if night else '#8f6239', 2)
        if kind == 'ruins':
            for x, h in ((230, 210), (330, 120), (640, 90), (740, 260)):
                for k in range(h // 60): block(g, x, FLOOR - 95 - k * 60, 88, 58, '#8d7f6c', 20)
            for i in range(9): g.save(); g.translate(r.randint(150, 950), FLOOR - r.randint(0, 40)); g.rotate(r.uniform(-.6, .6)); block(g, 0, -34, 44, 34, '#75685a', 10); g.restore()
    return s

def font(g, size, w=C.FONT_WEIGHT_BOLD): g.select_font_face(FONT, C.FONT_SLANT_NORMAL, w); g.set_font_size(size)
def wrap(g, text, width):
    lines, cur = [], []
    for w in text.split():
        if cur and g.text_extents(' '.join(cur + [w]))[4] > width: lines.append(cur); cur = []
        cur.append(w)
    return lines + [cur]

def caption(g, text, t, rate=4.2):
    font(g, 78); lines = wrap(g, text, 900); y = 325; n = 0; now = int(t * rate)
    for ln in lines:
        x = (W - g.text_extents(' '.join(ln))[4]) / 2
        for w in ln:
            adv = g.text_extents(w + ' ')[4] if False else g.text_extents(w)[4] + 24
            if n <= now:
                k = back((t - n / rate) * 6 + .3); g.save(); g.translate(x + adv / 2, y - 28); g.scale(k, k); g.translate(-adv / 2, 28); g.move_to(0, 0); g.text_path(w)
                g.set_line_join(C.LINE_JOIN_ROUND); g.set_line_width(20); g.set_source_rgb(.07, .06, .12); g.stroke_preserve(); g.set_source_rgb(*(rgb('#ffe03a') if n == now else (1, 1, 1))); g.fill(); g.restore()
            x += adv; n += 1
        y += 98

def badge(g, text):
    font(g, 40); w = g.text_extents(text)[4]; g.set_source_rgb(*rgb('#e5403a')); rrect(g, W/2 - w/2 - 28, 170, w + 56, 64, 32); g.fill(); g.set_source_rgb(1, 1, 1); g.move_to(W/2 - w/2, 216); g.show_text(text)

def tag(g, x, text, player):
    font(g, 34); w = g.text_extents(text)[4]; y = FLOOR + 74; g.set_source_rgba(*(rgb('#23b35f') if player else rgb('#20242f')), .92); rrect(g, x - w/2 - 20, y - 38, w + 40, 54, 14); g.fill(); g.set_source_rgb(1, 1, 1); g.move_to(x - w/2, y); g.show_text(text)
def panel(g, text, t):
    k = back((t - .3) * 4) if t > .3 else 0
    if k <= 0: return
    font(g, 60); L = [' '.join(l) for l in wrap(g, text, 640)]; w = max(g.text_extents(l)[4] for l in L) + 110; h = 84 * len(L) + 60; g.save(); g.translate(W/2, 770); g.scale(k, k)
    g.set_source_rgba(.05, .09, .2, .94); g.rectangle(-w/2, -h/2, w, h); g.fill_preserve(); g.set_source_rgb(*rgb('#49c6ff')); g.set_line_width(8); g.stroke()
    for i, l in enumerate(L): g.move_to(-g.text_extents(l)[4]/2, -h/2 + 92 + i * 84); g.show_text(l)
    g.restore()

def bubble(g, text, x, t, up=0):
    if t < 0: return
    font(g, 50); lines = [' '.join(l) for l in wrap(g, text, 620)]; w = max(g.text_extents(l)[4] for l in lines) + 80; h = 66 * len(lines) + 50
    bx = min(max(x - w / 2, 50), W - w - 130); by = FLOOR - 660 - h - up; k = back(t * 5)
    g.save(); g.translate(x, by + h); g.scale(k, k); g.translate(-x, -by - h)
    g.set_source_rgb(1, 1, 1); rrect(g, bx, by, w, h, 34); g.fill(); g.move_to(x - 28, by + h - 2); g.line_to(x + 28, by + h - 2); g.line_to(x, by + h + 44); g.fill()
    g.set_source_rgb(.09, .08, .14)
    for i, l in enumerate(lines): g.move_to(bx + 40, by + 72 + i * 66); g.show_text(l)
    g.restore()

_vig = None
def gloom(g, t, i):
    global _vig
    for k in range(5):  # fog banks sliding along the floor
        x = ((k * 330 + i * 90 + t * (26 + 9 * k)) % (W + 700)) - 350; y = FLOOR - 30 + 34 * (k % 3); g.save(); g.translate(x, y); g.scale(1, .2); p = C.RadialGradient(0, 0, 10, 0, 0, 360); p.add_color_stop_rgba(0, .55, .58, .7, .22); p.add_color_stop_rgba(1, .55, .58, .7, 0); g.set_source(p); g.arc(0, 0, 360, 0, 7); g.fill(); g.restore()
    r = random.Random(i)
    for k in range(26):  # embers rising
        x, y0, v, sz = r.uniform(0, W), r.uniform(0, H), r.uniform(50, 150), r.uniform(2, 6); y = (y0 - v * t) % H; g.set_source_rgba(1, .45, .15, .35 + .4 * abs(math.sin(t * 3 + k))); g.arc(x + 22 * math.sin(t * 1.3 + k), y, sz, 0, 7); g.fill()
    if _vig is None:
        _vig = C.ImageSurface(C.FORMAT_ARGB32, W, H); v = C.Context(_vig); v.scale(1, H / W); p = C.RadialGradient(W / 2, W * .54, W * .3, W / 2, W * .54, W * .82); p.add_color_stop_rgba(0, 0, 0, .02, 0); p.add_color_stop_rgba(1, 0, 0, .02, .88); v.set_source(p); v.paint()
    g.set_source_surface(_vig); g.paint_with_alpha(.92 + .08 * math.sin(t * 11) * math.sin(t * 4.1))

def draw(scene, cast, bg, t, i):
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); dur = scene['seconds']
    z = 1.04 + .06 * t / dur + (.22 if scene.get('shake') else .1) * max(0, 1 - t * 4) ** 2; g.save()
    if scene.get('close'): z = z * 1.55 + .1 * t / dur; g.translate(W / 2, 1000); g.scale(z, z); g.translate(-min(max(float(scene['close']), W / 2 / z), W - W / 2 / z), -FLOOR + 420)
    else: g.translate(W / 2, FLOOR); g.scale(z, z); g.translate(-W / 2, -FLOOR)
    if scene.get('shake') and t < 1: g.translate(math.sin(t * 70) * 14 * (1 - t), 0)
    g.set_source_surface(bg); g.get_source().set_filter(C.FILTER_BILINEAR); g.paint()
    for c in scene.get('cast', []):
        a, b = c.get('from', c['x']), c['x']; k = min(1, t / 1.4); moving = a != b and k < 1
        character(g, a + (b - a) * k, cast[c['who']], c.get('mood', 'calm'), 'walk' if moving else 'talk' if c.get('says') and c['says_at'] < t < c['says_end'] else c.get('act', 'idle'), t, c.get('face', 1), 1, c.get('hold'))
    if scene.get('counter'): block(g, 560, FLOOR - 150, 620, 190, '#7a4a28', 30); block(g, 535, FLOOR - 180, 660, 36, '#a86a3a', 34)
    g.restore(); gloom(g, t, i)
    if scene.get('rain'):
        r = random.Random(4); g.set_source_rgba(.75, .85, 1, .5); g.set_line_width(4)
        for _ in range(110): x, y, v = r.uniform(0, W + 200), r.uniform(0, H), r.uniform(1500, 2300); yy = (y + v * t) % H; g.move_to(x - yy * .08, yy); g.line_to(x - yy * .08 - 5, yy + 60)
        g.stroke()
        if t % 2.4 < .1: g.set_source_rgba(1, 1, 1, .45); g.paint()
    if scene.get('show'):
        k = back((t - .5) * 3) if t > .5 else 0
        if k > 0:
            g.save(); g.translate(W / 2, 800)
            for q in range(12): g.save(); g.rotate(q * math.pi / 6 + t * .5); g.set_source_rgba(1, .92, .5, .4); g.move_to(0, 0); g.line_to(-34, -250 * k); g.line_to(34, -250 * k); g.fill(); g.restore()
            g.restore(); item(g, scene['show'], W / 2, 800, 2 * k)
    if scene.get('tags') and not scene.get('close') and (t > 1.5 or not any('from' in c for c in scene['cast'])):
        for c in scene['cast']: tag(g, c['x'], 'PLAYER' if cast[c['who']].get('player') else 'NPC', cast[c['who']].get('player'))
    if scene.get('panel'): panel(g, scene['panel'], t)
    for c in scene.get('cast', []):
        if c.get('says'): bubble(g, c['says'], W / 2 if scene.get('close') else c['x'], t - c.get('says_at', .9), 120 if scene.get('close') else 150 if cast[c['who']].get('size', 1) > 1.2 else 0)
    caption(g, scene['caption'], t, scene.get('rate', 4.2))
    if scene.get('badge'): badge(g, scene['badge'])
    if t < .1 and i: g.set_source_rgba(1, 1, 1, .5 * (1 - t / .1)); g.paint()
    return s

def render_scene(a):
    story, i, out = a; sc = story['scenes'][i]; bg = background(sc['place']); tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], stdin=subprocess.PIPE)
    for f in range(round(sc['seconds'] * FPS)): p.stdin.write(bytes(draw(sc, story['cast'], bg, f / FPS, i).get_data()))
    p.stdin.close()
    if p.wait(): raise SystemExit('encode failed')
    os.replace(tmp, out); return out

def soundtrack(story, path, voice=None):
    sr = 44100; total = sum(s['seconds'] for s in story['scenes']); n = int(total * sr); mix = np.zeros(n + sr * 2)
    def note(at, midi, d, vol, kind='pluck'):
        t = np.arange(int(d * sr)) / sr; f = 440 * 2 ** ((midi - 69) / 12)
        w = np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t) + .12*np.sin(6*np.pi*f*t); env = np.exp(-t * (6 if kind == 'pluck' else 2)) * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 60)
        a = int(at * sr)
        if a < n: mix[a:a+len(t)] += (w * env * vol)[:len(mix) - a]
    chords = {'bright': [(60,64,67),(67,71,74),(69,72,76),(65,69,72)], 'dark': [(57,60,64),(53,57,60),(50,53,57),(52,56,59)]}
    r = random.Random(story['title']); t0 = 0; beat = 60 / 76
    tt = np.arange(n) / sr; mix[:n] += (np.sin(2*np.pi*55*tt) + .7*np.sin(2*np.pi*55.4*tt) + .4*np.sin(2*np.pi*82.4*tt)) * (.13 + .04*np.sin(2*np.pi*.11*tt))
    for s in story['scenes']:
        prog = chords['dark']; b = 0
        while b * beat / 2 < s['seconds'] - .05:
            at = t0 + b * beat / 2; ch = prog[(b // 8) % 4]
            if b % 4 == 0: note(at, ch[0] - 24, beat * 1.9, .2, 'bass')
            if b % 2 or r.random() < .55: note(at, r.choice(ch) + 12, .45, .09)
            b += 1
        def thud(at, f, vol, d=12):
            q = np.arange(int(.35 * sr)) / sr; a = int(at * sr); h = np.sin(2*np.pi*(f*q - f*.35*q*q)) * np.exp(-q * d) * vol; h = h[:max(0, len(mix) - a)]; mix[a:a+len(h)] += h
        ln = int(.28 * sr); a = int(max(0, t0 - .1) * sr); wn = np.convolve(np.random.default_rng(int(t0 * 9)).normal(size=ln), np.ones(20) / 20, 'same'); mix[a:a+ln] += wn * np.sin(np.linspace(0, np.pi, ln)) ** 2 * .55
        if s.get('knock'): [thud(t0 + s['seconds'] - 1.25 + k * .3, 130, 2.6, 22) for k in range(3)]
        if any(c.get('mood') == 'scared' for c in s.get('cast', [])):
            b2 = 0
            while b2 < s['seconds'] - .4: thud(t0 + b2, 58, 1.5); thud(t0 + b2 + .2, 50, 1.1); b2 += .78
        # --- sounds that follow what is on screen
        rg = np.random.default_rng(int(t0 * 100) + 7); D = s['seconds']
        def put(at, w): i0 = int(at * sr); w = w[:max(0, len(mix) - i0)]; mix[i0:i0+len(w)] += w
        def hiss(d, smooth, vol, shape): k = int(d * sr); w = np.convolve(rg.normal(size=k), np.ones(smooth) / smooth, 'same') * np.sqrt(smooth); return w * vol * shape(np.linspace(0, 1, k))
        def ring(at, fs, d, vol): q = np.arange(int(d * sr)) / sr; put(at, sum(np.sin(2*np.pi*f*q) * np.exp(-q * (5 + 2*j)) for j, f in enumerate(fs)) * vol)
        fade = lambda u: np.minimum(1, np.minimum(u, 1 - u) * 8)
        if s['place'] in ('town', 'village', 'ruins'): put(t0, hiss(D, 160, .13, lambda u: fade(u) * (.6 + .4 * np.sin(u * 9))))            # wind
        if s['place'] in ('cell', 'cave', 'dark'):
            for k in range(int(D / 1.7) + 1): f = rg.uniform(900, 1500); q = np.arange(int(.12 * sr)) / sr; put(t0 + .5 + k * 1.7, np.sin(2*np.pi*(f*q + 2500*q*q)) * np.exp(-q * 38) * .3)      # water drips
        if s['place'] in ('cell', 'hall', 'lava'):
            for k in range(int(D * 7)): put(t0 + rg.uniform(0, D - .05), hiss(.012, 2, rg.uniform(.05, .22), lambda u: 1 - u))               # torch crackle
        if s['place'] == 'lava': put(t0, hiss(D, 400, .3, fade))                                                                         # lava rumble
        if s.get('panel'): ring(t0 + .3, (880, 1320), .5, .35); ring(t0 + .42, (1174, 1760), .6, .3)                                      # game screen
        if s.get('clang'): ring(t0 + .15, (523, 1410, 2230, 3170), 1.2, .8)
        for c in s.get('cast', []):
            who = story['cast'][c['who']]; stone = who.get('size', 1) > 1.2
            if 'from' in c and not who.get('slime'): [(thud(t0 + .1 + k * .32, 95, .9, 30), put(t0 + .1 + k * .32, hiss(.05, 5, .16, lambda u: 1 - u))) for k in range(4)]  # footsteps
            if stone: [thud(t0 + .2 + k * .9, 42, 2.0, 7) for k in range(max(1, int(D / .9) - 1))]                                      # giant steps
            if who.get('slime') and c.get('act') == 'jump':
                for k in range(int(D / .63)): q = np.arange(int(.22 * sr)) / sr; put(t0 + .1 + k * .63, np.sin(2*np.pi*(150*q + 420*q*q)) * np.exp(-q * 13) * .55)   # squelch
            if c.get('act') == 'give' and c.get('hold') in ('stick', 'sword'): put(t0 + .15, hiss(.22, 6, .5, lambda u: np.sin(u * np.pi) ** 3)); thud(t0 + .36, 110, 2.2, 16)  # swing and hit
            if c.get('act') == 'shake' and c.get('mood') == 'shock': thud(t0 + .3, 120, 2.0, 18); put(t0 + .3, hiss(.09, 3, .4, lambda u: (1 - u) ** 2))                  # smack
            if c.get('mood') == 'blank': q = np.arange(int(min(D, 2.2) * sr)) / sr; put(t0, (np.sin(2*np.pi*466*q) + np.sin(2*np.pi*494*q) + np.sin(2*np.pi*659*q)) * np.sin(np.pi * q / q[-1]) * .13)  # horror strings
        if s.get('shake'):
            q = np.arange(int(.9 * sr)) / sr; a = int(t0 * sr); hit = np.sin(2*np.pi*(70*q - 25*q*q)) * np.exp(-q * 5) * .9; mix[a:a+len(hit)] += hit
        if s.get('show'):
            for k, m in enumerate((57, 60, 64, 69, 72)): note(t0 + .5 + k * .09, m, .6, .13)
        if s.get('rain'):
            ln = int(s['seconds'] * sr); a = int(t0 * sr); noise = np.random.default_rng(1).normal(size=ln); mix[a:a+ln] += np.convolve(noise, np.ones(12) / 12, 'same') * .05
        t0 += s['seconds']
    mix = mix[:n]; mix = np.tanh(mix * .55) * .4
    if voice is not None: mix[:len(voice)] += voice[:n]
    mix[-sr//2:] *= np.linspace(1, 0, sr//2); mix = np.tanh(mix * 1.1) * .9
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())

if __name__ == '__main__':
    story = json.load(open(sys.argv[1])); out = sys.argv[2]; work = out + '.parts'; os.makedirs(work, exist_ok=True)
    if '--stills' in sys.argv:
        for i, sc in enumerate(story['scenes']): draw(sc, story['cast'], background(sc['place']), sc['seconds'] - .6, i).write_to_png(f'{work}/{i:02}.png')
        sys.exit()
    with ProcessPoolExecutor() as ex: parts = list(ex.map(render_scene, [(story, i, f'{work}/{i:02}.mp4') for i in range(len(story['scenes']))]))
    open(f'{work}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts)); soundtrack(story, f'{work}/a.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-i', f'{work}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
