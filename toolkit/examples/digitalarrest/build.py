"""Digital arrest reel (15 Dec 2026, 1:30 PM): your parents could get "arrested" today, on a video call. The police are fake.
The scam told through a Hyderabad retiree (25 Nov-13 Dec 2026, Rs 1.22 crore) and the man whose bank account took another
victim's money (arrested 14 Dec 2026). Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/digital'
LINES = json.load(open('/home/claude/tts/digital.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('call', ['b1', 'b2', 'b3', 'b4']), ('trap', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('money', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']), ('mule', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']),
          ('big', ['f1', 'f2', 'f3', 'f4']), ('law', ['g1', 'g2', 'g3']), ('why', ['h1', 'h2', 'h3']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Your parents could get "arrested" today. On a video call.', 'b1': '25 November. A retired man in Hyderabad gets a call.',
            'c2': '"You are under digital arrest."', 'c5': 'They even send a "Supreme Court order". Also fake.',
            'd4': 'So, over 11 days, he moves his savings and his fixed deposits.', 'd5': '₹1.22 crore.', 'd6': 'On the 12th, they call again. Good news. Case closed.',
            'e4': 'And a stranger, they say, offered him 6% to use his account.', 'e5': '₹1.25 crore landed in it. From a man of 81.',
            'f2': 'In 2024, India logged over 1 lakh complaints.'})
OK_C = (46, 160, 90)
DAY, NIGHT, OPEN = living_room(), living_room(night=True), living_room(night=True, door=True)
HYD = hyderabad_world()
MP = '"MUMBAI POLICE"'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col)
        if tx.width > w - 50: tx = tx.resize((w - 50, int(tx.height * (w - 50) / tx.width)), Image.LANCZOS)
        im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def xmark(c, x, y, s, p=1.0, col=RED, lw=16):
    if p <= 0: return
    def fn(d, lay):
        a = min(1, p * 2); b = clamp(p * 2 - 1)
        d.line([(x - s, y - s), (x - s + 2 * s * a, y - s + 2 * s * a)], fill=col + (255,), width=lw)
        if b > 0: d.line([(x + s, y - s), (x + s - 2 * s * b, y - s + 2 * s * b)], fill=col + (255,), width=lw)
    overlay(c, fn)
def talk(t): return 1 if math.sin(t * 17) + 0.5 * math.sin(t * 7.3) > 0.1 else 0
def clock(s): s = int(s); return f'{s // 60:02d}:{s % 60:02d}' if s < 3600 else f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}'
def cop_phone(w, t, base=0, talking=True, name=MP): return video_phone(w, 'cop', name, clock(base + t), talk(t) if talking else 0)
def spot(c, x, y, r, a=170):
    """Darken everything except a soft circle (a lonely pool of light)."""
    c.alpha_composite(_spot(int(x), int(y), int(r), a))
@functools.lru_cache(maxsize=4)
def _spot(x, y, r, a):
    m = Image.new('L', (W // 4, H // 4), a); ImageDraw.Draw(m).ellipse([(x - r) / 4, (y - r) / 4, (x + r) / 4, (y + r) / 4], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BICUBIC); im = Image.new('RGBA', (W, H), (10, 12, 30, 255)); im.putalpha(m); return im
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-8, dur=0.3):
    """stamp() on a solid cream plate, so it reads over any picture."""
    p = prog(t, start, dur)
    if p <= 0: return
    paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def shake(t, amp=6): return math.sin(t * 38) * amp


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(DAY, x=40, zoom=1.0 + 0.05 * t / 6)); dim(c, 120, (14, 18, 42))
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    fake = cu['a2'] + 0.15
    ph = cop_phone(430, t, 61)
    paste(c, ph, W / 2 + sh, 995, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.008 * t))
    paste(c, banner(('YOUR PARENTS', '"ARRESTED"'), 132, gold_words=('"ARRESTED"',)), W / 2 + sh, 432)
    if t < cu['a2'] + 1.2: pin(c, 'ON A VIDEO CALL', 'gold', 56, W / 2, 1225, t, cu['a1'] + 1.75)
    if t >= fake: fstamp(c, 'FAKE', W / 2, 940, t, fake, 180, RED, rot=-12)
    if t >= cu['a2'] + 1.2: pin(c, 'So why do people pay?', 'light', 50, W / 2, 1225, t, cu['a2'] + 1.2)


def s_call(c, t, cu):
    if t < cu['b2'] - 0.15:
        c.alpha_composite(view(HYD, x=60 + 260 * eio(t / 5), zoom=1.0 + 0.05 * t / 4))
        on_ground(c, person('elder', skin=0, h=340), 330 + 60 * eo(t / 3), dy=50 + walk_y(t) * (1 - prog(t, 2.2, 0.4)))
        pin(c, '25 NOV 2026', 'gold', 46, 250, 320, t, 0.1)
        pin(c, 'HYDERABAD', 'dark', 40, 790, 320, t, 0.5)
        if t > 2.2: paste(c, video_phone(170, 'none', 'UNKNOWN', ring=True), 620 + shake(t, 5), 1130, scale=0.6 + 0.4 * back(prog(t, 2.2, 0.35)), rot=shake(t, 3))
        src_pill(c, 'Source: Hyderabad Mail (14 Dec 2026). The people shown are illustrations', alpha=eo(prog(t, 0.6, 0.3)), y=1410)
        return
    c.alpha_composite(view(DAY, x=60 + 60 * eio((t - cu['b2']) / 9)))
    on_ground(c, person('elder', skin=0, h=480), 250, dy=40)
    if t < cu['b3']:
        paste(c, video_phone(400, 'none', 'UNKNOWN', clock(t - cu['b2'] + 4), self_view=False), 720, 900, scale=0.8 + 0.2 * back(prog(t, cu['b2'] - 0.15, 0.4)))
        pin(c, '"TELECOM DEPARTMENT"', 'light', 34, 720, 830, t, cu['b2'] - 0.05)
        pop_in(c, speech('Your number is on / a suspicious list.', 520, 40), 660, 420, t, cu['b2'] + 0.9)
    else:
        paste(c, cop_phone(440, t - cu['b3'], 180), 730, 870, scale=hit_scale(t, cu['b3'], 0.35))
        if t < cu['b4'] + 0.5: pin(c, 'A "policeman", says the caller', 'dark', 38, W / 2, 360, t, cu['b3'] + 0.6)
        if t >= cu['b4'] + 0.5:
            pop_in(c, card_text(('MONEY LAUNDERING',), 620, 70, 'the case they say he is linked to', RED), W / 2, 380, t, cu['b4'] + 0.5)
    src_pill(c, 'Source: Hyderabad Mail (14 Dec 2026): callers posed as the telecom department, then police', alpha=eo(prog(t, cu['b2'], 0.3)), y=1410)


def s_trap(c, t, cu):
    c.alpha_composite(view(NIGHT, x=420)); spot(c, 640, 980, 520, 150)
    on_ground(c, person('elder', skin=0, h=430), 220, dy=40)
    ph = cop_phone(400, t, 620)
    if t < cu['c5']: paste(c, ph, 610, 900, scale=1.0 + 0.03 * eio(t / 10))
    if cu['c2'] <= t < cu['c3']:
        q = prog(t, cu['c2'], 0.3)
        paste(c, banner(('DIGITAL ARREST',), 136, gold_words=('DIGITAL',)), W / 2, 420, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
    if cu['c3'] <= t < cu['c5']:
        pin(c, '1. Alone in a room', 'light', 46, W / 2, 310, t, cu['c3'])
        pin(c, '2. Always on video', 'light', 46, W / 2, 400, t, cu['c3'] + 1.2)
        pin(c, '3. Tell no one', 'red', 50, W / 2, 495, t, cu['c4'] + 0.3)
        q = prog(t, cu['c3'] + 0.4, 0.35)
        if q > 0: paste(c, padlock(120), 892, 1060, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    if t >= cu['c5']:
        q = prog(t, cu['c5'], 0.4)
        paste(c, ph, 610, 900, alpha=1 - 0.5 * q)
        paste(c, court_order(560), 560, 830 + 500 * (1 - eo(q)), rot=-3)
        if t >= cu['c5'] + 2.0: fstamp(c, 'FAKE', 560, 850, t, cu['c5'] + 2.0, 190, RED, rot=-14)
    src_pill(c, 'Source: Hyderabad Mail (14 Dec 2026)', alpha=eo(prog(t, cu['c2'], 0.3)), y=1410)


def s_money(c, t, cu):
    if t < cu['d4']:
        c.alpha_composite(view(NIGHT, x=420)); dim(c, 70, (20, 22, 46))
        paste(c, cop_phone(380, t, 3600), 800, 960)
        on_ground(c, person('elder', skin=0, h=430), 190, dy=40)
        if t < cu['d2']: pin(c, 'THE CLEVER PART', 'gold', 60, W / 2, 400, t, cu['d1'] + 0.2)
        elif t < cu['d3']:
            pop_in(c, card_text(('A BRIBE',), 420, 76), 300, 400, t, cu['d2'] + 0.5); xmark(c, 300, 400, 70, prog(t, cu['d2'] + 0.9, 0.3))
            pop_in(c, card_text(('A MONEY CHECK',), 480, 64, '"financial verification"', OK_C), 770, 410, t, cu['d2'] + 1.5)
        else:
            coin_flow(c, [(260, 1080), (440, 900), (630, 900)], t, 5, 0.6, 64)
            arrow(c, 640, 1180, 330, 1200, prog(t, cu['d3'] + 1.0, 0.6), OK_C, 12)
            pin(c, 'Innocent? You get it back', 'light', 46, W / 2, 400, t, cu['d3'] + 0.8)
            pin(c, 'the promise', 'dark', 32, 480, 1250, t, cu['d3'] + 1.2)
        src_pill(c, 'Source: the same trick in two other cases: Siasat (11 Dec 2026); PTI via Deccan Chronicle (13 Oct 2026)', alpha=eo(prog(t, cu['d2'] + 1.5, 0.3)), y=1410)
        return
    c.alpha_composite(view(DAY, x=200)); dim(c, 90)
    if t < cu['d6']:
        q = prog(t, cu['d4'], 0.35); day = 1 + int(10 * clamp((t - cu['d4'] - 0.2) / 2.8))
        left = 1 - clamp((t - cu['d4'] - 0.4) / 5.2)
        paste(c, calendar_page('DEC 2026', str(day), 330, crossed=day), 250, 600, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        pin(c, 'SAVINGS + FIXED DEPOSITS', 'dark', 36, 700, 440, t, cu['d4'] + 0.8)
        n = int(1 + 9 * left)                                                  # his pile of money shrinks, the phone's side swallows it
        paste(c, coins(n, 190), 560, 760 - coins(n, 190).height / 2 + 60)
        coin_flow(c, [(560, 740), (700, 640), (850, 720)], t, 5, 0.8, 60)
        paste(c, cop_phone(250, t, 9000, talking=False), 880, 790)
        if t >= cu['d5']:
            q5 = prog(t, cu['d5'], 0.3)
            paste(c, banner(('₹1.22 CRORE',), 170, gold_words=('₹1.22',)), W / 2, 1180, scale=1.4 - 0.4 * eo(q5), alpha=eo(q5 * 1.5))
        src_pill(c, 'Source: Hyderabad Mail & NewsMobile (Dec 2026): transfers from 1 to 11 December', alpha=eo(prog(t, cu['d4'], 0.3)), y=1410)
        return
    on_ground(c, person('elder', skin=0, h=460), 230, dy=40)
    paste(c, cop_phone(400, t, 60) if t < cu['d7'] + 0.4 else video_phone(400, 'none', 'CALL ENDED', '--:--', self_view=False), 740, 900)
    paste(c, calendar_page('DEC 2026', '12', 210, crossed=12), 190, 440, alpha=eo(prog(t, cu['d6'], 0.3)), rot=-4)
    if t < cu['d7']: fstamp(c, 'CASE CLOSED', 640, 400, t, cu['d6'] + 2.0, 92, OK_C, rot=-5)
    else: pop_in(c, card_text(('MONEY BACK: ₹0',), 620, 96, None, RED), 650, 420, t, cu['d7'] + 0.5)
    src_pill(c, 'Source: Hyderabad Mail (14 Dec 2026)', alpha=eo(prog(t, cu['d6'], 0.3)), y=1410)


def s_mule(c, t, cu):
    c.alpha_composite(view(HYD, x=40 + 340 * eio(t / 24)))
    if t < cu['e2']:
        dim(c, 110)
        coin_flow(c, [(140, 1100), (420, 820), (760, 700)], t, 7, 0.5, 84)
        paste(c, text_img('?', 'anton', 420, RED), 830, 640, scale=1 + 0.05 * math.sin(t * 5))
        pin(c, 'WHERE DOES IT GO?', 'dark', 56, W / 2, 380, t, 0.1)
        return
    if t < cu['e3']:
        pin(c, '14 DEC 2026', 'gold', 46, 250, 320, t, cu['e2']); pin(c, 'A DIFFERENT CASE', 'light', 40, 760, 320, t, cu['e2'] + 2.6)
        x = 1000 - 420 * eo((t - cu['e2']) / 1.6)
        on_ground(c, police(400), x - 190, dy=50 + walk_y(t)); on_ground(c, person('office', (120, 130, 150), 1, 370), x, dy=50 + walk_y(t + .3)); on_ground(c, police(400, 2), x + 190, dy=50 + walk_y(t + .5))
        pin(c, 'ARRESTED', 'red', 56, x, 900, t, cu['e2'] + 1.6)
        src_pill(c, 'Source: Telangana Today & NewsMeter (14 Dec 2026). He is accused; no court has ruled', alpha=eo(prog(t, cu['e2'], 0.3)), y=1410)
        return
    if t < cu['e5']:
        dim(c, 60)
        on_ground(c, person('office', (120, 130, 150), 1, 430), 250, dy=50)
        pin(c, 'POLICE SAY', 'dark', 40, W / 2, 310, t, cu['e3'])
        if t < cu['e4']:
            pop_in(c, loan_doc(380, 'LOAN'), 720, 760, t, cu['e3'] + 0.5)
            pin(c, '₹50 LAKH', 'gold', 52, 720, 1060, t, cu['e3'] + 0.8)
            if t >= cu['e3'] + 2.0: fstamp(c, 'REFUSED', 720, 740, t, cu['e3'] + 2.0, 110, RED, rot=-14)
        else:
            on_ground(c, stranger(430), 830 + 300 * (1 - eo((t - cu['e4']) / 0.7)), dy=50)
            pop_in(c, speech('6% for you. / I use your account.', 560, 46, tail='right'), 640, 700, t, cu['e4'] + 1.0)
        src_pill(c, 'Source: police, via NewsMeter (14 Dec 2026)', alpha=eo(prog(t, cu['e3'], 0.3)), y=1410)
        return
    if t < cu['e6']:
        dim(c, 90)
        on_ground(c, person('elder', skin=1, h=400), 170, dy=50); pin(c, '81 YEARS OLD', 'light', 38, 190, 900, t, cu['e5'] + 2.5)
        b = bank('HIS ACCOUNT', 460); on_ground(c, b, 760, dy=10)
        coin_flow(c, [(230, 1150), (460, 920), (700, 960)], t, 7, 0.7, 74)
        q = prog(t, cu['e5'] + 0.1, 0.3)
        paste(c, banner(('₹1.25 CRORE',), 160, gold_words=('₹1.25',)), W / 2, 480, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
        src_pill(c, 'Source: police, via Telangana Today & NewsMeter (14 Dec 2026)', alpha=eo(prog(t, cu['e5'], 0.3)), y=1410)
        return
    dim(c, 50)
    mx = 250 + 260 * eo((t - cu['e6']) / 1.4)
    if t < cu['e7']:
        on_ground(c, mule(560), mx + 40, dy=50 + walk_y(t, 3, 8)); pin(c, 'A "MULE ACCOUNT"', 'gold', 64, W / 2, 480, t, cu['e6'] + 0.3)
    else:
        on_ground(c, person('office', (120, 130, 150), 1, 400), 280, dy=50); pin(c, 'IN CUSTODY', 'dark', 44, 280, 860, t, cu['e7'] + 0.5)
        k = cu['e7'] + 1.6
        if t >= k:
            p = Pen(400, 540); p.rect([4, 4, 396, 536], (244, 230, 196), lw=5, r=6); im = p.img(); st = stranger(380)
            im.alpha_composite(st, (200 - st.width // 2, 90)); tx = text_img('MISSING', 'anton', 64, RED); im.alpha_composite(tx, (200 - tx.width // 2, 8))
            pop_in(c, im, 760, 900, t, k, rot=3)
    src_pill(c, 'Source: police, via Telangana Today & NewsMeter (14 Dec 2026)', alpha=eo(prog(t, cu['e6'], 0.3)), y=1410)


def s_big(c, t, cu):
    c.alpha_composite(view(city_world(1500, 21, 'COURT'), x=60 + 200 * eio(t / 14))); dim(c, 70)
    if t < cu['f4']:
        if t < cu['f2']: pin(c, 'HOW BIG IS THIS?', 'dark', 64, W / 2, 640, t, 0.05)
        else:
            q = prog(t, cu['f2'], 0.35); p = clamp((t - cu['f2'] - 0.5) / 1.2) / 3 if t < cu['f3'] else 1 / 3 + 2 / 3 * clamp((t - cu['f3']) / 1.0)
            paste(c, comp_bars(round(p, 2)), W / 2, 760, scale=0.7 + 0.3 * back(q), alpha=eo(q))
            pin(c, '"Digital arrest" complaints', 'dark', 42, W / 2, 400, t, cu['f2'] + 0.2)
        src_pill(c, 'Source: I4C report to the Supreme Court, via Moneylife / Bar & Bench (4 Aug 2026)', alpha=eo(prog(t, cu['f2'], 0.3)), y=1410)
        return
    on_ground(c, judge(470), 250, dy=40)
    pop_in(c, card_text(('"THE BIGGEST', 'FINANCIAL FRAUD', 'ON THE ECONOMY..."'), 660, 80, None, INK), 660, 560, t, cu['f4'] + 1.2)
    pin(c, 'Chief Justice Surya Kant', 'gold', 40, 660, 780, t, cu['f4'] + 0.5)
    src_pill(c, 'Source: Supreme Court hearing of 29 Oct 2026, via MediaNama (11 Nov 2026)', alpha=eo(prog(t, cu['f4'], 0.3)), y=1410)


@functools.lru_cache(maxsize=128)
def comp_bars(p):
    w, h = 900, 640; pn = Pen(w, h); pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=18)
    data = ((123672, '1,23,672', '2024', RED), (58249, '58,249', '2025', (222, 138, 58)), (16377, '16,377', '2026 (to June)', (90, 130, 190)))
    for i, (v, s, lab, col) in enumerate(data):
        q = eo(clamp(p * 3 - i)); x = 60 + 260 * (i + 0.5)
        if q <= 0: continue
        bh = 400 * v / 123672 * q; pn.rect([x - 85, 540 - bh, x + 85, 540], col, lw=4, r=4)
        pn.text(s, x, 540 - bh - 34, 46, INK); pn.text(lab, x, 580, 34, INK)
    pn.line([(40, 540), (w - 40, 540)], INK, 4)
    return pn.img()


def s_law(c, t, cu):
    c.alpha_composite(view(city_world(1500, 21, 'COURT'), x=300)); dim(c, 120, (40, 30, 24))
    if t < cu['g3']:
        bk = dict_book(900, 'LAW', '"DIGITAL ARREST": ?' if t < cu['g2'] else 'NO SUCH THING')
        paste(c, bk, W / 2, 760, scale=0.8 + 0.2 * back(prog(t, 0.05, 0.4)))
        mx = 300 + 200 * (0.5 - 0.5 * math.cos(t * 1.7)) if t < cu['g2'] else 330
        paste(c, magnifier(280), mx, 860 + 40 * math.sin(t * 2.3))
        if t < cu['g2']: pin(c, 'What does the law say?', 'light', 50, W / 2, 400, t, 0.2)
        else: fstamp(c, 'NOTHING', W / 2, 420, t, cu['g2'], 170, RED, rot=-5)
        src_pill(c, 'Source: PM Modi, Mann Ki Baat (27 Oct 2024): "There is no system like digital arrest in the law"', alpha=eo(prog(t, cu['g2'], 0.3)), y=1410)
        return
    t0 = cu['g3']
    for k, (im, x, lab, dt) in enumerate(((police(430), 210, 'POLICE', 0.0), (person('office', (60, 80, 130), 1, 410), 540, 'CBI', 0.8), (judge(430), 870, 'JUDGE', 1.6))):
        q = prog(t, t0 + dt, 0.35)
        if q <= 0: continue
        on_ground(c, im, x, dy=20 + 60 * (1 - eo(q)), alpha=eo(q)); pin(c, lab, 'light', 42, x, 860, t, t0 + dt + 0.1)
    if t >= t0 + 2.3:
        pop_in(c, video_phone(190, 'none', 'VIDEO', self_view=False), W / 2, 560, t, t0 + 2.3); xmark(c, W / 2, 560, 120, prog(t, t0 + 2.9, 0.4), lw=26)
    src_pill(c, 'Source: Indian Cyber Crime Coordination Centre (I4C) advisory, via PTI / ThePrint (6 Oct 2024)', alpha=eo(prog(t, t0, 0.3)), y=1410)


def s_why(c, t, cu):
    son = t >= cu['h3']
    c.alpha_composite(view(OPEN if son else NIGHT, x=420, zoom=1.0 + 0.03 * t / 9))
    if not son:
        spot(c, 420, 1150, 360, 190)
        on_ground(c, person('elder', skin=0, h=420), 260, dy=40)
        if t < cu['h2']: pin(c, 'So why do people pay?', 'light', 56, W / 2, 420, t, 0.05)
        else:
            paste(c, cop_phone(300, t, 35000), 600, 1010)
            for k, (s, x, y) in enumerate((('Stay on the call.', 420, 420), ("Don't tell anyone.", 690, 560), ('Send the money.', 400, 690))):
                pop_in(c, speech(s, 420, 42, tail='right'), x, y, t, cu['h2'] + 0.5 + k * 0.8)
        return
    on_ground(c, person('elder', skin=0, h=420), 260, dy=40)
    paste(c, video_phone(400, 'son', 'HIS SON, IN PUNE', clock(t - cu['h3']), talk(t)), 640, 960, scale=hit_scale(t, cu['h3'], 0.35))
    pop_in(c, speech('This is a fraud.', 520, 60), 520, 430, t, cu['h3'] + 1.3)
    src_pill(c, 'Source: Hyderabad Mail (14 Dec 2026). He then went to the cybercrime police', alpha=eo(prog(t, cu['h3'], 0.3)), y=1410)


def s_end(c, t, cu):
    c.alpha_composite(view(DAY, x=80, zoom=1.03)); dim(c, 130, (14, 18, 42))
    kick = cu['i2']
    if t < kick:
        spot(c, 540, 1120, 330, 120)
        on_ground(c, person('elder', skin=0, h=400), 450, dy=40); on_ground(c, person('woman', (150, 70, 110), 0, 380), 640, dy=40)
        p1 = prog(t, cu['i1'], 0.3)
        paste(c, banner(('THEY NEED YOUR', 'PARENTS ALONE.'), 128, gold_words=('ALONE',)), W / 2, 560, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
        return
    on_ground(c, person('elder', skin=0, h=330), 440, dy=70); on_ground(c, person('woman', (150, 70, 110), 0, 315), 640, dy=70)
    p2 = prog(t, kick, 0.35)
    paste(c, banner(('SO CALL HOME.', 'TODAY.'), 200, gold_words=('CALL', 'HOME', 'TODAY')), W / 2, 520, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    if t < kick + 0.25:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, kick + 0.45, 0.35)
    if qb > 0:
        box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Who in your family should see this?', 42, (255, 255, 255)), (40, 26))
        box.alpha_composite(ptext('Cyber fraud helpline: 1930', 34, GOLD), (40, 96))
        paste(c, box, W / 2, 900, alpha=eo(qb))


FN = {'hook': s_hook, 'call': s_call, 'trap': s_trap, 'money': s_money, 'mule': s_mule, 'big': s_big, 'law': s_law, 'why': s_why, 'end': s_end}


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
    ev += [(0.03, 'hit'), (S_['a1'] + 1.75, 'tick'), (S_['a2'] + 0.15, 'stamp'), (S_['a2'] + 1.2, 'tick')]
    ev += [(S_['b1'] + 2.2 + k * 0.16, 'tick') for k in range(6)] + [(S_['b2'] + 0.9, 'tick'), (S_['b3'], 'hit'), (S_['b4'] + 0.5, 'stamp')]
    ev += [(S_['c2'], 'hit'), (S_['c3'], 'tick'), (S_['c3'] + 0.4, 'stamp'), (S_['c3'] + 1.2, 'tick'), (S_['c4'] + 0.3, 'hit'), (S_['c5'], 'whoosh'), (S_['c5'] + 2.0, 'stamp')]
    ev += [(S_['d1'] + 0.2, 'tick'), (S_['d2'] + 0.9, 'stamp'), (S_['d2'] + 1.5, 'tick'), (S_['d3'] + 0.8, 'tick'), (S_['d4'] + 0.2, 'rise')]
    ev += [(S_['d4'] + 0.2 + k * 0.28, 'tick') for k in range(10)] + [(S_['d5'], 'hit'), (S_['d6'] + 2.0, 'stamp'), (S_['d7'] + 0.5, 'hit')]
    ev += [(S_['e1'] + 0.1, 'tick'), (S_['e2'] + 1.6, 'stamp'), (S_['e3'] + 0.5, 'tick'), (S_['e3'] + 2.0, 'stamp'), (S_['e4'], 'whoosh'), (S_['e4'] + 1.0, 'tick')]
    ev += [(S_['e5'] + 0.1, 'hit'), (S_['e6'] + 0.3, 'hit'), (S_['e7'] + 0.5, 'tick'), (S_['e7'] + 1.6, 'stamp')]
    ev += [(S_['f1'], 'tick'), (S_['f2'] + 0.5, 'rise'), (S_['f3'], 'tick'), (S_['f4'] + 1.2, 'hit')]
    ev += [(S_['g1'] + 0.2, 'tick'), (S_['g2'], 'stamp'), (S_['g3'] + 0.0, 'tick'), (S_['g3'] + 0.8, 'tick'), (S_['g3'] + 1.6, 'tick'), (S_['g3'] + 2.9, 'stamp')]
    ev += [(S_['h1'], 'tick')] + [(S_['h2'] + 0.5 + k * 0.8, 'tick') for k in range(3)] + [(S_['h3'], 'whoosh'), (S_['h3'] + 1.3, 'hit')]
    ev += [(S_['i1'], 'hit'), (S_['i2'], 'hit'), (S_['i2'] + DURS['i2'] - 0.35, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=33, drop=S_['i1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':                                    # sheet <out> t1 t2 ...: contact sheet of check frames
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
