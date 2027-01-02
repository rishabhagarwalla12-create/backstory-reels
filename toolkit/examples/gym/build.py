"""Paying not to go to the gym (2 Jan 2027, 1:30 PM). DellaVigna & Malmendier, 'Paying Not to Go to the Gym', American Economic
Review 96(3), June 2006: 7,752 members of three New England health clubs over three years (Apr 1997 to Feb 2001); monthly fee over
$70 ($70-85 at clubs 1-2); members attend 4.3 times a month, pay more than $17 per expected visit vs $10 with a 10-visit pass ($100);
80% of monthly members would have been better off paying per visit; ~$600 forgone per membership (of ~$1,400 paid); 2.31 full
months from last attendance to cancelling, $187 paid after the last visit; forecast 9.50 visits a month vs 4.17 actual; leading
explanation: overconfidence about future self-control. Deccan Herald, 8 Jan 2020 (Bengaluru): 'registrations see a 50 per cent
surge in the month of January'; Gympik's CEO: '50 per cent of those who joined in January, drop out by February, another 20 per cent
in March'.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/gym'
LINES = json.load(open('/home/claude/tts/gym.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('study', ['b1', 'b2', 'b3']), ('prices', ['c1', 'c2', 'c3', 'c4']),
          ('records', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']), ('quit', ['e1', 'e2', 'e3', 'e4']),
          ('india', ['f1', 'f2', 'f3', 'f4', 'f5']), ('why', ['g1', 'g2', 'g3', 'g4']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': '1997. Three gyms in New England, in America.', 'b3': '7,752 members.', 'c2': '$70 or more a month. Come as often as you like.',
            'c3': 'Or a 10-visit pass for $100. $10 a visit.', 'd2': 'Monthly members go about 4 times a month.', 'd3': 'So every visit costs them more than $17.',
            'd4': 'The pass would have charged $10.', 'd5': '8 in 10 would have saved money paying per visit.', 'd6': 'On average, about $600 over a membership.',
            'e4': "About $187, for a gym they'd already left.", 'f2': 'In 2020, gyms in Bengaluru said', 'f5': 'Another 1 in 5, by March.',
            'g3': '9.5 times a month, they said.', 'g4': "The gyms' records said about 4."})
BLUE, GREEN, NAVY = (58, 78, 160), (36, 130, 80), (40, 56, 110)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
CREAM = (252, 248, 236); GREY = (150, 156, 170)
GYM = gym_world(sign='')
OLD = gym_world(sign='', seed=143, sepia_=True)
TOWN = street_world(('HEALTH CLUB', 'DINER', 'HARDWARE', 'BAKERY', 'BOOKS'), seed=19, backdrop='hills')
BLR = gym_world(sign='', seed=147, night=True)
SRC_P = 'DellaVigna & Malmendier, American Economic Review, 2006'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def dim(c, a=150, col=(16, 16, 28)): overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=col + (a,)))
def mills(c, t, xs=(300, 800), run=False, ppl=()):
    for i, x in enumerate(xs):
        on_ground(c, treadmill(500, round(((t * 1.2) if run else 0) % 1, 2)), x)
        if i < len(ppl) and ppl[i]: on_ground(c, person(ppl[i], COLS[i % 6], i, 300), x + 30, dy=-58 + walk_y(t + i * 0.4, 3.2, 6))


@functools.lru_cache(maxsize=32)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    tb = text_img(big, 'anton', 150 * 2, col)
    if tb.width > (w - 60) * 2: tb = tb.resize((int((w - 60) * 2), int(tb.height * (w - 60) * 2 / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w - tb.width / 2), int(2 * 128 - tb.height / 2)))
    p.text(small, w / 2, 236, 38, WHITE); return p.img()


@functools.lru_cache(maxsize=32)
def people_row(n=10, hot=0, gone=0, w=940, hot_col=GOLD):
    """n people in a row: the first `hot` in gold; the last `gone` fade to dashed ghosts."""
    out = Image.new('RGBA', (w, 200), (0, 0, 0, 0))
    for i in range(n):
        ic = icon_person(hot_col if i < hot else GREY, 80)
        if i >= n - gone: a = np.array(ic); a[..., 3] = (a[..., 3] * 0.22).astype(np.uint8); ic = Image.fromarray(a)
        out.alpha_composite(ic, (int(w / n * (i + 0.5) - ic.width / 2), 200 - ic.height - 6))
    return out


@functools.lru_cache(maxsize=32)
def bar_pair(a, b, la, lb, va, vb, top, w=900, h=560, ca=RED, cb=GREEN, title=''):
    """Two labelled columns on a white card (values va, vb out of `top`)."""
    p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=4, r=22)
    if title: p.text(title, w / 2, 48, 38, INK)
    base = h - 90; maxh = h - (260 if title else 130)
    for i, (v, lab, s, col) in enumerate(((va, la, a, ca), (vb, lb, b, cb))):
        if v <= 0: continue
        cx = w * (0.3 + 0.4 * i); bh = maxh * v / top
        p.rect([cx - 110, base - bh, cx + 110, base], col, lw=4, r=10)
        p.text(s, cx, base - bh - 40, 60, INK); p.text(lab, cx, base + 44, 32, (90, 90, 96))
    p.line([(40, base), (w - 40, base)], INK, 4); return p.img()


@functools.lru_cache(maxsize=16)
def split_bar(total, part, lab_total, lab_part, p_=1.0, w=940):
    """A paid-in-total bar with the wasted part in red growing from the right (p_ 0-1)."""
    h = 300; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=4, r=22)
    x0, x1, y0, y1 = 50, w - 50, 110, 190; p.rect([x0, y0, x1, y1], (90, 130, 190), lw=4, r=14)
    fx = x1 - (x1 - x0) * (part / total) * p_
    if p_ > 0: p.rect([fx, y0, x1, y1], RED, lw=4, r=14)
    p.text(lab_total, (x0 + x1) / 2, 60, 40, INK)
    if p_ > 0.5: p.text(lab_part, w / 2, 240, 40, RED)
    return p.img()


@functools.lru_cache(maxsize=32)
def visit_month(n=4, w=620, title='ONE MONTH', month='JAN'):
    """A month grid of 30 days with `n` visit ticks."""
    h = int(w * 0.92); p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], CREAM, lw=5, r=20); p.rect([4, 4, w - 4, 96], (196, 52, 44), lw=5, r=20); p.rect([8, 60, w - 8, 96], (196, 52, 44), ol=None)
    p.text(title, w / 2, 52, 44)
    cw = (w - 60) / 7; days = (3, 11, 18, 26, 7, 22, 14, 29, 5)[:n]
    for d in range(30):
        cx = 30 + cw * (d % 7 + 0.5); cy = 140 + (d // 7) * (h - 170) / 5 + 40
        p.rect([cx - cw / 2 + 5, cy - 36, cx + cw / 2 - 5, cy + 36], (255, 255, 255) if d not in days else (214, 240, 218), lw=2, r=8)
        p.text(str(d + 1), cx, cy, 30, INK if d not in days else GREEN)
        if d in days: p.line([(cx - 22, cy + 4), (cx - 6, cy + 20), (cx + 24, cy - 18)], GREEN, 9)
    return p.img()


def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    ask = cu['a2']; c.alpha_composite(view(GYM, x=210, zoom=1.0 + 0.014 * t)); mills(c, t, (290, 790))
    dim(c, 50)
    sh = math.sin(t * 34) * 8 * (1 - prog(t, 0, 0.5)) + 2.5 * math.sin(t * 6)
    paste(c, member_card(560), W / 2 + sh, 930, scale=hit_scale(t, 0, 0.3) * (1 + 0.012 * t), rot=-4 + swing(t, 1.5, 3))
    if t < ask:
        paste(c, banner(('STOP GOING?', 'SAME FEE.'), 150, gold_words=('SAME', 'FEE.')), W / 2, 500, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
        if t >= 1.0: pin(c, 'YOUR GYM GETS PAID EITHER WAY', 'light', 40, W / 2, 1210, t, 1.0)
    else:
        paste(c, banner(('STOP GOING?', 'SAME FEE.'), 104, gold_words=('SAME', 'FEE.')), W / 2, 430, alpha=0.95)
        pin(c, 'SO WHY DO MEMBERS PAY MORE?', 'red', 50, W / 2, 640, t, ask + 0.1)


def s_study(c, t, cu):
    k2, k3 = cu['b2'], cu['b3']
    c.alpha_composite(view(TOWN, x=150 + 10 * t))
    for i in range(3): on_ground(c, person(('man', 'woman', 'man')[i], COLS[i], i, 300), -60 + i * 420 + (t * 22) % 420, dy=44 + walk_y(t + i * 0.3))
    c.paste(sepia(c, 0.75))
    if t < k2:
        pin(c, 'NEW ENGLAND, USA', 'gold', 56, W / 2, 440, t, 0.5); pin(c, 'THREE HEALTH CLUBS', 'light', 46, W / 2, 560, t, 1.4); return
    dim(c, 120)
    if t < k3:
        pin(c, 'TWO ECONOMISTS', 'light', 48, W / 2, 440, t, k2 + 0.05)
        pop_in(c, clipboard('DOOR RECORDS', ('MEMBER 0001  IN 6:10 PM', 'MEMBER 0002  IN 7:02 AM', 'MEMBER 0003  IN 5:45 PM', 'EVERY VISIT, 3 YEARS'), p=clamp((t - k2 - 0.3) / 2.5), w=760, ts=1.35), W / 2, 860, t, k2 + 0.2)
        src(c, SRC_P + '; rows are examples', t, k2); return
    pop_in(c, num_card('7,752', 'MEMBERS, OVER THREE YEARS', 860), W / 2, 700, t, k3 + 0.05, extra=hit_scale(t, k3 + 0.4))
    src(c, SRC_P, t, k3)


def s_prices(c, t, cu):
    k2, k3, k4 = cu['c2'], cu['c3'], cu['c4']
    c.alpha_composite(sepia(view(OLD, x=240 + 6 * t), 0.5)); mills(c, t, (300, 800))
    q = prog(t, 0.1, 1.6); on_ground(c, person('man', (90, 130, 190), 1, 330), 1180 - 540 * eo(q), dy=-60 + walk_y(t) * (1 - q))
    dim(c, 70)
    hotA, hotB = (k2 <= t < k3) or t >= k4, k3 <= t < k4
    pop_in(c, price_board('MONTHLY', '$70+', 'COME AS OFTEN AS YOU LIKE', 440, hotA), 290, 560, t, 0.5, extra=hit_scale(t, k2 + 0.1) if t < k3 else 1)
    pop_in(c, price_board('PAY PER VISIT', '$10', '10-VISIT PASS: $100', 440, hotB), 790, 560, t, 0.9, extra=hit_scale(t, k3 + 0.1) if k3 <= t < k4 else 1)
    if t >= k4: fstamp(c, 'SOUNDS SMART', 290, 880, t, k4 + 0.5, 64, GREEN, rot=-5)
    src(c, SRC_P, t, 0.5)


def s_records(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'd{i}'] for i in range(2, 7))
    c.alpha_composite(sepia(view(OLD, x=300 + 5 * t), 0.5)); mills(c, t, (300, 800)); dim(c, 150)
    if t < k2:
        pop_in(c, banner(('THEN THE', 'RECORDS'), 150, gold_words=('RECORDS',)), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1)); return
    if t < k3:
        q = prog(t, k2 + 0.2, 1.6); n = int(round(4 * q))
        pop_in(c, visit_month(n, 640, 'A MONTHLY MEMBER'), W / 2, 780, t, k2 + 0.05)
        pin(c, '~4.3 VISITS A MONTH', 'gold', 56, W / 2, 400, t, k2 + 1.4)
        src(c, SRC_P, t, k2); return
    if t < k4:
        pin(c, '$70+ A MONTH', 'light', 50, W / 2, 420, t, k3 + 0.05); pin(c, '4.3 VISITS', 'light', 50, W / 2, 540, t, k3 + 0.5)
        pop_in(c, price_tag('$17+', 520, sub='PER VISIT'), W / 2, 860, t, k3 + 1.0, extra=hit_scale(t, k3 + 1.3), rot=swing(t, 3))
        src(c, SRC_P, t, k3); return
    if t < k5:
        pop_in(c, bar_pair('$17+', '$10', 'MONTHLY PLAN', '10-VISIT PASS', 17.3, 10, 18, title='WHAT EACH VISIT COST'), W / 2, 800, t, k4 + 0.05)
        src(c, SRC_P, t, k4); return
    if t < k6:
        q = prog(t, k5 + 0.3, 1.6); hot = int(round(8 * q))
        pop_in(c, people_row(10, hot, 0, hot_col=RED), W / 2, 760, t, k5 + 0.05)
        pin(c, '8 IN 10 OVERPAID', 'red', 60, W / 2, 480, t, k5 + 1.6)
        pin(c, 'VS PAYING PER VISIT', 'light', 42, W / 2, 1000, t, k5 + 1.9)
        src(c, SRC_P, t, k5); return
    pop_in(c, split_bar(1400, 600, 'PAID: ABOUT $1,400', 'ABOUT $600 TOO MUCH', clamp((t - k6 - 0.3) / 1.2)), W / 2, 760, t, k6 + 0.05)
    pin(c, 'PER MEMBERSHIP, ON AVERAGE', 'light', 42, W / 2, 1010, t, k6 + 0.8)
    src(c, SRC_P, t, k6)


def s_quit(c, t, cu):
    k2, k3, k4 = cu['e2'], cu['e3'], cu['e4']
    c.alpha_composite(sepia(view(OLD, x=360 + 5 * t), 0.5)); mills(c, t, (300, 800))
    if t < k2:
        dim(c, 90); pop_in(c, banner(('STRANGER',), 170, gold_words=('STRANGER',)), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1)); return
    dim(c, 130)
    if t < k3:
        pin(c, 'NOBODY ON THE TREADMILL', 'light', 46, W / 2, 440, t, k2 + 0.05)
        paste(c, bank_card(340), W / 2, 760, rot=swing(t, 2))
        for i in range(3):
            q = prog(t, k2 + 0.4 + i * 0.5, 0.8)
            if q > 0: paste(c, pill('-$70', 'red', 54), W / 2 + 190, 700 - 160 * eo(q), alpha=1 - q)
        pin(c, 'THE FEE KEEPS GOING', 'red', 50, W / 2, 1040, t, k2 + 1.0); return
    if t < k4:
        pin(c, 'LAST VISIT', 'light', 46, 280, 460, t, k3 + 0.05); pin(c, 'CANCELLED', 'red', 46, 800, 460, t, k3 + 2.0)
        q = prog(t, k3 + 0.5, 2.2)
        for i in range(3):
            a = clamp(q * 3 - i)
            if a > 0: paste(c, calendar_page(('MONTH 1', 'MONTH 2', 'MONTH 3')[i], ('1', '2', '3')[i], 260, crossed=int(30 * min(1, a)) if i < 2 else 9), 240 + i * 300, 780, alpha=eo(a), rot=(-4, 2, 5)[i])
        pin(c, '2.31 MONTHS, ON AVERAGE', 'gold', 52, W / 2, 1110, t, k3 + 2.6)
        src(c, SRC_P, t, k3); return
    pop_in(c, num_card('$187', 'PAID AFTER THE LAST VISIT', 860), W / 2, 700, t, k4 + 0.05, extra=hit_scale(t, k4 + 0.4))
    pop_in(c, member_card(440, sub='STILL ACTIVE'), W / 2, 1050, t, k4 + 1.0, rot=-3)
    src(c, SRC_P, t, k4)


def s_india(c, t, cu):
    k2, k3, k4, k5 = (cu[f'f{i}'] for i in range(2, 6))
    c.alpha_composite(view(BLR, x=200 + 8 * t))
    busy = t < k4
    mills(c, t, (300, 800), run=busy, ppl=('woman', 'man') if busy else (None, None))
    if busy:
        for i in range(3): on_ground(c, person(('man', 'woman', 'elder')[i], COLS[(i + 2) % 6], i + 3, 290), 150 + i * 390 + 40 * math.sin(t + i), dy=60)
    if t < k2:
        dim(c, 60); pin(c, 'YOUR JANUARY', 'gold', 60, W / 2, 450, t, 0.05); return
    dim(c, 120)
    if t < k4:
        pin(c, 'BENGALURU, JANUARY 2020', 'light', 48, W / 2, 440, t, k2 + 0.05)
        if t >= k3: pop_in(c, num_card('UP TO +50%', 'NEW SIGN-UPS IN JANUARY', 860), W / 2, 740, t, k3 + 0.05, extra=hit_scale(t, k3 + 0.5))
        src(c, 'gyms quoted in Deccan Herald, 8 Jan 2020', t, k2); return
    gone = 5 if t < k5 else 7
    q = prog(t, k4 + 0.6, 1.0) if t < k5 else prog(t, k5 + 0.3, 0.8)
    g = (0 if t < k5 else 5) + int(round((5 if t < k5 else 2) * q))
    pin(c, "JANUARY'S JOINERS", 'light', 46, W / 2, 440, t, k4 + 0.05)
    pop_in(c, people_row(10, 10, g, hot_col=GOLD), W / 2, 700, t, k4 + 0.05)
    pin(c, 'HALF GONE BY FEBRUARY', 'red', 50, W / 2, 900, t, k4 + 1.4)
    if t >= k5: pin(c, '+1 IN 5 BY MARCH', 'red', 50, W / 2, 1010, t, k5 + 0.5)
    src(c, "Gympik's founder, in Deccan Herald, 8 Jan 2020", t, k4)


def s_why(c, t, cu):
    k2, k3, k4 = cu['g2'], cu['g3'], cu['g4']
    c.alpha_composite(view(GYM, x=260 + 6 * t)); mills(c, t, (300, 800))
    if t < k2:
        dim(c, 100); pop_in(c, banner(('WHY DO WE', 'OVERPAY?'), 150, gold_words=('OVERPAY?',)), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1)); return
    dim(c, 150)
    if t < k3:
        pop_in(c, clipboard('SURVEY', ('HOW OFTEN WILL YOU GO', 'TO THE GYM EACH MONTH?', '__ TIMES'), p=clamp((t - k2 - 0.2) / 1.8), w=760, ts=1.5), W / 2, 800, t, k2 + 0.05)
        src(c, SRC_P, t, k2); return
    va = 9.5; vb = 4.17 if t >= k4 + 0.3 else 0
    pop_in(c, bar_pair('9.5', '~4', 'THEY SAID', 'THEY WENT', va, vb, 10, ca=GOLD, cb=RED, title='VISITS A MONTH'), W / 2, 800, t, k3 + 0.05)
    if t >= k4 + 1.0: fstamp(c, 'LESS THAN HALF', W / 2, 1150, t, k4 + 1.0, 80, RED)
    src(c, SRC_P + ': forecast 9.50, actual 4.17', t, k3)


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.48; z = k + d - 0.5
    c.alpha_composite(view(GYM, x=220)); mills(c, t, (300, 800)); dim(c, 150)
    paste(c, member_card(360), W / 2, 1120, alpha=0.95, rot=-4)
    q = prog(t, k, 0.3); paste(c, banner(("YOU DON'T PAY", 'FOR THE GYM.'), 96, gold_words=()), W / 2, 420, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('YOU PAY FOR', 'THE PLAN.'), 150, gold_words=('PLAN.',)), W / 2, 790, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Did you join a gym this week?', t, z + 0.2)


FN = {'hook': s_hook, 'study': s_study, 'prices': s_prices, 'records': s_records, 'quit': s_quit, 'india': s_india, 'why': s_why, 'end': s_end}
YEARS = {'study': '1997', 'prices': '1997', 'records': '1997-2001', 'quit': '1997-2001', 'india': '2020'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    c = scene_frame(c, gt, T.total, year=YEARS.get(name), sepia_amt=0)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit')); a('a2', (0.1, 'hit'))
    a('b1', (0.5, 'tick'), (1.4, 'tick')); a('b2', (0.05, 'tick'), (0.6, 'tick'), (1.2, 'tick'), (1.8, 'tick')); a('b3', (0.05, 'hit'))
    a('c1', (0.5, 'tick'), (0.9, 'tick')); a('c2', (0.1, 'hit')); a('c3', (0.1, 'hit')); a('c4', (0.5, 'stamp'))
    a('d1', (0.05, 'hit')); a('d2', (0.6, 'tick'), (1.0, 'tick'), (1.4, 'tick'), (1.8, 'tick')); a('d3', (0.05, 'tick'), (0.5, 'tick'), (1.0, 'hit'))
    a('d4', (0.05, 'whoosh')); a('d5', (0.5, 'tick'), (0.9, 'tick'), (1.3, 'tick'), (1.6, 'hit')); a('d6', (0.3, 'whoosh'), (1.2, 'hit'))
    a('e1', (0.05, 'hit')); a('e2', (0.4, 'tick'), (0.9, 'tick'), (1.4, 'tick')); a('e3', (0.5, 'tick'), (1.2, 'tick'), (1.9, 'tick'), (2.6, 'hit')); a('e4', (0.05, 'hit'))
    a('f1', (0.05, 'hit')); a('f2', (0.05, 'tick')); a('f3', (0.05, 'hit')); a('f4', (0.6, 'whoosh'), (1.4, 'tick')); a('f5', (0.3, 'whoosh'), (0.5, 'tick'))
    a('g1', (0.05, 'hit')); a('g2', (0.05, 'tick'), (0.6, 'tick')); a('g3', (0.05, 'hit')); a('g4', (0.3, 'hit'), (1.0, 'stamp'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.48, 'hit'), (DURS['i1'] - 0.5, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=109, drop=S_['i1'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    PARTS = f'{D}/parts'
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':
        for n, ks in SCENES:
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            sheet('cue_' + n, [x for k in ks for x in (T.start[k] + DURS[k] * 0.45, T.start[k] + DURS[k] - 0.05)])
    elif mode == 'scene':
        os.makedirs(PARTS, exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{PARTS}/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
