"""India's first Christmas cake (24 Dec 2026, 7 PM): a plum cake has no plums ('plum' meant dried fruit); 1883, Thalassery:
a British planter, Brown, asks Mambally Bapu (Royal Biscuit Factory, 1880; biscuits learned in Burma) to copy a cake from England;
French brandy from Mahe swapped for a local brew of cashew apples and a small banana; Malabar spices; a Dharmadam blacksmith's tin;
today (fifth generation, no brew, fruit soaked for months, 50 lakh kg in a Kerala Christmas by bakers' 2022 estimate);
the payoff: Brown called it excellent and ordered twelve more.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues [scenes] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/cake'
LINES = json.load(open('/home/claude/tts/cake.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('plum', ['b1', 'b2', 'b3', 'b4']), ('y1883', ['c1', 'c2', 'c3', 'c4', 'c5']), ('bapu', ['d1', 'd2', 'd3', 'd4']),
          ('swap', ['e1', 'e2', 'e3', 'e4', 'e5']), ('today', ['f0a', 'f0b', 'f1', 'f2', 'f3']), ('back', ['g1', 'g2']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b4': 'And in 1883, one of those cakes reached Kerala.', 'g1': 'So, back to 1883. Did Brown like it?',
            'f0b': "Kerala's bakers once put it at 50 lakh kilos a Christmas.", 'f0a': 'That cake started something big.'})
COLS = ((200, 110, 60), (46, 124, 84), (60, 80, 130), (128, 72, 124), (190, 60, 60), (222, 164, 88))
CAKE_B, CAKE_T = (124, 70, 40), (98, 54, 30)


# ------------------------------------------------------------------ props (copied into scene.py after this reel)
def _bits(p, r, n, x0, x1, y0, y1, s=1.0):
    for _ in range(n):
        x = x0 + (x1 - x0) * r.random(); y = y0 + (y1 - y0) * r.random(); k = r.integers(0, 3)
        col, rx, ry = (((198, 36, 48), 9, 9), ((58, 30, 30), 8, 6), ((238, 212, 160), 11, 6))[k]
        p.ell([x - rx * s, y - ry * s, x + rx * s, y + ry * s], col, ol=None)


@functools.lru_cache(maxsize=16)
def plum_cake(w=420, plate=True, col=CAKE_B):
    """A round, dark fruit cake from the side on a plate, studded with cherries, raisins and cashews (no icing)."""
    h = int(w * 0.66); p = Pen(w, h); r = np.random.default_rng(83); s = w / 420
    if plate: p.ell([w * 0.02, h * 0.74, w * 0.98, h * 0.98], (240, 236, 226), lw=4)
    x0, x1, ty, by, ry = w * 0.1, w * 0.9, h * 0.3, h * 0.78, h * 0.12
    top = tuple(max(0, v - 26) for v in col)
    p.ell([x0, by - ry, x1, by + ry], col, lw=4); p.rect([x0, ty, x1, by], col, ol=None)
    p.line([(x0, ty), (x0, by)]); p.line([(x1, ty), (x1, by)])
    _bits(p, r, 22, x0 + 14 * s, x1 - 14 * s, ty + ry + 6 * s, by + ry * 0.4, s)
    p.ell([x0, ty - ry, x1, ty + ry], top, lw=4); _bits(p, r, 9, x0 + 40 * s, x1 - 40 * s, ty - ry * 0.5, ty + ry * 0.5, s)
    p.arc([x0 + 20 * s, ty - ry + 6 * s, x1 - 20 * s, ty + ry - 6 * s], 200, 300, (150, 96, 60), 4 * s)
    return p.img()


@functools.lru_cache(maxsize=4)
def plum(w=150):
    """A purple plum with a stem and a leaf."""
    p = Pen(w, w * 1.1); h = w * 1.1
    p.ell([w * 0.08, h * 0.2, w * 0.92, h * 0.98], (112, 46, 120), lw=4)
    p.arc([w * 0.3, h * 0.24, w * 0.7, h * 0.94], 250, 290, (150, 90, 160), 4)
    p.ell([w * 0.22, h * 0.36, w * 0.38, h * 0.5], (176, 120, 186), ol=None)
    p.line([(w * 0.5, h * 0.24), (w * 0.56, h * 0.04)], (96, 70, 40), 6)
    p.poly([(w * 0.56, h * 0.1), (w * 0.86, h * 0.02), (w * 0.74, h * 0.18)], (90, 160, 80), lw=3)
    return p.img()


@functools.lru_cache(maxsize=8)
def fruit_bowl(kind='raisins', w=260):
    """A cream bowl heaped with dried fruit: raisins | currants | dates."""
    h = int(w * 0.72); p = Pen(w, h); r = np.random.default_rng({'raisins': 1, 'currants': 2, 'dates': 3}[kind])
    col, rx, ry, n = {'raisins': ((110, 56, 60), 13, 10, 40), 'currants': ((46, 30, 40), 8, 8, 70), 'dates': ((132, 70, 34), 24, 11, 20)}[kind]
    s = w / 260
    for _ in range(n):
        a = r.random() * math.pi; rr = r.random() ** 0.6
        x = w / 2 + math.cos(a) * rr * w * 0.38; y = h * 0.5 - math.sin(a) * rr * h * 0.36
        p.ell([x - rx * s, y - ry * s, x + rx * s, y + ry * s], tuple(int(v + r.integers(-12, 12)) for v in col), lw=2)
    p.poly([(w * 0.04, h * 0.48), (w * 0.96, h * 0.48), (w * 0.8, h * 0.94), (w * 0.2, h * 0.94)], (246, 240, 226), lw=4)
    p.line([(w * 0.08, h * 0.58), (w * 0.92, h * 0.58)], (96, 140, 180), 5)
    return p.img()


@functools.lru_cache(maxsize=8)
def clay_pot(w=260, label=''):
    """A terracotta pot (a home brew) with an optional paper label."""
    h = int(w * 1.15); p = Pen(w, h)
    p.ell([w * 0.06, h * 0.3, w * 0.94, h * 0.98], (192, 98, 58), lw=4)
    p.rect([w * 0.3, h * 0.12, w * 0.7, h * 0.36], (180, 90, 52), lw=4)
    p.rect([w * 0.24, h * 0.06, w * 0.76, h * 0.16], (204, 112, 70), lw=4, r=8)
    p.arc([w * 0.16, h * 0.4, w * 0.84, h * 0.9], 200, 250, (226, 150, 110), 6)
    if label:
        p.rect([w * 0.2, h * 0.56, w * 0.8, h * 0.74], (246, 236, 206), lw=3, r=6); p.text(label, w / 2, h * 0.65, int(w * 0.09), INK)
    return p.img()


@functools.lru_cache(maxsize=4)
def cashew_apple(w=180):
    """A cashew apple (red-yellow fruit) with its kidney-shaped nut hanging below."""
    h = int(w * 1.25); p = Pen(w, h)
    p.poly([(w * 0.2, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.28, h * 0.72), (w * 0.1, h * 0.5)], (232, 92, 48), lw=4)
    p.poly([(w * 0.5, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.5, h * 0.72)], (246, 176, 54), ol=None)
    p.line([(w * 0.5, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.5, h * 0.72)], INK, 4)
    p.ell([w * 0.3, h * 0.7, w * 0.7, h * 0.98], (150, 136, 104), lw=4); p.arc([w * 0.4, h * 0.8, w * 0.6, h * 1.02], 200, 340, INK, 3)
    p.line([(w * 0.5, h * 0.12), (w * 0.5, h * 0.0)], (96, 70, 40), 6)
    return p.img()


@functools.lru_cache(maxsize=4)
def small_banana(w=200):
    """A small yellow banana."""
    h = int(w * 0.6); p = Pen(w, h); pts = []
    for k in range(13): a = math.pi * (0.15 + 0.7 * k / 12); pts.append((w / 2 - math.cos(a) * w * 0.44, h * 0.05 + math.sin(a) * h * 0.7))
    inner = [(x, y - h * 0.26 * math.sin(math.pi * i / 12)) for i, (x, y) in enumerate(pts)]
    p.poly(pts + inner[::-1], (246, 208, 64), lw=4); p.line([pts[0], (pts[0][0] - 10, pts[0][1] - 8)], (90, 70, 40), 8)
    return p.img()


@functools.lru_cache(maxsize=8)
def spice(kind='cinnamon', w=150):
    """One spice: cinnamon (two rolled sticks) | nutmeg | cloves."""
    p = Pen(w, w)
    if kind == 'cinnamon':
        for k, dy in enumerate((0.36, 0.58)):
            p.rect([w * 0.08, w * (dy - 0.09), w * 0.92, w * (dy + 0.09)], (168, 96, 52), lw=3, r=8)
            p.ell([w * 0.82, w * (dy - 0.09), w * 0.98, w * (dy + 0.09)], (200, 130, 80), lw=3); p.arc([w * 0.85, w * (dy - 0.05), w * 0.95, w * (dy + 0.05)], 0, 300, (120, 66, 34), 3)
    elif kind == 'nutmeg':
        p.ell([w * 0.14, w * 0.16, w * 0.86, w * 0.86], (150, 92, 52), lw=4)
        for k in range(4): p.arc([w * (0.2 + k * 0.05), w * 0.2, w * (0.8 - k * 0.05), w * 0.82], 120, 330, (110, 62, 32), 3)
    else:
        for k in range(3):
            x = w * (0.28 + 0.22 * k); p.line([(x, w * 0.34), (x + 6, w * 0.86)], (100, 58, 34), 9)
            for a in range(4): p.ell([x - 16 + (a % 2) * 16, w * 0.18 + (a // 2) * 14, x + (a % 2) * 16, w * 0.32 + (a // 2) * 14], (120, 70, 40), lw=2)
    return p.img()


@functools.lru_cache(maxsize=4)
def cake_tin(w=300):
    """A round tin cake mould from the side."""
    h = int(w * 0.5); p = Pen(w, h)
    p.ell([w * 0.04, h * 0.56, w * 0.96, h * 0.96], (150, 156, 164), lw=4); p.rect([w * 0.04, h * 0.24, w * 0.96, h * 0.76], (176, 182, 190), ol=None)
    p.line([(w * 0.04, h * 0.24), (w * 0.04, h * 0.76)]); p.line([(w * 0.96, h * 0.24), (w * 0.96, h * 0.76)])
    p.ell([w * 0.04, h * 0.04, w * 0.96, h * 0.44], (120, 126, 134), lw=4); p.line([(w * 0.2, h * 0.5), (w * 0.2, h * 0.78)], (230, 234, 240), 8)
    return p.img()


@functools.lru_cache(maxsize=2)
def hammer(w=200):
    p = Pen(w, w); p.rect([w * 0.44, w * 0.2, w * 0.56, w * 0.98], (150, 100, 60), lw=4, r=6); p.rect([w * 0.14, w * 0.04, w * 0.86, w * 0.26], (110, 114, 122), lw=4, r=6)
    return p.img()


@functools.lru_cache(maxsize=4)
def sail_ship(w=420):
    """A three-masted sailing ship from the side (sits on the waterline at its bottom)."""
    h = int(w * 0.9); p = Pen(w, h)
    p.poly([(w * 0.02, h * 0.72), (w * 0.98, h * 0.72), (w * 0.84, h * 0.96), (w * 0.14, h * 0.96)], (120, 70, 40), lw=4)
    p.line([(w * 0.06, h * 0.8), (w * 0.94, h * 0.8)], (236, 200, 120), 5)
    for k, x in enumerate((0.28, 0.5, 0.72)):
        mh = (0.12, 0.04, 0.14)[k]; p.line([(w * x, h * 0.72), (w * x, h * mh)], (90, 56, 30), 7)
        for j, (y0, y1, sw) in enumerate(((mh + 0.06, mh + 0.28, 0.1), (mh + 0.32, 0.66, 0.13))):
            p.poly([(w * (x - sw), h * y0), (w * (x + sw), h * y0), (w * (x + sw * 1.1), h * y1), (w * (x - sw * 1.1), h * y1)], (246, 240, 222), lw=3)
    p.poly([(w * 0.72, h * 0.04), (w * 0.84, h * 0.08), (w * 0.72, h * 0.12)], (190, 60, 60), lw=2)
    return p.img()


@functools.lru_cache(maxsize=2)
def bakery_world(width=1500):
    """An old bakery inside: a brick oven on the left with a fire, shelves of glass biscuit jars, a wooden counter whose top
    is at y 1300 (stand props on it at y ~1300). People stand behind the counter, feet hidden."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    p.rect([-10, 180, width + 10, 1300], (238, 214, 172), ol=None)
    for x in range(-10, width, 60): p.line([(x, 180), (x, 1300)], (226, 200, 158), 3)
    for sy in (640, 900):
        p.rect([520, sy, width + 10, sy + 24], (150, 98, 60), lw=4)
        for i in range(8):
            x = 560 + i * 120; jh = 150 if (i + sy // 100) % 2 else 120
            p.rect([x, sy - jh, x + 92, sy - 2], (214, 232, 236), lw=4, r=12); p.rect([x - 4, sy - jh - 20, x + 96, sy - jh + 6], (176, 120, 70), lw=3, r=6)
            for k in range(3): p.ell([x + 14 + k * 22, sy - 44 - (k % 2) * 30, x + 40 + k * 22, sy - 18 - (k % 2) * 30], (222, 170, 96), ol=(170, 120, 60), lw=2)
    p.rect([20, 520, 480, 1300], (176, 82, 56), lw=5)
    for y in range(540, 1300, 44):
        for x in range(20 + (22 if (y // 44) % 2 else 0), 480, 88): p.rect([x, y, x + 86, y + 42], (190, 94, 64), ol=(150, 66, 44), lw=2)
    p.ell([110, 820, 390, 1140], (40, 24, 20), lw=5); p.rect([110, 980, 390, 1240], (40, 24, 20), ol=None); p.line([(110, 980), (110, 1240)], INK, 5); p.line([(390, 980), (390, 1240)], INK, 5)
    p.rect([-10, 1290, width + 10, 1330], (128, 82, 48), lw=4); p.rect([-10, 1330, width + 10, H + 10], (150, 98, 60), lw=4)
    for x in range(30, width, 250): p.rect([x, 1370, x + 220, H + 10], (166, 112, 72), lw=4, r=8)
    c.alpha_composite(p.img()); return c


def fire(c, x, y, t, w=200):
    for k in range(5):
        ph = t * 7 + k * 1.3; fh = w * (0.6 + 0.25 * math.sin(ph)); fx = x + (k - 2) * w * 0.17
        col = ((255, 196, 60), (246, 120, 40), (255, 220, 120))[k % 3]
        overlay(c, lambda d, lay, fx=fx, fh=fh, col=col: d.polygon([(fx - w * 0.12, y), (fx + w * 0.12, y), (fx + 6 * math.sin(ph), y - fh)], fill=col + (230,)))


# ------------------------------------------------------------------ helpers
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0, alpha=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5) * alpha, rot=rot)
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def dim(c, a=150, col=(16, 16, 28)): overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=col + (a,)))
def xmark(c, x, y, s, t, t0):
    q = prog(t, t0, 0.3)
    if q > 0: overlay(c, lambda d, lay: cross(d, x, y, s * eo(q), RED, 16))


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
    tb = text_img(big, 'anton', 150 * 2, col)
    if tb.width > (w - 60) * 2: tb = tb.resize((int((w - 60) * 2), int(tb.height * (w - 60) * 2 / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w - tb.width / 2), int(2 * 128 - tb.height / 2)))
    p.text(small, w / 2, 236, 38, WHITE); return p.img()


def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    sz = 44; a = ptext(s, sz, (255, 255, 255))
    while a.width > 850: sz -= 1; a = ptext(s, sz, (255, 255, 255))
    box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98)); paste(c, box, W / 2, 1375, alpha=eo(q))


HOME = living_room(night=True)
OLDK = kitchen_world()
BEACH = beach_world()
STREET = street_world(('SPICES', 'ROYAL BISCUIT', 'TAILOR', 'TEA STALL', 'CLOTH'), seed=5, backdrop='hills')
def stand(c, im, x): paste(c, im, x, 1172, scale=1.5)
BAK = bakery_world()
NEWK = kitchen_world()
BROWN = person('office', (236, 232, 220), 0, 330); BAPU = person('man', (246, 242, 232), 2, 330); BROWN_W = person('office', (236, 232, 220), 0, 330, wave=1)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    ask = cu['a2']; c.alpha_composite(view(HOME, x=210, zoom=1.03 + 0.01 * t)); dim(c, 90)
    sh = math.sin(t * 34) * 8 * (1 - prog(t, 0, 0.5))
    paste(c, plum_cake(620), W / 2 + sh, 1080, scale=hit_scale(t, 0, 0.3) * (1 + 0.012 * t))
    paste(c, plum(190), 860, 760, rot=swing(t, 6, 3)); overlay(c, lambda d, lay: cross(d, 860, 770, 95, RED, 16))
    if t < ask: paste(c, banner(('NO PLUMS', 'IN PLUM CAKE.'), 150, gold_words=('PLUMS',)), W / 2, 470, scale=hit_scale(t, 0, 0.3) * (1 + 0.01 * t))
    else:
        paste(c, banner(('NO PLUMS', 'IN PLUM CAKE.'), 100, gold_words=('PLUMS',)), W / 2, 400, alpha=0.95)
        pin(c, "INDIA'S FIRST ONE BROKE THE RECIPE TOO", 'gold', 38, W / 2, 625, t, ask + 0.1)
        pin(c, 'DID IT WORK?', 'red', 52, W / 2, 1390, t, ask + DURS['a2'] - 0.9)


def s_plum(c, t, cu):
    b4 = cu['b4']
    if t < b4:
        c.alpha_composite(view(OLDK, x=200, zoom=1.0 + 0.008 * t)); dim(c, 60)
        paste(c, plum_cake(440), W / 2, 1180, scale=0.9 + 0.01 * t)
        pin(c, "'PLUM' = DRIED FRUIT", 'dark', 58, W / 2, 420, t, cu['b1'] + 0.6)
        for i, (k, lab) in enumerate((('raisins', 'RAISINS'), ('currants', 'CURRANTS'), ('dates', 'DATES'))):
            t0 = cu['b2'] + i * DURS['b2'] / 3; x = 220 + i * 320
            pop_in(c, fruit_bowl(k, 250), x, 700, t, t0); pin(c, lab, 'light', 34, x, 830, t, t0 + 0.1)
        if t >= cu['b3']:
            q = prog(t, cu['b3'], 0.5); paste(c, bottle((150, 80, 30), 'BRANDY', (120, 40, 40), 300), 880, 1080, rot=-50 * eo(q), alpha=eo(q * 2))
            if q >= 1: overlay(c, lambda d, lay: [d.ellipse([700 + k * 6, 1080 + ((t * 600 + k * 70) % 120), 712 + k * 6, 1094 + ((t * 600 + k * 70) % 120)], fill=(170, 96, 40, 220)) for k in range(4)])
            pin(c, 'KEEPS FOR WEEKS', 'gold', 46, W / 2, 960, t, cu['b3'] + 1.4)
    else:
        tt = t - b4; c.alpha_composite(view(BEACH, x=200 + tt * 25))
        paste(c, sail_ship(440), -200 + tt * 260, 1080, rot=swing(t, 2, 2))
        pin(c, 'FROM ENGLAND TO KERALA', 'dark', 50, W / 2, 470, t, b4 + 0.2)
        pop_in(c, plum_cake(200, plate=False), -200 + tt * 260, 790, t, b4 + 0.4)


def s_1883(c, t, cu):
    c2 = cu['c2']
    if t < c2:
        c.alpha_composite(view(BEACH, x=300 + t * 30)); paste(c, sail_ship(380), 760 + t * 30, 1070, rot=swing(t, 2, 2))
        pin(c, 'THALASSERY, KERALA', 'dark', 60, W / 2, 440, t, 0.15); pin(c, 'MALABAR COAST', 'gold', 42, W / 2, 560, t, 0.5)
        return
    tt = t - c2; c.alpha_composite(view(STREET, x=0 + tt * 8, zoom=1.0 + 0.006 * tt))
    bx = min(420, -80 + tt * 300); on_ground(c, BROWN, bx, dy=40 + (walk_y(t) if bx < 420 else 0))
    pin(c, 'A BRITISH PLANTER: MR BROWN', 'dark', 46, W / 2, 440, t, c2 + 0.3)
    if t >= cu['c3']:
        pin(c, 'CINNAMON ESTATE, ANJARAKANDY', 'light', 40, W / 2, 560, t, cu['c3']); pop_in(c, spice('cinnamon', 150), 880, 700, t, cu['c3'] + 0.2, rot=swing(t, 4, 2))
    if t >= cu['c4']:
        pop_in(c, plum_cake(200), bx + 70, GROUND + 40 - 140, t, cu['c4']); pin(c, 'FROM ENGLAND', 'gold', 34, bx + 70, GROUND + 40 - 30, t, cu['c4'] + 0.3)
    if t >= cu['c5']: pop_in(c, speech('Can you make / one like this?', 520, 44, 'left'), 720, 760, t, cu['c5'])


@functools.lru_cache(maxsize=1)
def cake_bisc():
    p = Pen(110, 110); p.ell([8, 8, 102, 102], (226, 176, 96), lw=4)
    for a in range(6): p.ell([50 + 30 * math.cos(a) - 4, 50 + 30 * math.sin(a) - 4, 50 + 30 * math.cos(a) + 4, 50 + 30 * math.sin(a) + 4], (170, 120, 60), ol=None)
    return p.img()


def counter(c, x0=150):
    paste(c, Image.fromarray(np.asarray(BAK)[1290:1920, x0:x0 + 1080]).convert('RGBA'), W / 2, 1290 + 315)


def s_swap(c, t, cu):
    c.alpha_composite(view(BAK, x=300, zoom=1.0 + 0.005 * t)); dim(c, 40)
    e2, e3, e4, e5 = cu['e2'], cu['e3'], cu['e4'], cu['e5']
    if t < e4:
        ox = -500 * eo(prog(t, e2 + 0.6, 0.5))
        pop_in(c, bottle((150, 80, 30), 'BRANDY', (120, 40, 40), 380), 300 + ox, 1130, t, cu['e1'] + 0.1)
        pin(c, 'FRENCH, FROM MAHE', 'light', 38, 300 + ox, 880, t, cu['e1'] + 0.6)
        if t >= e2: xmark(c, 300 + ox, 1130, 140, t, e2 + 0.1)
        if t >= e2: pop_in(c, clay_pot(300, 'LOCAL BREW'), 700, 1150, t, e2 + 0.7)
        pin(c, 'THE RECIPE SAID:', 'dark', 44, W / 2, 430, t, cu['e1'] + 0.1)
        if t >= e2: pin(c, 'BAPU USED:', 'gold', 50, W / 2, 540, t, e2 + 0.7)
        if t >= e3:
            pop_in(c, cashew_apple(170), 380, 760, t, e3 + 0.2, rot=swing(t, 5, 2)); pin(c, 'CASHEW APPLE', 'light', 34, 380, 900, t, e3 + 0.3)
            pop_in(c, small_banana(210), 800, 760, t, e3 + DURS['e3'] * 0.55, rot=swing(t, 5, 2.2)); pin(c, 'KADALI BANANA', 'light', 34, 800, 880, t, e3 + DURS['e3'] * 0.6)
    elif t < e5:
        pin(c, 'SPICES FROM THE MALABAR COAST', 'dark', 42, W / 2, 440, t, e4)
        for i, (k, lab) in enumerate((('cinnamon', 'CINNAMON'), ('nutmeg', 'NUTMEG'), ('cloves', 'CLOVES'))):
            t0 = e4 + DURS['e4'] * (0.42 + 0.19 * i); x = 300 + i * 240
            pop_in(c, spice(k, 220), x, 800, t, t0, rot=swing(t + i, 3, 2)); pin(c, lab, 'light', 36, x, 960, t, t0 + 0.1)
        paste(c, plum_cake(380), W / 2, 1180, alpha=eo(prog(t, e4, 0.4)))
    else:
        tt = t - e5; pop_in(c, cake_tin(420), W / 2, 1160, t, e5 + 0.1)
        hit = (tt * 2.2) % 1; paste(c, hammer(240), W / 2 + 160, 960, rot=-40 + 70 * (hit if hit < 0.5 else 1 - hit) * 2)
        pin(c, 'A BLACKSMITH IN DHARMADAM', 'dark', 44, W / 2, 440, t, e5 + 0.2); pin(c, 'MADE THE TIN', 'gold', 44, W / 2, 555, t, e5 + 0.5)
    counter(c, 300)
    if t < e4: src(c, 'The Better India; Kerala Tourism; Deccan Herald (Dec 2025)', t, cu['e1'] + 0.5)
    else: src(c, 'Deccan Herald (Dec 2025); The Better India', t, e4 + 0.3)


def s_today(c, t, cu):
    c.alpha_composite(view(NEWK, x=200, zoom=1.0 + 0.006 * t))
    f0b, f1, f2, f3 = cu['f0b'], cu['f1'], cu['f2'], cu['f3']
    if t < f1:
        for i in range(10):
            x = 140 + (i % 5) * 200; y = 1180 - (i // 5) * 150; pop_in(c, plum_cake(190), x, y, t, 0.1 + i * 0.12)
        pin(c, 'TODAY', 'gold', 54, W / 2, 430, t, 0.1)
        if t >= f0b: pop_in(c, num_card('50 LAKH KG', 'OF CAKE IN ONE KERALA CHRISTMAS'), W / 2, 680, t, f0b + 0.3); src(c, "Kerala bakers' estimate, Onmanorama (24 Dec 2022)", t, f0b + 0.5)
    elif t < f3:
        paste(c, plum_cake(480), W / 2, 1150, scale=1 + 0.01 * (t - f1))
        pin(c, '5TH GENERATION, THALASSERY', 'dark', 46, W / 2, 440, t, f1 + 0.2); src(c, 'Kerala Tourism (2026); Deccan Herald (Dec 2025)', t, f1 + 0.4)
        if t >= f2:
            pop_in(c, clay_pot(240, 'LOCAL BREW'), 860, 760, t, f2 + 0.1); xmark(c, 860, 770, 120, t, f2 + 0.4)
            pin(c, 'NO BREW NOW', 'red', 46, 300, 760, t, f2 + 0.9)
    else:
        pop_in(c, sugar_jar(0.85, 420, 'SOAKING'), 330, 1100, t, f3 + 0.1)
        overlay(c, lambda d, lay: [d.ellipse([260 + (k * 37) % 140, 980 + (k * 53) % 180 + 6 * math.sin(t * 3 + k), 282 + (k * 37) % 140, 998 + (k * 53) % 180 + 6 * math.sin(t * 3 + k)], fill=((198, 36, 48, 230), (70, 34, 34, 230), (238, 212, 160, 230))[k % 3]) for k in range(14)] if t >= f3 + 0.4 else None)
        pop_in(c, num_card('6 MONTHS', 'SOAKING THE FRUIT', 520), 700, 760, t, f3 + DURS['f3'] * 0.5)
        src(c, 'A Tiruchirappalli bakery to ANI (22 Dec 2026)', t, f3 + 0.4)


def s_back(c, t, cu):
    c.alpha_composite(view(BAK, x=150, zoom=1.02 + 0.006 * t)); fire(c, 250, 1235, t, 200)
    stand(c, BAPU, 760); stand(c, BROWN_W if t >= cu['g2'] else BROWN, 400)
    counter(c, 150); paste(c, plum_cake(300), 600, 1215)
    pin(c, 'DID BROWN LIKE IT?', 'red', 56, W / 2, 440, t, cu['g1'] + DURS['g1'] * 0.5)
    if t >= cu['g2']: pop_in(c, speech('Excellent.', 380, 52, 'left'), 560, 780, t, cu['g2'])


def s_end(c, t, cu):
    k = cu['i1']; d = DURS['i1']; z2 = k + d * 0.5; z = k + d - 0.55
    c.alpha_composite(view(BAK, x=150, zoom=1.04)); fire(c, 250, 1235, t, 200); dim(c, 90)
    if t >= z2:
        for i in range(12):
            x = 190 + (i % 4) * 233; y = 1200 - (i // 4) * 115; pop_in(c, plum_cake(170), x, y, t, z2 + 0.06 * i)
    c.paste(sepia(c, 0.6))
    q = prog(t, k, 0.3); paste(c, banner(('NO PLUMS.', 'NO BRANDY.'), 110, gold_words=()), W / 2, 420, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 2))
    if t >= z2:
        q2 = prog(t, z2, 0.3); paste(c, banner(('AND HE ORDERED', '12 MORE.'), 130, gold_words=('12', 'MORE.')), W / 2, 760, scale=(1.5 - 0.5 * eo(q2)) * hit_scale(t, z, 0.3), alpha=eo(q2 * 2))
    if z <= t < z + 0.3: overlay(c, lambda d_, lay: d_.rectangle([0, 0, W, H], fill=(255, 250, 230, int(130 * (1 - prog(t, z, 0.3))))))
    question_box(c, 'Plum cake tomorrow: with rum, or without?', t, z + 0.2)


def s_bapu2(c, t, cu):
    c.alpha_composite(view(BAK, x=150, zoom=1.0 + 0.006 * t)); fire(c, 250, 1235, t, 200)
    stand(c, BAPU, 700); counter(c, 150)
    pin(c, 'MAMBALLY BAPU', 'dark', 60, W / 2, 430, t, cu['d1'] + 0.2); pin(c, 'ROYAL BISCUIT FACTORY, SINCE 1880', 'light', 36, W / 2, 545, t, cu['d1'] + 0.6)
    if t >= cu['d2']:
        for i in range(5): pop_in(c, cake_bisc(), 240 + i * 150, 1250, t, cu['d2'] + 0.1 * i)
        if t < cu['d4']: pin(c, 'BISCUITS: LEARNED IN BURMA', 'gold', 42, W / 2, 660, t, cu['d2'] + 0.4)
    if cu['d3'] <= t < cu['d4']:
        q = prog(t, cu['d3'], 0.4); paste(c, text_img('?', 'anton', 300, GOLD), 330, 900, scale=0.6 + 0.4 * back(q), alpha=eo(q * 2))
        pop_in(c, plum_cake(220), 330, 1180, t, cu['d3'], alpha=0.85)
    if t >= cu['d4']:
        dim(c, 120); pop_in(c, quote_card(('"No Indian is known to have', 'baked a cake before that', 'in India."'), 900, 50), W / 2, 860, t, cu['d4'])
        pin(c, 'HIS FAMILY SAYS', 'gold', 42, W / 2, 690, t, cu['d4'] + 0.3); src(c, 'Premnath Mambally to The News Minute (2021)', t, cu['d4'] + 0.5)
    elif t < cu['d4']: src(c, 'The News Minute; The Better India; Kerala Tourism', t, cu['d1'] + 0.6)


FN = {'hook': s_hook, 'plum': s_plum, 'y1883': s_1883, 'bapu': s_bapu2, 'swap': s_swap, 'today': s_today, 'back': s_back, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    yr = None; sep = 0
    if name == 'plum':
        if t >= cu['b4']: yr, sep = '1883', 0.55
        else: sep = 0.35
        if t < cu['b4']: src(c, 'Wikipedia (Plum cake); Lancaster University (2013); Madhyamam (Dec 2025)', t, cu['b1'] + 0.5)
    if name in ('y1883', 'bapu', 'swap', 'back', 'end'): yr, sep = ('1883', 0.6) if name != 'end' else (None, 0)
    if name == 'y1883': src(c, 'The News Minute; Kerala Tourism; The Better India; Deccan Herald', t, 0.4)
    if name == 'back' and t >= cu['g2']: src(c, 'Mambally family, via The News Minute (2021)', t, cu['g2'] + 0.2)
    if name == 'today': yr = '2026'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    def a(k, *xs): ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    a('a1', (0.0, 'hit'), (1.6, 'tick')); a('a2', (0.1, 'hit'), (DURS['a2'] - 0.9, 'tick'))
    a('b1', (0.6, 'hit')); a('b2', (0.0, 'tick'), (DURS['b2'] / 3, 'tick'), (DURS['b2'] * 2 / 3, 'tick')); a('b3', (0.1, 'whoosh'), (1.4, 'tick')); a('b4', (0.05, 'whoosh'), (0.4, 'tick'))
    a('c1', (0.15, 'hit'), (0.5, 'tick')); a('c2', (0.3, 'tick')); a('c3', (0.0, 'tick'), (0.2, 'tick')); a('c4', (0.0, 'hit')); a('c5', (0.0, 'tick'))
    a('d1', (0.2, 'hit'), (0.6, 'tick')); a('d2', (0.1, 'tick'), (0.3, 'tick'), (0.5, 'tick')); a('d3', (0.0, 'hit')); a('d4', (0.0, 'whoosh'), (0.3, 'tick'))
    a('e1', (0.1, 'hit'), (0.6, 'tick')); a('e2', (0.1, 'stamp'), (0.6, 'whoosh'), (0.7, 'hit')); a('e3', (0.2, 'tick'), (DURS['e3'] * 0.55, 'tick'))
    a('e4', (0.0, 'tick'), (DURS['e4'] * 0.42, 'tick'), (DURS['e4'] * 0.61, 'tick'), (DURS['e4'] * 0.8, 'tick'))
    a('e5', (0.1, 'hit'), (0.55, 'tick'), (1.0, 'tick'), (1.45, 'tick'))
    a('f0a', (0.1, 'whoosh'), (0.4, 'tick'), (0.8, 'tick')); a('f0b', (0.3, 'hit')); a('f1', (0.2, 'tick')); a('f2', (0.4, 'stamp'), (0.9, 'tick')); a('f3', (0.1, 'tick'), (DURS['f3'] * 0.5, 'hit'))
    a('g1', (0.05, 'whoosh'), (DURS['g1'] * 0.5, 'tick')); a('g2', (0.0, 'hit'))
    a('i1', (0.0, 'hit'), (DURS['i1'] * 0.5, 'hit'), (DURS['i1'] - 0.55, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=83, drop=S_['i1'] - 0.45); print('audio ok', T.total)


def sheet(name, ts):
    cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((len(ts) + cols - 1) // cols) * ch))
    for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    sh_.save(f'{D}/chk/{name}.jpg', quality=88)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True); PARTS = f'{D}/parts'
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet': sheet(sys.argv[2], [float(g) for g in sys.argv[3:]])
    elif mode == 'cues':
        for n, ks in SCENES:
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            sheet('cue_' + n, [x for k in ks for x in (T.start[k] + DURS[k] * 0.45, T.start[k] + DURS[k] - 0.05)])
    elif mode == 'scene':
        os.makedirs(PARTS, exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{PARTS}/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
