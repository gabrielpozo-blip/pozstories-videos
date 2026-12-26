"""Paper cut-out style for movie-doomsday: layered coloured paper, white cut edges, soft shadows, light, depth and strong feelings. All original artwork."""
import math, random, subprocess, os, wave
import cairocffi as C
import numpy as np
W, H, FPS = 1080, 1920, 30
STEP = 1            # a new drawing for every frame
HOST = 'pop'        # who tells the video: this character's mouth follows the narration (a new style sets D.HOST)
ZOOM = {}; SIZE = {}; MARK = {}  # MARK lifts the ! and anger signs of tall characters; a new style adds the camera zoom and the size of its own characters here
LIP = None          # how far the mouth of the character being drawn is open, 0 to 1
FLOOR = 1450
FONT = 'Lilita One'
pi = math.pi
CAST = {k: dict(kind=k) for k in ('pop', 'gus', 'chip', 'star', 'santa', 'pen', 'clap', 'kid', 'vac')}
VOICE = dict(gus='am_onyx', chip='am_puck', pen='bf_emma', clap='bm_george', star='am_michael', santa='am_fenrir', kid='af_sky', pop='af_bella', vac='am_onyx', milo='af_bella')
SPEED = dict(gus=.98, chip=1.2, pen=1.1, clap=1.05, star=1, santa=1, kid=1.1, pop=1.1, vac=1, milo=1.1)

def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
def shade(h, k): return tuple(min(1, max(0, v * k)) for v in rgb(h))
def back(x): x = min(1, max(0, x)); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def cut(g, col, edge=9, sh=9, a=.28):
    """Fill the current path as a piece of cut paper: soft shadow, white edge, colour."""
    p = g.copy_path()
    if sh:
        g.save(); g.translate(sh * .7, sh); g.new_path(); g.append_path(p); g.set_line_join(C.LINE_JOIN_ROUND); [(g.set_line_width(edge * 2 + q), g.set_source_rgba(.03, .02, .1, a * .5), g.stroke_preserve()) for q in (4, 16)]; g.set_source_rgba(.03, .02, .1, a); g.fill(); g.restore()
    g.new_path(); g.append_path(p); g.set_line_join(C.LINE_JOIN_ROUND)
    if edge: g.set_line_width(edge * 2); g.set_source_rgb(.99, .98, .95); g.stroke_preserve()
    g.set_source_rgb(*(rgb(col) if isinstance(col, str) else col)); x0, y0, x1, y1 = g.path_extents()
    if min(x1 - x0, y1 - y0) < 70 or not edge: g.fill(); return
    g.fill_preserve(); q = C.LinearGradient(x0, y0, x0 + (x1 - x0) * .55, y1); q.add_color_stop_rgba(0, 1, 1, 1, .2); q.add_color_stop_rgba(.45, 1, 1, 1, 0); q.add_color_stop_rgba(.55, .1, 0, .2, 0); q.add_color_stop_rgba(1, .1, 0, .2, .24); g.set_source(q); g.fill()
def rr(g, x, y, w, h, r):
    r = min(r, w / 2, h / 2); g.new_sub_path()
    for cx, cy, a in ((x+w-r, y+r, -.5), (x+w-r, y+h-r, 0), (x+r, y+h-r, .5), (x+r, y+r, 1)): g.arc(cx, cy, r, a*pi, (a+.5)*pi)
    g.close_path()
def poly(g, pts): g.new_sub_path(); [g.line_to(*p) for p in pts]; g.close_path()
def dot(g, x, y, r): g.new_sub_path(); g.arc(x, y, r, 0, 2 * pi); g.close_path()
def oval(g, x, y, a, b): g.save(); g.translate(x, y); g.scale(a, b); g.new_sub_path(); g.arc(0, 0, 1, 0, 2 * pi); g.close_path(); g.restore()
def starp(g, x, y, R, r, n=5, rot=-pi/2): poly(g, [(x + (R if k % 2 == 0 else r) * math.cos(rot + k * pi / n), y + (R if k % 2 == 0 else r) * math.sin(rot + k * pi / n)) for k in range(2 * n)])
def flat(g, col, a=1): g.set_source_rgba(*(rgb(col) if isinstance(col, str) else col), a); g.fill()
def font(g, size): g.select_font_face(FONT, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_NORMAL); g.set_font_size(size)
def text(g, s, x, y, size, col): font(g, size); e = g.text_extents(s); g.set_source_rgb(*rgb(col)); g.move_to(x - e[4] / 2, y); g.show_text(s)

# ---------- faces, arms, legs
def face(g, y, mood, act, t, sp=46, r=30, ink='#1b1430', lid='#ffffff', dirx=1, seed=0):
    blink = (t * .7 + seed * .37) % 2.3 < .12 and mood not in ('shock',)
    rr_ = {'shock': 1.35, 'scared': 1.2, 'sad': .95, 'angry': .95}.get(mood, 1) * r
    look = (math.copysign(9, math.sin(t * 6)) if mood == 'scared' else 7 * dirx, 7 if mood == 'sad' else 0)
    for s in (-1, 1):
        x = s * sp
        if blink or (mood == 'happy' and act in ('cheer', 'jump')):
            g.set_source_rgb(*rgb(ink)); g.set_line_width(10); g.set_line_cap(C.LINE_CAP_ROUND); g.new_path(); g.arc(x, y + 10, r * .7, pi * 1.1, pi * 1.9); g.stroke(); continue
        dot(g, x, y, rr_ + 5); flat(g, ink); dot(g, x, y, rr_); flat(g, '#ffffff')
        p = {'shock': .3, 'scared': .32}.get(mood, .52) * r
        dot(g, x + look[0], y + look[1], p); flat(g, ink); dot(g, x + look[0] + p * .3, y + look[1] - p * .35, p * .3); flat(g, '#ffffff')
        if lid != '#ffffff' or mood == 'sad':   # heavy eyelid
            g.save(); dot(g, x, y, rr_ + 5); g.clip(); g.rectangle(x - 60, y - rr_ - 8, 120, rr_ * (.95 if lid != '#ffffff' and mood not in ('shock', 'angry', 'scared') else .6 if mood == 'sad' else 0)); flat(g, lid if lid != '#ffffff' else '#d8d2ea'); g.restore()
    g.set_source_rgb(*rgb(ink)); g.set_line_width(12); g.set_line_cap(C.LINE_CAP_ROUND)
    tilt, up = {'sad': (13, 24), 'scared': (13, 30), 'shock': (3, 36), 'angry': (-17, 16), 'happy': (3, 28)}.get(mood, (0, 22))
    for s in (-1, 1): g.move_to(s * sp - 22, y - rr_ - up + 14 + tilt * -s); g.line_to(s * sp + 22, y - rr_ - up + 14 + tilt * s); g.stroke()
    m = y + r + 34
    if LIP is not None and LIP > .1:
        o = LIP; a, b = (34, 12 + 36 * o) if mood != 'shock' else (26 + 6 * o, 22 + 34 * o); a *= 1 - .18 * math.sin(t * 17); oval(g, 0, m + 10, a, b); flat(g, ink); g.save(); oval(g, 0, m + 10, a, b); g.clip(); g.rectangle(-a, m + 10 - b - 4, 2 * a, 8 + b * .3); flat(g, '#ffffff'); oval(g, 0, m + 12 + b * .85, a * .7, b * .5); flat(g, '#ff6b7d'); g.restore()
    elif mood == 'shock':
        oval(g, 0, m + 10, 26, 34 if mood == 'shock' else 22); flat(g, ink); oval(g, 0, m + (26 if mood == 'shock' else 18), 15, 10); flat(g, '#ff6b7d')
    elif mood == 'happy': g.new_path(); g.arc(0, m - 10, 38, .08 * pi, .92 * pi); g.close_path(); flat(g, ink); g.save(); g.arc(0, m - 10, 38, .08 * pi, .92 * pi); g.close_path(); g.clip(); oval(g, 0, m + 30, 22, 16); flat(g, '#ff6b7d'); g.restore()
    elif mood == 'scared': g.new_path(); [g.line_to(-36 + 12 * k, m + (8 if (k + int(t * 12)) % 2 else -6)) for k in range(7)]; g.set_line_width(9); g.stroke()
    elif mood == 'angry': rr(g, -34, m - 10, 68, 28, 8); flat(g, ink); [(g.rectangle(-28 + 15 * k, m - 5, 12, 18), flat(g, '#ffffff')) for k in range(4)]
    elif mood == 'sad': g.new_path(); g.arc(0, m + 26, 26, 1.15 * pi, 1.85 * pi); g.stroke()
    else: g.move_to(-20, m + 2); g.line_to(20, m); g.stroke()
    if mood == 'sad' or mood == 'scared':
        f = (t * .9 + seed * .3) % 1.2
        if f < 1: x = -sp - 14 if mood == 'sad' else sp + r + 24; y0 = y + (30 if mood == 'sad' else -40) + 90 * f; g.move_to(x, y0 - 20); g.curve_to(x + 18, y0 + 4, x + 12, y0 + 16, x, y0 + 16); g.curve_to(x - 12, y0 + 16, x - 18, y0 + 4, x, y0 - 20); flat(g, '#5cc8ff')
def limb(g, x0, y0, x1, y1, bend, col, w=20):
    g.set_line_cap(C.LINE_CAP_ROUND); mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    for lw, c in ((w + 14, (.99, .98, .95)), (w, rgb(col))): g.new_path(); g.move_to(x0, y0); g.curve_to(mx, my, mx, my, x1, y1); g.set_line_width(lw); g.set_source_rgb(*c); g.stroke()
def legs(g, h, sp, col, t, walk, shoe):
    for s in (-1, 1):
        k = math.sin(t * 13 + (0 if s > 0 else pi)) if walk else 0; fx = s * sp + 46 * k; fy = -max(0, 34 * math.cos(t * 13 + (0 if s > 0 else pi))) if walk else 0
        limb(g, s * sp, -h - 14, fx, fy - 12, 6 * s, col, 18); oval(g, fx + 10, fy - 10, 34, 18); cut(g, shoe, 6, 5)
def arms(g, x, y, act, mood, t, col, dirx, hold, glove='#ffffff', L=120):
    for s in (-1, 1):
        a = .55 + .06 * math.sin(t * 3)          # angle from straight down
        if act in ('cheer', 'jump'): a = 2.65 + .22 * math.sin(t * 13 + s)
        elif act == 'run': a = 1.2 + .7 * math.sin(t * 13 + s)
        elif act == 'give' and s == dirx: a = 1.65 + .06 * math.sin(t * 9)
        elif act == 'talk' and s == dirx: a = 1.35 + .3 * math.sin(t * 6.5) + .35 * (LIP or 0)
        elif mood in ('scared', 'shock'): a = 2.35 + .1 * math.sin(t * 22 + s)
        elif mood == 'happy' and s == dirx: a = 1.15 + .15 * math.sin(t * 4)
        if hold and s == dirx: a = 1.75 + .06 * math.sin(t * 4)
        hx, hy = s * (x + L * math.sin(a)), y + L * math.cos(a); limb(g, s * x, y, hx, hy, 10 * s, col, 18)
        if hold and s == dirx: prop(g, hold, hx + 10 * s, hy - 30, 1, t)
        dot(g, hx, hy, 21); cut(g, glove, 6, 4)

def prop(g, k, x, y, s=1, t=0):
    g.save(); g.translate(x, y); g.scale(s, s); g.rotate(.06 * math.sin(t * 5))
    if k == 'phone':
        rr(g, -44, -84, 88, 160, 16); cut(g, '#2a2440', 6, 6); g.rectangle(-34, -66, 68, 118); flat(g, '#54d6ff'); dot(g, 0, -10, 22); flat(g, '#ffffff'); dot(g, 0, -10, 12); flat(g, '#ff3b52')
    elif k == 'script':
        for q in (.16, .02): g.save(); g.rotate(q); g.rectangle(-62, -90, 124, 160); cut(g, '#fff7de', 5, 5); g.restore()
        for q in range(5): g.rectangle(-44, -66 + q * 26, 88 if q % 2 else 62, 9); flat(g, '#8c86a8')
        text(g, '???', 0, 58, 40, '#ff3b52')
    elif k == 'sack':
        g.move_to(-30, -80); g.curve_to(-120, -10, -120, 100, 0, 100); g.curve_to(120, 100, 120, -10, 30, -80); g.close_path(); cut(g, '#b9793f', 7, 7); rr(g, -40, -96, 80, 26, 12); cut(g, '#ffce3a', 5, 3); text(g, 'TV', 0, 48, 64, '#5f3515')
    g.restore()

# ---------- characters (feet at 0,0)
def pop(g, mood, act, t, d, hold, small=False):
    col = '#fff2c4'; legs(g, 66, 40, '#e08b1e', t, act in ('walk', 'run'), '#e8453c')
    g.save(); g.translate(0, -230); g.rotate(.03 * math.sin(t * 3)); arms(g, 112, 40, act, mood, t, '#e08b1e', d, hold)
    B = [(-96, 10, 74), (92, 14, 76), (-62, -92, 78), (62, -96, 80), (0, -138, 70), (0, 40, 104), (-52, 78, 62), (56, 78, 62)]
    for q in B: dot(g, *q)
    cut(g, col, 10, 11)
    for x, y, r in B: dot(g, x, y, r - 1); flat(g, col)
    for x, y, r in ((-104, -14, 30), (100, -10, 30), (-70, -118, 32), (70, -122, 30), (10, -166, 26)): g.new_path(); g.arc(x, y, r, .9 * pi, 1.7 * pi); g.set_line_width(9); g.set_line_cap(C.LINE_CAP_ROUND); g.set_source_rgb(*rgb('#f0c65a')); g.stroke()
    oval(g, 0, 128, 60, 28); flat(g, '#c9731a'); oval(g, 0, 120, 60, 26); flat(g, '#e89a2e')
    if not small:   # paper 3D glasses pushed up on her head, and a bow
        for s, c in ((-1, '#ff4d5e'), (1, '#38c6f4')): g.save(); g.translate(s * 44, -122); g.rotate(.05 * s); rr(g, -40, -26, 80, 52, 12); cut(g, '#ffffff', 5, 5); rr(g, -31, -18, 62, 36, 8); flat(g, c); g.restore()
    face(g, -22, mood, act, t, 48, 33, dirx=d, seed=1); 
    if mood == 'happy': [(oval(g, s * 96, 24, 18, 11), flat(g, '#ff9f8a', .8)) for s in (-1, 1)]
    g.restore()
def gus(g, mood, act, t, d, hold):
    legs(g, 50, 44, '#3b3358', t, act in ('walk', 'run'), '#3b3358'); g.save(); g.rotate(.02 * math.sin(t * 1.6)); arms(g, 104, -220, act, mood, t, '#3b3358', d, hold)
    g.save(); g.translate(26, -466); g.rotate(.14); rr(g, -13, -150, 26, 170, 8); cut(g, '#38c6f4', 6, 6); g.save(); g.translate(0, -142); g.rotate(1.2); rr(g, -13, -86, 26, 96, 8); cut(g, '#38c6f4', 6, 6); g.restore(); g.restore()
    P = [(-128, -430), (128, -430), (94, -52), (-94, -52)]; poly(g, P); cut(g, '#ffffff', 9, 11); g.save(); poly(g, P); g.clip()
    for k in range(-2, 3): poly(g, [(k * 56 - 15, -430), (k * 56 + 15, -430), (k * 41 + 11, -52), (k * 41 - 11, -52)]); flat(g, '#e8453c')
    g.restore(); rr(g, -146, -472, 292, 52, 18); cut(g, '#e9e4f5', 8, 7)
    oval(g, 0, -266, 104, 96); cut(g, '#fff4e8', 0, 5); g.save(); g.translate(0, -292); face(g, 0, mood, act, t, 42, 29, lid='#b7a6d6', dirx=d, seed=2); g.restore(); g.restore()
def chip(g, mood, act, t, d, hold):
    j = 5 * math.sin(t * 40) if mood in ('scared', 'shock') else 0; legs(g, 50, 48, '#a85c14', t, act in ('walk', 'run'), '#4c9b45'); g.save(); g.translate(j, 0); arms(g, 96, -170, act, mood, t, '#a85c14', d, hold, '#ffd98a')
    g.move_to(0, -440); g.curve_to(26, -440, 40, -410, 160, -110); g.curve_to(176, -60, 160, -50, 120, -50); g.line_to(-120, -50); g.curve_to(-160, -50, -176, -60, -160, -110); g.curve_to(-40, -410, -26, -440, 0, -440); g.close_path(); cut(g, '#ffb52e', 10, 11)
    for x, y, r in ((-86, -92, 12), (92, -120, 14), (10, -376, 11), (-34, -300, 8), (60, -76, 9), (44, -290, 10)): dot(g, x, y, r); flat(g, '#d97f12')
    g.translate(0, -206); face(g, 0, mood, act, t, 46, 32, dirx=d, seed=3); g.restore()
def star(g, mood, act, t, d, hold, santa=False):
    legs(g, 70, 48, '#2a2440', t, act in ('walk', 'run'), '#2a2440'); g.save(); g.translate(0, -262); g.rotate(.04 * math.sin(t * 2.4)); arms(g, 104, 34, act, mood, t, '#2a2440', d, hold)
    starp(g, 0, 0, 220, 122); cut(g, '#ffce3a' if not santa else '#e8453c', 11, 11); starp(g, 0, 0, 176, 98); flat(g, '#ffdf6e' if not santa else '#f2665c')
    if mood in ('sad', 'scared', 'shock') or santa: face(g, -14, mood, act, t, 40, 28, dirx=d, seed=4)
    else:
        for s in (-1, 1): rr(g, s * 46 - 42, -44, 84, 54, 16); flat(g, '#1b1430'); poly(g, [(s * 46 - 24, -36), (s * 46 - 6, -36), (s * 46 - 22, 2), (s * 46 - 34, 2)]); flat(g, '#ffffff', .35)
        g.rectangle(-10, -36, 20, 10); flat(g, '#1b1430'); g.set_source_rgb(*rgb('#1b1430'))
        if mood == 'happy' or (LIP or 0) > .1: o = LIP or 0; g.save(); g.translate(0, 30); g.scale(1, .55 + .75 * o if LIP is not None else 1); g.new_path(); g.arc(0, 0, 38, 0, pi); g.close_path(); g.restore(); flat(g, '#1b1430'); g.rectangle(-26, 31, 52, 10); flat(g, '#ffffff')
        elif mood == 'angry': rr(g, -36, 34, 72, 32, 9); flat(g, '#1b1430'); [(g.rectangle(-30 + 16 * k, 39, 12, 22), flat(g, '#ffffff')) for k in range(4)]
        else: g.move_to(-20, 46); g.line_to(22, 42); g.set_line_width(11); g.stroke()
    if santa:
        rr(g, -78, 52, 156, 70, 36); cut(g, '#ffffff', 0, 5); poly(g, [(-90, -140), (96, -140), (120, -290), (20, -250)]); cut(g, '#c7281f', 8, 8); rr(g, -112, -158, 224, 46, 23); cut(g, '#ffffff', 4, 6); dot(g, 122, -290, 30); cut(g, '#ffffff', 4, 6)
    else: poly(g, [(0, 104), (-52, 80), (-52, 134)]); cut(g, '#e8453c', 5, 5); poly(g, [(0, 104), (52, 80), (52, 134)]); cut(g, '#e8453c', 5, 5); dot(g, 0, 106, 15); flat(g, '#a81f1a')
    g.restore()
def pen(g, mood, act, t, d, hold):
    legs(g, 60, 34, '#2a2440', t, act in ('walk', 'run'), '#2a2440'); g.save(); g.rotate(.05 * math.sin(t * 3)); arms(g, 74, -230, act, mood, t, '#2a2440', d, hold)
    poly(g, [(-78, -130), (78, -130), (0, -34)]); cut(g, '#ffdcae', 8, 8); poly(g, [(-22, -61), (22, -61), (0, -34)]); flat(g, '#1b1430')
    g.rectangle(-78, -440, 156, 312); cut(g, '#ff8f2e', 8, 10); g.rectangle(-26, -440, 52, 312); flat(g, '#ffab57'); g.rectangle(-78, -482, 156, 44); cut(g, '#c5cbd8', 5, 5); rr(g, -74, -546, 148, 68, 24); cut(g, '#ff8fa8', 7, 7)
    g.translate(0, -330); face(g, 0, mood, act, t, 36, 27, dirx=d, seed=5); g.set_line_width(7); g.set_source_rgb(*rgb('#1b1430'))
    for s in (-1, 1): dot(g, s * 36, 0, 40); g.stroke()
    g.restore()
def clap(g, mood, act, t, d, hold):
    legs(g, 56, 60, '#3b3358', t, act in ('walk', 'run'), '#e8453c'); g.save(); arms(g, 146, -190, act, mood, t, '#3b3358', d, hold)
    a = -.12 - .16 * abs(math.sin(t * 6)); 
    for ang, y in ((a, -372), (0, -350)):
        g.save(); g.translate(-160, y); g.rotate(ang); g.rectangle(0, -52, 320, 52); cut(g, '#2a2440', 7, 7); g.save(); g.rectangle(0, -52, 320, 52); g.clip(); [(poly(g, [(k * 80, 0), (k * 80 + 40, 0), (k * 80 + 70, -52), (k * 80 + 30, -52)]), flat(g, '#ffffff')) for k in range(-1, 5)]; g.restore(); g.restore()
    g.rectangle(-160, -340, 320, 288); cut(g, '#2a2440', 9, 11); g.translate(0, -230); face(g, 0, mood, act, t, 56, 34, ink='#120d24', dirx=d, seed=6)
    if mood in ('happy', 'calm', 'scared', 'sad', 'angry', 'shock'):   # light mouth strip so it reads on the dark board
        rr(g, -52, 46, 104, 66, 22); flat(g, '#fff7de'); m = {'happy': 1, 'shock': 2, 'scared': 3}.get(mood, 0); g.set_source_rgb(*rgb('#120d24')); g.set_line_width(10)
        if m == 2 or (LIP or 0) > .1: oval(g, 0, 79, 24, 8 + 20 * (LIP if LIP is not None else .7)); flat(g, '#120d24')
        elif m == 1: g.new_path(); g.arc(0, 64, 30, .05 * pi, .95 * pi); g.close_path(); g.fill()
        elif m == 3: g.new_path(); [g.line_to(-30 + 10 * k, 79 + (8 if (k + int(t * 12)) % 2 else -8)) for k in range(7)]; g.stroke()
        else: g.move_to(-24, 79); g.line_to(24, 79); g.stroke()
    g.restore()
def vac(g, mood, act, t, d, hold):
    j = 7 * math.sin(t * 50); g.save(); g.translate(j, 0)
    g.save(); g.translate(70, -250); g.rotate(.32); rr(g, -26, -620, 52, 560, 24); cut(g, '#8d95ab', 8, 10); rr(g, -46, -680, 92, 90, 30); cut(g, '#e8453c', 8, 8); g.restore()
    rr(g, -190, -560, 330, 420, 90); cut(g, '#7a3fd0', 11, 14); rr(g, -150, -300, 250, 60, 20); flat(g, '#5b28a8'); [(g.rectangle(-130 + 44 * k, -290, 24, 40), flat(g, '#c9a6ff')) for k in range(5)]
    poly(g, [(-330, -10), (170, -10), (130, -190), (-270, -190)]); cut(g, '#5b28a8', 11, 12)
    rr(g, -320, -70, 470, 62, 16); flat(g, '#1b1430'); [(poly(g, [(-312 + 58 * k, -70), (-256 + 58 * k, -70), (-284 + 58 * k, -28 - 10 * ((k + int(t * 14)) % 2))]), flat(g, '#ffffff')) for k in range(8)]
    for s in (-1, 1): x = -30 + s * 72; dot(g, x, -430, 58); cut(g, '#ffe14d', 6, 5); dot(g, x - 14, -424, 22); flat(g, '#c7281f'); poly(g, [(x - 72, -500), (x + 72, -500), (x + 72 , -462 - 30 * s), (x - 72, -462 + 30 * s)]); flat(g, '#4a1f92')
    for x in (-230, 80): dot(g, x, -6, 34); cut(g, '#2a2440', 6, 5)
    g.restore()
DRAW = dict(pop=pop, gus=gus, chip=chip, star=star, pen=pen, clap=clap, vac=vac)
FACE = dict(pop=250, gus=290, chip=200, star=276, santa=276, pen=330, clap=230, kid=120, vac=520)
def feeling(c, sc, t): return c['then'] if c.get('then') and t > sc.get('turn', 1.3) else c.get('mood', 'calm')
def env(v, t): k = t * 30; j = int(k); return 0 if not v or k < 0 or j >= len(v) - 1 else v[j] + (v[j + 1] - v[j]) * (k - j)
def character(g, c, t, i, n, sc):
    global LIP
    x0, x, k = c.get('from', c.get('was', c['x'])), c['x'], min(1, t / (1.1 if 'from' in c else .45)); mov = x0 != x and k < 1; who = c['who']; d = c.get('face', 1); mood = feeling(c, sc, t); ts = sc.get('turn', 1.3) if c.get('then') and t > sc.get('turn', 1.3) else 0; tm = t - ts   # time since this feeling began
    talking = c.get('says') and c['says_at'] < t < c['says_end']; LIP = env(c.get('lips'), t - c['says_at']) if talking else env(sc.get('lips'), t - .12) if who == HOST else None
    if LIP is not None and not talking and LIP < .02 and t > len(sc.get('lips', [])) / 30 + .2: LIP = None
    act = 'walk' if mov else c.get('act', 'idle')
    if act == 'idle' and (talking or (who == HOST and LIP is not None and mood in ('calm', 'happy', 'angry'))) and not c.get('hold'): act = 'talk'
    hop = abs(math.sin(t * 7)) * 90 if act == 'jump' else abs(math.sin(t * 9)) * 30 if act == 'cheer' else abs(math.sin(t * 13)) * 20 if mov or act == 'run' else 0
    ent = 1 if 'from' in c or 'was' in c else back((t - .03 - .08 * n) / .3); lean = 0; dx = 0; sx = sy = 1 + .012 * math.sin(t * 4 + n); sy = 2 - sx
    if mood == 'shock' and tm < .5: q = tm / .5; hop += 120 * math.sin(pi * min(1, q * 1.15)) * (q < .87); sy *= 1 + .26 * math.sin(pi * q) - .16 * max(0, 1 - abs(q - .95) * 8); sx = 1 / sy; lean = -.1 * d * math.sin(pi * q)      # leaps back in surprise
    elif mood == 'shock': dx = 3 * math.sin(t * 47)
    elif mood == 'scared': dx = 5 * math.sin(t * 52); lean = -.05 * d; sy *= .95; sx *= 1.03
    elif mood == 'sad': q = ease(tm / .8); sy *= 1 - .1 * q; sx *= 1 + .05 * q; lean = .06 * d * q + .015 * math.sin(t * 1.8)
    elif mood == 'angry': dx = 4 * math.sin(t * 38); sy *= 1.05 + .03 * math.sin(t * 12); lean = .07 * d
    elif mood == 'happy': lean = .035 * math.sin(t * 5 + n); hop += 9 * abs(math.sin(t * 5 + n))
    if act == 'shake': dx += 6 * math.sin(t * 44)
    if act == 'jump': sy *= 1 + .08 * math.cos(t * 14); sx /= 1 + .08 * math.cos(t * 14)
    if talking or (who == HOST and LIP): sy *= 1 + .035 * (LIP or 0); sx /= 1 + .02 * (LIP or 0)
    if sc.get('vacuum') and who != 'vac': lean += .2 + .05 * math.sin(t * 21); dx += 10 * math.sin(t * 5)                                                    # sucked towards the vacuum
    g.save(); g.translate(x0 + (x - x0) * ease(k) + dx, FLOOR + (1 - ent) * 560)
    for q, al in ((1.18, .12), (1, .16), (.8, .16)): g.save(); g.scale(1, .17); g.new_path(); g.arc(0, 0, (150 if who != 'vac' else 330) * q * (1 - min(hop, 150) / 260), 0, 2 * pi); g.restore(); g.set_source_rgba(.03, .02, .1, al); g.fill()
    g.translate(0, -hop); g.rotate(lean); z = ({'kid': .5, 'vac': 1.22} | SIZE).get(who, 1.0); g.scale(z * sx, z * sy)
    if who == 'kid': pop(g, mood, act, t + n, d, c.get('hold'), True)
    elif who == 'santa': star(g, mood, act, t, d, c.get('hold'), True)
    elif who == 'star' and mood == 'happy' and c.get('hold') is None and sc.get('steal'): star(g, 'shock', act, t, d, None)
    else: DRAW[who](g, mood, act, t, d, c.get('hold'))
    LIP = None; F = FACE.get(who, 250) + MARK.get(who, 0)
    if mood == 'shock' and tm < 1.1 and who != 'kid':     # !
        q = back(tm / .18) * (1 if tm < .9 else max(0, 1 - (tm - .9) / .2)); g.save(); g.translate(150 * d if who != 'gus' else 165 * d, -F - 190); g.rotate(.18 * d + .06 * math.sin(t * 30)); g.scale(q, q); poly(g, [(-24, -120), (24, -120), (13, -10), (-13, -10)]); cut(g, '#ff2f3f', 7, 7); dot(g, 0, 26, 19); cut(g, '#ff2f3f', 7, 7); g.restore()
    if mood == 'angry':                                    # steam and an angry mark
        for sd in (-1, 1): q = (t * 1.6 + (sd > 0) * .5) % 1; dot(g, sd * (120 + 110 * q), -F - 90 - 60 * q, 16 + 26 * q); flat(g, '#ffffff', .75 * (1 - q))
        g.save(); g.translate(96 * d, -F - 130); g.scale(1 + .15 * math.sin(t * 14), 1 + .15 * math.sin(t * 14)); g.set_source_rgb(*rgb('#ff2f3f')); g.set_line_width(12); g.set_line_cap(C.LINE_CAP_ROUND); [(g.save(), g.rotate(q * pi / 2), g.move_to(10, 34), g.curve_to(12, 14, 14, 12, 34, 10), g.stroke(), g.restore()) for q in range(4)]; g.restore()
    if mood == 'scared' and who != 'kid':
        for q in range(3): f = (t * 1.5 + q / 3) % 1; g.save(); g.translate((-1) ** q * (120 + 70 * f), -F - 110 + 130 * f * f - 60 * f); oval(g, 0, 0, 9, 15); flat(g, '#8fdcff', 1 - f); g.restore()
    if mood == 'happy' and act in ('cheer', 'jump'):
        for q in range(4): f = (t * .9 + q / 4) % 1; starp(g, (-1) ** q * (150 + 60 * f), -F - 40 - 220 * f + 60 * (q % 2), 26 * math.sin(pi * f), 10 * math.sin(pi * f)); flat(g, '#fff36b', .95)
    g.restore()

# ---------- places
def grain(g, seed, a=.05):
    n = np.random.default_rng(seed).integers(0, 255, (480, 270), np.uint8); st = C.ImageSurface.format_stride_for_width(C.FORMAT_A8, 270); b = np.zeros((480, st), np.uint8); b[:, :270] = n
    s = C.ImageSurface.create_for_data(bytearray(b.tobytes()), C.FORMAT_A8, 270, 480, st); g.save(); g.scale(4, 4); g.set_source_rgba(0, 0, 0, a * 2); g.mask_surface(s, 0, 0); g.restore()
def lay(g, r, y, col, amp=26, n=9):
    """a torn strip of paper from y down"""
    g.move_to(-40, H + 40); g.line_to(-40, y); [g.line_to(-40 + (W + 80) * k / n, y + r.uniform(-amp, amp)) for k in range(n + 1)]; g.line_to(W + 40, H + 40); g.close_path(); cut(g, col, 7, 10)
def bulb(g, x, y, r, col='#ffe89a'):
    p = C.RadialGradient(x, y, r * .3, x, y, r * 5); p.add_color_stop_rgba(0, *rgb(col), .55); p.add_color_stop_rgba(1, *rgb(col), 0); g.set_source(p); g.paint(); dot(g, x, y, r); cut(g, col, 5, 4)
def folding(g, x, y, s, name, col='#2f7de0'):
    g.save(); g.translate(x, y); g.scale(s, s)
    for a, b in ((-90, 80), (90, -80)): limb(g, a, -170, b, 0, 0, '#a8672e', 18)
    rr(g, -104, -190, 208, 34, 10); cut(g, col, 6, 6); [limb(g, q, -190, q, -390, 0, '#a8672e', 16) for q in (-94, 94)]; rr(g, -106, -392, 212, 92, 10); cut(g, col, 6, 6); text(g, name, 0, -330, 44, '#ffffff'); g.restore()
_BG = {}
def background(kind):
    """(far layer, ground, blurred things right in front of the camera)"""
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); r = random.Random(kind)
    fl = dict(floor='#3a2a63', cinema='#7b1f36', studio='#8e96ad', chairs='#b9793f', desk='#c98a4b', board='#5a3d2b', home='#eef6ff', office='#8a6fc0', premiere='#c7281f', burst='#ff7a2e')
    if kind == 'floor':     # under the seat: legs, gum, crumbs
        g.set_source_rgb(*rgb('#1d1540')); g.paint(); lay(g, r, 900, '#2a1f58'); 
        g.rectangle(-40, -40, W + 80, 700); cut(g, '#8f2140', 8, 16); [(g.rectangle(x, -40, 14, 700), flat(g, '#751732')) for x in (180, 540, 900)]
        for x in (30, 930): g.rectangle(x, 640, 120, 800); cut(g, '#4c4470', 8, 12); [(dot(g, x + 60, y, 14), flat(g, '#2c2548')) for y in (730, 1300)]
        for x, c, q in ((250, '#ff8fb8', 44), (820, '#8fe0a0', 38), (640, '#ffd34d', 28)): oval(g, x, 662, q * 1.2, q); cut(g, c, 5, 6)
        dot(g, 540, 800, 66); cut(g, '#ffce3a', 6, 8); text(g, '12', 540, 826, 76, '#5a2a10')
    elif kind == 'cinema':
        g.set_source_rgb(*rgb('#2b0f24')); g.paint()
        p = C.RadialGradient(540, 930, 100, 540, 930, 900); p.add_color_stop_rgba(0, .7, .85, 1, .55); p.add_color_stop_rgba(1, .7, .85, 1, 0); g.set_source(p); g.paint()
        g.rectangle(130, 640, 820, 470); cut(g, '#dff1ff', 12, 14)
        for sx in (-1, 1): [(g.move_to(540 + sx * (560 - 60 * k), -30), g.curve_to(540 + sx * (500 - 60 * k), 500, 540 + sx * (520 - 50 * k), 900, 540 + sx * (590 - 30 * k), 1420), g.line_to(540 + sx * 640, 1420), g.line_to(540 + sx * 640, -30), g.close_path(), cut(g, ('#a3192e', '#c22338', '#a3192e')[k], 5, 9)) for k in (2, 1, 0)]
        for row, y in ((0, 1190), (1, 1290)):
            for k in range(-1, 6): rr(g, k * 200 + (row * 100) - 60, y, 180, 260, 50); cut(g, '#5c1530' if row else '#481026', 5, 7)
    elif kind == 'studio':
        g.set_source_rgb(*rgb('#39405c')); g.paint(); [(g.rectangle(k * 180, 0, 90, H), flat(g, '#424a69')) for k in range(6)]
        g.rectangle(120, 640, 840, 800); cut(g, '#2ecf62', 12, 16); g.rectangle(60, 600, 960, 40); cut(g, '#20253a', 6, 8)
        for x, f in ((70, 1), (1010, -1)): limb(g, x, 1440, x, 800, 0, '#20253a', 16); g.save(); g.translate(x, 780); g.rotate(.5 * f); g.rectangle(-60, -50, 120, 100); cut(g, '#20253a', 7, 8); g.rectangle(-44, -34, 88, 68); flat(g, '#fff0a8'); g.restore()
        [(g.set_source_rgb(*rgb('#ffffff')), text(g, '+', x, y, 70, '#24a94f')) for x, y in ((250, 800), (540, 760), (830, 800), (400, 1010), (690, 1010))]
    elif kind == 'chairs':
        g.set_source_rgb(*rgb('#241a4d')); g.paint(); 
        for x in (200, 540, 880): poly(g, [(x - 40, -20), (x + 40, -20), (x + 230, 1400), (x - 230, 1400)]); flat(g, '#fff0a8', .13)
    elif kind == 'desk':
        g.set_source_rgb(*rgb('#f2b84b')); g.paint(); [(g.rectangle(0, y, W, 60), flat(g, '#eaa93a')) for y in range(560, 1400, 150)]
        for k in range(11): g.save(); g.translate(r.randint(90, 990), r.randint(620, 1060)); g.rotate(r.uniform(-.35, .35)); g.rectangle(-70, -90, 140, 180); cut(g, r.choice(['#fff7de', '#ffffff', '#d9f0ff', '#ffe0ea']), 4, 7); [(g.rectangle(-50, -60 + q * 26, r.choice([60, 90, 100]), 9), flat(g, '#9a94b5')) for q in range(4)]; r.random() < .5 and (g.move_to(-54, -50), g.line_to(54, 50), g.move_to(54, -50), g.line_to(-54, 50), g.set_line_width(14), g.set_source_rgb(*rgb('#e8453c')), g.stroke()); g.restore()
    elif kind == 'board':
        g.set_source_rgb(*rgb('#2d4a57')); g.paint(); g.rectangle(60, 620, 960, 660); cut(g, '#d9a066', 14, 16); [(dot(g, r.randint(80, 1000), r.randint(640, 1260), 5), flat(g, '#b67c42')) for _ in range(120)]
        P = [(170, 720), (400, 690), (690, 700), (910, 740), (180, 1000), (900, 1010), (540, 980), (330, 880), (760, 900)]
        for k, (x, y) in enumerate(P): g.save(); g.translate(x, y); g.rotate(r.uniform(-.2, .2)); g.rectangle(-62, -56, 124, 112); cut(g, ['#fff7de', '#d9f0ff', '#ffe0ea', '#e4ffd6'][k % 4], 4, 6); text(g, '?!★?♥!?★?'[k] if '?!★?♥!?★?'[k] in '?!' else '?', 0, 32, 90, '#4a3b7a'); g.restore()
        g.set_line_width(6); g.set_source_rgb(*rgb('#e8332a')); [(g.move_to(*P[a]), g.line_to(*P[b]), g.stroke()) for a, b in ((0, 7), (7, 1), (7, 6), (6, 2), (2, 8), (8, 3), (6, 4), (6, 5), (8, 5))]; [(dot(g, x, y - 40, 12), flat(g, '#e8332a')) for x, y in P]
    elif kind == 'home':
        g.set_source_rgb(*rgb('#1c2b66')); g.paint(); [(dot(g, r.randint(0, W), r.randint(0, 1200), r.choice([4, 6, 9])), flat(g, '#ffffff')) for _ in range(70)]; dot(g, 880, 700, 80); cut(g, '#fff0a8', 6, 6)
        g.rectangle(250, 900, 580, 540); cut(g, '#e8674f', 9, 12); g.rectangle(660, 690, 100, 170); cut(g, '#a8412f', 7, 8); poly(g, [(170, 930), (910, 930), (540, 650)]); cut(g, '#ffffff', 9, 12); g.rectangle(320, 1000, 130, 130); cut(g, '#ffe07a', 7, 5); g.rectangle(640, 1000, 130, 130); cut(g, '#ffe07a', 7, 5); rr(g, 480, 1170, 120, 280, 20); cut(g, '#7a3b1e', 7, 5)
        [(poly(g, [(x - 90, 1440), (x + 90, 1440), (x, 1130)]), cut(g, '#2f9e5a', 7, 9)) for x in (70, 1010)]
    elif kind == 'office':
        g.set_source_rgb(*rgb('#5b469c')); g.paint(); [(g.rectangle(x, 0, 60, H), flat(g, '#654fa9')) for x in range(0, W, 120)]
        g.rectangle(380, 650, 320, 260); cut(g, '#fff7de', 10, 10); text(g, 'AUDITIONS', 540, 760, 58, '#e8453c'); text(g, 'TODAY', 540, 840, 58, '#2a2440'); g.rectangle(790, 820, 230, 620); cut(g, '#c98a4b', 9, 10); dot(g, 826, 1140, 14); flat(g, '#ffce3a'); g.rectangle(60, 1180, 380, 40); cut(g, '#a8672e', 6, 8); [(g.rectangle(x, 1220, 30, 230), cut(g, '#8a5222', 5, 5)) for x in (90, 380)]
    elif kind == 'premiere':
        g.set_source_rgb(*rgb('#160f3d')); g.paint(); [(starp(g, r.randint(20, 1060), r.randint(20, 1000), 12, 5), flat(g, '#ffe89a')) for _ in range(40)]
        for x, a in ((160, 180), (920, -180)): poly(g, [(x - 20, 1440), (x + 20, 1440), (x + a + 130, -20), (x + a - 130, -20)]); flat(g, '#cfe4ff', .2)
        g.rectangle(180, 800, 720, 640); cut(g, '#6b2fae', 10, 14); rr(g, 120, 680, 840, 170, 26); cut(g, '#ffce3a', 10, 12); text(g, 'BIG PREMIERE', 540, 792, 100, '#a3192e'); [bulb(g, x, 860, 13) for x in range(170, 940, 92)]
        g.rectangle(400, 960, 280, 480); cut(g, '#ffe89a', 9, 8)
    elif kind == 'burst':
        g.set_source_rgb(*rgb('#ffce3a')); g.paint()
        pass
    p = C.RadialGradient(540, 900, 100, 540, 900, 1000); p.add_color_stop_rgba(0, 1, .95, .75, .2); p.add_color_stop_rgba(.5, 1, .9, .7, 0); g.set_source(p); g.paint(); grain(g, len(kind))
    G = C.ImageSurface(C.FORMAT_ARGB32, W, H); g = C.Context(G)
    lay(g, r, FLOOR - 34, fl[kind], 10); lay(g, r, FLOOR + 150, shade(fl[kind], .84), 14); lay(g, r, FLOOR + 330, shade(fl[kind], .7), 14)
    if kind == 'floor':
        for _ in range(16): x, y = r.randint(20, 1060), r.randint(FLOOR + 10, FLOOR + 420); dot(g, x, y, r.randint(9, 18)); cut(g, r.choice(['#fff2c4', '#ffb52e', '#e89a2e']), 3, 4)
    p = C.LinearGradient(0, FLOOR - 40, 0, H); p.add_color_stop_rgba(0, 0, 0, .1, 0); p.add_color_stop_rgba(1, 0, 0, .1, .5); g.set_operator(C.OPERATOR_ATOP); g.set_source(p); g.paint(); g.set_operator(C.OPERATOR_OVER)
    from PIL import Image, ImageFilter
    N = C.ImageSurface(C.FORMAT_ARGB32, W + 400, H); g = C.Context(N); r = random.Random(kind + 'n'); dark = shade(fl[kind], .42)
    for x in (40, 230, 1130, 1330): 
        if kind in ('floor', 'cinema', 'premiere'): [dot(g, x + a * 70, H - 60 - b * 62, 74) or flat(g, dark) for a, b in ((-1, 0), (1, 0), (0, 1), (0, 0))]
        elif kind == 'home': poly(g, [(x - 150, H + 20), (x + 150, H + 20), (x, H - 330 - r.randint(0, 120))]); flat(g, '#123a2a')
    im = Image.frombuffer('RGBA', (W + 400, H), bytes(N.get_data()), 'raw', 'RGBA', N.get_stride(), 1).filter(ImageFilter.GaussianBlur(17)); N = C.ImageSurface.create_for_data(bytearray(im.tobytes()), C.FORMAT_ARGB32, W + 400, H, (W + 400) * 4)
    return s, G, N

# ---------- words
def wrap(g, words, width):
    out, cur = [], []
    for w in words:
        if cur and g.text_extents(' '.join(cur + [w]))[4] > width: out.append(cur); cur = []
        cur.append(w)
    return out + [cur]
def caption(g, s, t, rate, seed):
    """Torn paper strips with dark letters; the word being spoken sits on a marker stroke."""
    size = 80; font(g, size); lines = wrap(g, s.split(), 850)
    if len(lines) > 3: size = 70; font(g, size); lines = wrap(g, s.split(), 880)
    now = int(t * rate); n = 0; y = 318; r = random.Random(seed); step = size + 38
    for ln in lines:
        w = g.text_extents(' '.join(ln))[4]; a = r.uniform(-.012, .012); jag = [r.uniform(-7, 7) for _ in range(12)]
        if n > now and n: break
        k = back((t - n / rate) * 6 + .3); g.save(); g.translate(W / 2, y); g.rotate(a); g.scale(k, k); x0, x1, y0, y1 = -w / 2 - 34, w / 2 + 34, -size * .86, size * .34
        poly(g, [(x0, y0), (x1, y0 + 3), (x1 + jag[0], y0 + 25), (x1 + jag[1], y0 + 55), (x1 + jag[2], y1), (x0, y1), (x0 + jag[3], y0 + 60), (x0 + jag[4], y0 + 28)]); cut(g, '#fffaf0', 0, 9, .35); x = -w / 2; sp = g.text_extents('a b')[4] - g.text_extents('ab')[4]
        for word in ln:
            q = g.text_extents(word)[4]
            if n == now: g.save(); g.translate(x + q / 2, -size * .3); g.rotate(-.02); g.rectangle(-q / 2 - 10, -size * .46, q + 20, size * .92); flat(g, '#ffd83a'); g.restore()
            if n <= now: g.set_source_rgb(*rgb('#1b1430' if n != now else '#d2231a')); g.move_to(x, 0); g.show_text(word)
            x += q + sp; n += 1
        g.restore(); y += step
def badge(g, s):
    font(g, 40); w = g.text_extents(s)[4]; x = W / 2; g.save(); g.translate(x, 196); g.rotate(-.02); rr(g, -w / 2 - 34, -36, w + 68, 66, 10); cut(g, '#e8453c', 5, 6)
    for sx in (-1, 1): dot(g, sx * (w / 2 + 34), -3, 11); flat(g, '#fffaf0')
    text(g, s, 0, 12, 40, '#ffffff'); g.restore()
def panel(g, s, t):
    k = back((t - .3) * 5) if t > .3 else 0; k += 1.1 * max(0, 1 - (t - .3) * 7) if t > .3 else 0      # slams onto the picture
    if k <= 0: return
    size = 104; font(g, size); L = wrap(g, s.split(), 780)
    while max(g.text_extents(' '.join(l))[4] for l in L) > 800: size -= 6; font(g, size); L = wrap(g, s.split(), 800)
    w = max(g.text_extents(' '.join(l))[4] for l in L) + 90; h = len(L) * size * 1.05 + 50; g.save(); g.translate(W / 2, 790); g.rotate(-.035 + .01 * math.sin(int(t * 7.5))); g.scale(k, k); g.rectangle(-w / 2, -h / 2, w, h); cut(g, '#2f3fd0', 11, 14)
    for i, l in enumerate(L): text(g, ' '.join(l), 0, -h / 2 + 20 + size * .92 + i * size * 1.05, size, '#fff36b')
    g.restore()
TOP = dict(pop=455, gus=640, chip=450, star=500, santa=590, pen=560, clap=470, kid=230, vac=700)
def bubble(g, s, c, t, close):
    if t < 0: return
    font(g, 56); L = [' '.join(l) for l in wrap(g, s.split(), 520)]; w = max(g.text_extents(l)[4] for l in L) + 80; h = 64 * len(L) + 46; x, top = close; x = min(max(x, 130), W - 130); bx = min(max(x - w / 2, 44), W - w - 44); by = max(610, top - h - 46)
    k = back(t * 5); g.save(); g.translate(x, by + h); g.scale(k, k); g.translate(-x, -by - h); rr(g, bx, by, w, h, 36); poly(g, [(x - 30, by + h - 8), (x + 30, by + h - 8), (x + (8 if x < 540 else -8), by + h + 44)]); cut(g, '#ffffff', 5, 9); rr(g, bx, by, w, h, 36); flat(g, '#ffffff')
    for i, l in enumerate(L): text(g, l, bx + w / 2, by + 66 + 64 * i, 56, '#2a2440')
    g.restore()

# ---------- the camera: cuts to whoever feels or says something
def camera(sc, t, i):
    D = sc['seconds']; C0 = sc['cast']; one = len(C0) == 1; nar = len(sc.get('lips', [])) / 30
    Z = dict(pop=1.62, gus=1.36, chip=1.62, star=1.5, santa=1.4, pen=1.36, clap=1.5, kid=1.3, vac=1.0) | ZOOM
    near = lambda c, m=1: (Z[c['who']] * m, c['x'], FLOOR - FACE[c['who']], 1190 if c['who'] != 'gus' else 1160); wide = (1.03, 540, FLOOR, FLOOR); main = next((c for c in C0 if c['who'] == HOST), C0[0]); K = [(-9, wide)]
    if sc.get('hook'): K = [(-9, near(main, 1.75)), (.42, near(main, .92)), (sc['turn'], near(main, 1.2))]
    elif sc.get('close'): K = [(-9, near(main, .86)), (.0, near(main))]
    elif one: K = [(-9, (1.16, 540, FLOOR - 120, FLOOR - 120))]
    if main.get('then') and not sc.get('panel'): K.append((sc['turn'], near(main, 1.12 if one or sc.get('close') else 1)))          # the feeling turns: jump onto the face
    elif not one and not sc.get('panel') and nar > 1.9 and not sc.get('vacuum') and main['who'] != 'kid' and i % 3 != 1: K.append((nar * .5, near(main, .84)))
    for c in C0:
        if c.get('says') and not sc.get('vacuum'): K.append((c['says_at'] - .06, near(c)))
    K.sort(key=lambda k: k[0]); cur = K[0][1]; last = -9
    for at, v in K[1:]:
        if t >= at: q = back((t - at) / .2); cur = tuple(a + (b - a) * q for a, b in zip(cur, v)); last = at
    z, x, y, cy = cur; z *= 1 + (.05 if i % 2 else .035) * t / D; x += (12 if i % 4 < 2 else -12) * (t / D - .5) * 2
    if last > 0: z *= 1 + .03 * max(0, 1 - (t - last) / .3)
    z = max(z, 1.02); return z, x, y, cy
def place(g, cam, m=1.0):
    z, x, y, cy = cam; z = 1 + (z - 1) * m; x = 540 + (x - 540) * m; x = min(max(x, 540 / z), W - 540 / z); g.translate(540, cy); g.scale(z, z); g.translate(-x, -y); return z, x

def shows(g, sc, t, i):
    """small shows that picture the words, behind the characters"""
    r = random.Random(i + 50)
    if sc['place'] == 'burst':
        g.save(); g.translate(540, 1050); g.rotate(t * .22)
        for k in range(12): a = k * pi / 6; poly(g, [(0, 0), (1900 * math.cos(a), 1900 * math.sin(a)), (1900 * math.cos(a + pi / 12), 1900 * math.sin(a + pi / 12))]); flat(g, '#ff9d1f')
        g.restore(); starp(g, 540, 1060, 470 + 14 * math.sin(t * 8), 390, 18, t * .3); cut(g, '#fff0a8', 10, 12)
    if sc['place'] == 'cinema':
        q = random.Random(int(t * 7)); poly(g, [(500, -20), (580, -20), (950, 1110), (130, 1110)]); flat(g, '#dff1ff', .1 + .04 * q.random()); g.rectangle(130, 640, 820, 470); flat(g, q.choice(['#bfe2ff', '#e6d9ff', '#ffe9c9', '#dff1ff']), .5)
        [(starp(g, 540 + 330 * math.cos(k * 1.05 + t), 875 + 150 * math.sin(k * 1.05 + t), 46, 20), flat(g, '#7a8cf0', .6)) for k in range(6)]
    if sc['place'] == 'chairs':
        for x, a in ((250, .5), (830, -.4)): q = a * .4 + .22 * math.sin(t * 1.4 + x); g.save(); g.translate(x, -30); g.rotate(-q); poly(g, [(-30, 0), (30, 0), (190, 1560), (-190, 1560)]); flat(g, '#fff0a8', .16); g.restore()
        cols = ['#8b3fc9', '#e8453c', '#2f7de0', '#1f9e6a', '#e87a1e', '#d6336c']
        for k in range(-1, 9): x = (k * 235 - t * 170) % 2100 - 260; folding(g, x, 1200 - 26 * abs(math.sin(t * 6 + k)), .72, '?', cols[k % 6])
    if sc['place'] == 'premiere':
        for x, a in ((160, 1), (920, -1)): g.save(); g.translate(x, 1440); g.rotate(a * .2 + .3 * math.sin(t * 1.3 + x)); poly(g, [(-24, 0), (24, 0), (150, -1700), (-150, -1700)]); flat(g, '#cfe4ff', .2); g.restore()
    if sc['place'] == 'home':
        for k in range(4): f = (t * .4 + k / 4) % 1; dot(g, 715 + 50 * math.sin(f * 5), 670 - 240 * f, 22 + 34 * f); flat(g, '#c9d2ee', .5 * (1 - f))
    if sc.get('clock'):
        g.save(); g.translate(540, 1090); dot(g, 0, 0, 120); cut(g, '#ffffff', 9, 10); g.set_line_cap(C.LINE_CAP_ROUND); [(g.save(), g.rotate(k * pi / 6), g.rectangle(-4, -106, 8, 18), flat(g, '#2a2440'), g.restore()) for k in range(12)]
        for L_, w, v in ((62, 14, t * 2.2), (92, 9, t * 26)): g.save(); g.rotate(v); g.rectangle(-w / 2, -L_, w, L_ + 12); flat(g, '#e8332a' if w < 10 else '#2a2440'); g.restore()
        g.restore()
    if sc.get('bolt') and (t % 1.5) < .5:
        q = random.Random(int(t / 1.5)); x = q.choice([260, 820]); poly(g, [(x + 60, 560), (x - 70, 860), (x + 6, 860), (x - 50, 1160), (x + 110, 790), (x + 30, 790), (x + 110, 560)]); cut(g, '#fff36b', 9, 10)
    if sc.get('steal'):       # somebody's smile floats away on a hook
        q = ease((t - .5) / 2); g.save(); g.translate(760 - 90 * q, 1100 - 470 * q + 10 * math.sin(t * 6)); g.rotate(.25 * math.sin(t * 3)); g.set_line_width(6); g.set_source_rgb(1, 1, 1); g.move_to(0, -70); g.line_to(0, -1200); g.stroke(); oval(g, 0, 0, 96, 78); cut(g, '#ffdf6e', 8, 9); [(rr(g, k * 40 - 34, -34, 68, 42, 12), flat(g, '#1b1430')) for k in (-1, 1)]; g.new_path(); g.arc(0, 22, 32, 0, pi); g.close_path(); flat(g, '#1b1430'); g.restore()
def rain(g, sc, t, i):
    """things flying through the picture, in front"""
    r = random.Random(i + 9)
    def fall(n, v0, v1, fn):
        for k in range(n): x, y0, v, w = r.uniform(0, W), r.uniform(0, H + 200), r.uniform(v0, v1), r.uniform(1.5, 5); y = (y0 + t * v) % (H + 240) - 120; g.save(); g.translate(x + 40 * math.sin(t * w * .7 + k), y); g.rotate(math.sin(t * w + k) * .9); fn(k); g.restore()
    if sc.get('money'): fall(13, 420, 760, lambda k: (g.rectangle(-62, -32, 124, 64), cut(g, '#4fc06a', 5, 5), dot(g, 0, 0, 19), flat(g, '#d9ffe0'), text(g, '$', 0, 13, 36, '#1f7d3a')))
    if sc.get('pages'): fall(11, 330, 620, lambda k: (g.rectangle(-46, -60, 92, 120), cut(g, '#fff7de', 4, 6), [(g.rectangle(-32, -40 + q * 22, 64 if q % 2 else 46, 8), flat(g, '#9a94b5')) for q in range(4)]))
    if sc.get('donuts'): fall(13, 380, 680, lambda k: (dot(g, 0, 0, 44), cut(g, '#d9964a', 5, 6), dot(g, 0, 0, 36), flat(g, ('#ff8fb8', '#8b5a3a', '#8fe0f0')[k % 3]), dot(g, 0, 0, 14), flat(g, '#ffffff')))
    if sc.get('sparks') or any(c.get('act') == 'cheer' for c in sc['cast']): fall(38, 330, 700, lambda k: (g.rectangle(-14, -8, 28, 16), flat(g, ('#e8453c', '#2f7de0', '#2ecf62', '#ffffff', '#ff8fb8', '#fff36b')[k % 6])))
    if sc.get('hearts') or sc.get('waves'):
        for k in range(16):
            x, v, z = r.uniform(60, 1020), r.uniform(330, 640), r.uniform(.6, 1.2); y = H - 200 - (r.uniform(0, 1400) + t * v) % 1400; g.save(); g.translate(x + 30 * math.sin(t * 3 + k), y); g.scale(z, z); a = min(1, (y - 560) / 200)
            if a > 0:
                if k % 2: g.move_to(0, 34); g.curve_to(-70, -14, -34, -56, 0, -20); g.curve_to(34, -56, 70, -14, 0, 34); g.close_path(); cut(g, '#ff3b5e', 6, 5)
                else: g.move_to(-46, 0); g.curve_to(-20, -40, 20, -40, 46, 0); g.curve_to(20, 40, -20, 40, -46, 0); g.close_path(); cut(g, '#ffffff', 5, 5); dot(g, 0, 0, 17); flat(g, '#2f7de0'); dot(g, 0, 0, 8); flat(g, '#1b1430')
            g.restore()
    if sc.get('bubbles'):
        for k in range(12): x, v = r.uniform(620, 860), r.uniform(120, 260); f = (t * v / 500 + r.random()) % 1; dot(g, x + 16 * math.sin(t * 4 + k), 930 - 330 * f, r.uniform(9, 24)); g.set_source_rgba(1, 1, 1, .8 * (1 - f)); g.set_line_width(5); g.stroke()
    if sc['place'] == 'home': fall(46, 100, 260, lambda k: (dot(g, 0, 0, 5 + k % 9), flat(g, '#ffffff', .9)))
    if sc.get('vacuum'):
        for k in range(46): y, v = r.uniform(650, 1750), r.uniform(1100, 2300); x = (r.uniform(0, W) + t * v) % (W + 300) - 150; q = x / W; y += (1240 - y) * max(0, q) ** 2; (g.rectangle(x, y, r.uniform(70, 230), 6), flat(g, '#ffffff', .5)) if k % 3 else (dot(g, x, y, r.uniform(10, 24)), cut(g, r.choice(['#fff2c4', '#ffb52e', '#ff8fb8']), 3, 4))
    elif sc['place'] not in ('burst', 'home'):      # dust in the light
        for k in range(22): x, y, a = r.uniform(0, W), r.uniform(560, 1500), r.uniform(0, 6); dot(g, x + 50 * math.sin(t * .5 + a), y + 40 * math.sin(t * .7 + a * 2), r.uniform(2, 5)); flat(g, '#fff6d8', .25 + .25 * math.sin(t * 2 + a))
_vig = None
def mood_light(g, sc, t, i, main):
    """the light, the colours and the hits follow the feeling"""
    global _vig
    m = feeling(main, sc, t); t0 = sc['turn'] if main.get('then') and t > sc['turn'] else 0; tm = t - t0; q = ease(tm / .35)
    if _vig is None:
        _vig = C.ImageSurface(C.FORMAT_ARGB32, W, H); v = C.Context(_vig); v.scale(1, H / W); p = C.RadialGradient(540, 620, 360, 540, 560, 900); p.add_color_stop_rgba(0, .02, 0, .1, 0); p.add_color_stop_rgba(1, .02, 0, .1, .8); v.set_source(p); v.paint()
    if m == 'sad' or sc.get('dim'): g.set_source_rgba(.06, .16, .5, .28 * q); g.paint()
    elif m == 'scared' or sc.get('tense'): g.set_source_rgba(.03, .05, .26, (.34 + .06 * math.sin(t * 9)) * q); g.paint()
    elif m == 'angry': g.set_source_rgba(.95, .05, .02, (.22 + .1 * math.sin(t * 13)) * q); g.paint()
    elif m == 'happy' and not sc.get('tense'): p = C.RadialGradient(540, 1050, 60, 540, 1050, 900); p.add_color_stop_rgba(0, 1, .85, .4, .2 * q); p.add_color_stop_rgba(1, 1, .6, .3, 0); g.set_source(p); g.paint()
    if sc.get('ring') and (t % 1.0) < .5: g.set_source_rgba(1, .1, .15, .2 * math.sin((t % 1.0) * 2 * pi)); g.paint()
    beat = .25 * max(0, math.sin(t * 8)) ** 3 if m == 'scared' else 0; g.set_source_surface(_vig); g.paint_with_alpha(min(1, (.95 if m in ('sad', 'scared') or sc.get('tense') else .5) + beat))
    if m == 'shock' and tm < .75:           # speed lines and a flash
        r = random.Random(int(tm * 20) + i); a = 1 - max(0, tm - .45) / .3
        for k in range(46): an = r.uniform(0, 2 * pi); w = r.uniform(.008, .026); R = r.uniform(560, 760); poly(g, [(540 + R * math.cos(an), 1120 + R * 1.15 * math.sin(an)), (540 + 1700 * math.cos(an - w), 1120 + 1700 * math.sin(an - w)), (540 + 1700 * math.cos(an + w), 1120 + 1700 * math.sin(an + w))]); flat(g, '#ffffff', .8 * a)
        if tm < .12: g.set_source_rgba(1, 1, 1, .75 * (1 - tm / .12)); g.paint()
    if sc.get('flashes'):
        for k in range(int(t * 2.6) + 1):
            r = random.Random(k * 7 + i); a = t - k / 2.6
            if a < .16: x, y = r.uniform(80, 1000), r.uniform(620, 1300); p = C.RadialGradient(x, y, 5, x, y, 520); p.add_color_stop_rgba(0, 1, 1, 1, .95 * (1 - a / .16)); p.add_color_stop_rgba(1, 1, 1, 1, 0); g.set_source(p); g.paint()
    if sc.get('live'):
        g.save(); g.translate(170, 690); g.rotate(-.05); rr(g, -96, -42, 192, 84, 18); cut(g, '#e8332a', 6, 8); text(g, 'LIVE', 26, 20, 58, '#ffffff'); (t % .8) < .5 and (dot(g, -62, 0, 14), flat(g, '#ffffff')); g.restore()

def draw(sc, cast, bg, t, i):
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); far, floor, near = bg; sc.setdefault('turn', max(.8, .56 * len(sc.get('lips', [])) / 30)); cam = camera(sc, t, i); main = next((c for c in sc['cast'] if c['who'] == 'pop'), sc['cast'][0])
    hit = max([1 - t / .5 if sc.get('shake') else 0] + [1 - (t - sc['turn']) / .35 for c in sc['cast'] if c.get('then') == 'shock' and t >= sc['turn']] + [.8 - t / .35 if any(c.get('mood') == 'shock' for c in sc['cast']) else 0] + [.5 * (1 - (t - .3) / .25) if sc.get('panel') and not sc.get('late') and t > .3 else 0]); hit = max(0, hit); q = 5 if sc.get('vacuum') else 0
    g.translate(math.sin(t * 75) * 20 * hit + q * math.sin(t * 61), math.cos(t * 63) * 14 * hit + q * math.cos(t * 53)); j = 1 + .025 * (hit > 0) + (.012 if q else 0); g.translate(540, 1000); g.scale(j, j); g.translate(-540, -1000)
    g.save(); place(g, cam, .72); g.set_source_surface(far); g.get_source().set_filter(C.FILTER_BILINEAR); g.get_source().set_extend(C.EXTEND_PAD); g.paint(); shows(g, sc, t, i); g.restore()
    (sc.get('pages') or sc.get('money')) and rain(g, sc, t, i)      # paper flies behind the faces
    g.save(); z, fx = place(g, cam); g.set_source_surface(floor); g.get_source().set_filter(C.FILTER_BILINEAR); g.paint()
    for n, c in enumerate(sc['cast']): character(g, c, t, i, n, sc)
    if sc.get('waves') or sc.get('ring'):
        c = next((c for c in sc['cast'] if c.get('hold') == 'phone'), None); x, y = (c['x'] + 130 * c['face'], FLOOR - 280) if c else (540, 1150)
        for k in range(3): f = (t * 1.3 + k / 3) % 1; g.new_path(); g.arc(x, y, 60 + 240 * f, 0, 2 * pi); g.set_source_rgba(1, .95, .4, .8 * (1 - f)); g.set_line_width(10); g.stroke()
    g.restore(); sc.get('pages') or sc.get('money') or rain(g, sc, t, i)
    g.save(); g.translate(-200 - (cam[1] - 540) * cam[0] * .9 + 40 * math.sin(t * .6), 60 * (cam[0] - 1)); g.set_source_surface(near); g.paint(); g.restore(); g.identity_matrix(); mood_light(g, sc, t, i, main)
    if sc.get('panel') and not any(c.get('says') and t > c['says_at'] - .05 for c in sc['cast']): panel(g, sc['panel'], t - (sc['turn'] + .25 if sc.get('late') else 0))
    for c in sc['cast']:
        if c.get('says'): k = cam[0]; bubble(g, c['says'], c, t - c['says_at'], (540 + (c['x'] - fx) * k, cam[3] + (FLOOR - TOP[c['who']] - cam[2]) * k))
    if sc['caption']: caption(g, sc['caption'], t, sc.get('rate', 4.2), i)
    badge(g, sc['badge'])
    if i and t < .2 and not sc.get('same'): q = ease(t / .2) * (W + 260); g.save(); sgn = 1 if i % 2 else -1; g.translate(q * sgn, 0); poly(g, [(-100, -40), (W + 100, -40)] + [(W + 100 + (40 if k % 2 else 0), H * k / 12) for k in range(13)] + [(-100 - (40 if k % 2 else 0), H * k / 12) for k in range(12, -1, -1)]); cut(g, ['#e8453c', '#2f7de0', '#2ecf62', '#ffce3a', '#8b3fc9'][i % 5], 8, 14); g.restore()   # a sheet of paper is pulled away
    return s

def render_scene(a):
    story, i, out = a; sc = story['scenes'][i]; bg = background(sc['place']); tmp = out[:-4] + '.tmp.mp4'
    if i and story['scenes'][i - 1]['place'] == sc['place']:      # same place: hard cut, nobody pops up again
        sc['same'] = True; was = {c['who']: c['x'] for c in story['scenes'][i - 1]['cast']}
        for c in sc['cast']:
            if c['who'] in was and c['who'] != 'kid' and 'from' not in c: c['was'] = was[c['who']]
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '3800k', '-bufsize', '8000k', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], stdin=subprocess.PIPE)
    for f in range(round(sc['seconds'] * FPS)): p.stdin.write(bytes(draw(sc, story['cast'], bg, f / FPS, i).get_data()))
    p.stdin.close()
    if p.wait(): raise SystemExit('encode failed')
    os.replace(tmp, out); return out

# ---------- music and sounds, all made here
def soundtrack(story, path, voice=None):
    sr = 44100; total = sum(s['seconds'] for s in story['scenes']); n = int(total * sr); mus = np.zeros(n + 3 * sr); fx = np.zeros(n + 3 * sr); rg = np.random.default_rng(4); R = random.Random(8)
    def add(b, at, w): a = int(at * sr); w = w[:max(0, len(b) - a)]; b[a:a+len(w)] += w
    def tone(m, d, v, dec=7, h=(1, .4, .15)): q = np.arange(int(d * sr)) / sr; f = 440 * 2 ** ((m - 69) / 12); return sum(k * np.sin(2*pi*f*(j+1)*q) for j, k in enumerate(h)) * np.exp(-q * dec) * np.minimum(1, q * 300) * v
    def kick(v=.8): q = np.arange(int(.2 * sr)) / sr; return np.sin(2*pi*(48*q + 9*(1 - np.exp(-q*30))/3)) * np.exp(-q * 16) * v
    def noise(d, v, dec, sm=1): q = np.arange(int(d * sr)) / sr; return np.convolve(rg.normal(size=len(q)), np.ones(sm) / sm, 'same') * sm ** .5 * np.exp(-q * dec) * v
    def sweep(f0, f1, d, v): q = np.arange(int(d * sr)) / sr; return np.sin(2*pi*(f0*q + (f1-f0)*q*q/(2*d))) * np.sin(pi * q / d) ** .6 * v
    e = 60 / 116 / 2; chords = [(60,64,67,69), (57,60,64,67), (62,65,69,72), (55,59,62,65)]; walk = [(36,40,43,45), (33,36,40,43), (38,41,45,48), (31,35,38,41)]; t0 = 0; spans = []
    for s in story['scenes']: spans.append((t0, t0 + s['seconds'], s)); t0 += s['seconds']
    for s in story['scenes']: s.setdefault('turn', max(.8, .56 * len(s.get('lips', [])) / 30))
    b = 0; k = 0
    while b * e < total:   # cheeky walking-bass tune; thin and dark when tense, stops for the vacuum
        at = b * e + (e * .32 if b % 2 else 0)
        while k < len(spans) - 1 and at >= spans[k][1]: k += 1
        s = spans[k][2]; bar = (b // 8) % 4; ch = chords[bar]
        mm = next((c for c in s['cast'] if c['who'] == 'pop'), s['cast'][0]); feel = mm['then'] if mm.get('then') and at > spans[k][0] + s.get('turn', 1.3) else mm.get('mood', 'calm')
        if s.get('vacuum'):
            add(mus, at, tone((33, 33, 34, 33, 36, 33, 34, 32)[b % 8], .24, .5, 8)); add(mus, at, noise(.03, .12, 90))
            if b % 2 == 0: add(mus, at, kick(.8))
        elif feel == 'sad' or s.get('dim'):          # soft and slow
            if b % 2 == 0: add(mus, at, tone((57, 60, 64, 69, 53, 57, 60, 65)[(b // 2) % 8] + 12, 1.6, .2, 2.4, (1, .2, .05)))
        elif feel == 'shock' and s['place'] != 'burst' and at < spans[k][0] + (s.get('turn', 0) if mm.get('then') else 0) + .9: pass      # the music stops with a shock
        elif s.get('tense'):
            if b % 4 == 0: add(mus, at, tone(33, 1.2, .4, 2)); add(mus, at, tone(R.choice((69, 72, 75, 68)), .9, .1, 4))
        else:
            if b % 2 == 0: add(mus, at, tone(walk[bar][(b // 2) % 4], .42, .45, 6)); 
            if b % 4 == 0: add(mus, at, kick(.55))
            if b % 4 == 2: add(mus, at, noise(.12, .16, 28)); add(mus, at, noise(.02, .2, 200))
            add(mus, at, noise(.03, .05, 120))
            if b % 8 in (1, 3, 6): [add(mus, at, tone(m + 12, .22, .075, 14)) for m in ch]
            if b % 16 in (8, 9, 11, 12, 14): add(mus, at, tone(R.choice(ch) + 24, .3, .1, 10, (1, .1, .3)))
        b += 1
    for i, (a, z, s) in enumerate(spans):
        D = z - a
        if i: add(fx, max(0, a - .03), noise(.22, .22, 9, 3) * np.linspace(.2, 1, int(.22 * sr)))         # paper pulled away
        for j, c in enumerate(s['cast']):
            if 'from' in c: [add(fx, a + q * .22, noise(.05, .3, 60, 5)) for q in range(5)]
            else: add(fx, a + .06 + .1 * j, sweep(300 + 90 * j, 760 + 120 * j, .09, .3))                    # pop
            if c.get('act') == 'jump': [add(fx, a + q * pi / 7, sweep(240, 620, .16, .14)) for q in range(int(D * 7 / pi))]
            if c.get('mood') == 'scared': [add(fx, a + .3 + q * .5, noise(.03, .08, 90)) for q in range(int(D * 2) - 1)]
        for c in s['cast']:           # hits, tears and heartbeats
            for at, m in ((a, c.get('mood')), (a + s.get('turn', 1.3), c.get('then'))):
                if m == 'shock' and c['who'] != 'kid': add(fx, at, kick(1.7)); add(fx, at, noise(.5, .3, 7, 6)); add(fx, at + .02, sum(tone(q, .9, .2, 4) for q in (57, 58, 63)))
                if m == 'angry': add(fx, at, sum(tone(q, 1.1, .3, 2.5, (1, .7, .5)) for q in (33, 34, 39)))
                if m == 'sad': add(fx, at, sweep(520, 300, .7, .12))
            if c.get('mood') == 'scared' and not s.get('vacuum'): [(add(fx, a + q * .8, kick(.9)), add(fx, a + q * .8 + .2, kick(.6))) for q in range(int(D / .8))]
        if i + 1 < len(spans) and any(c.get('mood') == 'shock' for c in spans[i + 1][2]['cast']) and spans[i + 1][2]['cast'][0].get('mood') == 'shock' and D > 1.2: q = np.arange(int(.7 * sr)) / sr; add(fx, z - .7, np.convolve(rg.normal(size=len(q)), np.ones(4) / 4, 'same') * (q / .7) ** 3 * .35)   # riser before the shock
        if s.get('ring'): [add(fx, a + .1 + q * 1.0 + w * .06, tone(88 + 3 * (w % 2), .08, .22, 12)) for q in range(int(D)) for w in range(7)]
        if s.get('flashes'): [add(fx, a + q / 2.6, noise(.05, .3, 70)) for q in range(int(D * 2.6))]
        if s.get('bolt'): [add(fx, a + q * 1.5, noise(1.1, .5, 3, 40)) for q in range(int(D / 1.5) + 1)]
        if s.get('money'): [add(fx, a + .1 + q * .13, tone(91 + (q * 5) % 12, .25, .1, 12)) for q in range(int(D / .13))]
        if s.get('clock'): [add(fx, a + q * .25, noise(.015, .4, 200)) for q in range(int(D * 4))]
        if s.get('panel') and not s.get('late'): add(fx, a + .3, kick(1.4)); [add(fx, a + .36 + q * .07, tone(m, .7, .2, 5)) for q, m in enumerate((72, 76, 79, 84))]
        if s.get('shake'): add(fx, a, kick(1.3)); add(fx, a, noise(.35, .25, 10, 12))
        if s.get('place') == 'home' and not s.get('shake'): [add(fx, a + .2 * q, tone(96 + (q % 2) * 3, .2, .07, 14)) for q in range(int(D / .2))]
        if s.get('vacuum'): q = np.arange(int(D * sr)) / sr; add(fx, a, (np.sin(2*pi*118*q) * .16 + np.sin(2*pi*236.5*q) * .1 + np.sin(2*pi*61*q) * .14 + np.convolve(rg.normal(size=len(q)), np.ones(8) / 8, 'same') * .3) * np.minimum(1, q * 2.5) * .55)
    if voice is not None:   # the music steps back while somebody speaks
        env = np.convolve(np.abs(voice[:n]), np.ones(6000) / 6000, 'same'); duck = 1 - .5 * np.minimum(1, env / .05); mus[:len(duck)] *= duck
    mix = np.tanh(mus[:n] * .62) * .34 + np.tanh(fx[:n]) * .3
    if voice is not None: mix[:len(voice)] += voice[:n]
    mix[-sr // 3:] *= np.linspace(1, 0, sr // 3); mix = np.tanh(mix * 1.1) * .9
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())
