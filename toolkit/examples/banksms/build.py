"""Bank SMS alerts (24 Dec 2026, 1:30 PM): from 1 Jan 2027 banks need not text you for electronic payments of Rs 500 or less
(RBI directions of 24 Jun 2026); HDFC, ICICI, Canara changes; why the SMS exists (2009 card alerts, 2017 mandatory SMS);
UPI's 24.7 billion payments; email stays; and the twist: the reporting clock now starts at the payment, not the alert.
TRIAL=1 builds the trial-reel opening (a paradox) for the hook scene only.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/banksms'
TRIAL = os.environ.get('TRIAL') == '1'
ALL = json.load(open('/home/claude/tts/banksms.json'))
LINES = [r for r in ALL if (r[0] not in ('a1', 'a2') if TRIAL else r[0] not in ('a1t', 'a2t'))]
DURS = json.load(open(f'{D}/vo/durs.json'))
HK = ['a1t', 'a2t'] if TRIAL else ['a1', 'a2']
SCENES = [('hook', HK), ('y2009', ['b1', 'b2', 'b3', 'b4']), ('upi', ['c1', 'c2', 'c3', 'c4']), ('fee', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']),
          ('banks', ['e1', 'e2', 'e3', 'e4']), ('know', ['f1', 'f2', 'f3', 'f4', 'f5']), ('rules', ['g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "Your bank won't have to text you for small payments. From January 1st.", 'b1': '2009. Indians had started paying online with cards.',
            'b3': '₹5,000 and above.', 'b4': 'By 2017, every electronic payment had to get a text.', 'c2': 'In November alone, Indians made nearly 25 billion UPI payments.',
            'c3': 'About 9,500 every second.', 'd2': 'Banks typically charged you ₹15 to ₹18 a quarter.', 'd5': 'Above ₹500, the text is a must.',
            'd6': 'At ₹500 or less? Your bank decides.', 'e2': 'HDFC: no SMS for UPI payments up to ₹500, from January 1st.',
            'e3': 'ICICI: none for any electronic payment up to ₹500, from January 7th.', 'e4': 'Canara: texts only for debits above ₹200.',
            'g3': "If someone else's breach took it, report within 5 days. You lose nothing.", 'g5': '85%, up to ₹25,000. Once in your life.'})
BLUE, ORANGE, LILAC, GREEN, NAVYB = (58, 78, 160), (236, 150, 56), (196, 208, 250), (36, 130, 80), (40, 56, 110)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
ST = street_world(('CHAI', 'KIRANA STORE', 'SABZI', 'MEDICAL', 'DHABA'), seed=7)
OLDST = street_world(('CYBER CAFE', 'STD PCO', 'BOOK STALL', 'KIRANA STORE', 'TAILOR'), seed=3)
RBI = city_world(label='RESERVE BANK'); CITY = city_world(label='YOUR BANK', seed=9)
HOME = living_room(night=True)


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
def crowd(c, t, n=6, speed=26, h=320, dy=44, x0=-60):
    for i in range(n): on_ground(c, person(('man', 'woman', 'office', 'elder')[i % 4], COLS[i % 6], i, h), x0 + i * 1240 / n + (t * speed) % (1240 / n), dy=dy + walk_y(t + i * 0.3))
def ping(c, x, y, t, t0, col=GOLD):
    q = (t - t0) % 1.2
    if t >= t0 and q < 0.9:
        a = int(220 * (1 - q / 0.9)); r = 30 + 90 * q
        overlay(c, lambda d, lay: [d.arc([x - r - k * 26, y - r - k * 26, x + r + k * 26, y + r + k * 26], 200, 340, fill=col + (a,), width=7) for k in range(2)])


@functools.lru_cache(maxsize=256)
def sms_phone(w=460, msgs=(), title='BANK ALERTS', silent=False):
    """A generic phone with an SMS inbox: msgs = ((text, alpha 0..1, style), ...); style 'ok' | 'red' | 'ghost'.
    silent=True draws a crossed bell on an empty screen."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (240, 238, 232), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.13], NAVYB, ol=None, r=int(w * 0.07)); p.rect([w * 0.06, h * 0.10, w * 0.94, h * 0.13], NAVYB, ol=None)
    p.text(title, w / 2, h * 0.093, int(w * 0.065), (255, 255, 255))
    im = p.img(); y = h * 0.17
    for txt, a, sty in msgs:
        if a <= 0.01: y += w * 0.21; continue
        b = Pen(int(w * 0.84), int(w * 0.17)); fill = {'ok': (255, 255, 255), 'red': (255, 228, 222), 'ghost': (240, 238, 232)}[sty]
        ol = {'ok': (196, 192, 184), 'red': RED, 'ghost': (150, 146, 140)}[sty]
        b.rect([2, 2, w * 0.84 - 2, w * 0.17 - 2], fill, ol=ol, lw=3, r=int(w * 0.04))
        b.text(txt, w * 0.42, w * 0.085, int(w * 0.06), INK if sty != 'ghost' else (130, 126, 120))
        bi = b.img()
        if a < 1: bi.putalpha(bi.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(bi, (int(w * 0.08), int(y))); y += w * 0.21
    if silent:
        q = Pen(int(w * 0.5), int(w * 0.5)); s = w * 0.5
        q.poly([(s * 0.25, s * 0.68), (s * 0.3, s * 0.35), (s * 0.5, s * 0.2), (s * 0.7, s * 0.35), (s * 0.75, s * 0.68)], (200, 196, 188), lw=4)
        q.ell([s * 0.43, s * 0.68, s * 0.57, s * 0.8], (200, 196, 188), lw=4); q.line([(s * 0.18, s * 0.82), (s * 0.82, s * 0.18)], RED, 9)
        im.alpha_composite(q.img(), (int(w * 0.25), int(h * 0.42)))
    return im


@functools.lru_cache(maxsize=8)
def bank_card(w=300, col=(58, 78, 160)):
    h = int(w * 0.63); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], col, lw=4, r=int(w * 0.07))
    p.rect([w * 0.1, h * 0.3, w * 0.28, h * 0.52], (231, 184, 74), lw=3, r=6); p.rect([w * 0.1, h * 0.68, w * 0.9, h * 0.76], (220, 224, 240), ol=None, r=4)
    p.text('CARD', w * 0.76, h * 0.2, int(w * 0.09), (255, 255, 255)); return p.img()


@functools.lru_cache(maxsize=16)
def mail_card(line, w=640):
    h = int(w * 0.36); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 244), lw=4, r=24)
    p.rect([w * 0.05, h * 0.2, w * 0.27, h * 0.8], GOLD, lw=4, r=10); p.line([(w * 0.05 + 6, h * 0.22), (w * 0.16, h * 0.52), (w * 0.27 - 6, h * 0.22)], INK, 4)
    p.text('EMAIL ALERT', w * 0.62, h * 0.33, int(w * 0.06), (120, 110, 100)); p.text(line, w * 0.62, h * 0.63, int(w * 0.068), INK); return p.img()


@functools.lru_cache(maxsize=32)
def day_strip(lit, n=5, w=880, hot=False):
    """n day tiles (DAY 1..n); the first `lit` are filled."""
    tw = (w - (n - 1) * 18) / n; p = Pen(w, int(tw * 1.1))
    for i in range(n):
        x = i * (tw + 18); on = i < lit
        p.rect([x + 2, 2, x + tw - 2, tw * 1.1 - 2], (GOLD if not hot else (240, 120, 100)) if on else (60, 62, 74), lw=4, r=16)
        p.text('DAY', x + tw / 2, tw * 0.32, int(tw * 0.2), INK if on else (170, 170, 180)); p.text(str(i + 1), x + tw / 2, tw * 0.72, int(tw * 0.42), INK if on else (170, 170, 180))
    return p.img()


@functools.lru_cache(maxsize=16)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    tb = text_img(big, 'anton', 150 * 2, col)
    if tb.width > (w - 60) * 2: tb = tb.resize((int((w - 60) * 2), int(tb.height * (w - 60) * 2 / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w - tb.width / 2), int(2 * 128 - tb.height / 2)))
    p.text(small, w / 2, 236, 40, WHITE); return p.img()


@functools.lru_cache(maxsize=4)
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


@functools.lru_cache(maxsize=4)
def banks_world():
    c = sky(1500, H).copy()
    for i in range(4): c.alpha_composite(cloud(240, i + 4), (60 + i * 380, 300 + (i % 2) * 80))
    c.alpha_composite(skyline(1500, 560, 31), (0, GROUND - 560)); c.alpha_composite(road(1500, H - GROUND), (0, GROUND))
    return c


BW = banks_world()
BANK_IMS = {n: bank(n, 380) for n in ('HDFC BANK', 'ICICI BANK', 'CANARA BANK')}


def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))


def q10(x): return round(clamp(x) * 10) / 10
SMALL = (('₹20 paid: CHAI STALL', 'ok'), ('₹60 paid: AUTO', 'ok'), ('₹45 paid: KIRANA', 'ok'), ('₹80 paid: SABZI', 'ok'))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    ask = cu[HK[1]]; c.alpha_composite(view(ST, x=210, zoom=1.0 + 0.012 * t)); crowd(c, t, 5, 20, 300)
    fade = q10(1 - (t - 0.6) / 2.4)
    msgs = tuple((s, fade, sty) for s, sty in SMALL) if fade > 0 else ()
    if t >= ask: msgs += (('₹450 paid: ???', q10((t - ask - 0.3) / 0.5), 'red'),)
    sh = math.sin(t * 34) * 8 * (1 - prog(t, 0, 0.5)) + 2.5 * math.sin(t * 6)
    paste(c, sms_phone(400, msgs, 'BANK ALERTS'), W / 2 + sh, 1070, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t), rot=swing(t, 1.5, 3))
    if TRIAL:
        if t >= 1.4: coin_flow(c, [(W / 2 + 180, 1000), (880, 900), (960, 1250)], t, 4, 0.6, 70)
        big = (('TEXTS LESS.', 'PAYS MORE.'), ('PAYS', 'MORE.')); after = ('SO WHAT\'S THE CATCH?', 'red', 48)
    else:
        big = (('NO SMS', 'UP TO ₹500'), ('₹500',)); after = ("HOW WILL YOU KNOW IF ONE ISN'T YOURS?", 'red', 38)
    if t < ask: paste(c, banner(big[0], 170, gold_words=big[1]), W / 2, 445, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
    else:
        paste(c, banner(big[0], 120, gold_words=big[1]), W / 2, 395, alpha=0.95)
        pin(c, after[0], after[1], after[2], W / 2, 610, t, ask + 0.1)
    if 2.0 <= t < ask: pin(c, 'FROM 1 JAN 2027', 'gold', 44, W / 2, 660, t, 2.0)


def s_2009(c, t, cu):
    k2, k3, k4 = cu['b2'], cu['b3'], cu['b4']
    if t < k2:
        c.alpha_composite(view(OLDST, x=150 + 12 * t)); on_ground(c, person('office', BLUE, 1, 380), 330, dy=40 + walk_y(t, 1.2))
        paste(c, monitor(460, (46, 124, 84), ('SHOP ONLINE', 'PAY BY CARD')), 720, 960, rot=0)
        pop_in(c, bank_card(260), 520 + 30 * math.sin(t * 2), 760, t, 0.9, rot=-10 + swing(t, 4))
        pin(c, 'PAYING ONLINE, WITH CARDS', 'light', 46, W / 2, 440, t, 0.3); return
    c.alpha_composite(view(RBI, x=210 + 5 * (t - k2)))
    if t < k4:
        pop_in(c, clipboard('RBI CIRCULAR, 18 FEB 2009', ('ONLINE ALERTS TO CARDHOLDERS', 'CARD-NOT-PRESENT PAYMENTS', '₹5,000 AND ABOVE', 'MUST BE IN PLACE BY 1 AUG 2009'),
                                p=clamp((t - k2 - 0.4) / 2.6), w=640), W / 2, 760, t, k2 + 0.05)
        if t >= k3: pop_in(c, pill('₹5,000+', 'gold', 110), W / 2, 1180, t, k3 + 0.05, extra=hit_scale(t, k3 + 0.3))
        src(c, 'RBI circular, 18 Feb 2009', t, k2); return
    dim(c, 40)
    pop_in(c, quote_card(('"The SMS alerts shall', 'mandatorily be sent', 'to the customers"'), 860, 54), W / 2, 640, t, k4 + 0.05)
    pin(c, 'FOR ELECTRONIC BANKING PAYMENTS', 'gold', 40, W / 2, 880, t, k4 + 1.0)
    src(c, 'RBI circular, 6 Jul 2017', t, k4)


def s_upi(c, t, cu):
    k2, k3, k4 = cu['c2'], cu['c3'], cu['c4']; c.alpha_composite(view(ST, x=160 + 18 * t)); crowd(c, t, 7, 34, 320)
    if t < k2:
        pop_in(c, banner(('THEN CAME UPI',), 140, gold_words=('UPI',)), W / 2, 520, t, 0.05, extra=hit_scale(t, 0.1))
        for i in range(4): ping(c, 150 + i * 260, 900, t, 0.4 + i * 0.25)
        return
    if t < k3:
        pop_in(c, num_card('24.7 BILLION', 'UPI PAYMENTS IN NOVEMBER 2026'), W / 2, 600, t, k2 + 0.1, extra=hit_scale(t, k2 + 2.2))
        src(c, 'NPCI data, via Business Today and Inc42 (1 Dec 2026)', t, k2); return
    if t < k4:
        n = int(9500 * eo((t - k3 - 0.1) / 1.6)) // 50 * 50; dim(c, 40)
        paste(c, num_card(f'{n:,}', 'UPI PAYMENTS, EVERY SECOND'), W / 2, 600, scale=hit_scale(t, k3 + 1.7))
        for i in range(5): ping(c, 120 + i * 210, 1000, t, k3 + i * 0.17)
        src(c, 'Business Today (1 Dec 2026), November average', t, k3); return
    u = t - k4; shown = min(3, int(u / 0.75) + 1)
    items = (('CHAI', 260), ('AUTO', 540), ('SABZI', 820))
    for i in range(shown): pin(c, items[i][0], 'gold', 54, items[i][1], 420, t, k4 + i * 0.75)
    msgs = tuple((SMALL[i][0], 1.0, 'ok') for i in range(shown if u < 2.4 else 4))
    paste(c, sms_phone(400, msgs, 'BANK ALERTS'), W / 2, 920, rot=swing(t, 1.5, 3)); ping(c, W / 2 + 190, 640, t, k4)


def s_fee(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'd{i}'] for i in range(2, 7))
    if t < k3:
        c.alpha_composite(view(CITY, x=210 + 6 * t)); on_ground(c, person('woman', (196, 62, 92), 2, 380), 230, dy=40 + walk_y(t, 1.1))
        if t < k2:
            msgs = tuple((s, 1.0, 'ok') for s, _ in SMALL) + (('₹30 paid: CHAI STALL', 1.0, 'ok'), ('₹15 paid: PARKING', 1.0, 'ok'))
            paste(c, sms_phone(380, msgs, 'BANK ALERTS'), 760, 900, rot=swing(t, 2, 3)); pin(c, 'WHO PAID FOR ALL THOSE TEXTS?', 'red', 46, W / 2, 420, t, 0.1); return
        coin_flow(c, [(300, 1000), (560, 880), (820, 1000)], t, 5, 0.5, 64)
        pop_in(c, num_card('₹15 TO ₹18', 'A QUARTER, A TYPICAL SMS CHARGE', 880), W / 2, 560, t, k2 + 0.1, extra=hit_scale(t, k2 + 1.6))
        src(c, 'UNI (9 Dec 2026); Outlook Business (8 Jul 2026)', t, k2); return
    if t < k5:
        c.alpha_composite(view(RBI, x=210)); dim(c, 30)
        pop_in(c, clipboard('RBI DIRECTIONS, 24 JUN 2026', ('FOR PAYMENTS FROM 1 JAN 2027', 'SMS ALERTS', 'EMAIL ALERTS', 'WHO PAYS FOR A FRAUD'), p=clamp((t - 0.3) / 2.2), w=640), W / 2, 760, t, k3 + 0.05)
        if t >= k4: fstamp(c, 'NO CHARGE FOR THE SMS', W / 2, 820, t, k4 + 0.25, 88, GREEN)
        src(c, 'RBI, Third Amendment Directions, 24 Jun 2026', t, k3); return
    c.alpha_composite(view(CITY, x=210)); dim(c, 70)
    paste(c, sms_phone(430, (('₹750 paid: SHOES', 1.0, 'ok'),), 'BANK ALERTS'), 280, 880, rot=swing(t, 1.5, 3)); ping(c, 420, 520, t, 0.2, (90, 200, 120))
    pin(c, 'ABOVE ₹500', 'light', 46, 280, 390, t, 0.1); pin(c, 'SMS IS A MUST', 'dark', 40, 280, 1340, t, 0.6)
    if t >= k6:
        paste(c, sms_phone(430, (('₹300 paid: ?', q10(1 - (t - k6 - 0.6) / 1.2), 'ghost'),), 'BANK ALERTS'), 800, 880, rot=swing(t + 1, 1.5, 3))
        pin(c, '₹500 OR LESS', 'light', 46, 800, 390, t, k6 + 0.05); pin(c, 'YOUR BANK DECIDES', 'gold', 40, 800, 1340, t, k6 + 1.2)
    src(c, 'RBI directions of 24 Jun 2026, para 76D', t, 0.1)


def s_banks(c, t, cu):
    k2, k3, k4 = cu['e2'], cu['e3'], cu['e4']; c.alpha_composite(view(BW, x=210 + 4 * t))
    hot = 0 if t < k2 else 1 if t < k3 else 2 if t < k4 else 3
    xs = (210, 540, 870)
    for i, n in enumerate(('HDFC BANK', 'ICICI BANK', 'CANARA BANK')):
        im = BANK_IMS[n]; on = hot == 0 or hot == i + 1
        paste(c, im, xs[i], GROUND - im.height / 2 * 0.86, scale=0.86 * (1.08 if hot == i + 1 else 1), alpha=1 if on else 0.35)
    if hot == 0: pin(c, 'BANKS HAVE DECIDED', 'dark', 56, W / 2, 470, t, 0.05); return
    x = xs[hot - 1]
    if hot < 3:
        pop_in(c, calendar_page('JAN 2027', '1' if hot == 1 else '7', 320), x, 720, t, (k2, k3)[hot - 1] + 0.1, rot=swing(t, 2))
        lab = ('NO SMS: UPI UP TO ₹500', 'NO SMS: ANY E-PAYMENT UP TO ₹500')[hot - 1]
        pin(c, lab, 'gold', 44, W / 2, 400, t, (k2, k3)[hot - 1] + 0.4)
        if hot == 1: pin(c, 'EMAIL CONTINUES', 'light', 40, 700, 560, t, k2 + 2.2)
    else:
        pin(c, 'FROM 1 JAN 2027', 'light', 42, W / 2, 400, t, k4 + 0.1); pop_in(c, num_card('ABOVE ₹200', 'ONLY THESE DEBITS GET AN SMS', 820), W / 2, 680, t, k4 + 0.6)
    src(c, 'Business Today (14 and 22 Dec 2026); Outlook Money (21 Dec 2026)', t, k2)


def s_know(c, t, cu):
    k2, k3, k4, k5 = (cu[f'f{i}'] for i in range(2, 6)); c.alpha_composite(view(HOME, x=210 + 5 * t))
    on_ground(c, person('man', ORANGE, 0, 400), 250, dy=40 + walk_y(t, 0.8))
    if t < k2:
        pop_in(c, banner(('SO HOW WILL', 'YOU KNOW?'), 140, gold_words=('KNOW?',)), W / 2, 560, t, 0.05, extra=hit_scale(t, 0.1)); return
    if t < k4:
        q = eo((t - k2 - 0.1) / 0.6); paste(c, mail_card('₹300 debited via UPI', 680), W / 2 + 900 * (1 - q), 640, rot=-4 * (1 - q))
        pin(c, 'EMAIL: EVERY PAYMENT', 'gold', 48, W / 2, 420, t, k2 + 0.6)
        if t >= k3: pin(c, 'IF YOUR BANK HAS YOUR EMAIL', 'red', 42, W / 2, 870, t, k3 + 0.05)
        src(c, 'RBI directions of 24 Jun 2026, para 76E', t, k2); return
    if t < k5:
        res = (('₹20  CHAI STALL', False), ('₹60  AUTO', False), ('₹300  KIRANA', True), ('₹45  SABZI', False))
        pop_in(c, search_phone(420, '', res, shown=int(1 + (t - k4) / 0.35), title='PAYMENT HISTORY'), 720, 860, t, k4 + 0.05, rot=swing(t, 1.5, 3))
        pin(c, 'YOUR UPI APP', 'light', 46, 720, 420, t, k4 + 0.1); return
    paste(c, sms_phone(400, (), 'BANK ALERTS', silent=True), 720, 880, rot=swing(t, 1, 2)); pin(c, 'NO BUZZ', 'dark', 60, 720, 420, t, k5 + 0.3)


def s_rules(c, t, cu):
    k2, k3, k4, k5, k6, k7 = (cu[f'g{i}'] for i in range(2, 8))
    if t < k2:
        c.alpha_composite(view(HOME, x=210)); dim(c, 130)
        pop_in(c, banner(('THE PART MOST', 'PEOPLE MISSED'), 130, gold_words=('MISSED',)), W / 2, 600, t, 0.05, extra=hit_scale(t, 0.1)); return
    if t < k4:
        c.alpha_composite(view(HOME, x=210)); dim(c, 110)
        if t < k3:
            paste(c, sms_phone(330, (('₹450 paid: ???', 1.0, 'red'),), 'BANK ALERTS'), 270, 900, rot=swing(t, 1.5, 3)); on_ground(c, stranger(380), 850, dy=40)
            coin_flow(c, [(380, 820), (620, 760), (820, 900)], t, 5, 0.55, 60); pin(c, 'WHO PAYS?', 'red', 70, W / 2, 430, t, k2 + 0.4); return
        lit = min(5, int((t - k3 - 0.3) / 0.35) + 1) if t >= k3 + 0.3 else 0
        pin(c, "SOMEONE ELSE'S BREACH", 'light', 48, W / 2, 420, t, k3 + 0.05); pop_in(c, day_strip(lit), W / 2, 680, t, k3 + 0.1)
        pin(c, 'REPORT WITHIN 5 DAYS', 'gold', 46, W / 2, 900, t, k3 + 1.2)
        if t >= k3 + 2.6: fstamp(c, 'YOU LOSE NOTHING', W / 2, 1110, t, k3 + 2.7, 100, GREEN)
        src(c, 'RBI directions of 24 Jun 2026, para 76M', t, k3); return
    if t < k6:
        c.alpha_composite(view(RBI if t < k5 else HOME, x=210)); dim(c, 60 if t < k5 else 120)
        if t < k5:
            on_ground(c, person('elder', COLS[1], 1, 380), 240, dy=40 + walk_y(t, 0.9)); coin_flow(c, [(760, 1000), (520, 900), (300, 1000)], t, 5, 0.5, 64)
            pin(c, 'TRICKED INTO PAYING?', 'red', 54, W / 2, 430, t, k4 + 0.1); pin(c, 'A NEW RBI SCHEME', 'gold', 46, W / 2, 540, t, k4 + 1.0); return
        pop_in(c, num_card('85%', 'UP TO ₹25,000, ONCE IN A LIFETIME'), W / 2, 560, t, k5 + 0.05, extra=hit_scale(t, k5 + 0.2))
        pin(c, 'LOSSES UP TO ₹50,000', 'light', 40, W / 2, 790, t, k5 + 1.4); pin(c, 'REPORT TO 1930 AND YOUR BANK IN 5 DAYS', 'light', 36, W / 2, 880, t, k5 + 2.2)
        src(c, 'RBI directions of 24 Jun 2026, para 76T (losses in 2027)', t, k5); return
    c.alpha_composite(view(HOME, x=210)); dim(c, 120)
    if t < k7:
        paste(c, sms_phone(330, (('₹450 paid: ???', 1.0, 'red'),), 'BANK ALERTS'), 280, 900); ping(c, 380, 600, t, k6 + 0.2, RED)
        paste(c, wall_clock(150, 12 + clamp(t - k6 - 1.0) * (t - k6) * 0.8), 790, 880)
        pin(c, '2017 RULE', 'light', 50, W / 2, 420, t, k6 + 0.05); pin(c, "3 WORKING DAYS FROM THE BANK'S ALERT", 'gold', 38, W / 2, 520, t, k6 + 0.7)
        src(c, 'RBI circular, 6 Jul 2017', t, k6); return
    paste(c, sms_phone(330, (), 'BANK ALERTS', silent=True), 280, 900); coin_flow(c, [(280, 1150), (520, 1250), (760, 1150)], t, 3, 0.6, 60)
    paste(c, wall_clock(150, 12 + (t - k7) * 0.9), 790, 880)
    pin(c, 'FROM 1 JAN 2027', 'light', 50, W / 2, 420, t, k7 + 0.05); pin(c, '5 DAYS FROM THE PAYMENT', 'gold', 46, W / 2, 520, t, k7 + 0.6)
    src(c, 'RBI directions of 24 Jun 2026, paras 76M and 76T', t, k7)


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.47; z = k + d - 0.55
    c.alpha_composite(view(HOME, x=210)); dim(c, 130)
    paste(c, sms_phone(230, (), 'BANK ALERTS', silent=True), 200, 1090, alpha=0.9); paste(c, wall_clock(115, 12 + t * 1.2), 880, 1090)
    q = prog(t, k, 0.3); paste(c, banner(('BELOW ₹500,', 'YOUR PHONE GOES QUIET.'), 96, gold_words=('QUIET.',)), W / 2, 400, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('YOUR 5-DAY CLOCK', "DOESN'T."), 136, gold_words=("DOESN'T.",)), W / 2, 760, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Will you miss the small-payment texts?', t, z + 0.2)


FN = {'hook': s_hook, 'y2009': s_2009, 'upi': s_upi, 'fee': s_fee, 'banks': s_banks, 'know': s_know, 'rules': s_rules, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    yr = None; sep = 0
    if name == 'y2009': yr, sep = ('2017', 0.25) if t >= cu['b4'] else ('2009', 0.6)
    if name == 'rules' and cu['g6'] <= t < cu['g7']: yr = '2017'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a(HK[0], (0.0, 'hit'), (2.0, 'tick')); a(HK[1], (0.1, 'hit'))
    a('b1', (0.3, 'tick'), (0.9, 'tick')); a('b2', (0.05, 'whoosh'), (0.6, 'tick')); a('b3', (0.05, 'hit')); a('b4', (0.05, 'tick'), (1.0, 'tick'))
    a('c1', (0.05, 'hit'), (0.4, 'tick'), (0.65, 'tick'), (0.9, 'tick')); a('c2', (0.1, 'hit')); a('c3', (0.1, 'rise'), (1.7, 'hit')); a('c4', (0.0, 'tick'), (0.75, 'tick'), (1.5, 'tick'))
    a('d1', (0.1, 'tick')); a('d2', (0.1, 'hit')); a('d3', (0.05, 'whoosh')); a('d4', (0.25, 'stamp')); a('d5', (0.1, 'tick'), (0.6, 'tick')); a('d6', (0.05, 'tick'), (1.2, 'hit'))
    a('e1', (0.05, 'tick')); a('e2', (0.1, 'tick'), (0.4, 'hit'), (2.2, 'tick')); a('e3', (0.1, 'tick'), (0.4, 'hit')); a('e4', (0.1, 'tick'), (0.6, 'hit'))
    a('f1', (0.05, 'hit')); a('f2', (0.1, 'whoosh'), (0.6, 'tick')); a('f3', (0.05, 'tick')); a('f4', (0.05, 'tick')); a('f5', (0.3, 'tick'))
    a('g1', (0.05, 'hit')); a('g2', (0.4, 'tick')); a('g3', (0.05, 'tick'), (1.2, 'tick'), (2.7, 'stamp')); a('g4', (0.1, 'tick'), (1.0, 'tick'))
    a('g5', (0.05, 'hit'), (1.4, 'tick'), (2.2, 'tick'), (3.0, 'tick')); a('g6', (0.05, 'tick'), (0.7, 'tick')); a('g7', (0.05, 'whoosh'), (0.6, 'hit'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.47, 'hit'), (DURS['i1'] - 0.55, 'boom'))
    out = 'mix_trial' if TRIAL else 'mix_full'
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/{out}.wav', f'{D}/mix_voice{"_t" if TRIAL else ""}.wav', seed=67, drop=S_['i1'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    PARTS = f'{D}/parts_trial' if TRIAL else f'{D}/parts'
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f{"t" if TRIAL else ""}_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':
        for n, ks in SCENES:
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            sheet(('tcue_' if TRIAL else 'cue_') + n, [x for k in ks for x in (T.start[k] + DURS[k] * 0.45, T.start[k] + DURS[k] - 0.05)])
    elif mode == 'scene':
        os.makedirs(PARTS, exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{PARTS}/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
