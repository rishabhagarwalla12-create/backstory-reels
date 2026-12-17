"""India-US trade deal, told through one $10 T-shirt (17 Dec 2026, 1:30 PM). Why a 17% tariff is called a "Historic Big Win":
25% was the other option, and the neighbours got 18-20%. Kicker: the one-point lead over Bangladesh is ten cents on a $10 shirt.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/tariff'
LINES = json.load(open('/home/claude/tts/tariff.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('deal', ['b1', 'b2', 'b3', 'b4', 'b5']), ('bill', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']),
          ('race', ['d1', 'd2', 'd3', 'd4', 'd5']), ('catch', ['e1', 'e2', 'e3', 'e4', 'e5']), ('give', ['f1', 'f2', 'f3', 'f4', 'f5']),
          ('status', ['g1']), ('end', ['h1', 'h2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "India's “Historic Big Win” comes with a 17% tax.", 'b2': "India's trade minister posts: “Historic Big Win for Bharat!”", 'b3': 'But look at the tax. Today, America charges many Indian goods 10% extra.',
            'b4': 'With the deal? 17%.', 'c1': 'Follow one T-shirt. Made in Tiruppur, sold to America for $10.', 'c2': 'At the US port, the normal tax comes first. $1.65.',
            'c3': "Then Trump's extra tax. Today, that's $1 more.", 'c4': 'But last month, America proposed raising it. To as much as 25%.', 'c5': '$2.50, on one shirt.', 'c6': 'Unless India made a deal. Then, 17%.',
            'd4': 'Vietnam faces 20%, if it signs a deal. Bangladesh, 18%.', 'd5': 'India, 17%. One point ahead.', 'e2': 'In Bangladesh, labour is 20 to 25% cheaper.',
            'e4': 'One textile industry leader says India still trails by 5 to 10%.', 'e5': "And Pakistan? It isn't on the new list. It stays at 10%, for now.", 'f2': 'About $16 billion of Indian exports will skip the extra tax.',
            'f4': 'And Trump says India will buy $500 billion of American goods.'})
INDC, BDC, VNC, IDC, PKC = (250, 248, 240), (206, 232, 214), (250, 222, 190), (238, 214, 220), (214, 232, 206)
PORT, FLOOR_, PLAIN, STORE, SHOP2, TRACK, BEACH = port_world(), garment_floor(sign='TIRUPPUR KNITWEAR'), garment_floor(), store_world(), store_world(sign=''), track_world(), beach_world()


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def slam(c, lines, size, gold, x, y, t, t0, dur=0.3):
    q = prog(t, t0, dur)
    if q > 0: paste(c, banner(lines, size, gold_words=gold), x, y, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1415)
@functools.lru_cache(maxsize=16)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-8, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    a = ptext(s, 42, (255, 255, 255)); box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98))
    paste(c, box, W / 2, 1375, alpha=eo(q))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(PORT, x=160 + 14 * t, zoom=1.0 + 0.05 * t / 6)); sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4)); k = cu['a2']
    up = 0 if t < k else 1
    r = swing(t + 0.4, 3, 3); paste(c, tshirt(INDC, 620), 470, 1060 + 8 * math.sin(t * 3), rot=r)
    paste(c, price_tag('17% TAX', 460, (196, 44, 48), (255, 250, 240), sub='from America'), 800, 1140 + 10 * math.sin(t * 3 + 1), rot=8 + swing(t, 7, 4), scale=hit_scale(t, 2.5, 0.4))
    if not up: paste(c, banner(('A BIG WIN?', '17% TAX.'), 190, gold_words=('17%', 'TAX')), W / 2 + sh, 510)
    else:
        slam(c, ('WHAT DID', 'INDIA WIN?'), 190, ('WIN',), W / 2, 510, t, k + 0.85) if t >= k + 0.85 else paste(c, banner(('A BIG WIN?', '17% TAX.'), 190, gold_words=('17%', 'TAX')), W / 2, 510)
        pop_in(c, flag('usa', 230), 880, 880, t, k + 0.05, rot=swing(t, 4, 3))


@functools.lru_cache(maxsize=128)
def tax_bars(p1, p2, hot):
    w, h = 900, 620; pn = Pen(w, h); pn.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=5, r=26); pn.text('EXTRA US TAX ON MANY INDIAN GOODS', w / 2, 52, 36, INK)
    for i, (v, p, col, lab) in enumerate(((10, p1, (90, 130, 190), 'TODAY'), (17, p2, (206, 60, 52), 'WITH THE DEAL'))):
        x = 110 + i * 390; hh = 24.0 * v * p; pn.line([(x - 30, 530), (x + 320, 530)], INK, 4); pn.text(lab, x + 145, 572, 34, INK)
        if hh > 4:
            pn.rect([x + 35, 530 - hh, x + 255, 530], col, lw=5, r=6); im = text_img(f'{v * p:.0f}%', 'anton', 100 * S, (255, 250, 240))
            if hh > 130: pn.im.alpha_composite(im, (int((x + 145) * S - im.width / 2), int((530 - hh / 2) * S - im.height / 2)))
    return pn.img()


def s_deal(c, t, cu):
    c.alpha_composite(view(BEACH, x=200 + 6 * t)); kb, k3, k4, k5 = cu['b2'], cu['b3'], cu['b4'], cu['b5']
    d = eo(t / 0.8); a, b = 380 - 300 * (1 - d), 700 + 300 * (1 - d)
    on_ground(c, person('office', (60, 80, 130), 1, 470), a, dy=20 + walk_y(t, 2.2, 6) * (1 - d)); on_ground(c, person('office', (70, 74, 90), 0, 470), b, dy=20 + walk_y(t + .3, 2.2, 6) * (1 - d))
    if d > 0.95 and t < kb + 3.9:  # handshake
        ImageDraw.Draw(c).line([(a + 66, 1120), (W / 2, 1150 + 7 * math.sin(t * 9)), (b - 66, 1120)], fill=INK + (255,), width=30, joint='curve'); ImageDraw.Draw(c).line([(a + 66, 1120), (W / 2, 1150 + 7 * math.sin(t * 9)), (b - 66, 1120)], fill=(224, 172, 130, 255), width=20, joint='curve')
    if t < k3:
        pop_in(c, flag('india', 220), a - 60, 780, t, 0.3, rot=swing(t)); pop_in(c, flag('usa', 220), b + 60, 780, t, 0.45, rot=swing(t + 1))
    if t < kb:
        pin(c, 'MIAMI, 14 DEC 2026', 'gold', 60, W / 2, 400, t, 0.0); pin(c, 'A TRADE DEAL, AT THE G20', 'light', 46, W / 2, 530, t, 1.5); src(c, 'PTI via ThePrint; Reuters (15 Dec 2026)', t, 0.5); return
    if t < k3:
        pop_in(c, post_card('Piyush Goyal', 'Commerce Minister, 15 Dec 2026', '“Historic Big Win / for Bharat!”'), W / 2, 500, t, kb + 0.5); src(c, 'his post on X, via ANI / The Tribune (15 Dec 2026)', t, kb + 0.5); return
    p1 = round(eo((t - k3 - 1.6) / 1.2), 2); p2 = round(eo((t - k4 - 0.75) / 0.5), 2)
    pop_in(c, tax_bars(p1, p2, t > k4), W / 2, 640, t, k3 + 0.1, extra=hit_scale(t, k4 + 1.0, 0.3) if t > k4 else 1)
    pin(c, 'HIGHER THAN TODAY', 'red', 54, W / 2, 1010, t, k5); src(c, 'Baker McKenzie (24 Jul 2026); Reuters via Dawn (15 Dec 2026)', t, k3)


def bill_card(stage, w=600):
    rows = [('T-shirt', '$10.00')]; hot = 0; tot = ('TOTAL TAX', '$0.00')
    if stage >= 1: rows.append(('Normal tax 16.5%', '$1.65')); hot = 1; tot = ('TOTAL TAX', '$1.65')
    if stage >= 2:
        lab, amt, tt = {2: ('10%', '$1.00', '$2.65'), 3: ('25%', '$2.50', '$4.15'), 4: ('17%', '$1.70', '$3.35')}[stage]
        rows.append((f'Extra tax {lab}', amt)); hot = 2; tot = ('TOTAL TAX', tt)
    return receipt('US CUSTOMS BILL', tuple(rows), tot, w, hot)


def s_bill(c, t, cu):
    k2, k3, k4, k5, k6, k7 = (cu[f'c{i}'] for i in range(2, 8))
    if t < k2:
        c.alpha_composite(view(FLOOR_, x=180 + 14 * t)); on_ground(c, person('woman', (214, 80, 120), 1, 430), 200, dy=60 + walk_y(t, 1.4, 5)); on_ground(c, person('man', (58, 98, 158), 2, 430), 900, dy=60 + walk_y(t + .4, 1.4, 5))
        q = eo(t / 0.5); paste(c, tshirt(INDC, 480), W / 2, 1060 + 10 * math.sin(t * 3), scale=0.7 + 0.3 * back(q), rot=swing(t, 3, 3))
        pin(c, 'TIRUPPUR, TAMIL NADU', 'gold', 56, W / 2, 620, t, 1.2); pop_in(c, price_tag('$10', 320, GOLD, (30, 24, 14)), 800, 1130, t, 3.5, rot=8 + swing(t, 6, 4)); return
    c.alpha_composite(view(PORT, x=200 + 8 * (t - k2)))
    on_ground(c, person('office', (40, 54, 96), 0, 470), 190, dy=40 + walk_y(t, 1.2, 4)); paste(c, flag('usa', 150), 190, 830, rot=swing(t))
    paste(c, tshirt(INDC, 230), 330, 1290, rot=swing(t, 4, 3))
    st = 4 if t >= k6 + 1.45 else 3 if t >= k4 + 3.2 else 2 if t >= k3 + 1.9 else 1 if t >= k2 + 2.7 else 0
    t0 = {0: k2, 1: k2 + 2.7, 2: k3 + 1.9, 3: k4 + 3.2, 4: k6 + 1.45}[st]; b = bill_card(st); q = eo((t - k2) / 0.4)
    paste(c, b, 680 + 500 * (1 - q), 500 + b.height / 2 - 60, scale=hit_scale(t, t0, 0.3) if st else 1)
    if t < k3: pin(c, 'NORMAL TAX FIRST', 'light', 50, W / 2, 330, t, k2 + 1.6)
    elif t < k4: pin(c, "TRUMP'S EXTRA TAX, TODAY: 10%", 'dark', 50, W / 2, 330, t, k3 + 0.7)
    elif t < k6: pin(c, 'PROPOSED 25 NOV: UP TO 25%', 'red', 52, W / 2, 330, t, k4 + 1.0); pin(c, '$2.50 ON ONE SHIRT', 'red', 56, 680, 1230, t, k5)
    elif t < k7: pin(c, 'WITH A DEAL: 17%', 'gold', 60, W / 2, 330, t, k6 + 0.2)
    else: fstamp(c, 'WIN 1: A SMALLER RISE', W / 2, 1170, t, k7 + 0.9, 92, (46, 124, 84), -4); pin(c, '10% NOW.  17%, NOT 25%.', 'dark', 54, W / 2, 330, t, k7 + 2.0)
    src(c, 'US tariff schedule 6109.10.00; Flexport (25 Nov 2026); our maths', t, k2 + 0.4)


RUN = (('vietnam', VNC, 20), ('indonesia', IDC, 18), ('bangladesh', BDC, 18), ('india', INDC, 17))
def runners(c, t, pos, tags, speed=1.0, w=178):
    """4 lanes, top to bottom; pos = x per lane; tags = {name: (label, t0)}."""
    for i, (n, col, _) in enumerate(RUN):
        y = 700 + 170 * i + 150; ph = int((t * 9 * speed + i * 2.3) % 8) if speed > 0 else 1; im = shirt_runner(col, w, n, ph)
        paste(c, im, pos[i], y - im.height / 2 + (walk_y(t + i * .2, 3, 7) if speed > 0 else 0))
        if n in tags and t >= tags[n][1]: q = prog(t, tags[n][1], 0.35); paste(c, pill(tags[n][0], 'gold' if n == 'india' else 'dark', 46), pos[i] - 185, y - 100, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_race(c, t, cu):
    k2, k3, k4, k5 = cu['d2'], cu['d3'], cu['d4'], cu['d5']
    if k2 <= t < k3:
        c.alpha_composite(view(STORE, x=180 + 14 * (t - k2))); on_ground(c, person('office', (70, 74, 90), 0, 480), 540, dy=80 + walk_y(t, 1.2, 4)); pin(c, 'A STORE IN AMERICA', 'dark', 54, W / 2, 410, t, k2)
        for i, (n, col, _) in enumerate(RUN[::-1]): pop_in(c, tshirt(col, 225, n), (150, 350, 730, 930)[i], (1130, 890, 890, 1130)[i], t, k2 + 0.9 + 0.35 * i, rot=swing(t + i, 4, 3))
        return
    c.alpha_composite(view(TRACK, x=int(40 * t) % 200 if t < k4 else 200)); base = [300, 300, 300, 300]; z = eo((t - k4) / 2.0)
    if t < k2: runners(c, t, [200 + 90 * t + 14 * math.sin(t * 4 + i) for i in range(4)], {}); pin(c, 'WIN 2: THE RACE', 'gold', 72, W / 2, 360, t, 0.0); return
    if t < k4:
        runners(c, t, [330 + 22 * math.sin(t * 3 + 1.7 * i) for i in range(4)], {}); pop_in(c, speech('“you pay less tariffs than / your other competitor”', 800, 46), W / 2, 420, t, k3 + 0.2); pin(c, 'Piyush Goyal, to ANI', 'dark', 40, 700, 560, t, k3 + 0.7); src(c, 'ANI via Indian Defence News (15 Dec 2026)', t, k3); return
    j = lambda i: 12 * math.sin(t * 3 + 1.7 * i); ind = eo((t - k5 - 0.3) / 0.9)
    pos = [350 + j(0), 330 + j(1) + 250 * z, 330 + j(2) + 250 * z, 330 + j(3) + 250 * z + 190 * ind]
    runners(c, t, pos, {'vietnam': ('20%', k4 + 0.9), 'indonesia': ('18%', k4 + 3.7), 'bangladesh': ('18%', k4 + 3.6), 'india': ('17%', k5 + 0.5)})
    pin(c, 'EXTRA US TAX, PROPOSED', 'dark', 50, W / 2, 310, t, k4)
    if t >= k5: slam(c, ('1 POINT AHEAD',), 112, ('1', 'POINT'), W / 2, 470, t, k5 + 1.6)
    src(c, 'NewsDrum; Business Standard (15 Dec 2026). Vietnam: 35% without a deal', t, k4)


@functools.lru_cache(maxsize=64)
def two_cost(p):
    w, h = 900, 560; pn = Pen(w, h); pn.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=5, r=26); pn.text('LABOUR COST', w / 2, 48, 38, INK)
    for i, (n, v, col) in enumerate((('INDIA', 100, (222, 128, 58)), ('BANGLADESH', 78, (46, 124, 84)))):
        x = 110 + i * 390; hh = 3.5 * v * p; pn.line([(x - 30, 470), (x + 320, 470)], INK, 4); pn.text(n, x + 145, 512, 34, INK)
        if hh > 4: pn.rect([x + 45, 470 - hh, x + 245, 470], col, lw=5, r=6)
    if p >= 1: pn.line([(400, 120), (790, 120)], (190, 44, 40), 4); pn.text('20–25% less', 645, 150, 36, (190, 44, 40))
    return pn.img()


def s_catch(c, t, cu):
    k2, k3, k4, k5 = cu['e2'], cu['e3'], cu['e4'], cu['e5']
    if t >= k5:
        c.alpha_composite(view(TRACK, x=200)); u = t - k5; pk = 1.0
        for i, (n, col, v) in enumerate(RUN[2:]):
            y = 700 + 170 * (i + 2) + 150; im = shirt_runner(col, 178, n, int((t * 9 + i * 2) % 8)); x = (560, 640)[i] + 12 * math.sin(t * 3 + i); paste(c, im, x, y - im.height / 2); paste(c, pill(f'{v}%', 'gold' if n == 'india' else 'dark', 46), x - 190, y - 100)
        x = -120 + 1040 * eo((u - 0.35) / 1.3); im = shirt_runner(PKC, 190, 'pakistan', int(t * 14) % 8); paste(c, im, x, 1020 - im.height / 2); pin(c, '10%', 'red', 64, x - 190, 800, t, k5 + 1.9) if u > 1.9 else None
        pin(c, 'AND PAKISTAN?', 'light', 66, W / 2, 360, t, k5); pin(c, 'NOT ON THE NEW LIST, SO FAR', 'dark', 48, W / 2, 500, t, k5 + 1.0); src(c, 'Business Standard (15 Dec 2026); Baker McKenzie (24 Jul 2026)', t, k5); return
    c.alpha_composite(view(PLAIN, x=180 + 5 * t))
    cols = ((214, 80, 120), (58, 98, 158), (46, 124, 84))
    for i, x in enumerate((150, 930)): on_ground(c, person(('woman', 'man')[i], cols[i], i + 1, 410), x, dy=60 + walk_y(t + i * .4, 1.4, 5))
    paste(c, tshirt(INDC if t < k2 else BDC if t < k4 else INDC, 260, 'india' if t < k2 else 'bangladesh' if t < k4 else 'india'), W / 2, 1230 + 8 * math.sin(t * 3), rot=swing(t, 4, 3))
    if t < k2: slam(c, ('THE CATCH',), 190, ('CATCH',), W / 2, 640, t, 0.15); pin(c, 'TAX + LABOUR + CLOTH', 'light', 54, W / 2, 860, t, 1.4); return
    if t < k3: pop_in(c, two_cost(round(eo((t - k2 - 0.6) / 1.2), 2)), W / 2, 700, t, k2); src(c, 'Business Standard; KNN India (15 Dec 2026)', t, k2); return
    if t < k4:
        for i, (n, s, col) in enumerate((('bangladesh', '0%', (46, 124, 84)), ('india', '5–20%', (196, 44, 48)))):
            x = 290 + 500 * i; t0 = k3 + (0.2, 2.9)[i]; pop_in(c, flag(n, 200), x, 520, t, t0); pop_in(c, price_tag(s, 420, col, (255, 250, 240), sub='duty on fibre and cloth'), x, 760, t, t0 + (1.6 if i == 0 else 0.7), rot=swing(t + i))
        src(c, 'Business Standard (15 Dec 2026)', t, k3); return
    pop_in(c, flag('india', 200), W / 2, 440, t, k4); slam(c, ('STILL 5–10%', 'BEHIND'), 170, ('5–10%',), W / 2, 740, t, k4 + 3.1)
    if t < k4 + 3.1: pop_in(c, speech('Sanjay Jain, head of the / ICC textile panel', 760, 46), W / 2, 700, t, k4 + 0.4)
    src(c, 'Sanjay Jain, ICC textile panel, via Business Standard (15 Dec 2026)', t, k4)


def s_give(c, t, cu):
    k2, k3, k4, k5 = cu['f2'], cu['f3'], cu['f4'], cu['f5']; c.alpha_composite(view(PORT, x=190 + 3 * t))
    if t < k2: pin(c, 'BEYOND THE T-SHIRT', 'gold', 66, W / 2, 620, t, 0.0); [paste(c, container('?', 420, col), 290 + 500 * i, 1290) for i, col in enumerate(((222, 128, 58), (58, 98, 158)))]; return
    if t < k3:
        u = t - k2; x = -250 + 790 * eo(u / 1.4); pin(c, 'INDIA SELLS', 'light', 56, W / 2, 400, t, k2)
        for i, (s, col) in enumerate((('TOYS', (46, 124, 84)), ('DIAMONDS', (128, 72, 124)), ('$16 BILLION', (222, 128, 58)))): paste(c, container(s, 540, col), x - 260 * (1 - eo((u - 0.15 * i) / 1.4)), 1250 - 226 * i)
        paste(c, flag('india', 190), x, 640, rot=swing(t)); fstamp(c, 'NO EXTRA TAX', W / 2, 1040, t, k2 + 3.2, 130, (46, 124, 84)); src(c, '1,850+ product types, trade ministry via Reuters (15 Dec 2026)', t, k2); return
    if t < k4:
        u = t - k3; pin(c, 'INDIA CUTS DUTIES ON', 'light', 56, W / 2, 400, t, k3)
        pop_in(c, container('US MACHINES', 470, (58, 98, 158)), 290, 640, t, k3 + 0.9); pop_in(c, container('MANY US FOODS', 470, (222, 128, 58)), 790, 640, t, k3 + 2.1)
        pin(c, 'KEPT OUT', 'red', 56, W / 2, 870, t, k3 + 3.1)
        for i, s in enumerate(('DAIRY', 'MEAT')):
            x = 290 + 500 * i; t0 = k3 + (3.2, 4.3)[i]; pop_in(c, container(s, 430, (150, 154, 164)), x, 1090, t, t0); pop_in(c, padlock(130), x, 1240, t, t0 + 0.15)
        src(c, 'USTR Greer; Commerce Minister Goyal, via PTI and Reuters (15 Dec 2026)', t, k3); return
    if t < k5:
        pin(c, 'TRUMP, IN MIAMI', 'light', 54, W / 2, 360, t, k4); on_ground(c, person('office', (40, 54, 96), 0, 560), 200, dy=40 + walk_y(t, 1.2, 4)); paste(c, flag('usa', 190), 900, 1240, rot=swing(t))
        pop_in(c, speech('“actually $500 billion, / at least 500 billion”', 760, 56), 590, 580, t, k4 + 0.5); slam(c, ('$500 BILLION',), 120, ('$500', 'BILLION'), 680, 860, t, k4 + 2.0); src(c, 'PTI via ThePrint (15 Dec 2026)', t, k4); return
    on_ground(c, person('office', (60, 80, 130), 1, 560), 200, dy=40 + walk_y(t, 1.2, 4)); paste(c, flag('india', 190), 900, 1240, rot=swing(t)); pin(c, 'INDIAN OFFICIALS', 'light', 54, W / 2, 360, t, k5)
    pop_in(c, speech('“an intention, not a / binding commitment”', 760, 56), 590, 580, t, k5 + 0.5); paste(c, banner(('$500 BILLION',), 120, gold_words=('$500', 'BILLION')), 680, 860); fstamp(c, 'AN INTENTION', 660, 1050, t, k5 + 1.6, 120); src(c, 'PTI via ThePrint (15 Dec 2026)', t, k5)


def s_status(c, t, cu):
    c.alpha_composite(view(BEACH, x=260 + 8 * t)); cl = clipboard('THE DEAL, AS OF 17 DEC', ('Announced: 14 December', 'Final text: not signed yet', '17% rate: not final, US hearing 25 Jan', 'In force: no date yet'), prog(t, 0.1, 1.8), 780, (40, 60, 120), 1.25)
    paste(c, cl, W / 2, 800, scale=0.8 + 0.2 * back(prog(t, 0, 0.35))); on_ground(c, person('office', (60, 80, 130), 1, 380), 160, dy=50); on_ground(c, person('office', (70, 74, 90), 0, 380), 920, dy=50)
    fstamp(c, 'NOT SIGNED', W / 2, 1060, t, 2.5, 130); src(c, 'Commerce Ministry via Deccan Herald; Flexport; CNA (17 Dec 2026)', t, 0.4)


def s_end(c, t, cu):
    c.alpha_composite(view(SHOP2, x=205, zoom=1.0 + 0.02 * t)); k = cu['h2']
    if t < k:
        for i, (n, col, v) in enumerate((('india', INDC, '17%'), ('bangladesh', BDC, '18%'))):
            x = 290 + 500 * i; pop_in(c, tshirt(col, 430, n), x, 1060, t, 0.05 + 0.15 * i, rot=swing(t + i, 3, 3)); pop_in(c, price_tag(v, 300, GOLD if i == 0 else (252, 248, 238), INK), x + 60, 1290, t, 0.5 + 0.2 * i, rot=swing(t + i, 5, 4))
        pin(c, '1 POINT LESS TAX', 'dark', 64, W / 2, 440, t, 0.1); pin(c, "WHAT'S IT WORTH?", 'gold', 70, W / 2, 620, t, 2.1); return
    paste(c, tshirt(INDC, 560), W / 2, 1060, rot=swing(t, 2, 3)); h = t - k
    if h < 1.2: pop_in(c, price_tag('$10', 340, GOLD, (30, 24, 14)), 800, 960, t, k + 0.1, rot=6 + swing(t, 5, 4)); pin(c, 'ON A $10 T-SHIRT?', 'dark', 74, W / 2, 560, t, k)
    else:
        u = k + 1.2; slam(c, ('TEN CENTS.',), 270, ('TEN', 'CENTS'), W / 2, 530, t, u); q = eo((t - u) / 0.35); s_ = abs(math.cos((t - u) * 5)) * (1 - prog(t, u + 0.5, 0.3)) + prog(t, u + 0.5, 0.3); coin = cent_coin(270); paste(c, coin.resize((max(8, int(270 * max(0.06, s_))), 270)), 850, 830 + 8 * math.sin(t * 4), alpha=q)
        if t < u + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, u, 0.3))))))
    question_box(c, 'Enough to beat Bangladesh?', t, k + 1.45)


FN = {'hook': s_hook, 'deal': s_deal, 'bill': s_bill, 'race': s_race, 'catch': s_catch, 'give': s_give, 'status': s_status, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu); c = scene_frame(c, gt, T.total); k = T.line_at(gt)
    if k and k not in ('h2',): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; s = lambda k, o=0.0: S_[k] + o
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (s('a1', 2.5), 'stamp'), (s('a2', .05), 'tick'), (s('a2', .85), 'hit'), (s('b1', .9), 'tick'), (s('b1', 1.5), 'tick'), (s('b2', .5), 'hit'), (s('b3', 1.6), 'rise'), (s('b4', .75), 'rise'), (s('b4', 1.0), 'boom'), (s('b5'), 'tick')]
    ev += [(s('c1', 1.2), 'tick'), (s('c1', 3.5), 'hit'), (s('c2'), 'whoosh'), (s('c2', 2.7), 'hit'), (s('c3', .7), 'tick'), (s('c3', 1.9), 'hit'), (s('c4', 1.0), 'tick'), (s('c4', 3.2), 'stamp'), (s('c5', .1), 'tick'), (s('c6', 1.45), 'hit'), (s('c7', .9), 'stamp'), (s('c7', 2.0), 'tick')]
    ev += [(s('d1'), 'hit'), (s('d2'), 'whoosh')] + [(s('d2', .9 + .35 * i), 'tick') for i in range(4)] + [(s('d3'), 'whoosh'), (s('d3', .2), 'tick'), (s('d4', .9), 'tick'), (s('d4', 3.6), 'tick'), (s('d5', .5), 'hit'), (s('d5', 1.6), 'stamp')]
    ev += [(s('e1', .15), 'hit'), (s('e1', 1.4), 'tick'), (s('e2', .6), 'rise'), (s('e3', 1.8), 'hit'), (s('e3', 3.6), 'stamp'), (s('e4', .4), 'tick'), (s('e4', 3.1), 'hit'), (s('e5', .35), 'whoosh'), (s('e5', 1.9), 'stamp')]
    ev += [(s('f1'), 'tick'), (s('f2', .1), 'whoosh'), (s('f2', 3.2), 'stamp'), (s('f3', .9), 'tick'), (s('f3', 2.1), 'tick'), (s('f3', 3.2), 'hit'), (s('f3', 4.3), 'hit'), (s('f4', .5), 'tick'), (s('f4', 2.0), 'hit'), (s('f5', .5), 'tick'), (s('f5', 1.6), 'stamp')]
    ev += [(s('g1', .1 + .45 * i), 'tick') for i in range(4)] + [(s('g1', 2.5), 'stamp'), (s('h1', .1), 'tick'), (s('h1', 2.1), 'tick'), (s('h2', .1), 'tick'), (s('h2', DURS['h2'] - 0.45), 'boom'), (s('h2', 1.2), 'hit')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=53, drop=S_['h1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(g) for g in sys.argv[3:]]; n = len(ts); cols = 6; cw, ch = 360, 640
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/{sys.argv[2]}.jpg', quality=88)
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
