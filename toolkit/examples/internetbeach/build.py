"""Internet beach reel (18 Dec 2026, 1:30 PM): at least 13 of India's ~18 undersea cables land at Versova; India owns no repair ship.
Illustrated style, ~98 s. python3 build.py info | still <t>... | sheet <name> <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/beach'
LINES = json.load(open('/home/claude/tts/beach.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('rumour', ['b1', 'b2', 'b3', 'b4']), ('cable', ['c1', 'c2', 'c3', 'c4', 'c5']), ('egypt', ['d1', 'd2', 'd3', 'd4', 'd5']),
          ('fix', ['e1', 'e2', 'e3', 'e4']), ('noship', ['f1', 'f2', 'f3', 'f4']), ('roads', ['g1', 'g2', 'g3']), ('plan', ['h1', 'h2', 'h3']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': 'On Monday, a post said the internet would shut down in 42 hours.', 'b2': 'Over 22 million views. Then the clock ran out.', 'c4': 'India has about 18 of them.',
            'c5': 'At least 13 come ashore at Versova, on just 6 kilometres of beach.', 'd1': 'Has it ever gone wrong? January 2008.', 'e4': 'In 2008, both cables were fixed in about 10 days.',
            'h2': 'The reported cost? ₹3,000 to ₹4,000 crore.'})
BLUE_T, ORNG, OK_C = (58, 98, 158), (222, 128, 48), (46, 160, 90)
BEACH, SEA = seabed_world(), sea_section()
BX = 420                                                              # camera x on the beach world
CP = [cable_pts(i) for i in range(7)]


# ------------------------------------------------------------------ helpers
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(10, 22, 44)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def src(c, s, t, t0): src_pill(c, s, alpha=eo(prog(t, t0, 0.3)), y=1395)
@functools.lru_cache(maxsize=32)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub: ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-5, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
def rope(c, pts, col=(44, 44, 52), w=15, inner=GOLD, iw=8):
    overlay(c, lambda d, lay: (d.line(pts, fill=col + (255,), width=w, joint='curve'), d.line(pts, fill=inner + (255,), width=iw, joint='curve') if inner else None))
def pulses(c, pts, t, n=3, speed=0.35, upto=1.0, frm=0.0, seed=0.0):
    """light_pulses() drawn in one layer; frm/upto keep the dots between two points of the path."""
    def fn(d, lay):
        for k in range(n):
            u = (t * speed + k / n + seed) % 1.0
            if frm <= u <= upto:
                x, y = pts[int(u * (len(pts) - 1))]; d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(255, 250, 210, 90)); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 252, 226, 255))
    overlay(c, fn)
def beach(c, t, x=BX, y=0, zoom=1.0, cut=None, live=True):
    """The beach with light running up its cables; cut = (path fraction, time) stops it there."""
    c.alpha_composite(view(BEACH, x=x, zoom=zoom))
    if not live or zoom > 1.001: return
    def fn(d, lay):
        for i in range(0, 7):
            for k in range(3):
                u = (t * 0.30 + k / 3 + i * 0.137) % 1.0
                if cut is not None and u > cut: continue
                a, b = CP[i][int(u * (len(CP[i]) - 1))]; a -= x
                d.ellipse([a - 14, b - 14, a + 14, b + 14], fill=(255, 250, 210, 80)); d.ellipse([a - 7, b - 7, a + 7, b + 7], fill=(255, 252, 226, 255))
    overlay(c, fn)
def ship_at(c, im, x, surface, t, rot=0): paste(c, im, x, surface - im.height * 0.86 + im.height / 2 + 5 * math.sin(t * 1.9), rot=rot + 1.2 * math.sin(t * 1.4))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    snap = cu['a2'] + 0.75; gone = t >= snap
    sh = math.sin(t * 34) * 10 * (1 - prog(t, 0, 0.35)) + (math.sin(t * 40) * 12 * (1 - prog(t, snap, 0.4)) if gone else 0)
    beach(c, t, x=int(BX + 20 * math.sin(t * .5)), cut=0.36 if gone else None)
    if gone:
        spark(c, 330, 1180, t, 70 * (0.7 + 0.3 * eo(prog(t, snap, 0.3))))
    paste(c, banner(("YOUR INTERNET'S WEAK SPOT",), 78), W / 2 + sh, 338, scale=hit_scale(t, 0.0, 0.3))
    paste(c, banner(('ONE', 'BEACH'), 162, gold_words=('ONE', 'BEACH'), w=430), 300 + sh, 790, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.015 * math.sin(t * 4)))
    if t < cu['a2']:
        q = prog(t, 1.35, 0.3); r = 70 + 14 * math.sin(t * 7)
        if q > 0: overlay(c, lambda d, lay: d.ellipse([846 - r, 600 - r, 846 + r, 600 + r], outline=(229, 72, 77, int(255 * q)), width=12))
    else: pin(c, 'WHO FIXES THEM?', 'gold', 60, 700, 1290, t, cu['a2'] + 1.1)
    src(c, '"At least 13" of about 18 undersea cables land at Versova (Takshashila, Jul 2026; Business Standard, Nov 2026)', t, 0.6)


@functools.lru_cache(maxsize=2)
def _net():
    r = np.random.default_rng(9); P = []
    while len(P) < 30:
        x, y = r.uniform(90, 990), r.uniform(430, 1250)
        if all((x - a) ** 2 + (y - b) ** 2 > 130 ** 2 for a, b in P): P.append((x, y))
    E_ = set()
    for i, a in enumerate(P):
        near = sorted(range(len(P)), key=lambda j: (P[j][0] - a[0]) ** 2 + (P[j][1] - a[1]) ** 2)[1:4]
        for j in near: E_.add((min(i, j), max(i, j)))
    return P, sorted(E_)
@functools.lru_cache(maxsize=1)
def _room(): return living_room(night=True)
def clock_face(c, s, x, y, col, scale=1.0):
    b = Image.new('RGBA', (640, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle([3, 3, 636, 186], radius=26, fill=(16, 18, 26, 250), outline=col + (255,), width=7)
    im = text_img(s, 'anton', 120, col); b.alpha_composite(im, (320 - im.width // 2, 95 - im.height // 2)); paste(c, b, x, y, scale=scale)


def s_rumour(c, t, cu):
    if t < cu['b3']:
        c.alpha_composite(view(_room(), x=100 + 50 * eio(t / 8))); dim(c, 120)
        pop_in(c, post_card('A viral post on X', 'Mon 14 Dec 2026, 1:55 AM IST', 'In 42 hours, the / Internet will / shut down.'), W / 2, 560, t, 0.05)
        out = prog(t, cu['b2'] + 1.9, 0.9)                              # the clock runs out
        left = 42 * 3600 * (1 - eio(prog(t, cu['b1'] + 2.6, cu['b2'] + 2.9 - cu['b1'] - 2.6))); s = f'{int(left // 3600):02d}:{int(left % 3600 // 60):02d}:{int(left % 60):02d}'
        if t > cu['b1'] + 2.2: clock_face(c, s, W / 2, 960, (229, 72, 77) if left > 0 else (120, 200, 140), scale=hit_scale(t, cu['b1'] + 2.2))
        if t >= cu['b2']: pin(c, f'{22 * eo(prog(t, cu["b2"], 1.2)):.0f} MILLION+ VIEWS', 'gold', 58, W / 2, 1180, t, cu['b2'])
        src(c, 'Yahoo / Men\'s Journal (15 Dec 2026); WION (14 Dec 2026)', t, cu['b1'] + 0.5)
    elif t < cu['b4']:
        c.paste(Image.new('RGBA', (W, H), (18, 26, 48, 255))); P, E_ = _net(); u = t - cu['b3']; dead = 12; kill = prog(t, cu['b3'] + 1.2, 0.2)
        def fn(d, lay):
            for k, (i, j) in enumerate(E_):
                off = kill > 0 and dead in (i, j); d.line([P[i], P[j]], fill=(90, 60, 66, 255) if off else (84, 130, 190, 255), width=5)
                if not off:
                    f = (u * 0.9 + k * 0.31) % 1; x, y = P[i][0] + (P[j][0] - P[i][0]) * f, P[i][1] + (P[j][1] - P[i][1]) * f; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 246, 190, 255))
            for i, (x, y) in enumerate(P):
                off = kill > 0 and i == dead; r = 30; d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 60, 64, 255) if off else (46, 160, 90, 255), outline=(240, 240, 236, 255), width=5)
                if off: cross(d, x, y, 30, (255, 220, 210), 8)
        overlay(c, fn)
        pin(c, 'NOTHING HAPPENED', 'light', 56, W / 2, 330, t, cu['b3'] + 0.05); fstamp(c, 'NO SINGLE OFF SWITCH', W / 2, 840, t, cu['b3'] + 1.6, 96, OK_C, rot=-4)
        src(c, 'Experts call a worldwide shutdown "practically impossible" (Yahoo / Men\'s Journal, 15 Dec 2026)', t, cu['b3'] + 0.4)
    else:
        u = t - cu['b4']; beach(c, t, x=BX, zoom=1.0)
        fstamp(c, 'CHOKE POINT', 300, 800, t, cu['b4'] + 0.9, 92, RED, rot=-4)
        r = 80 + 26 * ((u * 1.3) % 1); overlay(c, lambda d, lay: d.ellipse([820 - r, 600 - r, 820 + r, 600 + r], outline=(229, 72, 77, int(255 * (1 - (u * 1.3) % 1))), width=14))
        arrow(c, 420, 720, 735, 625, eo(prog(t, cu['b4'] + 1.2, 0.4)), RED, 16)


@functools.lru_cache(maxsize=1)
def _night():
    c = night_sky(W, H, 5, 200, (12, 18, 44), (52, 62, 108)).copy(); p = Pen(W, H); p.rect([-10, 1190, W + 10, H], (44, 58, 78), ol=None); c.alpha_composite(p.img()); paste(c, house(330, (206, 180, 150), (136, 66, 56)), 540, 1060); return c
@functools.lru_cache(maxsize=20)
def cable_icon(on, s=86):
    p = Pen(s, s); p.ell([3, 3, s - 3, s - 3], GOLD if on else (92, 104, 126), lw=4); p.ell([s * .24, s * .24, s * .76, s * .76], (212, 124, 66) if on else (70, 80, 100), lw=3); p.ell([s * .4, s * .4, s * .6, s * .6], (255, 252, 230) if on else (120, 130, 150), ol=None); return p.img()


def s_cable(c, t, cu):
    if t < cu['c2']:
        c.alpha_composite(_night()); twinkle(c, t); x = 300 + 60 * t; paste(c, ir_satellite(330), x, 470, rot=8 + 2 * math.sin(t))
        n = prog(t, cu['c1'] + 0.3, 0.6)
        def fn(d, lay):
            for k in range(0, 14, 1):
                if (k + int(t * 8)) % 2 and k / 14 < n: f0, f1 = k / 14, (k + .8) / 14; d.line([(x + (540 - x) * f0, 560 + 380 * f0), (x + (540 - x) * f1, 560 + 380 * f1)], fill=(255, 226, 120, 230), width=9)
        overlay(c, fn); fstamp(c, 'MOSTLY NOT', W / 2, 760, t, cu['c1'] + 2.3, 130, RED)
        src(c, 'Undersea cables carry 95 to 99% of data between continents (Business Standard, Nov 2026)', t, cu['c1'] + 0.4)
    elif t < cu['c3']:
        c.alpha_composite(view(SEA, x=120 + 90 * eio((t - cu['c2']) / 4))); pts = [(x, 1236 + 10 * math.sin(x * .012 + 1)) for x in range(-20, W + 40, 20)]; rope(c, pts, w=30, inner=(92, 92, 108), iw=16); pulses(c, pts, t, n=5, speed=0.5)
        q = prog(t, cu['c2'] + 0.9, 0.4)
        if q > 0:
            cx, cy, r0 = 470, 810, 210
            def dr(d, lay):
                X, Y = cx - 99, cy - 99; d.ellipse([X - r0, Y - r0, X + r0, Y + r0], fill=(24, 30, 48, int(245 * q)))
                for k, cc in enumerate(((64, 160, 240), (250, 190, 60), (90, 200, 120), (240, 90, 90), (190, 130, 240))):
                    yy = Y + (k - 2) * 62; hw = math.sqrt(max(0, r0 ** 2 - (yy - Y) ** 2)) - 8; d.line([(X - hw, yy), (X + hw, yy)], fill=cc + (int(255 * q),), width=10)
                    f = (t * 1.1 + k * .23) % 1; px = X - hw + 2 * hw * f; d.ellipse([px - 13, yy - 13, px + 13, yy + 13], fill=(255, 255, 240, int(255 * q)))
            overlay(c, dr); paste(c, magnifier(680), cx, cy, alpha=q)
        pin(c, 'LIGHT, INSIDE GLASS', 'gold', 54, W / 2, 420, t, cu['c2'] + 1.2); pin(c, 'THIN AS A HAIR', 'light', 50, 800, 1010, t, cu['c2'] + 2.3)
        src(c, 'TeleGeography, Submarine Cable FAQs', t, cu['c2'] + 0.4)
    elif t < cu['c4']:
        c.alpha_composite(view(SEA, x=210)); dim(c, 70); u = t - cu['c3']
        a, b = eo(prog(u, 0, 0.4)), eo(prog(u, 1.0, 0.4))
        paste(c, cable_cutaway(900, 170), 470 - 900 * (1 - a), 640); paste(c, garden_hose(900, 170), 470 - 900 * (1 - b), 960)
        pin(c, 'UNDERSEA CABLE', 'dark', 46, 330, 500, t, cu['c3'] + 0.2); pin(c, 'GARDEN HOSE', 'light', 46, 290, 820, t, cu['c3'] + 1.3)
        pin(c, 'ABOUT THE SAME WIDTH', 'gold', 54, W / 2, 1150, t, cu['c3'] + 1.8)
        src(c, 'In the deep sea; thicker, armoured and buried near the shore (TeleGeography). Simplified drawing.', t, cu['c3'] + 0.3)
    else:
        beach(c, t)
        n_on = 13 * eio(prog(t, cu['c5'] + 0.1, 1.0)) if t >= cu['c5'] else 0
        overlay(c, lambda d, lay: d.rounded_rectangle([40, 250, 1040, 520], radius=28, fill=(14, 20, 36, 235), outline=GOLD + (255,), width=5))
        for k in range(18):
            q = prog(t, cu['c4'] + 0.03 * k, 0.25)
            if q > 0: on = k < n_on; paste(c, cable_icon(on), 108 + (k % 9) * 108, 328 + (k // 9) * 116, scale=(0.5 + 0.5 * back(q)), alpha=q)
        if t < cu['c5']: pin(c, 'ABOUT 18 CABLES', 'light', 50, 330, 800, t, cu['c4'] + 0.5)
        else:
            q = prog(t, cu['c5'] + 0.5, 0.35)
            if q > 0: paste(c, banner(('13+',), 190, gold_words=('13+',), w=400), 300, 790, scale=1.5 - 0.5 * eo(q), alpha=eo(q * 1.4))
            pin(c, 'ON ONE BEACH', 'gold', 46, 300, 975, t, cu['c5'] + 1.0)
            p = eo(prog(t, cu['c5'] + 2.4, 0.5))
            if p > 0:
                overlay(c, lambda d, lay: (d.line([(540 - 440 * p, 1330), (540 + 440 * p, 1330)], fill=(196, 52, 44, 255), width=14), [d.line([(540 + s * 440 * p, 1300), (540 + s * 440 * p, 1360)], fill=(196, 52, 44, 255), width=14) for s in (-1, 1)]))
                pin(c, 'VERSOVA: ABOUT 6 KM', 'red', 48, 560, 1265, t, cu['c5'] + 2.5)
        src(c, 'Takshashila (Jul 2026); Business Standard (Nov 2026). Counts vary from 17 to 19. Not to scale.', t, cu['c4'] + 0.3)


# the route sketch: India -> Egypt -> Europe, and India -> Singapore
ROUTE_W = curve([(800, 960), (640, 1090), (440, 1000), (330, 800), (270, 620), (210, 470)])
ROUTE_W2 = curve([(800, 980), (620, 1150), (400, 1050), (290, 810), (235, 630), (170, 480)])
def route_board(c, t, cut=0.0, lit=True):
    c.alpha_composite(sea_board())
    rope(c, ROUTE_W); rope(c, ROUTE_W2, inner=ORNG)
    paste(c, land_blob('EUROPE', 420, 200, seed=4, size=48), 220, 440); paste(c, land_blob('EGYPT', 250, 160, (240, 210, 150), seed=2, size=42), 160, 850)
    paste(c, land_blob('INDIA', 380, 420, (214, 232, 190), seed=9, size=62), 830, 850)
    up = 0.72 if cut else 1.0
    if lit: pulses(c, ROUTE_W, t, n=4, speed=0.4, upto=up); pulses(c, ROUTE_W2, t, n=4, speed=0.4, upto=up, seed=0.13)


def s_egypt(c, t, cu):
    if t < cu['d2']:
        c.alpha_composite(view(SEA, x=60 + 50 * t / 4)); pop_in(c, calendar_page('JANUARY 2008', 'WED 30', 520, crossed=29), W / 2, 760, t, cu['d1'] + 0.9, rot=-2)
        if t < cu['d1'] + 1.0: pin(c, 'HAS IT EVER GONE WRONG?', 'light', 58, W / 2, 760, t, cu['d1'])
    elif t < cu['d4']:
        s1, s2 = cu['d2'] + 1.45, cu['d2'] + 2.0; cut = t >= s1; route_board(c, t, cut=1.0 if cut else 0)
        if cut: x, y = ROUTE_W[int(.74 * len(ROUTE_W))]; spark(c, x, y, t, 50 * hit_scale(t, s1))
        if t >= s2: x, y = ROUTE_W2[int(.81 * len(ROUTE_W2))]; spark(c, x, y, t + .3, 50 * hit_scale(t, s2))
        if t < cu['d3']: pin(c, '2 CABLES, 1 MORNING', 'red', 56, 700, 590, t, s2)
        else: pin(c, "INDIA'S ROAD TO EUROPE", 'gold', 50, 690, 590, t, cu['d3'] + 0.1)
        src(c, 'Cuts near Alexandria, Egypt, 30 Jan 2008 (RIPE NCC). A sketch, not a map to scale.', t, cu['d2'] + 0.2)
    elif t < cu['d5']:
        c.alpha_composite(sea_board()); dim(c, 120); u = t - cu['d4']; f = 1 - 0.5 * eio(prog(u, 0.45, 0.8))
        x0, x1, y0, y1 = 330, 750, 480, 1180; n = 10
        overlay(c, lambda d, lay: [d.rounded_rectangle([x0, y1 - (k + 1) * 70 + 8, x1, y1 - k * 70], radius=12, fill=(GOLD if k < f * n - .01 else (70, 78, 98)) + (255,), outline=INK + (255,), width=5) for k in range(n)])
        pin(c, "INDIA'S BANDWIDTH", 'light', 52, W / 2, 400, t, cu['d4']); fstamp(c, 'HALF, GONE', W / 2, 650, t, cu['d4'] + 1.2, 130, RED)
        src(c, 'ISP Association of India: 50 to 60% lost at first (AP; Computerworld, 31 Jan 2008)', t, cu['d4'] + 0.2)
    else:
        u = t - cu['d5']; x = 180 + 40 * math.sin(u); c.alpha_composite(view(SEA, x=260)); cy = 1238; cut_t = 2.45
        pts = [(a, cy + 12 * math.sin(a * .012 + 2)) for a in range(-20, W + 40, 20)]; rope(c, pts, w=24, iw=13); 
        ax = -60 + 490 * eio(prog(u, 0.3, 2.1)); ship_at(c, trawler(310), 900, 620, t)
        # a big ship dragging its anchor along the floor
        hull = _cargo(); paste(c, hull, ax - 60, 620 - hull.height * .84 + hull.height / 2 + 4 * math.sin(t * 1.7)); overlay(c, lambda d, lay: d.line([(ax + 150, 590), (ax + 40, 1060)], fill=(40, 40, 48, 255), width=9)); paste(c, anchor(250), ax + 30, 1150, rot=-16)
        if u > cut_t: spark(c, ax + 70, cy, t, 62 * hit_scale(u, cut_t)); 
        bx = 930; qn = eo(prog(u, 2.2, 0.8))
        if qn > 0: overlay(c, lambda d, lay: (d.line([(bx - 130, 560), (bx - 90, 620 + 560 * qn)], fill=(40, 40, 48, 255), width=6), [d.line([(bx - 150 + k * 22, 620 + 560 * qn - 60), (bx - 90 + k * 14, 620 + 590 * qn)], fill=(246, 240, 226, 255), width=4) for k in range(7)], [d.line([(bx - 90 + k * 14, 620 + 560 * qn - 60), (bx - 150 + k * 22, 620 + 590 * qn)], fill=(246, 240, 226, 255), width=4) for k in range(7)]))
        pin(c, 'ANCHORS', 'red', 54, 230, 800, t, cu['d5'] + 1.7); pin(c, 'FISHING BOATS', 'gold', 46, 790, 760, t, cu['d5'] + 2.7)
        src(c, "About two-thirds of the world's cable faults (TeleGeography). Egypt said no ship was at the 2008 cut.", t, cu['d5'] + 0.4)


@functools.lru_cache(maxsize=1)
def _cargo():
    w, h = 560, 250; p = Pen(w, h); cols = [(196, 84, 52), (58, 98, 158), (46, 124, 84), (222, 160, 50)]
    for i in range(5):
        for j in range(2 + i % 2): p.rect([150 + i * 66, 112 - j * 36, 214 + i * 66, 148 - j * 36], cols[(i + j) % 4], lw=3)
    p.rect([40, 40, 130, 150], (246, 246, 242), lw=4); [p.rect([52 + k * 24, 56, 68 + k * 24, 74], (120, 176, 206), ol=None) for k in range(3)]
    p.poly([(16, 148), (500, 148), (548, 128), (500, 244), (50, 244)], (70, 66, 78), lw=5); p.poly([(40, 212), (514, 212), (500, 244), (50, 244)], (186, 54, 46), lw=3); return p.img()


def floor_line(x): return 1240 + 10 * math.sin(x * .012 + 2)
def s_fix(c, t, cu):
    SX = 200; ship = cable_ship(620)
    if t < cu['e2']:
        z = 1 + 0.25 * eio(prog(t, 0.1, 2.5)); w_ = SEA; c.alpha_composite(view(w_, x=SX))
        l = [(a, floor_line(a)) for a in range(-20, 500, 20)]; r = [(a, floor_line(a)) for a in range(600, W + 40, 20)]
        rope(c, l, w=26, iw=14); rope(c, r, w=26, iw=14); spark(c, 548, 1225, t, 56); pulses(c, l, t, n=3, speed=.45)
        d_ = eo(prog(t, cu['e1'] + 0.5, 1.4)); overlay(c, lambda d, lay: (d.line([(930, 640), (930, 640 + 560 * d_)], fill=(255, 255, 255, 255), width=9), [d.line([(910, 640 + k * 112), (950, 640 + k * 112)], fill=(255, 255, 255, 255), width=7) for k in range(6) if k / 5 <= d_ + .01]))
        pin(c, 'HOW DO YOU FIX THIS?', 'gold', 60, W / 2, 440, t, cu['e1'] + 0.1); pin(c, 'BOTTOM OF THE SEA', 'light', 44, 610, 1080, t, cu['e1'] + 1.7)
    elif t < cu['e3']:
        u = t - cu['e2']; c.alpha_composite(view(SEA, x=SX)); sx = 360 + 0 * u; bow = sx + 302
        down = eio(prog(u, 0.35, 0.9)); up = eio(prog(u, 1.55, 1.1)); hy = 640 + (1190 - 640) * down - (1190 - 700) * up
        def lift(a): return floor_line(a) - (floor_line(a) - hy - 60) * up * math.exp(-((a - bow) / (170 + 60 * up)) ** 2)
        l = [(a, lift(a)) for a in range(-20, int(bow) + 60, 12)]; r = [(a, floor_line(a)) for a in range(int(bow) + 150, W + 40, 20)]
        rope(c, l, w=24, iw=13); rope(c, r, w=24, iw=13)
        overlay(c, lambda d, lay: d.line([(bow, 580), (bow, hy - 60)], fill=(44, 44, 52, 255), width=8)); paste(c, grapnel(150), bow, hy)
        ship_at(c, ship, sx, 625, t)
        pin(c, 'A CABLE REPAIR SHIP', 'dark', 40, 310, 720, t, cu['e2'] + 0.2); pin(c, 'HOOK', 'gold', 50, 860, 900, t, cu['e2'] + 1.1)
        src(c, 'TeleGeography, on cable repairs (Jul 2025)', t, cu['e2'] + 0.4)
    elif t < cu['e4']:
        u = t - cu['e3']; cut, join, low = prog(u, 0.2, 0.5), prog(u, 1.55, 0.6), eio(prog(u, 3.2, 1.0))
        c.alpha_composite(view(SEA, x=SX)); dim(c, 60)
        y = 800 + 330 * low; seg = lambda x0, x1, col, yy: overlay(c, lambda d, lay: (d.rounded_rectangle([x0, yy - 52, x1, yy + 52], radius=14, fill=col + (255,), outline=(16, 16, 20, 255), width=7), d.rounded_rectangle([x0 + 12, yy - 36, x1 - 12, yy - 18], radius=8, fill=tuple(min(255, v + 46) for v in col) + (255,))))
        seg(-40, 360, (58, 58, 70), y); seg(720, W + 40, (58, 58, 70), y)
        if join < 1: yb = y + 420 * eio(cut); rot = -14 * cut; b = Image.new('RGBA', (360, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle([4, 12, 355, 118], radius=14, fill=(150, 52, 48, 255), outline=(16, 16, 20, 255), width=7); d.line([(150, 12), (190, 60), (160, 80), (205, 118)], fill=(255, 226, 90, 255), width=12); paste(c, b, 540, yb, rot=rot, alpha=1 - prog(u, 1.2, 0.4))
        if join > 0:
            seg(360, 720, (214, 164, 54), y - 300 * (1 - eo(join)))
            if join >= 1: overlay(c, lambda d, lay: [d.rounded_rectangle([x - 26, y - 64, x + 26, y + 64], radius=12, fill=(176, 184, 196, 255), outline=INK + (255,), width=6) for x in (360, 720)])
        if u > 2.2: pulses(c, [(x, y) for x in range(-20, W + 40, 20)], t, n=4, speed=.6)
        pin(c, '1. CUT OUT', 'red', 52, 230, 480, t, cu['e3'] + 0.3); pin(c, '2. JOIN IN', 'gold', 52, 560, 480, t, cu['e3'] + 1.6); pin(c, '3. LOWER', 'light', 52, 870, 480, t, cu['e3'] + 3.2)
        src(c, 'TeleGeography, on cable repairs (Jul 2025). Simplified drawing.', t, cu['e3'] + 0.3)
    else:
        u = t - cu['e4']; c.alpha_composite(view(SEA, x=80)); ship_at(c, cable_ship(460), 690 + 30 * u, 622, t); pts = [(a, floor_line(a)) for a in range(-20, W + 40, 20)]; rope(c, pts, w=24, iw=13); pulses(c, pts, t, n=5, speed=.5)
        pop_in(c, calendar_page('JAN 2008', '30', 330, crossed=29), 290, 830, t, cu['e4'] + 0.2, rot=-3); arrow(c, 480, 830, 610, 830, eo(prog(t, cu['e4'] + 0.9, 0.4)), (255, 255, 255), 16)
        pop_in(c, calendar_page('FEB 2008', '9', 330, crossed=8), 790, 830, t, cu['e4'] + 1.2, rot=2); pin(c, 'FIXED IN ABOUT 10 DAYS', 'gold', 58, W / 2, 1110, t, cu['e4'] + 2.3)
        src(c, 'Repairs finished 8 and 9 Feb 2008 (RIPE NCC)', t, cu['e4'] + 0.5)


def s_noship(c, t, cu):
    if t < cu['f2']:
        sn = cu['f1'] + 0.75; gone = t > sn; beach(c, t, cut=0.36 if gone else None)
        if gone: spark(c, 330, 1180, t, 76 * hit_scale(t, sn))
        pin(c, 'NOW, OFF MUMBAI', 'red', 48, 330, 800, t, cu['f1'] + 0.2)
    elif t < cu['f3']:
        beach(c, t, cut=0.36); spark(c, 330, 1180, t, 66); q = prog(t, cu['f2'] + 0.2, 0.4)
        paste(c, cable_ship(520, ghost=True), 300, 560 + 5 * math.sin(t * 1.9), alpha=eo(q) * (0.65 + 0.35 * math.sin(t * 6) ** 2))
        overlay(c, lambda d, lay: d.rounded_rectangle([80, 742, 560, 1060], radius=28, fill=(14, 20, 36, 238), outline=GOLD + (255,), width=5), alpha=eo(prog(t, cu['f2'] + 0.5, 0.3)))
        if t > cu['f2'] + 0.5: paste(c, ptext("INDIA'S CABLE", 40), 320, 790); paste(c, ptext('REPAIR SHIPS', 40), 320, 838)
        if t > cu['f2'] + 1.0: text(c, '0', 320, 950, 'anton', 190, RED, scale=hit_scale(t, cu['f2'] + 1.0, 0.35), alpha=eo(prog(t, cu['f2'] + 1.0, 0.15)))
        src(c, 'None Indian-owned, Indian-flagged or based here (Takshashila, Jul 2026)', t, cu['f2'] + 0.4)
    else:
        u = t - cu['f3']; c.alpha_composite(sea_board()); paste(c, land_blob('INDIA', 400, 440, (214, 232, 190), seed=9, size=58), 590, 640); paste(c, land_blob('DUBAI', 280, 160, (240, 210, 150), seed=2, size=46), 160, 560); paste(c, land_blob('SINGAPORE', 330, 160, (236, 220, 178), seed=6, size=42), 900, 1240)
        a = curve([(180, 690), (240, 900), (370, 880)]); b = curve([(850, 1130), (640, 1080), (420, 960)])
        def dots(d, lay):
            for P, col in ((a, BLUE_T), (b, ORNG)): [d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col + (255,)) for x, y in P[::4]]
        overlay(c, dots); f = eio(prog(u, 0.5, 5.5)) * .55
        spark(c, 385, 800, t, 44); paste(c, pill('MUMBAI', 'dark', 38), 520, 745)
        paste(c, cable_ship(230), *a[int(f * (len(a) - 1))]); q = prog(t, cu['f3'] + 1.2, 0.3)
        if q > 0: paste(c, cable_ship(230), *b[int(eio(prog(u, 1.3, 5)) * .4 * (len(b) - 1))], alpha=q)
        if t < cu['f4']: pin(c, 'THE NEAREST SHIPS', 'gold', 54, W / 2, 330, t, cu['f3'] + 0.1)
        else:
            for k in range(3): pop_in(c, _permit(), 330 + k * 40, 1130 + k * 22 - k * 40, t, cu['f4'] + 0.2 + .16 * k, rot=-6 + 5 * k)
            fstamp(c, 'PERMITS', W / 2, 345, t, cu['f4'] + 0.5, 100, RED, rot=-3)
        src(c, 'Business Standard (Nov 2026); Takshashila (Jul 2026). A sketch, not a map to scale.', t, cu['f3'] + 0.3)


@functools.lru_cache(maxsize=1)
def _permit():
    w, h = 250, 310; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 244), lw=5, r=10); p.text('PERMIT', w / 2, 44, 36, INK)
    for k in range(5): p.line([(34, 92 + k * 30), (w - 34 - (k % 2) * 40, 92 + k * 30)], (180, 172, 160), 6)
    p.ell([w - 108, h - 108, w - 28, h - 28], None, (196, 52, 44), 7); return p.img()


RW = curve([(700, 800), (520, 880), (330, 800), (210, 640), (150, 480)]); RN = curve([(760, 660), (640, 520), (450, 470), (200, 430)]); RE = curve([(800, 900), (860, 1080), (700, 1210), (480, 1250), (250, 1230)])
def s_roads(c, t, cu):
    if t < cu['g3']:
        c.alpha_composite(sea_board()); sn = cu['g2'] + 0.35; gone = t >= sn
        rope(c, RW, inner=GOLD); rope(c, RE, inner=(90, 200, 120))
        paste(c, land_blob('THE WORLD', 360, 190, seed=4, size=44), 190, 430); paste(c, land_blob('THE WORLD', 360, 190, seed=7, size=44), 200, 1240); paste(c, land_blob('INDIA', 420, 460, (214, 232, 190), seed=9, size=62), 820, 780)
        pulses(c, RW, t, n=4, speed=.42, upto=.42 if gone else 1.0); pulses(c, RE, t, n=8 if gone else 3, speed=.42)
        if gone: x, y = RW[int(.45 * len(RW))]; spark(c, x, y, t, 60 * hit_scale(t, sn))
        if t < cu['g2']: pin(c, 'WOULD INDIA GO DARK?', 'light', 54, 640, 330, t, cu['g1']); fstamp(c, 'NO', 470, 1010, t, cu['g1'] + 1.15, 190, OK_C, rot=-6)
        else: pin(c, 'ANOTHER ROAD', 'gold', 58, 560, 1080, t, cu['g2'] + 1.5)
        src(c, 'TeleGeography: traffic moves to other cables while one is repaired. Sketch, not to scale.', t, cu['g2'] + 0.2)
    else:
        u = t - cu['g3']; sn = 2.75; beach(c, t, cut=0.36 if u > sn else None)
        ay = 720 + 440 * eio(prog(u, 2.0, 0.75)) ** 1.5; ax = 330
        if u > 1.95: overlay(c, lambda d, lay: d.line([(ax, 560), (ax, ay - 120)], fill=(40, 40, 48, 255), width=10)); paste(c, anchor(300), ax, ay)
        hull = _cargo(); paste(c, hull, 300, 640 - hull.height * .84 + hull.height / 2 + 4 * math.sin(t * 1.8), alpha=eo(prog(u, 0.9, 0.4)))
        if u > sn: [spark(c, 260 + k * 75, 1150 + k * 22, t + k * .2, 48) for k in range(3)]
        pin(c, 'MOST ROADS MEET HERE', 'gold', 46, 690, 330, t, cu['g3'] + 0.6); r = 80 + 26 * ((u * 1.3) % 1)
        if u < sn: overlay(c, lambda d, lay: d.ellipse([820 - r, 600 - r, 820 + r, 600 + r], outline=(229, 72, 77, int(255 * (1 - (u * 1.3) % 1))), width=14))
        else: fstamp(c, '1 ACCIDENT, MANY CABLES', W / 2, 900, t, cu['g3'] + sn + 0.25, 84, RED, rot=-3)


PORT = port_world(ship=False)
def s_plan(c, t, cu):
    if t < cu['h3']:
        c.alpha_composite(view(PORT, x=int(150 + 60 * eio(t / 8)))); sh = cable_ship(640, mark='india'); x = 1500 - 960 * eo(prog(t, cu['h1'] + 0.2, 1.8))
        ship_at(c, sh, x, 1150, t)
        if t < cu['h2']: pin(c, "INDIA'S OWN REPAIR SHIPS", 'gold', 54, W / 2, 400, t, cu['h1'] + 1.6); pin(c, 'STILL JUST TALKS', 'light', 48, W / 2, 520, t, cu['h1'] + 2.5)
        else: pop_in(c, card_text(('₹3,000-4,000', 'CRORE'), 760, 130, 'reported estimate, ships and equipment', RED), W / 2, 500, t, cu['h2'] + 0.9)
        src(c, 'Communications Today (26 Aug 2026), citing a confidential study; no date set', t, cu['h1'] + 0.5)
    else:
        u = t - cu['h3']; beach(c, t, cut=0.36); dim(c, 90); spark(c, 330, 1180, t, 70); pin(c, 'UNTIL THEN?', 'light', 84, W / 2, 760, t, cu['h3'] + 0.05)


def s_end(c, t, cu):
    beach(c, t, cut=0.36, x=BX); dim(c, 120); spark(c, 330, 1180, t, 60)
    k0 = cu['i1']; a = k0 + 0.05; kick = k0 + 1.95
    p1 = prog(t, a, 0.3); paste(c, banner(('THE CABLE: 1 WEEK',), 118), W / 2, 380, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35); paste(c, banner(('THE SHIP:', 'MONTHS'), 225, gold_words=('MONTHS',)), W / 2, 800, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        bt = k0 + DURS['i1'] - 0.2
        if bt <= t < bt + 0.3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(110 * (1 - prog(t, bt, 0.3))))))
        qb = prog(t, kick + 0.5, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('No internet: what would you miss first?', 41, (255, 255, 255)), (36, 28)); box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 98)); paste(c, box, W / 2, 1210, alpha=eo(qb))
    src(c, 'Repair 5 to 7 days, whole process 3 to 5 months: Rear Adm. Monty Khanna (retd), Business Standard, Nov 2026', t, k0)


FN = {n: globals()['s_' + n] for n, _ in SCENES}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if (name == 'egypt' and cu['d1'] + 0.9 <= t < cu['d5']) or (name == 'fix' and t >= cu['e4']): yr, sep = '2008', 0.45
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep); k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (1.4, 'hit'), (S_['a2'] + 0.75, 'stamp'), (S_['a2'] + 1.1, 'tick'), (S_['b1'] + 2.2, 'stamp'), (S_['b2'], 'tick'), (S_['b2'] + 1.2, 'rise'), (S_['b2'] + 2.9, 'hit'), (S_['b3'], 'whoosh'), (S_['b3'] + 1.6, 'stamp'), (S_['b4'] + 0.9, 'stamp')]
    ev += [(S_['c1'] + 2.3, 'stamp'), (S_['c2'], 'whoosh'), (S_['c2'] + 1.2, 'tick'), (S_['c2'] + 2.3, 'tick'), (S_['c3'], 'whoosh'), (S_['c3'] + 1.0, 'whoosh'), (S_['c3'] + 1.8, 'tick'), (S_['c4'], 'tick'), (S_['c4'] + 0.5, 'tick'), (S_['c5'] + 0.5, 'hit'), (S_['c5'] + 2.4, 'hit')]
    ev += [(S_['d1'] + 0.9, 'hit'), (S_['d2'], 'whoosh'), (S_['d2'] + 1.45, 'stamp'), (S_['d2'] + 2.0, 'stamp'), (S_['d3'] + 0.1, 'tick'), (S_['d4'] + 1.2, 'stamp'), (S_['d5'], 'whoosh'), (S_['d5'] + 1.7, 'tick'), (S_['d5'] + 2.45, 'stamp'), (S_['d5'] + 2.7, 'tick')]
    ev += [(S_['e1'] + 0.1, 'tick'), (S_['e2'], 'whoosh'), (S_['e2'] + 1.3, 'hit'), (S_['e2'] + 1.5, 'rise'), (S_['e3'] + 0.3, 'stamp'), (S_['e3'] + 2.1, 'hit'), (S_['e3'] + 3.2, 'whoosh'), (S_['e4'] + 0.2, 'tick'), (S_['e4'] + 1.2, 'tick'), (S_['e4'] + 2.3, 'hit')]
    ev += [(S_['f1'] + 0.75, 'stamp'), (S_['f2'], 'whoosh'), (S_['f2'] + 1.0, 'stamp'), (S_['f3'], 'whoosh'), (S_['f3'] + 1.2, 'tick'), (S_['f4'] + 0.5, 'stamp'), (S_['g1'] + 1.15, 'stamp'), (S_['g2'] + 0.35, 'stamp'), (S_['g2'] + 1.5, 'tick'), (S_['g3'], 'whoosh'), (S_['g3'] + 2.75, 'stamp')]
    ev += [(S_['h1'] + 1.6, 'tick'), (S_['h1'] + 2.5, 'tick'), (S_['h2'] + 0.9, 'hit'), (S_['h3'], 'hit'), (S_['i1'] + 1.95, 'hit'), (S_['i1'] + DURS['i1'] - 0.2, 'boom')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=41, drop=S_['i1'] - 0.4)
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
    elif mode == 'cues':                                                  # one check sheet per 18 cues: mid and end of every line
        ts = [x for k in T.start for x in (T.start[k] + DURS[k] * .45, T.start[k] + DURS[k] * .97)]; print([round(x, 2) for x in ts])
        for s in range(0, len(ts), 18): os.system(f'python3 {D}/build.py sheet s{s // 18} ' + ' '.join(f'{x:.2f}' for x in ts[s:s + 18]))
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
