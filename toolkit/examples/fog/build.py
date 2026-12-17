"""Delhi fog reel (17 Dec 2026, 7 PM): fog cancelled 33 flights, but planes can land themselves. So why does fog still win?
Landing at Delhi needs 50 m of visibility, take-off 125 m. Illustrated style, ~105 s.
python3 build.py info | still <t>... | sheet <name> <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/fog'
LINES = json.load(open('/home/claude/tts/fog.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('cloud', ['b1', 'b2', 'b3', 'b4']), ('beams', ['c1', 'c2', 'c3', 'c4', 'c5']), ('fifty', ['d1', 'd2']),
          ('catch', ['e1', 'e2', 'e3']), ('case', ['f1', 'f2', 'f3', 'f4', 'f5']), ('leave', ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']),
          ('tomorrow', ['h1', 'h2']), ('payoff', ['i1', 'i2']), ('end', ['j1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Fog just cancelled 33 flights in Delhi. But planes can land themselves.',
            'd1': 'In Delhi, that works with just 50 metres of visibility.', 'f1': 'Christmas week, 2023. Thick fog over Delhi.',
            'f2': 'In about four days, nearly 60 flights were sent to other cities.', 'f5': "India's air regulator fined two airlines, ₹30 lakh each.",
            'g5': 'One Sunday in January 2024, departures stopped until 11 in the morning.', 'i1': 'To land in Delhi, you need to see 50 metres.', 'i2': 'To take off? 125 metres.'})
BLUE_T, TEAL_T, ORNG = (58, 98, 158), (40, 130, 130), (222, 128, 48)
OK_C = (46, 160, 90)
AIR, RWY, DEL, DELN = airport_world(), runway_world(), delhi_world(), delhi_world(night=True)


# ------------------------------------------------------------------ helpers
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(20, 26, 40)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
@functools.lru_cache(maxsize=64)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub: ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def src(c, s, t, t0): src_pill(c, s, alpha=eo(prog(t, t0, 0.3)), y=1395)
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-5, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
@functools.lru_cache(maxsize=12)
def J(w, tail=BLUE_T): return jet(w, tail=tail)
@functools.lru_cache(maxsize=4)
def top_jet(w=150):
    """The same plane seen from above, flying right."""
    p = Pen(w, w); m = w / 2
    p.poly([(w * .52, m), (w * .30, w * .04), (w * .42, w * .04), (w * .68, m), (w * .42, w * .96), (w * .30, w * .96)], (190, 196, 206), lw=3)
    p.poly([(w * .12, m), (w * .02, w * .32), (w * .10, w * .32), (w * .22, m), (w * .10, w * .68), (w * .02, w * .68)], BLUE_T, lw=3)
    p.rect([w * .05, m - w * .065, w * .97, m + w * .065], (246, 246, 250), lw=3, r=w * .06)
    return p.img()
def cone(c, x0, y0, x1, y1, half, col, p=1.0, a=110):
    """A beam: narrow at the antenna (x0, y0), `half` px wide at (x1, y1), drawn out to fraction p."""
    if p <= 0: return
    xe, ye, hw = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, half * p; L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    def fn(d, lay):
        d.polygon([(x0, y0), (xe + nx * hw, ye + ny * hw), (xe - nx * hw, ye - ny * hw)], fill=col + (a,)); d.line([(x0, y0), (xe, ye)], fill=col + (255,), width=6)
    overlay(c, fn)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(AIR, x=180, zoom=1.0 + 0.05 * t / 7)); haze(c, 110)
    drift_fog(c, t, 900, 0.95, 40); sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.35))
    on_g = J(700, (200, 52, 48)); gx = 540 + sh
    paste(c, on_g, gx, 1300 - on_g.height / 2 + 3 * math.sin(t * 2), scale=hit_scale(t, 0.0, 0.35))
    drift_fog(c, t, 1230, 1.0, 64, seed=8); drift_fog(c, t, 1330, 0.9, -50, seed=11)
    if int(t * 2.4) % 2 == 0: overlay(c, lambda d, lay: [d.ellipse([gx - 20 - r, 1120 - r, gx - 20 + r, 1120 + r], fill=(255, 70, 60, a)) for r, a in ((70, 50), (40, 90), (14, 255))])
    paste(c, banner(('FOG CANCELLED', '33 FLIGHTS'), 142, gold_words=('33',)), W / 2 + sh, 520, scale=hit_scale(t, 0.0, 0.3))
    t1 = cu['a1'] + 2.75
    if t >= t1: fstamp(c, 'PLANES CAN LAND THEMSELVES', W / 2, 830, t, t1 + 0.3, 70, OK_C, rot=-3)
    pin(c, 'So why does fog still win?', 'gold', 50, W / 2, 985, t, cu['a2'])
    src(c, 'Delhi airport, by 8 AM, 17 Dec 2026 (Flightradar24 via Business Today; WION)', t, 0.6)


@functools.lru_cache(maxsize=2)
def field_night():
    c = night_sky(W, H, 5, 200, (12, 18, 44), (52, 62, 108)).copy(); p = Pen(W, H)
    p.rect([-10, 1120, W + 10, H], (70, 88, 70), ol=None); p.rect([-10, 1120, W + 10, 1134], (50, 64, 52), ol=None)
    for k in range(26): x = 20 + k * 42; p.line([(x, 1126), (x - 6, 1104)], (96, 122, 92), 4); p.line([(x, 1126), (x + 7, 1106)], (96, 122, 92), 4)
    c.alpha_composite(p.img()); paste(c, house(250, (150, 130, 120), (96, 56, 50)), 860, 1010); return c


def s_cloud(c, t, cu):
    if t < cu['b3']:
        c.alpha_composite(view(DEL, x=20 + 60 * t / 7, zoom=1.0 + 0.03 * t / 7)); haze(c, 60)
        drift_fog(c, t, 1020, 0.8, 30)
        drop = eio(prog(t, cu['b2'] + 0.2, 1.5))
        for k, (x, w_, y1) in enumerate(((200, 560, 1180), (640, 680, 1240), (980, 520, 1150))):
            paste(c, cloud(w_, k + 2), x, 430 + (y1 - 430) * drop, alpha=0.97)
        drift_fog(c, t, 1270, 0.95, 50, seed=8)
        if t < cu['b2']:
            pin(c, 'DELHI, THIS MORNING', 'dark', 48, W / 2, 560, t, cu['b1'] + 0.1)
            pin(c, '100+ flights delayed', 'red', 46, W / 2, 680, t, cu['b1'] + 1.2)
        else: pin(c, 'FOG = A CLOUD ON THE GROUND', 'gold', 46, W / 2, 560, t, cu['b2'] + 1.5)
        src(c, '103 to 119 delayed by 7 to 8 AM, counts vary (Business Today, WION, 17 Dec 2026)', t, cu['b1'] + 1.2)
        return
    c.alpha_composite(field_night()); twinkle(c, t)
    u = t - cu['b3']; cold = prog(t, cu['b4'], 1.0)
    if cold < 1:
        def fn(d, lay):
            for k in range(6):
                f = (u * 0.5 + k * 0.37) % 1; x = 110 + k * 120; y = 1100 - 380 * f; a = int(255 * math.sin(f * math.pi) * (1 - cold))
                pts = [(x + 16 * math.sin(j * 0.9 + u * 3), y + j * 16) for j in range(8)]
                d.line(pts, fill=ORNG + (a,), width=13, joint='curve'); d.polygon([(pts[0][0] - 24, pts[0][1] + 6), (pts[0][0] + 24, pts[0][1] + 6), (pts[0][0], pts[0][1] - 30)], fill=ORNG + (a,))
        overlay(c, fn)
        pin(c, 'GROUND LOSES HEAT', 'light', 48, W / 2, 470, t, cu['b3'] + 1.4)
    if cold > 0:
        for k, (y, s_, sp) in enumerate(((1080, 5, 30), (980, 8, -24), (1180, 11, 44))): drift_fog(c, t, y, 0.9 * eo(prog(t, cu['b4'] + 0.5 + k * 0.5, 1.6)), sp, seed=s_)
        q = prog(t, cu['b4'] + 1.6, 0.45)                                # a magnifier over the fog: it's all tiny drops
        if q > 0:
            m = magnifier(620); cx, cy = 430, 800; r0 = 190
            def dr(d, lay):
                d.ellipse([cx - 99 - r0, cy - 99 - r0, cx - 99 + r0, cy - 99 + r0], fill=(120, 150, 180, int(235 * q))); rr = _drops()
                for (a, b, z) in rr:
                    x = cx - 99 + a * r0; y = cy - 99 + b * r0 + 5 * math.sin(t * 2 + a * 9); s = 8 + 12 * z
                    d.ellipse([x - s, y - s, x + s, y + s], fill=(226, 240, 250, int(255 * q)), outline=(70, 110, 150, int(255 * q)), width=3)
            overlay(c, dr); paste(c, m, cx, cy, alpha=q)
            pin(c, 'TINY DROPS', 'gold', 50, 780, 560, t, cu['b4'] + 2.1)
    src(c, 'How winter (radiation) fog forms: The Better India, citing IMD research', t, cu['b3'] + 0.4)


@functools.lru_cache(maxsize=1)
def _drops():
    r = np.random.default_rng(4); out = []
    while len(out) < 34:
        a, b = r.uniform(-0.85, 0.85, 2)
        if a * a + b * b < 0.68 and all((a - x) ** 2 + (b - y) ** 2 > 0.035 for x, y, _ in out): out.append((a, b, r.random()))
    return out


def s_beams(c, t, cu):
    pan = 200 + 60 * eio(t / 16); c.alpha_composite(view(RWY, x=pan)); haze(c, 70)
    drift_fog(c, t, 760, 0.95, 30); drift_fog(c, t, 1050, 0.75, -24, seed=8)
    ax, ay = 900, 1150; sx, sy = 80, 690                                 # antenna; far end of the glide path
    paste(c, ils_mast(), ax, 1172)
    if t >= cu['c3']:
        radio_waves(c, ax - 30, 1090, t, a0=150, a1=240, col=(255, 226, 120))
    p2 = eo(prog(t, cu['c4'] + 1.45, 0.7))
    cone(c, 700, 1262, sx - 60, 740, 70, (255, 190, 60), p2, 95)
    fl = eio(prog(t, cu['c5'] + 0.1, 2.6)); bob = 5 * math.sin(t * 2.2)
    if t < cu['c5']: x, y = 250 + 40 * eio(t / 12), 830 + bob - 10 * (t / 12)
    else: x, y = 290 + (570 - 290) * fl, 825 + (1222 - 825) * min(1, fl * 1.02)
    rot = -7 * (1 - prog(fl, 0.86, 0.12)) if t >= cu['c5'] else -3
    paste(c, J(430), x, y, rot=rot)
    drift_fog(c, t, 1010, 0.55, 60, seed=11)
    if t < cu['c2']: pin(c, 'TRY LANDING IN THIS', 'red', 52, W / 2, 470, t, cu['c1'] + 0.5)
    elif t < cu['c3']:
        pin(c, 'PILOT: ALMOST BLIND', 'light', 46, W / 2, 470, t, cu['c2'] + 0.3); pin(c, 'PLANE: LISTENING', 'gold', 52, W / 2, 590, t, cu['c2'] + 1.8)
        if t > cu['c2'] + 1.8: radio_waves(c, x + 190, y - 10, t, n=3, r0=30, gap=34, col=(255, 250, 230))
    else:
        q = prog(t, cu['c3'] + 0.2, 0.4)
        if q > 0 and t < cu['c5'] + 0.2:                                  # inset: the same runway from above, with the centre-line beam
            b = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
            d.rounded_rectangle([2, 2, 897, 297], radius=26, fill=(128, 152, 114, 255), outline=INK + (255,), width=6)
            d.rectangle([520, 118, 860, 182], fill=(104, 108, 118, 255)); [d.rectangle([540 + k * 54, 147, 570 + k * 54, 153], fill=(246, 246, 246, 255)) for k in range(6)]
            p1 = eo(prog(t, cu['c4'], 0.7))
            if p1 > 0:
                l2 = Image.new('RGBA', b.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(l2); xe = 850 - 830 * p1
                d2.polygon([(850, 150), (xe, 150 - 62 * p1), (xe, 150 + 62 * p1)], fill=(90, 200, 255, 120)); d2.line([(850, 150), (xe, 150)], fill=(60, 170, 240, 255), width=6); b.alpha_composite(l2)
            jy = 150 - 52 * (1 - eio(prog(t, cu['c4'] + 0.3, 0.9))); tj = top_jet(130); b.alpha_composite(tj, (170, int(jy - 65)))
            lab = ptext('SEEN FROM ABOVE', 26, (255, 255, 255)); b.alpha_composite(lab, (28, 18))
            paste(c, b, W / 2, 440, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        if t < cu['c4']: pin(c, '2 RADIO BEAMS', 'gold', 54, W / 2, 665, t, cu['c3'] + 1.0)
        elif t < cu['c5']:
            pin(c, '1. CENTRE LINE', 'dark', 44, 300, 640, t, cu['c4'] + 0.4); pin(c, '2. THE WAY DOWN', 'gold', 44, 770, 720, t, cu['c4'] + 1.9)
        else: pin(c, 'AUTOPILOT: LANDING', 'gold', 54, W / 2, 470, t, cu['c5'] + 0.3)
        if fl >= 0.97: pin(c, 'TOUCHDOWN', 'light', 48, W / 2, 600, t, cu['c5'] + 2.7)
    src(c, 'Instrument landing system and autoland: Cathay Pacific; used mainly in thick fog', t, cu['c3'])


def s_fifty(c, t, cu):
    if t < cu['d2']:
        jx, jy = 3 * math.sin(t * 9), 3 * math.sin(t * 13)
        c.alpha_composite(pilot_view(W, H, 50)); drift_fog(c, t, 880, 0.35, 120); paste(c, cockpit_frame(), W / 2 + jx, H / 2 + jy, scale=1.01)
        q = prog(t, cu['d1'] + 1.5, 0.35)
        if q > 0: paste(c, banner(('50 METRES',), 170, gold_words=('50',)), W / 2, 520, scale=1.5 - 0.5 * eo(q), alpha=eo(q * 1.4))
        pin(c, "PILOT'S VIEW", 'light', 40, W / 2, 360, t, cu['d1'] + 0.2)
        src(c, 'Minimum visibility for a CAT III landing at Delhi (PTI via Deccan Herald). View drawn to scale.', t, cu['d1'] + 1.2)
        return
    c.alpha_composite(view(RWY, x=100)); haze(c, 60); drift_fog(c, t, 800, 0.8, 30); q = eo(prog(t, cu['d2'], 0.5))
    L = 900; j = J(L); paste(c, j, 540 - 500 * (1 - q), 1300 - j.height / 2); x0 = 540 - L / 2
    def ruler(y, m, col, lab, p):
        if p <= 0: return
        x1 = x0 + m / 73.9 * L * 0.97 * p
        def fn(d, lay):
            d.line([(x0 + 18, y), (x1, y)], fill=col + (255,), width=16); [d.line([(x, y - 30), (x, y + 30)], fill=col + (255,), width=10) for x in (x0 + 18, x1)]
        overlay(c, fn)
    ruler(800, 50, (214, 64, 52), '', eo(prog(t, cu['d2'] + 0.3, 0.6))); pin(c, '50 m: what you need to see', 'red', 38, 370, 725, t, cu['d2'] + 0.5)
    ruler(640, 73.9, (58, 98, 158), '', eo(prog(t, cu['d2'] + 0.8, 0.7))); pin(c, 'BOEING 777-300: 73.9 m', 'dark', 44, W / 2, 560, t, cu['d2'] + 1.1)
    src(c, 'Length: British Airways fleet facts', t, cu['d2'] + 1.0)


def s_catch(c, t, cu):
    c.alpha_composite(view(AIR, x=260 + 60 * eio(t / 8), zoom=1.03)); haze(c, 130); paste(c, J(420), 540, 1216); drift_fog(c, t, 1200, 0.9, 40)
    pin(c, "BUT HERE'S THE CATCH", 'red', 56, W / 2, 450, t, cu['e1'])
    for k, (kind, t0) in enumerate((('runway', cu['e2'] + 0.2), ('plane', cu['e2'] + 1.9), ('pilot', cu['e3'] + 0.5))):
        ok = t >= t0 + 0.35
        q = prog(t, cu['e1'] + 0.5 + 0.15 * k, 0.35)
        if q > 0: paste(c, cert_tile(kind, True if ok else None, 290), 210 + k * 330, 800, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, t0 + 0.35), alpha=eo(q * 1.5))
    pin(c, 'ALL 3 MUST BE APPROVED FOR FOG', 'gold', 44, W / 2, 1060, t, cu['e3'] + 0.9)
    src(c, 'CASA low-visibility guidance (2025); DGCA fog-season rule, via PTI / Siasat (Jan 2026)', t, cu['e2'])


def s_case(c, t, cu):
    if t < cu['f2'] or cu['f3'] <= t < cu['f4']:
        c.alpha_composite(view(AIR, x=60 + 200 * eio(t / 18))); haze(c, 120); drift_fog(c, t, 900, 0.95, 34); paste(c, J(480, (150, 110, 70)), 560, 1300 - 96); drift_fog(c, t, 1240, 1.0, 60, seed=8)
        if t < cu['f2']:
            pop_in(c, calendar_page('DECEMBER 2023', '24-28', 460, crossed=23), W / 2, 700, t, cu['f1'] + 0.2, rot=-2)
        else:
            pin(c, 'NOT ONLY THE FOG', 'light', 58, W / 2, 520, t, cu['f3'] + 0.3); pop_in(c, cert_tile('pilot', None, 330), W / 2, 810, t, cu['f3'] + 0.9)
    elif t < cu['f3']:                                                    # planes turned away from Delhi
        c.alpha_composite(_map()); u = t - cu['f2']
        cities = (('JAIPUR', 220, 960), ('LUCKNOW', 870, 930), ('AHMEDABAD', 470, 1240)); dx, dy = 540, 720
        for n, x, y in cities: paste(c, pill(n, 'light', 38), x, y + 62); overlay(c, lambda d, lay: d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=BLUE_T + (255,), outline=INK + (255,), width=4))
        def arcs(d, lay):
            for n, x, y in cities: d.line([(dx, dy), (x, y)], fill=(120, 110, 96, 150), width=6)
        overlay(c, arcs)
        for k in range(9):
            n, x, y = cities[k % 3]; f = (u * 0.42 + k / 9) % 1; ang = math.degrees(math.atan2(-(y - dy), x - dx))
            paste(c, top_jet(84), dx + (x - dx) * f, dy + (y - dy) * f, rot=ang, alpha=min(1, f * 5, (1 - f) * 6))
        paste(c, cloud(330, 3), dx, dy - 10); paste(c, pill('DELHI', 'dark', 44), dx, dy + 4)
        pin(c, 'NEARLY 60 FLIGHTS DIVERTED', 'red', 52, W / 2, 440, t, cu['f2'] + 1.2)
        src(c, 'PTI via The Tribune (18 Jan 2024): 25 to 28 Dec 2023; cities: India TV. Map not to scale.', t, cu['f2'] + 0.3)
    elif t < cu['f5']:
        c.alpha_composite(view(AIR, x=200)); dim(c, 130); u = t - cu['f4']
        for k in range(58):
            x = 120 + (k % 10) * 93; y = 560 + (k // 10) * 92; bad = k < 50 and u > 1.3 + k * 0.03; q = prog(t, cu['f4'] + k * 0.008, 0.25)
            if q > 0: paste(c, _dotjet(bad), x, y, scale=0.5 + 0.5 * back(q), alpha=q)
        pin(c, '58 DIVERTED FLIGHTS', 'light', 44, W / 2, 440, t, cu['f4'] + 0.1); pin(c, 'ABOUT 50: PILOTS NOT TRAINED', 'red', 48, W / 2, 1180, t, cu['f4'] + 2.8)
        src(c, 'Airport source quoted by Business Standard (31 Dec 2023), 24 to 28 Dec', t, cu['f4'] + 0.2)
    else:
        c.alpha_composite(view(AIR, x=120)); dim(c, 130); g = prog(t, cu['f5'] + 1.1, 0.25)
        paste(c, gavel(420), W / 2 + 40, 560 + 60 * eo(g), rot=28 - 40 * eo(g))
        for k, x in enumerate((300, 780)):
            pop_in(c, card_text(('₹30 LAKH',), 420, 92, 'fine', RED), x, 900, t, cu['f5'] + 2.2 + k * 0.35)
        pin(c, '2 AIRLINES', 'gold', 50, W / 2, 1110, t, cu['f5'] + 1.5)
        src(c, 'DGCA fined Air India and SpiceJet for pilot rostering (PTI via The Tribune, 18 Jan 2024)', t, cu['f5'] + 0.3)


@functools.lru_cache(maxsize=2)
def _dotjet(bad):
    p = Pen(78, 78); p.ell([2, 2, 76, 76], (220, 62, 62) if bad else (252, 250, 246), lw=3); tj = top_jet(56); im = p.img(); im.alpha_composite(tj, (11, 11)); return im
@functools.lru_cache(maxsize=1)
def _map():
    """A plain map-like board: land colour with a soft grid, no borders drawn."""
    c = Image.new('RGBA', (W, H), (232, 222, 198, 255)); p = Pen(W, H)
    for k in range(0, H, 120): p.line([(0, k), (W, k)], (222, 210, 184), 3)
    for k in range(0, W, 120): p.line([(k, 0), (k, H)], (222, 210, 184), 3)
    c.alpha_composite(p.img()); return c


def s_leave(c, t, cu):
    if t < cu['g4']:
        c.alpha_composite(view(RWY, x=60 + 120 * eio(t / 12))); haze(c, 80); drift_fog(c, t, 800, 0.9, 30)
        if t < cu['g3']:
            pop_in(c, cert_tile('pilot', True, 320), 300, 760, t, cu['g1'] + 0.9); pop_in(c, cert_tile('plane', True, 320), 780, 760, t, cu['g1'] + 2.0)
            paste(c, J(380), 560, 1224)
            if t >= cu['g2']: fstamp(c, 'PROBLEM SOLVED?', W / 2, 760, t, cu['g2'] + 0.1, 120, OK_C)
        else:
            fstamp(c, 'NOT QUITE', W / 2, 560, t, cu['g3'], 130, RED); a = prog(t, cu['g3'] + 0.9, 1.6)
            paste(c, J(560), 430 + 110 * eio(a), 1300 - 112); pin(c, 'NOW IT HAS TO LEAVE', 'light', 48, W / 2, 780, t, cu['g3'] + 1.2)
            if a > 0: arrow(c, 300, 920, 780, 920, eo(a), RED, 16)
        drift_fog(c, t, 1260, 0.8, 60, seed=8)
    elif t < cu['g5']:
        s_ = 40 + 85 * eio(prog(t, cu['g4'] + 1.2, 1.3)); s_ = round(s_ / 2.5) * 2.5
        c.alpha_composite(pilot_view(W, H, s_)); drift_fog(c, t, 840, 0.3, 80); paste(c, cockpit_frame(), W / 2 + 2 * math.sin(t * 9), H / 2 + 2 * math.sin(t * 13), scale=1.01)
        pin(c, 'TAKE-OFF', 'gold', 54, W / 2, 380, t, cu['g4'] + 0.1); pin(c, 'THE PILOT MUST SEE THE LIGHTS', 'light', 44, W / 2, 500, t, cu['g4'] + 1.3)
        src(c, "EU aviation safety agency (EASA): for take-off, visual reference is the \"primary means of guidance\"", t, cu['g4'] + 0.4)
    elif t < cu['g6']:
        c.alpha_composite(view(AIR, x=230)); haze(c, 120); drift_fog(c, t, 900, 0.9, 34)
        for k, x in enumerate((170, 540, 910)): paste(c, J(330, (BLUE_T, (200, 52, 48), TEAL_T)[k]), x, 1234)
        drift_fog(c, t, 1260, 0.95, 50, seed=8); hr = 5 + 6 * eio(prog(t, cu['g5'] + 1.6, 2.6))
        pop_in(c, calendar_page('JANUARY 2024', 'SUN 14', 400, crossed=13), 290, 650, t, cu['g5'] + 0.1, rot=-2)
        pop_in(c, wall_clock(180, hr), 780, 640, t, cu['g5'] + 0.5); pin(c, 'DEPARTURES HALTED', 'red', 54, W / 2, 960, t, cu['g5'] + 2.3)
        src(c, 'Departures halted until 11 AM, visibility under 125 m (IANS, 15 Jan 2024)', t, cu['g5'] + 1.2)
    else:
        c.alpha_composite(_map()); dx, dy = 540, 640; u = t - cu['g6']
        cities = (('MUMBAI', 230, 1040), ('CHENNAI', 620, 1250), ('KOLKATA', 880, 930))
        overlay(c, lambda d, lay: [d.line([(dx, dy), (x, y)], fill=(120, 110, 96, 150), width=6) for n, x, y in cities])
        for k, (n, x, y) in enumerate(cities):
            overlay(c, lambda d, lay: d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=BLUE_T + (255,), outline=INK + (255,), width=4)); paste(c, pill(n, 'light', 38), x, y + 58)
            pin(c, 'LATE', 'red', 40, x + 10, y - 56, t, cu['g6'] + 1.5 + k * 0.4, rot=-6)
        paste(c, cloud(360, 3), dx, dy - 10); paste(c, pill('DELHI', 'dark', 46), dx, dy + 2); paste(c, top_jet(120), dx, dy - 130 + 4 * math.sin(t * 5), rot=-90)
        pin(c, 'STUCK HERE, LATE EVERYWHERE', 'gold', 50, W / 2, 400, t, cu['g6'] + 0.4); src(c, 'Example cities. Map not to scale.', t, cu['g6'] + 1.2)


@functools.lru_cache(maxsize=4)
def status_phone(shown):
    w, h = 440, 760; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=52); p.rect([26, 38, w - 26, h - 38], (244, 242, 236), ol=None, r=30)
    p.rect([26, 38, w - 26, 150], BLUE_T, ol=None, r=30); p.rect([26, 110, w - 26, 150], BLUE_T, ol=None); p.text('FLIGHT STATUS', w / 2, 96, 34)
    for k, (a, b, col) in enumerate((('DELHI', 'FRI 18 DEC', INK), ('06:40', 'ON TIME?', (220, 62, 62)))):
        y = 190 + k * 170; p.rect([50, y, w - 50, y + 145], (255, 255, 255), ol=(200, 196, 188), lw=3, r=18); p.text(a, w / 2, y + 46, 44, INK); p.text(b, w / 2, y + 104, 30, col)
    if shown: p.ell([w / 2 - 62, 560, w / 2 + 62, 684], (46, 160, 90), lw=4); p.line([(w / 2 - 30, 624), (w / 2 - 6, 648), (w / 2 + 34, 598)], (255, 255, 255), 11)
    return p.img()


def s_tomorrow(c, t, cu):
    c.alpha_composite(view(DELN, x=20 + 60 * eio(t / 6), zoom=1.02)); drift_fog(c, t, 1240, 0.75, 40, seed=8); drift_fog(c, t, 1060, 0.4, -20)
    if t < cu['h2']:
        pin(c, 'TOMORROW MORNING', 'gold', 54, W / 2, 385, t, cu['h1'] + 0.1)
        pop_in(c, card_text(('DENSE FOG', 'IN PLACES'), 640, 96, 'Delhi, Haryana, Chandigarh', RED), W / 2, 640, t, cu['h1'] + 0.7)
    else:
        pop_in(c, status_phone(t > cu['h2'] + 1.4), W / 2, 760, t, cu['h2'] + 0.1)
    src(c, 'IMD forecast for 18 Dec, via APN Live and Business Today (17 Dec 2026)', t, cu['h1'] + 0.6)


@functools.lru_cache(maxsize=80)
def _panel(see, title, col):
    w, h = 470, 760; v = pilot_view(w, h, see, hor=0.42, lens=2.3); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=30, fill=255)
    b = Image.new('RGBA', (w, h), (0, 0, 0, 0)); b.paste(v, (0, 0), m); ImageDraw.Draw(b).rounded_rectangle([0, 0, w - 1, h - 1], radius=30, outline=col + (255,), width=10)
    t_ = pill(title, 'dark', 44); b.alpha_composite(t_, (int(w / 2 - t_.width / 2), 26)); return b


def s_payoff(c, t, cu):
    c.alpha_composite(view(RWY, x=200)); dim(c, 170); drift_fog(c, t, 900, 0.25, 30)
    q = prog(t, cu['i1'], 0.35); paste(c, _panel(50, 'TO LAND', OK_C), 285, 800, scale=0.7 + 0.3 * back(q), alpha=eo(q))
    if t >= cu['i1'] + 1.5: text(c, '50 m', 285, 630, 'anton', 150, (30, 110, 66), scale=hit_scale(t, cu['i1'] + 1.5), alpha=eo(prog(t, cu['i1'] + 1.5, 0.2)))
    q2 = prog(t, cu['i2'], 0.35); s_ = 50 + 75 * eio(prog(t, cu['i2'] + 0.9, 0.9)); s_ = round(s_ / 2.5) * 2.5
    if q2 > 0: paste(c, _panel(s_, 'TO TAKE OFF', RED), 795, 800, scale=0.7 + 0.3 * back(q2), alpha=eo(q2))
    if t >= cu['i2'] + 1.0: text(c, '125 m', 795, 630, 'anton', 150, (190, 40, 44), scale=hit_scale(t, cu['i2'] + 1.0), alpha=eo(prog(t, cu['i2'] + 1.0, 0.2)))
    pin(c, 'WHAT THE PILOT NEEDS TO SEE', 'gold', 44, W / 2, 345, t, cu['i1'] + 0.3)
    src(c, 'Delhi airport minimums: PTI via Deccan Herald (2016); IANS (Jan 2024). Views drawn to scale.', t, cu['i1'] + 0.5)


def s_end(c, t, cu):
    c.alpha_composite(view(AIR, x=180, zoom=1.04)); haze(c, 110); drift_fog(c, t, 900, 0.95, 34); j = J(620, (200, 52, 48)); paste(c, j, 540, 1300 - j.height / 2)
    drift_fog(c, t, 1230, 1.0, 60, seed=8); dim(c, 90)
    k0 = cu['j1']; a = k0 + 0.05; kick = k0 + 1.75
    p1 = prog(t, a, 0.3); paste(c, banner(('PLANES GET IN.',), 120), W / 2, 398, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35); paste(c, banner(("THEY CAN'T", 'GET OUT.'), 205, gold_words=('OUT', 'GET')), W / 2, 800, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        bt = k0 + DURS['j1'] - 0.15
        if bt <= t < bt + 0.3: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(110 * (1 - prog(t, bt, 0.3))))))
        qb = prog(t, kick + 0.5, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext("Ever been stuck because of fog?", 44, (255, 255, 255)), (40, 26)); box.alpha_composite(ptext('Tell us where, in the comments', 32, GOLD), (40, 98)); paste(c, box, W / 2, 1182, alpha=eo(qb))


FN = {n: globals()['s_' + n] for n, _ in SCENES}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name == 'case': yr, sep = '2023', 0.45
    if name == 'leave' and cu['g5'] <= t < cu['g6']: yr, sep = '2024', 0.45
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep); k = T.line_at(gt)
    if k and k != 'j1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 3.05, 'stamp'), (S_['a2'], 'tick'), (S_['b1'] + 1.2, 'hit'), (S_['b2'] + 0.2, 'whoosh'), (S_['b2'] + 1.5, 'tick'), (S_['b3'] + 1.4, 'tick'), (S_['b4'] + 1.6, 'whoosh'), (S_['b4'] + 2.1, 'tick')]
    ev += [(S_['c1'] + 0.5, 'hit'), (S_['c2'] + 1.8, 'tick'), (S_['c3'] + 0.2, 'whoosh'), (S_['c3'] + 1.0, 'tick'), (S_['c4'] + 0.2, 'rise'), (S_['c4'] + 1.5, 'rise'), (S_['c5'] + 2.65, 'hit')]
    ev += [(S_['d1'] + 1.5, 'hit'), (S_['d2'] + 0.5, 'tick'), (S_['d2'] + 1.1, 'hit'), (S_['e1'], 'hit'), (S_['e2'] + 0.55, 'tick'), (S_['e2'] + 2.25, 'tick'), (S_['e3'] + 0.85, 'stamp')]
    ev += [(S_['f1'] + 0.2, 'tick'), (S_['f2'], 'whoosh'), (S_['f2'] + 1.2, 'hit'), (S_['f3'] + 0.3, 'hit'), (S_['f4'] + 1.3, 'rise'), (S_['f4'] + 2.8, 'hit'), (S_['f5'] + 1.3, 'stamp'), (S_['f5'] + 2.2, 'tick'), (S_['f5'] + 2.55, 'tick')]
    ev += [(S_['g1'] + 0.9, 'tick'), (S_['g1'] + 2.0, 'tick'), (S_['g2'] + 0.1, 'stamp'), (S_['g3'], 'stamp'), (S_['g4'], 'whoosh'), (S_['g4'] + 1.2, 'rise'), (S_['g5'], 'whoosh'), (S_['g5'] + 2.3, 'hit'), (S_['g6'], 'whoosh')] + [(S_['g6'] + 1.5 + k * 0.4, 'tick') for k in range(3)]
    ev += [(S_['h1'] + 0.7, 'hit'), (S_['h2'] + 0.1, 'whoosh'), (S_['h2'] + 1.4, 'tick'), (S_['i1'] + 1.5, 'hit'), (S_['i2'] + 1.0, 'hit')]
    ev += [(S_['j1'] + 1.75, 'hit'), (S_['j1'] + DURS['j1'] - 0.15, 'boom')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=37, drop=S_['j1'] - 0.4)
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
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
