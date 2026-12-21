"""HINDI TWIN (YouTube only, 21 Dec 2026) of the plastic ₹10 note reel (20 Dec 2026, 7 PM): the viral one is fake, a real one is planned, and heat beat Nigeria's.
Illustrated style, ~100 s. python3 build.py info | still <t>... | sheet <name> <t>... | cues | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/plastic_hi'
LINES = json.load(open('/home/claude/tts/plastic_hi.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('fake', ['b1', 'b2', 'b3']), ('plan', ['b4', 'b5', 'b6']), ('cotton', ['c1', 'c2', 'c3', 'c4', 'c5']), ('plastic', ['d1', 'd2', 'd3', 'd4']),
          ('india', ['e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7']), ('nigeria', ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']), ('now', ['g1', 'g2']), ('end', ['h1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'प्लास्टिक का ₹10 वाला नोट नकली है। असली आने वाला है।', 'b1': 'इस हफ़्ते, चमकते प्लास्टिक के ₹10 के नोट का वीडियो वायरल हुआ।', 'b5': '200 करोड़ नोट। ₹10 के और ₹20 के।',
            'c4': 'पिछले साल, भारत ने 1,700 करोड़ घिसे हुए नोट नष्ट किए।', 'c5': 'यानी लगभग 540, हर एक सेकंड।', 'd3': 'सबसे पहले ऑस्ट्रेलिया, 1988 में। वो भी दस का नोट।',
            'd4': 'आज 60 से ज़्यादा देश प्लास्टिक के नोट चलाते हैं।', 'e2': 'भारत ने ये प्लान पहली बार 2009 में बनाया।', 'e3': '100 करोड़ नोट, 5 ऐसे शहरों में, जिनका मौसम बिल्कुल अलग है।',
            'f2': '2007 से, नाइजीरिया ने अपने छोटे नोट प्लास्टिक के कर दिए।', 'f5': 'वहाँ के सेंट्रल बैंक ने दोष दिया, उनके शब्दों में, “अनोखी गरम जलवायु” को।', 'f6': '2013 तक, उसने कहा कि वो वापस कागज़ पर जाएगा।',
            'g1': 'तो अभी, कोई आपको प्लास्टिक का ₹10 का नोट दे, तो वो नकली है।'})
OK_C = (46, 160, 90); GRN20 = dict(col=(176, 190, 110), ink=(70, 84, 40)); CTR = 1340
STREET = street_world(); KITN = kitchen_world(); BANKW = city_world(label='RESERVE BANK'); MARKET = street_world(('FOODS', 'TAILOR', 'PHONES', 'FABRICS', 'BAKERY'), seed=4); BEACH = beach_world()


# ------------------------------------------------------------------ helpers
def pin(c, s, style, size, x, y, t, t0, dur=0.35, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, pill(s, style, size), x, y, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5), rot=rot)
def pop_in(c, im, x, y, t, t0, dur=0.4, extra=1.0, rot=0):
    q = prog(t, t0, dur)
    if q > 0: paste(c, im, x, y, scale=(0.6 + 0.4 * back(q)) * extra, alpha=eo(q * 1.5), rot=rot)
def src(c, s, t, t0): src_pill(c, s, alpha=eo(prog(t, t0, 0.3)), y=1410)
def dim(c, a=150, col=(10, 22, 44)): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=col + (int(a),)))
def shake(t, t0, dur=0.45, amp=16): q = prog(t, t0, dur); return amp * (1 - q) * math.sin(q * 34) if 0 < q < 1 else 0
def swing(t, a=3.0, w=1.7): return round(a * math.sin(t * w) * 2) / 2
def hit_scale(t, t0, dur=0.3): q = prog(t, t0, dur); return 1 + 0.15 * math.sin(min(1, q) * math.pi) if q > 0 else 1
def slam(c, lines, size, y, t, t0, gold=(), x=W / 2, dy=0): p = prog(t, t0, .3); paste(c, banner(tuple(lines), size, gold_words=gold), x, y + dy, scale=1.3 - .3 * eo(p), alpha=eo(p * 1.4))
def stand(c, im, x, y, scale=1.0, alpha=1.0, rot=0): paste(c, im, x, y - im.height * scale / 2, scale=scale, alpha=alpha, rot=rot)
def at(cu, k, f): return cu[k] + f * DURS[k]
def shiny(t, v='₹10', w=620, speed=.55, **kw): return polymer_note(v, w, shine=round(((t * speed) % 1.6) * 20) / 20, **kw)


@functools.lru_cache(maxsize=32)
def num_card(big, sub, w=430, col=INK, size=120):
    h = int(size * 1.35) + 84; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); im = p.img()
    b = text_img(big, 'anton', size, col); im.alpha_composite(b, (int(w / 2 - b.width / 2), 8)); s = ptext(sub, 32, (104, 96, 88)); im.alpha_composite(s, (int(w / 2 - s.width / 2), h - 68)); return im


@functools.lru_cache(maxsize=4)
def clip_phone(w=560):
    """A phone playing a vertical clip: empty screen (paste the subject on top), generic heart and share buttons, play bar."""
    h = int(w * 1.72); p = Pen(w, h); p.rect([5, 5, w - 5, h - 5], (30, 30, 36), lw=6, r=int(w * .12)); p.rect([w * .05, h * .03, w * .95, h * .97], (98, 128, 168), ol=None, r=int(w * .08)); p.rect([w * .05, h * .60, w * .95, h * .90], (74, 98, 134), ol=None)
    p.rect([w * .05, h * .80, w * .95, h * .97], (24, 28, 40), ol=None, r=int(w * .08)); p.rect([w * .05, h * .80, w * .95, h * .86], (24, 28, 40), ol=None)
    p.text('NEW PLASTIC NOTE!!', w * .40, h * .845, int(w * .058)); p.rect([w * .10, h * .905, w * .90, h * .918], (110, 116, 130), ol=None, r=4); p.rect([w * .10, h * .905, w * .52, h * .918], (255, 255, 255), ol=None, r=4)
    x, y, q = w * .86, h * .66, w * .035
    for s_ in (-1, 1): p.ell([x + s_ * q * .8 - q, y - q, x + s_ * q * .8 + q, y + q], (232, 60, 70), ol=None)
    p.poly([(x - q * 1.75, y + q * .35), (x + q * 1.75, y + q * .35), (x, y + q * 2.3)], (232, 60, 70), ol=None); p.poly([(x - q * 1.4, h * .745), (x + q * 1.7, h * .725), (x + q * .3, h * .775)], (255, 255, 255), ol=None)
    return p.img()


@functools.lru_cache(maxsize=2)
def q_flag(w=420):
    """A flag with a ? on it: the country we haven't named yet."""
    h = int(w * .62); p = Pen(w + 30, h + 250); p.rect([6, 4, 24, h + 244], (150, 110, 74), lw=4, r=6); p.poly([(24, 14), (24 + w * .5, 34), (w + 22, 10), (w + 22, h - 6), (24 + w * .5, h + 16), (24, h - 4)], (236, 232, 222), lw=6); p.text('?', 24 + w / 2, h / 2 + 12, int(h * .8), RED); return p.img()


@functools.lru_cache(maxsize=4)
def boll(s=200):
    """A cotton boll."""
    p = Pen(s, s * 1.2); k = s / 200; p.line([(100 * k, 150 * k), (96 * k, 236 * k)], (120, 92, 56), 10 * k)
    for a in (-1, 0, 1): p.poly([(100 * k, 176 * k), ((100 + a * 78 - 14) * k, 112 * k), ((100 + a * 78 + 14) * k, 104 * k)], (140, 104, 62), lw=3)
    for x, y, r in ((58, 84, 44), (142, 84, 44), (100, 56, 48), (100, 112, 46)): p.ell([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], (252, 250, 244), lw=4)
    for x, y, r in ((62, 84, 34), (138, 84, 34), (100, 62, 40), (100, 106, 36)): p.ell([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], (252, 250, 244), ol=None)
    return p.img()


@functools.lru_cache(maxsize=1)
def cotton_field():
    c = sky(1500, H, (120, 186, 226), (244, 240, 216)).copy(); r = np.random.default_rng(8); [c.alpha_composite(cloud(260, i), (80 + i * 480, 300 + 60 * (i % 2))) for i in range(3)]
    p = Pen(1500, H); p.rect([-10, 980, 1510, H + 10], (126, 152, 84), ol=None); c.alpha_composite(p.img())
    for row in range(5):
        y = 985 + row * 92; b = boll(70 + row * 24)
        for i in range(22 - row * 2): c.alpha_composite(b, (int(clamp((i + r.random() * .6) * 1500 / (21 - row * 2), 0, 1500 - b.width)), int(y - b.height * .4 + r.integers(-12, 12))))
    return c


def drops(c, x, y, t, t0, kind='in', n=14, spread=330, col=(70, 140, 226)):
    """Drops falling on a note at height y: 'in' vanish into it, 'off' bounce away."""
    r = np.random.default_rng(6)
    def fn(d, lay):
        for i in range(n):
            x0 = x + (r.random() - .5) * 2 * spread; ph = r.random(); f = (t - t0) * 1.15 - ph * .9
            if f < 0: continue
            f %= 1.15; s = 1 if x0 > x else -1
            if f < .55: yy = y - 420 * (1 - f / .55); xx = x0; a = 235
            elif kind == 'off': u = (f - .55) / .6; xx = x0 + s * 260 * u; yy = y - 210 * math.sin(math.pi * min(1, u * .8)) + 260 * u * u; a = int(235 * (1 - u))
            else: continue
            d.polygon([(xx, yy - 26), (xx - 11, yy), (xx + 11, yy)], fill=col + (a,)); d.ellipse([xx - 12, yy - 8, xx + 12, yy + 16], fill=col + (a,))
    overlay(c, fn)


def hot(c, a=90): overlay(c, lambda d, lay: d.rectangle([0, 230, W, H], fill=(255, 140, 40, int(a))))


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    fk = at(cu, 'a1', .53); rl = at(cu, 'a1', .66); a2 = cu['a2'] - .05; z = 1.0 + .03 * prog(t, 0, 6)
    c.alpha_composite(view(STREET, 180 + 14 * t, 0, z)); dim(c, 70)
    if t < rl:
        sx = shake(t, 0, .5, 12) + shake(t, fk, .4, 20); paste(c, clip_phone(600), W / 2 + sx, 880, rot=swing(t, 2, 3)); paste(c, shiny(t, w=800, speed=.9), W / 2 + sx, 800 + 14 * math.sin(t * 7), rot=-7 + 5 * math.sin(t * 6), scale=1.02 + .03 * math.sin(t * 5))
        paste(c, banner(('नकली ₹10 नोट',), 170, gold_words=('नकली',)), W / 2, 390, scale=1.02 + .03 * math.sin(t * 5)); fstamp(c, 'नकली', W / 2 + 10, 800, t, fk, size=230, rot=-10)
    elif t < a2:
        u = t - rl; sun_rays(c, W / 2, 960, 120, 900, t * 3, a=110); paste(c, shiny(u, w=860, speed=.9), W / 2, 960 + 500 * (1 - eo(u / .35)), scale=1.0 + .05 * back(prog(t, rl, .5)), rot=-4 + 2 * math.sin(t * 4)); slam(c, ('असली वाला', 'आ रहा है'), 150, 490, t, rl, ('असली',)); pin(c, 'प्लास्टिक', 'gold', 70, W / 2, 1290, t, rl + .3)
    else:
        gv = at(cu, 'a2', .50); wy = at(cu, 'a2', .84); sag = 60 * eio(prog(t, gv, .5)); paste(c, q_flag(520), 560, 1010 + sag, rot=3 * math.sin(t * 3)); slam(c, ('एक देश', 'हार गया') if t >= gv else ('एक देश', 'आज़मा चुका'), 150, 490, t, a2 if t < gv else gv, ('हार', 'गया'))
        pin(c, 'क्यों?', 'red', 110, W / 2, 1290, t, wy)


def s_fake(c, t, cu):
    b1, b2, b3 = cu['b1'], cu['b2'], cu['b3']
    if t < b2 - .1:
        c.alpha_composite(view(STREET, 60 + 20 * t, 0)); dim(c, 60); vir = at(cu, 'b1', .70)
        for k, (x, y, t0) in enumerate(((190, 640, vir), (890, 640, vir + .1), (190, 1120, vir + .2), (890, 1120, vir + .3), (540, 1150, vir + .15))):
            q = prog(t, t0, .35)
            if q > 0: paste(c, clip_phone(560), x, y, scale=.46 * (.6 + .4 * back(q)), alpha=eo(q * 1.5), rot=4 * math.sin(t * 3 + k)); paste(c, shiny(t + k * .3, w=620), x, y - 40, scale=.34, alpha=eo(q * 1.5), rot=-8 + 5 * math.sin(t * 5 + k))
        s = 1 - .34 * eio(prog(t, vir, .4)); paste(c, clip_phone(560), W / 2, 850 - 110 * (1 - s) / .34, scale=s, rot=swing(t, 2, 3)); paste(c, shiny(t, w=740), W / 2, 780 - 90 * (1 - s) / .34, scale=s, rot=-7 + 5 * math.sin(t * 6)); pin(c, 'वायरल', 'red', 66, W / 2, 320, t, vir)
    else:
        c.alpha_composite(view(BANKW, 210, 0, 1 + .02 * (t - b2))); cf = at(cu, 'b2', .70)
        pin(c, 'शुक्रवार, 18 दिसंबर', 'light', 52, W / 2, 320, t, b2)
        if t < b3 - .05: u = eo(prog(t, b2 + .1, .45)); paste(c, shiny(t, w=820), W / 2, 1060 + 500 * (1 - u) + shake(t, cf, .4, 14), rot=-4 + 3 * math.sin(t * 4)); fstamp(c, 'नकली', W / 2, 1060, t, cf, size=170, rot=-8)
        else:
            p = Pen(920, 330); p.rect([4, 4, 916, 326], (252, 250, 246), lw=6, r=30); im = p.img(); [paste(im, ptext(l, sz, cl), 460, y) for l, sz, cl, y in (('“ऐसा कोई नोट', 64, INK, 82), ('जारी नहीं किया”', 64, (196, 52, 44), 170), ('भारतीय रिज़र्व बैंक', 36, (104, 96, 88), 268))]; pop_in(c, im, W / 2, 1120, t, b3 + .25, rot=-1)
        src(c, 'RBI statement, 18 Dec 2026, via India TV and ANI', t, b2 + .2)


def s_plan(c, t, cu):
    b4, b5, b6 = cu['b4'], cu['b5'], cu['b6']
    if t < b5 - .1:
        c.alpha_composite(view(BANKW, 210, 0, 1.04 + .03 * t)); w2 = at(cu, 'b4', .62); dim(c, 50); pin(c, 'ट्विस्ट', 'dark', 60, W / 2, 330, t, b4)
        if t >= w2: u = eo(prog(t, w2, .5)); sun_rays(c, W / 2, 800, 100, 800, t * 3, a=110); paste(c, shiny(t, w=780, speed=1.0), W / 2, 1120 - 320 * u, scale=.35 + .65 * u, rot=-3 + 3 * math.sin(t * 4)); slam(c, ('वो चाहता है',), 150, 1190, t, w2 + .1, ('चाहता',))
    elif t < b6 - .05:
        c.alpha_composite(view(BANKW, 210, 0, 1.06)); dim(c, 110); tn = at(cu, 'b5', .58); tw = at(cu, 'b5', .80); slam(c, ('200 करोड़ नोट',), 140, 380, t, b5, ('200', 'करोड़'))
        for k, (v, x, t0, kw) in enumerate((('₹10', 290, tn, {}), ('₹20', 790, tw, GRN20))):
            for j in range(4, -1, -1):
                q = prog(t, t0 + .05 * (4 - j), .3)
                if q > 0: paste(c, polymer_note(v, 450, shine=.4, **kw), x + j * 5, 790 - j * 24 - 300 * (1 - eo(q)), alpha=eo(q * 2))
            pop_in(c, num_card('100 करोड़', f'{v} के नोट', 440, INK, 90), x, 1130, t, t0 + .25)
        src(c, 'Field trials cleared, Lok Sabha reply of 27 July 2026, via Mangalorean.com', t, b5 + .2)
    else:
        c.alpha_composite(view(STREET, 300, 0)); dim(c, 60); tst = at(cu, 'b6', .60); pop_in(c, calendar_page('अप्रैल', '2027', 560), W / 2, 760, t, at(cu, 'b6', .30), rot=swing(t, 2, 2.4)); pin(c, 'टारगेट', 'dark', 60, W / 2, 330, t, b6); pin(c, 'अगर टेस्ट ठीक रहे', 'red', 60, W / 2, 1230, t, tst)
        src(c, 'Target, “subject to successful testing”: Mangalorean.com, 11 Dec 2026', t, b6 + .2)


def s_cotton(c, t, cu):
    c1, c2, c3, c4, c5 = (cu[f'c{i}'] for i in range(1, 6))
    if t < c2 - .1:
        c.alpha_composite(view(STREET, 120 + 16 * t, 0)); dim(c, 50); paste(c, worn_note(w=860, wear=1.0), W / 2, 980, scale=.9 + .1 * back(prog(t, 0, .4)), rot=-5 + swing(t, 2, 2)); slam(c, ('कागज़ में', 'दिक्कत क्या है?'), 140, 480, t, c1 + .1, ('कागज़',))
    elif t < c3 - .1:
        ct = at(cu, 'c2', .72); c.alpha_composite(view(cotton_field(), 120 + 20 * (t - c2), 0)); paste(c, worn_note(w=780, wear=0.0), W / 2, 760, rot=-4 + 2 * math.sin(t * 3)); pin(c, 'असल में कागज़ नहीं', 'dark', 60, W / 2, 400, t, c2 + .35)
        for k, (x, y) in enumerate(((170, 640), (915, 660), (230, 960), (860, 950))): pop_in(c, boll(210), x, y, t, ct + .06 * k, rot=6 * math.sin(t * 2 + k))
        fstamp(c, 'ये कॉटन है', W / 2, 1180, t, ct + .1, size=160, col=OK_C); src(c, 'Business Standard, 29 May 2026: Indian notes use cotton-based paper', t, c2 + .3)
    elif t < c4 - .1:
        u = t - c3; s1, s2, s3 = at(cu, 'c3', .28), at(cu, 'c3', .50), at(cu, 'c3', .72); wr = .0 + .35 * eo(prog(t, s1, .3)) + .35 * eo(prog(t, s2, .3)) + .3 * eo(prog(t, s3 + .25, .3)); wr = round(wr * 10) / 10
        c.alpha_composite(view(KITN, 210, 0)); paste(c, worn_note(w=820, wear=wr), W / 2, 1010, rot=-3 + shake(t, s3 + .25, .4, 4))
        if t < s3: drops(c, W / 2, 960, t, s1 - .3, 'in', 18, 360, (70, 140, 226) if t >= s2 else (120, 186, 226))
        q = prog(t, s3 - .1, .3)
        if q > 0: paste(c, chai_glass(300, .82 - .5 * prog(t, s3 + .1, .7)), 770, 660, rot=60 * eio(q), alpha=eo(q * 2)); overlay(c, lambda d, lay: d.line([(640, 640), (610, 780), (604, 960)], fill=(190, 122, 66, 255), width=26, joint='curve')) if t > s3 + .15 else None
        pin(c, 'पसीना', 'dark', 60, 240, 400, t, s1); pin(c, 'बारिश', 'dark', 60, 540, 400, t, s2); pin(c, 'चाय', 'gold', 60, 820, 400, t, s3)
    else:
        c.alpha_composite(view(godown_world(), 210, 0)); dim(c, 40); big = at(cu, 'c4', .36); fast = t >= c5 - .05; n, sp = (9, 1.5) if not fast else (18, 2.9)
        for i in range(n): f = ((t * sp + i / n * 1.0) % 1); x = 260 + (i * 211) % 560; paste(c, worn_note(w=230, wear=1.0 if i % 2 else .5, col=((196, 158, 118), (176, 190, 130), (180, 170, 200))[i % 3]), x, 560 + 330 * f, rot=-30 + (i * 47) % 60) if f < .97 else None
        paste(c, shredder(800, 'घिसे हुए नोट'), W / 2, 1090 + (3 * math.sin(t * 60) if fast else 1.5 * math.sin(t * 40))); paste(c, shred_heap(560), W / 2, 1400)
        if not fast: pop_in(c, num_card('1,700 करोड़', 'नोट नष्ट हुए, 2025-26', 800, (196, 52, 44), 130), W / 2, 420, t, big)
        else:
            pop_in(c, num_card('540 हर सेकंड', '1,702 करोड़ नोट ÷ एक साल', 800, (196, 52, 44), 120), W / 2, 410, t, at(cu, 'c5', .18), extra=hit_scale(t, at(cu, 'c5', .6))); n_ = int((T.start['c4'] - c4 + t) * 540)
            q = prog(t, c5 + 1.5, .3)
            if q > 0: im = pill('ये रील शुरू होने से अब तक:  ' + f'{n_:,}', 'dark', 46); paste(c, im, W / 2, 640, alpha=eo(q), scale=.8 + .2 * back(q))
        src(c, 'RBI Annual Report 2025-26 (1,70,237 lakh notes), via ETV Bharat; our maths', t, c4 + .2)


def s_plastic(c, t, cu):
    d1, d2, d3, d4 = (cu[f'd{i}'] for i in range(1, 5))
    if t < d2 - .1:
        c.alpha_composite(view(KITN, 210, 0)); paste(c, shiny(t, w=860, speed=.8), W / 2, 1010, rot=-3 + 2 * math.sin(t * 3)); drops(c, W / 2, 900, t, -.5, 'off', 22, 380); slam(c, ('सब कुछ', 'बह जाता है'), 140, 470, t, at(cu, 'd1', .30), ('बह',))
    elif t < d3 - .1:
        c.alpha_composite(view(KITN, 210, 0)); dim(c, 90); up = at(cu, 'd2', .48); q = eo(prog(t, up, .9)); pin(c, 'नोट कितना चलता है', 'light', 50, W / 2, 340, t, d2)
        def fn(d, lay):
            d.rounded_rectangle([70, 440, 1010, 1200], radius=34, fill=(252, 250, 246, 245), outline=INK + (255,), width=5); d.rounded_rectangle([110, 660, 110 + 210 * eo(prog(t, d2, .4)), 770], radius=18, fill=(196, 158, 118, 255), outline=INK + (255,), width=4)
            if q > .02: d.rounded_rectangle([110, 1010, 110 + 840 * q, 1120], radius=18, fill=OK_C + (255,), outline=INK + (255,), width=4); [d.line([(110 + 210 * k, 1010), (110 + 210 * k, 1120)], fill=(252, 250, 246, 255), width=6) for k in range(1, 4) if 840 * q > 210 * k]
        overlay(c, fn); paste(c, worn_note(w=210, wear=1.0), 225, 560); paste(c, ptext('कागज़', 46, INK), 420, 560); paste(c, polymer_note(w=210), 225, 910); paste(c, ptext('प्लास्टिक', 46, INK), 430, 910)
        fstamp(c, '4 गुना तक', 765, 880, t, up + .6, size=120, col=OK_C); src(c, 'Outlook Business, 24 July 2026: 2.5 to 4 times longer, depending on the note', t, d2 + .2)
    elif t < d4 - .1:
        c.alpha_composite(view(BEACH, 60 + 40 * (t - d3), 0)); yr = at(cu, 'd3', .40); tn = at(cu, 'd3', .83); pin(c, 'ऑस्ट्रेलिया', 'gold', 80, W / 2, 420, t, d3); pin(c, '1988', 'light', 96, W / 2, 580, t, yr)
        if t > yr: u = prog(t, yr, .5); paste(c, polymer_note('$10' if t >= tn else '$?', 760, col=(120, 172, 206), ink=(26, 62, 110), wheel='star', shine=round((t % 1.5) * 20) / 20), W / 2, 960 + 260 * (1 - eo(u)), alpha=eo(u * 2), rot=-4 + 2 * math.sin(t * 3), scale=hit_scale(t, tn))
        pin(c, 'वो भी दस का', 'red', 64, W / 2, 1230, t, tn); src(c, 'First plastic note: Australia, 1988 (Business Standard, 29 May 2026)', t, d3 + .2)
    else:
        c.alpha_composite(view(BEACH, 200, 0)); dim(c, 150); n = int(60 * eio(prog(t, d4, 1.7))); pal = ((120, 172, 206), (206, 150, 96), (126, 186, 140), (206, 140, 170), (190, 170, 110), (160, 150, 206))
        for i in range(n):
            col = pal[(i * 7 + i // 6) % 6]; paste(c, polymer_note('10', 140, col=col, ink=tuple(int(v * .42) for v in col), wheel='star', shine=.4), 165 + (i % 6) * 150, 600 + (i // 6) * 78, rot=2 * math.sin(t * 3 + i))
        paste(c, banner((f'{n}{"+" if n >= 60 else ""} देश',), 170, gold_words=(f'{n}+', f'{n}')), W / 2, 400, scale=hit_scale(t, d4 + 1.7)); src(c, 'In full or in part: Business Standard, 29 May 2026', t, d4 + .2)


TILES = (('snow', 'शिमला'), ('rain', 'कोच्चि'), ('sun', 'जयपुर'), ('cloud', 'मैसूरु'), ('storm', 'भुवनेश्वर'))
def s_india(c, t, cu):
    e1, e2, e3, e4, e5, e6, e7 = (cu[f'e{i}'] for i in range(1, 8))
    if t < e2 - .1:
        c.alpha_composite(view(STREET, 200, 0, 1 + .03 * t)); dim(c, 30); on_ground(c, person('man', (222, 108, 58), 1, 420), 320, dy=40); on_ground(c, person('woman', (128, 72, 124), 0, 410), 760, dy=40); paste(c, flag('india', 260), W / 2, 820, rot=swing(t, 3)); slam(c, ('तो हम क्यों नहीं?',), 140, 430, t, e1 + .05, ('हम',))
    elif t < e3 - .1:
        c.alpha_composite(view(BANKW, 210, 0)); pop_in(c, calendar_page('भारत का प्लान', '2009', 620), W / 2, 780, t, e2 + .35, rot=swing(t, 2, 2)); src(c, 'RBI first announced plans in 2009: Outlook Business, 24 July 2026', t, e2 + .2)
    elif t < e5 - .1:
        c.alpha_composite(view(STREET, 260, 0)); dim(c, 120); five = at(cu, 'e3', .36); ks = [at(cu, 'e4', f) for f in (.02, .38, .70)]; hotk = max([i for i, k in enumerate(ks) if t >= k], default=-1)
        pin(c, '100 करोड़ नोट, 5 शहर', 'gold', 58, W / 2, 340, t, e3 + .2)
        for k, (kind, city) in enumerate(TILES):
            x, y = ((205, 650), (540, 650), (875, 650), (372, 1080), (708, 1080))[k]; on = hotk == k; pop_in(c, weather_tile(kind, city, 300), x, y, t, five + .12 * k, extra=(1.0 + .12 * eo(prog(t, ks[k], .25))) if on else 1.0, rot=1.5 * math.sin(t * 2 + k))
            if on: overlay(c, lambda d, lay: d.rounded_rectangle([x - 176, y - 226, x + 176, y + 226], radius=38, outline=GOLD + (255,), width=12))
        src(c, 'The five trial cities: Lok Sabha reply, 3 May 2013', t, e3 + .3)
    elif t < e6 - .1:
        c.alpha_composite(view(STREET, 120, 0)); dim(c, 40); bad = at(cu, 'e5', .62); pin(c, 'फिर बात अटक गई', 'dark', 64, W / 2, 330, t, e5); m = atm(640, "CAN'T READ|THIS NOTE" if t >= bad else 'READING...', t >= bad); x = W / 2 + shake(t, bad, .5, 16); paste(c, m, x, 890)
        ys = 890 - m.height / 2 + m.height * .80; cyc = eio(prog(t, e5 + .8, .7)) - eio(prog(t, bad, .35)); n_ = polymer_note(w=420, shine=.4).rotate(90, expand=True); vis = int(n_.height * (.50 - .36 * clamp(cyc))); paste(c, n_.crop((0, n_.height - vis, n_.width, n_.height)), x, ys + vis / 2)
        if t >= bad: fstamp(c, 'रिजेक्ट', W / 2, 1000, t, bad + .1, size=140)
        src(c, 'Many ATMs could not reliably handle plastic notes: The Federal, 30 May 2026', t, e5 + .2)
    elif t < e7 - .1:
        c.alpha_composite(view(STREET, 330, 0)); dim(c, 90); ls = at(cu, 'e6', .68); pop_in(c, newspaper(760, 'THE MORNING PAPER', ('OLD ₹500, ₹1,000', 'NOTES SCRAPPED'), '9 NOV 2016'), W / 2, 760, t, e6, rot=-3)
        fstamp(c, 'प्लान ठंडा पड़ा', W / 2, 1210, t, ls, size=120); src(c, 'Outlook Business, 24 July 2026', t, e6 + .2)
    else:
        c.alpha_composite(view(STREET, 420, 0)); dim(c, 40); ok = at(cu, 'e7', .62); m = atm(640, 'NOTE|ACCEPTED' if t >= ok else 'READING...', False, (46, 124, 84) if t >= ok else (58, 98, 158)); paste(c, m, W / 2, 890); ys = 890 - m.height / 2 + m.height * .80
        n_ = polymer_note(w=420, shine=.4).rotate(90, expand=True); vis = int(n_.height * (.50 - .49 * eio(prog(t, e7 + .4, 1.0)))); paste(c, n_.crop((0, n_.height - vis, n_.width, n_.height)), W / 2, ys + vis / 2) if vis > 4 else None
        pin(c, 'आज की मशीनें', 'dark', 64, W / 2, 330, t, e7); src(c, 'The Federal and Business Standard, May 2026', t, e7 + .2)


def s_nigeria(c, t, cu):
    f1, f2, f3, f4, f5, f6 = (cu[f'f{i}'] for i in range(1, 7))
    if t < f2 - .1:
        ng = at(cu, 'f1', .80); c.alpha_composite(view(MARKET, 100 + 20 * t, 0)); hot(c, 60); dim(c, 40)
        if t < ng: pin(c, '1 मुश्किल बाकी', 'red', 90, W / 2, 420, t, at(cu, 'f1', .18)); paste(c, q_flag(520), 560, 960, rot=3 * math.sin(t * 3))
        else: sun_rays(c, W / 2, 830, 200, 900, t * 3, a=90); pop_in(c, flag('nigeria', 620), W / 2, 830, t, ng, rot=swing(t, 3, 3)); slam(c, ('नाइजीरिया',), 190, 430, t, ng, ('नाइजीरिया',))
    elif t < f3 - .1:
        c.alpha_composite(view(MARKET, 180 + 14 * (t - f2), 0)); hot(c, 40); sm = at(cu, 'f2', .34); paste(c, flag('nigeria', 200), 880, 330)
        for k, (v, col, ink) in enumerate((('N5', (206, 160, 120), (110, 60, 30)), ('N10', (206, 140, 130), (120, 40, 44)), ('N20', (126, 186, 140), (24, 84, 52)), ('N50', (120, 172, 206), (26, 62, 110)))):
            q = prog(t, sm + .14 * k, .35); paste(c, polymer_note(v, 440, col=col, ink=ink, wheel='star', shine=round(((t + k * .3) % 1.5) * 20) / 20), 300 + (k % 2) * 480, 640 + (k // 2) * 270 + 200 * (1 - eo(q)), alpha=eo(q * 1.5), rot=2 * math.sin(t * 3 + k)) if q > 0 else None
        pin(c, 'छोटे नोट प्लास्टिक के', 'dark', 56, W / 2, 1180, t, sm + .3); src(c, 'N5, N10, N20 and N50: SBS, 27 Nov 2013; Central Banking', t, f2 + .2)
    elif t < f5 - .1:
        gone = at(cu, 'f4', .25); fd = eio(prog(t, gone, 1.0)); c.alpha_composite(view(MARKET, 240, 0)); hot(c, 40 + 60 * fd); sun_rays(c, 900, 330, 110, 1500, t * 2, a=int(40 + 60 * fd)); paste(c, sun_disc(170), 900, 340)
        paste(c, faded_note('N10', 900, fd, shine=.45), W / 2, 860, rot=-3 + (6 * math.sin(t * 9) * (1 - prog(t, f3, 1.2)))); pin(c, 'प्लास्टिक: ठीक', 'dark', 66, 300, 600, t, at(cu, 'f3', .45)); fstamp(c, 'स्याही: फीकी', W / 2, 1190, t, gone + .45, size=170); src(c, 'Deputy governor on Channels TV, 22 Apr 2013; SBS, 27 Nov 2013', t, f3)
    elif t < f6 - .1:
        c.alpha_composite(view(MARKET, 300, 0)); lv = round((.25 + .7 * eio(prog(t, f5 + .3, 2.2))) * 20) / 20; hot(c, 50 + 90 * lv); sun_rays(c, 720, 590, 170, 1600, t * 2, a=100); paste(c, sun_disc(300), 720, 590, scale=1 + .03 * math.sin(t * 5)); paste(c, thermometer(600, lv), 260, 600 + shake(t, f5 + 2.4, .5, 8)); qt = at(cu, 'f5', .62)
        slam(c, ('“अनोखी', 'गरम जलवायु”'), 130, 1090, t, qt, ('गरम',)) if t >= qt else None; pin(c, 'नाइजीरिया का सेंट्रल बैंक', 'dark', 44, W / 2, 1335, t, qt + .25); src(c, 'Central Bank of Nigeria, quoted by SBS, 27 Nov 2013', t, f5 + .2)
    else:
        c.alpha_composite(view(MARKET, 380, 0)); hot(c, 40); dim(c, 60); bk = at(cu, 'f6', .58); paste(c, faded_note('N10', 460, .8), 290, 800, rot=-4); arrow(c, 500, 800, 590, 800, prog(t, bk, .3), WHITE, 16); pop_in(c, worn_note('N10', 460, 0.0, (170, 196, 150), (40, 84, 52), wheel='star'), 800, 800, t, bk + .15, rot=4)
        slam(c, ('वापस कागज़ पर',), 140, 510, t, bk, ('कागज़',)); pin(c, 'प्लास्टिक', 'red', 46, 290, 980, t, f6); pin(c, 'कागज़', 'gold', 46, 800, 980, t, bk + .3); src(c, 'Reported plan: Channels TV, 22 Apr 2013; SBS, 27 Nov 2013', t, f6 + .2)


def s_now(c, t, cu):
    g1, g2 = cu['g1'], cu['g2']; fk = at(cu, 'g1', .82); ah = at(cu, 'g2', .58)
    if t < g2 - .1:
        c.alpha_composite(view(STREET, 150 + 14 * t, 0)); on_ground(c, person('woman', (46, 124, 84), 0, 470), 220, dy=60); on_ground(c, person('man', (90, 130, 190), 1, 480, wave=1), 930, dy=60); q = eio(prog(t, g1 + .3, 1.0)); paste(c, shiny(t, w=640), 780 - 240 * q, 850 - 60 * math.sin(q * math.pi) + shake(t, fk, .4, 14), rot=-6 + 3 * math.sin(t * 4)); pin(c, 'ट्रायल से पहले', 'dark', 60, W / 2, 400, t, g1 + .1); fstamp(c, 'अभी नकली', W / 2 - 20, 850, t, fk, size=160)
    elif t < ah - .05:
        c.alpha_composite(view(STREET, 220, 0)); dim(c, 60); ok = at(cu, 'g2', .28)
        for k, (v, kw) in enumerate((('₹10', {}), ('₹20', dict(col=(176, 190, 130), ink=(70, 84, 40))), ('₹50', dict(col=(120, 172, 206), ink=(26, 62, 110))))): paste(c, worn_note(v, 600, .5, **kw), W / 2 + (k - 1) * 90, 700 + (k - 1) * 150, rot=(k - 1) * -9 + 1.5 * math.sin(t * 2 + k))
        fstamp(c, 'पुराने नोट चलेंगे', W / 2, 1150, t, ok, size=130, col=OK_C); src(c, 'Both kinds are to circulate together: NDTV, 18 Dec 2026', t, g2 + .2)
    else: c.alpha_composite(view(STREET, 260, 0, 1 + .05 * prog(t, ah, 2))); dim(c, 130); paste(c, shiny(t, w=820), W / 2, 880, rot=-3 + 2 * math.sin(t * 3)); slam(c, ('असली इम्तिहान',), 160, 460, t, ah, ('इम्तिहान',))


def s_end(c, t, cu):
    h1 = cu['h1']; kick = at(cu, 'h1', .52); may = at(cu, 'h1', .74)
    if t < kick:
        c.alpha_composite(view(STREET, 260, 0)); dim(c, 90); q = eio(prog(t, h1 + .15, .95)); paste(c, shiny(t, w=640, speed=.9), W / 2, 480 + 290 * q, rot=-6 * (1 - q)); paste(c, jeans_pocket(760), W / 2, 1140); pin(c, 'जेब: कोई दिक्कत नहीं', 'gold', 62, W / 2, 1110, t, h1 + .95)
        return
    u = t - kick; c.alpha_composite(view(STREET, 260, 0, 1.02)); hot(c, 150); sun_rays(c, W / 2, 640, 160, 1700, t * 4, a=120); paste(c, sun_disc(380), W / 2, 640, scale=1 + .04 * math.sin(t * 6))
    lv = round((.3 + .68 * eio(prog(t, kick, 1.3))) * 20) / 20; paste(c, thermometer(480, lv), 140, 1000); paste(c, shiny(t, w=560), 640, 1110, rot=-5 + 2 * math.sin(t * 3))
    slam(c, ('अब इसे झेलना है',), 112, 348, t, kick)
    if t >= may: slam(c, ('मई',), 380, 730, t, may, ('मई',))
    if may + .12 <= t < may + .42: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, may + .12, .3))))))
    qb = prog(t, kick + .5, .35)
    if qb > 0:
        box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box); d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 244), outline=GOLD + (255,), width=4)
        box.alpha_composite(ptext('आप कागज़ छोड़कर प्लास्टिक लेंगे?', 44, (255, 255, 255)), (36, 24)); box.alpha_composite(ptext('कमेंट में बताइए', 32, GOLD), (36, 98)); paste(c, box, W / 2, 1320, alpha=eo(qb))


FN = {n: globals()['s_' + n] for n, _ in SCENES}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); cu = {k: T.cue(k, s0) for k in dict(SCENES)[name]}; t = gt - s0
    FN[name](c, t, cu); yr, sep = None, 0.0
    if name == 'plastic' and cu['d3'] - .1 <= t < cu['d4'] - .1: sep = .25
    if name == 'india' and cu['e2'] - .1 <= t < cu['e7'] - .1: sep = .35; yr = None if t < cu['e5'] - .1 else (None if t < cu['e6'] - .1 else '2016')
    if name == 'nigeria' and t >= cu['f2'] - .1: sep = .15; yr = '2007' if t < cu['f3'] - .1 else ('2013' if t >= cu['f6'] - .1 else None)
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep); k = T.line_at(gt)
    if k and k != 'h1': caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; a = lambda k, f: S_[k] + f * DURS[k]
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (a('a1', .53), 'stamp'), (a('a1', .66), 'hit'), (a('a2', .5), 'hit'), (a('a2', .84), 'stamp')]
    ev += [(a('b1', .70) + .1 * k, 'tick') for k in range(5)] + [(S_['b2'] + .1, 'whoosh'), (a('b2', .70), 'stamp'), (S_['b3'] + .25, 'tick'), (a('b4', .62), 'hit'), (S_['b5'], 'tick'), (a('b5', .58), 'stamp'), (a('b5', .80), 'stamp'), (a('b6', .30), 'tick'), (a('b6', .60), 'stamp')]
    ev += [(S_['c1'] + .1, 'stamp'), (a('c2', .72), 'stamp'), (a('c3', .28), 'tick'), (a('c3', .50), 'tick'), (a('c3', .72), 'tick'), (a('c3', .72) + .25, 'hit'), (S_['c4'], 'whoosh'), (a('c4', .36), 'stamp'), (a('c5', .18), 'hit'), (a('c5', .60), 'stamp')] + [(S_['c5'] + 1.5 + .16 * k, 'tick') for k in range(12)]
    ev += [(a('d1', .30), 'stamp'), (a('d2', .48), 'whoosh'), (a('d2', .48) + .6, 'stamp'), (S_['d3'], 'whoosh'), (a('d3', .40), 'tick'), (a('d3', .83), 'stamp'), (S_['d4'] + 1.7, 'stamp')] + [(S_['d4'] + .13 * k, 'tick') for k in range(13)]
    ev += [(S_['e1'] + .05, 'stamp'), (S_['e2'] + .35, 'stamp'), (S_['e3'] + .2, 'tick')] + [(a('e3', .36) + .12 * k, 'tick') for k in range(5)] + [(a('e4', f), 'tick') for f in (.02, .38, .70)] + [(S_['e5'] + .8, 'whoosh'), (a('e5', .62), 'hit'), (a('e5', .62) + .1, 'stamp'), (S_['e6'], 'whoosh'), (a('e6', .68), 'stamp'), (S_['e7'] + .4, 'whoosh'), (a('e7', .62), 'tick')]
    ev += [(a('f1', .18), 'stamp'), (a('f1', .80), 'hit')] + [(a('f2', .34) + .14 * k, 'tick') for k in range(4)] + [(a('f3', .45), 'tick'), (a('f4', .25), 'rise'), (a('f4', .25) + .45, 'stamp'), (S_['f5'], 'rise'), (a('f5', .62), 'hit'), (a('f6', .58), 'stamp')]
    ev += [(S_['g1'] + .3, 'whoosh'), (a('g1', .82), 'stamp'), (a('g2', .28), 'stamp'), (a('g2', .58), 'hit'), (S_['h1'] + .2, 'whoosh'), (a('h1', .52), 'hit'), (a('h1', .74), 'boom')]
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
    elif mode == 'cues':                                                  # one check sheet per 18 cues: mid and end of every line
        ts = [x for k in T.start for x in (T.start[k] + DURS[k] * .45, T.start[k] + DURS[k] * .97)]; print([round(x, 2) for x in ts])
        for s in range(0, len(ts), 18): os.system(f'python3 {D}/build.py sheet s{s // 18} ' + ' '.join(f'{x:.2f}' for x in ts[s:s + 18]))
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS)
            rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
