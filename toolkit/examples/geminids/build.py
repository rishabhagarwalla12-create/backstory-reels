"""Geminids reel (13 Dec 2026, 7 PM): tonight's shooting stars are pieces of an asteroid (3200 Phaethon), on the
Geminids' peak nights (13-14 Dec; IMO maximum 7:30 PM IST, 14 Dec). Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _rng

D = '/home/claude/geminids'
LINES = json.load(open('/home/claude/tts/geminids.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('now', ['b1', 'b2', 'b3', 'b4', 'b5']), ('speck', ['c1', 'c2', 'c3', 'c4']),
          ('comet', ['d1', 'd2', 'd3', 'd4']), ('found', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']),
          ('sun', ['f1', 'f2', 'f3', 'f4', 'f5']), ('twist', ['f6', 'f7', 'f8']), ('tonight', ['g1', 'g2', 'g3']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b4': 'Under a perfectly dark sky: up to 150 an hour.', 'c2': 'It hits our air at 35 km a second.',
            'e1': '1983. England.', 'e6': "A rock, about 6 km wide. Today it's called Phaethon.",
            'f3': 'Its surface bakes at over 700°C.', 'f8': 'Japan is building a spacecraft, DESTINY+, to go and look.',
            'g2': 'Give your eyes 20 minutes. No telescope needed.'})

TER = terrace_world(seed=5)
SPACE = night_sky(1500, H, 21, 320, (4, 6, 16), (16, 18, 40))
NAV = (20, 22, 32)
HOT = (255, 150, 60)


def atmos_world():
    c = night_sky(W, H, 31, 200, (4, 6, 18), (26, 44, 104)).copy()
    def fn(d, lay):
        for k in range(10): d.ellipse([-900 - k * 6, 1380 - k * 10, W + 900 + k * 6, 4200], fill=(120, 190, 255, 14))
        d.ellipse([-900, 1420, W + 900, 4200], fill=(48, 110, 190, 255))
        d.ellipse([-200, 1500, 700, 2100], fill=(80, 160, 96, 255)); d.ellipse([600, 1560, 1300, 2000], fill=(80, 160, 96, 255))
    overlay(c, fn)
    return c


def found_world():
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); p = Pen(W, H)
    p.rect([-10, 230, W + 10, 1250], (214, 206, 190), ol=None)
    for x in range(0, W, 180): p.line([(x, 230), (x, 1250)], (200, 192, 176), 2)
    p.rect([-10, 1250, W + 10, H + 10], (150, 120, 92), ol=None)
    p.rect([150, 410, 930, 990], (70, 70, 74), lw=6, r=30)          # CRT monitor
    p.rect([190, 450, 890, 950], (12, 16, 30), lw=4, r=18)
    p.rect([480, 990, 600, 1060], (90, 90, 96), lw=4); p.rect([380, 1060, 700, 1090], (90, 90, 96), lw=4, r=8)
    r = _rng(12)
    for _ in range(90):
        x, y, s = r.uniform(205, 875), r.uniform(465, 935), r.choice([1.5, 2.2, 3.0])
        p.ell([x - s, y - s, x + s, y + s], (230, 236, 255), ol=None)
    c.alpha_composite(p.img())
    return c


ATM = atmos_world()
FOUND = found_world()


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=NAV): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def glow(c, x, y, r, col=HOT, a=60):
    def fn(d, lay):
        for k in range(6, 0, -1):
            rr = r * k / 6; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(a * (1.2 - k / 6)),))
    overlay(c, fn)
def bits(c, t, x, y, n=10, seed=4, spread=260, ang=0, col=(150, 136, 120), size=12):
    """Small fragments drifting away from (x, y) along `ang` degrees."""
    r = _rng(seed); a0 = math.radians(ang)
    def fn(d, lay):
        for k in range(n):
            ph = (t * r.uniform(0.25, 0.45) + k / n) % 1.0; a = a0 + r.uniform(-0.35, 0.35)
            px, py = x + math.cos(a) * spread * ph, y + math.sin(a) * spread * ph; s = size * r.uniform(0.5, 1.1) * (1 - 0.4 * ph)
            d.polygon([(px - s, py), (px - s * 0.2, py - s * 0.8), (px + s, py - s * 0.2), (px + s * 0.3, py + s * 0.7)], fill=col + (int(255 * (1 - ph)),))
    overlay(c, fn)
def people(c, t, x0=320, look=True):
    on_ground(c, person('woman', shirt=(176, 64, 96), h=330, skin=1), x0, dy=24)
    on_ground(c, person('man', shirt=(60, 110, 170), h=350, wave=1 if look else 0), x0 + 210, dy=24)
    on_ground(c, person('elder', h=320, skin=2), x0 + 430, dy=24)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(TER, x=200, zoom=1.0 + 0.05 * t / 7))
    twinkle(c, t, seed=3); meteor_rain(c, t, seed=2, rate=2.2, y0=250, y1=700)
    q = (t % 1.7) / 1.7
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    ax, ay = 780 + sh, 930 + 14 * math.sin(t * 2)
    for k in range(3):
        qk = ((t + k * 0.55) % 1.6) / 1.6
        meteor(c, ax - 120 - 520 * qk, ay + 60 + 300 * qk - k * 60, 150, 300, p=1, alpha=(1 - qk) ** 0.8, w=7)
    bits(c, t, ax - 60, ay + 20, n=12, seed=4, spread=420, ang=160, col=(225, 210, 185), size=14)
    paste(c, asteroid(360, seed=3), ax, ay, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.03 * math.sin(t * 6)), rot=t * 12)
    paste(c, banner(("TONIGHT'S SHOOTING STARS", "AREN'T STARS."), 112, gold_words=("AREN'T", 'STARS')), W / 2 + sh, 520)
    t1 = cu['a1'] + 2.1
    if t >= t1 and t < cu['a2']: pin(c, 'PIECES OF AN ASTEROID', 'gold', 58, W / 2, 790, t, t1)
    if t >= cu['a2']:
        q2 = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(10, 12, 24, int(110 * eo(q2)))))
        pin(c, "ASTEROIDS AREN'T SUPPOSED TO", 'light', 44, W / 2, 790, t, cu['a2'] + 0.1)
        stamp(c, 'SO HOW?', W / 2, 1210, t, cu['a2'] + 1.9, 110, GOLD, rot=-4)


def s_now(c, t, cu):
    c.alpha_composite(view(TER, x=100 + 160 * eio(t / 17), zoom=1.02))
    twinkle(c, t, seed=5); meteor_rain(c, t, seed=6, rate=1.2, y0=250, y1=650)
    if t >= cu['b5']:
        q = prog(t, cu['b5'], 0.6)
        def haze(d, lay):
            for k in range(8): d.rectangle([0, 760 + k * 50, W, 1250], fill=(255, 170, 90, int(22 * eo(q))))
        overlay(c, haze)
    people(c, t, 300)
    if t < cu['b2']:
        pop_in(c, banner(('THE GEMINIDS',), 130, gold_words=('GEMINIDS',)), W / 2, 450, t, cu['b1'] + 0.2, extra=hit_scale(t, cu['b1'] + 0.5))
        pin(c, "ONE OF THE YEAR'S BEST METEOR SHOWERS", 'light', 36, W / 2, 640, t, cu['b1'] + 1.3)
    elif t < cu['b3']:
        pin(c, 'THE BEST NIGHTS IN INDIA', 'dark', 44, W / 2, 420, t, cu['b2'] + 0.1)
        pop_in(c, match_tile('13 DEC', 'TONIGHT', 330, hot=True), 340, 640, t, cu['b2'] + 0.9, extra=hit_scale(t, cu['b2'] + 1.1))
        pop_in(c, match_tile('14 DEC', 'TOMORROW', 330), 740, 640, t, cu['b2'] + 1.7)
    elif t < cu['b4']:
        pop_in(c, card_text(('AFTER 10 PM',), 600, 110), W / 2, 500, t, cu['b3'] + 0.3)
        pin(c, 'EVEN BETTER AFTER MIDNIGHT', 'gold', 44, W / 2, 700, t, cu['b3'] + 1.2)
    elif t < cu['b5']:
        pop_in(c, card_text(('UP TO 150', 'AN HOUR'), 600, 100, 'in a perfectly dark sky'), W / 2, 560, t, cu['b4'] + 1.5, extra=hit_scale(t, cu['b4'] + 2.2))
    else:
        paste(c, card_text(('UP TO 150', 'AN HOUR'), 600, 100, 'in a perfectly dark sky'), W / 2, 560, alpha=0.55)
        stamp(c, 'CITY: FAR FEWER', W / 2, 860, t, cu['b5'] + 0.5, 90, RED, rot=-5)
    src_pill(c, 'Source: Business Today (30 Nov 2026); Time Out India (8 Dec 2026). Peak: 7:30 PM IST, 14 Dec (IMO)',
             alpha=eo(prog(t, cu['b2'], 0.3)), y=1395)


def s_speck(c, t, cu):
    c.alpha_composite(ATM)
    twinkle(c, t, seed=8, y1=1200)
    if t < cu['c2']:
        paste(c, magnifier(520), 590, 760)
        paste(c, asteroid(120, seed=9), 507 + 6 * math.sin(t * 3), 677, rot=t * 40)
        pin(c, 'A SPECK OF GRIT', 'gold', 54, W / 2, 1120, t, cu['c1'] + 0.3)
    elif t < cu['c3']:
        q = prog(t, cu['c2'], DURS['c2'] + 0.3)
        x, y = 980 - 700 * q, 300 + 1000 * q
        meteor(c, x, y, 125, 260, p=1, alpha=1, w=5, col=(220, 220, 230))
        paste(c, asteroid(40, seed=9), x, y)
        pop_in(c, card_text(('35 KM',), 460, 120, 'every second'), 660, 640, t, cu['c2'] + 1.0, extra=hit_scale(t, cu['c2'] + 1.4))
    elif t < cu['c4']:
        w, h = 820, 300; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
        p.line([(110, 150), (710, 150)], (190, 180, 170), 8)
        for x_, lab in ((110, 'DELHI'), (710, 'MUMBAI')): p.ell([x_ - 18, 132, x_ + 18, 168], INK, ol=None); p.text(lab, x_, 210, 34, INK)
        card = p.img(); q = eo(prog(t, cu['c3'] + 0.2, 1.4))
        d_ = ImageDraw.Draw(card); xx = 110 + 600 * q
        d_.line([(110, 150), (xx, 150)], fill=GOLD + (255,), width=10); d_.ellipse([xx - 16, 134, xx + 16, 166], fill=RED + (255,))
        card.alpha_composite(ptext('UNDER 1 MINUTE', 44, RED), (int(w / 2 - 170), 40)) if q > 0.95 else None
        pop_in(c, card, W / 2, 760, t, cu['c3'])
    else:
        q = prog(t, cu['c4'], 1.0)
        meteor(c, 200 + 700 * q, 360 + 600 * q, 40, 700, p=min(1, q * 2), alpha=1, w=10, col=(255, 236, 170))
        if t >= cu['c4'] + 0.5:
            f = prog(t, cu['c4'] + 0.5, 0.4)
            if f < 1: overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(255, 246, 210, int(110 * (1 - f)))))
        pin(c, "THAT'S YOUR SHOOTING STAR", 'gold', 52, W / 2, 1150, t, cu['c4'] + 1.4)
    src_pill(c, 'Source: Royal Observatory Greenwich via Business Today (30 Nov 2026): about 35 km a second',
             alpha=eo(prog(t, cu['c2'], 0.3)), y=1395)


def s_comet(c, t, cu):
    c.alpha_composite(view(SPACE, x=200 + 120 * eio(t / 16)))
    twinkle(c, t, seed=9, y1=1300)
    paste(c, sun_disc(380), 20, 760)
    if t < cu['d3']:
        tail = 0.25 if t < cu['d2'] else 0.25 + 0.75 * eo(prog(t, cu['d2'] + 0.3, 1.6))
        cx = 460 - 60 * eio(t / 8)
        paste(c, comet(640, round(tail * 20) / 20), cx + 300, 760)
        pin(c, 'MOST SHOWERS COME FROM COMETS', 'dark', 42, W / 2, 400, t, cu['d1'] + 0.1)
        pin(c, 'ICE + DUST', 'light', 44, cx + 40, 920, t, cu['d1'] + 2.2)
        if t >= cu['d2']: pin(c, 'NEAR THE SUN: A DUST TRAIL', 'gold', 44, W / 2, 1180, t, cu['d2'] + 1.6)
    else:
        def trail(d, lay):
            r = _rng(2)
            for k in range(160):
                a = k / 160 * math.pi; x = 540 + 620 * math.cos(a); y = 1150 - 520 * math.sin(a) + r.uniform(-18, 18)
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(240, 220, 180, 170))
        overlay(c, trail)
        if t < cu['d4']:
            q = prog(t, cu['d3'], 2.4)
            ex, ey = 980 - 760 * q, 520 + 260 * q
            paste(c, earth_globe(200), ex, ey)
            if 0.35 < q < 0.75: meteor_rain(c, t, seed=11, rate=6, x0=ex - 160, x1=ex + 160, y0=ey - 140, y1=ey + 60, length=120, w=3, life=0.4)
            pin(c, 'EARTH DRIVES THROUGH THE DUST', 'gold', 44, W / 2, 400, t, cu['d3'] + 0.2)
        else:
            dim(c, 120, (6, 8, 20))
            pop_in(c, banner(('GEMINIDS:', 'NO COMET FOUND'), 120, gold_words=('NO', 'COMET', 'FOUND')), W / 2, 760, t, cu['d4'] + 0.4)
            if t >= cu['d4'] + 1.6: stamp(c, '?', W / 2, 1080, t, cu['d4'] + 1.6, 150, GOLD, rot=0, box=False)
    src_pill(c, 'Source: astronomer David Jewitt via BBC Sky at Night Magazine: most meteor streams come from comets',
             alpha=eo(prog(t, cu['d1'] + 0.5, 0.3)), y=1395)


def s_found(c, t, cu):
    c.alpha_composite(FOUND)
    on_ground(c, person('office', shirt=(120, 120, 140), h=330), 170, dy=40)
    on_ground(c, person('man', shirt=(150, 110, 80), h=340, skin=0), 910, dy=40)
    pin(c, '1983 · ENGLAND', 'light', 48, W / 2, 330, t, cu['e1'] + 0.1)
    if t >= cu['e2'] and t < cu['e6']:
        paste(c, ir_satellite(260), 760 + 30 * math.sin(t * 0.8), 560 + 10 * math.sin(t * 1.3))
        if t < cu['e3']: pin(c, 'PICTURES FROM A SPACE TELESCOPE', 'dark', 34, W / 2, 1250, t, cu['e2'] + 0.3)
    if t >= cu['e3'] and t < cu['e6']:
        q = clamp((t - cu['e3']) / 6.0); x, y = 300 + 360 * q, 860 - 280 * q
        def dot(d, lay):
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 220, 120, 255))
            rr = 34 + 6 * math.sin(t * 6); d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=RED + (255,), width=6)
        overlay(c, dot)
        if t < cu['e4']: pin(c, 'A DOT THAT MOVES', 'gold', 44, W / 2, 1250, t, cu['e3'] + 0.3)
    if t >= cu['e4'] and t < cu['e6']:
        qq = eo(prog(t, cu['e4'] + 0.2, 1.2))
        def path(d, lay):
            for k in range(int(30 * qq)):
                a = k / 30; x = 220 + 640 * a; y = 920 - 400 * a + 60 * math.sin(a * math.pi)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GOLD + (255,))
        overlay(c, path)
        if t < cu['e5']: pin(c, 'SAME PATH AS THE GEMINIDS', 'gold', 40, W / 2, 1250, t, cu['e4'] + 0.6)
    if t >= cu['e5'] and t < cu['e6']:
        stamp(c, 'NOT A COMET', W / 2, 700, t, cu['e5'] + 0.2, 110, RED, rot=-7)
    if t >= cu['e6']:
        dim(c, 150, (30, 26, 22))
        pop_in(c, asteroid(400, seed=3), W / 2, 680, t, cu['e6'], extra=hit_scale(t, cu['e6'] + 0.4))
        pop_in(c, card_text(('A ROCK · ~6 KM WIDE',), 760, 72), W / 2, 1000, t, cu['e6'] + 0.9)
        pin(c, '3200 PHAETHON', 'gold', 60, W / 2, 1170, t, cu['e6'] + 2.6)
    src_pill(c, 'Source: EarthSky / The Conversation (Sep 2024): Simon Green & John Davies, Leicester, IRAS data; Wikipedia',
             alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)


SUNX, SUNY = 120, 800
A_, C_ = 520, 390
B_ = math.sqrt(A_ ** 2 - C_ ** 2)


def orbit_xy(E): return SUNX + C_ + A_ * math.cos(E), SUNY + B_ * math.sin(E)


def s_sun(c, t, cu):
    c.alpha_composite(view(SPACE, x=300))
    twinkle(c, t, seed=13, y1=1300)
    if t < cu['f4']:
        def orbits(d, lay):
            for k in range(90):
                if k % 2: continue
                a0, a1 = k / 90 * 2 * math.pi, (k + 1) / 90 * 2 * math.pi
                d.line([orbit_xy(a0), orbit_xy(a1)], fill=(240, 200, 120, 200), width=4)
            d.ellipse([SUNX - 250, SUNY - 250, SUNX + 250, SUNY + 250], outline=(170, 180, 200, 160), width=3)
        overlay(c, orbits)
        paste(c, sun_disc(300), SUNX, SUNY)
        ma = t * 0.9; mx, my = SUNX + 250 * math.cos(ma), SUNY + 250 * math.sin(ma)
        overlay(c, lambda d, lay: d.ellipse([mx - 24, my - 24, mx + 24, my + 24], fill=(170, 160, 150, 255), outline=INK + (255,), width=3))
        E = math.pi * eio(clamp(t / (cu['f4'] - 0.2)))
        x, y = orbit_xy(E); near = clamp(1 - (math.hypot(x - SUNX, y - SUNY) - 150) / 450)
        if near > 0.2: glow(c, x, y, 120, HOT, int(90 * near))
        paste(c, asteroid(110, seed=3, hot=round(near, 1)), x, y, rot=t * 30)
        if t >= cu['f2']:
            pin(c, 'MERCURY', 'light', 30, SUNX + 250 * math.cos(ma) + 80, SUNY + 250 * math.sin(ma) - 50, t, cu['f2'] + 2.0)
            pin(c, 'PHAETHON', 'gold', 34, x, y - 110, t, cu['f2'] + 0.2)
            pin(c, 'EVERY ~1.4 YEARS · CLOSER TO THE SUN THAN MERCURY', 'dark', 34, W / 2, 1270, t, cu['f2'] + 0.6)
        if t < cu['f2']: pin(c, 'HOW DOES A ROCK LEAVE A TRAIL?', 'gold', 48, W / 2, 400, t, cu['f1'] + 0.1)
        if t >= cu['f3']:
            pop_in(c, card_text(('700°C+',), 420, 110, 'surface temperature', col=RED), 780, 450, t, cu['f3'] + 1.2, extra=hit_scale(t, cu['f3'] + 1.6))
    else:
        dim(c, 60, (6, 8, 20))
        glow(c, 540, 720, 330, HOT, 55)
        cr = eo(prog(t, cu['f4'] + 0.6, 1.4))
        paste(c, asteroid(480, seed=3, hot=0.8, cracks=round(cr, 1)), 540 + 3 * math.sin(t * 20) * (1 - cr), 720)
        if t < cu['f5']:
            pin(c, 'IT CRACKS, LIKE MUD IN A DRY LAKE', 'light', 42, W / 2, 1150, t, cu['f4'] + 1.0)
        else:
            bits(c, t, 640, 700, n=16, seed=7, spread=520, ang=-10, col=(230, 150, 90), size=16)
            pin(c, 'BITS SPREAD OUT ALONG ITS PATH', 'gold', 44, W / 2, 1150, t, cu['f5'] + 0.4)
    src_pill(c, 'Source: Wikipedia (3200 Phaethon): orbit 1.43 years; BBC Sky at Night (Dec 2023): baked at over 700°C',
             alpha=eo(prog(t, cu['f2'], 0.3)), y=1395)


def s_twist(c, t, cu):
    c.alpha_composite(view(SPACE, x=420))
    twinkle(c, t, seed=17, y1=1300)
    if t < cu['f7']:
        dim(c, 90, (6, 8, 20))
        if t < cu['f6'] + 1.1:
            pop_in(c, banner(("BUT HERE'S", 'THE TWIST.'), 130, gold_words=('TWIST',)), W / 2, 760, t, cu['f6'])
        else:
            q = eo(prog(t, cu['f6'] + 1.3, 1.2))
            def bars(d, lay):
                d.rounded_rectangle([230, 1050 - 560 * q, 450, 1050], radius=14, fill=GOLD + (255,))
                d.rounded_rectangle([630, 1050 - 10 * q - 4, 850, 1050], radius=6, fill=RED + (255,))
                d.line([(170, 1052), (910, 1052)], fill=(220, 216, 208, 255), width=4)
            overlay(c, bars)
            paste(c, ptext('NEEDED FOR', 34, (255, 255, 255)), 340, 1100); paste(c, ptext('THE SHOWER', 34, (255, 255, 255)), 340, 1145)
            paste(c, ptext('WHAT IT', 34, (255, 255, 255)), 740, 1100); paste(c, ptext('SHEDS NOW', 34, (255, 255, 255)), 740, 1145)
            pin(c, 'FAR TOO LITTLE', 'red', 50, 740, 900, t, cu['f6'] + 2.6)
    elif t < cu['f8']:
        q = eo(prog(t, cu['f7'] + 0.8, 1.6))
        glow(c, 540, 740, 300 * (0.4 + q), (255, 230, 170), int(80 * (1 - q * 0.6)))
        paste(c, asteroid(300, seed=3), 540 - 150 * q, 740 - 60 * q, rot=-20 * q)
        paste(c, asteroid(220, seed=8), 540 + 170 * q, 760 + 70 * q, rot=30 * q, alpha=q)
        if q > 0: bits(c, t, 560, 750, n=18, seed=9, spread=420 * q, ang=20, col=(210, 196, 170), size=12)
        pin(c, 'IT MAY HAVE BROKEN APART', 'gold', 48, W / 2, 410, t, cu['f7'] + 0.6)
        pin(c, 'A FEW THOUSAND YEARS AGO · SOME SCIENTISTS THINK', 'light', 32, W / 2, 1150, t, cu['f7'] + 1.6)
    else:
        q = prog(t, cu['f8'], DURS['f8'] + 0.4)
        paste(c, asteroid(260, seed=3), 820, 700, rot=t * 10)
        paste(c, space_probe(300), 160 + 420 * eio(q), 860 - 120 * eio(q), rot=8)
        pin(c, "JAPAN'S DESTINY+ · BEING BUILT", 'gold', 46, W / 2, 410, t, cu['f8'] + 1.2)
    src_pill(c, 'Source: David Jewitt via BBC Sky at Night: ~700 kg/s needed, ~3 kg/s seen; JAXA (DESTINY+)',
             alpha=eo(prog(t, cu['f6'] + 1.3, 0.3)), y=1395)


def s_tonight(c, t, cu):
    c.alpha_composite(view(TER, x=300 - 140 * eio(t / 10), zoom=1.03))
    twinkle(c, t, seed=19); meteor_rain(c, t, seed=21, rate=1.6, y0=250, y1=650)
    people(c, t, 300)
    pin(c, 'TONIGHT', 'dark', 52, W / 2, 360, t, cu['g1'] + 0.1)
    items = (('A DARK SPOT, AWAY FROM LIGHTS', cu['g1'] + 0.6), ('GIVE YOUR EYES 20 MINUTES', cu['g2'] + 0.05),
             ('NO TELESCOPE NEEDED', cu['g2'] + 1.65), ('LOOK ANYWHERE IN THE SKY', cu['g3'] + 0.3))
    cur = max([k for k, (_, t0) in enumerate(items) if t >= t0] or [0])
    for k, (s_, t0) in enumerate(items):
        if t >= t0: pin(c, s_, 'gold' if k == cur else 'light', 42, W / 2, 470 + k * 105, t, t0)
    src_pill(c, 'Source: Business Today (30 Nov 2026); Time Out India (8 Dec 2026); WION (3 Dec 2026)', alpha=eo(prog(t, cu['g1'], 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(TER, x=200, zoom=1.06)); dim(c, 70, (8, 10, 24))
    twinkle(c, t, seed=23); meteor_rain(c, t, seed=25, rate=1.8, y0=250, y1=600)
    k0 = cu['k1']; kick = k0 + 0.9; last = k0 + 2.08
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('COMETS MELT.',), 96), W / 2, 375, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('THIS ROCK', 'CRACKS.'), 190, gold_words=('THIS', 'ROCK', 'CRACKS')), W / 2, 780, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    if t >= last:
        p3 = prog(t, last, 0.35)
        paste(c, pill("TONIGHT, YOU'LL SEE THE PIECES.", 'gold', 50), W / 2, 1100, scale=1.2 - 0.2 * eo(p3), alpha=eo(p3 * 1.4))
    qb = prog(t, last + 0.5, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Will you look up tonight?', 44, (255, 255, 255)), (40, 24))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
        paste(c, box, W / 2, 1290, alpha=eo(qb))


FN = {'hook': s_hook, 'now': s_now, 'speck': s_speck, 'comet': s_comet, 'found': s_found, 'sun': s_sun, 'twist': s_twist,
      'tonight': s_tonight, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year=None, sepia_amt=0.85 if name == 'found' else 0.0)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 2.1, 'tick'), (S_['a2'] + 0.1, 'tick'), (S_['a2'] + 1.9, 'stamp')]
    ev += [(S_['b1'] + 0.5, 'hit'), (S_['b1'] + 1.3, 'tick'), (S_['b2'] + 0.1, 'tick'), (S_['b2'] + 1.1, 'hit'), (S_['b2'] + 1.7, 'tick'),
           (S_['b3'] + 0.3, 'tick'), (S_['b3'] + 1.2, 'tick'), (S_['b4'] + 2.2, 'hit'), (S_['b5'] + 0.5, 'stamp')]
    ev += [(S_['c1'] + 0.3, 'tick'), (S_['c2'] + 0.1, 'whoosh'), (S_['c2'] + 1.4, 'hit'), (S_['c3'] + 0.2, 'rise'), (S_['c4'] + 0.5, 'hit'),
           (S_['c4'] + 1.4, 'tick')]
    ev += [(S_['d1'] + 0.1, 'tick'), (S_['d1'] + 2.2, 'tick'), (S_['d2'] + 0.3, 'rise'), (S_['d2'] + 1.6, 'tick'), (S_['d3'] + 0.2, 'tick'),
           (S_['d4'] + 0.4, 'hit'), (S_['d4'] + 1.6, 'stamp')]
    ev += [(S_['e1'] + 0.1, 'tick'), (S_['e2'] + 0.3, 'tick'), (S_['e3'] + 0.3, 'tick'), (S_['e4'] + 0.2, 'rise'), (S_['e4'] + 0.6, 'tick'),
           (S_['e5'] + 0.2, 'stamp'), (S_['e6'] + 0.4, 'hit'), (S_['e6'] + 0.9, 'tick'), (S_['e6'] + 2.6, 'hit')]
    ev += [(S_['f1'] + 0.1, 'tick'), (S_['f2'] + 0.2, 'tick'), (S_['f2'] + 0.6, 'tick'), (S_['f3'] + 1.6, 'hit'), (S_['f4'] + 0.6, 'rise'),
           (S_['f4'] + 1.0, 'tick'), (S_['f5'] + 0.4, 'tick')]
    ev += [(S_['f6'], 'hit'), (S_['f6'] + 1.3, 'rise'), (S_['f6'] + 2.6, 'stamp'), (S_['f7'] + 0.8, 'hit'), (S_['f7'] + 1.6, 'tick'),
           (S_['f8'] + 0.1, 'whoosh'), (S_['f8'] + 1.2, 'tick')]
    ev += [(S_['g1'] + 0.2, 'tick'), (S_['g2'] + 0.05, 'tick'), (S_['g2'] + 1.65, 'tick'), (S_['g3'] + 0.05, 'tick')]
    ev += [(S_['k1'], 'hit'), (S_['k1'] + 0.9, 'hit'), (S_['k1'] + 2.08, 'tick'), (S_['k1'] + DURS['k1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=53, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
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
