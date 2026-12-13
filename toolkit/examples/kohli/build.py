"""Kohli reel (13 Dec 2026, 1:30 PM): Kohli can pass Sachin today with one hundred (60 List A hundreds each),
before the 1st ODI vs Sri Lanka in Visakhapatnam (2 PM). Illustrated style, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/kohli'
LINES = json.load(open('/home/claude/tts/kohli.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('semi', ['b1', 'b2', 'b3', 'b4', 'b5']),
          ('lista', ['c1', 'c2', 'c3', 'c4', 'c4b', 'c5', 'c6', 'c7']),
          ('today', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']), ('catch', ['e1', 'e2', 'e3', 'e4', 'e5']),
          ('pace', ['f1', 'f2', 'f3']), ('end', ['g1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a2': "But didn't he pass Sachin back in 2023?", 'b1': 'He did. November 2023, a World Cup semi-final in Mumbai.',
            'b2': 'Kohli hit his 50th ODI hundred.', 'b3': "One more than Sachin's 49.",
            'c1': 'Count every official 50-over match.', 'c3': 'Cricket calls it List A.', 'c4': 'Sachin made 60 hundreds in it.',
            'c4b': '49 for India. 11 in other one-day games.', 'c6': 'An unbeaten 139.', 'c7': 'Sixty each. One more, and the record is his alone.',
            'd2': 'Visakhapatnam. 8 ODIs here. 3 hundreds.', 'd3': 'He averages 108 at this ground.',
            'd5': 'He has 10 ODI hundreds against them.', 'd6': 'January 2023: 166 not out.', 'd7': 'India won by 317 runs. A world record.',
            'e2': "He's 38 now, and plays only ODIs.", 'e3': 'Last month in New Zealand: 86 runs in 4 innings.',
            'e5': 'The first ball is at 2 PM, today.', 'f1': 'Sachin needed 538 innings for his 60.', 'f2': 'Kohli needed 338.',
            'f3': '200 fewer.'})

VIZAG = stadium_world(seed=41, screen='IND v SL')
MUMBAI = stadium_world(night=True, seed=44, screen='SEMI-FINAL')
NIGHT2 = stadium_world(night=True, seed=47, screen='1ST ODI')
DAY2 = stadium_world(seed=49, screen='50 OVERS')
BLUE_IN = (40, 90, 170)
ORANGE = (230, 120, 40)
LANKA = (20, 40, 110)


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
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)


def tally(shown_s, shown_k, w=920):
    rows = (('SACHIN', ((49, BLUE_IN), (11, ORANGE))), ('KOHLI', ((55, BLUE_IN), (5, ORANGE))))
    return tally_card(rows, (shown_s, shown_k), w, title='ONE-DAY HUNDREDS (LIST A)')


def legend(w=860):
    p = Pen(w, 70); p.rect([3, 3, w - 3, 67], (20, 22, 32, 230), ol=GOLD, lw=3, r=30)
    p.ell([30, 20, 60, 50], BLUE_IN, lw=2); p.text('FOR INDIA (ODIs)', 200, 35, 28, (255, 255, 255))
    p.ell([400, 20, 430, 50], ORANGE, lw=2); p.text('OTHER ONE-DAY GAMES', 600, 35, 28, (255, 255, 255))
    return p.img()


def ball_flight(c, t, t0, dur, x0, y0, x1, y1, w=80):
    q = clamp((t - t0) / dur)
    if q <= 0 or q >= 1: return
    x = x0 + (x1 - x0) * q; y = y0 + (y1 - y0) * q - 260 * math.sin(q * math.pi)
    paste(c, cricket_ball(w), x, y, rot=-t * 400)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(VIZAG, x=210, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    on_ground(c, batter(420, raise_=0), 200 + sh, dy=40)
    swing = 30 * math.sin(t * 2.2)
    paste(c, cricket_bat(430), 600 + sh, 1050, rot=-28 + swing * 0.4)
    paste(c, cricket_ball(130), 820 + sh, 1030 - 18 * math.sin(t * 4), scale=hit_scale(t, 0.0, 0.35) * (1 + 0.04 * math.sin(t * 6)), rot=-t * 90)
    paste(c, banner(('KOHLI CAN PASS', 'SACHIN TODAY'), 128, gold_words=('SACHIN', 'TODAY')), W / 2 + sh, 500)
    t1 = cu['a1'] + 1.65
    if t >= t1: pin(c, 'WITH ONE HUNDRED', 'gold', 56, W / 2, 760, t, t1)
    if t >= cu['a2']:
        q = prog(t, cu['a2'], 0.3)
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(20, 22, 32, int(110 * eo(q)))))
        stamp(c, 'ALREADY, IN 2023?', W / 2, 1000, t, cu['a2'] + 0.5, 80, RED, rot=-4)


def s_semi(c, t, cu):
    c.alpha_composite(view(MUMBAI, x=210 + 120 * eio(t / 16), zoom=1.02))
    year_pill(c, '2023')
    if t < cu['b5']:
        up = 1 if t >= cu['b2'] + 0.6 else 0
        on_ground(c, batter(440, raise_=up), 300, dy=40 - (abs(math.sin(t * 5)) * 14 if up else 0))
        pin(c, 'WORLD CUP 2023 · MUMBAI', 'light', 44, W / 2, 680, t, cu['b1'] + 1.0)
        if t >= cu['b2'] and t < cu['b3']:
            pop_in(c, card_text(('50',), 360, 150, 'ODI hundreds'), 760, 860, t, cu['b2'] + 0.6, extra=hit_scale(t, cu['b2'] + 1.0))
        if t >= cu['b3'] and t < cu['b4']:
            pop_in(c, card_text(('KOHLI 50',), 440, 90), 720, 720, t, cu['b3'] + 0.05)
            pop_in(c, card_text(('SACHIN 49',), 440, 90), 720, 960, t, cu['b3'] + 0.5)
            if t >= cu['b3'] + 1.0: stamp(c, 'RECORD', 720, 1140, t, cu['b3'] + 1.0, 70, GREEN, rot=-6)
        if t >= cu['b4']:
            q = prog(t, cu['b4'], 0.6)
            overlay(c, lambda d, lay: d.ellipse([600, 560, 1000, 900], fill=(255, 244, 190, int(120 * eo(q)))))
            pin(c, 'SACHIN WAS WATCHING', 'gold', 44, 760, 980, t, cu['b4'] + 0.5)
        src_pill(c, 'Source: Al Jazeera & Sky Sports (15 Nov 2023)', alpha=eo(prog(t, cu['b1'] + 1.0, 0.3)), y=1395)
    else:
        dim(c, 150, (20, 22, 32))
        pop_in(c, banner(('BUT ANOTHER', 'SACHIN RECORD', 'STILL STANDS.'), 110, gold_words=('STANDS.',)), W / 2, 760, t, cu['b5'])


def s_lista(c, t, cu):
    c.alpha_composite(view(DAY2, x=150 + 200 * eio(t / 30), zoom=1.02))
    dim(c, 80, (250, 246, 236))
    if t < cu['c4']:
        pin(c, 'EVERY OFFICIAL 50-OVER MATCH', 'dark', 44, W / 2, 400, t, cu['c1'] + 0.1)
        if t >= cu['c2']:
            pop_in(c, card_text(('FOR INDIA',), 420, 70), 300, 640, t, cu['c2'] + 0.1, rot=-3)
            pop_in(c, card_text(('FOR STATES',), 420, 70), 780, 640, t, cu['c2'] + 1.3, rot=3)
        if t >= cu['c3']:
            pop_in(c, banner(('LIST A',), 170, gold_words=('A',)), W / 2, 960, t, cu['c3'] + 0.9, extra=hit_scale(t, cu['c3'] + 1.2))
        src_pill(c, 'List A = official one-day (50-over) cricket: internationals plus domestic one-day games', alpha=eo(prog(t, cu['c3'], 0.3)), y=1395)
    else:
        n_s = int(60 * eo(prog(t, cu['c4'] + 0.3, 1.6)))
        n_k = 0 if t < cu['c5'] else int(60 * eo(prog(t, cu['c5'] + 1.2, 1.6)))
        paste(c, tally(n_s, n_k), W / 2, 700)
        if t >= cu['c4b']: pop_in(c, legend(), W / 2, 1010, t, cu['c4b'] + 0.1)
        if t >= cu['c5'] and t < cu['c7']:
            pin(c, 'LEVEL: 27 SEP 2026 · vs WEST INDIES', 'gold', 40, W / 2, 1090, t, cu['c5'] + 0.4)
        if t >= cu['c6'] and t < cu['c7']:
            pop_in(c, card_text(('139*',), 360, 90, 'off 88 balls'), W / 2, 1245, t, cu['c6'] + 0.4, extra=hit_scale(t, cu['c6'] + 0.8))
        if t >= cu['c7']:
            q = prog(t, cu['c7'], 0.35)
            pop_in(c, banner(('60 = 60',), 130, gold_words=('60',)), W / 2, 1170, t, cu['c7'])
            if t >= cu['c7'] + 1.3: pin(c, '+1 = THE RECORD', 'gold', 52, W / 2, 1335, t, cu['c7'] + 1.3)
        src_pill(c, 'Source: Wisden (28 Sep 2026); News24 (6 Dec 2026). Sachin 49 ODI + 11 other; Kohli 55 + 5', alpha=eo(prog(t, cu['c4'], 0.3)), y=1395)


def s_today(c, t, cu):
    c.alpha_composite(view(VIZAG, x=330 - 220 * eio(t / 26), zoom=1.03))
    if t < cu['d4']:
        on_ground(c, batter(400), 860, dy=40 + walk_y(t) * 0.5)
        pin(c, 'TODAY · VISAKHAPATNAM', 'light', 46, W / 2, 400, t, cu['d1'] + 0.1)
        if t >= cu['d2']:
            pop_in(c, card_text(('8 ODIs', '3 HUNDREDS'), 480, 84), 380, 760, t, cu['d2'] + 1.0)
        if t >= cu['d3']:
            pop_in(c, card_text(('AVG 108',), 480, 110, 'runs per dismissal here'), 380, 1110, t, cu['d3'] + 0.9, extra=hit_scale(t, cu['d3'] + 1.3))
        src_pill(c, 'Source: Deccan Herald (12 Dec 2026): 652 runs in 8 ODIs at Visakhapatnam, average 108.67', alpha=eo(prog(t, cu['d2'], 0.3)), y=1395)
    elif t < cu['d6']:
        dim(c, 90, (20, 22, 32))
        pop_in(c, card_text(('vs SRI LANKA',), 640, 100, col=LANKA), W / 2, 500, t, cu['d4'] + 0.7)
        if t >= cu['d5']:
            for i in range(10):
                pop_in(c, cricket_ball(84), 170 + (i % 5) * 185, 820 + (i // 5) * 150, t, cu['d5'] + 0.15 + i * 0.12, dur=0.3)
            pin(c, '10 ODI HUNDREDS AGAINST THEM', 'gold', 46, W / 2, 1150, t, cu['d5'] + 1.3)
        src_pill(c, 'Source: Outlook India (27 Sep 2026): 10 ODI hundreds vs Sri Lanka, 10 vs West Indies', alpha=eo(prog(t, cu['d5'], 0.3)), y=1395)
    else:
        year_pill(c, '2023')
        on_ground(c, batter(420, raise_=1), 250, dy=40 - abs(math.sin(t * 5)) * 12)
        pop_in(c, card_text(('166*',), 600, 140, 'Thiruvananthapuram · Jan 2023'), 680, 700, t, cu['d6'] + 1.2, extra=hit_scale(t, cu['d6'] + 1.6))
        if t >= cu['d7']:
            pop_in(c, card_text(('WON BY 317 RUNS',), 760, 80), W / 2, 1000, t, cu['d7'] + 1.0)
            if t >= cu['d7'] + 2.6: pin(c, 'A WORLD RECORD MARGIN', 'gold', 52, W / 2, 1170, t, cu['d7'] + 2.6, rot=-3)
        src_pill(c, 'Source: Sky Sports & Business Today (15 Jan 2023)', alpha=eo(prog(t, cu['d6'], 0.3)), y=1395)


def s_catch(c, t, cu):
    c.alpha_composite(view(VIZAG, x=120 + 160 * eio(t / 14), zoom=1.02))
    if t < cu['e2']:
        dim(c, 150, (20, 22, 32))
        pop_in(c, banner(("BUT HERE'S", 'THE CATCH.'), 130, gold_words=('CATCH.',)), W / 2, 760, t, cu['e1'])
    elif t < cu['e4']:
        on_ground(c, batter(400), 920, dy=40)
        pop_in(c, card_text(('AGE 38',), 400, 110), 330, 720, t, cu['e2'] + 0.4)
        pin(c, 'ODIs ONLY NOW', 'dark', 44, 330, 900, t, cu['e2'] + 1.6)
        if t >= cu['e3']:
            pin(c, 'NEW ZEALAND, LAST MONTH', 'light', 40, W / 2, 1010, t, cu['e3'] + 0.1)
            pop_in(c, card_text(('86 RUNS · 4 INNINGS',), 760, 80), W / 2, 1170, t, cu['e3'] + 1.6, extra=hit_scale(t, cu['e3'] + 2.0))
        src_pill(c, 'Source: Deccan Herald (12 Dec 2026): one fifty, 74 in Auckland; Rohit and Kohli 116 runs in 8 innings', alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)
    else:
        dim(c, 60, (20, 22, 32))
        pin(c, 'THE SERIES: 3 ODIs', 'light', 46, W / 2, 980, t, cu['e4'] + 0.1)
        for k, (dt, pl) in enumerate((('13 DEC', 'VIZAG'), ('16 DEC', 'BENGALURU'), ('19 DEC', 'AHMEDABAD'))):
            hot = k == 0 and t >= cu['e5']
            pop_in(c, match_tile(dt, pl, 320, hot=hot), 195 + k * 345, 770, t, cu['e4'] + 0.4 + k * 0.3, extra=hit_scale(t, cu['e5'] + 0.1) if k == 0 else 1)
        if t >= cu['e5']:
            pin(c, 'TODAY · FIRST BALL 2 PM', 'gold', 56, W / 2, 1110, t, cu['e5'] + 0.2)
        src_pill(c, 'Source: BCCI & Times of India via Yahoo (12 Dec 2026); Deccan Herald (12 Dec 2026)', alpha=eo(prog(t, cu['e4'], 0.3)), y=1395)


def s_pace(c, t, cu):
    c.alpha_composite(view(NIGHT2, x=210, zoom=1.0 + 0.04 * t / 9))
    dim(c, 30, (20, 22, 32))
    pin(c, 'INNINGS TO 60 ONE-DAY HUNDREDS', 'light', 40, W / 2, 400, t, cu['f1'] + 0.1)
    pk = 0.0 if t < cu['f2'] else eo(prog(t, cu['f2'] + 0.3, 1.4))
    ps = eo(prog(t, cu['f1'] + 0.5, 2.2))
    # two bars drawn by hand so each grows on its own line
    def bar(name, val, p, y, col):
        bw = int(760 * val / 538 * p)
        def fn(d, lay):
            d.rounded_rectangle([160, y, 160 + max(bw, 6), y + 90], radius=16, fill=col + (255,), outline=INK + (255,), width=4)
        if p > 0: overlay(c, fn)
        paste(c, ptext(name, 40, (255, 255, 255)), 160, y - 40, anchor='l')
        if p > 0.05: paste(c, ptext(str(int(round(val * p))), 52, (255, 255, 255)), 170 + max(bw, 6) + 10, y + 45, anchor='l')
    bar('SACHIN', 538, ps, 620, BLUE_IN)
    if t >= cu['f2']: bar('KOHLI', 338, pk, 860, GOLD)
    if t >= cu['f3']:
        stamp(c, '200 FEWER', W / 2, 1150, t, cu['f3'] + 0.05, 110, GOLD, rot=-5)
    src_pill(c, 'Source: Wisden (28 Sep 2026): List A innings to 60 hundreds', alpha=eo(prog(t, cu['f1'] + 0.5, 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(NIGHT2, x=210, zoom=1.04)); dim(c, 60, (20, 22, 32))
    paste(c, cricket_bat(330), 420, 1330, rot=-30); paste(c, cricket_ball(100), 640, 1340, scale=1 + 0.03 * math.sin(t * 5))
    k0 = cu['g1']; kick = k0 + 2.82   # "Today, another can."
    p1 = prog(t, k0, 0.3)
    paste(c, banner(('IN 2023, ONE SACHIN', 'RECORD FELL.'), 96), W / 2, 450 if t >= kick else 600,
          scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('TODAY,', 'ANOTHER CAN.'), 160, gold_words=('ANOTHER', 'CAN.', 'TODAY,')), W / 2, 800, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Will Kohli get his 61st today?', 44, (255, 255, 255)), (40, 24))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1120, alpha=eo(qb))


FN = {'hook': s_hook, 'semi': s_semi, 'lista': s_lista, 'today': s_today, 'catch': s_catch, 'pace': s_pace, 'end': s_end}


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
    ev += [(0.03, 'hit'), (S_['a1'] + 1.65, 'tick'), (S_['a2'] + 0.5, 'stamp')]
    ev += [(S_['b1'] + 1.0, 'tick'), (S_['b2'] + 0.6, 'rise'), (S_['b2'] + 1.0, 'hit'), (S_['b3'] + 0.05, 'tick'), (S_['b3'] + 0.5, 'tick'),
           (S_['b3'] + 1.0, 'stamp'), (S_['b4'] + 0.5, 'tick'), (S_['b5'], 'hit')]
    ev += [(S_['c1'] + 0.1, 'tick'), (S_['c2'] + 0.1, 'tick'), (S_['c2'] + 1.3, 'tick'), (S_['c3'] + 1.2, 'hit'), (S_['c4'] + 0.3, 'rise'),
           (S_['c4b'] + 0.1, 'tick'), (S_['c5'] + 0.4, 'tick'), (S_['c5'] + 1.2, 'rise'), (S_['c6'] + 0.8, 'hit'), (S_['c7'], 'hit'), (S_['c7'] + 1.3, 'tick')]
    ev += [(S_['d1'] + 0.1, 'tick'), (S_['d2'] + 1.0, 'tick'), (S_['d3'] + 1.3, 'hit'), (S_['d4'] + 0.7, 'hit'), (S_['d5'] + 0.15, 'rise'),
           (S_['d5'] + 1.3, 'tick'), (S_['d6'] + 1.6, 'hit'), (S_['d7'] + 1.0, 'tick'), (S_['d7'] + 2.6, 'stamp')]
    ev += [(S_['e1'], 'hit'), (S_['e2'] + 0.4, 'tick'), (S_['e2'] + 1.6, 'tick'), (S_['e3'] + 2.0, 'hit'), (S_['e4'] + 0.4, 'tick'),
           (S_['e4'] + 0.7, 'tick'), (S_['e4'] + 1.0, 'tick'), (S_['e5'] + 0.2, 'hit')]
    ev += [(S_['f1'] + 0.5, 'rise'), (S_['f2'] + 0.3, 'rise'), (S_['f3'] + 0.05, 'stamp')]
    ev += [(S_['g1'], 'hit'), (S_['g1'] + 2.82, 'hit'), (S_['g1'] + DURS['g1'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=37, drop=S_['g1'] - 0.4)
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
