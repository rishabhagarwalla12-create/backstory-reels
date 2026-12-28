"""World Rapid 2026, final day (28 Dec 2026, 7 PM): Arjun Erigaisi and Praggnanandhaa were in a six-way tie for first
with Carlsen after 9 of 13 rounds; how a Swiss picks a champion (nobody knocked out, leaders keep meeting), the play-off
(2 x 3+2 for two, a sudden-death knockout for three or more, prize split, one crown), and India's last open title:
Anand, 28 Dec 2017, Riyadh, at 48, in a play-off after a three-way tie. Kicker: that was nine years ago today.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _star, _c

D = '/home/claude/rapid'
LINES = json.load(open('/home/claude/tts/rapid.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['hook1', 'hook2']), ('setup', ['set1', 'set2', 'set2b', 'set3']), ('lead', ['lead1', 'lead2', 'lead2b', 'lead3']),
          ('swiss', ['swiss1', 'swiss2', 'swiss3', 'swiss4']), ('tie', ['tie1', 'tie2', 'tie3', 'tie4a', 'tie4']),
          ('end', ['end1', 'end2', 'kick'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'hook1': 'Arjun and Pragg can win a world title tonight.', 'set2': '15 minutes on your clock for the whole game.',
            'set3': '13 games in 3 days.', 'lead1': 'After 9 games, 6 players were tied on 7 points.',
            'lead3': 'And one was just 15.', 'tie2': 'Two games. 3 minutes each.', 'tie4a': 'First place pays €70,000.',
            'end1': "India's last win? Viswanathan Anand, at 48.", 'end2': 'Three players tied for first. He won the play-off.'})

HALL, NIGHT = hall(False), hall(True)
BT = 776
IND = (255, 153, 51); GREY = (150, 150, 158); GREEN = (46, 150, 84)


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
def clock_str(sec): sec = max(0, sec); return f'{int(sec // 60)}:{int(sec % 60):02d}'


@functools.lru_cache(maxsize=32)
def table(title, rows, hot=(), gold=(), w=900):
    """Standings card; rows in `hot` saffron (India), rows in `gold` gold."""
    rh = 74; h = 120 + rh * len(rows) + 24; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    p.rect([3, 3, w - 3, 100], (30, 34, 52), ol=None, r=24); p.rect([3, 60, w - 3, 100], (30, 34, 52), ol=None)
    p.text(title, w / 2 - 50, 52, 38, WHITE); p.text('PTS', w - 90, 52, 30, GOLD)
    for i, (rk, nm, pt) in enumerate(rows):
        y = 112 + i * rh
        if i in hot: p.rect([16, y, w - 16, y + rh - 8], (232, 120, 30), ol=None, r=14)
        if i in gold: p.rect([16, y, w - 16, y + rh - 8], (214, 160, 40), ol=None, r=14)
        col = WHITE if (i in hot or i in gold) else INK
        p.text(str(rk), 60, y + rh / 2 - 4, 34, col)
        p.text(nm, w / 2 - 30, y + rh / 2 - 4, 34, col)
        p.text(str(pt), w - 90, y + rh / 2 - 4, 36, col)
    return p.img()


def numcard(big, sub, w=640):
    card = Pen(w, 300); card.rect([3, 3, w - 3, 297], (20, 22, 32, 240), ol=GOLD, lw=5, r=28); im = card.img()
    b = text_img(big, 'anton', 150, GOLD); im.alpha_composite(b, (int(w / 2 - b.width / 2), 20))
    s = ptext(sub, 36, WHITE); im.alpha_composite(s, (int(w / 2 - s.width / 2), 230)); return im


def board(c, pieces, bt=BT, alpha=1.0):
    paste(c, chess_board(), 540, bt + 180, alpha=alpha)
    for kind, side, f, r in pieces:
        x, y, sc = board_xy(540, bt, f, r); on_ground(c, chess_piece(kind, side, 150), x, ground=y, scale=sc, alpha=alpha)


@functools.lru_cache(maxsize=4)
def banner_hall(label='WORLD RAPID · ISTANBUL', night=False):
    c = (NIGHT if night else HALL).copy(); p = Pen(W, H); p.rect([230, 252, 1060, 324], NAVY, ol=GOLD, lw=4, r=14); c.alpha_composite(p.img())
    tx = ptext(label, 40, (255, 255, 255)); c.alpha_composite(tx, (int(645 - tx.width / 2), int(288 - tx.height / 2))); return c


def qbox(c, t, t0):
    qb = prog(t, t0, 0.4)
    if qb <= 0: return
    box = Image.new('RGBA', (940, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 939, 229], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
    for k, l in enumerate(("Know a chess player who'd last", "15 minutes against Carlsen?")):
        qt = ptext(l, 40, (255, 255, 255)); box.alpha_composite(qt, (int(470 - qt.width / 2), 26 + k * 58))
    tq = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(tq, (int(470 - tq.width / 2), 160)); paste(c, box, W / 2, 1270, alpha=eo(qb))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.0 + 0.05 * t / 6))
    board(c, [('king', 'b', 4, 6), ('rook', 'b', 1, 6), ('pawn', 'b', 5, 5), ('pawn', 'w', 2, 2), ('knight', 'w', 6, 1), ('king', 'w', 6, 0)], bt=880)
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    t2 = cu['hook2']
    left = 15 * 60 - 3 - t * 9
    ck = chess_clock(520, clock_str(left), '15:00', 'l')
    paste(c, ck, W / 2 + sh, 1010, scale=hit_scale(t, 0.0) * (1 + 0.02 * math.sin(t * 6)))
    if t < t2:
        paste(c, pill('ARJUN ERIGAISI · PRAGGNANANDHAA', 'light', 38), W / 2, 330)
        paste(c, banner(('WORLD TITLE.', 'TONIGHT.'), 170, gold_words=('TONIGHT.',)), W / 2 + sh, 610)
        for i, x in enumerate((200, 880)): paste(c, flag('india', 130), x, 1210, rot=(-6, 6)[i])
    else:
        q2 = prog(t, t2, 0.3)
        paste(c, pill('+ MAGNUS CARLSEN', 'dark', 44), W / 2, 330, scale=0.6 + 0.4 * back(q2), alpha=eo(q2 * 1.5))
        paste(c, banner(('WHO GETS', 'THE CROWN?'), 150, gold_words=('CROWN?',)), W / 2, 600, scale=1.35 - 0.35 * eo(q2), alpha=eo(q2 * 1.5))
        cq = eo(prog(t, t2 + 0.6, 0.5)); paste(c, crown(170), W / 2, 790 + 30 * cq, alpha=cq)
        flash(c, t, t2)
        for i, x in enumerate((200, 880)): paste(c, flag('india', 130), x, 1210, rot=(-6, 6)[i])
    src_pill(c, 'FIDE World Rapid 2026, Istanbul · open section, final day', alpha=1, y=1400)


def s_setup(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.0 + 0.03 * t / 10))
    pop_in(c, flag2('turkey', 120), 900, 400, t, 0.4)
    if t < cu['set2']:
        q = prog(t, 0.3, 0.4)
        paste(c, trophy(260, label='WORLD RAPID'), W / 2, 780, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, 'Istanbul · 26–28 December 2026', 'light', 40, W / 2, 1110, t, 1.0)
        src_pill(c, 'Source: FIDE, 27 Dec 2026; chess.com event page', alpha=eo(prog(t, 0.5, 0.3)), y=1400)
        return
    if t < cu['set3']:
        run = max(0, t - cu['set2'] - 0.3)
        q = prog(t, cu['set2'], 0.4)
        paste(c, chess_clock(600, clock_str(900 - run * 45), '15:00', 'l'), W / 2, 700, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, '15 MINUTES · WHOLE GAME', 'dark', 44, W / 2, 440, t, cu['set2'] + 0.6)
        if t >= cu['set2b']: pin(c, '+10 SECONDS A MOVE', 'gold', 48, W / 2, 1000, t, cu['set2b'] + 0.1)
        src_pill(c, 'Source: chess.com event page (15+10)', alpha=eo(prog(t, cu['set2'] + 0.5, 0.3)), y=1400)
        return
    pin(c, '13 GAMES · 3 DAYS', 'gold', 60, W / 2, 470, t, cu['set3'] + 0.1)
    for i, (d_, n) in enumerate((('26 DEC', '5'), ('27 DEC', '4'), ('28 DEC', '4'))):
        x = 230 + i * 310; q = prog(t, cu['set3'] + 0.3 + i * 0.35, 0.35)
        if q > 0:
            paste(c, calendar_page(d_, n, 250, (214, 160, 40) if i == 2 else (120, 120, 132)), x, 820, scale=0.6 + 0.4 * back(q), alpha=eo(q))
            paste(c, pill('GAMES', 'light', 30), x, 1010, alpha=eo(q))
    pin(c, 'TODAY: THE LAST 4', 'red', 50, W / 2, 1120, t, cu['set3'] + 1.3)
    src_pill(c, 'Sources: FIDE, 27 Dec 2026; ANI, 27 Dec 2026', alpha=1, y=1400)


ROWS9 = (('=1', 'MAGNUS CARLSEN', 7), ('=1', 'ARJUN ERIGAISI', 7), ('=1', 'PRAGGNANANDHAA R', 7),
         ('=1', 'FABIANO CARUANA', 7), ('=1', "MARC'ANDRIA MAURIZZI", 7), ('=1', 'KHAGAN AHMAD', 7), ('7', '7 PLAYERS', '6½'))


def s_lead(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.04)); dim(c, 120)
    hot = (1, 2) if t >= cu['lead2'] else ()
    gold = (0,) if cu['lead2'] + 1.1 <= t < cu['lead2b'] else ((5,) if t >= cu['lead3'] else ())
    q = prog(t, 0.1, 0.4)
    paste(c, table('AFTER 9 OF 13 ROUNDS', ROWS9, hot, gold), W / 2, 800, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    pin(c, '6-WAY TIE ON 7 POINTS', 'gold', 48, W / 2, 380, t, cu['lead1'] + 1.6)
    if t >= cu['lead2']: pop_in(c, flag('india', 110), 120, 800 - 3 * 37 + 0, t, cu['lead2'] + 0.2)
    if cu['lead2b'] <= t < cu['lead3']:
        pin(c, 'ARJUN: BRONZE IN 2025', 'dark', 44, W / 2, 1290, t, cu['lead2b'] + 0.3)
        pop_in(c, medal(150, '3', IND, metal='bronze'), 900, 1290, t, cu['lead2b'] + 0.6)
    if t >= cu['lead3']:
        pin(c, 'AGE 15 · AZERBAIJAN', 'red', 44, W / 2, 1290, t, cu['lead3'] + 0.5)
    src_pill(c, 'Sources: worldchess.com standings; FIDE, 27 Dec 2026 (Ahmad, 15); chess.com, 15 Dec 2026', alpha=1, y=1400)


LANES = ((520, '8'), (700, '7½'), (880, '7'), (1060, '6½'))


def s_swiss(c, t, cu):
    c.alpha_composite(view(HALL, zoom=1.03)); dim(c, 175)
    p = Pen(W, H)
    for y, lab in LANES:
        p.rect([150, y - 4, 1000, y + 4], (200, 192, 176), ol=None, r=4)
    c.alpha_composite(p.img())
    for y, lab in LANES: paste(c, pill(lab, 'dark', 40), 95, y - 40)
    # tokens: (side, x, lane index)
    s3 = cu['swiss3']; mv = eio(prog(t, s3 + 0.2, 0.7)); mv2 = eio(prog(t, s3 + 1.0, 0.7))
    toks = [('w', 300, 2), ('b', 470, 2), ('w', 640, 2), ('b', 810, 2), ('w', 380, 3), ('b', 720, 3)]
    for i, (sd, x, ln) in enumerate(toks):
        y = LANES[ln][0]
        if t >= s3:
            if i == 0: y = LANES[2][0] + (LANES[1][0] - LANES[2][0]) * mv
            if i == 1: y = LANES[2][0] + (LANES[3][0] - LANES[2][0]) * mv2
        if t >= cu['swiss4'] and i in (0, 2):
            y = LANES[1][0] if i == 0 else LANES[2][0] + (LANES[1][0] - LANES[2][0]) * eio(prog(t, cu['swiss4'] + 0.2, 0.6))
        on_ground(c, chess_piece('king', sd, 130), x, ground=y)
    if t < cu['swiss2']:
        stamp(c, 'NO KNOCKOUTS', W / 2, 1250, t, cu['swiss1'] + 0.9, 90, RED)
    elif t < s3:
        q = prog(t, cu['swiss2'] + 0.5, 0.4)
        if q > 0:
            overlay(c, lambda d, lay: d.rounded_rectangle([230, LANES[2][0] - 160, 540, LANES[2][0] + 20], radius=24, outline=GOLD + (int(255 * q),), width=8))
        pin(c, 'SAME SCORE · PLAY EACH OTHER', 'gold', 42, W / 2, 1250, t, cu['swiss2'] + 0.8)
    elif t < cu['swiss4']:
        pin(c, 'WIN: UP', 'gold', 44, 300, 360, t, s3 + 0.3)
        pin(c, 'LOSE: DOWN', 'red', 44, 760, 360, t, s3 + 1.1)
    else:
        q = prog(t, cu['swiss4'] + 0.8, 0.4)
        if q > 0:
            overlay(c, lambda d, lay: d.rounded_rectangle([200, LANES[1][0] - 165, 720, LANES[1][0] + 22], radius=24, outline=GOLD + (int(255 * q),), width=8))
        pin(c, 'LEADERS MEET LEADERS', 'gold', 48, W / 2, 1250, t, cu['swiss4'] + 0.6)
    src_pill(c, 'How a Swiss works: pairings by score each round (FIDE rules)', alpha=1, y=1400)


def s_tie(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.02 + 0.02 * t / 14)); dim(c, 90, (20, 22, 32))
    if t < cu['tie2']:
        for i, (sd, x) in enumerate((('w', 330), ('b', 750))):
            q = prog(t, 0.2 + i * 0.3, 0.4)
            if q > 0: on_ground(c, chess_piece('king', sd, 300), x, ground=1050, alpha=eo(q))
        pin(c, 'TIED FOR FIRST', 'gold', 54, W / 2, 420, t, 0.4)
        stamp(c, 'PLAY-OFF', W / 2, 1200, t, cu['tie1'] + 1.5, 100, RED)
    elif t < cu['tie3']:
        q = prog(t, cu['tie2'], 0.4)
        run = max(0, t - cu['tie2'] - 0.4)
        paste(c, chess_clock(600, clock_str(180 - run * 20), '3:00', 'l'), W / 2, 760, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, '2 GAMES · 3 MIN + 2 SEC A MOVE', 'gold', 42, W / 2, 1060, t, cu['tie2'] + 0.4)
    elif t < cu['tie4a']:
        # knockout bracket 4 -> 2 -> 1
        q = prog(t, cu['tie3'], 0.3); ko = prog(t, cu['tie3'] + 1.0, 0.5)
        ys = (520, 700, 880, 1060)
        p = Pen(W, H); a = int(255 * eo(q))
        for k in range(2):
            y0, y1 = ys[2 * k], ys[2 * k + 1]; ym = (y0 + y1) / 2
            p.line([(330, y0), (500, y0), (500, y1), (330, y1)], GOLD + (a,), 7) if ko > 0 else None
            if ko > 0.5: p.line([(500, ym), (680, ym)], GOLD + (a,), 7)
        if ko > 0.9: p.line([(680, 610), (680, 970)], GOLD + (a,), 7); p.line([(680, 790), (820, 790)], GOLD + (a,), 7)
        c.alpha_composite(p.img())
        for i, y in enumerate(ys): on_ground(c, chess_piece('king', 'wb'[i % 2], 120), 260, ground=y + 40, alpha=eo(q))
        if ko > 0.9: paste(c, crown(140), 880, 790)
        pin(c, '3 OR MORE: KNOCKOUT', 'gold', 46, W / 2, 380, t, cu['tie3'] + 0.1)
        stamp(c, 'SUDDEN DEATH', W / 2, 1240, t, cu['tie3'] + 1.3, 90, RED)
    elif t < cu['tie4']:
        pop_in(c, numcard('€70,000', 'first prize'), W / 2, 720, t, cu['tie4a'] + 0.3)
    else:
        q = prog(t, cu['tie4'] + 0.2, 0.4); sp = eio(prog(t, cu['tie4'] + 0.6, 0.6))
        for i in range(3):
            paste(c, coins(5, 150), W / 2 + (i - 1) * 300 * sp, 960, alpha=eo(q))
        pin(c, 'PRIZE: SPLIT EQUALLY', 'light', 44, W / 2, 1150, t, cu['tie4'] + 0.6)
        cq = prog(t, cu['tie4'] + 1.5, 0.4)
        if cq > 0: paste(c, crown(240), W / 2, 600, scale=(0.6 + 0.4 * back(cq)) * hit_scale(t, cu['tie4'] + 1.9), alpha=eo(cq))
        pin(c, 'THE CROWN: ONE', 'gold', 50, W / 2, 380, t, cu['tie4'] + 1.7)
    src_pill(c, 'Source: chess.com event page; FIDE regulations (via Times Indian, 28 Dec)', alpha=1, y=1400)


def s_end(c, t, cu):
    k0 = cu['kick']
    if t < k0 - 0.1:
        c.alpha_composite(view(banner_hall('WORLD RAPID · RIYADH 2017'), zoom=1.03 + 0.02 * t / 8)); c.paste(sepia(c, 0.6)); dim(c, 70)
        if t < cu['end2']:
            pop_in(c, calendar_page('DEC 2017', '28', 300, (196, 52, 44)), 800, 640, t, 0.2, rot=4)
            q = prog(t, 0.6, 0.4)
            paste(c, medal(240, '1', IND, glow=0.6), 330, 680, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, 1.2), alpha=eo(q))
            pin(c, 'VISWANATHAN ANAND', 'gold', 50, W / 2, 1000, t, 1.2)
            pin(c, 'AGE 48', 'dark', 50, W / 2, 1110, t, cu['end1'] + 2.2)
        else:
            rows = (('=1', 'VISWANATHAN ANAND', '10½'), ('=1', 'VLADIMIR FEDOSEEV', '10½'), ('=1', 'IAN NEPOMNIACHTCHI', '10½'))
            pop_in(c, table('RIYADH 2017 · AFTER 15 ROUNDS', rows, (0,)), W / 2, 680, t, 0.05)
            pin(c, 'PLAY-OFF: ANAND 1½–½', 'gold', 50, W / 2, 1050, t, cu['end2'] + 1.8)
        src_pill(c, 'Sources: chess.com, 28 Dec 2017; Khel Now winners list', alpha=1, y=1400)
        return
    c.alpha_composite(view(NIGHT, zoom=1.04 + 0.02 * (t - k0) / 4)); dim(c, 90, (20, 22, 32))
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('NINE YEARS AGO.', 'TODAY.'), 170, gold_words=('TODAY.',)), W / 2, 520, scale=(1.3 - 0.3 * eo(p1)), alpha=eo(p1 * 1.4))
    for i, (top, col) in enumerate((('DEC 2017', (150, 150, 158)), ('DEC 2026', (214, 160, 40)))):
        q = prog(t, k0 + 0.5 + i * 0.4, 0.35)
        if q > 0: paste(c, calendar_page(top, '28', 250, col), 330 + i * 420, 900, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=(-4, 4)[i])
    flash(c, t, k0 + DURS['kick'] - 0.15)
    qbox(c, t, k0 + 1.2)


FN = {'hook': s_hook, 'setup': s_setup, 'lead': s_lead, 'swiss': s_swiss, 'tie': s_tie, 'end': s_end}
YEARS = {'setup': '2026', 'lead': '2026', 'end': '2017'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = YEARS.get(name)
    if name == 'end' and t >= cu['kick'] - 0.1: yr = None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.0)
    k = T.line_at(gt)
    if k and k != 'kick': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('hook2', (-0.1, 'rise'), (0.0, 'hit'))
    add('set1', (0.3, 'hit')); add('set2', (0.6, 'tick')); add('set2b', (0.1, 'tick')); add('set3', (0.3, 'tick'), (0.65, 'tick'), (1.0, 'tick'), (1.3, 'hit'))
    add('lead1', (0.1, 'whoosh'), (1.6, 'hit')); add('lead2', (0.2, 'tick')); add('lead2b', (0.6, 'hit')); add('lead3', (0.5, 'stamp'))
    add('swiss1', (0.9, 'stamp')); add('swiss2', (0.5, 'tick')); add('swiss3', (0.2, 'rise'), (1.0, 'tick')); add('swiss4', (0.6, 'hit'))
    add('tie1', (1.5, 'stamp')); add('tie2', (0.4, 'tick')); add('tie3', (1.0, 'whoosh'), (1.3, 'stamp')); add('tie4a', (0.3, 'hit'))
    add('tie4', (0.6, 'whoosh'), (1.9, 'hit'))
    add('end1', (0.2, 'whoosh'), (1.2, 'hit')); add('end2', (1.8, 'hit'))
    add('kick', (0.0, 'hit'), (DURS['kick'] - 0.15, 'boom'))
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=28, drop=S_['kick'] - 0.4)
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
