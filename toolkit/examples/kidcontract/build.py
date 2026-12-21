"""Too young to sign (21 Dec 2026, 7 PM): Vaibhav Sooryavanshi can open for India tomorrow (1st T20I v Sri Lanka, Rajkot),
but Indian law won't let a 15-year-old sign a contract. Section 11 of the Contract Act; Mohori Bibee v Dharmodas Ghose
(Privy Council, 1903: a minor's contract is void); the child-labour law's exception for sport; the ICC's minimum age of 15;
a guardian signs, for the child's good. Illustrated, ~90 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/kidcontract'
LINES = json.load(open('/home/claude/tts/kidcontract.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('rise', ['b1', 'b2', 'b3', 'b4']), ('law', ['c1', 'c2', 'c2b', 'c3']),
          ('case', ['d1', 'd2', 'd3', 'd4', 'd5']), ('ruling', ['d6', 'd7', 'd8']),
          ('today', ['e1', 'e2', 'e3', 'e4', 'e5']), ('end', ['h1', 'h2', 'k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': 'November 2024. The IPL auction.', 'b2': 'A 13-year-old from Bihar goes for ₹1.1 crore.',
            'b3': 'At 14, he hits the youngest hundred in IPL history. In 35 balls.',
            'b4': "And this July, at 15, he became India's youngest ever player.",
            'c2': 'Indian law says you must be 18 to sign a contract.', 'c2b': 'Section 11 of the Contract Act, from 1872.',
            'd1': 'Calcutta. 1895.', 'd3': 'He mortgages his property to a moneylender, for a ₹20,000 loan.',
            'e2': 'And the child labour law? It bans work under 14.', 'e4': 'Cricket drew its own line in 2020. 15, to play for a country.',
            'e5': 'He cleared it by 99 days.', 'h1': "So who signs? The law's answer: a parent or guardian, for the child."})

NIGHT = stadium_world(night=True, seed=47, screen='IND v SL')
DAY = stadium_world(seed=41, screen='IPL')
DEBUT = stadium_world(night=True, seed=52, screen='INDIA')
HALL = auction_hall(seed=81)
COURT = city_world(seed=21, label='HIGH COURT')
OLDST = street_world(labels=('CLOTH', 'SWEETS', 'BOOKS', 'GRAIN', 'TEA'), seed=9)
PRIVY = city_world(seed=24, label='PRIVY COUNCIL')
TOWN = street_world(seed=3)
INK2 = (30, 50, 120); GREEN = (46, 124, 84)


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
@functools.lru_cache(maxsize=16)
def contract(title='PLAYER CONTRACT', left='PLAYER', right='TEAM', s0=0.0, s1=1.0, w=520):
    return treaty_doc(w, title, left, right, (round(s0, 2), round(s1, 2)))
@functools.lru_cache(maxsize=4)
def qmark(size=150, col=RED): return text_img('?', 'anton', size, col)
@functools.lru_cache(maxsize=8)
def bubble(s, w=520, size=40): return speech(s, w, size)


def pen_at(c, x, y, t, wobble=1.0, w=240):
    """The fountain pen with its nib at (x, y), hovering and shaking."""
    dx = math.sin(t * 9) * 8 * wobble; dy = math.cos(t * 7) * 6 * wobble
    paste(c, fountain_pen(w), x + w * 0.42 + dx, y - w * 0.3 + dy)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, x=200, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    on_ground(c, batter(440, raise_=0), 210 + sh, dy=40 - abs(math.sin(t * 4)) * 8)
    if t < cu['a2']:
        paste(c, banner(('TOO YOUNG', 'TO SIGN.'), 170, gold_words=('SIGN.',)), W / 2 + sh, 520, scale=1 + 0.012 * math.sin(t * 5))
        paste(c, contract(s0=0, s1=1, w=400), 700, 1085, scale=1 + 0.02 * math.sin(t * 3), rot=-4)
        pen_at(c, 560, 1236, t, 1.6)
        paste(c, pill('INDIA v SRI LANKA · TUE, 7 PM', 'gold', 40), W / 2, 800, alpha=1)
    else:
        dim(c, 100 * prog(t, cu['a2'], 0.3), (30, 22, 12))
        paste(c, banner(('TOO YOUNG', 'TO SIGN.'), 170, gold_words=('SIGN.',)), W / 2, 380, scale=0.5)
        paste(c, contract(s0=0, s1=1, w=480), W / 2, 760, scale=1.0 + 0.03 * eo(prog(t, cu['a2'], 0.5)))
        q = prog(t, cu['a2'] + 0.5, 0.35)
        if q > 0: paste(c, qmark(170), 438, 900, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        pop_in(c, banner(('SO WHO', 'SIGNED?'), 110, gold_words=('SIGNED?',)), W / 2, 1210, t, cu['a2'] + 0.1, extra=hit_scale(t, cu['a2'] + 0.6))
    src_pill(c, 'Sources: ICC (4 Dec 2026); Outlook India (21 Dec 2026)', y=1405)


def s_rise(c, t, cu):
    if t < cu['b3']:
        c.alpha_composite(view(HALL, x=200 + 120 * eio(t / 8), zoom=1.02))
        if t < cu['b2']: paste(c, led('NOV 2024', 'IPL AUCTION', size=170), 540, 555)
        else:
            q = prog(t, cu['b2'] + 2.4, 0.3)
            paste(c, led('₹1.1 CR', 'SOLD · AGE 13', size=190), 540, 555, scale=1 + 0.12 * math.sin(min(1, q) * math.pi))
        ppl, tab = team_table('JAIPUR', (232, 76, 140), w=440)
        on_ground(c, ppl, 300, dy=-120)
        up = eo(prog(t, cu['b2'] + 1.0, 0.4)) if t >= cu['b2'] else 0
        paste(c, paddle('BID', 150, (232, 76, 140)), 380, 1060 - 120 * up, rot=-8)
        on_ground(c, tab, 300)
        p2, t2 = team_table('DELHI', (40, 90, 170), w=440, grey=t >= cu['b2'] + 2.4)
        on_ground(c, p2, 800, dy=-120); on_ground(c, t2, 800)
        if t >= cu['b2']: pin(c, 'AGE 13', 'red', 52, 860, 860, t, cu['b2'] + 0.8)
        src_pill(c, 'Source: Wikipedia, "Vaibhav Sooryavanshi" (Dec 2026)', y=1405)
        return
    if t < cu['b4']:
        c.alpha_composite(view(DAY, x=150 + 150 * eio((t - cu['b3']) / 6), zoom=1.03))
        r = eo(prog(t, cu['b3'] + 1.2, 0.6))
        on_ground(c, batter(470, raise_=r), 300, dy=40)
        pop_in(c, card_text(('YOUNGEST', 'IPL 100'), 560, 100, 'age 14 · 28 April 2025'), 720, 560, t, cu['b3'] + 0.6)
        if t >= cu['b3'] + 3.0: pop_in(c, card_text(('35 BALLS',), 420, 80), 720, 860, t, cu['b3'] + 3.1, extra=hit_scale(t, cu['b3'] + 3.5))
        src_pill(c, 'Source: Wikipedia, "Vaibhav Sooryavanshi" (Dec 2026)', y=1405)
        return
    c.alpha_composite(view(DEBUT, x=250, zoom=1.0 + 0.04 * (t - cu['b4']) / 4))
    on_ground(c, batter(470), 300 + 30 * eio((t - cu['b4']) / 3), dy=40)
    paste(c, flag('india', 220), 760, 480 + 6 * math.sin(t * 3))
    pop_in(c, card_text(('INDIA DEBUT',), 560, 90, 'July 2026 · age 15'), 720, 720, t, cu['b4'] + 0.6)
    pop_in(c, seal_badge(300, 'YOUNGEST', 'EVER'), 760, 1030, t, cu['b4'] + 2.6, extra=hit_scale(t, cu['b4'] + 3.0))
    src_pill(c, 'Source: Wikipedia, "Vaibhav Sooryavanshi" (Dec 2026)', y=1405)


def s_law(c, t, cu):
    c.alpha_composite(view(COURT, x=210 + 60 * eio(t / 12), zoom=1.0 + 0.04 * t / 12))
    if t < cu['c2']:
        dim(c, 60 * prog(t, 0.0, 0.4), (30, 22, 12))
        paste(c, contract('CONTRACT', 'YOU', 'THEM', 0, 0, 480), W / 2, 830, rot=3 * math.sin(t * 2))
        pin(c, 'THE TWIST', 'red', 64, W / 2, 470, t, 0.2)
        return
    dim(c, 120, (250, 246, 236))
    if t < cu['c3']:
        pop_in(c, card_text(('18',), 460, 260, 'the age to sign a contract'), W / 2, 680, t, cu['c2'] + 1.3, extra=hit_scale(t, cu['c2'] + 1.8))
        pin(c, 'INDIAN LAW', 'dark', 52, W / 2, 400, t, cu['c2'] + 0.2)
        if t >= cu['c2b']:
            pop_in(c, card_text(('INDIAN CONTRACT ACT, 1872',), 800, 64, 'Section 11: who can make a contract'), W / 2, 1110, t, cu['c2b'] + 0.1)
        src_pill(c, 'Sources: Indian Contract Act, s.11; Indian Majority Act, 1875 (via iPleaders)', y=1405)
        return
    s0 = eo(prog(t, cu['c3'] + 1.2, 1.0))
    paste(c, contract('CONTRACT', 'AGE 13', 'ADULT', s0, 1, 520), W / 2, 820)
    pin(c, 'A CHILD SIGNS?', 'red', 60, W / 2, 400, t, cu['c3'] + 0.2)
    if s0 > 0 and s0 < 1: pen_at(c, W / 2 - 210 + 180 * s0, 1150, t, 0.4)
    q = prog(t, cu['c3'] + 2.2, 0.35)
    if q > 0: paste(c, qmark(170), W / 2 + 330, 640, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=8)


def s_case(c, t, cu):
    c.alpha_composite(view(OLDST, x=100 + 260 * eio(t / 16), zoom=1.02))
    if t < cu['d3'] + 2.4 or t >= cu['d5']: pin(c, 'CALCUTTA', 'light', 50, W / 2, 330, t, 0.15)
    walk = 0 if t < cu['d2'] else eo(prog(t, cu['d2'], 1.6))
    if t < cu['d5']:
        on_ground(c, person('man', (200, 170, 120), 1, 430), 200 + 120 * walk, dy=abs(math.sin(t * 6)) * 6 * (walk < 1))
        if t >= cu['d2']: pin(c, 'DHARMODAS GHOSE', 'dark', 40, 330, 880, t, cu['d2'] + 0.8)
        if t >= cu['d3']:
            on_ground(c, person('elder', (150, 110, 70), 2, 440), 800)
            pin(c, 'MONEYLENDER', 'light', 38, 800, 880, t, cu['d3'] + 0.6)
            pop_in(c, house(240), 560, 640, t, cu['d3'] + 0.3)
            if t >= cu['d3'] + 1.6: fstamp(c, 'MORTGAGED', 560, 660, t, cu['d3'] + 1.6, 50, RED, rot=-8)
            pop_in(c, card_text(('₹20,000',), 420, 110, 'the loan'), 560, 420, t, cu['d3'] + 2.6, extra=hit_scale(t, cu['d3'] + 3.0))
        if t >= cu['d4']:
            on_ground(c, person('office', (120, 110, 100), 0, 380), 990)
            pop_in(c, bubble("He's under age.", 420, 40), 820, 790, t, cu['d4'] + 0.3)
            pin(c, "THE LENDER'S AGENT", 'red', 34, 880, 1250, t, cu['d4'] + 0.6)
    else:
        go = eo(prog(t, cu['d5'], 1.6))
        on_ground(c, person('woman', (170, 70, 70), 1, 400), 260 + 300 * go, dy=abs(math.sin(t * 6)) * 6 * (go < 1))
        on_ground(c, person('man', (200, 170, 120), 1, 430), 420 + 300 * go, dy=abs(math.sin(t * 6 + 1)) * 6 * (go < 1))
        pin(c, 'TO COURT', 'dark', 60, W / 2, 620, t, cu['d5'] + 0.4)
        pop_in(c, gavel(220), W / 2, 760, t, cu['d5'] + 0.9)
    src_pill(c, 'Sources: Wikipedia, "Mohori Bibee v Dharmodas Ghose"; SCC Online (Jun 2026)', y=1405)


def s_ruling(c, t, cu):
    c.alpha_composite(view(PRIVY, x=200, zoom=1.0 + 0.05 * t / 10))
    if t < cu['d7']:
        on_ground(c, judge(360), 760)
        pin(c, 'LONDON', 'light', 50, W / 2, 330, t, 0.2)
        pop_in(c, loan_doc(300, 'MORTGAGE'), 330, 860, t, 0.6, rot=-5)
        return
    dim(c, 130, (40, 30, 20))
    paste(c, loan_doc(380, 'MORTGAGE'), W / 2, 800, rot=-4)
    if t < cu['d8']:
        fstamp(c, 'VOID', W / 2, 800, t, cu['d7'] + 1.9, 170, RED, rot=-10)
        pop_in(c, banner(('FROM', 'DAY ONE.'), 120, gold_words=('DAY', 'ONE.')), W / 2, 1210, t, cu['d7'] + 2.6)
        flash(c, t, cu['d7'] + 1.9)
        pin(c, 'NOT WEAK.', 'light', 56, W / 2, 400, t, cu['d7'] + 0.5)
    else:
        fstamp(c, 'VOID', W / 2, 800, t, -1, 170, RED, rot=-10)
        pop_in(c, card_text(('₹20,000 BACK?',), 640, 100), W / 2, 420, t, cu['d8'] + 0.4)
        q = prog(t, cu['d8'] + 1.4, 0.3)
        if q > 0: paste(c, card_text(('NO.',), 320, 140, None, RED), W / 2, 1200, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
    src_pill(c, 'Source: Privy Council, 1903, via Wikipedia and SCC Online', y=1405)


def s_today(c, t, cu):
    if t < cu['e2']:
        c.alpha_composite(view(COURT, x=260, zoom=1.03)); dim(c, 80, (250, 246, 236))
        paste(c, loan_doc(300, 'MORTGAGE'), W / 2, 760, rot=-4); fstamp(c, 'VOID', W / 2, 760, t, -1, 130, RED, rot=-10)
        pin(c, 'SINCE 1903', 'gold', 60, W / 2, 1110, t, 0.2)
        pin(c, 'STILL THE LAW', 'dark', 56, W / 2, 1210, t, 0.6)
        src_pill(c, 'Source: SCC Online (Jun 2026)', y=1405)
        return
    if t < cu['e4']:
        c.alpha_composite(view(TOWN if t < cu['e3'] else DAY, x=200 + 80 * eio((t - cu['e2']) / 5), zoom=1.02))
        if t < cu['e3']:
            on_ground(c, factory(340), 760)
            on_ground(c, person('man', (90, 130, 190), 0, 330), 300)
            pop_in(c, card_text(('NO WORK', 'UNDER 14'), 560, 100, 'Child and Adolescent Labour Act'), W / 2, 620, t, cu['e2'] + 1.4)
            if t >= cu['e2'] + 2.0: fstamp(c, 'BANNED', 300, 1000, t, cu['e2'] + 2.0, 70, RED, rot=-8)
        else:
            on_ground(c, batter(450, raise_=eo(prog(t, cu['e3'] + 0.6, 0.5))), 300, dy=40)
            pop_in(c, card_text(('EXCEPT', 'SPORT'), 520, 110, 'section 3(2)(b)', GREEN), 720, 640, t, cu['e3'] + 0.7, extra=hit_scale(t, cu['e3'] + 1.1))
        src_pill(c, 'Source: Child and Adolescent Labour Act, 1986, s.3 (labour.gov.in)', y=1405)
        return
    c.alpha_composite(view(DEBUT, x=200 + 100 * eio((t - cu['e4']) / 8), zoom=1.03))
    on_ground(c, batter(440), 260, dy=40)
    pop_in(c, card_text(('15',), 400, 230, 'ICC minimum age, since Nov 2020'), 700, 640, t, cu['e4'] + 2.6, extra=hit_scale(t, cu['e4'] + 3.0))
    if t >= cu['e5']:
        pop_in(c, card_text(('+ 99 DAYS',), 520, 110, 'his age at debut: 15 yrs, 99 days'), 700, 1040, t, cu['e5'] + 0.9, extra=hit_scale(t, cu['e5'] + 1.3))
    src_pill(c, 'Sources: ICC via ETV Bharat (Nov 2020); Wikipedia', y=1405)


def s_end(c, t, cu):
    k0 = cu['k1']
    if t < k0 - 0.2:
        c.alpha_composite(view(HALL, x=300, zoom=1.03)); dim(c, 110, (250, 246, 236))
        s0 = eo(prog(t, 1.6, 1.4))
        paste(c, contract('PLAYER CONTRACT', 'GUARDIAN', 'TEAM', s0, 1, 520), 620, 800)
        if 0 < s0 < 1: pen_at(c, 620 - 210 + 180 * s0, 1130, t, 0.4)
        on_ground(c, person('woman', (170, 70, 70), 1, 420), 190, dy=-40)
        pin(c, 'PARENT OR GUARDIAN', 'dark', 50, W / 2, 380, t, 0.9)
        if t >= cu['h2']:
            pop_in(c, card_text(("ONLY FOR THE", "CHILD'S GOOD"), 720, 90), W / 2, 1210, t, cu['h2'] + 1.7, extra=hit_scale(t, cu['h2'] + 2.1))
        src_pill(c, 'Sources: iPleaders (Sri Kakulam Subrahmanyam, 1948); IPRMENTLAW', y=1405)
        return
    c.alpha_composite(view(NIGHT, x=200, zoom=1.04)); dim(c, 70, (20, 22, 32))
    on_ground(c, batter(400, raise_=1), 200, dy=40)
    kick = k0 + 1.45
    p1 = prog(t, k0, 0.3); p2 = prog(t, kick, 0.25); m = eo(p2)
    paste(c, banner(('HE CAN SIGN', 'AUTOGRAPHS.'), 150, gold_words=('AUTOGRAPHS.',)), W / 2, 560 - 170 * m, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.3 * m), alpha=eo(p1 * 1.4))
    if p2 > 0: paste(c, banner(('NOT', 'CONTRACTS.'), 190, gold_words=('CONTRACTS.',)), W / 2, 850, scale=1.6 - 0.6 * eo(p2), alpha=eo(p2 * 1.5))
    flash(c, t, kick)
    qb = prog(t, kick + 0.2, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('What were you doing at 15?', 46, (255, 255, 255)), (40, 24))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98)); paste(c, box, W / 2, 1298, alpha=eo(qb))


FN = {'hook': s_hook, 'rise': s_rise, 'law': s_law, 'case': s_case, 'ruling': s_ruling, 'today': s_today, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name == 'rise': yr = '2024' if t < cu['b3'] else ('2025' if t < cu['b4'] else '2026')
    if name == 'case': yr, sep = '1895', 0.8
    if name == 'ruling': yr, sep = '1903', 0.8
    if name == 'today' and t >= cu['e4']: yr = '2020'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a1', (2.2, 'tick')); add('a2', (0.1, 'stamp'), (0.5, 'hit'))
    add('b1', (0.3, 'tick')); add('b2', (1.0, 'tick'), (2.4, 'hit')); add('b3', (0.6, 'tick'), (1.2, 'rise'), (3.1, 'hit')); add('b4', (0.6, 'tick'), (2.6, 'hit'))
    add('c1', (0.2, 'stamp')); add('c2', (1.3, 'hit')); add('c2b', (0.1, 'tick')); add('c3', (1.2, 'tick'), (2.2, 'hit'))
    add('d1', (0.15, 'tick')); add('d2', (0.8, 'tick')); add('d3', (0.3, 'tick'), (1.6, 'stamp'), (2.6, 'hit')); add('d4', (0.3, 'tick')); add('d5', (0.4, 'tick'), (0.9, 'hit'))
    add('d6', (0.6, 'tick')); add('d7', (1.9, 'stamp'), (2.6, 'hit')); add('d8', (0.4, 'tick'), (1.4, 'hit'))
    add('e1', (0.2, 'tick')); add('e2', (1.4, 'tick'), (2.0, 'stamp')); add('e3', (0.7, 'hit')); add('e4', (2.6, 'hit')); add('e5', (0.9, 'hit'))
    add('h1', (0.9, 'tick'), (1.6, 'rise')); add('h2', (1.7, 'hit')); add('k1', (0, 'hit'), (1.45, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=91, drop=S_['k1'] - 0.4)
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
