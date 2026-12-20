"""Gaganyaan parachutes reel (20 Dec 2026, 1:30 PM): three main parachutes, one can fail; Apollo 15 already proved it.
Illustrated style, ~100 s. python3 build.py info | still <t>... | sheet <name> <t>... | cues | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/para'
LINES = json.load(open('/home/claude/tts/para.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('drop', ['b1', 'b2', 'b3', 'b4']), ('ten', ['c1', 'c2', 'c3']), ('reef', ['c4', 'c5', 'c6']), ('apollo', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']),
          ('fuel', ['e1', 'e2', 'e3']), ('spare', ['f1', 'f2', 'f3', 'f4']), ('physics', ['g1', 'g2']), ('next', ['h1', 'h2']), ('end', ['i1', 'j1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b2': '2.5 kilometres up, it dropped five tonnes.', 'b4': 'Going up is the famous part. Coming down takes 10 parachutes.', 'd2': 'August 1971. Apollo 15 is coming home from the Moon.',
            'd4': 'Then, less than 2 kilometres up, one of them collapses.', 'd6': '“Stand by for a hard impact.”'})
OK_C, BLUE_T, ORNG = (46, 160, 90), (52, 120, 214), (232, 118, 44)


# ------------------------------------------------------------------ helpers
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def src(c, s, t, t0): src_pill(c, s, alpha=eo(prog(t, t0, 0.3)), y=1395)
def dim(c, a=150, col=(10, 22, 44)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def shake(t, t0, dur=0.45, amp=16): q = prog(t, t0, dur); return amp * (1 - q) * math.sin(q * 34) if 0 < q < 1 else 0
def flap(t, base=0.22, amp=0.05): return round((base + amp * math.sin(t * 13)) * 50) / 50
def swing(t, a=3.0, w=1.7): return round(a * math.sin(t * w) * 2) / 2
def red_ring(c, x, y, r, t, t0):
    q = prog(t, t0, 0.3)
    if q > 0: rr = r * (1.5 - 0.5 * eo(q)) + 6 * math.sin(t * 8); overlay(c, lambda d, lay: d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=RED + (255,), width=12), eo(q))
@functools.lru_cache(maxsize=32)
def num_card(big, sub, w=430, col=INK, size=120):
    h = int(size * 1.35) + 84; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); im = p.img()
    b = text_img(big, 'anton', size, col); im.alpha_composite(b, (int(w / 2 - b.width / 2), 8)); s = ptext(sub, 32, (104, 96, 88)); im.alpha_composite(s, (int(w / 2 - s.width / 2), h - 68)); return im
def put_capsule(c, opens, x, jy, w=300, cap=220, mark='india', sway=0.0, alpha=1.0, scale=1.0):
    """capsule_under placed by its joint: (x, jy) is where the lines meet."""
    im = capsule_under(opens, w=w, cap_w=cap, mark=mark, sway=sway); paste(c, im, x, jy - (int(w * 1.25) + 22) * scale + im.height * scale / 2, scale=scale, alpha=alpha)
def chutes(i): return tuple(i)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    fail = cu['a1'] + 2.75; then = cu['a2'] + 0.05; dy = 120 * eio(prog(t, then, 1.5)); z = 1 + 0.05 * prog(t, 0, 5) + 0.05 * eo(prog(t, fail, .3))
    c.alpha_composite(view(sea_air(), 200, 0, z)); rising_clouds(c, t, 240 + (260 if t > then else 0), n=5, seed=4)
    sx = shake(t, 0.0, 0.5, 14) + shake(t, fail, 0.5, 22)
    put_capsule(c, (1.0, 1.0, flap(t)), 520 + sx, 1080 + dy * .4, w=372, cap=236, sway=swing(t, 2.5, 2.4))
    red_ring(c, 727 + sx, 826 + dy * .4, 150, t, -1.0)
    if t < then: paste(c, banner(('ONE CAN FAIL',), 190, gold_words=('FAIL',)), W / 2, 400, scale=1.02 + 0.03 * math.sin(t * 5) + 0.10 * (1 - eo(prog(t, fail, .35))) * (t > fail))
    else: p = prog(t, then, 0.3); paste(c, banner(('THEN WHAT?',), 190, gold_words=('WHAT?',)), W / 2, 400, scale=1.3 - 0.3 * eo(p), alpha=eo(p * 1.4))


def s_drop(c, t, cu):
    b1, b2, b3, b4 = cu['b1'], cu['b2'], cu['b3'], cu['b4']; x = 120 * prog(t, 0, 10)
    if t < b4:
        c.alpha_composite(view(farmland_air(), 150 + x, 0, 1.02 + .02 * prog(t, 0, 9)))
        for k, (cx, cy) in enumerate(((900, 420), (180, 760), (700, 900))): paste(c, cloud(300 + 60 * k, seed=k + 3), (cx - t * 70) % 1500 - 200, cy, alpha=.92)
        fall = eio(prog(t, b2 + 1.0, 1.5)); px = -420 + 960 * eo(prog(t, 0, 1.6)) + 1200 * eio(prog(t, b3 - .2, 1.6)); py = 560 + 8 * math.sin(t * 2) - 60 * prog(t, b3, 1.6)
        if t >= b2 + 1.0 and t < b3 + .1: paste(c, drop_pallet(190), px - 250 - 40 * fall, 640 + 420 * fall, rot=-16 * math.sin(fall * 3), scale=0.6 + 0.4 * fall)
        if px < 1500: paste(c, airlifter(820), px, py)
        pin(c, 'TUESDAY, 15 DEC', 'light', 46, W / 2, 300, t, b1 + .05); 
        if t < b2 + .3: pin(c, 'SHEOPUR, MADHYA PRADESH', 'dark', 46, W / 2, 1250, t, b1 + 1.4)
        if b2 + .3 <= t < b3: pin(c, '2.5 KM UP', 'red', 54, 800, 880, t, b2 + .3); pop_in(c, num_card('5.25 TONNES', 'A DUMMY WEIGHT', 620, ORNG, 110), W / 2, 1264, t, b2 + 1.7)
        if t >= b3 - .1:
            o = eo(prog(t, b3, .9)); op = round((.18 + .82 * o) * 40) / 40; im = pallet_under((op, op, op), w=290, box=190, sway=swing(t, 3)); paste(c, im, 500, 830 + 50 * prog(t, b3, 3.5), alpha=eo(prog(t, b3 - .1, .25)))
            pin(c, 'GAGANYAAN', 'gold', 64, W / 2, 1230, t, b3 + .95); pin(c, "India's first human spaceflight", 'dark', 44, W / 2, 1320, t, b3 + 1.8)
        src(c, 'ISRO statement via ETV Bharat and FlightGlobal, 16–18 Dec 2026', t, b1 + .3) if t < b3 else None
    else:
        u = t - b4; down = b4 + 1.95; c.alpha_composite(view(sea_air(horizon=1180), 100, 0))
        if t < down: rising = eo(prog(t, b4, 1.9)); paste(c, rocket(760, flame=int(t * 14) % 3), W / 2, 1380 - 620 * rising - 260 * prog(t, down - .5, .5)); [paste(c, cloud(260 + 30 * k, seed=k), W / 2 + (k - 3) * 130, 1330 + 20 * math.sin(k + t * 4), alpha=.95) for k in range(7)]
        else:
            paste(c, banner(('10 PARACHUTES',), 170, gold_words=('10',)), W / 2, 400, scale=1.3 - .3 * eo(prog(t, down + .3, .3)), alpha=eo(prog(t, down + .3, .2)))
            for k in range(10):
                q = prog(t, down + .15 + k * .12, .35)
                if q > 0: paste(c, parachute(190 if k < 7 else 190), 150 + (k % 5) * 195, 700 + (k // 5) * 290 + 10 * math.sin(t * 3 + k), scale=.5 + .5 * back(q), alpha=eo(q * 1.5), rot=4 * math.sin(t * 2 + k))


def tray(c, t, cu):
    """Bottom strip: ten little parachutes in their four groups; the group being spoken about lights up."""
    groups = [(2, 'COVER', cu['c1'], (122, 132, 148)), (2, 'STEADY', cu['c2'], BLUE_T), (3, 'PULL', cu['c3'], OK_C), (3, 'MAIN', cu['c3'] + 1.35, ORNG)]
    overlay(c, lambda d, lay: d.rounded_rectangle([70, 1165, 1010, 1372], radius=28, fill=(252, 250, 246, 238), outline=INK + (255,), width=4)); x = 118
    for n, lab, t0, col in groups:
        on = t >= t0; w = n * 78
        for k in range(n): paste(c, parachute(80, 1.0, (col if on else (206, 204, 200), (250, 246, 236))), x + 39 + k * 78, 1236, scale=1 + .12 * math.sin(min(1, prog(t, t0, .35)) * math.pi), alpha=1 if on else .55)
        tx = ptext(lab, 27, INK if on else (170, 166, 160)); paste(c, tx, x + w / 2, 1328); x += w + 24


def s_ten(c, t, cu):
    c1, c2, c3 = cu['c1'], cu['c2'], cu['c3']; c.alpha_composite(view(sky(W + 10, H, (70, 130, 196), (200, 226, 240)), 0, 0)); rising_clouds(c, t, 420, n=6, seed=8)
    cy = 900; wob = (9 if t < c2 + .4 else 9 * (1 - eo(prog(t, c2 + .4, .9)))) * math.sin(t * 6)
    if t < c3: 
        paste(c, crew_capsule(300, True), W / 2, cy + 20, rot=wob * .8)
        if t < c2 + .2:
            q = eio(prog(t, c1 + .35, .8)); up = 620 * q * q; p = Pen(190, 84); p.poly([(22, 80), (58, 10), (132, 10), (168, 80)], (150, 156, 168), lw=5); lid = p.img()
            for s in (-1, 1): paste(c, parachute(150, min(1, .25 + round(prog(t, c1, .35), 1)), ((122, 132, 148), (250, 246, 236))), W / 2 + s * 92, 640 - up - 40 * eo(prog(t, c1, .3)), rot=-s * 18, alpha=eo(prog(t, c1 - .05, .2)))
            paste(c, lid, W / 2, 742 - up, rot=14 * q)
            pin(c, '2 pull the cover off', 'dark', 50, W / 2, 330, t, c1)
        else:
            q = eo(prog(t, c2 + .1, .5))
            for s in (-1, 1): paste(c, parachute(250, round((.2 + .8 * q) * 20) / 20, (BLUE_T, (250, 246, 236))), W / 2 + s * 112 + wob * 2, 616, rot=-s * 24, alpha=eo(q * 2))
            pin(c, '2 steady the capsule', 'dark', 50, W / 2, 330, t, c2)
    else:
        big = c3 + 1.0; q = eo(prog(t, c3, .5)); g = eo(prog(t, big, .8)); o = round((.16 + .84 * g) * 40) / 40; lift = 90 * g
        put_capsule(c, (o, o, o), W / 2, 985, w=330, cap=210, sway=swing(t, 2)) if t > big - .1 else paste(c, crew_capsule(210, True), W / 2, 1085)
        for k in (-1, 0, 1):
            x0, y0 = W / 2 + k * (60 + 230 * g), 900 - 250 * q - (lift if k == 0 else 20 * g) - (40 if k == 0 else 0); paste(c, parachute(120, 1.0, (OK_C, (250, 246, 236))), x0 + k * 40 * q, max(390, y0 - 40 * g), rot=-k * 22, alpha=eo(q * 2) * (1 - .0 * g))
        if t < big + .2: pin(c, '3 small ones...', 'dark', 50, W / 2, 310, t, c3)
        else: pin(c, '...pull out the 3 giants', 'gold', 54, W / 2, 310, t, big + .2)
    tray(c, t, cu)


def gauge(c, v, col, x=930, y0=470, y1=1130):
    def fn(d, lay):
        d.rounded_rectangle([x - 44, y0, x + 44, y1], radius=26, fill=(252, 250, 246, 240), outline=INK + (255,), width=5); yy = y1 - 14 - (y1 - y0 - 28) * clamp(v)
        d.rounded_rectangle([x - 30, yy, x + 30, y1 - 14], radius=16, fill=col + (255,))
    overlay(c, fn); paste(c, pill('JERK', 'dark', 34), x - 6, y1 + 46)


def s_reef(c, t, cu):
    c4, c5, c6 = cu['c4'], cu['c5'], cu['c6']; c.alpha_composite(view(sky(W + 10, H, (82, 144, 206), (214, 232, 242)), 0, 0)); rising_clouds(c, t, 320, n=5, seed=12); snap = c4 + 1.55
    if t < c5:
        o = .16 if t < snap else 1.0; s = shake(t, snap, .8, 40); q = prog(t, snap, .16); o = round((.16 + .84 * eo(q)) * 40) / 40; put_capsule(c, (o,), 470 + s * .6, 1010 - 60 * math.sin(min(1, prog(t, snap, .6)) * math.pi), w=500, cap=220)
        v = .08 if t < snap else .98 - .25 * prog(t, snap + .5, 1.2) + .02 * math.sin(t * 40); gauge(c, v, RED if t >= snap else OK_C)
        pin(c, 'All at once', 'dark', 54, 440, 310, t, c4 + .2); fstamp(c, 'ENORMOUS JERK', 470, 1270, t, c4 + 2.3, size=110)
    elif t < c6:
        a, b = c5 + 1.35, c5 + 2.1; o = .26 + .30 * eo(prog(t, a, .4)) + .44 * eo(prog(t, b, .5)); o = round(o * 40) / 40; put_capsule(c, (o,), 470, 1010, w=500, cap=220, sway=0)
        if t < b: ww = 500 * .47 * o; yy = 1010 - 625 + 500 * (.60 - .16 * o) + 24; overlay(c, lambda d, lay: d.ellipse([470 - ww - 8, yy - 16, 470 + ww + 8, yy + 24], outline=RED + (255,), width=11))
        gauge(c, .2 + .18 * eo(prog(t, a, .3)) + .07 * eo(prog(t, b, .3)), OK_C); pin(c, 'Tied half shut', 'red', 54, 440, 310, t, c5 + .35) if t < a else pin(c, 'Then let go, in stages', 'dark', 54, 440, 310, t, a)
    else:
        xs = (205, 540, 875); ops = (.28, .62, 1.0); lab = ('STAGE 1', 'STAGE 2', 'FULLY OPEN')
        overlay(c, lambda d, lay: d.rounded_rectangle([50, 430, 1030, 1060], radius=34, fill=(252, 250, 246, 240), outline=INK + (255,), width=5))
        for k in range(3):
            q = prog(t, c6 + .15 + .38 * k, .35)
            if q > 0: paste(c, parachute(290, ops[k]), xs[k], 690, scale=.6 + .4 * back(q), alpha=eo(q * 1.5)); paste(c, pill(lab[k], 'gold' if k < 2 else 'dark', 36), xs[k], 970, alpha=eo(q))
            if k and q > 0: arrow_x = (xs[k - 1] + xs[k]) / 2; arrow(c, arrow_x - 24, 900, arrow_x + 24, 900, 1.0, INK, 9)
        fstamp(c, 'A FIRST FOR INDIA', W / 2, 1215, t, c6 + 2.35, size=118, col=(206, 110, 26)); pin(c, 'TUESDAY, 15 DEC', 'light', 46, W / 2, 330, t, c6)
        src(c, '“First time… in a parachute system in India”: ISRO, via FlightGlobal, 16 Dec 2026', t, c6 + .4)


def s_apollo(c, t, cu):
    d1, d2, d3, d4, d5, d6 = (cu[k] for k in ('d1', 'd2', 'd3', 'd4', 'd5', 'd6')); fold = d4 + 2.15
    if t < d2 - .1:
        c.alpha_composite(view(sea_air(), 200, 0)); rising_clouds(c, t, 240, n=5, seed=6); put_capsule(c, (1., 1., 1. if t < d1 + 1.5 else flap(t)), 520 + shake(t, d1 + 1.5, .5, 18), 1120, w=340, cap=220, sway=swing(t, 2.5)); pin(c, 'What if one still fails?', 'red', 62, W / 2, 400, t, d1 + .75)
        if t > d1 + 1.5: red_ring(c, 709, 890, 138, t, d1 + 1.5)
    elif t < d3 - .1:
        u = prog(t, d2 - .1, d3 - d2); c.alpha_composite(view(night_sky(), 100 + 60 * u, 0)); twinkle(c, t, n=12); paste(c, moon_disc(), 250 + 20 * u, 560, scale=1.12 - .14 * u); paste(c, earth_globe(620), 830, 1420)
        q = eio(u); x, y = 360 + 330 * q, 700 + 370 * q; overlay(c, lambda d, lay: [d.ellipse([360 + 330 * q * k / 12 - 5, 700 + 370 * q * k / 12 - 5, 360 + 330 * q * k / 12 + 5, 700 + 370 * q * k / 12 + 5], fill=(255, 255, 255, 150)) for k in range(12)])
        paste(c, crew_capsule(170, False, 'usa'), x, y, rot=-130 + 30 * q); pin(c, 'APOLLO 15', 'gold', 66, 690, 420, t, d2 + 1.5)
    elif t < d5 - .1:
        u = prog(t, d3, d5 - d3); hgt = 3050 - 900 * prog(t, d3 - .1, fold - d3) if t < fold else 2000 - 260 * prog(t, fold - .4, 2); hgt = 3050 - (3050 - 1825) * prog(t, d3 - .1, fold - d3 + .1) - 150 * prog(t, fold, 1.6)
        c.alpha_composite(view(sea_air(), 220, int(60 * u))); rising_clouds(c, t, 300, n=5, seed=9); o = 1.0 if t < fold else max(flap(t), round((1 - .8 * eo(prog(t, fold, .45))) * 40) / 40); put_capsule(c, (1., 1., o), 440 + shake(t, fold, .6, 26), 1080, w=340, cap=220, mark='usa', sway=swing(t, 2.5))
        if t < d4 - .05: pin(c, '3 men', 'dark', 52, 180, 400, t, d3); pin(c, '3 perfect parachutes', 'gold', 52, 640, 400, t, d3 + .65)
        alt_tape(c, hgt, x=985, y0=540, y1=1240); 
        if t > fold: red_ring(c, 629, 850, 132, t, fold + .1); fstamp(c, 'ONE FOLDS', 440, 420, t, fold + .15, size=130)
        src(c, 'Opened at about 3,050 m, one collapsed at about 1,825 m: NASA, 1972', t, d4 + .3) if t >= d4 else None
    elif t < d6 - .05:
        c.alpha_composite(view(sea_air(), 60, 0, 1.06)); bob = 6 * math.sin(t * 2); paste(c, recovery_ship(760), 440, 1170 + bob, rot=.8 * math.sin(t * 1.6)); put_capsule(c, (1., 1., flap(t)), 800, 640 + 60 * prog(t, d5, 2.5), w=170, cap=104, mark='usa', sway=swing(t, 3)); radio_waves(c, 470, 1010 + bob, t, n=4, r0=50, gap=62, a0=-80, a1=-10)
        pin(c, 'RESCUE SHIP', 'dark', 48, 330, 1370, t, d5 + .2)
    else:
        c.alpha_composite(view(sea_air(), 60, 0, 1.06)); rising_clouds(c, t, 420, n=4, seed=9); put_capsule(c, (1., 1., flap(t)), 520, 1240, w=250, cap=160, mark='usa', sway=swing(t, 3)); dim(c, 120); p = prog(t, d6, .3)
        paste(c, banner(('“STAND BY FOR', 'A HARD IMPACT”'), 165, gold_words=('HARD', 'IMPACT”')), W / 2, 560 + shake(t, d6 + 1.3, .5, 14), scale=1.25 - .25 * eo(p), alpha=eo(p * 1.4)); src(c, 'Radio call from USS Okinawa, quoted by Universe Today', t, d6 + .2)


def s_fuel(c, t, cu):
    e1, e2, e3 = cu['e1'], cu['e2'], cu['e3']; c.alpha_composite(view(sky(W + 10, H, (96, 148, 196), (220, 232, 238)), 0, 0)); rising_clouds(c, t, 380, n=5, seed=15); burn = e2 + 1.9; cut = e3 + 1.35; cx, jy = 470, 750 + 4 * math.sin(t * 3)
    nl = 7; snapped = int(4 * prog(t, cut, .7)) if t >= cut else 0; tops = [(cx + 330 + k * 34, 250) for k in range(nl)]
    def lines(d, lay):
        for s in (-1, 0):
            for k in range(nl): d.line([(cx, jy), (cx + (-420 if s else -70) + k * 34, 235)], fill=(70, 66, 64, 255), width=5)
        for k in range(nl):
            hx, hy = tops[k]; hot = t > burn + .3 and k < 5
            if k < snapped:
                m = .34 + .05 * k; f = prog(t, cut + .16 * k, .5); d.line([(cx, jy), (cx + (hx - cx) * m + 20 * f, jy + (hy - jy) * m + 60 * f)], fill=(70, 66, 64, 255), width=5); d.line([(hx + 40 * f, hy), (cx + (hx - cx) * (m + .12) + 70 * f, jy + (hy - jy) * (m + .12) + 20 * f)], fill=(70, 66, 64, 255), width=5)
            else: d.line([(cx, jy), (hx, hy)], fill=((206, 84, 40, 255) if hot else (70, 66, 64, 255)), width=6 if hot else 5)
    overlay(c, lines); paste(c, crew_capsule(460, True, 'usa'), cx, jy + 212)
    if t >= e2 + .1:
        r = np.random.default_rng(5); fire = prog(t, burn, .4)
        def spray(d, lay):
            for k in range(70):
                f = (t * 1.5 + r.random()) % 1; sp = r.random() - .5; x = cx + 150 + 190 * f + sp * 170 * f; y = jy + 150 - 560 * f - 60 * f * abs(sp); rr = 7 + 24 * f * (1 - f) * 2.4 + 10 * fire * (1 - f); h_ = r.random()
                col = (156, 196, 110) if h_ > fire else ((255, 206, 70) if f < .4 else (240, 120, 40)); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(225 * (1 - f) + 20),))
        overlay(c, spray); spark(c, cx + 320, jy - 320, t, 56) if t > burn + .3 else None
    if t < e2: pin(c, 'What went wrong?', 'red', 62, W / 2, 330, t, e1); pin(c, 'LEFTOVER FUEL', 'gold', 58, cx, 1262, t, e1 + 1.25)
    elif t < e3: pin(c, 'Leftover fuel, dumped on the way down' if t < burn else 'It was burning', 'dark' if t < burn else 'red', 42 if t < burn else 62, W / 2, 330, t, e2 + .1 if t < burn else burn)
    else: pop_in(c, num_card('BURNING FUEL', 'NASA: “THE MOST PROBABLE CAUSE”', 720, RED, 104), W / 2, 1258, t, e3 + .1)
    src(c, 'NASA, Apollo 15 main parachute failure report, Dec 1971', t, e1 + .4)


def trio(c, t, t0, y, states, labels=None, size=250):
    """Three parachute tiles: 'ok' (tick), 'bad' (folded, cross) or 'spare' (gold tag)."""
    for k, st in enumerate(states):
        q = prog(t, t0 + .18 * k, .35); x = 205 + k * 335
        if q <= 0: continue
        bg = {'ok': (226, 242, 228), 'bad': (246, 222, 218), 'spare': (252, 240, 206)}[st]; p = Pen(300, 360); p.rect([4, 4, 296, 356], bg, lw=5, r=30); tile = p.img(); ch = parachute(size, .2 if st == 'bad' else 1.0); tile.alpha_composite(ch.resize((int(ch.width * .84), int(ch.height * .84))), (int(150 - ch.width * .42), 24))
        tx = ptext(labels[k], 38, {'ok': (34, 120, 66), 'bad': (190, 50, 46), 'spare': (150, 100, 10)}[st]); tile.alpha_composite(tx, (int(150 - tx.width / 2), 290)); paste(c, tile, x, y, scale=.6 + .4 * back(q), alpha=eo(q * 1.5))


def s_spare(c, t, cu):
    f1, f2, f3, f4 = cu['f1'], cu['f2'], cu['f3'], cu['f4']
    if t < f3 - .1:
        c.alpha_composite(view(sea_air(), 220, 0)); rising_clouds(c, t, 330, n=5, seed=9)
        if t < f2 - .05: put_capsule(c, (1., 1., flap(t)), 520, 790, w=280, cap=170, mark='usa', sway=swing(t, 3)); trio(c, t, f1 + .1, 1180, ('ok', 'ok', 'bad'), ('WORKING', 'WORKING', 'GONE'))
        else:
            p = prog(t, f2 + 1.15, .3); put_capsule(c, (1., 1., flap(t)), 520, 1130, w=330, cap=215, mark='usa', sway=swing(t, 2.5)); paste(c, banner(('BUILT TO NEED', 'ONLY TWO'), 150, gold_words=('TWO',)), W / 2, 460, scale=1.3 - .3 * eo(p), alpha=eo(p * 1.4)); src(c, 'NASA: designed to land safely “with only two parachutes”', t, f2 + .3)
    elif t < f4 - .1:
        c.alpha_composite(view(sea_air(), 160, 0)); rising_clouds(c, t, 200, n=5, seed=4); put_capsule(c, (1., 1., 1.), W / 2, 800, w=290, cap=180, sway=swing(t, 2)); sp = f3 + 1.75
        pin(c, 'GAGANYAAN', 'gold', 60, W / 2, 300, t, f3); trio(c, t, f3 + .25, 1180, ('ok', 'ok', 'ok' if t < sp else 'spare'), ('NEEDED', 'NEEDED', '+1' if t < sp else 'SPARE')); src(c, 'ISRO: two are enough, “the third is redundant” (Nov 2022)', t, f3 + .4)
    else:
        u = prog(t, f4, 4.2); c.alpha_composite(view(farmland_air(horizon=760), 200, int(100 * u))); rising_clouds(c, t, 160, n=3, seed=4); land = f4 + 3.6; y = 560 + 190 * eio(prog(t, f4, 3.6)); im = pallet_under((1., 1., .16), w=300, box=200, sway=swing(t, 2) * (1 - prog(t, land, .3)), label='5 T')
        paste(c, im, 520, y + 110); red_ring(c, 688, y + 34, 118, t, f4 + 2.5); pin(c, 'JHANSI, NOV 2022', 'light', 50, W / 2, 300, t, f4 + .1); pin(c, "THIS ONE DIDN'T OPEN", 'red', 42, 740, y - 130, t, f4 + 2.7)
        fstamp(c, 'LANDED SOFTLY', W / 2, 1265, t, land - .05, size=125, col=OK_C); src(c, 'ISRO, parachute airdrop test, 18 Nov 2022', t, f4 + .3)


def s_physics(c, t, cu):
    g1, g2 = cu['g1'], cu['g2']; c.alpha_composite(view(sky(W + 10, H, (84, 146, 206), (218, 234, 242)), 0, 0))
    if t < g2 - .1:
        k = eio(prog(t, g1 + 1.35, 1.0)); pw = .12 + .88 * eio(prog(t, g1 + 2.6, 1.0)); rising_clouds(c, g1 + (t - g1) * (1 + .6 * k), 340, n=6, seed=21); put_capsule(c, (1., 1.), 540 + shake(t, g1 + 1.4, .5, 8), 870, w=330, cap=210, sway=swing(t, 2)); push_arrows(c, 540, 1085, pw, n=5, t=t)
        pin(c, 'A LITTLE FASTER', 'red', 56, W / 2, 300, t, g1 + 1.35); pin(c, 'A LOT MORE PUSH', 'gold', 60, W / 2, 400, t, g1 + 2.7)
    else:
        rising_clouds(c, t, 260, n=5, seed=22); u = eio(prog(t, g2, 2.6)); overlay(c, lambda d, lay: d.line([(540, 250), (540, 1380)], fill=(255, 255, 255, 190), width=6)); ya, yb = 690 + 260 * u, 700 + 330 * u
        put_capsule(c, (1., 1.), 275, yb, w=200, cap=140, sway=swing(t, 2)); put_capsule(c, (1., 1., 1.), 805, ya, w=180, cap=140, sway=swing(t + 1, 2))
        pin(c, '2 OPEN', 'red', 58, 275, 330, t, g2 + .1); pin(c, '3 OPEN', 'dark', 58, 805, 330, t, g2 + .25); pin(c, 'Almost level', 'gold', 60, W / 2, 1310, t, g2 + 1.7)


def s_next(c, t, cu):
    h1, h2 = cu['h1'], cu['h2']; c.alpha_composite(view(night_sky(), 160 + 20 * t, 0)); twinkle(c, t, n=14); paste(c, earth_globe(1060), 540, 1560)
    q = eio(prog(t, h1, 3.4)); a = math.radians(205 + 95 * q); x, y = 540 + 620 * math.cos(a), 1500 + 780 * math.sin(a)
    overlay(c, lambda d, lay: [d.ellipse([540 + 620 * math.cos(math.radians(205 + 95 * q * k / 26)) - 5, 1500 + 780 * math.sin(math.radians(205 + 95 * q * k / 26)) - 5, 540 + 620 * math.cos(math.radians(205 + 95 * q * k / 26)) + 5, 1500 + 780 * math.sin(math.radians(205 + 95 * q * k / 26)) + 5], fill=(255, 214, 120, 190)) for k in range(26)])
    paste(c, crew_capsule(210, False), x, y, rot=40 - 110 * q)
    if t < h2 - .05: pin(c, 'NOBODY ON BOARD', 'red', 62, W / 2, 360, t, h1 + .5)
    else: pop_in(c, calendar_page('LIKELY', '2027', 400), W / 2, 520, t, h2 + .1)
    src(c, 'First uncrewed flight “likely to slip into 2027”: ETV Bharat, 18 Dec 2026', t, h1 + .6)


def s_end(c, t, cu):
    i1, j1 = cu['i1'], cu['j1']; hit = i1 + 1.75; sea = sea_air(horizon=900)
    if t < j1 - .25:
        c.alpha_composite(view(sea, 200, 0)); 
        if t < hit: rising_clouds(c, t, 260, n=4, seed=9); put_capsule(c, (1., 1., flap(t)), 520, 480 + 640 * eio(prog(t, i1 - .3, hit - i1 + .3)) ** 1.2, w=300, cap=200, mark='usa', sway=swing(t, 2))
        else:
            b = 10 * math.sin(t * 2.4); 
            for k, (x, r_) in enumerate(((190, 70), (880, -66))): paste(c, parachute(330, 1.0).crop((0, 0, 330, 182)), x, 1190 + b * .5 + 6 * math.sin(t * 2 + k), rot=r_ * .16)
            paste(c, crew_capsule(330, True, 'usa'), 530, 1100 + b, rot=3 * math.sin(t * 2)); q = 1 - prog(t, hit, .9)
            if q > 0:
                def splash(d, lay):                                     # separate drops flying out and falling back, plus foam at the waterline
                    r = np.random.default_rng(11)
                    for k in range(46):
                        an = math.radians(18 + 144 * r.random()); v = .55 + .75 * r.random(); f = 1 - q; x = 530 + math.cos(an) * 620 * v * f + (150 if math.cos(an) > 0 else -150); y = 1235 - math.sin(an) * 900 * v * f + 900 * f * f; rr = (6 + 15 * r.random()) * (.45 + .55 * q)
                        d.ellipse([x - rr, y - rr * 1.25, x + rr, y + rr * 1.25], fill=(236, 246, 250, int(245 * min(1, q * 1.6))))
                    for k in range(12): x = 530 + (k - 5.5) * (44 + 34 * (1 - q)); rr = 30 * q + 4; d.ellipse([x - rr, 1250 - rr * .55 + b, x + rr, 1250 + rr * .55 + b], fill=(240, 248, 250, int(230 * q)))
                overlay(c, splash)
            w0 = hit + .45; p = Pen(620, 90); p.rect([8, 8, 612, 82], (238, 150, 50), lw=5, r=40); pop_in(c, p.img(), 530, 1330 + b * .6, t, w0 - .1)
            for k in range(3): qk = prog(t, w0 + .12 * k, .3); paste(c, person('man', (240, 240, 244), 0, 250, wave=1 if math.sin(t * 7 + k) > -.3 else 0), 350 + 180 * k, 1210 + b * .6, alpha=eo(qk * 1.5), scale=.7 + .3 * back(qk)) if qk > 0 else None
            pin(c, 'NOBODY HURT', 'gold', 78, W / 2, 420, t, hit + .55)
        return
    a = j1; kick = j1 + 1.2; c.alpha_composite(view(sea, 200, 0)); put_capsule(c, (1., 1., flap(t)), 520, 1180, w=330, cap=210, mark='usa', sway=swing(t, 2)); dim(c, 150)
    p1 = prog(t, a - .2, .25); paste(c, banner(('“HARD IMPACT”?',), 112), W / 2, 338, scale=1.2 - .2 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, .35); paste(c, banner(('+5 KM/H',), 240, gold_words=('+5', 'KM/H')), W / 2, 625, scale=1.4 - .4 * eo(p2), alpha=eo(p2 * 1.4)); pop_in(c, _speeds(), W / 2, 942, t, kick + .35)
        bt = j1 + DURS['j1'] - .3
        if bt <= t < bt + .3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(110 * (1 - prog(t, bt, .3))))))
        qb = prog(t, kick + .6, .4)
        if qb > 0:
            box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box); d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Would you take a seat on Gaganyaan?', 40, (255, 255, 255)), (36, 26)); box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 98)); paste(c, box, W / 2, 1195, alpha=eo(qb))
    src(c, 'Landed at 22 mph instead of the expected 19 mph: NASA', t, j1)


@functools.lru_cache(maxsize=1)
def _speeds():
    p = Pen(900, 250); p.rect([4, 4, 896, 246], (252, 250, 246), lw=5, r=26); im = p.img()
    for k, (lab, v, s, col) in enumerate((('Planned', 30.6, '30.6 km/h', (58, 98, 158)), ('Two parachutes', 35.4, '35.4 km/h', (206, 74, 52)))):
        y = 34 + k * 100; l = ptext(lab, 34, INK); im.alpha_composite(l, (34, y + 14)); d = ImageDraw.Draw(im); x0 = 330; d.rounded_rectangle([x0, y, x0 + v * 9, y + 78], radius=14, fill=col + (255,)); n = ptext(s, 36, (255, 255, 255)); im.alpha_composite(n, (x0 + 18, y + 10))
    return im


FN = {n: globals()['s_' + n] for n, _ in SCENES}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu); yr, sep = None, 0.0
    if name == 'apollo' and t >= cu['d2'] - .1: yr, sep = ('1971' if t < cu['d3'] - .1 else None), 0.45
    if name == 'fuel' or (name == 'spare' and t < cu['f3'] - .1): sep = 0.4
    if name == 'end' and t < cu['j1'] - .25: yr, sep = '1971', 0.35
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep); k = T.line_at(gt)
    if k and k != 'j1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 2.75, 'hit'), (S_['a2'] + .05, 'stamp'), (S_['b1'] + .1, 'tick'), (S_['b1'] + 1.4, 'tick'), (S_['b2'] + .3, 'tick'), (S_['b2'] + 1.0, 'whoosh'), (S_['b2'] + 1.7, 'hit'), (S_['b3'], 'whoosh'), (S_['b3'] + .95, 'stamp'), (S_['b3'] + 1.8, 'tick'), (S_['b4'], 'rise'), (S_['b4'] + 2.25, 'stamp')]
    ev += [(S_['b4'] + 2.1 + .12 * k, 'tick') for k in range(10)]
    ev += [(S_['c1'] + .4, 'whoosh'), (S_['c2'] + .1, 'whoosh'), (S_['c2'] + .7, 'tick'), (S_['c3'], 'tick'), (S_['c3'] + 1.0, 'whoosh'), (S_['c3'] + 1.35, 'hit'), (S_['c4'] + 1.55, 'hit'), (S_['c4'] + 2.3, 'stamp'), (S_['c5'] + .35, 'stamp'), (S_['c5'] + 1.35, 'whoosh'), (S_['c5'] + 2.1, 'whoosh')]
    ev += [(S_['c6'] + .15 + .38 * k, 'tick') for k in range(3)] + [(S_['c6'] + 2.35, 'stamp')]
    ev += [(S_['d1'] + .75, 'tick'), (S_['d1'] + 1.5, 'hit'), (S_['d2'], 'whoosh'), (S_['d2'] + 1.5, 'stamp'), (S_['d3'], 'tick'), (S_['d3'] + .65, 'tick'), (S_['d4'] + 1.0, 'rise'), (S_['d4'] + 2.15, 'hit'), (S_['d4'] + 2.3, 'stamp'), (S_['d5'], 'whoosh'), (S_['d5'] + .6, 'tick'), (S_['d5'] + 1.2, 'tick'), (S_['d6'], 'hit'), (S_['d6'] + 1.3, 'hit')]
    ev += [(S_['e1'], 'tick'), (S_['e1'] + 1.25, 'stamp'), (S_['e2'] + .1, 'whoosh'), (S_['e2'] + 1.9, 'hit'), (S_['e3'] + .1, 'stamp'), (S_['e3'] + 1.35, 'tick'), (S_['e3'] + 1.5, 'tick'), (S_['e3'] + 1.65, 'tick'), (S_['e3'] + 1.85, 'hit')]
    ev += [(S_['f1'] + .1 + .18 * k, 'tick') for k in range(3)] + [(S_['f2'] + 1.15, 'stamp'), (S_['f3'], 'whoosh'), (S_['f3'] + 1.75, 'stamp'), (S_['f4'], 'whoosh'), (S_['f4'] + 2.5, 'tick'), (S_['f4'] + 3.55, 'stamp')]
    ev += [(S_['g1'] + 1.35, 'tick'), (S_['g1'] + 2.7, 'stamp'), (S_['g2'], 'whoosh'), (S_['g2'] + 1.7, 'stamp'), (S_['h1'] + .5, 'stamp'), (S_['h2'] + .1, 'tick'), (S_['i1'] + 1.75, 'hit'), (S_['i1'] + 1.78, 'whoosh'), (S_['i1'] + 2.3, 'stamp'), (S_['j1'] + 1.2, 'hit'), (S_['j1'] + DURS['j1'] - .3, 'boom')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=43, drop=S_['j1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(g) for g in sys.argv[3:]]; n = len(ts); cols = 6; cw, ch = 360, 640
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/{sys.argv[2]}.jpg', quality=88)
    elif mode == 'cues':                                                  # one check sheet per 18 cues: mid and end of every line
        ts = [x for k in T.start for x in (T.start[k] + DURS[k] * .45, T.start[k] + DURS[k] * .97)]; print([round(x, 2) for x in ts])
        for s in range(0, len(ts), 18): os.system(f'python3 {D}/build.py sheet s{s // 18} ' + ' '.join(f'{x:.2f}' for x in ts[s:s + 18]))
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
