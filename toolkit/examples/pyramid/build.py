"""Pyramid scheme reel (9 Dec 2026, 1:30 PM): first reel in the illustrated style and the 90-150 s format.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/pyramid'
LINES = json.load(open('/home/claude/tts/pyramid.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('pyramid', ['b1', 'b2', 'b3', 'b4', 'b5']),
          ('maths', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']), ('case', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7']),
          ('spot', ['e1', 'e2', 'e3', 'e4', 'e5']), ('end', ['f1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP['c3'] = 'Level 10 needs about 500 people.'
CAP['c4'] = 'Level 20? Over 5 lakh.'
CAP['c5'] = "By level 32, you'd need more people than live in India."
CAP['d5'] = 'More than 2 lakh users. About ₹500 crore in losses (estimated).'
CAP['d7'] = 'In late November, the ED attached about ₹64 crore of property.'
CAP['f1'] = 'Every pyramid ends the same way. It runs out of friends.'

WORLD = street_world(('GENERAL STORE', 'MOBILE SHOP', 'SWEETS', 'DHABA', 'TAILOR', 'KIRANA STORE'), width=1500, seed=2)
HILLS = street_world(('GENERAL STORE', 'DHABA', 'MOBILE SHOP', 'CLOTH HOUSE', 'SWEETS'), width=1500, seed=4, backdrop='hills')
PALE = sky(W, H, (240, 236, 226), (220, 226, 230))
OFFER = ('Pay once.', 'Bring 2 friends.', 'Get RICH!')
BLUE_P = (90, 130, 190)


def ground_strip(c):
    paste(c, road(W, H - GROUND), W / 2, GROUND + (H - GROUND) / 2)


def s_hook(c, t, cu):
    c.alpha_composite(view(WORLD, x=120 + 60 * t / 8))
    pulse = 1 + 0.025 * math.sin(t * 6)
    shown = 3 if t >= cu['a2'] else 1 + int(t / 0.5) if t < 1.0 else 3
    shown = 3 if t > 0.6 else 1 + int(t / 0.3)
    paste(c, phone(400, OFFER, shown, crack_p=round(eo(prog(t, cu['a3'] + 0.9, 0.35)), 2)), 300, 1075, scale=pulse)
    on_ground(c, person('man', (46, 124, 84), skin=1), 800, dy=24)
    on_ground(c, person('woman', (180, 70, 90), skin=0), 920, dy=24)
    # frame 0: giant turn text, already on screen
    b = banner(('BRING 2 FRIENDS.', 'GET RICH.'), 118, gold_words=('RICH',))
    sh = math.sin(t * 30) * 6 * (1 - prog(t, 0, 0.35))
    paste(c, b, W / 2 + sh, 415, scale=1.0)
    q = prog(t, cu['a3'], 0.35)
    if q > 0: paste(c, pill('So why does it always collapse?', 'red', 40), W / 2, 640, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def s_pyramid(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    q = prog(t, cu['b1'], 0.4)
    paste(c, pill('PYRAMID SCHEME', 'dark', 46), W / 2, 330, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    pyr = prog(t, cu['b1'] + 0.3, cu['b4'] + DURS['b4'] - cu['b1'])
    pyramid(c, W / 2, 470, 5, pyr, col=BLUE_P, new_col=BLUE_P)
    # b2: no product
    if cu['b2'] <= t < cu['b3'] + 0.4:
        a = eo(prog(t, cu['b2'], 0.3)) * (1 - prog(t, cu['b3'] + 0.1, 0.3))
        paste(c, pill('No product to sell', 'light', 40), W / 2, 1180, alpha=a)
        overlay(c, lambda d, lay: cross(d, W / 2 - 250, 1180, 50), a)
    if t >= cu['b3']:
        a = eo(prog(t, cu['b3'], 0.3))
        paste(c, pill('You earn from the people you bring in', 'gold', 36), W / 2, 1180, alpha=a * (1 - prog(t, cu['b5'], 0.3)))
    if t >= cu['b5']:
        coin_flow(c, [(140, 1060), (260, 760), (W / 2 - 60, 470)], t, n=4, speed=0.6)
        coin_flow(c, [(W - 140, 1060), (W - 260, 760), (W / 2 + 60, 470)], t + 0.3, n=4, speed=0.6)
        paste(c, pill('Money flows UP', 'red', 42), W / 2, 1180, scale=0.6 + 0.4 * back(prog(t, cu['b5'], 0.35)), alpha=eo(prog(t, cu['b5'], 0.3)))
        n = 1 + int(min(6, (t - cu['b5']) * 2.5))
        paste(c, coins(n, 80), W / 2 + 120, 420)


def crowd(c, n_rows, col, alpha=1.0, y0=530, y1=1330):
    """Fill rows of tiny people from the top down, n_rows of them (the 'every level doubles' visual)."""
    im = icon_person(col, 34); rows = int((y1 - y0) / 50)
    for r in range(min(rows, n_rows)):
        for k in range(21):
            paste(c, im, 70 + k * 47 + (r % 2) * 23, y0 + r * 50, alpha=alpha)


def s_maths(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    lv = 1; cnt = ''
    if t >= cu['c3']: lv, cnt = 10, '512 PEOPLE'
    if t >= cu['c4']: lv, cnt = 20, '5 LAKH+ PEOPLE'
    if t >= cu['c5']: lv, cnt = 32, 'MORE THAN INDIA'
    if t < cu['c3']:
        q = prog(t, cu['c2'], 0.4)
        pyramid(c, W / 2, 560, 4, 1.0, col=BLUE_P, new_col=BLUE_P)
        if q > 0: paste(c, pill('Every level: 2x the people', 'dark', 44), W / 2, 380, scale=0.6 + 0.4 * back(q), alpha=eo(q))
        if t < cu['c2']: paste(c, pill('Forever?', 'light', 54), W / 2, 380, alpha=eo(prog(t, 0.1, 0.3)))
    else:
        rows = {10: 3, 20: 9, 32: 18}[lv]
        grow = prog(t, max(cu['c3'], cu['c4'] if lv >= 20 else 0, cu['c5'] if lv >= 32 else 0), 0.6)
        grey = prog(t, cu['c6'], 0.6)
        col = (196, 62, 52) if lv == 32 else BLUE_P
        if grey > 0: col = tuple(int(a * (1 - grey) + b * grey) for a, b in zip(col, (170, 168, 164)))
        crowd(c, int(rows * (0.3 + 0.7 * eo(grow))) if lv < 32 or t < cu['c6'] else rows, col)
        card = Image.new('RGBA', (760, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([0, 0, 759, 229], radius=26, fill=(252, 250, 246, 245), outline=INK + (255,), width=5)
        card.alpha_composite(ptext(f'LEVEL {lv}', 64, INK), (40, 22))
        num = text_img(cnt, 'anton', 92, (196, 62, 52) if lv == 32 else (46, 124, 84))
        card.alpha_composite(num, (40, 110))
        paste(c, card, W / 2, 360, scale=1 + 0.06 * (1 - eo(prog(t, max(cu['c3'], cu['c4'] if lv >= 20 else 0, cu['c5'] if lv >= 32 else 0), 0.3))))
        if t >= cu['c6']:
            paste(c, pill('No new people. No new money.', 'dark', 40), W / 2, 1230, alpha=eo(prog(t, cu['c6'] + 0.6, 0.3)))
        if t >= cu['c7']:
            overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(244, 240, 230, int(255 * eo(prog(t, cu['c7'], 0.3))))))
            pyramid(c, W / 2, 560, 4, 1.0, col=BLUE_P, new_col=(196, 62, 52))
            stamp(c, 'PAID', W / 2 + 190, 560, t, cu['c7'] + 0.3, 70, (46, 124, 84))
            stamp(c, 'LOSE', W / 2, 1100, t, cu['c7'] + 1.9, 90, RED)


def s_case(c, t, cu):
    c.alpha_composite(view(HILLS, x=100 + 160 * eio(t / 30)))
    q = prog(t, 0.05, 0.35)
    paste(c, pill('ED investigation, 2026', 'dark', 40), W / 2, 330, alpha=eo(q))
    if cu['d2'] <= t < cu['d4']:
        a = eo(prog(t, cu['d2'], 0.4)) * (1 - prog(t, cu['d4'] - 0.3, 0.3))
        paste(c, token('KRO', 220), 300, 640 + 18 * math.sin(t * 3), alpha=a, scale=0.6 + 0.4 * back(prog(t, cu['d2'], 0.4)))
        paste(c, pill('Korvio Coin (KRO)', 'light', 36), 300, 800, alpha=a)
        if t >= cu['d3']:
            paste(c, pill('"Assured high returns"', 'gold', 38), 700, 520, alpha=a * eo(prog(t, cu['d3'], 0.3)), scale=0.7 + 0.3 * back(prog(t, cu['d3'], 0.4)))
            for i in range(4):
                qq = eo(prog(t, cu['d3'] + 0.8 + i * 0.25, 0.3))
                on_ground(c, person(['man', 'woman', 'elder', 'man'][i], SIGNS[i], skin=i), 560 + i * 120, dy=24, alpha=qq * a)
    if cu['d4'] <= t < cu['d5']:
        a = eo(prog(t, cu['d4'], 0.3)) * (1 - prog(t, cu['d5'] - 0.25, 0.25))
        for i in range(4): on_ground(c, person(['man', 'woman', 'elder', 'man'][i], SIGNS[i], skin=i, h=230), 140 + i * 130, dy=24, alpha=a)
        on_ground(c, person('office', (60, 60, 72), skin=1, h=280), 760, dy=24, alpha=a)
        paste(c, pill('Team leader', 'light', 30), 760, 1000, alpha=a)
        coin_flow(c, [(160, 1200), (500, 1200), (740, 1150)], t, n=5, speed=0.5, img=note('₹', 120))
        coin_flow(c, [(780, 1080), (820, 760), (860, 450)], t + 0.2, n=3, speed=0.5, img=note('₹', 120))
        arrow(c, 900, 1000, 900, 470, prog(t, cu['d4'] + 0.6, 0.6), col=RED, lw=12)
        paste(c, pill('Up the chain', 'red', 34), 900, 420, alpha=a * eo(prog(t, cu['d4'] + 1.0, 0.3)))
    if t >= cu['d5']:
        ls = ['2.48 lakh+ users', 'About ₹500 crore lost (est.)', 'Scheme "fictitious"', '₹63.79 crore property attached']
        n = 2 if t < cu['d6'] else (3 if t < cu['d7'] else 4)
        pc = (n - 1) / 4 + 0.25 * prog(t, [cu['d5'], cu['d5'], cu['d6'], cu['d7']][n - 1], 0.4)
        sl = eo(prog(t, cu['d5'], 0.45))
        paste(c, clipboard('ED CASE FILE', ls, round(min(1, pc), 2), w=640, title_col=(196, 62, 52), ts=1.45), W / 2 + 900 * (1 - sl), 820)
    if cu['d6'] <= t:
        pq = prog(t, cu['d6'] + 2.0, 3.0)
        if 0 < pq < 1:
            paste(c, airplane(260), -150 + 1400 * pq, 560 - 160 * pq, rot=8)
        paste(c, pill('Fled to Dubai, ED says', 'dark', 34), W / 2, 1255, alpha=eo(prog(t, cu['d6'] + 2.2, 0.3)) * (1 - prog(t, cu['d7'], 0.3)))
    if t >= cu['d7']:
        stamp(c, 'ATTACHED', W / 2, 1255, t, cu['d7'] + 1.6, 70, RED, rot=-6)
    src_pill(c, 'Source: Enforcement Directorate via IANS & Nation Press, 30 Nov 2026', alpha=eo(prog(t, cu['d4'], 0.3)))


def s_spot(c, t, cu):
    c.alpha_composite(view(WORLD, x=300)); overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(250, 246, 236, 150)))
    q = prog(t, 0.05, 0.4)
    paste(c, pill('How to spot one', 'dark', 46), W / 2, 330, scale=0.6 + 0.4 * back(q), alpha=eo(q))
    ls = ['You earn by recruiting', 'Returns are "guaranteed"', "Paid from the next person's money"]
    n = 0
    for k, i in (('e2', 1), ('e3', 2), ('e4', 3)):
        if t >= cu[k]: n = i
    pc = n / 3 if n else 0
    paste(c, clipboard('RED FLAGS', ls, round(pc, 2), w=720, title_col=(196, 62, 52), ts=1.7), W / 2, 830, alpha=eo(prog(t, cu['e1'] + 0.3, 0.4)))
    if t >= cu['e5']:
        g = prog(t, cu['e5'] + 0.2, 0.35)
        paste(c, gavel(300), W / 2 + 230, 1180, rot=40 * (1 - eo(g)) - 10 * math.sin(min(1, g) * math.pi))
        paste(c, pill('Banned in India', 'red', 44), W / 2 - 150, 1230, scale=0.6 + 0.4 * back(prog(t, cu['e5'] + 0.5, 0.35)), alpha=eo(prog(t, cu['e5'] + 0.5, 0.3)))
    src_pill(c, 'Source: Consumer Protection (Direct Selling) Rules, 2021', alpha=eo(prog(t, cu['e5'], 0.3)))


def s_end(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    fall = prog(t, cu['f1'] + 0.6, 1.2)
    pyramid(c, W / 2, 730, 5, 1.0, col=BLUE_P, new_col=(196, 62, 52))
    if fall > 0:  # bottom row crumbles: grey wash over it
        overlay(c, lambda d, lay: d.rectangle([0, 730 + 4 * 92 - 50, W, 730 + 4 * 92 + 70], fill=(250, 248, 240, int(220 * eo(fall)))))
    k0 = cu['f1'] + 1.95  # "It runs out of friends."
    p = prog(t, k0, 0.35)
    if p > 0:
        paste(c, banner(('IT RUNS OUT', 'OF FRIENDS.'), 150, gold_words=('FRIENDS',)), W / 2, 470, scale=1.5 - 0.5 * eo(p), alpha=eo(p * 1.4))
    if t > k0 - 0.1 and t < k0 + 0.25:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, k0, 0.3))))))
    qb = prog(t, k0 + 0.5, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Ever been sent an offer like this?', 40, (255, 255, 255)), (40, 26))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
        paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'pyramid': s_pyramid, 'maths': s_maths, 'case': s_case, 'spot': s_spot, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    c = scene_frame(c, gt, T.total)
    k = T.line_at(gt)
    if k and name != 'end': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S['a2'] + 0.1, 'tick'), (S['a2'] + 0.5, 'tick'), (S['a3'], 'hit'), (S['a3'] + 0.9, 'stamp')]
    ev += [(S['b1'] + 0.3 + i * 0.4, 'tick') for i in range(5)] + [(S['b5'], 'rise')]
    ev += [(S['c3'], 'hit'), (S['c4'], 'hit'), (S['c5'], 'stamp'), (S['c7'] + 0.3, 'stamp'), (S['c7'] + 1.9, 'stamp')]
    ev += [(S['d2'], 'hit'), (S['d4'] + 0.6, 'rise'), (S['d5'], 'whoosh'), (S['d7'] + 1.6, 'stamp')]
    ev += [(S['e2'], 'tick'), (S['e3'], 'tick'), (S['e4'], 'tick'), (S['e5'] + 0.5, 'stamp')]
    ev += [(S['f1'] + 1.95, 'hit'), (S['f1'] + DURS['f1'] - 0.15, 'boom')]
    voice = [(S[k], f'{D}/vo/{k}.wav') for k in S]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=9, drop=S['f1'] - 0.4)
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
