"""Kohli 100 reel (14 Dec 2026, 1:30 PM): Kohli just passed Sachin (61st List A hundred, 43rd international
hundred in India) but India lost; can he ever catch Sachin's 100 international hundreds? 87 now, 13 to go,
his pace vs the ODIs left. Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/kohli100'
LINES = json.load(open('/home/claude/tts/kohli100.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('vizag', ['b1', 'b1b', 'b2', 'b3', 'b4', 'b5']),
          ('twist', ['c1', 'c2', 'c3', 'c4', 'c5']), ('hundred', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']),
          ('maths', ['e1', 'e2', 'e3', 'e4']), ('games', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']), ('end', ['g1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a2': "So can he ever catch Sachin's 100 hundreds?", 'b1': 'Sunday, Visakhapatnam.',
            'b1b': 'Kohli makes 136, off 96 balls.', 'b2': 'His 61st one-day hundred, counting domestic games.',
            'b3': "Sachin made 60. Now the record is Kohli's alone.", 'b4': "In India alone, that's 43 international hundreds.",
            'c2': "With Rohit's hundred too, India made 340.", 'c4': "Sri Lanka's Kusal Mendis and Pavan Rathnayake both hit hundreds.",
            'c5': 'They chased it down with almost 8 overs to spare.', 'd2': 'Sachin retired with 100 international hundreds.',
            'd3': '51 in Tests. 49 in one-dayers.', 'd4': 'Kohli now has 87.', 'd5': '13 to go.',
            'd6': "But he's 38, and now plays only ODIs.", 'e2': "Kohli's career pace: an ODI hundred every 5.5 innings.",
            'e3': '13 more at that pace? About 70 innings.', 'e4': 'At his peak, 2016 to 2019? About 50.',
            'f2': 'Two more against Sri Lanka. Three against Zimbabwe in January.',
            'f3': 'Tours of the West Indies and South Africa. The Asia Cup. The World Cup.',
            'f4': "Even if India reach every final, that's about 30 games.",
            'f5': "Last year, Wisden said he almost certainly won't get there."})

VIZAG = stadium_world(seed=41, screen='IND v SL')
VIZAG_N = stadium_world(night=True, seed=47, screen='1ST ODI')
NIGHT2 = stadium_world(night=True, seed=44, screen='100?')
DAY2 = stadium_world(seed=49, screen='50 OVERS')
BLUE_IN = (40, 90, 170)
ORANGE = (230, 120, 40)
TESTRED = (196, 52, 44)
LANKA = (20, 40, 110)
KICK = 2.98   # "It's the calendar." starts here inside g1


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(250, 246, 236)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
@functools.lru_cache(maxsize=64)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col)
        if tx.width > w - 40: tx = tx.resize((w - 40, int(tx.height * (w - 40) / tx.width)), Image.LANCZOS)
        im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90))
        if ty.width > w - 30: ty = ty.resize((w - 30, int(ty.height * (w - 30) / ty.width)), Image.LANCZOS)
        im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)


def lista(shown_s, shown_k, w=920):
    rows = (('SACHIN', ((49, BLUE_IN), (11, ORANGE))), ('KOHLI', ((56, BLUE_IN), (5, ORANGE))))
    return tally_card(rows, (shown_s, shown_k), w, title='ONE-DAY HUNDREDS (LIST A)')


def intl(shown_s, shown_k, ghost=False, w=920):
    rows = (('SACHIN', ((51, TESTRED), (49, BLUE_IN))), ('KOHLI', ((30, TESTRED), (56, BLUE_IN), (1, ORANGE))))
    return tally_card(rows, (shown_s, shown_k), w, cols=20, title='INTERNATIONAL HUNDREDS', rows_per=5, d_=32,
                      ghost=(100, 100) if ghost else None)


@functools.lru_cache(maxsize=4)
def legend(items, w=900):
    p = Pen(w, 70); p.rect([3, 3, w - 3, 67], (20, 22, 32, 230), ol=GOLD, lw=3, r=30)
    seg = (w - 40) / len(items)
    for k, (lab, col) in enumerate(items):
        x = 30 + k * seg
        p.ell([x, 20, x + 30, 50], col, lw=2); p.text(lab, x + 30 + (seg - 50) / 2, 35, 28, (255, 255, 255))
    return p.img()


def scoreboard(team, score, sub, col, w=700):
    p = Pen(w, 190); p.rect([3, 3, w - 3, 187], (20, 22, 32, 240), ol=GOLD, lw=4, r=24)
    p.rect([3, 3, 40, 187], col, lw=0, r=0)
    im = p.img()
    im.alpha_composite(ptext(team, 40, (230, 226, 214)), (70, 22))
    sc = text_img(score, 'anton', 110, GOLD); im.alpha_composite(sc, (w - sc.width - 40, int(95 - sc.height / 2)))
    im.alpha_composite(ptext(sub, 30, (200, 196, 186)), (70, 120))
    return im


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(VIZAG_N, x=210, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    on_ground(c, batter(440, raise_=1), 230 + sh, dy=40 - abs(math.sin(t * 5)) * 12)
    paste(c, cricket_ball(140), 820 + sh, 1060 - 18 * math.sin(t * 4), scale=hit_scale(t, 0.0, 0.35) * (1 + 0.04 * math.sin(t * 6)), rot=-t * 90)
    paste(c, banner(('KOHLI JUST', 'PASSED SACHIN.', 'AGAIN.'), 120, gold_words=('SACHIN', 'AGAIN')), W / 2 + sh, 540)
    if t >= cu['a2']:
        q = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(20, 22, 32, int(110 * eo(q)))))
        stamp(c, '100 HUNDREDS?', W / 2, 1010, t, cu['a2'] + 1.3, 96, GOLD, rot=-4)


def s_vizag(c, t, cu):
    c.alpha_composite(view(VIZAG, x=330 - 200 * eio(t / 22), zoom=1.03))
    if t < cu['b2']:
        on_ground(c, batter(440, raise_=1 if t >= cu['b1b'] + 1.2 else 0), 290, dy=40 - (abs(math.sin(t * 5)) * 12 if t >= cu['b1b'] + 1.2 else 0))
        pin(c, 'SUNDAY · 1ST ODI · VISAKHAPATNAM', 'light', 42, W / 2, 400, t, cu['b1'] + 0.1)
        if t >= cu['b1b']:
            pop_in(c, card_text(('136',), 400, 150, 'off 96 balls'), 740, 780, t, cu['b1b'] + 1.0, extra=hit_scale(t, cu['b1b'] + 1.4))
    elif t < cu['b4']:
        dim(c, 90, (250, 246, 236))
        n_s = int(60 * eo(prog(t, cu['b2'] + 0.2, 1.2)))
        n_k = int(61 * eo(prog(t, cu['b2'] + 1.0, 1.6)))
        paste(c, lista(n_s, n_k), W / 2, 680)
        pop_in(c, legend((('FOR INDIA (ODIs)', BLUE_IN), ('OTHER ONE-DAY', ORANGE))), W / 2, 990, t, cu['b2'] + 0.6)
        if t >= cu['b3']:
            pop_in(c, banner(('61 > 60',), 130, gold_words=('61',)), W / 2, 1180, t, cu['b3'] + 1.1, extra=hit_scale(t, cu['b3'] + 1.4))
    else:
        dim(c, 110, (20, 22, 32))
        pin(c, 'INTERNATIONAL HUNDREDS IN INDIA', 'light', 42, W / 2, 470, t, cu['b4'] + 0.1)
        pop_in(c, card_text(('KOHLI 43',), 520, 110), W / 2, 700, t, cu['b4'] + 1.2, extra=hit_scale(t, cu['b4'] + 1.6))
        if t >= cu['b5']:
            pop_in(c, card_text(('SACHIN 42',), 520, 110), W / 2, 960, t, cu['b5'] + 0.05)
            stamp(c, 'RECORD', W / 2 + 230, 1120, t, cu['b5'] + 0.7, 70, GREEN, rot=-6)
    src_pill(c, 'Source: IANS & PTI via The Federal (13 Dec 2026). List A = official one-day cricket incl. domestic', alpha=eo(prog(t, cu['b1b'], 0.3)), y=1395)


def s_twist(c, t, cu):
    c.alpha_composite(view(VIZAG_N, x=120 + 180 * eio(t / 16), zoom=1.02))
    if t < cu['c2']:
        dim(c, 150, (20, 22, 32))
        pop_in(c, banner(("BUT HERE'S", 'THE TWIST.'), 130, gold_words=('TWIST.',)), W / 2, 760, t, cu['c1'])
        return
    dim(c, 70, (20, 22, 32))
    if t < cu['c4']:
        pop_in(c, scoreboard('INDIA', '340', 'Kohli 136 · Rohit 116', BLUE_IN), W / 2, 560, t, cu['c2'] + 0.1)
        if t >= cu['c3']:
            pop_in(c, scoreboard('SRI LANKA', '345/4', 'in 42.1 overs', LANKA), W / 2, 800, t, cu['c3'] + 0.05)
            stamp(c, 'INDIA LOST', W / 2, 1060, t, cu['c3'] + 0.55, 110, RED, rot=-5)
    else:
        on_ground(c, batter(400, shirt=LANKA, raise_=1), 250, dy=40 - abs(math.sin(t * 5)) * 10)
        on_ground(c, batter(400, shirt=LANKA, raise_=1, skin=2), 830, dy=40 - abs(math.sin(t * 5 + 1.3)) * 10)
        if t < cu['c5']:
            pop_in(c, card_text(('MENDIS 123',), 560, 84, 'off 95 balls'), W / 2, 520, t, cu['c4'] + 1.0)
            pop_in(c, card_text(('RATHNAYAKE 119',), 560, 84, 'off 87 balls'), W / 2, 760, t, cu['c4'] + 2.2)
        else:
            pop_in(c, card_text(('WON BY 6 WICKETS',), 720, 84), W / 2, 540, t, cu['c5'] + 0.1)
            pin(c, '47 BALLS TO SPARE', 'gold', 56, W / 2, 740, t, cu['c5'] + 1.4)
    src_pill(c, 'Source: thesports247 & Gossip Lanka News (13 Dec 2026). Sri Lanka lead the series 1-0', alpha=eo(prog(t, cu['c2'], 0.3)), y=1395)


def s_hundred(c, t, cu):
    c.alpha_composite(view(DAY2, x=150 + 200 * eio(t / 18), zoom=1.02))
    if t < cu['d2']:
        dim(c, 140, (20, 22, 32))
        pop_in(c, banner(('100',), 260, gold_words=('100',)), W / 2, 760, t, cu['d1'] + 0.9, extra=hit_scale(t, cu['d1'] + 1.2))
        return
    dim(c, 90, (250, 246, 236))
    n_s = int(100 * eo(prog(t, cu['d2'] + 0.5, 2.0)))
    n_k = 0 if t < cu['d4'] else int(87 * eo(prog(t, cu['d4'] + 0.1, 1.3)))
    paste(c, intl(n_s, n_k, ghost=t >= cu['d5']), W / 2, 700)
    if t >= cu['d3']:
        pop_in(c, legend((('TESTS', TESTRED), ('ODIs', BLUE_IN), ('T20Is', ORANGE))), W / 2, 1080, t, cu['d3'] + 0.1)
    if t >= cu['d5'] and t < cu['d6']:
        stamp(c, '13 TO GO', W / 2, 1230, t, cu['d5'] + 0.1, 110, GOLD, rot=-5)
    if t >= cu['d6']:
        pin(c, 'AGE 38', 'dark', 52, 330, 1220, t, cu['d6'] + 0.4)
        pin(c, 'ODIs ONLY NOW', 'gold', 52, 730, 1220, t, cu['d6'] + 1.8)
    src_pill(c, 'Source: IANS (13 Dec 2026); SportsTak (25 Oct 2026). Sachin: 51 Test + 49 ODI', alpha=eo(prog(t, cu['d2'], 0.3)), y=1395)


def s_maths(c, t, cu):
    c.alpha_composite(view(NIGHT2, x=210, zoom=1.0 + 0.04 * t / 14))
    if t < cu['e2']:
        dim(c, 150, (20, 22, 32))
        pop_in(c, banner(("LET'S DO", 'THE MATHS.'), 130, gold_words=('MATHS.',)), W / 2, 760, t, cu['e1'])
        return
    dim(c, 60, (20, 22, 32))
    pin(c, "KOHLI'S CAREER PACE", 'light', 44, W / 2, 400, t, cu['e2'] + 0.1)
    pop_in(c, card_text(('1 ODI HUNDRED', 'EVERY 5.5 INNINGS'), 760, 80), W / 2, 590, t, cu['e2'] + 0.9, extra=hit_scale(t, cu['e2'] + 2.6))
    if t >= cu['e3']:
        pop_in(c, card_text(('13 × 5.5 ≈ 70 INNINGS',), 860, 84), W / 2, 850, t, cu['e3'] + 1.6, extra=hit_scale(t, cu['e3'] + 2.0))
    if t >= cu['e4']:
        pin(c, 'AT HIS PEAK, 2016–19', 'gold', 46, W / 2, 1030, t, cu['e4'] + 0.2)
        pop_in(c, card_text(('≈ 50 GAMES',), 560, 90, '1 hundred every 3.8 games'), W / 2, 1200, t, cu['e4'] + 2.6, extra=hit_scale(t, cu['e4'] + 3.0))
    src_pill(c, 'Source: our maths from SportsTak (Oct 2026) & IANS (Dec 2026); peak rate: Wisden (Dec 2025)', alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)


TILES = (('16 DEC', 'vs SRI LANKA'), ('19 DEC', 'vs SRI LANKA'), ('JAN 2027', 'ZIMBABWE ×3'),
         ('W. INDIES', 'TOUR (TBC)'), ('S. AFRICA', '6 ODIs (TBC)'), ('ASIA CUP', 'JUN–JUL'), ('WORLD CUP', 'OCT–NOV'))


def s_games(c, t, cu):
    c.alpha_composite(view(VIZAG, x=150 + 160 * eio(t / 24), zoom=1.02))
    dim(c, 120, (250, 246, 236))
    if t < cu['f5']:
        pin(c, 'GAMES LEFT, UP TO THE WORLD CUP FINAL', 'dark', 40, W / 2, 380, t, cu['f1'] + 0.1)
        for k, (dt, pl) in enumerate(TILES):
            t0 = cu['f2'] + 0.2 + k * 1.2 if k < 3 else cu['f3'] + 0.2 + (k - 3) * 0.9
            if k < 3: x, y, w = 200 + k * 340, 560, 300
            else: x, y, w = 165 + (k - 3) * 250, 800, 230
            if t >= t0: pop_in(c, match_tile(dt, pl, w, hot=(k == 6)), x, y, t, t0, dur=0.3)
        if t >= cu['f4']:
            pop_in(c, card_text(('≈ 30 GAMES',), 620, 120, 'even if India reach every final'), W / 2, 1110, t, cu['f4'] + 2.4, extra=hit_scale(t, cu['f4'] + 2.8))
            pin(c, 'NEEDED: 50 TO 70', 'red', 46, W / 2, 1300, t, cu['f4'] + 3.2)
        src_pill(c, 'Source: Outlook India (16 Nov 2026); Wikipedia; World Cup max 11 games: Wisden. West Indies & SA tours not yet official', alpha=eo(prog(t, cu['f2'], 0.3)), y=1395)
    else:
        pin(c, 'WISDEN, DECEMBER 2025', 'light', 44, W / 2, 420, t, cu['f5'] + 0.1)
        pop_in(c, card_text(('"ALMOST CERTAINLY', "WON'T SCORE 100\""), 840, 90, 'when he had 84 hundreds'), W / 2, 660, t, cu['f5'] + 1.0)
        if t >= cu['f6']:
            for k, (m, y) in enumerate((('JAN', '2028'), ('FEB', '2028'), ('MAR', '2028'))):
                pop_in(c, calendar_page(m, y, 300), 230 + k * 310, 1070, t, cu['f6'] + 0.3 + k * 0.35, rot=(-4, 2, 5)[k])
            pin(c, 'UNLESS HE PLAYS ON AFTER 2027', 'gold', 46, W / 2, 1300, t, cu['f6'] + 1.2)
        src_pill(c, 'Source: Wisden (3 Dec 2025), "Why Virat Kohli almost certainly won\'t score 100 international hundreds"', alpha=eo(prog(t, cu['f5'], 0.3)), y=1395)


MONTHS = (('DEC', '2026'), ('JAN', '2027'), ('MAR', '2027'), ('JUN', '2027'), ('AUG', '2027'), ('OCT', '2027'), ('NOV', '2027'))


def s_end(c, t, cu):
    c.alpha_composite(view(NIGHT2, x=210, zoom=1.04)); dim(c, 70, (20, 22, 32))
    k0 = cu['g1']; kick = k0 + KICK
    i = min(len(MONTHS) - 1, int(max(0, t - k0) / (KICK / len(MONTHS))))
    m, y = MONTHS[i]
    cal = calendar_page(m, y, 360, crossed=35 if i < len(MONTHS) - 1 else 20)
    fl = (t - k0) % (KICK / len(MONTHS)) / (KICK / len(MONTHS)) if t < kick else 1
    paste(c, cal, W / 2, 1000 if t < kick else 1040, scale=(1 if t < kick else 0.78) * (1 + 0.05 * (1 - eo(fl * 3))),
          rot=-3 + 4 * (1 - eo(fl * 3)) if t < kick else -3)
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('TOUGHEST OPPONENT:', 'NOT A BOWLER.'), 96), W / 2, 420 if t >= kick else 520,
          scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(("IT'S THE CALENDAR.",), 120, gold_words=('CALENDAR.',)), W / 2, 700, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Will Kohli play on after 2027?', 44, (255, 255, 255)), (40, 24))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'vizag': s_vizag, 'twist': s_twist, 'hundred': s_hundred, 'maths': s_maths, 'games': s_games, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total, year=None, sepia_amt=0.0)
    k = T.line_at(gt)
    if k and k != 'g1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a2'] + 0.05, 'tick'), (S_['a2'] + 1.3, 'stamp')]
    ev += [(S_['b1'] + 0.1, 'tick'), (S_['b1b'] + 1.4, 'hit'), (S_['b2'] + 0.2, 'rise'), (S_['b2'] + 0.6, 'tick'), (S_['b3'] + 1.4, 'hit'),
           (S_['b4'] + 0.1, 'tick'), (S_['b4'] + 1.6, 'hit'), (S_['b5'] + 0.05, 'tick'), (S_['b5'] + 0.7, 'stamp')]
    ev += [(S_['c1'], 'hit'), (S_['c2'] + 0.1, 'tick'), (S_['c3'] + 0.05, 'tick'), (S_['c3'] + 0.55, 'stamp'), (S_['c4'] + 1.0, 'tick'),
           (S_['c4'] + 2.2, 'tick'), (S_['c5'] + 0.1, 'tick'), (S_['c5'] + 1.4, 'hit')]
    ev += [(S_['d1'] + 1.2, 'hit'), (S_['d2'] + 0.5, 'rise'), (S_['d3'] + 0.1, 'tick'), (S_['d4'] + 0.1, 'rise'), (S_['d5'] + 0.1, 'stamp'),
           (S_['d6'] + 0.4, 'tick'), (S_['d6'] + 1.8, 'tick')]
    ev += [(S_['e1'], 'hit'), (S_['e2'] + 0.1, 'tick'), (S_['e2'] + 2.6, 'hit'), (S_['e3'] + 2.0, 'hit'), (S_['e4'] + 0.2, 'tick'), (S_['e4'] + 3.0, 'hit')]
    ev += [(S_['f1'] + 0.1, 'tick')] + [(S_['f2'] + 0.2 + k * 1.2, 'tick') for k in range(3)] + [(S_['f3'] + 0.2 + k * 0.9, 'tick') for k in range(4)]
    ev += [(S_['f4'] + 2.8, 'hit'), (S_['f4'] + 3.2, 'tick'), (S_['f5'] + 0.1, 'tick'), (S_['f5'] + 1.0, 'hit'), (S_['f6'] + 0.3, 'tick'),
           (S_['f6'] + 0.65, 'tick'), (S_['f6'] + 1.0, 'tick'), (S_['f6'] + 1.2, 'tick')]
    ev += [(S_['g1'], 'hit'), (S_['g1'] + KICK, 'hit'), (S_['g1'] + DURS['g1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=53, drop=S_['g1'] - 0.4)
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
