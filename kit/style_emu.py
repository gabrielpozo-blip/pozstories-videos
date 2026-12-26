"""Paper cut-out style (the look of Professor Tick's section) for event-emu: Australian outback, emus, soldiers, a truck and a tank with a beak.
Uses the engine of style_doomsday.py with its own cast, places, small shows and a marching-band soundtrack. All original artwork."""
import math, random, wave
import cairocffi as C
import numpy as np
import style_doomsday as D, hosts
from style_doomsday import cut, flat, dot, oval, poly, rr, rgb, shade, limb, legs, arms, text, starp, lay, grain, ease, back, pi
W, H, FPS, FLOOR = D.W, D.H, D.FPS, D.FLOOR
CAST = {k: dict(kind=k) for k in ('tick', 'boss', 'digger', 'major', 'farmer', 'pol', 'truck', 'tank')}
VOICE = dict(boss='bf_emma'); SPEED = dict(boss=1, milo=1.1)
FX = {}; INK = '#1b1430'

def stroke(g, col, w, *pts): g.new_path(); [g.line_to(*p) for p in pts]; g.set_line_cap(C.LINE_CAP_ROUND); g.set_line_join(C.LINE_JOIN_ROUND); g.set_line_width(w); g.set_source_rgb(*rgb(col)); g.stroke()

# ---------- things in hands
def prop(g, k, x, y, s=1, t=0):
    g.save(); g.translate(x, y)
    if k == 'gun':
        x < 0 and FX.get('now') and g.scale(-1, 1)          # a chunky toy-like machine gun on two legs
        j = FX.get('jam'); g.rotate(-.12 + .05 * math.sin(t * (30 if FX.get('fire') else 3))); [limb(g, 40, 14, 40 + q * 34, 92, 0, '#4a4f63', 13) for q in (-1, 1)]
        g.rectangle(-70, -18, 128, 36); cut(g, '#5a6078', 7, 7); g.rectangle(52, -13, 118, 26); cut(g, '#7d859e', 7, 7); g.rectangle(166, -20, 22, 40); cut(g, '#4a4f63', 5, 4); dot(g, 0, -34, 44); cut(g, '#3f4458', 7, 7); dot(g, 0, -34, 24); flat(g, '#ffce3a')
        for q in range(8): g.save(); g.translate(0, -34); g.rotate(q * pi / 4 + (0 if j else t * 4)); g.rectangle(-3, -40, 6, 12); flat(g, '#8f97ae'); g.restore()
        if j:               # it coughs a little smoke and a spring pops out
            for q in range(5): f = (t * .8 + q / 5) % 1; dot(g, 190 + 40 * f, -20 - 170 * f, 14 + 34 * f); flat(g, '#e9ecf5', .8 * (1 - f))
            if t > j: u = min(1, (t - j) / .25); g.new_path(); [g.line_to(-30 + (16 if v % 2 else -16), -74 - v * 11 * back(u) + 5 * math.sin(t * 20 + v)) for v in range(11)]; g.set_line_width(8); g.set_source_rgb(*rgb('#ff5a4d')); g.stroke()
    elif k == 'bell':
        g.rotate(.35 * math.sin(t * 18)); rr(g, -12, -20, 24, 60, 8); cut(g, '#8a5222', 5, 5); g.new_path(); g.move_to(-62, -26); g.curve_to(-40, -50, -46, -130, 0, -132); g.curve_to(46, -130, 40, -50, 62, -26); g.close_path(); cut(g, '#ffce3a', 7, 7); dot(g, 0, -18, 15); cut(g, '#d98f1a', 4, 4)
    g.restore()

# ---------- the cast (feet at 0,0)
def medal(g, x, y, s, t):
    g.save(); g.translate(x, y); g.scale(s, s); g.rotate(.1 * math.sin(t * 5)); poly(g, [(-30, -92), (0, -92), (16, 0), (-10, 0)]); cut(g, '#2f7de0', 4, 4); poly(g, [(30, -92), (0, -92), (-16, 0), (10, 0)]); cut(g, '#e8332a', 4, 4); dot(g, 0, 26, 44); cut(g, '#ffce3a', 6, 6); starp(g, 0, 26, 30, 13); flat(g, '#d9820f'); g.restore()
def slouch(g, t, s=1):
    """the soldier's hat, one side pinned up; later stolen"""
    g.save(); g.scale(s, s); g.new_path(); g.move_to(-150, 6); g.curve_to(-110, 34, 90, 30, 112, -6); g.curve_to(128, -46, 116, -92, 98, -96); g.curve_to(84, -50, 70, -22, 0, -20); g.curve_to(-60, -18, -120, -22, -150, 6); g.close_path(); cut(g, '#a9854a', 8, 8)
    g.new_path(); g.move_to(-84, -12); g.curve_to(-92, -128, -40, -130, 0, -112); g.curve_to(40, -132, 92, -126, 84, -12); g.close_path(); cut(g, '#c9a262', 8, 6); g.rectangle(-84, -44, 168, 30); flat(g, '#6b4a24'); starp(g, 86, -62, 22, 9); cut(g, '#ffce3a', 3, 3); g.restore()
def emu(g, mood, act, t, d, hold, legs_=True):
    """The Boss: the tall leader of the emus. Regal, bored, completely unimpressed by machine guns. Magenta eyelids and a wild black plume."""
    run = act in ('run', 'walk'); f = t * 15; fur, dark, mid = '#8a5a38', '#5c3821', '#a87449'
    if legs_:
        for s in (-1, 1):
            k = math.sin(f + (s > 0) * pi) if run else 0; up = max(0, math.cos(f + (s > 0) * pi)) * 70 if run else 0; x0, x1 = s * 52, s * 58 + 110 * k; ky = -118 - up * .6
            limb(g, x0, -230, x0 + 30 * s + 40 * k, ky, 0, '#7a7488', 26); limb(g, x0 + 30 * s + 40 * k, ky, x1, -14 - up, 0, '#7a7488', 20)
            for a in (-46, 0, 46): limb(g, x1, -14 - up, x1 + a + 8 * d, -2 - up, 0, '#5b566b', 13)
    br = 6 * math.sin(t * 5) + (10 * math.sin(f * 2) if run else 0); g.save(); g.translate(0, br)
    # shaggy body: rows of long paper feathers
    oval(g, 0, -318, 168, 132); cut(g, dark, 9, 11)
    for row, (y, n, L, c) in enumerate(((-268, 9, 112, dark), (-318, 9, 104, fur), (-362, 8, 96, mid), (-402, 6, 84, fur))):
        w = 172 - row * 20
        for k in range(n):
            u = k / (n - 1) * 2 - 1; x = u * w; sw = .1 * math.sin(t * 4 + k * .9 + row) + u * -.5 + (.25 * math.sin(f + k) if run else 0) + (.12 * math.sin(t * 46 + k) if mood in ('scared', 'angry') else 0)
            g.save(); g.translate(x, y - 14 + 26 * u * u); g.rotate(sw); g.new_path(); g.move_to(-27, -20); g.curve_to(-34, L * .4, -12, L * .8, 0, L); g.curve_to(12, L * .8, 34, L * .4, 27, -20); g.close_path(); cut(g, c, 3, 4, .2); stroke(g, dark if c != dark else '#44281a', 4, (0, 4), (0, L * .7)); g.restore()
    for s in (-1, 1):         # ridiculous tiny wings
        a = 2.3 + .4 * math.sin(t * 15 + s) if act in ('cheer', 'jump') else .5 + .15 * math.sin(t * 4 + s) + (.6 * abs(math.sin(f)) if run else 0); g.save(); g.translate(s * 142, -372); g.rotate(-s * a); 
        for q in (-.35, 0, .35): g.save(); g.rotate(q); g.new_path(); g.move_to(-16, 0); g.curve_to(-24, 50, -8, 76, 0, 92); g.curve_to(8, 76, 24, 50, 16, 0); g.close_path(); cut(g, mid, 4, 4); g.restore()
        g.restore()
    # neck and head
    hx = 14 * math.sin(t * 2.2) + 16 * d + (30 * math.sin(f) * .5 if run else 0); hy = -640 + 7 * math.sin(t * 3) + (34 if mood == 'angry' else -18 if mood == 'shock' else 24 if mood == 'sad' else 0)
    for lw, c in ((98, (.99, .98, .95)), (82, rgb('#3f8fa8')), (34, rgb('#6fc0d0'))): g.new_path(); g.move_to(0, -400); g.curve_to(-46 * d, -500, 56 * d, -540, hx, hy + 40); g.set_line_width(lw); g.set_line_cap(C.LINE_CAP_BUTT); g.set_source_rgb(*c); g.stroke()
    for q in range(7): a = (q - 3) * .34; g.save(); g.translate(0, -414); g.rotate(-a + .06 * math.sin(t * 5 + q)); poly(g, [(-24, -8), (24, -8), (0, 86)]); cut(g, dark, 4, 4); g.restore()
    if FX.get('medals') and t > .5: medal(g, 0, -330 - 500 * (1 - back((t - .5) * 3)), 1.35, t)
    g.translate(hx, hy); g.rotate(.05 * math.sin(t * 2.7) + (.05 * d if mood == 'calm' else 0) + (.05 * math.sin(t * 40) if mood == 'angry' else 0))
    for q in range(11):       # plume
        a = (q - 5) * .27 + .06 * math.sin(t * 6 + q) + (.05 * math.sin(t * 37 + q) if mood in ('angry', 'shock') else 0); L = (188 if q % 2 else 150) * (1.18 if mood in ('shock', 'angry') else 1); g.save(); g.rotate(a); poly(g, [(-22, -50), (22, -50), (6, -L), (-5, -L + 8)]); cut(g, '#241a35' if q % 2 else '#3a2b52', 5, 5); g.restore()
    oval(g, 0, 0, 118, 100); cut(g, '#4fa3bb', 10, 10); oval(g, 0, 30, 92, 62); flat(g, '#7fcbd8', .8)
    o = D.LIP if D.LIP is not None and D.LIP > .06 else ({'angry': .95, 'shock': .9}.get(mood, .5 if mood == 'happy' else 0) * (.88 + .12 * math.sin(t * 24)) if D.LIP is None else 0)
    g.save(); g.translate(8 * d, 26)     # beak: the lower half drops open
    if o > .05:
        g.new_path(); g.move_to(-66, 6); g.curve_to(-60, 50 + 86 * o, -22, 66 + 104 * o, 0, 68 + 106 * o); g.curve_to(22, 66 + 104 * o, 60, 50 + 86 * o, 66, 6); g.close_path(); cut(g, '#c9862b', 8, 8)
        g.new_path(); g.move_to(-52, 14); g.curve_to(-46, 40 + 72 * o, -18, 50 + 86 * o, 0, 52 + 86 * o); g.curve_to(18, 50 + 86 * o, 46, 40 + 72 * o, 52, 14); g.close_path(); flat(g, '#4a0f22'); g.save(); g.new_path(); g.move_to(-52, 14); g.curve_to(-46, 40 + 72 * o, -18, 50 + 86 * o, 0, 52 + 86 * o); g.curve_to(18, 50 + 86 * o, 46, 40 + 72 * o, 52, 14); g.close_path(); g.clip(); oval(g, 0, 44 + 82 * o, 30, 34 * o + 8); flat(g, '#ff6b7d'); g.restore()
    g.new_path(); g.move_to(-80, 6); g.curve_to(-62, -34, 62, -34, 80, 6); g.curve_to(48, 26, 26, 62, 0, 74); g.curve_to(-26, 62, -48, 26, -80, 6); g.close_path(); cut(g, '#f0a93c', 8, 7); [(oval(g, s * 22, 6, 8, 5), flat(g, '#8a5312')) for s in (-1, 1)]; g.restore()
    R = {'shock': 46, 'scared': 42}.get(mood, 38); bl = (t * .7 + .4) % 2.7 < .1 and mood != 'shock'
    for s in (-1, 1):
        x, y = s * 58, -26; dot(g, x, y, R + 6); flat(g, INK); dot(g, x, y, R); flat(g, '#fff6dd'); p = {'shock': .32, 'angry': .42}.get(mood, .56) * R; lx = 9 * d if mood != 'scared' else math.copysign(10, math.sin(t * 6)); dot(g, x + lx, y + 4, p * 1.35); flat(g, '#ff7a1a'); dot(g, x + lx, y + 4, p * .8); flat(g, INK); dot(g, x + lx - 6, y - 5, 6); flat(g, '#ffffff')
        lid = 1 if bl else {'calm': .46, 'happy': .3, 'angry': .3, 'sad': .5, 'scared': .1}.get(mood, 0)
        if lid:
            tl = {'angry': -20, 'sad': 14}.get(mood, 0) * s; yy = y - R + 2 * R * lid; g.save(); dot(g, x, y, R + 6); g.clip(); poly(g, [(x - 60, y - 70), (x + 60, y - 70), (x + 60, yy + tl), (x - 60, yy - tl)]); flat(g, '#d63a8c'); stroke(g, INK, 8, (x - 60, yy - tl), (x + 60, yy + tl)); g.restore()
        [stroke(g, INK, 7, (x + s * (R * .72 + 7 * q), y - R * .7 + 13 * q), (x + s * (R * 1.12 + 10 * q), y - R * 1.1 + 15 * q)) for q in range(3)]
    if mood == 'angry': [stroke(g, '#241a35', 18, (s * 102, -100), (s * 26, -64)) for s in (-1, 1)]
    if FX.get('hat'): g.translate(4, -76); g.rotate(-.1); slouch(g, t, 1.12)
    g.restore()

def human(g, mood, act, t, d, hold, who):
    P = dict(digger=('#b89b5e', '#7d6a3c', '#f0b98d', '#4a3a26'), major=('#8b9a5b', '#5f6b3a', '#eeb08c', '#3a2a1c'), farmer=('#3f74c4', '#2c549a', '#e9a878', '#6b3f1d'), pol=('#3a3554', '#28243c', '#f4c4a4', '#17131f'))[who]
    legs(g, 78, 48, P[1], t, act in ('run', 'walk'), P[3]); g.save(); g.rotate(.02 * math.sin(t * 2.4)); arms(g, 104, -218, act, mood, t, P[0] if who != 'farmer' else '#e8453c', d, hold, P[2], 118)
    def body(): g.new_sub_path(); g.move_to(-92, -270); g.curve_to(-136, -190, -134, -110, -112, -62); g.line_to(112, -62); g.curve_to(134, -110, 136, -190, 92, -270); g.close_path()
    body(); cut(g, P[0] if who != 'farmer' else '#e8453c', 10, 11); g.save(); body(); g.clip()
    if who in ('digger', 'major'):
        g.rectangle(-150, -124, 300, 30); flat(g, '#6b4a24'); rr(g, -24, -130, 48, 42, 8); flat(g, '#ffce3a'); stroke(g, '#6b4a24', 22, (-100, -280), (70, -110)); [(dot(g, 0, -y, 8), flat(g, '#ffce3a')) for y in (150, 190, 230)]
        for s in (-1, 1): rr(g, s * 62 - 27, -212, 54, 46, 8); flat(g, P[1], .7)
        if who == 'major': [(g.rectangle(40 + 26 * q, -236, 20, 26), flat(g, ('#e8332a', '#2f7de0', '#ffce3a')[q])) for q in range(3)]
    elif who == 'farmer': g.rectangle(-78, -190, 156, 140); flat(g, P[0]); [stroke(g, P[0], 24, (s * 58, -280), (s * 58, -180)) for s in (-1, 1)]; [(dot(g, s * 58, -176, 11), flat(g, '#ffce3a')) for s in (-1, 1)]; rr(g, -38, -160, 76, 56, 8); flat(g, P[1])
    else: poly(g, [(-46, -280), (46, -280), (0, -110)]); flat(g, '#ffffff'); [(poly(g, [(0, -236), (s * 46, -262), (s * 46, -210)]), flat(g, '#e8332a')) for s in (-1, 1)]; [(dot(g, 0, y, 7), flat(g, INK)) for y in (-180, -150)]
    g.restore(); g.translate(0, -372); g.rotate(.03 * math.sin(t * 3.1))
    [(dot(g, s * 112, 12, 25), cut(g, P[2], 7, 6)) for s in (-1, 1)]
    if who == 'pol': [(dot(g, s * x, y, 42), cut(g, '#f4f1ea', 6, 5)) for s in (-1, 1) for x, y in ((104, -46), (112, 6), (66, -92))]
    if who == 'farmer': g.new_path(); g.move_to(-112, 0); g.curve_to(-130, 110, -60, 168, 0, 166); g.curve_to(60, 168, 130, 110, 112, 0); g.close_path(); cut(g, '#b8662c', 8, 8)
    oval(g, 0, 0, 110, 112 if who != 'farmer' else 98); cut(g, P[2], 9, 9); g.save(); g.translate(0, -16); D.face(g, 0, mood, act, t, 42, 30, dirx=d, seed=ord(who[0]))
    if who == 'pol': g.set_line_width(8); g.set_source_rgb(*rgb('#ffce3a')); [(dot(g, s * 42, 0, 45), g.stroke()) for s in (-1, 1)]
    oval(g, 5 * d, 30, 23, 19); cut(g, shade(P[2], .9), 0, 0); oval(g, 5 * d - 6, 24, 7, 5); flat(g, '#ffffff', .5)
    if who == 'major':         # ginger handlebar
        for s in (-1, 1): g.new_path(); g.move_to(0, 40); g.curve_to(s * 34, 30, s * 74, 60, s * 108, 26 - 5 * math.sin(t * 6)); g.curve_to(s * 100, 76, s * 40, 82, 0, 58); g.close_path(); cut(g, '#d9682a', 5, 5)
    g.restore()
    if who == 'digger':
        if FX.get('nohat'): [(poly(g, [(x - 18, -92), (x + 18, -92), (x + 10, -146 + 8 * math.sin(t * 5 + x))]), cut(g, '#d98f2e', 4, 3)) for x in (-50, -17, 17, 50)]
        else: g.translate(0, -72 - (60 * abs(math.sin(t * 7)) if mood == 'shock' else 0)); g.scale(-1, 1); slouch(g, t, 1.05)
    elif who == 'major': g.new_path(); g.move_to(-128, -62); g.curve_to(-150, -160, 150, -160, 128, -62); g.close_path(); cut(g, '#8b9a5b', 9, 8); g.rectangle(-118, -92, 236, 34); cut(g, '#c7281f', 6, 5); dot(g, 0, -112, 20); cut(g, '#ffce3a', 4, 4); g.new_path(); g.move_to(-104, -60); g.curve_to(-60, -30, 60, -30, 104, -60); g.close_path(); cut(g, '#2a2440', 6, 6)
    elif who == 'farmer':
        oval(g, 0, -70, 190, 40); cut(g, '#e8c25a', 9, 9); g.new_path(); g.move_to(-92, -78); g.curve_to(-88, -190, 88, -190, 92, -78); g.close_path(); cut(g, '#f2d272', 9, 7); g.rectangle(-91, -104, 182, 26); flat(g, '#c7281f')
        for k in range(5): stroke(g, '#c99a34', 5, (-60 + 30 * k, -160), (-66 + 33 * k, -112))
    g.restore()
def who_(n): return lambda g, mood, act, t, d, hold: human(g, mood, act, t, d, hold, n)
def truck(g, mood, act, t, d, hold):
    b = 14 * abs(math.sin(t * 11)) + 8 * math.sin(t * 27); g.save(); g.scale(1, 1); lip = D.LIP
    for q in range(6): f = (t * 1.7 + q / 6) % 1; dot(g, -330 - 200 * f, -60 - 90 * f, 24 + 60 * f); flat(g, '#f3d3a4', .75 * (1 - f))
    g.save(); g.translate(0, -b); g.rotate(.05 * math.sin(t * 9)); g.save(); g.translate(-130, -120 - 40 * abs(math.sin(t * 13))); g.rotate(.18 * math.sin(t * 12)); g.scale(.86, .86); human(g, mood, 'cheer', t, d, None, 'digger'); g.restore(); prop(g, 'gun', -60, -300 - 34 * abs(math.sin(t * 13 + 1)), 1.001, t)
    g.rectangle(-300, -190, 330, 120); cut(g, '#4f8a5b', 10, 12); [(g.rectangle(-300, y, 330, 10), flat(g, '#3a6b46')) for y in (-156, -118)]
    g.new_path(); g.move_to(30, -70); g.line_to(30, -330); g.line_to(150, -330); g.line_to(190, -210); g.line_to(290, -196); g.line_to(290, -70); g.close_path(); cut(g, '#5fa36c', 10, 12); poly(g, [(62, -300), (136, -300), (166, -214), (62, -214)]); cut(g, '#cdeefa', 5, 0); dot(g, 282, -150, 24); cut(g, '#fff0a8', 6, 5); g.rectangle(250, -96, 64, 24); cut(g, '#c5cbd8', 5, 5); g.restore()
    for x in (-210, 190):
        g.save(); g.translate(x, -58 - 5 * abs(math.sin(t * 14 + x))); g.rotate(t * 13); dot(g, 0, 0, 62); cut(g, '#2a2440', 7, 8); dot(g, 0, 0, 30); flat(g, '#c5cbd8'); [(g.rotate(pi / 2), g.rectangle(-5, -28, 10, 56), flat(g, '#7d859e')) for _ in range(2)]; g.restore()
    g.restore()
def tank(g, mood, act, t, d, hold):
    """what the major meant: an emu that is a tank"""
    j = 5 * math.sin(t * 38); g.save(); g.translate(j, 0); g.save(); g.translate(0, -70); g.scale(.92, .92); emu(g, mood, act, t, -1, None, False); g.restore()
    rr(g, -190, -330, 380, 150, 60); cut(g, '#6f8f3f', 11, 13); f = (t * 1.6) % 1; g.save(); g.translate(-170 + 40 * max(0, 1 - f * 5), -262); g.rotate(.06); g.rectangle(-230, -24, 240, 48); cut(g, '#587430', 9, 9); g.rectangle(-262, -34, 46, 68); cut(g, '#6f8f3f', 8, 7)
    if f < .3: starp(g, -320, 0, 130 * (1 - f * 2), 60 * (1 - f * 2), 9, t * 4); cut(g, '#ffce3a', 9, 6); starp(g, -320, 0, 70 * (1 - f * 2), 34, 9, t * 6); flat(g, '#ff5a2e')
    g.restore(); starp(g, 30, -254, 44, 18); cut(g, '#ffffff', 0, 0); rr(g, -290, -190, 580, 176, 88); cut(g, '#3d4a2a', 11, 13); rr(g, -262, -164, 524, 124, 62); flat(g, '#55663a')
    for k in range(5): g.save(); g.translate(-204 + 102 * k, -102); dot(g, 0, 0, 46); cut(g, '#8fae5a', 6, 5); g.rotate(-t * 6); [(g.rotate(pi / 3), g.rectangle(-4, -38, 8, 76), flat(g, '#55663a')) for _ in range(3)]; g.restore()
    for k in range(17): x = -280 + ((k * 35 - t * 160) % 580); g.rectangle(x, -22, 18, 20); flat(g, '#232b18')
    g.restore()

D.HOST = 'tick'; D.prop = prop
D.DRAW.update(tick=hosts.tick, boss=emu, digger=who_('digger'), major=who_('major'), farmer=who_('farmer'), pol=who_('pol'), truck=truck, tank=tank)
D.SIZE.update(boss=.8, digger=.95, tank=.95, truck=.82, tick=.96)
D.FACE.update(tick=372, boss=515, digger=372, major=380, farmer=380, pol=380, truck=262, tank=560)
D.TOP.update(tick=620, boss=655, digger=520, major=540, farmer=560, pol=510, truck=560, tank=760)
D.MARK.update(boss=190, tank=110)
D.ZOOM.update(tick=1.42, boss=1.5, digger=1.5, major=1.45, farmer=1.45, pol=1.45, truck=1.06, tank=1.06)

# ---------- places
def gum(g, x, y, s, r):
    g.save(); g.translate(x, y); g.scale(s, s); limb(g, 0, 0, 20, -330, -26, '#e6d9cc', 34); limb(g, 8, -190, -90, -330, 0, '#e6d9cc', 20); limb(g, 14, -230, 110, -350, 0, '#e6d9cc', 20)
    for a, b, q in ((-110, -370, 88), (30, -420, 112), (130, -380, 84), (-30, -330, 70)): oval(g, a, b, q * 1.25, q * .72); cut(g, r.choice(['#5f8f5a', '#74a566', '#4f7d50']), 6, 7)
    g.restore()
def background(kind):
    """(far layer, ground, blurred things right in front of the camera)"""
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); r = random.Random(kind + 'e'); sky = dict(wheat=('#ff9a4a', '#ffe08a'), farm=('#4db4ea', '#d9f2ff'), dam=('#f0719a', '#ffd9a0'), road=('#3fa9e6', '#ffe9b8'), night=('#0d1440', '#2f3f8a'), camp=('#6a4a86', '#ff9d6b'), hall=('#3f6b52', '#5b8a6a'), burst=('#ff5a3c', '#ff5a3c'))[kind]
    p = C.LinearGradient(0, 200, 0, 1300); p.add_color_stop_rgb(0, *rgb(sky[0])); p.add_color_stop_rgb(1, *rgb(sky[1])); g.set_source(p); g.paint(); far, gr = dict(wheat=('#c4522e', '#eab23a'), farm=('#7fb35a', '#e2a93a'), dam=('#b8472e', '#c9643a'), road=('#cf5a30', '#d9713f'), night=('#1c2a63', '#25356e'), camp=('#8a3b3a', '#b5633f'), hall=('#33584a', '#8a4a2a'), burst=('#ff5a3c', '#c7281f'))[kind]
    if kind in ('wheat', 'camp', 'road'): D.bulb(g, 820 if kind != 'road' else 200, 700, 92, '#fff0a8')
    if kind in ('farm', 'road', 'wheat'): [(oval(g, x + a, y + b, q * 1.5, q), cut(g, '#ffffff' if kind != 'wheat' else '#ffd9a8', 0, 6)) for x, y in ((180, 660), (640, 720), (930, 610)) for a, b, q in ((-60, 8, 34), (0, -8, 48), (62, 8, 36))]
    if kind == 'night': [(dot(g, r.randint(0, W), r.randint(0, 1100), r.choice([3, 5, 7])), flat(g, '#ffffff')) for _ in range(110)]; D.bulb(g, 540, 760, 130, '#f3f0ff'); [(dot(g, 540 + a, 760 + b, q), flat(g, '#d5d0ee')) for a, b, q in ((-40, -30, 24), (46, 20, 34), (-20, 56, 16))]
    if kind in ('wheat', 'farm', 'dam', 'road', 'night', 'camp'):
        poly(g, [(-40, 1500), (-40, 1010), (120, 960), (430, 950), (520, 1040), (700, 1060), (760, 990), (1010, 980), (1120, 1040), (1120, 1500)]); cut(g, far, 8, 12); lay(g, r, 1170, shade(far, .86), 22)
    if kind == 'farm':
        g.rectangle(620, 960, 330, 400); cut(g, '#c7382c', 10, 12); poly(g, [(580, 970), (990, 970), (910, 820), (660, 820)]); cut(g, '#8d95ab', 9, 10); g.rectangle(720, 1130, 130, 230); cut(g, '#7a1f1a', 7, 6); [stroke(g, '#ffffff', 9, *q) for q in (((724, 1134), (846, 1356)), ((846, 1134), (724, 1356)))]
        g.rectangle(120, 1080, 270, 280); cut(g, '#fff0cf', 9, 10); poly(g, [(80, 1090), (430, 1090), (255, 950)]); cut(g, '#5b6b8f', 9, 10); [(g.rectangle(x, 1160, 60, 70), cut(g, '#4db4ea', 6, 4)) for x in (150, 300)]
    if kind == 'dam': gum(g, 130, 1330, 1.25, r); gum(g, 960, 1300, 1.05, r); oval(g, 540, 1330, 430, 84); cut(g, '#3fa3c9', 11, 8); [(oval(g, x, y, 80, 6), flat(g, '#c9f1ff', .8)) for x, y in ((400, 1306), (660, 1330), (520, 1360))]
    if kind == 'camp':
        poly(g, [(90, 1420), (560, 1420), (325, 900)]); cut(g, '#c9b27a', 11, 13); poly(g, [(265, 1420), (385, 1420), (325, 1030)]); cut(g, '#4a3a26', 7, 6); limb(g, 960, 1430, 960, 820, 0, '#6b4a24', 18); poly(g, [(966, 826), (1100, 866), (966, 910)]); cut(g, '#ffce3a', 7, 7)
    if kind == 'hall':
        for x in (60, 330, 750, 1020): g.rectangle(x - 45, 560, 90, 840); cut(g, '#efe3c6', 9, 11); [(g.rectangle(x - 28 + 22 * q, 600, 8, 780), flat(g, '#d3c29a')) for q in range(3)]
        g.rectangle(-40, 500, W + 80, 100); cut(g, '#efe3c6', 9, 10); g.rectangle(400, 700, 280, 330); cut(g, '#8a4a2a', 10, 11); starp(g, 540, 860, 110, 46, 7); cut(g, '#ffce3a', 8, 7)
        for y, c in ((1160, '#2f7d5a'), (1270, '#256b4b')): [(rr(g, k * 180 - 50, y, 166, 260, 40), cut(g, c, 6, 7)) for k in range(7)]
    if kind == 'road': [gum(g, x, 1240, .5, r) for x in (90, 460, 930)]
    p = C.RadialGradient(540, 900, 100, 540, 900, 1000); p.add_color_stop_rgba(0, 1, .95, .75, .16); p.add_color_stop_rgba(.5, 1, .9, .7, 0); g.set_source(p); g.paint(); grain(g, len(kind))
    G = C.ImageSurface(C.FORMAT_ARGB32, W, H); g = C.Context(G); gold = kind in ('wheat', 'farm')
    def wheat(y, n, h, cs):
        for k in range(n): x = -20 + (W + 40) * k / n + r.uniform(-9, 9); q = h * r.uniform(.75, 1.15); a = r.uniform(-14, 14); stroke(g, cs[k % len(cs)], 7, (x, y), (x + a, y - q)); oval(g, x + a, y - q - 14, 10, 24); flat(g, cs[(k + 1) % len(cs)])
    lay(g, r, FLOOR - 34, gr, 10)
    if gold: wheat(FLOOR - 24, 46, 60, ('#c98a24', '#f6cf5a', '#dba032'))
    lay(g, r, FLOOR + 150, shade(gr, .86), 14); gold and wheat(FLOOR + 170, 40, 90, ('#b87a1c', '#eebf45', '#cf952b')); lay(g, r, FLOOR + 330, shade(gr, .72), 14); gold and wheat(FLOOR + 350, 34, 110, ('#a86c16', '#e2ae36', '#c0851f'))
    if kind in ('dam', 'road', 'camp', 'night'):
        for _ in range(26): x, y = r.randint(10, 1070), r.randint(FLOOR + 10, FLOOR + 430); oval(g, x, y, r.randint(10, 26), r.randint(6, 12)); cut(g, shade(gr, r.choice([.6, 1.15, .75])), 2, 3)
    p = C.LinearGradient(0, FLOOR - 40, 0, H); p.add_color_stop_rgba(0, 0, 0, .1, 0); p.add_color_stop_rgba(1, 0, 0, .1, .45); g.set_operator(C.OPERATOR_ATOP); g.set_source(p); g.paint(); g.set_operator(C.OPERATOR_OVER)
    from PIL import Image, ImageFilter
    N = C.ImageSurface(C.FORMAT_ARGB32, W + 400, H); g = C.Context(N); dark = shade(gr, .4)
    if kind not in ('hall', 'burst'):
        for x in (10, 90, 170, 250, 1120, 1200, 1290, 1380): a = r.uniform(-60, 60); g.new_path(); g.move_to(x - 26, H + 10); g.curve_to(x - 10, H - 160, x + a, H - 230, x + a, H - 330 - r.randint(0, 90)); g.curve_to(x + a + 20, H - 200, x + 20, H - 120, x + 26, H + 10); g.close_path(); flat(g, dark)
    im = Image.frombuffer('RGBA', (W + 400, H), bytes(N.get_data()), 'raw', 'RGBA', N.get_stride(), 1).filter(ImageFilter.GaussianBlur(15)); N = C.ImageSurface.create_for_data(bytearray(im.tobytes()), C.FORMAT_ARGB32, W + 400, H, (W + 400) * 4)
    return s, G, N

def mini(g, x, y, s, t, k):
    """one emu of the flock, running"""
    f = t * 15 + k * 1.9; g.save(); g.translate(x, y - 22 * s * abs(math.sin(f))); g.scale(s, s)
    for q in (0, pi): a = math.sin(f + q); limb(g, 0, -130, 34 * a, -62, 0, '#6b6478', 13); limb(g, 34 * a, -62, 74 * a - 14, 0 - 24 * max(0, math.cos(f + q)), 0, '#6b6478', 11)
    c = ('#8a5a38', '#74492c', '#9c6a42')[k % 3]; g.new_path(); g.move_to(-150, -130 + 10 * math.sin(f)); g.curve_to(-120, -250, 60, -270, 100, -200); g.curve_to(90, -110, -40, -80, -150, -130); g.close_path(); cut(g, c, 7, 8); [stroke(g, '#5c3821', 5, (-100 + 40 * q, -190 + 6 * (q % 2)), (-124 + 40 * q, -142)) for q in range(5)]
    nx = 120 + 10 * math.sin(f); limb(g, 74, -200, nx, -330, 18, '#3f8fa8', 24); poly(g, [(nx - 40, -350), (nx - 66, -410), (nx - 20, -384), (nx - 18, -430), (nx + 6, -384), (nx + 20, -350)]); cut(g, '#241a35', 4, 3); dot(g, nx, -346, 38); cut(g, '#4fa3bb', 6, 5); poly(g, [(nx + 26, -362), (nx + 92, -338), (nx + 26, -322)]); cut(g, '#f0a93c', 4, 3); dot(g, nx + 10, -354, 14); flat(g, '#ffffff'); dot(g, nx + 14, -353, 7); flat(g, INK); g.restore()
def shows(g, sc, t, i):
    """small shows that picture the words, behind the characters"""
    r = random.Random(i + 50); pl = sc['place']
    if pl == 'burst':
        g.save(); g.translate(540, 1050); g.rotate(t * .22)
        for k in range(12): a = k * pi / 6; poly(g, [(0, 0), (1900 * math.cos(a), 1900 * math.sin(a)), (1900 * math.cos(a + pi / 12), 1900 * math.sin(a + pi / 12))]); flat(g, '#ff8a3c')
        g.restore(); starp(g, 540, 1040, 500 + 14 * math.sin(t * 8), 410, 18, t * .3); cut(g, '#ffe08a', 10, 12)
        for y in (1130, 1230, 1330): g.new_path(); g.move_to(-20, y); g.curve_to(300, y + 12 * math.sin(t * 5 + y), 780, y - 12 * math.sin(t * 5 + y), 1100, y); g.set_line_width(24); g.set_source_rgb(1, 1, 1); g.stroke_preserve(); g.set_line_width(13); g.set_source_rgb(*rgb('#2f6fd0')); g.stroke()       # boxing ring
        [(g.rectangle(x - 22, 1080, 44, 380), cut(g, '#2f3fd0', 8, 9)) for x in (60, 1020)]
    if pl in ('wheat', 'farm'):     # a wind pump turns, birds of prey circle
        x, y = (200, 860) if pl == 'wheat' else (500, 800); [limb(g, x + q * 14, y, x + q * 62, 1230, 0, '#6b4a3a', 10) for q in (-1, 1)]; [stroke(g, '#6b4a3a', 7, (x - 14 - 12 * k, y + 90 * k), (x + 26 + 12 * k, y + 90 + 90 * k)) for k in range(4)]; g.save(); g.translate(x, y); g.rotate(t * 1.9)
        for k in range(10): g.rotate(pi / 5); poly(g, [(-9, -16), (9, -16), (20, -92), (-20, -92)]); cut(g, '#dfe6f0', 3, 4)
        dot(g, 0, 0, 16); cut(g, '#c7281f', 4, 3); g.restore()
    if pl == 'road':
        for k in range(8): x = (k * 230 - t * 900) % 1840 - 300; limb(g, x, 1360, x, 1230, 0, '#8a5a3a', 14); stroke(g, '#e6d9cc', 5, (x, 1260), (x + 230, 1260))
        for k in range(3): gum(g, (k * 620 - t * 520) % 1860 - 300, 1290, .7, random.Random(k))
        for k in range(16): y, v = r.uniform(620, 1300), r.uniform(1500, 2600); x = W + 200 - (r.uniform(0, 1500) + t * v) % 1700; g.rectangle(x, y, r.uniform(90, 220), 6); flat(g, '#ffffff', .55)
    if sc.get('flock'):
        slow = pl == 'dam'
        for k in range(15): ln = k % 3; v = (150 if slow else 620) + 60 * (k % 4); x = (k * 211 + t * v) % 1700 - 300; mini(g, x, (1290, 1350, 1420)[ln], (.42, .56, .74)[ln], t * (.5 if slow else 1), k)
        if not slow:
            for k in range(16): f = (t * 1.1 + k / 16) % 1; dot(g, (k * 173 + 60) % 1080, 1420 - 90 * f, 30 + 70 * f); flat(g, '#f3d9a4', .55 * (1 - f))
    if sc.get('eyes'):
        for k in range(13):
            x, y, z = 60 + (k * 251) % 980, 1010 + (k * 97) % 270, .7 + .5 * ((k * 7) % 5) / 5
            if (t * .8 + k * .31) % 1.9 < .12 or t < .12 * (k % 7): continue
            for q in (-1, 1): oval(g, x + q * 24 * z, y, 17 * z, 20 * z); flat(g, '#ffb01f'); dot(g, x + q * 24 * z + 4 * math.sin(t * 1.4), y, 8 * z); flat(g, '#120d24')
    if pl == 'camp':
        for k in range(5): f = (t * .5 + k / 5) % 1; dot(g, 760 + 60 * math.sin(f * 6), 1330 - 420 * f, 20 + 40 * f); flat(g, '#e9d9e6', .45 * (1 - f))
def rain(g, sc, t, i):
    """things flying through the picture, in front"""
    r = random.Random(i + 9)
    def fall(n, v0, v1, fn):
        for k in range(n): x, y0, v, w = r.uniform(0, W), r.uniform(0, H + 200), r.uniform(v0, v1), r.uniform(1.5, 5); y = (y0 + t * v) % (H + 240) - 120; g.save(); g.translate(x + 40 * math.sin(t * w * .7 + k), y); g.rotate(math.sin(t * w + k) * .9); fn(k); g.restore()
    def feather(k): g.new_path(); g.move_to(0, -52); g.curve_to(26, -20, 20, 26, 0, 46); g.curve_to(-20, 26, -26, -20, 0, -52); g.close_path(); cut(g, ('#8a5a38', '#a87449', '#5c3821')[k % 3], 4, 5); stroke(g, '#ecd3b0', 4, (0, -40), (0, 62))
    if sc.get('feathers'): fall(12, 260, 520, feather)
    if sc.get('bullets') and t > sc['turn'] - .5: fall(20, 520, 900, lambda k: (rr(g, -13, -30, 26, 64, 6), cut(g, '#e2ab36', 5, 5), poly(g, [(-13, -28), (13, -28), (0, -62)]), cut(g, '#c9713a', 4, 0)))
    if sc.get('sparks') or any(c.get('act') == 'cheer' and c['who'] != 'truck' for c in sc['cast']): fall(38, 330, 700, lambda k: (g.rectangle(-14, -8, 28, 16), flat(g, ('#e8453c', '#2f7de0', '#2ecf62', '#ffffff', '#ff8fb8', '#fff36b')[k % 6])))
    if sc['place'] != 'burst':
        for k in range(26): x, y, a = r.uniform(0, W), r.uniform(560, 1500), r.uniform(0, 6); dot(g, x + 60 * math.sin(t * .6 + a), y + 40 * math.sin(t * .8 + a * 2), r.uniform(2, 6)); flat(g, '#ffe9b0' if sc['place'] != 'night' else '#b9ff9a', .3 + .3 * math.sin(t * 2 + a))
_panel = D.panel
def panel(g, s, t): g.save(); g.translate(0, 740 if FX.get('low') else -195 if FX.get('now') else 0); _panel(g, s, t + (.45 if FX.get('now') else 0)); g.restore()      # 'low' keeps the faces free
D.panel = panel
_cam = D.camera
def camera(sc, t, i): return _cam({k: v for k, v in sc.items() if k != 'panel'}, t, i + 2) if sc.get('low') else _cam(sc, t, i)      # a low panel leaves room for a cut to the face
D.camera = camera
D.background, D.shows, D.rain = background, shows, rain
render_scene = D.render_scene
D_draw = D.draw
def _d(sc, cast, bg, t, i):     # render_scene calls D.draw, so the scene flags are set there too
    FX.clear(); FX.update({k: 1 for k in ('hat', 'nohat', 'medals', 'low', 'now') if sc.get(k)}); sc.setdefault('turn', max(.8, .56 * len(sc.get('lips', [])) / 30))
    if sc.get('jam'): FX['jam'] = sc['turn']
    return D_draw(sc, cast, bg, t, i)
D.draw = draw = _d

# ---------- music and sounds, all made here: a cheeky marching band with snare, tuba and whistle
def soundtrack(story, path, voice=None):
    sr = 44100; total = sum(s['seconds'] for s in story['scenes']); n = int(total * sr); mus = np.zeros(n + 4 * sr); fx = np.zeros(n + 4 * sr); rg = np.random.default_rng(4); R = random.Random(8)
    def add(b, at, w): a = max(0, int(at * sr)); w = w[:max(0, len(b) - a)]; b[a:a+len(w)] += w
    T = lambda d: np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def tone(m, d, v, dec=7, h=(1, .4, .15)): q = T(d); return sum(k * np.sin(2*pi*hz(m)*(j+1)*q) for j, k in enumerate(h)) * np.exp(-q * dec) * np.minimum(1, q * 300) * v
    def brass(m, d, v): q = T(d); return sum((.72 ** j) * np.sin(2*pi*hz(m)*(j+1)*q) for j in range(6)) * np.minimum(1, q * 40) * np.minimum(1, (d - q) * 20) * v * .5
    def whistle(m, d, v): q = T(d); return np.sin(2*pi*hz(m)*q + .5 * np.sin(2*pi*6*q)) * np.minimum(1, q * 40) * np.minimum(1, (d - q) * 25) * v
    def drum(v=.8, f=60): q = T(.25); return np.sin(2*pi*(f*q + 8*(1 - np.exp(-q*28))/3)) * np.exp(-q * 14) * v
    def noise(d, v, dec, sm=1): q = T(d); return np.convolve(rg.normal(size=len(q)), np.ones(sm) / sm, 'same') * sm ** .5 * np.exp(-q * dec) * v
    def sweep(f0, f1, d, v): q = T(d); return np.sin(2*pi*(f0*q + (f1-f0)*q*q/(2*d))) * np.sin(pi * q / d) ** .6 * v
    def boom(m, v): q = T(.28); return np.sin(2*pi*hz(m)*q) * np.sin(pi * q / .28) ** 1.5 * v       # an emu's drumming call
    t0 = 0; spans = []
    for s in story['scenes']: s.setdefault('turn', max(.8, .56 * len(s.get('lips', [])) / 30)); spans.append((t0, t0 + s['seconds'], s)); t0 += s['seconds']
    bass = [(43, 38), (43, 38), (48, 43), (50, 45)]; ch = [(59, 62, 67), (59, 62, 67), (60, 64, 67), (57, 60, 66)]
    mel = [79, None, 79, 83, 86, None, 83, 79, 86, 85, 86, 83, 79, None, 74, None, 84, None, 84, 88, 86, 84, 83, 81, 78, 81, 86, None, 84, 81, 78, None]; at = 0; b = k = 0
    while at < total:
        while k < len(spans) - 1 and at >= spans[k][1]: k += 1
        a0, _, s = spans[k]; e = 60 / (176 if s.get('chase') else 126) / 2; bar, u = (b // 8) % 4, b % 8; mm = next((c for c in s['cast'] if c['who'] == 'tick'), s['cast'][0]); turned = mm.get('then') and at > a0 + s['turn']; feel = mm['then'] if turned else mm.get('mood', 'calm')
        if s.get('jam') and at > a0 + s['turn'] - .15: pass                               # the band stops dead
        elif feel == 'shock' and at < a0 + (s['turn'] if turned else 0) + .8: pass
        elif feel == 'sad' or s.get('dim'):
            if u % 2 == 0: add(mus, at, brass((67, 66, 64, 62)[u // 2] - 12, .5, .3)); u == 0 and add(mus, at, tone(43, 1.6, .3, 2))
        elif s.get('tense'):
            if u == 0: add(mus, at, tone(31, 2, .5, 1.3)); add(mus, at, tone(R.choice((74, 75, 78)), 1.2, .09, 3))
            add(mus, at, noise(.04, .05 + .05 * (u % 2), 90)); u in (3, 6) and add(mus, at, tone((62, 63)[u // 6], .3, .16, 9))
        else:
            if u % 4 == 0: add(mus, at, brass(bass[bar][u // 4], .22, .75)); add(mus, at, drum(.75))
            if u % 4 == 2: add(mus, at, noise(.1, .22, 32)); [add(mus, at, brass(m, .1, .13)) for m in ch[bar]]
            add(mus, at, noise(.05, .1, 60)); u in (3, 7) and add(mus, at + e / 2, noise(.05, .1, 60))
            if mel[b % 32]: add(mus, at, whistle(mel[b % 32], e * 1.1, .13)); feel == 'happy' and add(mus, at, brass(mel[b % 32] - 12, e, .12))
        at += e; b += 1
    for i, (a, z, s) in enumerate(spans):
        Dn = z - a; tr = a + s['turn']
        if i and s['place'] != spans[i - 1][2]['place']: add(fx, a - .03, noise(.22, .22, 9, 3) * np.linspace(.2, 1, int(.22 * sr)))
        for j, c in enumerate(s['cast']):
            if 'from' in c and i: [add(fx, a + q * .2, noise(.05, .3, 60, 5)) for q in range(5)]
            elif i: add(fx, a + .06 + .1 * j, sweep(300 + 90 * j, 760 + 120 * j, .09, .28))
            for tt, m in ((a, c.get('mood')), (tr, c.get('then'))):
                if m == 'shock': add(fx, tt, drum(1.7)); add(fx, tt, noise(.5, .3, 7, 6)); add(fx, tt + .02, sum(brass(q, .5, .3) * np.exp(-T(.5) * 4) for q in (55, 61, 66)))
                if m == 'angry' and c['who'] in ('boss', 'tank'): add(fx, tt, sum(sweep(f, f * .55, .55, .3) for f in (900, 1130, 1420))); [add(fx, tt + .5 + q * .16, boom(40, .6)) for q in range(3)]
                elif m == 'angry': add(fx, tt, sum(tone(q, 1.0, .26, 2.5, (1, .7, .5)) for q in (33, 34, 39)))
                if m == 'sad': add(fx, tt, sweep(520, 300, .7, .14))
            if 'scared' in (c.get('mood'), c.get('then')) and j == 0 and not s.get('chase'): [(add(fx, a + q * .8, drum(.9)), add(fx, a + q * .8 + .2, drum(.6))) for q in range(int(Dn / .8))]
        if i + 1 < len(spans) and (spans[i + 1][2]['cast'][0].get('mood') == 'shock' or spans[i + 1][2].get('shake')) and Dn > 1.2: q = T(.7); add(fx, z - .7, np.convolve(rg.normal(size=len(q)), np.ones(4) / 4, 'same') * (q / .7) ** 3 * .35)
        if s.get('flock'): [(add(fx, a + q * (.27 if s['place'] == 'dam' else .085), drum(R.uniform(.25, .5), R.choice((70, 84, 96))))) for q in range(int(Dn / (.27 if s['place'] == 'dam' else .085)))]
        if s.get('jam'): [add(fx, a + .5 + q * .1, noise(.06, .6, 45, 3)) for q in range(max(0, int((s['turn'] - .7) / .1)))]; [add(fx, tr + d, noise(.03, .8, 150)) for d in (0, .22, .44)]; add(fx, tr + .62, sweep(240, 1500, .35, .3)); add(fx, tr + 1.0, sweep(500, 160, .6, .2))
        if s.get('chase'): q = T(Dn); f = 70 + 14 * np.sin(2*pi*1.3*q); ph = 2*pi*np.cumsum(f) / sr; add(fx, a, (np.sign(np.sin(ph)) * .09 + np.sin(ph * 2) * .1)); [add(fx, a + .3 + q * .52, sweep(200, 420, .09, .3)) for q in range(int(Dn / .52))]; [add(fx, a + 1.2 + q, brass(m, .22, .5)) for q, m in ((0, 69), (0, 73), (.28, 69), (.28, 73))]
        if any(c['who'] == 'tank' for c in s['cast']): [(add(fx, a + q / 1.6, drum(1.8, 48)), add(fx, a + q / 1.6, noise(.5, .5, 8, 10))) for q in range(int(Dn * 1.6) + 1)]
        if s.get('medals'): [add(fx, a + .1 + d, brass(m, l, .5) + brass(m + 7, l, .3)) for m, d, l in ((62, 0, .12), (62, .15, .12), (62, .3, .12), (67, .45, .6))]; [add(fx, a + .85 + q * .06, tone(m, .8, .16, 5)) for q, m in enumerate((84, 88, 91, 96))]
        if any(c.get('hold') == 'bell' for c in s['cast']): [add(fx, a + d, sum(tone(m, 1.4, .3, 3.2, (1, .5, .3)) for m in (83, 90, 95))) for d in (.0, .24, .48)]
        if s.get('eyes'): [add(fx, a + q * .31, tone(100 + (q % 2) * 2, .05, .05, 40)) for q in range(int(Dn / .31))]; [add(fx, a + .4 + q * .17, boom(38, .45)) for q in range(3)]
        if s.get('panel'): add(fx, a + .3, drum(1.4)); [add(fx, a + .36 + q * .07, tone(m, .7, .18, 5)) for q, m in enumerate((67, 71, 74, 79))]
        if s.get('shake'): add(fx, a, drum(1.4)); add(fx, a, noise(.35, .25, 10, 12))
        if s['place'] in ('wheat', 'camp') and not s.get('shake'): q = T(Dn); add(fx, a, np.convolve(rg.normal(size=len(q)), np.ones(50) / 50, 'same') * (.6 + .4 * np.sin(2*pi*.3*q)) * .4)
    if voice is not None: env_ = np.convolve(np.abs(voice[:n]), np.ones(6000) / 6000, 'same'); duck = 1 - .5 * np.minimum(1, env_ / .05); mus[:len(duck)] *= duck
    mix = np.tanh(mus[:n] * .62) * .34 + np.tanh(fx[:n]) * .3
    if voice is not None: mix[:len(voice)] += voice[:n]
    mix[-sr // 6:] *= np.linspace(1, 0, sr // 6); mix = np.tanh(mix * 1.1) * .9
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())
