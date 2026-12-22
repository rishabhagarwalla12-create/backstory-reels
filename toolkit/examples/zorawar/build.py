"""India's new tank just flew into Ladakh at about half the weight (22 Dec 2026, 7 PM): Zorawar, the ~25-tonne light tank
flown Chandigarh to Leh on a C-17 on 16 Dec 2026 for winter trials; why the Army asked for it after 2020 (40-50 tonne
T-72s and T-90s, thin air, narrow roads, small bridges, minus 40); the push for armour that could add ~7 tonnes; the Arjun
at 68.5 tonnes. Illustrated, ~88 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/zorawar'
LINES = json.load(open('/home/claude/tts/zorawar.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('now', ['b1', 'b2', 'b3']), ('y2020', ['c1', 'c2', 'c3', 'c4']), ('weight', ['c5', 'c6', 'c7']),
          ('ask', ['d1', 'd2', 'd3', 'd4', 'd5']), ('build', ['d6', 'd7']), ('catch', ['e1', 'e2', 'e3', 'e4', 'e5']),
          ('end', ['e6', 'e7', 'k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': "It's called Zorawar. About 25 tonnes.", 'b2': 'Last Wednesday, an Air Force C-17 carried it from Chandigarh to Leh.',
            'b3': 'This winter, it gets tested where it can drop below minus 30.', 'c1': 'To see why it exists, go back to 2020.',
            'c4': 'T-72s and T-90s. 40 to 50 tonnes each.', 'c7': 'And at minus 40, the cold hit how they ran, how they moved, how they were kept going.',
            'd2': 'About 350 tanks. 25 tonnes, at most.', 'd5': 'And it still carries a 105 mm gun.',
            'd6': 'L&T and DRDO rolled one out in under two years.', 'e4': 'That could add about 7 tonnes.',
            'e7': "India's Arjun tank already weighs 68.5 tonnes."})

VG = 1300   # vehicles stand here in ladakh_world
LAD = ladakh_world()
LADN = ladakh_world(night=True)
GREEN = (46, 124, 84); OLIVE = (150, 152, 96)

import random
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def flash(c, t, t0, a=120):
    if t0 <= t < t0 + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(a * (1 - prog(t, t0, 0.3))))))
@functools.lru_cache(maxsize=64)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col)
        if tx.width > w - 40: tx = tx.resize((w - 40, int(tx.height * (w - 40) / tx.width)), Image.LANCZOS)
        im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 32, (110, 100, 90))
        if ty.width > w - 30: ty = ty.resize((w - 30, int(ty.height * (w - 30) / ty.width)), Image.LANCZOS)
        im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 72))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
@functools.lru_cache(maxsize=4)
def qmark(size=150, col=RED): return text_img('?', 'anton', size, col)
@functools.lru_cache(maxsize=16)
def bubble(s, w=420, size=40, tail='left'): return speech(s, w, size, tail)
@functools.lru_cache(maxsize=8)
def worker(h=380, shirt=(214, 120, 60)): return person('office', shirt, 1, h)
@functools.lru_cache(maxsize=8)
def tick_img(s=90, col=GREEN, ok=True):
    p = Pen(s, s); p.ell([3, 3, s - 3, s - 3], col, lw=4)
    if ok: p.line([(s * .26, s * .52), (s * .44, s * .7), (s * .76, s * .32)], (255, 255, 255), int(s * .1))
    else: p.line([(s * .3, s * .3), (s * .7, s * .7)], (255, 255, 255), int(s * .1)); p.line([(s * .7, s * .3), (s * .3, s * .7)], (255, 255, 255), int(s * .1))
    return p.img()
@functools.lru_cache(maxsize=8)
def tick_img(s=90, col=GREEN, ok=True):
    p = Pen(s, s); p.ell([3, 3, s - 3, s - 3], col, lw=4)
    if ok: p.line([(s * .26, s * .52), (s * .44, s * .7), (s * .76, s * .32)], (255, 255, 255), int(s * .1))
    else: p.line([(s * .3, s * .3), (s * .7, s * .7)], (255, 255, 255), int(s * .1)); p.line([(s * .7, s * .3), (s * .3, s * .7)], (255, 255, 255), int(s * .1))
    return p.img()


@functools.lru_cache(maxsize=16)
def tank(w=440, heavy=False, label='', grey=False):
    im = light_tank(w, OLIVE, heavy, label)
    return im


def snow(c, t, n=70, seed=3, speed=120, a=220):
    r = random.Random(seed)
    pts = [(r.uniform(0, W), r.uniform(0, 1400), r.uniform(3, 8), r.uniform(.6, 1.4)) for _ in range(n)]
    def fn(d, lay):
        for x, y0, s, sp in pts:
            y = 230 + (y0 + t * speed * sp) % 1200; xx = x + math.sin(t * 1.5 + y0) * 20
            d.ellipse([xx - s, y - s, xx + s, y + s], fill=(255, 255, 255, a))
    overlay(c, fn)


def tank_on(c, im, x, t=0.0, shake=0.0, rot=0.0, ground=VG, bob=0.0, alpha=1.0):
    j = math.sin(t * 40) * shake
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    on_ground(c, im, x + j, ground=ground + 6 - bob, alpha=alpha)


@functools.lru_cache(maxsize=8)
def plate(w=120, h=70):
    p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (120, 124, 132), lw=4, r=6)
    for x in (.2, .8):
        for y in (.3, .7): p.ell([w * x - 5, h * y - 5, w * x + 5, h * y + 5], (80, 84, 92), ol=None)
    return p.img()


def lake(c, t, y=1250, col=(70, 140, 196)):
    def fn(d, lay):
        d.rectangle([0, y, W, 1440], fill=col + (255,))
        for k in range(8):
            yy = y + 20 + k * 22; ph = t * 3 + k
            pts = [(x, yy + 5 * math.sin(x / 60 + ph)) for x in range(0, W + 20, 20)]
            d.line(pts, fill=(200, 230, 250, 160), width=4)
    overlay(c, fn)


def weight_bar(c, x, y, h_full, val, vmax, label, col, t, t0, dur=0.8, w=170, top=None):
    q = eo(prog(t, t0, dur)); hh = h_full * val / vmax * q
    def fn(d, lay):
        d.rounded_rectangle([x - w / 2, y - hh, x + w / 2, y], radius=12, fill=col + (255,), outline=INK + (255,), width=5)
    if q > 0:
        overlay(c, fn)
        paste(c, text_img(top or f'{val:g} T', 'anton', 64, INK), x, y - hh - 50)
        paste(c, pill(label, 'dark', 36), x, y + 45)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(LAD, x=160, zoom=1.0 + 0.05 * t / 6))
    sh = 8 * (1 - prog(t, 0, 0.4))
    tank_on(c, tank(600, True, '40-50 TONNES'), 300, t, shake=sh)
    tank_on(c, tank(440, False, '25 TONNES'), 800, t, shake=sh, bob=abs(math.sin(t * 3)) * 6)
    if t < cu['a2']:
        paste(c, banner(('HALF THE', 'WEIGHT'), 180, gold_words=('HALF',)), W / 2 + math.sin(t * 30) * sh, 520, scale=1 + 0.015 * math.sin(t * 5))
        paste(c, pill("INDIA'S NEW TANK · JUST FLOWN TO LADAKH", 'gold', 38), W / 2, 790)
        paste(c, pill('OLD TANKS', 'dark', 34), 300, 950); paste(c, pill('ZORAWAR', 'gold', 34), 800, 1010)
    else:
        a = cu['a2']
        dim(c, 110 * prog(t, a, 0.3), (30, 22, 12))
        paste(c, banner(('HALF THE', 'WEIGHT'), 180, gold_words=('HALF',)), W / 2, 400, scale=0.55)
        pop_in(c, qmark(220, (255, 214, 90)), W / 2, 700, t, a + 0.1)
        pop_in(c, banner(('WHY GO', 'LIGHTER?'), 120, gold_words=('LIGHTER',)), W / 2, 1000, t, a + 0.25, extra=hit_scale(t, a + 1.3))
    src_pill(c, 'Sources: Indian Defence News (18 Dec 2026); ThePrint', y=1405)


def s_now(c, t, cu):
    if t < cu['b2']:
        c.alpha_composite(view(LAD, x=300 + 60 * eio(t / 3), zoom=1.03))
        tank_on(c, tank(520, False, '25 TONNES'), W / 2, t, bob=abs(math.sin(t * 3)) * 5)
        pop_in(c, card_text(('ZORAWAR',), 520, 110, 'a light tank, about 25 tonnes'), W / 2, 620, t, 0.05, extra=hit_scale(t, 0.9))
        src_pill(c, 'Source: Indian Defence News (18 Dec 2026)', y=1405); return
    if t < cu['b3']:
        b = cu['b2']; tt = t - b
        c.alpha_composite(view(LAD, x=200 + 200 * eio(tt / 5), y=0, zoom=1.0))
        ax = -380 + 1500 * eio(tt / 4.6)
        paste(c, airlifter(760), ax, 760 - 120 * eio(tt / 4.6), rot=4)
        pin(c, '16 DEC 2026', 'gold', 54, W / 2, 400, t, b + 0.1)
        pin(c, 'AIR FORCE C-17', 'dark', 46, W / 2, 500, t, b + 1.0)
        pin(c, 'CHANDIGARH  TO  LEH', 'light', 50, W / 2, 1150, t, b + 2.4)
        src_pill(c, 'Source: Indian Defence News (18 Dec 2026)', y=1405); return
    b = cu['b3']; tt = t - b
    c.alpha_composite(view(LADN, x=260, zoom=1.02 + 0.02 * tt / 4))
    snow(c, t)
    tank_on(c, tank(460, False, '25 TONNES'), 640, t)
    lv = 0.55 - 0.47 * eo(prog(t, b + 0.6, 2.2))
    paste(c, thermometer(520, lv), 210, 880)
    pin(c, 'WINTER TRIALS', 'gold', 50, 640, 500, t, b + 0.2)
    pop_in(c, card_text(('BELOW', 'MINUS 30'), 420, 90), 640, 760, t, b + 2.0, extra=hit_scale(t, b + 2.5))
    src_pill(c, 'Source: Indian Defence News (18 Dec 2026)', y=1405)


def s_y2020(c, t, cu):
    c.alpha_composite(view(LAD, x=100 + 260 * eio(t / 12), zoom=1.04))
    if t < cu['c2']:
        pop_in(c, calendar_page('YEAR', '2020', 400), W / 2, 760, t, 0.05, extra=hit_scale(t, 0.5))
        pin(c, 'WHY IT EXISTS', 'dark', 50, W / 2, 1110, t, 0.6)
        src_pill(c, 'Sources: ThePrint; South China Morning Post (1 Nov 2026)', y=1405); return
    b = cu['c2']; tt = t - b
    xs = (160 + 480 * eio(tt / 5.5), -360 + 480 * eio(tt / 5.5))
    for x in xs: tank_on(c, tank(520, True, ''), x, t, shake=2)
    if t < cu['c3']:
        pin(c, 'EASTERN LADAKH', 'gold', 54, W / 2, 440, t, b + 0.1)
        pin(c, 'A STANDOFF', 'dark', 46, W / 2, 540, t, b + 0.8)
    elif t < cu['c4']:
        pin(c, 'TANKS MOVED UP', 'gold', 54, W / 2, 440, t, cu['c3'] + 0.1)
    else:
        b4 = cu['c4']
        pin(c, 'T-72', 'dark', 44, xs[0], 1010, t, b4 + 0.1); pin(c, 'T-90', 'dark', 44, max(120, xs[1]), 1010, t, b4 + 0.9)
        pop_in(c, card_text(('40-50 TONNES',), 620, 100, 'each'), W / 2, 560, t, b4 + 1.9, extra=hit_scale(t, b4 + 2.4))
    src_pill(c, 'Sources: ThePrint; South China Morning Post (1 Nov 2026)', y=1405)


def s_weight(c, t, cu):
    if t < cu['c7']:
        c.alpha_composite(view(LAD, x=520, zoom=1.06))
        tx = 420 + 40 * eio(t / 6)
        tank_on(c, tank(560, True, '40-50 T'), tx, t, shake=3, rot=7, ground=VG + 20)
        smoke(c, tx - 250, VG - 120, t, n=4, size=46, col=(120, 116, 110))
        if t < cu['c6']:
            pop_in(c, banner(('THE WEIGHT', 'FOUGHT BACK'), 120, gold_words=('FOUGHT',)), W / 2, 520, t, 0.05)
        else:
            b = cu['c6']
            pin(c, 'THIN AIR', 'dark', 60, W / 2, 430, t, b + 0.05)
            pin(c, 'NARROW ROADS', 'dark', 60, W / 2, 545, t, b + 0.75)
            pin(c, 'SMALL BRIDGES', 'gold', 60, W / 2, 660, t, b + 1.5)
        src_pill(c, 'Source: South China Morning Post (1 Nov 2026)', y=1405); return
    b = cu['c7']
    c.alpha_composite(view(LADN, x=420, zoom=1.04)); snow(c, t, n=110, speed=200)
    tank_on(c, tank(560, True, ''), 640, t, shake=1)
    paste(c, thermometer(560, 0.06), 190, 860)
    pop_in(c, card_text(('MINUS 40',), 440, 100), 640, 470, t, b + 0.1, extra=hit_scale(t, b + 0.6))
    for i, (s, dt) in enumerate((('RUNNING', 1.9), ('MOVING', 2.9), ('UPKEEP', 4.0))):
        y = 650 + i * 100
        pin(c, s, 'light', 44, 600, y, t, b + dt)
        if t > b + dt + 0.2: pop_in(c, tick_img(70, RED, False), 800, y, t, b + dt + 0.2)
    src_pill(c, 'Sources: Shephard (20 Jan 2025); SCMP (1 Nov 2026)', y=1405)


def s_ask(c, t, cu):
    if t < cu['d3']:
        c.alpha_composite(view(LAD, x=300, zoom=1.03)); dim(c, 110)
        n = 1 if t < cu['d2'] else (2 if t < cu['d2'] + 1.9 else 3)
        pop_in(c, clipboard("THE ARMY'S ASK", ('A light tank', 'About 350 of them', 'Max 25 tonnes'), n / 3, 720, ts=1.6), W / 2, 820, t, 0.05)
        if t > cu['d2'] + 2.0: fstamp(c, '25 T MAX', 760, 1130, t, cu['d2'] + 2.1, 90, RED, rot=-7)
        src_pill(c, 'Source: ThePrint', y=1405); return
    if t < cu['d4']:
        b = cu['d3']; tt = t - b
        c.alpha_composite(view(LAD, x=200 + 100 * eio(tt / 2.5), zoom=1.0))
        ax = 150 + 600 * eio(tt / 2.3)
        paste(c, airlifter(700), ax, 720 - 160 * eio(tt / 2.3), rot=6)
        pin(c, 'LIGHT ENOUGH TO FLY UP', 'gold', 52, W / 2, 1120, t, b + 0.3)
        src_pill(c, 'Source: South China Morning Post (1 Nov 2026)', y=1405); return
    c.alpha_composite(view(LAD, x=640, zoom=1.04))
    if t < cu['d5']:
        b = cu['d4']; lake(c, t)
        tank_on(c, tank(480, False, ''), W / 2, t, ground=1290, bob=math.sin(t * 2.5) * 10 - 40)
        lake_front = lambda d, lay: d.rectangle([0, 1330, W, 1440], fill=(70, 140, 196, 200))
        overlay(c, lake_front)
        pin(c, 'BUILT TO FLOAT', 'gold', 60, W / 2, 560, t, b + 0.2)
        src_pill(c, 'Sources: ThePrint; Shephard (20 Jan 2025)', y=1405); return
    b = cu['d5']
    tank_on(c, tank(640, False, ''), 520, t)
    if t > b + 1.2:
        x0, y0 = 520 + 640 * .98 - 320, VG + 6 - 640 * .44 + 640 * .44 * .16
        overlay(c, lambda d, lay: d.ellipse([x0 - 46, y0 - 46, x0 + 46, y0 + 46], outline=(214, 52, 44, 255), width=8))
    pop_in(c, card_text(('105 MM GUN',), 520, 100), W / 2, 600, t, b + 1.2, extra=hit_scale(t, b + 1.6))
    src_pill(c, 'Source: Indian Defence News (18 Dec 2026)', y=1405)


def s_build(c, t, cu):
    c.alpha_composite(view(LAD, x=380, zoom=1.03)); dim(c, 80)
    f = factory(300); on_ground(c, f, 230, ground=VG + 6); smoke(c, 200, VG - 330, t, n=4, size=44)
    rx = min(720, 360 + 360 * eio(prog(t, 0.3, 2.4)))
    tank_on(c, tank(420, False, ''), rx, t)
    if t < cu['d7']:
        pin(c, 'L&T + DRDO', 'dark', 54, W / 2, 430, t, 0.1)
        m = int(min(23, max(1, (t - 0.8) * 9)))
        pop_in(c, calendar_page('MONTHS', str(m), 330), 760, 720, t, 0.8)
        pin(c, 'UNDER 24 MONTHS', 'gold', 52, 760, 960, t, 2.3)
    else:
        b = cu['d7']
        paste(c, calendar_page('MONTHS', '23', 330), 760, 720)
        fstamp(c, "INDIA'S FASTEST", W / 2, 520, t, b + 0.4, 100, RED, rot=-5)
        pin(c, 'FOR A MACHINE LIKE THIS', 'dark', 44, W / 2, 1000, t, b + 1.2)
    src_pill(c, 'Source: ThePrint', y=1405)


def s_catch(c, t, cu):
    c.alpha_composite(view(LAD, x=560, zoom=1.04))
    if t < cu['e2']:
        dim(c, 150, (30, 22, 12))
        tank_on(c, tank(520, False, '25 TONNES'), W / 2, t)
        pop_in(c, banner(("HERE'S THE", 'CATCH'), 150, gold_words=('CATCH',)), W / 2, 560, t, 0.05, extra=hit_scale(t, 0.4))
        src_pill(c, 'Source: South China Morning Post (1 Nov 2026)', y=1405); return
    b = cu['e2']
    lab = '25 TONNES' if t < cu['e4'] + 0.6 else '32 TONNES?'
    tank_on(c, tank(520, False, lab), W / 2, t)
    for i in range(5):
        tp = b + 0.4 + i * 0.35
        q = prog(t, tp, 0.25)
        if q > 0:
            px = W / 2 - 200 + i * 95; py = VG - 160 - 260 * (1 - eo(q))
            paste(c, plate(110, 64), px, py, rot=(i - 2) * 3)
    if t < cu['e3']:
        pin(c, 'THICKER ARMOUR', 'gold', 60, W / 2, 470, t, b + 0.1)
    elif t < cu['e4']:
        pin(c, 'THICKER ARMOUR', 'gold', 60, W / 2, 470, t, b)
        pin(c, 'TO STOP HEAVIER GUNFIRE', 'dark', 44, W / 2, 580, t, cu['e3'] + 0.1)
    elif t < cu['e5']:
        b4 = cu['e4']
        pop_in(c, card_text(('+7 TONNES',), 520, 120, 'about, says one report'), W / 2, 560, t, b4 + 0.1, extra=hit_scale(t, b4 + 1.0))
    else:
        b5 = cu['e5']
        pop_in(c, card_text(('+7 TONNES',), 520, 120), W / 2, 500, t, -1)
        pin(c, 'COULD DELAY IT', 'red', 54, W / 2, 720, t, b5 + 0.6)
    src_pill(c, 'Source: South China Morning Post (1 Nov 2026)', y=1405)


def s_end(c, t, cu):
    k0 = cu['k1']
    if t < k0 - 0.2:
        c.alpha_composite(view(LAD, x=300, zoom=1.03)); dim(c, 130)
        if t < cu['e7']:
            pop_in(c, banner(('MORE ARMOUR', 'MORE WEIGHT'), 120, gold_words=('WEIGHT',)), W / 2, 600, t, 0.05)
            tank_on(c, tank(460, False, '25 TONNES'), W / 2, t)
        else:
            b = cu['e7']
            weight_bar(c, 300, 1150, 640, 25, 68.5, 'ZORAWAR', (150, 152, 96), t, b + 0.1, top='25 T')
            weight_bar(c, 760, 1150, 640, 68.5, 68.5, 'ARJUN', (110, 112, 80), t, b + 0.9, dur=1.4, top='68.5 T')
        src_pill(c, 'Source: ThePrint (Arjun, latest version)', y=1405); return
    c.alpha_composite(view(LAD, x=160, zoom=1.04)); dim(c, 70, (20, 22, 32))
    tank_on(c, tank(300, False, '25 TONNES'), 840, t, bob=abs(math.sin(t * 3)) * 5)
    kick = k0 + 2.0
    p1 = prog(t, k0, 0.3); p2 = prog(t, kick, 0.25); m = eo(p2)
    paste(c, banner(("ITS REAL TEST", "ISN'T THE COLD."), 120, gold_words=()), W / 2, 480 - 85 * m, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.3 * m), alpha=eo(p1 * 1.4))
    if p2 > 0: paste(c, banner(("IT'S STAYING", 'LIGHT.'), 200, gold_words=('STAYING', 'LIGHT')), W / 2, 760, scale=1.6 - 0.6 * eo(p2), alpha=eo(p2 * 1.5))
    flash(c, t, kick)
    qb = prog(t, kick + 0.2, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('More armour, or stay light?', 44, (255, 255, 255)), (36, 24))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 98)); paste(c, box, W / 2, 1105, alpha=eo(qb))


FN = {'hook': s_hook, 'now': s_now, 'y2020': s_y2020, 'weight': s_weight, 'ask': s_ask, 'build': s_build, 'catch': s_catch, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name in ('y2020', 'weight'): yr, sep = '2020', 0.7
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a2', (0.1, 'tick'), (1.3, 'hit'))
    add('b1', (0.9, 'hit')); add('b2', (0.1, 'whoosh'), (1.0, 'tick'), (2.4, 'tick')); add('b3', (0.2, 'tick'), (2.5, 'hit'))
    add('c1', (0.5, 'stamp')); add('c2', (0.1, 'tick'), (0.8, 'tick')); add('c3', (0.1, 'tick')); add('c4', (0.1, 'tick'), (0.9, 'tick'), (2.4, 'hit'))
    add('c5', (0.1, 'stamp')); add('c6', (0.05, 'tick'), (0.75, 'tick'), (1.5, 'tick'))
    add('c7', (0.6, 'hit'), (2.1, 'tick'), (3.1, 'tick'), (4.2, 'tick'))
    add('d1', (0.1, 'whoosh')); add('d2', (2.1, 'stamp')); add('d3', (0.1, 'whoosh'), (0.3, 'tick')); add('d4', (0.2, 'tick')); add('d5', (1.6, 'hit'))
    add('d6', (0.1, 'tick'), (2.3, 'tick')); add('d7', (0.4, 'stamp'))
    add('e1', (0.4, 'hit')); add('e2', *[(0.4 + i * 0.35 + 0.25, 'tick') for i in range(5)]); add('e3', (0.1, 'tick')); add('e4', (1.0, 'hit')); add('e5', (0.6, 'stamp'))
    add('e6', (0.1, 'tick')); add('e7', (0.1, 'rise'), (2.3, 'hit'))
    add('k1', (0, 'hit'), (2.0, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=113, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'cues':
        for name, s0, s1 in T.bounds:
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            ts = [T.start[k] + DURS[k] * f for k in dict(SCENES)[name] for f in (0.45, 0.95)]; n = len(ts); cols = 6
            sh = Image.new('RGB', (cols * 330, -(-n // cols) * 587))
            for i, g in enumerate(ts): sh.paste(draw(g).convert('RGB').resize((326, 580)), ((i % cols) * 330, (i // cols) * 587))
            sh.save(f'{D}/chk/cues_{name}.jpg', quality=85); print(name, [round(g, 1) for g in ts])
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
