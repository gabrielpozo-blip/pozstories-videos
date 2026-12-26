"""Living manuscript style for famous-tycho: brown ink lines, hatching, watercolour on parchment and gold leaf, like a page from the 1500s that has woken up.
Uses the engine of style_doomsday.py (faces that act, camera, mouths) with its own drawing, cast, places, words and music. All original artwork."""
import math, random, subprocess, os, wave
import cairocffi as C
import numpy as np
import style_doomsday as D
from style_doomsday import rgb, shade, back, ease, rr, poly, dot, oval, starp, flat, env, feeling, pi
W, H, FPS, FLOOR = D.W, D.H, D.FPS, D.FLOOR
INK = '#2b1a12'; FONT = 'Berkshire Swash'
CAST = {k: dict(kind=k) for k in ('moose', 'nose', 'nova', 'ty', 'tyn', 'cousin', 'lord', 'king', 'kep', 'doc')}
VOICE = dict(nose='bm_george', nova='af_bella'); SPEED = dict(nose=1, nova=1.1, milo=1.1)
FX = {}      # what the scene asks of a character (tumble, brass, ghosty, dark)

def cut(g, col, edge=9, sh=9, a=.28, plain=False):
    """Fill the current path like ink and watercolour: wash, hatching in the shade, brown ink line."""
    p = g.copy_path(); x0, y0, x1, y1 = g.path_extents(); w, h = x1 - x0, y1 - y0
    if sh: g.save(); g.translate(sh * .8, sh * .8); g.new_path(); g.append_path(p); g.set_source_rgba(.12, .06, .02, .22); g.fill(); g.restore()
    c = rgb(col) if isinstance(col, str) else col; g.new_path(); g.append_path(p); g.set_source_rgb(*c); g.fill_preserve()
    if min(w, h) >= 60 and edge and not plain:
        q = C.LinearGradient(x0, y0, x0 + w * .6, y1); q.add_color_stop_rgba(0, 1, .97, .85, .3); q.add_color_stop_rgba(.4, 1, 1, 1, 0); q.add_color_stop_rgba(.55, .2, .05, 0, 0); q.add_color_stop_rgba(1, .2, .05, 0, .34); g.set_source(q); g.fill_preserve()
        if min(w, h) >= 90:      # hatching on the shaded side
            g.save(); g.clip(); g.new_path(); n = int(min(16, w / 16)); s = w * .42
            for k in range(n): x = x1 - s * k / n; g.move_to(x + 26, y0 + h * .42); g.curve_to(x + 10, y0 + h * .6, x - 2, y0 + h * .8, x - 30, y1)
            g.set_line_width(2.6); g.set_source_rgba(.17, .1, .07, .3); g.stroke(); g.restore(); g.new_path(); g.append_path(p)
    if edge: g.set_line_join(C.LINE_JOIN_ROUND); g.set_source_rgb(*rgb(INK)); g.set_line_width(max(4, edge * .8)); g.stroke()
    g.new_path()
def limb(g, x0, y0, x1, y1, bend, col, w=20):
    g.set_line_cap(C.LINE_CAP_ROUND); mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    for lw, c, o in ((w + 13, rgb(INK), 0), (w, rgb(col), 0), (w * .3, shade(col, 1.3), -w * .2)): g.new_path(); g.move_to(x0 + o, y0 + o); g.curve_to(mx + o, my + o, mx + o, my + o, x1 + o, y1 + o); g.set_line_width(lw); g.set_source_rgb(*c); g.stroke()
def text(g, s, x, y, size, col): g.select_font_face(FONT); g.set_font_size(size); e = g.text_extents(s); g.set_source_rgb(*rgb(col)); g.move_to(x - e[4] / 2, y); g.show_text(s)
def line(g, col, w, *pts): g.new_path(); [g.line_to(*p) for p in pts]; g.set_line_cap(C.LINE_CAP_ROUND); g.set_line_join(C.LINE_JOIN_ROUND); g.set_line_width(w); g.set_source_rgb(*rgb(col)); g.stroke()

# ---------- faces
def eyes(g, y, sp, r, mood, act, t, d, skin, brow, seed, lash=False, iris='#5a3417'):
    blink = (t * .7 + seed * .37) % 2.3 < .12 and mood != 'shock'; joy = mood == 'happy' and act in ('cheer', 'jump'); R = r * {'shock': 1.34, 'scared': 1.2}.get(mood, 1)
    lx = math.copysign(r * .28, math.sin(t * 6)) if mood == 'scared' else r * .22 * d + r * .1 * math.sin(t * 1.3 + seed); ly = r * .25 if mood == 'sad' else 0
    if FX.get('woozy') and mood == 'happy': joy = False
    for s in (-1, 1):
        x = s * sp
        if blink or joy: g.new_path(); g.arc(x, y + r * .35, r * .8, pi * 1.08, pi * 1.92); g.set_line_width(r * .34); g.set_line_cap(C.LINE_CAP_ROUND); g.set_source_rgb(*rgb(INK)); g.stroke(); continue
        dot(g, x, y, R + 5); flat(g, INK); dot(g, x, y, R); flat(g, '#fffdf2'); g.save(); dot(g, x, y, R + 7); g.clip()
        k = {'shock': .45, 'scared': .5}.get(mood, .66) * r; qx, qy = (r * .4 * math.cos(t * 5 + s), r * .4 * math.sin(t * 5 + s)) if FX.get('woozy') else (lx, ly)
        dot(g, x + qx, y + qy, k); flat(g, iris); dot(g, x + qx, y + qy, k * .62); flat(g, '#150b06'); dot(g, x + qx - k * .3, y + qy - k * .38, k * .32); flat(g, '#ffffff'); dot(g, x + qx + k * .32, y + qy + k * .3, k * .15); flat(g, '#ffffff')
        lid = {'calm': .3, 'sad': .42, 'angry': .42}.get(mood, 0) + (.35 if FX.get('woozy') else 0)
        if lid:
            tl = {'sad': .45, 'angry': -.5}.get(mood, 0) * R * s; yy = y - R + 2 * R * lid; poly(g, [(x - R - 9, y - R - 9), (x + R + 9, y - R - 9), (x + R + 9, yy + tl), (x - R - 9, yy - tl)]); flat(g, skin); line(g, INK, 6, (x - R - 9, yy - tl), (x + R + 9, yy + tl))
        if mood == 'happy': oval(g, x, y + R * 1.5, R * 1.3, R * .85); flat(g, skin); g.new_path(); g.arc(x, y + R * 1.5, R * .95, pi * 1.2, pi * 1.8); g.set_line_width(5); g.set_source_rgb(*rgb(INK)); g.stroke()
        g.restore()
        if lash: [line(g, INK, 6, (x + s * R * .7 + s * 5 * q, y - R * .75 + q * 11), (x + s * R * 1.2 + s * 9 * q, y - R * 1.25 + q * 14)) for q in range(3)]
    tl, up = {'sad': (.42, .75), 'scared': (.42, 1.0), 'shock': (.1, 1.2), 'angry': (-.55, .5), 'happy': (.1, .95)}.get(mood, (0, .7)); up += .16 * math.sin(t * 5) if mood in ('happy', 'shock') else 0
    for s in (-1, 1): bx, by = s * sp, y - R - up * r + (0 if mood != 'calm' or s < 0 else -r * .3); w = r * .95; line(g, brow, r * .4, (bx - w, by + tl * r * -s), (bx, by - r * .18), (bx + w, by + tl * r * s))
def mouth(g, y, w, mood, t, lips=None, seed=0):
    o = D.LIP
    if o is not None and o > .08:
        a, b = w * (.8 + .16 * math.sin(t * 15 + seed)), w * (.2 + .78 * o); smile = mood == 'happy'
        def m():
            if smile: g.new_sub_path(); g.move_to(-a, y - b * .25); g.curve_to(-a * .4, y, a * .4, y, a, y - b * .25); g.curve_to(a * .9, y + b * 1.25, -a * .9, y + b * 1.25, -a, y - b * .25); g.close_path()
            else: oval(g, 0, y + b * .3, a * (.72 if mood == 'shock' else .9), b)
        if lips: m(); g.set_line_width(16); g.set_source_rgb(*rgb(lips)); g.stroke()
        m(); flat(g, '#3a0f10'); g.save(); m(); g.clip(); oval(g, 0, y + b * 1.15, a * .62, b * .55); flat(g, '#e8606a'); g.rectangle(-a * .66, y - b, a * 1.32, b * .5 + w * .1 if smile else b * .35); flat(g, '#fffdf2'); g.restore(); m(); g.set_line_width(6); g.set_source_rgb(*rgb(INK)); g.stroke(); return
    c = lips or INK; g.set_line_cap(C.LINE_CAP_ROUND); g.set_line_width(9 if not lips else 13); g.set_source_rgb(*rgb(c)); g.new_path()
    if mood == 'shock': oval(g, 0, y + w * .25, w * .42, w * .55); flat(g, '#3a0f10'); oval(g, 0, y + w * .5, w * .25, w * .2); flat(g, '#e8606a')
    elif mood == 'happy': g.move_to(-w, y - w * .15); g.curve_to(-w * .5, y + w * .8, w * .5, y + w * .8, w, y - w * .15); g.close_path(); flat(g, '#3a0f10'); g.save(); g.move_to(-w, y - w * .15); g.curve_to(-w * .5, y + w * .8, w * .5, y + w * .8, w, y - w * .15); g.close_path(); g.clip(); g.rectangle(-w, y - w * .3, 2 * w, w * .34); flat(g, '#fffdf2'); oval(g, 0, y + w * .62, w * .5, w * .26); flat(g, '#e8606a'); g.restore()
    elif mood == 'scared': [g.line_to(-w * .8 + w * .2 * k, y + (7 if (k + int(t * 12)) % 2 else -7)) for k in range(9)]; g.stroke()
    elif mood == 'angry': rr(g, -w * .7, y - w * .2, w * 1.4, w * .48, 9); flat(g, '#fffdf2'); rr(g, -w * .7, y - w * .2, w * 1.4, w * .48, 9); g.set_line_width(7); g.set_source_rgb(*rgb(c)); g.stroke(); [line(g, INK, 4, (-w * .7 + w * .28 * k, y - w * .2), (-w * .7 + w * .28 * k, y + w * .28)) for k in range(1, 5)]
    elif mood == 'sad': g.arc(0, y + w * .6, w * .6, 1.2 * pi, 1.8 * pi); g.stroke()
    else: g.move_to(-w * .5, y + 2); g.curve_to(-w * .1, y + 7, w * .3, y + 4, w * .55, y - 7); g.stroke()
def tears(g, y, sp, r, mood, t, seed=0):
    if mood == 'sad':
        for s in (-1, 1):
            f = (t * .8 + (s > 0) * .5 + seed * .2) % 1; x, y0 = s * (sp + r * .5), y + r + 110 * f; g.move_to(x, y0 - 22); g.curve_to(x + 20, y0 + 6, x + 13, y0 + 18, x, y0 + 18); g.curve_to(x - 13, y0 + 18, x - 20, y0 + 6, x, y0 - 22); cut(g, '#7cc4ea', 4, 0)

# ---------- things in hands
def prop(g, k, x, y, s=1, t=0):
    g.save(); g.translate(x, y); g.rotate(.06 * math.sin(t * 5))
    if k == 'sword':
        g.rotate(-.35 + .9 * math.sin(t * 9) * (1 if FX.get('swords') else .15)); poly(g, [(-11, -20), (11, -20), (9, -250), (0, -290), (-9, -250)]); cut(g, '#dfe6ea', 7, 6); line(g, '#ffffff', 4, (-3, -40), (-3, -240)); rr(g, -48, -26, 96, 18, 8); cut(g, '#e9b233', 6, 4); rr(g, -10, -10, 20, 60, 8); cut(g, '#8b2f1f', 6, 4); dot(g, 0, 56, 14); cut(g, '#e9b233', 6, 3)
    elif k == 'glue':
        rr(g, -52, -66, 104, 100, 14); cut(g, '#8a5a2b', 7, 6); rr(g, -60, -92, 120, 32, 10); cut(g, '#e9b233', 7, 4); text(g, 'GLUE', 0, 0, 40, '#fff3cf')
        for q, l in ((-30, 34), (18, 52)): g.move_to(q - 12, -62); g.curve_to(q - 12, l - 20, q - 16, l - 40 + 8 * math.sin(t * 3), q, l - 34); g.curve_to(q + 16, l - 40, q + 12, l - 20, q + 12, -62); g.close_path(); flat(g, '#fbf7e6')
    elif k == 'mug':
        g.rotate(-.25 + .2 * math.sin(t * 6)); g.new_path(); g.arc(62, -20, 34, 0, 2 * pi); g.set_line_width(26); g.set_source_rgb(*rgb(INK)); g.stroke(); g.arc(62, -20, 34, 0, 2 * pi); g.set_line_width(13); g.set_source_rgb(*rgb('#b8863a')); g.stroke(); rr(g, -58, -80, 116, 130, 14); cut(g, '#c98f3e', 8, 7); [line(g, INK, 4, (-28 + 28 * q, -60), (-28 + 28 * q, 40)) for q in range(3)]; [(rr(g, -62, v, 124, 16, 5), cut(g, '#8f98a0', 5, 0)) for v in (-52, 18)]
        for q in range(5): dot(g, -48 + q * 24, -88 - 8 * abs(math.sin(t * 4 + q)), 23); cut(g, '#fffdf2', 5, 0)
        g.rectangle(-46, -88, 92, 18); flat(g, '#fffdf2')
    elif k == 'book':
        g.scale(1.25, 1.25); poly(g, [(-100, -80), (0, -62), (100, -80), (100, 48), (0, 66), (-100, 48)]); cut(g, '#8b2f1f', 8, 7); poly(g, [(-90, -86), (0, -66), (90, -86), (90, 38), (0, 56), (-90, 38)]); cut(g, '#fdf3d3', 6, 0); line(g, INK, 4, (0, -66), (0, 56)); [line(g, '#a08a66', 4, (18, -50 + 20 * q), (78, -62 + 20 * q)) for q in range(5)]; oval(g, -44, -8, 22, 15); flat(g, '#8a5a3a'); [line(g, '#8a5a3a', 6, (-44 + s * 12, -20), (-44 + s * 24, -44)) for s in (-1, 1)]; [line(g, '#d8432b', 6, (-62, -40 + a), (-26, 20 - a)) for a in (0, 60)]
    elif k == 'secret':
        g.save(); g.rotate(-.2); rr(g, -84, -70, 168, 124, 12); cut(g, '#e3c98f', 8, 7); line(g, '#d8432b', 12, (-84, -8), (84, -8)); line(g, '#d8432b', 12, (0, -70), (0, 54)); dot(g, 0, -8, 34); cut(g, '#d8432b', 7, 4); text(g, '?', 0, 12, 58, '#fff3cf'); g.restore()
    g.restore()

# ---------- the cast (feet at 0,0)
def ruff(g, y, rx, ry, t=0, n=15):
    for lay in (1, .8):
        g.new_path()
        for k in range(n * 2 + 1): a = k * pi / n; q = 1 if k % 2 == 0 else .84; g.line_to(rx * lay * q * math.cos(a), y + ry * lay * q * math.sin(a))
        g.close_path(); cut(g, '#fffdf2' if lay == 1 else '#efe7d2', 6, 5 if lay == 1 else 0)
def moose(g, mood, act, t, d, hold):
    """Tycho's pet moose, a friendly ghost: huge antlers, a beer mug hanging on one of them, striped scarf, always slightly embarrassed."""
    gh = 1 if FX.get('ghosty') else 0; fl = 46 + 16 * math.sin(t * 2.3); g.save(); g.translate(0, -fl)
    if FX.get('tumble'): g.translate(-250 + (t * 330) % 560, -210 - 150 * abs(math.sin(t * 6.3))); g.rotate(t * 8.4); g.translate(0, 300)
    if FX.get('woozy'): g.rotate(.17 * math.sin(t * 2.6)); g.translate(26 * math.sin(t * 1.9), 0)
    p = C.RadialGradient(0, -290, 120, 0, -290, 430); p.add_color_stop_rgba(0, .72, .92, 1, .55 + .1 * math.sin(t * 4)); p.add_color_stop_rgba(1, .72, .92, 1, 0); g.set_source(p); g.new_path(); g.arc(0, -290, 430, 0, 2 * pi); g.fill()
    fur, dark, pale = '#a9683a', '#7d4626', '#e6bd8b'
    if gh: g.push_group()
    D.arms(g, 122, -205, act, mood, t, dark, d, hold, '#4a2817', 128)
    # body that ends in ghost mist
    def body():
        g.new_sub_path(); g.move_to(-118, -300); g.curve_to(-176, -220, -176, -120, -150, -40)
        n = 6
        for k in range(n): x0 = -150 + 300 * k / n; x1 = x0 + 300 / n; dy = 34 + 16 * math.sin(t * 5 + k * 1.7); g.curve_to(x0 + 10, dy, x1 - 14, dy, x1, -30 + 10 * math.sin(t * 5 + k))
        g.curve_to(176, -120, 176, -220, 118, -300); g.close_path()
    body(); cut(g, fur, 10, 0); g.save(); body(); g.clip(); q = C.LinearGradient(0, -150, 0, 30); q.add_color_stop_rgba(0, .8, .95, 1, 0); q.add_color_stop_rgba(1, .85, .97, 1, .95); g.set_source(q); g.paint(); g.restore()
    oval(g, 0, -150, 84, 96); flat(g, pale, .75)
    g.save(); g.translate(0, -330); g.rotate(.05 * math.sin(t * 2.1) + (.12 if mood == 'sad' else 0))
    for s in (-1, 1):                    # antlers
        g.save(); g.scale(s, 1); w = 3 * math.sin(t * 7) if mood in ('shock', 'scared') else 0
        g.new_path(); g.move_to(46, -92); g.curve_to(70, -150, 110, -150, 150, -132); g.curve_to(200, -112, 226, -140, 240, -176 + w)
        for x, y in ((262, -262), (222, -206), (212, -318), (174, -222), (146, -340), (124, -226), (82, -300), (88, -204)): g.line_to(x, y + w)
        g.curve_to(60, -170, 40, -140, 22, -98); g.close_path(); cut(g, '#ecd3a0', 10, 8); line(g, '#b08a52', 5, (60, -124), (110, -170), (150, -250)); line(g, '#b08a52', 5, (120, -160), (196, -190), (212, -260)); g.restore()
    g.save(); g.translate(238, -168); g.rotate(.35 * math.sin(t * 3.1 + 1)); line(g, INK, 5, (0, 0), (0, 40)); rr(g, -26, 40, 52, 62, 9); cut(g, '#c98f3e', 7, 4); [(rr(g, -28, v, 56, 9, 3), cut(g, '#8f98a0', 4, 0)) for v in (52, 82)]; [(dot(g, -18 + 18 * q, 40, 12), cut(g, '#fffdf2', 4, 0)) for q in range(3)]; g.restore()
    for s in (-1, 1):                    # ears
        e = {'sad': .7, 'scared': .5, 'shock': -.35, 'happy': -.12}.get(mood, .15) + .1 * math.sin(t * 6 + s); g.save(); g.translate(s * 92, -58); g.rotate(s * e); oval(g, s * 48, 0, 58, 27); cut(g, fur, 8, 5); oval(g, s * 48, 3, 34, 13); flat(g, '#e79a86'); g.restore()
    g.new_path(); g.move_to(-100, -40); g.curve_to(-106, -140, 106, -140, 100, -40); g.curve_to(112, 40, 126, 60, 116, 92); g.curve_to(90, 150, -90, 150, -116, 92); g.curve_to(-126, 60, -112, 40, -100, -40); g.close_path(); cut(g, fur, 10, 8)
    poly(g, [(-34, -112), (-12, -150), (0, -116), (18, -156), (34, -110)]); cut(g, dark, 6, 0)
    g.new_path(); g.move_to(-106, 60); g.curve_to(-112, 0, -60, 6, 0, 6); g.curve_to(60, 6, 112, 0, 106, 60); g.curve_to(124, 142, 60, 158, 0, 158); g.curve_to(-60, 158, -124, 142, -106, 60); g.close_path(); cut(g, pale, 9, 0)
    fl_ = 1 + (.25 * abs(math.sin(t * 9)) if mood in ('angry', 'scared', 'shock') else 0)
    for s in (-1, 1): g.save(); g.translate(s * 46, 40); g.rotate(s * .5); oval(g, 0, 0, 17 * fl_, 11 * fl_); flat(g, INK); g.restore()
    eyes(g, -44, 45, 32, mood, act, t, d, fur, dark, 1); mouth(g, 88, 52, mood, t); tears(g, -40, 45, 32, mood, t)
    if mood == 'happy' or FX.get('woozy'): [(oval(g, s * 88, 8, 24, 15), flat(g, '#e8604a', .8 if FX.get('woozy') else .45)) for s in (-1, 1)]
    g.restore()
    for k in range(7): x = -108 + 36 * k; poly(g, [(x - 19, -192 + 20 * math.sin(k * pi / 6)), (x + 19, -192 + 20 * math.sin((k + 1) * pi / 6)), (x + 19, -152 + 20 * math.sin((k + 1) * pi / 6)), (x - 19, -152 + 20 * math.sin(k * pi / 6))]); cut(g, '#d8432b' if k % 2 == 0 else '#fffdf2', 5, 0)
    g.save(); g.translate(-64, -150); g.rotate(.2 + .12 * math.sin(t * 4)); [(g.rectangle(-19, 24 * k, 38, 26), cut(g, '#d8432b' if k % 2 else '#fffdf2', 5, 0)) for k in range(4)]; g.restore()
    if gh: g.pop_group_to_source(); g.paint_with_alpha(.62 + .15 * math.sin(t * 3))
    g.restore()
def nose(g, mood, act, t, d, hold):
    """The Nose: a vain little metal nose with a crown and a ruff. Believes to be solid gold."""
    br = FX.get('brass') and t > FX.get('brass_at', 0); c1, c2 = ('#b99a4e', '#7f6a35') if br else ('#f3bf33', '#b9801c')
    for s in (-1, 1): k = math.sin(t * 13 + (s > 0) * pi) if act in ('walk', 'run') else 0; limb(g, s * 34, -80, s * 40 + 30 * k, -16 - 14 * max(0, k), 0, '#fffdf2', 18); oval(g, s * 48 + 30 * k, -12 - 14 * max(0, k), 34, 16); cut(g, '#8b2f1f', 6, 4); rr(g, s * 48 + 30 * k - 11, -28 - 14 * max(0, k), 22, 17, 4); cut(g, '#e9b233', 4, 0)
    D.arms(g, 118, -190, act, mood, t, '#fffdf2', d, hold, '#fffdf2', 112); ruff(g, -92, 140, 40)
    def shape(): g.new_sub_path(); g.move_to(-50, -432); g.curve_to(-46, -470, 46, -470, 50, -432); g.curve_to(62, -330, 92, -280, 118, -222); g.curve_to(168, -210, 178, -120, 118, -108); g.curve_to(88, -100, 60, -112, 48, -118); g.curve_to(20, -88, -20, -88, -48, -118); g.curve_to(-60, -112, -88, -100, -118, -108); g.curve_to(-178, -120, -168, -210, -118, -222); g.curve_to(-92, -280, -62, -330, -50, -432); g.close_path()
    shape(); cut(g, c1, 10, 9); g.save(); shape(); g.clip()
    g.new_path(); g.move_to(-24, -440); g.curve_to(-36, -340, -66, -290, -96, -230); g.set_line_width(15); g.set_line_cap(C.LINE_CAP_ROUND); g.set_source_rgba(1, 1, .9, .3 if br else .8); g.stroke()
    f = (t * .55) % 1.6
    if not br and f < 1: x = -260 + 520 * f; poly(g, [(x, -480), (x + 46, -480), (x - 50, -80), (x - 96, -80)]); flat(g, '#fffbe0', .5)
    if br: [(oval(g, x, y, a, b), flat(g, '#6fae93', .75)) for x, y, a, b in ((-104, -180, 26, 17), (70, -330, 16, 26), (96, -150, 24, 13), (-30, -420, 17, 10))]
    g.restore()
    for s in (-1, 1): g.save(); g.translate(s * 88, -128); g.rotate(s * .25); oval(g, 0, 0, 30, 15); flat(g, INK); g.restore()
    g.save(); g.translate(0, -300); eyes(g, 0, 37, 29, mood, act, t, d, c1, c2, 2, iris='#2d5f8a'); mouth(g, 96, 42, mood, t, seed=2); tears(g, 0, 37, 29, mood, t, 2); g.restore()
    drop = 80 * ease((t - FX.get('brass_at', 0)) * 2) if br else 0; g.save(); g.translate(40 * (drop > 0), -458 + drop * .3); g.rotate(-.08 + (.55 if br else 0) + .04 * math.sin(t * 5)); poly(g, [(-58, 0), (-68, -72), (-32, -38), (0, -92), (32, -38), (68, -72), (58, 0)]); cut(g, '#d8432b', 7, 5); [(dot(g, x, y, 10), cut(g, '#ffe7a0', 4, 0)) for x, y in ((-68, -74), (0, -94), (68, -74))]; rr(g, -62, -16, 124, 22, 8); cut(g, '#ffe7a0', 5, 0); g.restore()
    if not br and mood in ('happy', 'calm'): f = t % 1.4; f < .7 and (starp(g, 70, -400, 44 * math.sin(pi * f / .7), 9 * math.sin(pi * f / .7), 4, t), flat(g, '#ffffff'))
def nova(g, mood, act, t, d, hold):
    """Nova, the new star of 1572: a diva with lashes and red lips who always arrives late and loud."""
    g.save(); g.translate(0, -300 + 18 * math.sin(t * 2.7)); p = C.RadialGradient(0, 0, 90, 0, 0, 430); p.add_color_stop_rgba(0, .92, .9, 1, .85); p.add_color_stop_rgba(1, .6, .55, 1, 0); g.set_source(p); g.new_path(); g.arc(0, 0, 430, 0, 2 * pi); g.fill()
    dm = .75 if mood == 'sad' else 1
    for R, r, n, sp, c in ((265, 140, 12, .3, '#5a3fc0'), (232, 146, 12, -.4, '#8e74ee'), (196, 158, 24, .15, '#cfc4ff')): starp(g, 0, 0, (R + 12 * math.sin(t * 6 + R)) * dm, r, n, t * sp); cut(g, c, 8, 6)
    g.save(); g.translate(0, 20); D.arms(g, 138, 20, act, mood, t, '#5a3fc0', d, hold, '#e86aa4', 110); g.restore()
    dot(g, 0, 0, 146); cut(g, '#f6f0ff', 9, 0); eyes(g, -26, 50, 34, mood, act, t, d, '#d6c8fb', '#5a3fc0', 3, True, '#7a3fa0'); mouth(g, 58, 46, mood, t, '#cf2744', 3); [(oval(g, s * 92, 30, 24, 15), flat(g, '#ee7a5a', .55)) for s in (-1, 1)]; tears(g, -26, 50, 34, mood, t, 3)
    g.save(); g.translate(96, -122); g.rotate(.3 + .06 * math.sin(t * 4)); [(g.save(), g.rotate(q), oval(g, 34, 0, 36, 23), cut(g, '#e86aa4', 6, 3), g.restore()) for q in (0, pi)]; dot(g, 0, 0, 14); cut(g, '#cf2744', 5, 0); g.restore(); g.restore()
def person(g, mood, act, t, d, hold, robe='#7a2436', trim='#e9b233', skin='#f0c49a', hair='#c4622a', tache=None, beard=0, hat=None, metal=False, young=False, coat=False, seed=5):
    legs_ = '#3a2a4a' if not coat else '#5a6b86'; k_ = act in ('walk', 'run')
    for s in (-1, 1): k = math.sin(t * 13 + (s > 0) * pi) if k_ else (.35 * math.sin(t * 16 + (s > 0) * pi) if FX.get('drops') and mood == 'scared' else 0); fx = s * (38 if not (FX.get('drops') and mood == 'scared') else 14) + 40 * k; limb(g, s * 38, -96, fx, -16 - 16 * max(0, k), 14 * s, legs_, 26); oval(g, fx + 10 * s, -10 - 16 * max(0, k), 40, 18); cut(g, '#3a2114', 7, 4); 
    if not coat and not young: g.new_path(); w = 14 * math.sin(t * 2); g.move_to(-70, -300); g.curve_to(-170, -200, -180, -90, -190 + w, -40); g.line_to(190 + w, -40); g.curve_to(180, -90, 170, -200, 70, -300); g.close_path(); cut(g, shade(robe, .55), 9, 7)
    D.arms(g, 108, -238, act, mood, t, robe, d, hold, skin, 124)
    g.new_path(); g.move_to(-84, -306); g.curve_to(-128, -220, -104, -150, -124, -78); g.curve_to(-60, -58, 60, -58, 124, -78); g.curve_to(104, -150, 128, -220, 84, -306); g.close_path(); cut(g, robe, 10, 8)
    if coat: poly(g, [(-26, -300), (26, -300), (0, -230)]); cut(g, '#7cc4ea', 6, 0); line(g, INK, 5, (0, -230), (0, -72)); rr(g, 34, -190, 50, 44, 6); cut(g, '#fffdf2', 5, 0); line(g, '#d8432b', 8, (52, -210), (52, -180))
    else:
        line(g, trim, 12, (0, -290), (0, -72)); [(dot(g, 0, y, 9), cut(g, '#ffe7a0', 4, 0)) for y in (-240, -200, -160, -120)]; rr(g, -114, -120, 228, 24, 8); cut(g, trim, 6, 0)
        g.new_path(); g.arc(0, -286, 84, .16 * pi, .84 * pi); g.set_line_width(13); g.set_source_rgb(*rgb(INK)); g.stroke(); g.arc(0, -286, 84, .16 * pi, .84 * pi); g.set_line_width(7); g.set_source_rgb(*rgb(trim)); g.stroke(); dot(g, 0, -200, 20); cut(g, trim, 5, 3); ruff(g, -306, 134, 46)
    g.save(); g.translate(0, -420); g.rotate(.045 * math.sin(t * 2.3 + seed) + (.1 * d if mood == 'sad' else 0))
    if not coat or not hat: oval(g, 0, -26, 122, 118); cut(g, hair, 9, 6)
    for s in (-1, 1): oval(g, s * 108, 10, 22, 30); cut(g, skin, 7, 3)
    g.new_path(); g.move_to(-102, -20); g.curve_to(-104, -124, 104, -124, 102, -20); g.curve_to(106, 70, 60, 116, 0, 118); g.curve_to(-60, 116, -106, 70, -102, -20); g.close_path(); cut(g, skin, 10, 0)
    if beard: g.new_path(); g.move_to(-100, 16); g.curve_to(-70, 60, -46, 40, 0, 40); g.curve_to(46, 40, 70, 60, 100, 16); g.curve_to(96, 90, 40, 120 + 40 * beard, 0, 130 + 60 * beard); g.curve_to(-40, 120 + 40 * beard, -96, 90, -100, 16); g.close_path(); cut(g, hair, 8, 0)
    g.new_path(); [g.line_to(x, y) for x, y in ((-104, -34), (-90, -104), (-40, -134), (30, -134), (92, -104), (104, -34), (76, -70), (44, -60), (10, -84), (-26, -62), (-62, -78))]; g.close_path(); cut(g, hair, 7, 0)
    eyes(g, -22, 44, 29, mood, act, t, d, skin, shade_hex(hair, .7), seed, iris='#3b6b4a'); y = 76 if tache or beard else 66; mouth(g, y, 34, mood, t, seed=seed); tears(g, -22, 44, 29, mood, t, seed)
    if tache:
        w = 5 * math.sin(t * 3) + (9 if mood in ('shock', 'happy') else 0)
        for s in (-1, 1): g.new_path(); g.move_to(0, 38); g.curve_to(s * 40, 26, s * 78, 44, s * 96, 74 - w); g.curve_to(s * 112, 110 - w, s * 100, 140, s * 84, 150); g.curve_to(s * 88, 100, s * 50, 74, 0, 64); g.close_path(); cut(g, tache, 6, 3)
    if FX.get('flynose') and metal: oval(g, 0, 24, 15, 20); flat(g, '#c98d68')
    else:
        g.new_path(); g.move_to(-7, 4); g.curve_to(-12, 18, -32, 22, -28, 38); g.curve_to(-16, 52, 16, 52, 26, 38); g.curve_to(32, 22, 12, 18, 7, 4); g.close_path(); cut(g, '#f3bf33' if metal else shade_hex(skin, .93), 6, 3)
        if metal: line(g, '#fffbe0', 5, (-5, 10), (-11, 26)); f = t % 1.5; f < .6 and (starp(g, 12, 16, 46 * math.sin(pi * f / .6), 8 * math.sin(pi * f / .6), 4, t * 1.5), flat(g, '#ffffff'))
    if hat == 'cap': g.save(); g.translate(0, -96); g.rotate(-.07); oval(g, 0, 0, 142, 30); cut(g, '#2f2a3d', 8, 6); g.new_path(); g.move_to(-104, -6); g.curve_to(-116, -96, 100, -112, 104, -8); g.close_path(); cut(g, '#3d3650', 8, 0); line(g, trim, 11, (-98, -14), (98, -14)); q = .12 * math.sin(t * 4); g.translate(86, -22); g.rotate(-.5 + q); g.new_path(); g.move_to(0, 0); g.curve_to(30, -50, 90, -86, 160, -70); g.curve_to(120, -34, 60, 0, 0, 0); g.close_path(); cut(g, '#fffdf2', 6, 4); g.restore()
    if hat == 'crown': g.save(); g.translate(0, -92); poly(g, [(-96, 8), (-112, -100), (-56, -48), (0, -124), (56, -48), (112, -100), (96, 8)]); cut(g, '#f3bf33', 9, 7); [(dot(g, x, y, 13), cut(g, c, 5, 0)) for x, y, c in ((-112, -102, '#d8432b'), (0, -126, '#24439c'), (112, -102, '#d8432b'))]; rr(g, -102, -16, 204, 34, 9); cut(g, '#ffe7a0', 6, 0); g.restore()
    if coat:   # goggles on the forehead
        line(g, INK, 14, (-104, -84), (104, -84)); [(oval(g, s * 42, -88, 40, 29), cut(g, '#7cc4ea', 8, 4)) for s in (-1, 1)]
    g.restore()
def shade_hex(h, k): return '#%02x%02x%02x' % tuple(int(255 * v) for v in shade(h, k))
P = lambda **kw: lambda g, mood, act, t, d, hold: person(g, mood, act, t, d, hold, **kw)
ty = P(tache='#c4622a', hat='cap', metal=True); tyn = P(robe='#7a2436', young=True, seed=5); cousin = P(robe='#2f6b52', hair='#3b2216', young=True, trim='#d9dfe6', skin='#e9b98d', seed=8)
king = P(robe='#24439c', hair='#d9a441', beard=.6, tache='#d9a441', hat='crown', seed=9); lord = P(robe='#6a3f8a', hair='#2b1d18', tache='#2b1d18', hat='cap', trim='#d9dfe6', seed=15); kep = P(robe='#3b3a46', hair='#33231a', beard=.9, trim='#9aa3ad', seed=11); doc = P(robe='#f4f6f2', hair='#4a3a5a', coat=True, skin='#b77a50', seed=13)
CASTDRAW = dict(moose=moose, nose=nose, nova=nova, ty=ty, tyn=tyn, cousin=cousin, lord=lord, king=king, kep=kep, doc=doc)
D.HOST = 'moose'; D.cut = cut; D.limb = limb; D.prop = prop; D.DRAW.update(CASTDRAW)
D.FACE.update(moose=385, nose=300, nova=320, ty=470, tyn=470, cousin=470, lord=470, king=465, kep=470, doc=470)
D.TOP.update(moose=700, nose=575, nova=575, ty=650, tyn=625, cousin=625, lord=650, king=725, kep=620, doc=620)
D.ZOOM.update(moose=1.36, nose=1.5, nova=1.4, ty=1.45, tyn=1.5, cousin=1.5, lord=1.4, king=1.35, kep=1.45, doc=1.5)
D.SIZE.update(moose=1.08, nose=1.02, nova=1.02, ty=1.1, tyn=1.1, cousin=1.1, lord=1.1, king=1.08, kep=1.1, doc=1.1)

# ---------- places
def wash(g, a, b):
    q = C.LinearGradient(0, 0, 0, FLOOR); q.add_color_stop_rgb(0, *rgb(a)); q.add_color_stop_rgb(1, *rgb(b)); g.set_source(q); g.paint()
def hatch(g, r, x, y, w, h, n, a=.2, sl=30):
    g.save(); g.rectangle(x, y, w, h); g.clip(); g.new_path()
    for k in range(n): q = x + (w + sl) * k / n; g.move_to(q + r.uniform(-4, 4), y); g.line_to(q - sl, y + h)
    g.set_line_width(2.5); g.set_source_rgba(.17, .1, .07, a); g.stroke(); g.restore()
def starry(g, r, n, y1): [(starp(g, r.randint(10, W - 10), r.randint(20, y1), q, q * .35, 4), flat(g, r.choice(['#ffe7a0', '#f3bf33', '#fffdf2']))) for q in (r.choice([6, 8, 10, 16]) for _ in range(n))]
def bricks(g, r, x, y, w, h, col, bw=120, bh=62):
    g.save(); g.rectangle(x, y, w, h); g.clip(); g.set_source_rgb(*rgb(col)); g.paint()
    for j in range(int(h / bh) + 1):
        for i in range(-1, int(w / bw) + 2): g.rectangle(x + i * bw + (j % 2) * bw / 2 + 3, y + j * bh + 3, bw - 6, bh - 6); flat(g, shade(col, r.uniform(.86, 1.12))); r.random() < .3 and hatch(g, r, x + i * bw + (j % 2) * bw / 2 + 8, y + j * bh + 8, bw - 20, bh - 16, 7, .16)
    g.restore()
def window(g, x, y, w, h, night=False):
    def p(): g.new_sub_path(); g.move_to(x, y + h); g.line_to(x, y + w / 2); g.arc(x + w / 2, y + w / 2, w / 2, pi, 2 * pi); g.line_to(x + w, y + h); g.close_path()
    p(); cut(g, '#24439c' if night else '#a9d6e2', 14, 8); g.save(); p(); g.clip(); g.set_line_width(5); g.set_source_rgb(*rgb(INK))
    for k in range(-8, 14): g.move_to(x + k * 44, y); g.line_to(x + k * 44 + h, y + h); g.move_to(x + k * 44, y); g.line_to(x + k * 44 - h, y + h)
    g.stroke(); g.restore()
def tree(g, r, x, y, s, a=-pi / 2, dep=0):
    if dep > 5: return
    x1, y1 = x + s * math.cos(a), y + s * math.sin(a); line(g, '#1c1420', max(3, 34 * .62 ** dep), (x, y), (x1, y1)); [tree(g, r, x1, y1, s * r.uniform(.66, .8), a + q + r.uniform(-.15, .15), dep + 1) for q in (-.45, .42)]
def castle(g, x, y, s, col='#d98a5a'):
    g.save(); g.translate(x, y); g.scale(s, s)
    for tx, tw, th in ((-230, 100, 330), (230, 100, 330), (-120, 120, 260), (120, 120, 260), (0, 150, 420)):
        g.rectangle(tx - tw / 2, -th, tw, th); cut(g, col, 8, 7); g.new_path(); g.move_to(tx - tw / 2 - 14, -th); g.curve_to(tx - tw / 2, -th - 70, tx - 20, -th - 70, tx, -th - 130); g.curve_to(tx + 20, -th - 70, tx + tw / 2, -th - 70, tx + tw / 2 + 14, -th); g.close_path(); cut(g, '#3f8f7a', 8, 5); dot(g, tx, -th - 138, 11); cut(g, '#f3bf33', 4, 0); rr(g, tx - 16, -th + 44, 32, 56, 16); cut(g, '#ffe7a0', 6, 0)
    rr(g, -34, -100, 68, 110, 34); cut(g, '#6b3a1c', 7, 0); g.restore()
def shelf(g, r, x, y, w, h):
    g.rectangle(x, y, w, h); cut(g, '#6b3f1f', 12, 12)
    for j in range(int(h / 170)):
        yy = y + 24 + j * 170; g.rectangle(x + 18, yy, w - 36, 142); flat(g, '#3a2114'); q = x + 24
        while q < x + w - 60: bw, bh = r.randint(24, 46), r.randint(84, 132); g.rectangle(q, yy + 142 - bh, bw, bh); cut(g, r.choice(['#8b2f1f', '#2f6b52', '#24439c', '#c98f3e', '#7a2436', '#e3c98f']), 5, 0); line(g, '#f3bf33', 4, (q + 6, yy + 142 - bh + 18), (q + bw - 6, yy + 142 - bh + 18)); q += bw + 5
FL = dict(duel='#5b6a86', hall='#b5652f', study='#9a5a30', sky='#2c4a5e', island='#7aa04a', tower='#a98a63', throne='#a8322a', under='#4a2a1a', stairs='#837866', lab='#9db9b4', burst='#c9502a')
def background(kind):
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); r = random.Random(kind)
    if kind == 'duel':
        wash(g, '#141b3f', '#3f5284'); starry(g, r, 60, 900); dot(g, 830, 640, 96); cut(g, '#ffe7a0', 9, 0); [(dot(g, 830 + a, 640 + b, q), flat(g, '#e0bf68')) for a, b, q in ((-30, -20, 18), (28, 26, 24), (24, -40, 10))]
        poly(g, [(-20, 1420), (-20, 1080), (90, 1080), (90, 900), (150, 760), (210, 900), (210, 1100), (380, 1100), (450, 1010), (520, 1100), (520, 1420)]); flat(g, '#1d2550'); [(rr(g, x, y, 24, 44, 12), flat(g, '#f3bf33')) for x, y in ((138, 960), (60, 1160), (300, 1180), (438, 1160))]
        tree(g, r, 40, 1440, 230); tree(g, r, 1040, 1440, 250); bricks(g, r, 0, 1270, W, 170, '#5a5f7e'); g.rectangle(-20, 1246, W + 40, 34); cut(g, '#dfe8f2', 8, 6)
    elif kind == 'hall':
        bricks(g, r, 0, 0, W, FLOOR, '#c99a68'); window(g, 90, 640, 170, 340); window(g, 820, 640, 170, 340)
        for x, c in ((400, '#8b2f1f'),): g.rectangle(x - 40, 560, 360, 460); cut(g, c, 12, 12); g.rectangle(x - 10, 590, 300, 400); cut(g, '#24439c', 7, 0); starp(g, 540, 780, 120, 56, 8); cut(g, '#f3bf33', 8, 6); [(dot(g, 540 + 118 * math.cos(k), 780 + 150 * math.sin(k), 9), flat(g, '#ffe7a0')) for k in range(6)]; [(poly(g, [(x - 40 + k * 45, 1020), (x + 5 + k * 45, 1020), (x - 18 + k * 45, 1060)]), cut(g, '#f3bf33', 5, 0)) for k in range(8)]
        g.rectangle(-20, 1200, W + 40, 60); cut(g, '#fffdf2', 9, 10); [(g.move_to(k * 120 - 60, 1256), g.curve_to(k * 120 - 40, 1330, k * 120 + 40, 1330, k * 120 + 60, 1256), g.close_path(), cut(g, '#fffdf2', 7, 0)) for k in range(10)]; g.rectangle(-20, 1320, W + 40, 130); flat(g, '#5a2f18')
        for x, k in ((110, 0), (330, 1), (540, 2), (760, 3), (970, 0)):
            if k == 0: oval(g, x, 1190, 84, 18); cut(g, '#d9dfe6', 6, 5); oval(g, x, 1150, 62, 44); cut(g, '#b5652f', 8, 0); line(g, '#fffdf2', 14, (x + 50, 1146), (x + 86, 1120))
            elif k == 1: [(dot(g, x + a, 1180 + b, 24), cut(g, c, 6, 0)) for a, b, c in ((-30, 0, '#d8432b'), (24, 0, '#7aa04a'), (-4, -34, '#e9b233'))]
            elif k == 2: rr(g, x - 60, 1130, 120, 70, 30); cut(g, '#e3b06a', 7, 5); [line(g, INK, 5, (x - 30 + 28 * q, 1140), (x - 16 + 28 * q, 1164)) for q in range(3)]
            else: rr(g, x - 32, 1110, 64, 90, 12); cut(g, '#c98f3e', 7, 5); [(dot(g, x - 24 + 16 * q, 1108, 15), cut(g, '#fffdf2', 4, 0)) for q in range(4)]
    elif kind == 'study':
        wash(g, '#e8c58e', '#d6a566'); [(starp(g, 60 + (k % 9) * 122, 480 + (k // 9) * 130, 14, 6, 4), flat(g, '#c98f3e')) for k in range(63)]; shelf(g, r, -30, 620, 330, 830); shelf(g, r, 800, 620, 330, 830); window(g, 440, 600, 220, 420, True)
        g.rectangle(330, 1180, 430, 40); cut(g, '#8a4f28', 9, 9); [(g.rectangle(x, 1220, 36, 230), cut(g, '#6b3a1c', 7, 5)) for x in (360, 690)]; line(g, INK, 12, (660, 1180), (660, 1140)); dot(g, 660, 1080, 66); cut(g, '#7cc4ea', 8, 6); [(oval(g, 660 + a, 1080 + b, c, e), flat(g, '#7aa04a')) for a, b, c, e in ((-24, -20, 26, 18), (26, 18, 22, 26), (-14, 36, 18, 10))]; g.new_path(); g.arc(660, 1080, 78, -1.2, 1.9); g.set_line_width(10); g.set_source_rgb(*rgb('#c98f3e')); g.stroke(); [(g.rectangle(400 - k * 4, 1156 - k * 26, 130, 26), cut(g, ('#8b2f1f', '#2f6b52', '#e3c98f')[k], 6, 3)) for k in range(3)]
    elif kind == 'sky':
        wash(g, '#101a4a', '#3a5aa8'); starry(g, r, 95, 1300)
        for pts in (((120, 620), (220, 700), (190, 820), (320, 880), (420, 800)), ((700, 560), (800, 640), (930, 600), (1000, 720)), ((620, 980), (740, 930), (860, 1000), (960, 940))): g.new_path(); [g.line_to(*p) for p in pts]; g.set_dash([10, 12]); g.set_line_width(5); g.set_source_rgb(*rgb('#f3bf33')); g.stroke(); g.set_dash([]); [(starp(g, x, y, 24, 9, 6), cut(g, '#ffe7a0', 4, 0)) for x, y in pts]
        for k, y in ((0, 1180), (1, 1290)): g.move_to(-20, H); g.line_to(-20, y); g.curve_to(250, y - 120 + 60 * k, 420, y + 70, 640, y); g.curve_to(820, y - 60, 960, y - 100 + 80 * k, W + 20, y); g.line_to(W + 20, H); g.close_path(); cut(g, ('#2a3f78', '#24365f')[k], 8, 0)
    elif kind == 'island':
        wash(g, '#7fc3dd', '#f7e3ad'); dot(g, 880, 620, 90); [(g.save(), g.translate(880, 620), g.rotate(k * pi / 8), poly(g, [(104, -14), (104, 14), (158, 0)]), cut(g, '#e9b233', 5, 0), g.restore()) for k in range(16)]; dot(g, 880, 620, 90); cut(g, '#f3bf33', 9, 0)
        for x, y, q in ((150, 640, 1), (560, 560, .8), (330, 820, .7)): [(dot(g, x + a * q, y + b * q, c * q), cut(g, '#fffdf2', 6, 0)) for a, b, c in ((-60, 10, 40), (60, 12, 38), (0, -10, 56))]; g.rectangle(x - 70 * q, y - 8 * q, 140 * q, 40 * q); flat(g, '#fffdf2')
        g.rectangle(-20, 1080, W + 40, 400); cut(g, '#3f8fb0', 8, 0); g.move_to(180, 1190); g.curve_to(220, 1060, 420, 1030, 560, 1030); g.curve_to(760, 1030, 900, 1080, 930, 1190); g.close_path(); cut(g, '#fff3d6', 8, 0); g.move_to(170, 1130); g.curve_to(240, 1020, 420, 1010, 560, 1010); g.curve_to(760, 1010, 900, 1050, 945, 1130); g.curve_to(760, 1090, 420, 1090, 170, 1130); g.close_path(); cut(g, '#7aa04a', 8, 0); castle(g, 560, 1052, .78)
    elif kind == 'tower':
        wash(g, '#101a4a', '#33509c'); starry(g, r, 70, 1000); bricks(g, r, 0, 1010, W, 440, '#b89468'); [(g.rectangle(x, 930, 130, 90), cut(g, '#b89468', 9, 0)) for x in range(-40, W, 210)]
        g.save(); g.translate(540, 1330)     # the great quadrant
        g.new_path(); g.arc(0, -40, 460, pi * 1.02, pi * 1.98); g.arc_negative(0, -40, 380, pi * 1.98, pi * 1.02); g.close_path(); cut(g, '#d9a441', 11, 10)
        for k in range(31): a = pi * (1.03 + .94 * k / 30); q = 400 if k % 5 else 380; line(g, INK, 4, (q * math.cos(a), -40 + q * math.sin(a)), (446 * math.cos(a), -40 + 446 * math.sin(a)))
        line(g, INK, 34, (0, 60), (0, -40)); line(g, '#a86a2c', 22, (0, 60), (0, -40)); g.restore()
    elif kind == 'throne':
        wash(g, '#6e1f28', '#a5362e'); [(g.rectangle(x, -80, 74, FLOOR + 80), cut(g, '#e3c98f', 9, 8), hatch(g, r, x + 44, 0, 28, FLOOR, 5, .3, 0)) for x in (60, 330, 676, 946)]; [(rr(g, x - 16, 1360, 106, 70, 8), cut(g, '#c98f3e', 8, 5)) for x in (60, 330, 676, 946)]
        rr(g, 420, 740, 240, 700, 100); cut(g, '#c98f3e', 12, 10); rr(g, 450, 790, 180, 400, 80); cut(g, '#7a2436', 8, 0); dot(g, 540, 740, 34); cut(g, '#d8432b', 7, 0); rr(g, 400, 1200, 280, 70, 18); cut(g, '#d9a441', 9, 7)
        for x in (200, 880): g.rectangle(x - 62, 560, 124, 420); cut(g, '#24439c', 9, 9); poly(g, [(x - 62, 980), (x, 920), (x + 62, 980)]); flat(g, '#6e1f28'); starp(g, x, 740, 48, 22, 6); cut(g, '#f3bf33', 6, 0)
    elif kind == 'under':
        wash(g, '#1a0f14', '#3a2116'); [(g.rectangle(x, 640, 70, 820), cut(g, '#6b3a1c', 10, 9)) for x in (60, 950)]
        for x, c in ((210, '#7a2436'), (400, '#2f6b52'), (660, '#24439c'), (850, '#c98f3e')): [(limb(g, x + s * 34, 640, x + s * 38, 1040, 0, c, 34), oval(g, x + s * 50, 1060, 48, 22), cut(g, '#2b1a12', 7, 0), rr(g, x + s * 50 - 14, 1036, 28, 22, 4), cut(g, '#f3bf33', 5, 0)) for s in (-1, 1)]
        g.rectangle(-20, 560, W + 40, 110); cut(g, '#fffdf2', 10, 14); [(g.move_to(k * 136 - 70, 666), g.curve_to(k * 136 - 50, 790, k * 136 + 50, 790, k * 136 + 66, 666), g.close_path(), cut(g, '#fffdf2', 8, 9), line(g, '#d8432b', 6, (k * 136 - 40, 700), (k * 136, 730), (k * 136 + 36, 700))) for k in range(9)]
    elif kind == 'stairs':
        bricks(g, r, 0, 0, W, FLOOR, '#8f8674', 150, 78); window(g, 800, 580, 170, 300, True)
        for k in range(9): g.rectangle(-20, 700 + k * 84, 130 + k * 104, 90); cut(g, shade('#b5aa92', 1.05 - .04 * k), 9, 9); hatch(g, r, 60 + k * 104, 712 + k * 84, 46, 70, 6, .3, 12)
        line(g, INK, 26, (190, 560), (1060, 1260)); line(g, '#a8672e', 14, (190, 560), (1060, 1260))
    elif kind == 'lab':
        wash(g, '#e6f1ea', '#bcd8d2'); [(line(g, '#a9c8c2', 4, (0, y), (W, y))) for y in range(480, FLOOR, 110)]; [(line(g, '#a9c8c2', 4, (x, 480), (x, FLOOR))) for x in range(40, W, 125)]
        rr(g, 330, 600, 420, 330, 20); cut(g, '#24364f', 12, 12); g.new_path(); [g.line_to(360 + 9 * k, 880 - 20 * abs(math.sin(k * .5)) - (190 * math.exp(-((k - 13) / 1.8) ** 2) + 150 * math.exp(-((k - 27) / 1.8) ** 2))) for k in range(41)]; g.set_line_width(9); g.set_source_rgb(*rgb('#7df0b0')); g.stroke()
        g.rectangle(-20, 1200, W + 40, 50); cut(g, '#fffdf2', 9, 9); g.rectangle(-20, 1250, W + 40, 200); cut(g, '#7f9fb0', 8, 0)
        for x, c in ((110, '#7aa04a'), (210, '#d8432b'), (900, '#e9b233')): poly(g, [(x - 16, 1080), (x + 16, 1080), (x + 16, 1120), (x + 52, 1200), (x - 52, 1200), (x - 16, 1120)]); cut(g, '#dff4f4', 7, 5); poly(g, [(x - 30, 1160), (x + 30, 1160), (x + 46, 1196), (x - 46, 1196)]); flat(g, c)
        line(g, INK, 32, (1000, 1190), (960, 1060)); line(g, '#c9d2d6', 20, (1000, 1190), (960, 1060)); line(g, INK, 46, (950, 1130), (985, 1010)); line(g, '#5a6b86', 34, (950, 1130), (985, 1010))
    elif kind == 'burst': wash(g, '#f3bf33', '#e2762c')
    D.grain(g, 7, .05); G = C.ImageSurface(C.FORMAT_ARGB32, W, H); g = C.Context(G); c = FL[kind]
    if kind in ('hall', 'throne', 'tower', 'stairs', 'lab'):       # tiles in perspective
        g.rectangle(-20, FLOOR - 40, W + 40, H); cut(g, c, 8, 10); g.save(); g.rectangle(0, FLOOR - 34, W, H); g.clip()
        for j in range(7):
            y0, y1 = FLOOR - 34 + 470 * (j / 7) ** 1.6, FLOOR - 34 + 470 * ((j + 1) / 7) ** 1.6; f0, f1 = 1 + (y0 - FLOOR) / 420, 1 + (y1 - FLOOR) / 420
            for i in range(-9, 9): ((i + j) % 2 == 0) and (poly(g, [(540 + i * 120 * f0, y0), (540 + (i + 1) * 120 * f0, y0), (540 + (i + 1) * 120 * f1, y1), (540 + i * 120 * f1, y1)]), flat(g, shade(c, .74)))
        g.restore()
    elif kind in ('study', 'under'):
        g.rectangle(-20, FLOOR - 40, W + 40, H); cut(g, c, 8, 10); [line(g, INK, 4, (540 + (k - 6) * 110, FLOOR - 30), (540 + (k - 6) * 230, H)) for k in range(13)]
        if kind == 'study': oval(g, 540, FLOOR + 70, 470, 96); cut(g, '#8b2f1f', 9, 6); oval(g, 540, FLOOR + 70, 420, 78); cut(g, '#c98f3e', 5, 0); oval(g, 540, FLOOR + 70, 396, 70); cut(g, '#24439c', 5, 0)
    else:
        g.move_to(-20, H + 20); g.line_to(-20, FLOOR - 40); [g.curve_to(k * 180 + 40, FLOOR - 62 + r.uniform(-9, 9), k * 180 + 110, FLOOR - 22, k * 180 + 180, FLOOR - 40) for k in range(6)]; g.line_to(W + 20, H + 20); g.close_path(); cut(g, c if kind != 'duel' else '#cfdcec', 9, 10)
        if kind == 'island': [(line(g, '#4f7a30', 6, (x, y), (x - 9, y - 26)), line(g, '#4f7a30', 6, (x, y), (x + 8, y - 28))) for x, y in ((r.randint(10, 1070), r.randint(FLOOR + 10, H - 60)) for _ in range(60))]; [(dot(g, x, y, 10), cut(g, q, 4, 0)) for x, y, q in ((r.randint(10, 1070), r.randint(FLOOR + 40, H - 60), r.choice(['#d8432b', '#fffdf2', '#f3bf33'])) for _ in range(24))]
        if kind in ('duel', 'sky'): hatch(g, r, 0, FLOOR + 60, W, 420, 60, .14, 120)
    q = C.LinearGradient(0, FLOOR - 40, 0, H); q.add_color_stop_rgba(0, .1, .04, 0, 0); q.add_color_stop_rgba(1, .1, .04, 0, .5); g.set_operator(C.OPERATOR_ATOP); g.set_source(q); g.paint(); g.set_operator(C.OPERATOR_OVER)
    from PIL import Image, ImageFilter
    N = C.ImageSurface(C.FORMAT_ARGB32, W + 400, H); g = C.Context(N); r = random.Random(kind + 'n'); col = shade(c, .36)
    for x in (30, 250, 1150, 1360):
        if kind in ('duel', 'island', 'sky'): [(poly(g, [(x + q * 34 - 26, H + 10), (x + q * 34 + 26, H + 10), (x + q * 60 + r.uniform(-20, 20), H - r.uniform(170, 330))]), flat(g, col)) for q in range(-3, 4)]
        elif kind in ('hall', 'under', 'throne', 'study'): rr(g, x - 30, H - 250, 60, 280, 16); flat(g, '#e8d9b0' if kind != 'under' else col); p = C.RadialGradient(x, H - 285, 6, x, H - 285, 130); p.add_color_stop_rgba(0, 1, .85, .4, .95); p.add_color_stop_rgba(1, 1, .5, .1, 0); g.set_source(p); g.new_path(); g.arc(x, H - 285, 130, 0, 2 * pi); g.fill()
    im = Image.frombuffer('RGBA', (W + 400, H), bytes(N.get_data()), 'raw', 'RGBA', N.get_stride(), 1).filter(ImageFilter.GaussianBlur(14)); N = C.ImageSurface.create_for_data(bytearray(im.tobytes()), C.FORMAT_ARGB32, W + 400, H, (W + 400) * 4)
    return s, G, N

def flame(g, x, y, s, t):
    f = 1 + .16 * math.sin(t * 13 + x); p = C.RadialGradient(x, y, 4, x, y, 230 * s); p.add_color_stop_rgba(0, 1, .8, .3, .5 * f); p.add_color_stop_rgba(1, 1, .5, .1, 0); g.set_source(p); g.new_path(); g.arc(x, y, 230 * s, 0, 2 * pi); g.fill(); w = 9 * math.sin(t * 9 + x)
    for k, c in ((1, '#e2762c'), (.6, '#ffd95c')): g.new_path(); g.move_to(x, y + 34 * s); g.curve_to(x - 34 * s * k, y + 30 * s, x - 26 * s * k, y - 10 * s, x + w * s * k, y - 62 * s * k * f); g.curve_to(x + 26 * s * k, y - 10 * s, x + 34 * s * k, y + 30 * s, x, y + 34 * s); g.close_path(); cut(g, c, 5 if k == 1 else 0, 0)
def shows(g, sc, t, i):
    """moving things behind the characters"""
    pl = sc['place']; r = random.Random(i + 50)
    if pl == 'burst':
        g.save(); g.translate(540, 1050); g.rotate(t * .2); [(poly(g, [(0, 0), (1900 * math.cos(k * pi / 8), 1900 * math.sin(k * pi / 8)), (1900 * math.cos(k * pi / 8 + pi / 16), 1900 * math.sin(k * pi / 8 + pi / 16))]), flat(g, '#d8432b' if k % 2 else '#fff0c0', .75)) for k in range(16)]; g.restore(); starp(g, 540, 1060, 480 + 14 * math.sin(t * 8), 400, 20, -t * .25); cut(g, '#ffe7a0', 10, 9)
    if pl == 'duel':
        flame(g, 180, 1215, 1.1, t); line(g, INK, 26, (180, 1250), (180, 1440)); line(g, '#6b3a1c', 14, (180, 1250), (180, 1440))
    if pl == 'hall': [flame(g, x, 1090, .55, t) or (rr(g, x - 13, 1112, 26, 88, 6), cut(g, '#f6ead0', 6, 0)) for x in (220, 440, 655, 870)]
    if pl == 'study': flame(g, 590, 1118, .5, t); rr(g, 578, 1136, 24, 46, 5); cut(g, '#f6ead0', 6, 0)
    if pl == 'throne': [flame(g, x, 1130, .8, t) for x in (300, 780)]
    if pl in ('sky', 'tower', 'duel'):
        for k in range(26): x, y, a = r.uniform(0, W), r.uniform(450, 1080), r.uniform(0, 6); q = 17 * max(0, math.sin(t * 2.6 + a)); starp(g, x, y, q, q * .25, 4, .3); flat(g, '#fffdf2')
        f = (t * .5 + r.random()) % 1.4
        if f < .5: x, y = 1000 - 1400 * f, 560 + 560 * f; q = C.LinearGradient(x, y, x + 260, y - 104); q.add_color_stop_rgba(0, 1, 1, .85, 1); q.add_color_stop_rgba(1, 1, 1, .85, 0); g.move_to(x, y); g.line_to(x + 260, y - 104); g.set_line_width(9); g.set_source(q); g.stroke(); starp(g, x, y, 26, 10, 5, t * 9); flat(g, '#ffffff')
    if pl == 'island':
        for k in range(5):
            y = 1160 + 46 * k; g.new_path(); [g.line_to(x, y + 9 * math.sin(x * .02 + t * (2 + .4 * k) + k * 2)) for x in range(-20, W + 40, 30)]; g.set_line_width(5); g.set_source_rgba(1, 1, .95, .75); (y > 1190) and g.stroke(); g.new_path()
        for k in range(4): x = (r.uniform(0, W) + t * r.uniform(60, 120)) % (W + 200) - 100; y = r.uniform(680, 960) + 14 * math.sin(t * 2 + k); w = 24 * math.sin(t * 9 + k); g.new_path(); g.move_to(x - 40, y - w); g.curve_to(x - 20, y - w - 14, x - 8, y - 6, x, y); g.curve_to(x + 8, y - 6, x + 20, y - w - 14, x + 40, y - w); g.set_line_width(8); g.set_source_rgb(*rgb(INK)); g.stroke()
        if not sc.get('novashow'): x = 60 + (t * 46) % 300; y = 1250 + 8 * math.sin(t * 3); g.save(); g.translate(x, y); g.rotate(.06 * math.sin(t * 2.4)); poly(g, [(-70, 0), (70, 0), (46, 40), (-46, 40)]); cut(g, '#8a4f28', 7, 0); line(g, INK, 8, (0, 0), (0, -130)); g.move_to(4, -126); g.curve_to(70, -100, 70, -50, 4, -16); g.close_path(); cut(g, '#fffdf2', 7, 0); g.restore()
    if pl == 'tower': g.save(); g.translate(540, 1290); g.rotate(-.9 + .9 * math.sin(t * .8)); g.rectangle(-16, -470, 32, 480); cut(g, '#f3bf33', 8, 6); [(rr(g, -30, y, 60, 34, 8), cut(g, '#d8432b', 7, 0)) for y in (-470, -120)]; g.restore()
    if sc.get('eyes'):          # somebody sits in the dark
        ex = 800 if len(sc['cast']) == 1 else 530
        for s in (-1, 1): x = ex + s * 34; b = (t + .2) % 1.9 < .13; oval(g, x, 960, 27, 3 if b else 30); flat(g, '#ffe7a0'); b or (dot(g, x + 9 * math.sin(t * 1.7), 962, 12), flat(g, INK))
        g.new_path(); g.arc(ex, 1000, 40, .15 * pi, .85 * pi); g.set_line_width(8); g.set_source_rgb(*rgb('#ffe7a0')); g.stroke()
    if sc.get('eyeball'):
        g.save(); g.translate(540, 760); q = 1 + .04 * math.sin(t * 5); g.scale(q, q); [line(g, '#ffe7a0', 10, (250 * math.cos(a), 190 * math.sin(a)), (330 * math.cos(a), 250 * math.sin(a))) for a in [k * pi / 8 + t * .3 for k in range(16)]]; oval(g, 0, 0, 230, 160); cut(g, '#fffdf2', 12, 10); dot(g, 60 * math.sin(t * 1.5), 0, 92); cut(g, '#3b8f6a', 8, 0); dot(g, 60 * math.sin(t * 1.5), 0, 46); flat(g, '#150b06'); starp(g, 60 * math.sin(t * 1.5) - 24, -26, 24, 9, 4); flat(g, '#ffffff'); g.restore()
    if sc.get('clock'):
        g.save(); g.translate(540, 830); dot(g, 0, 0, 150); cut(g, '#fff3d6', 12, 10); [(g.save(), g.rotate(k * pi / 6), g.rectangle(-6, -134, 12, 26), flat(g, INK), g.restore()) for k in range(12)]
        for L_, w, v in ((78, 18, t * 1.4), (116, 11, t * 17)): g.save(); g.rotate(v); g.rectangle(-w / 2, -L_, w, L_ + 14); flat(g, '#d8432b' if w < 12 else INK); g.restore()
        g.restore()
    if sc.get('vanish'):
        q = (t * .55) % 1; g.save(); g.translate(400 + 330 * q, 1120 - 280 * math.sin(pi * q)); g.rotate(q * 5); a = 1 - q; rr(g, -64, -50, 128, 92, 10); g.set_source_rgba(1, .9, .6, a); g.fill_preserve(); g.set_source_rgba(.17, .1, .07, a); g.set_line_width(8); g.stroke(); g.restore(); [(starp(g, 400 + 330 * q - 40 * k, 1120 - 280 * math.sin(pi * max(0, q - .06 * k)), 20, 7, 4, t * 4), flat(g, '#ffe7a0', a)) for k in range(1, 5)]
def rain(g, sc, t, i):
    """things flying through the picture, in front"""
    r = random.Random(i + 9)
    def fall(n, v0, v1, fn, up=False):
        for k in range(n): x, y0, v, w = r.uniform(0, W), r.uniform(0, H + 200), r.uniform(v0, v1), r.uniform(1.5, 5); y = (y0 + t * v) % (H + 240) - 120; y = H - y if up else y; g.save(); g.translate(x + 40 * math.sin(t * w * .7 + k), y); g.rotate(math.sin(t * w + k) * .9); fn(k); g.restore()
    if sc['place'] == 'duel': fall(60, 120, 300, lambda k: (dot(g, 0, 0, 4 + k % 6), flat(g, '#ffffff', .85)))
    if sc.get('money'): fall(26, 420, 800, lambda k: (oval(g, 0, 0, 34 * abs(math.cos(t * 5 + k)) + 5, 34), cut(g, '#f3bf33', 6, 3)))
    if sc.get('pages'): fall(11, 330, 620, lambda k: (g.rectangle(-46, -60, 92, 120), cut(g, '#fdf3d3', 6, 4), [line(g, '#a08a66', 5, (-30, -36 + q * 22), (30 if q % 2 else 12, -36 + q * 22)) for q in range(4)]))
    if sc.get('gluey'): fall(12, 160, 330, lambda k: (dot(g, 0, 0, 14 + k % 12), cut(g, '#fbf7e6', 5, 3)))
    if sc.get('beer'): fall(30, 160, 420, lambda k: (dot(g, 0, 0, 8 + k % 18), g.set_source_rgba(1, .95, .7, .55), g.fill_preserve(), g.set_source_rgba(1, 1, 1, .95), g.set_line_width(4), g.stroke()), True)
    if sc.get('hearts'): fall(12, 200, 420, lambda k: (g.scale(.8 + .1 * (k % 5), .8 + .1 * (k % 5)), g.move_to(0, 34), g.curve_to(-70, -14, -34, -56, 0, -20), g.curve_to(34, -56, 70, -14, 0, 34), g.close_path(), cut(g, '#d8432b', 6, 3)), True)
    if sc.get('drops'): fall(16, 700, 1100, lambda k: (g.rotate(-math.sin(t * 2 + k) * .9), g.move_to(0, -30), g.curve_to(26, 6, 18, 24, 0, 24), g.curve_to(-18, 24, -26, 6, 0, -30), cut(g, '#7cc4ea', 5, 0)))
    if sc.get('sparks') or any(c.get('act') == 'cheer' for c in sc['cast']): fall(34, 330, 700, lambda k: (starp(g, 0, 0, 20, 8, 5) if k % 2 else g.rectangle(-14, -8, 28, 16), cut(g, ('#d8432b', '#24439c', '#f3bf33', '#fffdf2', '#2f6b52')[k % 5], 4, 0)))
    if sc.get('flynose'):
        t0 = sc.get('turn', 1.2)
        if t > t0 - .25:
            q = (t - t0 + .25); x = 460 + 330 * q - 120 * q * q * .6; y = 1150 - 900 * q + 620 * q * q; y = min(y, FLOOR + 60 + 0 * q); g.save(); g.translate(x, y); g.rotate(q * 7 if y < FLOOR + 60 else 7 * 2.0); g.scale(1.5, 1.5)
            g.new_path(); g.move_to(-14, -50); g.curve_to(-20, 0, -56, 16, -46, 42); g.curve_to(-28, 64, 28, 64, 46, 42); g.curve_to(56, 16, 20, 0, 14, -50); g.close_path(); cut(g, '#f3bf33' if sc['place'] == 'hall' else '#f0c49a', 7, 5)
            for s in (-1, 1): dot(g, s * 17, 8, 14); cut(g, '#ffffff', 5, 0); dot(g, s * 17, 10, 5); flat(g, INK)
            oval(g, 0, 40, 9, 11); flat(g, '#3a0f10'); g.restore()
            for k in range(4): dot(g, x - 60 * k * .7, y + 50 * k * .8 + 20, 16 - 3 * k); flat(g, '#ffffff', .6 - .13 * k)
    if sc.get('swords') and (t % .55) < .16 and not (sc.get('flynose') and t > sc.get('turn', 1.2) - .3): x, y = 540 + 60 * math.sin(int(t / .55) * 2.1), 1010 + 60 * math.cos(int(t / .55) * 1.7); starp(g, x, y, 170, 44, 8, t); cut(g, '#fff6c8', 8, 0)
    if sc.get('tumble'):
        for k in range(5): a = t * 1.7 + k; w = ('BONK!', 'BANG!', 'OUCH!', 'BOOM!', 'POW!')[k]; q = (t * 1.9 - k) % 5; q < 1 and (g.save(), g.translate((260, 800, 330, 760, 540)[k], (900, 1010, 1230, 1300, 830)[k]), g.rotate((-.2, .2, .1, -.15, 0)[k]), g.scale(back(q * 4), back(q * 4)), starp(g, 0, 0, 190, 128, 11, .2), cut(g, ('#f3bf33', '#fff3d6', '#e2762c')[k % 3], 9, 8), text(g, w, 0, 26, 78, '#a5261c'), g.restore())
    if sc['place'] in ('hall', 'study', 'throne', 'under', 'stairs'): [(dot(g, r.uniform(0, W) + 50 * math.sin(t * .5 + k), r.uniform(560, 1500) + 40 * math.sin(t * .7 + 2 * k), r.uniform(2, 5)), flat(g, '#ffe7a0', .3 + .25 * math.sin(t * 2 + k))) for k in range(22)]

# ---------- words
def fnt(g, s): g.select_font_face(FONT); g.set_font_size(s)
def ribbon(g, w, h, col, fold='#c9a765'):
    for s in (-1, 1): poly(g, [(s * (w / 2 - 20), -h / 2 + 18), (s * (w / 2 + 44), -h / 2 + 18), (s * (w / 2 + 22), 14), (s * (w / 2 + 44), h / 2 + 16), (s * (w / 2 - 20), h / 2 + 16)]); cut(g, fold, 6, 6)
    rr(g, -w / 2, -h / 2, w, h, 8); cut(g, col, 7, 7, plain=True)
def caption(g, s, t, rate, seed):
    size = 78; fnt(g, size); lines = D.wrap(g, s.split(), 790)
    if len(lines) > 3: size = 66; fnt(g, size); lines = D.wrap(g, s.split(), 840)
    now = int(t * rate); n = 0; y = 292; step = size + 40
    for j, ln in enumerate(lines):
        if n > now and n: break
        w = g.text_extents(' '.join(ln))[4]; k = back((t - n / rate) * 6 + .35); g.save(); g.translate(W / 2, y); g.rotate(.006 * math.sin(t * 1.6 + j)); g.scale(k, 1); ribbon(g, w + 70, size + 26, '#fff6dc'); x = -w / 2; sp = g.text_extents('a b')[4] - g.text_extents('ab')[4]; b = size * .3
        for word in ln:
            q = g.text_extents(word)[4]
            if n == now: rr(g, x - 9, -size * .56, q + 18, size * 1.08, 14); flat(g, '#f7cf4f')
            if n <= now: g.set_source_rgb(*rgb(INK if n != now else '#a5261c')); g.move_to(x, b); g.show_text(word)
            x += q + sp; n += 1
        g.restore(); y += step
def badge(g, s): fnt(g, 40); w = g.text_extents(s)[4]; g.save(); g.translate(W / 2, 186); ribbon(g, w + 60, 62, '#a5261c', '#6e1712'); text(g, s, 0, 14, 40, '#ffe7a0'); g.restore()
def panel(g, s, t):
    if t < .3: return
    k = (back((t - .3) * 5) + 1.1 * max(0, 1 - (t - .3) * 7)) * (1 - ease((t - 2.3) * 5)); size = 118; fnt(g, size)
    if k <= .01: return
    while g.text_extents(s)[4] > 760 and size > 76: size -= 4; fnt(g, size)
    L = D.wrap(g, s.split(), 790)
    w = max(g.text_extents(' '.join(l))[4] for l in L) + 110; h = len(L) * size * 1.08 + 62; g.save(); g.translate(W / 2, 690); g.rotate(-.03 + .012 * math.sin(t * 3)); g.scale(k, k); rr(g, -w / 2, -h / 2, w, h, 16); cut(g, '#1f3a8c', 12, 14); rr(g, -w / 2 + 15, -h / 2 + 15, w - 30, h - 30, 9); g.set_line_width(6); g.set_source_rgb(*rgb('#f3bf33')); g.stroke()
    for sx in (-1, 1):
        for sy in (-1, 1): starp(g, sx * (w / 2 - 6), sy * (h / 2 - 6), 34, 14, 8, t * .8); cut(g, '#f3bf33', 6, 3)
    for i, l in enumerate(L): text(g, ' '.join(l), 4, -h / 2 + 26 + size * .9 + i * size * 1.08 + 4, size, '#0b1640'); text(g, ' '.join(l), 0, -h / 2 + 26 + size * .9 + i * size * 1.08, size, '#ffe28a')
    g.restore()
def bubble(g, s, c, t, close):
    if t < 0: return
    fnt(g, 56); L = [' '.join(l) for l in D.wrap(g, s.split(), 520)]; w = max(g.text_extents(l)[4] for l in L) + 84; h = 66 * len(L) + 44; x, top = close; x = min(max(x, 130), W - 130); bx = min(max(x - w / 2, 54), W - w - 54); by = min(max(650, top - h - 46), 1100); k = back(t * 5); g.save(); g.translate(x, by + h); g.scale(k, k); g.translate(-x, -by - h)
    q = x + (8 if x < 540 else -8); r = 34; g.new_path(); g.arc(bx + r, by + r, r, pi, 1.5 * pi); g.arc(bx + w - r, by + r, r, 1.5 * pi, 2 * pi); g.arc(bx + w - r, by + h - r, r, 0, .5 * pi); g.line_to(min(x + 30, bx + w - r), by + h); g.line_to(q, by + h + 46); g.line_to(max(x - 30, bx + r), by + h); g.arc(bx + r, by + h - r, r, .5 * pi, pi); g.close_path(); cut(g, '#fffdf2', 8, 9, plain=True)
    for i, l in enumerate(L): text(g, l, bx + w / 2, by + 64 + 66 * i, 56, INK)
    g.restore()
_frame = None
def frame(g):
    """gold and vine border of the page"""
    global _frame
    if _frame is None:
        _frame = C.ImageSurface(C.FORMAT_ARGB32, W, H); f = C.Context(_frame); f.set_fill_rule(C.FILL_RULE_EVEN_ODD); f.rectangle(0, 0, W, H); rr(f, 30, 30, W - 60, H - 60, 26); f.set_source_rgb(*rgb('#f1dfb4')); f.fill(); f.set_fill_rule(C.FILL_RULE_WINDING)
        for o, lw, c in ((30, 12, INK), (30, 6, '#f3bf33')): rr(f, o, o, W - 2 * o, H - 2 * o, 26); f.set_line_width(lw); f.set_source_rgb(*rgb(c)); f.stroke()
        for sx in (0, 1):
            f.save(); f.translate(W * sx, 0); f.scale(-1 if sx else 1, 1); f.new_path(); [f.line_to(15 + 7 * math.sin(y / 38), y) for y in range(0, H, 8)]; f.set_line_width(4); f.set_source_rgb(*rgb('#2f6b52')); f.stroke()
            for k, y in enumerate(range(40, H, 60)): f.save(); f.translate(15, y); f.rotate((-1) ** k * .8); oval(f, 0, 0, 13, 7); cut(f, ('#2f6b52', '#d8432b', '#2f6b52', '#24439c')[k % 4], 3, 0); f.restore()
            f.restore()
    g.set_source_surface(_frame); g.paint()

_dark = None
def draw(sc, cast, bg, t, i):
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); g = C.Context(s); far, floor, near = bg; sc.setdefault('turn', max(.8, .56 * len(sc.get('lips', [])) / 30)); main = next((c for c in sc['cast'] if c['who'] == 'moose'), sc['cast'][0])
    FX.clear(); FX.update({k: 1 for k in ('tumble', 'brass', 'ghosty', 'swords', 'drops', 'woozy') if sc.get(k)}); FX['flynose'] = sc.get('flynose') and t > sc['turn'] - .25 and sc['place'] == 'hall'; FX['brass_at'] = 0 if sc.get('sparks') else next((c['says_at'] for c in sc['cast'] if c.get('says') and 'says_at' in c), 9) - .5
    cam = D.camera(sc, t, i); 
    if sc.get('tumble'): cam = (1.0, 540, FLOOR, FLOOR)
    hit = max([1 - t / .5 if sc.get('shake') else 0] + [1 - (t - sc['turn']) / .35 for c in sc['cast'] if c.get('then') == 'shock' and t >= sc['turn']] + [.8 - t / .35 if any(c.get('mood') == 'shock' for c in sc['cast']) else 0] + [.5 * (1 - (t - .3) / .25) if sc.get('panel') and not sc.get('late') and t > .3 else 0] + [.9 - (t % .5) * 3 if sc.get('tumble') else 0]); hit = max(0, hit)
    g.translate(math.sin(t * 75) * 20 * hit, math.cos(t * 63) * 14 * hit); j = 1 + .025 * (hit > 0); g.translate(540, 1000); g.scale(j, j); g.rotate(.03 * math.sin(t * 2) if sc.get('woozy') else 0); j = 1.07 if sc.get('woozy') else 1; g.scale(j, j); g.translate(-540, -1000)
    g.save(); D.place(g, cam, .72); g.set_source_surface(far); g.get_source().set_filter(C.FILTER_BILINEAR); g.get_source().set_extend(C.EXTEND_PAD); g.paint(); shows(g, sc, t, i); g.restore()
    (sc.get('pages') or sc.get('money')) and rain(g, sc, t, i)
    g.save(); z, fx = D.place(g, cam); g.set_source_surface(floor); g.get_source().set_filter(C.FILTER_BILINEAR); g.get_source().set_extend(C.EXTEND_PAD); g.paint()
    for n, c in enumerate(sc['cast']): D.character(g, c, t, i, n, sc)
    g.restore(); sc.get('pages') or sc.get('money') or rain(g, sc, t, i)
    g.save(); g.translate(-200 - (cam[1] - 540) * cam[0] * .9 + 40 * math.sin(t * .6), 60 * (cam[0] - 1)); g.set_source_surface(near); g.paint(); g.restore(); g.identity_matrix()
    if sc.get('dark'):          # only a lantern's circle of light
        x, y = 540 + 230 * math.sin(t * 2.1), 1130 + 60 * math.sin(t * 3); p = C.RadialGradient(x, y, 150, x, y, 430); p.add_color_stop_rgba(0, .01, .01, .08, 0); p.add_color_stop_rgba(1, .02, .03, .16, .74); g.set_source(p); g.paint()
    D.mood_light(g, sc, t, i, main); frame(g)
    if sc.get('panel') and not any(c.get('says') and t > c['says_at'] - .05 for c in sc['cast']): panel(g, sc['panel'], t - (sc['turn'] + .1 if sc.get('late') else 0))
    for c in sc['cast']:
        if c.get('says'): k = cam[0]; bubble(g, c['says'], c, t - c['says_at'], (540 + (c['x'] - fx) * k, cam[3] + (FLOOR - D.TOP[c['who']] - cam[2]) * k))
    if sc['caption']: caption(g, sc['caption'], t, sc.get('rate', 4.2), i)
    badge(g, sc['badge'])
    if i and t < .24 and not sc.get('same'):      # the page is turned
        q = ease(t / .24); x = (W + 160) * (1 - q) - 80; g.new_path(); g.move_to(-40, -20); g.line_to(x, -20); g.curve_to(x + 90, H * .3, x + 90, H * .7, x, H + 20); g.line_to(-40, H + 20); g.close_path(); cut(g, '#f1dfb4', 8, 0); p = C.LinearGradient(x - 260, 0, x + 80, 0); p.add_color_stop_rgba(0, .3, .18, .05, 0); p.add_color_stop_rgba(.7, .3, .18, .05, .35); p.add_color_stop_rgba(1, 1, .95, .8, .5); g.rectangle(x - 260, 0, 330, H); g.set_source(p); g.fill()
        if x > 200: [line(g, '#b59a6c', 6, (70, 200 + k * 70), (max(80, x - 150 - 60 * (k % 3)), 200 + k * 70)) for k in range(23)]
    return s

def render_scene(a):
    story, i, out = a; sc = story['scenes'][i]; bg = background(sc['place']); tmp = out[:-4] + '.tmp.mp4'
    if i and story['scenes'][i - 1]['place'] == sc['place'] and sc['place'] != 'burst':
        sc['same'] = True; was = {c['who']: c['x'] for c in story['scenes'][i - 1]['cast']}
        for c in sc['cast']:
            if c['who'] in was and 'from' not in c: c['was'] = was[c['who']]
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '3500k', '-bufsize', '4500k', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], stdin=subprocess.PIPE)
    for f in range(round(sc['seconds'] * FPS)): p.stdin.write(bytes(draw(sc, story['cast'], bg, f / FPS, i).get_data()))
    p.stdin.close()
    if p.wait(): raise SystemExit('encode failed')
    os.replace(tmp, out); return out

# ---------- music and sounds, all made here: a cheeky lute and drum dance
def soundtrack(story, path, voice=None):
    sr = 44100; total = sum(s['seconds'] for s in story['scenes']); n = int(total * sr); mus = np.zeros(n + 4 * sr); fx = np.zeros(n + 4 * sr); rg = np.random.default_rng(4); R = random.Random(8)
    def add(b, at, w): a = max(0, int(at * sr)); w = w[:max(0, len(b) - a)]; b[a:a+len(w)] += w
    T = lambda d: np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def tone(m, d, v, dec=7, h=(1, .4, .15)): q = T(d); return sum(k * np.sin(2*pi*hz(m)*(j+1)*q) for j, k in enumerate(h)) * np.exp(-q * dec) * np.minimum(1, q * 300) * v
    def lute(m, d, v): q = T(d); f = hz(m); return sum((1 / (j + 1) ** 1.1) * np.sin(2*pi*f*(j+1)*(1 + .0004*j*j)*q) * np.exp(-q * (3 + 2.2 * j)) for j in range(6)) * np.minimum(1, q * 900) * v
    def horn(m, d, v): q = T(d); return sum((.8 ** j) * np.sin(2*pi*hz(m)*(j+1)*q + .3 * np.sin(2*pi*5.5*q)) for j in range(6)) * np.minimum(1, q * 25) * np.minimum(1, (d - q) * 18) * v * .4
    def drum(v=.8, f=70): q = T(.25); return np.sin(2*pi*(f*q + 8*(1 - np.exp(-q*28))/3)) * np.exp(-q * 14) * v
    def noise(d, v, dec, sm=1): q = T(d); return np.convolve(rg.normal(size=len(q)), np.ones(sm) / sm, 'same') * sm ** .5 * np.exp(-q * dec) * v
    def sweep(f0, f1, d, v): q = T(d); return np.sin(2*pi*(f0*q + (f1-f0)*q*q/(2*d))) * np.sin(pi * q / d) ** .6 * v
    def clang(v): q = T(.7); return sum(np.sin(2*pi*f*q) * np.exp(-q * d) for f, d in ((1870, 7), (2740, 9), (3990, 12), (5230, 16))) * v
    e = 60 / 132 / 2; t0 = 0; spans = []
    for s in story['scenes']: s.setdefault('turn', max(.8, .56 * len(s.get('lips', [])) / 30)); spans.append((t0, t0 + s['seconds'], s)); t0 += s['seconds']
    chords = [(50, 57, 62, 65), (48, 55, 60, 64), (53, 57, 60, 65), (45, 52, 57, 61), (50, 57, 62, 65), (55, 59, 62, 67), (48, 55, 60, 64), (50, 57, 62, 66)]
    mel = [74, None, 77, 76, 74, 72, 72, None, 76, 74, 72, 71, 69, None, 72, 77, 76, 74, 73, None, 76, 73, 69, None, 74, 76, 77, 81, None, 79, 79, 77, 74, 71, None, 74, 76, None, 72, 76, 79, 76, 74, None, 78, 74, None, None]; b = k = 0
    while b * e < total:          # a dance in six; soft when sad, thin when tense, silent at a shock
        at = b * e
        while k < len(spans) - 1 and at >= spans[k][1]: k += 1
        a0, _, s = spans[k]; bar, u = (b // 6) % 8, b % 6; ch = chords[bar]; mm = next((c for c in s['cast'] if c['who'] == 'moose'), s['cast'][0]); turned = mm.get('then') and at > a0 + s['turn']; feel = mm['then'] if turned else mm.get('mood', 'calm')
        if feel == 'shock' and s['place'] != 'burst' and at < a0 + (s['turn'] if turned else 0) + .9 or s.get('tumble'): pass
        elif feel == 'sad' or s.get('dim'):
            if u in (0, 3): add(mus, at, lute(ch[1 if u else 0] + 12, 2.0, .32)); add(mus, at + .02, tone(ch[3] + 12, 1.8, .1, 2, (1, .15)))
            if u == 0 and mel[b % 48]: add(mus, at, horn(mel[b % 48] - 12, 1.1, .1))
        elif s.get('tense') or feel == 'scared' or s.get('dark') or s.get('eyes'):
            if u == 0: add(mus, at, tone(38, 1.6, .38, 1.6)); add(mus, at, tone(R.choice((74, 77, 80, 73)), 1.1, .09, 3))
            add(mus, at, lute((62, 63, 62, 65, 63, 61)[u], .25, .15))
        else:
            if u in (0, 3): add(mus, at, lute(ch[0] - 12 if u == 0 else ch[1] - 12, .7, .55)); add(mus, at, drum(.6 if u == 0 else .35, 74))
            if u in (2, 5): add(mus, at, noise(.06, .14, 50)); [add(mus, at + .008 * j, lute(m + 12, .3, .12)) for j, m in enumerate(ch[1:])]
            if mel[b % 48]: add(mus, at, lute(mel[b % 48], .5, .26)); (b // 48) % 2 and add(mus, at, horn(mel[b % 48] + 12, e * .9, .05))
            add(mus, at, noise(.025, .05 if u % 3 else .1, 130))
            if feel == 'happy' and u == 4: add(mus, at, noise(.09, .1, 40))
        b += 1
    for i, (a, z, s) in enumerate(spans):
        Dn = z - a; tr = a + s['turn']
        if i and s['place'] != spans[i - 1][2]['place']: q = T(.28); add(fx, a - .04, np.convolve(rg.normal(size=len(q)), np.ones(5) / 5, 'same') * np.sin(pi * q / .28) * .5)         # page turned
        for j, c in enumerate(s['cast']):
            if 'from' in c: [add(fx, a + q * .2, noise(.05, .3, 60, 5)) for q in range(5)]
            else: add(fx, a + .06 + .1 * j, sweep(280 + 90 * j, 700 + 120 * j, .09, .26))
            if c.get('act') == 'jump': [add(fx, a + q * pi / 7, sweep(240, 620, .16, .12)) for q in range(int(Dn * 7 / pi))]
            for at, m in ((a, c.get('mood')), (tr, c.get('then'))):
                if m == 'shock': add(fx, at, drum(1.6)); add(fx, at, noise(.45, .26, 7, 6)); add(fx, at + .02, sum(horn(q, .5, .3) * np.exp(-T(.5) * 4) for q in (50, 56, 62)))
                if m == 'angry': add(fx, at, sum(tone(q, 1.0, .28, 2.5, (1, .7, .5)) for q in (38, 39, 44)))
                if m == 'sad': add(fx, at, sweep(520, 300, .7, .12))
            if 'scared' in (c.get('mood'), c.get('then')) and j == 0: [(add(fx, a + q * .8, drum(.8, 55)), add(fx, a + q * .8 + .2, drum(.5, 55))) for q in range(int(Dn / .8))]
        if i + 1 < len(spans) and spans[i + 1][2]['cast'][0].get('mood') == 'shock' and Dn > 1.2: q = T(.7); add(fx, z - .7, np.convolve(rg.normal(size=len(q)), np.ones(4) / 4, 'same') * (q / .7) ** 3 * .32)
        if s.get('swords'): [(add(fx, a + q * .55, clang(.13)), add(fx, a + q * .55 - .12, noise(.14, .2, 14, 2))) for q in range(1, int((s['turn'] - .3 if s.get('flynose') else Dn) / .55) + 1)]
        if s.get('flynose'): add(fx, tr - .25, sweep(500, 1300, .5, .22)); add(fx, tr + .95, sweep(900, 180, .12, .5)); add(fx, tr + 1.0, drum(.9, 120))
        if s.get('tumble'): [(add(fx, a + q * .33, drum(1.5, 60 + 25 * (q % 3))), add(fx, a + q * .33, tone(60 - q * 2 + 7 * (q % 2), .25, .3, 14, (1, .6, .5))), add(fx, a + q * .33, noise(.1, .4, 30, 4))) for q in range(int(Dn / .33) + 1)]; add(fx, a, sweep(1300, 200, Dn, .12))
        if s.get('money'): [add(fx, a + .1 + q * .12, tone(93 + (q * 5) % 12, .25, .09, 12)) for q in range(int(Dn / .12))]
        if s.get('fanfare') or s.get('novashow') and s.get('shake'): [add(fx, a + .1 + d, horn(m, l, .5) + horn(m + 7, l, .3)) for m, d, l in ((62, 0, .14), (62, .16, .14), (62, .32, .14), (69, .48, .7))]
        if s.get('clock'): [add(fx, a + q * .5, noise(.02, .55, 160) + .0) or add(fx, a + q * .5, tone(84 if q % 2 else 79, .06, .18, 40)) for q in range(int(Dn * 2))]
        if s.get('drops'): [add(fx, a + .2 + q * .43, sweep(700, 1500, .06, .22)) for q in range(int(Dn / .43))]
        if s.get('beer'): [add(fx, a + q * .16, sweep(R.uniform(300, 700), R.uniform(800, 1500), .05, .1)) for q in range(int(Dn / .16))]
        if s.get('gluey'): [add(fx, a + .5 + q * .9, sweep(240, 90, .25, .3)) for q in range(int(Dn / .9))]
        if s.get('vanish'): [add(fx, a + q * 1.82 + w * .07, tone(80 + w * 3, .4, .08, 8)) for q in range(int(Dn / 1.82) + 1) for w in range(8)]
        if s['place'] == 'lab': [add(fx, a + q * .7, tone(91, .09, .1, 6, (1,))) for q in range(int(Dn / .7))]
        if s['place'] == 'island': q = T(Dn); add(fx, a, np.convolve(rg.normal(size=len(q)), np.ones(30) / 30, 'same') * (.5 + .5 * np.sin(2*pi*.35*q)) * .3); [add(fx, a + .7 + w * .16, sweep(1500, 1050, .12, .07)) for w in range(3)]
        if s['place'] == 'duel': q = T(Dn); add(fx, a, np.convolve(rg.normal(size=len(q)), np.ones(60) / 60, 'same') * (.6 + .4 * np.sin(2*pi*.3*q)) * .5)
        if s.get('panel'): p0 = tr + .4 if s.get('late') else a + .3; add(fx, p0, drum(1.3)); [add(fx, p0 + .05 + q * .06, tone(m, .8, .16, 4)) for q, m in enumerate((74, 78, 81, 86))]
        if s.get('shake') and not s.get('tumble'): add(fx, a, drum(1.2)); add(fx, a, noise(.35, .22, 10, 12))
        if s.get('sparks'): [add(fx, a + .1 * q, tone(98 + (q * 7) % 12, .2, .04, 14)) for q in range(int(Dn / .1))]
    if voice is not None: env_ = np.convolve(np.abs(voice[:n]), np.ones(6000) / 6000, 'same'); duck = 1 - .5 * np.minimum(1, env_ / .05); mus[:len(duck)] *= duck
    mix = np.tanh(mus[:n] * .62) * .34 + np.tanh(fx[:n]) * .3
    if voice is not None: mix[:len(voice)] += voice[:n]
    mix[-sr // 3:] *= np.linspace(1, 0, sr // 3); mix = np.tanh(mix * 1.1) * .9
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())
