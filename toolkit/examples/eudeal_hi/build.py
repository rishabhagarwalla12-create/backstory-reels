"""HINDI TWIN (YouTube only, 22 Dec 2026) of the India-EU trade deal reel (21 Dec 2026, 1:30 PM): 19 years of talks, signed in Brussels on 16 Dec 2026.
Hook: "India and Europe argued for nineteen years. Last week, they signed." + "So what finally changed?"
Kicker: "Nineteen years of talks. Done five months after America's fifty percent."
python3 build.py info | still <t>... | sheet <name> t1 t2 ... | audio | scene [names]"""
import sys, json, math, os, functools
sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

D = '/home/claude/eudeal_hi'
LINES = json.load(open('/home/claude/tts/eudeal_hi.json'))
DURS = json.load(open(f'{D}/vo/durs.json'))
SCENES = [('hook', ['a1', 'a2']), ('sign', ['b1', 'b2', 'b3', 'b4']), ('cuts', ['c1', 'c2', 'c3', 'c4', 'c5']),
          ('start', ['d1', 'd2', 'd3', 'd4', 'd5']), ('gap', ['e1', 'e2', 'e3', 'e4']), ('you', ['f1', 'f2', 'f3']),
          ('why', ['g1', 'g2', 'g3', 'g4']), ('end', ['h1'])]
T = Timeline([r[:2] for r in LINES], DURS, SCENES, gap=0.3, scene_gap=0.45, lead=0.05, tail=0.3)
CAP = {r[0]: r[1] for r in LINES}
CAP.update({'a1': 'भारत और यूरोप 19 साल तक बहस करते रहे। पिछले हफ़्ते, उन्होंने साइन कर दिया।', 'b3': 'दो अरब लोग। दुनिया की इकॉनमी का लगभग एक चौथाई।',
            'c1': 'यूरोप की कारें, भारत में आने पर, 110% तक टैक्स देती हैं।', 'c2': 'ये धीरे-धीरे घटकर, 10% तक जा सकता है।', 'c3': 'प्रीमियम वाइन पर, 150% से सीधे 20%।',
            'c4': 'भारत के कपड़े, लेदर और झींगे, आज यूरोप में 26% तक टैक्स देते हैं।', 'd1': 'तो 19 साल क्यों लगे? बात शुरू हुई थी, 2007 में।',
            'd4': 'छह साल बातचीत चली। फिर, 2013 में, बात टूट गई।', 'e1': '9 साल, कुछ नहीं।', 'e2': '2022 में बातचीत फिर शुरू हुई। इस जनवरी, आख़िरकार सहमति बनी।',
            'f2': 'यूरोप की पार्लियामेंट को अभी वोट करना है। भारत को उम्मीद है, ये 2027 के बीच तक लागू होगी।', 'f3': 'और छोटी कारें, €15,000 से कम वाली, उन पर कोई कटौती नहीं।',
            'g1': 'तो 19 साल बाद, अभी क्यों?', 'g2': 'अगस्त 2025 में, कई भारतीय सामानों पर अमेरिका का टैक्स, 50% हो गया।', 'h1': '19 साल की बातचीत। अमेरिका के 50% के, 5 महीने बाद पूरी।'})
EUC, INC, USC = (0, 51, 153), (255, 153, 51), (190, 40, 54)
CITY, PORT, SHOW, HALL = city_world(label='ब्रसेल्स'), port_world(), showroom_world(sign=''), hall()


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
def question_box(c, s, t, t0):
    q = prog(t, t0, 0.35)
    if q <= 0: return
    box = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, 899, 169], radius=24, fill=(20, 22, 32, 240), outline=GOLD + (255,), width=4)
    a = ptext(s, 42, (255, 255, 255)); box.alpha_composite(a, (450 - a.width // 2, 24)); a = ptext('कमेंट में बताइए', 34, GOLD); box.alpha_composite(a, (450 - a.width // 2, 98))
    paste(c, box, W / 2, 1375, alpha=eo(q))
def flags_pair(c, t, y=800, w=230, xs=(250, 830), t0=None):
    for i, n in enumerate(('india', 'eu')):
        im = flag(n, w)
        if t0 is None: paste(c, im, xs[i], y, rot=swing(t + i * 1.3, 4, 2.6))
        else: pop_in(c, im, xs[i], y, t, t0 + 0.15 * i, rot=swing(t + i * 1.3, 4, 2.6))
def table(c, y=1180, x0=170, x1=910):
    d = ImageDraw.Draw(c); d.rounded_rectangle([x0, y, x1, y + 40], radius=10, fill=(150, 98, 60, 255), outline=INK + (255,), width=5)
    for x in (x0 + 40, x1 - 60): d.rectangle([x, y + 40, x + 22, GROUND], fill=(120, 78, 48, 255), outline=INK + (255,), width=4)


# ------------------------------------------------------------------ scenes
def s_hook(c, t, cu):
    c.alpha_composite(view(CITY, x=200 + 12 * t, zoom=1.0 + 0.05 * t / 6)); sh = math.sin(t * 30) * 9 * (1 - prog(t, 0, 0.4)); k = cu['a2']
    flags_pair(c, t, y=820, w=250, xs=(215, 865))
    sp = clamp((t + 0.6) / 2.6); doc = treaty_doc(500, 'फ़्री ट्रेड एग्रीमेंट', 'भारत', 'यूरोप', signed=(round(min(1, sp * 2), 2), round(max(0, sp * 2 - 1), 2)))
    paste(c, doc, W / 2, 1090 + 6 * math.sin(t * 2), scale=hit_scale(t, 0.0, 0.35))
    j = 1 if sp < 0.5 else 2; nx = (W / 2 - 250 + 50 + j * 240 - 240) + 180 * ((sp * 2) % 1 if sp < 1 else 1); ny = 1090 + 295 - 130
    if sp < 1: paste(c, fountain_pen(220), nx + 92, ny - 66 + 8 * math.sin(t * 18))
    if t < k + 0.6: paste(c, banner(('19 साल बाद', 'साइन'), 150, gold_words=('19', 'साल')), W / 2 + sh, 470)
    else:
        slam(c, ('तो बदला', 'क्या?'), 150, ('क्या', 'क्या?'), W / 2, 470, t, k + 0.6)


def s_sign(c, t, cu):
    k2, k3, k4 = cu['b2'], cu['b3'], cu['b4']
    c.alpha_composite(view(CITY, x=180 + 8 * t))
    if t < k3:
        table(c)
        on_ground(c, person('office', (60, 80, 130), 1, 420), 250, dy=10); on_ground(c, person('office', (70, 74, 90), 0, 420), 830, dy=10)
        paste(c, treaty_doc(230, 'फ़्री ट्रेड एग्रीमेंट', 'भारत', 'यूरोप', signed=(1.0, round(clamp(t / 2.5), 2)), seal=t > 2.6), W / 2, 1050, scale=hit_scale(t, 2.6, 0.3))
        paste(c, flag('india', 120), 250, 760, rot=swing(t, 4)); paste(c, flag('eu', 120), 830, 760, rot=swing(t + 1, 4))
    if t < k2:
        pin(c, 'ब्रसेल्स, बुधवार, 16 दिसंबर 2026', 'gold', 58, W / 2, 330, t, 0.0); pin(c, 'PM मोदी के सामने, भारत ने साइन किया', 'light', 46, W / 2, 450, t, 1.4)
        src(c, 'European Commission (16 Dec 2026)', t, 0.4); return
    if t < k3:
        pop_in(c, speech('“मदर ऑफ़ / ऑल डील्स”', 760, 60), W / 2, 420, t, k2 + 0.2)
        pin(c, 'उर्सुला फ़ॉन डेर लायन, यूरोपियन कमीशन', 'dark', 38, W / 2, 610, t, k2 + 0.8); src(c, 'AFP via Kuwait Times (16 Dec 2026)', t, k2); return
    if t < k4:
        flags_pair(c, t, y=1150, w=240, xs=(260, 820))
        slam(c, ('2 अरब', 'लोग'), 170, ('2', 'अरब'), W / 2, 500, t, k3 + 0.1)
        pin(c, 'दुनिया की इकॉनमी का लगभग 1/4', 'gold', 50, W / 2, 760, t, k3 + 1.6); src(c, 'European Commission (16 Dec 2026)', t, k3); return
    u = t - k4; x = eo(u / 1.4); cut = t >= k4 + 2.3
    for i, (lab, col, x0, x1) in enumerate((('भारत', (222, 128, 58), -250, 300), ('यूरोप', EUC, W + 250, 780))):
        xx = x0 + (x1 - x0) * x; paste(c, container(lab, 420, col), xx, 1250)
        paste(c, price_tag('टैक्स', 230, (196, 44, 48), (255, 250, 240), strike=cut), xx + 40, 1050, rot=6 + swing(t + i, 6, 4), scale=hit_scale(t, k4 + 2.3, 0.3) if cut else 1)
    pin(c, 'दोनों तरफ़ घटेगा', 'light', 60, W / 2, 400, t, k4 + 1.2); pin(c, 'बॉर्डर पर लगने वाला टैक्स', 'gold', 60, W / 2, 520, t, k4 + 1.6)


def s_cuts(c, t, cu):
    k2, k3, k4, k5 = cu['c2'], cu['c3'], cu['c4'], cu['c5']
    c.alpha_composite(view(PORT, x=200 + 6 * t))
    if t < k3:
        d = eo(t / 1.2); paste(c, suv((40, 70, 140), 640), 1180 - 640 * d, 1180 + (3 * math.sin(t * 20) if d < 1 else 0))
        paste(c, flag('eu', 110), 1180 - 640 * d - 200, 1010)
        down = t >= k2 + 1.0; tag = price_tag('10%' if down else '110%', 330, GOLD if down else (196, 44, 48), (30, 24, 14) if down else (255, 250, 240), sub='भारत में आने का टैक्स')
        paste(c, tag, 820, 780, rot=8 + swing(t, 6, 4), scale=hit_scale(t, k2 + 1.0, 0.35) if down else 1)
        pin(c, 'यूरोप की कार, भारत में', 'dark', 52, W / 2, 330, t, 0.2)
        if t >= k2: pin(c, 'धीरे-धीरे, 10% तक', 'gold', 52, W / 2, 450, t, k2 + 0.2)
        src(c, 'European Commission via AP (27 Jan 2026)', t, 0.3); return
    if t < k4:
        paste(c, bottle((120, 20, 44), 'वाइन', (120, 20, 44), 520), 380, 1000, rot=swing(t, 3, 2))
        down = t >= k3 + 2.3; tag = price_tag('20%' if down else '150%', 330, GOLD if down else (196, 44, 48), (30, 24, 14) if down else (255, 250, 240), sub='प्रीमियम वाइन')
        pop_in(c, tag, 760, 900, t, k3 + 0.2, rot=8 + swing(t, 6, 4), extra=hit_scale(t, k3 + 2.3, 0.35) if down else 1)
        pin(c, 'वाइन, भारत में', 'dark', 56, W / 2, 360, t, k3); src(c, 'European Commission via AP (27 Jan 2026)', t, k3); return
    pin(c, 'भारत से यूरोप: आज का टैक्स', 'dark', 50, W / 2, 330, t, k4); zero = t >= k5 + 0.9
    for i, (s, v, col) in enumerate((('कपड़े', '12%', (214, 80, 120)), ('लेदर', '17%', (150, 96, 60)), ('झींगे', '26% तक', (58, 140, 160)))):
        y = 560 + 250 * i; t0 = k4 + 0.3 + 0.6 * i; pop_in(c, container(s, 460, col), 330, y, t, t0)
        pop_in(c, pill('0%' if zero else v, 'gold' if zero else 'red', 60), 790, y, t, t0 + 0.2, extra=hit_scale(t, k5 + 0.9, 0.3) if zero else 1)
    paste(c, flag('eu', 130), 900, 1250, rot=swing(t, 4)); paste(c, flag('india', 130), 180, 1250, rot=swing(t + 1, 4))
    if t >= k5: fstamp(c, 'पहले दिन से ज़ीरो', W / 2, 1200, t, k5 + 0.9, 90, (46, 124, 84), -4)
    src(c, 'Al Jazeera (27 Jan 2026)', t, k4)


def s_start(c, t, cu):
    k2, k3, k4, k5 = cu['d2'], cu['d3'], cu['d4'], cu['d5']
    c.alpha_composite(view(CITY, x=240 + 5 * t))
    if t < k5:
        table(c); on_ground(c, person('office', (60, 80, 130), 1, 400), 230, dy=10); on_ground(c, person('office', (70, 74, 90), 0, 400), 850, dy=10)
        paste(c, flag('india', 110), 230, 800, rot=swing(t, 3)); paste(c, flag('eu', 110), 850, 800, rot=swing(t + 1, 3))
    if t < k2:
        if t < 1.9: slam(c, ('19 साल', 'क्यों?'), 150, ('19', 'साल'), W / 2, 520, t, 0.05)
        else: pin(c, '2007: बातचीत शुरू', 'gold', 70, W / 2, 520, t, 1.9)
        return
    if t < k4:
        for col_, (x, head, items, t0) in enumerate(((290, 'यूरोप चाहता था', ('अपनी कारें', 'अपनी वाइन', 'अपनी व्हिस्की'), k2), (790, 'भारत चाहता था', ('ज़्यादा वीज़ा', 'डेटा पर भरोसा'), k3))):
            if t < t0: continue
            pin(c, head, 'dark', 46, x, 400, t, t0); n = len(items)
            for i, it in enumerate(items): pin(c, it, 'gold' if col_ else 'light', 56, x, 510 + 100 * i, t, t0 + 0.6 + (DURS['d2' if not col_ else 'd3'] - 1.4) * i / n)
        src(c, 'European Parliament briefing (Apr 2014); Business Standard (Apr 2013)', t, k2); return
    if t < k5:
        pin(c, '6 साल बातचीत', 'light', 56, W / 2, 400, t, k4)
        fstamp(c, 'बात टूट गई', W / 2, 620, t, k4 + 2.4, 110, RED, -6); return
    u = t - k5; d = eo(u / 0.5); paste(c, suv((40, 70, 140), 700), W / 2, 1080, scale=0.6 + 0.4 * back(clamp(u / 0.4)), alpha=d)
    slam(c, ('कारों', 'पर'), 180, ('कारों',), W / 2, 540, t, k5 + 0.05); src(c, 'Al Jazeera (27 Jan 2026)', t, k5)


def s_gap(c, t, cu):
    k2, k3, k4 = cu['e2'], cu['e3'], cu['e4']
    if t < k3:
        c.alpha_composite(view(CITY, x=200 + 4 * t))
        if t < k2:
            yr = 2013 + min(9, int(max(0, t - 0.2) / max(0.1, (k2 - 0.5) / 9)))
            paste(c, calendar_page('', str(yr), 520, (90, 92, 104)), W / 2, 900, rot=swing(t * 3, 2, 5))
            slam(c, ('9 साल,', 'कुछ नहीं'), 125, ('कुछ', 'नहीं'), W / 2, 470, t, 0.05); return
        agreed = t >= k2 + 2.6
        paste(c, calendar_page('जनवरी' if agreed else '', '2026' if agreed else '2022', 520, (46, 124, 84) if agreed else (196, 52, 44)), W / 2, 900, scale=hit_scale(t, k2 + 2.6 if agreed else k2, 0.3), rot=swing(t, 2, 2))
        pin(c, '2022: बातचीत फिर शुरू', 'light', 56, W / 2, 360, t, k2 + 0.1)
        if agreed: pin(c, '27 जनवरी 2026: सहमति', 'gold', 60, W / 2, 480, t, k2 + 2.6)
        src(c, 'European Commission (16 Dec 2026)', t, k2); return
    c.alpha_composite(view(PORT, x=240 + 5 * t)); pin(c, 'डील से बाहर', 'red', 56, W / 2, 330, t, k3)
    if t >= k4:
        for side, (fl, items, t0) in enumerate((('india', ('दूध', 'चीज़'), k4 + 0.4), ('eu', ('चीनी', 'बीफ़', 'चिकन'), k4 + 2.4))):
            x = 280 + 520 * side; pop_in(c, flag(fl, 150), x, 500, t, t0 - 0.2)
            for i, s in enumerate(items):
                y = 700 + 200 * i; pop_in(c, container(s, 400, (150, 154, 164)), x, y, t, t0 + 0.35 * i); pop_in(c, padlock(100), x + 170, y + 40, t, t0 + 0.35 * i + 0.15)
        src(c, 'AP (27 Jan 2026); European Commission (16 Dec 2026)', t, k4)
    else:
        paste(c, padlock(260), W / 2, 820, scale=hit_scale(t, k3 + 0.6, 0.3), rot=swing(t, 3))


def s_you(c, t, cu):
    k2, k3 = cu['f2'], cu['f3']
    c.alpha_composite(view(SHOW, x=210 + 6 * t))
    if t < k2:
        on_ground(c, person('man', (58, 98, 158), 2, 480), 300, dy=40 + walk_y(t, 1.2, 4)); paste(c, car((214, 60, 52), 460), 720, 1190)
        pin(c, 'और आपके लिए?', 'light', 70, W / 2, 420, t, 0.0); fstamp(c, 'अभी नहीं', W / 2, 640, t, 0.75, 140, RED, -6); return
    if t < k3:
        cl = clipboard('डील, 21 दिसंबर तक', ('साइन: 16 दिसंबर 2026', 'EU पार्लियामेंट वोट: तय नहीं', 'भारत की उम्मीद: 2027 के बीच'), prog(t, k2 + 0.1, 3.6), 800, (40, 60, 120), 1.9)
        paste(c, cl, W / 2, 800, scale=0.8 + 0.2 * back(prog(t, k2, 0.35)))
        src(c, 'European Commission; Commerce Secretary Rajesh Agrawal via political.org (16 Dec 2026)', t, k2); return
    on_ground(c, person('man', (58, 98, 158), 2, 480), 230, dy=40 + walk_y(t, 1.2, 4)); paste(c, car((214, 60, 52), 520), 690, 1180)
    pop_in(c, price_tag('€15,000 से कम', 420, (252, 248, 238), INK, sub='छोटी यूरोपियन कार'), 700, 680, t, k3 + 0.3, rot=6 + swing(t, 5, 4))
    fstamp(c, 'कोई कटौती नहीं', 640, 960, t, k3 + 2.9, 140, RED, -8); pin(c, 'छोटी कारें', 'dark', 60, W / 2, 380, t, k3)
    src(c, 'Al Jazeera (27 Jan 2026)', t, k3)


def s_why(c, t, cu):
    k2, k3, k4 = cu['g2'], cu['g3'], cu['g4']
    c.alpha_composite(view(PORT, x=260 + 6 * t))
    if t < k2:
        flags_pair(c, t, y=1000, w=230, xs=(270, 810)); slam(c, ('अभी', 'क्यों?'), 180, ('क्यों', 'क्यों?'), W / 2, 560, t, 0.05); return
    if t < k3:
        pop_in(c, flag('usa', 230), 260, 520, t, k2 + 0.1, rot=swing(t, 4)); pin(c, 'अगस्त 2025', 'light', 56, 700, 520, t, k2 + 0.3)
        paste(c, container('भारतीय सामान', 600, (222, 128, 58)), W / 2, 1050)
        pop_in(c, price_tag('50%', 360, (196, 44, 48), (255, 250, 240), sub='अमेरिका का टैक्स'), 800, 830, t, k2 + 3.6, rot=8 + swing(t, 6, 4))
        src(c, 'Al Jazeera; PBS (27 Aug 2025)', t, k2); return
    if t < k4:
        pop_in(c, flag('usa', 230), 260, 620, t, k3); pop_in(c, flag('eu', 230), 820, 620, t, k3 + 0.5, rot=swing(t, 4))
        pin(c, 'यूरोप पर भी', 'red', 72, W / 2, 900, t, k3 + 0.9); src(c, 'AP (27 Jan 2026)', t, k3); return
    pop_in(c, speech('“ट्रंप इफ़ेक्ट ने / प्रोसेस तेज़ किया”', 820, 54), W / 2, 560, t, k4 + 0.2)
    pin(c, 'हर्ष पंत, ऑब्ज़र्वर रिसर्च फ़ाउंडेशन', 'dark', 40, W / 2, 780, t, k4 + 0.6); flags_pair(c, t, y=1080, w=220, xs=(270, 810))
    src(c, 'Al Jazeera (27 Jan 2026)', t, k4)


def s_end(c, t, cu):
    c.alpha_composite(view(CITY, x=205, zoom=1.0 + 0.02 * t)); k = cu['h1']; u = k + 2.0
    for i, (top, big, col, tag, tcol) in enumerate((('अगस्त', '2025', (196, 52, 44), 'US: 50%', 'red'), ('जनवरी', '2026', (46, 124, 84), 'डील पूरी', 'gold'))):
        x = 290 + 500 * i; pop_in(c, calendar_page(top, big, 320, col), x, 1065, t, 0.05 + (u - 0.05) * i if i else 0.05)
        if t >= (u if i else 0.2): pin(c, tag, tcol, 50, x, 1238, t, u + 0.1 if i else 0.3)
    if t >= u: d = ImageDraw.Draw(c); d.line([(460, 1065), (460 + 160 * eo((t - u) / 0.4), 1065)], fill=INK + (255,), width=8); pin(c, '5 महीने', 'dark', 44, 540, 985, t, u + 0.2)
    slam(c, ('19 साल की', 'बातचीत'), 115, ('19', 'साल'), W / 2, 440, t, k + 0.05)
    if t >= u: slam(c, ('अमेरिका के 50% के', '5 महीने बाद पूरी'), 92, ('5', 'महीने', '50%'), W / 2, 720, t, u)
    b = k + DURS['h1'] - 0.45
    if b <= t < b + 0.25: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=(255, 250, 230, int(120 * (1 - prog(t, b, 0.25))))))
    question_box(c, 'क्या ये 19 साल के लायक थी?', t, u + 0.4)


FN = {'hook': s_hook, 'sign': s_sign, 'cuts': s_cuts, 'start': s_start, 'gap': s_gap, 'you': s_you, 'why': s_why, 'end': s_end}


def draw(gt):
    for name, s0, s1 in T.bounds:
        if s0 <= gt < s1 or (name == T.bounds[-1][0] and gt >= s0): break
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255)); keys = dict(SCENES)[name]; cu = {k: T.cue(k, s0) for k in keys}; t = gt - s0
    FN[name](c, t, cu)
    yr, sep = None, 0.0
    if name == 'start': sep = 0.85; yr = '2013' if t >= cu['d4'] else '2007'
    c = scene_frame(c, gt, T.total, year=yr, sepia_amt=sep); k = T.line_at(gt)
    if k and k not in ('h1',): caption(c, CAP[k])
    return c


def audio():
    import audio as A
    S_ = T.start; B = {b[0]: b[1] for b in T.bounds}; s = lambda k, o=0.0: S_[k] + o
    ev = [(B[n] + 0.02, 'whoosh') for n in B if B[n] > 0.1]
    ev += [(0.03, 'hit'), (s('a1', 2.2), 'tick'), (s('a2', .6), 'hit'), (s('b1', .1), 'tick'), (s('b1', 2.6), 'stamp'), (s('b2', .2), 'tick'), (s('b3', .1), 'hit'), (s('b3', 1.6), 'tick'), (s('b4', 2.0), 'stamp')]
    ev += [(s('c1', .2), 'whoosh'), (s('c2', 1.0), 'hit'), (s('c3', .2), 'tick'), (s('c3', 2.3), 'hit'), (s('c4', .3), 'tick'), (s('c4', .9), 'tick'), (s('c4', 1.5), 'tick'), (s('c5', .9), 'stamp')]
    ev += [(s('d1', .05), 'hit'), (s('d1', 1.9), 'tick'), (s('d2', .2), 'tick'), (s('d3', .2), 'tick'), (s('d4', 2.4), 'stamp'), (s('d5', .05), 'boom')]
    ev += [(s('e1', .05), 'hit'), (s('e2', .1), 'tick'), (s('e2', 2.6), 'hit'), (s('e3', .6), 'stamp'), (s('e4', .4), 'tick'), (s('e4', 2.4), 'tick')]
    ev += [(s('f1', .75), 'stamp'), (s('f2', .1), 'tick'), (s('f3', .3), 'tick'), (s('f3', 2.9), 'stamp')]
    ev += [(s('g1', .05), 'hit'), (s('g2', .1), 'tick'), (s('g2', 3.6), 'hit'), (s('g3', .9), 'tick'), (s('g4', .2), 'tick')]
    ev += [(s('h1', .05), 'hit'), (s('h1', 2.0), 'hit'), (s('h1', DURS['h1'] - 0.45), 'boom')]
    A.build(T.total, [(S_[k], f'{D}/vo/{k}.wav') for k in S_], ev, f'{D}/mix_full.wav', f'{D}/mix_voice.wav', seed=61, drop=S_['h1'] - 0.4)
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
    elif mode == 'cues':
        ts = []
        for k in T.start: ts += [round(T.start[k] + 0.25, 2), round(T.start[k] + DURS[k] - 0.1, 2)]
        n = len(ts); cols = 8; cw, ch = 270, 480
        sh_ = Image.new('RGB', (cols * cw, ((n + cols - 1) // cols) * ch))
        for i, g in enumerate(ts): sh_.paste(draw(g).convert('RGB').resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        sh_.save(f'{D}/chk/cues.jpg', quality=85)
    elif mode == 'scene':
        os.makedirs(f'{D}/parts', exist_ok=True)
        for i, (name, s0, s1) in enumerate(T.bounds):
            if len(sys.argv) > 2 and name not in sys.argv[2].split(','): continue
            f0 = round(s0 * FPS); f1 = round(s1 * FPS); rc = render_scene(f'{D}/parts/{i:02d}.mp4', f1 - f0, lambda j: draw((f0 + j) / FPS)); print(name, f1 - f0, rc, flush=True)
    elif mode == 'info':
        print(json.dumps({'total': round(T.total, 2), 'start': {k: round(v, 2) for k, v in T.start.items()}, 'bounds': [(n, round(a, 2), round(b, 2)) for n, a, b in T.bounds]}))
    elif mode == 'audio': audio()
