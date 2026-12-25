"""Ben Stokes, KKR captain (25 Dec 2026, 7 PM): KKR named him captain on 21 Dec, his first IPL captaincy. The rule that
makes a foreign captain costly (four overseas players in an XI), Eoin Morgan's 2021 (133 runs, KKR lost the final), three
foreign captains among 19 champions, why Stokes (no England duty, 24 wins in 44 Tests), and none since 2016.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/stokes'
LINES = json.load(open('/home/claude/tts/stokes.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['h1', 'h2', 'h3']), ('setup', ['a1', 'a2', 'a3', 'a4', 'a5']), ('rule', ['m1', 'm2', 'm3', 'm4', 'm5']),
          ('morgan', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']), ('titles', ['t1', 't2', 't3']), ('why', ['w1', 'w2', 'w3', 'w4', 'w5', 'w6']),
          ('end', ['k1', 'k2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a2': "At last week's auction in Goa, it paid ₹14 crore for him.", 'a4': "He's 35. His last IPL season was 2023.",
            'm2': 'An IPL team can field only 4 overseas players.', 'm3': 'The other 7 spots go to Indians.',
            'c1': 'Kolkata learned that in 2021.', 'c4': "Morgan's runs that season? 133.", 'c5': 'An average of 11.',
            't1': 'In 19 seasons, only 3 foreign captains have lifted the trophy.',
            'w4': 'Second, he has led before. 24 wins in 44 Tests for England.',
            'k1': 'The last foreign captain to win it? Warner, in 2016.'})

NIGHT = stadium_world(night=True, seed=47, screen='IPL 2027')
DAY = stadium_world(seed=41, screen='4 OVERSEAS')
OLD = stadium_world(night=True, seed=49, screen='FINAL')
PLAIN = stadium_world(seed=61)
HALL = auction_hall()
PUR = (78, 46, 138); BLR = (190, 40, 44); CSK = (236, 190, 40); BLUE = (40, 90, 170); GREY = (150, 150, 158)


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
def cbadge(w=150):
    """A captain's armband badge: a gold disc with a C."""
    p = Pen(w, w); p.ell([4, 4, w - 4, w - 4], GOLD, ol=(30, 24, 14), lw=6); p.ell([w * .14, w * .14, w * .86, w * .86], None, ol=(120, 86, 24), lw=3)
    im = p.img(); t = text_img('C', 'anton', int(w * 0.62), (30, 24, 14)); im.alpha_composite(t, (int(w / 2 - t.width / 2), int(w / 2 - t.height / 2)))
    return im


@functools.lru_cache(maxsize=16)
def team_card(name, sub, col=PUR, w=560):
    """A plain team card (no logo): colour band, a name and a line under it."""
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], col, ol=(20, 16, 24), lw=5, r=28); p.rect([4, 4, w - 4, 70], GOLD, ol=(20, 16, 24), lw=5, r=28)
    p.rect([4, 40, w - 4, 70], GOLD, lw=0, r=0); p.text(sub, w / 2, 40, 32, (30, 24, 14))
    im = p.img(); t = text_img(name, 'anton', 120, (255, 255, 255))
    if t.width > w - 60: t = t.resize((w - 60, int(t.height * (w - 60) / t.width)), Image.LANCZOS)
    im.alpha_composite(t, (int(w / 2 - t.width / 2), int(185 - t.height / 2))); return im


@functools.lru_cache(maxsize=16)
def scoreboard(team, score, sub, col, w=760):
    p = Pen(w, 190); p.rect([3, 3, w - 3, 187], (20, 22, 32, 240), ol=GOLD, lw=4, r=24); p.rect([3, 3, 40, 187], col, lw=0, r=0)
    im = p.img(); im.alpha_composite(ptext(team, 42, (230, 226, 214)), (70, 26))
    sc = text_img(score, 'anton', 120, GOLD); im.alpha_composite(sc, (w - sc.width - 40, int(95 - sc.height / 2)))
    im.alpha_composite(ptext(sub, 32, (200, 196, 186)), (70, 112)); return im


@functools.lru_cache(maxsize=64)
def year_tile(year, style='grey', sub='', w=176):
    """One IPL season: grey (an Indian captain won), gold (a foreign captain won), red (flagged)."""
    bg = {'grey': (236, 232, 224), 'gold': GOLD, 'red': (214, 64, 52), 'kkr': (236, 232, 224)}[style]
    fg = {'grey': (110, 104, 98), 'gold': (30, 24, 14), 'red': (255, 255, 255), 'kkr': PUR}[style]
    h = 120; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], bg, ol=PUR if style == 'kkr' else (60, 52, 46), lw=9 if style == 'kkr' else 4, r=16)
    p.text(year, w / 2, 48, 46, fg)
    if sub: p.text(sub, w / 2, 92, 24, fg)
    return p.img()

@functools.lru_cache(maxsize=8)
def num_card(big, small, w=860, col=GOLD):
    p = Pen(w, 300); p.rect([4, 4, w - 4, 296], (24, 26, 38), ol=col, lw=5, r=26)
    t = text_img(big, 'anton', 150 * 2, col); p.im.alpha_composite(t, (int(w - t.width / 2), int(2 * 128 - t.height / 2)))
    p.text(small, w / 2, 236, 40, WHITE); return p.img()


@functools.lru_cache(maxsize=8)
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


YEARS = list(range(2008, 2027))
FOREIGN = {2008: 'WARNE', 2009: 'GILCHRIST', 2016: 'WARNER'}
KKR = {2012: 'GAMBHIR', 2014: 'GAMBHIR', 2024: 'IYER'}
def year_grid(c, t, t0, gold_t=None, kkr_t=None, red_t=None, cy=620, step=0.05):
    """19 seasons in rows of 5. gold_t: when the three foreign-captain tiles turn gold; kkr_t: KKR's titles ringed;
    red_t: 2017-2026 turn red one by one."""
    for i, y in enumerate(YEARS):
        x = 540 + ((i % 5) - 2) * 196; yy = cy + (i // 5) * 140 - 210
        st, sub = 'grey', ''
        if gold_t is not None and y in FOREIGN and t >= gold_t + 0.45 * list(FOREIGN).index(y): st, sub = 'gold', FOREIGN[y]
        if kkr_t is not None and y in KKR and t >= kkr_t + 0.3 * list(KKR).index(y): st, sub = 'kkr', KKR[y]
        if red_t is not None and y > 2016 and t >= red_t + 0.12 * (y - 2017): st = 'red'
        q = prog(t, t0 + i * step, 0.3)
        if q > 0:
            sc = 0.6 + 0.4 * back(q)
            if st in ('gold', 'red') and gold_t is not None and y in FOREIGN: sc *= hit_scale(t, gold_t + 0.45 * list(FOREIGN).index(y))
            paste(c, year_tile(str(y), st, sub), x, yy, scale=sc, alpha=eo(q * 1.4))


def slots(c, t, t0, t7, tc, cy=840):
    """An XI as 11 shirts: 4 overseas (gold) in the top row, 7 Indian (blue) below; at tc one overseas shirt gets the C."""
    for i in range(4):
        q = prog(t, t0 + i * 0.12, 0.35)
        if q > 0:
            x = 540 + (i - 1.5) * 210; s = 1.0
            if i == 0 and t >= tc: s = 1 + 0.06 * math.sin(t * 6)
            paste(c, tshirt(GOLD, 190, mark=None), x, cy - 170, scale=(0.6 + 0.4 * back(q)) * s, alpha=eo(q * 1.4))
            if i == 0 and t >= tc: pop_in(c, cbadge(96), x + 58, cy - 210, t, tc, extra=hit_scale(t, tc + 0.35))
    for i in range(7):
        q = prog(t, t7 + i * 0.1, 0.35)
        if q > 0:
            x = 540 + (i - 3) * 140; paste(c, tshirt((60, 110, 200), 136, mark=None), x, cy + 110, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.4))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, x=210, zoom=1.0 + 0.05 * t / 7))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    on_ground(c, batter(470, shirt=PUR, skin=0), 250 + sh, dy=50 - abs(math.sin(t * 5)) * 8)
    paste(c, cbadge(170), 840 + sh, 1060, scale=hit_scale(t, 0.0) * (1 + 0.05 * math.sin(t * 6)), rot=8 * math.sin(t * 2))
    if t < cu['h3']:
        paste(c, banner(('KKR JUST', 'MADE STOKES', 'CAPTAIN.'), 150, gold_words=('STOKES', 'CAPTAIN')), W / 2 + sh, 560, scale=1 + 0.012 * math.sin(t * 5))
        if t >= cu['h2']: fstamp(c, 'NEVER CAPTAINED IN THE IPL', W / 2, 850, t, cu['h2'] + 0.35, 66, RED, rot=-5)
    else:
        dim(c, 90 * prog(t, cu['h3'], 0.3), (30, 22, 12))
        paste(c, banner(('KKR JUST', 'MADE STOKES', 'CAPTAIN.'), 150, gold_words=('STOKES', 'CAPTAIN')), W / 2, 420, scale=0.55)
        pin(c, 'NEVER CAPTAINED IN THE IPL', 'red', 44, W / 2, 610, t, cu['h3'] - 0.2)
        pop_in(c, banner(('WHY BET', 'ON HIM?'), 140, gold_words=('WHY',)), W / 2, 850, t, cu['h3'] + 0.1, extra=hit_scale(t, cu['h3'] + 0.6))
        pin(c, '3-TIME CHAMPIONS: 2012, 2014, 2024', 'light', 40, W / 2, 1230, t, cu['h3'] + 1.2)
    src_pill(c, 'Sources: Reuters via Khaleej Times; Outlook (21 Dec 2026)', alpha=eo(prog(t, cu['h2'], 0.3)), y=1395)


def s_setup(c, t, cu):
    if t < cu['a2']:
        c.alpha_composite(view(PLAIN, x=150 + 150 * eio(t / 4), zoom=1.03)); dim(c, 110)
        pop_in(c, calendar_page('DEC', '21', 460), W / 2, 700, t, 0.15, extra=hit_scale(t, 0.6))
        pin(c, 'MONDAY: IT\'S OFFICIAL', 'gold', 56, W / 2, 1080, t, cu['a1'] + 2.0)
        src_pill(c, 'Source: Reuters via Khaleej Times (21 Dec 2026)', alpha=eo(prog(t, 0.5, 0.3)), y=1395); return
    c.alpha_composite(view(HALL, x=210, zoom=1.0 + 0.03 * eio((t - cu['a2']) / 8)))
    if t < cu['a4']:
        bid = t >= cu['a3']
        paste(c, led('₹14 CRORE', 'BEN STOKES  ·  GOA AUCTION', 820, 390, 170), W / 2, 555, alpha=eo(prog(t, cu['a2'] + 1.6, 0.3)))
        if t < cu['a2'] + 1.6: paste(c, led('SOLD?', 'BEN STOKES', 820, 390, 170, col=(236, 236, 240)), W / 2, 555)
        for k, (nm, col, x) in enumerate((('KOLKATA', PUR, 290), ('BENGALURU', BLR, 790))):
            out = k == 1 and t >= cu['a3'] + 1.3
            ppl, tab = team_table(nm, col, 420, grey=out)
            on_ground(c, ppl, x, dy=-120)
            up = bid and not out and (int((t - cu['a3']) / 0.32) % 2 == k)
            if up or (k == 0 and t >= cu['a3'] + 1.3) or (k == 0 and t < cu['a3'] and t >= cu['a2'] + 1.3):
                paste(c, paddle('BID', 150, col), x + 90, 1000 - 30 * math.sin(t * 9))
            on_ground(c, tab, x, dy=0)
        if t >= cu['a2'] + 1.65: fstamp(c, 'SOLD TO KOLKATA', W / 2, 860, t, cu['a2'] + 1.65 if t < cu['a3'] else cu['a3'] + 1.4, 70, PUR, rot=-5)
        src_pill(c, 'Source: Outlook (21 Dec 2026): "a fierce bidding war" with Bengaluru', alpha=eo(prog(t, cu['a2'] + 0.5, 0.3)), y=1395)
    else:
        dim(c, 150, (250, 246, 236))
        on_ground(c, batter(440, shirt=PUR, skin=0), 280, dy=20)
        if t < cu['a5']:
            pop_in(c, card_text(('AGE 35',), 460, 140), 760, 640, t, cu['a4'] + 0.2, extra=hit_scale(t, cu['a4'] + 0.6))
            pop_in(c, card_text(('LAST IPL', 'SEASON: 2023'), 460, 84), 760, 960, t, cu['a4'] + 1.7, extra=hit_scale(t, cu['a4'] + 2.9))
            src_pill(c, 'Sources: Outlook; Khaleej Times (21 Dec 2026)', alpha=eo(prog(t, cu['a4'], 0.3)), y=1395)
        else:
            pop_in(c, card_text(('NEEDS A FIX',), 480, 96), 760, 560, t, cu['a5'] + 0.2)
            pop_in(c, year_tile('2025', 'red', 'NO PLAYOFFS', 220), 650, 800, t, cu['a5'] + 1.6, extra=hit_scale(t, cu['a5'] + 1.9))
            pop_in(c, year_tile('2026', 'red', 'NO PLAYOFFS', 220), 880, 800, t, cu['a5'] + 2.2, extra=hit_scale(t, cu['a5'] + 2.5))
            src_pill(c, 'Source: Reuters via Khaleej Times (21 Dec 2026)', alpha=eo(prog(t, cu['a5'], 0.3)), y=1395)


def s_rule(c, t, cu):
    c.alpha_composite(view(DAY, x=120 + 200 * eio(t / 14), zoom=1.02)); dim(c, 140, (250, 246, 236))
    if t < cu['m2']:
        pop_in(c, banner(('THE CATCH',), 150, gold_words=('CATCH',)), W / 2, 760, t, cu['m1'] + 0.3, extra=hit_scale(t, cu['m1'] + 1.4))
        paste(c, cbadge(150), W / 2, 1000, scale=eo(prog(t, cu['m1'] + 1.0, 0.4)) * (1 + 0.05 * math.sin(t * 6)))
        return
    pin(c, 'ONE IPL PLAYING XI', 'light', 48, W / 2, 360, t, cu['m2'])
    slots(c, t, cu['m2'] + 0.9, cu['m3'] + 0.2, cu['m4'] + 0.5)
    pin(c, 'OVERSEAS: 4 AT MOST', 'gold', 50, W / 2, 440, t, cu['m2'] + 1.8)
    pin(c, 'INDIAN: 7', 'dark', 48, W / 2, 1060, t, cu['m3'] + 0.9)
    if t >= cu['m4']: pin(c, 'THE CAPTAIN TAKES ONE', 'red', 50, W / 2, 1150, t, cu['m4'] + 0.9)
    if t >= cu['m5']:
        fstamp(c, 'EVERY MATCH', W / 2, 1255, t, cu['m5'] + 0.1, 90, RED, rot=-4)
        pin(c, 'EVEN OUT OF FORM', 'dark', 40, W / 2, 1335, t, cu['m5'] + 1.0)
    src_pill(c, 'IPL limit: four overseas players in an XI (ESPNcricinfo)', alpha=eo(prog(t, cu['m2'], 0.3)), y=1395)


def s_morgan(c, t, cu):
    c.alpha_composite(view(OLD, x=300 - 160 * eio(t / 16), zoom=1.03))
    if t < cu['c2']:
        pop_in(c, card_text(('2021',), 460, 200), W / 2, 720, t, 0.2, extra=hit_scale(t, 0.8))
        pin(c, 'THE FINAL: DUBAI', 'light', 44, W / 2, 940, t, 1.0)
        return
    dim(c, 50, (250, 246, 236))
    on_ground(c, batter(440, shirt=PUR, skin=0, raise_=0), 260, dy=40)
    paste(c, cbadge(90), 330, 930, alpha=eo(prog(t, cu['c2'] + 0.4, 0.3)))
    if t < cu['c4']:
        pop_in(c, card_text(('EOIN MORGAN',), 560, 90, 'KKR captain, 2021'), 700, 560, t, cu['c2'] + 0.2)
        pin(c, 'LED ENGLAND TO A WORLD CUP', 'gold', 36, 700, 730, t, cu['c2'] + 1.8)
        if t >= cu['c3']: pop_in(c, banner(('KKR IN', 'THE FINAL'), 120, gold_words=('FINAL',)), 700, 960, t, cu['c3'] + 0.1, extra=hit_scale(t, cu['c3'] + 0.5))
        src_pill(c, 'Sources: Wikipedia, 2021 KKR season; ESPNcricinfo', alpha=eo(prog(t, cu['c2'], 0.3)), y=1395)
    elif t < cu['c6']:
        pop_in(c, scoreboard('MORGAN, IPL 2021', '133', 'runs in 16 innings', PUR, w=820), W / 2, 560, t, cu['c4'] + 0.2, extra=hit_scale(t, cu['c4'] + 1.9))
        if t >= cu['c5']: pop_in(c, card_text(('AVERAGE: 11',), 520, 110), 700, 820, t, cu['c5'] + 0.1, extra=hit_scale(t, cu['c5'] + 0.6))
        src_pill(c, 'Source: ESPNcricinfo via Wikipedia (133 runs, average 11.08)', alpha=eo(prog(t, cu['c4'], 0.3)), y=1395)
    else:
        pop_in(c, scoreboard('IPL 2021 FINAL', 'CSK WON', 'beat KKR', CSK, w=820), W / 2, 560, t, cu['c6'] + 0.1)
        fstamp(c, 'KKR: RUNNERS-UP', 700, 820, t, cu['c6'] + 0.6, 72, RED, rot=-5)
        src_pill(c, 'Source: Wikipedia, 2021 KKR season', alpha=eo(prog(t, cu['c6'], 0.3)), y=1395)


def s_titles(c, t, cu):
    c.alpha_composite(view(PLAIN, x=210, zoom=1.02 + 0.02 * t / 12)); dim(c, 150, (250, 246, 236))
    pin(c, 'IPL CHAMPIONS, 2008 TO 2026', 'light', 46, W / 2, 330, t, 0.2)
    year_grid(c, t, 0.5, gold_t=cu['t2'] + 0.05, kkr_t=cu['t3'] + 1.3, cy=660)
    if t < cu['t3']:
        pin(c, 'GOLD = FOREIGN CAPTAIN', 'gold', 44, W / 2, 1150, t, cu['t1'] + 2.2)
        if t >= cu['t2']: pop_in(c, banner(('JUST 3',), 120, gold_words=('3',)), W / 2, 1290, t, cu['t2'] + 1.6)
        src_pill(c, 'Sources: CricTracker; Sportskeeda; Outlook (RCB, 2026)', alpha=eo(prog(t, 0.5, 0.3)), y=1395)
    else:
        pin(c, "KOLKATA'S THREE TITLES", 'dark', 46, W / 2, 1150, t, cu['t3'] + 0.3)
        pin(c, 'ALL INDIAN CAPTAINS', 'red', 50, W / 2, 1270, t, cu['t3'] + 2.2)
        src_pill(c, 'Sources: Sportskeeda; CricTracker (Gambhir 2012, 2014; Iyer 2024)', alpha=eo(prog(t, cu['t3'], 0.3)), y=1395)


def s_why(c, t, cu):
    c.alpha_composite(view(NIGHT, x=120 + 200 * eio(t / 20), zoom=1.03))
    if t < cu['w2']:
        dim(c, 60, (30, 22, 12))
        on_ground(c, batter(470, shirt=PUR, skin=0), 260, dy=50)
        pop_in(c, banner(('SO WHY', 'STOKES?'), 150, gold_words=('STOKES',)), 650, 700, t, 0.1, extra=hit_scale(t, 0.5)); return
    dim(c, 130, (250, 246, 236))
    if t < cu['w4']:
        pop_in(c, card_text(('1. HE\'S FREE',), 600, 110), W / 2, 470, t, cu['w2'] + 0.1)
        pin(c, 'QUIT INTERNATIONAL CRICKET, 2026', 'gold', 42, W / 2, 620, t, cu['w2'] + 1.3)
        if t >= cu['w3']:
            q = prog(t, cu['w3'] + 0.1, 1.6); paste(c, jet(420, tail=(200, 40, 44)), 300 + 500 * q, 900 - 200 * q, alpha=eo(prog(t, cu['w3'], 0.3)) * (1 - prog(t, cu['w3'] + 1.2, 0.3)))
            if t >= cu['w3'] + 0.9: fstamp(c, 'NO EARLY EXIT', W / 2, 870, t, cu['w3'] + 0.9, 90, RED, rot=-5)
            pin(c, 'AVAILABLE ALL SEASON, FROM 27 MARCH', 'dark', 40, W / 2, 1100, t, cu['w3'] + 1.6)
        src_pill(c, 'Sources: Al Jazeera (22 Dec 2026); Outlook (21 Dec 2026)', alpha=eo(prog(t, cu['w2'], 0.3)), y=1395)
    elif t < cu['w5']:
        pop_in(c, card_text(('2. HE HAS LED',), 600, 110), W / 2, 470, t, cu['w4'] + 0.1)
        pop_in(c, num_card('24 WINS', 'IN 44 TESTS AS ENGLAND CAPTAIN', 860), W / 2, 800, t, cu['w4'] + 1.7, extra=hit_scale(t, cu['w4'] + 2.4))
        src_pill(c, 'Source: Outlook (21 Dec 2026)', alpha=eo(prog(t, cu['w4'], 0.3)), y=1395)
    elif t < cu['w6']:
        pop_in(c, quote_card(('"His experience, competitive spirit', 'and ability to inspire...', 'make him a great fit for KKR"'), 900, 46), W / 2, 680, t, cu['w5'] + 0.1)
        pin(c, 'VENKY MYSORE, CEO, KNIGHT RIDERS SPORTS', 'dark', 34, W / 2, 900, t, cu['w5'] + 0.8)
        src_pill(c, 'Source: AFP via Al Jazeera (22 Dec 2026)', alpha=eo(prog(t, cu['w5'], 0.3)), y=1395)
    else:
        pop_in(c, trophy(260, label='4TH?'), W / 2, 640, t, cu['w6'] + 0.1, extra=hit_scale(t, cu['w6'] + 1.2))
        pop_in(c, quote_card(('"Hopefully, together, we can bring', 'that fourth trophy to Kolkata."'), 900, 44), W / 2, 1020, t, cu['w6'] + 0.4)
        pin(c, 'BEN STOKES', 'dark', 36, W / 2, 1210, t, cu['w6'] + 0.9)
        src_pill(c, 'Source: AFP via Al Jazeera (22 Dec 2026)', alpha=eo(prog(t, cu['w6'], 0.3)), y=1395)


def s_end(c, t, cu):
    k0 = cu['k2']
    if t < k0 - 0.1:
        c.alpha_composite(view(PLAIN, x=210, zoom=1.03)); dim(c, 150, (250, 246, 236))
        pin(c, 'IPL CHAMPIONS, 2008 TO 2026', 'light', 46, W / 2, 330, t, 0.0, dur=0.01)
        year_grid(c, t, -5, gold_t=-5, red_t=cu['k1'] + 2.0, cy=660)
        pop_in(c, banner(('WARNER, 2016',), 110, gold_words=('2016',)), W / 2, 1200, t, cu['k1'] + 1.9)
        src_pill(c, 'Sources: Sportskeeda; Outlook (2026 final)', alpha=1, y=1395)
        return
    c.alpha_composite(view(NIGHT, x=210, zoom=1.04)); dim(c, 70, (20, 22, 32))
    on_ground(c, batter(380, shirt=PUR, skin=0), 180, dy=40, alpha=0.9)
    p1 = prog(t, k0, 0.3); p3 = prog(t, k0 + 1.45, 0.25); sh = eio(prog(t, k0 + 1.3, 0.3))
    paste(c, banner(('10 IPLS SINCE.',), 200, gold_words=('10',)), W / 2, 720 - 330 * sh, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.45 * sh), alpha=eo(p1 * 1.4))
    if p3 > 0: paste(c, banner(('NOT ONE', 'FOREIGN CAPTAIN', 'HAS WON.'), 150, gold_words=('NOT', 'ONE', 'WON')), W / 2, 830, scale=1.6 - 0.6 * eo(p3), alpha=eo(p3 * 1.5))
    flash(c, t, k0 + 3.0)
    qb = prog(t, k0 + 2.6, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext("Know a KKR fan who'd argue?", 46, (255, 255, 255)), (40, 24))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98)); paste(c, box, W / 2, 1290, alpha=eo(qb))


FN = {'hook': s_hook, 'setup': s_setup, 'rule': s_rule, 'morgan': s_morgan, 'titles': s_titles, 'why': s_why, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = {'morgan': '2021', 'setup': '2026'}.get(name); sep = 0.45 if name == 'morgan' else 0.0
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep)
    k = T.line_at(gt)
    if k and k != 'k2': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('h2', (0.35, 'stamp')); add('h3', (0.6, 'hit'))
    add('a1', (0.6, 'hit'), (2.0, 'tick')); add('a2', (1.65, 'stamp')); add('a3', *[(k * 0.32, 'tick') for k in range(4)], (1.4, 'stamp'))
    add('a4', (0.6, 'hit'), (2.9, 'hit')); add('a5', (1.9, 'hit'), (2.5, 'hit'))
    add('m1', (1.4, 'hit')); add('m2', *[(0.9 + k * 0.12, 'tick') for k in range(4)], (1.8, 'tick')); add('m3', *[(0.2 + k * 0.1, 'tick') for k in range(7)])
    add('m4', (0.85, 'hit')); add('m5', (0.1, 'stamp'))
    add('c1', (0.8, 'hit')); add('c2', (0.2, 'tick'), (1.8, 'tick')); add('c3', (0.5, 'hit')); add('c4', (1.9, 'hit')); add('c5', (0.6, 'hit')); add('c6', (0.6, 'stamp'))
    add('t1', (0.3, 'rise')); add('t2', (0.05, 'hit'), (0.5, 'hit'), (0.95, 'hit')); add('t3', (1.3, 'tick'), (1.6, 'tick'), (1.9, 'tick'), (2.2, 'hit'))
    add('w1', (0.5, 'hit')); add('w2', (0.1, 'tick'), (1.3, 'tick')); add('w3', (0.1, 'whoosh'), (0.9, 'stamp')); add('w4', (0.1, 'tick'), (2.4, 'hit'))
    add('w5', (0.1, 'tick')); add('w6', (1.2, 'hit'))
    add('k1', (1.9, 'tick'), *[(2.0 + k * 0.12, 'tick') for k in range(10)]); add('k2', (0, 'hit'), (1.45, 'hit'), (3.0, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=91, drop=S_['k2'] - 0.4)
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
