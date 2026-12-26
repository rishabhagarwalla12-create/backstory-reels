"""Koneru Humpy at the World Rapid (26 Dec 2026, 1:30 PM): she finished last in two straight tournaments in 2024, thought
of quitting, then won the world rapid title in New York at 37. Her story (GM at 15 in 2002, a break after her daughter's
birth in 2017, the 2019 Moscow Armageddon), and why rapid suits a comeback; today round 1 in Istanbul, seeded 7th.
Kicker: both titles, she went in hoping only for the top three.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _star, _c

D = '/home/claude/humpy'
LINES = json.load(open('/home/claude/tts/humpy.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['hook1', 'hook2', 'loop']), ('gm', ['gm1', 'gm2', 'gm3']), ('baby', ['baby1', 'baby2']),
          ('rapid', ['rap1', 'rap2', 'rap3', 'rap4', 'rap5']), ('moscow', ['mos1', 'mos2', 'mos3', 'mos4']),
          ('slump', ['slump1', 'slump2', 'slump3']), ('ny', ['ny1', 'ny2', 'ny3', 'ny4', 'ny5']),
          ('ist', ['ist1', 'ist2']), ('end', ['ist3', 'kick'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'gm1': '2002. Humpy is 15.', 'baby1': 'Then, in 2017, her daughter is born.',
            'rap1': 'December 2019. Moscow. The World Rapid Championship.',
            'rap2': 'Rapid means 15 minutes on your clock for the whole game.', 'rap3': 'Plus 10 seconds a move.',
            'rap5': "Humpy's hope? Top 3.", 'mos1': 'After 12 rounds, three women are tied on 9 points.',
            'mos4': 'Humpy wins. World champion, and the mother of a 2-year-old.',
            'slump1': 'But then, 2024. Nothing works.', 'ny4': '11 rounds later: 8½ points.', 'ny5': 'World champion again. At 37.',
            'ist1': 'Now, Istanbul. 155 women. 11 rounds in 3 days.', 'ist2': 'Humpy is seeded 7th. Her old rival, Lei Tingjie, 3rd.',
            'ist3': 'And her goal in New York? Top 3. Same as Moscow.'})

HALL, NIGHT = hall(False), hall(True)
BT = 776
IND = (255, 153, 51); CHN = (222, 41, 16); GREY = (150, 150, 158); GREEN = (46, 150, 84)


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


# ------------------------------------------------------------------ new props (copied into scene.py after this reel)
@functools.lru_cache(maxsize=16)
def flag2(country='china', w=150):
    """'china' (red, one big and four small gold stars) and 'turkey' (red, white crescent and star); else scene.flag()."""
    if country not in ('china', 'turkey'): return flag(country, w)
    h = int(w * 0.66); p = Pen(w, h); p.rect([2, 2, w - 2, h - 2], (222, 41, 16) if country == 'china' else (227, 10, 23), ol=None)
    if country == 'china':
        _star(p, w * 0.17, h * 0.27, h * 0.15, (255, 222, 0))
        for (x, y) in ((0.33, 0.1), (0.4, 0.2), (0.4, 0.35), (0.33, 0.45)): _star(p, w * x, h * y, h * 0.05, (255, 222, 0))
    else:
        r = h * 0.25; cx = w * 0.4; cy = h / 2
        p.ell([cx - r, cy - r, cx + r, cy + r], (255, 255, 255), ol=None)
        r2 = r * 0.8; p.ell([cx - r2 + r * 0.25, cy - r2, cx + r2 + r * 0.25, cy + r2], (227, 10, 23), ol=None)
        _star(p, w * 0.6, cy, h * 0.11, (255, 255, 255))
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


@functools.lru_cache(maxsize=32)
def standings(title, rows, hot=-1, w=820, hot_col=(196, 52, 44), pts_title='PTS'):
    """A tournament table card: rows = ((rank, name, points), ...); row `hot` is highlighted in hot_col.
    A name of '' draws a grey bar (another player, not named)."""
    rh = 74; h = 120 + rh * len(rows) + 24; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    p.rect([3, 3, w - 3, 100], (30, 34, 52), ol=None, r=24); p.rect([3, 60, w - 3, 100], (30, 34, 52), ol=None)
    p.text(title, w / 2 - 50, 52, 40, WHITE); p.text(pts_title, w - 90, 52, 30, GOLD)
    for i, (rk, nm, pt) in enumerate(rows):
        y = 112 + i * rh
        if i == hot: p.rect([16, y, w - 16, y + rh - 8], hot_col, ol=None, r=14)
        col = WHITE if i == hot else INK
        p.text(str(rk), 60, y + rh / 2 - 4, 34, col)
        if nm: p.text(nm, w / 2 - 40, y + rh / 2 - 4, 36, col)
        else: p.rect([150, y + 24, w - 230, y + rh - 32], (214, 210, 200), ol=None, r=10)
        p.text(str(pt), w - 90, y + rh / 2 - 4, 36, col)
    return p.img()


@functools.lru_cache(maxsize=8)
def podium(w=560, hot=3, col=(232, 184, 64)):
    """A three-step podium (2-1-3 from left); step `hot` glows gold, the others grey."""
    h = int(w * 0.62); p = Pen(w, h); sw = w / 3
    for k, (place, hh) in enumerate(((2, 0.62), (1, 0.85), (3, 0.45))):
        x0 = k * sw + 6; y0 = h * (1 - hh)
        p.rect([x0, y0, x0 + sw - 12, h - 4], col if place == hot else (196, 192, 184), lw=4, r=10)
        p.text(str(place), x0 + sw / 2 - 6, y0 + 60 * w / 560, int(70 * w / 560), WHITE if place == hot else (120, 116, 110))
    return p.img()


@functools.lru_cache(maxsize=4)
def baby_bundle(w=150):
    """A baby wrapped in a pink blanket, seen from the side (generic)."""
    h = int(w * 0.7); p = Pen(w, h)
    p.ell([4, h * 0.25, w * 0.8, h - 4], (246, 186, 196), lw=4)
    p.ell([w * 0.58, h * 0.08, w - 4, h * 0.72], SKIN[1], lw=4)
    p.arc([w * 0.66, h * 0.3, w * 0.86, h * 0.5], 20, 160, INK, 3)
    p.d.chord([(w * 0.58) * S, (h * 0.06) * S, (w - 4) * S, (h * 0.5) * S], 180, 360, fill=_c((246, 186, 196)))
    return p.img()


def quote(lines, who, w=860, size=48):
    n = len(lines); h = 70 + n * (size + 22) + 60; card = Pen(w, h); card.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = card.img()
    for k, l in enumerate(lines):
        tx = ptext(l, size, INK); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), 34 + k * (size + 22)))
    ty = ptext(who, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 62))
    return im


def numcard(big, sub, w=620):
    card = Pen(w, 300); card.rect([3, 3, w - 3, 297], (20, 22, 32, 240), ol=GOLD, lw=5, r=28); im = card.img()
    b = text_img(big, 'anton', 150, GOLD); im.alpha_composite(b, (int(w / 2 - b.width / 2), 20))
    s = ptext(sub, 36, WHITE); im.alpha_composite(s, (int(w / 2 - s.width / 2), 230)); return im


def tile(lab, col, w=86):
    p = Pen(w, w); p.rect([3, 3, w - 3, w - 3], col, ol=(12, 12, 16), lw=3, r=14); p.text(lab, w / 2, w / 2 - 3, int(w * 0.48), WHITE); return p.img()


def board(c, pieces, bt=BT):
    paste(c, chess_board(), 540, bt + 180)
    for kind, side, f, r in pieces:
        x, y, sc = board_xy(540, bt, f, r); on_ground(c, chess_piece(kind, side, 150), x, ground=y, scale=sc)


@functools.lru_cache(maxsize=1)
def banner_hall(label='WORLD RAPID · MOSCOW'):
    c = HALL.copy(); p = Pen(W, H); p.rect([230, 252, 1060, 324], NAVY, ol=GOLD, lw=4, r=14); c.alpha_composite(p.img())
    tx = ptext(label, 40, (255, 255, 255)); c.alpha_composite(tx, (int(645 - tx.width / 2), int(288 - tx.height / 2))); return c


@functools.lru_cache(maxsize=4)
def city(seed=8, top=(150, 196, 228), bot=(240, 232, 214)):
    c = sky(1400, H, top, bot).copy()
    for i in range(3): c.alpha_composite(cloud(240, i + seed), (100 + i * 450, 330 + (i % 2) * 90))
    c.alpha_composite(skyline(1400, 620, seed), (0, 1080 - 620))
    p = Pen(1400, 900); p.rect([-10, 0, 1410, 40], (200, 190, 170), lw=3); p.rect([-10, 40, 1410, 900], (214, 200, 176), ol=None)
    c.alpha_composite(p.img(), (0, 1080)); return c


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.0 + 0.05 * t / 8))
    board(c, [('king', 'b', 4, 6), ('rook', 'b', 1, 6), ('pawn', 'b', 5, 5), ('pawn', 'w', 2, 2), ('knight', 'w', 6, 1)])
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    t2 = cu['hook2']; up = eio(prog(t, t2 - 0.1, 0.5))
    q = chess_piece('queen', 'w', 330)
    rot = (-72 + 4 * math.sin(t * 5)) * (1 - up)
    paste(c, q, 560 + sh + 60 * (1 - up), 1135 - q.height / 2 + 70 * (1 - up), rot=rot)
    paste(c, flag('india', 120), 860, 900, rot=-6)
    if t < t2:
        paste(c, pill('KONERU HUMPY · 2024', 'light', 40), W / 2, 315)
        paste(c, banner(('LAST.', 'TWICE.'), 170, gold_words=('TWICE.',)), W / 2 + sh, 640)
    else:
        q2 = prog(t, t2, 0.3)
        paste(c, banner(('THEN, WORLD', 'CHAMPION.'), 140, gold_words=('CHAMPION.',)), W / 2, 520, scale=1.35 - 0.35 * eo(q2), alpha=eo(q2 * 1.5))
        cq = eo(prog(t, t2 + 0.3, 0.5)); paste(c, crown(170), 560, 760 + 120 * cq, alpha=cq)
        flash(c, t, t2)
    pin(c, 'Today: title No. 3? So how?', 'red', 46, W / 2, 1250, t, cu['loop'] + 0.2)


def s_gm(c, t, cu):
    c.alpha_composite(view(HALL, zoom=1.02 + 0.02 * t / 8))
    board(c, [('king', 'w', 4, 0), ('queen', 'w', 3, 0), ('king', 'b', 4, 7), ('pawn', 'b', 3, 5), ('pawn', 'w', 4, 3)], bt=900)
    on_ground(c, person('woman', (60, 110, 180), skin=1, h=440), 880, ground=1300 + walk_y(t, 0.6, 3))
    pin(c, 'AGE 15', 'gold', 56, 880, 760, t, cu['gm1'] + 1.0)
    if t >= cu['gm2']:
        q = prog(t, cu['gm2'] + 0.4, 0.4)
        paste(c, medal(230, 'GM', IND), 380, 560, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['gm2'] + 1.2), alpha=eo(q))
        pin(c, "INDIA'S 1ST WOMAN GRANDMASTER", 'dark', 40, W / 2, 360, t, cu['gm2'] + 0.6)
    if t >= cu['gm3']:
        pin(c, 'YOUNGEST WOMAN GM EVER (THEN)', 'gold', 44, W / 2, 1180, t, cu['gm3'] + 0.3)
        pin(c, '15 years, 1 month, 27 days', 'light', 36, W / 2, 1270, t, cu['gm3'] + 1.2)
    src_pill(c, 'Source: Wikipedia (Koneru Humpy); ChessBase, 31 May 2002', alpha=eo(prog(t, cu['gm2'], 0.3)), y=1400)


def s_baby(c, t, cu):
    c.alpha_composite(view(living_room(), x=200 + 120 * eio(t / 7)))
    on_ground(c, person('woman', (200, 70, 110), skin=1, h=520), 420, ground=1440)
    pop_in(c, baby_bundle(170), 500, 1110, t, cu['baby1'] + 1.4)
    # the chess board on a side table fades as she steps away
    fa = 1 - 0.6 * eo(prog(t, cu['baby2'], 1.2))
    paste(c, chess_board(300, 110), 840, 1150, alpha=fa)
    for k_, s_, x in (('king', 'w', 800), ('queen', 'b', 880)): on_ground(c, chess_piece(k_, s_, 80), x, ground=1150, alpha=fa)
    yr = 2017 + min(2, int(max(0, t - cu['baby2'] - 0.6) / 0.9))
    q = prog(t, 0.1, 0.4)
    paste(c, calendar_page('', str(yr), 300, (196, 52, 44)), 790, 560, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=3)
    pin(c, '2 YEARS AWAY', 'gold', 50, 790, 830, t, cu['baby2'] + 1.6)
    src_pill(c, 'Source: Wikipedia (daughter born 2017; "two-year maternity sabbatical")', alpha=eo(prog(t, cu['baby1'] + 1, 0.3)), y=1400)


def clock_str(sec): sec = max(0, sec); return f'{int(sec // 60)}:{int(sec % 60):02d}'


def s_rapid(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.0 + 0.03 * t / 14))
    if t < cu['rap2']:
        pin(c, 'Moscow · December 2019', 'light', 40, W / 2, 400, t, 0.3)
        q = prog(t, cu['rap1'] + 2.0, 0.4)
        paste(c, trophy(230, label='WORLD RAPID'), W / 2, 760, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        src_pill(c, 'Source: FIDE, 29 Dec 2019', alpha=eo(prog(t, 0.5, 0.3)), y=1400)
        return
    if t < cu['rap5']:
        # her clock runs down; at rap4 it hits zero
        run = max(0, t - cu['rap2'] - 0.6)
        left = 900 - run * 60 if t < cu['rap4'] else max(0, 900 - (cu['rap4'] - cu['rap2'] - 0.6) * 60 - (t - cu['rap4']) * 400)
        q = prog(t, cu['rap2'], 0.4)
        paste(c, chess_clock(560, clock_str(left), '15:00', 'l'), W / 2, 620, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, '15 MINUTES · WHOLE GAME', 'dark', 42, W / 2, 360, t, cu['rap2'] + 1.0)
        if t >= cu['rap3']: pin(c, '+10 SECONDS A MOVE', 'gold', 46, W / 2, 900, t, cu['rap3'] + 0.2)
        if t >= cu['rap4']:
            board(c, [('king', 'w', 6, 1), ('queen', 'w', 3, 5), ('rook', 'w', 0, 6), ('king', 'b', 6, 7), ('pawn', 'b', 5, 6)], bt=1010)
            pin(c, 'WINNING POSITION', 'light', 36, W / 2, 1040, t, cu['rap4'] + 0.2)
            stamp(c, "TIME'S UP", W / 2, 640, t, cu['rap4'] + 1.3, 96, RED)
        src_pill(c, 'Source: FIDE regulations; chess.com (15 min + 10 s)', alpha=eo(prog(t, cu['rap2'] + 0.5, 0.3)), y=1400)
    else:
        pop_in(c, podium(560), W / 2, 980, t, cu['rap5'] + 0.2)
        pin(c, 'HER HOPE: TOP 3', 'gold', 54, W / 2, 380, t, cu['rap5'] + 0.6)
        pop_in(c, quote(('"My hope was to reach', 'the top three."'), '– Humpy, Moscow 2019'), W / 2, 600, t, cu['rap5'] + 1.0)
        src_pill(c, 'Source: FIDE, 29 Dec 2019', alpha=1, y=1400)


def s_moscow(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.04)); dim(c, 110)
    if t < cu['mos2']:
        rows = (('=1', 'LEI TINGJIE', 9), ('=1', 'KONERU HUMPY', 9), ('=1', 'EKATERINA ATALIK', 9), (4, '', '8½'))
        pop_in(c, standings('AFTER 12 ROUNDS', rows, 1, hot_col=IND), W / 2, 760, t, 0.1)
        pin(c, '3-WAY TIE', 'gold', 50, W / 2, 400, t, cu['mos1'] + 1.8)
    elif t < cu['mos3']:
        pin(c, 'PLAYOFF · 2 QUICK GAMES', 'dark', 42, W / 2, 360, t, cu['mos2'])
        for i, (fl, nm, x) in enumerate((('india', 'HUMPY', 300), ('china', 'LEI', 780))):
            pop_in(c, flag2(fl, 190), x, 560, t, cu['mos2'] + 0.3 + i * 0.5)
            pin(c, nm, 'light', 44, x, 700, t, cu['mos2'] + 0.4 + i * 0.5)
        for g in range(2):
            pop_in(c, tile(('L', 'W')[g], (RED, GREEN)[g], 120), 440 + g * 200, 900, t, cu['mos2'] + 2.2 + g * 0.5)
        pin(c, '1 – 1', 'gold', 60, W / 2, 1080, t, cu['mos2'] + 3.2)
    elif t < cu['mos4']:
        sh = math.sin(t * 28) * 6 * (1 - prog(t, cu['mos3'] + 0.3, 0.6))
        board(c, [('king', 'w', 3, 2), ('king', 'b', 4, 5), ('queen', 'w', 2, 3), ('queen', 'b', 5, 4)], bt=700 + int(sh))
        stamp(c, 'ARMAGEDDON', W / 2, 520, t, cu['mos3'] + 0.5, 96, RED)
        pin(c, 'ONE GAME · SUDDEN DEATH', 'dark', 42, W / 2, 1110, t, cu['mos3'] + 1.6)
    else:
        q = prog(t, cu['mos4'] + 0.2, 0.4)
        paste(c, medal(260, '1', IND, glow=0.6), W / 2, 640, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['mos4'] + 0.9), alpha=eo(q))
        cq = eo(prog(t, cu['mos4'] + 0.6, 0.5)); paste(c, crown(160), W / 2, 380 + 60 * cq, alpha=cq)
        pin(c, 'WORLD RAPID CHAMPION', 'gold', 50, W / 2, 900, t, cu['mos4'] + 0.9)
        on_ground(c, person('woman', (60, 110, 180), skin=1, h=380), 250, ground=1340)
        pop_in(c, baby_bundle(120), 300, 1080, t, cu['mos4'] + 2.0)
        pin(c, 'Daughter: 2 years old', 'light', 36, 700, 1060, t, cu['mos4'] + 2.0)
    src_pill(c, 'Source: FIDE, 29 Dec 2019 (playoff 1–1, Armageddon to Humpy)', alpha=1, y=1400)


def s_slump(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.03)); dim(c, 150, (20, 22, 32))
    if t < cu['slump2']:
        q = prog(t, 0.1, 0.35)
        paste(c, banner(('2024.', 'NOTHING WORKS.'), 130, gold_words=('2024.',)), W / 2, 640, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
    elif t < cu['slump3']:
        rows = ((1, '', ''), (2, '', ''), ('…', '', ''), ('LAST', 'HUMPY', ''))
        for i, x in enumerate((285, 795)):
            pop_in(c, standings(f'EVENT {i + 1}', rows, 3, w=470, pts_title=''), x, 700, t, cu['slump2'] + 0.2 + i * 0.6, rot=(-3, 3)[i])
            stamp(c, 'LAST', x, 980, t, cu['slump2'] + 1.0 + i * 0.6, 70, RED)
        pop_in(c, quote(('"I was placed last in', 'the last two tournaments"'), '– Humpy, Dec 2024', w=900, size=44), W / 2, 1180, t, cu['slump2'] + 2.0)
    else:
        pop_in(c, quote(('"...maybe I should quit', 'from the profession."'), '– Humpy to ESPN, March 2025', size=52), W / 2, 640, t, cu['slump3'] + 0.1)
        on_ground(c, person('woman', (60, 60, 80), skin=1, h=420), W / 2, ground=1360)
    src_pill(c, 'Sources: Onmanorama, 29 Dec 2024; ESPN, 8 Mar 2025', alpha=eo(prog(t, cu['slump2'], 0.3)), y=1400)


def s_ny(c, t, cu):
    c.alpha_composite(view(city(9), x=100 + 160 * eio(t / 16)))
    on_ground(c, person('woman', (60, 110, 180), skin=1, h=380), 170 if t < cu['ny5'] else 860, ground=1385 + walk_y(t, 0.8, 3))
    if t < cu['ny2']:
        pin(c, 'New York · December 2024', 'light', 40, W / 2, 400, t, 0.3)
        pop_in(c, flag('usa', 160), W / 2, 560, t, 0.8)
        return
    if t < cu['ny4']:
        pop_in(c, tile('L', RED, 150), 300, 520, t, cu['ny2'] + 0.2)
        pin(c, 'GAME 1: LOST', 'red', 44, 300, 660, t, cu['ny2'] + 0.6)
        pop_in(c, chess_clock(360, '15:00', '15:00', 'r'), 760, 540, t, cu['ny3'] + 0.1)
        pin(c, 'NEXT GAME', 'gold', 40, 760, 680, t, cu['ny3'] + 1.6)
        pop_in(c, quote(('"No time to even think about', 'that before the next match."'), '– Humpy to ESPN, March 2025', w=920, size=44), W / 2, 860, t, cu['ny3'] + 0.4)
    elif t < cu['ny5']:
        pop_in(c, numcard('8½ / 11', 'points after 11 rounds'), W / 2, 700, t, cu['ny4'] + 0.6)
    else:
        q = prog(t, cu['ny5'] + 0.1, 0.4)
        paste(c, medal(260, '1', IND, glow=0.6), W / 2, 660, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['ny5'] + 0.8), alpha=eo(q))
        cq = eo(prog(t, cu['ny5'] + 0.4, 0.5)); paste(c, crown(160), W / 2, 400 + 60 * cq, alpha=cq)
        pin(c, 'WORLD CHAMPION AGAIN', 'gold', 50, W / 2, 920, t, cu['ny5'] + 0.6)
        pin(c, 'AGE 37', 'dark', 50, W / 2, 1030, t, cu['ny5'] + 1.6)
    src_pill(c, 'Sources: ESPN, 8 Mar 2025; Wikipedia (World Rapid 2024)', alpha=eo(prog(t, cu['ny2'], 0.3)), y=1400)


def s_ist(c, t, cu):
    c.alpha_composite(view(city(12, (120, 170, 220), (250, 220, 190)), x=200 + 140 * eio(t / 9)))
    if t < cu['ist2']:
        pin(c, 'Istanbul · from today', 'light', 42, W / 2, 360, t, 0.2)
        pop_in(c, flag2('turkey', 130), 880, 360, t, 0.6)
        n = int(155 * eo(prog(t, cu['ist1'] + 1.2, 1.6)))
        p = Pen(880, 420)
        for i in range(155):
            x = 30 + (i % 20) * 41; y = 30 + (i // 20) * 48
            p.ell([x - 14, y - 14, x + 14, y + 14], (232, 184, 64) if i < n else (210, 206, 198), lw=2)
        paste(c, p.img(), W / 2, 760, alpha=eo(prog(t, cu['ist1'] + 1.0, 0.3)))
        pin(c, '155 WOMEN', 'gold', 56, W / 2, 1070, t, cu['ist1'] + 2.0)
        pin(c, '11 ROUNDS · 3 DAYS', 'dark', 48, W / 2, 1190, t, cu['ist1'] + 3.2)
        src_pill(c, 'Source: chess.com, 15 Dec 2026; FIDE, 14 Dec 2026', alpha=eo(prog(t, cu['ist1'] + 1, 0.3)), y=1400)
    else:
        pin(c, 'WOMEN\'S WORLD RAPID 2026 · SEEDS', 'dark', 38, W / 2, 360, t, cu['ist2'])
        for i, (fl, sd, nm, x, t0) in enumerate((('india', 'No. 7', 'HUMPY', 300, 0.3), ('china', 'No. 3', 'LEI TINGJIE', 780, 2.0))):
            pop_in(c, flag2(fl, 200), x, 600, t, cu['ist2'] + t0)
            pin(c, sd, 'gold', 64, x, 780, t, cu['ist2'] + t0 + 0.2)
            pin(c, nm, 'light', 40, x, 880, t, cu['ist2'] + t0 + 0.3)
        pin(c, 'Her 2019 playoff rival', 'dark', 32, 780, 960, t, cu['ist2'] + 2.6)
        on_ground(c, person('woman', (60, 110, 180), skin=1, h=380), 300, ground=1385)
        on_ground(c, person('woman', (190, 50, 40), skin=0, h=380), 780, ground=1385)
        src_pill(c, 'Source: chess.com seed list, 15 Dec 2026', alpha=1, y=1400)


def s_end(c, t, cu):
    k0 = cu['kick']
    if t < k0 - 0.1:
        c.alpha_composite(view(banner_hall('WORLD RAPID · TOP 3?'), zoom=1.03)); dim(c, 90)
        pop_in(c, podium(440), W / 2, 1140, t, 0.1)
        pop_in(c, quote(('"My ambition was to', 'be in the top three."'), '– New York, 2024', w=860, size=46), W / 2, 500, t, cu['ist3'] + 0.3)
        pop_in(c, quote(('"My hope was to reach', 'the top three."'), '– Moscow, 2019', w=860, size=46), W / 2, 790, t, cu['ist3'] + 2.0)
        src_pill(c, 'Sources: ESPN, 8 Mar 2025; FIDE, 29 Dec 2019', alpha=1, y=1400)
        return
    c.alpha_composite(view(NIGHT, zoom=1.04 + 0.02 * (t - k0) / 4)); dim(c, 80, (20, 22, 32))
    q = chess_piece('queen', 'w', 260); paste(c, q, 930, 1180 - q.height / 2, alpha=0.9)
    paste(c, crown(100), 930, 1180 - q.height - 20, alpha=0.9)
    p1 = prog(t, k0, 0.3); k2 = k0 + 1.55; p3 = prog(t, k2, 0.25); sh = eio(prog(t, k2 - 0.15, 0.3))
    paste(c, banner(('AIMED FOR', 'TOP 3.'), 180, gold_words=('3.',)), W / 2, 640 - 260 * sh, scale=(1.3 - 0.3 * eo(p1)) * (1 - 0.45 * sh), alpha=eo(p1 * 1.4))
    if p3 > 0: paste(c, banner(('LEFT AS', 'CHAMPION.', 'TWICE.'), 130, gold_words=('CHAMPION.', 'TWICE.')), W / 2, 860, scale=1.6 - 0.6 * eo(p3), alpha=eo(p3 * 1.5))
    flash(c, t, k0 + DURS['kick'] - 0.15)
    qb = prog(t, k0 + 2.4, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (920, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 919, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        qt = ptext("Know a chess player who's thought of quitting?", 34, (255, 255, 255)); box.alpha_composite(qt, (int(460 - qt.width / 2), 30))
        tq = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(tq, (int(460 - tq.width / 2), 100)); paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'gm': s_gm, 'baby': s_baby, 'rapid': s_rapid, 'moscow': s_moscow, 'slump': s_slump, 'ny': s_ny, 'ist': s_ist, 'end': s_end}
YEARS = {'gm': '2002', 'baby': '2017', 'rapid': '2019', 'moscow': '2019', 'slump': '2024', 'ny': '2024', 'ist': '2026'}
SEP = {'gm': 0.45, 'baby': 0.3}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    c = scene_frame(c, gt, T.total, year=YEARS.get(name), sepia_amt=SEP.get(name, 0.0))
    k = T.line_at(gt)
    if k and k != 'kick': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('hook2', (-0.1, 'rise'), (0.0, 'hit')); add('loop', (0.2, 'tick'))
    add('gm1', (1.0, 'tick')); add('gm2', (0.4, 'rise'), (1.2, 'hit')); add('gm3', (0.3, 'tick'))
    add('baby1', (1.4, 'tick')); add('baby2', (1.6, 'tick'))
    add('rap1', (2.0, 'hit')); add('rap2', (1.0, 'tick')); add('rap3', (0.2, 'tick')); add('rap4', (1.3, 'stamp')); add('rap5', (0.6, 'hit'), (1.0, 'tick'))
    add('mos1', (0.1, 'whoosh'), (1.8, 'hit')); add('mos2', (2.2, 'tick'), (2.7, 'tick'), (3.2, 'hit')); add('mos3', (0.5, 'stamp'), (1.6, 'tick'))
    add('mos4', (0.2, 'rise'), (0.9, 'hit'))
    add('slump1', (0.1, 'hit')); add('slump2', (1.0, 'stamp'), (1.6, 'stamp'), (2.0, 'tick')); add('slump3', (0.1, 'tick'))
    add('ny2', (0.2, 'stamp')); add('ny3', (0.4, 'tick'), (1.6, 'tick')); add('ny4', (0.6, 'hit')); add('ny5', (0.1, 'rise'), (0.8, 'hit'))
    add('ist1', (1.2, 'rise'), (2.0, 'hit'), (3.2, 'tick')); add('ist2', (0.3, 'hit'), (2.0, 'hit'))
    add('ist3', (0.3, 'tick'), (2.0, 'tick'))
    add('kick', (0.0, 'hit'), (1.55, 'hit'), (DURS['kick'] - 0.15, 'boom'))
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=26, drop=S_['kick'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{D}/chk', exist_ok=True)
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
