"""Sunrise reel (26 Dec 2026, 7 PM): the shortest day has passed (22 Dec), yet mornings keep getting darker until
mid-January. Delhi's sunrise times, Jai Singh's Samrat Yantra (Jaipur, 1734), the solar day of ~24 h + 30 s, the tilt and
the oval orbit (perihelion 3 Jan 2027), and the noon that slips later every day. Illustrated style.
python3 build.py info | still <t>... | audio | scene [names] | sheet"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _rng

D = '/home/claude/sunrise'
LINES = json.load(open('/home/claude/tts/sunrise.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('delhi', ['b1', 'b2', 'b3', 'b4', 'b5', 'b6']),
          ('jaipur', ['j1', 'j2', 'j3', 'j4', 'j5', 'j6', 'j7']), ('clock', ['m1', 'm2', 'm3']),
          ('orbit', ['o1', 'o2', 'o3', 'o4', 'o5']), ('slide', ['c1', 'c2', 'c3', 'c4']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b2': 'Tuesday, the shortest day: sunrise at 7:10 AM.', 'b3': 'Today: 7:12.', 'b4': 'By mid-January: about 7:15. The latest of the year.',
            'j1': 'To see why, go to Jaipur. 1734.', 'j2': 'Maharaja Sawai Jai Singh finishes a sundial 27 metres tall.',
            'm1': "Here's why. Your clock gives every day exactly 24 hours.", 'o3': 'On 3 January, Earth comes closest to the sun.'})

NAV = (20, 22, 32)
HOT = (255, 150, 60)


# ------------------------------------------------------------------ new props (added to scene.py too)
def dawn_layers(width=1500, seed=5, light=0.0):
    """A city rooftop at dawn, in two layers so a sun can rise between them: (sky, fg). light 0 = deep blue pre-dawn,
    1 = a warm sunrise. fg has the skyline, water tank, clothesline, parapet and terrace (people stand at y 1360)."""
    top = tuple(int(a + (b - a) * light) for a, b in zip((22, 28, 70), (70, 96, 168)))
    bot = tuple(int(a + (b - a) * light) for a, b in zip((120, 86, 120), (252, 178, 112)))
    sk = sky(width, H, top, bot).copy()
    p = Pen(width, H); r = _rng(seed)
    x = -20
    bcol = tuple(int(a + (b - a) * light) for a, b in zip((30, 30, 52), (76, 62, 84)))
    while x < width:
        bw = int(r.integers(80, 170)); bh = int(r.integers(120, 330)); tp = 1120 - bh
        p.rect([x, tp, x + bw, 1200], bcol, ol=(18, 16, 30), lw=2)
        for wy in range(tp + 16, 1180, 34):
            for wx in range(x + 12, x + bw - 18, 28):
                if r.random() < 0.22 * (1 - light * 0.6): p.rect([wx, wy, wx + 12, wy + 16], (255, 214, 120, 200), ol=None)
        x += bw + int(r.integers(4, 24))
    tx = int(width * 0.78)
    p.rect([tx - 70, 1010, tx + 70, 1170], (84, 86, 104), lw=4, r=10)
    for k in range(3): p.line([(tx - 70, 1050 + k * 40), (tx + 70, 1050 + k * 40)], (64, 66, 84), 3)
    for lx in (tx - 60, tx + 60): p.line([(lx, 1170), (lx, 1240)], (64, 66, 84), 6)
    p.line([(width * 0.08, 1060), (width * 0.08, 1250)], (100, 92, 86), 6); p.line([(width * 0.46, 1050), (width * 0.46, 1250)], (100, 92, 86), 6)
    p.line([(width * 0.08, 1066), (width * 0.27, 1082), (width * 0.46, 1056)], (160, 160, 160), 3)
    for cx_, col in ((width * 0.15, (200, 90, 80)), (width * 0.22, (90, 140, 200)), (width * 0.36, (220, 190, 90))):
        p.rect([cx_ - 34, 1078, cx_ + 34, 1150], col + (230,), (30, 30, 40), 2, r=4)
    p.rect([-10, 1180, width + 10, 1250], (168, 146, 128), (60, 50, 46), 3)
    for k in range(0, width, 120): p.line([(k, 1180), (k, 1250)], (136, 116, 104), 2)
    p.rect([-10, 1250, width + 10, H + 10], (126, 112, 104), ol=None)
    for k in range(0, width + 200, 160): p.line([(k, 1250), (k - 160, H)], (110, 98, 94), 2)
    px = int(width * 0.6)
    p.rect([px - 40, 1290, px + 40, 1360], (176, 90, 60), lw=3, r=6)
    for k in range(7):
        a = -1.2 + k * 0.4
        p.ell([px + math.sin(a) * 34 - 16, 1250 - math.cos(a) * 20 - 14, px + math.sin(a) * 34 + 16, 1250 - math.cos(a) * 20 + 14], (70, 140, 76), lw=2)
    return sk, p.img()


def samrat_yantra(w=900):
    """A giant stone sundial seen from the side, Jaipur-style: a triangular gnomon wall with a staircase up its slope
    (the slope at Jaipur's latitude, 27 degrees), a small pavilion on top and a curved hour scale at its foot. Generic."""
    h = int(w * 0.78); p = Pen(w, h); st, sh, ln = (224, 172, 120), (196, 142, 98), (150, 104, 70)
    bx0, bx1, by = w * 0.04, w * 0.86, h * 0.92; ty = by - (bx1 - bx0) * math.tan(math.radians(27))
    p.poly([(bx0, by), (bx1, by), (bx1, ty)], st, lw=5)
    n = 16
    for k in range(1, n):
        q = k / n; x = bx0 + (bx1 - bx0) * q; y = by - (by - ty) * q
        p.line([(x, y), (x, y + h * 0.03)], ln, 3); p.line([(x, y + h * 0.03), (x + (bx1 - bx0) / n, y + h * 0.03)], ln, 3)
    p.rect([bx1 - w * 0.09, ty - h * 0.14, bx1 + w * 0.05, ty], (236, 196, 150), lw=4)       # pavilion
    p.poly([(bx1 - w * 0.11, ty - h * 0.14), (bx1 - w * 0.02, ty - h * 0.24), (bx1 + w * 0.07, ty - h * 0.14)], (210, 150, 104), lw=4)
    for k in range(3): p.rect([bx1 - w * 0.075 + k * w * 0.04, ty - h * 0.11, bx1 - w * 0.055 + k * w * 0.04, ty - h * 0.01], sh, lw=2)
    p.rect([bx0 - w * 0.03, by, bx1 + w * 0.1, h - 4], sh, lw=4)                                 # plinth
    return p.img()


def quadrant(w=820, shadow=0.5):
    """The curved hour scale of a big sundial, seen from the front, with hour marks and a shadow band at `shadow` (0-1)."""
    h = int(w * 0.5); p = Pen(w, h); cx, cy, R = w / 2, -h * 0.55, w * 0.62
    p.rect([2, 2, w - 2, h - 2], (230, 186, 140), lw=5, r=14)
    for k in range(0, 61):
        a = math.radians(-60 + k * 2); x0, y0 = cx + R * math.sin(a), cy + R * math.cos(a)
        L = 46 if k % 5 == 0 else 22
        x1, y1 = cx + (R + L) * math.sin(a), cy + (R + L) * math.cos(a)
        p.line([(x0, y0), (x1, y1)], (120, 80, 54), 4 if k % 5 == 0 else 2)
    a = math.radians(-60 + 120 * shadow); x0, y0 = cx + (R - 30) * math.sin(a), cy + (R - 30) * math.cos(a)
    x1, y1 = cx + (R + 80) * math.sin(a), cy + (R + 80) * math.cos(a)
    p.line([(x0, y0), (x1, y1)], (60, 40, 30, 200), 22)
    return p.img()


def time_card(rows, hot=-1, w=840, title='DELHI SUNRISE'):
    """A white card of (label, time) rows; the `hot` row is gold."""
    rh = 104; h = 120 + rh * len(rows); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=26)
    im = p.img(); tt = text_img(title, 'anton', 52, INK); im.alpha_composite(tt, (int(w / 2 - tt.width / 2), 28))
    for k, (lab, tm) in enumerate(rows):
        y = 110 + k * rh
        if k == hot: ImageDraw.Draw(im).rounded_rectangle([24, y, w - 24, y + rh - 14], radius=18, fill=GOLD + (255,))
        a = ptext(lab, 40, INK); b = text_img(tm, 'anton', 70, RED if k == hot else INK)
        im.alpha_composite(a, (50, int(y + (rh - 14) / 2 - a.height / 2))); im.alpha_composite(b, (int(w - 50 - b.width), int(y + (rh - 14) / 2 - b.height / 2)))
    return im


def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def dim(c, a=150, col=NAV): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def glow(c, x, y, r, col=HOT, a=60):
    def fn(d, lay):
        for k in range(6, 0, -1):
            rr = r * k / 6; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(a * (1.2 - k / 6)),))
    overlay(c, fn)


LAY = {L: dawn_layers(1500, 5, L) for L in (0.0, 0.35, 0.7)}
SPACE = night_sky(1500, H, 21, 320, (4, 6, 16), (16, 18, 40))
JSKY = sky(W, H, (170, 196, 220), (246, 226, 190))
YANTRA = samrat_yantra(1000)


def dawn(c, t, L=0.0, x=200, zoom=1.0, sun_y=1150, sun_x=None, rays=False):
    sk, fg = LAY[L]
    c.alpha_composite(view(sk, x=x, zoom=zoom))
    sx = sun_x if sun_x is not None else 640
    glow(c, sx, sun_y, 420, (255, 180, 110), 50)
    if rays: sun_rays(c, sx, sun_y, 200, 1400, t, n=14, a=40)
    paste(c, sun_disc(300), sx, sun_y)
    c.alpha_composite(view(fg, x=x, zoom=zoom))


def people(c, t, x0=260):
    on_ground(c, person('elder', h=320, skin=2), x0, dy=24)
    on_ground(c, person('woman', shirt=(176, 64, 96), h=320, skin=1), x0 + 520, dy=24)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    z = 1.0 + 0.05 * t / 7
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    dawn(c, t, 0.0, x=200, zoom=z, sun_y=960 - 6 * t)
    paste(c, wall_clock(150, 7 + 10 / 60 + t / 60), 860 + sh, 760, scale=hit_scale(t, 0.0, 0.35))
    paste(c, banner(('YOUR MORNINGS ARE', 'GETTING DARKER'), 112, gold_words=('DARKER',)), W / 2 + sh, 470)
    if t >= cu['a2']:
        pop_in(c, calendar_page('DEC', '22', 300), 260, 800, t, cu['a2'] + 0.1, rot=-4)
        pin(c, 'SHORTEST DAY: PASSED', 'gold', 50, W / 2, 1000, t, cu['a2'] + 0.9)
    if t >= cu['a3']:
        q2 = prog(t, cu['a3'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(10, 12, 24, int(90 * eo(q2)))))
        stamp(c, 'SO WHY?', W / 2, 1230, t, cu['a3'] + 1.5, 120, GOLD, rot=-4)


def s_delhi(c, t, cu):
    L = 0.35
    dawn(c, t, L, x=100 + 160 * eio(t / 16), zoom=1.02, sun_y=900 - 3 * t)
    people(c, t, 230)
    if t < cu['b6']: pin(c, 'NEW DELHI', 'dark', 52, W / 2, 330, t, cu['b1'] + 0.05)
    rows = (('TUE 22 DEC · SHORTEST DAY', '7:10'), ('TODAY · 26 DEC', '7:12'), ('MID-JANUARY', '~7:15'))
    if t < cu['b5']:
        n = 1 if t < cu['b3'] else (2 if t < cu['b4'] else 3)
        hot = n - 1
        card = time_card(rows[:n], hot=hot)
        pop_in(c, card, W / 2, 430 + card.height / 2, t, cu['b2'] + 0.2)
        hr = 7 + (10 if n == 1 else (12 if n == 2 else 15)) / 60
        paste(c, wall_clock(110, hr), 930, 400 + 0 * t)
        if t >= cu['b4']: pin(c, 'LATEST SUNRISE OF THE YEAR', 'red', 44, W / 2, 1000, t, cu['b4'] + 2.0)
    elif t < cu['b6']:
        card = time_card((('NOV-END / EARLY DEC', '~5:23 PM'), ('TODAY · 26 DEC', '5:31 PM')), hot=1, title='DELHI SUNSET')
        pop_in(c, card, W / 2, 430 + card.height / 2, t, cu['b5'] + 0.1)
        pin(c, 'EVENINGS: LATER SINCE EARLY DEC', 'gold', 44, W / 2, 900, t, cu['b5'] + 1.6)
    else:
        q = eo(prog(t, cu['b6'] + 0.2, 1.4))
        def bar(d, lay):
            x0 = 160 + 120 * q; x1 = 920 + 120 * q
            d.rounded_rectangle([120, 640, 960, 700], radius=30, fill=(30, 32, 52, 200))
            d.rounded_rectangle([min(x0, 940), 640, min(x1, 960), 700], radius=30, fill=GOLD + (255,))
        overlay(c, bar)
        paste(c, ptext('SUNRISE', 34, (255, 255, 255)), 200 + 100 * q, 760); paste(c, ptext('SUNSET', 34, (255, 255, 255)), 880, 760)
        pop_in(c, banner(('THE WHOLE DAY', 'IS SLIDING LATER'), 96, gold_words=('SLIDING', 'LATER')), W / 2, 470, t, cu['b6'] + 0.1)
    src_pill(c, 'Sunrise and sunset: sunrise-sunset.org (26 Dec 2026); Jan and early-Dec times: NOAA solar formula',
             alpha=eo(prog(t, cu['b2'], 0.3)), y=1395)


def s_jaipur(c, t, cu):
    c.alpha_composite(view(JSKY, x=0, zoom=1.0 + 0.04 * t / 20))
    def ground(d, lay): d.rectangle([0, 1300, W, H], fill=(214, 190, 150, 255)); d.rectangle([0, 1296, W, 1304], fill=INK + (255,))
    overlay(c, ground)
    if t < cu['j4']:
        q = eo(prog(t, cu['j2'], 1.2))
        paste(c, YANTRA, 540, 1310 - YANTRA.height / 2 + 40 * (1 - q), alpha=max(0.25, q))
        on_ground(c, person('elder', shirt=(240, 236, 226), h=140, skin=2), 200, dy=-60, ground=1300)
        if t >= cu['j1']: pin(c, 'JAIPUR', 'dark', 56, W / 2, 340, t, cu['j1'] + 0.1)
        if t >= cu['j2']:
            pin(c, 'SAWAI JAI SINGH II', 'light', 44, W / 2, 440, t, cu['j2'] + 0.4)
            pop_in(c, card_text(('27 METRES',), 440, 90, 'about 88 feet'), 800, 620, t, cu['j2'] + 2.6, extra=hit_scale(t, cu['j2'] + 3.0))
        if t >= cu['j3']: pin(c, "WORLD'S BIGGEST STONE SUNDIAL", 'gold', 46, W / 2, 1180, t, cu['j3'] + 0.3)
    else:
        sh = 0.3 + 0.4 * ((t - cu['j4']) / 14)
        paste(c, quadrant(860, round(sh, 3)), W / 2, 640)
        if t < cu['j5']:
            pin(c, 'THE SHADOW = SUN TIME', 'dark', 48, W / 2, 380, t, cu['j4'] + 0.1)
            pop_in(c, card_text(('~2 SECONDS',), 520, 90, 'said to be its accuracy'), W / 2, 1060, t, cu['j4'] + 1.8)
        elif t < cu['j6']:
            paste(c, phone(300, ('12:27',), 1), 860, 1060, rot=6)
            stamp(c, 'NOT PHONE TIME', 420, 1060, t, cu['j5'] + 1.3, 90, RED, rot=-6)
        else:
            dim(c, 120, (40, 32, 24))
            pop_in(c, card_text(('+ YOUR PLACE ON THE MAP',), 860, 60), W / 2, 960, t, cu['j6'] + 0.9)
            if t >= cu['j7']:
                pop_in(c, card_text(('+ A SHIFT THAT', 'CHANGES DAILY'), 860, 70, col=RED), W / 2, 1180, t, cu['j7'] + 0.6, extra=hit_scale(t, cu['j7'] + 1.0))
    src_pill(c, 'Source: Wikipedia (Jantar Mantar, Jaipur: completed 1734, 27 m, ~2 s, UNESCO 2010); jantarmantar.org',
             alpha=eo(prog(t, cu['j2'], 0.3)), y=1395)


def s_clock(c, t, cu):
    dawn(c, t, 0.7, x=300, zoom=1.04, sun_y=820, rays=True); dim(c, 110, (14, 16, 30))
    if t < cu['m2']:
        paste(c, wall_clock(200, 12 + (t * 0.8) % 12), 540, 700)
        pop_in(c, card_text(('24:00:00',), 560, 110, 'every day, by your clock'), 540, 1060, t, cu['m1'] + 1.8)
    else:
        paste(c, wall_clock(150, 12), 290, 620)
        paste(c, sun_disc(240), 790, 620, scale=1 + 0.04 * math.sin(t * 3))
        paste(c, ptext('CLOCK', 40, (255, 255, 255)), 290, 820); paste(c, ptext('SUN', 40, (255, 255, 255)), 790, 820)
        if t >= cu['m3']:
            pop_in(c, card_text(('24 H', '+ ~30 SECONDS'), 640, 90, 'noon to noon, around now', col=RED), W / 2, 1100, t, cu['m3'] + 1.6, extra=hit_scale(t, cu['m3'] + 2.0))
        else:
            stamp(c, 'NOT 24 HOURS', W / 2, 1060, t, cu['m2'] + 0.3, 96, RED, rot=-5)
    src_pill(c, 'Source: US Naval Observatory: mid-Nov to early Feb, solar days run long "by ... a half minute"',
             alpha=eo(prog(t, cu['m3'], 0.3)), y=1395)


SUNX, SUNY = 360, 780
A_, B_ = 380, 270
C_ = 150  # exaggerated: the real orbit is almost a circle


def orbit_xy(E): return SUNX + C_ + A_ * math.cos(E), SUNY + B_ * math.sin(E)


def s_orbit(c, t, cu):
    c.alpha_composite(view(SPACE, x=300))
    twinkle(c, t, seed=13, y1=1300)
    if t < cu['o2']:
        paste(c, sun_disc(220), 200, 760)
        g = earth_globe(360); paste(c, g, 650, 760)
        def axis(d, lay):
            a = math.radians(23.4); dx, dy = math.sin(a) * 300, math.cos(a) * 300
            d.line([(650 - dx, 760 + dy), (650 + dx, 760 - dy)], fill=(255, 255, 255, 230), width=8)
            d.line([(650, 520), (650, 1000)], fill=(255, 255, 255, 90), width=4)
        overlay(c, axis)
        pin(c, 'TILTED ~23°', 'gold', 50, 650, 1120, t, cu['o1'] + 1.2)
    else:
        def orbit(d, lay):
            for k in range(90):
                if k % 2: continue
                a0, a1 = k / 90 * 2 * math.pi, (k + 1) / 90 * 2 * math.pi
                d.line([orbit_xy(a0), orbit_xy(a1)], fill=(240, 200, 120, 200), width=4)
        overlay(c, orbit)
        paste(c, sun_disc(200), SUNX, SUNY)
        if t < cu['o3']: E = math.pi * 0.2 + t * 0.9
        else: E = math.pi + 0.15 * math.sin((t - cu['o3']) * 0.6)   # parked near perihelion (left, by the sun)
        if t >= cu['o5']: E = math.pi
        x, y = orbit_xy(E)
        if t >= cu['o4'] and t < cu['o5']:
            def speed(d, lay):
                for k in range(4): d.line([(x + 60 + k * 26, y - 50 + k * 30), (x + 160 + k * 26, y - 70 + k * 30)], fill=(255, 255, 255, 180), width=5)
            overlay(c, speed)
        spin = (t * 40) if t >= cu['o5'] else 0
        paste(c, earth_globe(130), x, y, rot=spin)
        if t >= cu['o5']:
            def arrow(d, lay):
                d.arc([x - 110, y - 110, x + 110, y + 110], 200, 330, fill=GOLD + (255,), width=10)
                d.polygon([(x + 95, y - 70), (x + 120, y - 20), (x + 70, y - 30)], fill=GOLD + (255,))
            overlay(c, arrow)
            pin(c, 'A LITTLE EXTRA TURN', 'gold', 50, W / 2, 1180, t, cu['o5'] + 1.4)
        if t < cu['o3']:
            pin(c, 'AN OVAL (DRAWN STRETCHED)', 'dark', 42, W / 2, 380, t, cu['o2'] + 1.4)
        elif t < cu['o5']:
            pin(c, '3 JAN 2027 · CLOSEST', 'gold', 54, W / 2, 380, t, cu['o3'] + 0.3)
            pop_in(c, card_text(('14.7 CRORE KM',), 600, 84, 'from the sun'), W / 2, 1150, t, cu['o3'] + 1.4)
            if t >= cu['o4']: pin(c, 'FASTEST: ~30 KM A SECOND', 'red', 46, W / 2, 1320 - 60, t, cu['o4'] + 0.6)
    src_pill(c, 'Source: EarthSky (Dec 2026): perihelion 3 Jan 2027, 147,104,592 km, ~30.5 km/s; USNO: tilt + oval orbit',
             alpha=eo(prog(t, cu['o2'], 0.3)), y=1395)


def xt(h): return 180 + (h - 6) / 12 * 720


def s_slide(c, t, cu):
    dawn(c, t, 0.35, x=260 - 120 * eio(t / 12), zoom=1.03, sun_y=900); dim(c, 130, (14, 16, 30))
    q = eio(prog(t, cu['c1'] + 0.4, cu['c3'] - cu['c1']))
    rise_, noon, set_ = 7 + 10 / 60 + 5 / 60 * q, 12 + 19 / 60 + 10 / 60 * q, 17 + 29 / 60 + 14 / 60 * q
    def chart(d, lay):
        d.rounded_rectangle([90, 520, 990, 940], radius=26, fill=(252, 250, 246, 245), outline=INK + (255,), width=4)
        d.line([(120, 820), (960, 820)], fill=INK + (255,), width=4)
        for hh in range(6, 19, 2):
            x = xt(hh); d.line([(x, 812), (x, 832)], fill=INK + (255,), width=3)
        d.rounded_rectangle([xt(rise_), 700, xt(set_), 790], radius=20, fill=GOLD + (255,), outline=INK + (255,), width=3)
        xn = xt(noon); d.line([(xn, 680), (xn, 800)], fill=RED + (255,), width=6)
    overlay(c, chart)
    for hh, lab in ((6, '6 AM'), (12, 'NOON'), (18, '6 PM')): paste(c, ptext(lab, 28, INK), xt(hh), 870)
    paste(c, text_img(f'{int(rise_)}:{int(round((rise_ % 1) * 60)):02d}', 'anton', 50, INK), xt(rise_) + 20, 650)
    paste(c, text_img(f'{int(set_) - 12}:{int(round((set_ % 1) * 60)):02d}', 'anton', 50, INK), xt(set_) - 30, 650)
    paste(c, text_img('22 DEC' if q < 0.5 else '12 JAN', 'anton', 54, RED), W / 2, 580)
    if t < cu['c2']:
        pin(c, 'NOON SLIPS ~30 SECONDS A DAY', 'gold', 46, W / 2, 1060, t, cu['c1'] + 0.6)
    elif t < cu['c3']:
        pin(c, 'THE DAY GROWS: SECONDS AT FIRST', 'light', 44, W / 2, 1060, t, cu['c2'] + 0.3)
    else:
        stamp(c, 'THE SLIP WINS', W / 2, 1080, t, cu['c3'] + 0.3, 100, RED, rot=-5)
        if t >= cu['c4']: pin(c, 'LATEST SUNRISE: MID-JANUARY', 'gold', 46, W / 2, 1250, t, cu['c4'] + 0.4)
    pin(c, 'DELHI, BY THE CLOCK', 'dark', 44, W / 2, 400, t, cu['c1'] + 0.1)
    src_pill(c, 'Delhi times: NOAA solar formula, matching sunrise-sunset.org for 26 Dec to under 20 s',
             alpha=eo(prog(t, cu['c1'], 0.3)), y=1395)


def s_end(c, t, cu):
    dawn(c, t, 0.7, x=240, zoom=1.06, sun_y=900, rays=True); dim(c, 80, (8, 10, 24))
    k0 = cu['k1']; kick = k0 + 1.05; last = k0 + 2.3
    p1 = prog(t, k0, 0.3)
    paste(c, banner(("THE SUN ISN'T LATE.",), 92), W / 2, 375, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('YOUR CLOCK', 'IS TOO STRICT.'), 170, gold_words=('CLOCK', 'STRICT')), W / 2, 760, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, last + 0.3, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (960, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 959, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext("Know a morning walker who's noticed this?", 36, (255, 255, 255)), (36, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 100))
        paste(c, box, W / 2, 1180, alpha=eo(qb))


FN = {'hook': s_hook, 'delhi': s_delhi, 'jaipur': s_jaipur, 'clock': s_clock, 'orbit': s_orbit, 'slide': s_slide, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year='1734' if name == 'jaipur' else None, sepia_amt=0.75 if name == 'jaipur' else 0.0)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a2'] + 0.1, 'tick'), (S_['a2'] + 0.9, 'tick'), (S_['a3'] + 1.5, 'stamp')]
    ev += [(S_['b1'] + 0.05, 'tick'), (S_['b2'] + 0.2, 'tick'), (S_['b3'] + 0.05, 'tick'), (S_['b4'] + 0.05, 'tick'), (S_['b4'] + 2.0, 'hit'),
           (S_['b5'] + 0.1, 'tick'), (S_['b5'] + 1.6, 'tick'), (S_['b6'] + 0.2, 'rise')]
    ev += [(S_['j1'] + 0.1, 'tick'), (S_['j2'] + 0.2, 'rise'), (S_['j2'] + 3.0, 'hit'), (S_['j3'] + 0.3, 'tick'), (S_['j4'] + 1.8, 'tick'),
           (S_['j5'] + 1.3, 'stamp'), (S_['j6'] + 0.9, 'tick'), (S_['j7'] + 1.0, 'hit')]
    ev += [(S_['m1'] + 1.8, 'tick'), (S_['m2'] + 0.3, 'stamp'), (S_['m3'] + 2.0, 'hit')]
    ev += [(S_['o1'] + 1.2, 'tick'), (S_['o2'] + 1.4, 'tick'), (S_['o3'] + 0.3, 'hit'), (S_['o3'] + 1.4, 'tick'), (S_['o4'] + 0.6, 'whoosh'),
           (S_['o5'] + 1.4, 'tick')]
    ev += [(S_['c1'] + 0.4, 'rise'), (S_['c1'] + 0.6, 'tick'), (S_['c2'] + 0.3, 'tick'), (S_['c3'] + 0.3, 'stamp'), (S_['c4'] + 0.4, 'tick')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 1.05, 'hit'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=61, drop=S_['k1'] - 0.4)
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
