"""Gold's worst year since 2013 (30 Dec 2026, 1:30 PM): gold fell 16%+ in dollars in 2026, India's price only ~6.4%
(IBJA 999, 31 Dec 2025 to 28 Dec 2026). Why: the Fed's two hikes (Sep, 9 Dec), gold pays no interest, a strong dollar.
The 2013 case (gold -28%, India ~-3% because the rupee fell 12%). This year: the rupee 89.87 to 93.21, and the 13 May
import duty rise from 6% to 15%. Kicker: your gold fell less, because buying gold got dearer.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/gold26'
LINES = json.load(open('/home/claude/tts/gold26.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['hook1', 'hook1b', 'hook2']), ('record', ['r1', 'r2', 'r3']),
          ('fed', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8']), ('y2013', ['y1', 'y2', 'y3', 'y4', 'y5', 'y6', 'y7']),
          ('rupee', ['n1', 'n2', 'n3', 'n4']), ('duty', ['d1', 'd2', 'd3', 'd4', 'd5']), ('you', ['u1', 'u2', 'u3']), ('end', ['kick'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'hook1': 'Gold just fell 16% this year.', 'hook1b': 'Yours fell about 6%.', 'r2': 'Above $5,500 an ounce.',
            'r3': 'In 2025 alone, it had jumped 65%.', 'f8': 'So gold had its worst year since 2013.',
            'y1': 'And 2013 tells you what happened to yours.', 'y3': 'Gold crashed 28%. Its worst year in 3 decades.',
            'y4': 'In India, 10 grams fell only about 3%.', 'y5': 'Because the rupee fell 12% that year.',
            'n2': 'From about ₹90 to the dollar, to ₹93.', 'd2': 'From 6%, to 15%.',
            'u1': 'A year ago, 10 grams cost about ₹1.33 lakh.', 'u2': 'This week, about ₹1.25 lakh.'})

STREET = street_world(('JEWELLERS', 'GOLD & SILVER', 'SWEETS', 'KIRANA STORE', 'JEWELLERS'), seed=4)
OLDST = street_world(('JEWELLERS', 'TAILOR', 'GOLD & SILVER', 'RADIO HOUSE', 'SWEETS'), seed=7)
FED = city_world(label='FEDERAL RESERVE', seed=21)
PORT = port_world()
ROOM = living_room()
OPEN = 'Open Magazine (28 Dec 2026)'
BT = 'Business Today (25 Dec 2026)'
GOLDT = (214, 160, 40); DOWN = (196, 62, 52); DOLLAR = (120, 160, 110)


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
def slam(c, lines, size, gold, x, y, t, t0, dur=0.3):
    q = prog(t, t0, dur)
    if q > 0: paste(c, banner(lines, size, gold_words=gold), x, y, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
def src(c, s, t, t0, y=1405): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=y)
def shine(t, period=2.4): return round(((t % period) / period), 1)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)


@functools.lru_cache(maxsize=16)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 36, WHITE); return p.img()


def qbox(c, t, t0):
    qb = prog(t, t0, 0.4)
    if qb <= 0: return
    box = Image.new('RGBA', (940, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 939, 229], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
    for k, l in enumerate(('Know someone who bought', 'gold in January?')):
        qt = ptext(l, 40, (255, 255, 255)); box.alpha_composite(qt, (int(470 - qt.width / 2), 26 + k * 58))
    tq = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(tq, (int(470 - tq.width / 2), 160)); paste(c, box, W / 2, 1250, alpha=eo(qb))


# the 2026 dollar path: only sourced points are tagged (end-2025 $4,318, Jan record $5,608, Nov ~$3,425, 28 Dec ~$3,604);
# the months between are a straight sketch
PATH26 = tuple([4318, 5608] + [5608 + (3425 - 5608) * k / 9 for k in range(1, 10)] + [3604])
PATH13 = tuple(1670 + (1202 - 1670) * k / 11 for k in range(12))   # sketch: 2013's start (from -28%) to its $1,202 close


@functools.lru_cache(maxsize=64)
def balance(rupees, tilt, w=820):
    """A shop scale: $1 (a green note) on the left pan, rupee coins on the right, beam tilted by `tilt` degrees."""
    h = 560; p = Pen(w, h); cx, py = w / 2, 150
    p.poly([(cx - 70, h - 20), (cx + 70, h - 20), (cx + 22, py), (cx - 22, py)], (120, 96, 70), lw=4)
    p.rect([cx - 160, h - 34, cx + 160, h - 6], (96, 76, 56), lw=4, r=8)
    a = math.radians(tilt); L = w * 0.36
    lx, ly = cx - L * math.cos(a), py - L * math.sin(a); rx, ry = cx + L * math.cos(a), py + L * math.sin(a)
    p.line([(lx, ly), (rx, ry)], (90, 72, 50), 14); p.ell([cx - 18, py - 18, cx + 18, py + 18], GOLD, lw=4)
    for (x, y) in ((lx, ly), (rx, ry)):
        p.line([(x, y), (x - 90, y + 150)], INK, 3); p.line([(x, y), (x + 90, y + 150)], INK, 3)
        p.poly([(x - 120, y + 150), (x + 120, y + 150), (x + 90, y + 186), (x - 90, y + 186)], (200, 196, 186), lw=4)
    im = p.img()
    nt = note('$1', 200, DOLLAR); im.alpha_composite(nt, (int(lx - nt.width / 2), int(ly + 150 - nt.height + 4)))
    n = max(1, int(round(rupees / 8)))
    for i in range(n):
        cs = coins(4, 70); col_ = i % 4; row = i // 4
        im.alpha_composite(cs, (int(rx - 150 + col_ * 72), int(ry + 150 - cs.height - row * 30 + 4)))
    tg = text_img(f'₹{rupees:.1f}' if rupees % 1 else f'₹{int(rupees)}', 'anton', 64, INK)
    im.alpha_composite(tg, (int(rx - tg.width / 2), int(ry + 196)))
    return im


@functools.lru_cache(maxsize=8)
def barrier(open_=0.0, label='IMPORT DUTY', w=560):
    """A customs boom gate: a post and a striped arm that lifts as open_ goes 0 to 1."""
    h = 420; p = Pen(w, h)
    p.rect([20, 120, 90, h - 10], (70, 74, 90), lw=4, r=8)
    a = math.radians(-75 * open_); L = w - 90
    ex, ey = 55 + L * math.cos(a), 150 + L * math.sin(a)
    p.line([(55, 150), (ex, ey)], INK, 30); p.line([(55, 150), (ex, ey)], (240, 236, 226), 22)
    for k in range(1, 7):
        f0, f1 = (k - 0.5) / 7, k / 7
        p.line([(55 + L * math.cos(a) * f0, 150 + L * math.sin(a) * f0), (55 + L * math.cos(a) * f1, 150 + L * math.sin(a) * f1)], (214, 60, 52), 22)
    p.ell([35, 130, 75, 170], GOLD, lw=4)
    im = p.img(); pl = pill(label, 'dark', 34); im.alpha_composite(pl, (int(55 - pl.width / 2 + 60), 40))
    return im


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(STREET, x=220, zoom=1.0 + 0.05 * t / 6)); dim(c, 70, (30, 26, 20))
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    t2 = cu['hook2']
    if t < t2:
        paste(c, line_chart(PATH26, 1.0, 600, DOWN), W / 2, 1110 + sh)
        st = gold_stack((4, 3, 2, 1), 120, '', shine(t)); paste(c, st, W / 2 + sh, 1210, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.03 * math.sin(t * 6)))
        paste(c, banner(('GOLD: -16%', 'THIS YEAR.'), 150, gold_words=('GOLD:',)), W / 2 + sh, 470)
        k = cu['hook1b']
        if t >= k - 0.05:
            q = prog(t, k - 0.05, 0.3)
            paste(c, banner(('YOURS: -6%',), 150, gold_words=('YOURS:', '-6%')), W / 2, 820, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
            flash(c, t, k - 0.05, 90)
    else:
        dim(c, 90, (20, 22, 32))
        q2 = prog(t, t2, 0.3)
        st = gold_stack((4, 3, 2, 1), 120, '', shine(t)); paste(c, st, W / 2, 1120 + 30 * math.sin(min(1, prog(t, t2, 0.8)) * math.pi))
        paste(c, banner(('SO WHAT BROKE', "YOUR GOLD'S FALL?"), 110, gold_words=('FALL?',)), W / 2, 600, scale=1.35 - 0.35 * eo(q2), alpha=eo(q2 * 1.5))
        pin(c, 'WORLD -16%  ·  INDIA -6%', 'gold', 46, W / 2, 860, t, t2 + 0.5)
        flash(c, t, t2)
    src_pill(c, 'Gold in $, 2026 to 28 Dec; India: IBJA 999, 31 Dec 2025 to 28 Dec 2026 (Open Magazine, 28 Dec 2026)', alpha=1, y=1405)


def s_record(c, t, cu):
    c.alpha_composite(view(STREET, x=60 + 200 * eio(t / 10)))
    on_ground(c, person('woman', (196, 62, 52), skin=1, h=380), 200, dy=0)
    on_ground(c, person('man', (58, 98, 158), skin=2, h=400), 890, dy=walk_y(t) * 0.3)
    rows = (1,) if t < 0.6 else ((2, 1) if t < 1.2 else ((3, 2, 1) if t < 1.8 else (4, 3, 2, 1)))
    st = gold_stack(rows, 120, '', shine(t)); paste(c, st, W / 2, 1300 - st.height / 2)
    pp = eo(prog(t, 0.2, 1.6))
    if t < cu['r3']:
        pop_in(c, line_chart((2624, 4318, 5608), pp, 620, GREEN, 'GOLD, $ AN OUNCE', ((2, 'RECORD'),)), W / 2, 640, t, 0.05)
        if t >= cu['r2']: pop_in(c, num_card('$5,500+', 'an ounce, late January 2026', 700), W / 2, 960, t, cu['r2'] + 0.1, extra=hit_scale(t, cu['r2'] + 0.6))
        src(c, OPEN + '; ' + 'Business Today (11 Dec 2026): record $5,608', t, cu['r2'])
    else:
        pop_in(c, num_card('+65%', 'gold in 2025, to $4,318 (+64.53%)', 700), W / 2, 640, t, cu['r3'] + 0.2, extra=hit_scale(t, cu['r3'] + 2.4))
        pin(c, '2025', 'light', 46, W / 2, 440, t, cu['r3'])
        src(c, BT, t, cu['r3'])


def s_fed(c, t, cu):
    if t < cu['f4']:
        c.alpha_composite(view(FED, x=210, zoom=1.0 + 0.04 * t / 8))
        ang = -30
        if t >= cu['f2'] + 0.8: ang = -30 + 30 * eo(prog(t, cu['f2'] + 0.8, 0.5))
        if t >= cu['f3'] + 0.8: ang = 0 + 32 * eo(prog(t, cu['f3'] + 0.8, 0.5))
        glow = 0.6 + 0.4 * math.sin(t * 6) if t >= cu['f3'] + 1.0 else 0
        pop_in(c, lever(ang, 380, 'RATES', glow), W / 2, 1100, t, 0.1)
        pin(c, "AMERICA'S CENTRAL BANK", 'dark', 42, W / 2, 360, t, 0.3)
        if t >= cu['f2']: pin(c, 'SEPTEMBER: RATES UP', 'gold', 46, W / 2, 470, t, cu['f2'] + 0.6)
        if t >= cu['f3']: pin(c, '9 DECEMBER: UP AGAIN, TO 4-4.25%', 'red', 42, W / 2, 570, t, cu['f3'] + 0.6)
        src(c, 'Federal Reserve (9 Dec 2026); Builder (10 Dec 2026)', t, cu['f2'])
    elif t < cu['f5']:
        c.alpha_composite(view(FED, x=260, zoom=1.03)); dim(c, 140, (20, 22, 32))
        slam(c, ("HERE'S WHY THAT", 'HURTS GOLD'), 110, ('GOLD',), W / 2, 700, t, cu['f4'])
    elif t < cu['f7']:
        c.alpha_composite(view(FED, x=260 - 80 * eio((t - cu['f5']) / 8), zoom=1.03)); dim(c, 60, (20, 22, 32))
        gb = gold_bar(300, '', shine(t)); pop_in(c, gb, 290, 1080, t, cu['f5'])
        pin(c, 'PAYS 0%', 'red', 50, 290, 1250, t, cu['f5'] + 0.6, rot=-3)
        if t >= cu['f6']:
            pop_in(c, loan_doc(260, 'BOND', (250, 248, 240)), 790, 1030, t, cu['f6'] + 0.1, rot=4)
            pin(c, 'PAYS MORE', 'gold', 50, 790, 1250, t, cu['f6'] + 0.7, rot=3)
            if t >= cu['f6'] + 0.9: coin_flow(c, [(1060, 300), (960, 600), (800, 880)], t - cu['f6'] - 0.9, n=5, size=50)
        src(c, BT + '; ' + OPEN, t, cu['f5'])
    elif t < cu['f8']:
        c.alpha_composite(view(FED, x=180, zoom=1.03)); dim(c, 60, (20, 22, 32))
        up = eo(prog(t, cu['f7'] + 0.2, 0.6))
        pop_in(c, flag('usa', 240), 290, 1060 - 90 * up, t, cu['f7'])
        pin(c, 'DOLLAR UP', 'dark', 50, 290, 1250, t, cu['f7'] + 0.4)
        gb = gold_bar(280, '', shine(t)); pop_in(c, gb, 790, 1060, t, cu['f7'] + 0.9)
        pin(c, 'DEARER ABROAD', 'gold', 44, 790, 1250, t, cu['f7'] + 1.5)
        src(c, OPEN, t, cu['f7'])
    else:
        c.alpha_composite(view(FED, x=210, zoom=1.04)); dim(c, 110, (20, 22, 32))
        k = cu['f8']; pp = eo(prog(t, k, 2.0))
        pop_in(c, line_chart(PATH26, pp, 760, DOWN, 'GOLD, $ AN OUNCE, 2026', ((1, 'RECORD'), (11, '-16%'))), W / 2, 960, t, k)
        slam(c, ('WORST YEAR', 'SINCE 2013'), 120, ('2013',), W / 2, 500, t, k + 1.4)
        src(c, BT + '; ' + OPEN + '; sketch: only tagged points are data', t, k)


def s_2013(c, t, cu):
    if t < cu['y2']:
        c.alpha_composite(view(FED, x=210, zoom=1.02)); dim(c, 130, (20, 22, 32))
        slam(c, ('2013', 'TELLS YOU'), 150, ('2013',), W / 2, 620, t, 0.05)
        pin(c, 'WHAT HAPPENED TO YOURS', 'gold', 50, W / 2, 900, t, cu['y1'] + 1.4)
    elif t < cu['y4']:
        c.alpha_composite(view(FED, x=210 + 120 * eio((t - cu['y2']) / 8), zoom=1.02))
        if t < cu['y3']:
            for i in range(6):
                f = (t * 0.9 + i / 6) % 1
                paste(c, note('$', 180, DOLLAR), 140 + i * 160, 300 + f * 900, rot=20 * math.sin(t * 2 + i), alpha=0.9 * (1 - prog(t, cu['y2'] + 1.0, 1.5)) + 0.1)
            pin(c, 'AMERICA SLOWS ITS MONEY PRINTING', 'dark', 40, W / 2, 380, t, cu['y2'] + 0.4)
        else:
            k = cu['y3']; pp = eo(prog(t, k, 1.6))
            pop_in(c, line_chart(PATH13, pp, 760, DOWN, 'GOLD, $ AN OUNCE, 2013', ((11, '-28%'),)), W / 2, 760, t, k)
            if t >= k + 1.8: stamp(c, 'WORST IN 30 YEARS', W / 2, 1110, t, k + 1.8, 70, RED, rot=-4)
        src(c, 'Reuters via Business Standard (1 Jan 2014); the line is a sketch', t, cu['y2'] + 0.4)
    elif t < cu['y6']:
        c.alpha_composite(view(OLDST, x=100 + 160 * eio((t - cu['y4']) / 8)))
        on_ground(c, person('elder', (230, 226, 214), skin=1, h=380), 860)
        pop_in(c, num_card('INDIA: -3%', '10 g: ₹30,490 (1 Jan) to ₹29,600 (24 Dec 2013)', 900), W / 2, 560, t, cu['y4'] + 0.3, extra=hit_scale(t, cu['y4'] + 1.8))
        if t >= cu['y5']:
            pop_in(c, num_card('RUPEE: -12%', '₹55 to ₹61.80 a dollar', 900, DOWN), W / 2, 920, t, cu['y5'] + 0.2)
        src(c, 'Business Standard (25 Dec 2013)', t, cu['y4'] + 0.3)
    else:
        c.alpha_composite(view(OLDST, x=260))
        dim(c, 90, (250, 246, 236))
        r = 55 if t < cu['y7'] + 1.2 else 55 + 6.8 * eo(prog(t, cu['y7'] + 1.2, 1.2))
        tilt = -6 + 6 * eo(prog(t, cu['y7'] + 1.2, 1.2))
        pop_in(c, balance(round(r, 1) if r % 1 else int(r), round(tilt, 1)), W / 2, 870, t, cu['y6'])
        pin(c, 'GOLD IS PRICED IN DOLLARS', 'dark', 44, W / 2, 420, t, cu['y6'] + 0.2)
        if t >= cu['y7']: pin(c, 'WEAKER RUPEE = MORE RUPEES PER DOLLAR', 'gold', 38, W / 2, 1220, t, cu['y7'] + 0.4)
        src(c, 'Business Standard (25 Dec 2013): ₹55 to ₹61.80', t, cu['y6'])


def s_rupee(c, t, cu):
    c.alpha_composite(view(STREET, x=300 - 160 * eio(t / 10)))
    if t < cu['n4']:
        dim(c, 90, (250, 246, 236))
        if t < cu['n3']:
            r = 89.9 if t < cu['n2'] + 0.6 else 89.9 + 3.3 * eo(prog(t, cu['n2'] + 0.6, 1.2))
            tilt = -6 + 3 * eo(prog(t, cu['n2'] + 0.6, 1.2))
            pop_in(c, balance(round(r, 1), round(tilt, 1)), W / 2, 870, t, 0.05)
            pin(c, '2026: THE RUPEE SLIPS AGAIN', 'dark', 44, W / 2, 420, t, 0.2)
            src(c, OPEN + ' (Reuters): ₹89.87 to ₹93.21', t, cu['n2'])
        else:
            st = gold_stack((4, 3, 2, 1), 120, '', shine(t)); paste(c, st, W / 2, 1000)
            pop_in(c, num_card('₹89.87 TO ₹93.21', 'per dollar: a small cushion', 900), W / 2, 560, t, cu['n3'], extra=hit_scale(t, cu['n3'] + 0.5))
            src(c, OPEN, t, cu['n3'])
    else:
        dim(c, 150, (20, 22, 32))
        slam(c, ('BUT SOMETHING', 'BIGGER, IN MAY'), 120, ('BIGGER,',), W / 2, 680, t, cu['n4'] + 0.1)


def s_duty(c, t, cu):
    c.alpha_composite(view(PORT, x=200 + 100 * eio(t / 14)))
    year_pill(c, '13 MAY 2026')
    if t < cu['d3']:
        stop = cu['d1'] + 1.6
        q = eo(prog(t, cu['d1'] - 0.3, 1.9))
        tr = truck((70, 84, 110), 460, 'GOLD')
        tx = 1300 - 620 * q
        paste(c, tr, tx, 1290 - tr.height / 2)
        paste(c, gold_stack((3, 2, 1), 70, '', shine(t)), tx - 20, 1290 - tr.height - 30)
        paste(c, barrier(0.0), 300, 1290 - 210)
        if t >= cu['d2']:
            pop_in(c, price_tag('6%', 380, strike=t >= cu['d2'] + 0.9), 300, 600, t, cu['d2'], rot=swing(t))
            if t >= cu['d2'] + 1.0:
                pop_in(c, price_tag('15%', 420, (231, 184, 74)), 760, 620, t, cu['d2'] + 1.0, rot=swing(t + 1), extra=hit_scale(t, cu['d2'] + 1.3))
        else:
            pin(c, 'TAX ON GOLD COMING IN', 'dark', 44, W / 2, 440, t, cu['d1'] + 0.4)
        src(c, 'Business Today; Gulf News (13 May 2026): 10% customs duty + 5% cess', t, cu['d1'] + 0.4)
    elif t < cu['d4']:
        pin(c, 'CUT IMPORTS', 'gold', 54, W / 2, 520, t, cu['d3'] + 0.2)
        pin(c, 'EASE PRESSURE ON THE RUPEE', 'dark', 46, W / 2, 640, t, cu['d3'] + 1.1)
        paste(c, barrier(0.0), 300, 1290 - 210)
        tr = truck((70, 84, 110), 460, 'GOLD'); paste(c, tr, 680, 1290 - tr.height / 2)
        src(c, 'Business Today; Gulf News (13 May 2026)', t, cu['d3'])
    elif t < cu['d5']:
        op = eo(prog(t, cu['d4'] + 0.2, 0.6))
        paste(c, barrier(round(op, 2)), 300, 1290 - 210)
        q = eo(prog(t, cu['d4'] + 0.5, 1.6)); tr = truck((70, 84, 110), 460, 'GOLD'); tx = 680 - 700 * q
        paste(c, tr, tx, 1290 - tr.height / 2); paste(c, gold_stack((3, 2, 1), 70, '', shine(t)), tx - 20, 1290 - tr.height - 30)
        pop_in(c, price_tag('+ DUTY', 420, (231, 184, 74), sub='on every bar'), W / 2, 600, t, cu['d4'] + 0.3, rot=swing(t))
        src(c, 'Business Today (13 May 2026)', t, cu['d4'])
    else:
        dim(c, 110, (20, 22, 32))
        q = prog(t, cu['d5'], 0.4)
        paste(c, bars_card((16, 6.4), ('WORLD', 'INDIA'), round(eo(prog(t, cu['d5'] + 0.3, 1.2)), 2), 640, (DOWN, GOLDT), '%'), W / 2, 760,
              scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, 'FALL IN 2026', 'light', 46, W / 2, 400, t, cu['d5'])
        src(c, OPEN, t, cu['d5'])


def s_you(c, t, cu):
    c.alpha_composite(view(ROOM, x=200, zoom=1.0 + 0.03 * t / 10))
    on_ground(c, person('woman', (176, 52, 92), skin=1, h=400), 860)
    st = gold_stack((3, 2, 1), 90, '', shine(t)); paste(c, st, 250, 1300 - st.height / 2)
    pop_in(c, num_card('₹1,33,195', '10 g, 999 gold, 31 Dec 2025', 760), W / 2, 480, t, cu['u1'] + 0.3)
    if t >= cu['u2']:
        pop_in(c, num_card('₹1,24,728', '10 g, 999 gold, 28 Dec 2026', 760), W / 2, 800, t, cu['u2'] + 0.3, extra=hit_scale(t, cu['u2'] + 1.0))
    if t >= cu['u3'] + 1.0:
        dim(c, 70, (20, 22, 32))
        pop_in(c, num_card('≈ ₹1.12 LAKH', 'if it had fallen 16%, like the world', 760, DOWN), W / 2, 1120, t, cu['u3'] + 1.0)
    src(c, 'IBJA rates via ' + OPEN + '; last card: our arithmetic', t, cu['u1'] + 0.3)


def s_end(c, t, cu):
    k0 = cu['kick']
    c.alpha_composite(view(STREET, x=220, zoom=1.04 + 0.02 * t / 4)); dim(c, 120, (20, 22, 32))
    st = gold_stack((4, 3, 2, 1), 100, '', shine(t)); paste(c, st, W / 2, 1040)
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('YOUR GOLD FELL LESS.',), 100), W / 2, 380, scale=(1.3 - 0.3 * eo(p1)), alpha=eo(p1 * 1.4))
    k2 = k0 + 1.15
    if t >= k2:
        p2 = prog(t, k2, 0.3)
        paste(c, banner(('BUYING GOLD', 'GOT DEARER.'), 160, gold_words=('DEARER.',)), W / 2, 720, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    flash(c, t, k0 + DURS['kick'] - 0.15)
    qbox(c, t, k0 + 1.6)


FN = {'hook': s_hook, 'record': s_record, 'fed': s_fed, 'y2013': s_2013, 'rupee': s_rupee, 'duty': s_duty, 'you': s_you, 'end': s_end}
YEARS = {'record': 'JAN 2026', 'fed': '2026', 'y2013': '2013', 'rupee': '2026', 'you': '2026'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    sep = 0.8 if name == 'y2013' and t >= cu['y2'] else 0.0
    yr = YEARS.get(name)
    if name == 'record' and t >= cu['r3']: yr = None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'kick': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('hook1b', (-0.05, 'stamp')); add('hook2', (0.0, 'hit'), (0.5, 'tick'))
    add('r1', (0.6, 'tick'), (1.2, 'tick'), (1.8, 'tick')); add('r2', (0.1, 'hit')); add('r3', (0.2, 'hit'))
    add('f1', (0.3, 'tick')); add('f2', (0.6, 'tick'), (0.8, 'rise')); add('f3', (0.6, 'tick'), (0.8, 'hit')); add('f4', (0.0, 'hit'))
    add('f5', (0.0, 'tick'), (0.6, 'stamp')); add('f6', (0.1, 'tick'), (0.7, 'tick')); add('f7', (0.2, 'rise'), (0.9, 'tick'), (1.5, 'tick'))
    add('f8', (0.0, 'whoosh'), (1.4, 'hit'))
    add('y1', (0.05, 'hit'), (1.4, 'tick')); add('y2', (0.4, 'tick')); add('y3', (0.0, 'whoosh'), (1.8, 'stamp'))
    add('y4', (0.3, 'hit')); add('y5', (0.2, 'hit')); add('y6', (0.2, 'tick')); add('y7', (0.4, 'tick'), (1.2, 'rise'))
    add('n1', (0.2, 'tick')); add('n2', (0.6, 'rise')); add('n3', (0.0, 'hit')); add('n4', (0.1, 'hit'))
    add('d1', (-0.3, 'whoosh'), (0.4, 'tick')); add('d2', (0.0, 'tick'), (0.9, 'stamp'), (1.0, 'hit')); add('d3', (0.2, 'tick'), (1.1, 'tick'))
    add('d4', (0.2, 'rise'), (0.3, 'tick')); add('d5', (0.0, 'whoosh'), (0.3, 'rise'))
    add('u1', (0.3, 'hit')); add('u2', (0.3, 'hit')); add('u3', (1.0, 'stamp'))
    add('kick', (0.0, 'hit'), (1.15, 'hit'), (DURS['kick'] - 0.15, 'boom'))
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=33, drop=S_['kick'] - 0.4)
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
