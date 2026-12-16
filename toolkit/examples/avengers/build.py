"""Avengers: Doomsday vs Dune: Part Three for India's IMAX screens (16 Dec 2026, 7 PM, the eve of release): how an
exclusive window works, and why the first booking on the calendar beats the biggest film. Illustrated style, ~95 s.
No characters, masks or logos: films appear as plain text on a screen.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
import scene as SC

D = '/home/claude/avengers'
LINES = json.load(open('/home/claude/tts/avengers.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('book', ['b1', 'b2', 'b3']), ('dune', ['c1', 'c2', 'c3']),
          ('dates', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']), ('scarce', ['e1', 'e2', 'e3', 'e4']),
          ('money', ['f1', 'f2', 'f3']), ('badge', ['g1', 'g2', 'g3', 'g4']), ('twist', ['h1', 'h2', 'h3']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': 'Indians have already booked over 50 lakh tickets.', 'b2': 'Tomorrow, Avengers: Doomsday gets 24,000 shows.', 'b3': 'And in IMAX? 22.',
            'c1': 'Nearly all those giant screens are saved for Dune: Part Three. It opens on Friday.', 'c2': 'But for every 20 Avengers tickets, Dune has sold just 1.',
            'd1': 'Rewind to June 2024.', 'd2': "Warner Bros. books a date for Dune's director.", 'd3': '18 December 2026. In IMAX.', 'd5': '11 months later, Disney wants more time.',
            'e2': 'Because India has only about 35 IMAX screens.', 'f2': 'Dune has sold 2.6 lakh tickets in India.',
            'g2': 'A screen at least 45 feet wide. A bright picture. Big sound.', 'g3': 'Tomorrow, about 4,000 Indian shows carry that badge.'})
BLUE, SAND = (52, 66, 132), (222, 164, 88)
BIG = (980, 620); BX = screen_box(BIG)
HALL = cinema_hall(BIG); HALL_SAND = cinema_hall(BIG, glow=(246, 214, 160), seed=72); HALL_DK = cinema_hall(BIG, glow=(30, 34, 58), seed=73)
FRONT = cinema_world(lines=('AVENGERS: DOOMSDAY', 'OPENS TOMORROW')); FRONT_D = cinema_world(lines=('DUNE: PART THREE', 'FRI 18 DEC')); DAY = cinema_world(lines=('BOX OFFICE', 'BOOKING OPEN'), night=False)
ONE = cinema_world(lines=('ONE BIG SCREEN', 'TWO BIG FILMS')); STUDIO = city_world(label='FILM STUDIO'); STAGE = stage(spot=1.0)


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
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-8, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    a = ptext(s, 44, (255, 255, 255)); box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98))
    paste(c, box, W / 2, 1375, alpha=eo(q))


@functools.lru_cache(maxsize=32)
def card(kind, w, h, lines=None, gold=(), size=None):
    """What a cinema screen shows: 'night' (dark blue, light beams) or 'sand' (a desert at sunset), with plain Anton text."""
    yy = np.linspace(0, 1, h)[:, None, None]
    a, b = ((24, 26, 66), (74, 58, 120)) if kind == 'night' else ((240, 176, 92), (250, 222, 160))
    arr = np.repeat((np.array(a) * (1 - yy) + np.array(b) * yy), w, 1).astype(np.uint8); im = Image.fromarray(arr).convert('RGBA')
    s2 = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(s2)
    if kind == 'night':
        for k in range(7): x = w * 2 * (k - 0.4) / 5.5; d.polygon([(w, h * 2.3), (x, 0), (x + w * 0.13, 0)], fill=(150, 150, 230, 26))
        r = np.random.default_rng(5)
        for _ in range(46): x, y = r.uniform(0, w * 2), r.uniform(0, h * 1.2); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 120))
    else:
        d.ellipse([w * 1.42, h * 0.14, w * 1.42 + h * 0.5, h * 0.64], fill=(255, 244, 214, 255))
        for j, (base, amp, col) in enumerate(((1.36, 0.10, (222, 150, 84)), (1.54, 0.12, (196, 120, 66)), (1.76, 0.09, (160, 92, 52)))):
            pts = [(x, h * (base + amp * math.sin(x / (w * (0.30 + 0.07 * j)) + j * 1.9))) for x in range(0, w * 2 + 1, 16)]
            d.polygon(pts + [(w * 2, h * 2), (0, h * 2)], fill=col + (255,))
    im.alpha_composite(s2.resize((w, h), Image.LANCZOS))
    lines = lines or (('AVENGERS:', 'DOOMSDAY') if kind == 'night' else ('DUNE:', 'PART THREE')); size = size or int(h * 0.30)
    ims = []
    for l in lines:
        t = text_img(l, 'anton', size, GOLD if l in gold else ((255, 255, 255) if kind == 'night' else (70, 36, 20)))
        if t.width > w * 0.92: t = t.resize((int(w * 0.92), int(t.height * w * 0.92 / t.width)), Image.LANCZOS)
        ims.append(t)
    gap = int(size * 0.12); y = (h - sum(i.height for i in ims) - gap * (len(ims) - 1)) // 2
    for t in ims: im.alpha_composite(t, ((w - t.width) // 2, int(y))); y += t.height + gap
    return im


def on_screen(c, im, alpha=1.0, flick=0.0):
    paste(c, im, W / 2, 620, alpha=alpha)
    if flick > 0: overlay(c, lambda d, lay: d.rectangle([BX[0], BX[1], BX[2], BX[3]], fill=(255, 250, 230, int(flick))))
def beam(c, t, a=20):
    k = 6 * math.sin(t * 9); overlay(c, lambda d, lay: d.polygon([(W / 2, 1990), (BX[0] + 30, BX[3]), (BX[2] - 30, BX[3])], fill=(255, 246, 214, int(a + k))))


@functools.lru_cache(maxsize=200)
def dots(n, hot=False):
    """24,230 shows as 242 dots (1 dot = 100 shows)."""
    p = Pen(940, 400)
    for i in range(242):
        x = 34 + (i % 22) * 41.5; y = 24 + (i // 22) * 35
        on = i < n; last = hot and i == 241
        p.ell([x - 14, y - 14, x + 14, y + 14], (GOLD if last else (110, 132, 224)) if on else (46, 50, 84), ol=None)
    return p.img()


@functools.lru_cache(maxsize=64)
def hundred(n):
    """One dot blown up: 100 shows, n of them in IMAX (gold)."""
    p = Pen(560, 560); p.ell([4, 4, 556, 556], (34, 38, 72), ol=GOLD, lw=7); k = 0
    for r_ in range(10):
        for q in range(10):
            x = 118 + q * 36; y = 118 + r_ * 36; p.rect([x - 14, y - 11, x + 14, y + 11], GOLD if k < n else (92, 108, 180), ol=None, r=4); k += 1
    return p.img()


@functools.lru_cache(maxsize=8)
def mini(col, w=112):
    """A tiny cinema screen icon."""
    h = int(w * 0.78); p = Pen(w, h); p.rect([4, 4, w - 4, h * 0.72], col, ol=(250, 246, 230), lw=4, r=6)
    for k in range(4): x = w * (0.2 + 0.2 * k); p.ell([x - 8, h * 0.78, x + 8, h * 0.78 + 16], (170, 60, 70), ol=None)
    return p.img()


@functools.lru_cache(maxsize=4)
def badge_seal(w=430):
    p = Pen(w, int(w * 1.25)); c_ = w / 2
    p.poly([(c_ - 110, c_ + 60), (c_ - 20, c_ + 90), (c_ - 70, w * 1.22), (c_ - 120, w * 1.1), (c_ - 170, w * 1.16)], (46, 88, 170), lw=4)
    p.poly([(c_ + 110, c_ + 60), (c_ + 20, c_ + 90), (c_ + 70, w * 1.22), (c_ + 120, w * 1.1), (c_ + 170, w * 1.16)], (46, 88, 170), lw=4)
    pts = [(c_ + (c_ - 8) * (1 if k % 2 else 0.9) * math.cos(k * math.pi / 20), c_ + (c_ - 8) * (1 if k % 2 else 0.9) * math.sin(k * math.pi / 20)) for k in range(40)]
    p.poly(pts, GOLD, lw=5); p.ell([w * 0.13, w * 0.13, w * 0.87, w * 0.87], (40, 60, 130), lw=5)
    p.text('INFINITY', c_, w * 0.43, int(w * 0.125), (255, 255, 255)); p.text('VISION', c_, w * 0.58, int(w * 0.125), GOLD)
    return p.img()


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); ask = t >= cu['a2']
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    im = card('night', 980, 620, ('WHO BEAT', 'THE AVENGERS?'), ('THE AVENGERS?',), 250)
    paste(c, im, W / 2 + sh, 620, scale=(1.0 + 0.012 * t) * (hit_scale(t, cu['a2'], 0.35)))
    beam(c, t, 22)
    g = 1 + 0.03 * math.sin(t * 6)
    paste(c, movie_ticket('AVENGERS', 'IMAX', 'THU 17 DEC', 620), W / 2, 1150 + 10 * math.sin(t * 2.6), scale=g, rot=swing(t, 4, 3))
    fstamp(c, 'TAKEN', W / 2 - 110, 1150, t, 1.75, 140, rot=-10)
    if ask: pin(c, 'India\'s biggest screens: gone', 'light', 46, W / 2, 1345, t, cu['a2'] + 0.2)


def s_book(c, t, cu):
    S1 = 'Sacnilk tracker, via NewsX (16 Dec 2026)'
    if t < cu['b2']:
        c.alpha_composite(view(FRONT, x=210 + 12 * t, zoom=1.0))
        for i in range(8):
            x = 40 + i * 150 + (t * 34) % 150 - 60; on_ground(c, person(('man', 'woman', 'office', 'elder')[i % 4], ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124))[i % 4], i, 330), x, dy=40 + walk_y(t + i * 0.3))
        for k in range(9):
            y = 250 + ((t * 420 + k * 137) % 1150); paste(c, movie_ticket('AVENGERS', '₹', 'THU 17 DEC', 170, (196, 208, 250)), 90 + (k * 397) % 900, y, rot=(k * 37 + t * 60) % 360, alpha=0.9)
        n = int(50 * eo(clamp((t - 0.1) / 1.6))); paste(c, banner((f'{n} LAKH+', 'TICKETS SOLD'), 150, gold_words=(str(n), 'LAKH+')), W / 2, 500, scale=hit_scale(t, 1.7, 0.3))
        src(c, S1, t, 0.2); return
    c.alpha_composite(HALL_DK); k = cu['b2']
    if t < cu['b3'] + 0.45:
        q = eo(clamp((t - k) / 2.4)); n = int(242 * q); hot = t >= cu['b3']
        paste(c, text_img(f'{int(24230 * q):,} SHOWS', 'anton', 130, GOLD), W / 2, 405, scale=hit_scale(t, k + 2.4, 0.3)); paste(c, dots(n, hot), W / 2, 690)
        pin(c, '1 DOT = 100 SHOWS', 'dark', 42, W / 2, 1010, t, k + 0.3)
    else:
        z = cu['b3'] + 0.45; q = prog(t, z, 0.35); n = int(22 * clamp((t - z - 0.2) / 0.5)); paste(c, hundred(n), 320, 620, scale=0.15 + 0.85 * back(q), alpha=eo(q * 2))
        pop_in(c, text_img('22', 'anton', 330, GOLD), 815, 560, t, z + 0.2, extra=hit_scale(t, z + 0.7, 0.3)); pin(c, 'IN IMAX', 'red', 66, 815, 800, t, z + 0.45); pin(c, 'OUT OF 24,230', 'light', 44, W / 2, 1010, t, z + 0.8)
    src(c, 'Sacnilk tracker, opening day, as of 8:48 AM, 16 Dec 2026', t, k)


def s_dune(c, t, cu):
    if t < cu['c2']:
        c.alpha_composite(HALL_SAND); q = eo(t / 0.5); im = card('sand', 980, 620)
        z = 1.0 + 0.02 * t; im2 = im.resize((int(980 * z), int(620 * z))); x0 = (im2.width - 980) // 2; y0 = (im2.height - 620) // 2; on_screen(c, im2.crop((x0, y0, x0 + 980, y0 + 620)), alpha=q); beam(c, t, 24)
        pin(c, 'NEARLY EVERY IMAX SCREEN', 'dark', 52, W / 2, 1020, t, 0.7); pin(c, 'FRIDAY, 18 DEC', 'gold', 54, W / 2, 1130, t, cu['c1'] + 3.6)
        src(c, 'TrackTollywood (16 Nov); Bollywood Hungama via Collectionmeter (22 Nov 2026)', t, 0.4); return
    if t < cu['c3']:
        k = cu['c2']; c.alpha_composite(view(DAY, x=210)); i = 0
        for r_ in range(4):
            for q in range(5):
                x = 90 + q * 128 + (r_ % 2) * 46; y = 1180 + r_ * 62; t0 = k + 0.25 + i * 0.065; a = prog(t, t0, 0.2)
                if a > 0:
                    im = person(('man', 'woman', 'office', 'elder')[(i * 3 + r_) % 4], ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60))[i % 5], i, 300); paste(c, im, x, y - 150 + 40 * (1 - eo(a)) + walk_y(t + i * 0.21, 1.4, 5), alpha=eo(a))
                i += 1
        pop_in(c, movie_ticket('AVENGERS', '20', 'TICKETS', 500, (196, 208, 250)), 330, 520, t, k + 0.3, rot=swing(t))
        z = k + 2.2
        if t >= z: on_ground(c, person('man', (222, 164, 88), 1, 380), 890, dy=20 + walk_y(t, 1.4, 5), alpha=eo(prog(t, z, 0.25)))
        pop_in(c, movie_ticket('DUNE', '1', 'TICKET', 330, (250, 214, 150)), 835, 545, t, z, rot=swing(t + 1)); src(c, '52.83 lakh (Sacnilk) vs 2.60 lakh (Bollywood Hungama), 16 Dec 2026', t, k + 0.3); return
    k = cu['c3']; c.alpha_composite(view(HALL_SAND, zoom=1.0 + 0.02 * (t - k))); on_screen(c, card('sand', 980, 620)); beam(c, t, 24)
    sm = card('night', 420, 240); q = prog(t, k + 0.5, 0.4)
    if q > 0:
        fr = Image.new('RGBA', (444, 264), (12, 10, 18, 255)); fr.alpha_composite(sm, (12, 12)); paste(c, fr, 300, 1150, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    pin(c, 'MORE TICKETS', 'light', 46, 760, 1110, t, k + 0.8); pin(c, 'SMALLER SCREEN', 'red', 46, 760, 1200, t, k + 1.5)


def s_dates(c, t, cu):
    c.alpha_composite(view(STUDIO, x=200 + 8 * t)); k3, k4, k5, k6, k7 = cu['d3'], cu['d4'], cu['d5'], cu['d6'], cu['d7']
    if t < cu['d2']:
        pop_in(c, calendar_page('JUNE', '2024', 560), W / 2, 680, t, 0.1, rot=swing(t, 3, 3)); on_ground(c, person('office', BLUE, 1, 400), 180, dy=40 + walk_y(t)); on_ground(c, person('woman', (196, 62, 92), 0, 390), 900, dy=40 + walk_y(t + 0.4)); return
    on_ground(c, person('office', SAND, 1, 420), 860, dy=40 + walk_y(t)); paste(c, pill('WARNER BROS.', 'dark', 36), 840, 945)
    xd = 780 if t >= k4 else 780 - 240 * (1 - eo((t - k4 + 0.35) / 0.35)) if t > k4 - 0.35 else 540
    pop_in(c, calendar_page('DEC 2026', '18', 420), xd, 665, t, cu['d2'] + 0.5, rot=swing(t, 2, 2))
    if t >= cu['d2'] + 0.9: pin(c, "DUNE'S DIRECTOR", 'gold', 38, xd, 402, t, cu['d2'] + 0.9)
    fstamp(c, 'IMAX', xd, 780, t, k3 + 2.0, 120, color=(36, 110, 190))
    if t < k4: src(c, 'TheWrap (28 Jun 2024); Variety', t, cu['d2']); return
    pop_in(c, calendar_page('MAY 2026', '1', 420, (58, 98, 158)), 300, 665, t, k4, rot=swing(t + 1, 2, 2))
    on_ground(c, person('office', BLUE, 0, 420), 220, dy=40 + walk_y(t + 0.3)); paste(c, pill('DISNEY', 'dark', 36), 220, 945)
    m = eio((t - k6 - 0.3) / 0.9); xa = 300 + 480 * m; ya = 402 - 84 * m - 60 * math.sin(math.pi * m)
    pin(c, 'AVENGERS', 'red', 46, xa, ya, t, k4 + 0.7)
    if k5 <= t < k6: pop_in(c, wall_clock(170, (t - k5) * 5), W / 2, 1130, t, k5 + 0.2)
    if t >= k7: pop_in(c, padlock(230), W / 2, 1075, t, k7 + 0.5); fstamp(c, 'ALREADY BOOKED', W / 2, 1290, t, k7 + 1.3, 105, rot=-5)
    src(c, 'Reuters via Malay Mail (23 May 2025)' + (". Doomsday opens a day early, 17 Dec, in India" if t >= k6 else ''), t, k5)


@functools.lru_cache(maxsize=80)
def grid35(n, m):
    im = Image.new('RGBA', (940, 560), (0, 0, 0, 0))
    for i in range(35):
        if i < n: im.alpha_composite(mini(SAND if i < m else (110, 132, 224)), (12 + (i % 7) * 132, 10 + (i // 7) * 108))
    return im


def s_scarce(c, t, cu):
    if t < cu['e2']:
        c.alpha_composite(view(ONE, x=210)); p_ = 26 * math.sin(t * 5)
        on_ground(c, person('office', BLUE, 0, 390), 230 + p_, dy=40); on_ground(c, person('office', SAND, 1, 390), 850 + p_, dy=40)
        paste(c, pill('AVENGERS', 'red', 42), 230 + p_, 985); paste(c, pill('DUNE', 'gold', 42), 850 + p_, 985)
        pop_in(c, movie_ticket('IMAX', '1', 'SCREEN', 480), W / 2 + p_, 1190, t, 0.0, rot=swing(t, 5, 8)); pin(c, 'WHY NOT SHARE?', 'light', 72, W / 2, 480, t, 0.1); return
    c.alpha_composite(HALL_DK)
    if t < cu['e3']:
        k = cu['e2']; n = int(35 * clamp((t - k - 0.5) / 1.8)); paste(c, grid35(n, 0), W / 2, 625); pin(c, 'ABOUT 35 IMAX SCREENS', 'gold', 56, W / 2, 1020, t, k + 1.4); pin(c, 'FOR ALL OF INDIA', 'light', 46, W / 2, 1130, t, k + 2.4)
        src(c, 'Bollywood Hungama (21 Aug 2026): "approximately 35 operational IMAX screens"', t, k); return
    k = cu['e4']; m = int(35 * clamp((t - k - 0.3) / 1.4)) if t >= k else 0; paste(c, grid35(35, m), W / 2, 625, alpha=1.0 if t >= k else 0.35)
    if t < k: slam(c, ('EXCLUSIVE', 'WINDOW'), 210, ('WINDOW',), W / 2, 620, t, cu['e3'] + 1.7); pin(c, 'HOW THE BIG SCREENS ARE SOLD', 'light', 44, W / 2, 1020, t, cu['e3'] + 0.5); return
    for i in range(21):
        q = prog(t, k + 0.3 + i * 0.07, 0.15); x = 160 + i * 38; col = SAND if q > 0 else (70, 74, 100)
        overlay(c, lambda d, lay, x=x, col=col: d.rounded_rectangle([x - 15, 1000, x + 15, 1044], 6, fill=col + (255,)))
    pin(c, 'DUNE, FOR 3 WEEKS (REPORTEDLY)', 'gold', 44, W / 2, 1105, t, k + 0.4)
    for i, (x, s_) in enumerate(((200, 'AVENGERS'), (540, None), (880, None))):
        q = prog(t, k + 2.6 + 0.15 * i, 0.3)
        if q > 0: on_ground(c, person(('office', 'woman', 'man')[i], (BLUE, (128, 72, 124), (46, 124, 84))[i], i, 205), x, dy=5 + walk_y(t + i * 0.3, 1.2, 4), alpha=eo(q))
    pin(c, 'EVERYONE ELSE WAITS', 'red', 46, W / 2, 1340, t, k + 2.7)
    src(c, '9to5Marvel (reported for US screens); the split in India was never officially announced', t, k)


def s_money(c, t, cu):
    c.alpha_composite(view(FRONT_D, x=210 + 6 * t)); k = cu['f2']; k3 = cu['f3']
    if t >= k3 - 0.05: ImageDraw.Draw(c).rectangle([75, 712, 1005, 918], fill=(250, 244, 226, 255))
    for i in range(6): on_ground(c, person(('woman', 'man', 'office')[i % 3], ((196, 62, 92), (46, 124, 84), (60, 80, 130))[i % 3], i, 330), 60 + i * 190 + (t * 20) % 190 - 60, dy=40 + walk_y(t + i * 0.3))
    coin_flow(c, [(120, 1280), (320, 1120), (540, 1010)], t, n=5, size=60); coin_flow(c, [(960, 1280), (760, 1120), (540, 1010)], t + 0.3, n=5, size=60)
    if t < k3:
        if t < k: pin(c, 'WHAT A BIG SCREEN IS WORTH', 'light', 50, W / 2, 480, t, 0.0)
        pop_in(c, movie_ticket('2.6 LAKH', 'DUNE', 'TICKETS IN INDIA', 760), W / 2, 500, t, k + 0.5, rot=swing(t))
    else:
        p = clamp((t - k3) / 1.1); pop_in(c, donut_card(46, 'OF DUNE TICKETS ARE IMAX', round(p, 2), 620), W / 2, 590, t, k3, 0.3); pin(c, 'FROM ABOUT 35 SCREENS', 'gold', 52, W / 2, 900, t, k3 + 1.7)
    src(c, 'Bollywood Hungama via ScreenStat (16 Dec 2026): 1.20 of 2.60 lakh tickets', t, k)


@functools.lru_cache(maxsize=80)
def versus(p):
    pn = Pen(900, 620); pn.rect([3, 3, 897, 617], (252, 250, 246), lw=4, r=24); pn.text('AVENGERS SHOWS IN INDIA, 17 DEC', 450, 46, 32, INK); b = 530
    h = 380 * eo(p); pn.rect([130, b - h, 390, b], (58, 78, 160), lw=4, r=8); pn.text(f'{int(4073 * eo(p) / 100) * 100:,}', 260, b - h - 32, 48, INK); pn.text('INFINITY VISION', 260, b + 38, 32, INK)
    q = clamp(p * 2 - 1); pn.rect([510, b - 5, 770, b], GOLD, lw=3)
    if q > 0: pn.text('22', 640, b - 46, int(60 * eo(q)) + 1, (176, 60, 44))
    pn.text('IMAX', 640, b + 38, 32, INK); pn.line([(70, b), (830, b)], INK, 4); return pn.img()


def s_badge(c, t, cu):
    c.alpha_composite(STAGE); k2, k3, k4 = cu['g2'], cu['g3'], cu['g4']
    if t < k2:
        pop_in(c, badge_seal(560), W / 2, 720, t, 0.6, rot=swing(t, 4, 3)); pin(c, 'DISNEY\'S NEW BADGE', 'light', 54, W / 2, 1180, t, 0.2); src(c, 'Disney, 16 Apr 2026, via Wikipedia', t, 0.3); return
    if t < k3:
        paste(c, badge_seal(300), 850, 420, rot=swing(t, 4, 3)); d_ = DURS['g2']; p = 0.34 if t < k2 + 0.47 * d_ else (0.67 if t < k2 + 0.76 * d_ else 1.0)
        pop_in(c, clipboard('TO EARN THE BADGE', ('45 ft wide, or more', 'A bright picture', 'Big surround sound'), p, 700, BLUE, 1.7), 470, 830, t, k2); src(c, 'Infinity Vision minimums, via Wikipedia (14 Dec 2026)', t, k2); return
    if t < k4:
        pop_in(c, versus(round(clamp((t - k3 - 0.2) / 1.6), 2)), W / 2, 760, t, k3, 0.3); src(c, 'Sacnilk tracker, opening day, as of 8:48 AM, 16 Dec 2026', t, k3); return
    on_ground(c, mic(130), W / 2, dy=-30); pop_in(c, speech('"It\'s just kind of / a branding move / on their part."', 800, 66), W / 2, 700, t, k4 + 0.2); pin(c, 'RICH GELFOND, IMAX CEO', 'dark', 46, W / 2, 1290, t, k4)
    src(c, 'The Hollywood Reporter, via ComicBookMovie (20 May 2026)', t, k4)


def s_twist(c, t, cu):
    k2, k3 = cu['h2'], cu['h3']
    if t < k2:
        c.alpha_composite(view(HALL, zoom=1.0 + 0.015 * t)); z = cu['h1'] + 1.4; g = eo(prog(t, z, 0.4)) * (0.82 + 0.18 * math.sin(t * 8))
        if g > 0: on_screen(c, card('night', 980, 620), alpha=g)
        beam(c, t, 24); pin(c, 'BUT HERE\'S THE TWIST', 'light', 56, W / 2, 1020, t, 0.0); pin(c, 'IMAX WANTED IT TOO', 'gold', 62, W / 2, 1150, t, z); return
    if t < k3:
        c.alpha_composite(STAGE); on_ground(c, mic(130), W / 2, dy=-30)
        pop_in(c, speech('"We wish we could / have played Avengers…"', 860, 68), W / 2, 700, t, k2 + 1.3); pin(c, 'IMAX CEO, MAY 2026', 'dark', 46, W / 2, 1290, t, k2); src(c, 'The Hollywood Reporter, via ComicBookMovie (20 May 2026)', t, k2); return
    c.alpha_composite(HALL_SAND); on_screen(c, card('sand', 980, 620)); pop_in(c, calendar_page('DEC 2026', '18', 460), W / 2, 760, t, k3, rot=swing(t)); fstamp(c, 'GONE', W / 2, 780, t, k3 + 0.85, 190)


def s_end(c, t, cu):
    kick = cu['i2']
    if t < kick:
        c.alpha_composite(view(HALL_DK, zoom=1.0 + 0.012 * t)); paste(c, card('night', 980, 620, ('WHO BEAT', 'THE AVENGERS?'), ('THE AVENGERS?',), 250), W / 2, 620, scale=hit_scale(t, 0, 0.3)); beam(c, t, 22); return
    z = kick + DURS['i2'] - 0.72; c.alpha_composite(HALL_SAND)
    if t < z:
        on_screen(c, card('night', 980, 620, ('NOT A', 'BIGGER FILM.'), (), 230)); return
    q = prog(t, z, 0.25); paste(c, calendar_page('DEC 2026', '18', 570), W / 2, 945, scale=1.3 - 0.3 * eo(q), alpha=eo(q * 2), rot=swing(t - z, 2, 3))
    paste(c, banner(('A CALENDAR.',), 235, gold_words=('CALENDAR',)), W / 2, 425, scale=1.5 - 0.5 * eo(q), alpha=eo(q * 2))
    if t < z + 0.3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'IMAX Dune or opening-day Avengers?', t, z + 0.2)


FN = {'hook': s_hook, 'book': s_book, 'dune': s_dune, 'dates': s_dates, 'scarce': s_scarce, 'money': s_money, 'badge': s_badge, 'twist': s_twist, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    old = name == 'dates'; c = scene_frame(c, gt, T.total, year=('2024' if t < cu['d5'] else '2025') if old else None, sepia_amt=0.35 if old else 0)
    k = T.line_at(gt)
    if k and k not in ('i1', 'i2'): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit'), (1.7, 'stamp')); a('a2', (0.05, 'hit'), (0.25, 'tick')); a('b1', *[(0.2 + 0.2 * i, 'tick') for i in range(7)], (1.75, 'hit'))
    a('b2', *[(0.1 + 0.2 * i, 'tick') for i in range(11)], (2.45, 'hit')); a('b3', (0.45, 'whoosh'), (1.15, 'boom')); a('c1', (0.7, 'tick'), (3.6, 'hit'))
    a('c2', *[(0.3 + 0.13 * i, 'tick') for i in range(10)], (2.25, 'hit')); a('c3', (0.5, 'tick'), (0.8, 'tick'), (1.5, 'stamp')); a('d1', (0.1, 'tick')); a('d2', (0.5, 'tick'), (0.9, 'tick')); a('d3', (2.0, 'stamp'))
    a('d4', (0.0, 'whoosh'), (0.7, 'tick')); a('d5', (0.2, 'tick'), (0.7, 'tick'), (1.2, 'tick'), (1.7, 'tick')); a('d6', (0.3, 'whoosh'), (1.2, 'hit')); a('d7', (1.0, 'tick'), (1.3, 'stamp'))
    a('e1', (0.1, 'tick')); a('e2', *[(0.55 + 0.18 * i, 'tick') for i in range(10)], (2.35, 'hit')); a('e3', (0.5, 'tick'), (1.7, 'hit')); a('e4', *[(0.35 + 0.15 * i, 'tick') for i in range(9)], (2.7, 'stamp'))
    a('f1', (0.0, 'tick')); a('f2', (0.5, 'hit')); a('f3', (0.1, 'rise'), (1.7, 'hit')); a('g1', (0.6, 'hit')); a('g2', (0.05, 'tick'), (1.9, 'tick'), (3.05, 'tick')); a('g3', (0.2, 'rise'), (1.6, 'hit')); a('g4', (0.2, 'tick'))
    a('h1', (0.0, 'tick'), (1.4, 'hit')); a('h2', (1.3, 'tick')); a('h3', (0.85, 'stamp')); a('i1', (0.0, 'hit')); a('i2', (0.0, 'hit'), (DURS['i2'] - 0.72, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=53, drop=S_['i2'] - 0.45)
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
