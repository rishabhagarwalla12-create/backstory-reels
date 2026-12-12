"""'67' reel (12 Dec 2026, 7 PM): "Six-seven just beat Gemini on India's Google trends. So what does it actually mean?"
How a meaningless meme spreads, told through 6-7: Skrilla's song -> LaMelo Ball edits -> the youth-game clip -> school bans
-> Dictionary.com's Word of the Year -> India's top 10 -> the teacher who killed it by joining in. Illustrated, 90-150 s.
python3 build.py info | still <t>... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/sixseven'
LINES = json.load(open('/home/claude/tts/sixseven.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('trend', ['b1', 'b2', 'b3', 'b4']), ('song', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('kid', ['d1', 'd2', 'd3', 'd4']), ('school', ['e1', 'e2', 'e3', 'e4']), ('word', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']),
          ('why', ['g1', 'g2', 'g3', 'g4']), ('teacher', ['h1', 'h2', 'h3', 'h4', 'h5']), ('end', ['i1', 'i2'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': "6-7 just beat Gemini on India's Google trends.", 'b1': "Google's list for 2026 came out on Wednesday.",
            'b3': 'And at No. 8, a number.', 'c1': 'It starts in America, late 2024.',
            'c2': "A rapper called Skrilla puts out a song with 6-7 in its title.", 'c5': '6 foot 7.',
            'd4': 'Two million TikTok posts by October 2025.', 'e3': "One teacher's rule: say it, and you write a 67-word essay.",
            'f1': 'Then Dictionary.com makes it the Word of the Year.', 'f6': 'No. 4 in the UAE. No. 8 here.',
            'h2': 'Number worksheets where every answer was 67 to 76.', 'h3': 'One teacher asked her class: "So, you mean six or seven?"',
            'i1': "So what does 6-7 mean? It means you're in on the joke."})

STREET = street_world(('MOBILE SHOP', 'CHAI STALL', 'TUITION CLASSES', 'SWEETS', 'CYBER CAFE'), seed=5)
COURT = court_world()
STAGE = stage(spot=1.0, curtain=(60, 40, 120))
CLASS_MATH = classroom(('MATHS', '6 × 7 = ?'))
CLASS_BAN = classroom(('NO 6-7', 'IN CLASS!'), board_col=(70, 50, 50))
CLASS_FR = classroom(('ANSWERS', '67  68  69  70  71', '72  73  74  75  76'))
HALL = hall(False)
KIDC = [(222, 108, 58), (58, 98, 158), (128, 72, 124), (46, 124, 84), (196, 62, 52)]


@functools.lru_cache(maxsize=1)
def open_sky():
    c = sky(W, H, (150, 196, 232), (236, 240, 244)).copy()
    for i in range(4): c.alpha_composite(cloud(240 + 30 * i, i + 3), (int(i * 270 - 40), 300 + (i % 2) * 160))
    c.alpha_composite(skyline(1080, 520, 12), (0, 1400 - 520)); c.alpha_composite(road(1080, H - 1400), (0, 1400))
    return c


def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.25 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def dim(c, a=150, col=(20, 22, 32)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (a,)))
def pop_in(c, im, x, y, t, t0, dur=0.4, rot=0, extra=1.0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.4), rot=rot)
def card_text(lines, w=600, size=60, sub=None, col=INK):
    h = 60 + len(lines) * int(size * 1.25) + (60 if sub else 0); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    im = p.img()
    for k, l in enumerate(lines):
        tx = text_img(l, 'anton', size, col); im.alpha_composite(tx, (int(w / 2 - tx.width / 2), int(30 + k * size * 1.25)))
    if sub:
        ty = ptext(sub, 30, (110, 100, 90)); im.alpha_composite(ty, (int(w / 2 - ty.width / 2), h - 70))
    return im
def ph(t, speed=9.0, k=0): return round(math.sin(t * speed + k * 1.3), 1)
def kid(c, x, t, i=0, h=380, moving=True, shout=False, ground=GROUND, cap=None, dy=0):
    im = gesture_kid(h, KIDC[i % len(KIDC)], i % 3, ph(t, 9, i) if moving else 0.0, shout, cap=cap)
    on_ground(c, im, x, dy=dy, ground=ground)
def desks(c, t, moving=True, laugh=False, n=3, y=1330, h=340):
    for i, x in enumerate((200, 540, 880)[:n]):
        b = -abs(math.sin(t * 12 + i)) * 14 if laugh else 0
        kid(c, x, t, i + 1, h=h, moving=moving, shout=laugh, ground=y, dy=b)
        on_ground(c, school_desk(250), x, ground=y + 40)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(STREET, x=200, zoom=1.0 + 0.05 * t / 6))
    sh = math.sin(t * 30) * 7 * (1 - prog(t, 0, 0.35))
    kid(c, 270 + sh, t, 0, h=470, shout=(t < cu['a2'] + DURS['a2']), cap=(46, 124, 84))
    res = (('T20 World Cup', False), ('67', True), ('Google Gemini', False))
    paste(c, search_phone(380, '', res, 3, 1.0, start=7), 745 + sh, 1120, scale=hit_scale(t, 0.0, 0.35) * (1 + 0.025 * math.sin(t * 5)))
    paste(c, banner(('6-7 BEAT', 'GEMINI'), 150, gold_words=('6-7',)), W / 2 + sh, 490)
    paste(c, pill("ON INDIA'S GOOGLE TRENDS", 'gold', 42), W / 2 + sh, 735)
    if t >= cu['a2']:
        q = prog(t, cu['a2'], 0.3); dim(c, int(150 * eo(q)))
        pop_in(c, banner(('SO WHAT DOES', 'IT MEAN?'), 130, gold_words=('MEAN?',)), W / 2, 1010, t, cu['a2'] + 0.1)


def s_trend(c, t, cu):
    c.alpha_composite(view(STREET, x=40 + 160 * eio(t / 10)))
    on_ground(c, person('woman', (196, 62, 52), skin=1, h=380), 130)
    on_ground(c, person('man', (58, 98, 158), skin=2, h=400), 950, dy=walk_y(t) * 0.3)
    if t < cu['b3']:
        res = (('Gold rate today', True), ('IPL', False)); typed = clamp((t - 0.2) / 1.2)
        shown = 0 if t < cu['b2'] else (1 if t < cu['b2'] + 1.2 else 2)
        pop_in(c, search_phone(400, 'year in search', res, shown, typed), W / 2, 800, t, 0.05)
        pin(c, 'GOOGLE · INDIA · 2026', 'dark', 40, W / 2, 330, t, 0.3)
    elif t < cu['b4']:
        res = (('Silver rate today', False), ('T20 World Cup', False), ('67', True), ('Google Gemini', False))
        shown = 2 if t < cu['b3'] + 0.9 else 4
        paste(c, search_phone(400, 'year in search', res, shown, 1.0, start=6), W / 2, 800, scale=hit_scale(t, cu['b3'] + 0.9))
        if t >= cu['b3'] + 0.9: stamp(c, 'NO. 8: A NUMBER', W / 2, 330, t, cu['b3'] + 0.9, 64, RED, rot=-3)
    else:
        res = (('67 meme', True), ('Ravi Kishan memes', False), ('Varun Dhawan meme', False))
        pop_in(c, search_phone(400, '', res, 3, 1.0, title='TRENDING MEMES · INDIA 2026'), W / 2, 800, t, cu['b4'])
        pin(c, 'NO. 1 MEME OF 2026', 'gold', 52, W / 2, 330, t, cu['b4'] + 0.6)
    src_pill(c, "Source: Google India Year in Search 2026 via Beebom & FPJ (9 Dec 2026)",
             alpha=eo(prog(t, cu['b1'], 0.3)), y=1395)


def s_song(c, t, cu):
    if t < cu['c3']:
        c.alpha_composite(view(STAGE, x=0, zoom=1.0 + 0.04 * t / 6))
        bob = math.sin(t * 7) * 6
        r = person('man', (40, 40, 48), skin=2, h=480)
        on_ground(c, r, W / 2, ground=1300, dy=bob)
        paste(c, mic(56), W / 2 + 70, 1300 - 480 * 0.62 + bob, rot=-20)
        notes_float(c, W / 2, 900, t, n=5, w=70, spread=500)
        pin(c, 'AMERICA · LATE 2024', 'light', 44, W / 2, 380, t, 0.2)
        if t >= cu['c2']:
            pop_in(c, card_text(("'DOOT DOOT (6 7)'",), 760, 80, 'a song by the rapper Skrilla'), W / 2, 600, t, cu['c2'] + 1.0)
    else:
        c.alpha_composite(view(COURT, x=200 + 120 * eio((t - cu['c3']) / 8)))
        notes_float(c, 300, 700, t, n=3, w=60, spread=200)
        pl = person('man', (196, 62, 52), skin=1, h=640)
        on_ground(c, pl, 620)
        by = 1330 - abs(math.sin(t * 5)) * 220
        paste(c, basketball(90), 720, by)
        if t < cu['c4']:
            pin(c, 'SONG + BASKETBALL CLIPS', 'dark', 44, W / 2, 380, t, cu['c3'] + 0.2)
        else:
            pin(c, 'LaMelo Ball, NBA player', 'light', 40, W / 2, 380, t, cu['c4'] + 0.1)
            q = prog(t, cu['c4'] + 1.0, 0.5)
            if q > 0:
                rl = height_ruler(640); paste(c, rl, 400, 1360 - 320, alpha=eo(q))
            if t >= cu['c5']:
                pop_in(c, card_text(('6 FT 7 IN',), 520, 110), W / 2, 600, t, cu['c5'], extra=hit_scale(t, cu['c5'] + 0.3))
    src_pill(c, "Source: Dictionary.com ('67' slang entry); Deseret News (23 Oct 2025)", alpha=eo(prog(t, cu['c2'], 0.3)), y=1395)


def s_kid(c, t, cu):
    c.alpha_composite(view(COURT, x=120 + 200 * eio(t / 12), zoom=1.0 + 0.04 * t / 12))
    moving = t >= cu['d2']
    if t < cu['d4']:
        kid(c, W / 2, t, 3, h=470, moving=moving, shout=(t < cu['d2']), cap=(222, 108, 58))
        if t < cu['d2']:
            pin(c, 'A YOUTH BASKETBALL GAME', 'light', 42, W / 2, 380, t, cu['d1'] + 0.2)
            pop_in(c, speech('6-7!', size=60), W / 2 + 160, 760, t, cu['d1'] + 1.2)
        elif t < cu['d3']:
            pin(c, 'PALMS UP · UP AND DOWN', 'gold', 46, W / 2, 380, t, cu['d2'] + 0.8)
        else:
            for k, (x, y) in enumerate(((170, 520), (910, 560), (200, 900), (880, 940))):
                pop_in(c, video_tile(150, k), x, y, t, cu['d3'] + 0.15 * k, rot=(-8, 6, 5, -6)[k])
            stamp(c, 'VIRAL', W / 2, 400, t, cu['d3'] + 0.2, 110, RED, rot=-6)
    else:
        dim(c, 170)
        n = int(clamp((t - cu['d4']) / 1.8) * 28)
        for k in range(n):
            x = 130 + (k % 7) * 136; y = 420 + (k // 7) * 230
            paste(c, video_tile(120, k % 9), x, y, scale=0.95, rot=((k * 37) % 11 - 5))
        pop_in(c, card_text(('2 MILLION+',), 620, 110, 'TikTok posts tagged #67, Oct 2025'), W / 2, 1000, t, cu['d4'] + 0.8, extra=hit_scale(t, cu['d4'] + 1.2))
    src_pill(c, 'Source: Dictionary.com; Deseret News (23 Oct 2025); Education Week (29 Oct 2025)', alpha=eo(prog(t, cu['d1'], 0.3)), y=1395)


def s_school(c, t, cu):
    if t < cu['e2']:
        c.alpha_composite(view(CLASS_MATH, zoom=1.0 + 0.03 * t / 4))
        desks(c, t, moving=True, laugh=True)
        dim(c, int(110 * (1 - prog(t, cu['e1'] + 1.6, 0.3))))
        if t < cu['e1'] + 1.7: pop_in(c, banner(("HERE'S WHERE IT", 'GETS STRANGE'), 110, gold_words=('STRANGE',)), W / 2, 880, t, cu['e1'])
    else:
        c.alpha_composite(view(CLASS_BAN, zoom=1.02))
        on_ground(c, person('woman', (58, 98, 158), skin=0, h=440), 140, ground=1180)
        if t < cu['e4']:
            desks(c, t, moving=True, laugh=False)
            if t < cu['e3']:
                stamp(c, 'BANNED', W / 2, 860, t, cu['e2'] + 2.6, 110, RED, rot=-7)
                pin(c, 'SOME US SCHOOLS', 'dark', 44, W / 2, 1020, t, cu['e2'] + 2.0)
            else:
                pop_in(c, clipboard('CLASS RULE', ('Say 6-7?', 'Write a 67-word essay.'), 1.0, 600, (196, 62, 52), 1.9), W / 2, 820, t, cu['e3'] + 0.2, rot=-3)
        else:
            desks(c, t, moving=True, laugh=False)
            pop_in(c, clipboard('BANNED WORDS', ('6 7',), 1.0, 420, (196, 62, 52), 2.6), 760, 760, t, cu['e4'] + 0.2, rot=4)
            if t >= cu['e4'] + 0.9: overlay(c, lambda d, lay: d.line([(640, 770), (800, 752)], fill=RED + (255,), width=10))
            pin(c, 'SO THEY JUST DO THE MOVE', 'gold', 44, W / 2, 1040, t, cu['e4'] + 1.6)
    src_pill(c, "Source: Axios (6 Oct 2025): classroom bans and teachers' rules", alpha=eo(prog(t, cu['e2'], 0.3)), y=1395)


def s_word(c, t, cu):
    if t < cu['f5']:
        c.alpha_composite(view(HALL, zoom=1.0 + 0.03 * t / 10))
        bk = dict_book(700)
        pop_in(c, bk, W / 2, 1130 - bk.height / 2 + 40, t, 0.1)
        pin(c, 'DICTIONARY.COM · 2025', 'dark', 40, W / 2, 330, t, 0.3)
        if t >= cu['f2']:
            pin(c, 'MEANING:', 'light', 50, W / 2, 1200, t, cu['f2'])
        if t >= cu['f3']:
            stamp(c, 'LARGELY NONSENSICAL', W / 2, 1300, t, cu['f3'] + 0.05, 76, RED, rot=-4)
        if t >= cu['f4']:
            dim(c, 90, (250, 246, 236))
            pin(c, 'so-so?', 'light', 60, 330, 470 + 30 * math.sin(t * 5), t, cu['f4'] + 0.4)
            pin(c, 'maybe this, maybe that', 'gold', 50, 620, 640 - 30 * math.sin(t * 5), t, cu['f4'] + 1.2)
    else:
        c.alpha_composite(open_sky()); year_pill(c, '2026')
        for k, (fl, rank, x, t0) in enumerate((('uae', 'NO. 4', 300, cu['f6']), ('india', 'NO. 8', 780, cu['f6'] + 1.4))):
            pop_in(c, flag(fl, 300), x, 700, t, t0 - 0.6 if k == 0 else t0 - 0.2)
            pop_in(c, card_text((rank,), 300, 110), x, 980, t, t0 + 0.2, extra=hit_scale(t, t0 + 0.6))
        pin(c, "6-7 IN GOOGLE'S 2026 TRENDS", 'dark', 40, W / 2, 400, t, cu['f5'] + 0.2)
    src = ('Source: Dictionary.com; NPR (31 Oct 2025)' if t < cu['f5'] else
           'Source: Khaleej Times (10 Dec 2026); Google India via Beebom (9 Dec 2026)')
    src_pill(c, src, alpha=eo(prog(t, cu['f1'], 0.3)), y=1395)


def s_why(c, t, cu):
    c.alpha_composite(view(STREET, x=300 - 100 * eio(t / 12)))
    if t < cu['g2']:
        dim(c, 150)
        pop_in(c, banner(('WHY REPEAT A WORD', 'THAT MEANS NOTHING?'), 100, gold_words=('NOTHING?',)), W / 2, 800, t, cu['g1'])
    else:
        laugh = t >= cu['g4']
        for i, x in enumerate((140, 330)):
            b = -abs(math.sin(t * 12 + i)) * 16 if laugh else 0
            kid(c, x, t, i, h=380, moving=True, shout=True, dy=b)
        on_ground(c, person('office', (70, 80, 100), skin=1, h=440), 900)
        pop_in(c, padlock(190), W / 2 + 60, 1050, t, cu['g2'] + 0.1, extra=hit_scale(t, cu['g2'] + 0.4))
        if not laugh: pin(c, 'A PASSWORD', 'gold', 56, W / 2, 380, t, cu['g2'] + 0.3)
        if cu['g3'] <= t < cu['g4']:
            pop_in(c, speech('6-7!', size=56), 240, 760, t, cu['g3'] + 0.1)
            pop_in(c, speech('What does / it mean?', size=40, tail='right'), 820, 700, t, cu['g3'] + 1.7)
            pin(c, 'IN', 'dark', 44, 235, 900, t, cu['g3'] + 0.6)
            pin(c, 'OUT', 'red', 44, 900, 860, t, cu['g3'] + 2.0)
        if laugh:
            stamp(c, 'BAN IT?', W / 2, 480, t, cu['g4'] + 0.2, 100, RED, rot=-6)
            pin(c, 'IT GETS FUNNIER', 'gold', 52, W / 2, 640, t, cu['g4'] + 1.0)
    src_pill(c, "Source: Axios (6 Oct 2025): '6' and '7' are 'an efficient generational litmus test'", alpha=eo(prog(t, cu['g2'], 0.3)), y=1395)


def s_teacher(c, t, cu):
    c.alpha_composite(view(CLASS_FR, zoom=1.0 + 0.03 * t / 14))
    on_ground(c, person('woman', (46, 124, 84), skin=1, h=440), 140, ground=1180)
    laugh = cu['h4'] <= t < cu['h4'] + 1.4
    still = t >= cu['h4'] + 1.4
    desks(c, t, moving=not still, laugh=laugh)
    if t < cu['h2']:
        pin(c, 'TRY THE OPPOSITE', 'gold', 50, W / 2, 900, t, cu['h1'] + 0.6)
    elif t < cu['h3']:
        ws = clipboard('FRENCH NUMBERS', ('soixante-sept = 67', 'soixante-huit = 68', 'soixante-neuf = 69', 'soixante-dix = 70', '...', 'soixante-seize = 76'),
                       clamp((t - cu['h2'] - 0.3) / 2.2), 600, (58, 98, 158), 1.45)
        pop_in(c, ws, 620, 830, t, cu['h2'] + 0.1, rot=3)
    elif t < cu['h4']:
        pop_in(c, speech('So, you mean / six or seven?', size=46), 470, 830, t, cu['h3'] + 1.4)
    elif t < cu['h5']:
        if t >= cu['h4'] + 1.3: stamp(c, 'THEY STOPPED', W / 2, 880, t, cu['h4'] + 1.3, 96, RED, rot=-5)
    else:
        dim(c, 120)
        pop_in(c, banner(("IT WASN'T", 'COOL ANYMORE'), 120, gold_words=('COOL',)), W / 2, 820, t, cu['h5'] + 1.3)
    src_pill(c, 'Source: Education Week (29 Oct 2025): teachers on the AATF forum; April Anderson, Michigan', alpha=eo(prog(t, cu['h2'], 0.3)), y=1395)


def s_end(c, t, cu):
    c.alpha_composite(view(STREET, x=220, zoom=1.04)); dim(c, 120)
    for i, x in enumerate((150, 930)): kid(c, x, t, i + 2, h=360)
    k0 = cu['i1']; kick = cu['i2']
    p1 = prog(t, k0 + 1.9, 0.3)
    if p1 > 0:
        paste(c, banner(("IT MEANS YOU'RE", 'IN ON THE JOKE.'), 100, gold_words=('JOKE.',)), W / 2, 450 if t >= kick else 620,
              scale=(1.3 - 0.3 * eo(p1)) * (0.8 if t >= kick else 1), alpha=eo(p1 * 1.4))
    else:
        pop_in(c, banner(('SO WHAT DOES', '6-7 MEAN?'), 110, gold_words=('6-7',)), W / 2, 620, t, k0)
    if t >= kick:
        p2 = prog(t, kick, 0.35)
        paste(c, banner(('GOOGLED IT?', "YOU'RE NOT."), 160, gold_words=('NOT.', 'GOOGLED')), W / 2, 800, scale=1.4 - 0.4 * eo(p2), alpha=eo(p2 * 1.4))
        if t < kick + 0.25:
            overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, kick, 0.3))))))
        qb = prog(t, kick + 0.6, 0.4)
        if qb > 0:
            box = Image.new('RGBA', (880, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
            d.rounded_rectangle([0, 0, 879, 169], radius=24, fill=(20, 22, 32, 235), outline=GOLD + (255,), width=4)
            box.alpha_composite(ptext('Who do you know that still says 6-7?', 40, (255, 255, 255)), (40, 26))
            box.alpha_composite(ptext('Tell us in the comments', 32, GOLD), (40, 98))
            paste(c, box, W / 2, 1150, alpha=eo(qb))


FN = {'hook': s_hook, 'trend': s_trend, 'song': s_song, 'kid': s_kid, 'school': s_school, 'word': s_word, 'why': s_why, 'teacher': s_teacher, 'end': s_end}
YEARS = {'song': '2024', 'kid': '2025', 'school': '2025'}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}
    FN[name](c, gt - s0, cu)
    lt = gt - s0
    yr = YEARS.get(name)
    if name == 'word' and lt < cu['f5']: yr = '2025'
    c = scene_frame(c, gt, T.total, year=yr)
    k = T.line_at(gt)
    if k and k != 'i2': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (S_['a2'] + 0.1, 'hit')]
    ev += [(S_['b2'], 'tick'), (S_['b2'] + 1.2, 'tick'), (S_['b3'] + 0.9, 'stamp'), (S_['b4'] + 0.6, 'hit')]
    ev += [(S_['c1'] + 0.2, 'tick'), (S_['c2'] + 1.0, 'hit'), (S_['c4'] + 1.0, 'rise'), (S_['c5'] + 0.3, 'hit')]
    ev += [(S_['d1'] + 1.2, 'tick'), (S_['d2'] + 0.8, 'tick'), (S_['d3'] + 0.2, 'stamp'), (S_['d4'] + 0.2, 'rise'), (S_['d4'] + 1.2, 'hit')]
    ev += [(S_['e1'], 'hit'), (S_['e2'] + 2.6, 'stamp'), (S_['e3'] + 0.2, 'tick'), (S_['e4'] + 0.9, 'stamp')]
    ev += [(S_['f1'] + 0.1, 'hit'), (S_['f3'] + 0.05, 'stamp'), (S_['f4'] + 0.4, 'tick'), (S_['f4'] + 1.2, 'tick'), (S_['f6'] + 0.6, 'hit'), (S_['f6'] + 2.0, 'hit')]
    ev += [(S_['g1'], 'hit'), (S_['g2'] + 0.4, 'hit'), (S_['g3'] + 0.1, 'tick'), (S_['g3'] + 1.7, 'tick'), (S_['g4'] + 0.2, 'stamp')]
    ev += [(S_['h2'] + 0.1, 'tick'), (S_['h3'] + 1.4, 'tick'), (S_['h4'] + 1.3, 'stamp'), (S_['h5'] + 1.3, 'hit')]
    ev += [(S_['i1'], 'hit'), (S_['i1'] + 1.9, 'hit'), (S_['i2'], 'hit'), (S_['i2'] + DURS['i2'] - 0.15, 'boom')]
    voice = [(S_[k], f'{D}/vo/{k}.wav') for k in S_]
    A.build(T.total, voice, ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=37, drop=S_['i2'] - 0.4)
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
