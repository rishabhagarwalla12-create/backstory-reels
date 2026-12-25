"""India's air force just got its own trainer; in 2012, India said no to it (25 Dec 2026, 1:30 PM): HAL's HTT-40 'Ankur',
inducted at Tambaram on 22 Dec 2026. The HPT-32 Deepak (no ejection seat, grounded July 2009, at least 19 pilots killed),
75 Swiss PC-7 Mk IIs (May 2012), the defence ministry scrapping HAL's plan (Sept 2012, Rs 60 vs Rs 30 crore), the air chief's
"no need for it anyway" (Feb 2013), HAL's own Rs 350 crore, 2015, 70 planes for about Rs 6,800 crore (March 2023), ~60% Indian,
a Honeywell engine, instructors from April 2027, cadets from January 2028. Illustrated, ~100 s.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools, random
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/htt40'
LINES = json.load(open('/home/claude/tts/htt40.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('pilot', ['b1', 'b2']), ('deepak', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('y2012', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7', 'd8']), ('turn', ['e1', 'e2', 'e3', 'e4', 'e5']), ('order', ['e6', 'e7']),
          ('now', ['f1', 'f2', 'f3']), ('catch', ['g1', 'g2', 'g3', 'g4', 'g5']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'c5': 'Over the years, its crashes killed at least 19 pilots.', 'd2': 'In May 2012, it signed for 75 Swiss planes.',
            'd5': 'One official asked: why pay HAL ₹60 crore a plane?', 'd6': 'Proven ones cost ₹30 crore.',
            'd8': '"There is no need for it anyway."', 'e3': '₹350 crore of it, by 2014.', 'e6': 'In March 2023, the order came.',
            'e7': '70 planes. About ₹6,800 crore.', 'g2': "It's about 60% Indian.",
            'g4': 'The air force says it plainly: "We remain dependent on foreign supply."'})

G = 1300   # wheels touch here in runway_world
RW = runway_world()
ORANGE = (226, 104, 44); GREEN = (46, 124, 84)


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def flash(c, t, t0, a=120):
    if t0 <= t < t0 + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(a * (1 - prog(t, t0, 0.3))))))
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)


@functools.lru_cache(maxsize=64)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col)
        if tx.width > w - 40: tx = tx.resize((w - 40, int(tx.height * (w - 40) / tx.width)), Image.LANCZOS)
        im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 32, (110, 100, 90))
        if ty.width > w - 30: ty = ty.resize((w - 30, int(ty.height * (w - 30) / ty.width)), Image.LANCZOS)
        im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 72))
    return im


@functools.lru_cache(maxsize=8)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col)
    if t.width > 2 * (w - 60): t = t.resize((2 * (w - 60), int(t.height * 2 * (w - 60) / t.width)), Image.LANCZOS)
    p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 40, WHITE); return p.img()


@functools.lru_cache(maxsize=8)
def quote_card(lines, w=900, size=50, who=None):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90 + (50 if who else 0)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    if who:
        b = ptext(who, 30, (120, 100, 80))
        if b.width > w - 40: b = b.resize((w - 40, int(b.height * (w - 40) / b.width)), Image.LANCZOS)
        im.alpha_composite(b, (w // 2 - b.width // 2, y + 12))
    return im


@functools.lru_cache(maxsize=4)
def qmark(size=150, col=RED): return text_img('?', 'anton', size, col)


@functools.lru_cache(maxsize=8)
def tick_img(s=90, col=GREEN, ok=True):
    p = Pen(s, s); p.ell([3, 3, s - 3, s - 3], col, lw=4)
    if ok: p.line([(s * .26, s * .52), (s * .44, s * .7), (s * .76, s * .32)], (255, 255, 255), int(s * .1))
    else: p.line([(s * .3, s * .3), (s * .7, s * .7)], (255, 255, 255), int(s * .1)); p.line([(s * .7, s * .3), (s * .3, s * .7)], (255, 255, 255), int(s * .1))
    return p.img()


def ang(t, rpm=1.0): return int((t * 1500 * rpm) // 30 * 30) % 180
def htt(w, t=0.0, crew=True, gear=True, grey=False, spin=1.0): return trainer_plane(w, (246, 246, 248), ORANGE, crew, False, ang(t, spin), gear, 'india', grey)
def pc7(w, t=0.0): return trainer_plane(w, (246, 246, 248), (196, 38, 40), True, False, ang(t), False, '')
def deepak(w, t=0.0, grey=False, spin=1.0): return trainer_plane(w, (226, 214, 188), (130, 112, 90), True, True, ang(t, spin), True, '', grey)
def plane_on(c, im, x, ground=G, shake=0.0, t=0.0, alpha=1.0):
    on_ground(c, im, x + math.sin(t * 40) * shake, ground=ground + 4, alpha=alpha)


@functools.lru_cache(maxsize=2)
def tiny(): return trainer_plane(84, (246, 246, 248), ORANGE, False, False, 0, False, '')


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(RW, x=210, zoom=1.0 + 0.05 * t / 6))
    sh = 9 * (1 - prog(t, 0, 0.45))
    if t < cu['a3']:
        plane_on(c, htt(700, t), 560 + 30 * eio(t / 5), shake=sh, t=t)
        paste(c, banner(('INDIA SAID', 'NO IN 2012'), 175, gold_words=('NO',)), W / 2 + math.sin(t * 30) * sh, 520, scale=1 + 0.015 * math.sin(t * 5))
        paste(c, pill("NOW IT'S THE AIR FORCE'S OWN TRAINER", 'gold', 38), W / 2, 790)
        if t > cu['a2']: fstamp(c, 'REJECTED', 300, 960, t, cu['a2'] + 0.5, 84, RED, rot=-8)
    else:
        a = cu['a3']
        plane_on(c, htt(700, t), 590, t=t)
        dim(c, 120 * prog(t, a, 0.3), (30, 22, 12))
        paste(c, banner(('INDIA SAID', 'NO IN 2012'), 175, gold_words=('NO',)), W / 2, 400, scale=0.55)
        pop_in(c, qmark(220, (255, 214, 90)), W / 2, 680, t, a + 0.05)
        pop_in(c, banner(('SO WHAT', 'CHANGED?'), 130, gold_words=('CHANGED',)), W / 2, 960, t, a + 0.2, extra=hit_scale(t, a + 0.9))
    src_pill(c, 'Sources: Deccan Herald (22 Dec 2026); Business Standard (19 Dec 2012)', y=1405)


def s_pilot(c, t, cu):
    c.alpha_composite(view(RW, x=380 - 120 * eio(t / 7), zoom=1.03))
    plane_on(c, htt(680, t), 540, t=t)
    if t < cu['b2']:
        pin(c, 'EVERY FIGHTER PILOT', 'dark', 56, W / 2, 470, t, 0.05)
        pin(c, 'STARTS HERE', 'gold', 70, W / 2, 590, t, 0.9)
    else:
        b = cu['b2']
        if t < b + 1.4:
            pop_in(c, jet(420, grey=True), W / 2, 560, t, b)
            if t > b + 0.4: pop_in(c, tick_img(110, RED, False), W / 2 + 170, 520, t, b + 0.4)
            pin(c, 'NOT A JET', 'dark', 56, W / 2, 760, t, b + 0.1)
        else:
            pin(c, 'A PROPELLER PLANE', 'gold', 54, 640, 520, t, b + 1.4)
            pin(c, 'INSTRUCTOR BEHIND', 'dark', 46, 420, 800, t, b + 2.6)
            q = prog(t, b + 2.6, 0.3)
            if q > 0:
                x0, y0 = 540 - 340 + 680 * .53, G + 4 - 680 * .46 * .91 + 680 * .46 * .28
                overlay(c, lambda d, lay: d.ellipse([x0 - 40, y0 - 40, x0 + 40, y0 + 40], outline=(214, 52, 44, int(255 * q)), width=7))
                overlay(c, lambda d, lay: d.line([(430, 830), (x0 - 30, y0 - 30)], fill=(214, 52, 44, int(255 * q)), width=6))
    src_pill(c, 'Source: Deccan Herald (22 Dec 2026)', y=1405)


def s_deepak(c, t, cu):
    c.alpha_composite(view(RW, x=420, zoom=1.04))
    gr = t >= cu['c4']
    plane_on(c, deepak(560, t, grey=gr, spin=0 if gr else 1), 560, t=t)
    if t < cu['c2']:
        pop_in(c, card_text(('HPT-32 DEEPAK',), 680, 96, "India's basic trainer"), W / 2, 600, t, 0.05, extra=hit_scale(t, 1.2))
    elif t < cu['c3']:
        b = cu['c2']
        pin(c, 'NO EJECTION SEAT', 'red', 64, W / 2, 560, t, b + 0.05)
        pop_in(c, tick_img(120, RED, False), 600, 1010, t, b + 0.4)
    elif t < cu['c4']:
        b = cu['c3']
        pop_in(c, calendar_page('JULY', '2009', 380), W / 2, 640, t, b + 0.05, extra=hit_scale(t, b + 0.5))
        pin(c, 'ANOTHER FATAL CRASH', 'dark', 50, W / 2, 900, t, b + 1.4)
    elif t < cu['c5']:
        b = cu['c4']
        paste(c, calendar_page('JULY', '2009', 380), W / 2, 640, scale=0.8)
        fstamp(c, 'GROUNDED', W / 2, 870, t, b + 0.3, 120, RED, rot=-6)
    else:
        b = cu['c5']
        dim(c, 90, (30, 22, 12))
        pop_in(c, card_text(('19 PILOTS',), 600, 130, 'killed in its crashes (at least)'), W / 2, 640, t, b + 1.6, extra=hit_scale(t, b + 2.1))
    src_pill(c, 'Sources: Business Standard (19 Dec 2012); Swarajya (2 Mar 2023)', y=1405)


def s_y2012(c, t, cu):
    if t < cu['d2']:
        c.alpha_composite(view(RW, x=300, zoom=1.02))
        pin(c, 'INDIA NEEDED A TRAINER', 'dark', 54, W / 2, 520, t, 0.05)
        pin(c, 'FAST', 'gold', 90, W / 2, 660, t, 1.0)
        src_pill(c, 'Source: Business Standard (19 Dec 2012)', y=1405); return
    if t < cu['d3']:
        b = cu['d2']; tt = t - b
        c.alpha_composite(view(RW, x=300 - 120 * eio(tt / 4), zoom=1.02))
        for i, (dx, dy) in enumerate(((0, 0), (-260, 120), (-520, 240))):
            x = -300 + 1100 * eio(prog(t, b + 0.1 * i, 3.4)) + dx; y = 860 + dy + 8 * math.sin(t * 3 + i)
            paste(c, pc7(330, t), x, y)
        pop_in(c, card_text(('75 SWISS PC-7s',), 720, 100, 'signed May 2012, about ₹2,900 crore'), W / 2, 500, t, b + 1.2, extra=hit_scale(t, b + 1.6))
        src_pill(c, 'Source: Business Standard (19 Dec 2012)', y=1405); return
    if t < cu['d5']:
        b = cu['d3']
        c.alpha_composite(view(RW, x=120, zoom=1.02)); dim(c, 60)
        on_ground(c, factory(330), 260, ground=G + 6); smoke(c, 230, G - 360, t, n=4, size=40)
        pin(c, 'HAL · BENGALURU', 'dark', 50, 260, 840, t, b + 0.05)
        pop_in(c, clipboard("HAL'S PLAN", ('A trainer', 'made in India'), 1.0, 500, ts=2.4), 740, 700, t, b + 1.2)
        if t >= cu['d4']:
            fstamp(c, 'SCRAPPED', 740, 760, t, cu['d4'] + 1.3, 104, RED, rot=-8)
            pin(c, 'SEPT 2012 · DEFENCE MINISTRY', 'dark', 42, W / 2, 1110, t, cu['d4'] + 0.2)
        src_pill(c, 'Source: Business Standard (19 Dec 2012)', y=1405); return
    if t < cu['d7']:
        b = cu['d5']
        c.alpha_composite(view(RW, x=300, zoom=1.02)); dim(c, 110)
        pop_in(c, quote_card(('"Why should we pay HAL Rs 60 crore', 'per basic trainer, when we can buy', 'proven trainers from abroad', 'for Rs 30 crore?"'), 920, 44, 'a defence ministry official, Business Standard, Dec 2012'), W / 2, 540, t, b + 0.05)
        pop_in(c, price_tag('₹60 CRORE', 380, sub='HAL'), 300, 1010, t, b + 2.1, extra=hit_scale(t, b + 2.4))
        if t >= cu['d6']:
            pop_in(c, price_tag('₹30 CRORE', 380, sub='IMPORTED'), 780, 1010, t, cu['d6'] + 0.1, extra=hit_scale(t, cu['d6'] + 0.4))
        src_pill(c, 'Source: Business Standard (19 Dec 2012)', y=1405); return
    b = cu['d7']
    c.alpha_composite(view(RW, x=200, zoom=1.03)); dim(c, 110)
    plane_on(c, pc7(420, t), 760, t=t)
    pin(c, 'THE AIR FORCE CHIEF', 'dark', 54, W / 2, 440, t, b + 0.05)
    pin(c, 'FEB 2013', 'gold', 50, W / 2, 550, t, b + 0.6)
    if t >= cu['d8']:
        pop_in(c, quote_card(('"There is no need', 'for it anyway."'), 820, 70, 'Air Chief Marshal N A K Browne'), W / 2, 820, t, cu['d8'] + 0.05, extra=hit_scale(t, cu['d8'] + 1.6))
    src_pill(c, 'Source: Deccan Herald (8 Feb 2013)', y=1405)


def s_turn(c, t, cu):
    if t < cu['e2']:
        c.alpha_composite(view(RW, x=300, zoom=1.03)); dim(c, 160, (30, 22, 12))
        pop_in(c, banner(("THAT SHOULD'VE", 'BEEN THE END'), 120, gold_words=('END',)), W / 2, 640, t, 0.05)
        src_pill(c, 'Source: Business Standard (7 Jan 2015)', y=1405); return
    if t < cu['e5']:
        c.alpha_composite(view(RW, x=120, zoom=1.02))
        on_ground(c, factory(330), 260, ground=G + 6); smoke(c, 230, G - 360, t, n=4, size=40)
        if t < cu['e4']:
            b = cu['e2']
            coin_flow(c, [(1100, 560), (800, 700), (420, 1000)], t, n=7, speed=0.5)
            pin(c, "HAL'S OWN MONEY", 'gold', 60, 640, 470, t, b + 1.4)
            if t >= cu['e3']:
                pop_in(c, num_card('₹350 CRORE', 'its own money, by 2014', 820), 600, 700, t, cu['e3'] + 0.05, extra=hit_scale(t, cu['e3'] + 0.5))
        else:
            b = cu['e4']; tt = t - b
            x = 330 + 760 * eio(tt / 1.9); lift = 260 * eio(prog(t, b + 0.9, 1.0))
            im = htt(440, t, gear=lift < 40)
            if lift < 40: plane_on(c, im, x, t=t)
            else: paste(c, im.rotate(8, expand=True, resample=Image.BICUBIC), x, G - 100 - lift)
            pin(c, 'TEST PLANES', 'gold', 60, W / 2, 520, t, b + 0.05)
            pin(c, 'BUILT AND FLOWN', 'dark', 46, W / 2, 630, t, b + 0.7)
        src_pill(c, 'Sources: Business Standard (7 Jan 2015); Swarajya (2 Mar 2023)', y=1405); return
    b = cu['e5']
    c.alpha_composite(view(RW, x=260, zoom=1.03))
    plane_on(c, htt(560, t, spin=0.3), 560, t=t)
    pop_in(c, card_text(('2015',), 340, 120), W / 2, 470, t, b + 0.05)
    pin(c, 'THE AIR FORCE IS TOLD', 'dark', 52, W / 2, 680, t, b + 1.0)
    pin(c, "YOU'LL BUY IT", 'gold', 70, W / 2, 800, t, b + 2.6)
    src_pill(c, 'Source: Swarajya (2 Mar 2023)', y=1405)


def s_order(c, t, cu):
    c.alpha_composite(view(RW, x=300, zoom=1.03)); dim(c, 120)
    if t < cu['e7']:
        s = eo(prog(t, 1.0, 0.9))
        pop_in(c, treaty_doc(600, 'ORDER', 'DEFENCE MINISTRY', 'HAL', signed=(s, s)), W / 2, 820, t, 0.05)
        pin(c, 'MARCH 2023', 'gold', 60, W / 2, 440, t, 0.1)
        src_pill(c, 'Source: India Sentinels, citing the defence ministry (22 Dec 2026)', y=1405); return
    b = cu['e7']
    pop_in(c, num_card('70 PLANES', 'about ₹6,800 crore', 760), W / 2, 450, t, b + 0.05)
    n = int(min(70, max(0, (t - b - 0.3) * 40)))
    for i in range(n):
        r, k = divmod(i, 10); paste(c, tiny(), 100 + k * 98, 680 + r * 68)
    src_pill(c, 'Sources: India Sentinels; Deccan Herald (22 Dec 2026)', y=1405)


def s_now(c, t, cu):
    c.alpha_composite(view(RW, x=420 - 260 * eio(t / 9), zoom=1.02))
    for i, (dx, dy) in enumerate(((0, 0), (-240, 110), (-240, -110))):
        x = 760 + dx - 40 * eio(t / 9); y = 900 + dy + 10 * math.sin(t * 2.4 + i)
        paste(c, htt(320, t, gear=False), x, y)
    if t < cu['f2']:
        pin(c, 'TAMBARAM, CHENNAI', 'gold', 56, W / 2, 440, t, 0.05)
        pin(c, 'TUESDAY, 22 DEC', 'dark', 46, W / 2, 545, t, 0.8)
    elif t < cu['f3']:
        pin(c, 'THE AIR CHIEF FLEW IT', 'gold', 56, W / 2, 440, t, cu['f2'] + 0.05)
        pin(c, 'ACM ASHUTOSH DIXIT', 'dark', 42, W / 2, 545, t, cu['f2'] + 0.5)
    else:
        b = cu['f3']
        pop_in(c, card_text(('ANKUR',), 520, 140, "Hindi for 'sprout'"), W / 2, 520, t, b + 0.4, extra=hit_scale(t, b + 0.8))
    src_pill(c, 'Sources: Deccan Herald; India Sentinels; Aviation News (22-23 Dec 2026)', y=1405)


def s_catch(c, t, cu):
    c.alpha_composite(view(RW, x=300, zoom=1.03))
    if t < cu['g2']:
        plane_on(c, htt(620, t, spin=0.4), 560, t=t); dim(c, 150, (30, 22, 12))
        pop_in(c, banner(("HERE'S THE", 'CATCH'), 150, gold_words=('CATCH',)), W / 2, 600, t, 0.05, extra=hit_scale(t, 0.4))
        src_pill(c, 'Source: Deccan Herald (22 Dec 2026)', y=1405); return
    if t < cu['g4']:
        big = 820; x = 470
        plane_on(c, htt(big, t, spin=0.3), x, t=t)
        if t < cu['g3']:
            b = cu['g2']
            pop_in(c, donut_card(60, 'INDIAN', eo(prog(t, b + 0.1, 1.0)), 560, (46, 124, 84)), W / 2, 640, t, b + 0.05)
        else:
            b = cu['g3']
            px, py = x - big / 2 + big * .90, G + 4 - big * .46 * .91 + big * .46 * .515
            q = prog(t, b + 0.3, 0.3)
            overlay(c, lambda d, lay: d.ellipse([px - 80, py - 80, px + 80, py + 80], outline=(214, 52, 44, int(255 * q)), width=8))
            pin(c, 'THE ENGINE', 'dark', 54, W / 2, 560, t, b + 0.05)
            pin(c, 'HONEYWELL, USA', 'red', 64, W / 2, 680, t, b + 0.9)
        src_pill(c, 'Source: Deccan Herald (22 Dec 2026)', y=1405); return
    dim(c, 100)
    if t < cu['g5']:
        b = cu['g4']
        pop_in(c, quote_card(('"We remain dependent on', 'foreign supply for certain', 'critical items, including', 'the engine"'), 860, 52, 'Air Marshal S Shrinivas, Training Command, 22 Dec'), W / 2, 700, t, b + 0.05)
        src_pill(c, 'Source: Deccan Herald (22 Dec 2026)', y=1405); return
    b = cu['g5']
    plane_on(c, htt(560, t, spin=0), 560, t=t)
    pop_in(c, calendar_page('APRIL', '2027', 360), W / 2, 600, t, b + 0.05, extra=hit_scale(t, b + 0.5))
    pin(c, 'INSTRUCTORS TRAIN FIRST', 'gold', 50, W / 2, 870, t, b + 0.9)
    src_pill(c, 'Sources: India Sentinels; Republic/ANI (22-23 Dec 2026)', y=1405)


KB2, KSL, KBM = 0.25, 0.60, 0.90   # kicker beats as fractions of the k1 line: 'HAL paid anyway', 'Cadets fly it', the last word


def s_end(c, t, cu):
    k0 = cu['k1']; dk = DURS['k1']
    c.alpha_composite(view(RW, x=160, zoom=1.04)); dim(c, 80, (20, 22, 32))
    if t < k0 + KSL * dk: paste(c, htt(300, t, gear=False), 820 + 30 * math.sin(t), 1150 + 8 * math.sin(t * 2))
    b2 = k0 + KB2 * dk; sl = k0 + KSL * dk; bm = k0 + KBM * dk
    p1 = prog(t, k0, 0.3); p2 = prog(t, b2, 0.3); p3 = prog(t, sl, 0.25); m = eo(p3)
    paste(c, banner(('INDIA SAID NO.',), 110, gold_words=()), W / 2, 460 - 90 * m, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.28 * m), alpha=eo(p1 * 1.4))
    if p2 > 0: paste(c, banner(('HAL PAID ANYWAY.',), 110, gold_words=('ANYWAY',)), W / 2, 640 - 140 * m, scale=(1.3 - 0.3 * eo(p2)) * (1 - 0.28 * m), alpha=eo(p2 * 1.4))
    if p3 > 0: paste(c, banner(('CADETS FLY', 'IT IN 2028.'), 160, gold_words=('2028',)), W / 2, 790, scale=1.6 - 0.6 * eo(p3), alpha=eo(p3 * 1.5))
    flash(c, t, bm)
    qb = prog(t, bm + 0.15, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (960, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 959, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        q1 = ptext('Know someone who dreams of flying fighters?', 40, (255, 255, 255))
        if q1.width > 900: q1 = q1.resize((900, int(q1.height * 900 / q1.width)), Image.LANCZOS)
        box.alpha_composite(q1, (30, 26)); box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (30, 100))
        paste(c, box, W / 2, 1115, alpha=eo(qb))
    src_pill(c, 'Sources: India Sentinels; Republic/ANI (22-23 Dec 2026)', y=1405)


FN = {'hook': s_hook, 'pilot': s_pilot, 'deepak': s_deepak, 'y2012': s_y2012, 'turn': s_turn, 'order': s_order, 'now': s_now, 'catch': s_catch, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name == 'deepak': yr, sep = '2009', 0.6
    elif name == 'y2012': yr, sep = ('2013' if gt >= T.start['d7'] else '2012'), 0.45
    elif name == 'turn' and gt < T.start['e5']: yr = '2013'
    elif name == 'turn': yr = '2015'
    elif name == 'order': yr = '2023'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; dk = DURS['k1']
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a2', (0.5, 'stamp')); add('a3', (0.05, 'tick'), (0.9, 'hit'))
    add('b1', (0.05, 'tick'), (0.9, 'tick')); add('b2', (0.1, 'tick'), (0.4, 'hit'), (1.4, 'tick'), (2.6, 'tick'))
    add('c1', (1.2, 'hit')); add('c2', (0.05, 'tick'), (0.4, 'hit')); add('c3', (0.5, 'hit')); add('c4', (0.3, 'stamp')); add('c5', (2.1, 'hit'))
    add('d1', (0.05, 'tick'), (1.0, 'hit')); add('d2', (0.1, 'whoosh'), (1.6, 'hit')); add('d3', (0.05, 'tick'), (1.2, 'tick'))
    add('d4', (0.2, 'tick'), (1.3, 'stamp')); add('d5', (0.05, 'tick'), (2.4, 'hit')); add('d6', (0.4, 'hit')); add('d7', (0.05, 'tick'), (0.6, 'tick')); add('d8', (1.6, 'hit'))
    add('e1', (0.05, 'stamp')); add('e2', (0.1, 'rise'), (1.4, 'tick')); add('e3', (0.5, 'hit')); add('e4', (0.1, 'whoosh'), (0.7, 'tick')); add('e5', (0.05, 'tick'), (1.0, 'tick'), (2.6, 'hit'))
    add('e6', (0.1, 'tick'), (1.0, 'tick')); add('e7', (0.05, 'hit'), (0.3, 'rise'))
    add('f1', (0.05, 'whoosh'), (0.8, 'tick')); add('f2', (0.05, 'tick')); add('f3', (0.8, 'hit'))
    add('g1', (0.4, 'hit')); add('g2', (0.1, 'tick')); add('g3', (0.05, 'tick'), (0.9, 'hit')); add('g4', (0.05, 'tick')); add('g5', (0.5, 'hit'), (0.9, 'tick'))
    add('k1', (0, 'hit'), (KB2 * dk, 'hit'), (KSL * dk, 'hit'), (KBM * dk, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=125, drop=S_['k1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'cues':
        for name, s0, s1 in T.bounds:
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            ts = [T.start[k] + DURS[k] * f for k in dict(SCENES)[name] for f in (0.45, 0.95)]; n = len(ts); cols = 6
            sh = Image.new('RGB', (cols * 330, -(-n // cols) * 587))
            for i, g in enumerate(ts): sh.paste(draw(g).convert('RGB').resize((326, 580)), ((i % cols) * 330, (i // cols) * 587))
            sh.save(f'{D}/chk/cues_{name}.jpg', quality=85); print(name, [round(g, 1) for g in ts])
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
