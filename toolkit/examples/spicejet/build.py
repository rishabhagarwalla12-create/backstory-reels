"""SpiceJet reel (11 Dec 2026, 7 PM): SpiceJet flew 1 in 7 Indian flyers (2019); now almost none. Why India keeps
losing its airlines: fuel, the dollar, fare wars. Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/spicejet'
LINES = json.load(open('/home/claude/tts/spicejet.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('peak', ['b1', 'b2', 'b3']), ('crash', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('grave', ['d1', 'd2', 'd3', 'd4', 'd5']), ('fuel', ['e1', 'e2', 'e3', 'e4', 'e5']), ('dollar', ['e6', 'e7', 'e8']),
          ('fares', ['e9', 'e10', 'e11']), ('now', ['f1', 'f2', 'f3', 'f4']), ('end', ['g1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'SpiceJet flew 1 in 7 Indian flyers. Now, almost none.', 'b1': "2019. SpiceJet is India's No. 2 airline.",
            'b2': "Nearly 15% of the country's flyers.", 'b3': 'A year later, it has over 100 planes.',
            'c1': "Now jump to this year. Some staff say they haven't had full pay in about 6 months.",
            'c3': 'Then, reports say, it cuts SpiceJet from 66 flights a day, to 20.', 'c4': 'On 5 December, SpiceJet cancels every scheduled flight.',
            'c5': "The restart was due today. Reports say it's now pushed to the 17th.", 'c6': 'And only 6 of its planes are said to be in service.',
            'd2': '2012. Kingfisher stops flying.', 'd3': '2019. Jet Airways.', 'd4': '2023. Go First.', 'd5': 'Three big names, gone in 11 years.',
            'e2': '1. Fuel.', 'e3': "In India, jet fuel can be up to 45% of an airline's costs.", 'e6': '2. The dollar.', 'e9': '3. Fare wars.',
            'f2': 'Its loss last financial year? Over ₹1,800 crore.', 'f4': 'Today, two airline groups fly about 9 in 10 Indian flyers.'})

SJ = (204, 46, 44)          # generic red tail (no airline marks)
AIR = airport_world()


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


@functools.lru_cache(maxsize=4)
def mini_jet(col): return jet(110, tail=col)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(AIR, x=180, zoom=1.0 + 0.05 * t / 7))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    roll = eo(prog(t, 0, 3.6))                                   # the jet rolls in and stops
    j = jet(640, tail=SJ)
    paste(c, j, 330 + 220 * roll + sh, 1300 - j.height / 2 + 2 * math.sin(t * 9) * (1 - roll), scale=hit_scale(t, 0.0, 0.35))
    paste(c, pill('SPICEJET', 'red', 44), W / 2 + sh, 330)
    paste(c, banner(('FLEW 1 IN 7', 'INDIAN FLYERS.'), 112, gold_words=('1', '7')), W / 2 + sh, 540)
    t1 = cu['a1'] + 2.45
    if t >= t1:
        stamp(c, 'NOW: ALMOST NONE', W / 2, 800, t, t1, 84, RED, rot=-4)
    if t >= t1 + 0.3:
        q = prog(t, t1 + 0.3, 0.4)
        paste(c, dep_board((('DELHI', 'CANCELLED', (240, 84, 84)), ('MUMBAI', 'CANCELLED', (240, 84, 84))), w=600), 760, 990,
              scale=0.6 + 0.4 * back(q), alpha=eo(q))
    q = prog(t, cu['a2'], 0.35)
    if q > 0: paste(c, pill('Why does India keep losing its airlines?', 'dark', 38), W / 2, 1235, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_peak(c, t, cu):
    c.alpha_composite(view(AIR, x=60 + 200 * eio(t / 9)))
    year_pill(c, '2019')
    for i, (y, sp, w) in enumerate(((470, 160, 300), (640, 120, 240), (1180, 0, 560))):   # planes cross the sky; one taxis
        if sp:
            x = (-300 + (t * sp + i * 500)) % 1500 - 200
            paste(c, jet(w, tail=SJ), x, y - 20 * math.sin(t + i))
        else:
            paste(c, jet(w, tail=SJ), 300 + 40 * t, 1300 - jet(w).height / 2)
    pin(c, "India's No. 2 airline", 'red', 44, W / 2, 330, t, cu['b1'] + 1.0)
    if cu['b2'] <= t < cu['b3']:
        q = prog(t, cu['b2'], 0.35)
        paste(c, donut_card(15, "of India's flyers", round(eo(prog(t, cu['b2'] + 0.3, 1.0)), 2), 420, SJ), W / 2, 760,
              scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, 'NEARLY', 'gold', 34, W / 2, 560, t, cu['b2'] + 0.2)
    if t >= cu['b3']:
        year_pill(c, '2020') if False else None
        n = int(clamp((t - cu['b3'] - 0.2) / 1.4) * 100)
        bx = Pen(860, 420); bx.rect([3, 3, 857, 417], (252, 250, 246, 240), lw=4, r=24); im = bx.img()
        for k in range(min(n, 50)):
            im.alpha_composite(mini_jet(SJ), (24 + (k % 10) * 82, 24 + (k // 10) * 60))
        paste(c, im, W / 2, 760)
        if n >= 50: pin(c, 'OVER 100 PLANES', 'gold', 54, W / 2, 1030, t, cu['b3'] + 1.5)
        pin(c, 'BY 2020', 'light', 36, W / 2, 520, t, cu['b3'] + 0.2)
    src_pill(c, 'Source: Reuters via AeroCorner (10 Dec 2026); fleet table, Wikipedia (114 planes in 2020)', alpha=eo(prog(t, cu['b2'], 0.3)), y=1380)


def s_crash(c, t, cu):
    c.alpha_composite(view(AIR, x=300, zoom=1.02)); dim(c, 70, (40, 44, 56))
    year_pill(c, '2026')
    j = jet(560, tail=SJ, grey=t >= cu['c6'])
    paste(c, j, 300, 1300 - j.height / 2)
    if t < cu['c2']:
        on_ground(c, person('man', (200, 60, 54), skin=1, h=440), 820, ground=1330)
        pin(c, 'Full pay? Not in ~6 months', 'light', 40, 640, 560, t, cu['c1'] + 2.0)
        pin(c, 'Some staff say', 'dark', 32, 640, 470, t, cu['c1'] + 1.8)
    elif t < cu['c4']:
        q = prog(t, cu['c2'], 0.4)
        paste(c, loan_doc(300, 'NOTICE'), 330, 640, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=-4)
        if t < cu['c3']:
            stamp(c, 'DGCA', 330, 700, t, cu['c2'] + 1.6, 64, (30, 90, 160))
            pin(c, "India's air regulator", 'dark', 36, 720, 520, t, cu['c2'] + 1.0)
            pin(c, 'Show-cause notice · 17 Nov', 'light', 34, 720, 610, t, cu['c2'] + 2.2)
        else:
            paste(c, bars_card((66, 20), ('APPROVED', 'AFTER 30 NOV'), round(eo(prog(t, cu['c3'] + 1.4, 1.2)), 2), 520, (GREEN, SJ)), 690, 720,
                  alpha=eo(prog(t, cu['c3'], 0.3)))
            pin(c, 'Flights a day', 'dark', 36, 690, 470, t, cu['c3'] + 0.4)
    elif t < cu['c6']:
        rows = (('DELHI', 'CANCELLED', (240, 84, 84)), ('MUMBAI', 'CANCELLED', (240, 84, 84)), ('KOLKATA', 'CANCELLED', (240, 84, 84)),
                ('BENGALURU', 'CANCELLED', (240, 84, 84)))
        sh = int(clamp((t - cu['c4'] - 1.0) / 1.2) * 4)
        paste(c, dep_board(rows, sh, 780), W / 2, 640, alpha=eo(prog(t, cu['c4'], 0.3)))
        if t < cu['c5']:
            pin(c, 'From 5 Dec', 'gold', 40, W / 2, 330, t, cu['c4'] + 0.3)
        else:
            q = prog(t, cu['c5'], 0.35)
            paste(c, card_text(('RESTART: 11 DEC',), 520, 64), W / 2, 1000, scale=0.6 + 0.4 * back(q), alpha=eo(q))
            if t >= cu['c5'] + 1.4:
                overlay(c, lambda d, lay: d.line([(310, 1040), (770, 970)], fill=RED + (255,), width=12))
            pin(c, 'Reports: now 17 Dec', 'red', 42, W / 2, 1150, t, cu['c5'] + 2.2)
    else:
        bx = Pen(860, 360); bx.rect([3, 3, 857, 357], (252, 250, 246, 240), lw=4, r=24); im = bx.img()
        lit = int(clamp((t - cu['c6'] - 0.6) / 0.8) * 6)
        for k in range(40):
            im.alpha_composite(mini_jet(SJ) if k < lit else jet(110, grey=True), (24 + (k % 10) * 82, 24 + (k // 10) * 82))
        paste(c, im, W / 2, 680)
        pin(c, '6 IN SERVICE (reported)', 'gold', 46, W / 2, 920, t, cu['c6'] + 1.4)
    src_pill(c, 'Source: Moneylife (4 Dec); AeroCorner citing CNBC-TV18, PTI & Bloomberg (4–10 Dec 2026)', alpha=eo(prog(t, cu['c1'] + 1.0, 0.3)), y=1380)


def s_grave(c, t, cu):
    c.alpha_composite(view(AIR, x=120 + 120 * eio(t / 12)))
    if t < cu['d2']:
        dim(c, 150, (20, 22, 32))
        q = prog(t, 0.05, 0.35)
        paste(c, banner(('NOT THE FIRST.',), 120, gold_words=('FIRST.',)), W / 2, 600, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        if t >= cu['d1'] + 1.8:
            stamp(c, 'NOT EVEN CLOSE', W / 2, 820, t, cu['d1'] + 1.8, 70, RED)
        return
    for i, (k, name, yr, x, y) in enumerate((('d2', 'KINGFISHER', '2012', 290, 640), ('d3', 'JET AIRWAYS', '2019', 790, 860), ('d4', 'GO FIRST', '2023', 290, 1080))):
        if t < cu[k]: continue
        q = prog(t, cu[k], 0.4); j = jet(420, grey=True)
        paste(c, j, x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, f'{name} · {yr}', 'light', 34, x, y - 110, t, cu[k] + 0.1)
        if t >= cu[k] + 0.9: stamp(c, 'GROUNDED', x + 40, y + 10, t, cu[k] + 0.9, 46, RED, rot=-8)
    if t >= cu['d5']:
        pin(c, '3 BIG NAMES · 11 YEARS', 'gold', 50, W / 2, 1250, t, cu['d5'] + 0.2)
    src_pill(c, 'Source: Bloomberg via Gulf News (6 May 2023)', alpha=eo(prog(t, cu['d2'], 0.3)), y=1380)


def s_fuel(c, t, cu):
    c.alpha_composite(view(AIR, x=420, zoom=1.03))
    if t < cu['e2']:
        dim(c, 150, (20, 22, 32))
        q = prog(t, 0.05, 0.35)
        paste(c, banner(('WHAT KEEPS', 'KILLING THEM?'), 104), W / 2, 600, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        if t >= cu['e1'] + 1.5: pin(c, '3 THINGS', 'gold', 60, W / 2, 850, t, cu['e1'] + 1.5)
        return
    pin(c, '1 · FUEL', 'gold', 56, W / 2, 330, t, cu['e2'])
    tq = eo(prog(t, cu['e2'] + 0.1, 1.4))
    tr = truck((230, 226, 214), 460, 'JET FUEL')
    paste(c, tr, -260 + 560 * tq, 1300 - tr.height / 2)
    if t >= cu['e3']:
        paste(c, donut_card(45, 'India: up to', round(eo(prog(t, cu['e3'] + 0.3, 1.2)), 2), 400, SJ), 300, 690, alpha=eo(prog(t, cu['e3'], 0.3)))
        pin(c, "of an airline's costs", 'dark', 32, 300, 940, t, cu['e3'] + 1.6)
    if t >= cu['e4']:
        paste(c, donut_card(25, 'Many countries', round(eo(prog(t, cu['e4'] + 0.3, 1.0)), 2), 400, (90, 130, 190)), 780, 690, alpha=eo(prog(t, cu['e4'], 0.3)))
    if t >= cu['e5']:
        stamp(c, 'HEAVILY TAXED', 640, 1120, t, cu['e5'] + 0.6, 64, RED, rot=-6)
    src_pill(c, 'Source: YourStory (Jan 2026): fuel 35–45% of costs in India vs 20–25% in many markets', alpha=eo(prog(t, cu['e3'], 0.3)), y=1380)


def s_dollar(c, t, cu):
    c.alpha_composite(view(AIR, x=200, zoom=1.03)); dim(c, 60)
    pin(c, '2 · THE DOLLAR', 'gold', 56, W / 2, 330, t, 0.05)
    j = jet(520, tail=SJ); paste(c, j, 300, 1300 - j.height / 2)
    if t >= cu['e7']:
        tilt = eio(prog(t, cu['e7'] + 1.8, 0.9))          # seesaw: rupee drops, rent rises
        ang = -12 * tilt; cx, cy = W / 2, 820
        overlay(c, lambda d, lay: d.polygon([(cx - 50, cy + 110), (cx + 50, cy + 110), (cx, cy + 10)], fill=INK + (255,)))
        beam = Pen(820, 30); beam.rect([2, 2, 818, 28], (150, 104, 70), lw=3, r=10)
        paste(c, beam.img(), cx, cy, rot=ang)
        dx = 330 * math.cos(math.radians(ang)); dy = 330 * math.sin(math.radians(ang))
        lease = card_text(('$ LEASE', 'RENT'), 300, 56)
        paste(c, lease, cx - dx, cy + dy - lease.height / 2 - 14, alpha=eo(prog(t, cu['e7'], 0.3)))
        rup = note('₹', 240, (150, 170, 120))
        paste(c, rup, cx + dx, cy - dy - rup.height / 2 - 14, alpha=eo(prog(t, cu['e7'] + 1.2, 0.3)))
        if t >= cu['e7'] + 1.8:
            pin(c, 'RUPEE FALLS', 'red', 34, cx + dx, cy - dy + 70, t, cu['e7'] + 1.9)
            pin(c, 'RENT GOES UP', 'gold', 34, cx - dx + 40, cy + dy + 70, t, cu['e7'] + 2.4)
        pin(c, 'Planes leased from abroad', 'dark', 36, W / 2, 440, t, cu['e7'] + 0.2)
    if t >= cu['e8']:
        q = prog(t, cu['e8'], 0.4)
        tk = Pen(440, 200); tk.rect([3, 3, 437, 197], (252, 250, 246), lw=4, r=16); tk.line([(300, 10), (300, 190)], (180, 170, 160), 3)
        tk.text('TICKET', 150, 60, 40, INK); tk.text('PAID IN ₹', 150, 130, 36, SJ)
        paste(c, tk.img(), 760, 1130, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=4)
    src_pill(c, 'Source: Bloomberg via Gulf News (6 May 2023): a weaker rupee raises the cost of leasing planes from abroad', alpha=eo(prog(t, cu['e7'], 0.3)), y=1380)


def s_fares(c, t, cu):
    c.alpha_composite(view(AIR, x=360, zoom=1.02))
    pin(c, '3 · FARE WARS', 'gold', 56, W / 2, 330, t, 0.05)
    big = jet(620, tail=(40, 70, 150)); small = jet(380, tail=SJ)
    paste(c, big, 330, 1300 - big.height / 2)
    sq = eo(prog(t, cu['e11'], 0.8))
    paste(c, small, 820 + 30 * sq, 1300 - small.height / 2, alpha=1 - 0.4 * sq)
    if t >= cu['e10']:
        for i in range(3):
            qq = prog(t, cu['e10'] + 0.6 + i * 0.5, 0.35)
            if qq > 0: paste(c, sale_sign(170, 'CHEAP SEATS', (196, 62, 52)), 220 + i * 320, 640 + (i % 2) * 120, scale=0.5 + 0.5 * back(qq), alpha=eo(qq), rot=-6 + i * 6)
        pin(c, 'Made back on other routes', 'dark', 36, W / 2, 470, t, cu['e10'] + 3.0)
    if t >= cu['e11']:
        coin_flow(c, [(820, 1180), (900, 900), (980, 560)], t - cu['e11'], n=5)
        stamp(c, 'OUT OF CASH', 760, 1000, t, cu['e11'] + 1.2, 66, RED)
    src_pill(c, 'Source: Bloomberg via Gulf News (6 May 2023): "ultra-cheap fares on routes flown by rivals"', alpha=eo(prog(t, cu['e10'], 0.3)), y=1380)


def s_now(c, t, cu):
    c.alpha_composite(view(AIR, x=100 + 160 * eio(t / 16)))
    year_pill(c, '2026')
    if t < cu['f2']:
        tr = truck((230, 226, 214), 460, 'JET FUEL'); paste(c, tr, 330, 1300 - tr.height / 2)
        q = prog(t, cu['f1'] + 1.6, 0.4)
        paste(c, card_text(('MORE THAN 2×',), 560, 90, 'jet fuel costs, says SpiceJet'), W / 2, 680, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['f1'] + 3.2), alpha=eo(q))
        pin(c, 'West Asia war', 'red', 40, W / 2, 470, t, cu['f1'] + 1.0)
        src_pill(c, 'Source: SpiceJet statement via AeroCorner (4 Dec 2026)', alpha=eo(prog(t, cu['f1'] + 1.0, 0.3)), y=1380)
    elif t < cu['f3']:
        dim(c, 90)
        q = prog(t, cu['f2'] + 1.6, 0.4)
        paste(c, card_text(('₹1,843 CRORE',), 780, 100, 'net loss, year to March 2026 (standalone)', SJ), W / 2, 680, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['f2'] + 2.4), alpha=eo(q))
        pin(c, 'Loss', 'dark', 44, W / 2, 470, t, cu['f2'] + 0.6)
        src_pill(c, 'Source: Free Press Journal (8 Dec 2026); its auditor resigned, raising going-concern doubts', alpha=eo(prog(t, cu['f2'] + 0.6, 0.3)), y=1380)
    else:
        small = jet(320, tail=SJ, grey=True); paste(c, small, 190, 1300 - small.height / 2)
        for k, (x, col) in enumerate(((620, (40, 70, 150)), (900, (150, 40, 60)))):
            bj = jet(420, tail=col); paste(c, bj, x, 1180 - k * 40 - bj.height / 2)
        for i in range(5):                                    # flyers walk from the grounded jet to the survivors
            g = clamp((t - cu['f3'] - 0.3 - i * 0.35) / 2.2)
            if g <= 0: continue
            x = 260 + 460 * eo(g)
            on_ground(c, person('man' if i % 2 else 'woman', SIGNS[i % len(SIGNS)], skin=i % 3, h=200), x, dy=walk_y(t + i) * (1 - g), ground=1420)
        if t >= cu['f4']:
            q = prog(t, cu['f4'], 0.4)
            paste(c, donut_card(90, 'IndiGo + Air India group', round(eo(prog(t, cu['f4'] + 0.4, 1.4)), 2), 440, (40, 70, 150)), W / 2, 690,
                  scale=0.6 + 0.4 * back(q), alpha=eo(q))
            pin(c, 'ABOUT 9 IN 10 FLYERS', 'gold', 44, W / 2, 470, t, cu['f4'] + 2.0)
            src_pill(c, 'Source: YourStory (Jan 2026): IndiGo ~64–65%, Air India group ~26–27% of domestic flyers', alpha=eo(prog(t, cu['f4'], 0.3)), y=1380)


def s_end(c, t, cu):
    c.alpha_composite(view(AIR, x=300, zoom=1.04)); dim(c, 110, (20, 22, 32))
    j = jet(420, tail=SJ, grey=True); paste(c, j, 260, 1300 - j.height / 2)
    k0 = cu['g1']; kick = k0 + 1.62   # "You keep losing choices."
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('INDIA KEEPS', 'LOSING AIRLINES.'), 104), W / 2, 470 if t >= kick else 600, scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('YOU KEEP', 'LOSING CHOICES.'), 150, gold_words=('CHOICES.', 'YOU')), W / 2, 820, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Would you book SpiceJet again?', 42, (255, 255, 255)), (40, 26))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1180, alpha=eo(qb))


FN = {'hook': s_hook, 'peak': s_peak, 'crash': s_crash, 'grave': s_grave, 'fuel': s_fuel, 'dollar': s_dollar, 'fares': s_fares, 'now': s_now, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, sepia_amt=0.85 if name == 'grave' and gt - s0 >= cu['d2'] else 0.0)
    k = T.line_at(gt)
    if k and k != 'g1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 2.45, 'stamp'), (S_['a1'] + 2.75, 'tick'), (S_['a2'], 'tick')]
    ev += [(S_['b1'] + 1.0, 'tick'), (S_['b2'] + 0.3, 'rise'), (S_['b3'] + 0.2, 'tick'), (S_['b3'] + 1.5, 'hit')]
    ev += [(S_['c1'] + 2.0, 'tick'), (S_['c2'] + 1.6, 'stamp'), (S_['c3'] + 1.4, 'rise'), (S_['c4'] + 1.0, 'tick'), (S_['c4'] + 1.6, 'tick'),
           (S_['c4'] + 2.2, 'tick'), (S_['c5'] + 1.4, 'stamp'), (S_['c5'] + 2.2, 'hit'), (S_['c6'] + 1.4, 'hit')]
    ev += [(S_['d1'] + 1.8, 'stamp')] + [(S_[k] + 0.9, 'stamp') for k in ('d2', 'd3', 'd4')] + [(S_['d5'] + 0.2, 'hit')]
    ev += [(S_['e1'] + 1.5, 'hit'), (S_['e2'], 'hit'), (S_['e3'] + 0.3, 'rise'), (S_['e5'] + 0.6, 'stamp')]
    ev += [(S_['e6'], 'hit'), (S_['e7'] + 1.8, 'whoosh'), (S_['e8'], 'tick')]
    ev += [(S_['e9'], 'hit')] + [(S_['e10'] + 0.6 + i * 0.5, 'tick') for i in range(3)] + [(S_['e11'] + 1.2, 'stamp')]
    ev += [(S_['f1'] + 1.6, 'hit'), (S_['f2'] + 1.6, 'hit'), (S_['f4'] + 0.4, 'rise'), (S_['f4'] + 2.0, 'hit')]
    ev += [(S_['g1'], 'hit'), (S_['g1'] + 1.62, 'hit'), (S_['g1'] + DURS['g1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=23, drop=S_['g1'] - 0.4)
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
