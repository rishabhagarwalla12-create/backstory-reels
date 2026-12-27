"""Fake-discount reel (27 Dec 2026, 1:30 PM): a '50% off' can be true and still save you nothing. The raise-then-cut
trick (a worked example), the EU's 30-day lowest-price rule and the Aldi Süd banana case (EU Court of Justice,
C-330/23, 26 Sep 2024), and India's Consumer Protection (E-Commerce) (Amendment) Rules, 2026: from 1 Jan 2027 an
announced discount must show the prior price, the lowest of the preceding 30 days. Illustrated style.
python3 build.py info | still <t>... | audio | scene [names] | sheet <t>..."""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _rng

D = '/home/claude/discount'
LINES = json.load(open('/home/claude/tts/discount.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('now', ['b1', 'b2']), ('trick', ['t1', 't2', 't3', 't4', 't5', 't6']),
          ('aldi', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']), ('court', ['e7', 'e8', 'e9', 'e10']),
          ('india', ['i1', 'i2', 'i3', 'i4', 'i5', 'i6']), ('zero', ['y1', 'y2']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "That '50% off' on your app can be true.", 'b1': "From 1 January, India's shopping apps get a new rule for exactly this.",
            't1': 'Say a pressure cooker sells for ₹1,000. (An example.)', 't2': 'A week before a sale, its price goes up to ₹2,000.',
            't4': '₹2,000, crossed out. ₹1,000 now. 50% off!', 'e2': 'Shops must show the lowest price of the last 30 days.',
            'e3': 'Then a German supermarket chain, Aldi Süd, put bananas in its sale brochure.',
            'e4': '€1.69, crossed out. Now, €1.29.', 'e6': 'Lowest price in the last 30 days: €1.29.',
            'e8': "In September 2024, Europe's top court ruled.", 'e9': 'A discount must be measured from the lowest price of the last 30 days.',
            'i2': 'From 1 January, when an app announces a discount,', 'i4': 'The lowest price of the last 30 days.',
            'i5': 'Last year, the National Consumer Helpline got over 17 lakh complaints.', 'i6': 'About 5 lakh were about online shopping.',
            'y1': "So that cooker's prior price would show ₹1,000.", 'y2': 'And 50% off becomes zero.'})

NAV = (20, 22, 32)
SALE_RED = (214, 58, 52)
BLUE = (58, 78, 160)


# ------------------------------------------------------------------ new props (added to scene.py too)
@functools.lru_cache(maxsize=8)
def pressure_cooker(w=300):
    """A generic steel pressure cooker from the side: body, lid, long black handle, whistle on top."""
    h = int(w * 0.8); p = Pen(w, h); st, dk = (198, 202, 210), (150, 156, 166)
    p.rect([w * 0.08, h * 0.34, w * 0.62, h * 0.96], st, lw=4, r=int(w * 0.05))
    p.line([(w * 0.12, h * 0.55), (w * 0.58, h * 0.55)], (236, 238, 242), 6)
    p.rect([w * 0.04, h * 0.26, w * 0.66, h * 0.38], dk, lw=4, r=int(w * 0.03))
    p.rect([w * 0.6, h * 0.27, w * 0.98, h * 0.35], (40, 38, 44), lw=3, r=int(w * 0.03))
    p.rect([w * 0.3, h * 0.14, w * 0.4, h * 0.27], (60, 58, 64), lw=3, r=4)
    p.rect([w * 0.27, h * 0.06, w * 0.43, h * 0.15], (40, 38, 44), lw=3, r=6)
    p.rect([w * 0.0, h * 0.62, w * 0.1, h * 0.7], (40, 38, 44), lw=3, r=4)
    return p.img()


def sticker(s='50% OFF', w=230, col=SALE_RED, fg=(255, 255, 255)):
    """A round starburst sale sticker."""
    return _sticker(s, w, col, fg)


@functools.lru_cache(maxsize=16)
def _sticker(s, w, col, fg):
    p = Pen(w, w); cx = cy = w / 2; pts = []
    for k in range(32):
        r = w * (0.48 if k % 2 == 0 else 0.40); a = math.pi * 2 * k / 32
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    p.poly(pts, col, lw=4)
    im = p.img(); words = s.split(' ')
    ims = [text_img(x, 'anton', int(w * 0.27), fg) for x in words]; hh = sum(i.height for i in ims) * 0.86; y = cy - hh / 2
    for t_ in ims: im.alpha_composite(t_, (int(cx - t_.width / 2), int(y))); y += t_.height * 0.86
    return im


@functools.lru_cache(maxsize=32)
def shop_phone(w=440, was='₹2,000', now='₹1,000', strike=1.0, prior=None, title='Pressure cooker, 5 litre', head='BIG SALE'):
    """A phone on a generic shopping app's product page: picture, name, a struck 'was' price, the price now, and
    (prior=...) the prior-price line the 2027 rules ask for. No real app's look or logo."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (250, 248, 244), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.13], SALE_RED, ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.10, w * 0.94, h * 0.13], SALE_RED, ol=None)
    p.text(head, w / 2, h * 0.093, int(w * 0.075), (255, 255, 255))
    p.rect([w * 0.12, h * 0.16, w * 0.88, h * 0.47], (236, 232, 226), ol=(210, 204, 196), lw=2, r=int(w * 0.04))
    p.text(title, w / 2, h * 0.51, int(w * 0.058), INK)
    if prior is None:
        p.rect([w * 0.18, h * 0.83, w * 0.82, h * 0.895], (240, 150, 50), lw=3, r=int(w * 0.04))
        p.text('ADD TO CART', w / 2, h * 0.862, int(w * 0.06), (255, 255, 255))
    im = p.img()
    ck = pressure_cooker(int(w * 0.6)); im.alpha_composite(ck, (int(w / 2 - ck.width / 2), int(h * 0.315 - ck.height / 2)))
    if was:
        wt = text_img(was, 'anton', int(w * 0.13), (150, 144, 138)); wx, wy = int(w / 2 - wt.width / 2), int(h * 0.555)
        im.alpha_composite(wt, (wx, wy))
    if was and strike > 0:
        d = ImageDraw.Draw(im); y0 = wy + wt.height * 0.55
        d.line([(wx - 8, y0), (wx - 8 + (wt.width + 16) * strike, y0)], fill=SALE_RED + (255,), width=max(4, int(w * 0.014)))
    nt = text_img(now, 'anton', int(w * 0.23), INK); im.alpha_composite(nt, (int(w / 2 - nt.width / 2), int(h * 0.62)))
    if prior is not None:
        d = ImageDraw.Draw(im); y0, y1 = int(h * 0.80), int(h * 0.92)
        d.rounded_rectangle([int(w * 0.1), y0, int(w * 0.9), y1], radius=int(w * 0.04), fill=GOLD + (255,), outline=INK + (255,), width=3)
        a = ptext(f'Prior price: {prior}', int(w * 0.08), INK); b = ptext('lowest in the last 30 days', int(w * 0.056), INK)
        im.alpha_composite(a, (int(w / 2 - a.width / 2), int(y0 + (y1 - y0) * 0.12)))
        im.alpha_composite(b, (int(w / 2 - b.width / 2), int(y0 + (y1 - y0) * 0.58)))
    return im


@functools.lru_cache(maxsize=8)
def brochure(w=640, small=True):
    """A supermarket's weekly offers page: one big banana tile (struck €1.69, now €1.29, 'price highlight') with the
    small print 'Lowest price in the last 30 days: €1.29', and three greyed tiles. Generic, no logo."""
    h = int(w * 1.3); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (254, 250, 238), lw=4, r=14)
    p.rect([3, 3, w - 3, h * 0.12], (30, 70, 150), lw=4, r=14)
    p.text('WEEKLY OFFERS', w / 2, h * 0.062, int(w * 0.075), (255, 255, 255))
    p.rect([w * 0.06, h * 0.15, w * 0.94, h * 0.70], (255, 255, 255), lw=4, r=12)
    for i in range(3):
        x0 = w * (0.06 + i * 0.30); p.rect([x0, h * 0.74, x0 + w * 0.28, h * 0.96], (232, 228, 220), (190, 184, 176), 3, r=10)
    im = p.img()
    for k in range(4):
        b = small_banana(int(w * 0.36)); im.alpha_composite(b.rotate(-18 + k * 12, expand=True, resample=Image.BICUBIC), (int(w * 0.10 + k * w * 0.035), int(h * 0.20 + k * h * 0.02)))
    rib = pill('PRICE HIGHLIGHT', 'red', int(w * 0.045)); im.alpha_composite(rib, (int(w * 0.92 - rib.width), int(h * 0.17)))
    wt = text_img('€1.69', 'anton', int(w * 0.10), (150, 144, 138)); wx, wy = int(w * 0.66 - wt.width / 2), int(h * 0.27)
    im.alpha_composite(wt, (wx, wy)); d = ImageDraw.Draw(im)
    d.line([(wx - 6, wy + wt.height * 0.75), (wx + wt.width + 6, wy + wt.height * 0.3)], fill=SALE_RED + (255,), width=6)
    nt = text_img('€1.29', 'anton', int(w * 0.20), SALE_RED); im.alpha_composite(nt, (int(w * 0.66 - nt.width / 2), int(h * 0.36)))
    if small:
        st = ptext('Lowest price in the last 30 days: €1.29', int(w * 0.03), (90, 84, 78)); im.alpha_composite(st, (int(w / 2 - st.width / 2), int(h * 0.645)))
    return im


@functools.lru_cache(maxsize=4)
def supermarket_world(width=1500, seed=31):
    """A supermarket aisle: shelves of coloured packs, a FRUIT & VEG sign, fruit crates on the floor (front at GROUND)."""
    p = Pen(width, H); r = _rng(seed)
    p.rect([-10, 200, width + 10, 1250], (240, 234, 220), ol=None); p.rect([-10, 1250, width + 10, H + 10], (206, 206, 200), ol=None)
    for k in range(14): p.line([(k * 120, 1250), (k * 120 - 180, H)], (186, 186, 180), 2)
    p.line([(0, 1250), (width, 1250)], INK, 4)
    for y in (480, 700, 920):
        p.rect([30, y + 150, width - 30, y + 170], (150, 140, 130), lw=3)
        x = 40
        while x < width - 90:
            bw = int(r.integers(50, 90)); bh = int(r.integers(90, 145))
            col = [(214, 80, 60), (58, 98, 158), (240, 196, 70), (46, 124, 84), (230, 130, 50), (160, 90, 160), (250, 248, 240)][int(r.integers(0, 7))]
            p.rect([x, y + 150 - bh, x + bw, y + 150], col, lw=3, r=4); x += bw + int(r.integers(4, 14))
    for i in range(5):
        x = 60 + i * 290; p.rect([x, 1110, x + 250, 1330], (176, 124, 76), lw=4, r=6)
        for k in range(3): p.line([(x, 1160 + k * 55), (x + 250, 1160 + k * 55)], (140, 96, 58), 3)
    im = p.img()
    for i in range(5):
        x = 60 + i * 290
        for k in range(7):
            if i % 2 == 0:
                b = small_banana(120); im.alpha_composite(b.rotate(int(r.integers(-30, 30)), expand=True, resample=Image.BICUBIC), (x + 10 + (k % 4) * 52, 1050 + (k // 4) * 34))
            else:
                q = Pen(70, 70); q.ell([4, 4, 66, 66], [(210, 50, 50), (240, 150, 40), (120, 180, 60)][i % 3], lw=3); im.alpha_composite(q.img(), (x + 10 + (k % 4) * 56, 1060 + (k // 4) * 40))
    return im


def step_chart(c, t, cu):
    """A price-over-time card: ₹1,000 for three weeks, ₹2,000 for the week before the sale, then the sale."""
    x0, x1, y0, y1 = 120, 960, 330, 770
    q2 = eo(prog(t, cu['t2'] + 0.6, 0.6)); q3 = eo(prog(t, cu['t4'] + 0.2, 0.5))
    def yv(v): return 715 - (v - 0) / 2500 * 340
    def fn(d, lay):
        d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=(252, 250, 246, 245), outline=INK + (255,), width=4)
        d.line([(x0 + 40, 715), (x1 - 30, 715)], fill=INK + (255,), width=4)
        ax = lambda k: x0 + 60 + k * 190
        pts = [(ax(0), yv(1000)), (ax(2.6), yv(1000))]
        if q2 > 0: pts += [(ax(2.6), yv(1000 + 1000 * q2)), (ax(2.6) + 190 * 0.9 * q2, yv(1000 + 1000 * q2))]
        if q3 > 0: pts += [(ax(3.5), yv(2000 - 1000 * q3)), (ax(3.5) + 150 * q3, yv(2000 - 1000 * q3))]
        d.line(pts, fill=SALE_RED + (255,), width=10, joint='curve')
        if q3 > 0: d.rounded_rectangle([ax(3.5) - 6, 360, x1 - 24, 705], radius=14, outline=GOLD + (255,), width=5)
    overlay(c, fn)
    paste(c, ptext('WEEK 1', 26, INK), 200, 742); paste(c, ptext('WEEK 3', 26, INK), 580, 742); paste(c, ptext('SALE', 28, SALE_RED), 860, 742)
    paste(c, text_img('₹1,000', 'anton', 52, INK), 330, yv(1000) - 50)
    if q2 > 0.5: paste(c, text_img('₹2,000', 'anton', 52, SALE_RED), 690, yv(2000) - 48, alpha=eo((q2 - 0.5) * 2))
    if q3 > 0.5: paste(c, text_img('₹1,000', 'anton', 46, INK), 880, yv(1000) - 50, alpha=eo((q3 - 0.5) * 2))


# ------------------------------------------------------------------ helpers
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def slap(c, im, x, y, t, t0, rot=-12):
    """A sticker slapped on: from big and faint to its size, with a small bounce."""
    q = prog(t, t0, 0.22)
    if q > 0 or t0 <= 0: paste(c, im, x, y, scale=1.8 - 0.8 * eo(q) if t0 > 0 else 1 + 0.06 * math.sin(t * 9), alpha=1 if t0 <= 0 else eo(q * 2), rot=rot)
def dim(c, a=150, col=NAV): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def swing(t, f=2.0, a=3.0): return a * math.sin(t * f)


ROOM = living_room(1500)
KITCH = kitchen_world(1500)
SHOP = supermarket_world(1500)
CITY = city_world(1500, label='EU COURT OF JUSTICE')


def counter_cooker(c, t, x=300, w=300):
    paste(c, pressure_cooker(w), x, 1320 - w * 0.4 + 2 * math.sin(t * 2))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    z = 1.04 + 0.05 * t / 8
    sh = math.sin(t * 32) * 9 * (1 - prog(t, 0, 0.45))
    c.alpha_composite(view(ROOM, x=240, zoom=z))
    dim(c, 70, (30, 24, 20))
    ph = shop_phone(440, strike=1.0)
    paste(c, ph, W / 2 + sh, 1000, scale=1.0 + 0.04 * t / 8)
    slap(c, sticker('50% OFF', 210), 760 + sh, 700, t, 0, rot=-12)
    paste(c, banner(('REAL 50% OFF.', 'ZERO SAVED.'), 112, gold_words=('ZERO', 'SAVED.')), W / 2 + sh, 400)
    if t >= cu['a2']:
        stamp(c, '₹0 SAVED', W / 2, 1300, t, cu['a2'] + 0.5, 96, RED, rot=-6)
    if t >= cu['a3']:
        q2 = prog(t, cu['a3'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(10, 12, 24, int(110 * eo(q2)))))
        stamp(c, 'SO HOW?', W / 2, 1000, t, cu['a3'] + 1.4, 130, GOLD, rot=-4)


def s_now(c, t, cu):
    c.alpha_composite(view(ROOM, x=120 + 60 * eio(t / 8), zoom=1.02))
    on_ground(c, person('woman', shirt=(176, 64, 96), h=360, skin=1), 300, dy=24)
    paste(c, shop_phone(300, strike=1.0), 300 + 120, 1080, rot=8)
    pop_in(c, calendar_page('JAN', '1', 360), 760, 760, t, cu['b1'] + 0.9, rot=4)
    pin(c, '2027', 'light', 46, 760, 520, t, cu['b1'] + 1.1)
    pin(c, 'NEW RULE FOR SHOPPING APPS', 'gold', 48, W / 2, 380, t, cu['b1'] + 2.0)
    if t >= cu['b2']:
        dim(c, int(120 * eo(prog(t, cu['b2'], 0.3))))
        stamp(c, 'FIRST, THE TRICK', W / 2, 1290, t, cu['b2'] + 0.5, 100, RED, rot=-5)
    src_pill(c, 'Consumer Protection (E-Commerce) (Amendment) Rules, 2026: in force 1 Jan 2027 (PIB, 10 Sep 2026)',
             alpha=eo(prog(t, cu['b1'] + 2.0, 0.3)), y=1395)


def s_trick(c, t, cu):
    c.alpha_composite(view(KITCH, x=200 + 80 * eio(t / 16), zoom=1.03))
    pin(c, 'AN EXAMPLE', 'dark', 40, 200, 300, t, 0.05)
    if t < cu['t5']:
        step_chart(c, t, cu)
        counter_cooker(c, t, 270, 300)
        tag = '₹2,000' if (t >= cu['t2'] + 0.9 and t < cu['t4']) else '₹1,000'
        if t < cu['t4']:
            paste(c, price_tag(tag, 300), 780, 1080, rot=swing(t, 2.2, 5))
            if cu['t2'] + 0.9 <= t < cu['t3']: stamp(c, 'PRICE UP', 780, 1260, t, cu['t2'] + 0.9, 70, RED, rot=-6)
            if t >= cu['t3']: pop_in(c, sale_sign(220, 'SALE', SALE_RED), 560, 1180, t, cu['t3'] + 0.1, rot=-4)
        else:
            ph = shop_phone(320, strike=round(min(1, prog(t, cu['t4'] + 0.2, 0.5)), 2))
            paste(c, ph, 760, 1100, rot=4)
            slap(c, sticker('50% OFF', 170), 880, 880, t, cu['t4'] + 2.4, rot=-14)
    else:
        counter_cooker(c, t, 270, 300)
        paste(c, shop_phone(400, strike=1.0), 700, 950, rot=3)
        slap(c, sticker('50% OFF', 190), 860, 690, t, -1, rot=-14)
        if t < cu['t6']:
            pin(c, 'THE CUT IS REAL', 'gold', 56, W / 2, 1290, t, cu['t5'] + 0.2)
        else:
            dim(c, int(130 * eo(prog(t, cu['t6'], 0.3))))
            stamp(c, "WHAT'S WRONG?", W / 2, 1100, t, cu['t6'] + 0.4, 110, GOLD, rot=-4)


def s_aldi(c, t, cu):
    c.alpha_composite(view(SHOP, x=180 + 120 * eio(t / 22), zoom=1.02 + 0.03 * t / 22))
    if t < cu['e3']:
        on_ground(c, person('woman', shirt=(58, 98, 158), h=330, skin=0), 820, dy=-80)
        pin(c, 'EUROPE', 'dark', 58, W / 2, 400, t, cu['e1'] + 0.05)
        if t >= cu['e2']:
            pop_in(c, clipboard('EU PRICE RULE', ('A sale must show', 'the lowest price', 'of the last 30 days'), p=prog(t, cu['e2'] + 0.2, 1.6), w=600, title_col=BLUE), 420, 860, t, cu['e2'] + 0.1)
    else:
        dim(c, 60, (40, 30, 20))
        z = 1.0
        if t >= cu['e5']: z = 1.0 + 0.0 * t
        br = brochure(640)
        bq = prog(t, cu['e3'] + 1.2, 0.5)
        if t < cu['e5']:
            paste(c, br, W / 2, 900 + 60 * (1 - eo(bq)), alpha=eo(bq * 1.5), rot=-2 * (1 - eo(bq)))
            if t >= cu['e4']:
                pin(c, '€1.69 TO €1.29', 'red', 54, W / 2, 1330, t, cu['e4'] + 2.0)
        else:
            q = eo(prog(t, cu['e5'] + 0.1, 0.8))
            paste(c, br, W / 2, 900 - 40 * q, scale=1 + 0.3 * q)
            if t < cu['e6']: paste(c, magnifier(240), 980 - 240 * q, 1300 - 180 * q, alpha=1 - prog(t, cu['e6'] - 0.3, 0.3))
            if t >= cu['e6']:
                pop_in(c, pill('LOWEST IN LAST 30 DAYS: €1.29', 'gold', 48), W / 2, 1310, t, cu['e6'] + 0.3)
                if t >= cu['e6'] + 2.6:
                    stamp(c, 'SAME PRICE', W / 2, 1190, t, cu['e6'] + 2.6, 84, RED, rot=-5)
        pin(c, 'GERMANY · ALDI SÜD', 'dark', 50, W / 2, 330, t, cu['e3'] + 0.1)
    src_pill(c, 'EU Court of Justice press release No 152/24 (26 Sep 2024), case C-330/23; prices: Crowe (Sep 2024)' if t >= cu['e3'] else
             'EU rule: Directive 98/6/EC as amended by Directive (EU) 2019/2161 (prior price: lowest of at least 30 days)',
             alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)


def s_court(c, t, cu):
    c.alpha_composite(view(CITY, x=200 + 60 * eio(t / 14), zoom=1.03 + 0.04 * t / 14))
    if t < cu['e9']:
        on_ground(c, person('office', shirt=(58, 98, 158), h=300, skin=0), 220, dy=20)
        pin(c, 'A CONSUMER GROUP', 'light', 44, 300, 980, t, cu['e7'] + 0.2)
        pin(c, 'v. ALDI SÜD', 'dark', 50, W / 2, 400, t, cu['e7'] + 0.9)
        if t >= cu['e8']:
            pin(c, '26 SEP 2024', 'gold', 56, W / 2, 500, t, cu['e8'] + 1.4)
            g = gavel(300); q = prog(t, cu['e8'] + 2.1, 0.25)
            paste(c, g, 780, 1180 - 60 * (1 - eo(q)), rot=-25 * (1 - eo(q)))
    else:
        dim(c, 110, (20, 22, 32))
        paste(c, judge(300), 860, 1210)
        if t < cu['e10']:
            pop_in(c, quote_card(('"...the lowest price applied by', 'the trader during a period', 'not shorter than 30 days..."'), 880, 48), W / 2, 720, t, cu['e9'] + 0.1)
            pin(c, 'HOW A DISCOUNT IS MEASURED', 'gold', 44, W / 2, 440, t, cu['e9'] + 0.2)
        else:
            pop_in(c, quote_card(('Stops traders "increasing the price', 'charged before announcing', 'a price reduction"'), 880, 48), W / 2, 720, t, cu['e10'] + 0.1)
            pin(c, 'WHAT THE COURT SAID IT STOPS', 'gold', 44, W / 2, 440, t, cu['e10'] + 0.2)
    src_pill(c, 'EU Court of Justice, case C-330/23 Aldi Süd, 26 Sep 2024 (press release No 152/24); claimant per White & Case',
             alpha=eo(prog(t, cu['e7'] + 0.3, 0.3)), y=1395)


@functools.lru_cache(maxsize=4)
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


@functools.lru_cache(maxsize=8)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 36, WHITE); return p.img()


def s_india(c, t, cu):
    c.alpha_composite(view(ROOM, x=300 - 120 * eio(t / 22), zoom=1.04))
    if t < cu['i5']:
        on_ground(c, person('man', shirt=(46, 124, 84), h=350, skin=2), 250, dy=24)
        pin(c, 'INDIA · FROM 1 JAN 2027', 'gold', 50, W / 2, 360, t, cu['i1'] + 0.1)
        if t >= cu['i2']:
            show = t >= cu['i3'] + 0.6
            ph = shop_phone(400, strike=1.0, prior='₹1,000' if show else None, was=None if show else '₹2,000', now='₹1,000')
            pop_in(c, ph, 680, 960, t, cu['i2'] + 0.1, rot=3)
            if show: pin(c, 'NEW', 'red', 44, 900, 1060, t, cu['i3'] + 0.6, rot=-8)
        if t >= cu['i4']: pin(c, 'PRIOR PRICE = LOWEST OF 30 DAYS', 'dark', 44, W / 2, 465, t, cu['i4'] + 0.2)
        src_pill(c, 'PIB, 10 Sep 2026: prior price = "the lowest price ... during the 30 days preceding the announcement"',
                 alpha=eo(prog(t, cu['i3'], 0.3)), y=1395)
    else:
        dim(c, 120, (20, 22, 32))
        pin(c, 'NATIONAL CONSUMER HELPLINE · 2025', 'light', 40, W / 2, 380, t, cu['i5'] + 0.1)
        pop_in(c, num_card('17.7 LAKH', 'complaints in 2025'), W / 2, 640, t, cu['i5'] + 2.4)
        if t >= cu['i6']:
            pop_in(c, donut_card(29, 'about online shopping', p=round(prog(t, cu['i6'] + 0.3, 1.0), 2), w=460), 330, 1080, t, cu['i6'] + 0.1)
            pop_in(c, card_text(('5.1 LAKH',), 440, 96, 'complaints'), 790, 1080, t, cu['i6'] + 0.6, extra=hit_scale(t, cu['i6'] + 1.0))
        src_pill(c, 'PIB, 10 Sep 2026: 17,71,622 grievances to the NCH in 2025; 5,11,196 (about 29%) e-commerce',
                 alpha=eo(prog(t, cu['i5'], 0.3)), y=1395)


def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im


def s_zero(c, t, cu):
    c.alpha_composite(view(KITCH, x=320, zoom=1.05 + 0.02 * t / 6))
    counter_cooker(c, t, 250, 300)
    ph = shop_phone(400, strike=1.0, prior='₹1,000', was=None, now='₹1,000')
    paste(c, ph, 700, 870, rot=2)
    pin(c, 'UNDER THE NEW RULE', 'dark', 46, W / 2, 330, t, 0.05)
    if t < cu['y2'] + 0.4:
        q = prog(t, cu['y2'] - 0.1, 0.5)
        paste(c, sticker('50% OFF', 190), 860 + 260 * eo(q), 620 + 500 * eo(q) ** 2, rot=-14 + 80 * eo(q), alpha=1 - eo(q))
    if t >= cu['y2']:
        slap(c, sticker('0% OFF', 200, (90, 92, 104)), 860, 620, t, cu['y2'] + 1.2, rot=-10)
    if t >= cu['y1']: pin(c, '₹1,000 BEFORE · ₹1,000 NOW', 'gold', 46, W / 2, 1330, t, cu['y1'] + 1.4)


def s_end(c, t, cu):
    c.alpha_composite(view(KITCH, x=320, zoom=1.08))
    counter_cooker(c, t, 250, 300)
    paste(c, shop_phone(440, strike=1.0), 700, 900, rot=2)
    dim(c, 150, (12, 12, 20))
    k0 = cu['k1']; kick = k0 + 1.15; last = k0 + 2.4
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('THE CUT WAS REAL.',), 92), W / 2, 380, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('THE OLD PRICE', 'WAS THE TRICK.'), 160, gold_words=('OLD', 'PRICE', 'TRICK.')), W / 2, 760, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    qb = prog(t, last + 0.3, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (960, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 959, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Know someone who waits all year for sales?', 36, (255, 255, 255)), (36, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (36, 100))
        paste(c, box, W / 2, 1180, alpha=eo(qb))


FN = {'hook': s_hook, 'now': s_now, 'trick': s_trick, 'aldi': s_aldi, 'court': s_court, 'india': s_india, 'zero': s_zero, 'end': s_end}
YEAR = {'aldi': None, 'court': '2024'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year=YEAR.get(name))
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a2'] + 0.5, 'stamp'), (S_['a3'] + 1.4, 'stamp')]
    ev += [(S_['b1'] + 0.9, 'tick'), (S_['b1'] + 2.0, 'tick'), (S_['b2'] + 0.5, 'stamp')]
    ev += [(S_['t1'] + 0.1, 'tick'), (S_['t2'] + 0.6, 'rise'), (S_['t2'] + 0.9, 'stamp'), (S_['t3'] + 0.1, 'tick'), (S_['t4'] + 0.2, 'tick'),
           (S_['t4'] + 2.4, 'hit'), (S_['t5'] + 0.2, 'tick'), (S_['t6'] + 0.4, 'stamp')]
    ev += [(S_['e1'] + 0.05, 'tick'), (S_['e2'] + 0.1, 'tick'), (S_['e3'] + 0.1, 'tick'), (S_['e3'] + 1.2, 'whoosh'), (S_['e4'] + 2.0, 'tick'),
           (S_['e5'] + 0.1, 'whoosh'), (S_['e6'] + 0.3, 'tick'), (S_['e6'] + 2.6, 'stamp')]
    ev += [(S_['e7'] + 0.2, 'tick'), (S_['e7'] + 0.9, 'tick'), (S_['e8'] + 1.4, 'tick'), (S_['e8'] + 2.3, 'hit'), (S_['e9'] + 0.1, 'tick'),
           (S_['e10'] + 0.1, 'tick')]
    ev += [(S_['i1'] + 0.1, 'tick'), (S_['i2'] + 0.1, 'whoosh'), (S_['i3'] + 0.6, 'hit'), (S_['i4'] + 0.2, 'tick'), (S_['i5'] + 0.1, 'tick'),
           (S_['i5'] + 2.4, 'hit'), (S_['i6'] + 0.1, 'rise'), (S_['i6'] + 1.0, 'hit')]
    ev += [(S_['y1'] + 1.4, 'tick'), (S_['y2'] - 0.1, 'whoosh'), (S_['y2'] + 1.2, 'stamp')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 1.15, 'hit'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=67, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [draw(g).convert('RGB').resize((360, 640)) for g in ts]
        cols = 5; rows = (len(ims) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 360, rows * 640), (0, 0, 0))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 360, (i // cols) * 640))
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
