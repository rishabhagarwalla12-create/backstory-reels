"""Gukesh world-title reel (10 Dec 2026, 1:30 PM): how a draw can decide a World Chess Championship, told through
Gukesh vs Sindarov (Sindarov leads 7-5 before Game 13). Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/gukesh'
LINES = json.load(open('/home/claude/tts/gukesh.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('setup', ['b1', 'b2', 'b3']), ('rules', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('match', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']), ('twist', ['e1', 'e2', 'e3', 'e4', 'e5']),
          ('maths', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']), ('past', ['g1', 'g2', 'g3']), ('end', ['h1', 'h2', 'h3'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b1': 'Geneva, Switzerland. 2 players. 14 games. 1 crown.', 'b2': "On one side, Gukesh. 20 years old. India's world champion.",
            'c2': 'Win a game, and you get 1 point.', 'c3': 'A draw? Half a point each.', 'c4': 'First to 7.5 points wins the title.',
            'c5': "Why 7.5? It's more than half of 14.", 'd2': '8 of the 12 games so far ended level.', 'd4': 'Then Sindarov struck. He won game 5.',
            'd5': 'In game 6, he gave up a rook to attack the king.', 'd6': '25 moves later, Gukesh resigned.',
            'e3': '68 moves later, he won. 6 points to 5.', 'e4': "The next day was Sindarov's 21st birthday.", 'e5': 'He won again. 7 to 5.',
            'g2': 'Singapore, 2024. Level with Ding Liren, one game left.', 'h2': 'Game 13 starts at 7:30 PM, India time.'})

GUK, SIN = (255, 153, 51), (30, 150, 200)
RES = ['d', 'd', 'd', 'd', 'S', 'S', 'd', 'd', 'd', 'd', 'G', 'S']
HALL, NIGHT = hall(False), hall(True)
BT = 776  # board top y (front edge ends at the table top, y 1130)
LAKE = lakeside_world(1500, 6)


def board(c, pieces, dim=0.0):
    """pieces: list of (kind, side, f, r[, rot, alpha, dx, dy, h]) drawn back-to-front."""
    paste(c, chess_board(), 540, BT + 180)
    for pc in sorted(pieces, key=lambda q: -q[3]):
        kind, side, f, r = pc[:4]; rot = pc[4] if len(pc) > 4 else 0; al = pc[5] if len(pc) > 5 else 1
        dx = pc[6] if len(pc) > 6 else 0; dy = pc[7] if len(pc) > 7 else 0; h = pc[8] if len(pc) > 8 else 150
        x, y, sc = board_xy(540, BT, f, r)
        im = chess_piece(kind, side, h)
        if rot:
            paste(c, im, x + dx + rot * 0.6, y + dy - im.height * sc / 2 + abs(rot) * 0.55, scale=sc, alpha=al, rot=rot)
        else:
            on_ground(c, im, x + dx, ground=y + dy, scale=sc, alpha=al)


def scores(n):
    g = sum(1 if r == 'G' else 0.5 if r == 'd' else 0 for r in RES[:n]); s = sum(1 if r == 'S' else 0.5 if r == 'd' else 0 for r in RES[:n])
    return g, s


def fmt(v): return (str(int(v)) if v == int(v) else f'{int(v)}½') if v >= 1 else ('½' if v else '0')


@functools.lru_cache(maxsize=64)
def panel(n, hi=-1, pop_=1.0):
    """Match scoreboard: names, score, and the first n of 12 game tiles (tile `hi` scaled by pop_)."""
    w, h = 960, 300; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (20, 22, 32, 240), ol=GOLD, lw=5, r=28)
    g, s = scores(n)
    p.text('GUKESH', 170, 62, 46, GUK); p.text('SINDAROV', w - 180, 62, 46, (120, 200, 240))
    im = Image.new('RGBA', (1, 1))
    sc = text_img(f'{fmt(g)}  –  {fmt(s)}', 'anton', 88, WHITE)
    p.im.alpha_composite(sc.resize((sc.width * S, sc.height * S)), (int((w / 2) * S - sc.width * S / 2), int(10 * S)))
    for i in range(12):
        x = w / 2 - 6 * 74 + 37 + i * 74; y = 210
        if i < n:
            r = RES[i]; col = {'d': (150, 150, 158), 'S': SIN, 'G': GUK}[r]; lab = {'d': '½', 'S': 'S', 'G': 'G'}[r]
            z = 34 * (pop_ if i == hi else 1)
            p.rect([x - z, y - z, x + z, y + z], col, ol=(12, 12, 16), lw=3, r=10)
            p.text(lab, x, y - 2, int(36 * z / 34), WHITE)
        else:
            p.rect([x - 34, y - 34, x + 34, y + 34], None, ol=(90, 92, 104), lw=3, r=10)
        p.text(str(i + 1), x, y + 52, 20, (170, 170, 180))
    return p.img()


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HALL.copy() if False else HALL, zoom=1.0 + 0.04 * t / 5))
    rock = 7 * math.sin(t * 4.2)
    board(c, [('king', 'b', 4, 6), ('rook', 'b', 1, 6), ('pawn', 'b', 5, 5), ('pawn', 'w', 2, 2), ('knight', 'w', 6, 1)])
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    k = chess_piece('king', 'w', 330)
    paste(c, k, 540 + sh, 1135 - k.height / 2 - 6, rot=rock)
    paste(c, crown(200), 540 + rock * 4 + sh, 800 + 10 * math.sin(t * 3), rot=rock * 1.8)
    paste(c, flag('india', 120), 770, 880, rot=-6)
    b = banner(('GUKESH CAN LOSE', 'HIS TITLE TONIGHT.'), 112, gold_words=('TITLE',))
    paste(c, b, W / 2 + sh, 415)
    t1 = cu['a1'] + 2.0
    if t >= t1:
        qd = prog(t, t1, 0.3)
        paste(c, banner(('WITH A DRAW.',), 84, gold_words=('DRAW',)), W / 2, 630, scale=1.35 - 0.35 * eo(qd), alpha=eo(qd * 1.5), rot=-3)
    q = prog(t, cu['a2'], 0.35)
    if q > 0: paste(c, pill('How does a draw lose a world title?', 'red', 40), W / 2, 1230, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_setup(c, t, cu):
    c.alpha_composite(view(LAKE, x=120 + 180 * eio(t / 12)))
    jet = 250 + 18 * math.sin(t * 7)  # lake fountain
    jx = 860 - 180 * eio(t / 12)
    p = Pen(120, 340); p.poly([(48, 340), (72, 340), (64, 340 - jet), (60, 340 - jet - 10), (56, 340 - jet)], (250, 252, 255), ol=(200, 214, 226), lw=2)
    p.ell([30, 340 - jet - 30, 90, 340 - jet + 20], (250, 252, 255, 200), ol=None)
    paste(c, p.img(), jx, 1000 - 165)
    year_pill(c, 'DEC 2026')
    q = prog(t, 0.05, 0.4)
    paste(c, pill('Geneva, Switzerland', 'dark', 44), W / 2, 420, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    qb = prog(t, cu['b1'] + 1.4, 0.4)
    if qb > 0: paste(c, pill('14 GAMES · 1 CROWN', 'gold', 46), W / 2, 530, scale=0.6 + 0.4 * back(qb), alpha=eo(qb))
    qc = prog(t, cu['b1'] + 2.6, 0.4)
    if qc > 0: paste(c, crown(190), W / 2, 690 + 12 * math.sin(t * 2.5), scale=0.4 + 0.6 * back(qc), alpha=eo(qc))
    # Gukesh walks in from the left
    g = eo(prog(t, cu['b2'], 1.0)); x = -150 + 450 * g
    if t >= cu['b2']:
        on_ground(c, person('man', (40, 60, 110), skin=1, h=380), x, dy=walk_y(t) * (1 - g), ground=1440)
        a = eo(prog(t, cu['b2'] + 0.6, 0.3))
        paste(c, flag('india', 120), x, 960, alpha=a)
        paste(c, pill('GUKESH, 20', 'light', 40), x, 880, alpha=a)
        paste(c, pill('World champion', 'gold', 32), x, 805, alpha=eo(prog(t, cu['b2'] + 1.6, 0.3)))
    s = eo(prog(t, cu['b3'], 1.0)); xs = W + 150 - 450 * s
    if t >= cu['b3']:
        on_ground(c, person('man', (70, 72, 84), skin=0, h=390), xs, dy=walk_y(t) * (1 - s), ground=1440)
        a = eo(prog(t, cu['b3'] + 0.6, 0.3))
        paste(c, flag('uzbekistan', 120), xs, 960, alpha=a)
        paste(c, pill('SINDAROV, 21', 'light', 40), xs, 880, alpha=a)
        paste(c, pill('Challenger', 'dark', 32), xs, 805, alpha=eo(prog(t, cu['b3'] + 2.2, 0.3)))
    src_pill(c, 'Source: FIDE (match at Fondation Martin Bodmer, Cologny, Geneva)', alpha=eo(prog(t, 0.6, 0.3)), y=1380)


def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))


def s_rules(c, t, cu):
    c.alpha_composite(HALL); dim(c, 120)
    q = prog(t, 0.05, 0.4)
    paste(c, pill('How the score works', 'dark', 46), W / 2, 330, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    # c2: WIN card
    for key, x, title, val, col, kings in (('c2', 290, 'WIN', '+1', GREEN, (('king', 'w'),)), ('c3', 790, 'DRAW', '+½ EACH', (110, 110, 120), (('king', 'w'), ('king', 'b')))):
        qq = prog(t, cu[key], 0.4)
        if qq <= 0: continue
        card = Pen(420, 360); card.rect([3, 3, 417, 357], (252, 250, 246), lw=4, r=22)
        card.text(title, 210, 52, 46, INK)
        im = card.img()
        for i, (k, sd) in enumerate(kings):
            pc = chess_piece(k, sd, 170); im.alpha_composite(pc, (int(210 - pc.width / 2 + (i - (len(kings) - 1) / 2) * 110), 92))
        v = text_img(val, 'anton', 70 if len(val) < 4 else 58, col); im.alpha_composite(v, (int(210 - v.width / 2), 268))
        paste(c, im, x, 570, scale=(0.6 + 0.4 * back(qq)) * hit_scale(t, cu[key] + 0.9, 0.3), alpha=eo(qq))
    # c4-c5: the 14-point track
    if t >= cu['c4']:
        qa = eo(prog(t, cu['c4'], 0.4))
        x0, cw, y = 540 - 7 * 66, 66, 900
        tr = Pen(W, 300)
        fill_n = 7.5 * eo(prog(t, cu['c4'] + 0.4, 1.4))
        for i in range(14):
            xx = 540 - 7 * 66 + i * cw
            f = clamp(fill_n - i)
            tr.rect([xx + 3, 100, xx + cw - 3, 180], (236, 232, 222), lw=3, r=8)
            if f > 0: tr.rect([xx + 3, 100, xx + 3 + (cw - 6) * f, 180], GOLD, ol=None, r=8)
            tr.text(str(i + 1), xx + cw / 2, 205, 20, INK)
        if t >= cu['c5'] + 1.2:  # halves bracket
            a7 = 540 - 7 * 66 + 7 * cw
            tr.line([(a7, 60), (a7, 220)], RED, 5)
            tr.text('HALF = 7', a7 - 140, 255, 30, RED)
        mx = 540 - 7 * 66 + 7.5 * cw
        tr.line([(mx, 80), (mx, 200)], INK, 7)
        im = tr.img()
        paste(c, im, W / 2, y, alpha=qa)
        paste(c, pill('FIRST TO 7½ WINS', 'gold', 44), mx, 790, alpha=eo(prog(t, cu['c4'] + 1.2, 0.3)), scale=0.7 + 0.3 * back(prog(t, cu['c4'] + 1.2, 0.4)))
        if t >= cu['c5'] + 1.4:
            paste(c, pill('7½ > half of 14: nobody can catch you', 'dark', 34), W / 2, 1090, alpha=eo(prog(t, cu['c5'] + 1.4, 0.3)))
    src_pill(c, 'Source: FIDE match regulations: up to 14 games, first to 7.5 points', alpha=eo(prog(t, cu['c4'], 0.3)), y=1380)


def s_match(c, t, cu):
    c.alpha_composite(HALL)
    n = 0
    for k, m in (('d3', 4), ('d4', 5), ('d6', 6), ('d7', 10)):
        if t >= cu[k] + (0.3 if k != 'd7' else 0.2): n = m
    if k == 'd7' and t >= cu['d7']: n = min(10, 6 + int((t - cu['d7'] - 0.2) / 0.3) + 1) if t < cu['d7'] + 1.4 else 10
    hi = {4: 3, 5: 4, 6: 5}.get(n, n - 1)
    t_hi = {4: cu['d3'] + 0.3, 5: cu['d4'] + 0.3, 6: cu['d6'] + 0.3}.get(n, cu['d7'])
    if t < cu['d3']:
        q = prog(t, cu['d1'] + 0.3, 0.4)
        paste(c, donut_card(66.7, '8 of 12 games drawn', round(prog(t, cu['d2'], 1.2), 2), w=420, col=(150, 150, 158)), W / 2, 500, alpha=eo(q), scale=0.7 + 0.3 * back(q))
    else:
        pp = round(back(prog(t, t_hi, 0.35)), 1)
        paste(c, panel(n, hi, pp if pp < 1 else 1.0), W / 2, 450, alpha=eo(prog(t, cu['d3'], 0.3)))
    # board action
    if t < cu['d5']:
        board(c, [('king', 'w', 6, 0), ('queen', 'w', 3, 0), ('knight', 'w', 5, 2), ('pawn', 'w', 6, 1), ('pawn', 'w', 7, 1),
                  ('king', 'b', 6, 7), ('rook', 'b', 5, 7), ('knight', 'b', 2, 5), ('pawn', 'b', 6, 6)])
    else:
        rp = eio(prog(t, cu['d5'] + 0.5, 0.9))       # rook f8 -> f3
        kn_off = prog(t, cu['d5'] + 1.3, 0.5)         # knight knocked off
        qp = eio(prog(t, cu['d5'] + 2.1, 0.6))       # queen d1 -> f3 takes the rook
        rk_off = prog(t, cu['d5'] + 2.6, 0.5)
        res = prog(t, cu['d6'] + 1.2, 0.6)           # white king tips over
        pcs = [('king', 'w', 6, 0, 85 * eo(res)), ('pawn', 'w', 6, 1), ('pawn', 'w', 7, 1), ('king', 'b', 6, 7), ('knight', 'b', 2, 5), ('pawn', 'b', 6, 6)]
        pcs.append(('queen', 'w', 3 + 2 * qp, 0 + 2 * qp))
        if kn_off < 1: pcs.append(('knight', 'w', 5, 2, -60 * kn_off, 1 - kn_off, 260 * kn_off, -200 * kn_off * (1 - kn_off) * 2))
        if rk_off < 1 and t >= cu['d5'] + 0.5: pcs.append(('rook', 'b', 5, 7 - 5 * rp, 60 * rk_off, 1 - rk_off, -260 * rk_off, -200 * rk_off))
        elif t < cu['d5'] + 0.5: pcs.append(('rook', 'b', 5, 7))
        board(c, pcs)
        if t < cu['d6'] + 0.2:
            paste(c, pill('Game 6: he gave up a rook', 'gold', 38), W / 2, 700, alpha=eo(prog(t, cu['d5'] + 1.3, 0.3)), scale=0.7 + 0.3 * back(prog(t, cu['d5'] + 1.3, 0.4)))
        if cu['d6'] <= t < cu['d7']:
            paste(c, pill('25 MOVES', 'dark', 44), 300, 700, alpha=eo(prog(t, cu['d6'] + 0.2, 0.3)))
            stamp(c, 'RESIGNS', 760, 700, t, cu['d6'] + 1.4, 60, RED)
    if t >= cu['d7'] + 1.2:
        paste(c, pill('Sindarov leads by 2', 'dark', 42), W / 2, 700, alpha=eo(prog(t, cu['d7'] + 1.2, 0.3)))
    src_pill(c, 'Source: FIDE & chess.com game reports, 24 Nov–6 Dec 2026', alpha=eo(prog(t, cu['d3'], 0.3)), y=1380)


def s_twist(c, t, cu):
    c.alpha_composite(HALL)
    n = 10; t_hi = -9
    if t >= cu['e3'] + 1.0: n, t_hi = 11, cu['e3'] + 1.0
    if t >= cu['e5'] + 0.2: n, t_hi = 12, cu['e5'] + 0.2
    pp = round(back(prog(t, t_hi, 0.35)), 1)
    paste(c, panel(n, n - 1, pp if pp < 1 else 1.0), W / 2, 450)
    if t < cu['e4']:
        res = prog(t, cu['e3'] + 0.6, 0.6)
        board(c, [('king', 'w', 3, 6, 85 * eo(res)), ('rook', 'w', 1, 5), ('pawn', 'w', 5, 4), ('king', 'b', 4, 1, 0, 1, 0, 0, 190), ('rook', 'b', 6, 2), ('pawn', 'b', 2, 3)])
        if t < cu['e2']:
            q = prog(t, cu['e1'], 0.35)
            paste(c, pill('THE TWIST', 'red', 54), W / 2, 700, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        else:
            paste(c, pill('Game 11 · Mon 7 Dec · Gukesh has black', 'light', 34), W / 2, 700, alpha=eo(prog(t, cu['e2'], 0.3)))
        if t >= cu['e3']:
            paste(c, pill('68 MOVES', 'dark', 40), 280, 1240, alpha=eo(prog(t, cu['e3'], 0.3)))
            paste(c, pill('GUKESH WINS', 'gold', 40), 760, 1240, alpha=eo(prog(t, cu['e3'] + 1.0, 0.3)), scale=0.7 + 0.3 * back(prog(t, cu['e3'] + 1.0, 0.4)))
    else:
        res = prog(t, cu['e5'], 0.6)
        board(c, [('king', 'w', 4, 1, 85 * eo(res)), ('queen', 'w', 2, 2), ('pawn', 'w', 5, 2), ('king', 'b', 5, 6), ('queen', 'b', 4, 4), ('pawn', 'b', 1, 5)])
        paste(c, pill('Game 12 · Tue 8 Dec · his 21st birthday', 'light', 34), W / 2, 700, alpha=eo(prog(t, cu['e4'], 0.3)))
        for i, (bx, col) in enumerate(((150, RED), (930, SIN), (250, GOLD), (840, GREEN))):
            yy = 1250 - 360 * eo(prog(t, cu['e4'] + 0.2 + i * 0.25, 2.4)) + 10 * math.sin(t * 2 + i)
            paste(c, balloon(col, 80), bx, yy, rot=6 * math.sin(t * 1.5 + i))
        paste(c, cake(170), 880, 1060, alpha=eo(prog(t, cu['e4'] + 0.4, 0.3)))
        if t >= cu['e5'] + 0.2:
            stamp(c, '7 – 5', W / 2, 1240, t, cu['e5'] + 0.6, 120, SIN, rot=-5)
    src_pill(c, 'Source: FIDE news (7 & 8 Dec 2026); chess.com', alpha=eo(prog(t, cu['e2'], 0.3)), y=1380)


def bar(c, y, name, col, base, extra, extra_col, labels=(), p=1.0):
    """Horizontal progress to 7.5: `base` points solid, `extra` points striped/glowing."""
    x0, x1 = 120, 960; u = (x1 - x0) / 7.5
    im = Pen(W, 170)
    im.text(name, 230, 30, 40, col)
    im.rect([x0, 70, x1, 140], (40, 42, 54), ol=(12, 12, 16), lw=3, r=14)
    im.rect([x0, 70, x0 + u * base * p, 140], col, ol=(12, 12, 16), lw=3, r=14)
    if extra and p >= 1:
        im.rect([x0 + u * base, 70, x0 + u * (base + extra), 140], extra_col, ol=WHITE, lw=4, r=14)
    for v, txt in labels: im.text(txt, x0 + u * v, 162, 26, (230, 230, 236))
    im.line([(x1, 50), (x1, 160)], GOLD, 6)
    paste(c, im.img(), W / 2, y)


def s_maths(c, t, cu):
    c.alpha_composite(HALL); dim(c, 200, (20, 22, 32))
    q = prog(t, 0.05, 0.4)
    paste(c, pill('Now do the maths', 'gold', 46), W / 2, 330, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    pb = eo(prog(t, 0.4, 0.8))
    sx = 0.5 if t >= cu['f2'] + 0.4 else 0
    bar(c, 520, 'SINDAROV  7', (120, 200, 240), 7, sx, GOLD, ((7.25, '+½'),) if sx else (), pb)
    gx = (1 if t >= cu['f4'] + 0.5 else 0) + (1 if t >= cu['f4'] + 1.7 else 0)
    bar(c, 720, 'GUKESH  5', GUK, 5, gx, (250, 220, 120), tuple(lab for lab in ((5.5, '+1 TONIGHT'), (6.5, '+1 FRI')) if (lab[0] < 6 and gx >= 1) or gx >= 2), pb)
    paste(c, pill('7½ = TITLE', 'gold', 30), 940, 420, alpha=pb)
    if cu['f3'] <= t < cu['f4']:
        stamp(c, '1 DRAW = CHAMPION', W / 2, 960, t, cu['f3'] + 0.3, 70, GOLD, rot=-4)
    if cu['f5'] <= t < cu['f6']:
        paste(c, pill('7–7?  TIEBREAK, SAT 12 DEC', 'light', 42), W / 2, 960, alpha=eo(prog(t, cu['f5'] + 0.3, 0.3)), scale=0.7 + 0.3 * back(prog(t, cu['f5'] + 0.3, 0.4)))
    if t >= cu['f6']:
        for i, (lab, l, r) in enumerate((('FASTER', '15:00', '15:00'), ('BLITZ', '3:00', '3:00'), ('SUDDEN DEATH', '3:00', '3:00'))):
            qq = prog(t, cu['f6'] + i * 0.65, 0.35)
            if qq <= 0: continue
            x = 200 + i * 340
            paste(c, chess_clock(280, l, r, 'l' if int(t * 2) % 2 else 'r'), x, 1020, scale=0.6 + 0.4 * back(qq), alpha=eo(qq))
            paste(c, pill(lab, 'red' if i == 2 else 'dark', 30), x, 1160, alpha=eo(qq))
    src_pill(c, 'Source: FIDE match schedule: Game 13 on 10 Dec, Game 14 on 11 Dec, tiebreaks 12 Dec', alpha=eo(prog(t, cu['f4'], 0.3)), y=1380)


@functools.lru_cache(maxsize=2)
def past_world():
    c = sky(1300, H, (160, 196, 220), (236, 236, 228)).copy()
    for i in range(3): c.alpha_composite(cloud(240, i + 2), (120 + i * 420, 300 + (i % 2) * 90))
    c.alpha_composite(skyline(1300, 640, 8), (0, 1000 - 640))
    p = Pen(1300, 940); p.rect([-10, 0, 1310, 300], (96, 150, 186), ol=None)
    for k in range(10): p.line([(80 + k * 120, 40 + k * 24), (200 + k * 120, 40 + k * 24)], (150, 192, 220), 3)
    p.rect([-10, 300, 1310, 330], (200, 194, 182), lw=3)
    p.rect([-10, 330, 1310, 940], (176, 170, 160), ol=None)
    c.alpha_composite(p.img(), (0, 1000))
    return c


def s_past(c, t, cu):
    c.alpha_composite(view(past_world(), x=60 + 120 * eio(t / 12)))
    q = prog(t, 0.05, 0.4)
    paste(c, pill("He's been here before", 'dark', 44), W / 2, 420, scale=0.6 + 0.4 * back(q), alpha=eo(q) * (1 - prog(t, cu['g2'], 0.3)))
    if t >= cu['g2']:
        paste(c, pill('Singapore, 2024', 'dark', 44), W / 2, 420, alpha=eo(prog(t, cu['g2'], 0.3)))
        won = t >= cu['g3'] + 0.6
        card = Pen(880, 300); card.rect([3, 3, 877, 297], (252, 250, 246), lw=4, r=24)
        card.text('GUKESH', 200, 60, 44, INK); card.text('DING LIREN', 680, 60, 44, INK)
        im = card.img()
        sc = text_img('7½  –  6½' if won else '6½  –  6½', 'anton', 120, INK); im.alpha_composite(sc, (int(440 - sc.width / 2), 95))
        paste(c, im, W / 2, 700, alpha=eo(prog(t, cu['g2'] + 1.6, 0.35)), scale=hit_scale(t, cu['g3'] + 0.6, 0.3))
        if not won and t >= cu['g2'] + 2.6:
            paste(c, pill('1 game left', 'red', 40), W / 2, 900, alpha=eo(prog(t, cu['g2'] + 2.6, 0.3)))
        if won:
            paste(c, pill('Game 14: won with black', 'gold', 40), W / 2, 900, alpha=eo(prog(t, cu['g3'] + 0.6, 0.3)))
            cq = eo(prog(t, cu['g3'] + 1.6, 0.6))
            paste(c, crown(220), W / 2, 1060 - 120 * (1 - cq), alpha=cq)
            paste(c, pill('Youngest undisputed champion, at 18', 'light', 36), W / 2, 1230, alpha=eo(prog(t, cu['g3'] + 2.2, 0.3)))
    src_pill(c, 'Source: FIDE, 9 & 12 Dec 2024', alpha=eo(prog(t, cu['g2'], 0.3)), y=1380)


def s_end(c, t, cu):
    c.alpha_composite(NIGHT)
    rock = 3 * math.sin(t * 2.2)
    board(c, [('king', 'w', 4, 6), ('queen', 'w', 3, 6), ('pawn', 'w', 2, 5), ('pawn', 'b', 5, 2), ('knight', 'b', 1, 1)])
    k = chess_piece('king', 'b', 320)
    paste(c, k, 540, 1135 - k.height / 2 - 6, rot=rock)
    k0 = cu['h3'] + 1.55  # "Now he needs two in a row."
    if t < cu['h3']:
        paste(c, pill('Gukesh: black', 'dark', 44), W / 2, 380, alpha=eo(prog(t, cu['h1'] + 0.2, 0.3)))
        paste(c, pill('Black moves second', 'light', 38), W / 2, 470, alpha=eo(prog(t, cu['h1'] + 1.4, 0.3)))
        if t >= cu['h2']:
            qq = prog(t, cu['h2'], 0.4)
            paste(c, chess_clock(420, '7:30', 'PM IST', 'r'), W / 2, 660, scale=0.6 + 0.4 * back(qq), alpha=eo(qq))
            paste(c, pill('GAME 13 · TONIGHT', 'gold', 36), W / 2, 820, alpha=eo(prog(t, cu['h2'] + 0.5, 0.3)))
    else:
        p1 = prog(t, cu['h3'], 0.3)
        if t < k0:
            paste(c, banner(('ONE WIN IN 12.',), 150, gold_words=()), W / 2, 470, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
        else:
            p2 = prog(t, k0, 0.35)
            paste(c, banner(('ONE WIN IN 12.', 'NOW HE NEEDS TWO.'), 140, gold_words=('TWO',)), W / 2, 540, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
            if t < k0 + 0.25:
                overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, k0, 0.3))))))
            qb = prog(t, k0 + 0.5, 0.4)
            if qb > 0:
                box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
                d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
                box.alpha_composite(ptext('Can Gukesh win both games?', 42, (255, 255, 255)), (40, 26))
                box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
                paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'setup': s_setup, 'rules': s_rules, 'match': s_match, 'twist': s_twist, 'maths': s_maths, 'past': s_past, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, sepia_amt=0.85 if name == 'past' else 0.0, year='2024' if name == 'past' else None)
    k = T.line_at(gt)
    if k and k != 'h3' and not (name == 'end' and gt >= T.start['h3'] - 0.05): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a1'] + 2.0, 'stamp'), (S_['a2'], 'tick')]
    ev += [(S_['b1'] + 1.4, 'tick'), (S_['b1'] + 2.6, 'rise'), (S_['b2'] + 0.6, 'tick'), (S_['b3'] + 0.6, 'tick')]
    ev += [(S_['c2'] + 0.9, 'hit'), (S_['c3'] + 0.9, 'hit'), (S_['c4'] + 0.4, 'rise'), (S_['c5'] + 1.2, 'tick')]
    ev += [(S_['d3'] + 0.3, 'tick'), (S_['d4'] + 0.3, 'hit'), (S_['d5'] + 1.3, 'hit'), (S_['d5'] + 2.6, 'hit'), (S_['d6'] + 1.4, 'stamp')]
    ev += [(S_['d7'] + 0.2 + i * 0.3, 'tick') for i in range(4)]
    ev += [(S_['e1'], 'stamp'), (S_['e3'] + 1.0, 'hit'), (S_['e4'] + 0.2, 'rise'), (S_['e5'] + 0.6, 'stamp')]
    ev += [(S_['f2'] + 0.4, 'tick'), (S_['f3'] + 0.3, 'stamp'), (S_['f4'] + 0.5, 'tick'), (S_['f4'] + 1.7, 'tick'), (S_['f5'] + 0.3, 'hit')]
    ev += [(S_['f6'] + i * 0.65, 'tick') for i in range(3)]
    ev += [(S_['g3'] + 0.6, 'hit'), (S_['g3'] + 1.6, 'rise'), (S_['h2'], 'tick')]
    ev += [(S_['h3'], 'hit'), (S_['h3'] + 1.55, 'hit'), (S_['h3'] + DURS['h3'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=12, drop=S_['h3'] - 0.4)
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
