"""India's gold reel (12 Dec 2026, 1:30 PM): India's gold is coming home (60 t in six months); in 1991 India had to
fly it out. Gold rate = India's top Google trend of 2026. Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/goldhome'
LINES = json.load(open('/home/claude/tts/goldhome.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('trend', ['b1', 'b2', 'b3']), ('vault', ['c1', 'c2', 'c3', 'c4']),
          ('broke', ['d1', 'd2', 'd3', 'd4']), ('flight', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']),
          ('twist', ['f1', 'f2', 'f3', 'f4', 'f5']), ('home', ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']), ('end', ['h1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "India's gold is coming home. 60 tonnes in 6 months.", 'a2': 'In 1991, India had to fly it out. Why?',
            'c1': 'The RBI holds about 880 tonnes.', 'c2': 'In early 2023, only about 300 tonnes were in India.',
            'd1': '1991. India is nearly broke.', 'd2': 'Its dollars can pay for about 3 weeks of imports.',
            'e1': 'About 47 tonnes are flown to London.', 'e3': 'Another 20 tonnes go to a Swiss bank.',
            'e5': 'Together, the gold raises about $600 million.', 'g1': "Then, 2022. Russia's central bank is cut off from its gold abroad.",
            'g3': '2024. About 100 tonnes come back from Britain.', 'g4': 'This year, 60 more. Without buying a single gram.',
            'g5': "Today, about 84% of India's gold sits in India.", 'g6': 'And its dollars cover almost 10 months of imports. Not 3 weeks.'})

AIR = airport_world()
STREET = street_world(('JEWELLERS', 'GOLD & SILVER', 'SWEETS', 'KIRANA STORE', 'MOBILE SHOP'), seed=4)
BOM = street_world(('CHEMIST', 'IRANI CAFE', 'TAILOR', 'KIRANA STORE', 'RADIO HOUSE'), seed=7)
RBI = city_world(label='RESERVE BANK OF INDIA', seed=24)
LON = city_world(label='BANK OF ENGLAND', seed=21)
ABROAD = city_world(label='A VAULT ABROAD', seed=27)


@functools.lru_cache(maxsize=2)
def plain_city(seed=30):
    c = sky(1500, H, (176, 196, 214), (232, 236, 238)).copy()
    for i in range(4): c.alpha_composite(cloud(240 + 20 * i, i + seed), (int(i * 380 + 40), 300 + (i % 2) * 120))
    c.alpha_composite(skyline(1500, 620, seed), (0, GROUND - 620)); c.alpha_composite(road(1500, H - GROUND), (0, GROUND))
    return c
INDIA_TAIL = (230, 120, 40)
GOLDT = (214, 160, 40)


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def shine(t, period=2.4): return round(((t % period) / period), 1)


def flying_jet(c, t, t0, dur, x0, x1, y0, y1, w=420, tail=INDIA_TAIL, cargo=True, flip=False):
    q = clamp((t - t0) / dur)
    if q <= 0: return
    x = x0 + (x1 - x0) * eio(q); y = y0 + (y1 - y0) * eio(q)
    j = jet(w, tail=tail)
    if flip: j = j.transpose(Image.FLIP_LEFT_RIGHT)
    rot = -math.degrees(math.atan2(y1 - y0, x1 - x0)) * (0.5 if not flip else -0.5)
    paste(c, j, x, y + 6 * math.sin(t * 3), rot=rot * (1 if not flip else 1))
    if cargo: paste(c, gold_bar(90), x + (-40 if not flip else 40), y - j.height * 0.02, rot=rot)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(AIR, x=200, zoom=1.0 + 0.05 * t / 7))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    land = eo(prog(t, 0, 3.4))                                  # the jet lands and rolls to a stop, gold beside it
    j = jet(620, tail=INDIA_TAIL)
    jy = 1300 - j.height / 2 - 120 * (1 - land)
    paste(c, j, 160 + 300 * land + sh, jy, rot=4 * (1 - land))
    st = gold_stack((4, 3, 2, 1), 130, '', shine(t))
    paste(c, st, 780 + sh, 1300 - st.height / 2 + 10, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.03 * math.sin(t * 5)))
    paste(c, banner(("INDIA'S GOLD IS", 'COMING HOME'), 120, gold_words=('GOLD', 'HOME')), W / 2 + sh, 520)
    t1 = cu['a1'] + 1.75
    if t >= t1:
        pin(c, '60 TONNES · 6 MONTHS', 'gold', 52, W / 2, 800, t, t1)
    if t >= cu['a2']:
        q = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(70, 56, 36, int(70 * eo(q)))))
        stamp(c, '1991: FLOWN OUT', W / 2, 980, t, cu['a2'] + 0.25, 84, RED, rot=-4)
        pin(c, 'Why?', 'dark', 48, W / 2, 1150, t, cu['a2'] + 2.6)


def s_trend(c, t, cu):
    c.alpha_composite(view(STREET, x=40 + 160 * eio(t / 10)))
    on_ground(c, person('woman', (196, 62, 52), skin=1, h=380), 250, dy=0)
    on_ground(c, person('man', (58, 98, 158), skin=2, h=400), 880, dy=walk_y(t) * 0.3)
    res = (('Gold rate today', True), ('IPL', False), ('WPL', False), ('FIFA World Cup', False))
    typed = clamp((t - 0.2) / 1.4)
    shown = 0 if t < cu['b1'] + 2.2 else (1 if t < cu['b2'] else 4)
    pop_in(c, search_phone(400, 'gold rate today', res, shown, typed), W / 2, 770, t, 0.05)
    if t >= cu['b1'] + 2.4: pin(c, "INDIA'S NO. 1 TRENDING SEARCH", 'gold', 40, W / 2, 330, t, cu['b1'] + 2.4)
    if t >= cu['b2']: pin(c, 'BIGGER THAN THE IPL', 'dark', 52, W / 2, 1255, t, cu['b2'] + 0.1, rot=-3)
    if t >= cu['b3'] + 2.0:
        dim(c, 120, (20, 22, 32))
        pin(c, "But where is India's own gold?", 'light', 46, W / 2, 790, t, cu['b3'] + 2.0)
    src_pill(c, "Source: Google's India Year in Search 2026, via Deccan Herald & PPC Land (9 Dec 2026)", alpha=eo(prog(t, cu['b1'], 0.3)), y=1395)


def s_vault(c, t, cu):
    if t < cu['c3']:
        c.alpha_composite(view(RBI, x=210, zoom=1.0 + 0.04 * t / 8))
        st = gold_stack((5, 4, 3, 2, 1), 120, '', shine(t))
        pop_in(c, st, W / 2, 1180, t, 0.1)
        if t < cu['c2']:
            pin(c, '≈ 880 TONNES', 'gold', 64, W / 2, 380, t, cu['c1'] + 1.6)
            pin(c, "The RBI's gold", 'dark', 40, W / 2, 480, t, cu['c1'] + 0.3)
        else:
            q = prog(t, cu['c2'], 0.35)
            paste(c, bars_card((301, 437), ('IN INDIA', 'ABROAD'), round(eo(prog(t, cu['c2'] + 0.4, 1.2)), 2), 600, (GREEN, (196, 62, 52)), ' t'), W / 2, 560,
                  scale=0.6 + 0.4 * back(q), alpha=eo(q))
            pin(c, 'MARCH 2023 · TONNES', 'dark', 36, W / 2, 330, t, cu['c2'] + 0.1)
        src_pill(c, 'Source: RBI data via Business Today (6 May & 3 Dec 2026)', alpha=eo(prog(t, cu['c1'] + 0.3, 0.3)), y=1395)
    else:
        c.alpha_composite(view(LON, x=210 + 60 * eio((t - cu['c3']) / 6), zoom=1.02))
        st = gold_stack((4, 3, 2, 1), 120); pop_in(c, st, W / 2, 1200, t, cu['c3'] + 0.3)
        pin(c, 'LONDON', 'light', 46, W / 2, 330, t, cu['c3'] + 0.2)
        if t >= cu['c4']:
            dim(c, 140, (20, 22, 32))
            pop_in(c, banner(('HOW DID IT', 'GET THERE?'), 110, gold_words=('THERE?',)), W / 2, 700, t, cu['c4'])
        src_pill(c, 'Gold held abroad sits with the Bank of England and the BIS (RBI, via Kitco, 26 Nov 2026)', alpha=eo(prog(t, cu['c3'] + 0.3, 0.3)), y=1395)


def tank(level, w=300, h=420):
    p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    lv = clamp(level); top = 30 + (h - 60) * (1 - lv)
    p.rect([40, 30, w - 40, h - 30], (230, 226, 216), lw=3, r=12)
    if lv > 0.01: p.rect([40, top, w - 40, h - 30], (46, 124, 84) if lv > 0.3 else (196, 62, 52), lw=3, r=12)
    p.text('$', w / 2, h / 2, 90, INK)
    return p.img()


def s_broke(c, t, cu):
    c.alpha_composite(view(BOM, x=300 - 120 * eio(t / 12)))
    if t < cu['d3']:
        lv = 1 - 0.95 * eo(prog(t, cu['d1'] + 0.6, 3.0))
        pop_in(c, tank(lv), 300, 720, t, 0.1)
        pin(c, 'Dollar reserves', 'dark', 38, 300, 470, t, 0.3)
        if t >= cu['d2']:
            q = prog(t, cu['d2'] + 1.0, 0.4)
            paste(c, card_text(('≈ 3 WEEKS',), 470, 90, 'of imports'), 750, 720, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['d2'] + 1.6), alpha=eo(q))
        on_ground(c, person('elder', (230, 226, 214), skin=1, h=380), 820, dy=0)
    elif t < cu['d4']:
        on_ground(c, person('office', (70, 80, 100), skin=0, h=420), 300)
        on_ground(c, person('office', (110, 70, 60), skin=2, h=400), 780)
        pop_in(c, clipboard('LOAN TERMS', ('Guarantee?', '______'), 1.0, 420), W / 2, 760, t, cu['d3'] + 0.2)
        if t >= cu['d3'] + 1.8: pin(c, 'ONE THING LEFT', 'gold', 50, W / 2, 1020, t, cu['d3'] + 1.8)
    else:
        dim(c, 150, (20, 22, 32))
        st = gold_stack((4, 3, 2, 1), 140, '', shine(t, 1.2))
        pop_in(c, st, W / 2, 1050, t, cu['d4'], extra=hit_scale(t, cu['d4'] + 0.1))
        pop_in(c, banner(('GOLD.',), 170, gold_words=('GOLD.',)), W / 2, 620, t, cu['d4'])
    src_pill(c, 'Source: 1991 Indian economic crisis (Wikipedia); Business Today (16 Aug 2026)', alpha=eo(prog(t, cu['d2'], 0.3)), y=1395)


def s_flight(c, t, cu):
    if t < cu['e3']:
        if t < cu['e2']:
            c.alpha_composite(view(AIR, x=150, zoom=1.02))
            flying_jet(c, t, cu['e1'] - 0.3, 3.6, 120, 1250, 1180, 420, 520)
            pin(c, '≈ 47 TONNES TO LONDON', 'gold', 50, W / 2, 400, t, cu['e1'] + 0.5)
        else:
            c.alpha_composite(view(plain_city(), x=200))
            for k, (lab, x) in enumerate((('BANK OF ENGLAND', 290), ('BANK OF JAPAN', 790))):
                b = bank(lab, 470, (236, 230, 214)); q = prog(t, cu['e2'] + 0.2 + k * 0.6, 0.4)
                paste(c, b, x, GROUND - b.height / 2 + 4, scale=0.6 + 0.4 * back(q), alpha=eo(q))
                if q >= 1: paste(c, gold_stack((3, 2, 1), 100), x, 1300)
            pin(c, '≈ 47 TONNES', 'gold', 50, W / 2, 400, t, cu['e2'])
            pin(c, 'PLEDGED FOR A LOAN', 'dark', 42, W / 2, 500, t, cu['e2'] + 1.4)
    elif t < cu['e4']:
        c.alpha_composite(view(plain_city(), x=260, zoom=1.02))
        b = bank('A SWISS BANK', 760, (236, 230, 214)); pop_in(c, b, W / 2, GROUND - b.height / 2 + 4, t, cu['e3'] + 0.1)
        pop_in(c, gold_stack((3, 2, 1), 120), W / 2, 1290, t, cu['e3'] + 0.5)
        pin(c, '+ 20 TONNES', 'gold', 60, W / 2, 400, t, cu['e3'] + 0.8)
    elif t < cu['e6']:
        c.alpha_composite(view(BOM, x=200 + 80 * eio((t - cu['e4']) / 8)))
        stop = cu['e4'] + 2.4
        q = eo(prog(t, cu['e4'], 2.4))
        tr = truck((70, 84, 110), 520, 'CARGO')
        jig = math.sin(t * 40) * 6 if t >= stop else 0
        paste(c, tr, 1200 - 650 * q + jig, 1290 - tr.height / 2)
        if t >= stop:
            smoke(c, 1200 - 650 + 60, 1210, t - stop, n=5, size=50)
            if t < cu['e5']: stamp(c, 'BROKE DOWN', 540, 930, t, stop + 0.2, 66, RED, rot=-6)
        if t < cu['e5']:
            pin(c, 'Bombay, 1991', 'light', 40, W / 2, 400, t, cu['e4'] + 0.2)
            pin(c, 'One account says', 'dark', 34, W / 2, 490, t, cu['e4'] + 0.5)
        if t >= cu['e5']:
            dim(c, 120, (20, 22, 32))
            q = prog(t, cu['e5'] + 0.4, 0.4)
            paste(c, card_text(('≈ $600 MILLION',), 760, 100, 'raised against about 67 tonnes of gold'), W / 2, 760,
                  scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['e5'] + 2.0), alpha=eo(q))
    else:
        c.alpha_composite(view(BOM, x=280)); dim(c, 60, (20, 22, 32))
        for i, (k, x) in enumerate((('man', 180), ('woman', 400), ('elder', 640), ('office', 880))):
            on_ground(c, person(k, SIGNS[i + 1], skin=i % 3, h=340, wave=1 if (i % 2 == 0 and t > cu['e6'] + 0.8) else 0), x, dy=-abs(math.sin(t * 6 + i)) * 10)
        stamp(c, 'OUTCRY', W / 2, 560, t, cu['e6'] + 1.0, 100, RED, rot=-5)
        pin(c, 'India has pawned its gold', 'light', 44, W / 2, 780, t, cu['e6'] + 2.4)
    src_pill(c, 'Source: Business Today (16 Aug 2026); Business Standard column (21 Jun 2021); Wikipedia', alpha=eo(prog(t, cu['e1'], 0.3)), y=1395)


def s_twist(c, t, cu):
    if t < cu['f4']:
        c.alpha_composite(view(BOM, x=120 + 200 * eio(t / 12)))
        if t < cu['f2']:
            dim(c, 120, (20, 22, 32)); pop_in(c, banner(('IT BUYS TIME.',), 120), W / 2, 700, t, cu['f1'])
        elif t < cu['f3']:
            pop_in(c, loan_doc(360, 'BUDGET', (250, 248, 240)), 330, 760, t, cu['f2'] + 0.2, rot=-4)
            pin(c, '24 JULY 1991', 'gold', 46, 740, 600, t, cu['f2'] + 0.4)
            pin(c, 'Finance minister', 'dark', 36, 740, 700, t, cu['f2'] + 1.4)
            pin(c, 'Manmohan Singh', 'light', 42, 740, 790, t, cu['f2'] + 1.6)
            pin(c, 'India opens up', 'gold', 44, 740, 900, t, cu['f2'] + 3.0)
        else:
            pop_in(c, loan_doc(360, 'LOAN', (250, 248, 240)), W / 2, 760, t, cu['f3'], rot=3)
            stamp(c, 'REPAID', W / 2, 800, t, cu['f3'] + 0.9, 90, GREEN, rot=-8)
            pin(c, 'BY NOVEMBER 1991', 'dark', 40, W / 2, 1100, t, cu['f3'] + 0.3)
    else:
        c.alpha_composite(view(LON, x=210, zoom=1.0 + 0.03 * (t - cu['f4']) / 6))
        st = gold_stack((4, 3, 2, 1), 120, '', shine(t)); paste(c, st, W / 2, 1200)
        pin(c, 'LONDON', 'light', 46, W / 2, 330, t, cu['f4'])
        if t < cu['f5']:
            dim(c, 120, (20, 22, 32))
            pop_in(c, banner(("THE GOLD DOESN'T", 'COME BACK.'), 104, gold_words=('GOLD',)), W / 2, 700, t, cu['f4'] + 1.3)
        else:
            pin(c, 'Easier to trade there', 'dark', 44, W / 2, 470, t, cu['f5'] + 1.6)
            pin(c, 'KEPT FOR DECADES', 'gold', 50, W / 2, 570, t, cu['f5'] + 2.3)
    src_pill(c, 'Source: Business Standard, "Decoded" (7 Jun 2024): loan repaid by Nov 1991, gold kept in the UK', alpha=eo(prog(t, cu['f3'], 0.3)), y=1395)


def s_home(c, t, cu):
    if t < cu['g3']:
        c.alpha_composite(view(ABROAD, x=260, zoom=1.02)); dim(c, 70, (40, 44, 56))
        year_pill(c, '2022')
        st = gold_stack((4, 3, 2, 1), 120); paste(c, st, W / 2, 1200)
        pop_in(c, padlock(170), W / 2, 1130, t, cu['g1'] + 2.6, extra=hit_scale(t, cu['g1'] + 2.9))
        pin(c, "Russia's central bank", 'light', 44, W / 2, 400, t, cu['g1'] + 1.2)
        if t >= cu['g1'] + 3.0: stamp(c, 'CUT OFF', W / 2, 545, t, cu['g1'] + 3.0, 90, RED, rot=-5)
        if t >= cu['g2']:
            pin(c, "Reports: one reason India's gold is moving home", 'dark', 32, W / 2, 1010, t, cu['g2'] + 0.3)
        src_pill(c, 'Source: Business Today (6 May 2026); Business Standard (7 Jun 2024)', alpha=eo(prog(t, cu['g1'] + 1.2, 0.3)), y=1395)
    elif t < cu['g5']:
        c.alpha_composite(view(AIR, x=120 + 160 * eio((t - cu['g3']) / 8)))
        if t < cu['g4']:
            year_pill(c, '2024')
            flying_jet(c, t, cu['g3'] - 0.2, 3.4, -200, 1300, 520, 760, 480)
            pin(c, '≈ 100 TONNES BACK FROM BRITAIN', 'gold', 42, W / 2, 420, t, cu['g3'] + 1.2)
            src_pill(c, 'Source: Business Standard (7 Jun 2024)', alpha=eo(prog(t, cu['g3'] + 1.2, 0.3)), y=1395)
        else:
            year_pill(c, '2026')
            flying_jet(c, t, cu['g4'] - 0.2, 3.0, -200, 1300, 560, 720, 480)
            pop_in(c, card_text(('+60 TONNES',), 560, 100, 'April–September 2026'), W / 2, 980, t, cu['g4'] + 0.8, extra=hit_scale(t, cu['g4'] + 1.2))
            pin(c, '0 GRAMS BOUGHT', 'dark', 44, W / 2, 1200, t, cu['g4'] + 1.8)
            src_pill(c, 'Source: RBI half-yearly reserves report (25 Nov 2026), via Kitco & Business Today', alpha=eo(prog(t, cu['g4'] + 0.8, 0.3)), y=1395)
    else:
        c.alpha_composite(view(RBI, x=210, zoom=1.03))
        year_pill(c, '2026')
        st = gold_stack((5, 4, 3, 2, 1), 120, '', shine(t)); paste(c, st, W / 2, 1180)
        if t < cu['g6']:
            q = prog(t, cu['g5'], 0.4)
            paste(c, donut_card(84, "of RBI gold is in India", round(eo(prog(t, cu['g5'] + 0.4, 1.4)), 2), 440, GOLDT), W / 2, 590,
                  scale=0.6 + 0.4 * back(q), alpha=eo(q))
            pin(c, '740 OF 880 TONNES', 'dark', 40, W / 2, 940, t, cu['g5'] + 2.0)
        else:
            q = prog(t, cu['g6'] + 0.4, 0.4)
            paste(c, card_text(('≈ 10 MONTHS',), 560, 100, 'of imports (Sep 2026)', GREEN), W / 2, 600, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['g6'] + 1.2), alpha=eo(q))
            q2 = prog(t, cu['g6'] + 2.6, 0.35)
            if q2 > 0:
                paste(c, card_text(('3 WEEKS',), 380, 80, 'in 1991'), W / 2, 900, scale=0.6 + 0.4 * back(q2), alpha=eo(q2))
                if t >= cu['g6'] + 3.1: overlay(c, lambda d, lay: d.line([(370, 940), (710, 860)], fill=RED + (255,), width=12))
        src_pill(c, 'Source: RBI half-yearly report (25 Nov 2026), via Kitco, Business Today & Free Press Journal', alpha=eo(prog(t, cu['g5'], 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(AIR, x=200, zoom=1.04)); dim(c, 110, (20, 22, 32))
    j = jet(560, tail=INDIA_TAIL); paste(c, j, 300, 1300 - j.height / 2)
    st = gold_stack((4, 3, 2, 1), 120, '', shine(t)); paste(c, st, 800, 1300 - st.height / 2 + 10)
    k0 = cu['h1']; kick = k0 + 2.0   # "Now it's coming home."
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('GOLD ONCE LEFT', 'INDIA TO SAVE IT.'), 100), W / 2, 450 if t >= kick else 600,
          scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(("NOW IT'S", 'COMING HOME.'), 150, gold_words=('HOME.', 'NOW')), W / 2, 790, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Where does your family keep its gold?', 40, (255, 255, 255)), (40, 26))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1100, alpha=eo(qb))


FN = {'hook': s_hook, 'trend': s_trend, 'vault': s_vault, 'broke': s_broke, 'flight': s_flight, 'twist': s_twist, 'home': s_home, 'end': s_end}
SEPIA = {'broke', 'flight', 'twist'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    lt = gt - s0
    sep = 0.0
    if name in SEPIA:
        sep = 0.8
        if name == 'twist' and lt >= cu['f4']: sep = 0.8 * (1 - prog(lt, cu['f5'] + 2.0, 1.5)) + 0.0
    yr = '1991' if name in ('broke', 'flight') or (name == 'twist' and lt < cu['f4']) else None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'h1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 1.75, 'tick'), (S_['a2'] + 0.25, 'stamp'), (S_['a2'] + 2.6, 'tick')]
    ev += [(S_['b1'] + 2.2, 'tick'), (S_['b1'] + 2.4, 'hit'), (S_['b2'] + 0.1, 'stamp'), (S_['b3'] + 2.0, 'tick')]
    ev += [(S_['c1'] + 1.6, 'hit'), (S_['c2'] + 0.4, 'rise'), (S_['c3'] + 0.3, 'tick'), (S_['c4'], 'hit')]
    ev += [(S_['d1'] + 0.6, 'rise'), (S_['d2'] + 1.0, 'hit'), (S_['d3'] + 1.8, 'tick'), (S_['d4'], 'boom')]
    ev += [(S_['e1'] - 0.3, 'whoosh'), (S_['e1'] + 0.5, 'tick'), (S_['e2'] + 0.3, 'tick'), (S_['e2'] + 0.9, 'tick'), (S_['e3'] + 0.8, 'hit'),
           (S_['e4'] + 2.6, 'stamp'), (S_['e5'] + 0.4, 'hit'), (S_['e6'] + 1.0, 'stamp')]
    ev += [(S_['f1'], 'hit'), (S_['f2'] + 0.4, 'tick'), (S_['f2'] + 3.0, 'rise'), (S_['f3'] + 0.9, 'stamp'), (S_['f4'] + 1.3, 'hit'), (S_['f5'] + 2.3, 'tick')]
    ev += [(S_['g1'] + 2.9, 'hit'), (S_['g1'] + 3.0, 'stamp'), (S_['g3'] - 0.2, 'whoosh'), (S_['g3'] + 1.2, 'tick'), (S_['g4'] + 1.2, 'hit'),
           (S_['g5'] + 0.4, 'rise'), (S_['g6'] + 1.2, 'hit'), (S_['g6'] + 3.1, 'stamp')]
    ev += [(S_['h1'], 'hit'), (S_['h1'] + 2.0, 'hit'), (S_['h1'] + DURS['h1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=31, drop=S_['h1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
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
