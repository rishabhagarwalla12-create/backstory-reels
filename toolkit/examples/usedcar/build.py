"""Used-vehicle ownership reel (28 Dec 2026, 1:30 PM): you sold your old car, by law it's still yours. Told through
Naveen Kumar v. Vijay Kumar (Supreme Court, 6 Feb 2018: a Maruti 800 sold in 2007, an uninsured crash in 2009, the first
owner liable), Prakash Chand Daga v. Saveta Sharma (SC, 14 Dec 2018: a Santro, 28 days after its sale) and the Central
Motor Vehicles (Eighteenth Amendment) Rules, 2026, from 1 Jan 2027 (Form 29C, 10 days, six months, then the dealer's).
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/usedcar'
LINES = json.load(open('/home/claude/tts/usedcar.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3', 'a4']), ('sale', ['b1', 'b2', 'b3']), ('chain', ['c1', 'c2', 'c3']), ('crash', ['d1', 'd2', 'd3']),
          ('tribunal', ['e1', 'e2', 'e3', 'e4', 'e5']), ('supreme', ['f1', 'f2', 'f3', 'f4']), ('santro', ['g1', 'g2', 'g3']),
          ('rule', ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a3': 'New rules start this Friday, 1 January.', 'b1': '2007. A man sells his Maruti 800.', 'd1': '2009. The car reverses down a village street.',
            'e2': 'A tribunal orders nearly ₹4 lakh.', 'f1': 'Then, in 2018, the Supreme Court.', 'g1': 'Same year, a Santro crashed 28 days after it was sold.',
            'h2': 'Leave your car with an authorised dealer, and a form (Form 29C) tells the RTO.', 'h3': 'You get 10 days to take it back.',
            'h4': "If it's still unsold 6 months later,"})
YEAR = {'sale': '2007', 'chain': '2008', 'crash': '2009', 'tribunal': '2012', 'supreme': '2018', 'santro': '2018', 'rule': '2027'}
SEP = {'sale': 0.5, 'chain': 0.5, 'crash': 0.35, 'tribunal': 0.45, 'supreme': 0.35, 'santro': 0.35}
CAR_C = (196, 62, 52); BLUE_C = (58, 98, 158); OK_C = (46, 160, 90); CREAM = (236, 228, 206)
USED = street_world(('USED CARS', 'CAR BAZAAR', 'USED CARS', 'SPARES', 'CAR BAZAAR'), width=1500, seed=4)
OLD = street_world(('KIRANA STORE', 'SWEETS', 'CAR BAZAAR', 'TAILOR', 'DHABA'), width=1500, seed=7)
VIL = village_night(1500, 11, 1250)
TRIB = city_world(1500, 21, 'ACCIDENT TRIBUNAL'); HC = city_world(1500, 24, 'HIGH COURT'); SC = city_world(1500, 26, 'SUPREME COURT')
YARD = yard_world(); NIGHT = showroom_world(night=True, sign='')
J1 = 'Supreme Court, Naveen Kumar v. Vijay Kumar (6 Feb 2018)'
J2 = 'Supreme Court, Prakash Chand Daga v. Saveta Sharma (14 Dec 2018)'
PIB = 'MoRTH via PIB (16 Dec 2026)'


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
def src(c, s, t, t0, y=1410): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=y)


@functools.lru_cache(maxsize=4)
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


@functools.lru_cache(maxsize=8)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 36, WHITE); return p.img()


@functools.lru_cache(maxsize=4)
def key_icon(w=150):
    p = Pen(w, int(w * 0.5)); s = w / 150
    p.ell([4 * s, 8 * s, 64 * s, 68 * s], GOLD, lw=4); p.ell([22 * s, 26 * s, 46 * s, 50 * s], (250, 246, 236), lw=3)
    p.rect([60 * s, 30 * s, 146 * s, 46 * s], GOLD, lw=4, r=4); p.rect([110 * s, 44 * s, 122 * s, 66 * s], GOLD, lw=3); p.rect([130 * s, 44 * s, 142 * s, 60 * s], GOLD, lw=3)
    return p.img()


@functools.lru_cache(maxsize=64)
def month_tiles(lit, n=6, w=900, hot=False):
    """n month tiles; the first `lit` are filled."""
    tw = (w - (n - 1) * 16) / n; p = Pen(w, int(tw * 1.2))
    for i in range(n):
        x = i * (tw + 16); on = i < lit; f = ((240, 120, 100) if hot else GOLD) if on else (60, 62, 74)
        p.rect([x + 2, 2, x + tw - 2, tw * 1.2 - 2], f, lw=4, r=16)
        p.text('MONTH', x + tw / 2, tw * 0.3, int(tw * 0.17), INK if on else (170, 170, 180)); p.text(str(i + 1), x + tw / 2, tw * 0.76, int(tw * 0.42), INK if on else (170, 170, 180))
    return p.img()


def bump(t, t0, dur=0.25, a=14): q = prog(t, t0, dur); return a * math.sin(q * math.pi) if 0 < q < 1 else 0


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(USED, x=140 + 40 * t, zoom=1.0 + 0.05 * t / 9))
    sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4))
    if t < cu['a3']:
        on_ground(c, hatchback(CAR_C, 760), W / 2 + sh, dy=12, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.006 * t))
        paste(c, price_tag('SOLD', 250, GOLD, (30, 24, 14)), 560, 1080, rot=swing(t, 5, 4))
        if t < cu['a2']:
            paste(c, banner(('YOU SOLD IT.', 'STILL YOURS.'), 160, gold_words=('STILL', 'YOURS.')), W / 2 + sh, 560)
            pop_in(c, rc_owner('YOU', 420), 280, 925, t, 0.6, rot=-4)
        else:
            slam(c, ('WHO PAYS', 'IF IT CRASHES?'), 150, ('WHO', 'PAYS'), W / 2, 560, t, cu['a2'])
            paste(c, rc_owner('YOU', 420), 280, 925, rot=-4)
        return
    k = cu['a3']
    on_ground(c, hatchback(CAR_C, 640), 360, dy=12)
    pop_in(c, calendar_page('JAN 2027', '1', 400, (46, 124, 84)), 780, 760, t, k + 0.1, rot=3, extra=hit_scale(t, k + 1.4, 0.3))
    pin(c, 'NEW RULES FROM FRIDAY', 'gold', 60, W / 2, 470, t, k + 0.3)
    if t >= cu['a4']: pin(c, 'FIRST, A REAL CASE', 'dark', 54, W / 2, 1080, t, cu['a4'] + 0.1)
    src(c, PIB + ': the rules start on 1 Jan 2027', t, k + 0.3)


def s_sale(c, t, cu):
    c.alpha_composite(view(OLD, x=80 + 160 * eio(t / 9)))
    on_ground(c, person('man', (200, 110, 60), 1, 430), 170, dy=20); on_ground(c, person('man', (70, 120, 90), 2, 420), 910, dy=20)
    pin(c, 'SELLER', 'dark', 36, 170, 905, t, 0.3); pin(c, 'BUYER', 'dark', 36, 910, 905, t, 0.5)
    on_ground(c, hatchback(CREAM, 520), 540 + 700 * (1 - eo(t / 0.8)), dy=12)
    if t < cu['b2']:
        pin(c, 'A MARUTI 800', 'light', 58, W / 2, 520, t, 0.6)
    elif t < cu['b3']:
        k = cu['b2']
        for i, (im, dt) in enumerate(((key_icon(170), 0.0), (rc_owner('SELLER', 360, hot=False), 0.55), (pill('FORMS 29 & 30', 'light', 44), 1.3))):
            q = eio(prog(t, k + dt, 0.7)); x = 200 + 560 * q; y = 470 + i * 175 - 80 * math.sin(q * math.pi)
            if prog(t, k + dt, 0.01) > 0: paste(c, im, x, y, alpha=eo(prog(t, k + dt, 0.2)))
        src(c, J1 + '; sold 12 Jul 2007', t, k + 0.2)
    else:
        k = cu['b3']
        for i, im in enumerate((key_icon(150), rc_owner('SELLER', 320, hot=False), pill('FORMS 29 & 30', 'light', 40))):
            paste(c, im, 760, 470 + i * 175, alpha=0.9)
        slam(c, ('DONE?',), 190, ('DONE?',), 330, 640, t, k + 0.05)


def s_chain(c, t, cu):
    c.alpha_composite(view(USED, x=240 + 120 * eio(t / 7)))
    xs = (140, 400, 660, 920); cols = ((200, 110, 60), (70, 120, 90), (90, 90, 150), (150, 90, 70))
    for i, x in enumerate(xs): on_ground(c, person('man', cols[i], i % 3, 360), x, dy=24)
    hop = [cu['c1'] + 0.2, cu['c2'] + 0.35, cu['c2'] + 0.9]; pos = 0.0
    for i, h0 in enumerate(hop): pos += eio(prog(t, h0, 0.55))
    x = xs[0] + 40 + (xs[1] - xs[0]) * pos
    on_ground(c, hatchback(CREAM, 250), x, dy=34)
    pin(c, '1ST OWNER', 'dark', 30, xs[0], 985, t, 0.1); pin(c, '2ND', 'dark', 30, xs[1], 985, t, cu['c1'] + 0.5)
    if t >= cu['c2']:
        pin(c, '3RD?', 'light', 30, xs[2], 985, t, cu['c2'] + 0.6); pin(c, '4TH?', 'light', 30, xs[3], 985, t, cu['c2'] + 1.1)
        pin(c, 'CLAIMED IN COURT', 'light', 46, 790, 830, t, cu['c2'] + 0.8)
    if t < cu['c3']:
        pin(c, 'SOLD ON', 'gold', 60, W / 2, 470, t, cu['c1'])
    else:
        k = cu['c3']; dim(c, 90)
        q = prog(t, k, 0.4); paste(c, rc_owner('1ST OWNER', 760), W / 2, 700 + 300 * (1 - eo(q)), alpha=eo(q * 1.5), rot=-2, scale=hit_scale(t, k + 1.6, 0.3))
        pin(c, 'THE NAME NEVER CHANGED', 'red', 52, W / 2, 420, t, k + 1.0)
    src(c, J1 + '; resold 18 Sep 2008', t, cu['c1'])


def s_crash(c, t, cu):
    c.alpha_composite(view(VIL, x=200 + 80 * eio(t / 9)))
    k2 = cu['d2']; fl = prog(t, k2 + 0.15, 0.5)
    x = 760 - 260 * eio(clamp(t / (k2 + 0.15))) if t < k2 + 0.15 else 500
    on_ground(c, hatchback(CREAM, 560, reverse=True), x + bump(t, k2 + 0.15), dy=0, ground=1250)
    if t < k2: pin(c, 'REVERSING', 'light', 50, W / 2, 520, t, 0.5)
    if 0 < fl < 1: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 90, 70, int(120 * (1 - fl)))))
    if t >= k2:
        pin(c, 'A WOMAN AND HER NEPHEW HIT', 'red', 46, W / 2, 470, t, k2 + 0.3); pin(c, 'HE DIED ON THE SPOT', 'dark', 50, W / 2, 580, t, k2 + 1.7)
    if t >= cu['d3']: fstamp(c, 'NO INSURANCE', W / 2, 800, t, cu['d3'] + 0.5, 104, RED, rot=-6)
    src(c, J1 + '; 27 May 2009', t, 0.3)


def s_tribunal(c, t, cu):
    if t < cu['e4']:
        c.alpha_composite(view(TRIB, x=60 + 200 * eio(t / 11))); dim(c, 80)
        if t < cu['e2']:
            slam(c, ('WHO PAYS?',), 190, ('PAYS?',), W / 2, 640, t, cu['e1'] + 0.05); src(c, J1, t, 0.2); return
        if t < cu['e3']:
            pop_in(c, num_card('₹3.85 LAKH', 'ordered by the accident tribunal, 6 Oct 2012'), W / 2, 680, t, cu['e2'] + 0.3, extra=hit_scale(t, cu['e2'] + 1.4, 0.3))
            src(c, J1 + '; ₹3,75,000 + ₹10,000', t, cu['e2']); return
        k = cu['e3']; paste(c, rc_owner('1ST OWNER', 700), W / 2, 680, rot=-2, scale=0.7 + 0.3 * back(prog(t, k, 0.4)), alpha=eo(prog(t, k, 0.3)))
        fstamp(c, 'LIABLE', 760, 480, t, k + 1.2, 110, RED, rot=8)
        pin(c, 'SOLD THE CAR ~2 YEARS EARLIER', 'dark', 42, W / 2, 990, t, k + 2.2)
        src(c, J1, t, k); return
    c.alpha_composite(view(HC, x=200 + 120 * eio((t - cu['e4']) / 6))); dim(c, 70)
    on_ground(c, judge(440), 860, dy=40)
    pin(c, 'HIGH COURT, 2016', 'gold', 54, W / 2, 440, t, cu['e4'] + 0.2)
    paste(c, rc_owner('1ST OWNER', 560, hot=False), 380, 700, rot=-2, alpha=eo(prog(t, cu['e4'], 0.3)))
    if t >= cu['e4'] + 1.3:
        q = prog(t, cu['e4'] + 1.3, 0.3); overlay(c, lambda d, lay: d.line([(130, 830), (130 + 500 * eo(q), 590)], fill=(200, 50, 40, 255), width=16))
    if t >= cu['e5']:
        arrow(c, 380, 900, 380, 1010, prog(t, cu['e5'] + 0.2, 0.4), RED, 14)
        pin(c, 'GO AFTER THE LAST OWNER', 'light', 46, 420, 1080, t, cu['e5'] + 0.5)
    src(c, J1 + '; High Court, 25 Jan 2016', t, cu['e4'])


def s_supreme(c, t, cu):
    c.alpha_composite(view(SC, x=80 + 260 * eio(t / 13))); dim(c, 110, (40, 34, 30))
    on_ground(c, judge(400), 900, dy=40)
    if t < cu['f2']:
        pop_in(c, court_order(380), W / 2, 760, t, 0.4, rot=-3); pin(c, 'SUPREME COURT, 2018', 'gold', 60, W / 2, 440, t, 0.2)
    elif t < cu['f3']:
        pop_in(c, quote_card(('"The person in whose name', 'a motor vehicle stands registered', 'is the owner of the vehicle..."'), 900, 50), W / 2, 700, t, cu['f2'] + 0.1)
        pin(c, 'WHO IS THE OWNER?', 'gold', 50, W / 2, 440, t, cu['f2'] + 0.2)
    elif t < cu['f4']:
        pop_in(c, quote_card(('"A claimant for compensation', 'ought not to be burdened with following', 'a trail of successive transfers..."'), 960, 42), W / 2, 700, t, cu['f3'] + 0.1)
        pin(c, 'FOR THE VICTIM\'S FAMILY', 'gold', 50, W / 2, 440, t, cu['f3'] + 0.2)
    else:
        k = cu['f4']; paste(c, rc_owner('1ST OWNER', 700), W / 2, 640, rot=-2, scale=hit_scale(t, k + 1.4, 0.35), alpha=eo(prog(t, k, 0.3)))
        pin(c, 'THE BILL GOES BACK TO HIM', 'red', 50, W / 2, 940, t, k + 0.9)
    src(c, J1 + ', paras 6 and 12', t, 0.2)


def s_santro(c, t, cu):
    c.alpha_composite(view(OLD, x=300 + 120 * eio(t / 9)))
    on_ground(c, hatchback(BLUE_C, 600), 540 + 700 * (1 - eo(t / 0.7)), dy=12)
    pin(c, 'A SANTRO', 'light', 50, W / 2, 1080, t, 0.5)
    if t < cu['g2']:
        n = int(1 + 27 * eo(clamp((t - 1.0) / 1.6)))
        pop_in(c, calendar_page('DAYS AFTER SALE', str(n), 400), W / 2, 620, t, 0.3, extra=hit_scale(t, 2.65, 0.3))
    elif t < cu['g3']:
        paste(c, calendar_page('DAYS AFTER SALE', '28', 300), 260, 620, rot=-3)
        pin(c, 'STILL INSIDE THE TIME', 'gold', 46, 700, 560, t, cu['g2'] + 0.2); pin(c, 'TO REPORT THE SALE', 'gold', 46, 700, 650, t, cu['g2'] + 0.5)
    else:
        k = cu['g3']; dim(c, 70)
        pop_in(c, num_card('₹12.47 LAKH', 'awarded; the seller still liable'), W / 2, 640, t, k + 0.2)
        fstamp(c, 'SAME ANSWER', W / 2, 430, t, k + 0.05, 96, RED, rot=-5)
    src(c, J2, t, 0.3)


def s_rule(c, t, cu):
    c.alpha_composite(view(YARD, x=40 + 320 * eio(t / 26), zoom=1.04 - 0.04 * eio(t / 2)))
    if t < cu['h2']:
        slam(c, ('WHAT CHANGES', 'ON FRIDAY?'), 140, ('FRIDAY?',), W / 2, 600, t, cu['h1'] + 0.05)
        pin(c, '1 JANUARY 2027', 'gold', 54, W / 2, 820, t, cu['h1'] + 0.9); src(c, PIB + ': CMV (18th Amendment) Rules, 2026', t, 0.2); return
    if t < cu['h3']:
        k = cu['h2']; on_ground(c, person('office', (60, 80, 130), 1, 420), 880, dy=20); pin(c, 'AUTHORISED DEALER', 'dark', 34, 860, 880, t, k + 0.3)
        on_ground(c, hatchback(CAR_C, 520), 380 - 700 * (1 - eo((t - k) / 0.8)), dy=12)
        pop_in(c, treaty_doc(380, 'FORM 29C', 'OWNER', 'DEALER', signed=(eo(prog(t, k + 1.2, 1.0)), eo(prog(t, k + 1.8, 1.0)))), 420, 640, t, k + 0.8, rot=-3)
        pin(c, 'TELLS THE RTO', 'gold', 46, 420, 420, t, k + 2.6)
        src(c, PIB + ': Form 29C', t, k); return
    if t < cu['h4']:
        k = cu['h3']; on_ground(c, hatchback(CAR_C, 520), 380, dy=12)
        lit = min(10, int(10 * clamp((t - k - 0.2) / 1.3)) + 1)
        paste(c, day_strip(lit, 10, 980), W / 2, 650, alpha=eo(prog(t, k, 0.3)))
        pin(c, '10 DAYS TO TAKE IT BACK', 'gold', 54, W / 2, 470, t, k + 0.2)
        src(c, PIB + ': 10 days from Form 29C', t, k); return
    if t < cu['h6']:
        k = cu['h4']; on_ground(c, hatchback(CAR_C, 520), 380, dy=12)
        lit = min(6, int(6 * clamp((t - k - 0.2) / 1.6)) + 1)
        paste(c, month_tiles(lit, 6, 900, hot=t >= cu['h5']), W / 2, 600, alpha=eo(prog(t, k, 0.3)))
        if t < cu['h5']: pin(c, 'STILL UNSOLD?', 'light', 54, W / 2, 440, t, k + 0.1)
        else:
            k5 = cu['h5']; paste(c, rc_owner('DEALER', 560), 720, 960, rot=3, scale=hit_scale(t, k5 + 0.2, 0.35), alpha=eo(prog(t, k5, 0.25)))
            pin(c, 'AUTOMATICALLY', 'gold', 54, W / 2, 440, t, k5 + 1.0)
        src(c, PIB + ': after six months', t, k); return
    if t < cu['h7']:
        k = cu['h6']; dim(c, 60)
        pin(c, 'THE DEALER CAN\'T TAKE IT WITH:', 'dark', 44, W / 2, 440, t, k + 0.1)
        for i, (s, dt) in enumerate((('PENDING CHALLANS', 0.6), ('A LOAN ON IT', 1.5), ('LAPSED INSURANCE OR PUC', 2.2))):
            pin(c, s, 'red', 56, W / 2, 600 + i * 140, t, k + dt)
        src(c, PIB + ': handover not allowed', t, k); return
    k = cu['h7']; c.alpha_composite(view(USED, x=300)); dim(c, 40)
    on_ground(c, person('man', (200, 110, 60), 1, 420), 200, dy=20); on_ground(c, person('man', (70, 120, 90), 2, 410), 880, dy=20)
    on_ground(c, hatchback(CAR_C, 440), 540, dy=12); pin(c, 'SELLING TO A FRIEND?', 'light', 52, W / 2, 440, t, k + 0.1)
    pop_in(c, rc_owner('YOU', 560), W / 2, 680, t, k + 0.8, rot=-2); pin(c, 'UNTIL THE RC CHANGES', 'gold', 46, W / 2, 920, t, k + 2.2)
    src(c, J1, t, k)


def s_end(c, t, cu):
    c.alpha_composite(view(NIGHT, x=230, zoom=1.0 + 0.02 * t))
    overlay(c, lambda d, lay: (d.ellipse([170, 1160, 910, 1270], fill=(70, 72, 84, 255), outline=(30, 30, 36, 255), width=5), d.ellipse([200, 1150, 880, 1240], fill=(120, 122, 136, 255), outline=(30, 30, 36, 255), width=4)))
    on_ground(c, hatchback(CAR_C, 620), W / 2, dy=-150)
    kick = cu['i1']; k2 = kick + 1.45
    if t < k2:
        slam(c, ("SELLING DIDN'T", 'FREE HIM.'), 150, ('',), W / 2, 600, t, kick + 0.05)
        return
    p2 = prog(t, k2, 0.35)
    paste(c, banner(('SIX MONTHS', 'WITH A DEALER CAN.'), 170, gold_words=('SIX', 'MONTHS', 'CAN.')), W / 2, 580, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    boom_t = kick + DURS['i1'] - 0.35
    if boom_t <= t < boom_t + 0.3:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, boom_t, 0.3))))))
    qb = prog(t, boom_t + 0.1, 0.35)
    if qb > 0:
        box = Image.new('RGBA', (940, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 939, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
        q = ptext('Know someone selling their old car this month?', 34, (255, 255, 255)); box.alpha_composite(q, (470 - q.width // 2, 30))
        q = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(q, (470 - q.width // 2, 98))
        paste(c, box, W / 2, 1375, alpha=eo(qb))


FN = {'hook': s_hook, 'sale': s_sale, 'chain': s_chain, 'crash': s_crash, 'tribunal': s_tribunal, 'supreme': s_supreme, 'santro': s_santro, 'rule': s_rule, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year=YEAR.get(name), sepia_amt=SEP.get(name, 0.0))
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (0.6, 'tick'), (S_['a2'], 'stamp'), (S_['a3'] + 0.1, 'tick'), (S_['a3'] + 1.4, 'hit'), (S_['a4'] + 0.1, 'tick')]
    ev += [(S_['b1'] + 0.6, 'tick'), (S_['b2'], 'whoosh'), (S_['b2'] + 0.55, 'whoosh'), (S_['b2'] + 1.3, 'whoosh'), (S_['b3'] + 0.05, 'stamp')]
    ev += [(S_['c1'] + 0.2, 'whoosh'), (S_['c2'] + 0.35, 'whoosh'), (S_['c2'] + 0.9, 'whoosh'), (S_['c3'] + 1.0, 'stamp'), (S_['c3'] + 1.6, 'hit')]
    ev += [(S_['d2'] + 0.15, 'hit'), (S_['d2'] + 0.3, 'tick'), (S_['d3'] + 0.5, 'stamp')]
    ev += [(S_['e1'] + 0.05, 'stamp'), (S_['e2'] + 0.3, 'rise'), (S_['e2'] + 1.4, 'hit'), (S_['e3'] + 1.2, 'stamp'), (S_['e4'] + 0.2, 'tick'), (S_['e4'] + 1.3, 'whoosh'), (S_['e5'] + 0.5, 'tick')]
    ev += [(S_['f1'] + 0.2, 'hit'), (S_['f2'] + 0.1, 'tick'), (S_['f3'] + 0.1, 'tick'), (S_['f4'] + 0.9, 'stamp'), (S_['f4'] + 1.4, 'hit')]
    ev += [(S_['g1'] + 1.0 + k * 0.06, 'tick') for k in range(0, 27, 2)] + [(S_['g1'] + 2.65, 'hit'), (S_['g2'] + 0.2, 'tick'), (S_['g3'] + 0.05, 'stamp')]
    ev += [(S_['h1'] + 0.05, 'stamp'), (S_['h2'] + 0.8, 'tick'), (S_['h2'] + 2.6, 'tick')] + [(S_['h3'] + 0.2 + k * 0.13, 'tick') for k in range(10)]
    ev += [(S_['h4'] + 0.2 + k * 0.27, 'tick') for k in range(6)] + [(S_['h5'] + 0.2, 'hit'), (S_['h5'] + 1.0, 'tick')]
    ev += [(S_['h6'] + dt, 'stamp') for dt in (0.6, 1.5, 2.2)] + [(S_['h7'] + 0.8, 'tick'), (S_['h7'] + 2.2, 'tick')]
    ev += [(S_['i1'] + 0.05, 'hit'), (S_['i1'] + 1.45, 'hit'), (S_['i1'] + DURS['i1'] - 0.35, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=47, drop=S_['i1'] - 0.4)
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
    elif mode == 'cues':
        for name, s0, s1 in T.bounds:
            ts = []
            for k in dict(SCENES)[name]: a = T.start[k]; ts += [a + 0.5, a + DURS[k] * 0.6, a + DURS[k] - 0.05]
            n = len(ts); cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
            for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
            sh_.save(f'{D}/chk/cues_{name}.jpg', quality=85); print(name, flush=True)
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
