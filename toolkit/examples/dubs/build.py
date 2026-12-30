"""Avengers: Doomsday passed Endgame in India, and ~44% of its net came from the Hindi, Tamil and Telugu dubs (Sacnilk,
Day 10, 26 Dec 2026); the dubbing business goes back to Jurassic Park's Hindi version (1994; Outlook, 23 Oct 1999),
then Men in Black/Armageddon (1999) and The Jungle Book (2016; Open). 30 Dec 2026, 7 PM. Illustrated style.
No characters, masks or logos: films appear as plain text on a screen; the dinosaur is a generic long-neck.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/dubs'
LINES = json.load(open('/home/claude/tts/dubs.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('split', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']),
          ('dino', ['c1', 'c2', 'c3', 'c4', 'c5']), ('chain', ['c6', 'c7', 'c8']), ('jungle', ['d1', 'd2', 'd3']),
          ('now', ['e1', 'e2', 'e3', 'e4', 'e5']), ('end', ['f1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Avengers: Doomsday just beat Endgame in India.', 'b2': 'After 10 days, trackers counted ₹462 crore.', 'b3': 'English? ₹260 crore.',
            'b4': 'Hindi? ₹158 crore.', 'b5': 'Tamil and Telugu? Another ₹45 crore.', 'b6': "That's over ₹200 crore in Indian languages.",
            'c2': '1994. Jurassic Park reaches India.', 'c4': 'The Hindi version netted at least ₹8 crore.', 'c5': "More than Shah Rukh Khan's Anjaam that year.",
            'c7': 'By 1999, look at Men in Black and Armageddon.', 'c8': 'Sixty percent of their Indian money came in Hindi.',
            'd1': 'Then, 2016. The Jungle Book.', 'd2': 'Close to 60% of its money came from the dubs.', 'd3': 'From just 600 of its 1,650 screens.',
            'e3': "Its English version alone beat Endgame's, by ₹35 crore.", 'e5': 'Even today, a third of its advance sales are in Hindi.'})
BLUE = (64, 96, 196); SAFF = (236, 140, 48); GRN = (54, 150, 96); PURP = (150, 84, 170)
LANG = (('ENGLISH', 259.60, BLUE), ('HINDI', 158.15, SAFF), ('TAMIL', 26.80, GRN), ('TELUGU', 17.90, PURP))
BIG = (980, 620); BX = screen_box(BIG)
HALL = cinema_hall(BIG); HALL_DK = cinema_hall(BIG, glow=(30, 34, 58), seed=73); HALL_G = cinema_hall(BIG, glow=(200, 236, 190), seed=74)
FRONT = cinema_world(lines=('AVENGERS: DOOMSDAY', '4 LANGUAGES')); FOYER = box_office_world(sign='BOX OFFICE')
OLD = cinema_world(lines=('JURASSIC PARK', 'NOW IN HINDI'), night=False, seed=75); OLD_E = cinema_world(lines=('JURASSIC PARK', 'ENGLISH'), night=False, seed=75)
STAGE = stage(spot=1.0)


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    a = ptext(s, 44, (255, 255, 255)); box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98))
    paste(c, box, W / 2, 1375, alpha=eo(q))


@functools.lru_cache(maxsize=32)
def card(kind, w, h, lines, gold=(), size=None):
    """What a cinema screen shows: 'night' (dark blue, light beams), 'jungle' (green leaves) or 'old' (a warm 1994 screen)."""
    yy = np.linspace(0, 1, h)[:, None, None]
    a, b = {'night': ((24, 26, 66), (74, 58, 120)), 'jungle': ((20, 70, 40), (70, 140, 70)), 'old': ((232, 214, 170), (196, 170, 120))}[kind]
    arr = np.repeat((np.array(a) * (1 - yy) + np.array(b) * yy), w, 1).astype(np.uint8); im = Image.fromarray(arr).convert('RGBA')
    s2 = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(s2); r = np.random.default_rng(5)
    if kind == 'night':
        for k in range(7): x = w * 2 * (k - 0.4) / 5.5; d.polygon([(w, h * 2.3), (x, 0), (x + w * 0.13, 0)], fill=(150, 150, 230, 26))
        for _ in range(46): x, y = r.uniform(0, w * 2), r.uniform(0, h * 1.2); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 120))
    elif kind == 'jungle':
        for _ in range(40):
            x, y = r.uniform(0, w * 2), r.uniform(0, h * 2); s = r.uniform(40, 110); g = int(r.uniform(90, 170))
            d.ellipse([x - s, y - s * 0.4, x + s, y + s * 0.4], fill=(30, g, 50, 200))
    lines = lines; size = size or int(h * 0.26); ims = []
    im.alpha_composite(s2.resize((w, h), Image.LANCZOS))
    for l in lines:
        col = ((176, 60, 44) if kind == 'old' else GOLD) if l in gold else ((70, 40, 24) if kind == 'old' else (255, 255, 255))
        t = text_img(l, 'anton', size, col)
        if t.width > w * 0.92: t = t.resize((int(w * 0.92), int(t.height * w * 0.92 / t.width)), Image.LANCZOS)
        ims.append(t)
    gap = int(size * 0.12); y = (h - sum(i.height for i in ims) - gap * (len(ims) - 1)) // 2
    for t in ims: im.alpha_composite(t, ((w - t.width) // 2, int(y))); y += t.height + gap
    return im


def on_screen(c, im, alpha=1.0): paste(c, im, W / 2, 620, alpha=alpha)
def beam(c, t, a=20):
    k = 6 * math.sin(t * 9); overlay(c, lambda d, lay: d.polygon([(W / 2, 1990), (BX[0] + 30, BX[3]), (BX[2] - 30, BX[3])], fill=(255, 246, 214, int(a + k))))


@functools.lru_cache(maxsize=16)
def dino(w=520, col=(98, 168, 96), mouth=0):
    """A generic friendly long-necked dinosaur, facing right (no film's design)."""
    h = int(w * 0.95); p = Pen(w, h); s = w / 520
    def P(pts): return [(x * s, y * s) for x, y in pts]
    for lx in (150, 330):   # back legs
        p.rect(P([(lx - 10, 330), (lx + 40, 470)])[0] + P([(lx + 40, 470)])[0], tuple(int(v * 0.8) for v in col), lw=4, r=14)
    p.poly(P([(40, 330), (0, 300), (60, 300), (130, 250)]), col, lw=4)   # tail
    p.ell(P([(90, 210), (420, 400)])[0] + P([(420, 400)])[0], col, lw=4)   # body
    for lx in (190, 370): p.rect(P([(lx - 12, 340), (lx + 38, 480)])[0] + P([(lx + 38, 480)])[0], col, lw=4, r=14)
    p.poly(P([(330, 250), (390, 60), (430, 50), (420, 110), (395, 280)]), col, lw=4)   # neck
    p.ell(P([(380, 20), (500, 90)])[0] + P([(500, 90)])[0], col, lw=4)   # head
    p.ell(P([(452, 36), (472, 56)])[0] + P([(472, 56)])[0], (255, 255, 255), lw=3); p.ell(P([(460, 42), (470, 52)])[0] + P([(470, 52)])[0], INK, ol=None)
    if mouth: p.arc(P([(440, 50), (498, 84)])[0] + P([(498, 84)])[0], 20, 160, INK, 4)
    for k in range(5): x = 170 + k * 50; p.ell(P([(x, 250 + k * 4), (x + 30, 270 + k * 4)])[0] + P([(x + 30, 270 + k * 4)])[0], tuple(min(255, int(v * 1.15)) for v in col), ol=None)
    return p.img()


@functools.lru_cache(maxsize=200)
def lang_bar(shown, hot=-1, w=940, scale_max=462.45, labels=True, dim_english=False):
    """India net by language as one stacked bar; `shown` = how many of the four parts are drawn."""
    p = Pen(w, 300); x = 20; bw = w - 40; y0, y1 = 70, 200
    p.rect([x, y0, x + bw, y1], (40, 44, 70), ol=(250, 246, 230), lw=4, r=18)
    for i, (name, v, col) in enumerate(LANG[:shown]):
        ww = bw * v / scale_max; cc = col if not (dim_english and i == 0) else (90, 96, 130)
        if i == hot or (hot == 9 and i > 0): cc = tuple(min(255, int(q * 1.15)) for q in col)
        p.rect([x, y0, x + ww, y1], cc, ol=(250, 246, 230), lw=4, r=12 if i in (0, 3) else 0)
        if labels:
            if ww > 150: p.text(f'₹{v:.0f}', x + ww / 2, (y0 + y1) / 2, 54, (255, 255, 255))
            if i < 2: p.text(name, x + ww / 2, y1 + 50, 40, INK)
            elif i == 3: p.text('TAMIL + TELUGU', x + bw - 150, y1 + 50, 34, INK)
        x += ww
    return p.img()


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); k2, k3 = cu['a2'], cu['a3']
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    im = card('night', 980, 620, ('DOOMSDAY', 'BEAT ENDGAME'), ('ENDGAME',), 230)
    paste(c, im, W / 2 + sh, 620, scale=(1.0 + 0.012 * t) * hit_scale(t, 0, 0.35)); beam(c, t, 22)
    g = 1 + 0.03 * math.sin(t * 6)
    if t < k3:
        paste(c, movie_ticket('AVENGERS', 'INDIA', 'DOOMSDAY', 620), W / 2, 1150 + 10 * math.sin(t * 2.6), scale=g, rot=swing(t, 4, 3))
        if t >= k2: fstamp(c, 'ALMOST HALF: NOT ENGLISH', W / 2, 1150, t, k2 + 0.35, 64, rot=-6)
        return
    q = eio((t - k3) / 0.9); paste(c, dino(560), -300 + 760 * q, 1080 + 8 * math.sin(t * 5), rot=swing(t, 2, 4))
    pin(c, 'IT GOES BACK TO A DINOSAUR', 'gold', 46, W / 2, 1345, t, k3 + 0.5)


def s_split(c, t, cu):
    k2, k3, k4, k5, k6 = cu['b2'], cu['b3'], cu['b4'], cu['b5'], cu['b6']
    if t < k2:
        c.alpha_composite(view(FRONT, x=210 + 12 * t))
        for i in range(8):
            x = 40 + i * 150 + (t * 34) % 150 - 60; on_ground(c, person(('man', 'woman', 'office', 'elder')[i % 4], ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124))[i % 4], i, 330), x, dy=40 + walk_y(t + i * 0.3))
        coin_flow(c, [(120, 1280), (320, 1100), (540, 980)], t, n=5, size=60); coin_flow(c, [(960, 1280), (760, 1100), (540, 980)], t + 0.3, n=5, size=60)
        pin(c, 'WHERE THE MONEY CAME FROM', 'light', 48, W / 2, 500, t, 0.1); return
    c.alpha_composite(FOYER)
    n = 462.45 * eo(clamp((t - k2 - 0.2) / 2.2)); paste(c, banner((f'₹{n:.0f} CRORE', 'IN 10 DAYS'), 120, gold_words=(f'₹{n:.0f}',)), W / 2, 580, scale=hit_scale(t, k2 + 2.4, 0.3))
    shown = 0 + (t >= k3) + (t >= k4) + 2 * (t >= k5)
    hot = 9 if t >= k6 else -1
    if shown: paste(c, lang_bar(shown, hot, dim_english=t >= k6), W / 2, 870)
    if t >= k6:
        pin(c, '₹200 CRORE+', 'gold', 92, W / 2, 1110, t, k6 + 0.4); pin(c, 'IN HINDI, TAMIL AND TELUGU', 'dark', 44, W / 2, 1225, t, k6 + 1.0)
    src(c, 'Sacnilk, India net, Day 10 (26 Dec 2026); trackers\' estimates', t, k2)


def s_dino(c, t, cu):
    k2, k3, k4, k5 = cu['c2'], cu['c3'], cu['c4'], cu['c5']
    if t < k2:
        c.alpha_composite(view(HALL, zoom=1.04 - 0.01 * t)); on_screen(c, card('old', 980, 620, ('WHERE\'S THE', 'DINOSAUR?'), ('DINOSAUR?',), 200)); beam(c, t, 20); return
    if t < k4:
        c.alpha_composite(view(OLD_E if t < k3 + 0.3 else OLD, x=160 + 16 * (t - k2)))
        for i in range(7):
            x = 1200 - ((t * 60 + i * 170) % 1300); on_ground(c, person(('man', 'woman', 'elder', 'man')[i % 4], ((170, 90, 60), (120, 70, 110), (90, 110, 150), (60, 120, 90))[i % 4], i, 320), x, dy=40 + walk_y(t + i * 0.3))
        paste(c, dino(420), 870, 540 + 6 * math.sin(t * 4), rot=swing(t, 2, 3))
        if t >= k3: pin(c, 'DUBBED IN HINDI', 'gold', 60, W / 2, 1000, t, k3 + 0.2, rot=-3)
        src(c, 'Outlook (23 Oct 1999); Open magazine', t, k2); return
    c.alpha_composite(STAGE)
    if t < k5:
        pop_in(c, movie_ticket('JURASSIC PARK', '₹8 CR+', 'HINDI VERSION, NET', 700, (240, 220, 170)), W / 2, 640, t, k4 + 0.1, rot=swing(t))
        pop_in(c, banner(('₹8 CRORE+',), 170, gold_words=('₹8',)), W / 2, 1010, t, k4 + 0.5); pin(c, 'AT LEAST, IN HINDI ALONE', 'light', 44, W / 2, 1160, t, k4 + 0.9)
        src(c, 'Outlook (23 Oct 1999): "netted Rs 8 crore", a figure the trade called "very conservative"', t, k4); return
    q = eo(clamp((t - k5 - 0.1) / 1.0)); p = Pen(900, 620); p.rect([3, 3, 897, 617], (252, 250, 246), lw=4, r=24); b = 500
    p.text('1994, NET IN INDIA (CRORE)', 450, 50, 34, INK)
    h1 = 360 * q; h2 = 360 * 5 / 8 * q; p.rect([130, b - h1, 390, b], (98, 168, 96), lw=4, r=8); p.rect([510, b - h2, 770, b], (190, 80, 90), lw=4, r=8)
    p.text('8+', 260, b - h1 - 34, 52, INK); p.text('ABOUT 5', 640, b - h2 - 34, 48, INK)
    p.text('JURASSIC PARK', 260, b + 40, 32, INK); p.text('(HINDI)', 260, b + 78, 30, INK); p.text('ANJAAM', 640, b + 40, 32, INK); p.text('(SRK)', 640, b + 78, 30, INK)
    p.line([(70, b), (830, b)], INK, 4); pop_in(c, p.img(), W / 2, 700, t, k5)
    paste(c, dino(260), 230, 1180 + 6 * math.sin(t * 4))
    src(c, 'Outlook (23 Oct 1999)', t, k5)


@functools.lru_cache(maxsize=16)
def poster(s, col):
    p = Pen(300, 400); p.rect([4, 4, 296, 396], col, lw=5, r=14)
    for i, l in enumerate(s.split('|')): p.text(l, 150, 150 + i * 70, 48, (255, 255, 255))
    p.text('HINDI', 150, 340, 36, GOLD); return p.img()


def s_chain(c, t, cu):
    c.alpha_composite(view(HALL, zoom=1.0 + 0.01 * t)); k7, k8 = cu['c7'], cu['c8']
    on_screen(c, card('old', 980, 620, ('A CHAIN', 'REACTION'), ('REACTION',), 200), alpha=1.0 if t < k7 else (0.4 if t < k8 else 0.0))
    ps = (('JURASSIC|PARK', (90, 140, 80)), ('GODZILLA', (70, 90, 110)), ('MEN IN|BLACK', (40, 40, 50)), ('ARMA-|GEDDON', (170, 80, 50)))
    for i, (s, col) in enumerate(ps):
        t0 = 0.3 + i * 0.35 if i < 2 else k7 + 0.9 + (i - 2) * 0.8
        q = prog(t, t0, 0.4)
        if q > 0:
            fall = -8 if i < 2 and t >= k7 else 0
            paste(c, poster(s, col), 170 + i * 247, 1110, scale=0.55 + 0.25 * back(q) + (0.1 if i >= 2 and t >= k8 else 0), alpha=eo(q * 1.5) * (0.55 if i < 2 and t >= k7 else 1), rot=fall + swing(t + i, 2, 3))
    if t >= k8:
        p = clamp((t - k8) / 1.1); pop_in(c, donut_card(60, 'OF THEIR MONEY: HINDI', round(p, 2), 560), W / 2, 600, t, k8, 0.3)
    src(c, 'Outlook (23 Oct 1999)', t, 0.2)


@functools.lru_cache(maxsize=80)
def screens(n_lit):
    """1,650 screens as 165 icons (1 = 10 screens); n_lit of them gold."""
    p = Pen(940, 420)
    for i in range(165):
        x = 30 + (i % 15) * 63; y = 26 + (i // 15) * 36
        p.rect([x - 22, y - 13, x + 22, y + 13], GOLD if i < n_lit else (70, 86, 120), ol=None, r=4)
    return p.img()


def s_jungle(c, t, cu):
    k2, k3 = cu['d2'], cu['d3']
    if t < k2:
        c.alpha_composite(view(HALL_G, zoom=1.0 + 0.015 * t)); on_screen(c, card('jungle', 980, 620, ('THE JUNGLE', 'BOOK'), ('BOOK',), 220), alpha=eo(t / 0.4)); beam(c, t, 22)
        pin(c, '2016', 'gold', 60, W / 2, 1020, t, 0.3); return
    c.alpha_composite(HALL_DK)
    if t < k3:
        on_screen(c, card('jungle', 980, 620, ('THE JUNGLE', 'BOOK'), ('BOOK',), 220), alpha=0.15)
        p = clamp((t - k2) / 1.2); pop_in(c, donut_card(60, 'OF ₹188 CRORE: DUBS', round(p, 2), 620), W / 2, 640, t, k2, 0.3)
        pin(c, 'CLOSE TO', 'light', 44, W / 2, 1010, t, k2 + 0.8)
        src(c, 'Open magazine, "Found in Translation"', t, k2); return
    n = int(60 * clamp((t - k3 - 0.3) / 1.8)); paste(c, screens(n), W / 2, 640)
    pin(c, '1 BOX = 10 SCREENS', 'dark', 40, W / 2, 380, t, k3)
    pin(c, 'DUBS: ~600 OF 1,650 SCREENS', 'gold', 54, W / 2, 940, t, k3 + 1.6); pin(c, 'FEWER SCREENS, MORE MONEY', 'light', 44, W / 2, 1050, t, k3 + 2.6)
    src(c, 'Open magazine, "Found in Translation"', t, k3)


def s_now(c, t, cu):
    k2, k3, k4, k5 = cu['e2'], cu['e3'], cu['e4'], cu['e5']
    if t < k2:
        c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); on_screen(c, card('night', 980, 620, ('AVENGERS:', 'DOOMSDAY'), ('DOOMSDAY',), 200)); beam(c, t, 22)
        pin(c, "BUT HERE'S THE TWIST", 'light', 60, W / 2, 1020, t, 0.0); return
    c.alpha_composite(FOYER)
    if t < k5:
        q = eo(clamp((t - k2 - 0.1) / 1.0)); p = Pen(900, 700); p.rect([3, 3, 897, 697], (252, 250, 246), lw=4, r=24); b = 590
        p.text('INDIA NET (CRORE)', 450, 50, 36, INK); sc = 420 / 462.45
        h1 = 224.15 * sc * q; p.rect([130, b - h1, 390, b], (120, 110, 150), lw=4, r=8); p.text('224', 260, b - h1 - 34, 50, INK)
        h2 = 259.60 * sc * q; p.rect([510, b - h2, 770, b], BLUE, lw=4, r=8)
        if t >= k4:
            y = b - h2
            for name, v, col in LANG[1:]:
                hh = v * sc * eo(clamp((t - k4 - 0.1) / 0.7)); p.rect([510, y - hh, 770, y], col, lw=4); y -= hh
            p.text('462', 640, y - 34, 54, INK)
        else: p.text('260', 640, b - h2 - 34, 54, INK)
        p.text('ENDGAME', 260, b + 40, 32, INK); p.text('(ENGLISH)', 260, b + 76, 28, INK); p.text('DOOMSDAY', 640, b + 40, 32, INK); p.text('(ENGLISH' + (' + DUBS)' if t >= k4 else ')'), 640, b + 76, 28, INK)
        p.line([(70, b), (830, b)], INK, 4); pop_in(c, p.img(), W / 2, 800, t, k2, 0.3)
        if t >= k3 and t < k4: pin(c, '+₹35 CRORE IN ENGLISH', 'gold', 52, W / 2, 1235, t, k3 + 2.2)
        if t >= k4: pin(c, 'THE DUBS CAME ON TOP', 'gold', 52, W / 2, 1235, t, k4 + 0.4)
        src(c, 'Sacnilk (26 Dec 2026): English-version net, all-time list', t, k2); return
    p = clamp((t - k5 - 0.1) / 1.1); pop_in(c, donut_card(33, "OF TODAY'S SALES: HINDI", round(p, 2), 620), W / 2, 680, t, k5, 0.3)
    pin(c, 'WED 30 DEC, DAY 14', 'light', 44, W / 2, 1060, t, k5 + 0.6)
    src(c, 'Sacnilk advance booking, Day 14 (₹1.05 of ₹3.17 crore, 6:20 AM, 30 Dec 2026)', t, k5)


def s_end(c, t, cu):
    k = cu['f1']; z = k + DURS['f1'] - 0.45; c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.01 * t)); beam(c, t, 22)
    q = prog(t, k, 0.3); paste(c, banner(('A DINOSAUR', 'TAUGHT HOLLYWOOD', 'HINDI.'), 150, gold_words=('DINOSAUR', 'HINDI.')), W / 2, 560, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    paste(c, dino(520, mouth=1), 330, 1060 + 6 * math.sin(t * 4), rot=swing(t, 2, 3))
    if t >= k + 1.9: pin(c, 'THE AVENGERS STILL SPEAK IT.', 'gold', 50, W / 2, 1210, t, k + 1.9)
    if z <= t < z + 0.3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Know someone who watched it in Hindi?', t, z + 0.2)


FN = {'hook': s_hook, 'split': s_split, 'dino': s_dino, 'chain': s_chain, 'jungle': s_jungle, 'now': s_now, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    old = name in ('dino', 'chain') and not (name == 'dino' and t < cu['c2'])
    yr = None
    if old: yr = '1999' if name == 'chain' and t >= cu['c7'] else ('1994' if name == 'dino' else 'SINCE 1994')
    if name == 'jungle': yr = '2016'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.35 if old else 0)
    k = T.line_at(gt)
    if k and k != 'f1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit')); a('a2', (0.35, 'stamp')); a('a3', (0.2, 'whoosh'), (0.5, 'tick'))
    a('b1', (0.3, 'tick'), (0.6, 'tick')); a('b2', *[(0.2 + 0.2 * i, 'tick') for i in range(11)], (2.6, 'hit')); a('b3', (0.1, 'hit')); a('b4', (0.1, 'hit')); a('b5', (0.1, 'hit')); a('b6', (0.4, 'rise'), (1.4, 'hit'))
    a('c1', (0.1, 'tick')); a('c2', (0.0, 'whoosh')); a('c3', (0.2, 'stamp')); a('c4', (0.1, 'hit')); a('c5', (0.1, 'rise'), (1.1, 'hit'))
    a('c6', (0.3, 'tick'), (0.65, 'tick')); a('c7', (0.9, 'hit'), (1.7, 'hit')); a('c8', (0.1, 'rise'), (1.2, 'hit'))
    a('d1', (0.3, 'tick')); a('d2', (0.1, 'rise'), (1.3, 'hit')); a('d3', *[(0.3 + 0.15 * i, 'tick') for i in range(10)], (1.9, 'hit'))
    a('e1', (0.0, 'tick')); a('e2', (0.1, 'rise')); a('e3', (2.2, 'hit')); a('e4', (0.1, 'whoosh'), (0.5, 'hit')); a('e5', (0.1, 'rise'), (1.2, 'hit'))
    a('f1', (0.0, 'hit'), (DURS['f1'] - 0.45, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=61, drop=S_['f1'] - 0.45)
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
