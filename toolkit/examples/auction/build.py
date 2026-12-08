import sys, json, math, os
sys.path.insert(0, '/home/claude/lib')
from reel import *

D = '/home/claude/auction'
LINES = json.load(open('/home/claude/tts/auction.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('funnel', ['b1', 'b2']), ('teams', ['c1', 'c2', 'c3']),
          ('seats', ['d1', 'd2', 'd3']), ('end', ['e1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP['b1'] = '1,220 players signed up for the IPL 2027 auction.'
CAP['b2'] = 'Only 282 made the final list.'
CAP['c3'] = "Sehwag's son, Aaryavir? Player of the Tournament at the Under-19 Asia Cup."
CAP['d3'] = 'So on 16 December, there are just 66 seats.'
CAP['e1'] = "Warner's out early. Over 200 more follow on auction day."
CAP['c2'] = 'Warner, Bairstow, Conway: all left out.'

CARD = (24, 21, 15, 255)

def src(c, s, alpha=1):
    text(c, s, W / 2, 1390, 'dms', 30, GREY, alpha=alpha, weight=500)

def badge(c, s, cx, cy, col, scale=1.0, alpha=1.0):
    im = text_img(s, 'anton', 92, col)
    pad = 22; b = Image.new('RGBA', (im.width + pad * 2, im.height + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(b); d.rounded_rectangle([4, 4, b.width - 5, b.height - 5], radius=16, outline=col + (255,), width=8)
    b.alpha_composite(im, (pad, pad // 2 - 2))
    paste(c, b, cx, cy, scale=scale, alpha=alpha)

# ---------------- scenes ----------------
def s_hook(c, t, cu):
    text(c, 'IPL 2027 AUCTION · FINAL LIST', W / 2, 395, 'dms', 38, GREY, weight=800, spacing=3)
    rows = [("SEHWAG'S SON", 'IN', GOLD, 580), ('DAVID WARNER', 'OUT', RED, 840)]
    for i, (name, tag, col, cy) in enumerate(rows):
        def card(d, lay, cy=cy, col=col):
            d.rounded_rectangle([90, cy - 110, 990, cy + 110], radius=26, fill=CARD, outline=rgba(col, 200), width=5)
        overlay(c, card)
        text(c, name, 135, cy, 'anton', 112, WHITE, anchor='l')
        pulse = 1 + 0.035 * math.sin(t * 5 + i * 1.6)
        badge(c, tag, 870, cy, col, scale=pulse)
    # strike through Warner when the voice says "didn't"
    p = eo(prog(t, cu['a1'] + 3.0, 0.35))
    if p > 0:
        def strike(d, lay):
            d.line([(125, 848), (125 + 600 * p, 832)], fill=RED + (255,), width=12)
        overlay(c, strike)
    pop(c, 'WHO DECIDES?', W / 2, 1150, t, cu['a2'], 150, GOLD)
    if t > cu['a2'] + 0.3:
        paste(c, logo(150), W / 2, 1320, scale=0.5 + 0.5 * back(prog(t, cu['a2'] + 0.3, 0.4)), alpha=eo(prog(t, cu['a2'] + 0.3)), rot=6 * math.sin(t * 2.5))

def s_funnel(c, t, cu):
    p = prog(t, 0.05, 1.0)
    v = int(round(1220 * eo(p)))
    text(c, f'{v:,}', W / 2, 420, 'anton', 200, WHITE, alpha=eo(prog(t, 0.0, 0.25)))
    rise(c, 'SIGNED UP', W / 2, 590, t, 0.25, 64, GREY, 'anton', weight=400)
    # funnel
    top, bot = 680, 950
    fa = eo(prog(t, 0.4, 0.4))
    def fun(d, lay):
        d.line([(160, top), (420, bot)], fill=GOLD + (255,), width=10)
        d.line([(920, top), (660, bot)], fill=GOLD + (255,), width=10)
        d.line([(420, bot), (420, bot + 40)], fill=GOLD + (255,), width=10)
        d.line([(660, bot), (660, bot + 40)], fill=GOLD + (255,), width=10)
        rng = np.random.default_rng(3)
        for k in range(70):
            ph = (t * 0.55 + rng.random()) % 1.0
            y = top + 10 + ph * (bot - top + 30)
            f = min(1, (y - top) / (bot - top))
            half = 370 - (370 - 110) * f
            x = W / 2 + (rng.random() * 2 - 1) * (half - 20)
            out = rng.random() < 0.75 and y > top + (bot - top) * 0.55
            if out: continue
            r = 9
            d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(WHITE, 210))
    overlay(c, fun, fa)
    if t > cu['b2'] - 0.1:
        pop(c, '282', W / 2, 1150, t, cu['b2'] + 0.15, 220, GOLD)
        rise(c, 'MADE THE FINAL LIST', W / 2, 1300, t, cu['b2'] + 0.5, 54, WHITE, weight=800)
    src(c, 'Source: IPL auction list via Outlook India & MyKhel, 3 Dec 2026', eo(prog(t, cu['b2'] + 0.6)))

def clipboard(d, x, y, col=GOLD, a=255, check_p=1.0):
    d.rounded_rectangle([x - 62, y - 80, x + 62, y + 80], radius=12, fill=(30, 26, 18, a), outline=rgba(col, a), width=6)
    d.rounded_rectangle([x - 28, y - 92, x + 28, y - 70], radius=6, fill=rgba(col, a))
    for i in range(3):
        d.rectangle([x - 40, y - 40 + i * 34, x + 12, y - 30 + i * 34], fill=rgba(GREY, a))
    if check_p > 0:
        s = 34; cx, cy = x + 34, y + 44
        pts = [(cx - s * .5, cy), (cx - s * .12, cy + s * .38), (cx + s * .55, cy - s * .42)]
        d.line(pts[:2] if check_p < .5 else pts, fill=rgba(GOLD, a), width=8, joint='curve')

def s_teams(c, t, cu):
    fade_c2 = 1 - 0.8 * eo(prog(t, cu['c2'] - 0.2, 0.3))
    out_c3 = 1 - eo(prog(t, cu['c3'] - 0.25, 0.3))
    if out_c3 > 0:
        pop(c, "TEAMS' SHORTLISTS", W / 2, 415, t, 0.05, 112, WHITE)
        def boards(d, lay):
            for i in range(10):
                x = 175 + (i % 5) * 182; y = 630 + (i // 5) * 215
                p = prog(t, 0.3 + i * 0.09, 0.3)
                if p <= 0: continue
                clipboard(d, x, y + 30 * (1 - eo(p)), a=int(255 * eo(p) * fade_c2 * out_c3), check_p=prog(t, 0.6 + i * 0.09, 0.3))
        overlay(c, boards)
        # c2 name tags
        if t > cu['c2'] - 0.1:
            for i, n in enumerate(['WARNER', 'BAIRSTOW', 'CONWAY']):
                st = cu['c2'] + i * 0.35; p = eo(prog(t, st, 0.35))
                y = 600 + i * 165; x = W / 2 + 500 * (1 - p)
                def tag(d, lay, x=x, y=y, p=p):
                    d.rounded_rectangle([x - 270, y - 65, x + 270, y + 65], radius=20, fill=CARD, outline=rgba(GREY, 180), width=4)
                overlay(c, tag, p * out_c3)
                text(c, n, x, y, 'anton', 96, WHITE, alpha=p * out_c3)
                sp = eo(prog(t, st + 0.4, 0.25))
                if sp > 0:
                    overlay(c, lambda d, lay, x=x, y=y, sp=sp: d.line([(x - 230, y + 6), (x - 230 + 460 * sp, y - 6)], fill=RED + (255,), width=10), out_c3)
            if t > cu['c2'] + 1.3:
                stamp(c, 'LEFT OUT', W / 2, 1150, t, cu['c2'] + 1.3, 110, RED, rot=-7)
                if out_c3 < 1:
                    pass
    b = eo(prog(t, cu['c3'], 0.35))
    if b > 0:
        pop(c, "SEHWAG'S SON", W / 2, 440, t, cu['c3'], 130, WHITE)
        def trophy(d, lay):
            cx, cy = W / 2, 760
            d.pieslice([cx - 130, cy - 170, cx + 130, cy + 90], 0, 180, fill=GOLD + (255,))
            d.rectangle([cx - 130, cy - 80, cx + 130, cy - 40], fill=GOLD + (255,))
            d.arc([cx - 205, cy - 80, cx - 95, cy + 30], 90, 270, fill=GOLD + (255,), width=16)
            d.arc([cx + 95, cy - 80, cx + 205, cy + 30], 270, 90, fill=GOLD + (255,), width=16)
            d.rectangle([cx - 22, cy + 85, cx + 22, cy + 150], fill=GOLD + (255,))
            d.rounded_rectangle([cx - 105, cy + 150, cx + 105, cy + 195], radius=10, fill=GOLD_D + (255,))
        e = eo(prog(t, cu['c3'] + 0.2, 0.45))
        overlay(c, trophy, e)
        pop(c, 'PLAYER OF THE TOURNAMENT', W / 2, 1060, t, cu['c3'] + 1.3, 76, GOLD)
        rise(c, 'Under-19 Asia Cup', W / 2, 1160, t, cu['c3'] + 1.9, 50, WHITE, weight=700)
        rise(c, 'now on the IPL auction list', W / 2, 1240, t, cu['c3'] + 2.4, 40, GREY, weight=500)
        src(c, 'Sources: PTI via ThePrint (25 Nov 2026); Outlook India (3 Dec 2026)', eo(prog(t, cu['c3'] + 0.5)))

def s_seats(c, t, cu):
    a1 = 1 - eo(prog(t, cu['d2'] - 0.25, 0.3))
    if a1 > 0:
        pop(c, 'MAKING THE LIST', W / 2, 560, t, 0.05, 110, WHITE)
        pop(c, '= ROUND ONE', W / 2, 720, t, cu['d1'] + 1.2, 150, GOLD)
        if a1 < 1:
            pass
    if t > cu['d2'] - 0.2:
        a = eo(prog(t, cu['d2'] - 0.2, 0.3))
        text(c, 'EVERY IPL SQUAD SEAT', W / 2, 420, 'anton', 92, WHITE, alpha=a)
        fill_p = prog(t, cu['d2'] + 0.1, 1.6)
        glow = prog(t, cu['d3'], 0.4)
        def grid(d, lay):
            n_kept = int(184 * eo(fill_p))
            for i in range(250):
                col_i = i % 25; row_i = i // 25
                x = 118 + col_i * 34; y = 560 + row_i * 36
                kept = i < 184
                if kept and i < n_kept:
                    d.rounded_rectangle([x, y, x + 26, y + 28], radius=6, fill=(110, 104, 94, int(255 * a)))
                elif kept:
                    d.rounded_rectangle([x, y, x + 26, y + 28], radius=6, outline=(60, 56, 50, int(255 * a)), width=3)
                else:
                    if glow > 0:
                        d.rounded_rectangle([x, y, x + 26, y + 28], radius=6, fill=rgba(GOLD, int(255 * a * eo(glow))))
                    else:
                        d.rounded_rectangle([x, y, x + 26, y + 28], radius=6, outline=rgba(GOLD_D, int(255 * a)), width=3)
        overlay(c, grid)
        rise(c, 'grey = kept in November', W / 2, 960, t, cu['d2'] + 0.8, 40, GREY, weight=600)
        if t > cu['d3']:
            pop(c, '66 SEATS', W / 2, 1120, t, cu['d3'] + 1.2, 190, GOLD)
            rise(c, 'AUCTION · 16 DEC · GOA', W / 2, 1265, t, cu['d3'] + 1.6, 50, WHITE, weight=800)
        src(c, 'Sources: Outlook India, Khel Now (3–4 Dec 2026)', eo(prog(t, cu['d3'] + 0.5)))

def s_end(c, t, cu):
    # ENDING RULES: payoff + kicker on silence, slam, boom on the last word, question, hard cut (no logo card)
    k0 = cu['e1']; k2 = k0 + 1.39; boom = k0 + 3.45
    def pill(d, lay):
        d.rounded_rectangle([150, 400, 930, 540], radius=24, fill=CARD, outline=rgba(RED, 220), width=5)
    overlay(c, pill, eo(prog(t, 0.0, 0.25)))
    text(c, 'WARNER: OUT EARLY', W / 2, 470, 'anton', 100, RED, alpha=eo(prog(t, 0.0, 0.25)))
    p = prog(t, k2, 0.28)
    if p > 0:
        sh = 6 * math.sin(t * 90) * max(0, 1 - (t - boom) / 0.3) if t > boom else 0
        text(c, '200+ MORE', W / 2 + sh, 760, 'anton', 200, GOLD, scale=1.8 - 0.8 * eo(p), alpha=eo(p * 1.4))
        rise(c, 'FOLLOW ON AUCTION DAY', W / 2, 935, t, k2 + 0.9, 92, WHITE, 'anton', weight=400)
    q = prog(t, k0 + 3.0, 0.35)
    if q > 0:
        def qbox(d, lay):
            d.rounded_rectangle([110, 1060, 970, 1200], radius=22, fill=(30, 26, 18, 235), outline=rgba(GOLD, 200), width=4)
        overlay(c, qbox, eo(q))
        text(c, "Would your team bid for Sehwag's son?", W / 2, 1110, 'dms', 40, WHITE, alpha=eo(q), weight=700)
        text(c, 'Tell us in the comments', W / 2, 1163, 'dms', 34, GOLD, alpha=eo(q), weight=600)
    f = prog(t, boom, 0.3)
    if 0 < f < 1:
        a = int(70 * (1 - f))
        overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 240, 200, a)))

FN = {'hook': s_hook, 'funnel': s_funnel, 'teams': s_teams, 'seats': s_seats, 'end': s_end}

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
    ev += [(0.03, 'hit'), (S['a1'] + 3.0, 'stamp'), (S['a2'], 'hit'),
           (B['funnel'] + 0.05, 'rise'), (S['b2'] + 0.15, 'hit')]
    ev += [(B['teams'] + 0.3 + i * 0.09, 'tick') for i in range(0, 10, 2)]
    ev += [(S['c2'] + i * 0.35 + 0.4, 'tick') for i in range(3)] + [(S['c2'] + 1.3, 'stamp'), (S['c3'] + 0.2, 'hit'),
           (S['d1'] + 1.2, 'hit'), (S['d3'] + 1.2, 'stamp'), (S['e1'] + 1.39, 'hit'), (S['e1'] + 3.45, 'boom')]
    voice = [(S[k], f'{D}/vo/{k}.wav') for k in S]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=5, drop=S['e1'] - 0.4)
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
