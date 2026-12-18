"""Rohit's 400 sixes reel (18 Dec 2026, 7 PM): two sixes from a first in one-day cricket. In 2012 he made 168 runs
all year; on 23 Jan 2013 Dhoni asked him to open in Mohali, in the spot Ajinkya Rahane had just lost. Why opening
means more sixes (two fielders outside the circle for ten overs, fifty overs to bat). Illustrated, 90-150 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/rohit400'
LINES = json.load(open('/home/claude/tts/rohit400.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('record', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']), ('y2012', ['c1', 'c2', 'c3', 'c4']),
          ('mohali', ['d1', 'd2', 'd3', 'd4', 'd5']), ('field', ['e1', 'e2', 'e3', 'e4', 'e5']), ('sixes', ['f1', 'f2', 'f3', 'f4']),
          ('peaks', ['g1', 'g2', 'g3', 'g4', 'g5']), ('end', ['h1', 'h2', 'k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': '400 sixes in one-day internationals.', 'b3': "Rohit's on 398.", 'b4': 'Second place? Shahid Afridi, 351.',
            'b5': "Rohit's 39. And on Wednesday, he hit 11 in one innings.", 'c2': 'Rohit bats in the middle order. He plays 14 matches.',
            'c3': '168 runs. All year.', 'c4': 'Batting down there, he averages just 31.',
            'd4': '"I want you to open the innings," he says. You play the cut and the pull well.', 'd5': 'Rohit makes 83. With just one six.',
            'e2': 'In the first 10 overs, only 2 fielders can stand outside this circle.', 'e4': "By the last 10 overs, it's up to 5.",
            'e5': "And an opener can bat all 50 overs. A number 6 gets what's left.", 'f2': 'Batting lower down: 28. About one every 3 matches.',
            'f3': 'As an opener: around 370.', 'f4': "That's nearly 2 a match.", 'g1': 'November 2013. Against Australia, he makes 209.',
            'g2': 'With 16 sixes. A world record at the time.', 'g3': "A year later, Sri Lanka drop his catch when he's on 4.",
            'g4': 'He goes on to make 264.', 'g5': 'Their whole team makes 251.'})

NIGHT = stadium_world(night=True, seed=47, screen='398 SIXES')
DAY = stadium_world(seed=41, screen='SAT, 2 PM')
OLD = stadium_world(seed=49, screen='2012')
MOH = stadium_world(seed=44, screen='MOHALI')
BLR = stadium_world(night=True, seed=52, screen='BENGALURU')
EDEN = stadium_world(night=True, seed=58, screen='KOLKATA')
PLAIN = stadium_world(seed=61)
BLUE = (40, 90, 170); LANKA = (20, 40, 110)
KICK = 1.62   # "It started when..." starts here inside k1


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
@functools.lru_cache(maxsize=8)
def token(name='ROHIT', w=300, col=BLUE):
    p = Pen(w, 60); p.rect([3, 3, w - 3, 57], col, ol=(12, 12, 16), lw=4, r=14); p.text(name, w / 2, 30, 34); return p.img()
@functools.lru_cache(maxsize=4)
def bubble(lines, w=430, size=44):
    h = 50 + len(lines) * 62; p = Pen(w, h + 46); p.rect([3, 3, w - 3, h], (255, 255, 255), lw=4, r=30)
    p.poly([(w * .68, h - 4), (w * .86, h - 4), (w * .84, h + 42)], (255, 255, 255), lw=4); p.d.rectangle([(w * .68 + 5) * S, (h - 12) * S, (w * .86 - 5) * S, (h - 4) * S], fill=(255, 255, 255, 255))
    for k, l in enumerate(lines): p.text(l, w / 2, 56 + k * 62, size, INK)
    return p.img()
@functools.lru_cache(maxsize=4)
def legend(items, w=900):
    p = Pen(w, 74); p.rect([3, 3, w - 3, 71], (20, 22, 32, 236), ol=GOLD, lw=3, r=30); seg = (w - 40) / len(items)
    for k, (lab, col) in enumerate(items):
        x = 30 + k * seg; p.ell([x, 22, x + 30, 52], col, lw=2); p.text(lab, x + 30 + (seg - 50) / 2, 37, 30, (255, 255, 255))
    return p.img()
@functools.lru_cache(maxsize=16)
def scoreboard(team, score, sub, col, w=760):
    p = Pen(w, 190); p.rect([3, 3, w - 3, 187], (20, 22, 32, 240), ol=GOLD, lw=4, r=24); p.rect([3, 3, 40, 187], col, lw=0, r=0)
    im = p.img(); im.alpha_composite(ptext(team, 42, (230, 226, 214)), (70, 26))
    sc = text_img(score, 'anton', 120, GOLD); im.alpha_composite(sc, (w - sc.width - 40, int(95 - sc.height / 2)))
    im.alpha_composite(ptext(sub, 32, (200, 196, 186)), (70, 112)); return im


def fly(c, t, t0, x0, y0, x1, y1, peak, dur=1.3, size=150, grow=0.5):
    """A six seen from the side: the ball climbs out of the ground, spinning, with a fading trail."""
    q = (t - t0) / dur
    if q < 0 or q > 1: return
    def pos(u): return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - peak * 4 * u * (1 - u)
    for k in range(1, 7):
        u = q - k * 0.035
        if u > 0: paste(c, white_ball(size), *pos(u), scale=(0.5 + grow * u) * (1 - k * 0.09), alpha=0.32 - k * 0.045)
    paste(c, white_ball(size), *pos(q), scale=0.5 + grow * q, rot=-t * 500)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, x=210, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    on_ground(c, batter(470, raise_=1), 240 + sh, dy=50 - abs(math.sin(t * 5)) * 10)
    if t < cu['a2']:
        for k in range(4): fly(c, t, -1.0 + k * 1.3, 380, 985, 1060, 380, -190, dur=1.4, size=230, grow=0.6)
    if t < cu['a2']:
        paste(c, banner(('ROHIT IS', '2 SIXES', 'AWAY.'), 150, gold_words=('2', 'SIXES')), W / 2 + sh, 560, scale=1 + 0.012 * math.sin(t * 5))
    else:
        dim(c, 90 * prog(t, cu['a2'], 0.3), (30, 22, 12))
        paste(c, banner(('ROHIT IS', '2 SIXES', 'AWAY.'), 150, gold_words=('2', 'SIXES')), W / 2, 420, scale=0.5)
        pop_in(c, card_text(('168 RUNS',), 760, 190, 'Rohit, one-day internationals, all of 2012'), W / 2, 800, t, cu['a2'] + 1.5, extra=hit_scale(t, cu['a2'] + 2.1))
        pin(c, '2012', 'gold', 64, W / 2, 610, t, cu['a2'] + 0.3)
        if t >= cu['a3']: pop_in(c, banner(('SO WHAT', 'CHANGED?'), 130, gold_words=('CHANGED',)), W / 2, 1165, t, cu['a3'] + 0.1, extra=hit_scale(t, cu['a3'] + 0.5))
    src_pill(c, 'Sources: NewsBytes (16 Dec 2026); Sportskeeda', alpha=eo(prog(t, cu['a2'] + 1.5, 0.3)), y=1395)


def s_record(c, t, cu):
    c.alpha_composite(view(PLAIN if cu['b5'] <= t < cu['b6'] else DAY, x=120 + 200 * eio(t / 20), zoom=1.02))
    if t < cu['b5']:
        dim(c, 110, (250, 246, 236))
        n = 0 if t < cu['b1'] + 0.1 else int(398 * eio(prog(t, cu['b1'] + 0.1, cu['b3'] - cu['b1'] + 0.6)))
        glow = 1 if t >= cu['b3'] + 0.9 and (t * 2.4) % 1 < 0.62 else 0
        paste(c, six_grid(n, title='ONE-DAY INTERNATIONAL SIXES', glow=glow), W / 2, 690)
        if t < cu['b4']:
            pop_in(c, banner((f'{n} / 400',), 130, gold_words=('400',)), W / 2, 1130, t, cu['b1'] + 0.5, extra=hit_scale(t, cu['b3'] + 0.8))
            pin(c, 'NOBODY HAS EVER REACHED 400', 'red', 44, W / 2, 1300, t, cu['b2'] + 0.3)
        else:
            pop_in(c, card_text(('ROHIT 398',), 440, 100, '1st'), 290, 1170, t, cu['b4'])
            pop_in(c, card_text(('AFRIDI 351',), 440, 100, '2nd'), 790, 1170, t, cu['b4'] + 0.9, extra=hit_scale(t, cu['b4'] + 1.4))
        src_pill(c, 'Sources: NewsBytes & TelecomAsia Sport (16 Dec 2026); Afridi: SportsAdda (Oct 2026)', alpha=eo(prog(t, cu['b3'], 0.3)), y=1395)
    elif t < cu['b6']:
        dt = t - cu['b5']; up = 1 if dt > 1.3 else 0
        on_ground(c, batter(520, raise_=up), 270, dy=60 - (abs(math.sin(t * 5)) * 12 if up else 0))
        if dt < 1.45: pin(c, 'AGE 39', 'dark', 72, 700, 640, t, cu['b5'] + 0.3)
        for k in range(11): fly(c, t, cu['b5'] + 1.45 + k * 0.2, 380, 900, 1120, 560 - (k % 4) * 60, 130 + (k % 3) * 50, dur=0.95, size=120)
        if dt > 1.3:
            m = min(11, int((dt - 1.45) / 0.17) + 1) if dt > 1.45 else 0
            pop_in(c, card_text((f'{m} SIXES',), 520, 130, '179 off 122 balls, Bengaluru, 16 Dec'), 740, 1080, t, cu['b5'] + 1.3, extra=hit_scale(t, cu['b5'] + 3.2))
        src_pill(c, 'Source: AP via Times Argus (16 Dec 2026)', alpha=eo(prog(t, cu['b5'], 0.3)), y=1395)
    else:
        dim(c, 60, (20, 22, 32))
        pop_in(c, match_tile('SAT 19 DEC', '2 PM · AHMEDABAD', 720, hot=True), W / 2, 660, t, cu['b6'] + 0.1, extra=hit_scale(t, cu['b6'] + 1.0))
        pin(c, 'INDIA 1 – 1 SRI LANKA', 'light', 56, W / 2, 960, t, cu['b6'] + 1.6)
        pop_in(c, banner(('THE DECIDER',), 130, gold_words=('DECIDER',)), W / 2, 1150, t, cu['b6'] + 2.5, extra=hit_scale(t, cu['b6'] + 2.9))
        src_pill(c, 'Source: CricTracker (18 Dec 2026)', alpha=eo(prog(t, cu['b6'], 0.3)), y=1395)


CY = 800
def s_2012(c, t, cu):
    c.alpha_composite(view(OLD, x=300 - 160 * eio(t / 14), zoom=1.03))
    if t < cu['c2']:
        months = (('DEC', '2016'), ('DEC', '2015'), ('DEC', '2014'), ('DEC', '2013'), ('DEC', '2012'))
        i = min(4, int(max(0, t - 0.2) / 0.3)); fl = min(1, ((t - 0.2) % 0.3) / 0.3) if i < 4 else 1
        paste(c, calendar_page(*months[i], 520), W / 2, 800, scale=1 + 0.05 * (1 - eo(fl * 3)), rot=-2 + 4 * (1 - eo(fl * 3)))
        return
    dim(c, 70, (250, 246, 236))
    pop_in(c, order_card(hot=(4, 5, 6, 7)), 300, CY, t, cu['c2'])
    q = prog(t, cu['c2'] + 0.3, 0.5)
    if q > 0:
        seq = (5, 6, 4, 7, 5, 6, 7, 4, 6, 5, 6, 5); u = (t - cu['c2'] - 0.3) / 1.1; i = int(u); sl = seq[i % 12] + (seq[(i + 1) % 12] - seq[i % 12]) * eio((u - i - 0.7) / 0.3)
        paste(c, token(), 320 - 400 * (1 - eo(q)), order_y(sl, CY))
    pin(c, 'MIDDLE ORDER', 'gold', 42, 800, 560, t, cu['c2'] + 0.7)
    if t < cu['c3']: pop_in(c, card_text(('14', 'MATCHES'), 380, 110), 800, 820, t, cu['c2'] + 2.0)
    elif t < cu['c4']: pop_in(c, card_text(('168', 'RUNS'), 380, 130, 'all of 2012'), 800, 840, t, cu['c3'] + 0.2, extra=hit_scale(t, cu['c3'] + 0.9))
    else: pop_in(c, card_text(('31', 'AVERAGE'), 380, 130, '82 matches down the order'), 800, 840, t, cu['c4'] + 0.5, extra=hit_scale(t, cu['c4'] + 2.0))
    on_ground(c, batter(260), 800, dy=20)
    src_pill(c, 'Source: Sportskeeda (career middle-order average as of Jan 2017)' if t >= cu['c4'] else 'Source: Sportskeeda', alpha=eo(prog(t, cu['c2'] + 2, 0.3)), y=1395)


def s_mohali(c, t, cu):
    c.alpha_composite(view(MOH, x=120 + 200 * eio(t / 20), zoom=1.03))
    if t < cu['d2']:
        pin(c, 'INDIA v ENGLAND · 4TH ODI', 'light', 50, W / 2, 660, t, cu['d1'] + 2.4)
        pop_in(c, card_text(('23 JANUARY 2013',), 720, 110, 'Mohali'), W / 2, 860, t, cu['d1'] + 0.5)
        on_ground(c, batter(330), 250 - 260 * (1 - eo(prog(t, 0.2, 0.9))), dy=30)
        on_ground(c, batter(330, shirt=(196, 52, 44), skin=0), 830 + 320 * (1 - eo(prog(t, 2.6, 0.7))), dy=30)
        src_pill(c, 'Sources: BCCI; PTI via Business Standard (23 Jan 2013)', alpha=eo(prog(t, 1, 0.3)), y=1395); return
    dim(c, 50, (250, 246, 236))
    if t < cu['d5']:
        free = t < cu['d4'] + 1.0
        paste(c, order_card(hot=(2,), hot_label='FREE' if free else ''), 300, CY, scale=0.6 + 0.4 * back(prog(t, cu['d2'], 0.35)))
        if free:
            y = order_y(2, CY); g = 0.5 + 0.5 * math.sin(t * 8)
            overlay(c, lambda d, lay: d.rounded_rectangle([84, y - 34, 516, y + 34], radius=16, outline=(214, 64, 52, int(120 + 135 * g)), width=8))
        mv = eio(prog(t, cu['d4'] + 0.5, 1.0)); paste(c, token(), 320, order_y(6 - 4 * mv, CY), scale=1 + 0.12 * math.sin(mv * math.pi))
        if t >= cu['d3'] - 0.1:
            q = eo(prog(t, cu['d3'], 1.3))
            on_ground(c, person('man', shirt=BLUE, skin=1, h=330), 1180 - 200 * q, dy=20 + (walk_y(t, 3, 10) if q < 1 else 0))
            on_ground(c, batter(330), 680, dy=20)
            pin(c, 'DHONI', 'dark', 34, 975, 975, t, cu['d3'] + 1.0); pin(c, 'ROHIT', 'dark', 34, 680, 975, t, cu['d3'] + 0.3)
        if t >= cu['d4']:
            one = t < cu['d4'] + 2.05
            ls = ('"I want you', 'to open', 'the innings."') if one else ('"You can play', 'both cut and pull', 'shot well."')
            pop_in(c, bubble(ls), 785, 700, t, cu['d4'] if one else cu['d4'] + 2.05, dur=0.3)
        if t < cu['d3']: fstamp(c, 'REMEMBER THIS', 780, 620, t, cu['d2'] + 1.55, 66, RED, rot=-5)
        src_pill(c, 'Source: Rohit, quoted by PTI via Gulf News & Asian Age (Jan 2017)', alpha=eo(prog(t, cu['d3'], 0.3)), y=1395)
    else:
        on_ground(c, batter(480, raise_=1), 260, dy=50 - abs(math.sin(t * 5)) * 10)
        pop_in(c, card_text(('83',), 440, 230, 'off 93 balls, as an opener'), 740, 660, t, cu['d5'] + 0.3, extra=hit_scale(t, cu['d5'] + 0.9))
        pin(c, 'JUST 1 SIX', 'gold', 60, 740, 900, t, cu['d5'] + 1.6); fly(c, t, cu['d5'] + 1.7, 380, 960, 1150, 420, 160, dur=1.3, size=170)
        src_pill(c, 'Sources: ESPNcricinfo; 100MB Sports', alpha=eo(prog(t, cu['d5'], 0.3)), y=1395)


FX, FY = 540, 760
def s_field(c, t, cu):
    c.alpha_composite(view(PLAIN, x=210, zoom=1.02)); dim(c, 175, (34, 62, 46))
    if t < cu['e5']:
        sp = eio(prog(t, cu['e4'] + 0.2, 1.1)); field_top(c, FX, FY, sp, t)
        if t < cu['e2']: pop_in(c, banner(('WHY OPEN?',), 130, gold_words=('OPEN',)), W / 2, 760, t, cu['e1'] + 0.3)
        if cu['e2'] <= t < cu['e3']:
            pin(c, 'OVERS 1 TO 10', 'light', 50, W / 2, 300, t, cu['e2'])
            pin(c, 'OUTSIDE THE CIRCLE: 2', 'red', 54, W / 2, 1280, t, cu['e2'] + 1.4)
            for k, (x, y) in enumerate(((-250, -270), (318, -170))):
                q = prog(t, cu['e2'] + 1.5 + k * 0.35, 0.4)
                if q > 0: overlay(c, lambda d, lay: d.ellipse([FX + x - 52, FY + y - 52, FX + x + 52, FY + y + 52], outline=(255, 226, 120, int(255 * q)), width=8))
        if cu['e3'] <= t < cu['e4']:
            pin(c, 'OVERS 1 TO 10', 'light', 50, W / 2, 300, t, cu['e2'])
            for k, (x, y) in enumerate(((230, 400), (-230, 400), (0, 440))):
                q = (t - cu['e3'] - 0.2 - k * 0.8) / 1.0
                if q > 0: lofted(c, FX, FY - 66, FX + x, FY + y, q)
                if q > 1: pin(c, 'SIX' if k < 2 else 'SIX', 'gold', 46, FX + x, FY + y - 10, t, cu['e3'] + 1.2 + k * 0.8)
        if t >= cu['e4']:
            pin(c, 'OVERS 41 TO 50', 'light', 50, W / 2, 300, t, cu['e4']); pin(c, 'OUTSIDE THE CIRCLE: UP TO 5', 'red', 54, W / 2, 1280, t, cu['e4'] + 0.9)
        src_pill(c, 'ODI fielding rules, maximum outside the 30-yard circle (Wikipedia). Positions are an example', alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)
    else:
        e = cu['e5']; pin(c, 'A 50-OVER INNINGS', 'light', 50, W / 2, 400, t, e)
        a = int(50 * eio(prog(t, e + 0.3, 1.8))); b = int(12 * eio(prog(t, e + 2.9, 0.8)))
        pop_in(c, overs_bar('OPENER: CAN BAT ALL 50 OVERS', 0, a), W / 2, 620, t, e + 0.1)
        pop_in(c, overs_bar("NUMBER 6: GETS WHAT'S LEFT", 38, 38 + b, col=(120, 160, 214)), W / 2, 820, t, e + 2.5)
        on_ground(c, batter(400, raise_=1 if t < e + 2.4 else 0), 320, dy=20 - (abs(math.sin(t * 5)) * 10 if t < e + 2.4 else 0))
        on_ground(c, batter(400), 770, dy=20, alpha=eo(prog(t, e + 2.4, 0.4)))
        src_pill(c, 'Number 6 bar is an illustration: it depends on when wickets fall', alpha=eo(prog(t, e + 2.5, 0.3)), y=1395)


def s_sixes(c, t, cu):
    c.alpha_composite(view(NIGHT, x=120 + 200 * eio(t / 14), zoom=1.02)); dim(c, 80, (20, 22, 32))
    if t < cu['f2']: n = 398; sp = None
    elif t < cu['f3']: n = int(28 * eio(prog(t, cu['f2'] + 0.2, 1.1))); sp = 28
    else: n = 28 + int(370 * eio(prog(t, cu['f3'] + 0.1, 1.9))); sp = 28
    paste(c, six_grid(n, total=398 if t >= cu['f2'] else 400, split=sp, title="ROHIT'S ODI SIXES"), W / 2, 615)
    if t >= cu['f2']:
        pop_in(c, legend((('LOWER DOWN', (120, 160, 214)), ('OPENING', GOLD))), W / 2, 995, t, cu['f2'] + 0.1)
        pop_in(c, card_text(('28',), 420, 120, '1 every 3 matches'), 290, 1200, t, cu['f2'] + 0.8, extra=hit_scale(t, cu['f2'] + 1.2))
    if t >= cu['f3']:
        pop_in(c, card_text(('AROUND 370',), 440, 120, 'nearly 2 a match' if t >= cu['f4'] else 'as an opener'), 780, 1200, t, cu['f3'] + 0.9, extra=hit_scale(t, cu['f4'] + 0.5) * hit_scale(t, cu['f3'] + 1.6))
    src_pill(c, 'Our maths: 357 total, 329 opening on 11 Jan 2026 (Khel Now, IANS); all since counted as opening', alpha=eo(prog(t, cu['f2'], 0.3)), y=1395)


def s_peaks(c, t, cu):
    if t < cu['g3']:
        c.alpha_composite(view(BLR, x=120 + 180 * eio(t / 9), zoom=1.03))
        on_ground(c, batter(480, raise_=1), 250, dy=50 - abs(math.sin(t * 5)) * 10)
        pop_in(c, scoreboard('ROHIT v AUSTRALIA', '209', 'Bengaluru, 2 Nov 2013', BLUE), W / 2, 480, t, cu['g1'] + 0.6, extra=hit_scale(t, cu['g1'] + 3.6))
        if t >= cu['g2']:
            m = min(16, int((t - cu['g2']) / 0.085) + 1)
            for k in range(16): fly(c, t, cu['g2'] + k * 0.11, 370, 960, 1140, 740 - (k % 5) * 50, 110 + (k % 3) * 50, dur=0.95, size=110)
            pop_in(c, banner((f'{m} SIXES',), 130, gold_words=(str(m),)), 730, 1120, t, cu['g2'] + 0.05, extra=hit_scale(t, cu['g2'] + 1.35))
            pin(c, 'WORLD RECORD THEN', 'gold', 42, 730, 1270, t, cu['g2'] + 1.6)
        src_pill(c, 'Sources: CricketCountry; Wikipedia (the record is higher now)', alpha=eo(prog(t, cu['g1'], 0.3)), y=1395)
    else:
        c.alpha_composite(view(EDEN, x=300 - 180 * eio((t - cu['g3']) / 10), zoom=1.03))
        if t < cu['g4']:
            g = t - cu['g3']; q = min(1, g / 1.75)
            on_ground(c, batter(400), 200, dy=40); on_ground(c, person('man', shirt=LANKA, skin=2, h=430, wave=1), 760, dy=40)
            if g < 1.75: x = 320 + 530 * q; y = 1010 - 60 * q - 480 * 4 * q * (1 - q) * 0.72
            else: u = min(1, (g - 1.75) / 0.5); x = 850 + 70 * u; y = 950 + 390 * u * u
            paste(c, white_ball(90), x, y, rot=-t * 300)
            pin(c, 'ROHIT: 4 RUNS', 'light', 54, W / 2, 400, t, cu['g3'] + 0.2)
            if g > 1.8: fstamp(c, 'DROPPED!', 700, 720, t, cu['g3'] + 1.85, 130, RED, rot=-6)
        else:
            dim(c, 40, (20, 22, 32))
            pop_in(c, scoreboard('ROHIT SHARMA', '264', 'off 173 balls', BLUE, w=860), W / 2, 560, t, cu['g4'] + 0.2, extra=hit_scale(t, cu['g4'] + 1.4))
            pin(c, 'STILL THE HIGHEST ONE-DAY SCORE', 'gold', 46, W / 2, 725, t, cu['g4'] + 1.7)
            if t >= cu['g5']: pop_in(c, scoreboard('SRI LANKA, ALL OUT', '251', 'the whole team', LANKA, w=860), W / 2, 910, t, cu['g5'] + 0.1, extra=hit_scale(t, cu['g5'] + 1.4))
            for k in range(6): on_ground(c, person('man', shirt=LANKA, skin=(k % 2) + 1, h=230), 165 + k * 150, dy=10, alpha=eo(prog(t, cu['g5'] + 0.1 + k * 0.08, 0.3)))
        src_pill(c, 'Sources: ICC; Outlook India. Eden Gardens, 13 Nov 2014', alpha=eo(prog(t, cu['g3'], 0.3)), y=1395)


def s_end(c, t, cu):
    k0 = cu['k1']; kick = k0 + KICK
    if t < k0 - 0.1:
        c.alpha_composite(view(MOH, x=210, zoom=1.0 + 0.05 * t / 7)); dim(c, 60, (250, 246, 236))
        out = t >= cu['h2'] + 2.0; mv = eio(prog(t, cu['h2'] + 2.1, 0.7))
        paste(c, order_card(hot=(2,), hot_label='' if t >= cu['h2'] else 'FREE'), 320, CY)
        y = order_y(2, CY)
        if t < cu['h2']:
            g = 0.5 + 0.5 * math.sin(t * 8); overlay(c, lambda d, lay: d.rounded_rectangle([104, y - 34, 536, y + 34], radius=16, outline=(214, 64, 52, int(120 + 135 * g)), width=8))
            pop_in(c, text_img('?', 'anton', 420, GOLD), 800, 760, t, 0.5)
        else:
            q = prog(t, cu['h2'] + 0.3, 0.35)
            if q > 0: paste(c, token('RAHANE', col=(110, 112, 124)), 340 + 440 * mv, y - 0 + 260 * mv, scale=1 + 0.25 * (1 - eo(q)), alpha=eo(q), rot=-8 * mv)
            if out: paste(c, token(), 340, order_y(6 - 4 * mv, CY))
            pin(c, 'MOHALI, 23 JAN 2013', 'light', 40, 800, 480, t, cu['h2'] + 0.1)
            on_ground(c, batter(420), 800, dy=30)
            if out: fstamp(c, 'LEFT OUT', 800, 650, t, cu['h2'] + 2.1, 90, RED, rot=-6)
        src_pill(c, 'Source: PTI via Business Standard (23 Jan 2013)', alpha=eo(prog(t, cu['h2'], 0.3)), y=1395)
        return
    c.alpha_composite(view(NIGHT, x=210, zoom=1.04)); dim(c, 60, (20, 22, 32))
    if t < kick:
        for k in range(2): fly(c, t, k0 - 0.2 + k * 0.7, 300, 1250, 1050 - 250 * k, 620, 260, dur=1.4, size=240)
        p1 = prog(t, k0, 0.3); paste(c, banner(('2 SIXES', 'TO HISTORY.'), 190, gold_words=('2', 'SIXES')), W / 2, 720, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    else:
        paste(c, banner(('2 SIXES', 'TO HISTORY.'), 190, gold_words=('2', 'SIXES')), W / 2, 400, scale=0.48)
        p2 = prog(t, kick, 0.35); paste(c, banner(('IT STARTED WHEN', 'SOMEONE ELSE'), 110), W / 2, 708, scale=1.3 - 0.3 * eo(p2), alpha=eo(p2 * 1.4))
        p3 = prog(t, k0 + 3.1, 0.25)
        if p3 > 0: paste(c, banner(('GOT DROPPED.',), 200, gold_words=('DROPPED',)), W / 2, 1036, scale=1.6 - 0.6 * eo(p3), alpha=eo(p3 * 1.5))
        flash(c, t, k0 + 3.1)
        qb = prog(t, kick + 0.5, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Will he get there on Saturday?', 44, (255, 255, 255)), (40, 24))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98)); paste(c, box, W / 2, 1298, alpha=eo(qb))


FN = {'hook': s_hook, 'record': s_record, 'y2012': s_2012, 'mohali': s_mohali, 'field': s_field, 'sixes': s_sixes, 'peaks': s_peaks, 'end': s_end}
YEAR = {'y2012': '2012', 'mohali': '2013'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = YEAR.get(name); sep = {'y2012': 0.75, 'mohali': 0.35}.get(name, 0.0)
    if name == 'y2012' and t < cu['c2']: yr = None
    if name == 'peaks': yr = '2013' if t < cu['g3'] else '2014'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a2', (0.3, 'tick'), (2.1, 'hit')); add('a3', (0.2, 'stamp'))
    add('b1', (0.5, 'rise'), (1.7, 'rise')); add('b2', (0.3, 'tick')); add('b3', (0.8, 'hit')); add('b4', (0, 'tick'), (1.4, 'hit'))
    add('b5', (0.3, 'tick'), *[(1.5 + k * 0.17, 'tick') for k in range(11)], (3.2, 'hit')); add('b6', (1.0, 'hit'), (1.6, 'tick'), (2.9, 'hit'))
    add('c1', *[(0.2 + k * 0.3, 'tick') for k in range(5)]); add('c2', (0.3, 'tick'), (2.0, 'tick')); add('c3', (0.9, 'hit')); add('c4', (2.0, 'hit'))
    add('d1', (0.5, 'tick'), (2.4, 'tick')); add('d2', (1.55, 'stamp')); add('d3', (0.3, 'tick'), (1.0, 'tick')); add('d4', (0, 'tick'), (0.5, 'whoosh'), (1.5, 'hit'), (2.05, 'tick'))
    add('d5', (0.9, 'hit'), (1.6, 'tick')); add('e1', (0.3, 'hit')); add('e2', (1.4, 'tick'), (1.85, 'tick')); add('e3', (0.2, 'hit'), (1.0, 'hit'), (1.8, 'hit'))
    add('e4', (0.2, 'whoosh'), (0.9, 'tick')); add('e5', (0.3, 'rise'), (2.5, 'tick')); add('f2', (1.2, 'hit')); add('f3', (0.1, 'rise'), (1.6, 'hit')); add('f4', (0.5, 'hit'))
    add('g1', (0.6, 'tick'), (3.6, 'hit')); add('g2', *[(k * 0.085, 'tick') for k in range(16)], (1.4, 'hit')); add('g3', (0.1, 'hit'), (1.85, 'stamp')); add('g4', (1.4, 'hit'), (1.7, 'tick')); add('g5', (1.4, 'hit'))
    add('h1', (0.5, 'tick')); add('h2', (0.3, 'tick'), (2.1, 'stamp')); add('k1', (0, 'hit'), (KICK, 'hit'), (3.1, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=83, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'cues':   # check sheets: 45% and 95% of every voice line, one image per pair of scenes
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
