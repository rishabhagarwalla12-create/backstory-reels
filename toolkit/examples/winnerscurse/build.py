"""The winner's curse, told through Rishabh Pant (16 Dec 2026, 1:30 PM, IPL 2027 auction day). Jar-of-coins experiment (1983),
the Nov 2024 bidding war, two seasons, and the twist: Delhi walked away at Rs 27 crore and got him back at Rs 15 crore.
Illustrated style, 90-150 s.
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/curse'
LINES = json.load(open('/home/claude/tts/curse.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('goa', ['b1', 'b2', 'b5', 'b4', 'b3']), ('jar', ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8']),
          ('bids', ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7', 'd8', 'd9']), ('seasons', ['e1', 'e2', 'e3', 'e4']),
          ('fix', ['f1', 'f2', 'f3', 'f4', 'f5']), ('delhi', ['g1', 'g2', 'g3']), ('end', ['h1', 'h2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'b2': 'Delhi stops. Mumbai wins. ₹28 crore.', 'b3': 'The old record? Rishabh Pant, to Lucknow. ₹27 crore.', 'b5': 'Last season, he bowled 8 balls. Then he got hurt.', 'c1': 'Boston, 1983. Two professors auction off jars of coins.',
            'c2': "Each one is worth $8. The students don't know that.", 'c3': 'The average guess? About $5. Too low.', 'c5': '$10.',
            'd2': 'November 2024. His bidding starts at ₹2 crore.', 'd4': 'Lucknow leads, at ₹20.75 crore.', 'd7': '₹27 crore.',
            'e2': 'Season one: 269 runs.', 'e3': 'Season two: 312. And Lucknow finished last.',
            'f2': 'Mitchell Starc cost Kolkata almost ₹25 crore.', 'g3': 'His new price? ₹15 crore.'})
LKN, DEL, HYD, BLR, KOL = (40, 110, 190), (196, 62, 52), (222, 128, 58), (150, 34, 48), (92, 60, 140)
OK_C = (46, 160, 90)
HALL, GOA, CLASS = auction_hall(), beach_world(), classroom(('BOSTON UNIVERSITY',))
DAY, NIGHT = stadium_world(screen=''), stadium_world(night=True, screen='FINAL')


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def slam(c, lines, size, gold, x, y, t, t0, dur=0.3):
    q = prog(t, t0, dur)
    if q > 0: paste(c, banner(lines, size, gold_words=gold), x, y, scale=1.4 - 0.4 * eo(q), alpha=eo(q * 1.5))
def swing(t, a=3, f=2.4): return a * math.sin(t * f)
def src(c, s, t, t0): src_pill(c, 'Source: ' + s, alpha=eo(prog(t, t0, 0.3)), y=1415)
def fstamp(c, s, cx, cy, t, start, size=110, color=RED, rot=-8, dur=0.3):
    p = prog(t, start, dur)
    if p > 0: paste(c, _plate(s, size, color), cx, cy, scale=2.2 - 1.2 * eo(p), alpha=eo(p * 1.5), rot=rot)
@functools.lru_cache(maxsize=8)
def _plate(s, size, color):
    im = text_img(s, 'anton', size, color); pad = 30; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([3, 3, b.width - 4, b.height - 4], radius=16, fill=(252, 248, 238, 240), outline=color + (255,), width=10)
    b.alpha_composite(im, (pad, pad // 2 - 2)); return b
def team(c, name, col, x, t, up=0.0, w=340, grey=False, word='BID', dy=20, pw=None, phase=0.0):
    """One team's table; up 0-1 raises its paddle."""
    ppl, tb = team_table(name, col, w, grey); pw = pw or int(w * 0.38)
    bob = math.sin(t * 5 + phase) * 4 if not grey else 0
    on_ground(c, ppl, x, dy=dy - w * 0.24 + bob)
    if up > 0.02 and not grey:
        pd = paddle(word, pw, col); paste(c, pd, x + w * 0.02, GROUND + dy - w * 0.42 - pd.height * (0.15 + 0.85 * eo(up)) + pd.height * 0.28 - w * 0.12, rot=swing(t + phase, 5, 6))
    on_ground(c, tb, x, dy=dy)
def player(c, x, y_bottom, h, shirt=LKN, t=0.0, alpha=1.0):
    im = batter(h, shirt, 1, 0.0); paste(c, im, x, y_bottom - h / 2 + walk_y(t, 1.2, 5), alpha=alpha)
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    a = ptext(s, 44, (255, 255, 255)); box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('Tell us in the comments', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98))
    paste(c, box, W / 2, 1375, alpha=eo(q))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(HALL, x=200 + 8 * t, zoom=1.0 + 0.05 * t / 7))
    sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4)); ask = t >= cu['a2']
    if not ask:
        team(c, 'PUNJAB', DEL, 165, t, 0, 300, grey=True); team(c, 'DELHI', DEL, 915, t, 0, 300, grey=True)
        team(c, 'MUMBAI', LKN, W / 2, t, 0.6 + 0.08 * math.sin(t * 7), 420, word='₹28 CR', pw=200)
        paste(c, banner(('MUMBAI WON.', 'OR DID IT?'), 180, gold_words=('OR', 'DID', 'IT')), W / 2 + sh, 520)
        g = 22 * abs(math.sin(t * 5.2)) if t > 0.25 else 22 * (1 - eo(t / 0.12))
        paste(c, gavel(280), 880, 890, rot=-g)
        return
    k = cu['a2']; team(c, 'LUCKNOW', LKN, 800, t, 0.0, 380)
    player(c, 290, 1385, 560, LKN, t)
    pop_in(c, price_tag('₹27 CRORE', 520, GOLD, (30, 24, 14), sub='the old record, Nov 2024'), W / 2, 560, t, k + 0.5, extra=1.25, rot=swing(t, 4, 3))
    pin(c, 'RISHABH PANT', 'dark', 54, 300, 825, t, k + 1.0)
    pin(c, 'So what went wrong?', 'light', 54, 715, 930, t, k + 1.75)


@functools.lru_cache(maxsize=64)
def purse_card(p):
    w, h = 940, 470; pn = Pen(w, h); pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); pn.text('PURSE BEFORE THE AUCTION, ₹ CRORE', w / 2, 44, 32, INK)
    for i, (n, v, col) in enumerate((('LUCKNOW', 50.85, GOLD), ('KOLKATA', 41.65, (150, 160, 176)), ('HYDERABAD', 40.15, (150, 160, 176)), ('DELHI', 39.50, (150, 160, 176)))):
        q = eo(clamp(p * 1.9 - i * 0.3)); y = 120 + i * 84; a = ptext(n, 34 * 2, INK); pn.im.alpha_composite(a, (28 * 2, int((y - 24) * 2)))
        if q > 0.02: ww = 500 * v / 50.85 * q; pn.rect([290, y - 28, 290 + ww, y + 28], col, lw=4, r=8); pn.text(f'{v * q:.2f}', 290 + ww + 62, y, 34, INK)
    return pn.img()


def bowler(c, x, y_bottom, h, t, col=LKN):
    im = person('man', col, 2, h); paste(c, im, x, y_bottom - h / 2 + walk_y(t, 1.2, 5)); paste(c, cricket_ball(int(h * 0.2)), x + h * 0.27, y_bottom - h * 0.36 - h * 0.2 * abs(math.sin(t * 3)), rot=t * 200 % 360)


def s_goa(c, t, cu):
    LB = 'IANS via The Hawk; Nation Press; Business Upturn (16 Dec 2026)'
    if t < 0.95:
        c.alpha_composite(view(GOA, x=60 + 60 * t)); pin(c, 'GOA, TODAY', 'gold', 70, W / 2, 430, t, 0.0)
        on_ground(c, person('office', (60, 80, 130), 1, 400), 300 + walk_y(t, 1, 3), dy=40); paste(c, paddle('BID', 170, DEL), 400, 1010, rot=swing(t, 10, 5))
        on_ground(c, person('woman', (196, 62, 92), 0, 390), 760, dy=40); return
    c.alpha_composite(view(HALL, x=210))
    if t < cu['b5']:
        sold = t >= cu['b2'] + 1.55; u = lambda ph: 0.55 + 0.45 * math.sin(t * 8 + ph); out = t >= cu['b2'] + 0.25
        if not sold: bowler(c, W / 2, 762, 320, t, (120, 126, 140)); pin(c, 'MATHEESHA PATHIRANA', 'gold', 50, W / 2, 400, t, 1.0); pin(c, 'BASE PRICE ₹2 CR', 'light', 36, 800, 705, t, 2.2)
        else: paste(c, led('₹28 CR', 'SOLD TO MUMBAI', 820, 390, 215), W / 2, 550, scale=hit_scale(t, cu['b2'] + 1.55, 0.35))
        team(c, 'MUMBAI', LKN, 270, t, u(0) if not out else 1.0, 420, pw=180); team(c, 'DELHI', DEL, 810, t, u(3.1), 420, grey=out, pw=180, phase=2)
        fstamp(c, 'OUT', 810, 1080, t, cu['b2'] + 0.25, 110); src(c, LB, t, 1.0); return
    if t < cu['b4']:
        k = cu['b5']; bowler(c, 300, 1385, 520, t); paste(c, led('8 BALLS', 'ALL HE BOWLED IN IPL 2026', 820, 390, 200), W / 2, 550, scale=hit_scale(t, k + 1.0, 0.35))
        pin(c, 'THEN SURGERY, IN JUNE', 'red', 50, 660, 900, t, k + 2.0); src(c, 'IANS via The Hawk; Nation Press (16 Dec 2026)', t, k); return
    if t < cu['b3']:
        k = cu['b4']; bowler(c, W / 2, 1385, 480, t)
        pop_in(c, price_tag('BARGAIN?', 430, (120, 200, 140), (20, 40, 24)), 290, 560, t, k, rot=swing(t)); pop_in(c, price_tag('TOO MUCH?', 430, (236, 130, 110), (50, 16, 12)), 790, 580, t, k + 0.6, rot=swing(t + 1))
        fstamp(c, 'NOBODY KNOWS YET', W / 2, 790, t, k + 1.55, 100); src(c, LB, t, k); return
    k = cu['b3']; team(c, 'LUCKNOW', LKN, 800, t, 0, 420); player(c, 300, 1385, 540, LKN, t)
    pin(c, 'THE OLD RECORD', 'dark', 54, W / 2, 400, t, k); pin(c, 'RISHABH PANT', 'gold', 50, 300, 845, t, k + 1.0)
    pop_in(c, price_tag('₹27 CRORE', 560, GOLD, (30, 24, 14), sub='Nov 2024'), W / 2 + 40, 620, t, k + 2.2, rot=swing(t, 4, 3)); src(c, 'ESPNcricinfo (24 Nov 2024)', t, k)


def s_jar(c, t, cu):
    c.alpha_composite(CLASS); lid = GROUND + 20
    if t < cu['c3']:
        on_ground(c, person('office', (90, 70, 120), 0, 440), 170, dy=40 + walk_y(t)); on_ground(c, person('office', (60, 80, 130), 0, 440), 910, dy=40 + walk_y(t + .4))
        know = t >= cu['c2']
        on_ground(c, coin_jar(480, 0.7, '$8' if know and t < cu['c2'] + 1.75 else '?'), W / 2, dy=40, scale=hit_scale(t, 0.2 if not know else cu['c2'] + 0.1, 0.4))
        if know:
            pin(c, 'WORTH $8', 'gold', 60, W / 2, 830, t, cu['c2'] + 0.6); pin(c, 'A SECRET', 'red', 50, W / 2, 680, t, cu['c2'] + 1.75)
        else: pin(c, 'HIGHEST BID WINS THE JAR', 'light', 48, W / 2, 830, t, cu['c1'] + 2.3)
        src(c, 'Bazerman & Samuelson (1983), via Richard Thaler (1988)', t, 0.4)
        return
    k = cu['c3']; p = clamp((t - k) / 1.5); avg = clamp((t - k - 1.0) / 0.5); win = clamp((t - cu['c5']) / 0.35); hot = clamp((t - cu['c5']) / 0.35)
    if t < cu['c8'] + 0.25: paste(c, guess_line(round(p, 2), round(avg, 2), round(win, 2), round(hot, 2)), W / 2, 590)
    for i, x in enumerate((130, 330, 750, 950)):
        on_ground(c, person(('man', 'woman', 'man', 'woman')[i], ((200, 110, 60), (46, 124, 84), (90, 130, 190), (128, 72, 124))[i], i, 380), x, dy=60 + walk_y(t + i * .3, 1.4, 5))
    on_ground(c, coin_jar(400, 0.7, '$8'), W / 2, dy=50)
    if t < cu['c4']: pin(c, 'TOO LOW', 'dark', 50, W / 2, 890, t, k + 1.8)
    elif t < cu['c5']: pin(c, 'AND THE WINNING BID?', 'light', 52, W / 2, 890, t, cu['c4'])
    elif t < cu['c6']: pin(c, '$2 MORE THAN THE JAR IS WORTH', 'red', 48, W / 2, 890, t, cu['c5'] + 0.2)
    elif t < cu['c7']: pin(c, 'THE HIGHEST GUESS WINS', 'dark', 52, W / 2, 890, t, cu['c6'] + 1.9)
    elif t < cu['c8']:
        pin(c, 'AND IT OVERSHOOTS', 'red', 56, W / 2, 890, t, cu['c7'] + 1.2)
    else:
        slam(c, ('THE WINNER\'S', 'CURSE'), 190, ('CURSE',), W / 2, 600, t, cu['c8'] + 0.2); pin(c, 'Named by 3 oil engineers, 1971', 'light', 42, W / 2, 900, t, cu['c8'] + 0.8)
        src(c, 'Capen, Clapp & Campbell, J. Petroleum Technology (1971), via AAPG', t, cu['c8']); return
    src(c, '48 classroom auctions, average results. Dots are an illustration', t, k)


def s_bids(c, t, cu):
    if t < cu['d2']:
        c.alpha_composite(view(HALL, x=210)); j = coin_jar(760, 0.0); y = GROUND + 30 - 380
        drop = eo(t / 0.55); player(c, W / 2, 1360 - 620 * (1 - drop), 520, LKN, 0); paste(c, j, W / 2, y)
        pop_in(c, price_tag('₹ ?', 360, GOLD, (30, 24, 14)), 830, 760, t, 0.75, rot=swing(t)); return
    c.alpha_composite(view(HALL, x=210 + 20 * eio((t - cu['d2']) / 24)))
    # the screen
    k2, k4, k5, k7 = cu['d2'], cu['d4'], cu['d5'], cu['d7'] + 0.15
    if t < k4 + 0.8:
        q = clamp((t - k2 - 2.4) / (k4 + 0.8 - k2 - 2.4)); v = 2 + 18.5 * q ** 1.15; v = round(v * 4) / 4
        s, sub = (f'₹{v:.2f} CR' if v > 2 else '₹2 CR'), ('CURRENT BID' if v > 2 else 'STARTING PRICE')
    elif t < k7: s, sub = '₹20.75 CR', 'CURRENT BID'
    else: s, sub = '₹27 CR', '+₹6.25 CRORE IN ONE JUMP'
    hot = t >= k7
    paste(c, led(s, sub, 820, 390, 190 if not hot else 215, GOLD if not hot else (255, 120, 90)), W / 2, 555, scale=hit_scale(t, k4 + 0.8, 0.3) * hit_scale(t, k7, 0.4))
    if t < k2 + 2.6: pin(c, 'NOV 2024, SAUDI ARABIA', 'light', 44, W / 2, 310, t, k2)
    pu = lambda ph: 0.55 + 0.45 * math.sin(t * 6 + ph)
    if t < k5:
        out1, out2 = cu['d3'] + 0.75, cu['d3'] + 1.75
        team(c, 'BENGALURU', BLR, 190, t, pu(0), grey=t >= out1); team(c, 'LUCKNOW', LKN, 540, t, pu(2) if t < k4 else 1.0, phase=1); team(c, 'HYDERABAD', HYD, 890, t, pu(4), grey=t >= out2, phase=2)
        fstamp(c, 'OUT', 190, 1130, t, out1, 84); fstamp(c, 'OUT', 890, 1130, t, out2, 84)
        src(c, 'ESPNcricinfo; India TV (24 Nov 2024)', t, k2); return
    q = eo((t - k5) / 0.5); gone = t >= cu['d9'] + 0.9
    team(c, 'LUCKNOW', LKN, 270, t, ((1.0 if t < k7 else 0.72) if t < cu['d8'] + 0.3 else 0.0) if (t >= cu['d6'] + 1.2) else 0.2, 420, phase=1, word='BID' if t < k7 else '₹27 CR', pw=200)
    xd = 810 + 600 * (1 - q)
    if t < cu['d9']: team(c, 'DELHI', DEL, xd, t, 1.0 if t < cu['d6'] + 1.0 else 0.15, 420, phase=2, word='MATCH', pw=200)
    else:
        w_ = t - cu['d9'] - 0.6; ppl, tb = team_table('DELHI', DEL, 420, w_ > 0)
        if w_ <= 0: team(c, 'DELHI', DEL, xd, t, 0, 420)
        else: on_ground(c, ppl, xd + 260 * w_, dy=30 + walk_y(t, 2.5, 8)); on_ground(c, tb, xd, dy=20)
        fstamp(c, 'NO.', 810, 1000, t, cu['d9'] + 0.6, 130)
        src(c, "Delhi's co-owner: matching it \"would have ruined the auction\" (cricket.com, 26 Nov 2024)", t, cu['d9']); return
    if t < cu['d6']: pin(c, 'DELHI: HIS OLD TEAM', 'red', 46, W / 2, 315, t, k5 + 0.7)
    elif t < cu['d7']: pin(c, '"RIGHT TO MATCH": ONE LAST RAISE', 'light', 46, W / 2, 315, t, cu['d6'] + 0.1)
    elif t < cu['d8']: pin(c, 'THE RECORD, UNTIL TODAY', 'red', 48, W / 2, 315, t, k7 + 0.45)
    else: pop_in(c, speech('"We just wanted a number / so that the RTM / doesn\'t get exercised."', 640, 38), 420, 870, t, cu['d8'] + 0.7)
    src(c, 'ESPNcricinfo (24 Nov 2024)' + ('; Shashwat Goenka, Lucknow co-owner' if t >= cu['d8'] else '; The Tribune'), t, k5)


@functools.lru_cache(maxsize=64)
def season_card(title, runs, avg, p, foot=''):
    w, h = 450, 400; pn = Pen(w, h); pn.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=5, r=24); pn.rect([4, 4, w - 4, 78], LKN, lw=5, r=24); pn.text(title, w / 2, 42, 38)
    out = pn.img(); im = text_img(str(int(runs * p)), 'anton', 170, (30, 24, 14)); out.alpha_composite(im, (w // 2 - im.width // 2, 76))
    for i, s in enumerate(('runs, average ' + avg, foot)):
        a = ptext(s, 32, INK if i == 0 else (176, 60, 44)); out.alpha_composite(a, (w // 2 - a.width // 2, 284 + i * 50))
    return out


def s_seasons(c, t, cu):
    c.alpha_composite(view(DAY, x=180 + 60 * eio(t / 13)))
    tag = price_tag('₹27 CRORE', 420, GOLD, (30, 24, 14))
    if t < cu['e2']:
        player(c, W / 2, 1380, 640, LKN, t); pop_in(c, tag, W / 2, 620, t, 0.05, rot=swing(t, 4, 3)); pin(c, 'DID IT PAY OFF?', 'light', 64, W / 2, 430, t, 0.2); return
    if t < cu['e4']:
        player(c, W / 2, 1385, 480, LKN, t)
        q = prog(t, cu['e2'], 0.35); paste(c, season_card('IPL 2025', 269, '24.45', round(eo((t - cu['e2'] - 0.4) / 1.2), 2), 'Lucknow: 7th'), 270, 620, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        q = prog(t, cu['e3'], 0.35)
        if q > 0: paste(c, season_card('IPL 2026', 312, '28.36', round(eo((t - cu['e3'] - 0.4) / 1.2), 2), 'Lucknow: 10th'), 810, 620, scale=0.7 + 0.3 * back(q), alpha=eo(q))
        fstamp(c, 'LAST OF 10', 815, 895, t, cu['e3'] + 2.5, 96); src(c, 'Wisden (23 Jun 2026); Outlook India; Reuters via The Star (29 May 2026)', t, cu['e2']); return
    k = cu['e4']; player(c, 300, 1385, 560, LKN, t); pop_in(c, price_tag('₹27 CRORE', 460, GOLD, (30, 24, 14), strike=False), 700, 640, t, k, rot=swing(t, 4, 3))
    g = 30 * (1 - eo((t - k - 1.45) / 0.15)) if t > k + 1.45 else 30
    pop_in(c, gavel(420), 760, 1000, t, k + 0.9, rot=-g); pin(c, 'THE AUCTION SET THE PRICE', 'dark', 50, W / 2, 430, t, k + 1.5)


def s_fix(c, t, cu):
    if t < cu['f4']:
        c.alpha_composite(view(NIGHT, x=200 + 10 * t))
        if t < cu['f2']: pin(c, 'NOT ALWAYS A CURSE', 'gold', 66, W / 2, 660, t, 0.05); on_ground(c, trophy(330), W / 2, dy=20); return
        on_ground(c, person('man', KOL, 0, 530), 330, dy=20 + walk_y(t)); b = t * 2.2; paste(c, cricket_ball(110), 480, 1190 - 130 * abs(math.sin(b)), rot=t * 200 % 360)
        on_ground(c, trophy(330), 800, dy=20, scale=hit_scale(t, cu['f3'] + 1.5, 0.4))
        pin(c, 'MITCHELL STARC', 'dark', 54, W / 2, 385, t, cu['f2']); pop_in(c, price_tag('₹24.75 CRORE', 520, GOLD, (30, 24, 14)), W / 2, 700, t, cu['f2'] + 1.4, rot=swing(t))
        pin(c, 'PLAYER OF THE MATCH, 2024 FINAL', 'light', 46, W / 2, 875, t, cu['f3'] + 0.3); src(c, 'Outlook India (27 May 2024)', t, cu['f2']); return
    k = cu['f4']; c.alpha_composite(view(HALL, x=210)); n = 2 + int(8 * clamp((t - k - 0.6) / 1.8)); low = t >= cu['f5']
    cols = (LKN, DEL, HYD, BLR, KOL, (222, 170, 40), (214, 80, 140), (46, 124, 84), (60, 80, 130), (190, 60, 60))
    for i in range(n):
        r_, q = i // 5, i % 5; x = 140 + 200 * q; y = 1060 + 175 * r_; t0 = k if i < 2 else k + 0.6 + (i - 2) * 0.225
        dy_ = (45 * eo((t - cu['f5'] - 1.2) / 0.5) if low else 0) + math.sin(t * 5 + i) * 8
        pop_in(c, paddle('BID', 140, cols[i]), x, y + dy_, t, t0, 0.3, rot=swing(t + i, 5, 4))
    lv = clamp((n - 2) / 8)
    if not low:
        paste(c, led(f'{n} BIDDERS', 'RISK OF OVERPAYING', 820, 300, 130), W / 2, 500)
        overlay(c, lambda d, lay: (d.rounded_rectangle([200, 680, 880, 730], 14, fill=(60, 64, 84, 255)), d.rounded_rectangle([200, 680, 200 + 60 + 620 * lv, 730], 14, fill=(int(90 + 140 * lv), int(180 - 110 * lv), 80, 255))))
    else:
        paste(c, led('BID LOWER', 'THE TEXTBOOK FIX FOR A CROWD', 820, 390, 180, (120, 220, 150)), W / 2, 555, scale=hit_scale(t, cu['f5'] + 1.2, 0.35))
    src(c, 'Richard Thaler, "The Winner\'s Curse", J. Economic Perspectives (1988)', t, k)


def s_delhi(c, t, cu):
    c.alpha_composite(view(HALL, x=210, zoom=1.0))
    if t < cu['g2']:
        paste(c, led('AND DELHI?', 'WALKED AWAY AT ₹27 CRORE', 820, 390, 180), W / 2, 555); ppl, tb = team_table('DELHI', DEL, 460)
        q = eo((t - 0.2) / 1.0); on_ground(c, ppl, W / 2 + 700 * (1 - q), dy=-90 + walk_y(t, 2.5, 8) * (1 - q)); on_ground(c, tb, W / 2, dy=20); return
    k = cu['g2']; q = eio((t - k - 1.0) / 1.5)
    team(c, 'LUCKNOW', LKN, 230, t, 0, 380); team(c, 'DELHI', DEL, 850, t, 0.9 if t >= cu['g3'] + 1.0 else 0, 380, phase=2, word='OURS')
    if t < cu['g3']:
        paste(c, led('JUNE 2026', 'THE SWAP', 820, 390, 170), W / 2, 520)
        arc = 130 * math.sin(math.pi * q); x1, x2 = 230 + 620 * q, 850 - 620 * q
        player(c, x1, 1030 - arc, 330, LKN if q < 0.5 else DEL, t); on = person('man', DEL if q < 0.5 else LKN, 2, 320); paste(c, on, x2, 1030 - 160 + arc * 0.5)
        paste(c, pill('PANT', 'gold', 36), x1, 690 - arc * 0.6); paste(c, pill('KULDEEP', 'light', 36), x2, 722 + arc * 0.5)
        src(c, 'IPL (iplt20.com), 23 Jun 2026', t, k); return
    g = cu['g3']; new = g + 1.0; player(c, W / 2, 1390, 520, DEL, t)
    pop_in(c, price_tag('₹27 CRORE', 430, strike=t >= g + 0.5), 262, 580, t, g, rot=swing(t))
    if t >= new: pop_in(c, price_tag('₹15 CRORE', 520, GOLD, (30, 24, 14)), 735, 600, t, new, rot=swing(t + 1), extra=hit_scale(t, new, 0.4)); pin(c, '₹12 CRORE LESS', 'red', 60, W / 2, 840, t, new + 0.5)
    src(c, 'IPL (iplt20.com); Business Today, 23 Jun 2026', t, g)


def s_end(c, t, cu):
    c.alpha_composite(view(HALL, x=215, zoom=1.0 + 0.02 * t)); kick = cu['h2']
    if t < kick:
        team(c, 'LUCKNOW', LKN, W / 2, t, 0, 500); paste(c, gavel(280), 850, 850, rot=-24 * (1 - eo((t - 1.1) / 0.14)))
        slam(c, ('LUCKNOW WON', 'THE AUCTION.'), 165, (), W / 2, 570, t, 0.0); return
    ppl, tb = team_table('DELHI', DEL, 460); player(c, W / 2, 1290, 480, DEL, t); on_ground(c, tb, W / 2, dy=-60)
    p2 = prog(t, kick, 0.3); paste(c, banner(('DELHI GOT', 'THE PLAYER.'), 215, gold_words=('PLAYER', 'THE')), W / 2, 540, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
    if t < kick + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
    question_box(c, '₹28 crore for Pathirana: too much?', t, kick + 0.35)


FN = {'hook': s_hook, 'goa': s_goa, 'jar': s_jar, 'bids': s_bids, 'seasons': s_seasons, 'fix': s_fix, 'delhi': s_delhi, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    c = scene_frame(c, gt, T.total, year='1983' if name == 'jar' and t < cu['c8'] else None, sepia_amt=0.35 if name == 'jar' and t < cu['c8'] else 0)
    k = T.line_at(gt)
    if k and k not in ('h1', 'h2'): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (0.7, 'tick'), (1.3, 'tick'), (1.9, 'tick'), (S_['a1'] + 2.4, 'stamp'), (S_['a2'], 'whoosh'), (S_['a2'] + 0.5, 'hit'), (S_['a2'] + 1.75, 'tick')]
    ev += [(S_['b1'] + 0.95, 'whoosh')] + [(S_['b1'] + 1.3 + 0.45 * i, 'tick') for i in range(5)] + [(S_['b2'] + 0.25, 'stamp'), (S_['b2'] + 1.55, 'hit'), (S_['b5'] + 1.0, 'hit'), (S_['b5'] + 2.0, 'stamp'), (S_['b4'] + 0.05, 'tick'), (S_['b4'] + 0.6, 'tick'), (S_['b4'] + 1.55, 'stamp'), (S_['b3'] + 0.1, 'rise'), (S_['b3'] + 2.2, 'hit')]
    ev += [(S_['c1'] + 2.3, 'tick'), (S_['c2'] + 0.6, 'hit'), (S_['c2'] + 1.75, 'stamp')] + [(S_['c3'] + 0.1 + 0.11 * i, 'tick') for i in range(13)]
    ev += [(S_['c4'] + 0.3, 'rise'), (S_['c5'] + 0.1, 'hit'), (S_['c6'] + 1.9, 'tick'), (S_['c7'] + 1.2, 'stamp'), (S_['c8'] + 0.2, 'boom')]
    ev += [(S_['d1'] + 0.45, 'hit'), (S_['d2'] + 0.1, 'tick'), (S_['d3'] + 0.75, 'stamp'), (S_['d3'] + 1.75, 'stamp'), (S_['d4'] + 0.8, 'hit'), (S_['d5'], 'whoosh'), (S_['d5'] + 0.7, 'tick'), (S_['d6'] + 1.0, 'rise')]
    ev += [(S_['d7'] + 0.15, 'boom'), (S_['d8'] + 0.7, 'tick'), (S_['d9'] + 0.6, 'stamp')]
    ev += [(S_['e1'] + 0.1, 'tick'), (S_['e2'] + 0.1, 'tick'), (S_['e2'] + 1.5, 'hit'), (S_['e3'] + 0.1, 'tick'), (S_['e3'] + 2.5, 'stamp'), (S_['e4'] + 1.5, 'hit')]
    ev += [(S_['f1'] + 0.1, 'tick'), (S_['f2'] + 1.4, 'hit'), (S_['f3'] + 0.3, 'tick')] + [(S_['f4'] + 0.6 + 0.225 * i, 'tick') for i in range(8)] + [(S_['f5'] + 1.2, 'hit')]
    ev += [(S_['g1'] + 0.1, 'tick'), (S_['g2'] + 1.0, 'whoosh'), (S_['g3'] + 0.5, 'tick'), (S_['g3'] + 1.0, 'stamp'), (S_['h1'], 'hit'), (S_['h2'], 'hit'), (S_['h2'] + DURS['h2'] - 0.35, 'boom')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=47, drop=S_['h1'] - 0.4)
    print('audio ok', T.total)


if __name__ == '__main__':
    mode = sys.argv[1]; os.makedirs(f'{D}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'sheet':
        ts = [float(g) for g in sys.argv[3:]]; n = len(ts); cols = 6; cw, ch = 360, 640
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/{sys.argv[2]}.jpg', quality=88)
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
