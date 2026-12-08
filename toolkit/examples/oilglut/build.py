import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *

D = '/home/claude/oilglut'
LINES = json.load(open('/home/claude/tts/oilglut.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('war', ['b1', 'b1a', 'b2', 'b3', 'b3a']), ('india', ['c1', 'c2']),
          ('twist', ['d1', 'd2', 'd3']), ('end', ['d4', 'e1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP['b3'] = "Instead, it's down 9% in a month."
CAP['d4'] = '87 million barrels are sitting on ships, going nowhere.'

CARD = (24, 21, 15, 255)
ORANGE = (255, 140, 40)

def src(c, s, alpha=1):
    src_line(c, s, alpha)  # auto-shrinks long source lines (lib/reel.py, 8 Dec 2026)

# ---------------- shapes ----------------
def barrel(d, cx, cy, w, h, a=255):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=28, fill=(28, 24, 16, a), outline=rgba(GOLD, a), width=8)
    for f in (0.28, 0.72):
        y = cy - h / 2 + h * f
        d.line([(cx - w / 2 + 6, y), (cx + w / 2 - 6, y)], fill=rgba(GOLD, a), width=8)
    # oil drop
    r = w * 0.16; dy = cy + 4
    d.ellipse([cx - r, dy - r * 0.4, cx + r, dy + r * 1.6], fill=rgba(GOLD, a))
    d.polygon([(cx - r * 0.86, dy + r * 0.2), (cx, dy - r * 1.5), (cx + r * 0.86, dy + r * 0.2)], fill=rgba(GOLD, a))

def down_arrow(d, cx, cy, s, col=GOLD, a=255):
    d.rectangle([cx - s * 0.18, cy - s * 0.6, cx + s * 0.18, cy + s * 0.1], fill=rgba(col, a))
    d.polygon([(cx - s * 0.5, cy + 0.05 * s), (cx + s * 0.5, cy + 0.05 * s), (cx, cy + s * 0.65)], fill=rgba(col, a))

def tanker(d, x, y, s=1.0, col=WHITE, a=255, fill=(32, 30, 26)):
    P = lambda px, py: (x + px * s, y + py * s)
    d.polygon([P(-330, -30), P(320, -30), P(270, 60), P(-300, 60)], fill=rgba(fill, a), outline=rgba(col, a))
    d.line([P(-330, -30), P(320, -30), P(270, 60), P(-300, 60), P(-330, -30)], fill=rgba(col, a), width=max(2, int(6 * s)))
    d.rectangle([P(-300, 30), P(280, 60)], fill=rgba(RED, int(a * 0.85)))
    d.rectangle([P(-290, -150), P(-190, -30)], fill=rgba(fill, a), outline=rgba(col, a), width=max(2, int(5 * s)))
    d.rectangle([P(-262, -120), P(-218, -96)], fill=rgba(GOLD, a))
    d.rectangle([P(-250, -200), P(-226, -150)], fill=rgba(col, a))
    for i in range(4):
        cx = -120 + i * 105
        d.pieslice([P(cx - 42, -72), P(cx + 42, 12)], 180, 360, fill=rgba(GREY, a))

def fire(d, cx, cy, t, s=1.0, a=255):
    rng = np.random.default_rng(11)
    for i in range(14):
        ox = (rng.random() * 2 - 1) * 70 * s; ph = rng.random() * 6
        up = ((t * 1.6 + rng.random()) % 1.0)
        r = (46 - 30 * up) * s * (0.8 + 0.3 * math.sin(t * 13 + ph))
        yy = cy - up * 150 * s
        col = (255, int(200 - 140 * up), 40) if i % 3 else (255, 230, 120)
        d.ellipse([cx + ox - r, yy - r, cx + ox + r, yy + r], fill=col + (int(a * (1 - up) * 0.95),))

# ---------------- scenes ----------------
def s_hook(c, t, cu):
    text(c, 'BRENT CRUDE · 8 DEC 2026', W / 2, 330, 'dms', 36, GREY, weight=800, spacing=3)
    text(c, 'OIL GOT CHEAPER.', W / 2, 455, 'anton', 132, WHITE)
    sh = 5 * math.sin(t * 40) * max(0, 1 - t / 0.4)
    text(c, 'IN A WAR.', W / 2 + sh, 610, 'anton', 160, RED)
    # moving graphic: barrel pushes in and pulses, arrow drops on a loop
    sc = (1.06 - 0.06 * eo(prog(t, 0, 0.6))) * (1 + 0.025 * math.sin(t * 5))
    def g(d, lay):
        barrel(d, 470, 880, 250 * sc, 330 * sc)
        bob = 26 * math.sin(t * 4.2)
        down_arrow(d, 760, 850 + bob, 190, GOLD)
    overlay(c, g)
    if t > cu['a2'] - 0.1:
        pop(c, 'WHY?', W / 2, 1200, t, cu['a2'] + 0.05, 190, GOLD)

def s_war(c, t, cu):
    a_ship = 1 - eo(prog(t, cu['b2'] - 0.25, 0.3))
    if a_ship > 0:
        pop(c, 'STRAIT OF HORMUZ', W / 2, 400, t, 0.05, 110, WHITE)
        x = 520 + 40 * eo(prog(t, 0, 4))
        def sea(d, lay):
            for i in range(5):
                yy = 905 + i * 34; off = (t * 60 + i * 37) % 120
                for k in range(-1, 10):
                    xx = 90 + k * 120 - off
                    d.arc([xx, yy - 10, xx + 120, yy + 14], 200, 340, fill=(60, 90, 120, int(200 * a_ship)), width=5)
            tanker(d, x, 820, 1.15, a=int(255 * a_ship))
        overlay(c, sea)
        if t > cu['b1'] + 1.0:
            stamp(c, 'UNDER ATTACK', W / 2, 1180, t, cu['b1'] + 1.0, 104, RED, rot=-6)
        if t > cu['b1a'] - 0.1:
            fa = eo(prog(t, cu['b1a'], 0.3)) * a_ship
            overlay(c, lambda d, lay: fire(d, x + 120, 760, t, 1.3, int(255 * fa)))
            rise(c, 'MINES · FIRES', W / 2, 540, t, cu['b1a'] + 0.3, 60, ORANGE, 'anton', weight=400)
        src(c, 'Sources: IRGC via DTN (2 Dec 2026); Business Standard (8 Dec 2026)', eo(prog(t, 0.6)) * a_ship)
    if t > cu['b2'] - 0.25:
        a = eo(prog(t, cu['b2'] - 0.25, 0.3))
        text(c, 'OIL PRICE', 160, 400, 'anton', 80, WHITE, alpha=a, anchor='l')
        X0, X1, Y0, Y1 = 170, 910, 560, 1130
        def ax(d, lay):
            d.line([(X0, Y0), (X0, Y1), (X1, Y1)], fill=(90, 86, 78, int(255 * a)), width=6)
        overlay(c, ax)
        # expected: up (dashed grey)
        pu = eo(prog(t, cu['b2'] + 0.2, 1.0))
        if pu > 0:
            def up(d, lay):
                n = 16
                for i in range(int(n * pu)):
                    if i % 2: continue
                    f0, f1 = i / n, (i + 1) / n
                    d.line([(X0 + 20 + 700 * f0, 900 - 300 * f0), (X0 + 20 + 700 * f1, 900 - 300 * f1)], fill=rgba(GREY, 255 * a), width=10)
            overlay(c, up)
            rise(c, 'what a war usually does', 690, 560, t, cu['b2'] + 0.6, 40, GREY, weight=700)
        # actual: down (gold, solid)
        pd = eo(prog(t, cu['b3'] + 0.1, 1.2))
        if pd > 0:
            def dn(d, lay):
                pts = []
                for i in range(int(40 * pd) + 1):
                    f = i / 40
                    pts.append((X0 + 20 + 700 * f, 900 + 190 * f + 22 * math.sin(f * 17)))
                if len(pts) > 1: d.line(pts, fill=GOLD + (255,), width=12, joint='curve')
            overlay(c, dn)
            pop(c, '−9%', 350, 1255, t, cu['b3'] + 0.9, 190, GOLD)
            rise(c, 'IN A MONTH', 740, 1258, t, cu['b3'] + 1.2, 84, WHITE, 'anton', weight=400)
        if t > cu['b3a']:
            stamp(c, 'TRADERS SHRUGGED', W / 2, 720, t, cu['b3a'] + 0.9, 84, GOLD, rot=-5)
        src(c, 'Brent crude. Source: Kotak Neo (8 Dec 2026)', eo(prog(t, cu['b3'] + 0.5)))

def s_india(c, t, cu):
    a1 = 1 - eo(prog(t, cu['c2'] - 0.25, 0.3))
    if a1 > 0:
        pop(c, 'FOR INDIA', W / 2, 400, t, 0.05, 110, WHITE)
        for i, (lab, sub, col, st) in enumerate([('RUPEE', 'gets support', GOLD, 0.6), ('PRICES', 'cool down', BLUE, 1.6)]):
            p = eo(prog(t, st, 0.35)); y = 640 + i * 270
            def card(d, lay, y=y, col=col, p=p):
                d.rounded_rectangle([110, y - 105, 970, y + 105], radius=26, fill=CARD, outline=rgba(col, 200), width=5)
            overlay(c, card, p * a1)
            text(c, lab, 160, y - 18, 'anton', 108, WHITE, alpha=p * a1, anchor='l')
            text(c, sub, 165, y + 62, 'dms', 40, col, alpha=p * a1, anchor='l', weight=700)
            if i == 0:
                def coin(d, lay, y=y, p=p):
                    bob = 10 * math.sin(t * 4)
                    d.ellipse([760, y - 80 + bob, 920, y + 80 + bob], fill=rgba(GOLD, 255 * p * a1), outline=rgba(GOLD_D, 255 * p * a1), width=8)
                overlay(c, coin)
                text(c, '₹', 840, y + 10 * math.sin(t * 4), 'dms', 110, (40, 30, 10), alpha=p * a1, weight=800)
            else:
                def snow(d, lay, y=y, p=p):
                    cx, cy, r = 840, y, 70
                    for k in range(3):
                        ang = math.pi / 3 * k + t * 0.8
                        d.line([(cx - r * math.cos(ang), cy - r * math.sin(ang)), (cx + r * math.cos(ang), cy + r * math.sin(ang))], fill=rgba(BLUE, 255 * p * a1), width=10)
                overlay(c, snow)
        src(c, 'Source: HDFC Sky (8 Dec 2026)', eo(prog(t, 0.8)) * a1)
    if t > cu['c2'] - 0.25:
        a = eo(prog(t, cu['c2'] - 0.25, 0.3))
        pop(c, 'YOUR PETROL PRICE?', W / 2, 400, t, cu['c2'], 104, WHITE)
        def pump(d, lay):
            x0, y0 = 330, 520
            d.rounded_rectangle([x0, y0, x0 + 300, y0 + 520], radius=26, fill=CARD, outline=rgba(GOLD, 255 * a), width=7)
            d.rounded_rectangle([x0 + 40, y0 + 50, x0 + 260, y0 + 200], radius=12, fill=(10, 10, 10, int(255 * a)), outline=rgba(GREY, 200 * a), width=4)
            d.rectangle([x0 - 20, y0 + 520, x0 + 320, y0 + 550], fill=rgba(GOLD_D, 255 * a))
            d.line([(x0 + 300, y0 + 260), (x0 + 380, y0 + 260), (x0 + 400, y0 + 300), (x0 + 400, y0 + 470)], fill=rgba(GREY, 255 * a), width=12, joint='curve')
            d.rounded_rectangle([x0 + 370, y0 + 180, x0 + 430, y0 + 270], radius=10, fill=rgba(GOLD, 255 * a))
        overlay(c, pump)
        blink = 0.75 + 0.25 * math.sin(t * 6)
        text(c, 'SAME', 480, 645, 'anton', 92, GOLD, alpha=a * blink)
        if t > cu['c2'] + 1.2:
            stamp(c, 'NO CHANGE SINCE MAY', W / 2, 1200, t, cu['c2'] + 1.2, 80, RED, rot=-5)
        src(c, 'Pump prices: OilPrice citing Hindustan Times (4 Dec 2026)', eo(prog(t, cu['c2'] + 0.5)))

def s_twist(c, t, cu):
    a1 = 1 - eo(prog(t, cu['d2'] - 0.25, 0.3))
    if a1 > 0:
        if t < cu['d2']:
            stamp(c, "HERE'S THE TWIST", W / 2, 760, t, cu['d1'] + 0.05, 112, GOLD, rot=-6)
    a2 = eo(prog(t, cu['d2'] - 0.2, 0.3)) * (1 - eo(prog(t, cu['d3'] - 0.25, 0.3)))
    if a2 > 0:
        text(c, 'THE WORLD, THIS WINTER', W / 2, 385, 'anton', 86, WHITE, alpha=a2)
        bars = [('PUMPED', 1.0, GOLD, 360), ('USED', 0.82, GREY, 720)]
        for lab, hgt, col, x in bars:
            p = eo(prog(t, cu['d2'] + 0.2, 0.9))
            top = 1100 - 520 * hgt * p
            def bar(d, lay, x=x, top=top, col=col):
                d.rounded_rectangle([x - 110, top, x + 110, 1100], radius=14, fill=rgba(col, 255 * a2))
            overlay(c, bar)
            text(c, lab, x, 1160, 'anton', 72, col, alpha=a2)
        rise(c, 'MORE OIL THAN IT USES', W / 2, 495, t, cu['d2'] + 1.1, 62, GOLD, 'anton', weight=400)
        src(c, 'IEA forecast of a surplus this quarter, via HDFC Sky (8 Dec 2026)', a2 * eo(prog(t, cu['d2'] + 0.6)))
    if t > cu['d3'] - 0.25:
        a = eo(prog(t, cu['d3'] - 0.25, 0.3))
        pop(c, 'SAUDI ARABIA', W / 2, 430, t, cu['d3'], 130, WHITE)
        def tag(d, lay):
            cx, cy = W / 2, 790
            sw = 1 + 0.03 * math.sin(t * 5)
            w, h = 300 * sw, 170 * sw
            d.polygon([(cx - w, cy - h), (cx + w - 90, cy - h), (cx + w, cy), (cx + w - 90, cy + h), (cx - w, cy + h)], fill=rgba(CARD, 255 * a), outline=rgba(GOLD, 255 * a))
            d.line([(cx - w, cy - h), (cx + w - 90, cy - h), (cx + w, cy), (cx + w - 90, cy + h), (cx - w, cy + h), (cx - w, cy - h)], fill=rgba(GOLD, 255 * a), width=7)
            d.ellipse([cx + w - 130, cy - 22, cx + w - 86, cy + 22], fill=(10, 10, 10, int(255 * a)))
        overlay(c, tag)
        text(c, 'PRICE CUT', W / 2 - 70, 760, 'anton', 120, RED, alpha=a)
        text(c, 'for Asian buyers', W / 2 - 70, 860, 'dms', 46, WHITE, alpha=a, weight=700)
        rise(c, "January crude, set by Saudi Aramco", W / 2, 1100, t, cu['d3'] + 1.0, 44, GREY, weight=600)
        src(c, 'Source: Kotak Neo (8 Dec 2026)', eo(prog(t, cu['d3'] + 0.5)))

def s_end(c, t, cu):
    # ENDING RULES: payoff (the idle ships), then the kicker on silence, slam, boom on its last word, question, hard cut
    k0 = cu['e1']; slam = k0 + 1.95; boom = k0 + 2.6
    a_ships = 1 - 0.75 * eo(prog(t, k0 - 0.1, 0.4))
    a_title = 1 - eo(prog(t, k0 - 0.1, 0.3))
    text(c, '87 MILLION', W / 2, 420, 'anton', 170, GOLD, alpha=eo(prog(t, cu['d4'] + 0.05, 0.3)) * a_title,
         scale=1.25 - 0.25 * eo(prog(t, cu['d4'] + 0.05, 0.3)))
    rise(c, 'BARRELS ON SHIPS, GOING NOWHERE', W / 2, 560, t, cu['d4'] + 0.5, 54, WHITE, 'anton', weight=400) if t < k0 - 0.1 else None
    def fleet(d, lay):
        for i in range(9):
            st = cu['d4'] + 0.6 + i * 0.16; p = eo(prog(t, st, 0.3))
            if p <= 0: continue
            col_i, row_i = i % 3, i // 3
            x = 230 + col_i * 310; y = 760 + row_i * 150 + 4 * math.sin(t * 2 + i)
            tanker(d, x, y + 20 * (1 - p), 0.36, a=int(255 * p * a_ships), col=GREY)
    overlay(c, fleet)
    if t < k0 - 0.1:
        src(c, 'Tankers idle 7+ days, week to 4 Dec. Business Standard, 8 Dec 2026', eo(prog(t, cu['d4'] + 0.6)))
    # kicker
    pa = eo(prog(t, k0 + 0.02, 0.25))
    if pa > 0:
        def band(d, lay):
            d.rectangle([0, 300, W, 1300], fill=(10, 10, 10, int(200 * pa)))
        overlay(c, band)
        text(c, "THE WAR DIDN'T END.", W / 2, 470, 'anton', 104, WHITE, alpha=pa)
    p = prog(t, slam, 0.28)
    if p > 0:
        sh = 7 * math.sin(t * 90) * max(0, 1 - (t - boom) / 0.3) if t > boom else 0
        text(c, 'TOO MUCH', W / 2 + sh, 690, 'anton', 210, GOLD, scale=1.8 - 0.8 * eo(p), alpha=eo(p * 1.4))
        text(c, 'OIL.', W / 2 + sh, 935, 'anton', 230, GOLD, scale=1.8 - 0.8 * eo(prog(t, slam + 0.3, 0.28)), alpha=eo(prog(t, slam + 0.3, 0.28) * 1.4))
    q = prog(t, k0 + 2.2, 0.35)
    if q > 0:
        def qbox(d, lay):
            d.rounded_rectangle([100, 1080, 980, 1220], radius=22, fill=(30, 26, 18, 235), outline=rgba(GOLD, 200), width=4)
        overlay(c, qbox, eo(q))
        text(c, 'When did your petrol last get cheaper?', W / 2, 1130, 'dms', 40, WHITE, alpha=eo(q), weight=700)
        text(c, 'Tell us in the comments', W / 2, 1183, 'dms', 34, GOLD, alpha=eo(q), weight=600)
    f = prog(t, boom, 0.3)
    if 0 < f < 1:
        a = int(70 * (1 - f))
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 240, 200, a)))

FN = {'hook': s_hook, 'war': s_war, 'india': s_india, 'twist': s_twist, 'end': s_end}

def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = frame_base(gt, T.total)
    keys = dict(SCENES)[name]
    cu = {k: T.cue(k, s0) for k in keys}
    t = gt - s0
    FN[name](c, t, cu)
    k = T.line_at(gt)
    if k: caption(c, CAP[k])
    return c

def audio():
    import audio as A
    S = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.0, 'hit'), (S['a2'] + 0.05, 'hit'), (S['b1'] + 1.0, 'stamp'), (S['b1a'] + 0.05, 'boom'),
           (S['b2'] + 0.2, 'rise'), (S['b3'] + 0.9, 'hit'), (S['b3a'] + 0.9, 'stamp'),
           (S['c1'] + 0.6, 'tick'), (S['c1'] + 1.6, 'tick'), (S['c2'] + 1.2, 'stamp'),
           (S['d1'] + 0.05, 'stamp'), (S['d2'] + 0.2, 'rise'), (S['d3'] + 0.05, 'hit'), (S['d4'] + 0.05, 'hit')]
    ev += [(S['d4'] + 0.6 + i * 0.16, 'tick') for i in range(0, 9, 2)]
    ev += [(S['e1'] + 1.95, 'hit'), (S['e1'] + 2.6, 'boom')]
    voice = [(S[k], f'{D}/vo/{k}.wav') for k in S]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=8, drop=S['e1'] - 0.4)
    print('audio ok', T.total)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        for g in sys.argv[2:]:
            draw(float(g)).convert('RGB').save(f'{D}/chk/f_{g}.jpg', quality=88)
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS))
            print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}, indent=0))
    elif mode == 'audio':
        audio()
