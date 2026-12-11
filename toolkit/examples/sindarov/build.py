"""Sindarov reel (11 Dec 2026, 1:30 PM): Gukesh lost his world title to Javokhir Sindarov (7.5-5.5, Game 13 drawn on
10 Dec). How Uzbekistan built a world champion, and how his road ran through India (Chennai 2022, Goa 2025).
Illustrated style, 90-150 s.  python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/sindarov'
LINES = json.load(open('/home/claude/tts/sindarov.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('night', ['b1', 'b2', 'b3', 'b4', 'b5']), ('who', ['c1', 'c2', 'c3']),
          ('plan', ['c4', 'c5', 'c6', 'c7']), ('chennai', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']), ('rise', ['e1', 'e2', 'e3']),
          ('india', ['f1', 'f2', 'f3', 'f4']), ('end', ['g1', 'g2', 'g3'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Gukesh lost his world title last night. To a 21-year-old.', 'b1': 'Geneva, last night. Game 13. Sindarov needed only a draw.',
            'b3': 'He missed it. Even he called it "a very computerish win."', 'b4': 'After 68 moves, a draw. 7.5 to 5.5.',
            'c2': 'Tashkent, Uzbekistan. His grandfather taught him chess as a 4-year-old.', 'c3': 'At 12, he was a grandmaster. Then the 2nd-youngest in history.',
            'c5': "In 2021, Uzbekistan's president signed a decree.", 'd2': 'Chennai, 2022. The Chess Olympiad, where countries play as teams.',
            'd3': 'Uzbekistan sent a young team. Sindarov was 16.', 'd4': "In round 10, they met India's second team. Gukesh was winning his game.",
            'e2': '10 points out of 14. A record in its current format.', 'f1': 'And India? Last month, it got its 100th grandmaster.',
            'f2': 'In 1988, it had one. Viswanathan Anand.', 'f3': 'And Gukesh is only 20.', 'f4': 'Sindarov told him: "Come back and crush all of us again."',
            'g2': "Last year, as the 16th seed, he won chess's World Cup."})

GUK, SIN = (255, 153, 51), (30, 150, 200)
RES = ['d', 'd', 'd', 'd', 'S', 'S', 'd', 'd', 'd', 'd', 'G', 'S', 'd']
HALL, NIGHT = hall(False), hall(True)
BT = 776


def board(c, pieces, glow=None):
    paste(c, chess_board(), 540, BT + 180)
    if glow:  # (f, r, a): gold glow on a square
        f, r, a = glow; x, y, sc = board_xy(540, BT, f, r)
        overlay(c, lambda d, lay: d.ellipse([x - 70 * sc, y - 26 * sc, x + 70 * sc, y + 26 * sc], fill=(255, 220, 80, int(200 * a))))
    for pc in sorted(pieces, key=lambda q: -q[3]):
        kind, side, f, r = pc[:4]; rot = pc[4] if len(pc) > 4 else 0; al = pc[5] if len(pc) > 5 else 1
        dx = pc[6] if len(pc) > 6 else 0; dy = pc[7] if len(pc) > 7 else 0; h = pc[8] if len(pc) > 8 else 150
        x, y, sc = board_xy(540, BT, f, r)
        im = chess_piece(kind, side, h)
        if rot:
            paste(c, im, x + dx + rot * 0.6, y + dy - im.height * sc / 2 + abs(rot) * 0.55, scale=sc, alpha=al, rot=rot)
        else:
            on_ground(c, im, x + dx, ground=y + dy, scale=sc, alpha=al)


def fmt(v): return (str(int(v)) if v == int(v) else f'{int(v)}½') if v >= 1 else ('½' if v else '0')


@functools.lru_cache(maxsize=16)
def panel(n, pop_=1.0):
    """Final scoreboard: 13 game tiles, the last one scaled by pop_."""
    w, h = 980, 300; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (20, 22, 32, 240), ol=GOLD, lw=5, r=28)
    g = sum(1 if r == 'G' else 0.5 if r == 'd' else 0 for r in RES[:n]); s = sum(1 if r == 'S' else 0.5 if r == 'd' else 0 for r in RES[:n])
    p.text('GUKESH', 160, 62, 44, GUK); p.text('SINDAROV', w - 170, 62, 44, (120, 200, 240))
    sc = text_img(f'{fmt(g)}  –  {fmt(s)}', 'anton', 88, WHITE)
    p.im.alpha_composite(sc.resize((sc.width * S, sc.height * S)), (int((w / 2) * S - sc.width * S / 2), int(10 * S)))
    for i in range(13):
        x = w / 2 - 6.5 * 70 + 35 + i * 70; y = 210
        if i < n:
            r = RES[i]; col = {'d': (150, 150, 158), 'S': SIN, 'G': GUK}[r]; lab = {'d': '½', 'S': 'S', 'G': 'G'}[r]
            z = 31 * (max(0.3, pop_) if i == n - 1 else 1)
            p.rect([x - z, y - z, x + z, y + z], col, ol=(12, 12, 16), lw=3, r=10)
            p.text(lab, x, y - 2, int(34 * z / 31), WHITE)
        p.text(str(i + 1), x, y + 50, 20, (170, 170, 180))
    return p.img()


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.0 + 0.04 * t / 5))
    board(c, [('king', 'b', 4, 6), ('rook', 'b', 1, 6), ('pawn', 'b', 5, 5), ('pawn', 'w', 2, 2), ('knight', 'w', 6, 1)])
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    rock = 6 * math.sin(t * 4.2)
    k = chess_piece('king', 'w', 330)
    tip = eo(prog(t, 0.6, 0.9))                     # the white king tips over
    paste(c, k, 540 + sh + 40 * tip, 1135 - k.height / 2 - 6 + 60 * tip, rot=rock * (1 - tip) - 70 * tip)
    fall = prog(t, 0.0, 1.6)                        # crown slides off and falls away
    paste(c, crown(200), 540 + sh - 260 * fall, 800 + 420 * fall * fall + 10 * math.sin(t * 3), rot=-40 * fall)
    paste(c, flag('india', 120), 820, 900, rot=-6)
    paste(c, banner(('GUKESH LOST', 'HIS WORLD TITLE.'), 112, gold_words=('TITLE.',)), W / 2 + sh, 415)
    t1 = cu['a1'] + 2.3
    if t >= t1:
        qd = prog(t, t1, 0.3)
        paste(c, banner(('TO A 21-YEAR-OLD.',), 80, gold_words=('21-YEAR-OLD.',)), W / 2, 640, scale=1.35 - 0.35 * eo(qd), alpha=eo(qd * 1.5), rot=-3)
        paste(c, flag('uzbekistan', 130), 250, 900, scale=0.5 + 0.5 * back(prog(t, t1 + 0.2, 0.4)), alpha=eo(prog(t, t1 + 0.2, 0.3)), rot=5)
    q = prog(t, cu['a2'], 0.35)
    if q > 0: paste(c, pill('His road to the crown ran through India. How?', 'red', 36), W / 2, 1240, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_night(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.0 + 0.03 * t / 20))
    if t < cu['b3']:
        pin(c, 'Game 13 · Geneva · Thu 10 Dec', 'light', 38, W / 2, 330, t, 0.05)
        pin(c, 'Sindarov needs: a draw', 'gold', 40, W / 2, 420, t, cu['b1'] + 2.4)
    # board: Gukesh (black) to move; the one winning bishop move glows
    bq = eio(prog(t, cu['b2'] + 0.9, 0.8))
    gl = (5, 2, 0.5 + 0.5 * math.sin(t * 6)) if cu['b2'] + 0.9 <= t < cu['b3'] + 0.6 else None
    pcs = [('king', 'w', 6, 0), ('pawn', 'w', 5, 1), ('pawn', 'w', 6, 2), ('pawn', 'w', 7, 3), ('knight', 'w', 4, 3),
           ('king', 'b', 6, 6), ('queen', 'b', 3, 4), ('pawn', 'b', 5, 5)]
    if t < cu['b3']:
        pcs.append(('bishop', 'b', 2 + 3 * bq * 0 , 5, 0, 1))  # bishop waits on c6
        if bq > 0:
            pcs.append(('bishop', 'b', 2 + 3 * bq, 5 - 3 * bq, 0, 0.8))  # ghost: the move that wins
    else:
        pcs.append(('bishop', 'b', 2, 5))
        mq = eio(prog(t, cu['b3'] + 0.2, 0.6))      # what he played instead: queen check
        pcs[6] = ('queen', 'b', 3 + 1 * mq, 4 - 1 * mq)
    board(c, pcs, gl)
    if cu['b2'] + 0.9 <= t < cu['b3'] + 0.2:
        x0, y0, _ = board_xy(540, BT, 2, 5); x1, y1, _ = board_xy(540, BT, 5, 2)
        arrow(c, x0, y0 - 30, x1, y1 - 30, eo(prog(t, cu['b2'] + 0.9, 0.6)), GOLD, 14)
    if cu['b2'] <= t < cu['b3']:
        pin(c, '1 WINNING MOVE', 'gold', 50, W / 2, 560, t, cu['b2'] + 0.9)
        pin(c, 'ONLY ONE', 'red', 40, W / 2, 660, t, cu['b2'] + 2.3)
    if cu['b3'] <= t < cu['b4']:
        stamp(c, 'MISSED', W / 2, 560, t, cu['b3'] + 0.2, 90, RED)
        q = prog(t, cu['b3'] + 1.2, 0.4)
        if q > 0:
            card = Pen(760, 150); card.rect([3, 3, 757, 147], (252, 250, 246), lw=4, r=20)
            im = card.img(); tx = ptext('"A very computerish win"', 44, INK); im.alpha_composite(tx, (int(380 - tx.width / 2), 22))
            ty = ptext('– Gukesh, after the game', 30, (110, 100, 90)); im.alpha_composite(ty, (int(380 - ty.width / 2), 92))
            paste(c, im, W / 2, 720, scale=0.7 + 0.3 * back(q), alpha=eo(q))
    if t >= cu['b4']:
        pp = round(back(prog(t, cu['b4'] + 1.2, 0.35)), 1)
        paste(c, panel(13 if t >= cu['b4'] + 1.2 else 12, pp if pp < 1 else 1.0), W / 2, 430, alpha=eo(prog(t, cu['b4'], 0.3)))
        if t < cu['b5']:
            pin(c, '68 MOVES · DRAW', 'light', 42, W / 2, 660, t, cu['b4'] + 0.3)
    if t >= cu['b5']:
        stamp(c, 'WORLD CHAMPION', W / 2, 690, t, cu['b5'] + 0.2, 80, SIN, rot=-4)
        cq = eo(prog(t, cu['b5'] + 0.5, 0.6))
        paste(c, crown(150), 820, 820 - 80 * (1 - cq), alpha=cq)
        paste(c, flag('uzbekistan', 130), 820, 930, alpha=cq)
        pin(c, 'With a game to spare', 'dark', 36, 290, 870, t, cu['b5'] + 1.4)
    src_pill(c, 'Source: FIDE & chess.com, 10 Dec 2026 (Game 13, 68 moves; ...Bf8 was the only win)', alpha=eo(prog(t, cu['b2'], 0.3)), y=1380)


@functools.lru_cache(maxsize=2)
def city_world():
    c = sky(1400, H, (150, 196, 228), (240, 232, 214)).copy()
    for i in range(3): c.alpha_composite(cloud(240, i + 4), (100 + i * 450, 310 + (i % 2) * 90))
    c.alpha_composite(skyline(1400, 560, 12), (0, 1060 - 560))
    p = Pen(1400, 900); p.rect([-10, 0, 1410, 40], (200, 190, 170), lw=3); p.rect([-10, 40, 1410, 900], (214, 200, 176), ol=None)
    for k in range(8): p.line([(k * 200, 120), (k * 200 + 120, 120)], (196, 182, 156), 4)
    c.alpha_composite(p.img(), (0, 1060))
    return c


def s_who(c, t, cu):
    c.alpha_composite(view(city_world(), x=80 + 160 * eio(t / 10)))
    if t < cu['c2']:
        q = prog(t, 0.05, 0.35)
        paste(c, banner(('SO WHO IS HE?',), 90), W / 2, 520, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        paste(c, flag('uzbekistan', 200), W / 2, 760, alpha=eo(prog(t, 0.3, 0.3)), rot=3 * math.sin(t * 3))
        return
    pin(c, 'Tashkent, Uzbekistan', 'dark', 44, W / 2, 330, t, cu['c2'])
    # a small table: grandfather teaching a 4-year-old
    on_ground(c, person('elder', skin=0, h=520, wave=1 if int(t * 1.5) % 2 else 0), 250, ground=1370)
    on_ground(c, person('man', (200, 70, 60), skin=0, h=300), 840, ground=1370 + 3 * math.sin(t * 5))
    p = Pen(560, 240); p.rect([10, 40, 550, 76], (150, 104, 70), lw=3, r=6); p.rect([60, 76, 94, 240], (120, 84, 56), lw=3); p.rect([466, 76, 500, 240], (120, 84, 56), lw=3)
    paste(c, p.img(), 545, 1250)
    paste(c, chess_board(380, 130), 545, 1180)
    for i, (k_, s_, x) in enumerate((('king', 'w', 460), ('queen', 'b', 560), ('pawn', 'w', 630))):
        on_ground(c, chess_piece(k_, s_, 90), x, ground=1200 - (16 * abs(math.sin(t * 3)) if i == 2 else 0))
    if t < cu['c3']: pin(c, 'Grandfather', 'light', 36, 250, 790, t, cu['c2'] + 2.0)
    pin(c, 'Age 4', 'gold', 42, 840, 1010, t, cu['c2'] + 3.0)
    if t >= cu['c3']:
        q = prog(t, cu['c3'], 0.4)
        paste(c, medal(220, 'GM'), W / 2, 640, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['c3'] + 1.4), alpha=eo(q))
        pin(c, 'Grandmaster at 12', 'gold', 44, W / 2, 470, t, cu['c3'] + 0.5)
        pin(c, '2nd-youngest ever (then)', 'dark', 36, W / 2, 840, t, cu['c3'] + 2.0)
    src_pill(c, 'Source: FIDE (13 Nov 2026); Wikipedia citing Meduza & El País', alpha=eo(prog(t, cu['c2'] + 0.5, 0.3)), y=1405)


def s_plan(c, t, cu):
    c.alpha_composite(view(city_world(), x=240 + 120 * eio(t / 12))); dim(c, 90)
    year_pill(c, '2021', alpha=eo(prog(t, cu['c5'], 0.3)))
    if t < cu['c5']:
        q = prog(t, 0.05, 0.35)
        paste(c, banner(('A COUNTRY WITH A PLAN',), 76), W / 2, 600, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        return
    lines = ['Goal: a top chess nation', 'Big tournaments at home', 'Support for top players']
    pl = 0.34 + 0.33 * (t >= cu['c6'] + 0.4) + 0.33 * (t >= cu['c7'] + 0.3)
    q = prog(t, cu['c5'], 0.4)
    paste(c, clipboard('PRESIDENTIAL DECREE', lines, round(eo(prog(t, cu['c5'] + 0.6, 0.6)) * pl, 2), 760, (30, 110, 170), 1.5), W / 2, 760,
          scale=0.7 + 0.3 * back(q), alpha=eo(q))
    if t >= cu['c5'] + 1.6 and t < cu['c7']:
        stamp(c, 'SIGNED', 760, 1080, t, cu['c5'] + 1.6, 60, (30, 110, 170))
    if t >= cu['c7']:
        for i in range(3):
            qq = prog(t, cu['c7'] + 0.4 + i * 0.35, 0.35)
            if qq > 0: paste(c, trophy(150), 260 + i * 280, 1230, scale=0.5 + 0.5 * back(qq), alpha=eo(qq))
    src_pill(c, 'Source: FIDE: decree signed by President Mirziyoyev in early 2021', alpha=eo(prog(t, cu['c5'] + 0.3, 0.3)), y=1380)


@functools.lru_cache(maxsize=1)
def olympiad_hall():
    c = HALL.copy(); p = Pen(W, H)
    p.rect([260, 252, 1000, 324], NAVY, ol=GOLD, lw=4, r=14)
    c.alpha_composite(p.img())
    tx = ptext('CHESS OLYMPIAD · CHENNAI', 40, (255, 255, 255)); c.alpha_composite(tx, (int(630 - tx.width / 2), int(288 - tx.height / 2)))
    return c


def s_chennai(c, t, cu):
    if t < cu['d2']:
        c.alpha_composite(view(NIGHT, zoom=1.04))
        dim(c, 160, (20, 22, 32))
        q = prog(t, 0.05, 0.35)
        paste(c, banner(("HERE'S WHERE", 'INDIA COMES IN.'), 96, gold_words=('INDIA',)), W / 2, 600, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        paste(c, flag('india', 200), W / 2, 880, alpha=eo(prog(t, 0.5, 0.3)), rot=3 * math.sin(t * 3))
        return
    c.alpha_composite(view(olympiad_hall(), zoom=1.0 + 0.03 * (t - cu['d2']) / 20))
    year_pill(c, '2022')
    pin(c, 'Countries play as teams', 'light', 36, W / 2, 440, t, cu['d2'] + 2.0)
    if t >= cu['d3']:
        # Uzbek team walks in from the right
        g = eo(prog(t, cu['d3'], 0.9)); ux = W + 180 - 600 * g
        for i in range(4):
            on_ground(c, person('man', (30, 150, 200) if i else (40, 120, 170), skin=i % 2, h=400 - (50 if i == 1 else 0)), ux + i * 100,
                      dy=walk_y(t + i) * (1 - g), ground=1450)
        if t < cu['d5']:
            paste(c, flag('uzbekistan', 110), ux + 150, 925, alpha=g)
            pin(c, 'Sindarov, 16', 'gold', 32, ux + 100, 1008, t, cu['d3'] + 1.6)
    if t >= cu['d4']:
        g2 = eo(prog(t, cu['d4'], 0.9)); ix = -300 + 480 * g2
        for i in range(3):
            on_ground(c, person('man', (255, 153, 51) if i == 1 else (60, 90, 160), skin=1, h=400), ix + i * 100, dy=walk_y(t + i) * (1 - g2), ground=1450)
        if t < cu['d5']: paste(c, flag('india', 110), ix + 100, 940, alpha=g2)
        if t < cu['d6']: pin(c, 'India 2 · Round 10', 'dark', 34, W / 2, 540, t, cu['d4'] + 0.4)
        if t < cu['d6']:
            # evaluation bar: Gukesh winning, then it flips
            fl = eio(prog(t, cu['d5'] + 0.4, 0.9))
            val = 0.82 - 0.7 * fl
            bar = Pen(740, 140); bar.rect([2, 2, 738, 138], (20, 22, 32, 235), ol=GOLD, lw=3, r=20); bar.rect([24, 62, 716, 118], (60, 62, 74), lw=4, r=14)
            bar.rect([24, 62, 24 + 692 * val, 118], GUK if fl < 0.5 else (150, 150, 158), lw=4, r=14)
            bar.text('GUKESH IS WINNING' if fl < 0.5 else 'THE WIN SLIPS AWAY', 370, 32, 30, WHITE)
            paste(c, bar.img(), W / 2, 680, alpha=eo(prog(t, cu['d4'] + 2.0, 0.3)))
    if cu['d5'] <= t < cu['d6']:
        qq = prog(t, cu['d5'], 0.35)
        paste(c, chess_clock(320, '0:58', '4:10', 'l'), 330, 880, scale=0.6 + 0.4 * back(qq), alpha=eo(qq))
        stamp(c, 'LOST', 760, 880, t, cu['d5'] + 1.0, 80, RED)
    if t >= cu['d6']:
        for i, (lab, metal, rib, x, fl_) in enumerate((('1', 'gold', (30, 150, 200), 360, 'uzbekistan'), ('3', 'bronze', (255, 153, 51), 720, 'india'))):
            qq = prog(t, cu['d6'] + (0 if i == 0 else 1.9), 0.4)
            if qq <= 0: continue
            paste(c, medal(200, lab, rib, metal=metal, glow=0.6 if i == 0 else 0), x, 640, scale=0.5 + 0.5 * back(qq), alpha=eo(qq))
            paste(c, flag(fl_, 110), x, 850, alpha=eo(qq))
        pin(c, 'GOLD · UNBEATEN', 'gold', 34, 360, 925, t, cu['d6'] + 0.6)
        pin(c, 'BRONZE', 'light', 34, 720, 925, t, cu['d6'] + 2.3)
    src_pill(c, 'Source: ChessBase & chess24 (8–9 Aug 2022); ChessBase interview (17 Aug 2022)', alpha=eo(prog(t, cu['d2'] + 0.5, 0.3)), y=1380)


def s_rise(c, t, cu):
    c.alpha_composite(view(HALL, zoom=1.02)); dim(c, 120)
    year_pill(c, '2026')
    if t < cu['e3']:
        q = prog(t, 0.05, 0.4)
        paste(c, trophy(260, label='CANDIDATES'), W / 2, 560, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['e1'] + 2.6), alpha=eo(q))
        pin(c, 'Candidates 2026: picks the challenger', 'dark', 36, W / 2, 400, t, cu['e1'] + 1.2)
        if t >= cu['e2']:
            q2 = prog(t, cu['e2'], 0.35)
            card = Pen(560, 260); card.rect([3, 3, 557, 257], (252, 250, 246), lw=4, r=24)
            im = card.img(); sc_ = text_img('10 / 14', 'anton', 140, INK); im.alpha_composite(sc_, (int(280 - sc_.width / 2), 40))
            paste(c, im, W / 2, 960, scale=0.6 + 0.4 * back(q2), alpha=eo(q2))
            pin(c, 'A record in this format', 'gold', 38, W / 2, 1160, t, cu['e2'] + 1.6)
        src_pill(c, 'Source: FIDE; ESPN (23 Nov 2026); Candidates, Cyprus, Mar–Apr 2026', alpha=eo(prog(t, cu['e1'] + 0.5, 0.3)), y=1380)
    else:
        pin(c, 'Chess Olympiad · Samarkand · Sep 2026', 'dark', 34, W / 2, 400, t, cu['e3'])
        for i, (lab, metal, rib, x, fl_) in enumerate((('1', 'gold', (30, 150, 200), 360, 'uzbekistan'), ('2', 'silver', (255, 153, 51), 720, 'india'))):
            qq = prog(t, cu['e3'] + (0.6 if i == 0 else 3.2), 0.4)
            if qq <= 0: continue
            paste(c, medal(220, lab, rib, metal=metal, glow=0.6 if i == 0 else 0), x, 700, scale=0.5 + 0.5 * back(qq), alpha=eo(qq))
            paste(c, flag(fl_, 120), x, 900, alpha=eo(qq))
        pin(c, 'At home: gold again', 'gold', 36, 360, 980, t, cu['e3'] + 1.4)
        pin(c, 'India: silver', 'light', 36, 720, 980, t, cu['e3'] + 3.6)
        src_pill(c, 'Source: ChessBase (27 Sep 2026)', alpha=eo(prog(t, cu['e3'] + 0.5, 0.3)), y=1380)


def s_india(c, t, cu):
    c.alpha_composite(view(street_world(), x=120 + 140 * eio(t / 14)))
    if t < cu['f3']:
        pin(c, "India's grandmasters", 'dark', 44, W / 2, 330, t, cu['f1'] + 0.8)
        pb = eo(prog(t, cu['f1'] + 1.4, 1.0))
        vals, labs = (1, 100), ('1988', 'NOV 2026')
        paste(c, bars_card(vals, labs, round(pb, 2), w=640, cols=((150, 150, 158), GUK)), W / 2, 760, alpha=eo(prog(t, cu['f1'] + 1.2, 0.3)))
        pin(c, '100TH GM', 'gold', 46, 720, 470, t, cu['f1'] + 2.2)
        pin(c, '1988: just one, Viswanathan Anand', 'light', 36, W / 2, 1040, t, cu['f2'] + 1.2)
        src_pill(c, 'Source: PTI via Deccan Chronicle (8 Nov 2026); Open (Nov 2026)', alpha=eo(prog(t, cu['f1'] + 1.2, 0.3)), y=1380)
    else:
        on_ground(c, person('man', (40, 60, 110), skin=1, h=420), 300, ground=1440)
        paste(c, flag('india', 110), 300, 960)
        pin(c, 'GUKESH, 20', 'gold', 44, 300, 880, t, cu['f3'] + 0.2)
        if t >= cu['f4']:
            q = prog(t, cu['f4'], 0.4)
            card = Pen(600, 330); card.rect([3, 3, 597, 327], (252, 250, 246), lw=4, r=24)
            im = card.img()
            for k, l in enumerate(('"Come back and', 'crush all of', 'us again!"')):
                tx = ptext(l, 50, INK); im.alpha_composite(tx, (int(300 - tx.width / 2), 30 + k * 72))
            ty = ptext('– Sindarov to Gukesh', 30, (110, 100, 90)); im.alpha_composite(ty, (int(300 - ty.width / 2), 262))
            paste(c, im, 700, 640, scale=0.7 + 0.3 * back(q), alpha=eo(q))
            on_ground(c, person('man', (70, 72, 84), skin=0, h=380), 860, ground=1440)
            paste(c, flag('uzbekistan', 100), 860, 1000)
        src_pill(c, 'Source: chess.com post-game (10 Dec 2026)', alpha=eo(prog(t, cu['f4'], 0.3)), y=1380)


def s_end(c, t, cu):
    c.alpha_composite(view(beach_world(), x=100 + 120 * eio(t / 9)))
    k0 = cu['g3']; kick = k0 + 1.0   # "His road to the crown began in India."
    if t < cu['g2']:
        q = prog(t, 0.05, 0.35)
        paste(c, banner(('HOW DID HE GET', 'INTO THE CANDIDATES?'), 76), W / 2, 560, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
    elif t < k0:
        year_pill(c, '2025')
        q = prog(t, cu['g2'], 0.4)
        paste(c, trophy(280, label='WORLD CUP'), W / 2, 700, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, cu['g2'] + 2.4), alpha=eo(q))
        pin(c, 'Seeded 16th', 'light', 40, W / 2, 400, t, cu['g2'] + 1.0)
        pin(c, 'WINNER', 'gold', 48, W / 2, 980, t, cu['g2'] + 2.4)
    else:
        p1 = prog(t, k0, 0.3)
        if t < kick:
            paste(c, banner(('IT WAS IN GOA.',), 150, gold_words=('GOA.',)), W / 2, 500, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
        else:
            p2 = prog(t, kick, 0.35)
            paste(c, banner(('IT BEGAN', 'IN INDIA.'), 170, gold_words=('INDIA.',)), W / 2, 560, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
            if t < kick + 0.25:
                overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
            qb = prog(t, kick + 0.6, 0.4)
            if qb > 0:
                box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
                d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
                box.alpha_composite(ptext('Will Gukesh win his crown back?', 42, (255, 255, 255)), (40, 26))
                box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
                paste(c, box, W / 2, 1290, alpha=eo(qb))
    if cu['g2'] <= t < k0:
        src_pill(c, 'Source: FIDE World Cup 2025, Goa (Nov 2025); chess.com', alpha=eo(prog(t, cu['g2'] + 0.5, 0.3)), y=1380)


FN = {'hook': s_hook, 'night': s_night, 'who': s_who, 'plan': s_plan, 'chennai': s_chennai, 'rise': s_rise, 'india': s_india, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total)
    k = T.line_at(gt)
    if k and k != 'g3' and not (name == 'end' and gt >= T.start['g3'] - 0.05): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (0.6, 'tick'), (S_['a1'] + 2.3, 'stamp'), (S_['a2'], 'tick')]
    ev += [(S_['b1'] + 2.4, 'tick'), (S_['b2'] + 0.9, 'rise'), (S_['b2'] + 2.3, 'hit'), (S_['b3'] + 0.2, 'stamp'), (S_['b3'] + 1.2, 'tick')]
    ev += [(S_['b4'] + 1.2, 'hit'), (S_['b5'] + 0.2, 'stamp'), (S_['b5'] + 0.5, 'rise')]
    ev += [(S_['c2'] + 3.0, 'tick'), (S_['c3'] + 0.2, 'rise'), (S_['c3'] + 1.4, 'hit')]
    ev += [(S_['c5'] + 1.6, 'stamp'), (S_['c6'] + 0.4, 'tick'), (S_['c7'] + 0.3, 'tick')] + [(S_['c7'] + 0.4 + i * 0.35, 'hit') for i in range(3)]
    ev += [(S_['d1'], 'stamp'), (S_['d3'] + 1.6, 'tick'), (S_['d4'] + 2.0, 'tick'), (S_['d5'] + 0.4, 'whoosh'), (S_['d5'] + 1.0, 'stamp')]
    ev += [(S_['d6'], 'rise'), (S_['d6'] + 0.4, 'hit'), (S_['d6'] + 2.3, 'hit')]
    ev += [(S_['e1'] + 2.6, 'hit'), (S_['e2'], 'hit'), (S_['e2'] + 1.6, 'tick'), (S_['e3'] + 0.6, 'hit'), (S_['e3'] + 3.2, 'hit')]
    ev += [(S_['f1'] + 1.4, 'rise'), (S_['f1'] + 2.2, 'hit'), (S_['f2'] + 0.8, 'tick'), (S_['f3'] + 0.2, 'tick'), (S_['f4'], 'hit')]
    ev += [(S_['g2'] + 1.0, 'tick'), (S_['g2'] + 2.4, 'rise')]
    ev += [(S_['g3'], 'hit'), (S_['g3'] + 1.0, 'hit'), (S_['g3'] + DURS['g3'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=21, drop=S_['g3'] - 0.4)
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
