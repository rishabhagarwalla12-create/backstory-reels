"""2008 financial crisis reel (9 Dec 2026, 7 PM): a concept told through one case (the owner's idea).
Chain: cheap US loans -> loans to families who could barely pay -> banks bundle and sell the loans -> the Fed raises
rates -> payments stop, bundles collapse -> Lehman fails -> foreign money leaves India (Sensex, rupee).
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/crash2008'
LINES = json.load(open('/home/claude/tts/crash2008.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2', 'a3']), ('now', ['b1', 'b2']), ('cheap', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
          ('bundle', ['d1', 'd2', 'd3', 'd4', 'd5']), ('crash', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']),
          ('india', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']), ('end', ['g1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP['a1'] = "India's stock market lost about 60% in 2008."
CAP['c1'] = 'Rewind to 2003. Loans in America are cheap.'
CAP['c2'] = "The Fed's rate is around 1%."
CAP['e2'] = 'Step by step, the Fed raised its rate above 5%.'
CAP['e6'] = '15 September 2008. Lehman Brothers goes bankrupt.'
CAP['f4'] = 'The Sensex fell from over 21,000 to under 8,000.'
CAP['f5'] = 'The rupee slid from ₹39 to over ₹50 a dollar.'

PALE = sky(W, H, (240, 236, 226), (220, 226, 230))
BLUE = sky()
WORLD = street_world(('KIRANA STORE', 'MOBILE SHOP', 'SWEETS', 'DHABA', 'TAILOR', 'CHEMIST'), width=1500, seed=3)
HC = [((240, 214, 176), (176, 72, 52)), ((214, 226, 236), (70, 90, 130)), ((236, 226, 200), (120, 80, 60)), ((220, 236, 214), (150, 70, 60))]
SENSEX = (21207, 18600, 17200, 15600, 14100, 12400, 10300, 7697)
GREY = (150, 150, 150)
USD = note('$', 110, (120, 170, 120))


def ground_strip(c):
    paste(c, road(W, H - GROUND), W / 2, GROUND + (H - GROUND) / 2)


def houses(c, xs, w=240, alpha=1.0, signs=0.0):
    for i, x in enumerate(xs):
        on_ground(c, house(w, *HC[i % 4]), x, dy=6, alpha=alpha)
        q = clamp(signs * len(xs) - i)
        if q > 0: on_ground(c, sale_sign(110), x + w * 0.42, dy=10, alpha=alpha * eo(q), scale=0.6 + 0.4 * back(q))


def pop_pill(c, s, style, size, y, t, t0, t1=None, x=W / 2):
    if t < t0 or (t1 is not None and t >= t1 + 0.25): return
    q = prog(t, t0, 0.35); a = eo(q) * (1 - (prog(t, t1, 0.25) if t1 is not None else 0))
    paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=a)


def big_card(c, top, num, col, y, scale=1.0, alpha=1.0, w=640):
    card = Image.new('RGBA', (w, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, 229], radius=26, fill=(252, 250, 246, 245), outline=INK + (255,), width=5)
    card.alpha_composite(ptext(top, 50, INK), (40, 22))
    card.alpha_composite(ptext(num, 100, col), (36, 78))
    paste(c, card, W / 2, y, scale=scale, alpha=alpha)


def s_hook(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    pulse = 1 + 0.02 * math.sin(t * 6)
    cp = 0.45 + 0.55 * eo(prog(t, 0, 2.2))
    paste(c, line_chart(SENSEX, cp, w=700, title="INDIA'S MARKET, 2008", tags=((0, '21,207'), (7, '7,697'))), W / 2, 820, scale=pulse)
    sh = math.sin(t * 30) * 6 * (1 - prog(t, 0, 0.35))
    paste(c, banner(("INDIA'S MARKET", 'LOST 60%.'), 120, gold_words=('60%',)), W / 2 + sh, 415)
    if t >= cu['a2']:
        q = prog(t, cu['a2'], 0.5)
        for i, x in enumerate((250, 540, 830)):
            on_ground(c, house(250, *HC[i]), x + 700 * (1 - eo(clamp(q * 1.6 - i * 0.25))), dy=6)
    pop_pill(c, 'Houses in America', 'light', 40, 1075, t, cu['a2'] + 0.2, cu['a3'])
    pop_pill(c, 'How does it reach your money?', 'red', 40, 1075, t, cu['a3'])


def s_now(c, t, cu):
    c.alpha_composite(BLUE); ground_strip(c)
    on_ground(c, bank('THE FED', 560), 340, dy=8)
    ang = 10 * math.sin(t * 2.2)
    paste(c, lever(ang, w=380, glow=0.5 + 0.5 * math.sin(t * 5) if t >= cu['b2'] else 0), 820, 1000)
    pop_pill(c, 'Tonight: US interest-rate decision', 'dark', 40, 420, t, 0.05)
    pop_pill(c, 'The lever behind 2008', 'gold', 44, 540, t, cu['b2'])
    pop_pill(c, 'Due 12:30 AM IST. A hike is expected.', 'light', 36, 660, t, 1.2)
    src_pill(c, 'Source: CME FedWatch via Kiplinger, 8 Dec 2026', alpha=eo(prog(t, 0.4, 0.3)))


def s_cheap(c, t, cu):
    c.alpha_composite(BLUE); ground_strip(c)
    if t < cu['c5']:
        on_ground(c, bank('BANK', 330), 190, dy=8)
        houses(c, (470, 720, 970))
        pop_pill(c, 'Loans are cheap', 'dark', 44, 420, t, 0.1, cu['c3'])
        if t >= cu['c2']:
            big_card(c, 'US FED RATE', 'about 1%', GREEN, 650, scale=1 + 0.06 * (1 - eo(prog(t, cu['c2'], 0.3))), alpha=eo(prog(t, cu['c2'], 0.3)))
        pop_pill(c, 'Loans for almost anyone', 'gold', 42, 420, t, cu['c3'], cu['c4'])
        if t >= cu['c3']:
            coin_flow(c, [(260, 1150), (470, 960), (720, 1120)], t, n=5, speed=0.5, img=USD)
            coin_flow(c, [(260, 1150), (620, 920), (970, 1120)], t + 0.4, n=5, speed=0.5, img=USD)
        pop_pill(c, 'Even if they can barely pay', 'red', 42, 420, t, cu['c4'])
        if t >= cu['c4']:
            for i, kind in enumerate(('man', 'woman', 'elder')):
                q = eo(prog(t, cu['c4'] + i * 0.3, 0.5))
                on_ground(c, person(kind, SIGNS[i + 1], skin=i, h=210), 560 + i * 170 + 200 * (1 - q), dy=40 + walk_y(t), alpha=q)
    else:
        z = 1 + 0.04 * eio(prog(t, cu['c5'], 6))
        on_ground(c, house(440, *HC[1]), 300, dy=6, scale=z)
        on_ground(c, person('man', SIGNS[1], skin=1, h=280), 640, dy=24)
        on_ground(c, person('woman', SIGNS[4], skin=0, h=260), 770, dy=24)
        pop_pill(c, 'One family. One home loan.', 'dark', 42, 420, t, cu['c5'] + 0.1, cu['c6'])
        if cu['c5'] + 1.2 <= t < cu['c6']:
            q = prog(t, cu['c5'] + 1.2, 0.4)
            paste(c, loan_doc(170), 880, 900, scale=0.6 + 0.4 * back(q), alpha=eo(q), rot=-6)
        if t >= cu['c6']:
            n = 1 if t < cu['c6'] + 1.4 else 2
            paste(c, clipboard('THE LOAN', ['At first: low payments', 'Then: the rate resets higher'], n / 2, w=660, title_col=(196, 62, 52), ts=1.4),
                  W / 2, 700, alpha=eo(prog(t, cu['c6'], 0.35)))


def s_bundle(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    if t < cu['d2']:
        on_ground(c, house(300, *HC[1]), 220, dy=6)
        on_ground(c, bank('BANK', 420), 780, dy=8)
        q = prog(t, cu['d1'] + 0.6, 1.4)
        if q < 1: paste(c, loan_doc(140), 220 + 560 * eio(q), 1000 - 260 * math.sin(math.pi * q), rot=-12 * q)
        pop_pill(c, "The bank doesn't keep the loan", 'dark', 40, 420, t, 0.1)
        if q >= 1:
            paste(c, pill('SOLD', 'red', 50), 780, 760, scale=0.6 + 0.4 * back(prog(t, cu['d1'] + 2.0, 0.35)), alpha=eo(prog(t, cu['d1'] + 2.0, 0.3)))
    elif t < cu['d4']:
        bq = prog(t, cu['d2'], 0.5)
        if t < cu['d3']:
            for i in range(10):
                a0 = i * 0.63; r0 = 620
                q = eio(prog(t, cu['d2'] + i * 0.12, 0.9))
                x = W / 2 + math.cos(a0) * r0 * (1 - q); y = 860 + math.sin(a0) * r0 * 0.7 * (1 - q)
                if q < 1: paste(c, loan_doc(110), x, y, rot=30 * (1 - q) * (1 if i % 2 else -1))
            paste(c, bundle_box(340), W / 2, 920, scale=0.6 + 0.4 * back(bq), alpha=eo(bq))
            pop_pill(c, 'Thousands of loans. One bundle.', 'dark', 40, 420, t, cu['d2'])
        else:
            q = prog(t, cu['d3'], 1.6)
            pq = prog(t, cu['d3'], 2.6)
            paste(c, airplane(300), -200 + 1500 * pq, 680 - 80 * pq, rot=4)
            for i, (tx, ty) in enumerate(((200, 700), (540, 640), (880, 700))):
                qq = eio(clamp(q * 1.4 - i * 0.2))
                paste(c, bundle_box(200), W / 2 + (tx - W / 2) * qq, 920 + (ty - 920) * qq)
                if qq > 0.6: paste(c, person(['office', 'office', 'man'][i], SIGNS[i], skin=i, h=200), tx, ty + 230, alpha=eo((qq - 0.6) / 0.4))
            pop_pill(c, 'Sold to investors worldwide', 'gold', 42, 420, t, cu['d3'])
    else:
        sl = eo(prog(t, cu['d4'], 0.6))
        on_ground(c, bank('LEHMAN BROTHERS', 560), 380 - 600 * (1 - sl), dy=8)
        n = 1 + int(min(4, (t - cu['d4']) * 2.5))
        for k in range(n):
            paste(c, bundle_box(170), 840 + (k % 2) * 60 - 30, 1270 - k * 120)
        pop_pill(c, 'Banks like Lehman piled them up', 'dark', 40, 420, t, cu['d4'] + 0.1)
        if t >= cu['d5']:
            stamp(c, 'RATED SAFE', 820, 640, t, cu['d5'] + 0.1, 64, GREEN, rot=-6)
            coin_flow(c, [(860, 900), (620, 760), (420, 900)], t, n=4, speed=0.5, img=USD)
            pop_pill(c, 'Good interest. Everyone wanted them.', 'gold', 38, 530, t, cu['d5'] + 1.2)
    src_pill(c, 'Source: Britannica; History.com', alpha=eo(prog(t, cu['d3'], 0.3)) if t >= cu['d3'] else 0)


def s_crash(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    if t < cu['e2']:
        q = eio(prog(t, 0.4, 1.0))
        paste(c, lever(-40 + 80 * q, w=380, glow=q), W / 2, 920)
        pop_pill(c, 'Then the lever moved', 'red', 46, 420, t, 0.05)
    elif t < cu['e3']:
        paste(c, bars_card([1, 5.25], ['2004', '2006'], prog(t, cu['e2'] + 0.3, 1.8), w=640, cols=[GREEN, RED], unit='%'), W / 2, 880)
        pop_pill(c, 'US Fed rate', 'dark', 44, 420, t, cu['e2'])
        paste(c, lever(40, w=200), 900, 1230)
    elif t < cu['e5']:
        if t < cu['e4']:
            on_ground(c, house(420, *HC[1]), 300, dy=6)
            on_ground(c, person('man', SIGNS[1], skin=1, h=280), 640, dy=24)
            on_ground(c, person('woman', SIGNS[4], skin=0, h=260), 770, dy=24)
            big_card(c, 'MONTHLY PAYMENT', 'UP', RED, 640, scale=1 + 0.08 * (1 - eo(prog(t, cu['e3'], 0.3))), alpha=eo(prog(t, cu['e3'], 0.3)), w=560)
            arrow(c, 420, 720, 420, 625, prog(t, cu['e3'] + 0.2, 0.4), col=RED, lw=14)
            stamp(c, 'STOPPED PAYING', W / 2, 900, t, cu['e3'] + 1.3, 64, RED)
        else:
            houses(c, (170, 400, 630, 860), w=210, signs=prog(t, cu['e4'], 1.6))
            pop_pill(c, 'Millions stop paying', 'dark', 42, 420, t, cu['e4'])
            pop_pill(c, 'House prices fall', 'red', 46, 640, t, cu['e4'] + 1.2)
            arrow(c, W / 2, 720, W / 2, 960, prog(t, cu['e4'] + 1.3, 0.5), col=RED, lw=16)
    elif t < cu['e6']:
        g = prog(t, cu['e5'] + 0.3, 0.6)
        paste(c, bundle_box(380, label='BUNDLE', col=GREY if g > 0.5 else (196, 160, 104)), W / 2, 900, rot=-4 * eo(g))
        overlay(c, lambda d, lay: crack(d, W / 2 - 30, 760, 300, g, lw=8, seed=3))
        stamp(c, 'RATED SAFE', W / 2, 650, t, -1, 60, GREEN, rot=-6) if g < 0.5 else stamp(c, 'WORTH A FRACTION', W / 2, 650, t, cu['e5'] + 0.5, 60, RED, rot=-6)
        pop_pill(c, 'Nobody wants them', 'red', 44, 1200, t, cu['e5'] + 1.0)
    else:
        sh = math.sin(t * 40) * 5 * prog(t, cu['e6'] + 3.4, 0.2) * (1 - prog(t, cu['e6'] + 3.8, 0.4))
        on_ground(c, bank('LEHMAN BROTHERS', 620), W / 2 + sh, dy=8)
        cp = prog(t, cu['e6'] + 2.4, 1.2)
        if cp > 0:
            overlay(c, lambda d, lay: (crack(d, W / 2 - 60, 880, 470, cp, lw=9, seed=1), crack(d, W / 2 + 140, 900, 440, cp, lw=7, seed=5)))
        pop_pill(c, '15 SEPTEMBER 2008', 'light', 46, 420, t, cu['e6'])
        stamp(c, 'BANKRUPT', W / 2, 590, t, cu['e6'] + 3.4, 100, RED)
        pop_pill(c, 'Biggest bankruptcy in US history', 'gold', 40, 800, t, cu['e7'])
        src_pill(c, 'Source: Britannica; History.com', alpha=eo(prog(t, cu['e6'], 0.3)))


def s_india(c, t, cu):
    c.alpha_composite(view(WORLD, x=80 + 200 * eio(t / 22)))
    if t < cu['f4']:
        for i, kind in enumerate(('man', 'woman', 'elder')):
            on_ground(c, person(kind, SIGNS[i], skin=i, h=240), 160 + i * 150, dy=24)
        pop_pill(c, 'So why did India fall?', 'dark', 44, 420, t, 0.05, cu['f2'])
        if t >= cu['f2']:
            on_ground(c, person('office', (60, 60, 72), skin=0, h=280), 760, dy=24, alpha=eo(prog(t, cu['f2'], 0.4)))
            on_ground(c, person('office', (70, 80, 110), skin=2, h=270), 900, dy=24, alpha=eo(prog(t, cu['f2'] + 0.2, 0.4)))
            pop_pill(c, 'Foreign investors sold', 'red', 44, 420, t, cu['f2'], cu['f3'])
            coin_flow(c, [(830, 1040), (900, 760), (1000, 520)], t, n=4, speed=0.6, img=note('SHARES', 150, (200, 200, 210)))
        if t >= cu['f3']:
            pop_pill(c, 'Rupees out. Dollars in. Gone.', 'gold', 42, 420, t, cu['f3'])
            pq = prog(t, cu['f3'] + 0.5, 2.0)
            if pq < 1: paste(c, airplane(300), 300 + 1100 * pq, 640 - 160 * pq, rot=8)
            coin_flow(c, [(830, 1040), (700, 760), (300 + 1100 * pq, 640)], t, n=3, speed=0.6, img=note('$', 120, (120, 170, 120)))
    else:
        overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(250, 246, 236, 170)))
        if t < cu['f5']:
            paste(c, line_chart(SENSEX, prog(t, cu['f4'] + 0.2, 2.6), w=820, title='SENSEX, 2008', tags=((0, '21,207 (Jan)'), (7, '7,697 (27 Oct)'))), W / 2, 760)
            pop_pill(c, 'Down about 60%', 'red', 46, 1100, t, cu['f4'] + 2.8)
        elif t < cu['f6']:
            q = prog(t, cu['f5'], 0.35)
            card = Image.new('RGBA', (820, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
            d.rounded_rectangle([0, 0, 819, 329], radius=26, fill=(252, 250, 246, 245), outline=INK + (255,), width=5)
            card.alpha_composite(ptext('RUPEES PER US DOLLAR', 44, INK), (60, 26))
            card.alpha_composite(ptext('₹39', 120, GREEN), (60, 110))
            r = prog(t, cu['f5'] + 1.4, 0.4)
            if r > 0: card.alpha_composite(ptext('₹50+', 120, RED), (450, 110))
            paste(c, card, W / 2, 760, scale=0.7 + 0.3 * back(q), alpha=eo(q))
            arrow(c, 450, 790, 520, 790, prog(t, cu['f5'] + 1.0, 0.4), col=INK, lw=10)
            pop_pill(c, 'Jan 2008 to Nov 2008', 'light', 38, 1000, t, cu['f5'] + 0.5)
        else:
            on_ground(c, person('woman', SIGNS[4], skin=1, h=300), 380, dy=24)
            on_ground(c, person('elder', SIGNS[0], skin=2, h=300), 560, dy=24)
            on_ground(c, person('man', SIGNS[1], skin=0, h=290), 730, dy=24)
            pop_pill(c, 'They never saw those loans', 'dark', 44, 600, t, cu['f6'] + 0.1)
        src_pill(c, 'Source: Business Standard, 10 & 27 Oct and 21 Nov 2008', alpha=eo(prog(t, cu['f4'], 0.3)))


def s_end(c, t, cu):
    c.alpha_composite(PALE); ground_strip(c)
    houses(c, (170, 400), w=230)
    on_ground(c, person('woman', SIGNS[4], skin=1, h=250), 680, dy=24)
    on_ground(c, person('elder', SIGNS[0], skin=2, h=250), 820, dy=24)
    pop_pill(c, 'The loans were American.', 'light', 44, 860, t, 0.05)
    k0 = cu['g1'] + 1.3
    p = prog(t, k0, 0.35)
    if p > 0:
        paste(c, banner(('THE CRASH WAS', "EVERYONE'S."), 150, gold_words=("EVERYONE'S",)), W / 2, 500, scale=1.5 - 0.5 * eo(p), alpha=eo(p * 1.4))
    if k0 - 0.1 < t < k0 + 0.25:
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, k0, 0.3))))))
    qb = prog(t, k0 + 0.6, 0.4)
    if qb > 0:
        box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('Did your family feel the 2008 crash?', 38, (255, 255, 255)), (40, 28))
        box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
        paste(c, box, W / 2, 1300, alpha=eo(qb))


FN = {'hook': s_hook, 'now': s_now, 'cheap': s_cheap, 'bundle': s_bundle, 'crash': s_crash, 'india': s_india, 'end': s_end}
YEAR = {'cheap': ('2003', 0.55), 'bundle': ('2005', 0.55), 'crash': (None, 0.55), 'india': ('2008', 0.45)}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    yr, sp = YEAR.get(name, (None, 0.0))
    if name == 'crash': yr = '2008' if gt - s0 >= cu['e6'] else '2006'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sp)
    k = T.line_at(gt)
    if k and name != 'end': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S['a2'] + 0.2, 'tick'), (S['a3'], 'hit')]
    ev += [(S['b2'], 'rise'), (S['c2'], 'hit'), (S['c3'], 'tick'), (S['c4'], 'tick'), (S['c6'], 'tick')]
    ev += [(S['d1'] + 2.0, 'stamp'), (S['d2'], 'whoosh'), (S['d3'], 'whoosh'), (S['d5'] + 0.1, 'stamp')]
    ev += [(S['e1'] + 0.4, 'rise'), (S['e2'] + 0.3, 'tick'), (S['e3'] + 1.3, 'stamp'), (S['e4'], 'tick'), (S['e5'] + 0.5, 'stamp'),
           (S['e6'] + 3.4, 'stamp'), (S['e7'], 'hit')]
    ev += [(S['f2'], 'whoosh'), (S['f3'] + 0.5, 'whoosh'), (S['f4'] + 2.8, 'stamp'), (S['f5'] + 1.4, 'hit')]
    ev += [(S['g1'] + 1.3, 'hit'), (S['g1'] + DURS['g1'] - 0.15, 'boom')]
    voice = [(S[k], f'{D}/vo/{k}.wav') for k in S]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=11, drop=S['g1'] - 0.4)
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
