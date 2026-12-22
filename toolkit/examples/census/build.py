"""India is counting you again (22 Dec 2026, 1:30 PM): Census 2027's house-to-house count (UP, Punjab, Goa, Uttarakhand now;
the rest of India 25 Jan-28 Feb), why a census is one moment (00:00, 1 March 2027), the night of 17 Feb 1881, the 2021 count
that never came, and the ration list still capped by the 2011 count (81.35 crore). Illustrated, ~105 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/census'
LINES = json.load(open('/home/claude/tts/census.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('now', ['b1', 'b2', 'b3', 'b4']), ('moment', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('night', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']), ('gap', ['e1', 'e2', 'e3', 'e4']),
          ('ration', ['f1', 'f2', 'f3', 'f4', 'f5']), ('end', ['f6', 'f7', 'k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'India is counting you again. The first time since 2011.',
            'b2': 'Everyone else goes online from January 10.', 'b3': 'Then comes the knock, from January 25.',
            'b4': "40 questions, on a phone. India's first digital census.",
            'c5': 'Born before that midnight? You’re counted.',
            'd1': 'Why one moment? Blame a night in 1881.', 'd2': 'February 17. For the first time, British India counted everyone at once.',
            'd7': 'Still, about 25 crore people were counted.', 'e1': 'After that, India counted every ten years. Until 2021.',
            'e3': 'So the last real count is still 2011.', 'e4': '121 crore people.',
            'f3': 'The food law covers up to 3 in 4 people in villages, and half in cities.',
            'f5': 'So the list stops at about 81 crore people. A 2011 number.', 'f6': 'States have already filled 79 crore of it.',
            'f7': 'In 2020, two economists estimated over 10 crore were left out.'})




@functools.lru_cache(maxsize=2)
def homes_world(width=1500):
    c = sky(width, H).copy()
    for i in range(4):
        cw = 260; c.alpha_composite(cloud(cw, i + 3), (int(120 + i * 360), 300 + (i % 2) * 120))
    c.alpha_composite(buildings_back(width, 420, 6), (0, GROUND - SHOP_H - 380))
    cols = [((240, 214, 176), (176, 72, 52)), ((214, 228, 206), (70, 110, 150)), ((246, 226, 160), (150, 80, 60)), ((226, 206, 226), (120, 90, 140)), ((240, 214, 176), (90, 120, 80))]
    for i, x in enumerate(range(-60, width, 330)):
        hm = house(400, *cols[i % len(cols)]); c.alpha_composite(hm, (x, GROUND - hm.height + 6))
    c.alpha_composite(pole_wires(width, 760), (0, GROUND - SHOP_H - 90))
    c.alpha_composite(road(width, H - GROUND), (0, GROUND))
    return c


HOMES = homes_world()
VILLAGE = village_night()
RATION = street_world(labels=('RATION SHOP', 'KIRANA STORE', 'TEA STALL', 'DAIRY'), seed=14)
OFFICE = city_world(seed=22, label='CENSUS OFFICE')
ROOM = living_room(night=True)
GREEN = (46, 124, 84); BLUE = (40, 64, 120)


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
QROWS = ('Name', 'Age', 'Mobile (if any)', 'Bank accounts', 'Language', 'Work')


def knocking_door(c, t, x, t0s, w=520, shake=12):
    """A house in the foreground that jolts on each knock time in t0s."""
    j = sum(math.sin((t - k) * 60) * shake * (1 - prog(t, k, 0.25)) for k in t0s if k <= t < k + 0.25)
    on_ground(c, house(w, (246, 226, 160), (176, 72, 52)), x + j, dy=6)


def worker_with_phone(c, x, t, h=380, walk=0.0, dy=0):
    bob = abs(math.sin(t * 6)) * 6 * walk
    on_ground(c, worker(h), x, dy=dy - bob)
    paste(c, census_phone(70, ticks=2), x + h * 0.17, GROUND + dy - h * 0.48 - bob, rot=8)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HOMES, x=180, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    knocks = (0.0, 0.35, 1.6, 1.95)
    knocking_door(c, t, 700, knocks)
    worker_with_phone(c, 330 + sh, t)
    if t < cu['a2']:
        paste(c, banner(('INDIA IS', 'COUNTING YOU.'), 160, gold_words=('COUNTING', 'YOU.')), W / 2 + sh, 500, scale=1 + 0.012 * math.sin(t * 5))
        paste(c, bubble('KNOCK KNOCK', 360, 46, 'left'), 820, 860, scale=1 + 0.06 * math.sin(t * 9))
        paste(c, pill('CENSUS 2027 · FIRST COUNT SINCE 2011', 'gold', 38), W / 2, 775)
    else:
        a = cu['a2']
        dim(c, 120 * prog(t, a, 0.3), (30, 22, 12))
        paste(c, banner(('INDIA IS', 'COUNTING YOU.'), 160, gold_words=('COUNTING', 'YOU.')), W / 2, 370, scale=0.5)
        paste(c, calendar_page('CENSUS', '2011', 360), W / 2, 700, scale=1.0 + 0.03 * eo(prog(t, a, 0.5)))
        q = prog(t, a + 0.6, 0.35)
        if q > 0: paste(c, card_text(('15 YEARS AGO',), 460, 70), W / 2, 950, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        pop_in(c, banner(('SO WHAT HAS', 'INDIA RUN ON?'), 100, gold_words=('RUN', 'ON?')), W / 2, 1235, t, a + 0.2, extra=hit_scale(t, a + 1.4))
    src_pill(c, 'Sources: PTI via Deccan Herald (1 Dec 2026); Al Jazeera (1 Apr 2026)', y=1405)


def s_now(c, t, cu):
    if t < cu['b2']:
        x0 = 150 + 220 * eio(t / 6)
        c.alpha_composite(view(HOMES, x=x0, zoom=1.02))
        wx = 160 + 620 * eio(t / 5.6)
        knocking_door(c, t, 780, (3.6, 3.9, 4.2), w=460)
        worker_with_phone(c, wx, t, 360, walk=1.0 if t < 5.4 else 0)
        pin(c, 'UP · PUNJAB · GOA · UTTARAKHAND', 'dark', 44, W / 2, 420, t, 0.5)
        pin(c, 'DOOR TO DOOR: 1 DEC TO 4 JAN', 'gold', 46, W / 2, 520, t, 1.6)
        if t > 3.6: paste(c, bubble('KNOCK KNOCK', 330, 42, 'right'), 620, 820)
        src_pill(c, 'Sources: PTI via Deccan Herald (1 Dec 2026); IANS via Siasat (2 Dec 2026)', y=1405)
        return
    c.alpha_composite(view(ROOM, x=200 + 120 * eio((t - cu['b2']) / 9), zoom=1.03)); dim(c, 60, (30, 26, 40))
    if t < cu['b3']:
        pin(c, 'EVERYONE ELSE', 'dark', 50, W / 2, 400, t, cu['b2'] + 0.1)
        pop_in(c, census_phone(400, 'SELF-ENUMERATION', QROWS[:4], int(min(4, max(0, (t - cu['b2'] - 0.6) * 2.5)))), W / 2, 830, t, cu['b2'] + 0.2)
        pop_in(c, card_text(('ONLINE',), 400, 80, '10 to 24 January'), 760, 1170, t, cu['b2'] + 1.0, rot=-3, extra=hit_scale(t, cu['b2'] + 1.4))
    elif t < cu['b4']:
        b = cu['b3']
        pop_in(c, calendar_page('JAN', '25', 400), 330, 760, t, b + 0.1, rot=-4, extra=hit_scale(t, b + 1.6))
        on_ground(c, worker(400), 780, dy=-60)
        paste(c, bubble('KNOCK KNOCK', 330, 42, 'right'), 700, 560, alpha=eo(prog(t, b + 0.4, 0.3)))
        pin(c, 'AT YOUR DOOR: 25 JAN TO 28 FEB', 'gold', 46, W / 2, 1300, t, b + 1.4)
    else:
        b = cu['b4']; nt = int(min(6, max(0, (t - b) * 3)))
        paste(c, census_phone(400, 'CENSUS 2027', QROWS, nt), 330, 820, rot=-3)
        pop_in(c, card_text(('40', 'QUESTIONS'), 420, 110), 760, 700, t, b + 0.2, extra=hit_scale(t, b + 0.6))
        pin(c, 'FIRST DIGITAL CENSUS', 'dark', 46, 760, 1060, t, b + 1.6)
        pin(c, 'MOBILE, AADHAAR: "IF AVAILABLE"', 'light', 34, W / 2, 1270, t, b + 2.4)
    src_pill(c, 'Sources: PTI via Deccan Herald (1 Dec 2026); IANS via Siasat; Brut (7 Dec 2026)', y=1405)


def crowd(c, t, cx, cy, n_cols=7, n_rows=4, frozen=None, s=86):
    for r_ in range(n_rows):
        for k in range(n_cols):
            i = r_ * n_cols + k; tt = frozen if frozen is not None else t
            dx = math.sin(tt * 2.2 + i * 1.7) * 14; dy = math.cos(tt * 3.1 + i) * 8
            col = [(90, 130, 190), (196, 84, 52), (46, 124, 84), (214, 160, 60), (130, 90, 150)][i % 5]
            paste(c, icon_person(col, s), cx + (k - (n_cols - 1) / 2) * s * 1.12 + dx, cy + (r_ - (n_rows - 1) / 2) * s * 1.45 + dy)


def s_moment(c, t, cu):
    c.alpha_composite(view(HOMES, x=260, zoom=1.04)); dim(c, 150)
    if t < cu['c2']:
        crowd(c, t, W / 2, 960)
        pop_in(c, banner(('THE STRANGE', 'PART'), 120, gold_words=('STRANGE',)), W / 2, 440, t, 0.05)
        src_pill(c, 'Source: PIB, New India Samachar (May 2026)', y=1405); return
    if t < cu['c4']:
        snap = cu['c3'] + 0.5
        frozen = snap if t >= snap else None
        crowd(c, t, W / 2, 860, frozen=frozen)
        if t >= snap:
            overlay(c, lambda d, lay: d.rounded_rectangle([110, 520, 970, 1200], radius=10, outline=(255, 255, 255, 255), width=18))
            pin(c, 'ONE MOMENT', 'gold', 70, W / 2, 1290, t, snap + 0.1)
        flash(c, t, snap, 220)
        if t < cu['c3']: pin(c, 'NOT A MONTH OF COUNTING', 'dark', 48, W / 2, 420, t, cu['c2'] + 0.3)
        else: pin(c, 'A PHOTO', 'dark', 60, W / 2, 420, t, cu['c3'] + 0.1)
        src_pill(c, 'Source: PIB, New India Samachar (May 2026)', y=1405); return
    hr = 11.6 + 0.4 * eo(prog(t, cu['c4'] + 0.3, 2.2)) if t < cu['c6'] else 12.0 + 0.02 * eo(prog(t, cu['c6'] + 0.3, 1.0))
    paste(c, wall_clock(150, hr), 300, 620)
    paste(c, calendar_page('MAR', '1', 300), 760, 620, rot=3)
    pin(c, '00:00, 1 MARCH 2027', 'gold', 54, W / 2, 870, t, cu['c4'] + 1.0)
    pin(c, 'UP, PUNJAB, GOA, UTTARAKHAND: 00:00, 5 JAN', 'light', 30, W / 2, 950, t, cu['c4'] + 2.2)
    if t >= cu['c5']:
        b = cu['c5']
        pop_in(c, card_text(('BORN 11:59 PM, 28 FEB',), 760, 64, None), W / 2 - 40, 1060, t, b + 0.1)
        pop_in(c, tick_img(100, GREEN, True), 930, 1060, t, b + 0.9, extra=hit_scale(t, b + 1.2))
    if t >= cu['c6']:
        b = cu['c6']
        pop_in(c, card_text(('BORN 12:01 AM, 1 MAR',), 760, 64, None), W / 2 - 40, 1215, t, b + 0.1)
        pop_in(c, tick_img(100, RED, False), 930, 1215, t, b + 1.0, extra=hit_scale(t, b + 1.3))
        pin(c, 'NEXT CENSUS', 'red', 40, 760, 1322, t, b + 1.6)
    src_pill(c, 'Sources: PIB, New India Samachar (May 2026); PTI via Deccan Herald', y=1405)


HX = (150, 420, 690, 960)
def s_night(c, t, cu):
    c.alpha_composite(view(VILLAGE, x=150 + 80 * eio(t / 25), zoom=1.03))
    twinkle(c, t, seed=4, n=12, y0=260, y1=800)
    G = 1250
    dark = set()
    if t >= cu['d6'] + 0.4: dark = {1, 3}
    for i, x in enumerate(HX):
        lit = i not in dark and t >= cu['d3'] + 0.3 + 0.25 * i
        num = str(i + 1) if t >= cu['d7'] + 0.5 + 0.3 * i and i not in dark else ''
        on_ground(c, count_house(250, lit, num), x, ground=G + 6)
    if t < cu['d2']:
        pop_in(c, card_text(('17 FEBRUARY', '1881'), 560, 100, 'one night, all of British India'), W / 2, 640, t, 0.1)
    elif t < cu['d3']:
        b = cu['d2']
        pop_in(c, card_text(('EVERYONE', 'AT ONCE'), 520, 100), W / 2, 620, t, b + 1.8, extra=hit_scale(t, b + 2.2))
        pin(c, 'THE FIRST ALL-INDIA COUNT', 'gold', 46, W / 2, 900, t, b + 2.6)
    elif t < cu['d4']:
        b = cu['d3']
        pin(c, 'PUNJAB', 'light', 42, W / 2, 400, t, b)
        pin(c, 'STAY HOME', 'dark', 54, W / 2, 540, t, b + 1.4)
        pin(c, 'STAY AWAKE', 'dark', 54, W / 2, 650, t, b + 2.1)
        pin(c, 'KEEP A LAMP BURNING', 'gold', 54, W / 2, 760, t, b + 2.8)
        on_ground(c, person('man', (196, 170, 120), 1, 300), 560 + 30 * eio((t - b) / 4), ground=G + 40)
        paste(c, diya(80), 600 + 30 * eio((t - b) / 4), G - 120)
    elif t < cu['d7']:
        b = cu['d4']
        if t >= cu['d5']: pop_in(c, bubble('A NEW TAX?', 360, 44, 'left'), 300, 620, t, cu['d5'] + 0.3)
        if t >= cu['d5'] + 1.7: pop_in(c, bubble('THE ARMY?', 340, 44, 'right'), 780, 760, t, cu['d5'] + 1.8)
        if t < cu['d5']: pop_in(c, qmark(200, (255, 230, 170)), W / 2, 680, t, b + 0.1)
        if t >= cu['d5'] + 2.4:
            fx = 820 - 200 * eio((t - cu['d5'] - 2.4) / 1.4)
            on_ground(c, person('woman', (170, 70, 70), 1, 290), fx, ground=G + 40)
            on_ground(c, person('man', (90, 130, 190), 2, 170), fx + 70, ground=G + 40)
        if t >= cu['d6']:
            d6 = cu['d6']; wx = 430 - 380 * eio((t - d6) / 2.0)
            for j in range(3): on_ground(c, person(['elder', 'woman', 'man'][j], [(240, 240, 230), (150, 90, 140), (100, 110, 90)][j], j % 3, 270 - 40 * (j == 2)), wx - 90 * j, ground=G + 40)
            fstamp(c, 'EMPTIED', W / 2, 440, t, d6 + 1.0, 100, RED, rot=-6)
    else:
        b = cu['d7']
        pop_in(c, card_text(('ABOUT 25 CRORE', 'COUNTED'), 640, 90, '253,891,821 people'), W / 2, 620, t, b + 0.3, extra=hit_scale(t, b + 1.6))
    src_pill(c, 'Source: ThePrint (29 Jul 2026), from the 1881 census reports', y=1405)


YEARS = ['1881', '1891', '1901', '1911', '1921', '1931', '1941', '1951', '1961', '1971', '1981', '1991', '2001', '2011']
def s_gap(c, t, cu):
    c.alpha_composite(view(OFFICE, x=220, zoom=1.03)); dim(c, 90)
    if t < cu['e2']:
        k = int(min(len(YEARS) - 1, max(0, (t - 0.3) / 2.3 * len(YEARS))))
        yr = YEARS[k] if t < cu['e1'] + 2.6 else '2021'
        paste(c, calendar_page('CENSUS', yr, 420), W / 2, 760, rot=math.sin(t * 9) * 2 * (t < 2.6))
        pin(c, 'EVERY 10 YEARS', 'dark', 52, W / 2, 1110, t, 0.3)
        if t >= cu['e1'] + 2.6: pop_in(c, qmark(170), 760, 640, t, cu['e1'] + 2.7)
    elif t < cu['e3']:
        b = cu['e2']
        paste(c, calendar_page('CENSUS', '2021', 420), W / 2, 760)
        fstamp(c, 'POSTPONED', W / 2, 780, t, b + 0.2, 100, RED, rot=-8)
        pin(c, 'COVID', 'red', 52, W / 2, 1110, t, b + 0.3)
        if t >= b + 1.2:
            yy = 2022 + int(min(4, (t - b - 1.2) * 4))
            pin(c, f'{yy}: STILL WAITING', 'dark', 46, W / 2, 1200, t, b + 1.2)
    else:
        b = cu['e3']
        paste(c, calendar_page('CENSUS', '2011', 420), W / 2, 700, scale=1 + 0.03 * eo(prog(t, b, 0.5)))
        pin(c, 'THE LAST REAL COUNT', 'gold', 52, W / 2, 970, t, b + 0.3)
        if t >= cu['e4']: pop_in(c, card_text(('121 CRORE',), 560, 120, 'Census 2011'), W / 2, 1215, t, cu['e4'] + 0.1, extra=hit_scale(t, cu['e4'] + 1.4))
    src_pill(c, 'Sources: Al Jazeera (1 Apr 2026); Outlook Business; Census 2011', y=1405)


def sacks_queue(c, t, n=4, grey_from=99, sx=60):
    on_ground(c, sugar_sack('WHEAT', 220), 300 + sx, dy=0); on_ground(c, sugar_sack('RICE', 220), 520 + sx, dy=0)
    for i in range(n):
        g = i >= grey_from
        kind = ['woman', 'elder', 'man', 'woman', 'man'][i % 5]
        col = [(170, 70, 70), (240, 240, 230), (90, 130, 190), (214, 160, 60), (100, 140, 100)][i % 5]
        if g: col = (150, 150, 150)
        im = person(kind, col, i % 3, 300)
        on_ground(c, im, 700 + i * 120 + math.sin(t * 2 + i) * 4, alpha=0.55 if g else 1.0)


def s_ration(c, t, cu):
    c.alpha_composite(view(RATION, x=30 + 80 * eio(t / 20), zoom=1.03))
    if t < cu['f3']:
        sacks_queue(c, t)
        if t < cu['f2']: pop_in(c, banner(('WHERE IT', 'STILL BITES'), 120, gold_words=('BITES',)), W / 2, 560, t, 0.1)
        else: pin(c, 'THE RATION LIST', 'gold', 70, W / 2, 520, t, cu['f2'] + 0.05)
        src_pill(c, 'Source: Business Standard (5 Aug 2026)', y=1405); return
    dim(c, 160)
    if t < cu['f4']:
        b = cu['f3']
        pop_in(c, donut_card(75, 'VILLAGES', eo(prog(t, b + 0.8, 1.0)), 440, GREEN), 300, 820, t, b + 0.3)
        pop_in(c, donut_card(50, 'CITIES', eo(prog(t, b + 2.8, 1.0)), 440, BLUE), 780, 820, t, b + 2.5)
        pin(c, 'UP TO', 'dark', 48, W / 2, 470, t, b + 0.2)
    elif t < cu['f5']:
        b = cu['f4']
        pop_in(c, clipboard('WHO GETS RATION?', ('Up to 75% in villages', 'Up to 50% in cities', 'Counted on: CENSUS 2011'), eo(prog(t, b + 0.2, 1.6)), 760, ts=1.7), W / 2, 820, t, b)
        if t > b + 1.6: fstamp(c, '2011', 780, 1100, t, b + 1.7, 90, RED, rot=-8)
    else:
        b = cu['f5']
        pop_in(c, card_text(('81.35 CRORE',), 640, 130, 'the most the list can hold'), W / 2, 700, t, b + 0.15, extra=hit_scale(t, b + 1.3))
        fstamp(c, 'LIMIT', W / 2, 960, t, b + 1.5, 90, RED, rot=-6)
        pin(c, 'WORKED OUT ON 2011', 'gold', 50, W / 2, 1120, t, b + 2.6)
    src_pill(c, "Source: Business Standard (5 Aug 2026), minister's reply in Parliament", y=1405)


def s_end(c, t, cu):
    k0 = cu['k1']
    if t < k0 - 0.2:
        c.alpha_composite(view(RATION, x=110, zoom=1.03))
        if t < cu['f7']:
            dim(c, 150)
            f = 0.972 * eo(prog(t, 0.4, 1.8))
            pop_in(c, cap_bar(900, f, '81.35 CRORE LIMIT', f'{79.08 * f / 0.972:.2f} CRORE' if f > 0.3 else '', 'THE RATION LIST'), W / 2, 700, t, 0.05)
            pin(c, 'IDENTIFIED BY 8 JULY 2026', 'dark', 40, W / 2, 920, t, 1.6)
            src_pill(c, 'Source: Business Standard (5 Aug 2026)', y=1405); return
        b = cu['f7']
        sacks_queue(c, t, n=4, grey_from=2)
        pop_in(c, card_text(('10 CRORE+', 'LEFT OUT'), 560, 100, 'an estimate, 2020'), W / 2, 640, t, b + 1.8, extra=hit_scale(t, b + 2.4))
        pin(c, 'REETIKA KHERA & JEAN DRÈZE', 'dark', 40, W / 2, 900, t, b + 0.6)
        src_pill(c, 'Source: Deccan Herald (4 Feb 2024), citing Khera & Drèze (2020)', y=1405); return
    c.alpha_composite(view(HOMES, x=260, zoom=1.04)); dim(c, 70, (20, 22, 32))
    worker_with_phone(c, 220, t, 360)
    kick = k0 + 1.75
    p1 = prog(t, k0, 0.3); p2 = prog(t, kick, 0.25); m = eo(p2)
    paste(c, banner(('INDIA GREW', 'FOR 15 YEARS.'), 140, gold_words=('15',)), W / 2, 560 - 170 * m, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.3 * m), alpha=eo(p1 * 1.4))
    if p2 > 0: paste(c, banner(('THE LIMIT', "DIDN'T."), 190, gold_words=("DIDN'T.",)), W / 2, 850, scale=1.6 - 0.6 * eo(p2), alpha=eo(p2 * 1.5))
    flash(c, t, kick)
    qb = prog(t, kick + 0.2, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Has the census knocked on your door?', 40, (255, 255, 255)), (36, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 98)); paste(c, box, W / 2, 1298, alpha=eo(qb))


FN = {'hook': s_hook, 'now': s_now, 'moment': s_moment, 'night': s_night, 'gap': s_gap, 'ration': s_ration, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name == 'night': yr, sep = '1881', 0.75
    if name == 'gap' and t < cu['e2']: yr = None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit'), (0.35, 'tick'), (1.6, 'tick'), (1.95, 'tick')]; add('a2', (0.2, 'stamp'), (1.4, 'hit'))
    add('b1', (0.5, 'tick'), (1.6, 'tick'), (3.6, 'tick'), (3.9, 'tick'), (4.2, 'tick')); add('b2', (0.2, 'tick'), (1.4, 'hit'))
    add('b3', (0.4, 'tick'), (0.7, 'tick'), (1.6, 'hit')); add('b4', (0.6, 'hit'), (1.6, 'tick'))
    add('c1', (0.05, 'stamp')); add('c2', (0.3, 'tick')); add('c3', (0.5, 'boom')); add('c4', (1.0, 'tick'), (2.2, 'tick'))
    add('c5', (1.2, 'hit')); add('c6', (1.3, 'stamp'))
    add('d1', (0.1, 'whoosh')); add('d2', (2.2, 'hit')); add('d3', (1.4, 'tick'), (2.1, 'tick'), (2.8, 'tick')); add('d5', (0.3, 'tick'), (1.8, 'tick'))
    add('d6', (1.0, 'stamp')); add('d7', (1.6, 'hit'))
    add('e1', (0.3, 'tick'), (2.7, 'hit')); add('e2', (0.2, 'stamp')); add('e3', (0.3, 'tick')); add('e4', (1.4, 'hit'))
    add('f1', (0.1, 'stamp')); add('f2', (0.05, 'tick')); add('f3', (0.3, 'tick'), (2.5, 'tick')); add('f4', (1.7, 'stamp'))
    add('f5', (1.3, 'hit'), (1.6, 'stamp')); add('f6', (0.4, 'rise'), (1.6, 'tick')); add('f7', (0.6, 'tick'), (2.4, 'hit'))
    add('k1', (0, 'hit'), (1.75, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=97, drop=S_['k1'] - 0.4)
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
