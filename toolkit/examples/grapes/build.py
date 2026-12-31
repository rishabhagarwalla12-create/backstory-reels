"""Twelve grapes reel (31 Dec 2026, 1:30 PM): India's New Year's Eve grape rush (Blinkit 7x on 31 Dec 2024; Instamart
235,000 searches in half a day and 78x by evening on 31 Dec 2025), the Spanish ritual (one grape per midnight chime at
Puerta del Sol, on TV since 1962), the famous 1909 Alicante-harvest story, the 1896 Madrid paper that predates it, one
researcher's 1882 account (a five-peseta charge on 5 January revellers; crowds mocking the rich who copied the French),
and the spread to the Philippines, Latin America and India's delivery apps.
python3 build.py info | still <t>... | sheet <t>... | audio | scene [names]"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _rng, _grape

D = '/home/claude/grapes'
LINES = json.load(open('/home/claude/tts/grapes.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('india', ['n1', 'n2', 'n3', 'n4', 'n5', 'n6']),
          ('ritual', ['r1', 'r2', 'r3', 'r4', 'r5', 'r6']), ('harvest', ['f1', 'f2', 'f3', 'f4']),
          ('paper', ['t1', 't2', 't3', 't4']), ('mayor', ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']),
          ('spread', ['p1', 'p2', 'p3']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'n1': "New Year's Eve, 2024.", 'r5': 'Since 1962, Spanish TV has shown its clock strike midnight.',
            'f1': 'So who started it? The famous answer is 1909.', 't2': "New Year's Day, 1896.",
            'h1': 'One researcher goes back further. To 1882.', 'p1': "Then the growers' harvest of 1909 spread it across Spain.",
            'n5': 'Over 2 lakh of them in the first half of the day.', 'n6': 'By evening, searches had jumped 78 times.',
            'h3': 'That year, the story goes, the mayor charged street revellers 5 pesetas.'})

NAV = (16, 18, 34)


# ------------------------------------------------------------------ new props (added to scene.py too)
@functools.lru_cache(maxsize=4)
def spain_flag(w=150):
    """Spain's flag simplified: red, a double-height yellow band, red (no coat of arms)."""
    h = int(w * 0.66); p = Pen(w, h)
    p.rect([2, 2, w - 2, h - 2], (198, 11, 30), ol=None); p.rect([2, h * 0.25, w - 2, h * 0.75], (255, 196, 0), ol=None)
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


@functools.lru_cache(maxsize=4)
def sol_world(width=1500, night=True, seed=12):
    """A city square at night in the style of Madrid's Puerta del Sol: a long three-storey old building with a small clock
    tower on top (clock face centre at (width/2, 520), radius 70), street lamps and a paved square; people stand at GROUND."""
    c = (night_sky(width, H, seed, 160) if night else sky(width, H, (176, 196, 214), (236, 230, 214))).copy()
    p = Pen(width, H); cx = width / 2
    wall = (214, 150, 112) if night else (226, 170, 128)
    p.rect([cx - 640, 760, cx + 640, GROUND], wall, lw=4)
    p.rect([cx - 660, 740, cx + 660, 770], (236, 226, 206), lw=4)
    for row, y in enumerate((800, 960, 1120)):
        for k in range(-6, 7):
            if k == 0 and row == 2: continue
            x = cx + k * 96
            lit = (night and (k + row) % 3 != 0)
            p.rect([x - 28, y, x + 28, y + 110], (255, 214, 120) if lit else (90, 84, 96), lw=3)
            p.rect([x - 36, y + 108, x + 36, y + 120], (236, 226, 206), lw=2)
    p.rect([cx - 70, 1190, cx + 70, GROUND], (96, 64, 46), lw=4, r=0)
    p.poly([(cx - 70, 1190), (cx, 1130), (cx + 70, 1190)], (236, 226, 206), lw=3)
    # clock tower
    p.rect([cx - 110, 560, cx + 110, 760], (236, 226, 206), lw=4)
    p.rect([cx - 90, 420, cx + 90, 600], (236, 226, 206), lw=4)
    p.poly([(cx - 100, 420), (cx, 330), (cx + 100, 420)], (120, 120, 132), lw=4)
    p.line([(cx, 330), (cx, 268)], INK, 5); p.ell([cx - 22, 250, cx + 22, 292], (200, 200, 210), lw=3)
    for x in (cx - 560, cx - 280, cx + 280, cx + 560):
        p.line([(x, GROUND), (x, GROUND - 240)], (40, 40, 48), 8)
        p.ell([x - 22, GROUND - 270, x + 22, GROUND - 226], (255, 226, 150) if night else (236, 236, 236), lw=3)
    c.alpha_composite(p.img())
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (150, 140, 132) if night else (196, 186, 170), (60, 54, 50), 3)
    for k in range(-200, width + 200, 140): q.line([(k, GROUND), (k - 220, H)], (128, 120, 112) if night else (176, 166, 150), 3)
    for y in (GROUND + 120, GROUND + 300, GROUND + 480): q.line([(0, y), (width, y)], (128, 120, 112) if night else (176, 166, 150), 3)
    c.alpha_composite(q.img())
    return c


def w2s(wx, wy, x, zoom, width=1500):
    """Screen position of world point (wx, wy) under view(world, x=x, zoom=zoom)."""
    x = int(clamp(x, 0, width - W))
    if zoom <= 1.001: return wx - x, wy
    cw, ch = W / zoom, H / zoom; cx, cy = x + W / 2, H * 0.45
    return (wx - (cx - cw / 2)) * zoom, (wy - (cy - ch * 0.45)) * zoom


def sol(c, t, hour=11.97, x=210, zoom=1.0, night=True):
    c.alpha_composite(view(sol_world(1500, night), x=x, zoom=zoom))
    sx, sy = w2s(750, 510, x, zoom)
    paste(c, wall_clock(70, hour), sx, sy, scale=zoom)


@functools.lru_cache(maxsize=2)
def vineyard_world(width=1500, seed=4):
    """Rows of grape vines on wires across low hills, grape bunches hanging, a dirt track at GROUND."""
    c = sky(width, H, (170, 196, 220), (246, 234, 206)).copy(); r = _rng(seed)
    for i in range(3): c.alpha_composite(cloud(int(r.integers(220, 300)), i + seed), (int(i * width / 3 + r.integers(0, 120)), int(r.integers(300, 440))))
    c.alpha_composite(hills(width, 520, seed + 2), (0, 640))
    p = Pen(width, H)
    p.rect([-10, 1000, width + 10, GROUND], (196, 170, 110), ol=None)
    for row, (y, sc) in enumerate(((1040, 0.55), (1130, 0.75), (1240, 1.0))):
        p.line([(0, y - 60 * sc), (width, y - 60 * sc)], (110, 96, 80), 2)
        for k in range(0, width + 100, int(130 * sc)):
            p.line([(k, y), (k, y - 90 * sc)], (110, 80, 50), 5 * sc)
            p.ell([k - 60 * sc, y - 130 * sc, k + 60 * sc, y - 50 * sc], (92, 150, 70), lw=2)
            for j in range(3):
                gx = k - 30 * sc + j * 30 * sc; gy = y - 52 * sc
                for m in range(3): _grape(p, gx + (m - 1) * 7 * sc, gy + m * 9 * sc, 7 * sc, 'purple' if (k // 130 + j) % 2 else 'green')
    p.rect([-10, GROUND - 20, width + 10, H + 10], (176, 146, 98), (110, 90, 60), 3)
    c.alpha_composite(p.img())
    return c


@functools.lru_cache(maxsize=4)
def grape_crate(w=200, col='green'):
    """A wooden crate heaped with grapes."""
    h = int(w * 0.75); p = Pen(w, h)
    for k in range(9): _grape(p, w * (0.14 + 0.09 * k), h * 0.26 + (k % 2) * 8, w * 0.07, col)
    for k in range(7): _grape(p, w * (0.2 + 0.1 * k), h * 0.14, w * 0.07, col)
    p.rect([4, h * 0.32, w - 4, h - 4], (196, 140, 80), lw=4)
    for y in (0.53, 0.75): p.line([(4, h * y), (w - 4, h * y)], (150, 100, 56), 3)
    return p.img()


@functools.lru_cache(maxsize=2)
def old_street(labels=('IMPRENTA', 'SASTRE', 'PANADERIA', 'POSADA', 'CAFE'), width=1500, seed=3):
    """A street of old shopfronts with hills behind and a paved street: no poles, wires, cars or road markings."""
    c = sky(width, H, (186, 200, 210), (238, 230, 212)).copy(); r = _rng(seed)
    for i in range(4):
        cw = int(r.integers(200, 300)); c.alpha_composite(cloud(cw, i + seed), (int(i * width / 4 + r.integers(0, 120)), int(r.integers(280, 460))))
    c.alpha_composite(hills(width, 520, seed + 2), (0, GROUND - SHOP_H - 470))
    x = -30; i = 0
    while x < width:
        c.alpha_composite(shop(labels[i % len(labels)], 300, SHOP_H, wall=i + seed, sign=i * 2 + seed, seed=i + seed), (x, GROUND - SHOP_H))
        x += 296; i += 1
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (200, 190, 172), (90, 78, 60), 3)
    for k in range(-200, width + 200, 120): q.line([(k, GROUND), (k - 200, H)], (178, 166, 148), 3)
    for y in (GROUND + 100, GROUND + 240, GROUND + 420): q.line([(0, y), (width, y)], (178, 166, 148), 3)
    c.alpha_composite(q.img())
    return c


@functools.lru_cache(maxsize=4)
def glass(w=60, fill='champagne'):
    """A champagne flute."""
    h = int(w * 2.6); p = Pen(w, h)
    p.poly([(w * 0.18, 4), (w * 0.82, 4), (w * 0.66, h * 0.55), (w * 0.34, h * 0.55)], (246, 226, 150), (90, 80, 60), 3)
    p.line([(w * 0.5, h * 0.55), (w * 0.5, h * 0.9)], (120, 120, 130), 4); p.line([(w * 0.2, h * 0.92), (w * 0.8, h * 0.92)], (120, 120, 130), 5)
    return p.img()


def quote_card(lines, w=900, size=50, foot=None):
    ims = [ptext(l, size, INK) for l in lines]; fh = 50 if foot else 0; h = sum(i.height for i in ims) + 90 + fh
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    if foot:
        f = ptext(foot, 30, (120, 104, 90)); im.alpha_composite(f, (w // 2 - f.width // 2, y + 10))
    return im


@functools.lru_cache(maxsize=16)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 34, WHITE); return p.img()


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def dim(c, a=150, col=NAV): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))


def clock_at(c, x, y, r, hour, t, pulse=0.0):
    paste(c, wall_clock(r, hour), x, y, scale=1 + pulse * 0.04 * math.sin(t * 6))


def crowd(c, t, n=7, x0=60, step=150, h=250, seed=3, bob=True, ground=GROUND, dy=0):
    r = _rng(seed)
    kinds = ['man', 'woman', 'office', 'man', 'woman', 'elder', 'man']
    for k in range(n):
        sh = tuple(int(v) for v in r.integers(60, 220, 3))
        yy = -abs(math.sin(t * 5 + k)) * 8 if bob else 0
        on_ground(c, person(kinds[k % len(kinds)], shirt=sh, h=h, skin=k % 3), x0 + k * step, dy=dy + yy, ground=ground)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    z = 1.0 + 0.05 * t / 7
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    c.alpha_composite(view(terrace_world(1500, 5), x=220, zoom=z))
    twinkle(c, t, seed=4, y1=900)
    clock_at(c, 790 + sh, 880, 120, 11.0 + 59.0 / 60 + min(t, 6) / 3600, t, 1.0)
    paste(c, grapes(330, 'green'), 330 + sh, 950, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.025 * math.sin(t * 4)), rot=-6)
    paste(c, banner(('12 GRAPES', 'AT MIDNIGHT'), 150, gold_words=('GRAPES', 'MIDNIGHT')), W / 2 + sh, 480)
    if t >= cu['a1'] + 1.7:
        fstamp(c, '100+ YEARS OLD', 540, 1200, t, cu['a1'] + 1.75, 92, RED, rot=-5)
    if t >= cu['a2']:
        q2 = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(10, 12, 24, int(110 * eo(q2)))))
        pin(c, 'WHO DECIDED GRAPES = LUCK?', 'gold', 54, W / 2, 1310, t, cu['a2'] + 0.15)


def s_india(c, t, cu):
    c.alpha_composite(view(kitchen_world(1500, night=True), x=260 - 140 * eio(t / 22), zoom=1.03))
    dim(c, 70)
    if t < cu['n4']:
        pop_in(c, calendar_page('DEC', '31', 300), 260, 640, t, cu['n1'] + 0.05, rot=-4)
        pin(c, "NEW YEAR'S EVE 2024", 'dark', 44, 700, 560, t, cu['n1'] + 0.3)
        if cu['n2'] <= t < cu['n3']:
            pop_in(c, num_card('7X', 'grapes delivered vs a normal day (Blinkit)', 860), W / 2, 940, t, cu['n2'] + 2.2, extra=hit_scale(t, cu['n2'] + 2.5))
            for k in range(5):
                xx = -150 + ((t - cu['n2']) * 380 + k * 260) % 1400
                paste(c, grapes(110, 'green' if k % 2 else 'purple', leaf=False), xx, 1230 - abs(math.sin(t * 4 + k)) * 20)
        if t >= cu['n3']:
            pop_in(c, quote_card(('"We\'ve already delivered 7x more grapes',  'than we do on a regular day"'), 900, 38,
                                 foot='Albinder Dhindsa, Blinkit CEO, on X, 31 Dec 2024'), W / 2, 920, t, cu['n3'] + 0.1)
            pin(c, 'HE THANKED PEOPLE FOR EXPLAINING WHY', 'gold', 42, W / 2, 1130, t, cu['n3'] + 1.2)
    else:
        hr = 5.0 if t < cu['n5'] else (5.0 + min(7, (t - cu['n5']) * 4))
        if t >= cu['n6']: hr = 12 + min(7, (t - cu['n6']) * 4)
        clock_at(c, 260, 640, 120, hr, t)
        pin(c, "NEW YEAR'S EVE 2025", 'dark', 44, 700, 560, t, cu['n4'] + 0.05)
        pop_in(c, search_phone(380, 'grapes', (), 0, typed=prog(t, cu['n4'] + 0.6, 1.0), title='SEARCHING...'), 760, 980, t, cu['n4'] + 0.3)
        qg = prog(t, cu['n4'] + 1.2, 0.4)
        if qg > 0: paste(c, grapes(200, 'green'), 760, 1000, scale=0.6 + 0.4 * back(qg), alpha=eo(qg * 1.4), rot=math.sin(t * 3) * 5)
        if t < cu['n5']:
            pin(c, 'FROM 5 AM', 'gold', 60, 260, 880, t, cu['n4'] + 2.0)
        if cu['n5'] <= t < cu['n6']:
            pop_in(c, num_card('2,35,000', 'grape searches, first half of the day (Instamart)', 900), W / 2, 1160, t, cu['n5'] + 0.4, extra=hit_scale(t, cu['n5'] + 0.7))
        if t >= cu['n6']:
            pop_in(c, num_card('78X', 'grape searches by evening (Instamart)', 860), W / 2, 1160, t, cu['n6'] + 1.0, extra=hit_scale(t, cu['n6'] + 1.3))
    src = ('Source: Albinder Dhindsa on X, 31 Dec 2024, via LatestLY' if t < cu['n4'] else
           "Source: Instamart and Swiggy's Phani Kishan Addepalli, 31 Dec 2025, via afaqs! (2 Jan 2026)")
    src_pill(c, src, alpha=eo(prog(t, cu['n2'], 0.3)), y=1395)


def s_ritual(c, t, cu):
    if t < cu['r4']:
        c.alpha_composite(view(terrace_world(1500, 5), x=200, zoom=1.05))
        twinkle(c, t, seed=6, y1=900); dim(c, 80)
        k = 0
        if t >= cu['r1'] + 1.0: k = min(12, int((t - cu['r1'] - 1.0) / 0.42) + 1)
        clock_at(c, W / 2, 560, 150, 12.0 if k else 11.995, t, 1.0 if k else 0)
        if k:
            for j in range(3):
                q = ((t - cu['r1'] - 1.0) / 0.42) % 1
                rr = 160 + q * 120 + j * 0; a = int(180 * (1 - q))
                overlay(c, lambda d, lay, rr=rr, a=a: d.ellipse([W / 2 - rr, 560 - rr, W / 2 + rr, 560 + rr], outline=(255, 230, 150, a), width=5))
        paste(c, grape_dozen(k, 960, 'green'), W / 2, 960)
        if k: pin(c, f'STRIKE {k}' if k < 12 else '12 STRIKES, 12 GRAPES', 'gold', 50, W / 2, 1180, t, cu['r1'] + 1.0, dur=0.2)
        if cu['r2'] <= t < cu['r3']: pin(c, 'ONE FOR EACH MONTH', 'light', 46, W / 2, 1270, t, cu['r2'] + 2.2)
        if t >= cu['r3']: pin(c, 'ALL 12 IN TIME = A LUCKY YEAR (THE BELIEF)', 'dark', 40, W / 2, 1270, t, cu['r3'] + 0.3)
    else:
        sol(c, t, hour=11.99 if t < cu['r6'] else 12.0, x=210 + 60 * eio((t - cu['r4']) / 12), zoom=1.0)
        if t < cu['r5']:
            pop_in(c, spain_flag(170), 210, 400, t, cu['r4'] + 0.1)
            pin(c, 'PUERTA DEL SOL, MADRID', 'gold', 50, W / 2, 680, t, cu['r4'] + 1.4)
            crowd(c, t, 7, 80, 150, 230, seed=5)
        elif t < cu['r6']:
            dim(c, 100)
            pop_in(c, monitor(620, (16, 20, 40), ('', '')), W / 2, 960, t, cu['r5'] + 0.2)
            q = prog(t, cu['r5'] + 0.2, 0.4)
            if q > 0:
                paste(c, wall_clock(110, 11.99 + min(0.01, (t - cu['r5']) / 400)), W / 2, 905, alpha=eo(q * 1.4))
                pin(c, 'LIVE', 'red', 34, W / 2 + 230, 790, t, cu['r5'] + 0.5)
            pin(c, 'ON SPANISH TV SINCE 1962', 'gold', 50, W / 2, 1260, t, cu['r5'] + 1.0)
        else:
            crowd(c, t, 7, 80, 150, 260, seed=5)
            for k in range(7):
                if int(t * 2.4 + k) % 2 == 0:
                    paste(c, grapes(46, 'green', leaf=False), 80 + k * 150 + 20, GROUND - 230)
            pin(c, 'MILLIONS EAT ALONG', 'gold', 54, W / 2, 700, t, cu['r6'] + 0.2)
    src = ('Source: Wikipedia, Twelve Grapes (one grape per strike; each stands for a month)' if t < cu['r4'] else
           'Sources: Wikipedia, Twelve Grapes (TVE broadcast since 1962); The Olive Press, 31 Dec 2022')
    src_pill(c, src, alpha=eo(prog(t, cu['r1'] + 0.5, 0.3)), y=1395)


def s_harvest(c, t, cu):
    c.alpha_composite(view(vineyard_world(), x=120 + 220 * eio(t / 14), zoom=1.03))
    if t < cu['f2']:
        dim(c, 120, (40, 30, 20))
        fstamp(c, 'THE FAMOUS ANSWER', W / 2, 720, t, cu['f1'] + 1.2, 90, RED, rot=-4)
    if t >= cu['f2']:
        pin(c, 'ALICANTE, SPAIN', 'dark', 50, 640, 340, t, cu['f2'] + 0.05)
        n = min(14, int(max(0, t - cu['f2'] - 0.6) / 0.28) + (1 if t > cu['f2'] + 0.6 else 0))
        for i in range(n):
            col, row = i % 5, i // 5
            paste(c, grape_crate(170, 'green' if (i % 3) else 'purple'), 220 + col * 160 + (row % 2) * 70, 1280 - row * 110)
        if t >= cu['f3']: pin(c, 'TOO MANY GRAPES TO SELL', 'red', 50, W / 2, 760, t, cu['f3'] + 0.1)
        if t >= cu['f4']:
            dim(c, 90)
            pop_in(c, quote_card(('12 GRAPES AT MIDNIGHT', '= GOOD LUCK'), 760, 62), W / 2, 700, t, cu['f4'] + 0.6, rot=-3)
            pin(c, 'THE GROWERS SPREAD THE CUSTOM', 'gold', 44, W / 2, 920, t, cu['f4'] + 1.4)
    c.paste(sepia(c, 0.55))
    src_pill(c, "Source: Wikipedia, Twelve Grapes ('greatly popularized in 1909' by Alicante growers with a surplus)",
             alpha=eo(prog(t, cu['f2'], 0.3)), y=1395)


def s_paper(c, t, cu):
    c.alpha_composite(view(old_street(), x=140 + 180 * eio(t / 14), zoom=1.03))
    dim(c, 60, (40, 30, 20)); c.paste(sepia(c, 0.75))
    if t < cu['t2']:
        fstamp(c, 'THE PROBLEM', W / 2, 760, t, cu['t1'] + 0.3, 110, RED, rot=-5)
    elif t < cu['t4']:
        paste(c, newspaper(620, 'LA CORRESPONDENCIA', ('EDICION DE', 'LA MANANA'), '1 ENERO 1896'), W / 2, 700, rot=-3,
              scale=0.6 + 0.4 * back(prog(t, cu['t2'] + 0.1, 0.4)), alpha=eo(prog(t, cu['t2'] + 0.1, 0.4) * 1.4))
        if t >= cu['t3']:
            dim(c, 90)
            pop_in(c, quote_card(('"At twelve o\'clock sharp, the ministers', 'greeted the new year', 'eating fine grapes"'), 900, 44,
                                 foot='La Correspondencia de Espana, 1 Jan 1896, p. 3'), W / 2, 1050, t, cu['t3'] + 0.3)
    else:
        for j, (yr, sub, col) in enumerate((('1896', 'IN THE PAPER', 'gold'), ('1909', 'THE HARVEST', 'light'))):
            pop_in(c, pill(yr, col, 120), 300 + j * 480, 760, t, cu['t4'] + 0.1 + j * 0.3)
            pin(c, sub, 'dark', 40, 300 + j * 480, 880, t, cu['t4'] + 0.3 + j * 0.3)
        fstamp(c, '13 YEARS EARLIER', W / 2, 1080, t, cu['t4'] + 1.0, 90, RED, rot=-5)
    src_pill(c, "Source: La Correspondencia de Espana, 1 Jan 1896, p. 3, cited by Wikipedia, Twelve Grapes",
             alpha=eo(prog(t, cu['t2'], 0.3)), y=1395)


def s_mayor(c, t, cu):
    if t < cu['h4']:
        c.alpha_composite(view(old_street(), x=300 - 160 * eio(t / 14), zoom=1.04))
        dim(c, 60, (40, 30, 20))
        if t < cu['h2']:
            pin(c, 'ONE ACCOUNT', 'gold', 54, W / 2, 720, t, cu['h1'] + 0.1)
        elif t < cu['h3']:
            crowd(c, t, 7, 80, 150, 240, seed=8)
            pop_in(c, calendar_page('JANUARY', '5', 300), W / 2, 680, t, cu['h2'] + 0.8)
            pin(c, "THE NIGHT BEFORE THREE KINGS' DAY", 'dark', 40, W / 2, 940, t, cu['h2'] + 1.6)
        else:
            on_ground(c, person('elder', shirt=(40, 40, 52), h=340, skin=0), 300, dy=0)
            pin(c, "MADRID'S MAYOR", 'dark', 46, 300, 960, t, cu['h3'] + 0.1)
            pop_in(c, num_card('5 PESETAS', 'to party in the street, the story goes', 720, RED), 620, 700, t, cu['h3'] + 2.6, extra=hit_scale(t, cu['h3'] + 2.9))
        c.paste(sepia(c, 0.75))
    else:
        night = True
        sol(c, t, hour=11.99, x=150 + 120 * eio((t - cu['h4']) / 10))
        dim(c, 40, (40, 30, 20))
        if t < cu['h5']:
            for k in range(8):
                xx = -200 + ((t - cu['h4']) * 340 + k * 160) % 1400
                on_ground(c, person(['man', 'woman', 'elder'][k % 3], shirt=(120 + k * 12, 90, 70), h=240, skin=k % 3), xx, dy=-abs(math.sin(t * 6 + k)) * 8)
            pop_in(c, calendar_page('DECEMBER', '31', 260), 230, 640, t, cu['h4'] + 0.6, rot=-4)
            pin(c, 'THE PARTY MOVES', 'gold', 50, 700, 560, t, cu['h4'] + 1.0)
        elif t < cu['h6']:
            on_ground(c, person('office', shirt=(30, 30, 40), h=320, skin=0), 360, dy=0)
            on_ground(c, person('woman', shirt=(120, 40, 80), h=310, skin=0), 560, dy=0)
            paste(c, glass(44), 420, GROUND - 210); paste(c, glass(44), 610, GROUND - 200)
            paste(c, grapes(80, 'purple', leaf=False), 330, GROUND - 200)
            pin(c, 'THE RICH: GRAPES + CHAMPAGNE', 'gold', 46, W / 2, 720, t, cu['h5'] + 0.3)
            pop_in(c, flag('france', 150) if False else pill('A FRENCH HABIT', 'light', 44), W / 2, 830, t, cu['h5'] + 1.6)
        else:
            crowd(c, t, 7, 80, 150, 250, seed=9)
            for k in range(7):
                if int(t * 2.4 + k) % 2 == 0: paste(c, grapes(46, 'green', leaf=False), 80 + k * 150 + 20, GROUND - 220)
            fstamp(c, 'TO MOCK THEM', W / 2, 760, t, cu['h6'] + 1.2, 100, RED, rot=-5)
        c.paste(sepia(c, 0.7))
    src_pill(c, 'Source: The Olive Press, 31 Dec 2022 and 2025, citing researcher Gabriel Medina Vilchez (one account)',
             alpha=eo(prog(t, cu['h1'] + 0.4, 0.3)), y=1395)


def s_spread(c, t, cu):
    if t < cu['p3']:
        c.alpha_composite(view(vineyard_world(), x=300, zoom=1.03))
        dim(c, 60)
        xx = -300 + (t - cu['p1']) * 330
        tr = truck((120, 80, 60), 460, '')
        on_ground(c, tr, xx, dy=-20)
        for k in range(3): paste(c, grape_crate(110), xx - 120 + k * 100, GROUND - 210)
        pop_in(c, spain_flag(170), W / 2, 520, t, cu['p1'] + 0.1)
        pin(c, '1909: ACROSS SPAIN', 'gold', 54, W / 2, 680, t, cu['p1'] + 0.6)
        if t >= cu['p2']:
            pin(c, 'THE PHILIPPINES', 'light', 50, 330, 820, t, cu['p2'] + 0.7)
            pin(c, 'LATIN AMERICA', 'light', 50, 760, 900, t, cu['p2'] + 1.2)
    else:
        c.alpha_composite(view(terrace_world(1500, 5), x=260, zoom=1.04 + 0.02 * (t - cu['p3']) / 6))
        twinkle(c, t, seed=8, y1=900); dim(c, 60)
        ph = phone(420, ())
        pop_in(c, ph, W / 2, 900, t, cu['p3'] + 0.1)
        q = prog(t, cu['p3'] + 0.7, 0.4)
        if q > 0: paste(c, grapes(200, 'green'), W / 2, 880, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.4), rot=math.sin(t * 3) * 6)
        pin(c, 'AN APP NUDGED USERS ABOUT THE RITUAL', 'gold', 42, W / 2, 470, t, cu['p3'] + 1.6)
        pin(c, "NEW YEAR'S WEEK 2025", 'dark', 40, W / 2, 560, t, cu['p3'] + 2.0)
    src = ('Source: Wikipedia, Twelve Grapes (popularized 1909; also the Philippines, Latin America)' if t < cu['p3'] else
           "Source: afaqs! (2 Jan 2026): a grape-costumed Instamart reminder 'nudged users' that week")
    src_pill(c, src, alpha=eo(prog(t, cu['p1'] + 0.4, 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(terrace_world(1500, 5), x=140, zoom=1.06 + 0.02 * t / 4))
    twinkle(c, t, seed=11, y1=900)
    dim(c, 90, (8, 10, 24))
    k0 = cu['k1']; kick = k0 + 1.75; last = k0 + DURS['k1']
    p1 = prog(t, k0, 0.3)
    paste(c, banner(("SPAIN'S GROWERS", 'SOLD IT AS LUCK.'), 84), W / 2, 370, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(("NOW INDIA'S", 'APPS DO.'), 170, gold_words=('APPS', 'DO.')), W / 2, 860, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, last + 0.1, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (960, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 959, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext("Know someone who'll eat twelve grapes tonight?", 34, (255, 255, 255)), (36, 28))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 100))
        paste(c, box, W / 2, 1240, alpha=eo(qb))


FN = {'hook': s_hook, 'india': s_india, 'ritual': s_ritual, 'harvest': s_harvest, 'paper': s_paper, 'mayor': s_mayor,
      'spread': s_spread, 'end': s_end}
YEARS = {'harvest': '1909', 'paper': '1896', 'mayor': '1882'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    yr = YEARS.get(name)
    if name == 'spread' and gt - s0 < cu['p2']: yr = '1909'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.0)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 1.75, 'stamp'), (S_['a2'] + 0.15, 'tick')]
    ev += [(S_['n1'] + 0.05, 'tick'), (S_['n2'] + 2.5, 'hit'), (S_['n3'] + 0.1, 'tick'), (S_['n4'] + 0.3, 'tick'), (S_['n4'] + 2.0, 'tick'),
           (S_['n5'] + 0.7, 'hit'), (S_['n6'] + 1.3, 'hit')]
    ev += [(S_['r1'] + 1.0 + 0.42 * i, 'tick') for i in range(12)]
    ev += [(S_['r4'] + 0.1, 'whoosh'), (S_['r4'] + 1.4, 'tick'), (S_['r5'] + 0.2, 'tick'), (S_['r5'] + 1.0, 'tick'), (S_['r6'] + 0.2, 'rise')]
    ev += [(S_['f1'] + 1.2, 'stamp'), (S_['f2'] + 0.05, 'tick'), (S_['f3'] + 0.1, 'hit'), (S_['f4'] + 0.6, 'tick'), (S_['f4'] + 1.4, 'tick')]
    ev += [(S_['t1'] + 0.3, 'stamp'), (S_['t2'] + 0.1, 'whoosh'), (S_['t3'] + 0.3, 'tick'), (S_['t4'] + 0.1, 'tick'), (S_['t4'] + 0.4, 'tick'),
           (S_['t4'] + 1.0, 'stamp')]
    ev += [(S_['h1'] + 0.1, 'tick'), (S_['h2'] + 0.8, 'tick'), (S_['h3'] + 0.1, 'tick'), (S_['h3'] + 2.9, 'hit'), (S_['h4'] + 0.6, 'whoosh'),
           (S_['h5'] + 0.3, 'tick'), (S_['h5'] + 1.6, 'tick'), (S_['h6'] + 1.2, 'stamp')]
    ev += [(S_['p1'] + 0.1, 'rise'), (S_['p2'] + 0.7, 'tick'), (S_['p2'] + 1.2, 'tick'), (S_['p3'] + 0.7, 'hit'), (S_['p3'] + 1.6, 'tick')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 1.75, 'hit'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=31, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [draw(g).convert('RGB').resize((270, 480)) for g in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 270, rows * 480), (0, 0, 0))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sh.save(f'{D}/chk/sheet.jpg', quality=85)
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
