"""IndiGo / Azure reel (14 Dec 2026, 7 PM): IndiGo cancelled 287 flights today. The planes were fine; the cloud wasn't.
How a Microsoft Azure storage outage (midnight to ~6 AM IST) stopped IndiGo's check-in. Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/azure'
LINES = json.load(open('/home/claude/tts/azure.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('night', ['b1', 'b2', 'b3', 'b4', 'b5']), ('who', ['c1', 'c2', 'c3', 'c4']),
          ('cloud', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']), ('twist', ['e1', 'e2', 'e3', 'e4']), ('cancel', ['f1', 'f2', 'f3', 'f4', 'f5']),
          ('before', ['g1', 'g2', 'g3']), ('now', ['h1', 'h2', 'h3', 'h4']), ('end', ['i1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'IndiGo just cancelled 287 flights. The planes were fine.', 'b4': 'By morning, over 51,000 passengers are hit.',
            'b5': 'Delhi alone loses about 90 flights.', 'c1': 'IndiGo flies nearly 2 in every 3 Indian flyers.',
            'f2': 'Still, about 700 of its flights ran late.', 'f4': 'The systems came back around 6 in the morning.',
            'f5': 'By then, about 1 in 8 of its flights for the day was gone.', 'g2': 'July 2024. A faulty update crashed Windows computers worldwide.'})

IND = (52, 60, 150)                       # generic indigo tail (no airline marks)
OK_C = (46, 160, 90)
AIR = airport_world()
HALL = terminal_hall(night=True)
DC = datacentre_world()


@functools.lru_cache(maxsize=2)
def sky_world(width=1500):
    c = sky(width, H).copy()
    for i, (x, y, w) in enumerate(((60, 420, 240), (900, 330, 300), (1200, 560, 220))): c.alpha_composite(cloud(w, i + 3), (x, y))
    p = Pen(width, H); p.rect([-10, 1330, width + 10, H], (206, 200, 188), ol=None); p.rect([-10, 1326, width + 10, 1336], INK, ol=None)
    c.alpha_composite(p.img())
    return c


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5))
def xmark(c, x, y, s, p=1.0, col=RED, lw=16):
    if p <= 0: return
    def fn(d, lay):
        a = min(1, p * 2); b = clamp(p * 2 - 1)
        d.line([(x - s, y - s), (x - s + 2 * s * a, y - s + 2 * s * a)], fill=col + (255,), width=lw)
        if b > 0: d.line([(x + s, y - s), (x + s - 2 * s * b, y - s + 2 * s * b)], fill=col + (255,), width=lw)
    overlay(c, fn)
def cable(c, x0, y0, x1, y1, t, p=1.0, broken=False, col=(90, 200, 255)):
    """A data line from (x0,y0) to (x1,y1) drawn to fraction p, with dots travelling along it (stopped if broken)."""
    if p <= 0: return
    def fn(d, lay):
        xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        d.line([(x0, y0), (xe, ye)], fill=(20, 24, 36, 200), width=14); d.line([(x0, y0), (xe, ye)], fill=(col if not broken else (200, 80, 70)) + (255,), width=6)
        if p >= 1 and not broken:
            for k in range(4):
                f = (t * 0.7 + k / 4) % 1; cx, cy = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 255, 255, 255))
    overlay(c, fn)


@functools.lru_cache(maxsize=4)
def mini_jet(grey=False): return jet(170, tail=IND, grey=grey)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(AIR, x=180, zoom=1.0 + 0.05 * t / 7)); dim(c, 150, (14, 18, 42))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    j = jet(660, tail=IND)
    paste(c, j, 520 + sh, 1300 - j.height / 2 + 3 * math.sin(t * 2), scale=hit_scale(t, 0.0, 0.35) * (1 + 0.015 * t))
    paste(c, pill('INDIGO', 'dark', 46), W / 2 + sh, 335)
    paste(c, banner(('287 FLIGHTS', 'CANCELLED.'), 124, gold_words=('287',)), W / 2 + sh, 560)
    t1 = cu['a1'] + 3.05
    if t >= t1: stamp(c, 'THE PLANES WERE FINE', W / 2, 850, t, t1, 70, OK_C, rot=-4)
    pin(c, 'So what grounded them?', 'light', 46, W / 2, 1000, t, cu['a2'])


def s_night(c, t, cu):
    c.alpha_composite(view(HALL, x=150 + 120 * eio(t / 16)))
    hr = 12.0 + min(t, cu['b4']) / 60 * 0.15 if t < cu['b4'] else 12.0 + 6.0 * eo(prog(t, cu['b4'], 1.2))
    paste(c, wall_clock(90, hr), 960, 480)
    pin(c, 'MONDAY, 12 AM', 'gold', 40, 300, 470, t, 0.3)
    for i, x in enumerate((200, 540, 880)):
        bad = t >= cu['b2'] + 0.6 + i * 0.5
        on_ground(c, checkin_counter(380, 'SYSTEM\nERROR' if bad else 'CHECK-IN', bad, f'COUNTER {i + 1}'), x, ground=1340)
    for i in range(6):                                                       # a queue builds in front of the counters
        g = clamp((t - cu['b3'] - i * 0.3) / 1.6)
        if g <= 0: continue
        on_ground(c, person(['man', 'woman', 'office', 'elder'][i % 4], SIGNS[i % len(SIGNS)], skin=i % 3, h=300), 1150 - 150 * i * eo(g) + 40 * (1 - g),
                  dy=walk_y(t + i) * (1 - g), ground=1430)
    if cu['b3'] <= t < cu['b4']:
        pop_in(c, boarding_pass(460, flight='DEL-BOM'), W / 2, 760, t, cu['b3'] + 0.2)
        xmark(c, W / 2, 760, 90, prog(t, cu['b3'] + 1.0, 0.5))
    if cu['b4'] <= t < cu['b5']:
        n = int(51264 * eo(prog(t, cu['b4'] + 0.6, 1.4)))
        pop_in(c, card_text((f'{n:,}',), 600, 110, 'passengers hit, says the ministry', RED), W / 2, 780, t, cu['b4'] + 0.3)
        pin(c, 'BY MORNING', 'dark', 38, W / 2, 610, t, cu['b4'])
    if t >= cu['b5']:
        rows = (('TO MUMBAI', 'CANCELLED', (240, 84, 84)), ('TO GOA', 'CANCELLED', (240, 84, 84)), ('TO PUNE', 'CANCELLED', (240, 84, 84)))
        q = prog(t, cu['b5'], 0.35)
        paste(c, dep_board(rows, int(clamp((t - cu['b5'] - 0.3) / 0.9) * 3), 660, 'DEPARTURES · DELHI'), W / 2, 690, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        pin(c, 'DELHI: ~90 FLIGHTS CANCELLED', 'red', 46, W / 2, 905, t, cu['b5'] + 1.3)
    src_pill(c, 'Source: Civil Aviation Ministry & PTI via Deccan Herald and DT Next; Reuters (14 Dec 2026)', alpha=eo(prog(t, cu['b2'], 0.3)), y=1395)


def s_who(c, t, cu):
    c.alpha_composite(view(sky_world(), x=120 + 160 * eio(t / 13)))
    if t < cu['c2']:
        for k in range(3):
            x = (-300 + t * 140 + k * 520) % 1500 - 200
            paste(c, jet(300 - k * 40, tail=IND), x, 1150 - k * 260)
        q = prog(t, cu['c1'], 0.35)
        paste(c, donut_card(66, "of India's domestic flyers", round(eo(prog(t, cu['c1'] + 0.4, 1.2)), 2), 440, IND), W / 2, 740,
              scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, 'NEARLY 2 IN 3 FLY INDIGO', 'gold', 46, W / 2, 470, t, cu['c1'] + 1.4)
        src_pill(c, 'Source: PTI via DT Next ("nearly two-thirds"); 66% share cited by a traders\' chamber, via Sulat (14 Dec 2026)', alpha=eo(prog(t, cu['c1'] + 0.4, 0.3)), y=1395)
        return
    ctr = checkin_counter(460, 'CHECK-IN', False, 'CHECK-IN')
    on_ground(c, ctr, 270, ground=1340)
    cx, cy = 680, 700
    cl = cloud(640, 9)
    qc = prog(t, cu['c2'] + 0.8, 0.5)
    if qc > 0:
        cable(c, 330, 1340 - ctr.height * 0.80, cx - 60, cy + 90, t, eo(prog(t, cu['c2'] + 0.9, 0.9)))
        paste(c, cl, cx, cy, scale=0.7 + 0.3 * back(qc), alpha=eo(qc))
    pin(c, 'Not at the airport', 'light', 40, 280, 820, t, cu['c2'] + 0.5)
    if t >= cu['c3']:
        pin(c, 'MICROSOFT SERVER', 'dark', 38, cx, cy + 20 if t < cu['c4'] else cy + 60, t, cu['c3'] + 1.6)
        if t < cu['c4']:
            pop_in(c, card_text(('"DEPENDENT ON', 'THAT SERVER"'), 640, 60, 'Aviation Minister Ram Mohan Naidu'), W / 2, 400, t, cu['c3'] + 0.4)
    if t >= cu['c4']:
        paste(c, pill('AZURE', 'gold', 70), cx, cy - 30, scale=hit_scale(t, cu['c4'] + 0.5) * (0.6 + 0.4 * back(prog(t, cu['c4'] + 0.3, 0.35))),
              alpha=eo(prog(t, cu['c4'] + 0.3, 0.3)))
        pin(c, "MICROSOFT'S CLOUD", 'gold', 44, W / 2, 440, t, cu['c4'] + 1.1)
    src_pill(c, 'Source: Ram Mohan Naidu to NDTV, via Sulat; Reuters (14 Dec 2026)', alpha=eo(prog(t, cu['c3'], 0.3)), y=1395)


def s_cloud(c, t, cu):
    z = eio(prog(t, cu['d2'] - 0.2, 1.4))                  # dive through the cloud into the data centre
    if z < 1:
        c.alpha_composite(view(sky_world(), x=300))
        paste(c, cloud(520, 9), W / 2, 700, scale=1 + 5 * z ** 2, alpha=1 - z ** 3)
        if t < cu['d2']:
            pin(c, 'THE CLOUD?', 'dark', 52, W / 2, 470, t, cu['d1'] + 0.2)
        if z > 0: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(16, 22, 40, int(255 * z))))
        if z > 0.6: c.alpha_composite(view(DC, x=210), (0, 0)) if False else None
    if z >= 0.6:
        bg = view(DC, x=210 + 60 * eio(prog(t, cu['d2'], 12)), zoom=1.0 + 0.04 * prog(t, cu['d2'], 12))
        c.alpha_composite(Image.blend(c.convert('RGBA'), bg, clamp((z - 0.6) / 0.4)) if z < 1 else bg)
    if z < 1 and z < 0.6: return
    racks = (('BANK', 220), ('APP', 540), ('AIRLINE', 860))
    for k, (lab, x) in enumerate(racks):
        lab_on = t >= cu['d4'] + 0.5 + k * 0.45
        rk = server_rack(520, -1, lab if lab_on else None)
        paste(c, rk, x, 1340 - 260)
        rack_leds(c, x, 1080, 520, t, seed=k)
    if cu['d2'] <= t < cu['d3']: pin(c, "SOMEONE ELSE'S COMPUTERS", 'gold', 46, W / 2, 470, t, cu['d2'] + 0.6)
    if cu['d3'] <= t < cu['d5']: pin(c, 'A DATA CENTRE', 'gold', 50, W / 2, 470, t, cu['d3'] + 1.6)
    if cu['d4'] <= t < cu['d5']: pin(c, 'Space for rent', 'light', 40, W / 2, 560, t, cu['d4'] + 1.6)
    if t >= cu['d5']:
        dim(c, 120, (16, 20, 36))
        q = prog(t, cu['d5'], 0.35)
        paste(c, checkin_counter(300, 'CHECK-IN', t >= cu['d6'], None), 220, 760, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        paste(c, server_rack(380), 860, 720, alpha=eo(q)); rack_leds(c, 860, 720, 380, t, seed=9)
        cable(c, 340, 700, 760, 700, t, eo(prog(t, cu['d5'] + 0.3, 0.6)), broken=t >= cu['d6'])
        if t < cu['d6']:
            pop_in(c, speech('Who is this passenger?', 520, 40), 540, 520, t, cu['d5'] + 1.2)
        else:
            pop_in(c, speech('...', 200, 60), 760, 500, t, cu['d6'])
            xmark(c, 550, 700, 60, prog(t, cu['d6'] + 0.3, 0.4))
            pop_in(c, boarding_pass(420, flight='DEL-BOM'), W / 2, 1060, t, cu['d6'] + 0.9)
            xmark(c, W / 2, 1060, 80, prog(t, cu['d6'] + 1.2, 0.4))


def s_twist(c, t, cu):
    c.alpha_composite(view(DC, x=300, zoom=1.06 + 0.04 * t / 14)); dim(c, 110, (16, 20, 36))
    if t < cu['e2']:
        stamp(c, 'THE TWIST', W / 2, 700, t, cu['e1'] + 0.3, 110, GOLD, rot=-5)
        return
    rk = server_rack(760, 4, None)
    paste(c, rk, 300, 860); rack_leds(c, 300, 860, 760, t, seed=4, bad=4)
    yb = 860 - 380 + 760 * (0.06 + 4 * 0.088 + 0.037)
    if t < cu['e3']:
        cable(c, 400, yb, 620, yb, t, eo(prog(t, cu['e2'] + 0.6, 0.4)), col=(255, 120, 100))
        pop_in(c, card_text(('SMALL PROGRAM',), 460, 54, 'on its storage computers'), 790, yb - 40, t, cu['e2'] + 0.8)
        if t >= cu['e2'] + 2.2:
            blink = math.sin(t * 9) > -0.3
            if blink: paste(c, pill('CRASHED. RESTARTING...', 'red', 38), 790, yb + 120)
        src_pill(c, 'Source: Microsoft, Azure status page, via Sulat; PTI via DT Next (14 Dec 2026)', alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)
    elif t < cu['e4']:
        pop_in(c, card_text(('DATA: STILL THERE',), 560, 56, None, OK_C), 760, 560, t, cu['e3'] + 0.2)
        pop_in(c, card_text(("COULDN'T REACH IT",), 560, 56, None, RED), 760, 820, t, cu['e3'] + 1.6)
        xmark(c, 760, 960, 40, prog(t, cu['e3'] + 1.9, 0.3), lw=12)
        src_pill(c, 'Microsoft: storage servers "unable to serve storage requests"; no data at risk of being lost', alpha=eo(prog(t, cu['e3'], 0.3)), y=1395)
    else:
        stamp(c, 'NOT A CYBERATTACK', W / 2, 390, t, cu['e4'] + 1.2, 70, OK_C, rot=-4)
        pin(c, 'says Microsoft', 'light', 40, 760, 520, t, cu['e4'] + 1.5)
        src_pill(c, 'Source: Microsoft spokesperson via PTI / DT Next (14 Dec 2026)', alpha=eo(prog(t, cu['e4'], 0.3)), y=1395)


def s_cancel(c, t, cu):
    c.alpha_composite(view(AIR, x=60 + 200 * eio(t / 17)))
    morning = t >= cu['f4']
    if not morning: dim(c, 120, (14, 18, 42))
    for k, x in enumerate((200, 640)):
        j = jet(380, tail=IND); paste(c, j, x, 1300 - j.height / 2)
    if t < cu['f2']:
        paste(c, wall_clock(110, 12.5), W / 2, 640, alpha=eo(prog(t, cu['f1'], 0.3)))
        pin(c, 'BACKUP CHECK-IN BY 12:30 AM', 'gold', 44, W / 2, 870, t, cu['f1'] + 0.9)
    elif t < cu['f4']:
        cancel = t >= cu['f3'] + 0.8
        rows = []
        for k, city in enumerate(('MUMBAI', 'BENGALURU', 'CHENNAI', 'HYDERABAD')):
            st = ('CANCELLED', (240, 84, 84)) if cancel and t >= cu['f3'] + 0.8 + k * 0.5 and k != 1 else ('DELAYED', (250, 180, 70))
            rows.append((city,) + st)
        paste(c, dep_board(rows, int(clamp((t - cu['f2'] - 0.2) / 1.2) * 4), 780), W / 2, 700, alpha=eo(prog(t, cu['f2'], 0.3)))
        if t < cu['f3']:
            pin(c, '~700 FLIGHTS LATE', 'gold', 50, W / 2, 1010, t, cu['f2'] + 1.6)
            src_pill(c, 'Source: FlightAware, via Reuters (14 Dec 2026)', alpha=eo(prog(t, cu['f2'] + 1.6, 0.3)), y=1395)
        else:
            pin(c, 'Cancelled on purpose', 'red', 46, W / 2, 1010, t, cu['f3'] + 1.0)
            src_pill(c, 'Source: IndiGo, via Reuters: to contain the impact on its schedules', alpha=eo(prog(t, cu['f3'] + 1.0, 0.3)), y=1395)
    elif t < cu['f5']:
        paste(c, wall_clock(110, 6.0 + 0.2 * prog(t, cu['f4'], 3)), W / 2, 640)
        pin(c, 'SYSTEMS BACK ~6 AM', 'gold', 48, W / 2, 870, t, cu['f4'] + 1.5)
        src_pill(c, 'Source: Civil Aviation Ministry: restored ~6 AM, stable by 6:30 (14 Dec 2026)', alpha=eo(prog(t, cu['f4'] + 1.5, 0.3)), y=1395)
    else:
        bx = Pen(900, 330); bx.rect([3, 3, 897, 327], (252, 250, 246, 240), lw=4, r=24); im = bx.img()
        for k in range(8):
            g = k == 7 and t >= cu['f5'] + 1.6
            im.alpha_composite(mini_jet(g), (30 + (k % 4) * 215, 40 + (k // 4) * 140))
        paste(c, im, W / 2, 680, alpha=eo(prog(t, cu['f5'], 0.3)))
        if t >= cu['f5'] + 1.6: xmark(c, 30 + 3 * 215 + 85 + (W - 900) / 2, 680 - 165 + 40 + 140 + 34, 50, prog(t, cu['f5'] + 1.6, 0.4), lw=12)
        pin(c, '1 IN 8 FLIGHTS GONE', 'red', 52, W / 2, 470, t, cu['f5'] + 1.9)
        pin(c, '287 of 2,253 for the day', 'light', 40, W / 2, 920, t, cu['f5'] + 2.4)
        src_pill(c, 'Source: Civil Aviation Ministry citing IndiGo, via Deccan Herald & Reuters (14 Dec 2026)', alpha=eo(prog(t, cu['f5'], 0.3)), y=1395)


def s_before(c, t, cu):
    c.alpha_composite(view(HALL, x=380, zoom=1.03)); dim(c, 60, (250, 240, 220))
    if t < cu['g2']:
        pin(c, "IT'S HAPPENED BEFORE", 'dark', 52, W / 2, 700, t, cu['g1'] + 0.1)
        return
    for k, x in enumerate((230, 540, 850)):
        q = prog(t, cu['g2'] + 1.6 + k * 0.3, 0.3)
        if q > 0: paste(c, monitor(300), x, 720, scale=0.7 + 0.3 * back(q), alpha=eo(q))
    pin(c, '19 JULY 2024', 'gold', 48, W / 2, 470, t, cu['g2'] + 0.3)
    if t >= cu['g3']:
        q = prog(t, cu['g3'], 0.45)
        paste(c, boarding_pass(600, hand=True), W / 2, 1080, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=-4)
        pin(c, 'Written by hand', 'light', 42, W / 2, 1250, t, cu['g3'] + 1.2)
    src_pill(c, 'Source: a faulty CrowdStrike update (The Wire, 19 Jul 2024); handwritten passes: ThePrint & Zee News (Jul 2024)',
             alpha=eo(prog(t, cu['g2'], 0.3)), y=1395)


def s_now(c, t, cu):
    c.alpha_composite(view(AIR, x=300 + 120 * eio(t / 14), zoom=1.02))
    if t < cu['h3']:
        pop_in(c, card_text(('FULL REFUND',), 600, 90, 'for a cancelled flight', OK_C), W / 2, 620, t, cu['h1'] + 1.6)
        if t >= cu['h2']:
            pop_in(c, card_text(('OR A FREE MOVE',), 600, 72, 'to another flight, same route', IND), W / 2, 900, t, cu['h2'] + 0.3)
        pin(c, 'IndiGo says', 'dark', 38, W / 2, 440, t, cu['h1'] + 1.2)
        src_pill(c, 'Source: IndiGo, via Sulat; the ministry says it will ensure full refunds quickly (Deccan Herald, 14 Dec 2026)',
                 alpha=eo(prog(t, cu['h1'] + 1.2, 0.3)), y=1395)
        return
    dim(c, 90)
    paste(c, calendar_page('DEC', '10', 300, crossed=0), 300, 690, alpha=eo(prog(t, cu['h3'], 0.3)), rot=-3)
    if t >= cu['h3'] + 0.9:
        arrow(c, 480, 690, 640, 690, eo(prog(t, cu['h3'] + 0.9, 0.4)), INK, 10)
        pop_in(c, calendar_page('DEC', '14', 300, crossed=0), 820, 690, t, cu['h3'] + 1.1)
        pin(c, '4 DAYS', 'red', 40, 560, 615, t, cu['h3'] + 1.0)
    if t >= cu['h4']:
        q = prog(t, cu['h4'], 0.4)
        paste(c, card_text(('KEEP BACKUP', 'SYSTEMS READY'), 640, 64, "DGCA's advice to airlines, 10 Dec"), W / 2, 1060, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        stamp(c, 'DGCA', W / 2, 1270, t, cu['h4'] + 1.0, 56, (30, 90, 160), rot=-6)
    src_pill(c, 'Source: Civil Aviation Ministry, via Reuters and PTI (14 Dec 2026)', alpha=eo(prog(t, cu['h4'], 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(AIR, x=180, zoom=1.04)); dim(c, 150, (14, 18, 42))
    j = jet(560, tail=IND); paste(c, j, 520, 1300 - j.height / 2)
    k0 = cu['i1']; kick = k0 + 1.2   # "The cloud wasn't."
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('THE PLANES', 'WERE FINE.'), 104), W / 2, 470 if t >= kick else 600, scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('THE CLOUD', "WASN'T."), 170, gold_words=('CLOUD',)), W / 2, 830, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Was your flight hit today?', 44, (255, 255, 255)), (40, 26))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1180, alpha=eo(qb))


FN = {'hook': s_hook, 'night': s_night, 'who': s_who, 'cloud': s_cloud, 'twist': s_twist, 'cancel': s_cancel, 'before': s_before, 'now': s_now, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year='2024' if name == 'before' and gt - s0 >= cu['g2'] else None,
                    sepia_amt=0.85 if name == 'before' and gt - s0 >= cu['g2'] else 0.0)
    k = T.line_at(gt)
    if k and k != 'i1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 3.05, 'stamp'), (S_['a2'], 'tick')]
    ev += [(0.3 + B['night'], 'tick')] + [(S_['b2'] + 0.6 + i * 0.5, 'stamp') for i in range(3)]
    ev += [(S_['b3'] + 1.0, 'hit'), (S_['b4'] + 0.6, 'rise'), (S_['b5'] + 1.3, 'hit')]
    ev += [(S_['c1'] + 0.4, 'rise'), (S_['c1'] + 1.4, 'tick'), (S_['c2'] + 0.9, 'whoosh'), (S_['c3'] + 1.6, 'tick'), (S_['c4'] + 0.5, 'hit')]
    ev += [(S_['d1'] + 0.2, 'tick'), (S_['d2'] - 0.2, 'whoosh'), (S_['d3'] + 1.6, 'tick')] + [(S_['d4'] + 0.5 + k * 0.45, 'tick') for k in range(3)]
    ev += [(S_['d5'] + 1.2, 'tick'), (S_['d6'] + 0.3, 'stamp'), (S_['d6'] + 1.2, 'stamp')]
    ev += [(S_['e1'] + 0.3, 'stamp'), (S_['e2'] + 0.8, 'tick'), (S_['e2'] + 2.2, 'hit'), (S_['e3'] + 0.2, 'tick'), (S_['e3'] + 1.6, 'stamp'), (S_['e4'] + 1.2, 'stamp')]
    ev += [(S_['f1'] + 0.9, 'tick'), (S_['f2'] + 1.6, 'hit')] + [(S_['f3'] + 0.8 + k * 0.5, 'tick') for k in range(4) if k != 1]
    ev += [(S_['f4'] + 1.5, 'rise'), (S_['f5'] + 1.6, 'stamp'), (S_['f5'] + 1.9, 'hit')]
    ev += [(S_['g1'] + 0.1, 'tick'), (S_['g2'] + 0.3, 'tick')] + [(S_['g2'] + 1.6 + k * 0.3, 'tick') for k in range(3)] + [(S_['g3'], 'whoosh')]
    ev += [(S_['h1'] + 1.6, 'hit'), (S_['h2'] + 0.3, 'hit'), (S_['h3'] + 1.0, 'tick'), (S_['h4'], 'whoosh'), (S_['h4'] + 1.0, 'stamp')]
    ev += [(S_['i1'], 'hit'), (S_['i1'] + 1.2, 'hit'), (S_['i1'] + DURS['i1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=29, drop=S_['i1'] - 0.4)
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
