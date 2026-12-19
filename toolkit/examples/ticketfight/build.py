"""Avengers vs 450 Kerala cinemas (19 Dec 2026, 1:30 PM): how one cinema ticket is cut up, why the cut moves every week,
and a fight that came down to about ten rupees. Illustrated style, ~110 s. No characters, masks or logos.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/ticketfight'
LINES = json.load(open('/home/claude/tts/ticketfight.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('kerala', ['b1', 'b2', 'b3']), ('fight', ['b4', 'b5', 'b6', 'b7', 'b8']),
          ('ticket', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']), ('weeks', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']),
          ('y2009', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']), ('crowd', ['f1', 'f2', 'f3']), ('deal', ['g1', 'g2', 'g3', 'g4']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Avengers almost missed 450 cinemas. Over one slice of your ticket.', 'b3': 'But about 450 single-screen cinemas are holding back.',
            'b5': 'Owners say it wants 55% of sales in week one.', 'b6': 'And 55% again, in week two.', 'b7': 'For week two, they offered 50%.',
            'c1': '55% of what? Follow one ticket.', 'c2': 'Say you pay ₹250.', 'c3': 'First, GST takes about ₹38.', 'c5': "The film's side takes about ₹117.", 'c6': 'The cinema keeps about ₹95.',
            'd4': 'By week three, the cinema keeps 65%.', 'd6': '₹32 more for the cinema.', 'e1': 'And India has fought over this before. In 2009.', 'e5': '50% in week one, down to 30% by week four.',
            'f2': "On day two, Avengers' own collections fell 45%.", 'g1': 'Back to Kerala. On 9 December, both sides sat down.', 'g4': 'And week two? Variety India says they met at 52.5%.'})
BLUE, ORANGE, LILAC, MAROON = (58, 78, 160), (236, 150, 56), (196, 208, 250), (128, 72, 124)
BIG = (980, 620); HALL_DK = cinema_hall(BIG, glow=(30, 34, 58), seed=73)
KER = kerala_world(); KER_F = kerala_world(lines=('AVENGERS', 'SOON?')); KER_G = kerala_world(lines=('AVENGERS', 'OPEN')); KER_OK = kerala_world(lines=('AVENGERS', 'NOW SHOWING')); PLEX = cinema_world(sign='PLEX', lines=('AVENGERS: DOOMSDAY', 'BOOKING OPEN'))
BOX = box_office_world(); OLD = cinema_world(sign='PLEX', lines=('NO NEW', 'HINDI FILMS'), night=False); OLD0 = cinema_world(sign='PLEX', lines=('THIS WEEK:', 'HINDI FILMS'), night=False); STAGE = stage(spot=1.0)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s if not s.startswith('Our') else s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def crowd(c, t, n=7, speed=26, h=320, dy=44, x0=-60):
    for i in range(n): on_ground(c, person(('man', 'woman', 'office', 'elder')[i % 4], COLS[i % 6], i, h), x0 + i * 1240 / n + (t * speed) % (1240 / n), dy=dy + walk_y(t + i * 0.3))
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))
def beam(c, t, a=20):
    k = 6 * math.sin(t * 9); overlay(c, lambda d, lay: d.polygon([(W / 2, 1990), (80, 930), (1000, 930)], fill=(255, 246, 214, int(a + k))))
def film_side(c, x, t, dy=40, h=400, lab='FILM SIDE', ly=None): on_ground(c, person('office', BLUE, 1, h), x, dy=dy + walk_y(t, 1.2)); paste(c, pill(lab, 'dark', 34), x, ly or GROUND + dy - h - 12)
def owner(c, x, t, dy=40, h=400, lab='CINEMA', ly=None): on_ground(c, person('man', ORANGE, 0, h), x, dy=dy + walk_y(t + .4, 1.2)); paste(c, pill(lab, 'gold', 34), x, ly or GROUND + dy - h - 12)


@functools.lru_cache(maxsize=16)
def terms(a1, a2, b1, b2):
    """Week 1 and week 2: what each side wanted as the film side's share."""
    p = Pen(940, 560); p.rect([3, 3, 937, 557], (252, 250, 246), lw=4, r=24); p.text("THE FILM SIDE'S SHARE", 470, 46, 36, INK)
    p.rect([250, 84, 580, 150], BLUE, lw=3, r=10); p.text('JIOSTAR WANTS', 415, 117, 34); p.rect([594, 84, 924, 150], ORANGE, lw=3, r=10); p.text('OWNERS OFFER', 759, 117, 34, INK)
    for j, (lab, va, vb) in enumerate((('WEEK 1', a1, b1), ('WEEK 2', a2, b2))):
        y = 256 + j * 190; p.text(lab, 130, y, 46, INK)
        for x, v, cl in ((415, va, BLUE), (759, vb, (196, 108, 20))):
            if v: t = text_img(f'{v}%', 'anton', 130 * 2, cl); p.im.alpha_composite(t, (int(x * 2 - t.width / 2), int(y * 2 - t.height / 2)))
        if j == 0: p.line([(40, 352), (900, 352)], (206, 200, 190), 4)
    return p.img()


@functools.lru_cache(maxsize=96)
def mini_grid(n):
    im = Image.new('RGBA', (960, 560), (0, 0, 0, 0)); p = Pen(60, 48)
    p.poly([(3, 22), (14, 5), (46, 5), (57, 22)], TERRA, lw=2.5); p.rect([8, 20, 52, 45], (246, 232, 204), lw=2.5); p.rect([22, 28, 38, 45], (150, 156, 168), lw=2); a = p.img()
    for i in range(min(45, n)): im.alpha_composite(a.resize((90, 72), Image.LANCZOS), (6 + (i % 9) * 106, 6 + (i // 9) * 106))
    return im


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4)); z = 2.75; ask = cu['a2']
    paste(c, film_card('night', 980, 620, ('AVENGERS', 'vs 450 CINEMAS'), ('vs 450 CINEMAS',), 250), W / 2 + sh, 620, scale=(1.0 + 0.010 * t) * hit_scale(t, 0, 0.3)); beam(c, t, 22)
    q = 0.16 + 0.84 * back(prog(t, z, 0.5)); pulse = 1 + 0.02 * math.sin(t * 6)
    sx, sy = torn_ticket(c, W / 2 - 10, 1232 + 6 * math.sin(t * 2.6), out=q, gap=26, rot=0, scale=1.04 * pulse, lift=62)
    if t >= ask: pop_in(c, text_img('?', 'anton', 120, INK), sx, sy, t, ask, 0.3); pin(c, 'HOW BIG WAS THE SLICE?', 'red', 52, W / 2, 952, t, ask + 0.15)
    else: pin(c, 'ONE SLICE OF YOUR TICKET', 'gold', 50, W / 2, 952, t, z + 0.15)


def s_kerala(c, t, cu):
    k2, k3 = cu['b2'], cu['b3']
    if t < k2:
        c.alpha_composite(view(KER, x=210 * eio(t / 1.5))); paste(c, shutter(1.0), 750 - 210 * eio(t / 1.5), 1200); pin(c, 'KERALA, EARLY DECEMBER', 'light', 52, W / 2, 420, t, 0.05); return
    if t < k3:
        c.alpha_composite(view(PLEX, x=210 + 10 * (t - k2))); crowd(c, t)
        for k in range(8): paste(c, movie_ticket('AVENGERS', '₹', 'BOOKED', 170, LILAC), 90 + (k * 397) % 900, 260 + ((t * 420 + k * 151) % 1100), rot=(k * 37 + t * 60) % 360, alpha=0.9)
        pin(c, 'MULTIPLEXES: ON SALE', 'light', 56, W / 2, 470, t, k2 + 0.3); src(c, 'Onmanorama (9 Dec 2026); South Matters (11 Dec 2026)', t, k2); return
    u = t - k3
    if u < 2.15:
        c.alpha_composite(view(KER, x=210)); paste(c, shutter(1.0), W / 2, 1200); grid = int(45 * clamp((u - 0.2) / 1.5)); overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(20, 22, 40, 222)))
        paste(c, mini_grid(grid), W / 2, 720); paste(c, text_img(f'{grid * 10}', 'anton', 190, GOLD), W / 2, 1110, scale=hit_scale(t, k3 + 1.75, 0.3)); pin(c, 'SINGLE-SCREEN CINEMAS', 'light', 46, W / 2, 1265, t, k3 + 0.3)
    else:
        c.alpha_composite(view(KER, x=210)); paste(c, shutter(1.0), W / 2, 1200); fstamp(c, 'BOOKINGS ON HOLD', W / 2, 560, t, k3 + 2.3, 120)
        on_ground(c, person('woman', (196, 62, 92), 0, 340), 170, dy=44); on_ground(c, person('man', (46, 124, 84), 1, 350), 920, dy=44)
    src(c, 'Onmanorama (9 Dec 2026); Deccan Chronicle (10 Dec 2026)', t, k3)


def s_fight(c, t, cu):
    c.alpha_composite(view(KER_F, x=210)); paste(c, shutter(1.0), W / 2, 1200); overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(250, 240, 220, 70)))
    k5, k6, k7, k8 = cu['b5'], cu['b6'], cu['b7'], cu['b8']; tug = 10 * math.sin(t * 5) if k6 <= t < k8 else 0
    xf = 230 - 260 * (1 - eo(t / 0.5)); film_side(c, xf + tug, t, dy=46, h=430, lab='DISTRIBUTOR'); owner(c, 850 + tug, t, dy=46, h=430, lab='CINEMA OWNERS')
    if t < k5: pin(c, 'JIOSTAR', 'dark', 96, W / 2, 400, t, 0.75); pin(c, "AVENGERS' DISTRIBUTOR IN INDIA", 'light', 42, W / 2, 535, t, 1.15); return
    if t < k8:
        q = prog(t, k5, 0.35); on = t >= k7 + 0.05
        paste(c, terms(55 if t >= k5 + 1.2 else 0, 55 if t >= k6 + 0.3 else 0, 55 if on else 0, 50 if t >= k7 + 0.75 else 0), W / 2, 560, scale=(0.6 + 0.4 * back(q)) * (1 + 0.06 * (hit_scale(t, k6 + 0.3) - 1) * 4), alpha=eo(q * 1.5))
        src(c, "Onmanorama, citing owners (9 Dec 2026); South Matters (11 Dec 2026)", t, k5); return
    pop_in(c, speech("Same terms as / Avengers: Endgame", 820, 76), W / 2 - 30, 600, t, k8 + 0.15); pin(c, 'SOURCES AT JIOSTAR', 'dark', 44, W / 2, 400, t, k8); src(c, 'India News Plus (8 Dec 2026). No on-record JioStar statement found', t, k8)


def s_ticket(c, t, cu):
    c.alpha_composite(view(BOX, x=210)); k2, k3, k4, k5, k6, k7 = (cu[f'c{i}'] for i in range(2, 8)); y = 640
    if t < k3:
        q = prog(t, 0.0, 0.4); paste(c, movie_ticket('AVENGERS', '₹250' if t >= k2 else '₹', '1 TICKET', 820, LILAC), W / 2, y - 400 * (1 - eo(q)), rot=swing(t, 2.5), scale=hit_scale(t, k2 + 0.6, 0.3))
        owner(c, 830, t); on_ground(c, person('woman', (196, 62, 92), 0, 400), 250, dy=40 + walk_y(t))
        if t >= k2: pin(c, '"UP TO ₹250": THE CINEMAS\' OWN FIGURE', 'light', 38, W / 2, 890, t, k2 + 0.7); src(c, "owners' body president, Onmanorama (9 Dec 2026)", t, k2)
        else: pin(c, '55% OF WHAT?', 'red', 66, W / 2, 470, t, 0.05)
        return
    g, f_, n_ = ('GST', '₹38', 38.1, (186, 182, 196)), ('FILM SIDE', '₹117', 116.5, BLUE), ('CINEMA', '₹95', 95.3, ORANGE)
    if t < k4 + 0.45:
        a = round(eo((t - k3 - 0.15) / 0.6), 2); paste(c, split_note((g, ("WHAT'S LEFT", '₹212', 211.9, LILAC)), a, 900, 240, 34), W / 2, y + 30)
        pin(c, 'GST: 18%', 'light', 46, 215, 452, t, k3 + 0.6)
        if t >= k4: x = 610; d_ = prog(t, k4, 0.45); overlay(c, lambda d, lay: [d.line([(x, 470 + i * 34), (x, 470 + i * 34 + 20)], fill=RED + (255,), width=9) for i in range(int(9 * d_))])
    else:
        a = round(eo((t - k4 - 0.45) / 0.5), 2); fv = '₹117' if t >= k5 + 0.9 else '?'; nv = '₹95' if t >= k6 + 0.7 else '?'
        paste(c, split_note((g, (f_[0], fv, f_[2], f_[3]), (n_[0], nv, n_[2], n_[3])), a, 880, 240, 30), W / 2, y + 30, scale=1 + 0.10 * (hit_scale(t, k5 + 0.9) + hit_scale(t, k6 + 0.7) - 2))
    if t >= k4: src(c, 'Our maths: ₹250 with 18% GST inside, then 55 / 45 (week 1). Before any local tax', t, k4)
    else: src(c, 'GST on tickets above ₹100: 18% (The Hans India, 4 Sep 2025)', t, k3)
    if t >= k5 + 0.9: coin_flow(c, [(420, 800), (330, 880), (240, 975)], t, n=4, size=52)
    if t >= k6 + 0.7: coin_flow(c, [(790, 800), (700, 880), (600, 975)], t, n=4, size=52)
    film_side(c, 240, t); owner(c, 600, t)
    if t >= k7:
        for i, (s, dt) in enumerate((('RENT', 0.9), ('STAFF', 1.3), ('POWER', 1.8))):
            u = (t * 1.1 + i * .33) % 1; y_ = 1060 + i * 100
            if t >= k7 + dt: paste(c, coin_face(48), 690 + 90 * u, 1160 + (y_ - 1160) * u, alpha=0.95)
            pin(c, s, 'red', 46, 890, y_, t, k7 + dt)


def s_weeks(c, t, cu):
    c.alpha_composite(HALL_DK); k2, k3, k4, k5, k6 = (cu[f'd{i}'] for i in range(2, 7))
    if t < k5:
        scr = film_card('night', 980, 620, ('THE CUT', 'MOVES WEEKLY') if t < k2 else (' ',), ('MOVES WEEKLY',), 190); paste(c, scr, W / 2, 620)
        if t < k2:
            f = 50 + 14 * math.sin(t * 2.6); paste(c, share_bar(round(f), 'YOUR TICKET, AFTER TAX', nums=False), W / 2, 1150, scale=1.0); return
        wk = 1 if t < k4 else (2 if t < k4 + 0.95 else 3); tgt = {1: 50, 2: 45, 3: 35}; pv = {1: 50, 2: 50, 3: 45}[wk]; z0 = {1: k3, 2: k4, 3: k4 + 0.95}[wk]
        f = round(pv + (tgt[wk] - pv) * eo((t - z0) / 0.4))
        pin(c, 'BIG MULTIPLEX CHAINS', 'light', 54, W / 2, 400, t, k3)
        if t < k3: pop_in(c, mini_plex(), W / 2, 660, t, k2 + 0.2, rot=0)
        else: pop_in(c, share_bar(f, f'WEEK {wk}', 920, 330), W / 2, 660, t, k3, extra=hit_scale(t, z0, 0.3) if wk > 1 else 1)
        for i in range(3):
            if t >= k3: paste(c, pill(f'WEEK {i + 1}', 'gold' if i + 1 == wk else 'dark', 44), 250 + i * 290, 1060)
        if t >= k3: src(c, 'Variety India (12 Dec 2026): reported terms for national chains', t, k3)
        return
    for i, (wk, v, x) in enumerate(((1, '₹106', 285), (3, '₹138', 795))):
        pop_in(c, calendar_mini(wk), x, 470, t, k5 + 0.05 + i * 0.35); pop_in(c, movie_ticket('AVENGERS', '₹250', 'SAME SEAT', 440, LILAC), x, 730, t, k5 + 0.15 + i * 0.35, rot=swing(t + i, 2))
        if t >= k6 - 0.15: pin(c, 'CINEMA KEEPS', 'light', 36, x, 900, t, k6 - 0.1); pop_in(c, text_img(v, 'anton', 140, GOLD if i else WHITE), x, 1010, t, k6 + 0.1 + i * 0.2)
    if t >= k6 + 0.55: pop_in(c, banner(('+₹32',), 160, gold_words=('+₹32',)), W / 2, 1245, t, k6 + 0.55, extra=hit_scale(t, k6 + 0.6, 0.3))
    src(c, "Our maths: ₹250 less 18% GST; 50% (week 1) vs 65% (week 3), per Variety India", t, k6)


@functools.lru_cache(maxsize=4)
def calendar_mini(wk): return calendar_page('WEEK', str(wk), 260, BLUE if wk == 1 else (196, 108, 20)).crop((0, 0, 260, 190))
@functools.lru_cache(maxsize=1)
def mini_plex(): im = cinema_world(sign='PLEX', lines=('BIG MULTIPLEX', 'CHAINS'), night=True).crop((230, 310, 1270, 1400)); return im.resize((520, 545), Image.LANCZOS)


def s_2009(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'e{i}'] for i in range(2, 7)); S1 = 'Bollywood Hungama (5 Jun 2009)'
    if t < k4:
        c.alpha_composite(view(OLD if t >= k3 else OLD0, x=210 + 5 * t)); tug = 20 * math.sin(t * 5) if t < k2 else 0
        on_ground(c, person('office', BLUE, 1, 410), 210 + tug, dy=40); on_ground(c, person('man', ORANGE, 0, 410), 870 + tug, dy=40); paste(c, pill('PRODUCERS', 'dark', 38), 210 + tug, 965); paste(c, pill('MULTIPLEXES', 'gold', 38), 870 + tug, 965)
        if t < k2: paste(c, film_reel(210, int(t * 160) % 360 // 6 * 6), W / 2 + tug * 1.5, 1180)
        else:
            q = eo((t - k2 - 0.2) / 0.8); paste(c, film_reel(210, int(360 - q * 330) // 6 * 6), W / 2 - 190 * q, 1200); pop_in(c, padlock(210), 640, 1190, t, k2 + 1.5); fstamp(c, 'NO NEW FILMS', W / 2, 815, t, k2 + 2.0, 130) if t < k3 else None
        if t >= k3:
            for i in range(2): pop_in(c, calendar_page('MONTH', str(i + 1), 300, crossed=int(35 * clamp((t - k3 - 0.15 - i * 0.45) / 0.5))), 350 + i * 380, 500, t, k3 + i * 0.35)
        src(c, S1, t, 0.3); return
    c.alpha_composite(view(STAGE)); sh = 0 if t < k5 else (1 if t < k5 + 1.0 else 2 if t < k5 + 1.5 else 3 if t < k5 + 1.9 else 4); cy = 820
    if t < k6:
        p = prog(t, k4, 0.4); paste(c, stairs(shown=sh), W / 2, cy + 120 * (1 - eo(p)), alpha=eo(p * 2)); i = max(0, sh - 1); x, y = step_xy(i, W / 2, cy); u = prog(t, {0: k4, 1: k5, 2: k5 + 1.0, 3: k5 + 1.5, 4: k5 + 1.9}[sh], 0.35)
        if i and u < 1: xo, yo = step_xy(i - 1, W / 2, cy); x = xo + (x - xo) * u; y = yo + (y - yo) * u ** 2 - 60 * math.sin(math.pi * u)
        paste(c, film_reel(130, int(t * 200) % 360 // 6 * 6), x, y - 62); pin(c, "THE FILM SIDE'S SHARE", 'light', 48, W / 2, 400, t, k4 + 0.2); src(c, S1 + ': the basic split, before bonuses', t, k4); return
    paste(c, stairs((52.5, 45, 37.5, 30), 4, col=(196, 108, 20)), W / 2, cy); pin(c, 'BIG HINDI FILMS, TODAY', 'gold', 54, W / 2, 400, t, k6)
    pin(c, 'WEEK 4 ON: OFTEN 30% OR LESS', 'light', 38, W / 2, 1180, t, k6 + 0.4); src(c, 'Sacnilk (5 Dec 2026), usual terms', t, k6)


def s_crowd(c, t, cu):
    k2, k3 = cu['f2'], cu['f3']
    if t < k2:
        c.alpha_composite(HALL_DK); overlay(c, lambda d, lay: d.rectangle([0, 960, W, H], fill=(34, 26, 40, 255))); q = eio((t - 1.1) / 2.2); wk = min(3, 1 + int(q * 2.99)); sh = round(50 + 15 * q)
        paste(c, film_card('night', 980, 620, ('CINEMA KEEPS', f'{sh}%'), (f'{sh}%',), 190), W / 2, 620); paste(c, pill(f'WEEK {wk}', 'light', 54), W / 2, 322)
        paste(c, seat_rows(int(58 - 44 * q), 900), W / 2, 1215); pin(c, 'SHARE UP, CROWD DOWN', 'red', 50, W / 2, 940, t, 2.2); return
    if t < k3:
        c.alpha_composite(STAGE); p = clamp((t - k2 - 0.1) / 1.6); pop_in(c, bars_card((126.5, 69.2), ('DAY 1 (THU)', 'DAY 2 (FRI)'), round(p, 2), 860, (BLUE, (196, 62, 52)), ' cr'), W / 2, 700, t, k2, 0.3)
        pin(c, 'AVENGERS, INDIA, NET ₹ CRORE', 'light', 46, W / 2, 360, t, k2 + 0.1); fstamp(c, '-45%', 760, 560, t, k2 + 2.6, 170); on_ground(c, popcorn_tub(230), W / 2, dy=-40)
        src(c, 'Sacnilk tracker, via Business Today (19 Dec 2026)', t, k2); return
    c.alpha_composite(HALL_DK); paste(c, film_card('night', 980, 620, ('WEEK 1 + 2:', 'WORTH A FIGHT'), ('WORTH A FIGHT',), 200), W / 2, 620, scale=1 + 0.01 * (t - k3)); tug = 26 * math.sin(t * 5)
    on_ground(c, person('office', BLUE, 1, 400), 220 + tug, dy=30); on_ground(c, person('man', ORANGE, 0, 400), 860 + tug, dy=30); paste(c, movie_ticket('WEEK 2', '₹', 'WHOSE?', 420, LILAC), W / 2 + tug, 1200, rot=swing(t, 5, 8))


def s_deal(c, t, cu):
    k2, k3, k4 = cu['g2'], cu['g3'], cu['g4']
    if t < k3:
        c.alpha_composite(view(KER_F, x=210)); up = eio((t - k2 - 0.9) / 0.8); paste(c, shutter(round(1 - up, 2)), W / 2, 1200)
        film_side(c, 200, t, dy=46, h=430, lab='DISTRIBUTOR'); owner(c, 880, t, dy=46, h=430, lab='CINEMA OWNERS')
        pop_in(c, calendar_page('DEC 2026', '9' if t < k2 + 0.1 else '11', 380), W / 2, 560, t, 1.0, extra=hit_scale(t, k2 + 0.1), rot=swing(t, 2)); fstamp(c, 'CLEARED', W / 2, 600, t, k2 + 1.0, 130, (36, 130, 80)); src(c, 'South Matters; NewsBytes (11 Dec 2026)', t, 0.4); return
    if t < k4:
        c.alpha_composite(view(KER_OK, x=210)); crowd(c, t, 8, 40, 330)
        for k in range(8): paste(c, movie_ticket('AVENGERS', '₹', 'BOOKED', 160, LILAC), 90 + (k * 397) % 900, 260 + ((t * 420 + k * 151) % 900), rot=(k * 37 + t * 60) % 360, alpha=0.85)
        pop_in(c, banner(("KERALA'S BIGGEST", 'HOLLYWOOD OPENING'), 120, gold_words=('BIGGEST',)), W / 2, 480, t, k3 + 0.3); pin(c, 'ABOUT ₹9.5 CRORE ON DAY 1 (EARLY ESTIMATE)', 'light', 36, W / 2, 650, t, k3 + 1.0); src(c, 'Sacnilk (18 Dec 2026)', t, k3); return
    c.alpha_composite(view(KER_G, x=210)); overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(250, 240, 220, 80))); film_side(c, 860, t, dy=46, h=430, lab='DISTRIBUTOR'); owner(c, 220, t, dy=46, h=430, lab='CINEMA OWNERS')
    z = k4 + 2.0; q = prog(t, z, 0.5); m = None if t < k4 + 0.8 else round(51.2 + 2.6 * math.sin((t - k4) * 5) * (1 - q) + (52.5 - 51.2) * q, 1); m = 52.5 if q >= 1 else m
    pop_in(c, number_line(min(55, max(50, m)) if m else None, 50, 55), W / 2, 580, t, k4, extra=hit_scale(t, z + 0.5)); src(c, 'Variety India (12 Dec 2026). Terms not officially published', t, k4)


@functools.lru_cache(maxsize=4)
def slice_card(s, w, h, col=(255, 204, 70), size=300):
    p = Pen(w, h); k = h * 0.07; p.poly([(k + 4, 4), (w - 4, 4), (w - k - 4, h - 4), (4, h - 4)], col, lw=6); t = text_img(s, 'anton', size * 2, INK); p.im.alpha_composite(t, (int(w - t.width / 2), int(h - t.height / 2))); return p.img()


def s_end(c, t, cu):
    kick = cu['i2']
    if t < kick:
        c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); paste(c, film_card('night', 980, 620, ('AVENGERS', 'vs 450 CINEMAS'), ('vs 450 CINEMAS',), 250), W / 2, 620, scale=hit_scale(t, 0, 0.3)); beam(c, t, 22)
        sx, sy = torn_ticket(c, W / 2 - 10, 1232, out=1, gap=26, scale=1.04 + 0.02 * math.sin(t * 6), lift=62); paste(c, text_img('?', 'anton', 120, INK), sx, sy); return
    c.alpha_composite(HALL_DK); overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(14, 14, 24, 120))); z = kick + DURS['i2'] - 0.62; q = prog(t, kick, 0.3); s = eo((t - z) / 0.22)
    paste(c, banner(('ABOUT ₹10', 'A TICKET.'), 150, gold_words=('₹10',)), W / 2, 450, scale=1.5 - 0.5 * eo(q), alpha=eo(q * 2)); g = 120 * s
    if t < z: src_pill(c, 'Our maths: 5% of ₹212 (a ₹250 ticket less GST)', alpha=eo(q), y=1415); paste(c, slice_card('₹10', 700, 420), W / 2, 900, scale=0.6 + 0.4 * back(q), alpha=eo(q * 2), rot=swing(t, 1.5, 5)); return
    paste(c, slice_card('₹5', 380, 360, (150, 170, 240), 230), W / 2 - 110 - g, 872, rot=5 * s); paste(c, slice_card('₹5', 380, 360, (255, 190, 90), 230), W / 2 + 110 + g, 872, rot=-5 * s)
    paste(c, text_img('SPLIT.', 'anton', 210, GOLD), W / 2, 1172, scale=1.5 - 0.5 * eo(prog(t, z, 0.25)), alpha=eo(prog(t, z, 0.2) * 2))
    if t < z + 0.3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Opening weekend or week 3: when do you go?', t, z + 0.2)


FN = {'hook': s_hook, 'kerala': s_kerala, 'fight': s_fight, 'ticket': s_ticket, 'weeks': s_weeks, 'y2009': s_2009, 'crowd': s_crowd, 'deal': s_deal, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu); old = name == 'y2009' and t < cu['e6']
    c = scene_frame(c, gt, T.total, year='2009' if old else ('2026' if name == 'y2009' else None), sepia_amt=0.6 if old else 0)
    k = T.line_at(gt)
    if k and k not in ('i1', 'i2'): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit'), (2.75, 'stamp')); a('a2', (0.0, 'hit'), (0.2, 'tick')); a('b1', (0.05, 'tick')); a('b2', (0.0, 'whoosh'), (0.3, 'tick')); a('b3', *[(0.25 + 0.17 * i, 'tick') for i in range(9)], (1.75, 'hit'), (2.3, 'stamp'))
    a('b4', (0.75, 'hit'), (1.15, 'tick')); a('b5', (1.2, 'hit')); a('b6', (0.3, 'hit')); a('b7', (0.05, 'tick'), (0.75, 'hit')); a('b8', (0.15, 'tick'))
    a('c1', (0.05, 'hit')); a('c2', (0.6, 'hit'), (0.7, 'tick')); a('c3', (0.15, 'whoosh'), (0.6, 'tick')); a('c4', (0.0, 'tick'), (0.2, 'tick'), (0.45, 'stamp')); a('c5', (0.9, 'hit')); a('c6', (0.7, 'hit')); a('c7', (0.9, 'tick'), (1.3, 'tick'), (1.8, 'tick'))
    a('d1', (0.0, 'hit')); a('d2', (0.2, 'tick')); a('d3', (0.0, 'hit')); a('d4', (0.0, 'tick'), (0.95, 'hit')); a('d5', (0.05, 'tick'), (0.4, 'tick')); a('d6', (0.1, 'tick'), (0.3, 'tick'), (0.55, 'hit'))
    a('e1', (0.0, 'hit')); a('e2', (1.5, 'tick'), (2.0, 'stamp')); a('e3', (0.0, 'tick'), (0.35, 'tick')); a('e4', (0.1, 'whoosh')); a('e5', (0.0, 'hit'), (1.0, 'hit'), (1.5, 'hit'), (1.9, 'hit')); a('e6', (0.0, 'whoosh'))
    a('f1', (0.0, 'tick'), (1.1, 'rise'), (2.2, 'tick')); a('f2', (0.1, 'tick'), (2.6, 'stamp')); a('f3', (0.0, 'hit')); a('g1', (1.0, 'tick')); a('g2', (0.1, 'tick'), (1.0, 'stamp')); a('g3', (0.3, 'hit'), (1.0, 'tick')); a('g4', (0.8, 'rise'), (2.5, 'hit'))
    a('i1', (0.0, 'hit')); a('i2', (0.0, 'hit'), (DURS['i2'] - 0.62, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=57, drop=S_['i2'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':  # middle and end of every voice line, one sheet per pair of scenes
        for n, ks in SCENES:
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            sheet('cue_' + n, [x for k in ks for x in (T.start[k] + DURS[k] * 0.45, T.start[k] + DURS[k] - 0.05)])
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
