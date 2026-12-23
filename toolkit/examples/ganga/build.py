"""The Ganga's water deal just ran out (23 Dec 2026, 1:30 PM): the 1996 India-Bangladesh Ganga water treaty expired on
12 Dec 2026 with no renewal; Farakka (1975, ~40,000 cusecs down a feeder canal to keep Kolkata port from silting up);
1977 deal, stopgaps to 1988; the 1996 treaty (10-day sharing Jan-May, 50/50 below 70,000 cusecs, 35,000 by turns in the
driest weeks); both sides' positions; Bangladesh's invitation of 22 Dec; 1988-96 with no deal. Illustrated, ~110 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools, random, bisect
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/ganga'
LINES = json.load(open('/home/claude/tts/ganga.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('map', ['b1', 'b2', 'b3']), ('port', ['b4', 'b5']), ('dry', ['c1', 'c2', 'c3']),
          ('history', ['c4', 'c5']), ('treaty', ['d1', 'd2']), ('formula', ['d3', 'd4', 'd5']), ('expiry', ['e1', 'e2']),
          ('sides', ['e3', 'e4', 'e5', 'e6']), ('now', ['f1', 'f2', 'f3', 'f4', 'f5']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b3': '1975. It sends water down a canal toward Kolkata.', 'b4': "About 40,000 cusecs, to keep Kolkata's port from silting up.",
            'b5': "That's over 10 lakh litres, every second.", 'c2': 'Bangladesh says about 7 crore of its people depend on it.',
            'c4': '1977. A five-year deal.', 'c5': 'Then two short stopgaps. The last one ended in 1988.', 'd1': 'Then, December 1996.',
            'd4': "Below 70,000 cusecs, it's split half and half.", 'd5': 'And in the driest weeks, each side gets 35,000, turn by turn.',
            'e2': 'December 12. It ran out, with no renewal.', 'e5': 'River flows from 1949 to 1988.',
            'e6': 'And it says Bihar, Jharkhand, UP and Bengal need more water now.', 'f3': 'From 1988 to 1996, there was no deal either.'})

WATER = (84, 150, 204); WATER_D = (44, 78, 120); FOAM = (236, 246, 255); SAND = (226, 204, 150)
IND = (236, 150, 56); BAN = (46, 124, 84)


# ------------------------------------------------------------------ helpers (from the zorawar template)
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def flash(c, t, t0, a=120):
    if t0 <= t < t0 + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(a * (1 - prog(t, t0, 0.3))))))
@functools.lru_cache(maxsize=64)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col)
        if tx.width > w - 40: tx = tx.resize((w - 40, int(tx.height * (w - 40) / tx.width)), Image.LANCZOS)
        im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 32, (110, 100, 90))
        if ty.width > w - 30: ty = ty.resize((w - 30, int(ty.height * (w - 30) / ty.width)), Image.LANCZOS)
        im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 72))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
@functools.lru_cache(maxsize=4)
def qmark(size=150, col=RED): return text_img('?', 'anton', size, col)
@functools.lru_cache(maxsize=16)
def bubble(s, w=420, size=40, tail='left'): return speech(s, w, size, tail)
@functools.lru_cache(maxsize=8)
def flag_c(country, w): return flag(country, w)
@functools.lru_cache(maxsize=8)
def doc(title, signed=(1.0, 1.0), w=440): return treaty_doc(w, title, 'INDIA', 'BANGLADESH', signed)


# ------------------------------------------------------------------ new props (copied into scene.py after the run)
RIV = [(-60, 430), (120, 470), (300, 560), (470, 700)]
MAIN = [(470, 700), (620, 800), (800, 880), (980, 940), (1140, 975)]
CANAL = [(470, 700), (440, 860), (410, 1030), (390, 1190)]
BX, BY = 470, 700


def _path(pts):
    P = curve(pts, 90); L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    return P, L
def path_at(path, s):
    P, L = path; d = max(0.0, min(1.0, s)) * L[-1]; i = min(max(bisect.bisect(L, d) - 1, 0), len(P) - 2)
    f = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); return P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f
FULL = _path(RIV + MAIN[1:]); CAN = _path(CANAL)


def flow(c, path, t, n=14, speed=0.06, r=7, col=FOAM, a=230, upto=1.0, seed=0):
    """Water moving along a drawn river: short dashes travelling along `path` (from _path)."""
    def fn(d, lay):
        for i in range(n):
            s = (i / n + t * speed + seed * 0.37) % 1
            if s > upto: continue
            x, y = path_at(path, s); d.ellipse([x - r * 1.7, y - r * 0.8, x + r * 1.7, y + r * 0.8], fill=col + (a,))
    overlay(c, fn)


@functools.lru_cache(maxsize=4)
def river_map(canal=True):
    """A sketch of a river crossing a border and splitting at a barrage (not a map): fields, the river, a feeder canal."""
    im = Image.new('RGBA', (W, H), (226, 232, 196, 255)); p = Pen(W, H); r = random.Random(4)
    for i in range(46):
        x, y, s = r.uniform(-60, W), r.uniform(240, 1440), r.uniform(70, 170)
        col = (212, 224, 172) if i % 3 == 0 else ((236, 230, 192) if i % 3 == 1 else (222, 230, 182))
        p.rect([x, y, x + s * 1.6, y + s], col, ol=col, lw=1, r=18)
    for i in range(26):
        x, y = r.uniform(0, W), r.uniform(260, 1420)
        if min(math.dist((x, y), q) for q in FULL[0] + CAN[0]) < 90: continue
        p.ell([x - 16, y - 16, x + 16, y + 16], (120, 160, 96), lw=3); p.line([(x, y + 16), (x, y + 30)], (110, 84, 60), 5)
    P = FULL[0]; p.line(P, WATER_D, 94); p.line(P, WATER, 78); p.line(P, (120, 178, 222), 26)
    if canal:
        Q = CAN[0]; p.line(Q, WATER_D, 46); p.line(Q, WATER, 34)
    im.alpha_composite(p.img()); return im


def barrage_mark(c, x=BX, y=BY, s=1.0, alpha=1.0):
    """The barrage as a bar across the river on river_map()."""
    u = (0.8, 0.6); v = (-0.6, 0.8); L, Tk = 74 * s, 16 * s
    pts = [(x + v[0] * L * sx + u[0] * Tk * sy, y + v[1] * L * sx + u[1] * Tk * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def fn(d, lay):
        d.polygon(pts, fill=(196, 192, 182, int(255 * alpha)), outline=INK + (int(255 * alpha),), width=5)
        for k in range(-3, 4):
            cx, cy = x + v[0] * L * k / 4, y + v[1] * L * k / 4; d.line([(cx - u[0] * Tk, cy - u[1] * Tk), (cx + u[0] * Tk, cy + u[1] * Tk)], fill=INK + (int(255 * alpha),), width=3)
    overlay(c, fn)


def border_mark(c, s_at=0.66, p=1.0):
    """A short dashed line across the river only, where it crosses the border."""
    x, y = path_at(FULL, s_at); v = (-0.45, 0.89)
    def fn(d, lay):
        for k in range(-7, 7):
            if k % 2: continue
            a, b = k * 14 * p, (k + 1) * 14 * p
            d.line([(x + v[0] * a, y + v[1] * a), (x + v[0] * b, y + v[1] * b)], fill=(196, 52, 44, 255), width=8)
    overlay(c, fn)


@functools.lru_cache(maxsize=6)
def barrage_back(mood='day'):
    top, bot = {'day': ((112, 170, 220), (234, 240, 236)), 'dusk': ((46, 44, 86), (232, 150, 104))}[mood]
    im = sky(W, H, top, bot).copy(); p = Pen(W, H); r = random.Random(9)
    tree = (110, 144, 86) if mood == 'day' else (60, 70, 62)
    p.rect([-10, 560, W + 10, 640], tree, ol=tree, lw=1)
    for i in range(30):
        x = r.uniform(-20, W + 20); s = r.uniform(30, 60); p.ell([x - s, 560 - s * 0.8, x + s, 560 + s * 0.6], tree, ol=tuple(v - 25 for v in tree), lw=3)
    up = (70, 128, 182) if mood == 'day' else (54, 70, 110)
    dn = WATER if mood == 'day' else (70, 92, 132)
    p.rect([-10, 640, W + 10, 1000], up, ol=up, lw=1)
    p.rect([-10, 1000, W + 10, H], dn, ol=dn, lw=1)
    im.alpha_composite(p.img()); return im


@functools.lru_cache(maxsize=4)
def barrage_front(mood='day', sign='FARAKKA BARRAGE'):
    p = Pen(W, H); con = (204, 198, 186) if mood == 'day' else (150, 146, 150)
    for x in range(-20, W + 60, 124):
        p.rect([x, 640, x + 38, 1010], con, lw=4)
        p.poly([(x - 6, 1010), (x + 44, 1010), (x + 30, 1040), (x + 8, 1040)], tuple(v - 20 for v in con), lw=3)
    p.rect([-10, 588, W + 10, 652], con, lw=5)
    for x in range(0, W, 46): p.line([(x, 560), (x, 588)], INK, 5)
    p.line([(-10, 560), (W + 10, 560)], INK, 6)
    for x in (120, 540, 960):
        p.line([(x, 560), (x, 470)], (70, 74, 84), 7); p.ell([x - 16, 456, x + 16, 480], (255, 236, 170) if mood == 'dusk' else (236, 236, 230), lw=3)
    if sign:
        p.rect([W / 2 - 220, 596, W / 2 + 220, 644], (40, 66, 110), lw=3, r=8); p.text(sign, W / 2, 620, 30, (255, 255, 255))
    return p.img()


def barrage_scene(c, t, mood='day', open_=1.0, sign='FARAKKA BARRAGE', zoom=1.0, dy=140):
    """Front view of a river barrage: gates lift by `open_` (0..1) and water rushes out under them; `dy` lowers it."""
    base = barrage_back(mood).copy()
    def fn(d, lay):
        for i, x in enumerate(range(-20, W + 60, 124)):
            x0, x1 = x + 38, x + 124
            gb = 930 - 250 * open_
            d.rectangle([x0, 640, x1, 1000], fill=(54, 96, 146, 255) if mood == 'day' else (40, 54, 90, 255))
            d.rectangle([x0 + 2, gb - 300, x1 - 2, gb], fill=(118, 132, 150, 255), outline=INK + (255,), width=4)
            for k in range(1, 4): d.line([(x0 + 2, gb - 75 * k), (x1 - 2, gb - 75 * k)], fill=(90, 102, 118, 255), width=3)
            if open_ > 0.02:
                d.rectangle([x0, gb, x1, 1010], fill=(150, 200, 236, 255))
                hh = 1010 - gb
                for j in range(5):
                    yy = gb + ((t * 260 + j * hh / 5 + i * 17) % max(1, hh))
                    d.line([(x0 + 8 + j * 13, yy), (x0 + 8 + j * 13, min(1010, yy + 26))], fill=FOAM + (255,), width=5)
        r = random.Random(3)
        for k in range(26):
            x = r.uniform(0, W); sp = r.uniform(50, 110) * (0.4 + open_)
            yy = 1020 + ((t * sp + k * 37) % 420); w_ = 30 + (yy - 1020) * 0.18
            d.arc([x - w_, yy - 8, x + w_, yy + 8], 200, 340, fill=FOAM + (200,), width=4)
    overlay(base, fn)
    base.alpha_composite(barrage_front(mood, sign))
    if dy:
        top = base.getpixel((W // 2, 2)); sh = Image.new('RGBA', (W, H), top); sh.alpha_composite(base.crop((0, 0, W, H - dy)), (0, dy)); base = sh
    if zoom != 1.0: base = view(base, x=0, y=0, zoom=zoom)
    c.alpha_composite(base)


@functools.lru_cache(maxsize=2)
def dry_world():
    """A river in a dry summer: a wide bed of cracked sand with a thin channel left, a country boat on the sand."""
    im = sky(W, H, (226, 182, 118), (250, 236, 200)).copy(); p = Pen(W, H); r = random.Random(12)
    p.rect([-10, 600, W + 10, 680], (168, 156, 96), ol=(168, 156, 96), lw=1)
    for i in range(14):
        x = r.uniform(0, W); s = r.uniform(24, 46); p.line([(x, 640), (x, 600 - s)], (110, 84, 60), 5); p.ell([x - s, 600 - s * 1.8, x + s, 600 - s * 0.6], (150, 150, 80), lw=3)
    p.rect([-10, 660, W + 10, H], SAND, ol=SAND, lw=1)
    ch = [(600, 660), (560, 820), (640, 980), (520, 1180), (470, 1440)]
    cp = curve(ch, 60); p.line(cp, (150, 130, 92), 40); p.line(cp, (110, 164, 206), 26)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(700, 1430)
        if min(math.dist((x, y), q) for q in cp) < 60: continue
        pts = [(x, y)]
        for k in range(3): pts.append((pts[-1][0] + r.uniform(-34, 34), pts[-1][1] + r.uniform(-18, 18)))
        p.line(pts, (186, 156, 104), 4)
    bx, by = 820, 1140
    p.poly([(bx - 170, by - 30), (bx + 170, by - 46), (bx + 120, by + 30), (bx - 130, by + 34)], (150, 96, 60), lw=5)
    p.line([(bx - 150, by - 26), (bx + 150, by - 40)], (196, 140, 90), 6); p.line([(bx + 40, by - 40), (bx + 120, by - 210)], (110, 80, 52), 7)
    im.alpha_composite(p.img()); return im


def timeline(c, t, t0, items, y=900, x0=120, x1=960, upto=99):
    """A year line: items = [(year, label, style, start_offset)], each pops in at its time."""
    overlay(c, lambda d, lay: d.line([(x0, y), (x1, y)], fill=INK + (255,), width=8))
    n = len(items)
    for i, (yr, lab, sty, dt) in enumerate(items[:upto]):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        q = prog(t, t0 + dt, 0.35)
        if q <= 0: continue
        overlay(c, lambda d, lay, x=x: d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=GOLD + (255,), outline=INK + (255,), width=5))
        paste(c, text_img(yr, 'anton', 74, INK), x, y - 90, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        paste(c, pill(lab, sty, 30), x, y + 80 + (i % 2) * 70, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def lectern_pair(c, t, hot=None):
    """Two lecterns, Dhaka on the left and New Delhi on the right, a speaker behind each; `hot` lifts one."""
    for x, lab, ctry, shirt in ((290, 'DHAKA', 'bangladesh', (60, 110, 90)), (790, 'NEW DELHI', 'india', (90, 110, 160))):
        on = hot is None or hot == ctry; a = 1.0 if on else 0.45
        paste(c, person('office', shirt, 1 if ctry == 'india' else 2, 380), x, 880, alpha=a)
        paste(c, lectern(330, lab), x, 1150, alpha=a)
        paste(c, flag_c(ctry, 120), x + 175 * (1 if x > 540 else -1), 760, alpha=a)


@functools.lru_cache(maxsize=1)
def press_room():
    im = Image.new('RGBA', (W, H), (232, 222, 202, 255)); p = Pen(W, H)
    for x in range(0, W, 90): p.line([(x, 230), (x, 1300)], (222, 210, 188), 4)
    p.rect([-10, 1300, W + 10, H], (150, 116, 86), ol=(150, 116, 86), lw=1)
    p.rect([W / 2 - 4, 300, W / 2 + 4, 1300], (210, 196, 172), ol=(210, 196, 172), lw=1)
    im.alpha_composite(p.img()); return im


def letter_fly(c, t, t0, a=(860, 1080), b=(250, 420), dur=1.6):
    q = eio(prog(t, t0, dur))
    if q <= 0: return
    x = a[0] + (b[0] - a[0]) * q; y = a[1] + (b[1] - a[1]) * q - 220 * math.sin(q * math.pi)
    def fn(d, lay): envelope(d, x, y, 170, 112, col=GOLD, fill=(252, 248, 236, 255), open_=0.0, lw=6)
    overlay(c, fn)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    sh = 7 * (1 - prog(t, 0, 0.45))
    barrage_scene(c, t, 'day', 0.75, zoom=1.0 + 0.04 * t / 6)
    if t < cu['a2']:
        paste(c, banner(('GANGA DEAL', 'OVER'), 160, gold_words=('OVER',)), W / 2 + math.sin(t * 30) * sh, 425, scale=1 + 0.015 * math.sin(t * 5))
        paste(c, pill('INDIA AND BANGLADESH · 30 YEARS · NOT RENEWED', 'gold', 34), W / 2, 668)
        paste(c, doc('GANGA WATER TREATY', (1, 1), 250), 850, 1225, rot=-6 + math.sin(t * 6) * sh * 0.5)
        fstamp(c, 'EXPIRED', 850, 1210, t, -1, size=60)
    else:
        a = cu['a2']
        dim(c, 120 * prog(t, a, 0.3), (24, 30, 44))
        paste(c, banner(('GANGA DEAL', 'OVER'), 160, gold_words=('OVER',)), W / 2, 360, scale=0.55)
        pop_in(c, qmark(220, (255, 214, 90)), W / 2, 640, t, a + 0.1)
        pop_in(c, banner(('WHO DECIDES', 'NOW?'), 130, gold_words=('DECIDES',)), W / 2, 950, t, a + 0.3, extra=hit_scale(t, a + 1.2))
    src_pill(c, 'Sources: Outlook India; The Quint (11 Dec 2026); PTI (22 Dec 2026)', y=1405)


def s_map(c, t, cu):
    c.alpha_composite(river_map(True))
    flow(c, FULL, t, n=16)
    b2, b3 = cu['b2'], cu['b3']
    if t >= b3: flow(c, CAN, t, n=7, speed=0.1, col=(255, 214, 90), a=255, r=8)
    pin(c, 'THE GANGA', 'light', 40, 200, 600, t, 0.15)
    pin(c, 'INDIA', 'dark', 50, 400, 400, t, 0.7)
    pin(c, 'BANGLADESH', 'dark', 50, 850, 1120, t, 1.6)
    if t >= b2:
        q = eo(prog(t, b2 + 0.2, 0.4)); barrage_mark(c, s=0.4 + 0.6 * q, alpha=q)
        border_mark(c, p=eo(prog(t, b2 + 1.1, 0.4)))
        pin(c, 'FARAKKA BARRAGE', 'gold', 40, 640, 610, t, b2 + 2.0)
        pin(c, 'BORDER: ABOUT 18 KM DOWNSTREAM', 'red', 30, 700, 1000, t, b2 + 1.1)
    if t >= b3:
        pin(c, '1975', 'gold', 60, 230, 860, t, b3 + 0.1)
        pin(c, 'FEEDER CANAL', 'light', 34, 230, 980, t, b3 + 1.6)
        pin(c, 'KOLKATA PORT', 'dark', 40, 390, 1270, t, b3 + 3.0)
    src_pill(c, 'Sources: Farakka Barrage Project (fbp.gov.in); The Quint (11 Dec 2026)', y=1405)


@functools.lru_cache(maxsize=1)
def port_w(): return port_world(1500)


def s_port(c, t, cu):
    c.alpha_composite(view(port_w(), x=120 + 120 * eio(t / 9), zoom=1.03))
    b5 = cu['b5']
    pin(c, 'KOLKATA PORT', 'dark', 46, W / 2, 330, t, 0.05)
    if t < b5:
        pop_in(c, card_text(('40,000', 'CUSECS'), 520, 100, 'sent down the feeder canal'), W / 2, 640, t, 0.4, extra=hit_scale(t, 1.0))
        pin(c, 'TO KEEP SILT OUT', 'gold', 44, W / 2, 940, t, 2.4)
        src_pill(c, 'Source: Farakka Barrage Project (fbp.gov.in)', y=1405); return
    dim(c, 90)
    paste(c, card_text(('40,000', 'CUSECS'), 520, 100, 'sent down the feeder canal'), W / 2, 560, scale=0.7)
    pop_in(c, card_text(('10 LAKH+', 'LITRES'), 600, 110, 'every second (our maths: 1 cusec = 28.3 litres a second)'), W / 2, 900, t, b5 + 0.1, extra=hit_scale(t, b5 + 0.9))
    paste(c, wall_clock(90, 3 + (t - b5) * 0.6), 880, 1180)
    src_pill(c, 'Source: Farakka Barrage Project; our maths', y=1405)


def s_dry(c, t, cu):
    c.alpha_composite(view(dry_world(), x=0, zoom=1.0 + 0.04 * t / 9))
    paste(c, sun_disc(260), 860, 380, scale=1 + 0.03 * math.sin(t * 3))
    c2, c3 = cu['c2'], cu['c3']
    if t < c3:
        pin(c, 'EVERY SUMMER, THE RIVER RUNS LOW', 'gold', 40, W / 2, 540, t, 0.2)
        paste(c, person('man', (210, 120, 70), 2, 300), 300, 1150 + walk_y(t, 1.2, 2))
        if t >= c2:
            pop_in(c, card_text(('~7 CRORE',), 560, 120, "people who depend on it, Bangladesh's minister says"), W / 2, 820, t, c2 + 0.5, extra=hit_scale(t, c2 + 1.4))
            src_pill(c, "Source: Bangladesh's water minister, via PTI (22 Dec 2026)", y=1405)
        return
    dim(c, 120 * prog(t, c3, 0.3), (40, 30, 20))
    pop_in(c, banner(('HOW DO YOU', 'SPLIT A RIVER?'), 120, gold_words=('SPLIT',)), W / 2, 700, t, c3 + 0.1, extra=hit_scale(t, c3 + 1.0))
    pop_in(c, qmark(160, (255, 214, 90)), W / 2, 1000, t, c3 + 0.9)


def s_history(c, t, cu):
    barrage_scene(c, t, 'day', 0.6)
    dim(c, 185)
    c5 = cu['c5']
    items = [('1977', 'FIVE-YEAR DEAL', 'gold', 0.1), ('1982', 'STOPGAP', 'light', c5 + 0.3), ('1985', 'STOPGAP', 'light', c5 + 1.0), ('1988', 'ENDED', 'red', c5 + 2.6)]
    timeline(c, t, 0, items, y=1010)
    if t < c5: pin(c, 'SIGNED 5 NOV 1977', 'dark', 40, W / 2, 1290, t, 0.9)
    src_pill(c, 'Source: Dhaka Tribune (8 Dec 2026)', y=1405)


@functools.lru_cache(maxsize=1)
def hall_w(): return hall(False)


def s_treaty(c, t, cu):
    c.alpha_composite(view(hall_w(), x=0, zoom=1.02 + 0.03 * t / 6))
    d2 = cu['d2']
    s1 = eo(prog(t, d2 + 0.6, 1.0)); s2 = eo(prog(t, d2 + 1.8, 1.0))
    paste(c, doc('GANGA WATER TREATY', (round(s1, 2), round(s2, 2)), 470), W / 2, 820)
    for x, ctry in ((150, 'india'), (930, 'bangladesh')): paste(c, flag_c(ctry, 150), x, 520)
    pin(c, '12 DEC 1996', 'gold', 50, W / 2, 380, t, 0.2)
    if t >= d2:
        pin(c, 'H. D. DEVE GOWDA', 'dark', 32, 260, 1250, t, d2 + 0.3)
        pin(c, 'SHEIKH HASINA', 'dark', 32, 820, 1250, t, d2 + 1.4)
        fstamp(c, '30 YEARS', 830, 1060, t, d2 + 2.5, size=70, col=(46, 124, 84))
    src_pill(c, 'Sources: Outlook India (Aug 2026); The Quint (11 Dec 2026)', y=1405)


def tile(name, ctry, val, hot):
    w, h = 420, 330; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246) if not hot else (255, 240, 196), ol=GOLD if hot else INK, lw=10 if hot else 4, r=26)
    im = p.img(); im.alpha_composite(flag_c(ctry, 120), (int(w / 2 - 60), 26))
    tx = text_img(val, 'anton', 90, INK if hot else (170, 160, 150)); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), 120))
    ty = ptext(name, 32, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), 262)); return im


def s_formula(c, t, cu):
    barrage_scene(c, t, 'day', 0.7)
    d4, d5 = cu['d4'], cu['d5']
    if t < d4:
        dim(c, 60)
        days = ('1', '11', '21'); k = int(max(0, t - 1.0) / 0.9) % 3
        paste(c, calendar_page('JAN', days[k], 300), W / 2, 820, scale=1 + 0.04 * hit_scale(t, 1.0 + 0.9 * int(max(0, t - 1.0) / 0.9)))
        pin(c, 'JANUARY TO MAY', 'gold', 46, W / 2, 380, t, 0.2)
        pin(c, 'MEASURED EVERY 10 DAYS', 'dark', 44, W / 2, 1240, t, 2.4)
        src_pill(c, 'Source: Outlook India (Aug 2026)', y=1405); return
    dim(c, 130)
    if t < d5:
        cut = 50 + 20 * (1 - eo(prog(t, d4 + 0.4, 1.2)))
        pop_in(c, share_bar(round(cut), 'BELOW 70,000 CUSECS', 920, 330, 'INDIA', 'BANGLADESH', IND, BAN), W / 2, 760, t, d4 + 0.05)
        pin(c, 'HALF AND HALF', 'gold', 54, W / 2, 1060, t, d4 + 1.7)
        src_pill(c, 'Source: Outlook India (Aug 2026)', y=1405); return
    turn = int(max(0, t - d5 - 1.6) / 0.8) % 2
    pin(c, 'THE DRIEST WEEKS: 11 MAR TO 10 MAY', 'gold', 38, W / 2, 400, t, d5 + 0.1)
    for i, (nm, ct) in enumerate((('INDIA', 'india'), ('BANGLADESH', 'bangladesh'))):
        hot = (t > d5 + 1.6) and turn == i
        pop_in(c, tile(nm, ct, '35,000', hot), 300 + 480 * i, 780, t, d5 + 0.6 + 0.3 * i, extra=1.06 if hot else 1.0)
    pin(c, 'CUSECS EACH, TURN BY TURN', 'dark', 40, W / 2, 1060, t, d5 + 2.6)
    src_pill(c, 'Source: Outlook India (Aug 2026)', y=1405)


def s_expiry(c, t, cu):
    barrage_scene(c, t, 'dusk', 0.5)
    dim(c, 90, (20, 22, 36))
    e2 = cu['e2']
    if t < e2:
        paste(c, doc('GANGA WATER TREATY', (1, 1), 460), W / 2, 820, rot=math.sin(t * 2) * 1.5)
        pin(c, '1996 TO 2026', 'gold', 54, W / 2, 380, t, 0.6)
    else:
        paste(c, doc('GANGA WATER TREATY', (1, 1), 400), 360, 860, rot=-4)
        pop_in(c, calendar_page('DEC', '12', 300, crossed=11), 800, 700, t, e2 + 0.05)
        fstamp(c, 'EXPIRED', 360, 860, t, e2 + 1.0, size=96)
        pin(c, 'NO RENEWAL', 'red', 52, W / 2, 1250, t, e2 + 1.8)
    src_pill(c, 'Sources: Outlook India; The Quint (11 Dec 2026); PTI (22 Dec 2026)', y=1405)


def s_sides(c, t, cu):
    c.alpha_composite(press_room())
    e4, e5, e6 = cu['e4'], cu['e5'], cu['e6']
    if t < e4:
        lectern_pair(c, t, 'bangladesh')
        pop_in(c, bubble('Start talks now', 380, 40, 'left'), 420, 520, t, 0.3)
        src_pill(c, 'Sources: The Daily Star (7 Dec 2026); Daily Waadaa (22 Dec 2026)', y=1405); return
    lectern_pair(c, t, 'india')
    pin(c, "INDIA'S VIEW, AS REPORTED", 'dark', 36, W / 2, 330, t, e4 + 0.05)
    if t < e5:
        pop_in(c, bubble('The old split uses old data', 440, 40, 'right'), 660, 520, t, e4 + 1.4)
    elif t < e6:
        pop_in(c, card_text(('1949 TO 1988',), 600, 100, 'the river flows behind the old split'), W / 2, 500, t, e5 + 0.1, extra=hit_scale(t, e5 + 0.7))
    else:
        for i, s in enumerate(('BIHAR', 'JHARKHAND', 'UP', 'WEST BENGAL')):
            pin(c, s, 'gold', 44, 300 + 480 * (i % 2), 420 + 100 * (i // 2), t, e6 + 0.6 + 0.45 * i)
        pin(c, 'NEED MORE WATER NOW', 'red', 44, W / 2, 620, t, e6 + 2.6)
    src_pill(c, 'Source: PTI via Kashmir Reader (22 Dec 2026)', y=1405)


def s_now(c, t, cu):
    f2, f3, f4, f5 = cu['f2'], cu['f3'], cu['f4'], cu['f5']
    if t < f2:
        c.alpha_composite(river_map(True)); flow(c, FULL, t, n=16); barrage_mark(c)
        paste(c, flag_c('bangladesh', 150), 880, 1080); paste(c, flag_c('india', 150), 220, 400)
        letter_fly(c, t, 0.9, (880, 1080), (220, 420))
        pin(c, 'YESTERDAY · 22 DEC', 'gold', 46, W / 2, 330, t, 0.1)
        pin(c, "INVITED: INDIA'S WATER MINISTER", 'dark', 38, W / 2, 1250, t, 2.4)
        src_pill(c, 'Source: Daily Waadaa (22 Dec 2026)', y=1405); return
    if t < f3:
        c.alpha_composite(river_map(True)); flow(c, FULL, t, n=16); barrage_mark(c)
        dim(c, 130 * prog(t, f2, 0.3), (24, 30, 44))
        pop_in(c, banner(('NO DEAL.', 'THEN WHAT?'), 140, gold_words=('WHAT',)), W / 2, 760, t, f2 + 0.1, extra=hit_scale(t, f2 + 1.0))
        return
    if t < f5:
        c.alpha_composite(river_map(True)); flow(c, FULL, t, n=16); barrage_mark(c)
        pin(c, '1988 TO 1996', 'gold', 50, W / 2, 330, t, f3 + 0.1)
        fstamp(c, 'NO DEAL', 720, 560, t, f3 + 1.4, size=90)
        if t >= f4:
            pin(c, 'THE WATER STILL FLOWED', 'dark', 40, W / 2, 1150, t, f4 + 0.1)
            pin(c, 'NO AGREED SHARE', 'red', 46, W / 2, 1250, t, f4 + 1.5)
        src_pill(c, 'Source: Dhaka Tribune (8 Dec 2026)', y=1405); return
    barrage_scene(c, t, 'day', 0.5); dim(c, 110)
    paste(c, doc('NEW GANGA DEAL?', (0, 0), 440), W / 2, 820)
    for x, ctry in ((150, 'india'), (930, 'bangladesh')): pop_in(c, flag_c(ctry, 150), x, 560, t, f5 + 0.3)
    pin(c, 'BOTH MUST SAY YES', 'gold', 50, W / 2, 1250, t, f5 + 1.2)
    src_pill(c, 'Source: treaty Article XII ("mutual consent"), via The Daily Star', y=1405)


KICK = 2.5


def s_end(c, t, cu):
    k0 = cu['k1']
    barrage_scene(c, t, 'dusk', 0.25, zoom=1.03)
    dim(c, 80, (20, 22, 36))
    kick = k0 + KICK
    p1 = prog(t, k0, 0.3); p2 = prog(t, kick, 0.25); m = eo(p2)
    paste(c, calendar_page('JAN', '1', 220), 880, 1230, alpha=eo(prog(t, k0 + 0.6, 0.3)) * (1 - eo(prog(t, kick - 0.1, 0.3))))
    paste(c, banner(('THE DRY SEASON', 'STARTS 1 JAN.'), 120, gold_words=()), W / 2, 470 - 85 * m, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.3 * m), alpha=eo(p1 * 1.4))
    if p2 > 0: paste(c, banner(('THE TALKS', "HAVEN'T."), 200, gold_words=("HAVEN'T",)), W / 2, 760, scale=1.6 - 0.6 * eo(p2), alpha=eo(p2 * 1.5))
    flash(c, t, kick + 0.5)
    qb = prog(t, kick + 0.3, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (920, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 919, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Renew the old deal, or write a new one?', 40, (255, 255, 255)), (32, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (32, 100)); paste(c, box, W / 2, 1215, alpha=eo(qb))


FN = {'hook': s_hook, 'map': s_map, 'port': s_port, 'dry': s_dry, 'history': s_history, 'treaty': s_treaty, 'formula': s_formula,
      'expiry': s_expiry, 'sides': s_sides, 'now': s_now, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    k = T.line_at(gt)
    yr, sep = None, 0.0
    if name == 'history': yr, sep = '1977', 0.7
    if name == 'treaty': yr, sep = '1996', 0.7
    if name == 'now' and cu['f3'] - 0.2 <= t < cu['f5'] - 0.2: yr, sep = '1988', 0.7
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a2', (0.1, 'tick'), (1.2, 'hit'))
    add('b1', (0.15, 'tick'), (0.7, 'tick'), (1.6, 'tick')); add('b2', (0.2, 'stamp'), (1.1, 'tick'), (2.0, 'tick')); add('b3', (0.1, 'hit'), (1.6, 'tick'), (3.0, 'tick'))
    add('b4', (0.4, 'tick'), (1.0, 'hit'), (2.4, 'tick')); add('b5', (0.1, 'rise'), (0.9, 'hit'))
    add('c1', (0.2, 'tick')); add('c2', (0.5, 'tick'), (1.4, 'hit')); add('c3', (0.1, 'whoosh'), (1.0, 'hit'))
    add('c4', (0.1, 'stamp'), (0.9, 'tick')); add('c5', (0.3, 'tick'), (1.0, 'tick'), (2.6, 'stamp'))
    add('d1', (0.2, 'tick')); add('d2', (0.3, 'tick'), (1.4, 'tick'), (2.5, 'stamp'))
    add('d3', (0.2, 'tick'), *[(1.0 + 0.9 * i, 'tick') for i in range(3)], (2.4, 'tick')); add('d4', (0.05, 'whoosh'), (1.7, 'hit'))
    add('d5', (0.1, 'tick'), (0.6, 'tick'), (0.9, 'tick'), (1.6, 'tick'), (2.4, 'tick'), (3.2, 'tick'))
    add('e1', (0.3, 'tick')); add('e2', (0.05, 'tick'), (1.0, 'stamp'), (1.8, 'hit'))
    add('e3', (0.3, 'tick')); add('e4', (0.05, 'tick'), (1.6, 'tick')); add('e5', (0.2, 'hit'))
    add('e6', *[(0.6 + 0.45 * i, 'tick') for i in range(4)], (2.6, 'hit'))
    add('f1', (0.1, 'tick'), (0.9, 'whoosh'), (2.4, 'tick')); add('f2', (0.1, 'whoosh'), (1.0, 'hit'))
    add('f3', (0.1, 'tick'), (1.4, 'stamp')); add('f4', (0.1, 'tick'), (1.5, 'hit')); add('f5', (0.3, 'tick'), (1.2, 'stamp'))
    add('k1', (0, 'hit'), (KICK, 'hit'), (KICK + 0.5, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=117, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'cues':
        for name, s0, s1 in T.bounds:
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            ts = [T.start[k] + DURS[k] * f for k in dict(SCENES)[name] for f in (0.45, 0.95)]; n = len(ts); cols = 6
            sh = Image.new('RGB', (cols * 330, -(-n // cols) * 587))
            for i, g in enumerate(ts): sh.paste(draw(g).convert('RGB').resize((326, 580)), ((i % cols) * 330, (i // cols) * 587))
            sh.save(f'{D}/chk/cues_{name}.jpg', quality=85); print(name, [round(g, 1) for g in ts])
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
