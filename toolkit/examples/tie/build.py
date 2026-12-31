"""Both teams made 388, one still lost (31 Dec 2026, 7 PM): the Vijay Hazare Trophy tie of 27 Dec 2026 at Alur
(Jharkhand 388 all out, Hyderabad 388 all out, Hyderabad won the Super Over 14/0 to 7), how cricket breaks a tie,
the 2019 World Cup final (241 each, Super Over 15 each, England won on boundaries 26-17) and the ICC's 14 Oct 2019
change (Super Overs repeat in World Cup knockouts; a tied Super Over in a group stage stays a tie). Illustrated.
python3 build.py info | still <t>... | cues [names] | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/tie'
LINES = json.load(open('/home/claude/tts/tie.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('sunday', ['b1', 'b2', 'b3', 'b4']), ('chase', ['c1', 'c2', 'c3', 'c4']),
          ('super', ['d1', 'd2', 'd3', 'd4']), ('y2019', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']),
          ('rule', ['f1', 'f2', 'f4', 'f3']), ('end', ['k1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'Both teams made 388. One still lost.', 'b1': 'Sunday. Alur, near Bengaluru. The Vijay Hazare Trophy.',
            'b2': 'Jharkhand bat first. 388.', 'b3': 'Utkarsh Singh makes 150.', 'b4': 'Captain Kumar Kushagra, 127.',
            'c1': "Hyderabad's openers put on 200.", 'c2': 'Captain Abhirath Reddy smashes 120, off 72 balls.',
            'c4': '388. Level.', 'd2': 'Hyderabad make 14.', 'd3': 'Jharkhand need 15. They get 7.',
            'e2': "Lord's, 2019. New Zealand make 241.", 'e3': 'England make 241.', 'e4': 'Super Over: 15 each.',
            'e6': 'England, 26. New Zealand, 17.', 'f1': 'Three months later, the ICC scrapped the boundary count.'})

DAY = stadium_world(seed=41, screen='ALUR')
DAY2 = stadium_world(seed=44)
PLAIN = stadium_world(seed=61)
NIGHT = stadium_world(night=True, seed=47, screen='388 = 388')
LORDS = stadium_world(seed=58, screen="LORD'S")
JH = (36, 120, 74); HY = (226, 112, 36); NZ = (24, 26, 34); EN = (36, 70, 160)
KICK = 2.85   # "Today, they'd bowl again" starts here inside k1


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


@functools.lru_cache(maxsize=32)
def scoreboard(team, score, sub, col, w=760):
    if w < 600:   # narrow: name on top, score below
        p = Pen(w, 240); p.rect([3, 3, w - 3, 237], (20, 22, 32, 240), ol=GOLD, lw=4, r=24); p.rect([3, 3, 34, 237], col, lw=0, r=0)
        im = p.img(); im.alpha_composite(ptext(team, 36, (230, 226, 214)), (60, 18))
        sc = text_img(score, 'anton', 120, GOLD); im.alpha_composite(sc, (60, int(150 - sc.height / 2)))
        sb = ptext(sub, 30, (200, 196, 186)); im.alpha_composite(sb, (w - sb.width - 28, 180)); return im
    p = Pen(w, 230); p.rect([3, 3, w - 3, 227], (20, 22, 32, 240), ol=GOLD, lw=4, r=24); p.rect([3, 3, 40, 227], col, lw=0, r=0)
    im = p.img(); im.alpha_composite(ptext(team, 40, (230, 226, 214)), (70, 22))
    sc = text_img(score, 'anton', 120, GOLD); im.alpha_composite(sc, (w - sc.width - 40, int(140 - sc.height / 2)))
    im.alpha_composite(ptext(sub, 32, (200, 196, 186)), (70, 150)); return im


@functools.lru_cache(maxsize=32)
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


@functools.lru_cache(maxsize=64)
def over_card(rows, title='SUPER OVER', w=900):
    """rows = ((team, colour, balls_shown, score_text), ...): six ball slots per team, filled as they're bowled."""
    h = 120 + 170 * len(rows); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (20, 22, 32, 240), ol=GOLD, lw=4, r=26)
    for k, (team, col, n, sc) in enumerate(rows):
        y = 120 + k * 170
        p.rect([30, y, 50, y + 130], col, lw=0, r=6)
        for b in range(6):
            x = 80 + b * 84
            if b < n: p.ell([x, y + 58, x + 64, y + 122], (248, 246, 238), ol=(60, 110, 80), lw=3)
            else: p.ell([x, y + 58, x + 64, y + 122], (44, 46, 58), ol=(110, 112, 124), lw=3)
    im = p.img(); tt = text_img(title, 'anton', 64, GOLD); im.alpha_composite(tt, (int(w / 2 - tt.width / 2), 22))
    for k, (team, col, n, sc) in enumerate(rows):
        y = 120 + k * 170; im.alpha_composite(ptext(team, 36, (230, 226, 214)), (80, y))
        if sc:
            s = text_img(sc, 'anton', 110, GOLD); im.alpha_composite(s, (w - s.width - 40, int(y + 70 - s.height / 2)))
    return im


@functools.lru_cache(maxsize=64)
def boundary_card(a, b, w=920):
    """Boundaries as dots: England's 26 against New Zealand's 17, a dot per four or six."""
    h = 420; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    for row, (n, col) in enumerate(((a, EN), (b, NZ))):
        y0 = 110 + row * 160
        for i in range(n):
            x = 40 + (i % 13) * 48; y = y0 + (i // 13) * 48
            p.ell([x, y, x + 40, y + 40], col, ol=(20, 20, 24), lw=2)
    im = p.img(); tt = text_img('BOUNDARIES (FOURS AND SIXES)', 'anton', 44, INK); im.alpha_composite(tt, (int(w / 2 - tt.width / 2), 24))
    for row, (lab, n) in enumerate((('ENGLAND', a), ('NEW ZEALAND', b))):
        y0 = 110 + row * 160
        im.alpha_composite(ptext(lab, 30, (90, 84, 76)), (680, y0 - 4))
        s = text_img(str(n), 'anton', 96, GOLD_D); im.alpha_composite(s, (700, y0 + 28))
    return im


def loop_arrows(c, cx, cy, r, t, col=GOLD):
    """A circle of two arrows that keeps turning: Super Over -> tied? -> Super Over again."""
    a0 = (t * 140) % 360
    def fn(d, lay):
        for k in range(2):
            s = a0 + k * 180
            d.arc([cx - r, cy - r, cx + r, cy + r], s, s + 140, fill=col + (255,), width=16)
            e = math.radians(s + 140); ex, ey = cx + r * math.cos(e), cy + r * math.sin(e)
            tx, ty = -math.sin(e), math.cos(e)
            nx, ny = math.cos(e), math.sin(e)
            d.polygon([(ex + tx * 44, ey + ty * 44), (ex + nx * 30, ey + ny * 30), (ex - nx * 30, ey - ny * 30)], fill=col + (255,))
    overlay(c, fn)


def ball_shake(c, x, y, t, size=190):
    sh = math.sin(t * 30) * 8 * (1 - prog(t, 0, 0.4))
    paste(c, white_ball(size), x + sh, y, scale=1 + 0.06 * math.sin(t * 6), rot=-t * 220)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(NIGHT, x=210, zoom=1.0 + 0.05 * t / 5))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    if t < cu['a2']:
        paste(c, scoreboard('JHARKHAND', '388', 'all out', JH, w=470), 290 + sh, 930, scale=1 + 0.02 * math.sin(t * 5))
        paste(c, scoreboard('HYDERABAD', '388', 'all out', HY, w=470), 790 - sh, 930, scale=1 + 0.02 * math.sin(t * 5 + 1))
        paste(c, banner(('BOTH MADE 388.', 'ONE LOST.'), 140, gold_words=('388', 'LOST')), W / 2 + sh, 560, scale=1 + 0.012 * math.sin(t * 5))
        ball_shake(c, 540, 1190, t)
    else:
        dim(c, 90 * prog(t, cu['a2'], 0.3), (30, 22, 12))
        paste(c, banner(('BOTH MADE 388.', 'ONE LOST.'), 140, gold_words=('388', 'LOST')), W / 2, 420, scale=0.55)
        paste(c, scoreboard('JHARKHAND', '388', 'all out', JH, w=470), 290, 700, scale=0.9)
        paste(c, scoreboard('HYDERABAD', '388', 'all out', HY, w=470), 790, 700, scale=0.9)
        pop_in(c, banner(('WHAT BREAKS', 'A TIE?'), 130, gold_words=('TIE',)), W / 2, 1020, t, cu['a2'] + 0.1, extra=hit_scale(t, cu['a2'] + 0.6))
        ball_shake(c, 540, 1250, t + 5, 150)
    src_pill(c, 'Sources: Telangana Today; MyKhel (27 Dec 2026)', alpha=eo(prog(t, 0.6, 0.3)), y=1395)


def s_sunday(c, t, cu):
    c.alpha_composite(view(DAY, x=120 + 180 * eio(t / 12), zoom=1.02))
    pin(c, 'SUN, 27 DEC 2026', 'gold', 46, W / 2, 330, t, 0.2)
    pin(c, 'VIJAY HAZARE TROPHY', 'dark', 44, W / 2, 410, t, cu['b1'] + 2.2)
    if t >= cu['b2']:
        pop_in(c, scoreboard('JHARKHAND BAT FIRST', '388', 'all out, 49.2 overs', JH), W / 2, 590, t, cu['b2'] + 1.0, extra=hit_scale(t, cu['b2'] + 1.3))
    if t >= cu['b3']:
        on_ground(c, batter(440, shirt=JH, raise_=1 if t >= cu['b3'] + 0.6 else 0), 300, dy=40)
        pin(c, 'UTKARSH SINGH  150', 'light', 40, 300, 820, t, cu['b3'] + 0.5)
    if t >= cu['b4']:
        on_ground(c, batter(440, shirt=JH, skin=2, raise_=1 if t >= cu['b4'] + 0.8 else 0), 780, dy=40)
        pin(c, 'KUMAR KUSHAGRA (CAPT)  127', 'light', 36, 760, 880, t, cu['b4'] + 0.6)
    src_pill(c, 'Sources: Telangana Today; The Week/PTI (27 Dec 2026)', alpha=eo(prog(t, cu['b2'], 0.3)), y=1395)


def s_chase(c, t, cu):
    c.alpha_composite(view(DAY, x=300 - 160 * eio(t / 14), zoom=1.03))
    if t < cu['c3']:
        sc = '200/0' if t >= cu['c1'] + 1.4 else str(int(200 * eio(prog(t, cu['c1'] + 0.2, 1.2)))) + '/0'
        if t >= cu['c2'] + 2.6: sc = '315/5'
        sub = 'stand of 200 in 22.6 overs' if t < cu['c2'] + 2.6 else 'after 41.1 overs'
        paste(c, scoreboard('HYDERABAD CHASE 389', sc, sub, HY, w=900), W / 2, 500)
        on_ground(c, batter(440, shirt=HY, raise_=1 if t >= cu['c2'] + 0.8 else 0), 330, dy=40)
        on_ground(c, batter(440, shirt=HY, skin=2), 760, dy=40)
        if t >= cu['c2']:
            pin(c, 'ABHIRATH REDDY (CAPT)', 'light', 38, 330, 780, t, cu['c2'] + 0.3)
            pin(c, '120 OFF 72 BALLS', 'gold', 44, 330, 850, t, cu['c2'] + 1.6)
    elif t < cu['c4']:
        dim(c, 60)
        pin(c, 'LAST BALL', 'red', 60, W / 2, 380, t, cu['c3'] + 0.1)
        on_ground(c, batter(440, shirt=HY), 540 - 260 * eio(prog(t, cu['c3'] + 0.4, 1.0)), dy=40)
        # the stumps, broken on the throw
        q = prog(t, cu['c3'] + 1.5, 0.3)
        def stumps(d, lay):
            x0 = 820; y0 = GROUND + 40
            for k in range(3):
                ang = 0.5 * q * (k - 1)
                x = x0 + k * 30
                d.line([(x, y0), (x + math.sin(ang) * 200, y0 - math.cos(ang) * 200)], fill=(236, 214, 170, 255), width=14)
            if q < 1: d.line([(x0 - 6, y0 - 204), (x0 + 66, y0 - 204)], fill=(200, 160, 100, 255), width=10)
        overlay(c, stumps)
        if t < cu['c3'] + 1.5: paste(c, white_ball(70), 1100 - 260 * prog(t, cu['c3'] + 0.6, 0.9), GROUND - 120 - 120 * math.sin(math.pi * prog(t, cu['c3'] + 0.6, 0.9)))
        fstamp(c, 'RUN OUT', W / 2, 700, t, cu['c3'] + 1.5, 120, RED, rot=-6)
        flash(c, t, cu['c3'] + 1.5)
    else:
        dim(c, 80, (30, 22, 12))
        pop_in(c, scoreboard('JHARKHAND', '388', '49.2 overs', JH, w=470), 290, 560, t, cu['c4'] + 0.1)
        pop_in(c, scoreboard('HYDERABAD', '388', '50 overs', HY, w=470), 790, 560, t, cu['c4'] + 0.5)
        fstamp(c, 'TIED', W / 2, 860, t, cu['c4'] + 1.0, 170, GOLD_D, rot=-5)
    src_pill(c, 'Sources: Telangana Today; MyKhel (27 Dec 2026)', alpha=eo(prog(t, cu['c1'], 0.3)), y=1395)


def s_super(c, t, cu):
    c.alpha_composite(view(DAY2, x=200, zoom=1.0 + 0.04 * t / 10))
    dim(c, 70)
    nh = 0 if t < cu['d2'] else min(6, int((t - cu['d2']) / 0.15) + 1)
    nj = 0 if t < cu['d3'] else min(6, int((t - cu['d3'] - 0.6) / 0.15) + 1) if t >= cu['d3'] + 0.6 else 0
    sh = '14/0' if t >= cu['d2'] + 0.9 else ''
    sj = '7' if t >= cu['d3'] + 1.6 else ('NEED 15' if t >= cu['d3'] + 0.2 else '')
    if t < cu['d4']:
        rows = (('HYDERABAD (BAT FIRST)', HY, nh, sh), ('JHARKHAND', JH, nj, sj))
        pop_in(c, over_card(rows), W / 2, 620, t, 0.1)
        pin(c, 'ONE OVER EACH. SIX BALLS.', 'gold', 46, W / 2, 330, t, cu['d1'] + 1.2)
        if t >= cu['d3'] + 1.6: fstamp(c, 'HYDERABAD WIN', W / 2, 1000, t, cu['d3'] + 2.0, 110, GOLD_D, rot=-5)
        on_ground(c, person('man', shirt=HY, skin=1, h=300, wave=1 if t >= cu['d3'] + 2.0 else 0), 180, dy=20)
        on_ground(c, person('man', shirt=HY, skin=2, h=300, wave=1 if t >= cu['d3'] + 2.0 else 0), 900, dy=20)
    else:
        rows = (('TEAM A', (120, 122, 134), 6, '15'), ('TEAM B', (120, 122, 134), 6, '15'))
        paste(c, over_card(rows, title='WHAT IF...'), W / 2, 620, alpha=eo(prog(t, cu['d4'], 0.3)))
        pop_in(c, banner(('IT TIES', 'TOO?'), 150, gold_words=('TOO',)), W / 2, 1060, t, cu['d4'] + 1.0, extra=hit_scale(t, cu['d4'] + 1.5))
    src_pill(c, 'Sources: Telangana Today; MyKhel (27 Dec 2026)', alpha=eo(prog(t, cu['d2'], 0.3)), y=1395)


def s_2019(c, t, cu):
    c.alpha_composite(view(LORDS, x=100 + 220 * eio(t / 24), zoom=1.03))
    if t < cu['e2']:
        pop_in(c, trophy(300, label=''), W / 2, 760, t, 0.2)
        pin(c, 'WORLD CUP FINAL', 'gold', 60, W / 2, 420, t, cu['e1'] + 1.0)
    elif t < cu['e4']:
        dim(c, 60)
        pin(c, "LORD'S, 14 JULY 2019", 'dark', 44, W / 2, 330, t, cu['e2'] - 0.2)
        pop_in(c, scoreboard('NEW ZEALAND (BAT FIRST)', '241/8', '50 overs', NZ), W / 2, 520, t, cu['e2'] + 1.6, extra=hit_scale(t, cu['e2'] + 2.3))
        if t >= cu['e3']: pop_in(c, scoreboard('ENGLAND', '241', 'all out, 50 overs', EN), W / 2, 780, t, cu['e3'] + 0.5, extra=hit_scale(t, cu['e3'] + 0.9))
        if t >= cu['e3'] + 1.0: fstamp(c, 'TIED', W / 2, 1010, t, cu['e3'] + 1.0, 140, GOLD_D, rot=-5)
    elif t < cu['e5']:
        dim(c, 70)
        rows = (('ENGLAND (BAT FIRST)', EN, 6, '15/0'), ('NEW ZEALAND', NZ, 6, '15/1'))
        pop_in(c, over_card(rows), W / 2, 620, t, cu['e4'])
        fstamp(c, 'TIED AGAIN', W / 2, 1000, t, cu['e4'] + 1.2, 120, RED, rot=-5)
    elif t < cu['e7']:
        dim(c, 90)
        pin(c, 'TIE-BREAK: MORE BOUNDARIES WINS', 'gold', 42, W / 2, 420, t, cu['e5'] + 0.6)
        a = 0 if t < cu['e6'] else min(26, int((t - cu['e6']) / 0.04))
        b = 0 if t < cu['e6'] + 1.3 else min(17, int((t - cu['e6'] - 1.3) / 0.05))
        paste(c, boundary_card(a, b), W / 2, 720)
        if t >= cu['e6'] + 2.2: fstamp(c, 'ENGLAND WIN', W / 2, 1040, t, cu['e6'] + 2.2, 120, GOLD_D, rot=-5)
    else:
        dim(c, 100, (30, 22, 12))
        pop_in(c, card_text(('LOST THE FINAL.', 'NEVER BEATEN', 'ON RUNS.'), 800, 100, 'New Zealand: 241 and 15. England: 241 and 15.'), W / 2, 680, t, cu['e7'] + 0.2, extra=hit_scale(t, cu['e7'] + 2.6))
    src_pill(c, 'Sources: Wikipedia; cricket.com.au (14 Jul 2019)', alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)


def s_rule(c, t, cu):
    c.alpha_composite(view(PLAIN, x=320, zoom=1.06)); dim(c, 130, (30, 26, 22))
    if t < cu['f2']:
        pin(c, 'DUBAI, 14 OCT 2019', 'dark', 44, W / 2, 330, t, 0.1)
        pop_in(c, newspaper(700, mast='SPORTS DAILY', head=('BOUNDARY COUNT', 'SCRAPPED'), date='15 OCT 2019'), W / 2, 760, t, cu['f1'] + 0.6, rot=-3)
        fstamp(c, 'SCRAPPED', W / 2, 1100, t, cu['f1'] + 2.1, 120, RED, rot=-7)
    elif t < cu['f3']:
        pin(c, 'WORLD CUP SEMI-FINALS AND FINALS', 'gold', 40, W / 2, 330, t, cu['f2'] + 0.2)
        loop_arrows(c, W / 2, 760, 300, t)
        n = 1 if t < cu['f4'] else 1 + min(3, int((t - cu['f4']) / 0.55))
        paste(c, card_text(('SUPER OVER', f'NO. {n}'), 440, 70), W / 2, 700)
        paste(c, pill('TIED? GO AGAIN', 'red', 40), W / 2, 880, alpha=eo(prog(t, cu['f2'] + 1.2, 0.3)))
        if t >= cu['f4'] + 1.4: pin(c, 'UNTIL SOMEONE WINS', 'gold', 52, W / 2, 1190, t, cu['f4'] + 1.4)
    else:
        pin(c, 'GROUP STAGE', 'dark', 52, W / 2, 400, t, cu['f3'] + 0.2)
        rows = (('TEAM A', (120, 122, 134), 6, '15'), ('TEAM B', (120, 122, 134), 6, '15'))
        paste(c, over_card(rows), W / 2, 720, alpha=eo(prog(t, cu['f3'], 0.3)))
        fstamp(c, 'MATCH TIED', W / 2, 1080, t, cu['f3'] + 1.6, 120, GOLD_D, rot=-5)
    src_pill(c, 'Sources: ICC via The Tribune/PTI; ESPNcricinfo (Oct 2019)', alpha=eo(prog(t, cu['f1'], 0.3)), y=1395)


def s_end(c, t, cu):
    k0 = cu['k1']; kick = k0 + KICK
    c.alpha_composite(view(NIGHT, x=210, zoom=1.04)); dim(c, 60, (20, 22, 32))
    if t < kick:
        p1 = prog(t, k0, 0.3)
        paste(c, banner(('IN 2019, ENGLAND', 'WON ON', 'BOUNDARIES.'), 140, gold_words=('BOUNDARIES',)), W / 2, 700, scale=1.3 - 0.3 * eo(p1), alpha=eo(p1 * 1.4))
        paste(c, white_ball(160), 540, 1120, rot=-t * 200)
    else:
        paste(c, banner(('IN 2019, ENGLAND', 'WON ON', 'BOUNDARIES.'), 140, gold_words=('BOUNDARIES',)), W / 2, 420, scale=0.48)
        p2 = prog(t, kick, 0.35); paste(c, banner(("TODAY, THEY'D",), 120), W / 2, 680, scale=1.3 - 0.3 * eo(p2), alpha=eo(p2 * 1.4))
        p3 = prog(t, k0 + 3.5, 0.25)
        if p3 > 0: paste(c, banner(('BOWL AGAIN.',), 200, gold_words=('BOWL', 'AGAIN')), W / 2, 960, scale=1.6 - 0.6 * eo(p3), alpha=eo(p3 * 1.5))
        flash(c, t, k0 + 3.5)
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            q = ptext('Know a cricket fan still angry about 2019?', 40, (255, 255, 255))
            if q.width > 840: q = q.resize((840, int(q.height * 840 / q.width)), Image.LANCZOS)
            box.alpha_composite(q, (30, 26))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (30, 100)); paste(c, box, W / 2, 1270, alpha=eo(qb))


FN = {'hook': s_hook, 'sunday': s_sunday, 'chase': s_chase, 'super': s_super, 'y2019': s_2019, 'rule': s_rule, 'end': s_end}
YEAR = {'y2019': '2019', 'rule': '2019'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu)
    yr = YEAR.get(name)
    if name == 'rule' and t >= cu['f2']: yr = None
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=0.0)
    k = T.line_at(gt)
    if k and k != 'k1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    add = lambda k, *xs: ev.extend((S_[k] + dt, kind) for dt, kind in xs)
    ev += [(0.0, 'hit')]; add('a1', (1.6, 'tick')); add('a2', (0.1, 'whoosh'), (0.6, 'hit'))
    add('b1', (0.2, 'tick'), (2.2, 'tick')); add('b2', (1.3, 'hit')); add('b3', (0.6, 'tick')); add('b4', (0.8, 'tick'))
    add('c1', (0.2, 'rise'), (1.4, 'hit')); add('c2', (0.8, 'tick'), (1.6, 'tick'), (2.6, 'tick')); add('c3', (0.1, 'stamp'), (0.6, 'whoosh'), (1.5, 'hit'))
    add('c4', (0.1, 'tick'), (0.5, 'tick'), (1.0, 'stamp')); add('d1', (1.2, 'tick')); add('d2', *[(k * 0.15, 'tick') for k in range(6)], (0.9, 'hit'))
    add('d3', (0.2, 'tick'), *[(0.6 + k * 0.15, 'tick') for k in range(6)], (1.6, 'hit'), (2.0, 'stamp')); add('d4', (0.1, 'whoosh'), (1.5, 'hit'))
    add('e1', (0.2, 'rise'), (1.0, 'tick')); add('e2', (1.6, 'hit')); add('e3', (0.5, 'hit'), (1.0, 'stamp')); add('e4', (0.1, 'tick'), (1.2, 'stamp'))
    add('e5', (0.6, 'tick')); add('e6', *[(k * 0.24, 'tick') for k in range(5)], (1.3, 'tick'), (2.2, 'stamp')); add('e7', (0.2, 'hit'), (2.6, 'hit'))
    add('f1', (0.6, 'whoosh'), (2.1, 'stamp')); add('f2', (0.2, 'tick'), (1.2, 'tick')); add('f4', *[(k * 0.55, 'tick') for k in range(4)], (1.4, 'hit'))
    add('f3', (0.2, 'tick'), (1.6, 'stamp')); add('k1', (0, 'hit'), (KICK, 'hit'), (3.5, 'boom'))
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=91, drop=S_['k1'] - 0.4)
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
