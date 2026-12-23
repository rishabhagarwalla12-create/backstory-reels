"""Shah Rukh Khan's King (23 Dec 2026, 7 PM, the eve of release): why many single screens weren't allowed to sell tickets,
who decides when a cinema can sell (the distributor's terms), the reported ask, the demand, Pathaan's reopened single screens,
and the 2012 Competition Commission case. Illustrated style, ~100 s. No likeness of any actor, no posters or logos.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/king'
LINES = json.load(open('/home/claude/tts/king.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('desai', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']), ('terms', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('ask', ['d1', 'd2', 'd3', 'd4']), ('demand', ['e1', 'e2', 'e3', 'e4']), ('pathaan', ['f1', 'f2', 'f3']),
          ('y2012', ['g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7']), ('now', ['h1', 'h2', 'h3']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'e2': 'By Tuesday night, over ₹50 crore in tickets.', 'e3': 'Nearly 15 lakh seats, in 42,000 shows.', 'e4': '₹22 crore for opening day alone.',
            'f2': 'In 2023, 25 shut single screens were set to reopen.', 'd3': 'Six of every 7 screens in a multiplex.'})
BLUE, ORANGE, LILAC, GREEN = (58, 78, 160), (236, 150, 56), (196, 208, 250), (36, 130, 80)
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
KER = kerala_world(lines=('KING', 'BOOKING?')); KER_W = kerala_world(lines=('KING', 'OPENS THU')); KER_OK = kerala_world(lines=('KING', 'BOOKING OPEN'))
KER_AV = kerala_world(lines=('AVENGERS', 'ON HOLD')); KER_OLD = kerala_world(sign='CLOSED', lines=('', ''))
PLEX = cinema_world(sign='PLEX', lines=('KING', 'BOOKING OPEN')); BOX = box_office_world()
HALL_DK = cinema_hall((980, 620), glow=(30, 34, 58), seed=73); OLD = cinema_world(sign='CINEMA', lines=('DIWALI', '2012'), night=True)
CCI = city_world(label='COMPETITION COMMISSION'); STAGE = stage(spot=1.0)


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
def queue(c, t, n=5, x0=120, gap=150, h=300, dy=46):
    for i in range(n): on_ground(c, person(('woman', 'man', 'elder', 'office', 'man')[i % 5], COLS[(i + 2) % 6], i + 1, h), x0 + i * gap if x0 + i * gap < 330 or x0 + i * gap > 760 else x0 + i * gap + 0, dy=dy + walk_y(t * 0.4 + i * 0.3, 1.0, 2))
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))
def film_side(c, x, t, dy=40, h=400, lab='DISTRIBUTOR', ly=None): on_ground(c, person('office', BLUE, 1, h), x, dy=dy + walk_y(t, 1.2)); paste(c, pill(lab, 'dark', 34), x, ly or GROUND + dy - h - 12)
def owner(c, x, t, dy=40, h=400, lab='CINEMA', ly=None, shake=0): on_ground(c, person('man', ORANGE, 0, h), x + shake, dy=dy + walk_y(t + .4, 1.2)); paste(c, pill(lab, 'gold', 34), x + shake, ly or GROUND + dy - h - 12)
def dim(c, a=150, col=(16, 16, 28)): overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=col + (a,)))


@functools.lru_cache(maxsize=64)
def mini_grid(n, lit):
    im = Image.new('RGBA', (960, 660), (0, 0, 0, 0))
    for i in range(min(25, n)):
        p = Pen(60, 48); on = i < lit
        p.poly([(3, 22), (14, 5), (46, 5), (57, 22)], TERRA if on else (120, 110, 104), lw=2.5); p.rect([8, 20, 52, 45], (246, 232, 204) if on else (150, 146, 140), lw=2.5)
        p.rect([22, 28, 38, 45], (255, 214, 110) if on else (90, 92, 100), lw=2); im.alpha_composite(p.img().resize((150, 120), Image.LANCZOS), (6 + (i % 5) * 190, 6 + (i // 5) * 130))
    return im


@functools.lru_cache(maxsize=64)
def screen_row(n, gold, w=112):
    im = Image.new('RGBA', (n * (w + 14), int(w * 0.8)), (0, 0, 0, 0))
    for i in range(n): im.alpha_composite(mini_screen(GOLD if i < gold else (120, 124, 136), w), (i * (w + 14), 0))
    return im


@functools.lru_cache(maxsize=8)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 40, WHITE); return p.img()


@functools.lru_cache(maxsize=4)
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    ask = cu['a2']; c.alpha_composite(view(KER, x=210, zoom=1.0 + 0.01 * t)); paste(c, shutter(1.0), W / 2, 1200)
    queue(c, t, 3, 110, 120, 300); on_ground(c, person('woman', (196, 62, 92), 2, 300), 960, dy=46)
    sh = math.sin(t * 34) * 9 * (1 - prog(t, 0, 0.5)) + 2.5 * math.sin(t * 7)
    paste(c, padlock(190), W / 2 + sh, 1230, rot=swing(t, 4, 6))
    paste(c, movie_ticket('KING', '₹', 'NOT ON SALE', 300, LILAC), 800, 1070, rot=-12 + swing(t, 5, 3))
    if t < ask: paste(c, banner(('TICKETS', 'LOCKED'), 170, gold_words=('LOCKED',)), W / 2, 445, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
    else:
        paste(c, banner(('TICKETS', 'LOCKED'), 130, gold_words=('LOCKED',)), W / 2, 400, alpha=0.95)
        pin(c, 'WHO DECIDES WHEN YOUR CINEMA CAN SELL?', 'red', 40, W / 2, 640, t, ask + 0.1)
    if t >= 2.0: pin(c, 'KING OPENS THU 24 DEC', 'light', 40, W / 2, 1490 - 80, t, 2.0) if t < ask else None


def s_desai(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'b{i}'] for i in range(2, 7))
    if t < k3:
        c.alpha_composite(view(KER_W, x=210 - 60 * eio(t / 2))); paste(c, shutter(1.0), W / 2 + 60 * eio(t / 2) - 60, 1200)
        shake = 6 * math.sin(t * 22) if t < 2.4 else 0; owner(c, 300, t, dy=46, h=380, lab='MANOJ DESAI', shake=shake)
        pin(c, 'MUMBAI, MONDAY 21 DEC', 'light', 50, W / 2, 420, t, 0.05)
        if t >= k2: pin(c, 'MARATHA MANDIR, A SINGLE SCREEN', 'gold', 40, W / 2, 520, t, k2 + 0.2)
        if t >= 0.9: pop_in(c, text_img('!', 'anton', 140, RED), 300 + shake, 760, t, 0.9)
        src(c, 'Bollywood Hungama (22 Dec 2026), from a FilmiFever interview', t, 0.4); return
    if t < k4:
        c.alpha_composite(view(PLEX, x=210 + 10 * (t - k3))); crowd(c, t)
        for k in range(8): paste(c, movie_ticket('KING', '₹', 'BOOKED', 170, LILAC), 90 + (k * 397) % 900, 260 + ((t * 420 + k * 151) % 1100), rot=(k * 37 + t * 60) % 360, alpha=0.9)
        pin(c, 'APPS + MULTIPLEXES', 'light', 56, W / 2, 440, t, k3 + 0.2); pin(c, 'ON SALE SINCE THU 17 DEC, 9 PM', 'gold', 42, W / 2, 545, t, k3 + 0.9)
        src(c, 'Sacnilk (17 Dec 2026)', t, k3); return
    c.alpha_composite(view(KER_W, x=210)); paste(c, shutter(1.0), W / 2, 1200)
    if t < k5:
        owner(c, 300, t, dy=46, h=380, lab='MANOJ DESAI'); fstamp(c, 'STILL SHUT', W / 2, 560, t, k4 + 0.5, 130); return
    if t < k6:
        owner(c, 230, t, dy=46, h=380, lab='MANOJ DESAI')
        pop_in(c, quote_card(('"Single-screen cinemas', 'have not been allowed', 'to commence bookings"'), 820, 52), W / 2 + 40, 560, t, k5 + 0.1)
        src(c, 'Manoj Desai to FilmiFever, via Bollywood Hungama (22 Dec 2026)', t, k5); return
    u = t - k6
    for i in range(4): on_ground(c, person(('woman', 'man', 'elder', 'office')[i], COLS[i], i, 310), 540 + i * 150 - u * 120, dy=46 + walk_y(t + i * .3))
    owner(c, 230, t, dy=46, h=380, lab='MANOJ DESAI'); pin(c, 'FANS GOING HOME "DEJECTED"', 'red', 46, W / 2, 520, t, k6 + 0.2)
    src(c, 'Manoj Desai, via Bollywood Hungama (22 Dec 2026)', t, k6)


def s_terms(c, t, cu):
    k2, k3, k4, k5, k6 = (cu[f'c{i}'] for i in range(2, 7))
    if t < k6:
        c.alpha_composite(view(BOX, x=210 + 6 * t))
        if t < k2:
            pop_in(c, banner(('ALLOWED', 'BY WHOM?'), 150, gold_words=('WHOM?',)), W / 2, 560, t, 0.0, extra=hit_scale(t, 0.1)); return
        if t < k3:
            owner(c, 820, t, dy=40, h=410); paste(c, film_reel(260, int(t * 160) % 360 // 6 * 6), 420, 1120)
            pin(c, "A CINEMA DOESN'T OWN THE FILM", 'light', 44, W / 2, 470, t, k2 + 0.2); return
        film_side(c, 200, t, dy=40, h=410); owner(c, 880, t, dy=40, h=410)
        sg = round(clamp((t - k3 - 1.0) / 1.2), 2) if t < k5 else 0
        pop_in(c, treaty_doc(470, 'SCREENING TERMS', 'DISTRIBUTOR', 'CINEMA', (sg, 0)), W / 2, 840, t, k3 + 0.1)
        if t >= k4: pin(c, 'HOW MANY SHOWS?', 'gold', 40, W / 2, 410, t, k4 + 0.1); pin(c, 'WHAT SHARE OF EACH TICKET?', 'gold', 40, W / 2, 490, t, k4 + 0.9)
        else: pin(c, 'AGREED FIRST, WITH THE DISTRIBUTOR', 'light', 40, W / 2, 430, t, k3 + 0.3)
        if t >= k5: fstamp(c, 'NO TERMS, NO BOOKINGS', W / 2, 850, t, k5 + 0.15, 92)
        return
    c.alpha_composite(view(KER_AV, x=210)); paste(c, shutter(1.0), W / 2, 1200); pin(c, 'KERALA, DECEMBER 2026', 'light', 50, W / 2, 420, t, k6)
    pin(c, 'ABOUT 450 SINGLE SCREENS HELD BOOKINGS', 'gold', 36, W / 2, 520, t, k6 + 0.8); src(c, 'Onmanorama (9 Dec 2026)', t, k6)


def s_ask(c, t, cu):
    k2, k3, k4 = cu['d2'], cu['d3'], cu['d4']; c.alpha_composite(view(HALL_DK)); dim(c, 90)
    pin(c, "KING'S REPORTED ASK", 'light', 56, W / 2, 380, t, 0.1)
    if t >= k2 - 0.1:
        pin(c, 'SINGLE SCREEN', 'gold', 44, W / 2, 520, t, k2); pop_in(c, mini_screen(GOLD, 260), W / 2, 680, t, k2 + 0.1)
        pin(c, 'EVERY SHOW', 'dark', 50, W / 2, 830, t, k2 + 0.8)
    if t >= k3 - 0.1:
        pin(c, 'MULTIPLEX', 'gold', 44, W / 2, 960, t, k3); g = min(6, int(clamp((t - k3 - 0.4) / 1.4) * 6.99))
        pop_in(c, screen_row(7, g, 112), W / 2, 1090, t, k3 + 0.1); pin(c, '6 OF 7 SCREENS', 'dark', 50, W / 2, 1220, t, k3 + 1.9)
    if t >= k4: fstamp(c, 'UNCONFIRMED', W / 2, 700, t, k4 + 0.6, 120, rot=-8)
    src(c, 'one unnamed trade source, via Bollywood Hungama and Sacnilk (17 Dec 2026)', t, 0.1)


def s_demand(c, t, cu):
    k2, k3, k4 = cu['e2'], cu['e3'], cu['e4']; c.alpha_composite(view(BOX, x=210)); crowd(c, t, 8, 34, 320)
    for k in range(6): paste(c, movie_ticket('KING', '₹', 'BOOKED', 150, LILAC), 90 + (k * 397) % 900, 260 + ((t * 380 + k * 151) % 700), rot=(k * 37 + t * 60) % 360, alpha=0.8)
    if t < k2: pin(c, 'WHY PUSH SO HARD?', 'red', 60, W / 2, 620, t, 0.1); return
    if t < k4:
        pop_in(c, num_card('₹50 CR+', 'IN TICKETS BY TUESDAY NIGHT'), W / 2, 620, t, k2 + 0.1, extra=hit_scale(t, k2 + 1.3))
        if t >= k3: pop_in(c, pill('NEARLY 15 LAKH TICKETS', 'light', 42), W / 2, 850, t, k3 + 0.3); pop_in(c, pill('42,538 SHOWS', 'light', 42), W / 2, 940, t, k3 + 1.6)
    else:
        pop_in(c, num_card('₹22 CR', 'OPENING DAY ALONE (THU 24 DEC)'), W / 2, 640, t, k4 + 0.05, extra=hit_scale(t, k4 + 0.3))
    src(c, 'Sacnilk, one tracker, block seats included (as of 11:48 PM, 22 Dec 2026)', t, k2)


def s_pathaan(c, t, cu):
    k2, k3 = cu['f2'], cu['f3']
    if t < k2:
        c.alpha_composite(view(KER_OLD, x=210)); paste(c, shutter(1.0), W / 2, 1200); dim(c, 60, (60, 50, 40))
        pop_in(c, banner(('THE TWIST',), 150, gold_words=('TWIST',)), W / 2, 470, t, 0.05, extra=hit_scale(t, 0.1)); return
    if t < k3:
        c.alpha_composite(view(KER_OLD, x=210)); up = eio((t - 0.3) / 1.6); paste(c, shutter(round(1 - up, 2)), W / 2, 1200); dim(c, 150)
        lit = int(25 * clamp((t - 1.2) / 2.6)); paste(c, mini_grid(25, lit), W / 2 + 80, 640)
        paste(c, text_img(f'{lit}', 'anton', 170, GOLD), W / 2, 1060, scale=hit_scale(t, 3.8, 0.3)); pin(c, 'SHUT SINGLE SCREENS, SET TO REOPEN', 'light', 38, W / 2, 1200, t, 0.4)
        src(c, 'DNA India (23 Jan 2023), citing trade analyst Taran Adarsh', t, 0.2); return
    c.alpha_composite(view(HALL_DK)); paste(c, film_card('night', 980, 620, ('FOR ONE FILM', 'PATHAAN'), ('PATHAAN',), 200), W / 2, 620, scale=hit_scale(t, k3 - k3 + 0.9, 0.3))
    paste(c, seat_rows(54, 900), W / 2, 1215); src(c, 'DNA India (23 Jan 2023)', t, 0)


def s_2012(c, t, cu):
    k2, k3, k4, k5, k6, k7 = (cu[f'g{i}'] for i in range(2, 8)); S1 = 'Indian Television; Moneylife/PTI (6 Nov 2012)'
    if t < k2:
        c.alpha_composite(view(OLD, x=210 + 5 * t)); crowd(c, t, 6, 22, 300)
        for i in range(3): pop_in(c, diya(120), 260 + i * 280, 1300, t, 0.3 + i * 0.3)
        return
    if t < k3:
        c.alpha_composite(view(CCI, x=210 + 4 * (t - k2))); on_ground(c, person('office', BLUE, 1, 380), 220 + 60 * eo((t - k2) / 1.2), dy=0 + walk_y(t))
        pin(c, 'AJAY DEVGN FILMS', 'dark', 40, 300, 950, t, k2 + 0.3); src(c, S1, t, k2); return
    if t < k5:
        c.alpha_composite(view(STAGE)); tie = eo((t - k3 - 0.5) / 0.8)
        paste(c, film_reel(260, int(t * 120) % 360 // 6 * 6), W / 2 - 260 + 60 * tie, 760); paste(c, film_reel(260, int(-t * 120) % 360 // 6 * 6), W / 2 + 260 - 60 * tie, 760)
        if tie > 0: overlay(c, lambda d, lay: d.line([(W / 2 - 200, 760), (W / 2 + 200, 760)], fill=(196, 52, 44, 255), width=int(14 * tie)))
        pin(c, 'YASH RAJ FILMS', 'light', 46, W / 2, 400, t, k3 + 0.1)
        if t >= k4: pin(c, 'EK THA TIGER', 'gold', 38, W / 2 - 230, 980, t, k4 + 0.1); pin(c, 'JAB TAK HAI JAAN', 'gold', 38, W / 2 + 230, 1060, t, k4 + 1.3); pin(c, 'THE COMPLAINT', 'red', 40, W / 2, 1180, t, k4 + 2.2)
        src(c, S1 + ': what Ajay Devgn Films alleged', t, k3); return
    c.alpha_composite(view(CCI, x=210)); dim(c, 60)
    if t < k6:
        g = prog(t, k5 + 0.1, 0.25); paste(c, gavel(300), W / 2 + 140, 780 - 40 * (1 - g), rot=-30 + 30 * g); fstamp(c, 'REJECTED', W / 2, 560, t, k5 + 0.35, 140); src(c, S1, t, k5); return
    if t < k7:
        pop_in(c, quote_card(('"The theatre owners can', 'wait for other films and', 'can refuse..."'), 860, 52), W / 2, 620, t, k6 + 0.05); src(c, 'the Competition Commission, via ' + S1, t, k6); return
    pop_in(c, quote_card(('"No enterprise can be', 'considered dominant', 'on the basis of big name."'), 900, 54), W / 2, 620, t, k7 + 0.05); src(c, 'the Competition Commission, via Indian Television (6 Nov 2012)', t, k7)


def s_now(c, t, cu):
    k2, k3 = cu['h2'], cu['h3']
    if t < k2:
        c.alpha_composite(view(KER_W, x=210)); paste(c, shutter(1.0), W / 2, 1200); film_side(c, 860, t, dy=46, h=420, lab="FILM'S SIDE")
        pin(c, 'WHO DECIDED THIS WEEK?', 'red', 50, W / 2, 420, t, 0.1); pop_in(c, speech('...', 220, 70), 780, 760, t, 1.2)
        src(c, "No statement from the film's side found (Bollywood Hungama, Sacnilk, 22 Dec 2026)", t, 1.0); return
    if t < k3:
        c.alpha_composite(view(KER_OK, x=210)); up = eio((t - k2 - 1.2) / 1.0); paste(c, shutter(round(1 - up, 2)), W / 2, 1200)
        pop_in(c, calendar_page('DEC 2026', '22', 300), 240, 560, t, k2 + 0.05, rot=swing(t, 2)); pin(c, 'MARATHA MANDIR', 'gold', 44, 700, 470, t, k2 + 0.3)
        fstamp(c, 'GO-AHEAD', 700, 620, t, k2 + 1.9, 100, GREEN); src(c, 'Bollywood Hungama (22 Dec 2026)', t, k2); return
    c.alpha_composite(view(KER_W, x=210)); paste(c, shutter(1.0), W / 2, 1200); queue(c, t, 3, 110, 120, 300)
    pin(c, 'OTHER MUMBAI CINEMAS', 'light', 46, W / 2, 420, t, k3); pin(c, 'STILL WAITING AT 11 AM, 22 DEC', 'red', 40, W / 2, 520, t, k3 + 0.5)
    src(c, 'Bollywood Hungama (22 Dec 2026)', t, k3)


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.44; z = k + d - 0.55
    c.alpha_composite(view(KER_OK, x=210)); up = eio((t - z2) / 0.7); paste(c, shutter(round(1 - up, 2)), W / 2, 1200); dim(c, 120)
    q = prog(t, k, 0.3); paste(c, banner(('THE STAR', 'FILLS THE HALL.'), 100, gold_words=('STAR',)), W / 2, 380, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('THE DISTRIBUTOR', 'OPENS THE COUNTER.'), 136, gold_words=('DISTRIBUTOR',)), W / 2, 790, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Did your cinema get King on time?', t, z + 0.2)


FN = {'hook': s_hook, 'desai': s_desai, 'terms': s_terms, 'ask': s_ask, 'demand': s_demand, 'pathaan': s_pathaan, 'y2012': s_2012, 'now': s_now, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu); old = name == 'y2012'
    c = scene_frame(c, gt, T.total, year='2012' if old else ('2023' if name == 'pathaan' and t >= cu['f2'] and t < cu['f3'] else None), sepia_amt=0.6 if old else 0)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit'), (2.0, 'tick')); a('a2', (0.1, 'hit'))
    a('b1', (0.05, 'tick'), (0.9, 'hit')); a('b2', (0.2, 'tick')); a('b3', (0.2, 'whoosh'), (0.9, 'tick')); a('b4', (0.5, 'stamp')); a('b5', (0.1, 'tick')); a('b6', (0.2, 'tick'))
    a('c1', (0.0, 'hit')); a('c2', (0.2, 'tick')); a('c3', (0.1, 'whoosh'), (1.0, 'tick')); a('c4', (0.1, 'tick'), (0.9, 'tick')); a('c5', (0.15, 'stamp')); a('c6', (0.0, 'whoosh'), (0.8, 'tick'))
    a('d1', (0.1, 'tick')); a('d2', (0.1, 'hit'), (0.8, 'tick')); a('d3', (0.1, 'hit'), (1.9, 'tick')); a('d4', (0.6, 'stamp'))
    a('e1', (0.1, 'tick')); a('e2', (0.1, 'hit'), (1.3, 'hit')); a('e3', (0.3, 'tick'), (1.6, 'tick')); a('e4', (0.05, 'hit'))
    a('f1', (0.05, 'hit')); a('f2', (0.3, 'rise'), (3.8, 'hit')); a('f3', (0.9, 'hit'))
    a('g1', (0.0, 'whoosh'), (0.3, 'tick')); a('g2', (0.3, 'tick')); a('g3', (0.5, 'tick')); a('g4', (0.1, 'tick'), (1.3, 'tick'), (2.2, 'hit')); a('g5', (0.35, 'stamp')); a('g6', (0.05, 'tick')); a('g7', (0.05, 'tick'))
    a('h1', (0.1, 'hit')); a('h2', (0.05, 'tick'), (1.9, 'stamp')); a('h3', (0.0, 'tick'), (0.5, 'tick'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.44, 'hit'), (DURS['i1'] - 0.55, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=61, drop=S_['i1'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':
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
