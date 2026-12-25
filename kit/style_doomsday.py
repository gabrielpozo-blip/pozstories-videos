"""Paper cut-out style for movie-doomsday: layered coloured paper, white cut edges, soft shadows, stop-motion wobble. All original artwork."""
import math, random, subprocess, os, wave
import cairocffi as C
import numpy as np
W, H, FPS = 1080, 1920, 30
STEP = 2            # every drawing is held for two frames, like stop motion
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
        g.save(); g.translate(sh * .7, sh); g.new_path(); g.append_path(p); g.set_line_join(C.LINE_JOIN_ROUND); g.set_line_width(edge * 2 + 4); g.set_source_rgba(.03, .02, .1, a); g.stroke_preserve(); g.fill(); g.restore()
    g.new_path(); g.append_path(p); g.set_line_join(C.LINE_JOIN_ROUND)
    if edge: g.set_line_width(edge * 2); g.set_source_rgb(.99, .98, .95); g.stroke_preserve()
    g.set_source_rgb(*(rgb(col) if isinstance(col, str) else col)); g.fill()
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
    m = y + r + 34; talk = act == 'talk' and int(t * 9) % 2 == 0
    if mood == 'shock' or talk:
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
        elif act == 'talk' and s == dirx: a = 1.5 + .35 * math.sin(t * 8)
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
        if mood == 'happy' or (act == 'talk' and int(t * 9) % 2): g.new_path(); g.arc(0, 30, 38, 0, pi); g.close_path(); flat(g, '#1b1430'); g.rectangle(-26, 31, 52, 11); flat(g, '#ffffff')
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
        if m == 2 or (act == 'talk' and int(t * 9) % 2): oval(g, 0, 79, 20, 22); flat(g, '#120d24')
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
def character(g, c, t, i, n):
    x0, x, k = c.get('from', c['x']), c['x'], min(1, t / 1.1); mov = x0 != x and k < 1; act = 'walk' if mov else 'talk' if c.get('says') and c['says_at'] < t < c['says_end'] else c.get('act', 'idle'); mood = c.get('mood', 'calm'); who = c['who']; d = c.get('face', 1)
    if act == 'cheer' or act == 'jump': pass
    hop = abs(math.sin(t * 7)) * 80 if act == 'jump' else abs(math.sin(t * 9)) * 26 if act == 'cheer' else abs(math.sin(t * 13)) * 18 if mov or act == 'run' else 0
    ent = 1 if 'from' in c else back((t - .05 - .1 * n) / .32)
    r = random.Random(int(t * 7.5) * 31 + n); g.save(); g.translate(x0 + (x - x0) * ease(k) + r.uniform(-1.6, 1.6) + (5 * math.sin(t * 44) if act == 'shake' else 0), FLOOR + (1 - ent) * 520)
    g.save(); g.scale(1, .17); g.new_path(); g.arc(0, 0, (150 if who != 'vac' else 300) * (1 - hop / 260), 0, 2 * pi); g.restore(); g.set_source_rgba(.03, .02, .1, .3); g.fill()
    sq = 1 + .02 * math.sin(t * 5 + n) + (.07 * math.cos(t * 14) if act == 'jump' else 0) + (.12 * max(0, 1 - t * 3) if mood == 'shock' else 0)
    g.translate(0, -hop); g.rotate(r.uniform(-.008, .008)); z = {'kid': .5, 'vac': 1.22}.get(who, 1.0); g.scale(z / sq ** .5, z * sq)
    if who == 'kid': pop(g, mood, act, t + n, d, c.get('hold'), True)
    elif who == 'santa': star(g, mood, act, t, d, c.get('hold'), True)
    else: DRAW[who](g, mood, act, t, d, c.get('hold'))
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
def background(kind):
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
        [folding(g, x, 1180, .62, n, c) for x, n, c in ((130, '?', '#8b3fc9'), (335, '?', '#e8453c'), (540, '?', '#2f7de0'), (745, '?', '#1f9e6a'), (950, '?', '#e87a1e'))]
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
        for k in range(0, 24, 2): poly(g, [(540, 1050), (540 + 1700 * math.cos(k * pi / 12), 1050 + 1700 * math.sin(k * pi / 12)), (540 + 1700 * math.cos((k + 1) * pi / 12), 1050 + 1700 * math.sin((k + 1) * pi / 12))]); cut(g, '#ffa51f', 4, 5)
        starp(g, 540, 1060, 470, 390, 18); cut(g, '#fff0a8', 10, 12)
    lay(g, r, FLOOR - 34, fl[kind], 10); lay(g, r, FLOOR + 150, shade(fl[kind], .84), 14); lay(g, r, FLOOR + 330, shade(fl[kind], .7), 14)
    if kind == 'floor':
        for _ in range(16): x, y = r.randint(20, 1060), r.randint(FLOOR + 10, FLOOR + 420); dot(g, x, y, r.randint(9, 18)); cut(g, r.choice(['#fff2c4', '#ffb52e', '#e89a2e']), 3, 4)
    grain(g, len(kind)); return s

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
        if n > now + 1 and lines.index(ln): break
        k = back((t - max(0, n - 1) / rate) * 5 + .25); g.save(); g.translate(W / 2, y); g.rotate(a); g.scale(k, k); x0, x1, y0, y1 = -w / 2 - 34, w / 2 + 34, -size * .86, size * .34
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
    k = back((t - .35) * 4) if t > .35 else 0
    if k <= 0: return
    size = 104; font(g, size); L = wrap(g, s.split(), 780)
    while max(g.text_extents(' '.join(l))[4] for l in L) > 800: size -= 6; font(g, size); L = wrap(g, s.split(), 800)
    w = max(g.text_extents(' '.join(l))[4] for l in L) + 90; h = len(L) * size * 1.05 + 50; g.save(); g.translate(W / 2, 790); g.rotate(-.035 + .01 * math.sin(int(t * 7.5))); g.scale(k, k); g.rectangle(-w / 2, -h / 2, w, h); cut(g, '#2f3fd0', 11, 14)
    for i, l in enumerate(L): text(g, ' '.join(l), 0, -h / 2 + 20 + size * .92 + i * size * 1.05, size, '#fff36b')
    g.restore()
TOP = dict(pop=455, gus=640, chip=450, star=500, santa=590, pen=560, clap=470, kid=230, vac=700)
def bubble(g, s, c, t, close):
    if t < 0: return
    font(g, 56); L = [' '.join(l) for l in wrap(g, s.split(), 520)]; w = max(g.text_extents(l)[4] for l in L) + 80; h = 64 * len(L) + 46; x = W / 2 if close else c['x']; bx = min(max(x - w / 2, 44), W - w - 44); by = FLOOR - TOP[c['who']] - h - 40 - (60 if close else 0)
    k = back(t * 5); g.save(); g.translate(x, by + h); g.scale(k, k); g.translate(-x, -by - h); rr(g, bx, by, w, h, 36); poly(g, [(x - 30, by + h - 8), (x + 30, by + h - 8), (x + (8 if x < 540 else -8), by + h + 44)]); cut(g, '#ffffff', 5, 9); rr(g, bx, by, w, h, 36); flat(g, '#ffffff')
    for i, l in enumerate(L): text(g, l, bx + w / 2, by + 66 + 64 * i, 56, '#2a2440')
    g.restore()

def draw(sc, cast, bg, t, i):
    t = int(t * FPS / STEP) * STEP / FPS; s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); D = sc['seconds']; cl = sc.get('close')
    z = 1.03 + .05 * t / D + (.12 if sc.get('shake') else .05) * max(0, 1 - t * 4) ** 2; g.save()
    if cl: z = z * 1.42; g.translate(W / 2, FLOOR + 30); g.scale(z, z); g.translate(-min(max(float(cl), W / 2 / z), W - W / 2 / z), -FLOOR)
    else: g.translate(W / 2, FLOOR); g.scale(z, z); g.translate(-W / 2, -FLOOR)
    if sc.get('shake') and t < .8: g.translate(math.sin(t * 70) * 16 * (1 - t), math.cos(t * 57) * 8 * (1 - t))
    if sc.get('vacuum'): g.translate(4 * math.sin(t * 50), 0)
    g.set_source_surface(bg); g.get_source().set_filter(C.FILTER_BILINEAR); g.paint()
    if sc['place'] == 'cinema':    # flickering picture on the screen
        r = random.Random(int(t * 7.5)); g.rectangle(130, 640, 820, 470); flat(g, r.choice(['#bfe2ff', '#e6d9ff', '#ffe9c9', '#dff1ff']), .55); [(starp(g, 540 + 330 * math.cos(q * 1.05 + t), 875 + 150 * math.sin(q * 1.05 + t), 46, 20), flat(g, '#7a8cf0', .6)) for q in range(6)]
    if sc.get('vacuum'):
        r = random.Random(3)
        for _ in range(34): y = r.uniform(700, 1700); x = (r.uniform(0, W) + t * r.uniform(900, 1700)) % (W + 200) - 100; g.rectangle(x, y, r.uniform(60, 190), 7); flat(g, '#ffffff', .55)
    if sc.get('tense'): g.set_source_rgba(.05, .02, .2, .38); g.paint()
    for n, c in enumerate(sc['cast']): character(g, c, t, i, n)
    g.restore()
    if sc['place'] in ('burst',) or 'cheer' in [c.get('act') for c in sc['cast']]:   # confetti
        r = random.Random(i)
        for k in range(34): x = r.uniform(0, W); y = (r.uniform(-H, 0) + t * r.uniform(300, 620) + H * .6) % H; g.save(); g.translate(x + 24 * math.sin(t * 3 + k), y); g.rotate(t * r.uniform(2, 6)); g.rectangle(-13, -8, 26, 16); flat(g, r.choice(['#e8453c', '#2f7de0', '#2ecf62', '#ffffff', '#ff8fb8'])); g.restore()
    if sc['place'] == 'home':
        r = random.Random(5); [(dot(g, (r.uniform(0, W) + 30 * math.sin(t + k)) % W, (r.uniform(0, H) + t * r.uniform(90, 220)) % H, r.uniform(5, 13)), flat(g, '#ffffff', .9)) for k in range(50)]
    if sc.get('panel') and not any(c.get('says') and t > c['says_at'] - .05 for c in sc['cast']): panel(g, sc['panel'], t)   # the sign makes room for the speech bubble
    for c in sc['cast']:
        if c.get('says'): bubble(g, c['says'], c, t - c['says_at'], cl)
    if sc['caption']: caption(g, sc['caption'], t, sc.get('rate', 4.2), i)
    badge(g, sc['badge'])
    if i and t < .2: r = random.Random(i); q = ease(t / .2) * (W + 260); g.save(); sgn = 1 if i % 2 else -1; g.translate(q * sgn, 0); poly(g, [(-100, -40), (W + 100, -40)] + [(W + 100 + (40 if k % 2 else 0), H * k / 12) for k in range(13)] + [(-100 - (40 if k % 2 else 0), H * k / 12) for k in range(12, -1, -1)]); cut(g, ['#e8453c', '#2f7de0', '#2ecf62', '#ffce3a', '#8b3fc9'][i % 5], 8, 14); g.restore()   # a sheet of paper is pulled away
    return s

def render_scene(a):
    story, i, out = a; sc = story['scenes'][i]; bg = background(sc['place']); tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], stdin=subprocess.PIPE); last = None
    for f in range(round(sc['seconds'] * FPS)):
        if f % STEP == 0 or last is None: last = bytes(draw(sc, story['cast'], bg, f / FPS, i).get_data())
        p.stdin.write(last)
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
    b = 0; k = 0
    while b * e < total:   # cheeky walking-bass tune; thin and dark when tense, stops for the vacuum
        at = b * e + (e * .32 if b % 2 else 0)
        while k < len(spans) - 1 and at >= spans[k][1]: k += 1
        s = spans[k][2]; bar = (b // 8) % 4; ch = chords[bar]
        if s.get('vacuum'):
            if b % 2 == 0: add(mus, at, tone(33 + (b // 2) % 2, .3, .5, 6)); add(mus, at, kick(.6))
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
        if s.get('panel'): [add(fx, a + .36 + q * .07, tone(m, .7, .2, 5)) for q, m in enumerate((72, 76, 79, 84))]
        if s.get('shake'): add(fx, a, kick(1.3)); add(fx, a, noise(.35, .25, 10, 12))
        if s.get('place') == 'home' and not s.get('shake'): [add(fx, a + .2 * q, tone(96 + (q % 2) * 3, .2, .07, 14)) for q in range(int(D / .2))]
        if s.get('vacuum'): q = np.arange(int(D * sr)) / sr; add(fx, a, (np.sin(2*pi*118*q) * .16 + np.sin(2*pi*236.5*q) * .1 + np.sin(2*pi*61*q) * .14 + np.convolve(rg.normal(size=len(q)), np.ones(8) / 8, 'same') * .3) * np.minimum(1, q * 2.5) * .55)
    if voice is not None:   # the music steps back while somebody speaks
        env = np.convolve(np.abs(voice[:n]), np.ones(6000) / 6000, 'same'); duck = 1 - .5 * np.minimum(1, env / .05); mus[:len(duck)] *= duck
    mix = np.tanh(mus[:n] * .62) * .34 + np.tanh(fx[:n]) * .3
    if voice is not None: mix[:len(voice)] += voice[:n]
    mix[-sr // 3:] *= np.linspace(1, 0, sr // 3); mix = np.tanh(mix * 1.1) * .9
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())
