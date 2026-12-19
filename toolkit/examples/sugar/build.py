"""Why India is buying sugar (19 Dec 2026, 7 PM): exports in spring, "There is a shortage" in December, rain, red rot and
petrol in between. Illustrated style, ~113 s.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/sugar'
LINES = json.load(open('/home/claude/tts/sugar.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('news', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']), ('rewind', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('fields', ['d1', 'd2', 'd3', 'd4']), ('petrol', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']), ('gap', ['f1', 'f2', 'f3', 'f4', 'f5']),
          ('shop', ['g1', 'g2', 'g3']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b2': '"There is a shortage."', 'b3': 'This season, India will eat about 290 lakh tonnes.', 'b4': 'It expects to make 270.', 'b5': 'So it hopes to import 20 to 30 lakh tonnes.',
            'c3': '15 lakh tonnes. In February, the limit went up again.', 'e5': 'Last season, about 1 spoon in every 10 went that way.', 'f4': "Without imports, that's about 15 lakh tonnes.",
            'f5': "For all of India, that's 19 days of sugar.", 'g2': "A kilo was about ₹47 last December. Now it's ₹61."})
BLUE, ORANGE, TEAL, GRN = (58, 78, 160), (236, 150, 56), (40, 130, 130), (36, 130, 80)
KIT = kitchen_world(); KITN = kitchen_world(night=True); PORT = port_world(); STAGE = stage(spot=1.0); PET = petrol_world(); PETB = petrol_world(sign=' '); GOD = godown_world(); STR = street_world()
CANE = cane_world('ok'); DRY = cane_world('dry'); FLOOD = cane_world('flood')
CTR = 1326
ETH = 'PTI via Outlook Business (11 Jul 2026): 20% blending, less imported crude'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.15 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def stand(c, im, x, y, scale=1.0, alpha=1.0, rot=0): paste(c, im, x, y - im.height * scale / 2, scale=scale, alpha=alpha, rot=rot)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s if not s.startswith('Our') else s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def dim(c, a, col=(18, 20, 34)): overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=col + (int(a),)))
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))


@functools.lru_cache(maxsize=64)
def card(big, small, w=420, h=300, col=INK, bg=(252, 250, 246), sz=150, strike=False):
    """White number card: a big Anton number and one small line."""
    p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], bg, lw=5, r=22); im = text_img(big, 'anton', sz * 2, col); m = (w - 50) * 2
    if im.width > m: im = im.resize((int(m), int(im.height * m / im.width)), Image.LANCZOS)
    p.im.alpha_composite(im, (int(w - im.width / 2), int(h * 0.80 - im.height / 2))); fs = 34
    while pfont(fs * 2).getlength(small) / 2 > w - 40: fs -= 1
    p.text(small, w / 2, h * 0.83, fs, INK)
    if strike: p.line([(w * .16, h * .52), (w * .84, h * .28)], RED, 14)
    return p.img()


@functools.lru_cache(maxsize=128)
def need_bars(a, b, gap):
    """Demand 290 vs output 270, with the missing 20 ringed in red. a, b = fill 0-1."""
    p = Pen(940, 620); p.rect([3, 3, 937, 617], (252, 250, 246), lw=4, r=24); base = 520; k = 1.26
    for x, v, f, col, lab in ((270, 290, a, (196, 108, 20), 'INDIA EATS'), (670, 270, b, GRN, 'INDIA MAKES')):
        h = v * k * f
        if h > 3: p.rect([x - 125, base - h, x + 125, base], col, lw=4, r=6)
        if f > .95: im = text_img(str(v), 'anton', 220, WHITE); p.im.alpha_composite(im, (int(x * 2 - im.width / 2), int((base - h / 2) * 2 - im.height / 2)))
        p.text(lab, x, base + 46, 38, INK)
    p.line([(60, base), (880, base)], INK, 5)
    if gap:
        y0, y1 = base - 290 * k, base - 270 * k; p.rect([545, y0 - 4, 795, y1 - 3], (255, 214, 204), ol=RED, lw=7, r=4)
        for x in range(400, 540, 34): p.line([(x, y0), (x + 20, y0)], RED, 7)
        p.poly([(808, (y0 + y1) / 2), (836, (y0 + y1) / 2 - 16), (836, (y0 + y1) / 2 + 16)], RED, ol=None); p.text('-20', 878, (y0 + y1) / 2, 44, RED)
    p.text('LAKH TONNES, 2026-27 SEASON', 470, 48, 34, (110, 108, 106)); return p.img()


@functools.lru_cache(maxsize=2)
def brazil(w=170):
    h = int(w * .68); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (38, 150, 80), lw=4, r=6); p.poly([(w * .5, h * .12), (w * .92, h * .5), (w * .5, h * .88), (w * .08, h * .5)], (252, 214, 60), ol=None); p.ell([w * .5 - h * .22, h * .28, w * .5 + h * .22, h * .72], (40, 70, 150), ol=None); return p.img()


def heap(c, x, y, n, t, t0, w=150, per=0.07, label='SUGAR', rowmax=4):
    """A pyramid of sacks that stacks up one by one."""
    i = 0; row = rowmax; lev = 0
    while i < n and row > 0:
        for j in range(row):
            if i >= n: break
            q = prog(t, t0 + i * per, 0.22)
            if q > 0: stand(c, sugar_sack(label, w), x + (j - (row - 1) / 2) * w * 0.92, y - lev * w * 0.98 - 160 * (1 - eo(q)), alpha=eo(q * 2))
            i += 1
        row -= 1; lev += 1


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    k2 = cu['a2']; ab, gone = k2, k2 + 1.55; lv = 1.0 - 0.78 * eio((t - 0.15) / 4.6)
    c.alpha_composite(view(KIT, x=210, zoom=1.0 + 0.010 * t)); sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4)); jy = CTR + 14
    stand(c, sugar_jar(round(lv, 2), 560), 350 + 5 * math.sin(t * 9) * (t < 2.6), jy); stand(c, chai_glass(300), 800, jy); steam(c, 800, jy - 300, t)
    paste(c, spoon(230), 640, 1130 + 10 * math.sin(t * 3), rot=swing(t, 5))
    if t >= ab:
        for i in range(7):
            q = clamp((t - ab - i * 0.22) / 1.5)
            if 0 < q < 1: paste(c, sugar_sack('SUGAR', 170), 350 + 900 * q, 1050 - 190 * math.sin(math.pi * q * .8), scale=.7 + .3 * q, rot=-30 * q)
    paste(c, banner(('INDIA IS SHORT', 'OF SUGAR'), 168, gold_words=('SUGAR',), w=980), W / 2 + sh, 480, scale=(1.0 + 0.008 * t) * hit_scale(t, 0, 0.3))
    if t >= ab:
        if t < gone: pin(c, 'SOLD ABROAD THIS YEAR', 'light', 54, W / 2, 740, t, ab + 0.1)
        else: pin(c, 'WHERE DID IT GO?', 'red', 76, W / 2, 750, t, gone); pop_in(c, text_img('?', 'anton', 210, RED), 350, 1185, t, gone + 0.15)


def s_news(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'b{i}'] for i in range(2, 7)); S1 = 'PTI via ThePrint; Deccan Herald (17 Dec 2026)'
    if t < k3:
        c.alpha_composite(view(STAGE)); on_ground(c, person('office', BLUE, 1, 560), W / 2, dy=-60 + walk_y(t, 1.1)); on_ground(c, lectern(420, 'DELHI'), W / 2, dy=30)
        pin(c, "INDIA'S FOOD SECRETARY", 'dark', 48, W / 2, 330, t, 0.1); pin(c, 'THURSDAY, 17 DECEMBER 2026', 'light', 38, W / 2, 425, t, 0.5)
        if t >= k2: pop_in(c, speech('"There is / a shortage."', 820, 84), W / 2 + 10, 645, t, k2, extra=hit_scale(t, k2 + .05))
        src(c, S1, t, 0.4); return
    if t < k5:
        c.alpha_composite(view(KIT, x=210)); dim(c, 70, (250, 240, 220)); a = round(eo((t - k3 - .3) / 1.4), 2); b = round(eo((t - k4 - .1) / 1.0), 2)
        pop_in(c, need_bars(a, b, t >= k4 + 1.15), W / 2, 640, t, k3, 0.3, extra=1 + .05 * (hit_scale(t, k4 + 1.15) - 1) * 4)
        stand(c, sugar_jar(0.4, 300), 250, CTR + 14); stand(c, chai_glass(220), 830, CTR + 14); steam(c, 830, CTR - 206, t, h=100); src(c, S1 + '. Season: October to September', t, k3); return
    if t < k6:
        u = t - k5; c.alpha_composite(view(PORT, x=360 - 130 * eio(u / 2.8))); pop_in(c, card('20-30 LAKH', 'TONNES TO IMPORT', 760, 300, RED, sz=170), W / 2, 480, t, k5 + 0.9, extra=hit_scale(t, k5 + 1.0))
        for i in range(5):
            q = clamp((u - i * .42) / 1.6)
            if q > 0: stand(c, sugar_sack('SUGAR', 190), 1180 - (320 + i * 10) * q - i * 0 - 160 * i * q, 1380 + 20 * (i % 2) + walk_y(t + i * .2, 2, 10))
        src(c, S1, t, k5); return
    c.alpha_composite(view(CANE, x=210, zoom=1 + .012 * (t - k6)))
    def ped(d, lay): d.rectangle([150, 1030, 510, 1400], fill=(250, 244, 230, 255), outline=INK + (255,), width=6); d.rectangle([570, 1130, 930, 1400], fill=(250, 244, 230, 255), outline=INK + (255,), width=6)
    q = eo((t - k6) / .4); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ped(ImageDraw.Draw(lay), lay)
    for x, y, n, f in ((330, 1030, '1', brazil(200)), (750, 1130, '2', flag('india', 200))):
        paste(lay, text_img(n, 'anton', 190, INK), x, y + 130)
    c.alpha_composite(lay, (0, 0)) if q >= 1 else paste(c, lay, W / 2, H / 2 + 400 * (1 - q), alpha=q)
    z1, z2 = k6 + 1.55, k6 + 2.75
    if t >= z1: stand(c, sugar_sack('SUGAR', 250), 330, 1034 - 300 * (1 - eo((t - z1) / .25))); pop_in(c, brazil(200), 330, 650, t, z1 + .2)
    if t >= z2: stand(c, sugar_sack('SUGAR', 230), 750, 1134 - 300 * (1 - eo((t - z2) / .25))); pop_in(c, flag('india', 200), 750, 780, t, z2 + .1)
    pin(c, "THE WORLD'S NO. 2 SUGAR MAKER", 'gold', 48, W / 2, 440, t, k6 + .3); src(c, 'PTI (14 May 2026); Bloomberg (21 Aug 2026)', t, k6)


def s_rewind(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'c{i}'] for i in range(2, 7))
    if t < k4 or t >= k5:
        c.alpha_composite(view(PORT, x=230 + 8 * math.sin(t * .8)))
    if t < k2: pop_in(c, calendar_page('NOVEMBER', '2025', 480), W / 2, 700, t, 0.0, rot=swing(t, 2)); return
    if t < k4:
        pin(c, 'EXPORTS OPEN', 'gold', 70, W / 2, 400, t, k2 + 1.6)
        for i in range(9):                                                                     # sacks climb on to the ship
            q = ((t * .42 + i / 9) % 1.0); x = -80 + 800 * q; y = 1330 - (300 * max(0, q - .55) / .45 if q > .55 else 0); paste(c, sugar_sack('SUGAR', 170), x, y - 90 + walk_y(t + i * .2, 2, 8), scale=1 - .25 * q)
        if t >= k3:
            pop_in(c, card('15 LAKH', 'TONNES CLEARED, NOV 2025', 460, 270, GRN, sz=130), 300, 660, t, k3); pop_in(c, card('+5 LAKH', 'TONNES, FEB 2026', 460, 270, GRN, sz=130), 780, 660, t, k3 + 1.75, extra=hit_scale(t, k3 + 1.75))
        src(c, 'Business Standard; PTI (14 May 2026). About 6.5 lakh tonnes had shipped by mid-May', t, k2); return
    if t < k5:
        c.alpha_composite(view(CANE, x=210)); u = t - k4; on_ground(c, factory(430, (186, 108, 78)), W / 2, dy=20); smoke(c, W / 2 + 90, 930, t, 5, 60)
        a = round(eo(u / .6), 2); pop_in(c, card('343', 'LAKH TONNES EXPECTED', 440, 280, INK, sz=170), 290, 560, t, k4); pop_in(c, card('306', 'REVISED ESTIMATE', 440, 280, RED, sz=170), 790, 560, t, k4 + 1.0, extra=hit_scale(t, k4 + 1.0)); arrow(c, 505, 560, 572, 560, prog(t, k4 + .7, .3), RED, 14)
        src(c, 'PIB factsheet (26 Aug 2026), 2025-26 season, before ethanol', t, k4); return
    if t < k6:
        for i in range(4): stand(c, sugar_sack('SUGAR', 190), 190 + i * 235, 1385)
        pop_in(c, calendar_page('MAY 2026', '13', 400), W / 2, 560, t, k5, rot=swing(t, 2)); fstamp(c, 'EXPORTS BANNED', W / 2, 900, t, k5 + 0.75, 140); src(c, 'DGFT order of 13 May 2026, via PTI; Business Standard', t, k5); return
    for i in range(8):
        q = 1 - ((t * .40 + i / 8) % 1.0); x = -80 + 800 * q; y = 1330 - (300 * max(0, q - .55) / .45 if q > .55 else 0); paste(c, sugar_sack('RAW SUGAR', 180, col=(232, 204, 152)), x, y - 90 + walk_y(t + i * .2, 2, 8), scale=1 - .25 * q)
    pop_in(c, calendar_page('AUGUST', '2026', 340), 250, 590, t, k6, rot=swing(t, 2)); z = k6 + 2.35
    pop_in(c, card('100%' if t < z else '0%', 'TAX ON RAW SUGAR', 480, 330, INK if t < z else RED, sz=190), 730, 590, t, k6 + .7, extra=hit_scale(t, z)); src(c, 'DGFT, 20 Aug 2026, first 10 lakh tonnes (PTI; Bloomberg)', t, k6)


def s_fields(c, t, cu):
    k2, k3, k4 = cu['d2'], cu['d3'], cu['d4']
    if t < k2: c.alpha_composite(view(CANE, x=100 + 120 * eio(t / 2), zoom=1 + .03 * t)); on_ground(c, person('elder', (246, 244, 236), 2, 430), 540, dy=60 + walk_y(t, 1.2)); pin(c, '1. THE FIELDS', 'gold', 84, W / 2, 440, t, 0.75); return
    if t < k3:
        z = k2 + 1.45; c.alpha_composite(view(DRY, x=210)); q = eio((t - z) / .45); wx = int(W * (1 - q * .5))
        if q > 0:
            f = view(FLOOD, x=100); rain(f, t, 0, W); c.alpha_composite(f.crop((0, 0, W - wx, H)), (wx, 0)); ImageDraw.Draw(c).line([(wx, 230), (wx, H)], fill=INK + (255,), width=12)
        pin(c, 'TOO LITTLE RAIN', 'red', 44 if q > 0 else 72, 270 if q > .5 else W / 2, 640, t, k2 + .3); pin(c, 'TOO MUCH', 'dark', 52, 810, 640, t, z + .35)
        src(c, 'ISMA, via Asia Daily (28 Nov 2026); PIB (26 Aug 2026)', t, k2); return
    if t < k4:
        c.alpha_composite(view(CANE, x=210)); dim(c, 90); u = t - k3; s = round(eio((u - .5) / 1.7), 1); pop_in(c, cane_cut(940, s), W / 2, 760, t, k3, rot=-4)
        paste(c, magnifier(420), 420 + 260 * eio(u / 2.2), 830 + 14 * math.sin(t * 3)); fstamp(c, 'RED ROT', W / 2, 490, t, k3 + .95, 170); pin(c, 'A DISEASE THAT EATS THE CANE FROM INSIDE', 'light', 34, W / 2, 1120, t, k3 + 1.3); src(c, 'PIB factsheet (26 Aug 2026), on the 2025-26 crop', t, k3); return
    u = t - k4; c.alpha_composite(view(CANE, x=210)); dim(c, 60, (250, 240, 220)); n = 30 - int(6 * eio((u - .5) / 1.2))
    p = eo(u / .3); box = plot(n); paste(c, box, W / 2, 690, alpha=p, scale=.8 + .2 * p); pin(c, 'CANE AREA: DOWN ABOUT 3%', 'red', 56, W / 2, 1085, t, k4 + 1.1); src(c, 'ISMA, via Asia Daily (28 Nov 2026): 57.35 to 55.53 lakh hectares', t, k4)


@functools.lru_cache(maxsize=64)
def plot(n):
    """A field from above: 32 plots; the last one is left bare (about 3%)."""
    p = Pen(940, 560); p.rect([3, 3, 937, 557], (206, 172, 120), lw=5, r=16)
    for i in range(32):
        x, y = 28 + (i % 8) * 111, 28 + (i // 8) * 127; bare = i == 31 and n < 30
        p.rect([x, y, x + 104, y + 118], (222, 196, 150) if bare else (112, 160, 78), ol=RED if bare else INK, lw=8 if bare else 3, r=6)
        if not bare:
            for k in range(4): p.line([(x + 16 + k * 24, y + 12), (x + 16 + k * 24, y + 106)], (78, 124, 56), 8)
    return p.img()


def s_petrol(c, t, cu):
    k2, k3, k4, k5, k6, k7 = (cu[f'e{i}'] for i in range(2, 8)); PX, G = W / 2, GROUND + 10
    if t < k2:
        c.alpha_composite(view(KITN, x=210 + 20 * t)); dim(c, 130); stand(c, sugar_jar(0.3, 520), W / 2, CTR + 14); q = eio((t - 1.8) / 1.9)
        pin(c, '2. ANOTHER PLACE IT GOES', 'gold', 62, W / 2, 440, t, .35); pin(c, "YOU'VE STOOD RIGHT NEXT TO IT", 'light', 46, W / 2, 560, t, 1.9)
        for i in range(8):
            f = ((t * .7 + i / 8) % 1); paste(c, spoon(110, True, True), W / 2 + 60 + 560 * f, 980 - 180 * math.sin(math.pi * f), alpha=1 - f * .4)
        return
    if t < k4:
        c.alpha_composite(view(PET if t < k3 else PETB, x=210, zoom=1 + .02 * (t - k2))); on_ground(c, fuel_pump(640, 'PETROL' if t < k3 else 'E20'), 330, dy=10, scale=hit_scale(t, k2 + .1))
        on_ground(c, car((90, 130, 190), 620), 800 + 500 * (1 - eo((t - k2) / .8)), dy=110)
        if t >= k3:
            u = t - k3
            for i in range(6): f = (t * .9 + i / 6) % 1; paste(c, drop(54), 330 + (i % 2 * 2 - 1) * 26, 480 + 300 * f, alpha=1 - f)
            pin(c, 'ETHANOL', 'gold', 60, 330, 440, t, k3 + .7); pin(c, 'LESS OIL TO IMPORT', 'light', 46, 770, 720, t, k3 + 2.0); pop_in(c, barrel(), 770, 900, t, k3 + 2.1, extra=1 - .35 * eio((u - 2.3) / .9)); src(c, ETH, t, k3)
        return
    if t < k5:
        c.alpha_composite(view(PETB, x=210)); u = t - k4; on_ground(c, sugarcane(640, 5), 220, dy=10); on_ground(c, fuel_pump(600, 'E20'), 850, dy=10)
        for i in range(7): f = (t * .55 + i / 7) % 1; paste(c, drop(60), 330 + 420 * f, 960 - 170 * math.sin(math.pi * f))
        pin(c, 'SUGARCANE', 'light', 46, 230, 655, t, k4 + .3); pin(c, 'ABOUT A QUARTER OF LAST SEASON\'S ETHANOL', 'gold', 36, W / 2, 470, t, k4 + .9); src(c, 'ChiniMandi (14 Dec 2026): 27% from sugar-based sources in 2025-26', t, k4); return
    if t < k6:
        c.alpha_composite(view(PETB, x=210)); dim(c, 110); u = t - k5; z = k5 + 1.75; q = eio((t - z) / .6); on_ground(c, fuel_pump(480, 'E20'), 860, dy=10)
        for i in range(10):
            a = prog(t, k5 + .1 + i * .13, .25); x, y = 190 + (i % 5) * 175, 560 + (i // 5) * 170
            if a <= 0: continue
            if i == 9: x, y = x + (800 - x) * q, y + (1010 - y) * q - 120 * math.sin(math.pi * q)
            paste(c, spoon(165, True, i == 9 and t >= z - .3), x, y, scale=(.6 + .4 * back(a)) * (1.25 if i == 9 and t >= z - .3 else 1), alpha=eo(a * 2))
        pin(c, '1 SPOON IN 10', 'gold', 76, 385, 1080, t, z + .1); src(c, 'ISMA via Free Press Journal (26 Nov 2026): 10%; PIB: about 9%', t, k5); return
    c.alpha_composite(view(PETB, x=210)); on_ground(c, fuel_pump(600, 'E20'), 250, dy=10)
    if t < k7:
        on_ground(c, person('office', BLUE, 1, 520), 800, dy=40 + walk_y(t, 1.2)); pop_in(c, speech("Not just / about ethanol", 820, 78, 'right'), 590, 640, t, k6 + .5); pin(c, 'THE GOVERNMENT SAYS', 'dark', 48, W / 2, 440, t, k6); src(c, 'Government statement, paraphrased by Oneindia (22 Aug 2026)', t, k6); return
    on_ground(c, sugarcane(600, 5), 850, dy=10); pop_in(c, calendar_page('OCTOBER 2026', '16', 340), W / 2, 530, t, k7 + .2, rot=swing(t, 2)); z = k7 + 2.5
    for i in range(6):
        f = (t * .55 + i / 6) % 1
        if t < z - .3: paste(c, drop(56), 740 - 350 * f, 980 - 130 * math.sin(math.pi * f))
    fstamp(c, 'NO MORE ORDERS', W / 2, 890, t, z, 130); src(c, 'Oil companies\' tender of 16 Oct 2026, via The Federal (17 Oct 2026)', t, k7)


@functools.lru_cache(maxsize=4)
def drop(h=60, col=(255, 200, 70)): w = int(h * .72); p = Pen(w, h); p.poly([(w / 2, 3), (w * .86, h * .5), (w * .9, h * .68), (w * .72, h * .92), (w / 2, h - 3), (w * .28, h * .92), (w * .1, h * .68), (w * .14, h * .5)], col, lw=4); return p.img()
@functools.lru_cache(maxsize=2)
def barrel(w=210):
    h = int(w * 1.3); p = Pen(w, h); p.rect([8, 12, w - 8, h - 8], (64, 68, 82), lw=5, r=18)
    for y in (.3, .68): p.line([(8, h * y), (w - 8, h * y)], (38, 40, 52), 9)
    p.text('OIL', w / 2, h * .49, 46, GOLD); return p.img()


def s_gap(c, t, cu):
    k2, k3, k4, k5 = (cu[f'f{i}'] for i in range(2, 6)); S1 = 'PTI via ThePrint (17 Dec 2026)'
    if t < k2:
        c.alpha_composite(view(KIT, x=210)); stand(c, sugar_jar(.22, 520), 800, CTR + 14); stand(c, fuel_pump(560, 'E20'), 290, CTR + 20); z = k2 - 1.55
        pin(c, 'SUGAR TO PETROL, 2026-27', 'light', 48, W / 2, 420, t, .2); pop_in(c, card('ZERO', 'LAKH TONNES', 460, 270, GRN, sz=170), W / 2, 610, t, .7, extra=hit_scale(t, 1.1)); fstamp(c, 'STILL SHORT', 720, 1010, t, z, 130); src(c, 'The Federal (17 Oct 2026); ChiniMandi (14 Dec 2026)', t, 0.3); return
    if t < k3:
        c.alpha_composite(view(GOD, x=210)); n = int(12 * clamp((t - k2 - .2) / 1.0)); m = int(7 * clamp((t - k2 - 1.7) / 1.0)); pop_in(c, month_strip(n, m, -1), W / 2, 560, t, k2, .3)
        pin(c, 'MILLS CRUSHING CANE', 'gold', 46, W / 2, 860, t, k2 + 1.9); on_ground(c, factory(360, (186, 108, 78)), W / 2, dy=30); smoke(c, W / 2 + 70, 990, t, 5, 50); src(c, 'Business Today (26 Oct 2026): 107 mills had started', t, k2); return
    if t < k4:
        c.alpha_composite(view(GOD, x=210)); pop_in(c, month_strip(12, 7, 11 if t >= k3 + .7 else -1), W / 2, 560, t, k3 - .4, .3); u = t - k3
        heap(c, W / 2, 1385, 5, t, k3 + .2, 200, .08, rowmax=3); z = k3 + 2.2
        for i in range(6): x = 110 + i * 172; pop_in(c, diya(130), x, 915 + (i % 2) * 24, t, z + i * .08, extra=1 + .05 * math.sin(t * 9 + i))
        pin(c, "LAST SEASON'S LEFTOVER", 'light', 42, W / 2, 800, t, k3 + 1.0); return
    c.alpha_composite(view(GOD, x=210)); u = t - k4
    if t < k5:
        heap(c, W / 2, 1385, 9, t, k4 - 1, 215, .04, rowmax=4)
        pop_in(c, card('15 LAKH', 'TONNES LEFT BY SEPTEMBER 2027', 800, 330, RED, sz=190), W / 2, 500, t, k4 + .5, extra=hit_scale(t, k4 + 1.4)); src(c, S1 + ': 35 + 270 - 290, before imports', t, k4); return
    q = clamp((t - k5 - .3) / 1.6); n = int(19 * q); paste(c, calendar_page("INDIA'S SUGAR", f'{n} DAYS', 640, crossed=n), W / 2, 640, scale=1 + .04 * (hit_scale(t, k5 + 1.9) - 1) * 4, rot=swing(t, 1))
    if t >= k5 + 1.9: pop_in(c, banner(('19 DAYS',), 170, gold_words=('19',)), W / 2, 1180, t, k5 + 1.9, extra=hit_scale(t, k5 + 1.9))
    src(c, 'Our maths: 15 lakh tonnes of 290 lakh a year', t, k5)


def s_shop(c, t, cu):
    k2, k3 = cu['g2'], cu['g3']
    if t < k3:
        c.alpha_composite(view(STR, x=10 + 14 * t)); on_ground(c, person('man', ORANGE, 0, 400), 250, dy=40 + walk_y(t, 1.1)); on_ground(c, person('woman', (196, 62, 92), 1, 400), 850, dy=40 + walk_y(t + .4, 1.2)); on_ground(c, sugar_sack('SUGAR', 250, '1 kg'), W / 2, dy=40)
        if t < k2: pin(c, 'AT THE SHOP', 'gold', 70, W / 2, 440, t, .1); return
        z = k2 + 3.1; pop_in(c, card('₹46.50', 'A KILO, DEC 2025', 440, 300, INK, sz=150), 290, 560, t, k2 + .3); arrow(c, 512, 560, 572, 560, prog(t, z - .3, .3), RED, 14); pop_in(c, card('₹60.91', 'A KILO, 17 DEC 2026', 440, 300, RED, sz=150), 790, 560, t, z, extra=hit_scale(t, z))
        src(c, 'Consumer Affairs data, via ChiniMandi (17 Dec 2026). All-India average', t, k2); return
    c.alpha_composite(view(PORT, x=200 + 10 * (t - k3))); u = t - k3
    for i in range(7): q = 1 - ((t * .4 + i / 7) % 1.0); x = -80 + 800 * q; y = 1330 - (300 * max(0, q - .55) / .45 if q > .55 else 0); paste(c, sugar_sack('SUGAR', 180), x, y - 90 + walk_y(t + i * .2, 2, 8), scale=1 - .25 * q)
    pop_in(c, speech('"We are hoping that the / prices will moderate"', 860, 58), W / 2, 600, t, k3 + .2); pin(c, "THE FOOD SECRETARY", 'dark', 46, W / 2, 430, t, k3); src(c, 'PTI via ThePrint (17 Dec 2026)', t, k3)


def s_end(c, t, cu):
    kick = cu['i2']
    if t < kick:
        c.alpha_composite(view(KIT, x=210, zoom=1 + .012 * t)); jy = CTR + 14; stand(c, sugar_jar(.22, 560), 350, jy); stand(c, chai_glass(300), 800, jy); steam(c, 800, jy - 300, t); pop_in(c, text_img('?', 'anton', 230, RED), 350, 1170, t, 0.1)
        paste(c, banner(('WHERE DID', 'OUR SUGAR GO?'), 160, gold_words=('SUGAR',), w=980), W / 2, 480, scale=hit_scale(t, 0, .3)); return
    c.alpha_composite(view(PETB, x=210)); dim(c, 150); z = kick + DURS['i2'] - .5; q = prog(t, kick + .95, .3)
    if t < z: on_ground(c, fuel_pump(560, 'E20'), W / 2, dy=-60)
    else: stand(c, fuel_pump(290, 'E20'), W / 2, 1280)
    f = 1 - eo((t - z) / .25)
    if t < z:
        paste(c, text_img('PETROL DRANK', 'anton', 175, GOLD), W / 2, 400, scale=1.5 - .5 * eo(q), alpha=eo(q * 2)) if q > 0 else None
        for i in range(6): g = ((t - kick) * 1.1 + i / 6) % 1; paste(c, spoon(140), 60 + 380 * g, 760 + 240 * g * g, alpha=1 - g * .3); paste(c, spoon(140), 1020 - 380 * g, 760 + 240 * g * g, alpha=1 - g * .3)
        return
    paste(c, text_img('PETROL DRANK', 'anton', 160, GOLD), W / 2, 365); paste(c, text_img('MORE SUGAR', 'anton', 190, WHITE), W / 2, 550, scale=1 + .5 * f)
    paste(c, card('32 LAKH', 'TONNES TO PETROL, 2025-26', 470, 290, (170, 110, 10), sz=150), 285, 815, scale=1 + .15 * f); paste(c, card('20-30 LAKH', 'TONNES TO IMPORT, 2026-27', 470, 290, RED, sz=150), 795, 815, scale=1 + .15 * f)
    if t < z + .3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, .3))))))
    question_box(c, 'How many spoons go in your chai?', t, z + .2)


FN = {'hook': s_hook, 'news': s_news, 'rewind': s_rewind, 'fields': s_fields, 'petrol': s_petrol, 'gap': s_gap, 'shop': s_shop, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu); old = name == 'rewind' and t < cu['c4']
    c = scene_frame(c, gt, T.total, year=None, sepia_amt=0.4 if old else 0)
    k = T.line_at(gt)
    if k and k not in ('i1', 'i2'): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit')); a('a2', (0.1, 'whoosh'), (1.55, 'stamp')); a('b1', (0.1, 'tick'), (0.5, 'tick')); a('b2', (0.0, 'hit')); a('b3', (0.0, 'tick'), (0.3, 'rise')); a('b4', (0.1, 'whoosh'), (1.15, 'hit')); a('b5', (0.0, 'whoosh'), (1.0, 'hit'))
    a('b6', (0.3, 'tick'), (1.7, 'hit'), (2.9, 'hit')); a('c1', (0.0, 'tick')); a('c2', (1.6, 'hit')); a('c3', (0.0, 'hit'), (1.75, 'hit')); a('c4', (0.0, 'tick'), (1.0, 'stamp')); a('c5', (0.0, 'tick'), (0.75, 'stamp')); a('c6', (0.0, 'whoosh'), (0.7, 'tick'), (2.35, 'hit'))
    a('d1', (0.75, 'hit')); a('d2', (0.3, 'tick'), (1.45, 'whoosh'), (1.8, 'tick')); a('d3', (0.0, 'tick'), (0.95, 'stamp')); a('d4', (0.0, 'tick'), (1.1, 'hit'))
    a('e1', (0.35, 'tick'), (1.9, 'rise')); a('e2', (0.1, 'boom')); a('e3', (0.7, 'tick'), (2.0, 'tick')); a('e4', (0.0, 'whoosh'), (0.9, 'tick')); a('e5', *[(0.1 + .13 * i, 'tick') for i in range(10)], (1.75, 'whoosh'), (2.2, 'hit')); a('e6', (0.0, 'tick'), (0.5, 'tick')); a('e7', (0.2, 'tick'), (2.5, 'stamp'))
    a('f1', (0.7, 'hit'), (DURS['f1'] + .3 - 1.55, 'stamp')); a('f2', *[(0.2 + .25 * i, 'tick') for i in range(4)], (1.9, 'hit')); a('f3', (0.7, 'hit'), *[(2.2 + .08 * i, 'tick') for i in range(6)]); a('f4', (0.0, 'tick'), (0.5, 'hit')); a('f5', *[(0.3 + .16 * i, 'tick') for i in range(10)], (1.9, 'hit'))
    a('g1', (0.1, 'tick')); a('g2', (0.3, 'tick'), (3.1, 'hit')); a('g3', (0.0, 'whoosh'), (0.2, 'tick')); a('i1', (0.0, 'hit')); a('i2', (0.95, 'hit'), (DURS['i2'] - 0.5, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=61, drop=S_['i2'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':  # middle and end of every voice line, one sheet per scene
        for n, ks in SCENES:
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            sheet('cue_' + n, [x for k in ks for x in (T.start[k] + DURS[k] * 0.45, T.start[k] + DURS[k] - 0.05)])
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
