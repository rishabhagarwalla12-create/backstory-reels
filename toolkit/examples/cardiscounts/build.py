"""December car discounts reel (15 Dec 2026, 7 PM): your next car could cost up to Rs 6 lakh less this month, in a record
sales month. Why: dealers hold about twice the advised stock, and at midnight on 31 December every unsold car becomes last
year's car on paper. Told through one SUV. Illustrated style, 90-150 s.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/cars'
LINES = json.load(open('/home/claude/tts/cars.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('suv', ['b1', 'b2', 'b3', 'b4']), ('stock', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('catch', ['d1', 'd2', 'd3', 'd4']), ('ev', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']),
          ('night', ['f1', 'f2', 'f3', 'f4']), ('resale', ['g1', 'g2', 'g3', 'g5', 'g4']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Your next car could cost up to ₹6 lakh less this month.', 'b2': 'Sticker price, about ₹47 lakh. Up to ₹6 lakh off.',
            'b3': 'Last December, the cut was ₹3 lakh.', 'b4': "And it's not alone. A Hyundai Creta? Up to ₹1 lakh off.",
            'c2': 'The opposite. Over 4.7 lakh were sold in November.', 'c4': "Dealers are advised to hold 3 weeks of stock. They're holding 6.",
            'd2': 'One Creta offer says ₹1.2 lakh.', 'd3': 'Only ₹45,000 of it is cash.', 'd4': '₹50,000 comes only if you scrap an old car.',
            'e2': 'The Tata Curvv. Petrol or diesel, up to ₹1.25 lakh off.', 'e3': 'Electric? Up to ₹3.35 lakh.', 'e6': 'And one electric car counts as 3.',
            'f2': 'Midnight. 31 December.', 'f3': 'This car is still unsold. Same paint. 0 km.', 'f4': 'But its papers will say 2026. Forever.',
            'g2': 'One estimate says the older year resells for 2–10% less.'})
OK_C = (46, 160, 90); BLUE_C = (58, 98, 158); RED_C = (196, 62, 52); TEAL = (46, 140, 120); WHT = (236, 236, 240)
DAY, NIGHT, YARD = showroom_world(), showroom_world(night=True, sign=''), yard_world()
ROADW = street_world(('CAR LOANS', 'TYRES', 'CAR WASH', 'INSURANCE', 'CAFE'), width=1500)
USED = street_world(('USED CARS', 'CAR BAZAAR', 'USED CARS', 'SPARES', 'CAR BAZAAR'), width=1500, seed=4)
BS = 'Business Standard (2 Dec 2026)'; BT = 'Business Today (8 Dec 2026)'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def slam(c, lines, size, gold, x, y, t, t0, dur=0.3):
    q = prog(t, t0, dur)
    if q > 0: paste(c, banner(lines, size, gold_words=gold), x, y, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1410)
def puff(c, x, y, t, n=4, col=(150, 146, 142), size=34):
    def fn(d, lay):
        for k in range(n):
            u = (t * 0.9 + k / n) % 1; r = size * (0.4 + u)
            d.ellipse([x - 170 * u - r, y - 70 * u - r, x - 170 * u + r, y - 70 * u + r], fill=col + (int(150 * (1 - u)),))
    overlay(c, fn)
def spot(c, x, y, r, a=170): c.alpha_composite(_spot(int(x), int(y), int(r), a))
@functools.lru_cache(maxsize=4)
def _spot(x, y, r, a):
    m = Image.new('L', (W // 4, H // 4), a); ImageDraw.Draw(m).ellipse([(x - r) / 4, (y - r * 0.8) / 4, (x + r) / 4, (y + r * 0.8) / 4], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BICUBIC); im = Image.new('RGBA', (W, H), (10, 12, 30, 255)); im.putalpha(m); return im
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-8, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def indian(n):
    s = str(int(n)); h, r = s[:-3], s[-3:]
    while len(h) > 2: r = h[-2:] + ',' + r; h = h[:-2]
    return (h + ',' + r) if h else r
@functools.lru_cache(maxsize=256)
def two_bars(p, a, b):
    """Two labelled columns: a, b = (value, label on top, label below, colour)."""
    w, h = 820, 560; pn = Pen(w, h); pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=20); top = max(a[0], b[0])
    for i, (v, s, lab, col) in enumerate((a, b)):
        q = eo(clamp(p * 2 - i)); x = 220 + 380 * i
        if q <= 0: continue
        bh = 330 * v / top * q; pn.rect([x - 110, 470 - bh, x + 110, 470], col, lw=4, r=6); pn.text(s, x, 470 - bh - 36, 46, INK); pn.text(lab, x, 512, 34, INK)
    pn.line([(50, 470), (w - 50, 470)], INK, 4); return pn.img()


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(DAY, x=120 + 30 * t, zoom=1.0 + 0.05 * t / 7))
    sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4)); rec = t >= cu['a2']
    on_ground(c, suv(BLUE_C, 820), W / 2 + sh, dy=10, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.006 * t))
    paste(c, price_tag('UP TO ₹6 LAKH OFF', 470, GOLD, (30, 24, 14)), 800, 895, rot=swing(t, 6, 4))
    if not rec:
        paste(c, banner(('YOUR NEXT CAR:', '₹6 LAKH OFF?'), 150, gold_words=('₹6', 'LAKH', 'OFF')), W / 2 + sh, 600)
    else:
        slam(c, ('RECORD', 'NOVEMBER'), 150, ('RECORD',), W / 2, 600, t, cu['a2'])
        pin(c, 'So why cut prices?', 'light', 56, W / 2, 1330, t, cu['a2'] + 2.3); pin(c, 'for car sales', 'light', 44, 320, 850, t, cu['a2'] + 0.5)
    if t < cu['a2'] + 2.3: src_pill(c, 'Up to ₹6 lakh: VW Tiguan, older-spec stock (Business Standard, 2 Dec 2026)', alpha=1.0, y=1410)


def s_suv(c, t, cu):
    c.alpha_composite(view(DAY, x=60 + 160 * eio(t / 13)))
    if t < cu['b4']:
        x = 540 - 900 * (1 - eo(t / 0.7)); on_ground(c, suv(BLUE_C, 760), x, dy=10)
        if t < cu['b3']:
            pin(c, 'VOLKSWAGEN TIGUAN', 'dark', 54, W / 2, 500, t, 0.5)
            k = cu['b2'] + 2.0
            pop_in(c, price_tag('₹47 LAKH', 480, sub='ex-showroom, approx.', strike=t >= k), 300, 720, t, cu['b2'] + 0.4, rot=swing(t))
            if t >= k: pop_in(c, price_tag('−₹6 LAKH', 480, GOLD, (30, 24, 14), sub='up to, older-spec stock'), 790, 740, t, k, rot=swing(t + 1))
        else:
            q = prog(t, cu['b3'], 0.35); p = clamp((t - cu['b3'] - 0.1) / 1.4)
            paste(c, two_bars(round(p, 2), (3, '₹3 lakh', 'Dec 2025', (150, 160, 176)), (6, '₹6 lakh', 'Dec 2026', RED_C)), W / 2, 690, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        src(c, f'{BS}; {BT}. Offers vary by city and dealer', t, 0.4)
        return
    k = cu['b4']; on_ground(c, suv(BLUE_C, 760), 540 + 1300 * eo((t - k) / 0.8), dy=10)
    on_ground(c, suv(WHT, 760), 540 - 1200 * (1 - eo((t - k - 0.2) / 0.8)), dy=10)
    pin(c, 'HYUNDAI CRETA (PETROL)', 'dark', 50, W / 2, 500, t, k + 0.9)
    pop_in(c, price_tag('−₹1.05 LAKH', 560, GOLD, (30, 24, 14), sub='up to'), W / 2, 740, t, k + 1.9, rot=swing(t))
    src(c, f'{BT}. Offers vary by city and dealer', t, k + 0.4)


def s_stock(c, t, cu):
    if t < cu['c3']:
        c.alpha_composite(view(ROADW, x=40 + 200 * eio(t / 8)))
        go = t >= cu['c2']
        for k, (col, off) in enumerate(((RED_C, 0), (WHT, 520), (TEAL, 1040), (GOLD, 1560), (BLUE_C, 2080))):
            v = 520 if go else 60; x = ((t if not go else t) * v + off) % 2600 - 500
            on_ground(c, suv(col, 420), x, dy=25)
        if not go: pin(c, 'CARS NOT SELLING?', 'light', 66, W / 2, 520, t, 0.1)
        else:
            n = 473673 * eo(clamp((t - cu['c2'] - 0.4) / 1.8))
            slam(c, (indian(max(1, round(n / 10) * 10 if n < 473600 else 473673)),), 210, ('',), W / 2, 560, t, cu['c2'] + 0.3)
            pin(c, 'cars & SUVs sold, Nov 2026', 'light', 42, W / 2, 750, t, cu['c2'] + 0.8)
            pin(c, 'BEST NOVEMBER EVER', 'gold', 52, W / 2, 860, t, cu['c2'] + 2.3)
            src(c, 'FADA retail data for passenger vehicles (7 Dec 2026)', t, cu['c2'])
        return
    c.alpha_composite(view(YARD, x=20 + 300 * eio((t - cu['c3']) / 11), zoom=1.06 - 0.05 * eio((t - cu['c3']) / 2)))
    if t < cu['c4']: pin(c, 'BEHIND THE SHOWROOM', 'dark', 56, W / 2, 480, t, cu['c3'] + 0.3)
    elif t < cu['c5']:
        q = prog(t, cu['c4'], 0.35); p = clamp((t - cu['c4'] - 0.2) / 1.2) / 2 if t < cu['c4'] + 2.5 else 0.5 + 0.5 * clamp((t - cu['c4'] - 2.5) / 0.9)
        paste(c, two_bars(round(p, 2), (21, '21 days', 'advised', OK_C), (42, '41–43 days', 'in the yard', RED_C)), W / 2, 580, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        src(c, 'FADA, the car dealers\' body (7 Dec 2026), via Autopunditz', t, cu['c4'])
    else:
        on_ground(c, person('office', (60, 80, 130), 1, 430), 200, dy=20); pin(c, 'THE DEALER', 'dark', 36, 200, 880, t, cu['c5'])
        for k, (s, dt) in enumerate((('LOAN', 1.6), ('INSURANCE', 2.15), ('SPACE', 2.9))):
            pin(c, s, 'red', 60, 720, 480 + k * 130, t, cu['c5'] + dt)
        coin_flow(c, [(250, 1120), (430, 940), (720, 860)], t, 6, 0.6, 70)
        src(c, 'Lapaas Voice (3 Dec 2026)', t, cu['c5'])


@functools.lru_cache(maxsize=200)
def stack(p1, p2, p3):
    w, h = 900, 250; pn = Pen(w, h); x = 10; tot = 120.0; W_ = 880
    pn.rect([10, 40, 890, 190], (236, 230, 218), lw=4, r=12)
    for v, p, s, l, col in ((45, p1, '₹45,000', 'cash', OK_C), (50, p2, '₹50,000', 'scrap an old car', (222, 138, 58)), (25, p3, '₹25,000', 'upgrade', (120, 110, 170))):
        ww = W_ * v / tot
        if p > 0:
            pn.rect([x, 40, x + ww * p, 190], col, lw=4, r=12)
            if p > 0.95: pn.text(s, x + ww / 2, 102, 44 if v > 30 else 34); pn.text(l, x + ww / 2, 152, 28 if v > 30 else 26)
        x += ww
    return pn.img()


def s_catch(c, t, cu):
    c.alpha_composite(view(DAY, x=200 + 80 * eio(t / 11)))
    scrap = cu['d4'] + 0.8
    if t < cu['d4']:
        on_ground(c, suv(WHT, 720), W / 2, dy=10)
        if t < cu['d2']:
            pop_in(c, magnifier(340), 560 + 200 * math.sin(t * 1.8), 860, t, 0.05); pin(c, 'READ THE SMALL PRINT', 'dark', 52, W / 2, 520, t, 0.2)
        else:
            pin(c, 'HYUNDAI CRETA N LINE', 'dark', 46, W / 2, 480, t, cu['d2'])
            pop_in(c, price_tag('₹1.2 LAKH OFF', 560, GOLD, (30, 24, 14), sub='up to'), W / 2, 640, t, cu['d2'] + 0.9, rot=swing(t))
    else:
        dim(c, 60)
        q = eio((t - scrap) / 0.5); old = car((170, 150, 120), 560)
        im = old.resize((old.width, max(20, int(old.height * (1 - 0.72 * q)))), Image.BICUBIC)
        on_ground(c, im, W / 2, dy=20)
        pn_y = 900 + 336 * q
        overlay(c, lambda d, lay: (d.rectangle([W / 2 - 24, 690, W / 2 + 24, pn_y], fill=(110, 110, 118, 255), outline=INK + (255,), width=4),
                                   d.rounded_rectangle([W / 2 - 330, pn_y, W / 2 + 330, pn_y + 70], 10, fill=(222, 168, 60, 255), outline=INK + (255,), width=5)))
        pin(c, 'SCRAP YARD', 'dark', 44, 260, 780, t, cu['d4'] + 0.2)
    if t >= cu['d3']:
        a = cu['d3']; y = 880 if t < cu['d4'] else 560
        p1 = eo((t - a) / 0.6); p2 = eo((t - cu['d4']) / 0.6); p3 = eo((t - cu['d4'] - 1.9) / 0.5)
        paste(c, stack(round(p1, 2), round(p2, 2), round(p3, 2)), W / 2, y, alpha=eo((t - a) / 0.2))
        if t >= cu['d4']: pin(c, "₹1.2 LAKH, TAKEN APART", 'light', 46, W / 2, 440, t, cu['d4'])
    src(c, f'{BT}: Creta N Line offer split', t, cu['d2'])


def s_ev(c, t, cu):
    if t < cu['e4']:
        c.alpha_composite(view(DAY, x=300 + 60 * eio(t / 10)))
        if t < cu['e2']: pin(c, 'SAME CAR. TWO DISCOUNTS.', 'dark', 54, W / 2, 520, t, 0.1)
        else: pin(c, 'TATA CURVV', 'dark', 54, W / 2, 470, t, cu['e2'])
        on_ground(c, suv((222, 128, 58), 480), 270 - 600 * (1 - eo(t / 0.6)), dy=0); on_ground(c, suv(TEAL, 480, ev=True), 810 + 600 * (1 - eo((t - 0.15) / 0.6)), dy=0)
        pin(c, 'PETROL / DIESEL', 'light', 34, 270, 1040, t, cu['e2'] + 1.0); pin(c, 'ELECTRIC', 'light', 34, 810, 1040, t, cu['e2'] + 1.0)
        pop_in(c, price_tag('−₹1.25 LAKH', 420, sub='up to'), 270, 800, t, cu['e2'] + 2.2, rot=swing(t))
        if t >= cu['e3']: pop_in(c, price_tag('−₹3.35 LAKH', 480, GOLD, (30, 24, 14), sub='up to, select variants'), 800, 760, t, cu['e3'] + 0.5, rot=swing(t + 1), extra=hit_scale(t, cu['e3'] + 0.5, 0.4))
        src(c, f'{BS}; {BT}', t, cu['e2'])
        return
    c.alpha_composite(view(ROADW, x=60 + 260 * eio((t - cu['e4']) / 13)))
    if t < cu['e5']:
        pop_in(c, calendar_page('APR 2027', '1', 440, crossed=0), W / 2, 780, t, cu['e4'] + 0.1, rot=-3)
        pin(c, 'A NEW RULE: "CAFE 3"', 'gold', 50, W / 2, 450, t, cu['e4'] + 0.5)
        src(c, 'Autocar Professional (30 Sep 2026)', t, cu['e4']); return
    if t < cu['e6']:
        for k, (col, x0) in enumerate(((RED_C, -260), (BLUE_C, 260), (WHT, 780))):
            x = (x0 + (t - cu['e5']) * 130); puff(c, x - 190, 1350, t + k * .3); on_ground(c, suv(col, 400), x, dy=25)
        q = prog(t, cu['e5'], 0.35); p = clamp((t - cu['e5'] - 0.5) / 2.0)
        paste(c, two_bars(round(p, 2), (95, '~95 g', '2027–28', (150, 160, 176)), (79, '~79 g', '2031–32', OK_C)), W / 2, 640, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        pin(c, 'Average CO2 per km, all new cars', 'dark', 38, W / 2, 970, t, cu['e5'] + 0.4)
        src(c, 'Autocar Professional (30 Sep 2026). Limit for an average-weight fleet', t, cu['e5']); return
    if t < cu['e7']:
        k = cu['e6']; on_ground(c, suv(TEAL, 520, ev=True), W / 2, dy=20)
        pin(c, '1 ELECTRIC CAR =', 'light', 60, W / 2, 440, t, k)
        for i in range(3): pop_in(c, suv(TEAL, 300, ev=True), 210 + 330 * i, 700, t, k + 1.2 + i * 0.22)
        pin(c, 'COUNTS AS 3', 'gold', 70, W / 2, 880, t, k + 1.5)
        src(c, 'Nation Press; Autocar Professional (30 Sep 2026)', t, k); return
    k = cu['e7']; on_ground(c, person('office', (90, 70, 120), 1, 470), 230, dy=15)
    pop_in(c, speech('Bigger discounts / on electric cars, / after April.', 640, 54), 640, 640, t, k + 0.5)
    pin(c, 'ONE FORECAST, NOT A PROMISE', 'dark', 36, 660, 890, t, k + 1.6)
    on_ground(c, suv(TEAL, 480, ev=True), 760, dy=20)
    src(c, 'Puneet Gupta, Mobility Global, via Business Today (6 Nov 2026), paraphrased', t, k)


def s_night(c, t, cu):
    c.alpha_composite(view(NIGHT, x=200 + 60 * eio(t / 14)))
    mid = cu['f2'] + 0.55
    if t < cu['f3']:
        on_ground(c, suv(BLUE_C, 700), W / 2, dy=10); spot(c, W / 2, 1120, 560, 120)
        hour = 11.5 + 0.5 * eio(t / mid) if t < mid else 12.0
        paste(c, wall_clock(190, hour), 300, 700, scale=hit_scale(t, mid, 0.4))
        flip = cu['f2'] + 1.9
        if t < flip: paste(c, calendar_page('DEC 2026', '31', 350, crossed=30), 770, 710, scale=1.0)
        else: paste(c, calendar_page('JAN 2027', '1', 350, (46, 124, 84)), 770, 710, scale=hit_scale(t, flip, 0.4))
        pin(c, 'THE REAL DEADLINE', 'gold', 54, W / 2, 450, t, 0.3)
        return
    on_ground(c, suv(BLUE_C, 780), W / 2, dy=10); spot(c, W / 2, 1150, 600, 110)
    if t < cu['f4']:
        pin(c, 'STILL UNSOLD', 'red', 60, W / 2, 480, t, cu['f3'] + 0.3); pin(c, 'SAME PAINT', 'light', 50, 300, 680, t, cu['f3'] + 1.4); pin(c, '0 KM', 'light', 50, 800, 680, t, cu['f3'] + 2.3)
        paste(c, pill('JAN 2027', 'gold', 40), W / 2, 820)
    else:
        q = prog(t, cu['f4'], 0.4)
        paste(c, rc_card('2026', 800), W / 2, 660 + 400 * (1 - eo(q)), rot=-2, alpha=eo(q * 1.5), scale=hit_scale(t, cu['f4'] + 1.2, 0.35))
        if t >= cu['f4'] + 2.4: fstamp(c, 'FOREVER', 760, 470, t, cu['f4'] + 2.4, 96, RED, rot=8)
        src(c, 'Spinny (23 Nov 2026): the RC keeps the 2026 manufacture date', t, cu['f4'])


def s_resale(c, t, cu):
    if t < cu['g3']:
        c.alpha_composite(view(USED, x=60 + 120 * eio(t / 9)))
        on_ground(c, suv(BLUE_C, 440), 280, dy=20); on_ground(c, suv(BLUE_C, 440), 800, dy=20)
        pin(c, 'MADE 2026', 'red', 44, 280, 1080, t, 0.2); pin(c, 'MADE 2027', 'gold', 44, 800, 1080, t, 0.4)
        if t < cu['g2']:
            pop_in(c, rc_card('2026', 620), W / 2, 640, t, 0.3); paste(c, magnifier(300), 660 + 90 * math.sin(t * 2), 760 + 30 * math.cos(t * 2.6))
            pin(c, 'LATER, AT THE USED-CAR LOT', 'dark', 42, W / 2, 390, t, 0.1)
        else:
            q = cu['g2'] + 2.2
            pin(c, 'RESALE VALUE, OLDER YEAR', 'dark', 46, W / 2, 460, t, cu['g2'] + 0.4)
            slam(c, ('2–10% LESS',), 190, ('2–10%',), W / 2, 680, t, q)
            if t < q: pin(c, 'Same car. Same kilometres.', 'light', 46, W / 2, 660, t, cu['g2'] + 0.9)
            src(c, 'Cartoq estimate (30 Nov 2026). It varies by model and shrinks over the years', t, cu['g2'])
        return
    c.alpha_composite(view(DAY, x=100 + 120 * eio((t - cu['g3']) / 9)))
    paid = t >= cu['g4']
    on_ground(c, suv(BLUE_C, 560), 730, dy=0); on_ground(c, person('man', (200, 110, 60), 1, 440), 190, dy=20)
    if not paid:
        if t < cu['g5']:
            pop_in(c, speech("I'll wait / for January.", 460, 56), 350, 740, t, cu['g3'] + 0.6); pop_in(c, calendar_page('JAN 2027', '1', 300, (46, 124, 84)), 800, 720, t, cu['g3'] + 1.3, rot=3)
            src(c, 'FADA (7 Dec 2026): buyers defer registrations to January for a newer model year', t, cu['g3'])
        else:
            pin(c, 'FROM 1 JAN 2027, PRICES GO UP', 'dark', 46, W / 2, 440, t, cu['g5'])
            for k, (s, v) in enumerate((('AUDI', 'up to 2%'), ('KIA', 'up to 2%'), ('MAHINDRA', 'up to 3.5%'))):
                t0 = cu['g5'] + 0.35 + k * 0.45; x = 200 + 340 * k
                pop_in(c, price_tag(s, 310, sub=v), x, 650, t, t0, rot=swing(t + k)); arrow(c, x, 890, x, 780, prog(t, t0 + 0.3, 0.4), RED, 14)
            src(c, BT, t, cu['g5'])
        return
    on_ground(c, person('office', (60, 80, 130), 0, 430), 900, dy=30)
    coin_flow(c, [(850, 1080), (560, 840), (250, 1060)], t, 8, 0.8, 78)
    slam(c, ('DECEMBER PAYS BUYERS', 'NOT TO WAIT'), 118, ('DECEMBER', 'PAYS'), W / 2, 580, t, cu['g4'] + 0.5)


def s_end(c, t, cu):
    c.alpha_composite(view(NIGHT, x=230, zoom=1.0 + 0.02 * t)); on_ground(c, suv(BLUE_C, 780), W / 2, dy=10); spot(c, W / 2, 1160, 560, 130)
    kick = cu['i2']
    if t < kick:
        slam(c, ('A YEAR OLDER.', 'IN ONE NIGHT.'), 148, ('YEAR', 'OLDER'), W / 2, 620, t, cu['i1'] + 0.1)
        paste(c, pill('31 DEC 2026' if t < cu['i1'] + 1.9 else '1 JAN 2027', 'light' if t < cu['i1'] + 1.9 else 'gold', 52), W / 2, 870, scale=hit_scale(t, cu['i1'] + 1.9, 0.3))
        return
    p2 = prog(t, kick, 0.35)
    paste(c, banner(('THE PRICE OF', 'ONE NIGHT.'), 205, gold_words=('ONE', 'NIGHT')), W / 2, 560, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    if t < kick + 0.25:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, kick + 0.45, 0.35)
    if qb > 0:
        box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
        q = ptext('December discount, or January papers?', 41, (255, 255, 255)); box.alpha_composite(q, (450 - q.width // 2, 26))
        q = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(q, (450 - q.width // 2, 96))
        paste(c, box, W / 2, 1375, alpha=eo(qb))


FN = {'hook': s_hook, 'suv': s_suv, 'stock': s_stock, 'catch': s_catch, 'ev': s_ev, 'night': s_night, 'resale': s_resale, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total)
    k = T.line_at(gt)
    if k and k not in ('i1', 'i2'): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a2'], 'stamp'), (S_['a2'] + 2.3, 'tick')]
    ev += [(S_['b1'] + 0.5, 'tick'), (S_['b2'] + 0.4, 'tick'), (S_['b2'] + 2.0, 'stamp'), (S_['b3'] + 0.1, 'rise'), (S_['b4'], 'whoosh'), (S_['b4'] + 1.9, 'hit')]
    ev += [(S_['c1'] + 0.1, 'tick'), (S_['c2'] + 0.3, 'hit')] + [(S_['c2'] + 0.5 + k * 0.12, 'tick') for k in range(13)] + [(S_['c2'] + 2.3, 'stamp'), (S_['c3'], 'whoosh')]
    ev += [(S_['c4'] + 0.2, 'tick'), (S_['c4'] + 2.5, 'hit'), (S_['c5'] + 1.6, 'tick'), (S_['c5'] + 2.15, 'tick'), (S_['c5'] + 2.9, 'tick')]
    ev += [(S_['d1'] + 0.2, 'tick'), (S_['d2'] + 0.9, 'hit'), (S_['d3'], 'rise'), (S_['d4'], 'tick'), (S_['d4'] + 1.2, 'stamp'), (S_['d4'] + 1.9, 'tick')]
    ev += [(S_['e1'] + 0.1, 'tick'), (S_['e2'] + 2.2, 'tick'), (S_['e3'] + 0.5, 'stamp'), (S_['e4'] + 0.1, 'whoosh'), (S_['e5'] + 0.5, 'rise')]
    ev += [(S_['e6'] + 1.2 + k * 0.22, 'tick') for k in range(3)] + [(S_['e6'] + 1.9, 'hit'), (S_['e7'] + 0.5, 'tick')]
    ev += [(S_['f1'] + k * 0.5, 'tick') for k in range(5)] + [(S_['f2'] + 0.55, 'hit'), (S_['f2'] + 1.9, 'whoosh'), (S_['f3'] + 0.3, 'stamp'), (S_['f3'] + 1.4, 'tick'), (S_['f3'] + 2.3, 'tick')]
    ev += [(S_['f4'], 'whoosh'), (S_['f4'] + 1.2, 'hit'), (S_['f4'] + 2.4, 'stamp')]
    ev += [(S_['g1'] + 0.3, 'tick'), (S_['g2'] + 2.2, 'stamp'), (S_['g3'] + 0.6, 'tick'), (S_['g3'] + 1.3, 'tick')] + [(S_['g5'] + 0.35 + k * 0.45, 'tick') for k in range(3)] + [(S_['g4'] + 0.5, 'hit')]
    ev += [(S_['i1'] + 0.1, 'hit'), (S_['i1'] + 1.9, 'tick'), (S_['i2'], 'hit'), (S_['i2'] + DURS['i2'] - 0.35, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=41, drop=S_['i1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(g) for g in sys.argv[3:]]; n = len(ts); cols = 6; cw, ch = 360, 640
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/{sys.argv[2]}.jpg', quality=88)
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
