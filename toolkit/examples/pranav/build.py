"""World Rapid 2026 result (29 Dec 2026, 7 PM): Pranav Venkatesh, 20, seeded 45th, won the open World Rapid in Istanbul
unbeaten (7 wins, 6 draws, 10/13), beating Praggnanandhaa with white in the last round while Carlsen drew (9.5, second on
tiebreak; Sarana third). How a Swiss rewards never losing; Anand, the only Indian man before him (2017, Pranav was 11).
Kicker: seeded forty-fifth, beaten by nobody.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *
from scene import _star, _c

D = '/home/claude/pranav'
LINES = json.load(open('/home/claude/tts/pranav.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['hook1', 'hook2']), ('who', ['who1', 'who1b', 'who1c', 'who2', 'who3', 'who4']),
          ('swiss', ['dr1', 'dr2', 'dr3', 'dr4', 'dr5', 'dr6']), ('last', ['last1', 'last2', 'last3', 'last3b', 'last4', 'last5']),
          ('prize', ['end1', 'end2']), ('anand', ['end3', 'end3b']), ('end', ['end4', 'kick'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'hook1': 'India has a new world champion. Seeded 45th.', 'who1': "His name is Pranav Venkatesh. He's 20.",
            'who1b': 'He started chess at 6.', 'who1c': 'At 15, he was a grandmaster.', 'who3': 'But in Istanbul, 44 players started above him.',
            'who4': '15 minutes a game. 13 games in 3 days.', 'dr1': "Here's the twist. He drew 6 of those games.",
            'dr6': '7 wins. 6 draws. 0 defeats.', 'last1': 'Then came the last round. Pranav had 9 points.',
            'last3b': "He's won this title 6 times.", 'last4': 'Pranav had white. He won in 48 moves.',
            'end1': 'First prize: €70,000.', 'end2': "His own words? 'This is very unexpected.'",
            'end3b': 'His last win was in 2017. Pranav was 11.'})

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
    for k, l in enumerate(("Know a chess player who", "calls draws boring?")):
        qt = ptext(l, 40, (255, 255, 255)); box.alpha_composite(qt, (int(470 - qt.width / 2), 26 + k * 58))
    tq = ptext('Tell us in the comments', 32, GOLD); box.alpha_composite(tq, (int(470 - tq.width / 2), 160)); paste(c, box, W / 2, 1270, alpha=eo(qb))


# ------------------------------------------------------------------ scenes
def quote_card(lines, w=900, size=50):
    ims = [ptext(l, size, INK) for l in lines]; h = sum(i.height for i in ims) + 90
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(252, 248, 236, 250), outline=INK + (255,), width=5)
    y = 45
    for a in ims: im.alpha_composite(a, (w // 2 - a.width // 2, y)); y += a.height
    return im


@functools.lru_cache(maxsize=4)
def seed_grid(lit=45):
    """45 small kings in 5 rows of 9: the first 44 grey (players seeded above him), No. 45 saffron."""
    p = Pen(900, 560)
    for i in range(45):
        r, k = divmod(i, 9); x = 60 + k * 97; y = 50 + r * 110
        if i < 44: p.ell([x - 30, y - 30, x + 30, y + 30], (196, 192, 184) if i < lit else (230, 226, 218), lw=3)
        else: p.ell([x - 40, y - 40, x + 40, y + 40], IND, lw=5)
    im = p.img(); t = text_img('45', 'anton', 44, WHITE); im.alpha_composite(t, (int(60 + 8 * 97 - t.width / 2), int(50 + 4 * 110 - t.height / 2)))
    return im


def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.0 + 0.05 * t / 6))
    board(c, [('king', 'b', 4, 6), ('rook', 'b', 1, 6), ('pawn', 'b', 5, 5), ('pawn', 'w', 2, 2), ('queen', 'w', 6, 3), ('king', 'w', 6, 0)], bt=880)
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    t2 = cu['hook2']
    if t < t2:
        paste(c, pill('FIDE WORLD RAPID · ISTANBUL', 'light', 38), W / 2, 330)
        paste(c, banner(('SEEDED 45TH.', 'WORLD CHAMPION.'), 150, gold_words=('CHAMPION.',)), W / 2 + sh, 590)
        paste(c, trophy(250, label='WORLD RAPID'), W / 2 + sh, 1050, scale=hit_scale(t, 0.0) * (1 + 0.03 * math.sin(t * 6)))
        paste(c, crown(140), W / 2 + sh, 850 + 6 * math.sin(t * 5))
        for i, x in enumerate((190, 890)): paste(c, flag('india', 130), x, 1210, rot=(-6, 6)[i] + 3 * math.sin(t * 4 + i))
    else:
        q2 = prog(t, t2, 0.3)
        paste(c, pill('PRANAV VENKATESH, 20', 'gold', 46), W / 2, 330, scale=0.6 + 0.4 * back(q2), alpha=eo(q2 * 1.5))
        paste(c, banner(('HOW DID HE FINISH', 'ABOVE CARLSEN?'), 120, gold_words=('CARLSEN?',)), W / 2, 580, scale=1.35 - 0.35 * eo(q2), alpha=eo(q2 * 1.5))
        pq = eo(prog(t, t2 + 0.5, 0.5)); paste(c, podium(520, 1), W / 2, 1060 + 40 * (1 - pq), alpha=pq)
        cq = prog(t, t2 + 1.0, 0.4)
        if cq > 0: on_ground(c, chess_piece('king', 'w', 110), W / 2, ground=948, scale=0.6 + 0.4 * back(cq), alpha=eo(cq))
        flash(c, t, t2)
        for i, x in enumerate((190, 890)): paste(c, flag('india', 130), x, 1210, rot=(-6, 6)[i])
    src_pill(c, 'FIDE World Rapid 2026, Istanbul, open section (Deccan Herald, 29 Dec 2026)', alpha=1, y=1400)


def s_who(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.0 + 0.03 * t / 14))
    if t < cu['who2']:
        q = prog(t, 0.2, 0.4)
        on_ground(c, chess_piece('king', 'w', 300), 330, ground=1080, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pop_in(c, flag('india', 150), 780, 560, t, 0.5, rot=4)
        pin(c, 'PRANAV VENKATESH · 20', 'gold', 50, W / 2, 440, t, 0.5)
        if t >= cu['who1b']: pin(c, 'CHESS FROM AGE 6', 'light', 46, 760, 780, t, cu['who1b'] + 0.3)
        if t >= cu['who1c']:
            pop_in(c, medal(170, 'GM', IND), 760, 970, t, cu['who1c'] + 0.3)
            pin(c, 'GRANDMASTER AT 15 · 2022', 'dark', 44, W / 2, 1200, t, cu['who1c'] + 0.6)
        src_pill(c, 'Sources: Wikipedia (Pranav V); Khel Now, Jul 2025', alpha=eo(prog(t, 0.5, 0.3)), y=1400)
        return
    if t < cu['who3']:
        q = prog(t, cu['who2'], 0.4)
        paste(c, trophy(280, label='WORLD JUNIOR'), W / 2, 790, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['who2'] + 0.4), alpha=eo(q))
        pin(c, 'WORLD JUNIOR CHAMPION · 2025', 'gold', 48, W / 2, 1150, t, cu['who2'] + 0.5)
        src_pill(c, 'Sources: Deccan Herald, 29 Dec 2026; Wikipedia (Petrovac, Mar 2025)', alpha=1, y=1400)
        return
    if t < cu['who4']:
        dim(c, 120)
        lit = 44 if t < cu['who3'] + 0.4 else 44
        q = prog(t, cu['who3'] + 0.1, 0.4)
        paste(c, seed_grid(), W / 2, 800, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        pin(c, '44 PLAYERS SEEDED ABOVE HIM', 'dark', 46, W / 2, 440, t, cu['who3'] + 0.8)
        pin(c, 'HIM: SEED No. 45', 'gold', 50, W / 2, 1180, t, cu['who3'] + 1.6)
        src_pill(c, 'Source: Deccan Herald, 29 Dec 2026 ("the 45th seed")', alpha=1, y=1400)
        return
    run = max(0, t - cu['who4'] - 0.3); q = prog(t, cu['who4'], 0.4)
    paste(c, chess_clock(560, clock_str(900 - run * 45), '15:00', 'l'), W / 2, 720, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    pin(c, '15 MINUTES A GAME', 'dark', 46, W / 2, 440, t, cu['who4'] + 0.4)
    pin(c, '13 GAMES · 3 DAYS', 'gold', 52, W / 2, 1050, t, cu['who4'] + 1.6)
    src_pill(c, 'Source: chess.com event page (15 min + 10 s)', alpha=1, y=1400)


LANES = ((560, '9'), (740, '8½'), (920, '8'), (1100, '7½'))


def tiles(c, n_w, n_d, n_l, t, t0, w=900):
    """Three count cards: wins, draws, defeats."""
    for i, (n, lab, col) in enumerate(((n_w, 'WINS', 'gold'), (n_d, 'DRAWS', 'light'), (n_l, 'DEFEATS', 'red'))):
        q = prog(t, t0 + i * 0.45, 0.35)
        if q > 0:
            card = Pen(270, 330); card.rect([3, 3, 267, 327], (20, 22, 32, 240), ol=GOLD if i == 0 else (GREY if i == 1 else RED), lw=5, r=26); im = card.img()
            b = text_img(str(n), 'anton', 170, GOLD if i == 0 else (WHITE if i == 1 else RED)); im.alpha_composite(b, (int(135 - b.width / 2), 30))
            s = ptext(lab, 38, WHITE); im.alpha_composite(s, (int(135 - s.width / 2), 262))
            paste(c, im, 210 + i * 330, 820, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, t0 + i * 0.45 + 0.3), alpha=eo(q))


def s_swiss(c, t, cu):
    c.alpha_composite(view(HALL, zoom=1.03)); dim(c, 175)
    if t < cu['dr2']:
        q = prog(t, 0.2, 0.4)
        paste(c, numcard('6 of 13', 'games drawn'), W / 2, 760, scale=(0.6 + 0.4 * back(q)) * hit_scale(t, cu['dr1'] + 1.4), alpha=eo(q))
        pin(c, "HERE'S THE TWIST", 'red', 50, W / 2, 440, t, 0.1)
        for i in range(6):
            qq = prog(t, cu['dr1'] + 1.2 + i * 0.12, 0.3)
            if qq > 0: paste(c, pill('½', 'light', 56), 165 + i * 150, 1080, scale=0.6 + 0.4 * back(qq), alpha=eo(qq))
        src_pill(c, 'Source: IANS via NationPress, 29 Dec 2026 (7 wins, 6 draws)', alpha=1, y=1400)
        return
    if t >= cu['dr6']:
        pin(c, 'PRANAV · 10 OUT OF 13', 'gold', 50, W / 2, 440, t, cu['dr6'] + 0.1)
        tiles(c, 7, 6, 0, t, cu['dr6'] + 0.1)
        stamp(c, 'UNBEATEN', W / 2, 1170, t, cu['dr6'] + 1.9, 100, RED)
        src_pill(c, 'Sources: IANS via NationPress; Deccan Herald, 29 Dec 2026', alpha=1, y=1400)
        return
    p = Pen(W, H)
    for y, lab in LANES: p.rect([150, y - 4, 1000, y + 4], (200, 192, 176), ol=None, r=4)
    c.alpha_composite(p.img())
    for y, lab in LANES: paste(c, pill(lab, 'dark', 40), 95, y - 40)
    d4 = cu['dr4']; d5 = cu['dr5']
    toks = [('w', 300, 1), ('b', 470, 1), ('w', 640, 2), ('b', 810, 2), ('w', 380, 3), ('b', 720, 3)]
    for i, (sd, x, ln) in enumerate(toks):
        y = LANES[ln][0]
        if t >= cu['dr3']:
            if i == 2: y = LANES[2][0] + (LANES[1][0] - LANES[2][0]) * eio(prog(t, cu['dr3'] + 0.3, 0.6))
            if i == 3: y = LANES[2][0] + (LANES[3][0] - LANES[2][0]) * eio(prog(t, cu['dr3'] + 0.3, 0.6))
        if t >= d5 and i == 0:
            y = LANES[1][0] + (LANES[0][0] - LANES[1][0]) * eio(prog(t, d5 + 0.4, 0.6))
        on_ground(c, chess_piece('king', sd, 130), x, ground=y)
    if t >= d5:
        q = prog(t, d5 + 0.9, 0.4)
        if q > 0: overlay(c, lambda d, lay: d.rounded_rectangle([230, LANES[0][0] - 165, 380, LANES[0][0] + 22], radius=24, outline=IND + (int(255 * q),), width=8))
    if t < cu['dr3']:
        stamp(c, 'NO KNOCKOUTS', W / 2, 1290, t, cu['dr2'] + 0.9, 90, RED)
    elif t < d4:
        pin(c, 'WIN = 1 POINT', 'gold', 44, 300, 380, t, cu['dr3'] + 0.2)
        pin(c, 'DRAW = ½', 'light', 44, 780, 380, t, cu['dr3'] + 1.1)
    elif t < d5:
        q = prog(t, d4 + 0.5, 0.4)
        if q > 0: overlay(c, lambda d, lay: d.rounded_rectangle([200, LANES[1][0] - 165, 560, LANES[1][0] + 22], radius=24, outline=GOLD + (int(255 * q),), width=8))
        pin(c, 'SAME SCORE · PLAY EACH OTHER', 'gold', 42, W / 2, 1290, t, d4 + 0.8)
    else:
        pin(c, 'NEVER LOSE: STAY NEAR THE TOP', 'gold', 42, W / 2, 1290, t, d5 + 0.8)
    src_pill(c, 'How a Swiss works: pairings by score each round (FIDE rules)', alpha=1, y=1400)


def s_last(c, t, cu):
    c.alpha_composite(view(NIGHT, zoom=1.02 + 0.02 * t / 14)); dim(c, 80, (20, 22, 32))
    l3, l4, l5 = cu['last3'], cu['last4'], cu['last5']
    if t < l5:
        pin(c, 'ROUND 13 OF 13', 'red', 50, W / 2, 360, t, 0.1)
        board(c, [('king', 'w', 4, 0), ('queen', 'w', 3, 2), ('rook', 'w', 0, 1), ('king', 'b', 6, 7), ('pawn', 'b', 5, 5), ('knight', 'b', 2, 5)], bt=760)
        pin(c, 'PRANAV · 9', 'gold', 50, 300, 1270, t, cu['last1'] + 1.4)
        if cu['last2'] <= t < l4: pin(c, 'PRAGG · 9', 'light', 50, 780, 520, t, cu['last2'] + 1.6)
        if t >= l3:
            q = prog(t, l3 + 0.2, 0.4)
            card = Pen(380, 160); card.rect([3, 3, 377, 157], (20, 22, 32, 240), ol=GOLD, lw=4, r=20); im = card.img()
            a = ptext('CARLSEN · 9', 40, WHITE); im.alpha_composite(a, (int(190 - a.width / 2), 22))
            b = ptext('another board', 30, GOLD); im.alpha_composite(b, (int(190 - b.width / 2), 96))
            paste(c, im, 790, 1260, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        if cu['last3b'] <= t < l4:
            pop_in(c, crown(120), 230, 530, t, cu['last3b'] + 0.2)
            pin(c, '6 WORLD RAPID TITLES', 'dark', 42, 420, 640, t, cu['last3b'] + 0.4)
        if t >= l4:
            pin(c, 'PRANAV HAD WHITE', 'light', 44, W / 2, 470, t, l4 + 0.2)
            pin(c, 'WON IN 48 MOVES', 'gold', 54, W / 2, 560, t, l4 + 0.9)
            flash(c, t, l4 + 1.4)
        src_pill(c, 'Sources: IANS via NationPress; Deccan Herald, 29 Dec 2026', alpha=1, y=1400)
        return
    rows = (('1', 'PRANAV VENKATESH', '10'), ('2', 'MAGNUS CARLSEN', '9½'), ('3', 'ALEXEY SARANA', '9½'))
    pop_in(c, standings('FINAL STANDINGS', rows, hot=0, hot_col=(232, 120, 30)), W / 2, 700, t, l5 + 0.05)
    pin(c, 'CARLSEN: A DRAW', 'light', 46, W / 2, 1010, t, l5 + 0.5)
    pin(c, '½ POINT SHORT', 'red', 54, W / 2, 1130, t, l5 + 1.4)
    src_pill(c, 'Sources: Deccan Herald; The Logical Indian, 29 Dec 2026 (second on tiebreak)', alpha=1, y=1400)


def s_prize(c, t, cu):
    c.alpha_composite(view(banner_hall(), zoom=1.03 + 0.02 * t / 6)); dim(c, 60)
    if t < cu['end2']:
        pop_in(c, numcard('€70,000', 'first prize'), W / 2, 700, t, 0.15)
        q = prog(t, 0.6, 0.4)
        if q > 0:
            for i in range(3): paste(c, coins(5, 140), 300 + i * 240, 1050, alpha=eo(q), scale=0.7 + 0.3 * back(q))
        src_pill(c, 'Source: Deccan Herald, 29 Dec 2026', alpha=1, y=1400)
        return
    pin(c, 'PRANAV, AFTER THE LAST GAME', 'dark', 44, W / 2, 420, t, cu['end2'] + 0.1)
    pop_in(c, quote_card(('"This is very', 'unexpected."'), 820, 76), W / 2, 760, t, cu['end2'] + 0.7)
    on_ground(c, chess_piece('king', 'w', 200), W / 2, ground=1240)
    src_pill(c, 'Sources: Deccan Herald; The Logical Indian, 29 Dec 2026', alpha=1, y=1400)


def s_anand(c, t, cu):
    c.alpha_composite(view(banner_hall('WORLD RAPID · RIYADH 2017'), zoom=1.03 + 0.02 * t / 8)); c.paste(sepia(c, 0.6)); dim(c, 70)
    q = prog(t, 0.3, 0.4)
    paste(c, medal(240, '1', IND, glow=0.6), 330, 680, scale=(0.5 + 0.5 * back(q)) * hit_scale(t, 0.9), alpha=eo(q))
    pop_in(c, calendar_page('DEC', '2017', 300, (196, 52, 44)), 790, 660, t, 0.6, rot=4)
    pin(c, 'VISWANATHAN ANAND', 'gold', 50, W / 2, 980, t, 2.0)
    if t >= cu['end3b']:
        pin(c, 'PRANAV: AGE 11', 'dark', 52, W / 2, 1110, t, cu['end3b'] + 1.6)
    src_pill(c, 'Sources: chess.com, 28 Dec 2017; Khel Now winners list; Wikipedia (born 2006)', alpha=1, y=1400)


def s_end(c, t, cu):
    k0 = cu['kick']
    if t < k0 - 0.1:
        c.alpha_composite(view(NIGHT, zoom=1.03 + 0.02 * t / 4)); dim(c, 60, (20, 22, 32))
        run = max(0, t - 0.4)
        q = prog(t, 0.1, 0.4)
        paste(c, chess_clock(560, clock_str(180 - run * 30), '3:00', 'l'), W / 2, 760, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        pin(c, 'WORLD BLITZ · STARTS TODAY', 'gold', 48, W / 2, 440, t, 0.6)
        pin(c, '3 MINUTES + 2 SECONDS', 'light', 44, W / 2, 1060, t, 1.4)
        src_pill(c, 'Sources: The Logical Indian, 29 Dec 2026; NRI Globe, 21 Dec 2026 (3+2)', alpha=1, y=1400)
        return
    c.alpha_composite(view(NIGHT, zoom=1.04 + 0.02 * (t - k0) / 4)); dim(c, 90, (20, 22, 32))
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('SEEDED 45TH.', 'BEATEN BY', 'NOBODY.'), 150, gold_words=('NOBODY.',)), W / 2, 620, scale=(1.3 - 0.3 * eo(p1)), alpha=eo(p1 * 1.4))
    flash(c, t, k0 + DURS['kick'] - 0.15)
    qbox(c, t, k0 + 1.2)


FN = {'hook': s_hook, 'who': s_who, 'swiss': s_swiss, 'last': s_last, 'prize': s_prize, 'anand': s_anand, 'end': s_end}
YEARS = {'who': '2026', 'last': '2026', 'anand': '2017'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = YEARS.get(name)
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.0)
    k = T.line_at(gt)
    if k and k != 'kick': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('hook2', (-0.1, 'rise'), (0.0, 'hit'), (1.0, 'tick'))
    add('who1', (0.5, 'hit')); add('who1b', (0.3, 'tick')); add('who1c', (0.3, 'hit')); add('who2', (0.4, 'hit'))
    add('who3', (0.8, 'tick'), (1.6, 'hit')); add('who4', (0.4, 'tick'), (1.6, 'tick'))
    add('dr1', (0.1, 'stamp'), (1.4, 'hit')); add('dr2', (0.9, 'stamp')); add('dr3', (0.2, 'tick'), (1.1, 'tick')); add('dr4', (0.8, 'hit'))
    add('dr5', (0.4, 'rise'), (0.9, 'hit')); add('dr6', (0.4, 'hit'), (0.85, 'hit'), (1.3, 'hit'), (1.9, 'stamp'))
    add('last1', (0.1, 'whoosh'), (1.4, 'tick')); add('last2', (1.6, 'tick')); add('last3', (0.2, 'hit')); add('last3b', (0.3, 'tick'))
    add('last4', (0.9, 'hit'), (1.4, 'boom')); add('last5', (0.05, 'whoosh'), (1.4, 'stamp'))
    add('end1', (0.15, 'hit'), (0.6, 'tick')); add('end2', (0.7, 'hit'))
    add('end3', (0.3, 'whoosh'), (0.9, 'hit')); add('end3b', (1.6, 'tick'))
    add('end4', (0.1, 'whoosh'), (0.6, 'hit'))
    add('kick', (0.0, 'hit'), (DURS['kick'] - 0.15, 'boom'))
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=29, drop=S_['kick'] - 0.4)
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
