"""TRAI outage rule (1 Jan 2027, 1:30 PM): from 1 Jan 2027, a significant network outage also = more than 10% of an operator's cells in a
licensed service area down for over 4 hours (TRAI PR 167/2026); past 24 hours, prepaid gets extra validity, postpaid a rent rebate;
more than 12 hours in a calendar day counts as a full day (TRAI text quoted by Deccan Chronicle, 1 Dec 2026); the 12 Apr 2026 Jio Fiber outage
(The Tribune): about six hours, so still nothing; home broadband's turn from 1 Apr 2027 (The Hans India, 2 Dec 2026).
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/outage'
LINES = json.load(open('/home/claude/tts/outage.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('rule', ['b1', 'b2', 'b3', 'b4', 'b5']), ('counts', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('clock', ['d1', 'd2', 'd3', 'd4', 'd5']), ('case', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']), ('end', ['f1', 'i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "Your phone's signal dies for 24 hours. You get nothing.", 'b1': "From today, 1 January, TRAI's new rules are in force.",
            'c5': "If 1 in 10 of an operator's mobile cells there go dead,", 'c6': "for over 4 hours, that's an outage too.",
            'd1': 'Past 24 hours, it is counted in days.', 'd2': 'More than 12 hours out in a day? That counts as a full day.',
            'd3': "Say it's down from Monday 10 AM to Wednesday 2 PM.", 'd4': '14 hours. 24. 14.', 'd5': "That's 3 extra days.",
            'e1': 'Now, a real one. 12 April 2026, a Sunday.', 'e4': 'Back by 5 PM. About 6 hours.',
            'i1': '24 hours buys you nothing. One minute more buys a day.'})
BLUE, ORANGE, GREEN, NAVYB, DEAD = (58, 78, 160), (236, 150, 56), (36, 130, 80), (40, 56, 110), (70, 72, 84)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
HOME = living_room(night=True)
ST = street_world(('MOBILE SHOP', 'RECHARGE', 'CHAI', 'KIRANA STORE', 'MEDICAL'), seed=7)
REG = city_world(label='TELECOM REGULATOR', seed=9)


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
def q10(x): return round(clamp(x) * 10) / 10
def crowd(c, t, n=6, speed=26, h=320, dy=44, x0=-60):
    for i in range(n): on_ground(c, person(('man', 'woman', 'office', 'elder')[i % 4], COLS[i % 6], i, h), x0 + i * 1240 / n + (t * speed) % (1240 / n), dy=dy + walk_y(t + i * 0.3))


@functools.lru_cache(maxsize=64)
def sig_phone(w=420, bars=0, big='NO SERVICE', sub='', col=(190, 60, 60)):
    """A generic phone: status bar with signal bars (0 = crossed), a big status word on the screen."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (238, 236, 230), ol=None, r=int(w * 0.07))
    bx, by = w * 0.66, h * 0.085
    for k in range(4):
        x = bx + k * w * 0.055; top = by - w * 0.02 * (k + 1)
        p.rect([x, top, x + w * 0.035, by + w * 0.02], (40, 40, 48) if k < bars else (190, 188, 182), ol=None, r=2)
    if bars == 0: p.line([(bx - w * 0.02, by + w * 0.03), (bx + w * 0.22, by - w * 0.1)], RED, int(w * 0.018))
    # big tower-with-cross icon
    cx, cy, s = w / 2, h * 0.36, w * 0.5
    p.line([(cx, cy - s * 0.35), (cx - s * 0.22, cy + s * 0.4)], (60, 60, 70), int(w * 0.02)); p.line([(cx, cy - s * 0.35), (cx + s * 0.22, cy + s * 0.4)], (60, 60, 70), int(w * 0.02))
    p.line([(cx - s * 0.12, cy + s * 0.05), (cx + s * 0.12, cy + s * 0.05)], (60, 60, 70), int(w * 0.015)); p.ell([cx - s * 0.06, cy - s * 0.42, cx + s * 0.06, cy - s * 0.3], (60, 60, 70), ol=None)
    if bars == 0:
        p.line([(cx - s * 0.42, cy - s * 0.42), (cx + s * 0.42, cy + s * 0.42)], RED, int(w * 0.03))
    else:
        for r_ in (0.2, 0.32):
            p.d.arc([(cx - s * r_) * S, (cy - s * 0.36 - s * r_) * S, (cx + s * r_) * S, (cy - s * 0.36 + s * r_) * S], 220, 320, fill=GREEN + (255,), width=int(w * 0.015 * S))
    p.text(big, w / 2, h * 0.64, int(w * 0.1), col)
    if sub: p.text(sub, w / 2, h * 0.73, int(w * 0.062), (90, 90, 96))
    return p.img()


@functools.lru_cache(maxsize=16)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    tb = text_img(big, 'anton', 150 * 2, col)
    if tb.width > (w - 60) * 2: tb = tb.resize((int((w - 60) * 2), int(tb.height * (w - 60) * 2 / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w - tb.width / 2), int(2 * 128 - tb.height / 2)))
    p.text(small, w / 2, 236, 40, WHITE); return p.img()


@functools.lru_cache(maxsize=8)
def op_card(name, w=420, col=(58, 78, 160)):
    """A plain operator name on a card (no logos)."""
    p = Pen(w, 150); p.rect([4, 4, w - 4, 146], (252, 250, 244), ol=INK, lw=4, r=26); p.rect([4, 4, 40, 146], col, ol=None, r=12)
    p.text(name, w / 2 + 16, 75, 54 if len(name) < 10 else 44, INK); return p.img()


HEX_R = 44
def hex_pts(cx, cy, r): return [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
HEX_CELLS = [(col, row) for row in range(7) for col in range(10)]
DEAD7 = (12, 27, 35, 44, 51, 58, 66)   # 7 of 70 = 10%


@functools.lru_cache(maxsize=64)
def hex_grid(dead=(), all_dead=False, w=960):
    """70 mobile cells as hexagons (10 x 7); `dead` indices go dark red."""
    r = HEX_R; dx = r * math.sqrt(3); dy = r * 1.5; gw = int(dx * 10.5 + 20); gh = int(dy * 6 + 2 * r + 20); p = Pen(gw, gh)
    for i, (cx_, cy_) in enumerate(HEX_CELLS):
        x = 10 + dx / 2 + cx_ * dx + (dx / 2 if cy_ % 2 else 0); y = 10 + r + cy_ * dy
        off = all_dead or i in dead
        p.poly(hex_pts(x, y, r * 0.94), (60, 24, 28) if off else (120, 196, 140), ol=(20, 20, 26), lw=3)
        if not off: p.ell([x - 6, y - 6, x + 6, y + 6], (30, 90, 50), ol=None)
        else: p.line([(x - 12, y - 12), (x + 12, y + 12)], RED, 5); p.line([(x - 12, y + 12), (x + 12, y - 12)], RED, 5)
    return p.img()


@functools.lru_cache(maxsize=64)
def day_bar(label, hours, fill, w=900, start=0, note=''):
    """A 24-hour track for one day; `fill` 0..1 of `hours` drawn from `start`; a line at 12 hours."""
    h = 150; p = Pen(w, h); x0, x1 = 170, w - 20; tw = x1 - x0
    p.text(label, 80, 60, 50, WHITE)
    p.rect([x0, 30, x1, 100], (44, 46, 60), ol=(200, 200, 210), lw=3, r=14)
    if fill > 0:
        a = x0 + tw * start / 24; b = x0 + tw * (start + hours * fill) / 24
        p.rect([a, 30, max(a + 8, b), 100], (230, 80, 70), ol=None, r=12)
    mx = x0 + tw / 2; p.line([(mx, 18), (mx, 112)], GOLD, 5)
    if note: p.text(note, x0 + tw / 2, 132, 30, GOLD)
    return p.img()


def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))


def ping(c, x, y, t, t0, col=GOLD):
    q = (t - t0) % 1.2
    if t >= t0 and q < 0.9:
        a = int(220 * (1 - q / 0.9)); r = 30 + 90 * q
        overlay(c, lambda d, lay: [d.arc([x - r - k * 26, y - r - k * 26, x + r + k * 26, y + r + k * 26], 200, 340, fill=col + (a,), width=7) for k in range(2)])


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    ask = cu['a2']; c.alpha_composite(view(HOME, x=210, zoom=1.0 + 0.012 * t))
    on_ground(c, person('man', ORANGE, 0, 420), 250, dy=40)
    paste(c, wall_clock(120, 9 + t * 3.0), 880, 760)
    sh = math.sin(t * 34) * 8 * (1 - prog(t, 0, 0.5)) + 2.5 * math.sin(t * 6)
    paste(c, sig_phone(380, 0, 'NO SERVICE', '24 HOURS'), W / 2 + 40 + sh, 1060, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t), rot=swing(t, 1.5, 3))
    if t < ask:
        paste(c, banner(('24 HOURS', '= ₹0'), 170, gold_words=('₹0',)), W / 2, 470, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
    else:
        paste(c, banner(('24 HOURS', '= ₹0'), 118, gold_words=('₹0',)), W / 2, 420, alpha=0.95)
        pin(c, 'WHAT DOES ONE MORE MINUTE BUY?', 'red', 42, W / 2, 640, t, ask + 0.1)


def s_rule(c, t, cu):
    k2, k3, k4, k5 = (cu[f'b{i}'] for i in range(2, 6))
    c.alpha_composite(view(REG, x=210 + 5 * t))
    if t < k2:
        pop_in(c, clipboard('TRAI, 1 DEC 2026', ('QUALITY OF SERVICE RULES', 'IN FORCE FROM 1 JAN 2027', 'SOME PARTS FROM 1 APR 2027'),
                            p=clamp((t - 0.4) / 2.2), w=640), W / 2, 780, t, 0.05)
        pin(c, 'FROM TODAY', 'gold', 60, W / 2, 430, t, 0.2, rot=-3)
        src(c, 'TRAI press release No. 167, 1 Dec 2026', t, 0.2); return
    dim(c, 70)
    if t < k3:
        ops = (('JIO', (40, 70, 160)), ('AIRTEL', (190, 50, 50)), ('VODAFONE IDEA', (200, 150, 40)), ('BSNL', (40, 130, 90)))
        for i, (n, col) in enumerate(ops): pop_in(c, op_card(n, 440, col), 300 if i % 2 == 0 else 780, 640 + (i // 2) * 200, t, 0.05 + i * 0.45)
        pin(c, 'EVERY OPERATOR', 'light', 50, W / 2, 430, t, 0.05); return
    if t < k4:
        pop_in(c, num_card('24+ HOURS', 'THEN YOUR OPERATOR PAYS YOU'), W / 2, 580, t, k3 + 0.1, extra=hit_scale(t, k3 + 1.6))
        if t > k3 + 2.0: coin_flow(c, [(260, 1060), (540, 920), (820, 1060)], t, 5, 0.5, 64)
        src(c, "TRAI's rule text, quoted by Deccan Chronicle (1 Dec 2026)", t, k3); return
    pin(c, 'PREPAID', 'gold', 54, 290, 430, t, k4 + 0.05)
    pop_in(c, calendar_page('VALIDITY', '+DAYS', 320, (46, 124, 84)), 290, 760, t, k4 + 0.15, rot=swing(t, 2))
    if t >= k5:
        pin(c, 'POSTPAID', 'gold', 54, 790, 430, t, k5 + 0.05)
        pop_in(c, receipt('YOUR NEXT BILL', (('Monthly rent', 'FULL'), ('Outage days', 'REBATE')), ('You pay', 'LESS'), 400, hot=1), 790, 820, t, k5 + 0.15, rot=swing(t + 1, 1.5))
    src(c, "TRAI's rule text, quoted by Deccan Chronicle (1 Dec 2026)", t, k4)


def s_counts(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'c{i}'] for i in range(2, 7))
    c.alpha_composite(view(ST, x=180 + 8 * t)); dim(c, 150)
    if t < k2:
        pop_in(c, banner(('NOT EVERY', 'DEAD PHONE', 'COUNTS'), 140, gold_words=('COUNTS',)), W / 2, 620, t, 0.05, extra=hit_scale(t, 0.1))
        paste(c, sig_phone(230, 0, 'NO SERVICE'), W / 2, 1110, rot=swing(t, 2, 3)); return
    if t < k3:
        pin(c, 'UNTIL YESTERDAY', 'light', 50, W / 2, 420, t, k2 + 0.05)
        pop_in(c, hex_grid((), True), W / 2, 820, t, k2 + 0.1, extra=0.9)
        pin(c, 'A WHOLE DISTRICT DARK', 'red', 52, W / 2, 1200, t, k2 + 0.6)
        src(c, 'TRAI press release No. 167, 1 Dec 2026', t, k2); return
    if t < k4:
        pop_in(c, banner(('FROM TODAY:', 'A SECOND TEST'), 130, gold_words=('SECOND',)), W / 2, 660, t, k3 + 0.05, extra=hit_scale(t, k3 + 0.1)); return
    n_dead = 0 if t < k5 else min(7, int((t - k5 - 0.2) / 0.32) + 1) if t >= k5 + 0.2 else 0
    pin(c, 'A TELECOM CIRCLE (ROUGHLY A STATE)', 'light', 40, W / 2, 420, t, k4 + 0.05)
    paste(c, hex_grid(DEAD7[:n_dead]), W / 2, 820, scale=0.9)
    if t >= k5: pin(c, '1 IN 10 MOBILE CELLS DEAD', 'red', 48, W / 2, 1195, t, k5 + 0.1)
    if t >= k6:
        paste(c, wall_clock(110, 12 + clamp((t - k6) / 1.6) * 4.2), 160, 560); pin(c, 'OVER 4 HOURS', 'gold', 46, 880, 560, t, k6 + 0.1)
        fstamp(c, 'OUTAGE', W / 2, 820, t, k6 + 1.2, 120, RED)
    src(c, 'TRAI press release No. 167, 1 Dec 2026', t, k4)


def s_clock(c, t, cu):
    k2, k3, k4, k5 = (cu[f'd{i}'] for i in range(2, 6))
    c.alpha_composite(view(HOME, x=210)); dim(c, 165)
    if t < k2:
        pop_in(c, banner(('PAST 24 HOURS,', 'COUNT THE DAYS'), 124, gold_words=('DAYS',)), W / 2, 620, t, 0.05, extra=hit_scale(t, 0.1))
        paste(c, wall_clock(120, 12 + t * 4), W / 2, 1020); return
    if t < k3:
        f = clamp((t - k2 - 0.2) / 1.4)
        pin(c, 'MORE THAN 12 HOURS IN A DAY', 'light', 44, W / 2, 440, t, k2 + 0.05)
        paste(c, day_bar('DAY', 13, f, w=820, note='12 HOURS'), W / 2, 700)
        if f >= 1: fstamp(c, '= 1 FULL DAY', W / 2, 950, t, k2 + 1.7, 100, GREEN)
        src(c, "TRAI's rule text, quoted by Deccan Chronicle (1 Dec 2026)", t, k2); return
    pin(c, 'EXAMPLE: MON 10 AM TO WED 2 PM', 'light', 40, W / 2, 420, t, k3 + 0.05)
    days = (('MON', 14, 10), ('TUE', 24, 0), ('WED', 14, 0))
    for i, (lab, hrs, st) in enumerate(days):
        f = clamp((t - k3 - 0.3 - i * 0.7) / 0.7)
        paste(c, day_bar(lab, hrs, q10(f), w=800, start=st, note='12 HOURS' if i == 2 else ''), W / 2 - 20, 600 + i * 170)
        if t >= k4 + i * 0.62: pin(c, f'{hrs} H', 'red', 44, 900, 600 + i * 170 - 72, t, k4 + i * 0.62)
    if t >= k5: pop_in(c, num_card('+3 DAYS', 'OF VALIDITY, OR REBATE', 760), W / 2, 1180, t, k5 + 0.05, extra=hit_scale(t, k5 + 0.3))
    src(c, 'Day rule: TRAI text via Deccan Chronicle; example worked by us', t, k3)


def s_case(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'e{i}'] for i in range(2, 7))
    c.alpha_composite(view(ST, x=200 + 10 * t)); crowd(c, t, 4, 16, 300)
    if t < k2:
        pin(c, 'A REAL ONE', 'gold', 60, W / 2, 440, t, 0.05)
        pop_in(c, calendar_page('APR 2026', '12', 340), W / 2, 820, t, 0.4, rot=swing(t, 2)); return
    dim(c, 90)
    if t < k4:
        paste(c, monitor(440, (190, 60, 60), ('NO INTERNET', 'JIO FIBER / AIRFIBER')), 300, 880)
        sts = ('HARYANA', 'HIMACHAL', 'PUNJAB', 'RAJASTHAN', 'WEST UP', 'UTTARAKHAND')
        for i, s in enumerate(sts): pin(c, s, 'light', 36, 800, 560 + i * 92, t, k2 + 0.2 + i * 0.25)
        pin(c, 'HOME INTERNET DOWN', 'red', 48, W / 2, 420, t, k2 + 0.05)
        if t >= k3: pop_in(c, sms_phone(250, (('NOT RESPONDING', 1.0, 'red'),), 'THE APP'), 330, 1200, t, k3 + 0.05, rot=-6)
        src(c, 'The Tribune, 12 Apr 2026', t, k2); return
    if t < k5:
        hr = 11 + clamp((t - k4 - 0.1) / 1.6) * 6
        paste(c, wall_clock(150, hr), W / 2, 720); pin(c, '11 AM TO 5 PM', 'light', 48, W / 2, 440, t, k4 + 0.05)
        pop_in(c, num_card('~6 HOURS', 'JIO: "FULLY RESTORED ... BY 5 PM"', 820), W / 2, 1060, t, k4 + 1.0)
        src(c, 'The Tribune, 12 Apr 2026', t, k4); return
    if t < k6:
        paste(c, wall_clock(120, 17), W / 2, 700); pin(c, 'UNDER 24 HOURS', 'light', 48, W / 2, 440, t, k5 + 0.05)
        fstamp(c, '₹0', W / 2, 1000, t, k5 + 0.9, 200, RED); return
    pin(c, 'HOME BROADBAND', 'light', 52, W / 2, 440, t, k6 + 0.05)
    pop_in(c, calendar_page('APR 2027', '1', 320), W / 2, 790, t, k6 + 0.25, rot=swing(t, 2))
    pin(c, 'ITS TURN, REPORTS SAY', 'gold', 46, W / 2, 1140, t, k6 + 1.0)
    src(c, 'The Hans India, 2 Dec 2026; TRAI: some parts from 1 Apr 2027', t, k6)


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.5; z = k + d - 0.55
    c.alpha_composite(view(HOME, x=210)); dim(c, 140)
    paste(c, sig_phone(180, 0 if t < z2 else 4, 'NO SERVICE' if t < z2 else '+1 DAY', '', RED if t < z2 else GREEN), 180, 1110, alpha=0.95)
    paste(c, wall_clock(95, 11.5 + min(t, k) * 0.15), 900, 1110)
    if t < k:
        pop_in(c, banner(('THAT NEXT', 'MINUTE?'), 150, gold_words=('MINUTE?',)), W / 2, 620, t, 0.05, extra=hit_scale(t, 0.1)); return
    q = prog(t, k, 0.3); paste(c, banner(('24 HOURS:', 'NOTHING.'), 96, gold_words=()), W / 2, 395, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('ONE MINUTE MORE:', 'A DAY.'), 124, gold_words=('A', 'DAY.')), W / 2, 775, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Has your network ever died for a whole day?', t, z + 0.2)


FN = {'hook': s_hook, 'rule': s_rule, 'counts': s_counts, 'clock': s_clock, 'case': s_case, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    yr = '12 APR 2026' if name == 'case' else None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit')); a('a2', (0.1, 'hit'))
    a('b1', (0.25, 'stamp')); a('b2', (0.05, 'tick'), (0.5, 'tick'), (0.95, 'tick'), (1.4, 'tick')); a('b3', (0.1, 'hit'), (2.0, 'tick')); a('b4', (0.05, 'tick')); a('b5', (0.05, 'tick'))
    a('c1', (0.05, 'hit')); a('c2', (0.1, 'whoosh'), (0.6, 'tick')); a('c3', (0.05, 'hit')); a('c4', (0.05, 'tick'))
    a('c5', *[(0.2 + 0.32 * i, 'tick') for i in range(7)]); a('c6', (0.1, 'tick'), (1.2, 'stamp'))
    a('d1', (0.05, 'hit')); a('d2', (0.2, 'rise'), (1.7, 'stamp')); a('d3', (0.3, 'tick'), (1.0, 'tick'), (1.7, 'tick')); a('d4', (0.0, 'tick'), (0.62, 'tick'), (1.24, 'tick')); a('d5', (0.05, 'hit'))
    a('e1', (0.05, 'tick'), (0.4, 'whoosh')); a('e2', (0.05, 'hit'), *[(0.2 + 0.25 * i, 'tick') for i in range(6)]); a('e3', (0.05, 'tick'))
    a('e4', (0.1, 'rise'), (1.0, 'hit')); a('e5', (0.9, 'stamp')); a('e6', (0.25, 'tick'), (1.0, 'tick'))
    a('f1', (0.05, 'hit'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.5, 'hit'), (DURS['i1'] - 0.55, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=101, drop=S_['i1'] - 0.45); print('audio ok', T.total)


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
