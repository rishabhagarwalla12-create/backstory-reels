"""1 January birthdays on Aadhaar (1 Jan 2027, 7 PM): Kanjasa village near Allahabad, UP: nearly 1,000 of ~5,000 residents
got 1 January, different years, some even with documents; the Jasra BDO called it a 'massive goof up' and ordered an inquiry
(PTI via Business Standard, 23 May 2017). Pabupadia near Pokhran, Rajasthan: ~250 villagers, voter cards with a year but no date,
only 16 could produce proof at the 18 May camp (PTI via DT Next, 24 May 2017). UIDAI CEO's office, 25 May 2017: no goof-up,
'Dob in such cases is taken as 1 Jan of that year as per UIDAI policy'. UIDAI press note 27 Oct 2017: verified / declared /
age only -> '1st January of that year'. Business Today 27 Apr 2026: Aadhaar is ID proof, not proof of date of birth; Aadhaar does
not independently verify the date. UIDAI DoB update SOP 24 Dec 2025: an update after the first needs a birth certificate + affidavit.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/birthdays'
LINES = json.load(open('/home/claude/tts/birthdays.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('village', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7']), ('pokhran', ['c1', 'c2', 'c3', 'c4']),
          ('policy', ['d1', 'd2', 'd3', 'd4']), ('today', ['e1', 'e2', 'e3', 'e4', 'e5']), ('rule', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']),
          ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "Aadhaar gave nearly 1,000 people in one village today's birthday.", 'b1': 'May 2017. Kanjasa, a village near Allahabad, in Uttar Pradesh.',
            'b3': 'Nearly 1 in 5 has the same birthday.', 'b4': 'The 1st of January.', 'c2': 'about 250 villagers find the same date.',
            'c4': 'At a camp to fix it, only 16 had the papers.', 'f1': 'So where does 1 January come from?', 'f6': 'the system takes 1 January of that year.'})
BLUE, ORANGE, GREEN, NAVY = (58, 78, 160), (236, 150, 56), (36, 130, 80), (40, 56, 110)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
CREAM = (252, 248, 236)
VIL = street_world(('KIRANA STORE', 'PHOTOCOPY', 'SWEETS', 'TAILOR', 'CHAI'), seed=17, backdrop='hills')
RAJ = street_world(('GENERAL STORE', 'CYBER CAFE', 'DHABA', 'TEA STALL', 'MEDICAL'), seed=23, backdrop='hills')
OFF = city_world(label='UIDAI', seed=29)
CITY = city_world(label='BANK', seed=31)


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
def crowd(c, t, n=6, speed=20, h=320, dy=44, x0=-60):
    for i in range(n): on_ground(c, person(('man', 'woman', 'elder', 'woman', 'man', 'elder')[i % 6], COLS[i % 6], i, h), x0 + i * 1240 / n + (t * speed) % (1240 / n), dy=dy + walk_y(t + i * 0.3))


@functools.lru_cache(maxsize=64)
def id_card(dob='01/01/19__', w=620, title='ID CARD', hot=True, face=0, dob_label='DOB', col=NAVY):
    """A generic identity card (never any real card's design or emblem): photo box, grey name bars, a DOB row that can glow."""
    h = int(w * 0.62); p = Pen(w, h); s = w / 620
    p.rect([4, 4, w - 4, h - 4], CREAM, lw=5, r=int(26 * s)); p.rect([4, 4, w - 4, 80 * s], col, lw=5, r=int(26 * s)); p.rect([8, 46 * s, w - 8, 80 * s], col, ol=None)
    p.text(title, w / 2, 42 * s, int(40 * s))
    p.rect([34 * s, 110 * s, 184 * s, 300 * s], (214, 222, 230), lw=3, r=10)
    skin = ((224, 172, 130), (196, 140, 100), (170, 118, 84))[face % 3]
    p.ell([74 * s, 136 * s, 144 * s, 210 * s], skin, lw=3); p.d.chord([50 * s * S, 212 * s * S, 168 * s * S, 330 * s * S], 180, 360, fill=COLS[face % 6] + (255,))
    p.rect([36 * s, 290 * s, 182 * s, 298 * s], (214, 222, 230), ol=None)
    for i, b in enumerate((0.9, 0.6)): p.rect([214 * s, (128 + i * 48) * s, (214 + 340 * b) * s, (148 + i * 48) * s], (190, 196, 200), ol=None, r=8)
    p.rect([204 * s, 236 * s, w - 30 * s, 314 * s], (255, 236, 170) if hot else (232, 234, 228), lw=4, r=14)
    t_ = ptext(dob_label, int(34 * s) * S, (90, 90, 96)); p.im.alpha_composite(t_, (int(222 * s * S), int(275 * s * S - t_.height / 2)))
    t_ = text_img(dob, 'anton', int(62 * s) * S, RED if hot else INK); p.im.alpha_composite(t_, (int((w - 44 * s) * S - t_.width), int(275 * s * S - t_.height / 2)))
    return p.img()


@functools.lru_cache(maxsize=16)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    tb = text_img(big, 'anton', 150 * 2, col)
    if tb.width > (w - 60) * 2: tb = tb.resize((int((w - 60) * 2), int(tb.height * (w - 60) * 2 / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w - tb.width / 2), int(2 * 128 - tb.height / 2)))
    p.text(small, w / 2, 236, 38, WHITE); return p.img()


@functools.lru_cache(maxsize=16)
def quote_card(lines, w=900, size=48):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


@functools.lru_cache(maxsize=32)
def five_people(hot=-1, w=900):
    """Five people in a row, one highlighted: 'one in five'."""
    p = Pen(w, 300); im = p.img(); out = Image.new('RGBA', (w, 300), (0, 0, 0, 0))
    for i in range(5):
        ic = icon_person(GOLD if i == hot else (150, 156, 170), 120)
        out.alpha_composite(ic, (int(w / 5 * (i + 0.5) - ic.width / 2), 300 - ic.height - 10))
    return out


@functools.lru_cache(maxsize=16)
def way_tile(kind, lit, w=300):
    """One of Aadhaar's three kinds of birth date, as a tile with an icon."""
    h = 380; p = Pen(w, h); on = lit
    p.rect([4, 4, w - 4, h - 4], (255, 250, 236) if on else (120, 122, 132), ol=GOLD if on else (70, 72, 80), lw=7 if on else 4, r=26)
    cx, cy = w / 2, 150
    if kind == 'verified':
        p.rect([cx - 62, cy - 80, cx + 62, cy + 80], (250, 250, 246), lw=4, r=6)
        for k in range(4): p.line([(cx - 40, cy - 44 + k * 26), (cx + 40, cy - 44 + k * 26)], (180, 180, 180), 6)
        p.line([(cx - 30, cy + 50), (cx - 6, cy + 74), (cx + 46, cy + 18)], GREEN, 14)
        lab = 'VERIFIED'; sub = 'WITH A DOCUMENT'
    elif kind == 'declared':
        p.ell([cx - 82, cy - 70, cx + 82, cy + 50], (250, 250, 246), lw=4); p.poly([(cx - 30, cy + 40), (cx - 56, cy + 86), (cx + 6, cy + 46)], (250, 250, 246), lw=4)
        p.text('01/07', cx, cy - 10, 48, INK)
        lab = 'DECLARED'; sub = 'NO DOCUMENT'
    else:
        p.ell([cx - 82, cy - 70, cx + 82, cy + 50], (250, 250, 246), lw=4); p.poly([(cx - 30, cy + 40), (cx - 56, cy + 86), (cx + 6, cy + 46)], (250, 250, 246), lw=4)
        p.text('AGE 50', cx, cy - 10, 38, INK)
        lab = 'AGE ONLY'; sub = 'NO DATE KNOWN'
    p.text(lab, cx, 285, 46, INK if on else (40, 40, 48)); p.text(sub, cx, 335, 26, (110, 100, 80) if on else (50, 50, 56))
    return p.img()


@functools.lru_cache(maxsize=32)
def dob_form(day='', month='', year='1976', w=860, glow=False):
    """An enrolment form's date-of-birth row: DAY / MONTH / YEAR boxes."""
    h = 330; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], CREAM, lw=5, r=22)
    p.text('DATE OF BIRTH', w / 2, 52, 44, INK)
    for i, (lab, v) in enumerate((('DAY', day), ('MONTH', month), ('YEAR', year))):
        x0 = 40 + i * (w - 80) / 3 + 14; x1 = 40 + (i + 1) * (w - 80) / 3 - 14
        hot = glow and i < 2
        p.rect([x0, 110, x1, 250], (255, 236, 170) if hot else (255, 255, 255), ol=RED if hot else INK, lw=6 if hot else 4, r=14)
        if v: t_ = text_img(v, 'anton', 96 * S, RED if hot else INK); p.im.alpha_composite(t_, (int((x0 + x1) / 2 * S - t_.width / 2), int(180 * S - t_.height / 2)))
        p.text(lab, (x0 + x1) / 2, 290, 30, (110, 110, 104))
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
    ask = cu['a2']; c.alpha_composite(view(VIL, x=200, zoom=1.0 + 0.012 * t)); crowd(c, t, 4, 14, 300)
    dim(c, 60)
    sh = math.sin(t * 34) * 8 * (1 - prog(t, 0, 0.5)) + 2.5 * math.sin(t * 6)
    paste(c, cake(260), 840 + sh * 0.5, 1170, scale=hit_scale(t, 0, 0.3), rot=swing(t + 1, 2, 3))
    paste(c, id_card('01/01/19__', 560), W / 2 - 90 + sh, 990, scale=hit_scale(t, 0, 0.3) * (1 + 0.012 * t), rot=-4 + swing(t, 1.5, 3))
    if t < ask:
        paste(c, banner(('~1,000 BIRTHDAYS', 'TODAY'), 140, gold_words=('TODAY',)), W / 2, 500, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
    else:
        paste(c, banner(('~1,000 BIRTHDAYS', 'TODAY'), 104, gold_words=('TODAY',)), W / 2, 430, alpha=0.95)
        pin(c, 'SO WHO PICKED THE DATE?', 'red', 50, W / 2, 640, t, ask + 0.1)
    if t >= 1.2 and t < ask: pin(c, 'ONE VILLAGE, ON AADHAAR', 'light', 40, W / 2, 770, t, 1.2)


def s_village(c, t, cu):
    k2, k3, k4, k5, k6, k7 = (cu[f'b{i}'] for i in range(2, 8))
    c.alpha_composite(view(VIL, x=150 + 9 * t)); crowd(c, t, 5, 18, 320)
    if t < k2:
        pin(c, 'KANJASA, NEAR ALLAHABAD, UP', 'gold', 50, W / 2, 440, t, 0.6)
        return
    dim(c, 110)
    if t < k3:
        for i in range(3): pop_in(c, id_card('', 400, hot=False, face=i, dob_label='DOB'), 260 + i * 280, 700 + (i % 2) * 90, t, k2 + 0.1 + i * 0.35, rot=(-6, 3, 8)[i])
        pin(c, 'THE NEW AADHAAR CARDS', 'light', 48, W / 2, 440, t, k2 + 0.05); return
    if t < k4:
        pop_in(c, five_people(4 if t > k3 + 0.6 else -1), W / 2, 700, t, k3 + 0.05)
        pop_in(c, num_card('~1,000 OF ~5,000', 'RESIDENTS, SAYS THE BLOCK OFFICER', 900), W / 2, 1060, t, k3 + 0.8)
        src(c, 'PTI via Business Standard, 23 May 2017', t, k3); return
    if t < k5:
        pop_in(c, calendar_page('JAN', '1', 400), W / 2, 800, t, k4 + 0.05, extra=hit_scale(t, k4 + 0.2), rot=swing(t, 2))
        return
    if t < k6:
        for i, y in enumerate(('1958', '1971', '1990')): pop_in(c, id_card('01/01/' + y, 460, face=i), W / 2 + (i - 1) * 40, 580 + i * 300, t, k5 + 0.05 + i * 0.3, rot=(-5, 2, 6)[i])
        pin(c, 'DIFFERENT YEARS. SAME DAY.', 'gold', 46, W / 2, 400, t, k5 + 0.9)
        src(c, 'PTI via Business Standard, 23 May 2017', t, k5); return
    if t < k7:
        pop_in(c, clipboard('BIRTH PROOF', ('NAME', 'DATE OF BIRTH: 14 AUG', 'SUBMITTED'), p=1, w=420), 290, 760, t, k6 + 0.05, rot=-4)
        pop_in(c, id_card('01/01/19__', 460), 760, 820, t, k6 + 0.7, rot=5)
        fstamp(c, 'STILL 1 JAN', 760, 1080, t, k6 + 1.4, 80, RED)
        src(c, 'PTI via Business Standard, 23 May 2017; "14 Aug" is an example', t, k6); return
    pop_in(c, quote_card(('"MASSIVE GOOF UP"', 'INQUIRY ORDERED'), 820, 60), W / 2, 700, t, k7 + 0.05)
    pin(c, 'THE BLOCK DEVELOPMENT OFFICER, JASRA', 'light', 38, W / 2, 940, t, k7 + 0.6)
    src(c, 'PTI via Business Standard, 23 May 2017', t, k7)


def s_pokhran(c, t, cu):
    k2, k3, k4 = (cu[f'c{i}'] for i in range(2, 5))
    c.alpha_composite(view(RAJ, x=180 + 10 * t)); overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(236, 190, 120, 50))); crowd(c, t, 4, 16, 300)
    if t < k2:
        pin(c, 'THAT SAME WEEK', 'light', 46, W / 2, 440, t, 0.05); pin(c, 'NEAR POKHRAN, RAJASTHAN', 'gold', 52, W / 2, 560, t, 0.7); return
    dim(c, 110)
    if t < k3:
        pop_in(c, num_card('~250', 'VILLAGERS, ALL ON 1 JANUARY', 820), W / 2, 640, t, k2 + 0.05, extra=hit_scale(t, k2 + 0.4))
        pop_in(c, id_card('01/01/19__', 440), W / 2, 1040, t, k2 + 0.8, rot=-4)
        src(c, 'PTI via DT Next, 24 May 2017', t, k2); return
    if t < k4:
        pop_in(c, id_card('1970', 600, title='VOTER CARD', dob_label='YEAR ONLY', col=(120, 60, 60)), W / 2, 720, t, k3 + 0.05, rot=-3)
        pin(c, 'A YEAR. NO DAY, NO MONTH.', 'red', 46, W / 2, 1070, t, k3 + 1.2)
        src(c, 'PTI via DT Next, 24 May 2017; card is an example', t, k3); return
    pin(c, 'A CAMP TO FIX IT, 18 MAY', 'light', 46, W / 2, 440, t, k4 + 0.05)
    pop_in(c, num_card('16', 'HAD PROOF OF THEIR BIRTH DATE', 820), W / 2, 760, t, k4 + 0.6, extra=hit_scale(t, k4 + 1.0))
    src(c, 'PTI via DT Next, 24 May 2017', t, k4)


def s_policy(c, t, cu):
    k2, k3, k4 = (cu[f'd{i}'] for i in range(2, 5))
    c.alpha_composite(view(OFF, x=210 + 6 * t))
    if t < k2:
        dim(c, 90); pop_in(c, banner(('A GLITCH?',), 170, gold_words=('GLITCH?',)), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1)); return
    dim(c, 140)
    if t < k3:
        pop_in(c, post_card("UIDAI CEO's office", '25 May 2017', "there is no 'goof up'"), W / 2, 640, t, k2 + 0.05)
        fstamp(c, "IT'S POLICY", W / 2, 960, t, k2 + 1.5, 100, GREEN)
        src(c, "UIDAI CEO's office on Twitter, 25 May 2017 (via Scroll)", t, k2); return
    pop_in(c, post_card("UIDAI CEO's office", '25 May 2017', 'many people in our / country may not know / their exact date of / birth or may not have / required birth / certificates', w=960), W / 2, 780, t, k3 + 0.05)
    src(c, "UIDAI CEO's office on Twitter, 25 May 2017 (via Scroll)", t, k3)


def s_today(c, t, cu):
    k2, k3, k4, k5 = (cu[f'e{i}'] for i in range(2, 6))
    c.alpha_composite(view(CITY, x=200 + 8 * t)); crowd(c, t, 4, 20, 300)
    if t < k2:
        dim(c, 80); pop_in(c, banner(('IT STILL', 'MATTERS'), 150, gold_words=('MATTERS',)), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1)); return
    dim(c, 140)
    if t < k3:
        pin(c, 'APRIL 2026', 'gold', 56, W / 2, 440, t, k2 + 0.05)
        pop_in(c, clipboard('UIDAI, APRIL 2026', ('TO THE FIRMS THAT', 'CHECK AADHAAR:', 'ID PROOF: YES', 'BIRTH DATE PROOF: NO'), p=clamp((t - k2 - 0.3) / 3.0), w=620), W / 2, 880, t, k2 + 0.2)
        src(c, 'Business Today, 27 Apr 2026', t, k2); return
    if t < k4:
        pop_in(c, id_card('01/01/19__', 620), W / 2, 760, t, k3 + 0.05)
        pin(c, 'WHO YOU ARE: YES', 'gold', 48, W / 2, 470, t, k3 + 0.2)
        pin(c, 'WHEN YOU WERE BORN: NO', 'red', 48, W / 2, 1080, t, k3 + 1.3)
        src(c, 'Business Today, 27 Apr 2026', t, k3); return
    if t < k5:
        paste(c, id_card('01/01/19__', 620), W / 2, 760)
        q = prog(t, k4 + 0.2, 1.0); paste(c, magnifier(260), 560 + 260 * eo(q), 700 + 60 * eo(q))
        pin(c, 'NOT CHECKED', 'red', 50, W / 2, 470, t, k4 + 0.9)
        pin(c, 'YOUR PAPERS, OR YOUR WORD', 'light', 44, W / 2, 1080, t, k4 + 1.6)
        src(c, 'Business Today, 27 Apr 2026', t, k4); return
    pin(c, 'CHANGE NO. 1', 'light', 48, W / 2, 440, t, k5 + 0.05)
    pin(c, 'CHANGE NO. 2 NEEDS:', 'gold', 50, W / 2, 560, t, k5 + 1.0)
    pop_in(c, clipboard('NEXT CHANGE', ('BIRTH CERTIFICATE', '+ AN AFFIDAVIT'), p=1, w=440), W / 2, 960, t, k5 + 1.6)
    src(c, 'UIDAI date-of-birth update rules, 24 Dec 2025', t, k5)


def s_rule(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'f{i}'] for i in range(2, 7))
    c.alpha_composite(view(VIL, x=260 + 6 * t)); dim(c, 130)
    if t < k2:
        pop_in(c, banner(('WHY', '1 JANUARY?'), 160, gold_words=('1', 'JANUARY?')), W / 2, 640, t, 0.05, extra=hit_scale(t, 0.1))
        paste(c, calendar_page('JAN', '1', 260), W / 2, 1060, rot=swing(t, 2)); return
    if t < k6:
        lit = ('verified' if t >= k3 else '', 'declared' if t >= k4 else '', 'age' if t >= k5 else '')
        pin(c, 'THREE KINDS OF BIRTH DATE', 'light', 46, W / 2, 440, t, k2 + 0.05)
        for i, kind in enumerate(('verified', 'declared', 'age')): pop_in(c, way_tile(kind, lit[i] == kind, 300), 210 + i * 330, 760, t, k2 + 0.3 + i * 0.3)
        if t >= k5: pop_in(c, dob_form('', '', '1976', 820), W / 2, 1160, t, k5 + 0.2)
        src(c, 'UIDAI press note, 27 Oct 2017; "age 50", "1976" are examples', t, k2); return
    pin(c, 'IF YOU ONLY KNOW YOUR AGE', 'light', 44, W / 2, 440, t, k6 - 0.2)
    f = prog(t, k6 + 0.6, 0.2); f2 = prog(t, k6 + 1.1, 0.2)
    paste(c, dob_form('01' if f > 0 else '', '01' if f2 > 0 else '', '1976', 860, glow=f2 > 0), W / 2, 760, scale=hit_scale(t, k6 + 1.1))
    if t >= k6 + 1.8: fstamp(c, 'BY DEFAULT', W / 2, 1040, t, k6 + 1.8, 110, RED)
    src(c, 'UIDAI press note, 27 Oct 2017', t, k6 - 0.2)


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.45; z = k + d - 0.5
    c.alpha_composite(view(VIL, x=200)); dim(c, 150)
    paste(c, cake(200), 860, 1170, alpha=0.95); paste(c, id_card('01/01/19__', 360), 280, 1165, alpha=0.95, rot=-5)
    q = prog(t, k, 0.3); paste(c, banner(('NOBODY', 'PICKED IT.'), 96, gold_words=()), W / 2, 400, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('A BLANK BOX', 'DID.'), 150, gold_words=('BLANK', 'BOX')), W / 2, 790, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Do you know someone whose birthday is 1 January?', t, z + 0.2)


FN = {'hook': s_hook, 'village': s_village, 'pokhran': s_pokhran, 'policy': s_policy, 'today': s_today, 'rule': s_rule, 'end': s_end}
YEARS = {'village': 'MAY 2017', 'pokhran': 'MAY 2017', 'policy': 'MAY 2017', 'today': '2026'}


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
    a('b1', (0.6, 'tick')); a('b2', (0.1, 'tick'), (0.45, 'tick'), (0.8, 'tick')); a('b3', (0.05, 'tick'), (0.6, 'hit'), (0.8, 'tick'))
    a('b4', (0.05, 'hit')); a('b5', (0.05, 'tick'), (0.35, 'tick'), (0.65, 'tick')); a('b6', (0.05, 'tick'), (0.7, 'tick'), (1.4, 'stamp')); a('b7', (0.05, 'tick'))
    a('c1', (0.05, 'tick'), (0.7, 'tick')); a('c2', (0.05, 'hit')); a('c3', (0.05, 'tick'), (1.2, 'tick')); a('c4', (0.05, 'tick'), (0.6, 'hit'))
    a('d1', (0.05, 'hit')); a('d2', (0.05, 'tick'), (1.5, 'stamp')); a('d3', (0.05, 'tick'))
    a('e1', (0.05, 'hit')); a('e2', (0.05, 'tick'), (0.2, 'tick')); a('e3', (0.05, 'tick'), (0.2, 'tick'), (1.3, 'tick')); a('e4', (0.2, 'whoosh'), (0.9, 'tick'), (1.6, 'tick'))
    a('e5', (0.05, 'tick'), (1.0, 'tick'), (1.6, 'tick'))
    a('f1', (0.05, 'hit')); a('f2', (0.05, 'tick'), (0.3, 'tick'), (0.6, 'tick'), (0.9, 'tick')); a('f3', (0.0, 'tick')); a('f4', (0.0, 'tick')); a('f5', (0.0, 'tick'), (0.2, 'tick'))
    a('f6', (0.6, 'tick'), (1.1, 'hit'), (1.8, 'stamp'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.45, 'hit'), (DURS['i1'] - 0.5, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=107, drop=S_['i1'] - 0.45); print('audio ok', T.total)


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
