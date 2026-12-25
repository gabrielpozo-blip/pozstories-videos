"""The hosts of the PozStories sections, in the paper cut-out look of style_doomsday.py. Original characters. Feet at 0,0.
Poppy (movies, rankings) = style_doomsday.pop. Professor Tick (history) = tick. Onzo (anime) = onzo.
In a style file: CAST['tick'] = dict(kind='tick'); DRAW['tick'] = hosts.tick; FACE['tick'] = 372; TOP['tick'] = 640 (onzo: FACE 215, TOP 560)."""
import math
import cairocffi as C
import style_doomsday as D
from style_doomsday import cut, flat, dot, oval, poly, rr, rgb, limb, legs, arms, pi

def tick(g, mood, act, t, d, hold):
    """Professor Tick: an old hourglass with an explorer's hat, a monocle and a huge moustache. Was there for everything and is offended that nobody asked him."""
    legs(g, 46, 52, '#6b3f1d', t, act in ('walk', 'run'), '#4a2a12'); g.save(); g.rotate(.025 * math.sin(t * 1.8)); arms(g, 138, -205, act, mood, t, '#6b3f1d', d, hold, '#ffe9c4', 125)
    def glass():
        g.new_sub_path(); g.move_to(-150, -470); g.curve_to(-178, -330, -120, -262, -34, -232); g.curve_to(-118, -200, -160, -160, -150, -62); g.line_to(150, -62); g.curve_to(160, -160, 118, -200, 34, -232); g.curve_to(120, -262, 178, -330, 150, -470); g.close_path()
    glass(); cut(g, '#c9f1f4', 10, 12); g.save(); glass(); g.clip()
    g.move_to(-170, -50); g.line_to(-170, -100); g.curve_to(-80, -112, -40, -168, 0, -172); g.curve_to(40, -168, 80, -112, 170, -100); g.line_to(170, -50); g.close_path(); flat(g, '#f2b53a'); g.move_to(-170, -50); g.line_to(-170, -78); g.curve_to(-60, -84, 60, -92, 170, -74); g.line_to(170, -50); g.close_path(); flat(g, '#d9922a')
    g.rectangle(-5, -240, 10, 80); flat(g, '#f2b53a'); poly(g, [(-70, -262), (70, -262), (0, -226)]); flat(g, '#f2b53a')
    g.new_path(); g.move_to(-128, -455); g.curve_to(-146, -380, -132, -330, -100, -296); g.set_line_width(16); g.set_line_cap(C.LINE_CAP_ROUND); g.set_source_rgba(1, 1, 1, .75); g.stroke(); g.restore()
    for y, w in ((-86, 372), (-508, 372)): rr(g, -w / 2, y, w, 52, 20); cut(g, '#b8742c', 9, 9); rr(g, -w / 2 + 12, y + 8, w - 24, 12, 6); flat(g, '#e0a052')
    g.save(); g.translate(0, -508); rr(g, -205, -34, 410, 44, 22); cut(g, '#d8c08a', 9, 9)                      # explorer's hat
    g.move_to(-132, -30); g.curve_to(-132, -190, 132, -190, 132, -30); g.close_path(); cut(g, '#ecd9a8', 9, 9); g.rectangle(-131, -62, 262, 32); flat(g, '#8f3b2a'); dot(g, 0, -152, 14); cut(g, '#d8c08a', 5, 4); g.restore()
    lip = D.LIP; g.save(); g.translate(0, -388); D.face(g, 0, mood, act, t, 54, 39, ink='#24160c', dirx=d, seed=7)
    dot(g, 54, 0, 53); g.set_source_rgb(*rgb('#ffce3a')); g.set_line_width(13); g.stroke(); dot(g, 54, 0, 53); flat(g, '#ffffff', .12); g.move_to(105, 14); g.curve_to(150, 60, 140, 110, 122, 150); g.set_line_width(6); g.set_source_rgb(*rgb('#ffce3a')); g.stroke()
    w = 5 * math.sin(t * 3) + 14 * (lip or 0); g.translate(0, 60 - 8 * (lip or 0))                                # moustache, bounces while he talks
    for s in (-1, 1): g.new_sub_path(); g.move_to(0, -16); g.curve_to(s * 40, -36, s * 92, -20, s * 116, -4 - w); g.curve_to(s * 138, -10 - w, s * 148, -38 - w, s * 126, -48 - w); g.curve_to(s * 176, -58 - w, s * 184, 14 - w, s * 122, 32 - w * .5); g.curve_to(s * 70, 46, s * 22, 36, 0, 14); g.close_path(); cut(g, '#ffffff', 5, 7); 
    g.move_to(-20, -2); g.line_to(20, -2); g.restore(); g.restore()

def onzo(g, mood, act, t, d, hold, aura=True):
    """Onzo: a tiny rice ball who believes he is the strongest fighter in the universe. Black seaweed belt, blue flame hair, screams the names of his attacks."""
    col = '#fffdf4'
    for k, a in ((1.0, .3), (.86, .5)) if aura else ():                                                                          # aura
        g.new_path(); n = 22
        for q in range(n * 2): an = -pi / 2 + q * pi / n; r = (300 if q % 2 == 0 else 218) * k * (1 + .06 * math.sin(t * 17 + q * 2.1)); up = 1.32 if math.sin(an) < 0 else .9; g.line_to(r * .92 * math.cos(an), -205 + r * up * math.sin(an))
        g.close_path(); flat(g, '#39d8ff' if k == 1 else '#b8f6ff', a)
    legs(g, 56, 54, '#fffdf4', t, act in ('walk', 'run'), '#e8332a')
    g.save(); g.rotate(.03 * math.sin(t * 4))
    for k, (x, y, a) in enumerate(((-210, -300, .25), (-190, -350, -.05))): w = 16 * math.sin(t * 7 + k); g.move_to(-112, -316); g.curve_to(-150, -350 + w, -190, y - w, -262, y + w * 1.4); g.line_to(-250, y + 42 + w * 1.4); g.curve_to(-190, y + 44 - w, -150, -300 + w, -108, -286); g.close_path(); cut(g, '#e8332a' if k else '#b8231c', 7, 7)     # ends of the headband
    H = [(-118, -330), (-196, -430), (-112, -418), (-136, -540), (-46, -462), (-14, -610), (44, -470), (132, -556), (112, -430), (202, -452), (120, -330)]      # flame hair
    H = [(x * (1 + .02 * math.sin(t * 9 + i)), y + (9 * math.sin(t * 11 + i * 2) if i % 2 else 0)) for i, (x, y) in enumerate(H)]; poly(g, H); cut(g, '#2456f5', 11, 12); poly(g, [(x * .66, -330 + (y + 330) * .68) for x, y in H]); flat(g, '#3fb4ff'); poly(g, [(x * .34, -330 + (y + 330) * .4) for x, y in H]); flat(g, '#c8f6ff')
    arms(g, 142, -170, act, mood, t, '#fffdf4', d, hold, '#ffffff', 112)
    def body(): g.new_sub_path(); g.move_to(0, -404); g.curve_to(56, -404, 84, -366, 118, -300); g.curve_to(150, -236, 182, -178, 182, -118); g.curve_to(182, -56, 138, -42, 0, -42); g.curve_to(-138, -42, -182, -56, -182, -118); g.curve_to(-182, -178, -150, -236, -118, -300); g.curve_to(-84, -366, -56, -404, 0, -404); g.close_path()
    body(); cut(g, col, 11, 12); g.save(); body(); g.clip()
    for x, y, a in ((-128, -150, .5), (-140, -196, -.4), (138, -160, -.6), (126, -208, .3), (-96, -260, .7), (98, -262, -.5)): g.save(); g.translate(x, y); g.rotate(a); oval(g, 0, 0, 13, 6); flat(g, '#e6dfcd'); g.restore()
    g.rectangle(-220, -112, 440, 46); flat(g, '#17231c'); g.rectangle(-220, -104, 440, 7); flat(g, '#33493c')
    g.move_to(-220, -334); g.curve_to(-80, -304, 80, -304, 220, -334); g.line_to(220, -286); g.curve_to(80, -258, -80, -258, -220, -286); g.close_path(); flat(g, '#e8332a'); g.restore()
    dot(g, 0, -290, 23); flat(g, '#ffce3a'); D.starp(g, 0, -290, 17, 7); flat(g, '#e8332a')
    for s in (-1, 1): g.save(); g.translate(0, -88); g.rotate(s * .5 + .08 * math.sin(t * 5)); g.rectangle(-15, 0, 30, 76); cut(g, '#17231c', 5, 6); g.restore()                                                               # belt
    rr(g, -28, -112, 56, 48, 12); cut(g, '#22342a', 5, 5)
    g.save(); g.translate(0, -200); lip = D.LIP; ink = '#141027'; blink = (t * .6) % 2.6 < .1; big = {'shock': 1.14, 'scared': 1.08}.get(mood, 1)
    for s in (-1, 1):                                                                                            # tall anime eyes
        x = s * 60
        if blink: g.set_source_rgb(*rgb(ink)); g.set_line_width(11); g.move_to(x - 28, 4); g.line_to(x + 28, 4); g.stroke(); continue
        oval(g, x, 0, 35 * big, 46 * big); flat(g, ink); oval(g, x, 3, 29 * big, 39 * big); flat(g, '#ffffff'); k = .7 if mood in ('shock', 'scared') else 1; ix = x + 5 * d
        oval(g, ix, 6, 23 * k, 32 * k); flat(g, '#d9480f'); oval(g, ix, 16 * k, 19 * k, 20 * k); flat(g, '#ffb02e'); oval(g, ix, 3, 11 * k, 16 * k); flat(g, ink); oval(g, ix - 9, -11, 9, 12); flat(g, '#ffffff'); dot(g, ix + 9, 20 * k, 5); flat(g, '#ffffff')
    tilt = {'sad': -13, 'scared': -13, 'shock': -4, 'happy': 7}.get(mood, 15); g.set_line_width(17); g.set_line_cap(C.LINE_CAP_ROUND); g.set_source_rgb(*rgb('#1c3fc4'))
    for s in (-1, 1): g.move_to(s * 98, -52 - tilt); g.line_to(s * 30, -50 + tilt); g.stroke()
    o = lip if lip is not None else {'shock': .8, 'happy': .55}.get(mood, 0)
    if o > .1 or mood in ('happy', 'angry'):
        o = max(o, .4); M_ = lambda: (g.new_sub_path(), g.move_to(-38, 46), g.curve_to(-14, 54, 14, 54, 42, 40), g.curve_to(40, 52 + 44 * o, 12, 60 + 50 * o, -4, 58 + 50 * o), g.curve_to(-26, 56 + 46 * o, -38, 60, -38, 46), g.close_path()); M_(); flat(g, ink); g.save(); M_(); g.clip(); oval(g, 4, 66 + 50 * o, 26, 20); flat(g, '#ff5a6e'); poly(g, [(18, 40), (40, 40), (30, 68)]); flat(g, '#ffffff'); g.restore()
    elif mood in ('sad', 'scared'): g.new_path(); g.arc(0, 74, 22, 1.15 * pi, 1.85 * pi); g.set_line_width(10); g.set_source_rgb(*rgb(ink)); g.stroke()
    else: g.move_to(-22, 54); g.curve_to(0, 60, 14, 56, 28, 46); g.set_line_width(10); g.set_source_rgb(*rgb(ink)); g.stroke()
    g.translate(-110, 44); g.rotate(-.5); rr(g, -32, -12, 64, 24, 10); cut(g, '#ffb98a', 3, 3); [(dot(g, q, 0, 2.5), flat(g, '#c97a4a')) for q in (-8, 0, 8)]; g.restore(); g.restore()
