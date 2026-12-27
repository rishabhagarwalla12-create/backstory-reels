"""December reel (27 Dec 2026, 7 PM): December means 'tenth month' but it's the twelfth. Rome's first calendar (ten months,
from March, winter left out), January and February added after December, the consuls' 1 January start in 153 BC (a revolt
in Spain), Caesar's 445-day year (46 BC), Britain's 25 March new year until the 1750 Act (1751: 282 days; 2 Sep then
14 Sep 1752), and India's national Saka calendar (from 22 March 1957), whose tenth month, Pausha, began on 22 December.
python3 build.py info | still <t>... | audio | scene [names] | sheet"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _rng

D = '/home/claude/december'
LINES = json.load(open('/home/claude/tts/december.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('rome', ['r1', 'r2', 'r3', 'r4', 'r5', 'r6', 'r7', 'r8']),
          ('war', ['w1', 'w2', 'w3', 'w4', 'w5']), ('caesar', ['c1', 'c2', 'c3']),
          ('britain', ['b1', 'b2', 'b3', 'b3b', 'b4', 'b4b', 'b5']),
          ('india', ['i1', 'i2', 'i2b', 'i3', 'i4', 'i5', 'i6']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'w2': 'A war. In 154 BC, Spain rose up against Rome.', 'c2': 'To fix the calendar, he stretched one year to 445 days.',
            'b3b': 'So 1751 lasted just 282 days.', 'b4': 'Then came September 1752.', 'i2': 'In 1957, India adopted a national calendar.',
            'b2': 'For centuries, Britain started its year on 25 March.', 'w3': "Rome's two consuls, its top officials, took charge on 15 March.",
            'i6': 'It began on 22 December.'})

NAV = (20, 22, 32)
STONE = (226, 214, 190)


# ------------------------------------------------------------------ new props (added to scene.py too)
@functools.lru_cache(maxsize=4)
def rome_world(width=1500, seed=31, label='SENATVS'):
    """An ancient city square: sky, clouds, low hills, a big columned temple front with any label, and a stone-paved
    square (people stand at GROUND). No modern towers, wires or cars."""
    c = sky(width, H, (178, 200, 220), (240, 230, 206)).copy(); r = _rng(seed)
    for i in range(3): c.alpha_composite(cloud(int(r.integers(220, 300)), i + seed), (int(i * width / 3 + r.integers(0, 120)), int(r.integers(300, 460))))
    p = Pen(width, H)
    p.poly([(0, 1080), (width * 0.2, 960), (width * 0.45, 1050), (width * 0.7, 940), (width, 1040), (width, GROUND), (0, GROUND)], (170, 178, 140), lw=3)
    for k in range(9):
        x = 60 + k * 180 + int(r.integers(-30, 30)); p.rect([x - 6, 960, x + 6, 1060], (110, 90, 60), lw=0)
        p.ell([x - 26, 900, x + 26, 990], (96, 120, 80), lw=2)
    c.alpha_composite(p.img())
    b = bank(label, 900, (236, 228, 208)); c.alpha_composite(b, (int(width / 2 - 450), GROUND - b.height + 6))
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (210, 196, 170), (90, 78, 60), 3)
    for k in range(-200, width + 200, 140): q.line([(k, GROUND), (k - 220, H)], (186, 170, 146), 3)
    for y in (GROUND + 120, GROUND + 300, GROUND + 480): q.line([(0, y), (width, y)], (186, 170, 146), 3)
    c.alpha_composite(q.img())
    return c


def month_tile(name, num, style='plain', w=150):
    """One month as a tile: a big number with a short name under it. style plain | gold | red | ghost (dashed, empty)."""
    h = int(w * 1.05); p = Pen(w, h)
    if style == 'ghost':
        for k in range(0, int(2 * (w + h)), 26):
            pass
        p.rect([4, 4, w - 4, h - 4], (255, 255, 255, 60), ol=(255, 255, 255), lw=3, r=16)
    else:
        bg = {'plain': (252, 250, 246), 'gold': GOLD, 'red': (214, 64, 52), 'grey': (210, 206, 200)}[style]
        p.rect([4, 4, w - 4, h - 4], bg, ol=INK, lw=4, r=16)
    fg = (255, 255, 255) if style in ('red', 'ghost') else ((30, 24, 14) if style == 'gold' else INK)
    if num: p.text(str(num), w / 2, h * 0.4, int(w * 0.42), fg)
    if name: p.text(name, w / 2, h * 0.8, int(w * 0.15 if len(name) < 8 else w * 0.12), fg)
    return p.img()


def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def dim(c, a=150, col=NAV): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))


ROMAN = [('MARCH', 1), ('APRIL', 2), ('MAY', 3), ('JUNE', 4), ('', 5), ('', 6), ('SEPT', 7), ('OCT', 8), ('NOV', 9), ('DEC', 10)]
SAKA = ['CHAITRA', 'VAISHAKHA', 'JYESHTHA', 'ASHADHA', 'SHRAVANA', 'BHADRA', 'ASHVIN', 'KARTIKA', 'AGRAHAYANA', 'PAUSHA', 'MAGHA', 'PHALGUNA']
TW = 168


def tile_xy(i, cols=5, y0=560, x0=None, tw=TW):
    x0 = x0 if x0 is not None else W / 2 - (cols - 1) * (tw + 14) / 2
    return x0 + (i % cols) * (tw + 14), y0 + (i // cols) * (tw * 1.05 + 16)


def rome(c, t, x=200, zoom=1.0, label='SENATVS'):
    c.alpha_composite(view(rome_world(1500, 31, label), x=x, zoom=zoom))
    c.paste(sepia(c, 0.7))


@functools.lru_cache(maxsize=2)
def old_street(labels=('PRINTER', 'TAILOR', 'BAKER', 'INN', 'CHANDLER'), width=1500, seed=3):
    """A street of old shopfronts with hills behind and a paved street: no poles, wires, cars or road markings."""
    c = sky(width, H, (186, 200, 210), (238, 230, 212)).copy(); r = _rng(seed)
    for i in range(4):
        cw = int(r.integers(200, 300)); c.alpha_composite(cloud(cw, i + seed), (int(i * width / 4 + r.integers(0, 120)), int(r.integers(280, 460))))
    c.alpha_composite(hills(width, 520, seed + 2), (0, GROUND - SHOP_H - 470))
    x = -30; i = 0
    while x < width:
        c.alpha_composite(shop(labels[i % len(labels)], 300, SHOP_H, wall=i + seed, sign=i * 2 + seed, seed=i + seed), (x, GROUND - SHOP_H))
        x += 296; i += 1
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (200, 190, 172), (90, 78, 60), 3)
    for k in range(-200, width + 200, 120): q.line([(k, GROUND), (k - 200, H)], (178, 166, 148), 3)
    for y in (GROUND + 100, GROUND + 240, GROUND + 420): q.line([(0, y), (width, y)], (178, 166, 148), 3)
    c.alpha_composite(q.img())
    return c


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    z = 1.0 + 0.05 * t / 6
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    c.alpha_composite(view(terrace_world(1500, 5), x=220, zoom=z))
    twinkle(c, t, seed=4, y1=900)
    pg = calendar_page('DECEMBER', '12', 400, crossed=26)
    paste(c, pg, 540 + sh, 900, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.02 * math.sin(t * 4)), rot=-3)
    paste(c, banner(('DECEMBER MEANS', '"TENTH MONTH"'), 118, gold_words=('"TENTH', 'MONTH"', 'TENTH')), W / 2 + sh, 480)
    if t >= cu['a1'] + 1.2:
        fstamp(c, "IT'S MONTH 12", 540, 1180, t, cu['a1'] + 1.25, 80, RED, rot=-5)
    if t >= cu['a2']:
        q2 = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(10, 12, 24, int(110 * eo(q2)))))
        pop_in(c, flag('india', 170), 230, 1260, t, cu['a2'] + 0.2)
        pin(c, 'ONE INDIAN CALENDAR STILL SAYS 10', 'gold', 44, W / 2, 1310, t, cu['a2'] + 0.5)


def s_rome(c, t, cu):
    rome(c, t, x=120 + 200 * eio(t / 26), zoom=1.03)
    if t < cu['r6']: dim(c, 70, (40, 30, 20))
    else: dim(c, 120, (30, 30, 50)); snow(c, t, n=60, seed=5, speed=110)
    pin(c, 'ANCIENT ROME', 'dark', 52, 660, 330, t, cu['r1'] + 0.05)
    if t >= cu['r2']:
        n = min(10, int((t - cu['r2'] - 0.3) / 0.16) + 1) if t >= cu['r2'] + 0.3 else 0
        hot = None
        if t >= cu['r4']:
            hot = 6 if t < cu['r4'] + 1.4 else (7 if t < cu['r4'] + 2.4 else 8)
        if t >= cu['r5']: hot = 9
        for i in range(n):
            nm, num = ROMAN[i]
            st = 'plain'
            if t >= cu['r3'] and i == 0 and t < cu['r4']: st = 'gold'
            if hot is not None and (i == hot or (t >= cu['r4'] and 6 <= i < hot)): st = 'gold'
            if t >= cu['r5'] and i == 9: st = 'red'
            x, y = tile_xy(i)
            sc = hit_scale(t, cu['r5'] + 0.6) if (i == 9 and t >= cu['r5']) else 1.0
            pop_in(c, month_tile(nm, num, st, TW), x, y, t, cu['r2'] + 0.3 + i * 0.16, dur=0.3, extra=sc)
        if t < cu['r3']: pin(c, '10 MONTHS, AS LEGEND TELLS IT', 'light', 44, W / 2, 1030, t, cu['r2'] + 1.0)
    if cu['r3'] <= t < cu['r4']:
        pin(c, 'THE YEAR BEGINS IN MARCH', 'gold', 48, W / 2, 1030, t, cu['r3'] + 0.2)
        for k in range(3):
            xx = -120 + ((t - cu['r3']) * 260 + k * 150) % 1400
            on_ground(c, person('man', shirt=(170, 50, 40), h=230, skin=1), xx, dy=0)
    if cu['r5'] <= t < cu['r6']:
        pin(c, 'DECEM = TEN', 'red', 60, W / 2, 1050, t, cu['r5'] + 0.6)
    if t >= cu['r6']:
        gx, gy = W / 2, 1110
        if t < cu['r7']:
            paste(c, card_text(('WINTER: NO MONTH',), 620, 64, 'days not counted in any month'), gx, gy + 20, alpha=eo(prog(t, cu['r6'] + 0.1, 0.4)))
        else:
            for j, (nm, num) in enumerate((('JAN', 11), ('FEB', 12))):
                x = W / 2 - 100 + j * 200
                pop_in(c, month_tile(nm, num, 'gold', TW), x, gy, t, cu['r7'] + 0.5 + j * 0.3)
            if t >= cu['r8']: pin(c, 'ADDED AFTER DECEMBER', 'dark', 46, W / 2, gy + 150, t, cu['r8'] + 1.2)
    src_pill(c, "Sources: etymonline (December, from decem, 'ten'); Wikipedia, December (calendar of Romulus, c. 750 BC, by tradition)",
             alpha=eo(prog(t, cu['r2'], 0.3)), y=1395)


ORDER_OLD = [('MAR', 1), ('APR', 2), ('MAY', 3), ('JUN', 4), ('', 5), ('', 6), ('SEP', 7), ('OCT', 8), ('NOV', 9), ('DEC', 10), ('JAN', 11), ('FEB', 12)]


def s_war(c, t, cu):
    rome(c, t, x=320 - 160 * eio(t / 18), zoom=1.05)
    dim(c, 60, (40, 30, 20))
    if t < cu['w2']:
        # twelve tiles, JAN glowing at the back
        for i, (nm, num) in enumerate(ORDER_OLD):
            x, y = tile_xy(i, cols=6, tw=140, y0=600)
            st = 'gold' if nm == 'JAN' else 'plain'
            paste(c, month_tile(nm, num, st, 140), x, y, scale=hit_scale(t, cu['w1'] + 1.0) if nm == 'JAN' else 1.0)
        fstamp(c, 'TO THE FRONT?', W / 2, 1080, t, cu['w1'] + 1.4, 90, RED, rot=-4)
    elif t < cu['w3']:
        fire(c, 300, 1250, t, 220); fire(c, 820, 1270, t, 180)
        pin(c, '154 BC · REVOLT IN SPAIN', 'red', 54, W / 2, 420, t, cu['w2'] + 0.8)
        for k in range(4):
            xx = 1200 - ((t - cu['w2']) * 300 + k * 170) % 1500
            on_ground(c, person('man', shirt=(170, 50, 40), h=230, skin=1), xx, dy=0)
    elif t < cu['w5']:
        on_ground(c, person('elder', shirt=(240, 236, 226), h=300, skin=1), 330, dy=0)
        on_ground(c, person('elder', shirt=(240, 236, 226), h=300, skin=2), 750, dy=0)
        pin(c, "ROME'S TWO CONSULS", 'dark', 50, 640, 400, t, cu['w3'] + 0.1)
        if t < cu['w4']:
            pop_in(c, calendar_page('MARCH', '15', 360), W / 2, 760, t, cu['w3'] + 2.2)
            pin(c, 'TOOK CHARGE: 15 MARCH', 'light', 44, W / 2, 1060, t, cu['w3'] + 2.6)
        else:
            q = prog(t, cu['w4'] + 1.4, 0.35)
            if q <= 0: paste(c, calendar_page('MARCH', '15', 360), W / 2, 760)
            else: paste(c, calendar_page('JANUARY', '1', 360), W / 2, 760, scale=1.3 - 0.3 * eo(q), rot=-3 * (1 - q))
            if t >= cu['w4'] + 1.5: fstamp(c, '153 BC: START EARLY', W / 2, 1080, t, cu['w4'] + 1.5, 70, RED, rot=-5)
    else:
        q = eio(prog(t, cu['w5'] + 0.2, 1.4))
        new = [('JAN', 1), ('FEB', 2), ('MAR', 3), ('APR', 4), ('MAY', 5), ('JUN', 6), ('', 7), ('', 8), ('SEP', 9), ('OCT', 10), ('NOV', 11), ('DEC', 12)]
        for i, (nm, num) in enumerate(ORDER_OLD):
            j = (i + 2) % 12
            x0, y0 = tile_xy(i, cols=6, tw=140, y0=600); x1, y1 = tile_xy(j, cols=6, tw=140, y0=600)
            x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - math.sin(q * math.pi) * (80 if nm in ('JAN', 'FEB') else 0)
            if q > 0.98: nm2, num2 = new[j]; nm2 = nm or nm2
            else: nm2, num2 = nm, ''
            st = 'gold' if nm == 'JAN' else ('red' if nm == 'DEC' and q > 0.98 else 'plain')
            paste(c, month_tile(nm2 if nm else '', num2 if q > 0.98 else (num if q < 0.02 else ''), st, 140), x, y)
        pin(c, 'IT STUCK: THE YEAR STARTS IN JANUARY', 'gold', 44, W / 2, 1060, t, cu['w5'] + 1.6)
        if q > 0.98: pin(c, 'DECEMBER: NOW MONTH 12', 'red', 44, W / 2, 1160, t, cu['w5'] + 2.0)
    src_pill(c, 'Sources: Encyclopaedia Romana, U. of Chicago (consuls from 1 Jan in 153 BC, after the 154 BC revolt in Spain); Wikipedia, 153 BC',
             alpha=eo(prog(t, cu['w2'], 0.3)), y=1395)


def s_caesar(c, t, cu):
    rome(c, t, x=260, zoom=1.08 + 0.03 * t / 10)
    dim(c, 110, (40, 30, 20))
    on_ground(c, person('elder', shirt=(240, 236, 226), h=340, skin=1), 230, dy=0)
    paste(c, crown(120, (150, 170, 80)), 230, GROUND - 340 - 10)
    pin(c, 'JULIUS CAESAR', 'dark', 52, 640, 340, t, cu['c1'] + 0.05)
    if t >= cu['c2']:
        k = int((t - cu['c2']) * 9) % 12
        nm = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'][k]
        if t < cu['c2'] + 2.0: paste(c, calendar_page(nm, str(1 + (int((t - cu['c2']) * 23) % 28)), 300), 720, 760, rot=4)
        else: pop_in(c, card_text(('445 DAYS',), 600, 130, 'one year: 46 BC', col=RED), 650, 760, t, cu['c2'] + 2.0, extra=hit_scale(t, cu['c2'] + 2.4))
    if t >= cu['c3']:
        pin(c, 'THE LONGEST YEAR ON RECORD', 'gold', 46, W / 2, 1040, t, cu['c3'] + 0.1)
        fstamp(c, 'THE YEAR OF CONFUSION', W / 2, 1170, t, cu['c3'] + 1.4, 70, RED, rot=-4)
    src_pill(c, "Source: Wikipedia, 46 BC (445 days, 'annus confusionis'; Caesar's reform took effect in 45 BC)",
             alpha=eo(prog(t, cu['c2'], 0.3)), y=1395)


def s_britain(c, t, cu):
    c.alpha_composite(view(old_street(), x=100 + 200 * eio(t / 24), zoom=1.03))
    dim(c, 50, (40, 30, 20)); c.paste(sepia(c, 0.75))
    pin(c, 'BRITAIN', 'dark', 52, 640, 330, t, cu['b1'] + 0.05)
    if t < cu['b2']:
        fstamp(c, 'THE TWIST', W / 2, 760, t, cu['b1'] + 0.4, 110, RED, rot=-5)
    elif t < cu['b3']:
        pop_in(c, calendar_page('MARCH', '25', 380), W / 2, 760, t, cu['b2'] + 0.2)
        pin(c, "NEW YEAR'S DAY, FOR CENTURIES", 'gold', 46, W / 2, 1060, t, cu['b2'] + 1.0)
    elif t < cu['b4']:
        q = prog(t, cu['b3'] + 1.0, 0.35)
        if q <= 0: paste(c, calendar_page('MARCH', '25', 380), W / 2, 760)
        else: paste(c, calendar_page('JANUARY', '1', 380), W / 2, 760, scale=1.3 - 0.3 * eo(q))
        pin(c, 'A NEW LAW (1750)', 'light', 46, W / 2, 1060, t, cu['b3'] + 0.2)
        if t >= cu['b3b']:
            dim(c, 120)
            pop_in(c, card_text(('1751: 282 DAYS',), 700, 110, '25 March to 31 December', col=RED), W / 2, 800, t, cu['b3b'] + 0.9, extra=hit_scale(t, cu['b3b'] + 1.3))
    elif t < cu['b5']:
        if t < cu['b4b']:
            pop_in(c, calendar_page('SEPTEMBER', '1752', 400, crossed=2), W / 2, 760, t, cu['b4'] + 0.2)
        else:
            paste(c, calendar_page('WED', '2', 300), 300, 760, rot=-4)
            pop_in(c, calendar_page('THU', '14', 300), 780, 760, t, cu['b4b'] + 0.2, rot=4)
            fstamp(c, '11 DAYS GONE', W / 2, 1120, t, cu['b4b'] + 0.9, 90, RED, rot=-5)
    else:
        dim(c, 100)
        pop_in(c, card_text(('THE LAW COVERED', "THE CROWN'S LANDS", 'IN ASIA TOO'), 820, 80), W / 2, 760, t, cu['b5'] + 0.2)
    src_pill(c, 'Source: Calendar (New Style) Act 1750, via Wikipedia (year from 25 March; 1751: 282 days; 2 Sep, then 14 Sep 1752)',
             alpha=eo(prog(t, cu['b2'], 0.3)), y=1395)


def s_india(c, t, cu):
    c.alpha_composite(view(terrace_world(1500, 5), x=300 - 160 * eio(t / 26), zoom=1.04))
    twinkle(c, t, seed=9, y1=900)
    dim(c, 90)
    if t < cu['i2']:
        pop_in(c, flag('india', 300), W / 2, 700, t, cu['i1'] + 0.1)
        pin(c, "INDIA'S OWN CALENDAR", 'gold', 56, W / 2, 960, t, cu['i1'] + 0.8)
    elif t < cu['i3']:
        pop_in(c, calendar_page('CHAITRA', '1', 360), W / 2, 740, t, cu['i2'] + 0.2)
        pin(c, 'FROM 22 MARCH 1957', 'light', 50, W / 2, 1030, t, cu['i2'] + 0.8)
        if t >= cu['i2b']: pin(c, 'THE SAKA CALENDAR', 'gold', 62, W / 2, 1150, t, cu['i2b'] + 0.1)
    elif t < cu['i4']:
        paste(c, newspaper(560, 'THE GAZETTE OF INDIA', ('NATIONAL', 'CALENDAR'), 'SAKA ERA'), 330, 800, rot=-4,
              scale=0.6 + 0.4 * back(prog(t, cu['i3'] + 0.2, 0.4)), alpha=eo(prog(t, cu['i3'] + 0.2, 0.4) * 1.4))
        q = prog(t, cu['i3'] + 1.6, 0.4)
        if q > 0:
            paste(c, mic(90), 800, 760, scale=1.6 * (0.6 + 0.4 * back(q)), alpha=eo(q * 1.4))
            pin(c, 'ALL INDIA RADIO NEWS', 'gold', 40, 800, 1010, t, cu['i3'] + 1.8)
    else:
        n = 12
        hot = None
        if t >= cu['i5']: hot = min(9, int((t - cu['i5'] - 0.5) / 0.14)) if t >= cu['i5'] + 0.5 else -1
        for i in range(n):
            x, y = tile_xy(i, cols=4, tw=200, y0=470)
            st = 'plain'
            if i == 0 and t < cu['i5']: st = 'gold'
            if hot is not None and 0 <= hot and i <= hot: st = 'gold'
            if t >= cu['i6'] and i == 9: st = 'red'
            sc = hit_scale(t, cu['i6'] + 0.3) if (i == 9 and t >= cu['i6']) else 1.0
            pop_in(c, month_tile(SAKA[i], i + 1, st, 200), x, y, t, cu['i4'] + 0.1 + i * 0.05, dur=0.3, extra=sc)
        if t < cu['i5']: pin(c, 'MONTH 1 STARTS 22 MARCH', 'gold', 46, W / 2, 1180, t, cu['i4'] + 1.0)
        elif t < cu['i6']: pin(c, 'MONTH 10: PAUSHA', 'light', 50, W / 2, 1180, t, cu['i5'] + 1.6)
        else:
            pin(c, 'PAUSHA BEGAN 22 DECEMBER', 'red', 50, W / 2, 1180, t, cu['i6'] + 0.4)
    yr = '1957' if t < cu['i4'] else None
    src_pill(c, 'Sources: knowindia.india.gov.in (national calendar, from 22 March 1957); Wikipedia (Pausha: month 10, from 22 Dec)',
             alpha=eo(prog(t, cu['i2'], 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(terrace_world(1500, 5), x=140, zoom=1.06 + 0.02 * t / 4))
    twinkle(c, t, seed=11, y1=900)
    dim(c, 90, (8, 10, 24))
    k0 = cu['k1']; kick = k0 + 1.45; last = k0 + 2.6
    p1 = prog(t, k0, 0.3)
    paste(c, banner(("BY INDIA'S OWN CALENDAR,",), 84), W / 2, 375, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('TONIGHT IS THE', 'TENTH MONTH.'), 165, gold_words=('TENTH', 'MONTH.')), W / 2, 740, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, last + 0.3, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (960, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 959, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Know someone whose New Year is in April?', 36, (255, 255, 255)), (36, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 100))
        paste(c, box, W / 2, 1180, alpha=eo(qb))


FN = {'hook': s_hook, 'rome': s_rome, 'war': s_war, 'caesar': s_caesar, 'britain': s_britain, 'india': s_india, 'end': s_end}
YEARS = {'rome': 'c. 750 BC', 'war': '153 BC', 'caesar': '46 BC', 'britain': '1752'}
SEP = {}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    yr = YEARS.get(name)
    if name == 'india' and gt - s0 < cu['i4']: yr = '1957'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=SEP.get(name, 0.0))
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 1.25, 'stamp'), (S_['a2'] + 0.2, 'tick'), (S_['a2'] + 0.5, 'tick')]
    ev += [(S_['r1'] + 0.05, 'tick'), (S_['r2'] + 0.3, 'rise'), (S_['r2'] + 1.0, 'tick'), (S_['r3'] + 0.2, 'tick'), (S_['r4'] + 0.05, 'tick'),
           (S_['r4'] + 1.4, 'tick'), (S_['r4'] + 2.4, 'tick'), (S_['r5'] + 0.6, 'hit'), (S_['r6'] + 0.1, 'whoosh'), (S_['r7'] + 0.5, 'tick'),
           (S_['r7'] + 0.8, 'tick'), (S_['r8'] + 1.2, 'tick')]
    ev += [(S_['w1'] + 1.0, 'hit'), (S_['w1'] + 1.4, 'stamp'), (S_['w2'] + 0.8, 'hit'), (S_['w3'] + 0.1, 'tick'), (S_['w3'] + 2.2, 'tick'),
           (S_['w4'] + 1.4, 'whoosh'), (S_['w4'] + 1.5, 'stamp'), (S_['w5'] + 0.2, 'rise'), (S_['w5'] + 1.6, 'tick'), (S_['w5'] + 2.0, 'tick')]
    ev += [(S_['c1'] + 0.05, 'tick'), (S_['c2'] + 2.4, 'hit'), (S_['c3'] + 0.1, 'tick'), (S_['c3'] + 1.4, 'stamp')]
    ev += [(S_['b1'] + 0.4, 'stamp'), (S_['b2'] + 0.2, 'tick'), (S_['b2'] + 1.0, 'tick'), (S_['b3'] + 1.0, 'whoosh'), (S_['b3b'] + 1.3, 'hit'),
           (S_['b4'] + 0.2, 'tick'), (S_['b4b'] + 0.2, 'whoosh'), (S_['b4b'] + 0.9, 'stamp'), (S_['b5'] + 0.2, 'tick')]
    ev += [(S_['i1'] + 0.1, 'rise'), (S_['i2'] + 0.2, 'tick'), (S_['i2b'] + 0.1, 'hit'), (S_['i3'] + 0.2, 'tick'), (S_['i3'] + 1.6, 'tick'),
           (S_['i4'] + 0.1, 'rise'), (S_['i5'] + 1.6, 'tick'), (S_['i6'] + 0.3, 'hit')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 1.45, 'hit'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=67, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [draw(g).convert('RGB').resize((270, 480)) for g in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 270, rows * 480), (0, 0, 0))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sh.save(f'{D}/chk/sheet.jpg', quality=85)
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio':
        audio()
