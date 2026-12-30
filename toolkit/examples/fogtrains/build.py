"""Fog trains reel (29 Dec 2026, 1:30 PM): your train has GPS, in fog it still crawls. Today's late trains into Delhi
(railway report of 6:10 AM, 29 Dec 2026), the 2 Jan 2010 fog collisions at Sarai Bhopat (Etawah) and Panki (Kanpur),
why fog takes away the signals, detonators and lime marks (PIB 6 Dec 2022; Jammu division, Dec 2026), the Fog Pass
GPS device (19,742, PIB 3 Jan 2024; 500 m voice warning; 60 to 75 km/h), and the device's own start-up line: "only a
non-fail safe aid" (RDSO FogPASS spec). Kicker: it knows where the signal is, not if it's red.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | cues | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/fogtrains'
LINES = json.load(open('/home/claude/tts/fogtrains.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('today', ['b1', 'b2']), ('y2010', ['c1', 'c2', 'c3', 'c3b', 'c4', 'c5', 'c6']),
          ('signal', ['d1', 'd2', 'd3', 'd4']), ('old', ['e1', 'e2', 'e2b', 'e3', 'e4']), ('gps', ['f1', 'f2', 'f3', 'f4', 'f5']),
          ('why', ['g1', 'g2', 'g3', 'g4', 'g5']), ('end', ['h1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': 'On Tuesday morning, trains into Delhi ran up to 140 minutes late.', 'b2': 'One train to Mumbai was pushed back 11 hours.',
            'c2': 'January 2, 2010. Uttar Pradesh.', 'c3': '8 AM, near Etawah.', 'f3': 'About 500 metres before each one, it speaks.',
            'f4': 'By 2024, India had nearly 20,000 of them.', 'f5': 'With one on board, the fog limit can rise from 60 to 75 km/h.',
            'g3': '"Only an aid." The driver must still follow the rules.', 'g4': "75 is a ceiling. If he can't see, he goes slower."})
YEAR = {'y2010': '2010'}
SEP = {'y2010': 0.55}
DAY = rail_world(1500, night=False, seed=131)
LOCO = (178, 48, 42); BLUE_C = (58, 98, 158); GREEN_C = (60, 120, 90)
TODAY = 'Daily Jagran and HT, 29 Dec 2026 (railway report, 6:10 AM)'
DNA = 'DNA and Business Standard (PTI), 2 Jan 2010'
PIB22 = 'Ministry of Railways via PIB, 6 Dec 2022'
PIB24 = 'Ministry of Railways via PIB, 3 Jan 2024'
RDSO = 'RDSO FogPASS specification (RDSO/SPN/201/2010)'
JAM = 'News On AIR, 5 Dec 2026 (Jammu division)'


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def slam(c, lines, size, gold, x, y, t, t0, dur=0.3):
    q = prog(t, t0, dur)
    if q > 0: paste(c, banner(lines, size, gold_words=gold), x, y, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
def src(c, s, t, t0, y=1410): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=y)


@functools.lru_cache(maxsize=8)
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
    p.text(small, w / 2, 236, 34, WHITE); return p.img()


@functools.lru_cache(maxsize=8)
def speed_tile(s, w=380, col=GOLD, strike=False):
    """A round speed-limit sign: a ring with a number and KM/H; strike=True crosses it out."""
    p = Pen(w, w); r = w / 2
    p.ell([6, 6, w - 6, w - 6], (250, 248, 242), ol=(200, 40, 36) if col != (150, 150, 150) else (150, 150, 150), lw=w * 0.09)
    t = text_img(s, 'anton', int(w * 0.42) * 2, INK); p.im.alpha_composite(t, (int(w - t.width / 2), int(w * 0.92 - t.height / 2)))
    p.text('KM/H', r, w * 0.72, int(w * 0.1), INK)
    if strike: p.line([(w * 0.18, w * 0.82), (w * 0.82, w * 0.18)], (200, 40, 36), w * 0.06)
    return p.img()


@functools.lru_cache(maxsize=4)
def fp_message(w=480):
    """The Fog Pass device with its start-up message on the screen (RDSO spec, cl. 6.2.1)."""
    im = fog_pass(w, rows=(('', ''), ('', ''), ('', '')), hot=0).copy(); s = w / 320
    p = Pen(im.width, im.height); p.rect([32 * s, 84 * s, w - 32 * s, 318 * s], (18, 30, 36), lw=3, r=10)
    for i, (l, col) in enumerate((('FogPASS is only a', (170, 236, 210)), ('non-fail safe aid.', (255, 206, 60)), ('LP to follow extant', (170, 236, 210)), ('operating procedures.', (170, 236, 210)), ('Press ENTER', (120, 160, 150)))):
        p.text(l, w / 2, (112 + i * 42) * s, int(19 * s), col)
    im.alpha_composite(p.img()); return im


FOGC = (176, 182, 190)
def fogged(c, t, haze_a=110, far=0.85, y_far=1060):
    haze(c, 60, (120, 128, 140)); drift_fog(c, t, y_far, far, 22, 5); haze(c, haze_a, FOGC)
def near_fog(c, t, a=0.7, y=1240):
    haze(c, int(70 * a), FOGC); drift_fog(c, t, y, a, 40, 9); drift_fog(c, t, y - 260, a * 0.5, 30, 13)
def train_at(c, x, w=640, lit=True, beam_a=0.55, col=LOCO):
    on_ground(c, loco(w, col, lit=lit), x, ground=RAIL_Y); s = w / 640
    if lit: beam(c, x + 303 * s, RAIL_Y - 101 * s, 640 * s + 200, 140 * s, beam_a)
def standing(c, x, w=560, col=BLUE_C): on_ground(c, coach(w, col), x, ground=RAIL_Y)
def signal_at(c, x, aspect='red', h=520, alpha=1.0): on_ground(c, rail_signal(aspect, h), x, ground=RAIL_Y - 4, alpha=alpha)
def flash(c, t, t0, dur=0.35, col=(255, 250, 230), a=150):
    q = prog(t, t0, dur)
    if 0 < q < 1: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=col + (int(a * (1 - q)),)))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(DAY, x=120 + 30 * t, zoom=1.0 + 0.04 * t / 6)); fogged(c, t, 120)
    sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4))
    xl = 330 + 22 * t + sh; train_at(c, xl, 660, beam_a=0.7)
    near_fog(c, t, 0.6)
    paste(c, pill('GPS', 'gold', 44), xl + 250, 860, scale=1 + 0.08 * math.sin(t * 6))
    if t < cu['a2']:
        paste(c, banner(('IT HAS GPS.', 'STILL CRAWLS.'), 160, gold_words=('STILL', 'CRAWLS.')), W / 2 + sh, 560, scale=hit_scale(t, 0.0, 0.35))
    else:
        slam(c, ("WHY CAN'T IT", 'DRIVE THROUGH?'), 150, ('DRIVE', 'THROUGH?'), W / 2, 560, t, cu['a2'])


def s_today(c, t, cu):
    c.alpha_composite(view(DAY, x=300 + 60 * eio(t / 9))); fogged(c, t, 140)
    standing(c, 260, 560, GREEN_C); standing(c, 830, 560, BLUE_C); near_fog(c, t, 0.55)
    if t < cu['b2']:
        rows = (('FROM PURI', '140 MIN LATE', RED), ('FROM RAJGIR', '110 MIN LATE', RED), ('FROM KATRA', '103 MIN LATE', RED), ('FROM RAIGARH', '102 MIN LATE', RED))
        shown = int(clamp((t - 0.4) / 2.2) * 4 + 0.999)
        pop_in(c, dep_board(rows, shown, 940, 'INTO DELHI, TUE 29 DEC'), W / 2, 700, t, 0.1)
        src(c, TODAY, t, 0.3); return
    k = cu['b2']
    rows = (('DUE TO LEAVE', 'MON 11 PM', (170, 170, 180)), ('MOVED TO', 'TUE 7:30 AM', (255, 206, 60)), ('THEN TO', 'TUE 10 AM', RED))
    shown = int(clamp((t - k - 0.2) / 1.6) * 3 + 0.999)
    pop_in(c, dep_board(rows, shown, 940, 'NEW DELHI TO MUMBAI SPECIAL'), W / 2, 640, t, k + 0.05)
    fstamp(c, '+11 HOURS', W / 2, 1000, t, k + 1.9, 110, RED, rot=-5)
    src(c, TODAY, t, k)


def crash(c, t, t0, t1, labels):
    """A loco runs out of the fog into a standing train; impact at t1."""
    standing(c, 770, 560, BLUE_C)
    q = eio(clamp((t - t0) / max(0.1, t1 - t0)))
    xl = -340 + (490 - 300 - (-340)) * q if t < t1 else 190 + 6 * math.sin((t - t1) * 40) * (1 - prog(t, t1, 0.4))
    train_at(c, xl, 600, beam_a=0.4)
    near_fog(c, t, 0.75)
    pin(c, labels[1], 'dark', 36, 700, 960, t, t0 - 0.2)
    pin(c, labels[0], 'light', 36, min(700, max(250, xl)), 840, t, t0 + 0.2)
    if t >= t1:
        spark(c, 490, 1150, t, 70); flash(c, t, t1, 0.4, (255, 240, 220), 170)


def s_y2010(c, t, cu):
    c.alpha_composite(view(DAY, x=200 + 40 * eio(t / 30))); fogged(c, t, 150, 0.95)
    if t < cu['c3']:
        standing(c, 800, 560, BLUE_C); near_fog(c, t, 0.8)
        pin(c, 'ONE FOGGY MORNING', 'light', 56, W / 2, 480, t, 0.2)
        if t >= cu['c2']:
            pop_in(c, calendar_page('JAN 2010', '2', 380, (120, 60, 50)), W / 2, 790, t, cu['c2'] + 0.1)
            pin(c, 'UTTAR PRADESH', 'gold', 50, W / 2, 1080, t, cu['c2'] + 1.4)
        src(c, DNA, t, 0.3); return
    if t < cu['c4']:
        k = cu['c3']; crash(c, t, cu['c3b'] - 0.2, cu['c3b'] + DURS['c3b'] - 0.3, ('LICCHAVI EXPRESS', 'MAGADH EXPRESS, STANDING'))
        pop_in(c, wall_clock(110, 8.0), 900, 440, t, k + 0.05); pin(c, 'NEAR ETAWAH, ~8 AM', 'gold', 50, 430, 440, t, k + 0.2)
        src(c, DNA, t, k); return
    if t < cu['c6']:
        k = cu['c4']; crash(c, t, cu['c5'] - 0.3, cu['c5'] + DURS['c5'] - 0.4, ('GORAKHDHAM EXPRESS', 'PRAYAGRAJ EXPRESS, STANDING'))
        paste(c, wall_clock(110, 8.0 + clamp((t - k - 0.2) / 1.2)), 900, 440); pin(c, 'PANKI, KANPUR, ~9 AM', 'gold', 50, 430, 440, t, k + 0.2)
        if t < cu['c5']: pin(c, 'AGAIN', 'red', 60, W / 2, 620, t, k + 2.2)
        src(c, DNA, t, k); return
    k = cu['c6']
    standing(c, 800, 560, BLUE_C); on_ground(c, loco(600, LOCO, lit=False), 220, ground=RAIL_Y); near_fog(c, t, 0.8); dim(c, 90, (40, 36, 32))
    pop_in(c, num_card('10 DIED', 'in UP\'s fog accidents that morning'), W / 2, 640, t, k + 0.1, extra=hit_scale(t, k + 1.0, 0.3))
    pin(c, 'AN INQUIRY WAS ORDERED', 'light', 48, W / 2, 900, t, k + 1.9)
    src(c, DNA, t, k)


def s_signal(c, t, cu):
    if t < cu['d3']:
        c.alpha_composite(view(DAY, x=260 + 40 * eio(t / 6))); fogged(c, t, 150, 0.95)
        signal_at(c, 820, 'red', 520, alpha=0.25 + 0.75 * eo(prog(t, cu['d2'], 0.6)) if t >= cu['d2'] else 0.25)
        near_fog(c, t, 0.7)
        if t < cu['d2']:
            slam(c, ('WHAT DOES FOG', 'TAKE AWAY?'), 140, ('TAKE', 'AWAY?'), W / 2, 560, t, cu['d1'] + 0.05); return
        k = cu['d2']; pin(c, 'NOT THE TRACK', 'light', 54, 380, 470, t, k + 0.05); pin(c, 'THE SIGNALS', 'gold', 64, 380, 590, t, k + 0.8)
        return
    k = cu['d3']; tt = t - k
    clear = t < cu['d4']
    fog_a = 0 if clear else eo(prog(t, cu['d4'], 0.8))
    c.alpha_composite(view(DAY, x=300)); haze(c, 30 + 150 * fog_a)
    if fog_a > 0: drift_fog(c, t, 1060, 0.95 * fog_a, 22, 5)
    sig_a = 1.0 if clear else max(0.08, 1 - fog_a) if t < cu['d4'] + 2.2 else 0.08 + 0.9 * eo(prog(t, cu['d4'] + 2.2, 0.5))
    signal_at(c, 900, 'red', 520, alpha=sig_a)
    xl = 120 + 90 * eio(clamp(tt / 2.0)) if clear else 210 + 360 * eio(prog(t, cu['d4'], 2.6))
    train_at(c, xl, 560, beam_a=0.3 + 0.3 * fog_a)
    if fog_a > 0: near_fog(c, t, 0.75 * fog_a)
    if clear:
        pin(c, 'CLEAR DAY: SEEN FROM FAR', 'light', 50, W / 2, 470, t, k + 0.1)
        arrow(c, 380, 560, 830, 640, prog(t, k + 0.5, 0.6), GOLD, 10)
    else:
        pin(c, 'THICK FOG: SEEN LATE', 'red', 52, W / 2, 470, t, cu['d4'] + 0.1)
    src(c, 'Northern Railway, Firozpur division (Babushahi, Jan 2026): "limited visibility of signals"', t, k)


def s_old(c, t, cu):
    if t < cu['e3']:
        c.alpha_composite(view(DAY, x=500)); fogged(c, t, 160)
        dim(c, 60, (60, 62, 70))
        if t < cu['e2']:
            near_fog(c, t, 0.6); slam(c, ('THE OLD FIXES', 'ARE LOUD.'), 150, ('LOUD.',), W / 2, 600, t, cu['e1'] + 0.05); return
        k = cu['e2']; kb = cu['e2b']
        bang = eo(prog(t, kb + 0.35, 0.5)) if t >= kb else 0.0
        if t >= kb:   # a wheel rolls in from the left
            q = eio(prog(t, kb, 0.4)); on_ground(c, loco(1500, LOCO, lit=True), -900 + 640 * q, ground=1180)
        paste(c, detonator_rail(940, round(bang, 2)), W / 2, 1040, scale=1.0)
        if t < kb: pin(c, 'A DETONATOR, CLIPPED TO THE RAIL', 'light', 46, W / 2, 560, t, k + 0.2)
        else: fstamp(c, 'BANG!', W / 2, 560, t, kb + 0.35, 150, RED, rot=-6); flash(c, t, kb + 0.35, 0.3)
        src(c, PIB22, t, k); return
    if t < cu['e4']:
        k = cu['e3']; c.alpha_composite(view(DAY, x=200 + 60 * eio((t - k) / 3))); fogged(c, t, 120, 0.7)
        q = eo(prog(t, k + 0.3, 0.7))
        def lime(d, lay):
            x0 = 600 - 60 * eio((t - k) / 3)
            d.polygon([(x0, 1298), (x0 + 60 * q, 1298), (x0 + 60 * q + 30, 1362), (x0 + 30, 1362)], fill=(250, 250, 246, 255))
        overlay(c, lime)
        on_ground(c, sighting_board(300), 520 - 60 * eio((t - k) / 3), ground=1296)
        signal_at(c, 960 - 60 * eio((t - k) / 3), 'yellow', 480, alpha=0.5)
        near_fog(c, t, 0.4, 1300)
        pin(c, 'A LIME LINE ACROSS THE TRACK', 'light', 46, W / 2, 470, t, k + 0.2)
        pin(c, 'A SIGNAL IS COMING', 'gold', 54, W / 2, 580, t, k + 1.0)
        src(c, PIB22 + ': lime marking at the sighting board', t, k); return
    k = cu['e4']; c.alpha_composite(view(DAY, x=500)); fogged(c, t, 160); dim(c, 70, (60, 62, 70))
    paste(c, detonator_rail(520, 0.0), 300, 1130, rot=0)
    pin(c, 'JAMMU DIVISION, THIS MONTH', 'gold', 50, W / 2, 440, t, k + 0.1)
    pop_in(c, quote_card(('"Detonators will be placed', 'on tracks as an additional', 'warning system."'), 920, 50), W / 2, 700, t, k + 0.5)
    src(c, JAM, t, k)


def s_gps(c, t, cu):
    c.alpha_composite(view(DAY, x=420)); fogged(c, t, 150); dim(c, 150, (20, 24, 32))
    if t < cu['f4']:
        k2 = cu['f2']; k3 = cu['f3']
        if t < k3:
            d = 1.6 - 0.9 * clamp((t - k2) / 3.0) if t >= k2 else 1.6
            rows = (('SIGNAL', f'{d:.1f} km'), ('LEVEL CROSSING', f'{d + 0.8:.1f} km'), ('SIGNAL', f'{d + 1.9:.1f} km'))
            hot = False; spk = False
        else:
            m = max(500, int(700 - 200 * clamp((t - k3) / 1.0) + 0.5) // 10 * 10)
            rows = (('SIGNAL', f'{m} m'), ('LEVEL CROSSING', '1.5 km'), ('SIGNAL', '2.6 km')); hot = m <= 500; spk = hot and int(t * 4) % 2 == 0
        pop_in(c, fog_pass(460, rows, hot=hot, speaking=spk), W / 2, 880, t, cu['f1'] + 0.05)
        if t < k2: pin(c, 'THE GPS BOX', 'gold', 60, W / 2, 440, t, 0.2)
        elif t < k3:
            pin(c, 'FOG PASS', 'gold', 60, W / 2, 440, t, k2 + 0.05); pin(c, 'SIGNALS, CROSSINGS, SPEED LIMITS', 'light', 40, W / 2, 545, t, k2 + 1.0)
            pin(c, 'EXAMPLE SCREEN', 'dark', 30, W / 2, 1290, t, k2 + 0.3)
        else:
            pin(c, '~500 M BEFORE EACH: A VOICE', 'gold', 50, W / 2, 440, t, k3 + 0.8)
        src(c, PIB24, t, 0.3); return
    if t < cu['f5']:
        k = cu['f4']; pop_in(c, num_card('19,742', 'Fog Pass devices provided by Jan 2024'), W / 2, 700, t, k + 0.1, extra=hit_scale(t, k + 1.6, 0.3))
        paste(c, fog_pass(240), 220, 1080, rot=-6); paste(c, fog_pass(240), 860, 1080, rot=6)
        src(c, PIB24, t, k); return
    k = cu['f5']
    pin(c, 'TOP SPEED IN FOG', 'light', 50, W / 2, 440, t, k + 0.1)
    pop_in(c, speed_tile('60', 340, strike=t >= k + 2.4), 300, 760, t, k + 1.6)
    pop_in(c, speed_tile('75', 400), 780, 760, t, k + 2.5, extra=hit_scale(t, k + 3.1, 0.3))
    pin(c, 'WITH A FOG DEVICE', 'gold', 46, 780, 1010, t, k + 2.9)
    src(c, PIB22, t, k)


def s_why(c, t, cu):
    if t < cu['g2']:
        c.alpha_composite(view(DAY, x=160 + 30 * t)); fogged(c, t, 140); train_at(c, 360 + 10 * t, 620); near_fog(c, t, 0.7)
        slam(c, ('SO WHY DOES IT', 'STILL CRAWL?'), 150, ('STILL', 'CRAWL?'), W / 2, 560, t, cu['g1'] + 0.05); return
    if t < cu['g4']:
        c.alpha_composite(view(DAY, x=420)); fogged(c, t, 150); dim(c, 150, (20, 24, 32))
        k = cu['g2']; pop_in(c, fp_message(500), W / 2, 900, t, k + 0.05)
        pin(c, 'WHAT IT SAYS WHEN IT STARTS', 'light', 46, W / 2, 440, t, k + 0.2)
        if t >= cu['g3']:
            pin(c, 'ONLY AN AID', 'gold', 70, W / 2, 560, t, cu['g3'] + 0.05)
            fstamp(c, 'DRIVER STILL DECIDES', W / 2, 1300, t, cu['g3'] + 1.3, 64, RED, rot=-4)
        src(c, RDSO, t, k, y=1415 if t < cu['g3'] + 1.3 else 1440); return
    if t < cu['g5']:
        k = cu['g4']; c.alpha_composite(view(DAY, x=300)); fogged(c, t, 160, 0.95)
        train_at(c, 300 + 40 * eo(prog(t, k, 3.0)), 560); near_fog(c, t, 0.7)
        pop_in(c, speed_tile('75', 300), W / 2, 770, t, k + 0.05)
        pin(c, 'THE MOST, NOT THE TARGET', 'gold', 50, W / 2, 440, t, k + 0.4)
        pin(c, "CAN'T SEE? SLOWER", 'light', 50, W / 2, 550, t, k + 1.8)
        src(c, PIB22 + ': "not be more than 75 Kmph"', t, k); return
    k = cu['g5']; c.alpha_composite(view(DAY, x=300)); fogged(c, t, 170, 0.95)
    signal_at(c, 900, 'red', 520, alpha=0.12)
    train_at(c, 300 + 30 * t, 560); near_fog(c, t, 0.8)
    paste(c, fog_pass(300, (('SIGNAL', '500 m'), ('LEVEL CROSSING', '1.5 km'), ('SIGNAL', '2.6 km')), hot=True), W / 2, 700, rot=-4, alpha=eo(prog(t, k, 0.3)))
    pin(c, "ONE THING IT CAN'T TELL HIM", 'light', 50, W / 2, 430, t, k + 0.4)
    src(c, RDSO + ': "a non-vital and non-signal system"', t, k)


def s_end(c, t, cu):
    c.alpha_composite(view(DAY, x=300, zoom=1.0 + 0.02 * t)); fogged(c, t, 160, 0.95)
    kick = cu['h1']; k2 = kick + DURS['h1'] * 0.52
    sig_a = 0.15 if t < k2 else 0.15 + 0.85 * eo(prog(t, k2, 0.5))
    signal_at(c, 920, 'red', 470, alpha=sig_a)
    train_at(c, 260 + 12 * t, 560, beam_a=0.4); near_fog(c, t, 0.75)
    if t < k2:
        slam(c, ('IT KNOWS WHERE', 'THE SIGNAL IS.'), 140, ('WHERE',), W / 2, 560, t, kick + 0.05)
        return
    p2 = prog(t, k2, 0.35)
    paste(c, banner(('NOT IF', "IT'S RED."), 200, gold_words=('RED.',)), W / 2, 560, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    boom_t = kick + DURS['h1'] - 0.35
    if boom_t <= t < boom_t + 0.3:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, boom_t, 0.3))))))
    qb = prog(t, boom_t + 0.1, 0.35)
    if qb > 0:
        box = Image.new('RGBA', (940, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 939, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
        q = ptext('Know someone whose train is late this week?', 34, (255, 255, 255)); box.alpha_composite(q, (470 - q.width // 2, 30))
        q = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(q, (470 - q.width // 2, 98))
        paste(c, box, W / 2, 1375, alpha=eo(qb))


FN = {'hook': s_hook, 'today': s_today, 'y2010': s_y2010, 'signal': s_signal, 'old': s_old, 'gps': s_gps, 'why': s_why, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year=YEAR.get(name), sepia_amt=SEP.get(name, 0.0))
    k = T.line_at(gt)
    if k and k != 'h1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (0.5, 'tick'), (S_['a2'], 'stamp')]
    ev += [(S_['b1'] + 0.4 + k * 0.55, 'tick') for k in range(4)] + [(S_['b2'] + 0.2 + k * 0.53, 'tick') for k in range(3)] + [(S_['b2'] + 1.9, 'stamp')]
    ev += [(S_['c1'] + 0.2, 'tick'), (S_['c2'] + 0.1, 'tick'), (S_['c2'] + 1.4, 'tick'), (S_['c3'] + 0.05, 'tick')]
    ev += [(S_['c3b'] + DURS['c3b'] - 0.3, 'hit'), (S_['c4'] + 0.2, 'tick'), (S_['c4'] + 2.2, 'stamp'), (S_['c5'] + DURS['c5'] - 0.4, 'hit'), (S_['c6'] + 0.1, 'rise'), (S_['c6'] + 1.0, 'hit')]
    ev += [(S_['d1'] + 0.05, 'stamp'), (S_['d2'] + 0.05, 'tick'), (S_['d2'] + 0.8, 'hit'), (S_['d3'] + 0.1, 'tick'), (S_['d4'] + 0.1, 'whoosh')]
    ev += [(S_['e1'] + 0.05, 'stamp'), (S_['e2'] + 0.2, 'tick'), (S_['e2b'] + 0.35, 'boom'), (S_['e3'] + 0.2, 'tick'), (S_['e3'] + 1.0, 'tick'), (S_['e4'] + 0.5, 'tick')]
    ev += [(S_['f1'] + 0.05, 'hit'), (S_['f2'] + 0.05, 'tick'), (S_['f3'] + 1.0, 'tick'), (S_['f3'] + 1.25, 'tick'), (S_['f4'] + 0.1, 'rise'), (S_['f4'] + 1.6, 'hit')]
    ev += [(S_['f5'] + 1.6, 'tick'), (S_['f5'] + 2.4, 'stamp'), (S_['f5'] + 2.5, 'hit')]
    ev += [(S_['g1'] + 0.05, 'stamp'), (S_['g2'] + 0.05, 'tick'), (S_['g3'] + 0.05, 'hit'), (S_['g3'] + 1.3, 'stamp'), (S_['g4'] + 0.05, 'tick'), (S_['g4'] + 1.8, 'tick'), (S_['g5'] + 0.4, 'tick')]
    ev += [(S_['h1'] + 0.05, 'hit'), (S_['h1'] + DURS['h1'] * 0.52, 'hit'), (S_['h1'] + DURS['h1'] - 0.35, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=53, drop=S_['h1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(g) for g in sys.argv[3:]]; n = len(ts); cols = 6; cw, ch = 360, 640
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/{sys.argv[2]}.jpg', quality=88)
    elif mode == 'cues':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
        for name, s0, s1 in T.bounds:
            if only and name not in only: continue
            ts = []
            for k in dict(SCENES)[name]: a = T.start[k]; ts += [a + 0.5, a + DURS[k] * 0.6, a + DURS[k] - 0.05]
            n = len(ts); cols = 6; cw, ch = 360, 640; sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
            for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
            sh_.save(f'{D}/chk/cues_{name}.jpg', quality=85); print(name, flush=True)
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
