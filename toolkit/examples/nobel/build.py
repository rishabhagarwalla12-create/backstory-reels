"""Nobel Prize reel (10 Dec 2026, 7 PM): why an explosives maker paid for peace. Ceremony day; Indian-origin
Navi Pillay gets the Peace Prize in Oslo. Illustrated style, ~95 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/nobel'
LINES = json.load(open('/home/claude/tts/nobel.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['h1', 'h2']), ('today', ['s1', 's2', 's3']), ('dyn', ['c1', 'c2', 'c3', 'c4']),
          ('obit', ['t1', 't2', 't3', 't4', 't5', 't6']), ('will', ['w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'w7']),
          ('india', ['i1', 'i2', 'i3']), ('wobble', ['r1', 'r2', 'r3', 'r4']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'c1': '1867. A Swedish chemist, Alfred Nobel, patents dynamite.', 'c3': 'He ends up with nearly 100 factories making explosives.',
            't1': 'Then, in 1888, his brother Ludvig dies in France.', 't4': 'Its obituary calls him "the merchant of death".',
            'w7': 'They fail. In 1901, the first prizes go out.', 'i1': 'In 1913, Rabindranath Tagore becomes the first Asian winner.',
            'i2': 'Today, each prize is worth about ₹11 crore.', 'i3': 'Tonight, 9 more winners collect theirs in Stockholm.'})

STAGE = stage(spot=0.0)
STAGE_SPOT = stage(spot=1.0)
SEP = (236, 222, 196)


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.22 * math.sin(min(1, q) * math.pi) if q > 0 else 1


def popin(c, im, x, y, t, t0, dur=0.4, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)


@functools.lru_cache(maxsize=2)
def oslo_world():
    c = sky(1400, H, (150, 186, 220), (236, 232, 222)).copy()
    for i in range(3): c.alpha_composite(cloud(240, i + 5), (100 + i * 450, 300 + (i % 2) * 80))
    c.alpha_composite(skyline(1400, 560, 4), (0, 1000 - 560))
    p = Pen(1400, 940); p.rect([-10, 0, 1410, 260], (80, 130, 170), ol=None)
    for k in range(10): p.line([(60 + k * 130, 40 + k * 20), (180 + k * 130, 40 + k * 20)], (140, 182, 212), 3)
    p.rect([-10, 260, 1410, 290], (200, 194, 182), lw=3); p.rect([-10, 290, 1410, 940], (186, 176, 160), ol=None)
    c.alpha_composite(p.img(), (0, 1000))
    return c


@functools.lru_cache(maxsize=2)
def hills_world():
    c = sky(1500, H, (176, 204, 222), (240, 234, 220)).copy()
    for i in range(3): c.alpha_composite(cloud(240, i + 1), (160 + i * 430, 320 + (i % 2) * 70))
    c.alpha_composite(hills(1500, 520, 4), (0, 1180 - 520))
    p = Pen(1500, 760)
    p.rect([-10, 0, 1510, 760], (170, 150, 110), ol=None)
    # railway track across the ground
    p.rect([-10, 120, 1510, 150], (120, 100, 80), ol=None)
    for k in range(0, 1500, 60): p.rect([k, 100, k + 26, 170], (110, 80, 56), lw=2)
    p.line([(-10, 115), (1510, 115)], (90, 90, 96), 8); p.line([(-10, 155), (1510, 155)], (90, 90, 96), 8)
    # mine entrance on the right
    c.alpha_composite(p.img(), (0, 1180))
    m = Pen(300, 260); m.ell([10, 20, 290, 300], (110, 96, 80), lw=4); m.ell([60, 80, 240, 300], (30, 26, 24), ol=None)
    m.rect([50, 70, 70, 260], (130, 96, 60), lw=3); m.rect([230, 70, 250, 260], (130, 96, 60), lw=3); m.rect([40, 60, 260, 86], (130, 96, 60), lw=3)
    c.alpha_composite(m.img(), (1150, 1180 - 250))
    return c


@functools.lru_cache(maxsize=2)
def street1888():
    c = sky(1300, H, (190, 200, 210), (236, 228, 214)).copy()
    c.alpha_composite(buildings_back(1300, 520, 7), (0, 1160 - 520))
    p = Pen(1300, 800); p.rect([-10, 0, 1310, 800], (176, 166, 150), ol=None)
    for k in range(0, 1300, 90): p.line([(k, 0), (k - 60, 800)], (160, 150, 136), 3)
    c.alpha_composite(p.img(), (0, 1160))
    return c


def s_hook(c, t, cu):
    c.alpha_composite(view(STAGE_SPOT, zoom=1.0 + 0.04 * t / 5))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    # medal hangs centre, dynamite in front with a burning fuse
    paste(c, medal(300, 'PEACE', glow=0.6), 540 + sh, 790 + 8 * math.sin(t * 2.4), rot=3 * math.sin(t * 1.7))
    paste(c, dynamite(300, 1 - 0.25 * clamp(t / 6), t), 540 + sh, 1130 + 4 * math.sin(t * 3), rot=-6, scale=1.0 + 0.03 * math.sin(t * 8))
    paste(c, banner(('PEACE PRIZE.', 'DYNAMITE MONEY.'), 118, gold_words=('DYNAMITE',)), W / 2 + sh, 440)
    q = prog(t, cu['h2'], 0.35)
    if q > 0: paste(c, pill('Why did an explosives maker pay for peace?', 'red', 36), W / 2, 1330, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_today(c, t, cu):
    c.alpha_composite(view(oslo_world(), x=100 + 200 * eio(t / 9)))
    year_pill(c, 'TODAY')
    popin(c, pill('Oslo, Norway · 10 Dec', 'dark', 42), W / 2, 420, t, 0.05)
    # Pillay walks to a podium
    g = eo(prog(t, cu['s1'] + 0.3, 1.1)); x = -150 + 520 * g
    on_ground(c, person('woman', (200, 70, 90), skin=1, h=400), x, dy=walk_y(t) * (1 - g), ground=1280)
    pod = Pen(240, 260); pod.rect([20, 30, 220, 258], (120, 84, 60), lw=4, r=6); pod.rect([0, 0, 240, 40], (150, 108, 76), lw=4, r=6)
    on_ground(c, pod.img(), 760, ground=1280)
    if t >= cu['s1'] + 1.2:
        popin(c, pill('NAVI PILLAY', 'light', 44), x, 820, t, cu['s1'] + 1.2)
        popin(c, pill('Nobel Peace Prize 2026', 'gold', 34), x, 735, t, cu['s1'] + 1.6)
    if t >= cu['s2']:
        popin(c, pill('Judge · South Africa', 'dark', 34), 760, 560, t, cu['s2'] + 0.2)
        popin(c, flag('india', 130), 650, 680, t, cu['s2'] + 1.4)
        popin(c, pill('Tamil Indian parents', 'light', 34), 820, 680, t, cu['s2'] + 1.4)
    if t >= cu['s3']:
        q = eo(prog(t, cu['s3'], 0.6))
        paste(c, medal(200, 'PEACE', glow=0.5), 760, 1000 - 40 * q, alpha=q)
        popin(c, pill('Paid for by one man', 'red', 36), 760, 1180, t, cu['s3'] + 0.8)
    src_pill(c, 'Source: nobelprize.org; News On Air (9 Oct 2026)', alpha=eo(prog(t, cu['s1'] + 1.2, 0.3)), y=1380)


def s_dyn(c, t, cu):
    c.alpha_composite(view(hills_world(), x=60 + 260 * eio(t / 13)))
    year_pill(c, '1867')
    # Nobel with dynamite (before c3)
    if t < cu['c3']:
        on_ground(c, person('office', (60, 60, 72), skin=0, h=400), 330, ground=1300)
        paste(c, dynamite(190, 1.0, t, spark=False), 450, 1050, rot=8)
        popin(c, pill('ALFRED NOBEL', 'light', 42), 330, 840, t, 0.4)
        popin(c, pill('DYNAMITE: PATENTED', 'gold', 40), W / 2, 430, t, cu['c1'] + 2.4)
        if t >= cu['c2']:
            for i, (lab, tt) in enumerate((('MINES', 0.1), ('RAILWAYS', 0.9), ('ARMIES', 1.8))):
                popin(c, pill(lab, 'red' if i == 2 else 'dark', 40), 760, 560 + i * 110, t, cu['c2'] + tt)
            # a little train crosses
            tx = -400 + 1700 * prog(t, cu['c2'] + 0.8, 3.5)
            if 0 < prog(t, cu['c2'] + 0.8, 3.5) < 1:
                tr = Pen(380, 160); tr.rect([10, 30, 250, 130], (60, 60, 70), lw=4, r=10); tr.rect([250, 60, 370, 130], (120, 40, 40), lw=4, r=8)
                tr.rect([40, 0, 80, 40], (60, 60, 70), lw=3)
                for wx in (60, 160, 300): tr.ell([wx - 22, 112, wx + 22, 156], (40, 40, 44), lw=3)
                paste(c, tr.img(), tx, 1240)
                smoke(c, tx - 130, 1150, t, n=4, size=30)
    else:
        # factories multiply
        n = int(clamp((t - cu['c3']) / 2.4) * 15)
        for i in range(n):
            row, col = divmod(i, 5)
            fx = 150 + col * 195; fy = 620 + row * 200
            paste(c, factory(170), fx, fy)
            smoke(c, fx + 40, fy - 70, t + i * 0.3, n=3, size=18)
        cnt = int(round(clamp((t - cu['c3']) / 2.4) * 100))
        paste(c, pill(f'~{cnt} FACTORIES', 'gold', 46), W / 2, 420)
        if t >= cu['c4']:
            q = eo(prog(t, cu['c4'], 0.5))
            for k in range(6):
                paste(c, coins(5, 90), 300 + k * 96, 1250 - 30 * (k % 2), alpha=q, scale=0.8 + 0.2 * q)
            popin(c, pill('A FORTUNE', 'dark', 44), W / 2, 1120, t, cu['c4'] + 0.3)
    src_pill(c, 'Source: History.com (dynamite 1867; ~100 explosives & munitions factories)', alpha=eo(prog(t, cu['c1'] + 2.4, 0.3)), y=1380)


def s_obit(c, t, cu):
    c.alpha_composite(view(street1888(), x=80 + 120 * eio(t / 16)))
    year_pill(c, '1888')
    if t < cu['t3']:
        popin(c, pill('Cannes, France', 'dark', 42), W / 2, 420, t, 0.2)
        # Ludvig: a grave-style card
        q = prog(t, cu['t1'] + 1.6, 0.5)
        card = Pen(420, 300); card.rect([4, 4, 416, 296], (246, 242, 232), lw=4, r=20)
        card.text('LUDVIG NOBEL', 210, 70, 40, INK); card.text('Alfred\'s brother', 210, 130, 30, (110, 100, 90)); card.text('dies, 1888', 210, 210, 44, RED)
        paste(c, card.img(), W / 2, 720, alpha=eo(q), scale=0.7 + 0.3 * back(q))
        if t >= cu['t2']:
            stamp(c, 'THE TWIST', W / 2, 1010, t, cu['t2'], 90, RED, rot=-6)
    else:
        # the newspaper flies in, Alfred reads it
        q = eo(prog(t, cu['t3'] + 0.4, 0.6))
        paper = newspaper(720, 'PARIS · 1888', ('LE MARCHAND DE', 'LA MORT EST MORT'), '1888')
        paste(c, paper, W / 2 + 600 * (1 - q), 760, rot=-4 * (1 - q) + 2 * math.sin(t * 1.3), scale=0.92)
        if t >= cu['t4']:
            popin(c, pill('"The merchant of death is dead"', 'red', 36), 610, 1180, t, cu['t4'] + 0.6)
        if t >= cu['t5']:
            popin(c, pill('Rich from new ways to kill', 'dark', 34), 610, 1280, t, cu['t5'] + 0.3)
        if t >= cu['t6']:
            on_ground(c, person('office', (60, 60, 72), skin=0, h=330), 135, ground=1400)
            popin(c, pill('Alfred, alive', 'light', 30), 150, 1010, t, cu['t6'] + 0.1)
    src_pill(c, 'The story as told by History.com & Smithsonian; the obituary itself has never been found', alpha=eo(prog(t, cu['t3'], 0.3)), y=1380)


def s_will(c, t, cu):
    c.alpha_composite(view(HALLW, zoom=1.0 + 0.03 * t / 20))
    year_pill(c, '1895' if t < cu['w7'] + 1.0 else '1901')
    if t < cu['w2']:
        popin(c, pill('Paris · 27 Nov 1895', 'dark', 42), W / 2, 420, t, 0.1)
        q = eo(prog(t, cu['w1'] + 0.6, 0.5))
        paste(c, loan_doc(300, 'WILL'), W / 2, 760 - 40 * (1 - q), alpha=q, rot=-3)
        # pen signature line drawing
        ps = prog(t, cu['w1'] + 1.6, 0.9)
        if ps > 0:
            overlay(c, lambda d, lay: d.line([(470, 905), (470 + 120 * ps, 900 - 10 * math.sin(ps * 9))], fill=(40, 60, 150, 255), width=6))
    elif t < cu['w6']:
        # fortune -> fund -> prizes
        paste(c, bank('THE FUND', 420), 280, 640)
        coin_flow(c, [(900, 330), (520, 520), (300, 620)], t, n=5, size=48) if t < cu['w3'] else None
        popin(c, pill('Most of his fortune', 'gold', 36), 760, 430, t, cu['w2'] + 0.3)
        if t >= cu['w3']:
            popin(c, pill('Interest pays prizes, every year', 'dark', 34), 700, 560, t, cu['w3'] + 0.2)
            coin_flow(c, [(420, 760), (700, 860), (900, 900)], t, n=4, size=44)
        labels = ('PHYSICS', 'CHEMISTRY', 'MEDICINE', 'LITERATURE')
        if t >= cu['w4']:
            for i, lab in enumerate(labels):
                tt = cu['w4'] + i * 0.45
                popin(c, medal(170, ''), 150 + i * 195, 1040, t, tt)
                popin(c, pill(lab, 'light', 24), 150 + i * 195, 1180, t, tt + 0.1)
        if t >= cu['w5']:
            q = prog(t, cu['w5'], 0.4)
            paste(c, medal(250, 'PEACE', glow=0.8), 900, 780, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['w5'] + 0.4), alpha=eo(q * 1.5))
    else:
        # angry family, then the first prizes
        if t < cu['w7'] + 1.0:
            for i, (kind, col, sk) in enumerate((('man', (90, 70, 110), 0), ('woman', (120, 90, 60), 0), ('elder', (0, 0, 0), 0))):
                x = 220 + i * 320; bob = 6 * math.sin(t * 9 + i)
                on_ground(c, person(kind, col, skin=sk, h=360), x, dy=bob, ground=1300)
                popin(c, pill('!', 'red', 50), x + 60, 880 + bob, t, cu['w6'] + 0.2 + i * 0.2)
            popin(c, pill('The family challenges the will', 'dark', 38), W / 2, 460, t, cu['w6'] + 0.4)
            if t >= cu['w7']:
                stamp(c, 'THE WILL STANDS', W / 2, 620, t, cu['w7'] + 0.2, 70, GREEN, rot=-5)
        else:
            q = prog(t, cu['w7'] + 1.0, 0.4)
            stamp(c, '1901', W / 2, 520, t, cu['w7'] + 1.0, 130, (150, 40, 40), rot=-4)
            for i in range(5):
                popin(c, medal(150, 'PEACE' if i == 4 else ''), 160 + i * 190, 860, t, cu['w7'] + 1.3 + i * 0.12)
            popin(c, pill('The first Nobel Prizes', 'dark', 40), W / 2, 1080, t, cu['w7'] + 1.6)
    src_pill(c, "Source: History.com; Nobel's will (27 Nov 1895) via nobelprize.org", alpha=eo(prog(t, cu['w1'] + 0.6, 0.3)), y=1380)


HALLW = hall(False)


def s_india(c, t, cu):
    if t < cu['i2']:
        c.alpha_composite(view(street_world(('BOOKS', 'TEA STALL', 'CLOTH', 'SWEETS', 'PRINT PRESS'), width=1500, seed=4), x=60 + 120 * eio(t / 6)))
        year_pill(c, '1913')
        g = eo(prog(t, 0.2, 1.0))
        on_ground(c, person('elder', (0, 0, 0), skin=1, h=380), 300 + 120 * g, dy=walk_y(t) * (1 - g) + 20)
        popin(c, pill('RABINDRANATH TAGORE', 'light', 40), W / 2, 430, t, cu['i1'] + 1.0)
        popin(c, medal(220, 'LIT.'), 760, 760, t, cu['i1'] + 2.2)
        popin(c, pill('First Asian winner', 'gold', 40), 760, 960, t, cu['i1'] + 2.6)
        src_pill(c, 'Source: nobelprize.org (Literature 1913)', alpha=eo(prog(t, cu['i1'] + 1.0, 0.3)), y=1380)
    else:
        c.alpha_composite(view(NIGHTH, zoom=1.0 + 0.03 * (t - cu['i2']) / 6))
        year_pill(c, '2026')
        q = prog(t, cu['i2'] + 0.3, 0.4)
        card = Pen(880, 350); card.rect([3, 3, 877, 347], (252, 250, 246), lw=4, r=24)
        card.text('EACH PRIZE', 440, 60, 40, INK); card.text('12 million Swedish kronor', 440, 300, 34, (110, 100, 90))
        im = card.img(); v = text_img('≈ ₹11 CRORE', 'anton', 110, (46, 124, 84)); im.alpha_composite(v, (int(440 - v.width / 2), 92))
        paste(c, im, W / 2, 560, alpha=eo(q), scale=(0.7 + 0.3 * back(q)) * hit_scale(t, cu['i2'] + 1.6))
        if t >= cu['i3']:
            popin(c, pill('Stockholm · tonight', 'dark', 40), W / 2, 800, t, cu['i3'] + 0.1)
            for i in range(9):
                popin(c, medal(110, ''), 140 + i * 100, 960, t, cu['i3'] + 0.6 + i * 0.12)
            popin(c, pill('9 more winners', 'gold', 38), W / 2, 1110, t, cu['i3'] + 1.8)
        src_pill(c, 'Source: nobelprize.org; AP via New Times (Oct 2026); ₹ at ~₹93 a dollar', alpha=eo(prog(t, cu['i2'] + 0.3, 0.3)), y=1380)


NIGHTH = hall(True)


def s_wobble(c, t, cu):
    c.alpha_composite(view(street1888(), x=200)); 
    overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(30, 26, 22, 170)))
    # stacks of old papers
    for i in range(4):
        for k in range(5):
            paste(c, newspaper(200, 'ARCHIVE', ('1888',), '', (226, 218, 198)), 170 + i * 250, 1240 - k * 40, rot=(k % 3 - 1) * 4)
    popin(c, pill('The 1888 obituary', 'light', 42), W / 2, 420, t, 0.1)
    mx = 540 + 300 * math.sin(t * 1.4); my = 760 + 80 * math.cos(t * 1.9)
    paste(c, magnifier(300), mx, my)
    if t >= cu['r2']:
        stamp(c, 'NEVER FOUND', W / 2, 620, t, cu['r2'] + 1.2, 90, RED, rot=-6)
    if t >= cu['r3']:
        popin(c, pill('Some call it a myth', 'gold', 44), W / 2, 980, t, cu['r3'] + 0.2)
    if t >= cu['r4']:
        popin(c, pill('But the will was real', 'dark', 40), W / 2, 1090, t, cu['r4'] + 0.2)
    src_pill(c, 'Source: History.com ("historians have yet to find an original copy"); Smithsonian', alpha=eo(prog(t, cu['r2'], 0.3)), y=1380)


def s_end(c, t, cu):
    c.alpha_composite(STAGE_SPOT)
    k0 = cu['k1']
    paste(c, medal(300, 'PEACE', glow=0.9), 540, 860 + 6 * math.sin(t * 2), rot=2 * math.sin(t * 1.5))
    fz = clamp(1 - (t - k0) / 1.2) * 0.25
    paste(c, dynamite(200, fz, t, spark=fz > 0.03), 540, 1180, rot=-6, alpha=1 - 0.5 * prog(t, k0 + 1.0, 1.0))
    kk = k0 + 1.75  # "...the world hears peace."
    p1 = prog(t, k0, 0.3)
    if t < kk:
        paste(c, banner(('SAY "NOBEL" TODAY.',), 130, gold_words=()), W / 2, 470, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    else:
        p2 = prog(t, kk, 0.35)
        paste(c, banner(('THE WORLD HEARS PEACE.', 'NOT DYNAMITE.'), 140, gold_words=('PEACE.',)), W / 2, 500, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kk + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kk, 0.3))))))
        qb = prog(t, kk + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext("Who should be India's next Nobel winner?", 38, (255, 255, 255)), (36, 28))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 98))
            paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'today': s_today, 'dyn': s_dyn, 'obit': s_obit, 'will': s_will, 'india': s_india, 'wobble': s_wobble, 'end': s_end}
SEPIA = {'dyn': 0.85, 'obit': 0.85, 'will': 0.85, 'wobble': 0.6}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    sep = SEPIA.get(name, 0.0)
    if name == 'india' and gt - s0 < cu['i2']: sep = 0.85
    c = scene_frame(c, gt, T.total, sepia_amt=sep, year=None)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['h2'], 'tick')]
    ev += [(S_['s1'] + 1.2, 'tick'), (S_['s2'] + 0.2, 'tick'), (S_['s2'] + 1.4, 'tick'), (S_['s3'] + 0.8, 'rise')]
    ev += [(S_['c1'] + 2.4, 'stamp'), (S_['c2'] + 0.1, 'tick'), (S_['c2'] + 0.9, 'tick'), (S_['c2'] + 1.8, 'hit'), (S_['c3'], 'rise'), (S_['c4'] + 0.3, 'tick')]
    ev += [(S_['t1'] + 1.6, 'tick'), (S_['t2'], 'stamp'), (S_['t3'] + 0.4, 'whoosh'), (S_['t4'] + 0.6, 'hit'), (S_['t6'] + 0.1, 'tick')]
    ev += [(S_['w1'] + 0.6, 'tick'), (S_['w2'] + 0.3, 'tick'), (S_['w3'] + 0.2, 'tick')]
    ev += [(S_['w4'] + i * 0.45, 'tick') for i in range(4)]
    ev += [(S_['w5'] + 0.4, 'hit'), (S_['w6'] + 0.4, 'tick'), (S_['w7'] + 0.2, 'stamp'), (S_['w7'] + 1.0, 'hit')]
    ev += [(S_['i1'] + 1.0, 'tick'), (S_['i1'] + 2.2, 'rise'), (S_['i2'] + 0.3, 'hit'), (S_['i3'] + 0.6, 'rise')]
    ev += [(S_['r2'] + 1.2, 'stamp'), (S_['r3'] + 0.2, 'tick'), (S_['r4'] + 0.2, 'tick')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 1.75, 'hit'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=21, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=85)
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
