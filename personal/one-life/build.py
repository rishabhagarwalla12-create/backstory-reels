"""'One Life' — personal motivational video. Kinetic type over embers. 1080x1920, 30 fps."""
import sys, json, math, subprocess, os
sys.path.insert(0, '/home/user/backstory-reels/toolkit/lib')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import reel as R, audio as A
from reel import W, H, FPS, text_img, paste, clamp, eo, back

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/one-life.mp4'
FIRE = (255, 122, 26); EMBER = (255, 176, 64); WHITE = (246, 242, 236); GREY = (120, 116, 110); RED = (229, 60, 50)

durs = json.load(open(f'{HERE}/vo/durs.json'))
# On-screen text per voice line: rows of words; words wrapped in * are fire-coloured. size = font size.
SHOW = {
 'l01': ([['*ONE*'], ['*LIFE.*']], 330, 'hit'),
 'l02': ([['WHY', "AREN'T", 'WE'], ['RUNNING', 'LIKE'], ["WE'RE", 'ON', '*FIRE*']], 150, None),
 'l03': ([['TOWARDS', 'OUR'], ['*WILDEST*'], ['*DREAMS?*']], 170, None),
 'l04': ([['WE', 'HAVE'], ['*ONE*', '*SHOT.*']], 220, 'hit'),
 'l05': ([['WHY', "AREN'T", 'WE'], ['LIKE', 'THE'], ['*CRAZY*', '*ONES?*']], 160, None),
 'l06': ([['I', 'WANT', 'PEOPLE'], ['TO', 'LOOK', 'AT', 'ME'], ['AND', 'SAY...']], 140, None),
 'l07': ([['"THAT', 'GUY'], ['IS', '*NUTS."*']], 210, 'hit'),
 'l08': ([['*GOOD.*']], 360, 'boom'),
 'l09': ([["I'VE", 'GOT'], ['*ONE*', '*SHOT*'], ['AT', 'THIS', 'LIFE.']], 175, None),
 'l10': ([["I'D", 'RATHER', 'YOU'], ['CALL', 'ME'], ['*CRAZY.*']], 165, None),
 'l11': ([['CALL', 'ME', 'A'], ['*DREAMER.*']], 190, None),
 'l12': ([['THAN', 'A'], ['~SETTLER.~']], 220, 'boom'),
}
KEYS = list(SHOW)
GAP = 0.15; LEAD = 0.3
start = {}; t = LEAD
for k in KEYS: start[k] = t; t += durs[k] + GAP
END_CARD = t + 0.2
TOTAL = END_CARD + 3.2
NF = int(TOTAL * FPS)

# --- word timing: words appear spread over the spoken part of the line (pause excluded) ---
rows = json.load(open(f'{HERE}/lines.json')); PAUSE = {r[0]: r[3] for r in rows}
def word_times(k):
    words = [w for row in SHOW[k][0] for w in row]
    spoken = max(0.3, durs[k] - PAUSE[k]) * 0.85
    lens = [len(w.strip('*~')) + 2 for w in words]; tot = sum(lens); acc = 0; out = []
    for L in lens: out.append(start[k] + spoken * acc / tot); acc += L
    return out

# --- background: dark with breathing fire glow at bottom ---
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def glow_layer():
    r = np.sqrt(((xx - W / 2) / (W * 0.9)) ** 2 + ((yy - H * 1.05) / (H * 0.55)) ** 2)
    return np.clip(1 - r, 0, 1) ** 1.8
GL = glow_layer()
VIG = np.clip(1 - np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 0.9, 0, 1)[..., None]
rng = np.random.default_rng(3); NOISE = rng.normal(0, 2.5, (H, W, 1)).astype(np.float32)

def background(gt, heat):
    flick = 0.75 + 0.12 * math.sin(gt * 7.1) + 0.08 * math.sin(gt * 13.3 + 1) + 0.05 * math.sin(gt * 23.7)
    g = (GL * flick * heat)[..., None]
    img = np.full((H, W, 3), 7, np.float32) + NOISE
    img += g * np.array([255, 92, 18], np.float32) * 1.05
    img *= (0.55 + 0.45 * VIG)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

# --- embers: particles rising and drifting ---
N = 140
P = dict(x=rng.uniform(0, W, N), y0=rng.uniform(0, H + 400, N), sp=rng.uniform(90, 330, N), sz=rng.uniform(2, 7, N),
         ph=rng.uniform(0, 6.3, N), sw=rng.uniform(15, 60, N), br=rng.uniform(0.35, 1, N))
def embers(c, gt, heat):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(N):
        y = (P['y0'][i] - gt * P['sp'][i] * (0.7 + 0.6 * heat)) % (H + 400) - 200
        x = P['x'][i] + math.sin(gt * 1.3 + P['ph'][i]) * P['sw'][i]
        life = clamp(y / H) ** 0.7  # fade as they rise
        a = int(255 * P['br'][i] * life * (0.6 + 0.4 * math.sin(gt * 9 + P['ph'][i])))
        s = P['sz'][i]
        if a > 8: d.ellipse([x - s, y - s, x + s, y + s], fill=EMBER + (max(0, a),))
    blur = lay.filter(ImageFilter.GaussianBlur(6))
    c.alpha_composite(blur); c.alpha_composite(lay)

# --- text rendering with glow ---
_glow = {}
def word_img(w, size):
    key = (w, size)
    if key in _glow: return _glow[key]
    fire = w.startswith('*'); strike = w.startswith('~'); s = w.strip('*~')
    col = FIRE if fire else (GREY if strike else WHITE)
    im = text_img(s, 'anton', size, col)
    pad = 40; big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    if fire:
        gl = Image.new('RGBA', big.size, (0, 0, 0, 0)); gl.alpha_composite(text_img(s, 'anton', size, (255, 80, 0)), (pad, pad))
        gl = gl.filter(ImageFilter.GaussianBlur(18))
        out = Image.new('RGBA', big.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(gl); out.alpha_composite(big)
    else: out = big
    _glow[key] = (out, im.width, strike)
    return _glow[key]

def layout(k):
    rows_, size, _ = SHOW[k]; sp = size * 0.22; lh = size * 1.02
    total_h = lh * len(rows_); y0 = H * 0.47 - total_h / 2 + lh / 2; pos = []
    for ri, row in enumerate(rows_):
        ws = [word_img(w, size)[1] for w in row]; rw = sum(ws) + sp * (len(row) - 1)
        x = W / 2 - rw / 2
        for w, ww in zip(row, ws): pos.append((w, x + ww / 2, y0 + ri * lh)); x += ww + sp
    return pos

LAY = {k: layout(k) for k in KEYS}; WT = {k: word_times(k) for k in KEYS}
HITS = [(start[k], SHOW[k][2]) for k in KEYS if SHOW[k][2]]

def shake(gt):
    s = 0
    for t0, kind in HITS:
        dt = gt - t0
        if 0 <= dt < 0.35: s = max(s, (1 - dt / 0.35) * (26 if kind == 'boom' else 14))
    return s

def frame(i):
    gt = i / FPS
    heat = 0.55 + 0.45 * clamp(gt / END_CARD)  # fire grows through the speech
    if gt >= END_CARD: heat = 1.15
    c = background(gt, heat); embers(c, gt, heat)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if gt < END_CARD:
        cur = None
        for k in KEYS:
            if gt >= start[k] - 0.02: cur = k
        if cur:
            nxt = KEYS.index(cur) + 1; t_end = start[KEYS[nxt]] if nxt < len(KEYS) else END_CARD
            fade = clamp((t_end - gt) / 0.12)
            zoom = 1 + 0.04 * clamp((gt - start[cur]) / max(0.5, t_end - start[cur]))
            for (w, x, y), wt in zip(LAY[cur], WT[cur]):
                p = clamp((gt - wt) / 0.22)
                if p <= 0: continue
                im, ww, strike = word_img(w, SHOW[cur][1])
                sc = (1.6 - 0.6 * eo(p)) * zoom
                paste(txt, im, W / 2 + (x - W / 2) * zoom, H * 0.47 + (y - H * 0.47) * zoom, sc, eo(p) * fade)
                if strike:
                    sp_ = clamp((gt - wt - 0.5) / 0.25)
                    if sp_ > 0:
                        d = ImageDraw.Draw(txt); hw = ww / 2 * zoom
                        d.line([(x - hw - 10, y + 10), (x - hw - 10 + (2 * hw + 20) * eo(sp_), y - 10)], fill=RED + (int(255 * fade),), width=16)
    else:
        e = gt - END_CARD
        for j, (s, size, col, y, t0) in enumerate([('ONE LIFE.', 230, WHITE, H * 0.37, 0.0), ('RUN.', 380, FIRE, H * 0.56, 0.55)]):
            p = clamp((e - t0) / 0.25)
            if p <= 0: continue
            im, _, _ = word_img(('*' + s + '*') if col == FIRE else s, size)
            paste(txt, im, W / 2, y, 1.5 - 0.5 * eo(p), eo(p))
    sh = shake(gt)
    if sh: txt = txt.transform(txt.size, Image.AFFINE, (1, 0, -sh * math.sin(gt * 90), 0, 1, -sh * math.cos(gt * 77)))
    c.alpha_composite(txt)
    # white flash on hits
    for t0, kind in HITS + [(END_CARD + 0.55, 'boom')]:
        dt = gt - t0
        if 0 <= dt < 0.18:
            c.alpha_composite(Image.new('RGBA', (W, H), (255, 220, 180, int(110 * (1 - dt / 0.18) * (1.6 if kind == 'boom' else 1)))))
    return c

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        frame(int(float(sys.argv[2]) * FPS)).convert('RGB').save(f'{HERE}/still_{sys.argv[2]}.png'); sys.exit()
    voice = [(start[k], f'{HERE}/vo/{k}.wav') for k in KEYS]
    ev = [(t0, kind) for t0, kind in HITS] + [(END_CARD - 0.4, 'rise'), (END_CARD + 0.55, 'boom')]
    for k in KEYS: ev += [(t0, 'tick') for t0 in WT[k][1:]] if k in ('l06',) else []
    A.build(TOTAL, voice, ev, f'{HERE}/full.wav', f'{HERE}/vo_only.wav', seed=11, drop=start['l12'] - 0.4, swell=5.0)
    rc = R.render_scene(f'{HERE}/video.mp4', NF, frame)
    assert rc == 0
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{HERE}/video.mp4', '-i', f'{HERE}/full.wav', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', OUT], check=True)
    print('done', OUT, round(TOTAL, 2), 's')
