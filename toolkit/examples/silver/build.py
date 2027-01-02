"""Silver's crash (2 Jan 2027, 7 PM): MCX silver futures ₹4,20,048/kg on 29 Jan 2026 to ~₹1.49 lakh (28 Dec), nearly
two-thirds gone; the Hunt brothers' 1979-80 silver corner and Silver Thursday as the case; Indian silver ETFs took
₹9,463 crore in January 2026 (AMFI), more than double December's ₹3,962 crore. Kicker: in 1980 two brothers bought the top;
last January, we did. python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/silver'
LINES = json.load(open('/home/claude/tts/silver.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['hook1', 'hook2']), ('dallas', ['a1', 'a2', 'a3', 'a4', 'a5']), ('futures', ['m1', 'm2', 'm3', 'm4', 'm5']),
          ('catch', ['t1', 't2', 't3', 't4']), ('crash', ['c1', 'c2', 'c3', 'c4', 'c4b', 'c5', 'c6']),
          ('now', ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n6b', 'n7', 'n8', 'n9', 'n9b']), ('top', ['p1', 'p2', 'p2b', 'p3']), ('end', ['kick'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Dallas, Texas. 1979.', 'a5': 'Close to 200 million ounces.', 'm4': 'In mid-1979, silver is under $10 an ounce.',
            'm5': "By January 1980, it's above $50.", 'c1': 'March 27, 1980.', 'c2': 'Silver closes at $10.80.',
            'c4b': "They lend the family's oil company $1.1 billion.", 'c5': 'In 1988, a jury finds they conspired to corner silver.',
            'n1': 'Now, 2026.', 'n2': 'On January 29, silver futures in India touch a record.', 'n3': '₹4,20,000 a kilo.',
            'n4': 'The next day, they fall nearly 17%.', 'n5': 'In six trading days, about ₹1.9 lakh is gone.',
            'n8': 'By late December, a kilo is about ₹1.5 lakh.', 'n9': "Silver's worst year since 1981.",
            'p2b': '₹9,463 crore.'})

ROOM = living_room()
STREET = street_world(('JEWELLERS', 'GOLD & SILVER', 'SWEETS', 'SILVER HOUSE', 'KIRANA STORE'), seed=5)
CITY = city_world(label='', seed=11)
EXCH = city_world(label='COMMODITY EXCHANGE', seed=23)
BANKW = city_world(label='BANK', seed=31)
SILV = (196, 202, 214); DOWN = (196, 62, 52); UP = (46, 140, 84)
WIKI = 'Wikipedia, "Silver Thursday"'
FPJ17 = 'Free Press Journal (17 Dec 2026)'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def flash(c, t, t0, a=120):
    if t0 <= t < t0 + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(a * (1 - prog(t, t0, 0.3))))))
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def src(c, s, t, t0, y=1405): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=y)
def shine(t, period=2.4): return round(((t % period) / period), 1)


@functools.lru_cache(maxsize=32)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 36, WHITE); return p.img()


@functools.lru_cache(maxsize=16)
def bar_pair(a, b, la, lb, va, vb, top, w=900, h=560, ca=(150, 156, 170), cb=GOLD, title=''):
    p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=4, r=22)
    if title: p.text(title, w / 2, 48, 38, INK)
    base = h - 90; maxh = h - (260 if title else 130)
    for i, (v, lab, s, col) in enumerate(((va, la, a, ca), (vb, lb, b, cb))):
        if v <= 0: continue
        cx = w * (0.3 + 0.4 * i); bh = maxh * v / top
        p.rect([cx - 110, base - bh, cx + 110, base], col, lw=4, r=10)
        p.text(s, cx, base - bh - 40, 56, INK); p.text(lab, cx, base + 44, 32, (90, 90, 96))
    p.line([(40, base), (w - 40, base)], INK, 4); return p.img()


def qbox(c, t, t0):
    qb = prog(t, t0, 0.4)
    if qb <= 0: return
    box = Image.new('RGBA', (940, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 939, 229], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
    for k, l in enumerate(('Does your family still buy', 'silver at Dhanteras?')):
        qt = ptext(l, 40, (255, 255, 255)); box.alpha_composite(qt, (int(470 - qt.width / 2), 26 + k * 58))
    tq = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(tq, (int(470 - tq.width / 2), 160)); paste(c, box, W / 2, 1250, alpha=eo(qb))


# price paths: only the tagged points are sourced; the stretches between them are a straight sketch
# ₹ lakh a kg, MCX: end-2025 2.37 (FPJ 11 Dec), 29 Jan 4.20 (FPJ 17 Dec), 30 Jan -17% ~3.49, 6 Feb 4.20-1.92 = 2.28, 28 Dec 1.49
PATH_IN = (2.37, 3.0, 4.20, 3.49, 2.28, 2.1, 1.95, 1.8, 1.7, 1.62, 1.55, 1.49)
PATH79 = (9, 14, 20, 34.45, 50)          # $ an ounce: ~$9 (31 Jul 1979), $34.45 (31 Dec), >$50 (Jan 1980); sketch between
PATH80 = (50, 34, 29.75, 20, 10.80)      # >$50 (Jan), $34 (22 Jan), $29.75 (10 Mar), $10.80 (27 Mar); sketch between


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(ROOM, x=200, zoom=1.0 + 0.05 * t / 6)); dim(c, 80, (30, 26, 20))
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    t2 = cu['hook2']
    shrink = 1 - 0.45 * eo(prog(t, 0.4, 2.6))
    if t < t2:
        st = silver_stack((4, 3, 2, 1), 130, '', shine(t), 1 - shrink)
        paste(c, st, W / 2 + sh, 1180, scale=hit_scale(t, 0.0, 0.35) * shrink * (1 + 0.03 * math.sin(t * 6)))
        for i, x in enumerate((220, 860)):
            paste(c, silver_coin(150), x + sh, 1230 - 20 * math.sin(t * 3 + i), scale=shrink, rot=10 * math.sin(t * 2 + i))
        paste(c, banner(('YOUR SILVER:', 'TWO-THIRDS', 'GONE.'), 150, gold_words=('TWO-THIRDS',)), W / 2 + sh, 560)
        pin(c, '₹4.2 LAKH TO ₹1.5 LAKH A KG', 'red', 46, W / 2, 900, t, 1.2)
    else:
        dim(c, 90, (20, 22, 32))
        q2 = prog(t, t2, 0.3)
        st = silver_stack((4, 3, 2, 1), 130, '', shine(t), 0.45); paste(c, st, W / 2, 1180, scale=0.55)
        paste(c, banner(('SO WHO WAS', 'BUYING AT', 'THE VERY TOP?'), 120, gold_words=('TOP?',)), W / 2, 600, scale=1.35 - 0.35 * eo(q2), alpha=eo(q2 * 1.5))
        pin(c, 'PEAK: 29 JAN 2026', 'gold', 46, W / 2, 920, t, t2 + 0.5)
        flash(c, t, t2)
    src_pill(c, 'MCX silver futures, 29 Jan to 28 Dec 2026 (Free Press Journal, 17 Dec; Eastern Herald, 28 Dec 2026)', alpha=1, y=1405)


def s_dallas(c, t, cu):
    c.alpha_composite(view(CITY, x=80 + 220 * eio(t / 11), zoom=1.0 + 0.03 * t / 11))
    on_ground(c, person('office', (70, 80, 110), skin=0, h=420), 300)
    on_ground(c, person('office', (110, 86, 60), skin=0, h=400), 800)
    if t >= cu['a2']:
        n = min(4, 1 + int((t - cu['a2']) / 0.7))
        rows = ((1,), (2, 1), (3, 2, 1), (4, 3, 2, 1))[n - 1]
        if t >= cu['a5']: rows = (6, 5, 4, 3, 2, 1)
        st = silver_stack(rows, 110, '', shine(t)); paste(c, st, W / 2, 1300 - st.height / 2)
    if cu['a3'] <= t < cu['a4']:
        pin(c, 'NELSON BUNKER HUNT', 'light', 44, 300, 760, t, cu['a3'])
        pin(c, 'W. HERBERT HUNT', 'light', 44, 800, 840, t, cu['a3'] + 0.3)
    if t >= cu['a5']:
        pop_in(c, num_card('~200 MILLION', 'ounces of silver, end of 1979', 820), W / 2, 620, t, cu['a5'] + 0.1, extra=hit_scale(t, cu['a5'] + 0.6))
        src(c, WIKI + ' (~195 million oz); Christian Science Monitor (1 Apr 1980)', t, cu['a5'])
    elif t >= cu['a3']:
        src(c, WIKI + '; Christian Science Monitor (1 Apr 1980)', t, cu['a3'])


def s_futures(c, t, cu):
    c.alpha_composite(view(CITY, x=300, zoom=1.06)); dim(c, 120)
    if t < cu['m4']:
        pop_in(c, treaty_doc(460, 'SILVER FUTURES', 'BUY LATER', 'DEPOSIT', signed=(eo(prog(t, cu['m2'], 1.2)), eo(prog(t, cu['m2'] + 0.8, 1.2)))), 300, 760, t, 0.05)
        pin(c, 'HALF OF IT', 'gold', 52, 300, 390, t, 0.1)
        if t >= cu['m3']:
            q = eo(prog(t, cu['m3'], 0.8))
            paste(c, coins(3, 90), 780, 1050, alpha=q)
            paste(c, pill('A LITTLE CASH', 'dark', 36), 780, 1150, alpha=q)
            st = silver_stack((5, 4, 3, 2, 1), 90, '', shine(t)); paste(c, st, 780, 760, scale=0.5 + 0.5 * q, alpha=q)
            paste(c, pill('CONTROLS A LOT', 'dark', 36), 780, 520, alpha=q)
        src(c, WIKI + ': about half was futures, "only a margin deposit"', t, 0.1)
    else:
        pp = eo(prog(t, cu['m4'] + 0.2, 0.9 if t < cu['m5'] else 0.1)) * (0.6 if t < cu['m5'] else 1.0)
        if t >= cu['m5']: pp = 0.6 + 0.4 * eo(prog(t, cu['m5'] + 0.1, 1.2))
        pop_in(c, line_chart(PATH79, pp, 760, UP, 'SILVER, $ AN OUNCE', ((0, 'UNDER $10'), (4, '$50+'))), W / 2, 700, t, cu['m4'])
        if t >= cu['m5']: pop_in(c, num_card('$50+', 'an ounce, January 1980', 700), W / 2, 1110, t, cu['m5'] + 0.6, extra=hit_scale(t, cu['m5'] + 1.2))
        src(c, WIKI + ' ($9 on 31 Jul 1979, $34.45 on 31 Dec, above $50 in Jan 1980)', t, cu['m4'])


def s_catch(c, t, cu):
    c.alpha_composite(view(EXCH, x=150 + 150 * eio(t / 11), zoom=1.0 + 0.03 * t / 11))
    for i, x in enumerate((220, 420, 660, 880)):
        on_ground(c, person('office', ((90, 110, 150), (140, 80, 70), (80, 120, 90), (110, 100, 140))[i], skin=i % 3, h=320, wave=int(t * 2 + i) % 2), x, dy=0)
    if t < cu['t3']:
        if t >= cu['t2']:
            pop_in(c, coins(4, 110), W / 2, 760, t, cu['t2'] + 0.2)
            pin(c, 'PRICE DIPS?', 'red', 52, W / 2, 520, t, cu['t2'] + 0.1)
            pin(c, 'TOP UP. IN CASH.', 'gold', 58, W / 2, 960, t, cu['t2'] + 2.0)
        else:
            pin(c, 'THE CATCH', 'red', 64, W / 2, 600, t, 0.05)
    else:
        pin(c, '7 JAN 1980: LIMITS ON HOLDINGS', 'dark', 44, W / 2, 520, t, cu['t3'] + 0.2)
        if t >= cu['t4']:
            pin(c, '21 JAN: SELL ORDERS ONLY', 'red', 52, W / 2, 680, t, cu['t4'] + 0.6)
            fstamp(c, 'NO NEW BETS', W / 2, 920, t, cu['t4'] + 1.6, size=96)
        src(c, WIKI + ': COMEX position limits 7 Jan; liquidation and hedging only, 21 Jan 1980', t, cu['t3'])


def s_crash(c, t, cu):
    if t < cu['c4']:
        c.alpha_composite(view(EXCH, x=300, zoom=1.08)); dim(c, 110)
        pp = eo(prog(t, 0.2, 2.6))
        pop_in(c, line_chart(PATH80, pp, 760, DOWN, 'SILVER, $ AN OUNCE, 1980', ((0, '$50+'), (4, '$10.80'))), W / 2, 700, t, 0.05)
        pin(c, 'THURSDAY 27 MARCH 1980', 'light', 46, W / 2, 330 + 60, t, 0.05)
        if t >= cu['c2']: pop_in(c, num_card('$10.80', 'closing price, 27 March 1980', 700), W / 2, 1120, t, cu['c2'] + 0.8, extra=hit_scale(t, cu['c2'] + 1.3))
        if t >= cu['c3']: fstamp(c, "CAN'T PAY", W / 2, 1290, t, cu['c3'] + 0.4, size=100)
        src(c, WIKI + ' ($10.80 close, 27 Mar 1980)', t, 0.05)
    elif t < cu['c5']:
        c.alpha_composite(view(BANKW, x=200 + 100 * eio((t - cu['c4']) / 6), zoom=1.02))
        for i in range(6):
            on_ground(c, person('office', (60 + 20 * i, 80, 120), skin=i % 3, h=260), 120 + i * 170, dy=0)
        pin(c, '13 BANKS', 'dark', 56, W / 2, 420, t, cu['c4'])
        if t >= cu['c4b']: pop_in(c, num_card('$1.1 BILLION', "loan to the Hunts' Placid Oil", 800), W / 2, 700, t, cu['c4b'] + 0.6, extra=hit_scale(t, cu['c4b'] + 1.6))
        src(c, WIKI + '; Fed chair Paul Volcker to Congress (30 Apr 1980)', t, cu['c4'])
    else:
        c.alpha_composite(view(CITY, x=400, zoom=1.05)); dim(c, 120)
        pop_in(c, gavel(380), 300, 760, t, cu['c5'] + 0.1, rot=-20 * (1 - eo(prog(t, cu['c5'] + 0.6, 0.25))))
        pop_in(c, pill('JURY: CONSPIRED TO', 'dark', 40), 700, 690, t, cu['c5'] + 0.8)
        pop_in(c, pill('CORNER SILVER', 'gold', 48), 700, 770, t, cu['c5'] + 1.2)
        if t >= cu['c6']: fstamp(c, 'BANKRUPT', W / 2, 1060, t, cu['c6'] + 1.0, size=120)
        src(c, WIKI + ': Minpeco case, 1988 verdict; Chapter 11, Sept 1988', t, cu['c5'])


def s_now(c, t, cu):
    c.alpha_composite(view(STREET, x=100 + 250 * eio(t / 30), zoom=1.0 + 0.03 * t / 30))
    on_ground(c, person('woman', (176, 52, 92), skin=1, h=380), 180)
    on_ground(c, person('man', (58, 98, 158), skin=2, h=400), 900, dy=walk_y(t) * 0.3)
    dim(c, 60)
    if t < cu['n6']:
        stops = {'n1': 0.0, 'n2': 0.15, 'n3': 0.19, 'n4': 0.28, 'n5': 0.37}
        k = max([k for k in stops if t >= cu[k]], key=lambda k: cu[k])
        k_next = {'n1': 'n2', 'n2': 'n3', 'n3': 'n4', 'n4': 'n5', 'n5': 'n6'}[k]
        p0 = stops[k]; p1 = stops.get(k_next, 0.37)
        pp = p0 + (p1 - p0) * eo(prog(t, cu[k] + 0.2, 0.9)) if k != 'n5' else 0.37
        tags = ((2, 'RECORD'),) if pp >= 0.18 else ()
        pop_in(c, line_chart(PATH_IN, pp, 820, DOWN, 'SILVER IN INDIA, ₹ LAKH A KG', tags), W / 2, 640, t, 0.05)
        pin(c, '2026', 'gold', 56, W / 2, 330 + 50, t, 0.05)
        if cu['n3'] <= t < cu['n4']: pop_in(c, num_card('₹4,20,048', 'a kg, MCX silver futures, 29 Jan 2026', 820), W / 2, 1060, t, cu['n3'] + 0.1, extra=hit_scale(t, cu['n3'] + 0.5))
        if cu['n4'] <= t < cu['n5']: pop_in(c, num_card('-17%', 'March silver futures, 30 January', 760, DOWN), W / 2, 1060, t, cu['n4'] + 0.5, extra=hit_scale(t, cu['n4'] + 1.5))
        if t >= cu['n5']: pop_in(c, num_card('-₹1.92 LAKH', 'a kg, in six sessions, by 6 February', 820, DOWN), W / 2, 1060, t, cu['n5'] + 1.0, extra=hit_scale(t, cu['n5'] + 2.0))
        src(c, FPJ17, t, cu['n2'])
    elif t < cu['n8']:
        rs = (('STRONGER DOLLAR', 'n6', 0.6), ('HIGHER US RATES', 'n6', 1.6), ('LESS DEMAND FROM FACTORIES', 'n6b', 0.2), ('BORROWED BETS SOLD OFF', 'n7', 0.3))
        for i, (s, k, dt) in enumerate(rs):
            pin(c, s, 'red' if i == 3 else 'dark', 52, W / 2, 470 + i * 150, t, cu[k] + dt)
        if t >= cu['n7'] + 1.2: pin(c, 'SOUND FAMILIAR?', 'gold', 54, W / 2, 1120, t, cu['n7'] + 1.2)
        src(c, 'PTI via Free Press Journal (22 Dec 2026)', t, cu['n6'])
    else:
        pp = 0.37 + 0.63 * eo(prog(t, cu['n8'], 1.6))
        pop_in(c, line_chart(PATH_IN, pp, 820, DOWN, 'SILVER IN INDIA, ₹ LAKH A KG', ((2, 'RECORD'), (11, '~1.5'))), W / 2, 640, t, cu['n8'] - 0.3)
        if t < cu['n9']:
            pop_in(c, num_card('~₹1.5 LAKH', 'a kg, MCX silver futures, 28 Dec 2026', 820), W / 2, 1060, t, cu['n8'] + 1.2, extra=hit_scale(t, cu['n8'] + 2.3))
            src(c, 'Eastern Herald (28 Dec 2026): ₹1,48,650', t, cu['n8'])
        else:
            pop_in(c, num_card('SINCE 1981', "silver's worst year: down about 40% in dollars", 900, DOWN), W / 2, 1060, t, cu['n9'] + 0.3, extra=hit_scale(t, cu['n9'] + 1.0))
            if t >= cu['n9b']: pin(c, 'THE YEAR AFTER THE HUNTS', 'gold', 46, W / 2, 1260, t, cu['n9b'] + 0.1)
            src(c, 'BullionVault (31 Dec 2026)', t, cu['n9'])


def s_top(c, t, cu):
    c.alpha_composite(view(ROOM, x=250 + 100 * eio(t / 10), zoom=1.03))
    on_ground(c, person('woman', (46, 124, 84), skin=1, h=400), 880)
    if t < cu['p2']:
        dim(c, 90, (20, 22, 32))
        q = prog(t, 0, 0.3)
        paste(c, banner(('SO WHO', 'BOUGHT THE TOP?'), 130, gold_words=('TOP?',)), W / 2, 640, scale=1.3 - 0.3 * eo(q), alpha=eo(q * 1.5))
    else:
        show_b = t >= cu['p2b']; show_a = t >= cu['p3']
        pop_in(c, bar_pair('₹3,962 CR', '₹9,463 CR', 'DEC 2025', 'JAN 2026', 3962 if show_a else 0, 9463 if show_b else 0, 9463,
                           title='MONEY INTO INDIAN SILVER ETFs'), W / 2, 720, t, cu['p2'])
        pin(c, 'THE PEAK MONTH', 'gold', 46, 720, 360, t, cu['p2'] + 0.4)
        if show_a: pin(c, 'MORE THAN DOUBLE', 'red', 56, W / 2, 1120, t, cu['p3'] + 0.5)
        src(c, 'AMFI via Business Today (10 Feb 2026)', t, cu['p2'])


def s_end(c, t, cu):
    k0 = cu['kick']
    c.alpha_composite(view(STREET, x=220, zoom=1.04 + 0.02 * t / 4)); dim(c, 130, (20, 22, 32))
    st = silver_stack((4, 3, 2, 1), 100, '', shine(t), 0.3); paste(c, st, W / 2, 1050, scale=0.8)
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('1980: TWO BROTHERS', 'BOUGHT THE TOP.'), 86), W / 2, 400, scale=(1.3 - 0.3 * eo(p1)), alpha=eo(p1 * 1.4))
    k2 = k0 + 2.4
    if t >= k2:
        p2 = prog(t, k2, 0.3)
        paste(c, banner(('LAST JANUARY,', 'WE DID.'), 180, gold_words=('WE', 'DID.')), W / 2, 760, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    flash(c, t, k0 + DURS['kick'] - 0.15)
    qbox(c, t, k0 + 2.8)


FN = {'hook': s_hook, 'dallas': s_dallas, 'futures': s_futures, 'catch': s_catch, 'crash': s_crash, 'now': s_now, 'top': s_top, 'end': s_end}
YEARS = {'dallas': '1979', 'futures': '1979', 'catch': '1980', 'crash': '1980', 'top': 'JAN 2026'}
OLD = ('dallas', 'futures', 'catch', 'crash')


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = YEARS.get(name)
    if name == 'crash' and t >= cu['c5']: yr = '1988'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.55 if name in OLD else 0.0)
    k = T.line_at(gt)
    if k and k != 'kick': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('hook1', (1.2, 'stamp')); add('hook2', (0.0, 'hit'), (0.5, 'tick'))
    add('a2', (0.7, 'tick'), (1.4, 'tick'), (2.1, 'tick')); add('a3', (0.0, 'tick'), (0.3, 'tick')); add('a5', (0.1, 'hit'))
    add('m1', (0.1, 'tick')); add('m2', (0.0, 'rise')); add('m3', (0.0, 'tick')); add('m4', (0.2, 'rise')); add('m5', (0.6, 'hit'))
    add('t1', (0.05, 'hit')); add('t2', (0.2, 'tick'), (2.0, 'stamp')); add('t3', (0.2, 'tick')); add('t4', (0.6, 'tick'), (1.6, 'stamp'))
    add('c1', (0.05, 'whoosh')); add('c2', (0.8, 'hit')); add('c3', (0.4, 'stamp')); add('c4', (0.0, 'tick')); add('c4b', (0.6, 'hit'))
    add('c5', (0.6, 'stamp')); add('c6', (1.0, 'stamp'))
    add('n1', (0.05, 'hit')); add('n2', (0.2, 'rise')); add('n3', (0.1, 'hit')); add('n4', (0.5, 'whoosh'), (1.5, 'hit')); add('n5', (2.0, 'hit'))
    add('n6', (0.6, 'tick'), (1.6, 'tick')); add('n6b', (0.2, 'tick')); add('n7', (0.3, 'stamp')); add('n8', (0.0, 'whoosh'), (2.3, 'hit'))
    add('n9', (1.0, 'hit')); add('n9b', (0.1, 'tick'))
    add('p1', (0.0, 'hit')); add('p2b', (0.0, 'rise'), (0.3, 'hit')); add('p3', (0.0, 'tick'), (0.5, 'stamp'))
    add('kick', (0.0, 'hit'), (2.4, 'hit'), (DURS['kick'] - 0.15, 'boom'))
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=41, drop=S_['kick'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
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
