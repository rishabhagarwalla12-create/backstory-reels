"""Illustrated flat-vector scenes for Backstory Daily reels (added 9 Dec 2026, owner's request:
"change the animations", reference @kamai_kitni's Campa Cola reel). Everything is drawn in code
(no licensed art, no real logos). Props are drawn at 2x and downscaled for smooth edges, and cached,
so a frame is mostly cheap pastes.

Layout of a full-bleed street scene (1080x1920): dark header strip 0-230 (scene_frame), sky 230-760,
shops 760-1360 (GROUND), road below; on_ground() stands vehicles and people on it; captions box from 1460
(Instagram's own UI covers roughly the bottom 350 px, so keep nothing important there).

Typical frame:
    world = street_world(['KIRANA STORE', 'SWEETS', 'DAIRY', 'BANSAL CLOTH', 'DHABA'], width=1500)
    c = view(world, x=pan_x)                                   # camera pan / push-in
    paste(c, truck(), x, 1250, anchor='c')                      # props move per frame
    c = scene_frame(c, gt, total, year='1977', sepia_amt=1.0)  # tint + header strip + progress
    caption(c, line_text)
"""
import functools, math
import numpy as np
from PIL import Image, ImageDraw
from reel import (W, H, GOLD, WHITE, RED, clamp, eo, eio, back, paste, text_img, logo, font, overlay)

S = 2  # supersampling factor
INK = (58, 46, 40)
SKY_T, SKY_B = (160, 200, 226), (230, 240, 240)
WALLS = [(243, 226, 196), (238, 204, 178), (232, 196, 200), (206, 226, 208), (214, 208, 232), (236, 222, 170)]
SIGNS = [(222, 108, 58), (58, 98, 158), (128, 72, 124), (46, 124, 84), (196, 62, 52), (190, 140, 30)]
SKIN = [(224, 172, 130), (198, 140, 100), (170, 112, 80)]
ROAD, CURB, PAVE = (128, 128, 136), (200, 194, 182), (176, 170, 160)
GREEN, CREAM, NAVY = (46, 124, 84), (246, 240, 226), (28, 32, 48)
POPPINS = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
GROUND = 1360   # y where the shop row meets the pavement; stand props on it with on_ground()
SHOP_H = 600


def _c(c):
    if c is None: return None
    return tuple(int(v) for v in c) if len(c) == 4 else tuple(int(v) for v in c) + (255,)


@functools.lru_cache(maxsize=None)
def pfont(size):
    from PIL import ImageFont
    return ImageFont.truetype(POPPINS, size)


@functools.lru_cache(maxsize=2048)
def ptext(s, size, color=(255, 255, 255)):
    """Poppins Bold text image (signboards, pills, labels)."""
    f = pfont(size); l, t, r, b = f.getbbox(s); asc, desc = f.getmetrics()
    im = Image.new('RGBA', (int(r - min(l, 0)) + 6, asc + desc + 6), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((3 - min(l, 0), 3), s, font=f, fill=_c(color))
    return im


class Pen:
    """ImageDraw wrapper: coordinates in final pixels, drawn at S x, outlined in INK by default."""
    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.im = Image.new('RGBA', (self.w * S, self.h * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def _p(self, pts): return [(x * S, y * S) for x, y in pts]
    def rect(self, box, fill, ol=INK, lw=4, r=0):
        b = [v * S for v in box]
        if r: self.d.rounded_rectangle(b, radius=r * S, fill=_c(fill), outline=_c(ol), width=int(lw * S) if ol else 0)
        else: self.d.rectangle(b, fill=_c(fill), outline=_c(ol), width=int(lw * S) if ol else 0)
    def ell(self, box, fill, ol=INK, lw=4):
        self.d.ellipse([v * S for v in box], fill=_c(fill), outline=_c(ol), width=int(lw * S) if ol else 0)
    def poly(self, pts, fill, ol=INK, lw=4):
        p = self._p(pts); self.d.polygon(p, fill=_c(fill))
        if ol: self.d.line(p + [p[0]], fill=_c(ol), width=int(lw * S), joint='curve')
    def line(self, pts, col=INK, lw=4): self.d.line(self._p(pts), fill=_c(col), width=int(lw * S), joint='curve')
    def arc(self, box, a0, a1, col=INK, lw=4): self.d.arc([v * S for v in box], a0, a1, fill=_c(col), width=int(lw * S))
    def text(self, s, cx, cy, size, col=(255, 255, 255)):
        im = ptext(s, size * S, col); self.im.alpha_composite(im, (int(cx * S - im.width / 2), int(cy * S - im.height / 2)))
    def img(self): return self.im.resize((self.w, self.h), Image.LANCZOS)


def _rng(seed): return np.random.default_rng(seed)

# ---------------------------------------------------------------- backgrounds
@functools.lru_cache(maxsize=8)
def sky(w=W, h=H, top=SKY_T, bottom=SKY_B):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, np.float32)[None, None]; b = np.array(bottom, np.float32)[None, None]
    img = np.repeat(a * (1 - t) + b * t, w, axis=1)
    return Image.fromarray(img.astype(np.uint8)).convert('RGBA')


@functools.lru_cache(maxsize=32)
def cloud(w=260, seed=0):
    r = _rng(seed); h = int(w * 0.45); p = Pen(w, h + int(h * 0.12)); top = h * 0.10          # room above, so big puffs aren't cut flat (20 Dec 2026)
    blobs = [(0.10, 0.55, 0.30), (0.30, 0.38, 0.38), (0.55, 0.30, 0.42), (0.78, 0.48, 0.30), (0.45, 0.62, 0.40)]
    for bx, by, br in blobs:
        rr = br * h * (0.9 + 0.2 * r.random()); cx, cy = bx * w + rr * 0.3, by * h + top
        p.ell([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], (252, 248, 238), ol=None)
    p.rect([w * 0.05, h * 0.62 + top, w * 0.95, h * 0.86 + top], (252, 248, 238), ol=None, r=int(h * 0.12))
    return p.img()


@functools.lru_cache(maxsize=8)
def buildings_back(width=1500, height=420, seed=3):
    """Pale city blocks behind the shops."""
    r = _rng(seed); p = Pen(width, height); x = -20
    while x < width:
        bw = int(r.integers(120, 220)); bh = int(r.integers(160, height)); col = (226 + int(r.integers(-8, 8)), 222, 214)
        p.rect([x, height - bh, x + bw, height + 10], col, ol=(176, 168, 160), lw=3)
        for wy in range(height - bh + 24, height - 30, 46):
            for wx in range(x + 18, x + bw - 30, 38):
                p.rect([wx, wy, wx + 20, wy + 26], (206, 214, 222), ol=None)
        x += bw - 6
    return p.img()


@functools.lru_cache(maxsize=64)
def shop(label, w=300, h=560, wall=0, sign=0, seed=0):
    """One shopfront: upper floor with windows, signboard, striped awning, open front with shelves."""
    r = _rng(seed + 11); wc = WALLS[wall % len(WALLS)]; sc = SIGNS[sign % len(SIGNS)]
    p = Pen(w, h); up = h * 0.46
    p.rect([0, 0, w, h], wc, lw=4)
    for i in range(2):  # upper windows with bars and sill
        x0 = w * (0.16 + 0.42 * i); x1 = x0 + w * 0.26
        p.rect([x0, up * 0.22, x1, up * 0.78], (196, 216, 228), lw=4)
        for k in range(1, 4): p.line([(x0 + (x1 - x0) * k / 4, up * 0.22), (x0 + (x1 - x0) * k / 4, up * 0.78)], INK, 3)
        p.rect([x0 - 8, up * 0.78, x1 + 8, up * 0.78 + 12], (150, 120, 100), lw=3)
    if r.random() < 0.6:  # AC unit
        ax = w * (0.40 + 0.05 * r.random()); p.rect([ax, up * 0.05, ax + 46, up * 0.18], (64, 60, 58), lw=3)
    sy = up; sh = 58  # signboard
    p.rect([10, sy, w - 10, sy + sh], sc, lw=4, r=4)
    fs = 26
    while fs > 14 and ptext(label, fs * S).width / S > w - 44: fs -= 1
    p.text(label, w / 2, sy + sh / 2 + 1, fs)
    ay = sy + sh; ah = 34; n = 8  # awning stripes
    for i in range(n):
        x0 = 4 + (w - 8) * i / n; x1 = 4 + (w - 8) * (i + 1) / n
        p.poly([(x0, ay), (x1, ay), (x1 + 4, ay + ah), (x0 + 4, ay + ah)], sc if i % 2 == 0 else (250, 246, 236), ol=None)
    p.line([(4, ay + ah), (w - 4, ay + ah)], INK, 4)
    oy = ay + ah + 6  # open front with shelves
    p.rect([22, oy, w - 22, h - 4], (96, 78, 66), lw=4)
    rows = 3; rh = (h - 4 - oy - 20) / rows
    for k in range(rows):
        yy = oy + 14 + rh * (k + 1) - 8
        p.line([(30, yy), (w - 30, yy)], (160, 130, 100), 5)
        x = 34
        while x < w - 50:
            bw = int(r.integers(14, 30)); bh = int(r.integers(16, int(rh) - 14))
            p.rect([x, yy - bh, x + bw, yy - 2], SIGNS[int(r.integers(0, len(SIGNS)))], ol=None)
            x += bw + 4
    return p.img()


@functools.lru_cache(maxsize=8)
def pole_wires(width=1500, height=760, spacing=380, seed=5):
    """Electric poles with sagging wires, drawn over the shop row."""
    p = Pen(width, height); xs = list(range(150, width + spacing, spacing))
    for x in xs:
        p.rect([x - 7, 40, x + 7, height], (110, 104, 100), lw=3)
        p.rect([x - 46, 52, x + 46, 64], (110, 104, 100), lw=3)
    for wi, yo in enumerate([58, 74, 92]):
        for a, b in zip(xs[:-1], xs[1:]):
            pts = []
            for k in range(21):
                u = k / 20; pts.append((a + (b - a) * u, yo + 38 * 4 * u * (1 - u) + wi * 4))
            p.line(pts, (70, 64, 60), 2.5)
    return p.img()


@functools.lru_cache(maxsize=8)
def road(width=1500, height=700):
    p = Pen(width, height)
    p.rect([0, 0, width, 34], CURB, ol=INK, lw=3)
    p.rect([0, 34, width, 70], PAVE, ol=None)
    p.rect([0, 70, width, height], ROAD, ol=None)
    for x in range(30, width, 220): p.rect([x, 360, x + 110, 374], (226, 222, 208), ol=None)
    return p.img()


@functools.lru_cache(maxsize=16)
def street_world(labels=('KIRANA STORE', 'SWEETS', 'DAIRY', 'BANSAL CLOTH', 'DHABA'), width=1500, seed=1,
                 clouds=True, backdrop='city'):
    """Full-bleed street scene, `width` wide (wider than 1080 so the camera can pan). Cached."""
    c = sky(width, H).copy()
    if clouds:
        r = _rng(seed)
        for i in range(max(3, width // 360)):
            cw = int(r.integers(200, 320)); cx = int(width * (i + 0.3 + 0.4 * r.random()) / max(3, width // 360))
            c.alpha_composite(cloud(cw, i + seed), (cx - cw // 2, int(r.integers(270, 470))))
    if backdrop == 'hills': c.alpha_composite(hills(width, 520, seed + 2), (0, GROUND - SHOP_H - 470))
    else: c.alpha_composite(buildings_back(width, 420, seed + 2), (0, GROUND - SHOP_H - 380))
    x = -30; i = 0
    while x < width:
        sw = 300
        c.alpha_composite(shop(labels[i % len(labels)], sw, SHOP_H, wall=i + seed, sign=i * 2 + seed, seed=i + seed), (x, GROUND - SHOP_H))
        x += sw - 4; i += 1
    c.alpha_composite(pole_wires(width, 760), (0, GROUND - SHOP_H - 90))
    c.alpha_composite(road(width, H - GROUND), (0, GROUND))
    return c


def view(world, x=0, y=0, zoom=1.0):
    """Camera: crop a 1080x1920 window from `world` at (x, y); zoom > 1 pushes in around the window's centre."""
    x = int(clamp(x, 0, world.width - W)); y = int(clamp(y, 0, world.height - H))
    if zoom <= 1.001: return world.crop((x, y, x + W, y + H))
    cw, ch = W / zoom, H / zoom; cx, cy = x + W / 2, y + H * 0.45
    box = (cx - cw / 2, cy - ch * 0.45, cx + cw / 2, cy + ch * 0.55)
    return world.crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC)

# ---------------------------------------------------------------- vehicles & people
@functools.lru_cache(maxsize=16)
def car(col=(236, 228, 206), w=380):
    """A rounded Ambassador-style car facing right."""
    h = int(w * 0.46); p = Pen(w, h); s = w / 380
    body = [(10, 120), (14, 86), (60, 72), (100, 30), (240, 26), (290, 70), (360, 80), (372, 118), (360, 132), (20, 132)]
    p.poly([(x * s, y * s) for x, y in body], col, lw=4)
    p.poly([(x * s, y * s) for x, y in [(110, 38), (180, 36), (180, 72), (84, 74)]], (170, 200, 214), lw=3)
    p.poly([(x * s, y * s) for x, y in [(192, 36), (236, 34), (276, 72), (192, 72)]], (170, 200, 214), lw=3)
    p.rect([356 * s, 88 * s, 370 * s, 100 * s], (250, 230, 150), lw=2)
    p.line([(30 * s, 104 * s), (350 * s, 104 * s)], (180, 172, 160), 3)
    for wx in (90, 290): wheel(p, wx * s, 128 * s, 30 * s)
    return p.img()


def wheel(p, cx, cy, r):
    p.ell([cx - r, cy - r, cx + r, cy + r], (44, 40, 38), lw=3)
    p.ell([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], (200, 200, 204), lw=3)
    for a in range(0, 360, 60):
        p.line([(cx, cy), (cx + r * 0.5 * math.cos(math.radians(a)), cy + r * 0.5 * math.sin(math.radians(a)))], (110, 110, 116), 2)


@functools.lru_cache(maxsize=16)
def truck(col=(146, 98, 70), w=520, label=''):
    """Delivery truck facing left: cab + cargo box."""
    h = int(w * 0.5); p = Pen(w, h); s = w / 520
    p.rect([150 * s, 20 * s, 510 * s, 220 * s], col, lw=4, r=6)
    for k in range(1, 7): p.line([((150 + k * 51) * s, 26 * s), ((150 + k * 51) * s, 214 * s)], tuple(max(0, v - 30) for v in col), 3)
    p.poly([(x * s, y * s) for x, y in [(150, 220), (150, 80), (70, 80), (20, 150), (12, 220)]], (150, 150, 156), lw=4)
    p.poly([(x * s, y * s) for x, y in [(140, 92), (76, 92), (40, 146), (140, 146)]], (186, 210, 222), lw=3)
    p.rect([8 * s, 214 * s, 515 * s, 232 * s], (70, 66, 64), lw=3)
    if label: p.text(label, 330 * s, 120 * s, int(30 * s), (250, 244, 230))
    for wx in (80, 380, 450): wheel(p, wx * s, 228 * s, 30 * s)
    return p.img()


@functools.lru_cache(maxsize=64)
def person(kind='man', shirt=(90, 130, 190), skin=0, h=300, wave=0):
    """Flat character. kind: man | elder | woman | office. `wave`=1 raises the right arm."""
    w = int(h * 0.42); p = Pen(w, h); s = h / 300; sk = SKIN[skin % len(SKIN)]
    cx = w / 2
    def R(x0, y0, x1, y1, f, r=0, lw=3): p.rect([cx + x0 * s, y0 * s, cx + x1 * s, y1 * s], f, lw=lw, r=r)
    if kind == 'woman':
        p.poly([(cx - 38 * s, 120 * s), (cx + 38 * s, 120 * s), (cx + 52 * s, 290 * s), (cx - 52 * s, 290 * s)], shirt, lw=3)
        p.poly([(cx - 38 * s, 120 * s), (cx + 10 * s, 120 * s), (cx + 52 * s, 230 * s), (cx + 30 * s, 240 * s)], tuple(min(255, v + 40) for v in shirt), lw=3)
        R(-50, 126, -36, 210, sk, 6); R(36, 126, 50, 210, sk, 6)
    else:
        top = (246, 244, 236) if kind == 'elder' else shirt
        long_ = 230 if kind == 'elder' else 190
        R(-36, 116, 36, long_, top, 12)
        legs = (236, 232, 222) if kind == 'elder' else ((60, 60, 72) if kind == 'office' else (88, 80, 70))
        R(-30, long_ - 4, -4, 286, legs, 4); R(4, long_ - 4, 30, 286, legs, 4)
        R(-34, 282, -2, 294, (50, 40, 36), 4); R(2, 282, 34, 294, (50, 40, 36), 4)
        R(-50, 122, -36, 206, top, 6)
        if wave:
            p.poly([(cx + 36 * s, 126 * s), (cx + 50 * s, 120 * s), (cx + 76 * s, 50 * s), (cx + 62 * s, 46 * s)], top, lw=3)
            p.ell([cx + 60 * s, 30 * s, cx + 80 * s, 50 * s], sk, lw=2.5)
        else: R(36, 122, 50, 206, top, 6)
        if kind == 'office': p.poly([(cx - 5 * s, 120 * s), (cx + 5 * s, 120 * s), (cx + 8 * s, 170 * s), (cx, 180 * s), (cx - 8 * s, 170 * s)], RED, lw=2)
    R(-9, 96, 9, 122, sk, 0, lw=0)  # neck
    p.ell([cx - 30 * s, 38 * s, cx + 30 * s, 104 * s], sk, lw=3)  # head
    hair = (200, 200, 200) if kind == 'elder' else (40, 32, 30)
    p.d.chord([(cx - 32 * s) * S, (34 * s) * S, (cx + 32 * s) * S, (92 * s) * S], 180, 360, fill=_c(hair))
    if kind == 'woman': p.ell([cx + 14 * s, 30 * s, cx + 40 * s, 56 * s], hair, lw=2)
    for ex in (-11, 11): p.ell([cx + (ex - 3) * s, 68 * s, cx + (ex + 3) * s, 75 * s], INK, ol=None)
    p.arc([cx - 10 * s, 76 * s, cx + 10 * s, 92 * s], 20, 160, INK, 2.5)
    if kind == 'elder':
        for ex in (-11, 11): p.ell([cx + (ex - 8) * s, 63 * s, cx + (ex + 8) * s, 79 * s], None, INK, 2)
    return p.img()


def walk_y(t, speed=2.2, amp=4): return -abs(math.sin(t * math.pi * speed)) * amp


def on_ground(c, im, x, dy=0, ground=GROUND, scale=1.0, alpha=1.0):
    """Paste a prop centred at x with its bottom edge at ground+dy (people dy~20, car ~100, truck ~110)."""
    paste(c, im, x, ground + dy - im.height * scale / 2, scale=scale, alpha=alpha)

# ---------------------------------------------------------------- objects
@functools.lru_cache(maxsize=32)
def bottle(liquid=(74, 42, 30), label='', label_col=(46, 124, 84), h=420):
    """Generic cola bottle (no real logo)."""
    w = int(h * 0.36); p = Pen(w, h); s = h / 420; cx = w / 2
    prof = [(18, 0), (18, 40), (24, 70), (52, 130), (60, 180), (54, 230), (58, 280), (62, 330), (60, 400), (54, 418)]
    pts = [(cx + x * s, y * s) for x, y in prof] + [(cx - x * s, y * s) for x, y in reversed(prof)]
    p.poly(pts, (214, 230, 236, 150), lw=3)
    liq = [(cx + x * s, y * s) for x, y in prof[3:]] + [(cx - x * s, y * s) for x, y in reversed(prof[3:])]
    p.poly(liq, liquid, ol=None)
    p.rect([cx - 22 * s, 0, cx + 22 * s, 30 * s], (40, 70, 56), lw=3, r=4)
    p.rect([cx - 61 * s, 236 * s, cx + 61 * s, 300 * s], label_col, lw=3)
    if label: p.text(label, cx, 268 * s, int(24 * s))
    p.line([(cx - 34 * s, 150 * s), (cx - 38 * s, 390 * s)], (255, 255, 255, 120), 6 * s)
    r = _rng(int(h))
    for _ in range(14):
        bx, by = cx + r.uniform(-40, 40) * s, r.uniform(140, 400) * s
        p.ell([bx - 3 * s, by - 3 * s, bx + 3 * s, by + 3 * s], None, (255, 255, 255, 110), 1.5)
    return p.img()


@functools.lru_cache(maxsize=16)
def coins(n=5, w=90):
    h = int(w * 0.3 + n * w * 0.12) + 8; p = Pen(w, h)
    for i in range(n):
        y = h - 8 - w * 0.3 - i * w * 0.12
        p.rect([2, y + w * 0.15, w - 2, y + w * 0.27], (196, 146, 40), lw=3)
        p.ell([2, y, w - 2, y + w * 0.3], GOLD, lw=3)
    return p.img()


@functools.lru_cache(maxsize=16)
def note(value='₹500', w=220, col=(150, 170, 120)):
    h = int(w * 0.46); p = Pen(w, h)
    p.rect([2, 2, w - 2, h - 2], col, lw=3, r=6)
    p.ell([w * 0.62, h * 0.18, w * 0.9, h * 0.82], tuple(min(255, v + 40) for v in col), lw=2)
    p.text(value, w * 0.32, h / 2, int(h * 0.36), (40, 50, 34))
    return p.img()


@functools.lru_cache(maxsize=4)
def gavel(w=260):
    h = int(w * 0.5); p = Pen(w, h)
    p.rect([w * 0.38, h * 0.42, w * 0.98, h * 0.56], (150, 100, 60), lw=3, r=6)
    p.rect([w * 0.08, h * 0.08, w * 0.42, h * 0.9], (132, 86, 50), lw=4, r=10)
    p.rect([w * 0.04, h * 0.2, w * 0.46, h * 0.32], (112, 72, 40), lw=3, r=4)
    return p.img()


@functools.lru_cache(maxsize=8)
def bank(label='BANK', w=520, col=(236, 230, 214)):
    h = int(w * 0.82); p = Pen(w, h)
    p.poly([(w * 0.02, h * 0.26), (w / 2, h * 0.02), (w * 0.98, h * 0.26)], col, lw=4)
    p.rect([w * 0.05, h * 0.26, w * 0.95, h * 0.36], col, lw=4)
    p.text(label, w / 2, h * 0.31, int(h * 0.07), INK)
    for k in range(5):
        x = w * (0.12 + 0.19 * k); p.rect([x, h * 0.36, x + w * 0.08, h * 0.86], (246, 242, 232), lw=3)
    p.rect([w * 0.02, h * 0.86, w * 0.98, h * 0.93], col, lw=4)
    p.rect([0, h * 0.93, w, h - 2], (210, 204, 190), lw=4)
    return p.img()


@functools.lru_cache(maxsize=8)
def house(w=300, wall=(240, 214, 176), roof=(176, 72, 52)):
    h = int(w * 0.9); p = Pen(w, h)
    p.rect([w * 0.12, h * 0.42, w * 0.88, h - 3], wall, lw=4)
    p.poly([(w * 0.02, h * 0.46), (w / 2, h * 0.06), (w * 0.98, h * 0.46)], roof, lw=4)
    p.rect([w * 0.42, h * 0.64, w * 0.58, h - 3], (130, 86, 60), lw=3)
    for x in (0.2, 0.66): p.rect([w * x, h * 0.54, w * (x + 0.14), h * 0.7], (196, 216, 228), lw=3)
    return p.img()


def crack(d, x, y, length, p, col=INK, lw=6, seed=0):
    """Zig-zag crack growing from (x, y) downward as p goes 0->1 (draw on an ImageDraw at 1x)."""
    r = _rng(seed); pts = [(x, y)]; n = 9
    for k in range(1, int(n * clamp(p)) + 1):
        pts.append((x + r.uniform(-28, 28), y + length * k / n))
    if len(pts) > 1: d.line(pts, fill=_c(col), width=lw, joint='curve')

# ---------------------------------------------------------------- labels & charts
@functools.lru_cache(maxsize=256)
def pill(s, style='dark', size=40):
    """Rounded label. style: dark (navy, white text) | light (cream, ink outline) | gold | red."""
    fg = {'dark': (255, 255, 255), 'light': INK, 'gold': (30, 24, 14), 'red': (255, 255, 255)}[style]
    bg = {'dark': NAVY, 'light': CREAM, 'gold': GOLD, 'red': RED}[style]
    t = ptext(s, size * S, fg); pw, ph = t.width / S + size * 1.1, t.height / S + size * 0.3
    p = Pen(pw + 8, ph + 8)
    p.rect([4, 4, pw + 4, ph + 4], bg, ol=INK if style == 'light' else (12, 12, 16), lw=3.5, r=ph / 2)
    p.im.alpha_composite(t, (int((pw + 8) * S / 2 - t.width / 2), int((ph + 8) * S / 2 - t.height / 2)))
    return p.img()


def year_pill(c, year, alpha=1.0): paste(c, pill(year, 'light', 46), 90, 300, alpha=alpha, anchor='l')


def donut_card(pct, label='', p=1.0, w=360, col=(214, 64, 52)):
    """White card: big %, a 3D donut filling to pct*p, label below. Cache-friendly when p is rounded."""
    return _donut(round(pct, 1), label, round(clamp(p), 2), w, col)


@functools.lru_cache(maxsize=512)
def _donut(pct, label, p, w, col):
    h = int(w * 0.8); pn = Pen(w, h)
    pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=10)
    pn.text(f'{int(round(pct * eo(p)))}%', w / 2, h * 0.17, int(h * 0.16), INK)
    cx, cy, rx, ry, dep = w / 2, h * 0.55, w * 0.32, w * 0.18, h * 0.06
    dark = tuple(int(v * 0.65) for v in col)
    pn.ell([cx - rx, cy - ry + dep, cx + rx, cy + ry + dep], (150, 150, 156), lw=3)
    pn.ell([cx - rx, cy - ry, cx + rx, cy + ry], (214, 214, 220), lw=3)
    if p > 0: pn.d.pieslice([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], -90, -90 + 360 * pct / 100 * eo(p), fill=_c(col), outline=_c(INK), width=3 * S)
    pn.ell([cx - rx * 0.5, cy - ry * 0.5, cx + rx * 0.5, cy + ry * 0.5], (252, 250, 246), lw=3)
    if label: pn.text(label, w / 2, h * 0.88, int(h * 0.075), INK)
    return pn.img()


def bars_card(values, labels, p=1.0, w=520, cols=None, unit=''):
    return _bars(tuple(values), tuple(labels), round(clamp(p), 2), w, tuple(cols) if cols else None, unit)


@functools.lru_cache(maxsize=512)
def _bars(values, labels, p, w, cols, unit):
    h = int(w * 0.7); pn = Pen(w, h); n = len(values); vmax = max(values) or 1
    pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=10)
    base = h * 0.82; top = h * 0.16; bw = (w - 80) / n * 0.62
    for i, v in enumerate(values):
        q = eo(clamp(p * n - i * 0.6)); x = 40 + (w - 80) * (i + 0.5) / n
        bh = (base - top) * v / vmax * q; col = (cols[i] if cols else SIGNS[i % len(SIGNS)])
        if bh > 2: pn.rect([x - bw / 2, base - bh, x + bw / 2, base], col, lw=3, r=4)
        if q > 0.05: pn.text(f'{v:g}{unit}', x, base - bh - h * 0.05, int(h * 0.07), INK)
        pn.text(labels[i], x, base + h * 0.07, int(h * 0.06), INK)
    pn.line([(28, base), (w - 28, base)], INK, 3)
    return pn.img()


def clipboard(title, lines, p=1.0, w=560, title_col=(46, 124, 84), ts=1.0):
    """Clipboard 'report': title, then lines that appear one by one as p goes 0->1."""
    return _clip(title, tuple(lines), round(clamp(p), 2), w, title_col, ts)


@functools.lru_cache(maxsize=512)
def _clip(title, lines, p, w, title_col, ts=1.0):
    h = int(w * 1.05); pn = Pen(w, h)
    pn.rect([3, 30, w - 3, h - 3], (140, 98, 60), lw=4, r=14)
    pn.rect([30, 56, w - 30, h - 30], (252, 250, 244), lw=3, r=4)
    pn.rect([w / 2 - 70, 12, w / 2 + 70, 58], (190, 190, 196), lw=4, r=8)
    pn.text(title, w / 2, 100, int(w * 0.05), title_col)
    pn.line([(56, 132), (w - 56, 132)], (180, 176, 168), 2)
    shown = int(len(lines) * p + 0.999) if p > 0 else 0
    for i, l in enumerate(lines[:shown]):
        y = 150 + w * 0.06 * ts + i * (w * 0.1 * ts)
        pn.ell([58, y - 9, 76, y + 9], title_col, ol=None)
        fs = int(w * 0.042 * ts)
        while fs > 12 and pfont(fs * S).getlength(l) / S > w - 130: fs -= 1
        im = ptext(l, fs * S, INK); pn.im.alpha_composite(im, (int(92 * S), int(y * S - im.height / 2)))
    return pn.img()


@functools.lru_cache(maxsize=16)
def icon_person(col=(90, 130, 190), s=60):
    p = Pen(s, s * 1.3)
    p.ell([s * 0.3, 2, s * 0.7, s * 0.42], (224, 172, 130), lw=2.5)
    p.rect([s * 0.12, s * 0.5, s * 0.88, s * 1.28], col, lw=2.5, r=s * 0.3)
    return p.img()


def pyramid(c, cx, top_y, levels, p, max_w=960, row_h=None, top_col=GOLD, col=(90, 130, 190), new_col=(196, 62, 52)):
    """Pyramid scheme diagram: row k has 2**k people; rows appear as p goes 0->1; the newest row is red."""
    rows = int(levels * clamp(p) + 0.999) if p > 0 else 0
    s = int(min(80, max_w / (2 ** (levels - 1)) * 0.92)); row_h = row_h or int(s * 1.75)
    for k in range(rows):
        n = 2 ** k; q = eo(clamp(p * levels - k)); y = top_y + k * row_h
        colk = top_col if k == 0 else (new_col if k == rows - 1 and rows == levels else col)
        sk = s if k else int(s * 1.25)
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * min(s * 1.25, max_w / n)
            paste(c, icon_person(colk, sk), x, y + 20 * (1 - q), alpha=q)


@functools.lru_cache(maxsize=8)
def coin_face(size=64):
    """Front-facing gold coin with a rupee sign."""
    p = Pen(size, size); p.ell([2, 2, size - 2, size - 2], GOLD, lw=3)
    p.ell([size * 0.16, size * 0.16, size * 0.84, size * 0.84], None, (196, 146, 40), 2.5)
    im = text_img('₹', 'anton', int(size * 0.5 * S), (150, 104, 24)); p.im.alpha_composite(im, (int(size * S / 2 - im.width / 2), int(size * S / 2 - im.height / 2)))
    return p.img()


def coin_flow(c, pts, t, n=6, speed=0.45, size=56, img=None):
    """Coins moving along polyline `pts` (list of (x, y)) on a loop; use for money flowing between people."""
    seg = [math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])]; L = sum(seg) or 1
    im = img if img is not None else coin_face(size)
    for k in range(n):
        u = ((t * speed + k / n) % 1.0) * L; acc = 0
        for (a, b), sl in zip(zip(pts[:-1], pts[1:]), seg):
            if acc + sl >= u:
                f = (u - acc) / sl; paste(c, im, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); break
            acc += sl


def arrow(c, x0, y0, x1, y1, p=1.0, col=INK, lw=10):
    """Arrow drawing itself from (x0, y0) to (x1, y1)."""
    if p <= 0: return
    d = ImageDraw.Draw(c); xe, ye = x0 + (x1 - x0) * eo(p), y0 + (y1 - y0) * eo(p)
    d.line([(x0, y0), (xe, ye)], fill=_c(col), width=lw)
    a = math.atan2(ye - y0, xe - x0); L = 34
    d.polygon([(xe + 8 * math.cos(a), ye + 8 * math.sin(a)), (xe - L * math.cos(a - 0.45), ye - L * math.sin(a - 0.45)),
               (xe - L * math.cos(a + 0.45), ye - L * math.sin(a + 0.45))], fill=_c(col))

# ---------------------------------------------------------------- tint, header, captions
def sepia(im, amount=1.0):
    if amount <= 0.01: return im
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    g = a @ np.array([0.30, 0.59, 0.11], np.float32)
    sp = np.stack([g * 0.95 + 38, g * 0.86 + 24, g * 0.66 + 8], -1)
    out = np.clip(a * (1 - amount) + sp * amount, 0, 255).astype(np.uint8)
    return Image.fromarray(out).convert('RGBA')


@functools.lru_cache(maxsize=1)
def _header():
    im = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 226], fill=(14, 13, 12, 255))
    for k in range(34): d.line([(0, 226 + k), (W, 226 + k)], fill=(14, 13, 12, int(255 * (1 - k / 34) ** 2)))
    lg = logo(64); t = text_img('THE BACKSTORY DAILY', 'dms', 34, GOLD, 800, spacing=6)
    x0 = int((W - (lg.width + 16 + t.width)) / 2); y0 = 104
    im.alpha_composite(lg, (x0, y0)); im.alpha_composite(t, (x0 + lg.width + 16, y0 + (lg.height - t.height) // 2 + 2))
    return im


def scene_frame(c, gt, total, year=None, sepia_amt=0.0, year_alpha=1.0):
    """Finish a scene frame: optional sepia (history), year pill, dark header strip, gold progress bar."""
    if sepia_amt > 0: c = sepia(c, sepia_amt)
    if year: year_pill(c, year, year_alpha)
    c.alpha_composite(_header()); d = ImageDraw.Draw(c)
    d.rectangle([80, 196, W - 80, 199], fill=(60, 52, 36, 255))
    d.rectangle([80, 196, 80 + int((W - 160) * clamp(gt / total)), 199], fill=GOLD + (255,))
    return c


def src_pill(c, s, alpha=1.0, y=1405, size=28):
    """Source line on a dark pill so it reads over light scenes."""
    if not s or alpha <= 0: return
    while size > 18 and text_img(s, 'dms', size, (220, 216, 208), 500).width > 860: size -= 1
    t = text_img(s, 'dms', size, (220, 216, 208), 500)
    box = Image.new('RGBA', (t.width + 36, t.height + 12), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([0, 0, box.width - 1, box.height - 1], radius=box.height // 2, fill=(14, 13, 12, 170))
    box.alpha_composite(t, (18, 6)); paste(c, box, W / 2, y, alpha=alpha)


# ---------------------------------------------------------------- more props (9 Dec 2026, pyramid-scheme reel)
@functools.lru_cache(maxsize=8)
def hills(width=1500, height=520, seed=2):
    """Himalayan-style backdrop: two ridges of mountains with snow caps and pine trees."""
    r = _rng(seed); p = Pen(width, height)
    for layer, (col, base, amp, snow) in enumerate([((176, 192, 206), 0.62, 0.55, True), ((128, 160, 132), 0.86, 0.36, False)]):
        pts = [(-10, height)]; x = -10
        while x < width + 200:
            pk = int(r.integers(220, 380)); hgt = height * (base - amp * (0.55 + 0.45 * r.random()))
            pts += [(x + pk / 2, hgt), (x + pk, height * base)]; x += pk
        pts += [(width + 10, height)]
        p.poly(pts, col, ol=(110, 120, 128) if layer == 0 else (80, 104, 84), lw=3)
        if snow:
            for i in range(1, len(pts) - 2, 2):
                (px, py) = pts[i]; dy = 46
                p.poly([(px, py), (px + dy * 0.8, py + dy), (px + dy * 0.3, py + dy * 0.8), (px, py + dy * 1.1), (px - dy * 0.35, py + dy * 0.8), (px - dy * 0.8, py + dy)], (250, 250, 252), ol=None)
    for _ in range(width // 40):  # pines along the lower ridge
        tx = r.uniform(0, width); ty = height * r.uniform(0.82, 0.98); th = r.uniform(40, 70)
        p.poly([(tx, ty - th), (tx + th * 0.32, ty), (tx - th * 0.32, ty)], (62, 110, 74), ol=(40, 70, 48), lw=2)
    return p.img()


@functools.lru_cache(maxsize=16)
def phone(w=420, lines=(), shown=99, crack_p=0.0):
    """Generic smartphone with a chat screen; `lines` appear as incoming bubbles (first `shown`)."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (236, 229, 216), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.14], (46, 124, 84), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.10, w * 0.94, h * 0.14], (46, 124, 84), ol=None)
    p.ell([w * 0.12, h * 0.065, w * 0.22, h * 0.115], (220, 220, 214), ol=None)
    p.text('Friend', w * 0.40, h * 0.09, int(w * 0.07), (255, 255, 255))
    y = h * 0.19
    for i, l in enumerate(lines[:shown]):
        f = pfont(int(w * 0.088) * S); tw = f.getlength(l) / S; bw = min(w * 0.82, tw + w * 0.1); bh = w * 0.17
        p.rect([w * 0.10, y, w * 0.10 + bw, y + bh], (255, 255, 255), ol=(200, 196, 188), lw=2, r=int(w * 0.04))
        p.text(l, w * 0.10 + bw / 2, y + bh / 2, int(w * 0.088), INK); y += bh + w * 0.06
    if crack_p > 0:
        r = _rng(4); cx, cy = w * 0.62, h * 0.42; d = p.d
        for a in range(0, 360, 51):
            L = w * (0.25 + 0.35 * r.random()) * crack_p; pts = [(cx * S, cy * S)]; ang = math.radians(a + r.uniform(-15, 15))
            for k in range(1, 5):
                pts.append(((cx + math.cos(ang) * L * k / 4 + r.uniform(-8, 8)) * S, (cy + math.sin(ang) * L * k / 4 + r.uniform(-8, 8)) * S))
            d.line(pts, fill=(60, 60, 66, 255), width=3 * S, joint='curve')
    return p.img()


@functools.lru_cache(maxsize=4)
def airplane(w=300, col=(240, 240, 244)):
    h = int(w * 0.42); p = Pen(w, h)
    p.poly([(w * 0.42, h * 0.48), (w * 0.62, h * 0.05), (w * 0.72, h * 0.05), (w * 0.62, h * 0.5)], (200, 206, 214), lw=3)
    p.rect([w * 0.04, h * 0.42, w * 0.96, h * 0.66], col, lw=3, r=int(h * 0.12))
    p.poly([(w * 0.04, h * 0.5), (w * 0.0, h * 0.18), (w * 0.12, h * 0.18), (w * 0.2, h * 0.44)], (200, 206, 214), lw=3)
    p.poly([(w * 0.42, h * 0.6), (w * 0.60, h * 0.98), (w * 0.70, h * 0.98), (w * 0.62, h * 0.6)], (200, 206, 214), lw=3)
    for k in range(6): p.ell([w * (0.3 + k * 0.08), h * 0.48, w * (0.33 + k * 0.08), h * 0.56], (120, 160, 190), ol=None)
    return p.img()


@functools.lru_cache(maxsize=16)
def token(label='KRO', size=180, col=(120, 110, 200)):
    """A generic crypto token: coin with a short text label (no real logo)."""
    p = Pen(size, size); p.ell([3, 3, size - 3, size - 3], col, lw=4)
    p.ell([size * 0.12, size * 0.12, size * 0.88, size * 0.88], None, (255, 255, 255, 140), 3)
    p.text(label, size / 2, size / 2, int(size * 0.24), (255, 255, 255))
    return p.img()


@functools.lru_cache(maxsize=64)
def banner(lines, size=120, gold_words=(), w=960):
    """Dark rounded banner with big Anton lines (hook frame 0 and kicker on light scenes).
    `lines` is a tuple of strings; words listed in gold_words are drawn gold."""
    ims = []
    for l in lines:
        parts = l.split(' '); gw = {g.strip('.,?!').upper() for g in gold_words}; pieces = [text_img(wd, 'anton', size, GOLD if wd.strip('.,?!').upper() in gw else WHITE) for wd in parts]
        sp = int(size * 0.22); lw_ = sum(i.width for i in pieces) + sp * (len(pieces) - 1)
        row = Image.new('RGBA', (lw_, max(i.height for i in pieces)), (0, 0, 0, 0)); x = 0
        for i in pieces: row.alpha_composite(i, (x, 0)); x += i.width + sp
        ims.append(row)
    lh = int(size * 1.18); bw = min(w, max(i.width for i in ims) + 90); bh = lh * len(ims) + 70
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=34, fill=(20, 22, 32, 236), outline=GOLD + (255,), width=5)
    for k, row in enumerate(ims):
        sc = min(1.0, (bw - 70) / row.width)
        if sc < 1: row = row.resize((int(row.width * sc), int(row.height * sc)), Image.LANCZOS)
        im.alpha_composite(row, (int((bw - row.width) / 2), int(35 + lh * k + (lh - row.height) / 2)))
    return im


# ---------------------------------------------------------------- more props (9 Dec 2026, 2008 crash reel)
def line_chart(vals, p=1.0, w=640, col=(196, 62, 52), title='', tags=()):
    """White card with a line that draws itself left to right (p 0->1). `tags` = ((index, text), ...) labels at points."""
    return _line_chart(tuple(vals), round(clamp(p), 2), w, col, title, tuple(tags))


@functools.lru_cache(maxsize=256)
def _line_chart(vals, p, w, col, title, tags):
    h = int(w * 0.62); pn = Pen(w, h)
    pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=12)
    if title: pn.text(title, w / 2, h * 0.11, int(h * 0.075), INK)
    x0, x1, y0, y1 = w * 0.08, w * 0.92, h * (0.24 if title else 0.12), h * 0.86
    for k in range(4): pn.line([(x0, y0 + (y1 - y0) * k / 3), (x1, y0 + (y1 - y0) * k / 3)], (226, 222, 214), 2)
    vmin, vmax = min(vals), max(vals); n = len(vals)
    pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * (v - vmin) / ((vmax - vmin) or 1)) for i, v in enumerate(vals)]
    m = p * (n - 1); k = int(m); f = m - k
    shown = pts[:k + 1] + ([(pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f)] if k < n - 1 else [])
    if len(shown) > 1: pn.line(shown, col, 9)
    if shown: ex, ey = shown[-1]; pn.ell([ex - 11, ey - 11, ex + 11, ey + 11], col, lw=3)
    for i, s in tags:
        if i <= m + 0.01:
            tx, ty = pts[i]; pn.text(s, min(max(tx, w * 0.2), w * 0.8), ty + (-h * 0.07 if ty > h * 0.5 else h * 0.08), int(h * 0.075), INK)
    return pn.img()


def lever(angle=-30, w=300, label='RATE', glow=0.0):
    """A big control lever on a base; angle in degrees from upright (negative = left/low, positive = right/high)."""
    return _lever(int(angle), w, label, round(clamp(glow), 2))


@functools.lru_cache(maxsize=256)
def _lever(angle, w, label, glow):
    h = int(w * 1.15); pn = Pen(w, h); cx, by = w / 2, h * 0.78
    if glow > 0: pn.ell([cx - w * 0.45, by - w * 0.85, cx + w * 0.45, by + w * 0.05], (255, 214, 90, int(110 * glow)), ol=None)
    a = math.radians(angle); L = h * 0.44
    tx, ty = cx + math.sin(a) * L, by - math.cos(a) * L
    pn.line([(cx, by), (tx, ty)], (90, 92, 104), 18); pn.line([(cx, by), (tx, ty)], (150, 154, 168), 10)
    pn.ell([tx - w * 0.09, ty - w * 0.09, tx + w * 0.09, ty + w * 0.09], RED, lw=4)
    pn.rect([w * 0.12, by - h * 0.04, w * 0.88, h * 0.96], (70, 74, 90), lw=4, r=14)
    pn.text(label, cx, h * 0.88, int(h * 0.08), (255, 255, 255))
    return pn.img()


@functools.lru_cache(maxsize=8)
def loan_doc(w=150, title='LOAN', col=(250, 248, 240)):
    """A sheet of paper: a home-loan agreement."""
    h = int(w * 1.3); pn = Pen(w, h)
    pn.poly([(3, 3), (w * 0.74, 3), (w - 3, h * 0.2), (w - 3, h - 3), (3, h - 3)], col, lw=3)
    pn.poly([(w * 0.74, 3), (w * 0.74, h * 0.2), (w - 3, h * 0.2)], (220, 216, 204), lw=3)
    pn.text(title, w * 0.45, h * 0.16, int(w * 0.15), INK)
    for k in range(5): pn.line([(w * 0.14, h * (0.34 + k * 0.11)), (w * 0.86, h * (0.34 + k * 0.11))], (176, 170, 160), 3)
    pn.line([(w * 0.5, h * 0.88), (w * 0.86, h * 0.86)], (60, 90, 170), 3)
    return pn.img()


@functools.lru_cache(maxsize=8)
def bundle_box(w=300, label='BUNDLE', col=(196, 160, 104), tag=''):
    """A crate stuffed with loan papers (a mortgage bundle)."""
    h = int(w * 0.9); pn = Pen(w, h)
    for k in range(4): pn.rect([w * (0.14 + k * 0.17), h * (0.05 + (k % 2) * 0.05), w * (0.32 + k * 0.17), h * 0.45], (250, 248, 240), lw=3)
    pn.rect([3, h * 0.3, w - 3, h - 3], col, lw=4, r=8)
    for k in range(1, 3): pn.line([(6, h * 0.3 + (h * 0.7) * k / 3), (w - 6, h * 0.3 + (h * 0.7) * k / 3)], tuple(int(v * 0.8) for v in col), 3)
    pn.text(label, w / 2, h * 0.64, int(h * 0.13), INK)
    if tag: pn.text(tag, w / 2, h * 0.86, int(h * 0.09), INK)
    return pn.img()


@functools.lru_cache(maxsize=8)
def sale_sign(w=150, label='FOR SALE', col=(196, 62, 52)):
    """A yard sign on a post."""
    h = int(w * 1.1); pn = Pen(w, h)
    pn.rect([w * 0.46, h * 0.3, w * 0.54, h - 3], (150, 104, 66), lw=3)
    pn.rect([3, 3, w - 3, h * 0.48], col, lw=4, r=6)
    pn.text(label, w / 2, h * 0.25, int(w * 0.15), (255, 255, 255))
    return pn.img()


# ---------------------------------------------------------------- more props (10 Dec 2026, Gukesh world-title reel)
PIECE_W, PIECE_B = (246, 240, 226), (44, 46, 58)


@functools.lru_cache(maxsize=64)
def chess_piece(kind='king', side='w', h=200):
    """Side-view Staunton-style piece. kind: king | queen | rook | bishop | knight | pawn; side 'w' or 'b'."""
    w = int(h * 0.62); p = Pen(w, h); s = h / 200; cx = w / 2
    fill = PIECE_W if side == 'w' else PIECE_B
    ol = INK if side == 'w' else (150, 154, 170)
    def X(v): return cx + v * s
    def Y(v): return v * s
    # base + collar common to all
    p.rect([X(-52), Y(176), X(52), Y(196)], fill, ol, 3.5, r=6)
    p.rect([X(-42), Y(162), X(42), Y(178)], fill, ol, 3.5, r=5)
    if kind == 'pawn':
        p.poly([(X(-20), Y(80)), (X(20), Y(80)), (X(34), Y(164)), (X(-34), Y(164))], fill, ol, 3.5)
        p.rect([X(-26), Y(74), X(26), Y(86)], fill, ol, 3, r=4)
        p.ell([X(-24), Y(30), X(24), Y(78)], fill, ol, 3.5)
    elif kind == 'rook':
        p.poly([(X(-28), Y(60)), (X(28), Y(60)), (X(36), Y(164)), (X(-36), Y(164))], fill, ol, 3.5)
        p.rect([X(-38), Y(30), X(38), Y(64)], fill, ol, 3.5, r=3)
        for k in (-1, 1):
            p.rect([X(-12 + k * 0) - 1, Y(28), X(12), Y(44)], (0, 0, 0, 0) if False else fill, None, 0)
        p.rect([X(-14), Y(28), X(-6), Y(42)], (255, 255, 255, 0), None, 0)
        for x0 in (-24, 4):  # notches
            p.rect([X(x0), Y(28), X(x0 + 10), Y(42)], (210, 200, 180) if side == 'w' else (24, 26, 34), ol, 2.5)
    elif kind == 'bishop':
        p.poly([(X(-18), Y(88)), (X(18), Y(88)), (X(32), Y(164)), (X(-32), Y(164))], fill, ol, 3.5)
        p.rect([X(-28), Y(82), X(28), Y(94)], fill, ol, 3, r=4)
        p.ell([X(-26), Y(22), X(26), Y(90)], fill, ol, 3.5)
        p.ell([X(-6), Y(8), X(6), Y(22)], fill, ol, 3)
        p.line([(X(6), Y(34)), (X(-10), Y(58))], ol, 4)
    elif kind == 'knight':
        p.poly([(X(-34), Y(164)), (X(34), Y(164)), (X(30), Y(110)), (X(14), Y(70)), (X(26), Y(66)), (X(40), Y(76)), (X(46), Y(60)),
                (X(16), Y(26)), (X(4), Y(10)), (X(-6), Y(24)), (X(-26), Y(40)), (X(-36), Y(86)), (X(-22), Y(120))], fill, ol, 3.5)
        p.ell([X(12), Y(36), X(20), Y(44)], ol, None)
    elif kind in ('queen', 'king'):
        p.poly([(X(-22), Y(70)), (X(22), Y(70)), (X(36), Y(164)), (X(-36), Y(164))], fill, ol, 3.5)
        p.rect([X(-32), Y(62), X(32), Y(76)], fill, ol, 3, r=4)
        if kind == 'queen':
            p.poly([(X(-30), Y(64)), (X(-36), Y(24)), (X(-18), Y(44)), (X(0), Y(16)), (X(18), Y(44)), (X(36), Y(24)), (X(30), Y(64))], fill, ol, 3.5)
            for bx in (-36, 0, 36): p.ell([X(bx - 6), Y(10 if bx == 0 else 18), X(bx + 6), Y(22 if bx == 0 else 30)], fill, ol, 2.5)
        else:
            p.poly([(X(-30), Y(64)), (X(-26), Y(36)), (X(26), Y(36)), (X(30), Y(64))], fill, ol, 3.5)
            p.rect([X(-5), Y(4), X(5), Y(38)], fill, ol, 3)
            p.rect([X(-15), Y(13), X(15), Y(23)], fill, ol, 3)
    return p.img()


@functools.lru_cache(maxsize=8)
def chess_board(w=900, depth=320, inset=0.16, light=(240, 218, 176), dark=(170, 116, 74)):
    """Board seen from the front at an angle: a trapezoid of 8x8 squares plus its front edge. Cached."""
    h = depth + 40; p = Pen(w, h); x0n, x1n = 0, w; x0f, x1f = w * inset, w * (1 - inset)
    def pt(f, r):  # f, r in 0..8 (r=0 near edge)
        y = depth - depth * r / 8; xl = x0n + (x0f - x0n) * r / 8; xr = x1n + (x1f - x1n) * r / 8
        return (xl + (xr - xl) * f / 8, y)
    p.poly([(0, depth), (w, depth), (w, depth + 34), (0, depth + 34)], (120, 78, 48), lw=3.5)
    for r in range(8):
        for f in range(8):
            col = light if (f + r) % 2 else dark
            p.poly([pt(f, r), pt(f + 1, r), pt(f + 1, r + 1), pt(f, r + 1)], col, ol=None)
    p.poly([pt(0, 0), pt(8, 0), pt(8, 8), pt(0, 8)], None, lw=4)
    return p.img()


def board_xy(cx, top_y, f, r, w=900, depth=320, inset=0.16):
    """Screen point (and a depth scale) of square centre (file f, rank r, 0..7, r=0 nearest) on a chess_board pasted with
    its top-left at (cx - w/2, top_y). Stand a piece with on_ground(c, piece, x, ground=y, scale=sc)."""
    ff, rr = f + 0.5, r + 0.5
    y = depth - depth * rr / 8; xl = (w * inset) * rr / 8; xr = w + (w * (1 - inset) - w) * rr / 8
    return cx - w / 2 + xl + (xr - xl) * ff / 8, top_y + y + depth * 0.03, 1 - 0.28 * rr / 8


@functools.lru_cache(maxsize=8)
def crown(w=220, col=(232, 184, 64)):
    h = int(w * 0.62); p = Pen(w, h)
    p.poly([(w * 0.08, h * 0.9), (w * 0.02, h * 0.22), (w * 0.3, h * 0.52), (w * 0.5, h * 0.06), (w * 0.7, h * 0.52), (w * 0.98, h * 0.22), (w * 0.92, h * 0.9)], col, lw=4)
    p.rect([w * 0.07, h * 0.78, w * 0.93, h * 0.97], tuple(int(v * 0.85) for v in col), lw=4, r=6)
    for bx, by in ((0.02, 0.22), (0.5, 0.06), (0.98, 0.22)): p.ell([w * bx - 12, h * by - 12, w * bx + 12, h * by + 12], (196, 62, 52), lw=3)
    return p.img()


@functools.lru_cache(maxsize=8)
def flag(country='india', w=150):
    """Simple national flag on a pole-less card: 'india', 'uae' or 'uzbekistan'."""
    h = int(w * 0.66); p = Pen(w, h)
    if country == 'india':
        for i, col in enumerate([(255, 153, 51), (255, 255, 255), (19, 136, 8)]): p.rect([2, 2 + i * (h - 4) / 3, w - 2, 2 + (i + 1) * (h - 4) / 3], col, ol=None)
        r = h / 7; p.ell([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], None, (0, 0, 128), 2.5)
        for k in range(12):
            a = k * math.pi / 6; p.line([(w / 2, h / 2), (w / 2 + r * math.cos(a), h / 2 + r * math.sin(a))], (0, 0, 128), 1.2)
    elif country == 'uae':
        for i, col in enumerate([(0, 132, 61), (255, 255, 255), (20, 20, 20)]): p.rect([w * 0.26, 2 + i * (h - 4) / 3, w - 2, 2 + (i + 1) * (h - 4) / 3], col, ol=None)
        p.rect([2, 2, w * 0.26, h - 2], (206, 30, 40), ol=None)
    else:  # Uzbekistan: blue / white / green with thin red lines, white crescent
        for i, col in enumerate([(30, 150, 200), (255, 255, 255), (30, 160, 70)]): p.rect([2, 2 + i * (h - 4) / 3, w - 2, 2 + (i + 1) * (h - 4) / 3], col, ol=None)
        for yy in ((h - 4) / 3 + 2, 2 * (h - 4) / 3 + 2): p.rect([2, yy - 2, w - 2, yy + 2], (206, 30, 40), ol=None)
        r = h * 0.11; cx0, cy0 = w * 0.16, h * 0.17
        p.ell([cx0 - r, cy0 - r, cx0 + r, cy0 + r], (255, 255, 255), ol=None)
        p.ell([cx0 - r + r * 0.45, cy0 - r, cx0 + r + r * 0.45, cy0 + r], (30, 150, 200), ol=None)
        for k in range(5): p.ell([w * 0.28 + k * w * 0.07 - 3, h * 0.12 - 3, w * 0.28 + k * w * 0.07 + 3, h * 0.12 + 3], (255, 255, 255), ol=None)
    p.rect([2, 2, w - 2, h - 2], None, lw=3)
    return p.img()


@functools.lru_cache(maxsize=32)
def chess_clock(w=420, left='7:30', right='PM', press='l'):
    """Two-faced tournament clock with text on each face; `press` = which button is down."""
    h = int(w * 0.62); p = Pen(w, h)
    for side, bx in (('l', 0.25), ('r', 0.75)):
        top = h * (0.08 if side != press else 0.13)
        p.rect([w * bx - w * 0.06, top, w * bx + w * 0.06, top + h * 0.1], (196, 62, 52) if side == press else (90, 92, 104), lw=3, r=6)
    p.rect([w * 0.03, h * 0.2, w * 0.97, h * 0.96], (92, 64, 44), lw=4, r=18)
    for txt, bx in ((left, 0.27), (right, 0.73)):
        p.rect([w * bx - w * 0.2, h * 0.36, w * bx + w * 0.2, h * 0.8], (236, 240, 230), lw=3.5, r=10)
        size = int(h * 0.24) if len(txt) <= 5 else int(h * 0.17)
        p.text(txt, w * bx, h * 0.58, size, INK)
    return p.img()


@functools.lru_cache(maxsize=8)
def balloon(col=(196, 62, 52), w=90):
    h = int(w * 2.2); p = Pen(w, h)
    p.line([(w / 2, w * 1.15), (w / 2 - 8, h * 0.75), (w / 2 + 6, h - 4)], INK, 2.5)
    p.ell([4, 4, w - 4, w * 1.18], col, lw=3.5)
    p.ell([w * 0.24, w * 0.2, w * 0.4, w * 0.42], (255, 255, 255, 150), ol=None)
    p.poly([(w / 2 - 7, w * 1.2), (w / 2 + 7, w * 1.2), (w / 2, w * 1.1)], col, lw=2.5)
    return p.img()


@functools.lru_cache(maxsize=4)
def cake(w=220):
    h = int(w * 0.9); p = Pen(w, h)
    p.rect([w * 0.1, h * 0.45, w * 0.9, h * 0.94], (246, 214, 222), lw=4, r=12)
    p.rect([w * 0.1, h * 0.45, w * 0.9, h * 0.6], (250, 248, 240), lw=4, r=12)
    for k in range(3):
        x = w * (0.3 + k * 0.2); p.rect([x - 6, h * 0.22, x + 6, h * 0.46], (90, 130, 190), lw=2.5)
        p.ell([x - 8, h * 0.08, x + 8, h * 0.22], (250, 190, 60), ol=(200, 120, 40), lw=2)
    return p.img()


@functools.lru_cache(maxsize=4)
def lakeside_world(width=1500, seed=6):
    """Alpine lake town (Geneva-like): sky, snowy ridges, a blue lake band, a waterfront of pale villas. Cached.
    The lake spans y 980-1180; draw a fountain jet or boats on it per frame."""
    c = sky(width, H, (150, 196, 228), (228, 238, 242)).copy(); r = _rng(seed)
    for i in range(4):
        cw = int(r.integers(200, 300)); c.alpha_composite(cloud(cw, i + seed), (int(width * (i + 0.3) / 4), int(r.integers(270, 420))))
    c.alpha_composite(hills(width, 520, seed), (0, 520))
    p = Pen(width, 460)
    p.rect([-10, 0, width + 10, 200], (86, 150, 196), ol=None)
    for k in range(9):
        yy = 30 + k * 20; p.line([(r.uniform(0, width), yy), (r.uniform(0, width), yy)], (140, 190, 222), 3)
    p.rect([-10, 196, width + 10, 214], (200, 194, 182), lw=3)
    x = -20
    while x < width:
        bw = int(r.integers(170, 250)); bh = int(r.integers(140, 230)); col = WALLS[int(r.integers(0, len(WALLS)))]
        p.rect([x, 214 + 230 - bh, x + bw, 470], col, lw=3)
        p.poly([(x - 8, 214 + 230 - bh), (x + bw / 2, 214 + 230 - bh - 50), (x + bw + 8, 214 + 230 - bh)], (176, 92, 70), lw=3)
        for wy in range(214 + 230 - bh + 24, 430, 50):
            for wx in range(x + 22, x + bw - 34, 46): p.rect([wx, wy, wx + 22, wy + 30], (206, 222, 232), lw=2)
        x += bw + int(r.integers(10, 40))
    c.alpha_composite(p.img(), (0, 980))
    c.alpha_composite(road(width, H - 1440), (0, 1440))
    return c


@functools.lru_cache(maxsize=4)
def skyline(width=1500, height=640, seed=8):
    """Generic modern skyline of glass towers (no real landmark)."""
    r = _rng(seed); p = Pen(width, height); x = -20
    while x < width:
        bw = int(r.integers(90, 170)); bh = int(r.integers(240, height)); col = (186 + int(r.integers(-10, 10)), 206, 220)
        p.rect([x, height - bh, x + bw, height + 10], col, ol=(120, 140, 156), lw=3)
        if r.random() < 0.4: p.poly([(x, height - bh), (x + bw / 2, height - bh - 40), (x + bw, height - bh)], col, ol=(120, 140, 156), lw=3)
        for wy in range(height - bh + 20, height - 20, 34): p.line([(x + 10, wy), (x + bw - 10, wy)], (150, 176, 196), 2)
        x += bw + int(r.integers(-10, 20))
    return p.img()


@functools.lru_cache(maxsize=4)
def hall(night=False, width=1080):
    """Indoor match hall: panelled wall, a big window (lake and mountains by day, dark blue by night), a wooden table front
    whose top edge is at y 1130. Put chess_board() on it at top y ~ 1130 - depth."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    wall = (232, 222, 204) if not night else (120, 112, 120)
    p.rect([-10, 230, width + 10, 1500], wall, ol=None)
    for x in range(40, width, 250): p.rect([x, 900, x + 210, 1100], tuple(max(0, v - 18) for v in wall), lw=3, r=6)
    wx0, wx1, wy0, wy1 = 170, width - 170, 330, 820
    p.rect([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], (150, 112, 80), lw=4, r=8)
    if night:
        p.rect([wx0, wy0, wx1, wy1], (28, 40, 78), lw=3)
        rr = _rng(3)
        for _ in range(26): sx, sy = rr.uniform(wx0 + 10, wx1 - 10), rr.uniform(wy0 + 10, wy0 + 300); p.ell([sx - 3, sy - 3, sx + 3, sy + 3], (250, 246, 220), ol=None)
        p.ell([wx1 - 170, wy0 + 50, wx1 - 90, wy0 + 130], (250, 244, 214), ol=None)
        p.poly([(wx0, wy1 - 120), (wx0 + 200, wy1 - 260), (wx0 + 380, wy1 - 140), (wx0 + 560, wy1 - 280), (wx1, wy1 - 150), (wx1, wy1), (wx0, wy1)], (44, 54, 92), ol=None)
    else:
        p.rect([wx0, wy0, wx1, wy1], (170, 208, 232), lw=3)
        p.poly([(wx0, wy1 - 150), (wx0 + 200, wy1 - 330), (wx0 + 380, wy1 - 170), (wx0 + 560, wy1 - 340), (wx1, wy1 - 180), (wx1, wy1 - 90), (wx0, wy1 - 90)], (196, 210, 222), lw=3)
        for px, py in ((wx0 + 200, wy1 - 330), (wx0 + 560, wy1 - 340)): p.poly([(px, py), (px + 40, py + 46), (px - 40, py + 46)], (252, 252, 252), ol=None)
        p.rect([wx0, wy1 - 90, wx1, wy1], (86, 150, 196), ol=None)
    p.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], (150, 112, 80), 10)
    p.rect([-10, 1500, width + 10, H + 10], (150, 108, 76) if not night else (90, 66, 50), ol=None)
    p.rect([60, 1130, width - 60, 1180], (126, 84, 54), lw=4, r=6)
    p.rect([90, 1176, width - 90, 1500], (104, 68, 44), lw=4)
    p.rect([130, 1210, width - 130, 1470], (116, 78, 52), lw=3, r=8)
    c.alpha_composite(p.img())
    return c


# ---------------------------------------------------------------- more props (10 Dec 2026, Nobel Prize reel)
def dynamite(w=260, fuse=1.0, t=0.0, spark=True):
    """Three red sticks taped together with a fuse. fuse = share of the fuse left (0..1); a spark burns at its tip."""
    h = int(w * 1.25); p = Pen(w, h)
    sw = w * 0.26; top = h * 0.34
    for k, dx in enumerate((-1, 0, 1)):
        x = w / 2 + dx * sw * 0.95 - sw / 2
        p.rect([x, top + (6 if k != 1 else 0), x + sw, h - 6], (204, 52, 44), lw=4, r=sw * 0.18)
        p.rect([x + sw * 0.18, top + 18, x + sw * 0.38, h - 24], (230, 110, 96), ol=None, r=6)
    for yy in (0.52, 0.8):
        p.rect([w / 2 - sw * 1.55, h * yy, w / 2 + sw * 1.55, h * yy + h * 0.07], (60, 52, 46), lw=3, r=4)
    L = fuse
    pts = [(w / 2, top), (w / 2 + w * 0.06, top - h * 0.1), (w / 2 - w * 0.02, top - h * 0.2), (w / 2 + w * 0.08, top - h * 0.3)]
    n = max(1, int(round(L * (len(pts) - 1) * 10)))
    seg = []
    for i in range(n + 1):
        u = i / 10.0; j = min(int(u), len(pts) - 2); f = u - j
        seg.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f))
    p.line(seg, (90, 80, 70), 6)
    if spark and L > 0.02:
        sx, sy = seg[-1]
        for k in range(8):
            a = k * math.pi / 4 + t * 9; r = w * (0.05 + 0.03 * math.sin(t * 23 + k))
            p.line([(sx, sy), (sx + r * math.cos(a), sy + r * math.sin(a))], (255, 200, 60), 4)
        p.ell([sx - w * 0.03, sy - w * 0.03, sx + w * 0.03, sy + w * 0.03], (255, 240, 170), ol=None)
    return p.img()


@functools.lru_cache(maxsize=32)
def medal(w=260, label='', ribbon=(40, 70, 150), glow=0.0, metal='gold'):
    """Prize medal on a V ribbon, with an optional label on the face. metal: gold | silver | bronze (11 Dec 2026).
    Generic (no real medal design)."""
    if metal != 'gold':
        im = medal(w, '', ribbon, glow, 'gold'); a = np.array(im).astype(np.float32)
        tint = {'silver': (196, 200, 210), 'bronze': (196, 124, 72)}[metal]
        face = (a[..., 0] > 150) & (a[..., 1] > 100) & (a[..., 2] < 140) & (a[..., 3] > 0)
        lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]) / 200.0
        for ch in range(3): a[..., ch] = np.where(face, np.clip(tint[ch] * lum, 0, 255), a[..., ch])
        im = Image.fromarray(a.astype(np.uint8), 'RGBA')
        if label:
            t = text_img(label, 'anton', int(w * 0.16), (60, 50, 40)); h = int(w * 1.45)
            im.alpha_composite(t, (int(w / 2 - t.width / 2), int(h * 0.66 - t.height / 2)))
        return im
    h = int(w * 1.45); p = Pen(w, h)
    p.poly([(w * 0.22, 0), (w * 0.44, 0), (w * 0.6, h * 0.42), (w * 0.4, h * 0.46)], ribbon, lw=3)
    p.poly([(w * 0.78, 0), (w * 0.56, 0), (w * 0.4, h * 0.42), (w * 0.6, h * 0.46)], tuple(min(255, v + 40) for v in ribbon), lw=3)
    cy = h * 0.66; r = w * 0.4
    if glow: p.ell([w / 2 - r * 1.25, cy - r * 1.25, w / 2 + r * 1.25, cy + r * 1.25], (255, 236, 150, int(110 * glow)), ol=None)
    p.ell([w / 2 - r, cy - r, w / 2 + r, cy + r], (232, 184, 64), lw=4)
    p.ell([w / 2 - r * 0.8, cy - r * 0.8, w / 2 + r * 0.8, cy + r * 0.8], (246, 206, 96), (190, 140, 40), 3)
    for k in range(9):  # laurel dots
        a = math.pi * (0.62 + 0.76 * k / 8)
        for sgn in (-1, 1):
            x = w / 2 + sgn * r * 0.66 * math.cos(a) * -1; y = cy + r * 0.66 * math.sin(a)
            p.ell([x - 5, y - 8, x + 5, y + 8], (190, 140, 40), ol=None)
    if label: p.text(label, w / 2, cy, int(w * 0.13), (90, 60, 20))
    return p.img()


@functools.lru_cache(maxsize=16)
def newspaper(w=760, mast='LE JOURNAL', head=('LE MARCHAND DE', 'LA MORT EST MORT'), date='1888', col=(244, 238, 222)):
    """A broadsheet front page: masthead, big headline, grey columns."""
    h = int(w * 1.05); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], col, lw=4, r=6)
    p.text(mast, w / 2, h * 0.08, int(w * 0.075), INK)
    p.line([(w * 0.05, h * 0.135), (w * 0.95, h * 0.135)], INK, 3); p.line([(w * 0.05, h * 0.15), (w * 0.95, h * 0.15)], INK, 1.5)
    p.text(date, w * 0.12, h * 0.175, int(w * 0.03), INK)
    im = p.img()
    for k, l in enumerate(head):
        t_ = text_img(l, 'anton', int(w * 0.105), INK)
        sc = min(1.0, w * 0.9 / t_.width)
        if sc < 1: t_ = t_.resize((int(t_.width * sc), int(t_.height * sc)), Image.LANCZOS)
        im.alpha_composite(t_, (int(w / 2 - t_.width / 2), int(h * 0.2 + k * w * 0.125)))
    p2 = Pen(w, h)
    y0 = h * 0.2 + len(head) * w * 0.125 + 20
    for cx in range(3):
        x0 = w * 0.06 + cx * w * 0.3
        for k in range(int((h * 0.94 - y0) / 22)):
            ww = w * 0.26 * (0.7 if k % 5 == 4 else 1)
            p2.line([(x0, y0 + k * 22), (x0 + ww, y0 + k * 22)], (170, 162, 150), 5)
    im.alpha_composite(p2.img())
    return im


@functools.lru_cache(maxsize=8)
def factory(w=220, col=(196, 120, 84)):
    """Small brick factory with a saw-tooth roof and a chimney (add smoke yourself)."""
    h = int(w * 0.9); p = Pen(w, h)
    p.rect([w * 0.7, h * 0.05, w * 0.84, h * 0.6], (150, 90, 70), lw=3)
    pts = [(4, h * 0.45)]
    for k in range(3): pts += [(4 + k * w * 0.22, h * 0.3), (4 + (k + 1) * w * 0.22, h * 0.45)]
    pts += [(w - 4, h * 0.45), (w - 4, h - 4), (4, h - 4)]
    p.poly(pts, col, lw=3)
    for k in range(3): p.rect([w * 0.1 + k * w * 0.28, h * 0.6, w * 0.26 + k * w * 0.28, h * 0.78], (250, 226, 150), lw=3)
    return p.img()


def smoke(c, x, y, t, n=4, size=40, col=(200, 196, 190)):
    for k in range(n):
        u = (t * 0.6 + k / n) % 1.0
        r = size * (0.5 + u)
        overlay(c, lambda d, lay, u=u, r=r: d.ellipse([x + 30 * u - r, y - 160 * u - r, x + 30 * u + r, y - 160 * u + r], fill=col + (int(170 * (1 - u)),)))


def magnifier(w=260):
    h = w; p = Pen(w, h); r = w * 0.32
    p.line([(w * 0.62, h * 0.62), (w * 0.95, h * 0.95)], (90, 60, 40), 22)
    p.ell([w * 0.34 - r, h * 0.34 - r, w * 0.34 + r, h * 0.34 + r], (210, 230, 240, 120), INK, 8)
    return p.img()


def stage(width=1080, curtain=(150, 30, 44), floor=(120, 84, 60), spot=0.0):
    """A ceremony stage: curtains, a dark back wall, a wooden floor from y 1180, optional spotlight cone (0..1)."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    p.rect([-10, 230, width + 10, 1200], (30, 34, 58), ol=None)
    for k in range(9):
        x = k * width / 8; p.rect([x - 40, 230, x + 40, 1200], (36, 40, 66), ol=None)
    p.rect([-10, 1180, width + 10, H + 10], floor, ol=None)
    for k in range(8): p.line([(0, 1180 + k * 70), (width, 1180 + k * 70)], tuple(max(0, v - 20) for v in floor), 3)
    for side in (0, 1):
        x0 = 0 if side == 0 else width - 170
        p.rect([x0, 230, x0 + 170, 1260], curtain, ol=None)
        for k in range(4): p.line([(x0 + 20 + k * 40, 240), (x0 + 30 + k * 40, 1250)], tuple(max(0, v - 40) for v in curtain), 6)
    p.rect([-10, 230, width + 10, 300], curtain, ol=None)
    c.alpha_composite(p.img())
    if spot:
        overlay(c, lambda d, lay: d.polygon([(width / 2 - 70, 230), (width / 2 + 70, 230), (width / 2 + 330, 1300), (width / 2 - 330, 1300)], fill=(255, 244, 200, int(70 * spot))))
    return c


# ---------------------------------------------------------------- more props (11 Dec 2026, Sindarov reel)
@functools.lru_cache(maxsize=4)
def beach_world(width=1500, seed=11):
    """Goa-like beach: warm sky, sea band (y 900-1120), sand below, palm trees and a beach shack. Cached."""
    c = sky(width, H, (120, 190, 230), (250, 226, 190)).copy(); r = _rng(seed)
    for i in range(4): c.alpha_composite(cloud(220, i + seed), (int(80 + i * 360), int(300 + (i % 2) * 110)))
    p = Pen(width, H)
    p.ell([width - 380, 520, width - 220, 680], (255, 214, 120), ol=None)
    p.rect([-10, 900, width + 10, 1120], (40, 140, 186), ol=None)
    for k in range(14):
        y = 930 + k * 14; x = (k * 157) % width; p.line([(x, y), (x + 120, y)], (150, 210, 236), 3)
    p.poly([(-10, 1120), (width + 10, 1100), (width + 10, H + 10), (-10, H + 10)], (238, 210, 160), ol=None)
    p.poly([(-10, 1120), (width + 10, 1100), (width + 10, 1135), (-10, 1150)], (250, 250, 246), ol=None)
    for x, hgt, lean in ((120, 620, 0.10), (380, 520, -0.06), (1180, 600, -0.10), (1400, 500, 0.07)):
        base = 1200 + (x % 3) * 20; top = (x + lean * hgt, base - hgt)
        p.poly([(x - 16, base), (x + 16, base), (top[0] + 9, top[1]), (top[0] - 9, top[1])], (140, 100, 64), lw=3)
        for a in range(7):
            ang = math.pi * (1.05 + a * 0.15); L = 170
            p.poly([top, (top[0] + L * math.cos(ang) * 0.6, top[1] + L * math.sin(ang) * 0.35 - 30),
                    (top[0] + L * math.cos(ang), top[1] + L * math.sin(ang) * 0.5 + 40)], (60, 150, 80), lw=3)
        p.ell([top[0] - 22, top[1] - 6, top[0] + 6, top[1] + 22], (120, 84, 50), ol=None)
    p.rect([640, 1010, 900, 1180], (200, 150, 96), lw=3)
    p.poly([(610, 1020), (770, 930), (930, 1020)], (176, 120, 70), lw=3)
    p.rect([660, 1040, 880, 1080], (250, 230, 200), lw=2, r=6)
    c.alpha_composite(p.img())
    return c


def trophy(w=240, col=(232, 184, 64), label=''):
    """Generic cup trophy on a plinth, optional label on the plinth."""
    h = int(w * 1.3); p = Pen(w, h)
    p.rect([w * 0.2, h * 0.82, w * 0.8, h * 0.98], (60, 46, 36), lw=3, r=6)
    p.rect([w * 0.38, h * 0.62, w * 0.62, h * 0.84], col, lw=3)
    p.poly([(w * 0.12, h * 0.06), (w * 0.88, h * 0.06), (w * 0.74, h * 0.48), (w * 0.5, h * 0.64), (w * 0.26, h * 0.48)], col, lw=4)
    p.arc([w * -0.06, h * 0.1, w * 0.3, h * 0.4], 90, 270, (12, 12, 16), 6)
    p.arc([w * 0.7, h * 0.1, w * 1.06, h * 0.4], 270, 90, (12, 12, 16), 6)
    p.poly([(w * 0.2, h * 0.1), (w * 0.34, h * 0.1), (w * 0.3, h * 0.42)], (255, 236, 170), ol=None)
    if label: p.text(label, w / 2, h * 0.9, int(w * 0.09), (240, 220, 160))
    return p.img()


# ---------------------------------------------------------------- more props (11 Dec 2026 7 PM, SpiceJet / airlines reel)
@functools.lru_cache(maxsize=8)
def jet(w=520, body=(246, 246, 250), tail=(200, 52, 48), stripe=None, grey=False):
    """Side view of a generic airliner facing right (no airline marks): body, coloured tail, engine, windows.
    grey=True draws it faded and dusty (a grounded plane)."""
    h = int(w * 0.40); p = Pen(w, h)
    if grey: body, tail = (200, 198, 192), (150, 146, 140)
    wing = (190, 196, 206) if not grey else (170, 168, 162)
    p.poly([(w * 0.08, h * 0.52), (w * 0.02, h * 0.06), (w * 0.14, h * 0.06), (w * 0.26, h * 0.46)], tail, lw=3)      # fin
    p.poly([(w * 0.40, h * 0.56), (w * 0.60, h * 0.30), (w * 0.67, h * 0.30), (w * 0.58, h * 0.58)], wing, lw=3)    # far wing
    p.rect([w * 0.04, h * 0.44, w * 0.96, h * 0.72], body, lw=3, r=int(h * 0.14))                                  # fuselage
    p.poly([(w * 0.86, h * 0.44), (w * 0.99, h * 0.56), (w * 0.86, h * 0.72)], body, lw=3)                          # nose
    if stripe: p.rect([w * 0.06, h * 0.62, w * 0.94, h * 0.66], stripe, ol=None)
    for k in range(10): p.ell([w * (0.24 + k * 0.057), h * 0.50, w * (0.26 + k * 0.057), h * 0.56], (110, 150, 186) if not grey else (130, 130, 130), ol=None)
    p.poly([(w * 0.84, h * 0.47), (w * 0.92, h * 0.49), (w * 0.91, h * 0.54), (w * 0.84, h * 0.54)], (60, 80, 110), lw=2)  # cockpit
    p.poly([(w * 0.38, h * 0.64), (w * 0.56, h * 0.92), (w * 0.64, h * 0.92), (w * 0.58, h * 0.64)], wing, lw=3)    # near wing
    p.rect([w * 0.44, h * 0.74, w * 0.58, h * 0.86], (160, 166, 176) if not grey else (150, 148, 144), lw=3, r=int(h * 0.05))  # engine
    for x in (0.30, 0.78):
        p.line([(w * x, h * 0.72), (w * x, h * 0.92)], INK, 3); p.ell([w * x - 9, h * 0.90, w * x + 9, h * 0.99], (40, 40, 44), lw=2)
    return p.img()


@functools.lru_cache(maxsize=4)
def airport_world(width=1500, seed=13):
    """Airport apron: sky, clouds, terminal with a control tower and big windows, tarmac with markings. Ground y = 1300."""
    c = sky(width, H).copy(); r = _rng(seed)
    for i in range(4): c.alpha_composite(cloud(int(r.integers(200, 300)), i + seed), (int(i * width / 4 + r.integers(0, 120)), int(r.integers(280, 460))))
    p = Pen(width, H)
    p.rect([width * 0.70, 520, width * 0.70 + 70, 1000], (226, 222, 214), lw=4)                     # control tower
    p.poly([(width * 0.70 - 40, 520), (width * 0.70 + 110, 520), (width * 0.70 + 90, 440), (width * 0.70 - 20, 440)], (120, 170, 200), lw=4)
    p.rect([width * 0.70 - 50, 500, width * 0.70 + 120, 524], (90, 96, 110), lw=3)
    p.rect([-10, 760, width + 10, 1010], (232, 228, 218), lw=4)                                      # terminal
    p.poly([(-10, 760), (width + 10, 760), (width + 10, 720), (-10, 700)], (196, 200, 208), lw=4)
    for x in range(30, width, 120): p.rect([x, 800, x + 96, 960], (150, 196, 222), ol=(110, 130, 150), lw=3)
    p.rect([width * 0.30, 712, width * 0.30 + 360, 760], NAVY, ol=None, r=8)
    p.rect([-10, 1010, width + 10, H], (150, 150, 156), ol=None)                                     # tarmac
    p.rect([-10, 1010, width + 10, 1030], (120, 120, 128), ol=None)
    for x in range(-40, width, 260): p.rect([x, 1420, x + 150, 1436], (244, 214, 90), ol=None)
    p.line([(-10, 1300), (width + 10, 1300)], (236, 236, 236), 4)
    c.alpha_composite(p.img())
    t = ptext('AIRPORT', 36, (255, 255, 255)); c.alpha_composite(t, (int(width * 0.30 + 180 - t.width / 2), int(736 - t.height / 2)))
    return c


def dep_board(rows, shown=99, w=820, title='DEPARTURES'):
    """Airport departures board: rows of (city, status, colour) shown one by one (first `shown`)."""
    return _dep_board(tuple(rows), int(shown), w, title)


@functools.lru_cache(maxsize=64)
def _dep_board(rows, shown, w, title):
    rh = 78; h = 110 + rh * len(rows) + 20; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (22, 24, 32), ol=(12, 12, 16), lw=5, r=18)
    p.text(title, w / 2, 56, 40, GOLD)
    for i, (city, status, col) in enumerate(rows):
        y = 110 + i * rh
        p.rect([24, y, w - 24, y + rh - 12], (36, 40, 52), ol=None, r=8)
        p.text(city, 30 + (w * 0.42) / 2, y + (rh - 12) / 2, 32, (236, 236, 236))
        if i < shown: p.text(status, w * 0.72, y + (rh - 12) / 2, 32, col)
    return p.img()


# ---------------------------------------------------------------- more props (12 Dec 2026, India's gold reel)
@functools.lru_cache(maxsize=32)
def gold_bar(w=200, label='', shine=0.0):
    """A gold bar (trapezoid top + front face) with an optional stamped label; shine 0..1 moves a highlight across it."""
    h = int(w * 0.5); p = Pen(w, h)
    p.poly([(w * 0.03, h * 0.60), (w * 0.97, h * 0.60), (w * 0.97, h * 0.95), (w * 0.03, h * 0.95)], (206, 150, 44), lw=3.5)
    p.poly([(w * 0.17, h * 0.06), (w * 0.83, h * 0.06), (w * 0.97, h * 0.60), (w * 0.03, h * 0.60)], (244, 200, 86), lw=3.5)
    p.poly([(w * 0.24, h * 0.16), (w * 0.76, h * 0.16), (w * 0.84, h * 0.50), (w * 0.16, h * 0.50)], (250, 218, 120), ol=None)
    if label: p.text(label, w / 2, h * 0.33, int(h * 0.19), (150, 100, 28))
    if shine > 0:
        x = w * (-0.2 + 1.4 * shine)
        p.poly([(x, h * 0.08), (x + w * 0.10, h * 0.08), (x - w * 0.04, h * 0.92), (x - w * 0.14, h * 0.92)], (255, 250, 225, 110), ol=None)
    return p.img()


@functools.lru_cache(maxsize=16)
def gold_stack(rows=(3, 2, 1), bw=150, label='', shine=0.0):
    """A pyramid of gold bars, `rows` from the bottom up (e.g. (4, 3, 2, 1))."""
    bar = gold_bar(bw, label, shine); step = int(bar.height * 0.56); sp = int(bw * 0.9)
    w = sp * (rows[0] - 1) + bw + 4; h = bar.height + step * (len(rows) - 1) + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for k, n in enumerate(rows):
        x0 = (w - (sp * (n - 1) + bw)) / 2; y = h - bar.height - k * step - 2
        for i in range(n): im.alpha_composite(bar, (int(x0 + i * sp), int(y)))
    return im


@functools.lru_cache(maxsize=8)
def padlock(w=160, col=(90, 96, 110)):
    h = int(w * 1.2); p = Pen(w, h)
    p.arc([w * 0.2, h * 0.04, w * 0.8, h * 0.62], 180, 360, (70, 74, 84), lw=w * 0.11)
    p.line([(w * 0.2, h * 0.33), (w * 0.2, h * 0.48)], (70, 74, 84), w * 0.11); p.line([(w * 0.8, h * 0.33), (w * 0.8, h * 0.48)], (70, 74, 84), w * 0.11)
    p.rect([w * 0.06, h * 0.44, w * 0.94, h * 0.97], col, lw=4, r=int(w * 0.1))
    p.ell([w * 0.42, h * 0.60, w * 0.58, h * 0.74], (30, 30, 34), ol=None); p.rect([w * 0.46, h * 0.68, w * 0.54, h * 0.86], (30, 30, 34), ol=None)
    return p.img()


def search_phone(w=440, query='', results=(), shown=99, typed=1.0, start=1, title='TRENDING IN INDIA 2026'):
    """Generic phone with a search bar (query typed up to `typed` 0..1) and a ranked list of results (first `shown`).
    results = ((text, highlight_bool), ...). No real search-engine logo."""
    return _search_phone(w, query[:int(round(len(query) * clamp(typed)))], tuple(results), int(shown), int(start), title)


@functools.lru_cache(maxsize=128)
def _search_phone(w, query, results, shown, start=1, title='TRENDING IN INDIA 2026'):
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (250, 248, 244), ol=None, r=int(w * 0.07))
    p.rect([w * 0.10, h * 0.09, w * 0.90, h * 0.15], (255, 255, 255), ol=(190, 186, 180), lw=3, r=int(h * 0.03))
    p.ell([w * 0.14, h * 0.105, w * 0.20, h * 0.135], None, (120, 120, 126), 3); p.line([(w * 0.195, h * 0.132), (w * 0.22, h * 0.145)], (120, 120, 126), 3)
    if query:
        t = ptext(query, int(w * 0.062) * S, INK); p.im.alpha_composite(t, (int(w * 0.25 * S), int(h * 0.12 * S - t.height / 2)))
    p.text(title, w / 2, h * 0.20, int(w * 0.05), (120, 110, 100))
    y = h * 0.24
    for i, (txt, hi) in enumerate(results[:shown]):
        rh = h * 0.085
        p.rect([w * 0.10, y, w * 0.90, y + rh], GOLD if hi else (255, 255, 255), ol=(200, 196, 188), lw=2, r=int(w * 0.03))
        p.text(str(i + start), w * 0.17, y + rh / 2, int(w * 0.06), INK)
        t = ptext(txt, int(w * 0.058) * S, INK); p.im.alpha_composite(t, (int(w * 0.25 * S), int((y + rh / 2) * S - t.height / 2)))
        y += rh + h * 0.02
    return p.img()


@functools.lru_cache(maxsize=4)
def city_world(width=1500, seed=21, label='BANK OF ENGLAND'):
    """A city square: sky, clouds, glass towers behind, a big columned bank in front, road. Ground y = GROUND."""
    c = sky(width, H, (176, 196, 214), (232, 236, 238)).copy(); r = _rng(seed)
    for i in range(4): c.alpha_composite(cloud(int(r.integers(200, 300)), i + seed), (int(i * width / 4 + r.integers(0, 120)), int(r.integers(280, 460))))
    sk = skyline(width, 620, seed); c.alpha_composite(sk, (0, GROUND - 620))
    b = bank(label, 900, (232, 226, 210)); c.alpha_composite(b, (int(width / 2 - 450), GROUND - b.height + 6))
    c.alpha_composite(road(width, H - GROUND), (0, GROUND))
    return c


# ---------------------------------------------------------------- more props (12 Dec 2026, "67" meme reel)
@functools.lru_cache(maxsize=256)
def gesture_kid(h=300, shirt=(222, 108, 58), skin=0, phase=0.0, shout=False, hair=(40, 32, 30), cap=None):
    """A young person doing the "6-7" hand move: forearms out, palms up, hands going up and down alternately.
    phase -1..1 (pass round(math.sin(t * 9), 1) for the bounce). shout=True opens the mouth. cap = colour for a cap."""
    w = int(h * 0.8); p = Pen(w, h); s = h / 300; sk = SKIN[skin % len(SKIN)]; cx = w / 2
    def R(x0, y0, x1, y1, f, r=0, lw=3): p.rect([cx + x0 * s, y0 * s, cx + x1 * s, y1 * s], f, lw=lw, r=r)
    R(-34, 116, 34, 196, shirt, 12)
    R(-28, 192, -4, 286, (60, 74, 110), 4); R(4, 192, 28, 286, (60, 74, 110), 4)
    R(-34, 282, -2, 294, (240, 240, 240), 4); R(2, 282, 34, 294, (240, 240, 240), 4)
    for sd in (-1, 1):
        dy = 26 * phase * sd
        sh = (cx + sd * 34 * s, 128 * s); el = (cx + sd * 54 * s, 190 * s); hd = (cx + sd * 96 * s, (170 + dy) * s)
        p.line([sh, el, hd], INK, 22 * s); p.line([sh, el, hd], shirt, 15 * s)
        p.ell([hd[0] - 20 * s, hd[1] - 9 * s, hd[0] + 20 * s, hd[1] + 7 * s], sk, lw=2.5)
    R(-9, 96, 9, 122, sk, 0, lw=0)
    p.ell([cx - 30 * s, 38 * s, cx + 30 * s, 104 * s], sk, lw=3)
    p.d.chord([(cx - 32 * s) * S, (34 * s) * S, (cx + 32 * s) * S, (92 * s) * S], 180, 360, fill=_c(hair))
    if cap:
        p.d.chord([(cx - 33 * s) * S, (30 * s) * S, (cx + 33 * s) * S, (88 * s) * S], 180, 360, fill=_c(cap))
        p.rect([cx - 4 * s, 54 * s, cx + 48 * s, 62 * s], cap, lw=2, r=3)
    for ex in (-11, 11): p.ell([cx + (ex - 3) * s, 66 * s, cx + (ex + 3) * s, 73 * s], INK, ol=None)
    if shout: p.ell([cx - 9 * s, 78 * s, cx + 9 * s, 96 * s], (90, 30, 30), lw=2.5)
    else: p.arc([cx - 11 * s, 74 * s, cx + 11 * s, 92 * s], 20, 160, INK, 2.5)
    return p.img()


@functools.lru_cache(maxsize=8)
def basketball(w=120):
    p = Pen(w, w); p.ell([3, 3, w - 3, w - 3], (226, 120, 40), lw=4)
    p.line([(w / 2, 4), (w / 2, w - 4)], INK, 3); p.line([(4, w / 2), (w - 4, w / 2)], INK, 3)
    p.arc([-w * 0.25, w * 0.1, w * 0.38, w * 0.9], 300, 60, INK, 3); p.arc([w * 0.62, w * 0.1, w * 1.25, w * 0.9], 120, 240, INK, 3)
    return p.img()


@functools.lru_cache(maxsize=4)
def court_world(width=1500, seed=31):
    """An indoor basketball gym: bleachers with a crowd, a hoop on the right, a wooden floor (people stand at GROUND)."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H); r = _rng(seed)
    p.rect([-10, 230, width + 10, 1180], (196, 204, 214), ol=None)
    for x in range(0, width, 120): p.line([(x, 230), (x, 640)], (180, 188, 200), 3)
    p.rect([-10, 230, width + 10, 300], (60, 70, 96), ol=None)
    for k in range(6):
        y = 640 + k * 90; p.rect([-10, y, width + 10, y + 90], (150 - k * 6, 112 - k * 4, 84 - k * 3), ol=(110, 80, 60), lw=3)
        x = 20 + int(r.integers(0, 50))
        while x < width:
            col = SIGNS[int(r.integers(0, len(SIGNS)))]; sk = SKIN[int(r.integers(0, 3))]
            p.rect([x, y + 30, x + 44, y + 88], col, lw=2, r=10); p.ell([x + 8, y + 2, x + 36, y + 32], sk, lw=2)
            x += 58 + int(r.integers(0, 30))
    p.rect([-10, 1180, width + 10, H + 10], (214, 164, 104), ol=None)
    for k in range(10): p.line([(0, 1180 + k * 60), (width, 1180 + k * 60)], (196, 146, 90), 3)
    p.arc([width * 0.18, 1220, width * 0.82, 1640], 180, 360, (255, 255, 255), 6)
    hx = width - 230
    p.rect([hx + 120, 480, hx + 150, 1360], (90, 96, 110), lw=3)
    p.rect([hx - 60, 420, hx + 140, 560], (250, 250, 252), lw=5, r=6); p.rect([hx - 10, 470, hx + 60, 530], None, (196, 62, 52), 4)
    p.ell([hx - 60, 548, hx + 40, 578], None, (226, 96, 40), 6)
    for k in range(6): p.line([(hx - 56 + k * 18, 566), (hx - 46 + k * 14, 640)], (250, 250, 250), 2)
    c.alpha_composite(p.img())
    return c


@functools.lru_cache(maxsize=8)
def classroom(board=('6-7',), width=1080, board_col=(46, 84, 64)):
    """A school classroom: wall, a chalkboard with `board` lines (chalk text), a teacher's desk; floor from y 1200."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    p.rect([-10, 230, width + 10, 1220], (236, 226, 196), ol=None)
    p.rect([-10, 1000, width + 10, 1220], (214, 200, 168), ol=None)
    p.rect([-10, 1200, width + 10, H + 10], (170, 128, 92), ol=None)
    for k in range(8): p.line([(0, 1200 + k * 60), (width, 1200 + k * 60)], (150, 110, 78), 3)
    p.rect([110, 330, width - 110, 760], board_col, ol=(120, 84, 56), lw=14, r=6)
    p.rect([140, 760, width - 140, 780], (150, 110, 78), lw=3)
    for k, l in enumerate(board):
        p.text(l, width / 2, 450 + k * 120 - (len(board) - 1) * 60 + 90, 76 if len(l) < 14 else 56, (244, 244, 236))
    p.ell([width - 200, 250, width - 120, 330], (250, 250, 246), lw=4); p.line([(width - 160, 290), (width - 160, 262)], INK, 4); p.line([(width - 160, 290), (width - 140, 300)], INK, 4)
    c.alpha_composite(p.img())
    return c


@functools.lru_cache(maxsize=8)
def school_desk(w=260):
    h = int(w * 0.6); p = Pen(w, h)
    p.rect([6, 6, w - 6, h * 0.28], (196, 150, 100), lw=4, r=6)
    p.rect([20, h * 0.28, 34, h - 4], (100, 104, 114), lw=3); p.rect([w - 34, h * 0.28, w - 20, h - 4], (100, 104, 114), lw=3)
    return p.img()


@functools.lru_cache(maxsize=16)
def dict_book(w=640, word='6-7', sub='WORD OF THE YEAR 2025', glow=0.0):
    """An open dictionary with a headword and a gold label (generic, no publisher logo)."""
    h = int(w * 0.62); p = Pen(w, h)
    p.poly([(10, 40), (w / 2, 70), (w - 10, 40), (w - 10, h - 10), (w / 2, h - 30), (10, h - 10)], (110, 40, 40), lw=4)
    p.poly([(26, 30), (w / 2, 56), (w / 2, h - 44), (26, h - 24)], (252, 248, 236), lw=3)
    p.poly([(w / 2, 56), (w - 26, 30), (w - 26, h - 24), (w / 2, h - 44)], (252, 248, 236), lw=3)
    for k in range(7):
        y = 110 + k * 34; p.line([(56, y), (w / 2 - 40, y + 6)], (200, 194, 180), 3)
    t = text_img(word, 'anton', int(h * 0.36), INK); p.im.alpha_composite(t.resize((t.width * S, t.height * S)), (int((w * 0.75) * S - t.width * S / 2), int(h * 0.18 * S)))
    q = ptext(sub, int(w * 0.034) * S, (30, 24, 14)); bw = q.width / S + 30
    p.rect([w * 0.75 - bw / 2, h * 0.68, w * 0.75 + bw / 2, h * 0.68 + q.height / S + 10], GOLD, lw=3, r=12)
    p.im.alpha_composite(q, (int((w * 0.75) * S - q.width / 2), int((h * 0.68 + 5) * S)))
    return p.img()


@functools.lru_cache(maxsize=8)
def mic(w=60):
    h = int(w * 2.6); p = Pen(w, h)
    p.rect([w * 0.36, h * 0.36, w * 0.64, h - 4], (60, 60, 68), lw=3, r=6)
    p.ell([4, 4, w - 4, w - 4], (170, 174, 184), lw=4)
    for k in range(3): p.line([(w * 0.2, w * (0.3 + k * 0.2)), (w * 0.8, w * (0.3 + k * 0.2))], (120, 124, 134), 2)
    return p.img()


@functools.lru_cache(maxsize=8)
def music_note(w=80, col=(231, 184, 74)):
    p = Pen(w, int(w * 1.3)); p.ell([4, w * 0.8, w * 0.52, w * 1.25], col, lw=3)
    p.rect([w * 0.44, 8, w * 0.54, w * 1.02], col, lw=3); p.poly([(w * 0.5, 8), (w - 4, w * 0.28), (w - 4, w * 0.48), (w * 0.5, w * 0.28)], col, lw=3)
    return p.img()


def notes_float(c, x, y, t, n=4, w=70, spread=260):
    """Music notes drifting up from (x, y)."""
    for k in range(n):
        q = ((t * 0.5 + k / n) % 1.0)
        paste(c, music_note(w), x + math.sin(q * 6 + k) * spread * 0.3 + (k - n / 2) * spread / n, y - q * 360, alpha=math.sin(q * math.pi), rot=math.sin(q * 5 + k) * 15)


@functools.lru_cache(maxsize=8)
def height_ruler(h=760, label="6' 7\"", w=120):
    """A tall measuring tape with foot marks and a gold label at the top."""
    p = Pen(w, h); p.rect([w * 0.3, 4, w * 0.7, h - 4], (250, 220, 80), lw=4, r=6)
    for k in range(0, 80): 
        y = h - 4 - k * (h - 8) / 79; L = 0.4 if k % 12 == 0 else (0.25 if k % 6 == 0 else 0.15)
        p.line([(w * 0.3, y), (w * (0.3 + L), y)], INK, 3 if k % 12 == 0 else 2)
    return p.img()


@functools.lru_cache(maxsize=32)
def speech(s, w=560, size=40, tail='left'):
    """A white speech bubble with Poppins text (wraps to two lines on ' / ')."""
    lines = s.split(' / '); ims = [ptext(l, size * S, INK) for l in lines]
    bw = max(i.width for i in ims) / S + 60; bh = sum(i.height for i in ims) / S + 40
    p = Pen(bw + 10, bh + 50)
    p.rect([5, 5, bw + 5, bh + 5], (255, 255, 255), lw=4, r=26)
    tx = 50 if tail == 'left' else bw - 50
    p.poly([(tx - 18, bh + 2), (tx + 18, bh + 2), (tx - 6 if tail == 'left' else tx + 6, bh + 44)], (255, 255, 255), lw=4)
    p.rect([tx - 20, bh - 10, tx + 20, bh + 3], (255, 255, 255), ol=None)
    y = 25
    for i in ims: p.im.alpha_composite(i, (int(((bw + 10) / 2) * S - i.width / 2), int(y * S))); y += i.height / S
    return p.img()


@functools.lru_cache(maxsize=16)
def video_tile(w=150, seed=0, tag='#67'):
    """A small vertical short-video tile with a play icon and a tag (no app logo)."""
    h = int(w * 1.6); p = Pen(w, h); r = _rng(seed)
    col = SIGNS[int(r.integers(0, len(SIGNS)))]
    p.rect([3, 3, w - 3, h - 3], tuple(min(255, v + 60) for v in col), lw=3, r=14)
    p.ell([w * 0.32, h * 0.3, w * 0.68, h * 0.3 + w * 0.36], (255, 255, 255, 200), ol=None)
    p.poly([(w * 0.45, h * 0.3 + w * 0.1), (w * 0.45, h * 0.3 + w * 0.26), (w * 0.58, h * 0.3 + w * 0.18)], col, ol=None)
    p.text(tag, w / 2, h * 0.82, int(w * 0.16), (255, 255, 255))
    return p.img()


# ---------------------------------------------------------------- more props (13 Dec 2026, Kohli vs Sachin reel)
@functools.lru_cache(maxsize=8)
def stadium_world(width=1500, night=False, seed=41, screen=''):
    """A cricket stadium: floodlight towers, tiered stands with a crowd, a big screen (optional text),
    boundary boards, a striped outfield and a pitch with stumps. Players stand at GROUND (outfield). Cached."""
    r = _rng(seed)
    c = (sky(width, H, (22, 30, 60), (52, 62, 98)) if night else sky(width, H, (150, 196, 232), (226, 236, 240))).copy()
    if not night:
        for i in range(4): c.alpha_composite(cloud(220 + 30 * (i % 2), i + seed), (int(i * 380 + 60), 270 + (i % 2) * 90))
    p = Pen(width, H)
    # floodlight towers
    for tx in (int(width * 0.12), int(width * 0.88)):
        p.poly([(tx - 14, 1000), (tx + 14, 1000), (tx + 6, 420), (tx - 6, 420)], (120, 126, 140), lw=3)
        p.rect([tx - 70, 330, tx + 70, 430], (70, 76, 92), lw=4, r=6)
        for k in range(3):
            for m in range(4): p.ell([tx - 62 + m * 33, 340 + k * 31, tx - 38 + m * 33, 362 + k * 31], (255, 250, 220) if night else (236, 236, 228), lw=2)
    # roof canopy and stands
    p.poly([(-10, 640), (width + 10, 640), (width + 10, 600), (-10, 600)], (200, 204, 214) if not night else (90, 96, 116), lw=3)
    for k in range(6):
        y = 640 + k * 74
        p.rect([-10, y, width + 10, y + 74], tuple(int(v) for v in ((120 - k * 6, 130 - k * 6, 150 - k * 5) if not night else (52 - k * 3, 58 - k * 3, 80 - k * 3))), ol=(70, 74, 90), lw=2)
        x = 12 + int(r.integers(0, 40))
        while x < width:
            col = SIGNS[int(r.integers(0, len(SIGNS)))] if r.random() < 0.55 else (40, 90, 170)
            sk = SKIN[int(r.integers(0, 3))]
            p.rect([x, y + 30, x + 34, y + 72], col, lw=1.5, r=8); p.ell([x + 6, y + 6, x + 28, y + 30], sk, lw=1.5)
            x += 44 + int(r.integers(0, 22))
    # big screen
    sx = width // 2
    p.rect([sx - 230, 430, sx + 230, 600], (20, 22, 32), lw=5, r=8)
    if screen: p.text(screen, sx, 515, 54, GOLD)
    # boundary boards
    for k in range(0, width, 180):
        col = [(40, 90, 170), (230, 120, 40), (46, 124, 84), (196, 62, 52)][(k // 180) % 4]
        p.rect([k, 1084, k + 180, 1134], col, lw=3)
        p.rect([k + 30, 1100, k + 150, 1118], (255, 255, 255, 180), ol=None, r=6)
    # outfield
    for k in range(9):
        y = 1134 + k * 92
        a_, b_ = ((44, 98, 62), (52, 110, 70)) if night else ((86, 160, 76), (98, 172, 86))   # night grass is green too (fixed 18 Dec 2026)
        p.rect([-10, y, width + 10, y + 92], a_ if k % 2 == 0 else b_, ol=None)
    # pitch
    cx = width / 2
    p.poly([(cx - 70, 1180), (cx + 70, 1180), (cx + 150, H + 10), (cx - 150, H + 10)], (214, 190, 140), lw=3)
    for sy, sh in ((1180, 46), (1760, 80)):
        for dx in (-12, 0, 12):
            hw = 4 if sy < 1300 else 6
            p.rect([cx + dx * (1 if sy < 1300 else 1.6) - hw, sy - sh, cx + dx * (1 if sy < 1300 else 1.6) + hw, sy], (250, 246, 236), lw=2)
    c.alpha_composite(p.img())
    if night:
        glow = Image.new('RGBA', (width, H), (0, 0, 0, 0)); d = ImageDraw.Draw(glow)
        for tx in (int(width * 0.12), int(width * 0.88)):
            for k in range(8): d.ellipse([tx - 160 - k * 30, 220 - k * 22, tx + 160 + k * 30, 540 + k * 22], fill=(255, 250, 210, 10))
        c.alpha_composite(glow)
    return c


@functools.lru_cache(maxsize=16)
def cricket_bat(h=360, col=(232, 200, 140)):
    """A cricket bat, standing upright (handle at the top). Rotate it with paste(rot=)."""
    w = int(h * 0.2); p = Pen(w, h)
    p.rect([w * 0.38, 0, w * 0.62, h * 0.34], (30, 30, 40), lw=3, r=6)          # grip
    for k in range(6): p.line([(w * 0.38, h * (0.03 + k * 0.05)), (w * 0.62, h * (0.05 + k * 0.05))], (70, 70, 84), 2)
    p.rect([w * 0.08, h * 0.32, w * 0.92, h * 0.99], col, lw=4, r=int(w * 0.18))   # blade
    p.line([(w * 0.5, h * 0.36), (w * 0.5, h * 0.95)], (210, 176, 118), 3)
    p.rect([w * 0.08, h * 0.42, w * 0.92, h * 0.5], (40, 90, 170), lw=2)           # sticker band (generic)
    return p.img()


@functools.lru_cache(maxsize=16)
def cricket_ball(w=90, col=(186, 36, 40), seam=(250, 240, 230)):
    """A leather ball with its seam. One-day cricket uses a white ball: white_ball(w)."""
    p = Pen(w, w)
    p.ell([4, 4, w - 4, w - 4], col, lw=4)
    p.arc([w * 0.18, w * 0.02, w * 1.1, w * 0.98], 120, 240, seam, 3)
    p.arc([w * 0.24, w * 0.02, w * 1.16, w * 0.98], 120, 240, seam, 2)
    p.ell([w * 0.22, w * 0.18, w * 0.42, w * 0.34], tuple(int(v + (255 - v) * 0.43) for v in col[:3]), ol=None)   # opaque: a see-through fill punches a hole (18 Dec 2026)
    return p.img()


@functools.lru_cache(maxsize=32)
def batter(h=380, shirt=(40, 90, 170), skin=1, raise_=0.0):
    """A generic batter in helmet and pads. raise_=0: bat held down at the side; 1: bat raised overhead
    (a hundred is up). No real player's likeness or number."""
    w = int(h * 0.62); p = Pen(w, h); s = h / 300; sk = SKIN[skin % len(SKIN)]; cx = w / 2
    def R(x0, y0, x1, y1, f, r=0, lw=3): p.rect([cx + x0 * s, y0 * s, cx + x1 * s, y1 * s], f, lw=lw, r=r)
    R(-34, 116, 34, 194, shirt, 12)                                    # shirt
    R(-30, 190, 30, 214, (236, 236, 240), 4)                           # trouser top
    R(-32, 210, -4, 288, (250, 250, 252), 6); R(4, 210, 32, 288, (250, 250, 252), 6)   # pads
    for yy in (226, 246, 266):
        p.line([(cx - 28 * s, yy * s), (cx - 8 * s, yy * s)], (200, 200, 210), 2); p.line([(cx + 8 * s, yy * s), (cx + 28 * s, yy * s)], (200, 200, 210), 2)
    R(-34, 284, -2, 296, (240, 240, 244), 4); R(2, 284, 34, 296, (240, 240, 244), 4)   # shoes
    R(-9, 98, 9, 120, sk, 0, lw=0)
    p.ell([cx - 28 * s, 42 * s, cx + 28 * s, 104 * s], sk, lw=3)                       # face
    p.d.chord([(cx - 34 * s) * S, (30 * s) * S, (cx + 34 * s) * S, (100 * s) * S], 180, 360, fill=_c((24, 40, 90)))  # helmet
    p.rect([cx - 36 * s, 62 * s, cx + 36 * s, 68 * s], (24, 40, 90), lw=2)          # peak
    for gx in (-18, -6, 6, 18): p.line([(cx + gx * s, 68 * s), (cx + gx * s, 100 * s)], (150, 156, 170), 2)   # grille
    p.line([(cx - 26 * s, 82 * s), (cx + 26 * s, 82 * s)], (150, 156, 170), 2)
    bat_h = 150 * s
    if raise_ < 0.5:
        R(-48, 122, -34, 196, shirt, 6)                                   # left arm down
        p.poly([(cx + 34 * s, 124 * s), (cx + 48 * s, 124 * s), (cx + 58 * s, 196 * s), (cx + 44 * s, 198 * s)], shirt, lw=3)
        p.ell([cx + 42 * s, 190 * s, cx + 64 * s, 212 * s], (250, 250, 252), lw=2.5)     # glove
        bat = cricket_bat(int(bat_h)).rotate(160, expand=True, resample=Image.BICUBIC)
        p.im.alpha_composite(bat.resize((bat.width * S, bat.height * S)), (int((cx + 34 * s) * S), int(196 * s * S)))
    else:
        R(-48, 122, -34, 196, shirt, 6)
        p.poly([(cx + 34 * s, 128 * s), (cx + 48 * s, 120 * s), (cx + 70 * s, 50 * s), (cx + 56 * s, 46 * s)], shirt, lw=3)
        p.ell([cx + 52 * s, 30 * s, cx + 76 * s, 54 * s], (250, 250, 252), lw=2.5)
        bat = cricket_bat(int(bat_h)).rotate(-12, expand=True, resample=Image.BICUBIC)
        p.im.alpha_composite(bat.resize((bat.width * S, bat.height * S)), (int((cx + 44 * s) * S), int((40 * s - bat_h * 0.98) * S)) if 40 * s - bat_h * 0.98 >= 0 else (int((cx + 44 * s) * S), 0))
    return p.img()


def tally_card(rows, shown, w=920, cols=20, title='', rows_per=3, d_=34, ghost=None):
    """Rows of small balls, one per hundred: rows = ((name, ((n, colour), (n, colour)...)), ...);
    shown = tuple of how many balls are visible in each row. The total is printed at the right.
    rows_per = ball rows per player (5 rows of 20 for a 100-ball grid); ghost = tuple of slot totals per row:
    empty dashed slots are drawn after the last ball up to that total (e.g. the 13 hundreds still to go)."""
    gap = 6; block = 56 + rows_per * (d_ + gap) + 20
    h = 40 + (60 if title else 0) + block * len(rows); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    y0 = 30
    if title: p.text(title, w / 2, y0 + 18, 34, INK); y0 += 60
    x0 = (w - cols * (d_ + gap)) / 2
    for k, (name, parts) in enumerate(rows):
        yb = y0 + k * block
        n_show = shown[k]; total = sum(n for n, _ in parts)
        p.im.alpha_composite(ptext(name, 38 * S, INK), (int(x0 * S), int(yb * S)))
        num = ptext(str(min(n_show, total)), 44 * S, (30, 24, 14)); p.im.alpha_composite(num, (int((w - x0) * S - num.width), int((yb - 4) * S)))
        cols_ = [col for n, col in parts for _ in range(n)]
        for i in range(min(n_show, total)):
            cx = x0 + (i % cols) * (d_ + gap) + d_ / 2; cy = yb + 60 + (i // cols) * (d_ + gap) + d_ / 2
            p.ell([cx - d_ / 2, cy - d_ / 2, cx + d_ / 2, cy + d_ / 2], cols_[i], lw=2)
        if ghost and ghost[k] > total and n_show >= total:
            for i in range(total, ghost[k]):
                cx = x0 + (i % cols) * (d_ + gap) + d_ / 2; cy = yb + 60 + (i // cols) * (d_ + gap) + d_ / 2
                p.ell([cx - d_ / 2 + 2, cy - d_ / 2 + 2, cx + d_ / 2 - 2, cy + d_ / 2 - 2], (236, 230, 218), (170, 160, 146), 2.5)
    return p.img()


# ---------------------------------------------------------------- more props (14 Dec 2026, Kohli's road to 100)
@functools.lru_cache(maxsize=32)
def calendar_page(top='JAN', big='2027', w=420, col=(196, 52, 44), crossed=0):
    """A tear-off wall calendar page: binder rings, a coloured header with `top` (a month), a big `big`
    (a year or a day number) and a small day grid; `crossed` = how many grid days are struck out in red."""
    h = int(w * 1.15); p = Pen(w, h)
    p.rect([4, 30, w - 4, h - 4], (252, 250, 246), lw=4, r=18)
    p.rect([4, 30, w - 4, 30 + h * 0.2], col, lw=4, r=18)
    p.rect([8, 30 + h * 0.12, w - 8, 30 + h * 0.2], col, lw=0)
    for k in range(4):
        x = w * (0.2 + k * 0.2); p.rect([x - 9, 6, x + 9, 52], (90, 94, 108), lw=3, r=9)
    p.text(top, w / 2, 30 + h * 0.1, int(w * 0.11), (255, 255, 255))
    p.text(big, w / 2, h * 0.43, int(w * 0.2), INK)
    gx0, gy0, cw, ch = w * 0.1, h * 0.58, w * 0.8 / 7, h * 0.36 / 5
    for i in range(35):
        x = gx0 + (i % 7) * cw; y = gy0 + (i // 7) * ch
        p.rect([x + 3, y + 3, x + cw - 3, y + ch - 3], (238, 232, 220), lw=1.5, r=4)
        if i < crossed:
            p.line([(x + 6, y + 6), (x + cw - 6, y + ch - 6)], (200, 50, 44), 3); p.line([(x + cw - 6, y + 6), (x + 6, y + ch - 6)], (200, 50, 44), 3)
    return p.img()


def match_tile(date, place, w=280, hot=False):
    """A fixture tile: date on top, venue below; hot=True draws it gold (today's match)."""
    h = int(w * 0.62); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], GOLD if hot else (252, 250, 246), lw=4, r=20)
    p.text(date, w / 2, h * 0.36, int(w * 0.14), (30, 24, 14) if hot else INK)
    p.text(place, w / 2, h * 0.72, int(w * 0.085), (30, 24, 14) if hot else (110, 100, 90))
    return p.img()


# ---------------------------------------------------------------- more props (13 Dec 2026 7 PM, Geminids reel)
@functools.lru_cache(maxsize=8)
def night_sky(width=1500, height=H, seed=7, n=220, top=(10, 14, 36), bottom=(40, 46, 92)):
    """A starry night (or space, with darker colours): gradient plus n stars of mixed size. Cached."""
    c = sky(width, height, top, bottom).copy(); p = Pen(width, height); r = _rng(seed)
    for _ in range(n):
        x, y = r.uniform(0, width), r.uniform(0, height) ** 1.0; s = r.choice([1.2, 1.6, 2.2, 3.2], p=[0.45, 0.3, 0.18, 0.07])
        a = int(r.uniform(150, 255)); p.ell([x - s, y - s, x + s, y + s], (255, 250, 230, a), ol=None)
    c.alpha_composite(p.img())
    return c


def twinkle(c, t, seed=3, n=14, x0=0, x1=W, y0=240, y1=900):
    """Draw n small four-point stars that twinkle with time t (call every frame)."""
    r = _rng(seed); pts = [(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0, 6.28), r.uniform(1.5, 3.0)) for _ in range(n)]
    def fn(d, lay):
        for x, y, ph, sp in pts:
            a = 0.5 + 0.5 * math.sin(t * sp + ph); s = 4 + 7 * a
            col = (255, 250, 225, int(120 + 135 * a))
            d.line([(x - s, y), (x + s, y)], fill=col, width=2); d.line([(x, y - s), (x, y + s)], fill=col, width=2)
            d.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill=col)
    overlay(c, fn)


def meteor(c, x, y, ang=-35, length=420, p=1.0, alpha=1.0, w=6, col=(255, 248, 220)):
    """A shooting-star streak whose head is at (x, y), travelling along `ang` degrees (0 = right, -35 = down-right on screen
    when y grows downward... use ang in screen degrees). p 0->1 grows the tail; alpha fades it."""
    if alpha <= 0.01: return
    a = math.radians(ang); L = length * clamp(p)
    def fn(d, lay):
        n = 18
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n
            xa, ya = x - math.cos(a) * L * f0, y - math.sin(a) * L * f0
            xb, yb = x - math.cos(a) * L * f1, y - math.sin(a) * L * f1
            d.line([(xa, ya), (xb, yb)], fill=col + (int(255 * alpha * (1 - f0) ** 1.6),), width=max(1, int(w * (1 - f0 * 0.7))))
        d.ellipse([x - w * 1.3, y - w * 1.3, x + w * 1.3, y + w * 1.3], fill=(255, 255, 255, int(255 * alpha)))
        d.ellipse([x - w * 2, y - w * 2, x + w * 2, y + w * 2], fill=col + (int(110 * alpha),))
        d.ellipse([x - w * 1.3, y - w * 1.3, x + w * 1.3, y + w * 1.3], fill=(255, 255, 255, int(255 * alpha)))
    overlay(c, fn)


def meteor_rain(c, t, seed=1, rate=1.4, x0=-100, x1=1200, y0=240, y1=900, ang=35, length=460, w=7, life=0.9):
    """A steady shower: a meteor starts every 1/rate s at a random spot, all from the same radiant direction (ang)."""
    r = _rng(seed); starts = []
    k0 = int(max(0, (t - life) * rate)); k1 = int(t * rate) + 1
    for k in range(k0, k1 + 1):
        rr = _rng(seed * 1000 + k); ts = k / rate + rr.uniform(0, 0.5 / rate)
        q = (t - ts) / life
        if 0 <= q <= 1:
            sx, sy = rr.uniform(x0, x1), rr.uniform(y0, y1); a = math.radians(ang + rr.uniform(-6, 6)); dist = 520 * q
            meteor(c, sx + math.cos(a) * dist, sy + math.sin(a) * dist, ang, length * rr.uniform(0.6, 1.1), p=min(1, q * 3),
                   alpha=(1 - q) ** 0.7 if q > 0.3 else 1, w=w * rr.uniform(0.7, 1.2))


@functools.lru_cache(maxsize=32)
def asteroid(size=300, seed=3, hot=0.0, cracks=0.0):
    """A lumpy rocky asteroid with craters. hot 0..1 tints it orange-red with a glow (baked near the Sun);
    cracks 0..1 grows dark cracks across it. Round hot/cracks to 2 decimals for caching."""
    pad = int(size * 0.25); w = size + pad * 2; p = Pen(w, w); r = _rng(seed); cx = cy = w / 2
    if hot > 0:
        for k in range(6, 0, -1):
            rr = size * (0.5 + 0.04 * k); p.ell([cx - rr, cy - rr, cx + rr, cy + rr], (255, 150, 50, int(45 * hot)), ol=None)
    pts = []
    for k in range(22):
        a = k / 22 * 2 * math.pi; rad = size * 0.46 * (0.82 + 0.22 * r.random())
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.86))
    base = (128, 116, 104); h = clamp(hot)
    col = tuple(int(base[i] * (1 - h) + (214, 96, 52)[i] * h) for i in range(3))
    p.poly(pts, col, lw=5)
    # shading on the lower-right
    sh = [(cx + (x - cx) * 0.9 + size * 0.05, cy + (y - cy) * 0.9 + size * 0.05) for x, y in pts[2:13]]
    p.poly(sh + [(cx, cy)], tuple(max(0, v - 26) for v in col) + (150,), ol=None)
    for _ in range(7):
        a, d_ = r.uniform(0, 6.28), r.uniform(0, size * 0.3); cr = size * r.uniform(0.04, 0.1)
        x, y = cx + math.cos(a) * d_, cy + math.sin(a) * d_ * 0.86
        p.ell([x - cr, y - cr * 0.8, x + cr, y + cr * 0.8], tuple(max(0, v - 30) for v in col), (70, 60, 52), 2.5)
    if cracks > 0:
        rc = _rng(seed + 11)
        for k in range(5):
            x, y = cx + rc.uniform(-0.25, 0.25) * size, cy + rc.uniform(-0.3, 0.1) * size; seg = [(x, y)]
            n = int(1 + 7 * clamp(cracks))
            for m in range(n):
                x += rc.uniform(-0.07, 0.07) * size; y += size * 0.05; seg.append((x, y))
            p.line(seg, (40, 26, 20), 4 + 2 * h)
            if h > 0.3: p.line(seg, (255, 200, 90, int(200 * h)), 1.5)
    return p.img()


@functools.lru_cache(maxsize=8)
def comet(w=620, tail=1.0, ang=0):
    """A comet: icy nucleus at the left end, a glowing coma and a dust tail streaming right (tail 0..1)."""
    h = int(w * 0.42); p = Pen(w, h); cx, cy = h * 0.5, h / 2; L = (w - h * 0.5) * clamp(tail)
    for k in range(10):
        f = k / 10; tw = h * (0.12 + 0.34 * f)
        p.poly([(cx, cy - h * 0.1), (cx + L * (0.4 + 0.6 * f), cy - tw), (cx + L * (0.4 + 0.6 * f), cy + tw * 0.7), (cx, cy + h * 0.1)],
               (220, 236, 255, int(95 - 7 * k)), ol=None)
    for k in range(5, 0, -1):
        rr = h * 0.05 * k; p.ell([cx - rr, cy - rr, cx + rr, cy + rr], (225, 242, 255, 70 + 25 * (5 - k)), ol=None)
    p.ell([cx - h * 0.08, cy - h * 0.08, cx + h * 0.08, cy + h * 0.08], (240, 248, 255), (90, 110, 140), 3)
    return p.img()


@functools.lru_cache(maxsize=8)
def sun_disc(size=420):
    """A glowing cartoon Sun with soft halo."""
    pad = int(size * 0.4); w = size + 2 * pad; p = Pen(w, w); c = w / 2
    for k in range(8, 0, -1):
        rr = size / 2 + k * size * 0.045; p.ell([c - rr, c - rr, c + rr, c + rr], (255, 214, 110, 30 + 12 * (8 - k)), ol=None)
    p.ell([c - size / 2, c - size / 2, c + size / 2, c + size / 2], (255, 196, 60), (230, 130, 30), 6)
    p.ell([c - size * 0.36, c - size * 0.36, c + size * 0.3, c + size * 0.3], (255, 226, 120), ol=None)
    return p.img()


@functools.lru_cache(maxsize=8)
def earth_globe(size=260):
    """A flat cartoon Earth: blue ocean, green land blobs, thin air glow."""
    pad = int(size * 0.12); w = size + 2 * pad; p = Pen(w, w); c = w / 2; R = size / 2
    p.ell([c - R - pad * 0.7, c - R - pad * 0.7, c + R + pad * 0.7, c + R + pad * 0.7], (140, 200, 255, 60), ol=None)
    p.ell([c - R, c - R, c + R, c + R], (60, 120, 200), (30, 50, 90), 5)
    for (dx, dy, rx, ry) in ((-0.25, -0.2, 0.3, 0.22), (0.2, 0.1, 0.22, 0.35), (-0.1, 0.35, 0.18, 0.12), (0.3, -0.35, 0.14, 0.1)):
        p.ell([c + (dx - rx) * R, c + (dy - ry) * R, c + (dx + rx) * R, c + (dy + ry) * R], (86, 170, 96), ol=None)
    p.arc([c - R * 0.8, c - R * 0.8, c + R * 0.8, c + R * 0.8], 200, 260, (255, 255, 255, 120), 5)
    return p.img()


@functools.lru_cache(maxsize=4)
def space_probe(w=300, col=(220, 200, 120)):
    """A generic small spacecraft (gold-foil box, two solar wings, a dish). No real mission's livery."""
    h = int(w * 0.5); p = Pen(w, h); cx, cy = w / 2, h / 2
    for s in (-1, 1):
        x0 = cx + s * w * 0.14; x1 = cx + s * w * 0.48
        p.rect([min(x0, x1), cy - h * 0.16, max(x0, x1), cy + h * 0.16], (40, 70, 140), (20, 30, 60), 3)
        for k in range(1, 4): xx = x0 + (x1 - x0) * k / 4; p.line([(xx, cy - h * 0.16), (xx, cy + h * 0.16)], (120, 160, 220), 2)
    p.rect([cx - w * 0.13, cy - h * 0.3, cx + w * 0.13, cy + h * 0.3], col, lw=4, r=6)
    p.ell([cx - w * 0.07, cy - h * 0.48, cx + w * 0.07, cy - h * 0.26], (236, 236, 240), lw=3)
    return p.img()


@functools.lru_cache(maxsize=4)
def ir_satellite(w=320):
    """A generic 1980s space telescope: a white tube with a sunshade, a solar panel wing."""
    h = int(w * 0.6); p = Pen(w, h)
    p.rect([w * 0.05, h * 0.3, w * 0.28, h * 0.7], (40, 70, 140), (20, 30, 60), 3)
    p.rect([w * 0.28, h * 0.25, w * 0.8, h * 0.75], (236, 234, 226), lw=4, r=10)
    p.poly([(w * 0.8, h * 0.25), (w * 0.97, h * 0.08), (w * 0.97, h * 0.75), (w * 0.8, h * 0.75)], (210, 206, 196), lw=4)
    p.line([(w * 0.35, h * 0.5), (w * 0.75, h * 0.5)], (180, 176, 166), 3)
    return p.img()


@functools.lru_cache(maxsize=4)
def terrace_world(width=1500, seed=5, moon=True):
    """An Indian rooftop terrace at night: starry sky, a thin crescent Moon low in the west, a dark city skyline with lit windows,
    a water tank, a clothesline and the terrace floor with a parapet. People stand at GROUND (y 1360). Cached."""
    c = night_sky(width, H, seed, 260).copy(); p = Pen(width, H); r = _rng(seed)
    if moon:
        mx, my, mr = 160, 1000, 46
        p.ell([mx - mr, my - mr, mx + mr, my + mr], (252, 244, 206), ol=None)
        p.ell([mx - mr + 22, my - mr - 8, mx + mr + 22, my + mr - 8], (36, 42, 86), ol=None)
    # skyline silhouette with windows
    x = -20
    while x < width:
        bw = int(r.integers(80, 170)); bh = int(r.integers(120, 330)); top = 1120 - bh
        p.rect([x, top, x + bw, 1200], (24, 26, 44), ol=(14, 14, 26), lw=2)
        for wy in range(top + 16, 1180, 34):
            for wx in range(x + 12, x + bw - 18, 28):
                if r.random() < 0.35: p.rect([wx, wy, wx + 12, wy + 16], (255, 214, 120, 220), ol=None)
        x += bw + int(r.integers(4, 24))
    # water tank and clothesline
    tx = int(width * 0.78)
    p.rect([tx - 70, 1010, tx + 70, 1170], (70, 74, 92), lw=4, r=10)
    for k in range(3): p.line([(tx - 70, 1050 + k * 40), (tx + 70, 1050 + k * 40)], (54, 58, 76), 3)
    for lx in (tx - 60, tx + 60): p.line([(lx, 1170), (lx, 1240)], (54, 58, 76), 6)
    p.line([(width * 0.08, 1060), (width * 0.08, 1250)], (90, 84, 80), 6); p.line([(width * 0.46, 1050), (width * 0.46, 1250)], (90, 84, 80), 6)
    p.line([(width * 0.08, 1066), (width * 0.27, 1082), (width * 0.46, 1056)], (150, 150, 150), 3)
    for k, (cx_, col) in enumerate(((width * 0.15, (200, 90, 80)), (width * 0.22, (90, 140, 200)), (width * 0.36, (220, 190, 90)))):
        p.rect([cx_ - 34, 1078, cx_ + 34, 1150], col + (230,), (30, 30, 40), 2, r=4)
    # parapet wall and terrace floor
    p.rect([-10, 1180, width + 10, 1250], (150, 132, 118), (60, 50, 46), 3)
    for k in range(0, width, 120): p.line([(k, 1180), (k, 1250)], (120, 104, 94), 2)
    p.rect([-10, 1250, width + 10, H + 10], (112, 100, 96), ol=None)
    for k in range(0, width + 200, 160): p.line([(k, 1250), (k - 160, H)], (98, 88, 86), 2)
    # a potted tulsi plant
    px = int(width * 0.6)
    p.rect([px - 40, 1290, px + 40, 1360], (176, 90, 60), lw=3, r=6)
    for k in range(7): a = -1.2 + k * 0.4; p.ell([px + math.sin(a) * 34 - 16, 1250 - math.cos(a) * 20 - 14, px + math.sin(a) * 34 + 16, 1250 - math.cos(a) * 20 + 14], (70, 140, 76), lw=2)
    c.alpha_composite(p.img())
    return c


# ---------------------------------------------------------------- more props (14 Dec 2026 7 PM, IndiGo / Azure outage reel)
@functools.lru_cache(maxsize=16)
def checkin_counter(w=620, screen='CHECK-IN', bad=False, sign=None):
    """Airport check-in desk seen from the front: counter, a monitor on a stand (screen text; red when bad=True),
    a bag scale on the left and an optional sign board above (e.g. 'CHECK-IN 1'). Stand it with on_ground()."""
    h = int(w * 0.95); p = Pen(w, h)
    top = h * 0.30
    if sign:
        p.rect([w * 0.18, 6, w * 0.82, top * 0.48], NAVY, lw=3, r=10); p.text(sign, w / 2, top * 0.25, int(w * 0.055), GOLD)
    mx0, mx1, my0, my1 = w * 0.44, w * 0.86, top * 0.56, top * 1.62
    p.rect([w * 0.63, my1 - 4, w * 0.67, h * 0.58], (90, 96, 110), lw=2)                         # stand
    p.rect([mx0, my0, mx1, my1], (34, 36, 44), lw=4, r=10)                                        # monitor
    p.rect([mx0 + 10, my0 + 10, mx1 - 10, my1 - 10], (200, 52, 48) if bad else (70, 140, 200), ol=None, r=6)
    for k, ln in enumerate(screen.split('\n')):
        n = len(screen.split('\n')); p.text(ln, (mx0 + mx1) / 2, (my0 + my1) / 2 + (k - (n - 1) / 2) * w * 0.05, int(w * 0.042))
    p.rect([0, h * 0.56, w, h * 0.66], (214, 206, 190), lw=4, r=8)                               # counter top
    p.rect([w * 0.03, h * 0.66, w * 0.97, h - 4], (64, 86, 140), lw=4)                            # front panel
    p.rect([w * 0.03, h * 0.66, w * 0.97, h * 0.72], (44, 62, 108), ol=None)
    p.rect([-2, h * 0.78, w * 0.24, h - 4], (150, 152, 160), lw=3)                                # bag scale
    p.rect([w * 0.02, h * 0.74, w * 0.22, h * 0.79], (120, 122, 130), lw=3, r=4)
    return p.img()


@functools.lru_cache(maxsize=16)
def server_rack(h=560, bad=-1, label=None):
    """A data-centre server rack (front view): dark frame, 10 server units with LED rows. Unit `bad` (0-9) is drawn red.
    Blink LEDs per frame with rack_leds()."""
    w = int(h * 0.42); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (40, 44, 56), ol=(16, 16, 22), lw=4, r=8)
    for k in range(10):
        y = h * 0.06 + k * h * 0.088
        p.rect([w * 0.08, y, w * 0.92, y + h * 0.075], (200, 60, 56) if k == bad else (70, 76, 92), ol=(24, 26, 32), lw=2, r=3)
        for j in range(6): p.rect([w * (0.14 + j * 0.06), y + h * 0.02, w * (0.17 + j * 0.06), y + h * 0.055], (30, 32, 40), ol=None)
    if label:
        p.rect([w * 0.06, h * 0.93, w * 0.94, h * 0.99], GOLD, lw=2, r=6); p.text(label, w / 2, h * 0.96, int(w * 0.1), (30, 24, 14))
    return p.img()


def rack_leds(c, x, y, h, t, seed=0, bad=-1, scale=1.0):
    """Blinking LEDs on a server_rack pasted with its centre at (x, y) and height h (call every frame)."""
    w = h * 0.42; x0, y0 = x - w / 2, y - h / 2; r = _rng(seed); ph = r.uniform(0, 6.28, 10 * 3); sp = r.uniform(2, 7, 10 * 3)
    def fn(d, lay):
        for k in range(10):
            yy = y0 + h * 0.06 + k * h * 0.088 + h * 0.037
            for j in range(3):
                on = math.sin(t * sp[k * 3 + j] + ph[k * 3 + j]) > -0.2
                col = (255, 90, 80) if k == bad else ((90, 240, 130) if j < 2 else (120, 200, 255))
                if k == bad: on = math.sin(t * 14) > 0
                cx = x0 + w * (0.62 + j * 0.1); rr = max(2.5, h * 0.008)
                d.ellipse([cx - rr, yy - rr, cx + rr, yy + rr], fill=col + ((255,) if on else (70,)))
    overlay(c, fn)


@functools.lru_cache(maxsize=4)
def datacentre_world(width=1500, seed=5):
    """Inside a data centre: dark blue hall, ceiling lights, a polished floor and two rows of racks receding to the
    centre (back row smaller). Front-row racks: stand them yourself with server_rack() at floor y ~1330."""
    c = sky(width, H, (16, 22, 40), (34, 44, 70)).copy(); p = Pen(width, H)
    for k in range(9): p.rect([60 + k * 170, 250, 160 + k * 170, 270], (200, 220, 255, 140), ol=None, r=8)    # ceiling lights
    p.rect([-10, 1040, width + 10, H], (44, 52, 76), ol=None)                                                 # floor
    for k in range(8): p.line([(width / 2, 1040), (-400 + k * (width + 800) / 7, H)], (60, 70, 100), 2)
    p.rect([-10, 1036, width + 10, 1046], (70, 82, 118), ol=None)
    c.alpha_composite(p.img())
    for row, (hh, yb, n) in enumerate(((300, 1040, 11), (420, 1120, 8))):
        rk = server_rack(hh)
        for k in range(n):
            x = int(30 + k * (width - 60) / (n - 1) - rk.width / 2)
            c.alpha_composite(rk, (x, int(yb - hh)))
    return c


@functools.lru_cache(maxsize=4)
def terminal_hall(width=1500, night=True):
    """Airport terminal interior: tall glass wall (night tarmac outside, a parked jet's tail), ceiling beams,
    a glossy floor and an overhead 'CHECK-IN' sign. Stand counters/people at floor y ~1330."""
    c = sky(width, H, (14, 20, 44) if night else (150, 196, 226), (40, 50, 86) if night else (220, 234, 240)).copy()
    p = Pen(width, H)
    p.rect([-10, 230, width + 10, 330], (214, 210, 200), ol=INK, lw=4)                                       # ceiling
    for x in range(0, width, 250): p.rect([x, 330, x + 22, 1000], (200, 196, 186), ol=INK, lw=3)              # mullions
    p.rect([-10, 640, width + 10, 652], (200, 196, 186), ol=INK, lw=3)
    p.rect([-10, 1000, width + 10, H], (206, 200, 188), ol=None)                                             # floor
    for k in range(6): p.rect([-10, 1000 + k * 90, width + 10, 1004 + k * 90], (190, 184, 172), ol=None)
    p.rect([-10, 996, width + 10, 1006], INK, ol=None)
    p.rect([width * 0.5 - 260, 340, width * 0.5 + 260, 420], NAVY, ol=(12, 12, 16), lw=3, r=12)
    c.alpha_composite(p.img())
    t = ptext('CHECK-IN', 52, GOLD); c.alpha_composite(t, (int(width * 0.5 - t.width / 2), int(380 - t.height / 2)))
    jt = jet(900, tail=(150, 150, 160), grey=True); c.alpha_composite(jt, (int(width * 0.55), 640))
    return c


@functools.lru_cache(maxsize=16)
def boarding_pass(w=560, hand=False, name='PASSENGER', flight='6E 123', seat='14C', gate='22'):
    """A boarding pass. hand=True: a plain card filled in with a blue pen, like the handwritten passes of 19 Jul 2024."""
    h = int(w * 0.44); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 250, 244), lw=3, r=14)
    if not hand:
        p.rect([3, 3, w - 3, h * 0.24], (60, 76, 150), ol=None, r=14); p.rect([3, h * 0.14, w - 3, h * 0.24], (60, 76, 150), ol=None)
        p.text('BOARDING PASS', w * 0.36, h * 0.13, int(w * 0.05))
        for k, (lab, val) in enumerate((('NAME', name), ('FLIGHT', flight), ('SEAT', seat), ('GATE', gate))):
            x = w * (0.12 + (k % 2) * 0.36); y = h * (0.40 + (k // 2) * 0.30)
            p.text(lab, x, y, int(w * 0.03), (130, 120, 110)); p.text(val, x, y + h * 0.11, int(w * 0.045), INK)
        for k in range(26): p.rect([w * 0.80 + k * 3.2, h * 0.32, w * 0.80 + k * 3.2 + (2 if k % 3 else 1), h * 0.86], INK, ol=None)
    else:
        p.text('Boarding pass', w * 0.30, h * 0.15, int(w * 0.045), (40, 60, 160))
        r = _rng(4)
        for k in range(4):
            y = h * (0.36 + k * 0.15); x0 = w * 0.08
            pts = [(x0 + j * w * 0.035, y + r.uniform(-5, 5)) for j in range(int(r.integers(10, 20)))]
            p.line(pts, (40, 60, 160), 3)
        p.ell([w * 0.70, h * 0.42, w * 0.92, h * 0.86], None, ol=(40, 60, 160), lw=3)          # a pen-drawn seal
    p.line([(w * 0.74, 10), (w * 0.74, h - 10)], (200, 194, 180), 2)
    return p.img()


def wall_clock(r=120, hour=12.0):
    """Round wall clock; `hour` is a float (12.0 = midnight/noon, 6.5 = half past six). Not cached (hands move)."""
    p = Pen(2 * r, 2 * r)
    p.ell([4, 4, 2 * r - 4, 2 * r - 4], (252, 250, 244), lw=6)
    for k in range(12):
        a = k / 12 * 2 * math.pi; p.line([(r + math.sin(a) * r * 0.78, r - math.cos(a) * r * 0.78), (r + math.sin(a) * r * 0.9, r - math.cos(a) * r * 0.9)], INK, 4)
    ah = (hour % 12) / 12 * 2 * math.pi; am = (hour % 1) * 2 * math.pi
    p.line([(r, r), (r + math.sin(ah) * r * 0.5, r - math.cos(ah) * r * 0.5)], INK, 9)
    p.line([(r, r), (r + math.sin(am) * r * 0.75, r - math.cos(am) * r * 0.75)], INK, 6)
    p.ell([r - 9, r - 9, r + 9, r + 9], RED, ol=None)
    return p.img()


@functools.lru_cache(maxsize=8)
def monitor(w=520, screen=(30, 90, 200), lines=(':(', 'Your PC ran into a problem'), stand=True):
    """A generic desktop monitor with a coloured screen and text lines (blue crash screen by default)."""
    h = int(w * 0.78); p = Pen(w, h)
    p.rect([3, 3, w - 3, h * 0.78], (34, 36, 44), lw=4, r=12)
    p.rect([w * 0.04, h * 0.05, w * 0.96, h * 0.72], screen, ol=None, r=6)
    for k, ln in enumerate(lines):
        p.text(ln, w / 2, h * (0.26 + k * 0.2), int(w * (0.12 if k == 0 else 0.045)))
    if stand:
        p.rect([w * 0.45, h * 0.78, w * 0.55, h * 0.92], (90, 96, 110), lw=3); p.rect([w * 0.30, h * 0.92, w * 0.70, h - 3], (90, 96, 110), lw=3, r=6)
    return p.img()


# ---------------------------------------------------------------- more props (15 Dec 2026, "digital arrest" reel)
KHAKI, KHAKI_D = (196, 166, 112), (150, 122, 78)

def _cop_head(p, cx, cy, s, skin=1, talk=0, tache=True):
    """A generic policeman's head and peaked cap (no real badge), centred at (cx, cy), s = scale (1 = 100 px tall face)."""
    sk = SKIN[skin % len(SKIN)]
    p.ell([cx - 42 * s, cy - 50 * s, cx + 42 * s, cy + 50 * s], sk, lw=3.5)
    for ex in (-16, 16):
        p.ell([cx + (ex - 5) * s, cy - 8 * s, cx + (ex + 5) * s, cy + 3 * s], INK, ol=None)
        p.line([(cx + (ex - 11) * s, cy - (16 if ex < 0 else 12) * s), (cx + (ex + 11) * s, cy - (12 if ex < 0 else 16) * s)], INK, 4 * s)
    if tache: p.poly([(cx - 24 * s, cy + 24 * s), (cx, cy + 14 * s), (cx + 24 * s, cy + 24 * s), (cx, cy + 22 * s)], (40, 32, 30), lw=2)
    if talk: p.ell([cx - 11 * s, cy + 25 * s, cx + 11 * s, cy + 40 * s], (110, 40, 40), lw=2)
    else: p.line([(cx - 11 * s, cy + 31 * s), (cx + 11 * s, cy + 31 * s)], INK, 3.5 * s)
    p.poly([(cx - 46 * s, cy - 34 * s), (cx - 60 * s, cy - 66 * s), (cx, cy - 92 * s), (cx + 60 * s, cy - 66 * s), (cx + 46 * s, cy - 34 * s)], KHAKI, lw=3.5)
    p.rect([cx - 47 * s, cy - 46 * s, cx + 47 * s, cy - 30 * s], (70, 48, 34), lw=3)
    p.poly([(cx - 44 * s, cy - 30 * s), (cx + 44 * s, cy - 30 * s), (cx + 30 * s, cy - 18 * s), (cx - 30 * s, cy - 18 * s)], (40, 32, 30), lw=2)
    p.ell([cx - 10 * s, cy - 68 * s, cx + 10 * s, cy - 48 * s], GOLD, lw=2.5)


@functools.lru_cache(maxsize=16)
def police(h=320, skin=1, talk=0):
    """A generic policeman in khaki with a peaked cap and belt (no real force's badge or logo)."""
    w = int(h * 0.48); p = Pen(w, h); s = h / 320; cx = w / 2
    def R(x0, y0, x1, y1, f, r=0, lw=3): p.rect([cx + x0 * s, y0 * s, cx + x1 * s, y1 * s], f, lw=lw, r=r)
    R(-54, 138, -38, 226, KHAKI, 6); R(38, 138, 54, 226, KHAKI, 6)
    R(-38, 130, 38, 214, KHAKI, 12); R(-32, 212, -4, 306, KHAKI_D, 4); R(4, 212, 32, 306, KHAKI_D, 4)
    R(-38, 202, 38, 216, (70, 48, 34), 2); R(-8, 200, 8, 218, GOLD, 2, 2.5)
    R(-40, 130, -20, 139, (70, 48, 34), 2, 2); R(20, 130, 40, 139, (70, 48, 34), 2, 2)
    R(8, 152, 28, 170, KHAKI_D, 2, 2); p.line([(cx, 134 * s), (cx, 202 * s)], KHAKI_D, 2.5)
    R(-36, 304, -2, 316, (50, 40, 36), 4); R(2, 304, 36, 316, (50, 40, 36), 4)
    _cop_head(p, cx, 82 * s, 0.82 * s, skin, talk)
    return p.img()


@functools.lru_cache(maxsize=64)
def video_phone(w=460, who='cop', name='MUMBAI POLICE?', timer='00:00', talk=0, ring=False, self_view=True):
    """A phone showing a video call. who: cop (a man in khaki before a 'police station' backdrop) | son | none (dark screen).
    ring=True shows an incoming call (green and red buttons) instead of a running one."""
    h = int(w * 1.95); p = Pen(w, h); x0, y0, x1, y1 = w * 0.055, h * 0.035, w * 0.945, h * 0.965
    p.rect([4, 4, w - 4, h - 4], (30, 30, 36), lw=5, r=int(w * 0.12))
    bg = {'cop': (70, 92, 128), 'son': (236, 208, 160), 'none': (34, 40, 58)}[who]
    p.rect([x0, y0, x1, y1], bg, ol=None, r=int(w * 0.075)); s = w / 460
    if who == 'cop':
        for k in range(5): p.rect([x0 + (18 + k * 80) * s, y0 + 150 * s, x0 + (58 + k * 80) * s, h * 0.62], (60, 80, 114), ol=None)
        p.rect([w * 0.16, h * 0.19, w * 0.84, h * 0.265], (150, 44, 40), lw=3, r=6); p.text('POLICE STATION', w / 2, h * 0.2275, int(29 * s))
        p.poly([(w * 0.12, h * 0.80), (w * 0.20, h * 0.60), (w * 0.40, h * 0.55), (w * 0.60, h * 0.55), (w * 0.80, h * 0.60), (w * 0.88, h * 0.80)], KHAKI, lw=4)
        p.rect([w * 0.20, h * 0.588, w * 0.32, h * 0.612], (70, 48, 34), lw=2.5, r=3); p.rect([w * 0.68, h * 0.588, w * 0.80, h * 0.612], (70, 48, 34), lw=2.5, r=3)
        p.rect([w * 0.45, h * 0.50, w * 0.55, h * 0.565], SKIN[1], ol=None)
        p.rect([w * 0.60, h * 0.66, w * 0.76, h * 0.70], KHAKI_D, lw=2.5, r=3)
        _cop_head(p, w / 2, h * 0.43, 1.55 * s, 1, talk)
    elif who == 'son':
        p.rect([w * 0.60, h * 0.18, w * 0.86, h * 0.36], (170, 208, 232), lw=3)
        p.poly([(w * 0.14, h * 0.80), (w * 0.22, h * 0.61), (w * 0.42, h * 0.56), (w * 0.58, h * 0.56), (w * 0.78, h * 0.61), (w * 0.86, h * 0.80)], (46, 124, 84), lw=4)
        p.rect([w * 0.45, h * 0.50, w * 0.55, h * 0.575], SKIN[1], ol=None)
        cx, cy, q = w / 2, h * 0.43, 1.5 * s
        p.ell([cx - 42 * q, cy - 52 * q, cx + 42 * q, cy + 50 * q], SKIN[1], lw=3.5)
        p.d.chord([(cx - 45 * q) * S, (cy - 62 * q) * S, (cx + 45 * q) * S, (cy + 26 * q) * S], 180, 360, fill=_c((40, 32, 30)))
        for ex in (-16, 16): p.ell([cx + (ex - 5) * q, cy - 4 * q, cx + (ex + 5) * q, cy + 8 * q], INK, ol=None)
        if talk: p.ell([cx - 11 * q, cy + 20 * q, cx + 11 * q, cy + 36 * q], (110, 40, 40), lw=2)
        else: p.arc([cx - 16 * q, cy + 8 * q, cx + 16 * q, cy + 32 * q], 20, 160, INK, 4 * q)
    p.rect([x0, h * 0.80, x1, h * 0.90], (24, 28, 40), ol=None); p.rect([x0, h * 0.84, x1, y1], (24, 28, 40), ol=None, r=int(w * 0.075))
    if who == 'son': p.rect([x0, y0, x1, h * 0.165], (24, 28, 40), ol=None, r=int(w * 0.075)); p.rect([x0, h * 0.10, x1, h * 0.17], (24, 28, 40), ol=None)
    fs = int(34 * s)
    while pfont(fs * S).getlength(name) / S > w * 0.78 and fs > 14: fs -= 1
    p.text(name, w / 2, h * 0.10, fs); p.text(('incoming call' if who == 'none' else 'incoming video call') if ring else timer, w / 2, h * 0.145, int(25 * s), (210, 216, 228))
    def btn(cx, col):
        r = 38 * s; cy = h * 0.885; p.ell([cx - r, cy - r, cx + r, cy + r], col, ol=None)
        p.arc([cx - 20 * s, cy - 10 * s, cx + 20 * s, cy + 26 * s], 200, 340, (255, 255, 255), 9 * s)
    if ring: btn(w * 0.30, (206, 52, 48)); btn(w * 0.70, (46, 160, 90))
    else: btn(w / 2, (206, 52, 48))
    if self_view and not ring and who != 'none':
        bx = [w * 0.67, h * 0.655, w * 0.90, h * 0.79]; p.rect(bx, (238, 222, 196), lw=3, r=10)
        cx, cy, r = (bx[0] + bx[2]) / 2, bx[1] + 44 * s, 24 * s
        p.poly([(cx - 40 * s, bx[3] - 3), (cx - 26 * s, cy + 24 * s), (cx + 26 * s, cy + 24 * s), (cx + 40 * s, bx[3] - 3)], (246, 244, 236), lw=2.5)
        p.ell([cx - r, cy - r, cx + r, cy + r * 1.15], SKIN[0], lw=2.5)
        p.d.chord([(cx - r) * S, (cy - r * 1.15) * S, (cx + r) * S, (cy + r * 0.7) * S], 180, 360, fill=_c((200, 200, 200)))
        for ex in (-9, 9): p.ell([cx + ex * s - 7 * s, cy - 4 * s, cx + ex * s + 7 * s, cy + 10 * s], None, INK, 2)
    return p.img()


@functools.lru_cache(maxsize=4)
def living_room(width=1500, night=False, door=False):
    """An Indian living room: window with curtains, sofa, side table and lamp, family photos, wall calendar, a door at the
    right (door=True: open, with light coming in). People stand at GROUND."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    wall = (240, 222, 190) if not night else (92, 88, 112); trim = tuple(max(0, v - 26) for v in wall)
    floor = (186, 140, 100) if not night else (72, 58, 62)
    p.rect([-10, 230, width + 10, GROUND], wall, ol=None); p.rect([-10, 1324, width + 10, GROUND], trim, lw=3)
    p.rect([-10, GROUND, width + 10, H + 10], floor, ol=None)
    for k in range(6): p.line([(-10, GROUND + 40 + k * 70 + k * k * 8), (width + 10, GROUND + 40 + k * 70 + k * k * 8)], tuple(max(0, v - 18) for v in floor), 3)
    wx0, wy0, wx1, wy1 = 130, 470, 470, 860                          # window
    p.rect([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], (146, 104, 72), lw=4, r=6)
    p.rect([wx0, wy0, wx1, wy1], (170, 208, 232) if not night else (26, 32, 66), lw=3)
    if night:
        p.ell([wx1 - 120, wy0 + 40, wx1 - 60, wy0 + 100], (250, 244, 214), ol=None)
        for a, b in ((40, 60), (90, 130), (150, 50), (60, 210), (200, 190)): p.ell([wx0 + a, wy0 + b, wx0 + a + 6, wy0 + b + 6], (250, 246, 220), ol=None)
    else: p.ell([wx0 + 60, wy0 + 60, wx0 + 180, wy0 + 120], (250, 252, 255), ol=None); p.ell([wx0 + 120, wy0 + 40, wx0 + 240, wy0 + 116], (250, 252, 255), ol=None)
    p.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], (146, 104, 72), 10); p.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], (146, 104, 72), 10)
    cur = (196, 92, 70) if not night else (104, 56, 66)
    p.line([(wx0 - 60, wy0 - 30), (wx1 + 60, wy0 - 30)], INK, 10)
    for a, b in ((wx0 - 50, wx0 + 30), (wx1 - 30, wx1 + 50)):
        p.poly([(a, wy0 - 28), (b, wy0 - 28), (b - 8, wy1 + 60), (a + 8, wy1 + 60)], cur, lw=4)
        for k in (0.33, 0.66): p.line([(a + (b - a) * k, wy0 - 20), (a + (b - a) * k, wy1 + 50)], tuple(max(0, v - 30) for v in cur), 3)
    for x, y, w_, h_ in ((600, 500, 130, 160), (760, 540, 110, 110)):  # family photos
        p.rect([x, y, x + w_, y + h_], (120, 84, 56), lw=4); p.rect([x + 12, y + 12, x + w_ - 12, y + h_ - 12], (232, 226, 208), lw=2)
        for j in range(2):
            px = x + w_ * (0.34 + 0.32 * j); p.ell([px - 14, y + h_ * 0.34 - 14, px + 14, y + h_ * 0.34 + 14], SKIN[j], lw=2)
            p.rect([px - 20, y + h_ * 0.34 + 14, px + 20, y + h_ - 14], SIGNS[j + 1], lw=2, r=8)
    p.rect([560, 1020, 1010, 1240], (70, 120, 132) if not night else (48, 70, 88), lw=4, r=34)       # sofa
    p.rect([536, 1100, 604, 1330], (58, 104, 116) if not night else (40, 60, 78), lw=4, r=22); p.rect([966, 1100, 1034, 1330], (58, 104, 116) if not night else (40, 60, 78), lw=4, r=22)
    p.rect([600, 1200, 970, 1310], (86, 138, 150) if not night else (58, 82, 100), lw=4, r=16); p.line([(785, 1204), (785, 1306)], INK, 3)
    for x in (560, 990): p.rect([x, 1326, x + 22, 1356], (90, 62, 44), lw=3)
    p.rect([80, 1170, 250, 1190], (150, 106, 72), lw=4); p.rect([98, 1190, 116, 1356], (126, 86, 58), lw=3); p.rect([214, 1190, 232, 1356], (126, 86, 58), lw=3)
    p.rect([158, 1080, 172, 1170], (110, 110, 120), lw=3); p.poly([(120, 1084), (210, 1084), (188, 1000), (142, 1000)], (246, 214, 130) if not night else (250, 206, 110), lw=4)
    dx0, dx1, dy0 = 1150, 1390, 700                                   # door
    p.rect([dx0 - 18, dy0 - 18, dx1 + 18, GROUND], (126, 86, 58), lw=4)
    if door:
        p.rect([dx0, dy0, dx1, GROUND], (255, 240, 196), lw=3)
        p.poly([(dx0, dy0), (dx0 - 90, dy0 + 40), (dx0 - 90, GROUND + 40), (dx0, GROUND)], (164, 112, 74), lw=4)
    else:
        p.rect([dx0, dy0, dx1, GROUND], (164, 112, 74) if not night else (104, 76, 66), lw=3)
        for a, b in ((dy0 + 40, dy0 + 270), (dy0 + 320, GROUND - 50)): p.rect([dx0 + 36, a, dx1 - 36, b], (148, 98, 64) if not night else (92, 66, 58), lw=3)
        p.ell([dx1 - 34, dy0 + 310, dx1 - 10, dy0 + 334], GOLD, lw=3)
    c.alpha_composite(p.img())
    return c


@functools.lru_cache(maxsize=2)
def hyderabad_world(width=1500, seed=51):
    """A Hyderabad street: the Charminar (1591) behind, low buildings, a shop row end to end, road. Ground y = GROUND."""
    c = sky(width, H, (250, 214, 164), (252, 240, 214)).copy(); r = _rng(seed)
    for i in range(3): c.alpha_composite(cloud(int(r.integers(200, 280)), i + seed), (int(i * width / 3 + r.integers(0, 120)), int(r.integers(290, 430))))
    c.alpha_composite(buildings_back(width, 420, seed), (0, GROUND - 420 - 60))
    p = Pen(width, H); st, sd = (236, 214, 170), (206, 178, 130); cx = width * 0.5; g = GROUND - 20
    for x in (cx - 250, cx + 250):                                    # minarets
        p.rect([x - 30, g - 820, x + 30, g], st, lw=4)
        for yy in (g - 300, g - 480, g - 640): p.rect([x - 46, yy, x + 46, yy + 22], sd, lw=3)
        p.rect([x - 22, g - 880, x + 22, g - 820], st, lw=3)
        p.d.pieslice([(x - 34) * S, (g - 950) * S, (x + 34) * S, (g - 860) * S], 180, 360, fill=_c(sd), outline=_c(INK), width=3 * S)
        p.line([(x, g - 950), (x, g - 985)], INK, 5); p.ell([x - 7, g - 998, x + 7, g - 984], GOLD, lw=2)
    p.rect([cx - 222, g - 500, cx + 222, g], st, lw=4)
    p.rect([cx - 222, g - 560, cx + 222, g - 500], sd, lw=4)
    for k in range(7): xx = cx - 190 + k * 63; p.d.pieslice([(xx - 22) * S, (g - 552) * S, (xx + 22) * S, (g - 470) * S], 180, 360, fill=_c((150, 120, 84)), outline=_c(INK), width=2 * S)
    p.poly([(cx - 130, g), (cx - 130, g - 240), (cx - 90, g - 330), (cx, g - 400), (cx + 90, g - 330), (cx + 130, g - 240), (cx + 130, g)], (252, 226, 180), lw=4)
    p.ell([cx - 30, g - 470, cx + 30, g - 410], (250, 246, 232), lw=3); p.line([(cx, g - 440), (cx, g - 460)], INK, 3); p.line([(cx, g - 440), (cx + 14, g - 436)], INK, 3)
    c.alpha_composite(p.img())
    for i, (lab, x) in enumerate((('CHAI', -40), ('BIRYANI', 230), ('PEARLS', width - 540), ('BANGLES', width - 270))):
        c.alpha_composite(shop(lab, 280, 430, wall=i + 1, sign=i + 2, seed=i + 5), (x, GROUND - 430))
    c.alpha_composite(road(width, H - GROUND), (0, GROUND))
    return c


@functools.lru_cache(maxsize=4)
def court_order(w=420, title='SUPREME COURT', sub='ORDER'):
    """An official-looking court paper (generic round seal, no real emblem)."""
    h = int(w * 1.32); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 248, 236), lw=4, r=6); p.rect([16, 16, w - 16, h - 16], None, (150, 120, 60), 2.5)
    q = w / 420; cx = w / 2                                           # round seal with a pair of scales
    p.ell([cx - 34 * q, 34 * q, cx + 34 * q, 102 * q], (236, 224, 190), lw=3)
    p.line([(cx, 48 * q), (cx, 88 * q)], INK, 3); p.line([(cx - 20 * q, 56 * q), (cx + 20 * q, 56 * q)], INK, 3)
    for x in (cx - 20 * q, cx + 20 * q): p.arc([x - 11 * q, 58 * q, x + 11 * q, 78 * q], 0, 180, INK, 3)
    p.text(title, w / 2, h * 0.26, int(w * 0.085), INK); p.text(sub, w / 2, h * 0.345, int(w * 0.07), (150, 40, 36))
    for k in range(6): p.line([(w * 0.13, h * (0.43 + k * 0.06)), (w * (0.87 if k < 5 else 0.55), h * (0.43 + k * 0.06))], (170, 162, 146), 4)
    p.ell([w * 0.60, h * 0.78, w * 0.84, h * 0.78 + w * 0.24], None, (150, 40, 36), 4); p.ell([w * 0.65, h * 0.78 + w * 0.05, w * 0.79, h * 0.78 + w * 0.19], None, (150, 40, 36), 3)
    p.line([(w * 0.14, h * 0.87), (w * 0.24, h * 0.84), (w * 0.30, h * 0.885), (w * 0.44, h * 0.85)], (50, 70, 150), 4)
    return p.img()


@functools.lru_cache(maxsize=4)
def mule(w=460, bags=True):
    """A pack mule in side view (faces right) carrying two money sacks."""
    h = int(w * 0.86); p = Pen(w, h); s = w / 460; b, d = (158, 124, 98), (120, 90, 70)
    for x, col in ((112, d), (296, d), (84, b), (270, b)):
        p.rect([x * s, 250 * s, (x + 30) * s, 380 * s], col, lw=3.5, r=6); p.rect([(x - 2) * s, 368 * s, (x + 32) * s, 390 * s], (60, 46, 40), lw=3, r=4)
    p.line([(70 * s, 190 * s), (40 * s, 240 * s), (44 * s, 290 * s)], INK, 9 * s); p.ell([32 * s, 280 * s, 56 * s, 316 * s], (60, 46, 40), lw=2)
    p.ell([60 * s, 150 * s, 340 * s, 290 * s], b, lw=4)
    p.poly([(290 * s, 190 * s), (350 * s, 80 * s), (404 * s, 104 * s), (336 * s, 250 * s)], b, lw=4)
    for a in ((352, 88, 344, 14, 372, 76), (374, 84, 388, 12, 398, 90)): p.poly([(a[0] * s, a[1] * s), (a[2] * s, a[3] * s), (a[4] * s, a[5] * s)], b, lw=4)
    p.poly([(346 * s, 78 * s), (404 * s, 78 * s), (452 * s, 140 * s), (440 * s, 172 * s), (404 * s, 170 * s), (350 * s, 132 * s)], b, lw=4)
    p.ell([418 * s, 130 * s, 456 * s, 174 * s], (220, 198, 176), lw=3); p.ell([438 * s, 142 * s, 446 * s, 150 * s], INK, ol=None)
    p.ell([388 * s, 98 * s, 402 * s, 114 * s], INK, ol=None)
    p.line([(340 * s, 84 * s), (306 * s, 170 * s)], (70, 50, 42), 12 * s)
    p.poly([(150 * s, 146 * s), (266 * s, 146 * s), (276 * s, 190 * s), (140 * s, 190 * s)], (180, 60, 52), lw=3.5)
    if bags:
        for x in (150, 236):
            p.ell([(x - 46) * s, 96 * s, (x + 46) * s, 196 * s], (214, 186, 130), lw=4); p.poly([((x - 16) * s, 102 * s), ((x - 24) * s, 74 * s), ((x + 24) * s, 74 * s), ((x + 16) * s, 102 * s)], (214, 186, 130), lw=3.5)
            p.line([((x - 18) * s, 102 * s), ((x + 18) * s, 102 * s)], (150, 60, 50), 7 * s)
            im = text_img('₹', 'anton', int(44 * s * S), (96, 70, 30)); p.im.alpha_composite(im, (int(x * s * S - im.width / 2), int(148 * s * S - im.height / 2)))
    return p.img()


@functools.lru_cache(maxsize=4)
def stranger(h=320):
    """A faceless figure in a dark hood with a question mark for a face (an unidentified suspect)."""
    w = int(h * 0.5); p = Pen(w, h); s = h / 320; cx = w / 2; k = (58, 60, 78)
    p.rect([cx - 30 * s, 220 * s, cx - 3 * s, 308 * s], (40, 42, 54), lw=3, r=4); p.rect([cx + 3 * s, 220 * s, cx + 30 * s, 308 * s], (40, 42, 54), lw=3, r=4)
    p.rect([cx - 58 * s, 136 * s, cx - 36 * s, 232 * s], k, lw=3, r=8); p.rect([cx + 36 * s, 136 * s, cx + 58 * s, 232 * s], k, lw=3, r=8)
    p.rect([cx - 42 * s, 124 * s, cx + 42 * s, 232 * s], k, lw=3.5, r=14)
    p.poly([(cx - 48 * s, 134 * s), (cx - 46 * s, 70 * s), (cx, 22 * s), (cx + 46 * s, 70 * s), (cx + 48 * s, 134 * s)], k, lw=4)
    p.ell([cx - 32 * s, 52 * s, cx + 32 * s, 124 * s], (22, 22, 30), lw=3); p.text('?', cx, 88 * s, int(46 * s), GOLD)
    p.rect([cx - 32 * s, 304 * s, cx - 1 * s, 316 * s], (24, 22, 26), lw=3, r=4); p.rect([cx + 1 * s, 304 * s, cx + 32 * s, 316 * s], (24, 22, 26), lw=3, r=4)
    return p.img()


@functools.lru_cache(maxsize=2)
def judge(h=320):
    """A generic judge: black robe, white bands."""
    w = int(h * 0.5); p = Pen(w, h); s = h / 320; cx = w / 2; k = (40, 38, 46)
    p.poly([(cx - 34 * s, 126 * s), (cx + 34 * s, 126 * s), (cx + 62 * s, 308 * s), (cx - 62 * s, 308 * s)], k, lw=3.5)
    p.poly([(cx - 34 * s, 128 * s), (cx - 66 * s, 226 * s), (cx - 44 * s, 236 * s), (cx - 24 * s, 160 * s)], k, lw=3); p.poly([(cx + 34 * s, 128 * s), (cx + 66 * s, 226 * s), (cx + 44 * s, 236 * s), (cx + 24 * s, 160 * s)], k, lw=3)
    p.rect([cx - 9 * s, 106 * s, cx + 9 * s, 130 * s], SKIN[0], ol=None)
    p.poly([(cx - 10 * s, 128 * s), (cx, 128 * s), (cx - 4 * s, 176 * s), (cx - 16 * s, 176 * s)], (250, 250, 250), lw=2); p.poly([(cx, 128 * s), (cx + 10 * s, 128 * s), (cx + 16 * s, 176 * s), (cx + 4 * s, 176 * s)], (250, 250, 250), lw=2)
    p.ell([cx - 33 * s, 40 * s, cx + 33 * s, 112 * s], SKIN[0], lw=3)
    p.d.chord([(cx - 36 * s) * S, (34 * s) * S, (cx + 36 * s) * S, (98 * s) * S], 180, 360, fill=_c((190, 190, 194)))
    for ex in (-12, 12): p.ell([cx + (ex - 8) * s, 68 * s, cx + (ex + 8) * s, 84 * s], None, INK, 2.5); p.ell([cx + (ex - 3) * s, 73 * s, cx + (ex + 3) * s, 79 * s], INK, ol=None)
    p.line([(cx - 10 * s, 97 * s), (cx + 10 * s, 97 * s)], INK, 3)
    return p.img()


# ---------------------------------------------------------------- more props (15 Dec 2026 7 PM, December car discounts reel)
@functools.lru_cache(maxsize=32)
def suv(col=(58, 98, 158), w=620, ev=False):
    """A generic modern SUV facing right (no real badge). ev=True adds a green plug badge and a closed grille."""
    s = w / 620; h = int(330 * s); p = Pen(w, h); dk = tuple(max(0, v - 34) for v in col); lt = tuple(min(255, v + 34) for v in col)
    P = lambda pts: [(x * s, y * s) for x, y in pts]
    p.poly(P([(14, 246), (12, 150), (26, 118), (62, 36), (92, 20), (372, 20), (412, 34), (478, 116), (580, 136), (604, 170), (608, 246), (586, 262), (30, 262)]), col, lw=5)
    p.poly(P([(52, 118), (86, 44), (100, 38), (156, 38), (156, 118)]), (176, 208, 222), lw=4); p.poly(P([(170, 38), (262, 38), (262, 120), (170, 119)]), (176, 208, 222), lw=4)
    p.poly(P([(278, 38), (366, 38), (398, 48), (450, 120), (278, 120)]), (176, 208, 222), lw=4)
    p.poly(P([(300, 38), (330, 38), (296, 120), (280, 120), (280, 84)]), (214, 232, 240), ol=None)
    p.line(P([(96, 12), (384, 12)]), (90, 90, 98), 7 * s); p.line(P([(120, 12), (120, 22)]), (90, 90, 98), 6 * s); p.line(P([(360, 12), (360, 22)]), (90, 90, 98), 6 * s)
    p.line(P([(270, 122), (268, 250)]), dk, 3); p.line(P([(120, 150), (560, 156)]), lt, 4)
    p.rect([206 * s, 140 * s, 240 * s, 149 * s], dk, lw=2, r=3); p.rect([300 * s, 140 * s, 334 * s, 149 * s], dk, lw=2, r=3)
    p.poly(P([(548, 142), (592, 148), (600, 172), (556, 166)]), (255, 244, 196), lw=3)
    p.rect([14 * s, 150 * s, 34 * s, 190 * s], (206, 52, 46), lw=3, r=4)
    p.rect([8 * s, 226 * s, 612 * s, 262 * s], (60, 60, 68), lw=4, r=10)
    for wx in (138, 478):
        p.ell([(wx - 66) * s, (254 - 66) * s, (wx + 66) * s, (254 + 66) * s], (48, 46, 50), ol=None); wheel(p, wx * s, 262 * s, 56 * s)
    if ev:
        p.ell([176 * s, 158 * s, 250 * s, 232 * s], (46, 160, 90), lw=3)
        p.poly(P([(218, 166), (194, 200), (211, 200), (204, 226), (234, 190), (216, 190)]), (255, 255, 255), ol=None)
    return p.img()


@functools.lru_cache(maxsize=4)
def showroom_world(width=1500, night=False, sign='NEW CARS'):
    """Inside a car showroom: glass front with a street outside, ceiling spotlights, a sign, a tiled floor, a sales desk
    and a plant. Cars and people stand at GROUND (floor runs from y 1120)."""
    c = sky(width, H, (14, 18, 44) if night else (168, 206, 230), (44, 50, 92) if night else (228, 238, 238)).copy()
    b = buildings_back(width, 420)
    if night: a = np.asarray(b).astype(np.float32); a[..., :3] = a[..., :3] * 0.32 + np.array([14, 18, 46]); b = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    c.alpha_composite(b, (0, 700))
    k = 0.42 if night else 1.0; T = lambda col: tuple(int(v * k + (18 if night else 0)) for v in col)
    p = Pen(width, H)
    p.rect([-10, 200, width + 10, 400], T((236, 232, 222)), lw=4)
    for x in range(60, width, 190):
        p.rect([x, 392, x + 70, 414], T((120, 120, 128)), lw=3, r=6); p.ell([x + 16, 404, x + 54, 428], (255, 240, 190), lw=2)
    for x in range(0, width + 1, 300): p.rect([x - 9, 400, x + 9, 1124], T((196, 194, 190)), lw=3)
    p.rect([-10, 1010, width + 10, 1022], T((196, 194, 190)), lw=3)
    p.rect([-10, 1120, width + 10, H], T((222, 216, 204)), ol=None); p.rect([-10, 1116, width + 10, 1126], INK, ol=None)
    for i in range(1, 9):
        y = 1126 + 11 * i * i; p.line([(-10, y), (width + 10, y)], T((200, 194, 182)), 4)
    for x in range(-900, width + 900, 170): p.line([(width / 2 + (x - width / 2) * 0.62, 1126), (width / 2 + (x - width / 2) * 1.7, H)], T((200, 194, 182)), 4)
    c.alpha_composite(p.img())
    if not sign: return c
    sg = pill(sign, 'dark', 46); c.alpha_composite(sg, (width // 2 - sg.width // 2, 286))
    return c


@functools.lru_cache(maxsize=2)
def yard_world(width=1500, seed=61):
    """A dealer's open yard packed with unsold cars: four rows, bigger towards the viewer, behind a fence."""
    c = sky(width, H).copy(); c.alpha_composite(buildings_back(width, 420), (0, 420)); p = Pen(width, H)
    p.rect([-10, 800, width + 10, H], (168, 164, 158), ol=None)
    for x in range(0, width, 60): p.line([(x, 740), (x, 830)], (110, 110, 118), 4)
    for y in (752, 790): p.line([(0, y), (width, y)], (110, 110, 118), 4)
    c.alpha_composite(p.img()); r = _rng(seed)
    cols = [(236, 236, 238), (58, 98, 158), (196, 62, 52), (70, 74, 84), (222, 168, 60), (150, 160, 170), (46, 124, 84)]
    for row, (y, w) in enumerate(((900, 190), (1010, 240), (1150, 300), (1330, 380))):
        x = -60 - 40 * row
        while x < width:
            im = suv(cols[int(r.integers(0, len(cols)))], w)
            if x + im.width > 0:
                x0 = max(0, int(x)); crop = im.crop((x0 - int(x), 0, min(im.width, width - int(x)), im.height)); c.alpha_composite(crop, (x0, y - im.height))
            x += w * 1.04
    return c


@functools.lru_cache(maxsize=64)
def price_tag(s, w=420, col=(252, 248, 238), fg=INK, sub='', strike=False):
    """A hanging price tag with a string hole. sub = small line under the price; strike = a red line through it."""
    h = int(w * (0.46 if sub else 0.36)); p = Pen(w, h + 40)
    p.line([(w / 2, 0), (w / 2, 50)], INK, 4)
    p.poly([(40, 36), (w - 40, 36), (w - 5, 70), (w - 5, h + 34), (5, h + 34), (5, 70)], col, lw=5)
    p.ell([w / 2 - 11, 44, w / 2 + 11, 66], (90, 84, 80), lw=3)
    t = text_img(s, 'anton', int(w * 0.2 * S), fg)
    if t.width > (w - 50) * S: t = t.resize((int((w - 50) * S), int(t.height * (w - 50) * S / t.width)), Image.LANCZOS)
    cy = 62 + (h - 34) * (0.40 if sub else 0.5); p.im.alpha_composite(t, (int(w * S / 2 - t.width / 2), int(cy * S - t.height / 2)))
    if sub: p.text(sub, w / 2, h + 4, int(w * 0.068), fg)
    if strike: p.line([(40, cy + 30), (w - 40, cy - 26)], RED, 9)
    return p.img()


@functools.lru_cache(maxsize=8)
def rc_card(year='2026', w=720, hot=True):
    """A generic vehicle registration card: grey rows and the one that matters, the year it was made."""
    h = int(w * 0.62); p = Pen(w, h); s = w / 720
    p.rect([4, 4, w - 4, h - 4], (232, 240, 226), lw=5, r=24); p.rect([4, 4, w - 4, 84 * s], (58, 98, 158), lw=5, r=24); p.rect([8, 50 * s, w - 8, 84 * s], (58, 98, 158), ol=None)
    p.text('VEHICLE REGISTRATION', w / 2, 44 * s, int(38 * s))
    p.rect([36 * s, 120 * s, 190 * s, 262 * s], (206, 218, 206), lw=3, r=10); im = suv((120, 130, 140), int(140 * s)); p.im.alpha_composite(im.resize((im.width * S, im.height * S)), (int(43 * s * S), int(152 * s * S)))
    for i, (a, b) in enumerate((('OWNER', 0.62), ('COLOUR', 0.4), ('KILOMETRES', 0.0))):
        y = (140 + i * 48) * s; t = ptext(a, int(26 * s) * S, (110, 110, 104)); p.im.alpha_composite(t, (int(222 * s * S), int(y * S - t.height / 2)))
        if b: p.rect([420 * s, y - 10 * s, (420 + 260 * b) * s, y + 10 * s], (186, 196, 184), ol=None, r=8)
        else: p.text('0', 436 * s, y, int(32 * s), INK)
    p.rect([36 * s, 296 * s, w - 36 * s, h - 30 * s], (255, 236, 170) if hot else (218, 228, 214), lw=4, r=14)
    t = ptext('YEAR MADE', int(44 * s) * S, INK); p.im.alpha_composite(t, (int(64 * s * S), int((h + 266 * s) / 2 * S - t.height / 2)))
    t = text_img(year, 'anton', int(104 * s) * S, RED if hot else INK); p.im.alpha_composite(t, (int((w - 70 * s) * S - t.width), int((h + 266 * s) / 2 * S - t.height / 2)))
    return p.img()


# ---------------------------------------------------------------- cinema props (15 Dec 2026, strategy session, for the Avengers/IMAX reel)
@functools.lru_cache(maxsize=12)
def cinema_hall(screen=(880, 480), glow=(206, 226, 244), width=1080, rows=4, label='', seed=71):
    """Inside a cinema, seen from the back rows: a lit screen (w, h) centred at y 620, side curtains, audience heads below.
    Use two sizes for a size comparison, e.g. screen=(620, 300) for a normal hall and (980, 620) for a giant one.
    Draw what's 'on' the screen yourself on top, inside screen_box(screen)."""
    p = Pen(width, H); sw, sh = screen; cx = width / 2; cy = 620
    for k in range(7):
        x = k * width / 6; p.rect([x - 46, 230, x + 46, 1010], (34, 30, 50), ol=None)
    p.poly([(0, 1010), (width, 1010), (width, H), (0, H)], (40, 32, 44), ol=None)
    out = Image.new('RGBA', (width, H), (22, 20, 34, 255)); out.alpha_composite(p.img())
    for k, a in ((90, 26), (54, 40), (24, 60)):
        overlay(out, lambda d, lay, k=k, a=a: d.rounded_rectangle([cx - sw / 2 - k, cy - sh / 2 - k, cx + sw / 2 + k, cy + sh / 2 + k], radius=k, fill=tuple(glow) + (a,)))
    q = Pen(width, H); q.rect([cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2], glow, ol=(12, 10, 18), lw=8, r=6)
    r = _rng(seed); reds = [(128, 30, 44), (142, 36, 50), (156, 42, 56), (170, 48, 62), (184, 54, 68)]
    for row in range(rows):
        y = 1070 + row * 96; s = 0.72 + row * 0.16; gap = 150 * s; off = (row % 2) * gap / 2
        for i in range(-1, int(width / gap) + 2):
            x = i * gap + off
            if r.uniform() < 0.86:
                h_ = tuple(int(v) for v in r.integers(14, 44, 3)); q.ell([x - 30 * s, y - 92 * s, x + 30 * s, y - 24 * s], h_, ol=None)
            q.rect([x - 62 * s, y - 40 * s, x + 62 * s, y + 130 * s], reds[min(row, 4)], ol=(60, 14, 24), lw=3, r=int(22 * s))
    out.alpha_composite(q.img())
    if label: lb = pill(label, 'dark', 42); out.alpha_composite(lb, (int(cx - lb.width / 2), int(cy + sh / 2 + 22)))
    return out


def screen_box(screen=(880, 480), width=1080):
    """(x0, y0, x1, y1) of cinema_hall()'s lit screen, for drawing on it."""
    sw, sh = screen; return (width / 2 - sw / 2, 620 - sh / 2, width / 2 + sw / 2, 620 + sh / 2)


@functools.lru_cache(maxsize=24)
def movie_ticket(title='MOVIE', price='₹420', sub='THU 17 DEC', w=520, col=(250, 226, 160), sold=False):
    """A generic cinema ticket with notched ends and a stub. sold=True adds a red SOLD OUT band."""
    h = int(w * 0.42); p = Pen(w, h); s = w / 520
    p.rect([4, 4, w - 4, h - 4], col, lw=5, r=int(18 * s))
    for x in (4, w - 4): p.ell([x - 22 * s, h / 2 - 22 * s, x + 22 * s, h / 2 + 22 * s], (40, 32, 44), lw=4)
    for k in range(9): p.line([(w * 0.70, 14 + k * (h - 22) / 9), (w * 0.70, 14 + (k + 0.55) * (h - 22) / 9)], INK, 3)
    def fit(txt, size, maxw, fg):
        t = text_img(txt, 'anton', int(size * S), fg)
        return t.resize((int(maxw * S), max(1, int(t.height * maxw * S / t.width))), Image.LANCZOS) if t.width > maxw * S else t
    t = fit(title, 62 * s, w * 0.56, INK); p.im.alpha_composite(t, (int(w * 0.385 * S - t.width / 2), int(h * 0.40 * S - t.height / 2)))
    p.text(sub, w * 0.385, h * 0.76, int(26 * s), (110, 84, 50))
    t = fit(price, 56 * s, w * 0.19, RED); p.im.alpha_composite(t, (int(w * 0.825 * S - t.width / 2), int(h * 0.5 * S - t.height / 2)))
    if sold:
        p.poly([(0, h * 0.62), (w, h * 0.22), (w, h * 0.50), (0, h * 0.90)], RED, lw=3)
        t = text_img('SOLD OUT', 'anton', int(54 * s * S), WHITE).rotate(9.5, expand=True, resample=Image.BICUBIC); p.im.alpha_composite(t, (int(w * S / 2 - t.width / 2), int(h * 0.56 * S - t.height / 2)))
    return p.img()


@functools.lru_cache(maxsize=4)
def cinema_world(width=1500, sign='CINEMA', lines=('TONIGHT', 'HOUSE FULL'), seed=73, night=True):
    """Outside a cinema: a marquee with two lines of text, lit bulbs, glass doors. Pavement at y 1360 (GROUND)."""
    c = sky(width, H, (24, 28, 64), (92, 70, 112)).copy() if night else sky(width, H).copy()
    c.alpha_composite(buildings_back(width, 420), (0, 560)); p = Pen(width, H); cx = width / 2
    p.rect([cx - 430, 560, cx + 430, GROUND], (170, 62, 60), lw=5); p.rect([cx - 120, 330, cx + 120, 620], (196, 62, 52), lw=5, r=16)
    for i, ch in enumerate(sign[:7]): p.text(ch, cx, 358 + i * 250 / max(1, len(sign[:7]) - 0.4), int(min(44, 230 / max(1, len(sign[:7])))), (255, 232, 160))
    p.rect([cx - 480, 700, cx + 480, 930], (250, 244, 226), lw=6, r=10)
    for i in range(25):
        x = cx - 468 + i * 39
        for y in (700, 930): p.ell([x - 9, y - 9, x + 9, y + 9], (255, 214, 96), lw=2)
    for i, ln in enumerate(lines[:2]):
        t = text_img(ln, 'anton', 84 * S, INK if i == 0 else RED)
        if t.width > 880 * S: t = t.resize((880 * S, int(t.height * 880 * S / t.width)), Image.LANCZOS)
        p.im.alpha_composite(t, (int(cx * S - t.width / 2), int((762 + i * 104) * S - t.height / 2)))
    for k in range(4):
        x = cx - 360 + k * 185; p.rect([x, 1000, x + 165, GROUND], (255, 224, 150), lw=5); p.line([(x + 140, 1170), (x + 140, 1210)], INK, 6)
    p.rect([-10, GROUND, width + 10, GROUND + 60], PAVE, lw=4); p.rect([-10, GROUND + 60, width + 10, H], ROAD, ol=None)
    c.alpha_composite(p.img())
    return c


# ---------------------------------------------------------------- more props (16 Dec 2026, IPL auction and the winner's curse)
@functools.lru_cache(maxsize=4)
def auction_hall(width=1500, wall=(236, 220, 196), seed=81):
    """A hotel ballroom set for an auction: panelled wall, chandeliers, a stage with a big dark screen (inner area
    x centre, y 350-760, 860 wide: draw on it with led()), a podium at the right, carpet from y 1180. Tables stand at GROUND."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H); cx = width / 2
    p.rect([-10, 230, width + 10, 1190], wall, ol=None)
    for x in range(10, width, 190): p.rect([x, 280, x + 150, 900], tuple(max(0, v - 14) for v in wall), ol=tuple(max(0, v - 40) for v in wall), lw=3, r=8)
    p.rect([cx - 450, 320, cx + 450, 790], (150, 112, 64), lw=5, r=10); p.rect([cx - 430, 340, cx + 430, 770], (20, 24, 40), lw=4, r=6)
    for lx in (cx - 600, cx + 600):
        p.line([(lx, 230), (lx, 330)], (150, 112, 64), 5); p.poly([(lx - 80, 330), (lx + 80, 330), (lx + 50, 380), (lx - 50, 380)], GOLD, lw=3)
        for k in range(5): p.ell([lx - 76 + k * 34, 368, lx - 60 + k * 34, 396], (255, 250, 214), lw=2)
    p.rect([-10, 960, width + 10, 1190], (120, 56, 66), lw=4)                              # stage front
    for x in range(0, width, 60): p.line([(x, 966), (x, 1186)], (100, 44, 54), 3)
    p.rect([-10, 930, width + 10, 968], (176, 124, 78), lw=4)
    p.rect([-10, 1186, width + 10, H + 10], (96, 104, 140), ol=None)
    for k in range(12): p.rect([-10, 1200 + k * 62, width + 10, 1216 + k * 62], (86, 94, 130), ol=None)
    px = cx + 300                                                                          # podium
    p.poly([(px - 74, 790), (px + 74, 790), (px + 56, 950), (px - 56, 950)], (134, 88, 52), lw=4); p.rect([px - 86, 770, px + 86, 796], (160, 108, 66), lw=4, r=5)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=64)
def led(s, sub='', w=820, h=390, size=190, col=GOLD):
    """What the auction screen shows: a big number and a small line under it (transparent background)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); t = text_img(s, 'anton', size, col); sc = min(1, (w - 40) / t.width)
    if sc < 1: t = t.resize((int(t.width * sc), int(t.height * sc)), Image.LANCZOS)
    u = ptext(sub, 40, (236, 236, 240)) if sub else None; tot = t.height + (u.height if u else 0)
    im.alpha_composite(t, ((w - t.width) // 2, max(0, (h - tot) // 2)))
    if u: im.alpha_composite(u, (max(0, (w - u.width) // 2), max(0, (h - tot) // 2) + t.height - 6))
    return im


@functools.lru_cache(maxsize=48)
def paddle(s='BID', w=190, col=(58, 98, 158), fg=(255, 255, 255)):
    """An auction paddle: a round-cornered board on a stick, any short text."""
    h = int(w * 1.75); p = Pen(w, h)
    p.rect([w * 0.43, h * 0.5, w * 0.57, h - 3], (196, 150, 100), lw=4, r=6); p.rect([3, 3, w - 3, h * 0.58], col, lw=5, r=int(w * 0.18))
    size = int(w * 0.34)
    while size > 14 and ptext(s, size).width > w * 0.84: size -= 2
    p.text(s, w / 2, h * 0.29, size, fg); return p.img()


@functools.lru_cache(maxsize=32)
def team_table(name, col, w=440, grey=False, fg=(255, 255, 255)):
    """(people, table) for an auction team: two people to stand behind, and the cloth-covered table with the team's city in
    plain text (no logos). Paste people first, then a paddle(), then the table. grey=True: out of the bidding."""
    cc = (168, 168, 172) if grey else col; ph = int(w * 0.86); a = person('office', cc, 1, ph); b = person('woman', cc, 0, ph)
    ppl = Image.new('RGBA', (w, ph), (0, 0, 0, 0)); ppl.alpha_composite(a, (int(w * 0.28 - a.width / 2), 0)); ppl.alpha_composite(b, (int(w * 0.72 - b.width / 2), 0))
    h = int(w * 0.42); p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], cc, lw=5, r=10); p.rect([0, 2, w, h * 0.2], (250, 248, 240), lw=4, r=6)
    size = int(w * 0.15)
    while size > 14 and ptext(name, size).width > w * 0.86: size -= 2
    p.text(name, w / 2, h * 0.6, size, fg if not grey else (236, 236, 236))
    if grey:
        lum = ppl.convert('L'); ppl = Image.merge('RGBA', (lum, lum, lum, ppl.getchannel('A')))
    return ppl, p.img()


@functools.lru_cache(maxsize=16)
def coin_jar(h=420, fill=0.7, tag='', seed=83):
    """A glass jar of coins with a screw lid; fill 0-1, optional paper tag ('?', '$8')."""
    w = int(h * 0.74); p = Pen(w, h); r = _rng(seed)
    p.rect([8, h * 0.13, w - 8, h - 6], (206, 228, 236, 120), lw=6, r=int(w * 0.16))
    top = h * (0.94 - 0.74 * fill); y = h * 0.93
    while y > top and fill > 0:
        for x in np.arange(w * 0.14, w * 0.88, w * 0.105):
            xx, yy = x + r.uniform(-5, 5), y + r.uniform(-5, 5); q = w * 0.075
            p.ell([xx - q, yy - q * 0.62, xx + q, yy + q * 0.62], [GOLD, (206, 206, 214), (196, 124, 74)][int(r.integers(0, 3))], lw=2)
        y -= h * 0.048
    p.rect([w * 0.12, 4, w * 0.88, h * 0.14], (150, 156, 170), lw=5, r=8); p.line([(w * 0.14, h * 0.3), (w * 0.14, h * 0.8)], (255, 255, 255, 170), 9)
    if tag: p.rect([w * 0.24, h * 0.44, w * 0.76, h * 0.72], (252, 248, 238), lw=4, r=8); p.text(tag, w / 2, h * 0.58, int(h * 0.15), INK)
    return p.img()


@functools.lru_cache(maxsize=256)
def guess_line(p=1.0, avg=0.0, win=0.0, hot=0.0, w=940, h=470, top=12, true=8.0, avg_v=5.13, win_v=10.01, n=26, seed=7):
    """Guesses on a money line: dots drop in (p), then the average guess (avg), the winning bid (win) and the true value.
    hot > 0 circles the highest dot. Dots are an illustration whose mean is avg_v."""
    pn = Pen(w, h); pn.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); x0, x1, yb = 70, w - 70, h - 112
    X = lambda v: x0 + (x1 - x0) * v / top
    r = _rng(seed); vals = np.clip(r.normal(avg_v, 1.9, n - 1), 1.2, 8.8); vals = np.append(vals + (avg_v * n - win_v - vals.sum()) / (n - 1), win_v); r.shuffle(vals)
    pn.line([(x0, yb), (x1, yb)], INK, 5)
    for v in range(0, top + 1, 2): pn.line([(X(v), yb - 8), (X(v), yb + 8)], INK, 4); pn.text(f'${v}', X(v), yb + 34, 28, INK)
    pn.line([(X(true), 70), (X(true), yb)], (46, 160, 90), 7); pn.text('TRUE VALUE $8', X(true) + 60, 44, 30, (36, 130, 74))
    lv = {}
    for k, v in enumerate(vals):
        b = round(v * 2); lv[b] = lv.get(b, 0) + 1; q = clamp(p * n - k) if v != win_v else win   # the winner appears with win
        if q > 0: y = yb - 22 - (lv[b] - 1) * 36 - 120 * (1 - eo(q)); x = X(b / 2); big = v == win_v and hot > 0; pn.ell([x - 16, y - 16, x + 16, y + 16], (196, 62, 52) if big else (90, 130, 190), lw=3)
        if v == win_v and hot > 0: pn.ell([X(round(v * 2) / 2) - 34 * eo(hot), yb - 22 - 34 * eo(hot), X(round(v * 2) / 2) + 34 * eo(hot), yb - 22 + 34 * eo(hot)], None, (196, 62, 52), 5)
    if avg > 0: pn.line([(X(avg_v), yb), (X(avg_v), yb - (yb - 70) * eo(avg))], (58, 98, 158), 7); pn.text('AVERAGE GUESS $5', X(avg_v) - 100, 44, 30, (58, 98, 158))
    if win > 0: pn.text('WINNING BID $10', X(win_v) - 10, h - 34, int(34 * eo(win)) + 1, (196, 62, 52))
    return pn.img()

# ---------------------------------------------------------------- more props (16 Dec 2026, Avengers vs Dune for the IMAX screens)
@functools.lru_cache(maxsize=32)
def film_card(kind, w, h, lines=None, gold=(), size=None):
    """What a cinema screen shows: 'night' (dark blue, light beams) or 'sand' (a desert at sunset), with plain Anton text."""
    yy = np.linspace(0, 1, h)[:, None, None]
    a, b = ((24, 26, 66), (74, 58, 120)) if kind == 'night' else ((240, 176, 92), (250, 222, 160))
    arr = np.repeat((np.array(a) * (1 - yy) + np.array(b) * yy), w, 1).astype(np.uint8); im = Image.fromarray(arr).convert('RGBA')
    s2 = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(s2)
    if kind == 'night':
        for k in range(7): x = w * 2 * (k - 0.4) / 5.5; d.polygon([(w, h * 2.3), (x, 0), (x + w * 0.13, 0)], fill=(150, 150, 230, 26))
        r = np.random.default_rng(5)
        for _ in range(46): x, y = r.uniform(0, w * 2), r.uniform(0, h * 1.2); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 120))
    else:
        d.ellipse([w * 1.42, h * 0.14, w * 1.42 + h * 0.5, h * 0.64], fill=(255, 244, 214, 255))
        for j, (base, amp, col) in enumerate(((1.36, 0.10, (222, 150, 84)), (1.54, 0.12, (196, 120, 66)), (1.76, 0.09, (160, 92, 52)))):
            pts = [(x, h * (base + amp * math.sin(x / (w * (0.30 + 0.07 * j)) + j * 1.9))) for x in range(0, w * 2 + 1, 16)]
            d.polygon(pts + [(w * 2, h * 2), (0, h * 2)], fill=col + (255,))
    im.alpha_composite(s2.resize((w, h), Image.LANCZOS))
    lines = lines or (('AVENGERS:', 'DOOMSDAY') if kind == 'night' else ('DUNE:', 'PART THREE')); size = size or int(h * 0.30)
    ims = []
    for l in lines:
        t = text_img(l, 'anton', size, GOLD if l in gold else ((255, 255, 255) if kind == 'night' else (70, 36, 20)))
        if t.width > w * 0.92: t = t.resize((int(w * 0.92), int(t.height * w * 0.92 / t.width)), Image.LANCZOS)
        ims.append(t)
    gap = int(size * 0.12); y = (h - sum(i.height for i in ims) - gap * (len(ims) - 1)) // 2
    for t in ims: im.alpha_composite(t, ((w - t.width) // 2, int(y))); y += t.height + gap
    return im


@functools.lru_cache(maxsize=8)
def mini_screen(col, w=112):
    """A tiny cinema screen icon."""
    h = int(w * 0.78); p = Pen(w, h); p.rect([4, 4, w - 4, h * 0.72], col, ol=(250, 246, 230), lw=4, r=6)
    for k in range(4): x = w * (0.2 + 0.2 * k); p.ell([x - 8, h * 0.78, x + 8, h * 0.78 + 16], (170, 60, 70), ol=None)
    return p.img()


@functools.lru_cache(maxsize=4)
def seal_badge(w=430, l1='INFINITY', l2='VISION'):
    """A gold rosette with two short words and ribbons (no real logo)."""
    p = Pen(w, int(w * 1.25)); c_ = w / 2
    p.poly([(c_ - 110, c_ + 60), (c_ - 20, c_ + 90), (c_ - 70, w * 1.22), (c_ - 120, w * 1.1), (c_ - 170, w * 1.16)], (46, 88, 170), lw=4)
    p.poly([(c_ + 110, c_ + 60), (c_ + 20, c_ + 90), (c_ + 70, w * 1.22), (c_ + 120, w * 1.1), (c_ + 170, w * 1.16)], (46, 88, 170), lw=4)
    pts = [(c_ + (c_ - 8) * (1 if k % 2 else 0.9) * math.cos(k * math.pi / 20), c_ + (c_ - 8) * (1 if k % 2 else 0.9) * math.sin(k * math.pi / 20)) for k in range(40)]
    p.poly(pts, GOLD, lw=5); p.ell([w * 0.13, w * 0.13, w * 0.87, w * 0.87], (40, 60, 130), lw=5)
    p.text(l1, c_, w * 0.43, int(w * 0.125), (255, 255, 255)); p.text(l2, c_, w * 0.58, int(w * 0.125), GOLD)
    return p.img()


# ---------------------------------------------------------------- under the ground, under the sea (16 Dec 2026, strategy session)
@functools.lru_cache(maxsize=8)
def mine_world(width=1500, deep=1180, lamps=True, bore=None, seed=91):
    """A coal mine cut open: evening sky and headgear (pithead wheel) on top, ground line at y 620, rock layers, a shaft
    and one long gallery whose FLOOR is at y `deep` + 110 (stand small people there, h about 110). bore=x draws an open
    borehole from the surface to the gallery (the 1989 way out); None = no borehole. Shaft centre x = 250."""
    out = sky(width, H, (120, 130, 170), (246, 206, 160)).copy(); r = _rng(seed); p = Pen(width, H); g = 620
    for x, w_, h_ in ((760, 150, 96), (940, 110, 70), (1240, 190, 110)):
        p.rect([x, g - h_, x + w_, g + 6], (176, 150, 136), lw=3); p.rect([x + 20, g - h_ + 24, x + 50, g - h_ + 52], (250, 226, 150), lw=2)
    bands = [(104, 78, 60), (126, 96, 74), (92, 72, 62), (112, 88, 74), (70, 58, 56), (86, 70, 66)]; y = g
    for k in range(9):
        hh = int(r.integers(110, 190)); tilt = int(r.integers(-16, 16))
        p.poly([(-10, y), (width + 10, y + (tilt if k else 0)), (width + 10, H + 10), (-10, H + 10)], bands[k % 6], ol=None); y += hh
    for _ in range(90):
        x, yy, s = r.uniform(0, width), r.uniform(g + 30, H), r.uniform(5, 15)
        p.poly([(x, yy), (x + s * 1.6, yy - s * .4), (x + s * 2, yy + s), (x + s * .4, yy + s * 1.2)], (60, 48, 44), ol=None)
    p.rect([-10, deep - 34, width + 10, deep + 144], (30, 26, 28), ol=None)          # the coal seam
    p.rect([200, g, 300, deep + 110], (18, 16, 20), lw=4)                              # shaft
    p.rect([200, deep, width - 60, deep + 110], (48, 42, 46), ol=(14, 12, 14), lw=5)   # gallery
    for x in range(380, width - 80, 170):                                              # steel roof supports
        p.rect([x, deep + 4, x + 12, deep + 108], (128, 116, 104), lw=2); p.rect([x - 22, deep + 2, x + 34, deep + 14], (128, 116, 104), lw=2)
        if lamps: p.ell([x + 78, deep + 16, x + 94, deep + 32], (255, 226, 140), lw=2)
    if bore is not None: p.rect([bore - 34, g, bore + 34, deep + 6], (206, 190, 160), lw=4)
    for a, b in (((170, g), (238, 330)), ((330, g), (262, 330))): p.line([a, b], (70, 62, 70), 12)
    for yy in (420, 520): p.line([(250 - (yy - 330) * .27 - 8, yy), (250 + (yy - 330) * .27 + 8, yy)], (70, 62, 70), 8)
    p.ell([206, 270, 294, 358], (196, 62, 52), lw=5); p.ell([238, 302, 262, 326], (70, 62, 70), lw=3)
    for k in range(4): p.line([(250, 314), (250 + 38 * math.cos(k * math.pi / 2 + .4), 314 + 38 * math.sin(k * math.pi / 2 + .4))], (70, 62, 70), 5)
    p.line([(250, 358), (250, deep)], (150, 144, 140), 3)
    out.alpha_composite(p.img()); return out


@functools.lru_cache(maxsize=8)
def rescue_capsule(h=300, man=True):
    """A one-man steel rescue capsule on a rope (top centre is the rope's end). man=False leaves it empty."""
    w = int(h * 0.36); p = Pen(w, h); s = h / 300; cx = w / 2
    p.line([(cx, 0), (cx, 34 * s)], (90, 84, 80), 6); p.ell([cx - 12 * s, 18 * s, cx + 12 * s, 42 * s], None, (90, 84, 80), 5)
    p.poly([(cx - 46 * s, 74 * s), (cx - 16 * s, 38 * s), (cx + 16 * s, 38 * s), (cx + 46 * s, 74 * s)], (226, 168, 52), lw=4)
    p.rect([cx - 46 * s, 72 * s, cx + 46 * s, 282 * s], (240, 190, 70), lw=4, r=int(8 * s))
    p.rect([cx - 30 * s, 92 * s, cx + 30 * s, 262 * s], (46, 40, 44), lw=4, r=int(8 * s))
    if man:
        p.rect([cx - 22 * s, 158 * s, cx + 22 * s, 260 * s], (70, 104, 150), lw=3, r=int(8 * s))
        p.ell([cx - 18 * s, 118 * s, cx + 18 * s, 158 * s], SKIN[1], lw=3)
        p.poly([(cx - 22 * s, 132 * s), (cx - 16 * s, 112 * s), (cx + 16 * s, 112 * s), (cx + 22 * s, 132 * s)], (240, 214, 70), lw=3)
        p.ell([cx - 7 * s, 114 * s, cx + 7 * s, 128 * s], (255, 252, 220), lw=2)
    for x in (-38, 38): p.line([(cx + x * s, 80 * s), (cx + x * s, 276 * s)], (170, 120, 36), 3)
    p.poly([(cx - 46 * s, 280 * s), (cx + 46 * s, 280 * s), (cx + 22 * s, 298 * s), (cx - 22 * s, 298 * s)], (150, 106, 40), lw=4)
    return p.img()


@functools.lru_cache(maxsize=4)
def seabed_world(width=1500, seed=95, city='MUMBAI', cables=7):
    """The sea cut open beside a city beach: skyline and sand on the right (x > width - 520), surface at y 640, and `cables`
    undersea cables that run in from the left along the seabed and bunch together as they climb the beach.
    cable_pts(i) gives each cable's path, for moving light pulses along it or drawing a cut."""
    out = sky(width, H, (150, 196, 226), (250, 232, 204)).copy(); r = _rng(seed); p = Pen(width, H)
    x = width - 470
    while x < width:
        bw, bh = int(r.integers(60, 110)), int(r.integers(120, 300)); p.rect([x, 600 - bh, x + bw, 620], (206, 198, 200), ol=(150, 140, 146), lw=3)
        for wy in range(620 - bh, 570, 34):
            for wx in range(x + 12, x + bw - 16, 24): p.rect([wx, wy, wx + 11, wy + 16], (250, 226, 150), ol=None)
        x += bw - 4
    sea = Pen(width, H)
    for k in range(10):
        f = k / 9; sea.rect([-10, 640 + k * 78, width + 10, H + 10], tuple(int(a + (b - a) * f) for a, b in zip((64, 158, 196), (14, 44, 84))), ol=None)
    out.alpha_composite(p.img()); out.alpha_composite(sea.img()); q = Pen(width, H)
    q.poly([(-10, 1290), (300, 1262), (640, 1230), (900, 1080), (1060, 800), (1150, 618), (width + 10, 596), (width + 10, H + 10), (-10, H + 10)], (232, 204, 150), ol=(170, 140, 100), lw=5)
    for _ in range(60):
        x = r.uniform(0, width); y = r.uniform(1330, H); q.ell([x, y, x + 10, y + 6], (206, 176, 126), ol=None)
    q.rect([1206, 548, 1330, 610], (246, 240, 226), lw=4); q.rect([1192, 536, 1344, 554], (196, 62, 52), lw=4)
    for i in range(cables): q.line(cable_pts(i, cables), INK, 15); q.line(cable_pts(i, cables), [(231, 184, 74), (222, 108, 58), (46, 124, 84), (128, 72, 124), (240, 240, 236), (58, 98, 158), (196, 62, 52)][i % 7], 9)
    out.alpha_composite(q.img())
    lb = pill(city, 'dark', 40); out.alpha_composite(lb, (int(1266 - lb.width / 2), 452)); return out


def cable_pts(i, n=7, steps=40):
    """Path of seabed_world()'s cable i, from the open sea (left) to the landing hut on the beach."""
    off = (i - (n - 1) / 2); ctrl = [(-20, 1270 + off * 34), (320, 1240 + off * 30), (640, 1206 + off * 24), (880, 1080 + off * 15), (1050, 800 + off * 9), (1150, 624 + off * 4), (1230, 586 + off * 3)]
    xs = np.linspace(0, len(ctrl) - 1, steps); k = np.arange(len(ctrl))
    return list(zip(np.interp(xs, k, [a for a, _ in ctrl]).tolist(), np.interp(xs, k, [b for _, b in ctrl]).tolist()))


def light_pulses(c, pts, t, n=3, dx=0, col=(255, 250, 210), speed=0.35, upto=1.0):
    """Dots of light running along a path (data in a cable). upto < 1 stops them at a cut."""
    for k in range(n):
        u = (t * speed + k / n) % 1.0
        if u > upto: continue
        x, y = pts[int(u * (len(pts) - 1))]
        overlay(c, lambda d, lay, x=x, y=y: (d.ellipse([x - dx - 17, y - 17, x - dx + 17, y + 17], fill=col + (70,)), d.ellipse([x - dx - 8, y - 8, x - dx + 8, y + 8], fill=col + (255,))))


@functools.lru_cache(maxsize=8)
def vent_fan(w=260, spin=0.0, broken=False):
    """A mine's big ventilation fan. Step `spin` (degrees) to turn it; broken=True bends the blades and greys it."""
    p = Pen(w, w); cx = w / 2; R = w * .46
    p.ell([cx - R, cx - R, cx + R, cx + R], (120, 124, 132) if not broken else (96, 92, 92), lw=6); p.ell([cx - R * .84, cx - R * .84, cx + R * .84, cx + R * .84], (40, 42, 50), lw=4)
    for k in range(6):
        a = math.radians(spin + k * 60 + (22 * (k % 3) if broken else 0)); L = R * (.78 if not broken or k % 2 else .46)
        p.poly([(cx, cx), (cx + L * math.cos(a), cx + L * math.sin(a)), (cx + L * math.cos(a + .42), cx + L * math.sin(a + .42))], (206, 210, 216) if not broken else (130, 122, 118), lw=3)
    p.ell([cx - R * .16, cx - R * .16, cx + R * .16, cx + R * .16], (196, 62, 52), lw=4); return p.img()


# ---------------------------------------------------------------- trade props (17 Dec 2026, India-US tariff reel)
def _flag_more(country, w):
    h = int(w * 0.66); p = Pen(w, h)
    if country == 'usa':
        for i in range(13): p.rect([2, 2 + i * (h - 4) / 13, w - 2, 2 + (i + 1) * (h - 4) / 13], (190, 40, 54) if i % 2 == 0 else (255, 255, 255), ol=None)
        p.rect([2, 2, w * 0.42, 2 + 7 * (h - 4) / 13], (50, 60, 120), ol=None)
        for a in range(4):
            for b in range(3): x, y = w * (0.07 + 0.095 * a), h * (0.1 + 0.16 * b); p.ell([x - w * 0.014, y - w * 0.014, x + w * 0.014, y + w * 0.014], (255, 255, 255), ol=None)
    elif country == 'bangladesh':
        p.rect([2, 2, w - 2, h - 2], (0, 106, 78), ol=None); r = h * 0.32; p.ell([w * 0.45 - r, h / 2 - r, w * 0.45 + r, h / 2 + r], (244, 42, 65), ol=None)
    elif country == 'indonesia':
        p.rect([2, 2, w - 2, h / 2], (206, 17, 38), ol=None); p.rect([2, h / 2, w - 2, h - 2], (255, 255, 255), ol=None)
    elif country in ('vietnam', 'pakistan'):
        if country == 'vietnam': p.rect([2, 2, w - 2, h - 2], (218, 37, 29), ol=None); cx, cy, r, col, off = w / 2, h / 2, h * 0.3, (255, 235, 0), -90
        else:
            p.rect([2, 2, w - 2, h - 2], (1, 65, 28), ol=None); p.rect([2, 2, w * 0.25, h - 2], (255, 255, 255), ol=None)
            R_ = h * 0.28; cx0, cy0 = w * 0.62, h * 0.5; p.ell([cx0 - R_, cy0 - R_, cx0 + R_, cy0 + R_], (255, 255, 255), ol=None); p.ell([cx0 - R_ * 0.68, cy0 - R_ * 1.08, cx0 + R_ * 1.12, cy0 + R_ * 0.72], (1, 65, 28), ol=None)
            cx, cy, r, col, off = w * 0.72, h * 0.34, h * 0.1, (255, 255, 255), -50
        pts = [(cx + (r if k % 2 == 0 else r * 0.4) * math.cos(math.radians(off + 36 * k)), cy + (r if k % 2 == 0 else r * 0.4) * math.sin(math.radians(off + 36 * k))) for k in range(10)]
        p.poly(pts, col, ol=None)
    p.rect([2, 2, w - 2, h - 2], None, lw=3)
    return p.img()


_flag0 = flag
@functools.lru_cache(maxsize=32)
def flag(country='india', w=150):
    """'india', 'uae', 'uzbekistan', and from 17 Dec 2026 'usa', 'bangladesh', 'indonesia', 'vietnam', 'pakistan'."""
    return _flag_more(country, w) if country in ('usa', 'bangladesh', 'indonesia', 'vietnam', 'pakistan') else _flag0(country, w)


@functools.lru_cache(maxsize=64)
def tshirt(col=(250, 248, 240), w=420, mark='india'):
    """A cotton T-shirt; `mark` = a flag on the chest (None for plain)."""
    h = int(w * 0.98); p = Pen(w, h); s = w / 420
    pts = [(140, 14), (170, 34), (210, 42), (250, 34), (280, 14), (330, 34), (412, 128), (350, 184), (318, 152), (322, 400), (98, 400), (102, 152), (70, 184), (8, 128), (90, 34)]
    p.poly([(x * s, y * s) for x, y in pts], col, lw=5)
    dk = tuple(max(0, v - 26) for v in col)
    p.line([(x * s, y * s) for x, y in [(140, 14), (166, 46), (210, 60), (254, 46), (280, 14)]], INK, 4)
    p.line([(x * s, y * s) for x, y in [(102, 152), (110, 120)]], INK, 3); p.line([(x * s, y * s) for x, y in [(318, 152), (310, 120)]], INK, 3)
    p.line([(x * s, y * s) for x, y in [(100, 384), (320, 384)]], dk, 4); p.line([(150 * s, 330 * s), (156 * s, 372 * s)], dk, 4); p.line([(262 * s, 320 * s), (256 * s, 370 * s)], dk, 4)
    im = p.img()
    if mark: f = flag(mark, int(150 * s)); im.alpha_composite(f, (int(210 * s - f.width / 2), int(150 * s)))
    return im


@functools.lru_cache(maxsize=256)
def shirt_runner(col, w, mark, ph):
    """A T-shirt with legs, running to the right. ph = 0..7 (frame of the run cycle)."""
    sh = tshirt(col, w, mark); p = Pen(w, int(w * 1.42)); s = w / 420; a = ph / 8 * 2 * math.pi
    for k, off in ((0, 0.0), (1, math.pi)):
        q = math.sin(a + off); lift = max(0, math.cos(a + off)); hx, hy = (185 + 50 * k) * s, 392 * s
        kx, ky = hx + 46 * q * s, hy + (84 - 22 * lift) * s; fx, fy = kx + (30 * q - 34 * lift) * s, ky + (86 - 40 * lift) * s
        p.line([(hx, hy), (kx, ky), (fx, fy)], INK, 24 * s); p.line([(hx, hy), (kx, ky), (fx, fy)], (198, 140, 100), 15 * s)
        p.rect([fx - 14 * s, fy - 10 * s, fx + 40 * s, fy + 16 * s], (222, 66, 52), lw=3, r=8 * s)
    im = p.img(); im.alpha_composite(sh); return im


@functools.lru_cache(maxsize=32)
def container(label='', w=360, col=(196, 84, 52), fg=(255, 250, 240)):
    """A shipping container, side on, with any text."""
    h = int(w * 0.42); p = Pen(w, h); dk = tuple(max(0, v - 34) for v in col)
    p.rect([3, 3, w - 3, h - 3], col, lw=5, r=4)
    n = max(8, w // 26)
    for k in range(1, n): x = 3 + (w - 6) * k / n; p.line([(x, 14), (x, h - 14)], dk, 4)
    p.rect([3, 3, w - 3, 14], dk, lw=3); p.rect([3, h - 14, w - 3, h - 3], dk, lw=3)
    if label:
        fs = int(h * 0.36)
        while fs > 12 and pfont(fs * S).getlength(label) / S > w - 40: fs -= 1
        tw = pfont(fs * S).getlength(label) / S; p.rect([w / 2 - tw / 2 - 14, h / 2 - fs * 0.72, w / 2 + tw / 2 + 14, h / 2 + fs * 0.72], col, ol=None); p.text(label, w / 2, h / 2, fs, fg)
    return p.img()


@functools.lru_cache(maxsize=4)
def port_world(width=1500, seed=111, ship=True):
    """A container port by day: sea, a loaded ship, a gantry crane, stacked containers, a concrete quay at GROUND."""
    c = sky(width, H, (150, 200, 230), (240, 240, 226)).copy(); r = _rng(seed)
    for i in range(4): c.alpha_composite(cloud(230, i + seed), (int(60 + i * 370), int(280 + (i % 2) * 120)))
    p = Pen(width, H); cols = [(196, 84, 52), (58, 98, 158), (46, 124, 84), (222, 160, 50), (128, 72, 124), (90, 130, 190)]
    p.rect([-10, 1060, width + 10, GROUND], (52, 138, 176), ol=None)
    for k in range(34): y = 1085 + (k * 37) % 250; x = (k * 211) % width; p.line([(x, y), (x + 90, y)], (140, 200, 224), 3)
    if ship:
        x0 = 420; p.poly([(x0, 1010), (x0 + 900, 1010), (x0 + 840, 1150), (x0 + 60, 1150)], (70, 60, 66), lw=5); p.poly([(x0 + 44, 1112), (x0 + 856, 1112), (x0 + 840, 1150), (x0 + 60, 1150)], (176, 52, 44), lw=3)
        p.rect([x0 + 730, 850, x0 + 850, 1010], (244, 242, 236), lw=4)
        for k in range(3): p.rect([x0 + 745 + 34 * k, 872, x0 + 769 + 34 * k, 896], (150, 190, 210), lw=3)
        for i in range(6):
            for j in range(3 - (i % 2)): p.rect([x0 + 60 + i * 108, 962 - j * 48, x0 + 164 + i * 108, 1010 - j * 48], cols[int(r.integers(0, 6))], lw=3)
    for gx in (60, 1120):
        p.rect([gx + 20, 640, gx + 44, GROUND], (222, 120, 46), lw=4); p.rect([gx + 190, 640, gx + 214, GROUND], (222, 120, 46), lw=4); p.rect([gx - 60, 610, gx + 420, 646], (222, 120, 46), lw=4)
        p.line([(gx + 110, 520), (gx - 56, 612)], INK, 5); p.line([(gx + 110, 520), (gx + 410, 612)], INK, 5); p.rect([gx + 100, 512, gx + 122, 612], (222, 120, 46), lw=4); p.rect([gx + 20, 900, gx + 214, 918], (222, 120, 46), lw=4)
        p.line([(gx + 330, 646), (gx + 330, 820)], INK, 4)
    p.rect([-10, GROUND - 26, width + 10, H + 10], (196, 192, 184), ol=None); p.rect([-10, GROUND - 26, width + 10, GROUND - 8], (232, 190, 70), lw=3)
    for k in range(9): p.line([(k * 190 - 40, GROUND + 60), (k * 190 + 60, GROUND + 60)], (170, 166, 158), 5)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=4)
def garment_floor(width=1500, seed=113, wall=(226, 232, 222), sign=''):
    """A garment factory hall: tube lights, windows, rows of sewing tables and cloth rolls. Floor at GROUND."""
    p = Pen(width, H); r = _rng(seed); p.rect([-10, 0, width + 10, 1130], wall, ol=None); p.rect([-10, 1130, width + 10, H + 10], (186, 178, 166), ol=None); p.line([(0, 1130), (width, 1130)], INK, 4)
    for i in range(5):
        x = 60 + i * 300; p.rect([x, 520, x + 200, 800], (176, 210, 226), lw=5); p.line([(x + 100, 520), (x + 100, 800)], INK, 4); p.line([(x, 660), (x + 200, 660)], INK, 4)
        p.line([(x + 60, 260), (x + 60, 380)], INK, 3); p.line([(x + 190, 260), (x + 190, 380)], INK, 3); p.rect([x + 20, 380, x + 230, 404], (255, 252, 224), lw=4, r=8)
    for i in range(6):
        x = 20 + i * 260; col = [(222, 108, 58), (58, 98, 158), (250, 248, 240), (46, 124, 84), (214, 80, 120), (222, 170, 60)][i]
        p.rect([x, 1010, x + 190, 1030], (150, 110, 76), lw=4); p.rect([x + 12, 1030, x + 26, 1140], (110, 84, 64), lw=3); p.rect([x + 164, 1030, x + 178, 1140], (110, 84, 64), lw=3)
        p.rect([x + 60, 930, x + 150, 950], (60, 64, 76), lw=3, r=5); p.rect([x + 130, 940, x + 152, 1010], (60, 64, 76), lw=3); p.rect([x + 62, 945, x + 78, 990], (60, 64, 76), lw=3); p.rect([x + 30, 994, x + 120, 1010], col, lw=3, r=4)
    if sign: p.rect([width / 2 - 300, 430, width / 2 + 300, 500], (46, 124, 84), lw=5, r=8); p.text(sign, width / 2, 465, 38)
    return p.img()


@functools.lru_cache(maxsize=4)
def store_world(width=1500, seed=117, sign='T-SHIRTS'):
    """A clothes store: wall sign, rails of coloured T-shirts, spotlights, wooden floor at GROUND."""
    p = Pen(width, H); p.rect([-10, 0, width + 10, 1250], (238, 226, 208), ol=None); p.rect([-10, 1250, width + 10, H + 10], (188, 142, 100), ol=None)
    for k in range(12): p.line([(k * 140, 1250), (k * 140 - 160, H)], (164, 120, 82), 3)
    p.line([(0, 1250), (width, 1250)], INK, 4); p.rect([-10, 250, width + 10, 300], (70, 64, 70), ol=None)
    for k in range(8): x = 90 + k * 190; p.poly([(x - 22, 300), (x + 22, 300), (x + 34, 340), (x - 34, 340)], (70, 64, 70), lw=3); p.ell([x - 24, 330, x + 24, 350], (255, 240, 180), ol=None)
    im = p.img(); cols = [(222, 108, 58), (58, 98, 158), (250, 248, 240), (46, 124, 84), (214, 80, 120), (222, 170, 60), (120, 126, 140)]
    q = Pen(width, H)
    for y in (760, 1010): q.rect([40, y, width - 40, y + 12], (96, 92, 96), lw=3)
    im.alpha_composite(q.img())
    for j, y in enumerate((770, 1020)):
        for i in range(10): sh = tshirt(cols[(i * 3 + j * 2) % 7], 190, None); im.alpha_composite(sh, (30 + i * 146, y))
    if sign: b = pill(sign, 'dark', 60); im.alpha_composite(b, (width // 2 - b.width // 2, 640))
    return im


@functools.lru_cache(maxsize=4)
def track_world(width=1500, lanes=4, top=700, lane_h=170):
    """A running track seen from the side: stand, hoarding, `lanes` lanes from y=top, finish line at x=960."""
    c = sky(width, H, (140, 196, 230), (236, 240, 230)).copy(); p = Pen(width, H); r = _rng(3)
    p.rect([-10, 430, width + 10, top - 60], (120, 126, 150), lw=4)
    for k in range(5):
        for i in range(64): x = i * 24 + (k % 2) * 12; y = 456 + k * 32; p.ell([x - 10, y - 10, x + 10, y + 10], [(222, 108, 58), (58, 98, 158), (250, 240, 220), (46, 124, 84), (222, 170, 60)][int(r.integers(0, 5))], ol=None)
    p.rect([-10, top - 66, width + 10, top], (46, 124, 84), lw=4)
    p.rect([-10, top, width + 10, top + lanes * lane_h], (204, 100, 74), ol=None); p.rect([-10, top + lanes * lane_h, width + 10, H + 10], (96, 160, 84), ol=None)
    for k in range(lanes + 1): p.line([(0, top + k * lane_h), (width, top + k * lane_h)], (250, 240, 230), 6)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=64)
def receipt(title, rows, total, w=560, hot=-1):
    """A long paper bill. rows = ((label, amount), ...); hot = index of the row to highlight; total = (label, amount)."""
    rh = int(w * 0.135); h = int(w * 0.24 + rh * len(rows) + w * 0.30); p = Pen(w, h)
    z = [(4 + (w - 8) * k / 16, h - (6 if k % 2 else 24)) for k in range(17)]; p.poly([(4, 4), (w - 4, 4)] + z[::-1], (254, 252, 246), lw=4)
    p.text(title, w / 2, w * 0.1, int(w * 0.062), INK); p.line([(30, w * 0.18), (w - 30, w * 0.18)], (150, 146, 138), 3)
    def row(y, a, b, fs, col, anton=False):
        ia = ptext(a, int(fs) * S, col); ib = ptext(b, int(fs * 1.12) * S, col) if not anton else text_img(b, 'anton', int(fs * 1.6) * S, col)
        p.im.alpha_composite(ia, (int(34 * S), int(y * S - ia.height / 2))); p.im.alpha_composite(ib, (int((w - 34) * S - ib.width), int(y * S - ib.height / 2)))
    for i, (a, b) in enumerate(rows):
        y = w * 0.24 + rh * (i + 0.35)
        if i == hot: p.rect([16, y - rh * 0.46, w - 16, y + rh * 0.46], (255, 226, 140), lw=3, r=10)
        row(y, a, b, w * 0.056, INK)
    y0 = w * 0.24 + rh * len(rows); p.line([(30, y0), (w - 30, y0)], (150, 146, 138), 3)
    row(y0 + w * 0.12, total[0], total[1], w * 0.066, (190, 44, 40), True); return p.img()


@functools.lru_cache(maxsize=8)
def cent_coin(size=300, s='10¢'):
    p = Pen(size, size); p.ell([4, 4, size - 4, size - 4], (206, 210, 218), lw=6); p.ell([size * 0.08, size * 0.08, size * 0.92, size * 0.92], None, (150, 156, 166), 4)
    t = text_img(s, 'anton', int(size * 0.36) * S, (70, 74, 84)); p.im.alpha_composite(t, (int(size * S / 2 - t.width / 2), int(size * S / 2 - t.height / 2))); return p.img()


@functools.lru_cache(maxsize=16)
def post_card(name, when, text_, w=880):
    """A generic social post: avatar, name, date, big text (no platform logo)."""
    lines = text_.split(' / '); h = int(150 + 92 * len(lines) + 40); p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (255, 255, 255), lw=5, r=30)
    p.ell([34, 34, 116, 116], (222, 108, 58), lw=4); p.ell([58, 50, 92, 84], (255, 240, 220), ol=None); p.d.chord([(46) * S, (84) * S, (104) * S, (142) * S], 180, 360, fill=(255, 240, 220, 255))
    a = ptext(name, 38 * S, INK); p.im.alpha_composite(a, (140 * S, 30 * S)); a = ptext(when, 28 * S, (130, 126, 120)); p.im.alpha_composite(a, (140 * S, 78 * S))
    for i, l in enumerate(lines): a = ptext(l, 66 * S, INK); p.im.alpha_composite(a, (44 * S, int((146 + 92 * i) * S)))
    return p.img()


# ---------------------------------------------------------------- fog and runways (17 Dec 2026 7 PM, Delhi fog reel)
@functools.lru_cache(maxsize=8)
def _fog_tex(width=2160, h=700, seed=5, col=(226, 230, 234)):
    """A tileable-looking bank of soft fog (blurred noise, denser in the middle)."""
    from PIL import ImageFilter
    r = _rng(seed); a = np.zeros((h, width), np.float32)
    for k, amp in ((5, 0.6), (11, 0.35), (23, 0.2)):
        g = r.random((max(2, k // 2 + 1), k)).astype(np.float32); g[:, -1] = g[:, 0]
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((width, h), Image.BICUBIC); a += amp * np.asarray(im, np.float32) / 255
    a = np.clip((a - 0.25) / 0.75, 0, 1) * np.sin(np.linspace(0.05, math.pi - 0.05, h))[:, None] ** 0.8
    out = np.zeros((h, width, 4), np.uint8); out[..., :3] = col; out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA').filter(ImageFilter.GaussianBlur(14))


def drift_fog(c, t, y=1000, alpha=0.8, speed=26, seed=5, col=(226, 230, 234)):
    """Fog bank drifting slowly sideways, centred on y. Stack 2-3 with different seeds and speeds; draw some behind and some in front of a prop."""
    if alpha <= 0: return
    tex = _fog_tex(2160, 700, seed, col); x = int((t * speed + seed * 97) % 1080)
    part = tex.crop((x, 0, x + W, 700)); y0 = int(y - 350)
    if alpha < 0.999: part = part.copy(); part.putalpha(part.getchannel('A').point(lambda v: int(v * alpha)))
    top = max(0, -y0); part = part.crop((0, top, W, min(700, H - y0)))
    c.alpha_composite(part, (0, max(0, y0)))


def haze(c, a=120, col=(214, 219, 224)):
    """Flat fog over the whole picture (0-255)."""
    if a > 0: overlay(c, lambda d, lay: d.rectangle([0, 0, W, H], fill=tuple(col) + (int(a),)))


@functools.lru_cache(maxsize=160)
def pilot_view(w=1080, h=1200, see=125, eye=6.0, fog=(188, 195, 202), hor=0.42, lens=0.87):
    """What a pilot lined up on the runway sees when visibility is `see` metres, drawn to scale: centre-line lights every 15 m,
    edge lights every 60 m (45 m wide runway), everything fading into fog at `see`. Use two side by side (same `lens`, about 2.3 for narrow panels) to compare visibilities."""
    f = w * lens; yh = h * hor; yy = np.arange(h, dtype=np.float32)
    d = np.where(yy > yh + 0.5, f * eye / np.maximum(yy - yh, 0.5), 1e6)
    vis = np.clip(1 - d / see, 0, 1) ** 0.75
    xx = np.arange(w, dtype=np.float32) - w / 2
    half = 22.5 * f / np.maximum(d, 1e-3)
    on = np.abs(xx)[None, :] < half[:, None]
    ground = np.where(on[..., None], np.array([70, 74, 82], np.float32), np.array([96, 122, 92], np.float32))
    edge = np.abs(np.abs(xx)[None, :] - half[:, None] * 0.96) < np.maximum(1.2, half[:, None] * 0.012)
    ground = np.where(edge[..., None], np.array([236, 236, 236], np.float32), ground)
    img = vis[:, None, None] * ground + (1 - vis[:, None, None]) * np.array(fog, np.float32)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    def lamp(x, dist, col, k=1.0):
        a = clamp(1 - dist / see) ** 0.5
        if a <= 0.02 or dist > see: return
        y = yh + f * eye / dist; X = w / 2 + x * f / dist; r = max(2.5, 0.22 * k * f / dist)
        for m, aa in ((3.2, 0.16), (2.0, 0.3), (1.0, 1.0)):
            dr.ellipse([X - r * m, y - r * m, X + r * m, y + r * m], fill=col + (int(255 * a * aa),))
    for k in range(40, 0, -1): lamp(0, k * 15, (255, 252, 232))
    for k in range(10, 0, -1):
        for s_ in (-1, 1): lamp(s_ * 23.5, k * 60 - 35, (255, 226, 130), 1.5)
    im.alpha_composite(lay); return im


@functools.lru_cache(maxsize=2)
def cockpit_frame():
    """Flight-deck window frame (1080x1920, see-through windscreen from y 300 to 1150) with a panel of generic screens below."""
    p = Pen(W, H)
    dk = (42, 46, 58)
    p.rect([-10, -10, W + 10, 330], dk, lw=4)
    p.poly([(-10, 320), (70, 320), (20, 1120), (-10, 1120)], dk); p.poly([(W + 10, 320), (W - 70, 320), (W - 20, 1120), (W + 10, 1120)], dk)
    p.poly([(-10, 1110), (W + 10, 1110), (W + 10, H + 10), (-10, H + 10)], (54, 60, 74))
    p.rect([-10, 1104, W + 10, 1150], (34, 38, 48), lw=3)
    for k in range(4):
        x = 60 + k * 246; p.rect([x, 1180, x + 222, 1376], (18, 22, 30), lw=4, r=14)
        if k in (0, 3):
            p.rect([x + 14, 1194, x + 208, 1278], (92, 150, 206), ol=None); p.rect([x + 14, 1278, x + 208, 1362], (150, 110, 70), ol=None)
            p.line([(x + 60, 1278), (x + 162, 1278)], (250, 214, 90), 5); p.line([(x + 111, 1262), (x + 111, 1294)], (250, 214, 90), 4)
        else:
            p.arc([x + 40, 1200, x + 182, 1342], 180, 360, (90, 220, 130), 3); p.line([(x + 111, 1340), (x + 111, 1220)], (230, 90, 220), 4)
    return p.img()


@functools.lru_cache(maxsize=2)
def runway_world(width=1500, seed=121):
    """A runway seen from the side on a grey morning: grass, tarmac strip with edge lights, a landing antenna at x ~1130. Wheels touch y 1300."""
    c = sky(width, H, (166, 182, 198), (222, 226, 228)).copy(); p = Pen(width, H)
    for x, h_ in ((60, 90), (190, 130), (330, 80), (980, 110), (1260, 150), (1400, 90)): p.rect([x, 1180 - h_, x + 110, 1200], (182, 190, 198), ol=(160, 168, 178), lw=3)
    p.rect([-10, 1180, width + 10, H], (136, 158, 120), ol=None); p.rect([-10, 1262, width + 10, 1400], (112, 116, 124), ol=None)
    p.rect([-10, 1262, width + 10, 1270], (236, 236, 236), ol=None)
    for x in range(-20, width, 170): p.rect([x, 1340, x + 96, 1350], (236, 236, 236), ol=None)
    for x in range(40, width, 150): p.rect([x - 4, 1244, x + 4, 1264], (90, 90, 96), ol=None); p.ell([x - 10, 1228, x + 10, 1248], (255, 232, 140), (190, 150, 60), 2)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=2)
def ils_mast(h=230):
    """The landing-system antenna: a red and white mast with dishes."""
    w = 110; p = Pen(w, h)
    for k in range(6): p.rect([w / 2 - 9, k * h / 6, w / 2 + 9, (k + 1) * h / 6], (214, 64, 52) if k % 2 == 0 else (248, 246, 240), lw=2.5)
    for y in (0.12, 0.36, 0.6): p.rect([w * 0.08, h * y, w * 0.5 - 8, h * (y + 0.13)], (232, 232, 236), lw=3, r=5)
    return p.img()


@functools.lru_cache(maxsize=4)
def delhi_world(width=1500, seed=123, night=False):
    """Delhi: a big sandstone memorial arch on a lawn, low city blocks and trees. Ground y 1360."""
    c = (night_sky(width, H, 9, 160) if night else sky(width, H, (176, 192, 208), (236, 226, 212))).copy(); p = Pen(width, H); r = _rng(seed)
    x = -20
    while x < width:
        bw, bh = int(r.integers(90, 190)), int(r.integers(120, 320)); col = (40, 44, 70) if night else (196, 200, 206)
        p.rect([x, 1220 - bh, x + bw, 1230], col, ol=(30, 32, 52) if night else (170, 176, 184), lw=3)
        for wy in range(1236 - bh, 1200, 40):
            for wx in range(x + 14, x + bw - 22, 34):
                if r.random() < 0.5: p.rect([wx, wy, wx + 16, wy + 20], (255, 214, 120) if night else (168, 184, 200), ol=None)
        x += bw + int(r.integers(6, 30))
    p.rect([-10, 1220, width + 10, 1370], (70, 92, 70) if night else (150, 172, 120), ol=None)
    p.rect([-10, 1360, width + 10, H], (90, 88, 96) if night else (196, 186, 172), ol=None); p.rect([-10, 1356, width + 10, 1364], INK, ol=None)
    st, sh_ = ((150, 116, 92), (120, 92, 74)) if night else ((222, 184, 142), (190, 150, 112)); cx = 560
    p.rect([cx - 190, 1300, cx + 190, 1360], sh_); p.rect([cx - 160, 820, cx + 160, 1302], st)
    p.rect([cx - 178, 780, cx + 178, 826], sh_); p.rect([cx - 130, 730, cx + 130, 782], st); p.rect([cx - 84, 700, cx + 84, 732], sh_)
    inn = (60, 64, 92) if night else (206, 216, 222)
    p.rect([cx - 76, 1000, cx + 76, 1302], inn); p.d.pieslice([(cx - 76) * S, 924 * S, (cx + 76) * S, 1076 * S], 180, 360, fill=_c(inn), outline=_c(INK), width=8)
    p.rect([cx - 74, 998, cx + 74, 1010], inn, ol=None)
    for sx in (-1, 1): p.rect([cx + sx * 118 - 18, 1080, cx + sx * 118 + 18, 1180], sh_, lw=3)
    for tx in (90, 250, 880, 1060, 1240, 1420):
        p.rect([tx - 9, 1250, tx + 9, 1356], (110, 80, 60), lw=3); p.ell([tx - 62, 1120, tx + 62, 1270], (52, 84, 60) if night else (96, 138, 88), lw=4)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=24)
def cert_tile(kind='runway', ok=None, w=290):
    """A tile with a picture (runway | plane | pilot), a label and a badge: ok True = green tick, False = red cross, None = '?'."""
    h = int(w * 1.28); p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=5, r=26)
    if kind == 'runway':
        p.poly([(w * 0.2, h * 0.62), (w * 0.8, h * 0.62), (w * 0.57, h * 0.12), (w * 0.43, h * 0.12)], (104, 108, 118), lw=4)
        for a, b in ((0.56, 0.48), (0.42, 0.35), (0.3, 0.25), (0.21, 0.17)): p.line([(w / 2, h * a), (w / 2, h * b)], (250, 248, 240), 6)
    elif kind == 'plane':
        j = jet(int(w * 0.86) * S, tail=(70, 110, 170)); p.im.alpha_composite(j, (int((w * S - j.width) / 2), int(h * S * 0.22)))
    else:
        pr = person('office', (36, 44, 74), 1, int(h * 0.78) * S); cr = pr.crop((0, 0, pr.width, int(h * 0.5) * S)); x0 = int((w * S - pr.width) / 2)
        p.im.alpha_composite(cr, (x0, int(h * S * 0.13)))
        hx, hy, k = w / 2, h * 0.13 + h * 0.78 * 0.15, h * 0.78 / 300
        p.rect([hx - 36 * k, hy - 18 * k, hx + 36 * k, hy + 4 * k], (36, 44, 74), lw=3, r=8); p.rect([hx - 40 * k, hy + 3 * k, hx + 40 * k, hy + 13 * k], (20, 24, 40), lw=3, r=5)
        p.ell([hx - 7 * k, hy - 13 * k, hx + 7 * k, hy + 1 * k], GOLD, lw=2)
    p.text(kind.upper(), w / 2, h * 0.75, int(w * 0.13), INK)
    bx, by, br = w * 0.5, h * 0.895, w * 0.095; col = {True: (46, 160, 90), False: (220, 62, 62), None: (150, 146, 138)}[ok]
    p.ell([bx - br, by - br, bx + br, by + br], col, lw=3)
    if ok is True: p.line([(bx - br * .5, by), (bx - br * .1, by + br * .42), (bx + br * .55, by - br * .42)], (255, 255, 255), 6)
    elif ok is False: p.line([(bx - br * .42, by - br * .42), (bx + br * .42, by + br * .42)], (255, 255, 255), 6); p.line([(bx + br * .42, by - br * .42), (bx - br * .42, by + br * .42)], (255, 255, 255), 6)
    else: p.text('?', bx, by, int(br * 1.3))
    return p.img()


def radio_waves(c, x, y, t, n=3, r0=40, gap=46, a0=-35, a1=35, col=(255, 214, 90)):
    """Arcs pulsing outwards from (x, y) between two angles (a transmitter, or 'it's listening')."""
    def fn(d, lay):
        for k in range(n):
            f = (t * 0.9 + k / n) % 1; r = r0 + gap * n * f
            d.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col + (int(255 * (1 - f)),), width=9)
    overlay(c, fn)


# ---------------------------------------------------------------- props (17 Dec 2026, strategy session): a ticket's money, parachutes
@functools.lru_cache(maxsize=24)
def popcorn_tub(h=380, tag='', col=(206, 54, 50), seed=131):
    """A striped popcorn tub piled high; tag = a price or word on a round label (generic, no cinema's name)."""
    w = int(h * 0.82); p = Pen(w, h); k = h / 380; cx = w / 2; top = 130 * k; r = _rng(seed)
    for row, (n, y, s) in enumerate(((5, 60, 70), (6, 92, 92), (7, 122, 112))):              # the pile, back to front
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * 2 * s * k / (n - 1) * 1.12; y0 = (y + r.uniform(-9, 9)) * k; q = r.uniform(25, 31) * k
            p.ell([x - q, y0 - q, x + q, y0 + q], [(255, 246, 214), (255, 236, 178), (252, 224, 148)][int(r.integers(0, 3))], ol=(176, 132, 62), lw=3)
            p.ell([x - q * .34, y0 - q * .3, x + q * .2, y0 + q * .24], (255, 252, 236), ol=None)
    def edge(u, y): f = (y - top) / (h - 8 * k - top); half = (142 - 34 * f) * k; return cx - half + 2 * half * u
    for i in range(7):
        a, b = i / 7, (i + 1) / 7
        p.poly([(edge(a, top), top), (edge(b, top), top), (edge(b, h - 8 * k), h - 8 * k), (edge(a, h - 8 * k), h - 8 * k)], col if i % 2 == 0 else (252, 246, 236), ol=None)
    p.line([(edge(0, top), top), (edge(0, h - 8 * k), h - 8 * k), (edge(1, h - 8 * k), h - 8 * k), (edge(1, top), top), (edge(0, top), top)], INK, max(3, int(6 * k)))
    if tag:
        cy = top + 130 * k; q = 74 * k; p.ell([cx - q, cy - q, cx + q, cy + q], (255, 226, 130), lw=4)
        t = text_img(tag, 'anton', int(64 * k * S), INK); m = q * 1.6 * S
        if t.width > m: t = t.resize((int(m), int(t.height * m / t.width)), Image.LANCZOS)
        p.im.alpha_composite(t, (int(cx * S - t.width / 2), int(cy * S - t.height / 2)))
    return p.img()


def split_note(parts, shown=1.0, w=900, h=230, gap=26):
    """A ticket (or any price) cut into labelled slices that slide apart. parts = [(label, value_text, share, colour), ...]
    with shares adding to 1; shown 0 = one whole strip, 1 = fully apart. Labels sit under the slices once apart."""
    n = len(parts); g = gap * clamp(shown); im_w = int(w + gap * (n - 1)); p = Pen(im_w, h + 90); x = (im_w - w - g * (n - 1)) / 2
    tot = sum(a[2] for a in parts)
    for lab, val, share, col in parts:
        sw = w * share / tot; p.rect([x + 3, 6, x + sw - 3, h - 6], col, lw=5, r=12)
        fg = INK if sum(col[:3]) > 420 else WHITE; t = text_img(val, 'anton', int(84 * S), fg); m = (sw - 24) * S
        if t.width > m: t = t.resize((int(m), max(1, int(t.height * m / t.width))), Image.LANCZOS)
        p.im.alpha_composite(t, (int((x + sw / 2) * S - t.width / 2), int(h / 2 * S - t.height / 2)))
        if shown > 0.6: p.text(lab, x + sw / 2, h + 40, 30 if sw > 150 else 24, INK)
        x += sw + g
    return p.img()


@functools.lru_cache(maxsize=48)
def parachute(w=360, open_=1.0, cols=((236, 120, 44), (250, 246, 236))):
    """One round parachute seen from the side. open_ 0.25 = reefed (a narrow bulb), 0.6 = half open, 1 = full. Lines meet at the bottom centre."""
    h = int(w * 1.25); p = Pen(w, h); cx = w / 2; o = max(0.16, min(1.0, open_)); half = w * 0.47 * o; dome = w * (0.60 - 0.16 * o); y0 = dome + w * 0.04
    pts = [(cx + half * math.cos(a), y0 - dome * math.sin(a)) for a in [math.pi * i / 40 for i in range(41)]]
    n = 8
    for i in range(n):                                                                       # gores
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        L = [(cx + a * half * math.cos(v), y0 - dome * math.sin(v)) for v in [math.pi / 2 * j / 16 for j in range(17)]]
        R = [(cx + b * half * math.cos(v), y0 - dome * math.sin(v)) for v in [math.pi / 2 * j / 16 for j in range(17)]]
        p.poly(L + R[::-1], cols[i % 2], ol=None); x0, x1 = cx + a * half, cx + b * half
        p.ell([x0, y0 - 9 * o, x1, y0 + 13 * o], cols[i % 2], ol=None); p.line([((x0 + x1) / 2, y0 + 8 * o), (cx, h - 4)], (90, 86, 84), 2)
    p.line(pts, INK, 5); p.line([(cx - half, y0), (cx - half, y0 + 4)], INK, 5); p.line([(cx + half, y0), (cx + half, y0 + 4)], INK, 5)
    return p.img()


@functools.lru_cache(maxsize=8)
def crew_capsule(w=240, scorched=False, mark='india'):
    """A generic crew capsule (a blunt cone with two windows and a flag); scorched=True browns the heat shield after re-entry."""
    h = int(w * 0.92); p = Pen(w, h); k = w / 240; cx = w / 2; body = (206, 198, 188) if scorched else (238, 240, 244)
    p.poly([(cx - 44 * k, 14 * k), (cx + 44 * k, 14 * k), (w - 12 * k, h - 46 * k), (12 * k, h - 46 * k)], body, lw=5)
    p.rect([cx - 50 * k, 6 * k, cx + 50 * k, 26 * k], (150, 154, 164), lw=4, r=6)
    p.poly([(8 * k, h - 48 * k), (w - 8 * k, h - 48 * k), (w - 34 * k, h - 10 * k), (34 * k, h - 10 * k)], (92, 60, 44) if scorched else (70, 74, 86), lw=5)
    for x in (cx - 42 * k, cx + 42 * k): p.ell([x - 17 * k, 84 * k, x + 17 * k, 118 * k], (110, 176, 214), lw=4)
    f = flag(mark, int(62 * k) * S); p.im.alpha_composite(f, (int(cx * S - f.width / 2), int(126 * k * S)))
    return p.img()


def capsule_under(opens=(1.0, 1.0, 1.0), w=300, cap_w=220, scorched=True, mark='india', sway=0.0, lean=40):
    """The capsule hanging under one to three main parachutes, each with its own open_ (0.2 = collapsed or reefed); every line meets at
    the capsule's top. Animate opens for a staged opening and sway (degrees) for the swing. Returns one image."""
    n = len(opens); chutes = [parachute(w, round(o, 2)) for o in opens]; ch = chutes[0].height; W_ = int(w * (1.0 if n == 1 else 2.5) + 60)
    cap = crew_capsule(cap_w, scorched, mark); cx = W_ / 2; jy = ch + 30; im = Image.new('RGBA', (W_, int(jy + cap.height + 10)), (0, 0, 0, 0))
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):                           # outer ones first, the middle one in front
        th = -(i - (n - 1) / 2) * lean + sway; a = math.radians(th); d = ch / 2 - 4; r = chutes[i].rotate(th, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(r, (max(0, int(cx - d * math.sin(a) - r.width / 2)), max(0, int(jy - 8 - d * math.cos(a) - r.height / 2))))
    ImageDraw.Draw(im).line([(cx, jy - 12), (cx, jy + 8)], fill=(90, 86, 84, 255), width=6); im.alpha_composite(cap, (int(cx - cap.width / 2), int(jy)))
    return im


# ---------------------------------------------------------------- undersea cables (18 Dec 2026 1:30 PM, internet beach reel)
@functools.lru_cache(maxsize=2)
def sea_section(width=1500, seed=141, surface=620, floor=1250):
    """The open sea cut open: sky, a surface line at `surface`, blue getting darker, a sandy floor at `floor`. No land."""
    c = sky(width, H, (150, 196, 226), (238, 240, 232)).copy(); r = _rng(seed)
    for i in range(5): c.alpha_composite(cloud(230, i + seed), (int(40 + i * 310), int(270 + (i % 2) * 110)))
    p = Pen(width, H)
    for k in range(12):
        f = k / 11; p.rect([-10, surface + k * (floor - surface) / 12, width + 10, H + 10], tuple(int(a + (b - a) * f) for a, b in zip((70, 164, 200), (12, 40, 80))), ol=None)
    p.poly([(-10, floor)] + [(x, floor + 14 * math.sin(x * 0.011 + 1)) for x in range(0, width + 60, 50)] + [(width + 10, H + 10), (-10, H + 10)], (206, 178, 126), ol=(150, 122, 86), lw=5)
    for _ in range(50): x, y = r.uniform(0, width), r.uniform(floor + 40, H); p.ell([x, y, x + 12, y + 7], (180, 150, 104), ol=None)
    for _ in range(7):
        x = r.uniform(20, width - 40); p.line([(x, floor + 8), (x + 8, floor - 30), (x - 4, floor - 66)], (60, 130, 100), 7); p.line([(x + 16, floor + 8), (x + 24, floor - 22), (x + 16, floor - 46)], (60, 130, 100), 6)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=8)
def cable_ship(w=560, col=(40, 66, 110), mark=None, ghost=False):
    """A cable repair ship: bow sheave on the right, bridge, a big drum of spare cable. Waterline at 0.86 of its height.
    mark='india' flies a flag; ghost=True is a dashed white outline (a ship that isn't there)."""
    h = int(w * 0.56); p = Pen(w, h); u = w / 560
    hull = [(14 * u, 178 * u), (500 * u, 178 * u), (546 * u, 150 * u), (500 * u, 272 * u), (52 * u, 272 * u)]
    if ghost:
        def dash(a, b):
            n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 22))
            for k in range(0, n, 2): p.line([(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)], (255, 255, 255), 6)
        for k in range(5): dash(hull[k], hull[(k + 1) % 5])
        br = [(300 * u, 178 * u), (300 * u, 76 * u), (420 * u, 76 * u), (420 * u, 178 * u)]
        for k in range(3): dash(br[k], br[k + 1])
        return p.img()
    p.rect([300 * u, 76 * u, 430 * u, 180 * u], (246, 246, 242), lw=4); p.rect([322 * u, 34 * u, 414 * u, 78 * u], (246, 246, 242), lw=4)
    for k in range(4): p.rect([(330 + k * 21) * u, 46 * u, (345 + k * 21) * u, 62 * u], (120, 176, 206), ol=None)
    for k in range(4): p.ell([(314 + k * 28) * u, 108 * u, (330 + k * 28) * u, 124 * u], (120, 176, 206), lw=3)
    p.ell([110 * u, 66 * u, 236 * u, 192 * u], (222, 128, 48), lw=5); p.ell([146 * u, 102 * u, 200 * u, 156 * u], (246, 230, 200), lw=4)
    for r_ in (12, 24): p.arc([(110 + r_) * u, (66 + r_) * u, (236 - r_) * u, (192 - r_) * u], 0, 360, (170, 92, 30), 3)
    p.line([(60 * u, 178 * u), (60 * u, 60 * u), (128 * u, 40 * u)], INK, 7); p.poly(hull, col, lw=5)
    p.poly([(38 * u, 236 * u), (514 * u, 236 * u), (500 * u, 272 * u), (52 * u, 272 * u)], (186, 54, 46), lw=3)
    p.ell([506 * u, 122 * u, 552 * u, 168 * u], (240, 196, 70), lw=4); p.ell([522 * u, 138 * u, 536 * u, 152 * u], INK, ol=None)
    im = p.img()
    if mark:
        f = flag(mark, int(70 * u)); q = Pen(w, h); q.line([(368 * u, 36 * u), (368 * u, 2 * u)], INK, 4); im.alpha_composite(q.img()); im.alpha_composite(f, (int(372 * u), 0))
    return im


@functools.lru_cache(maxsize=4)
def grapnel(h=150):
    """The many-armed hook a repair ship drags along the seabed."""
    w = int(h * 0.9); p = Pen(w, h); m = w / 2; g = (214, 218, 226)
    p.ell([m - 12, 2, m + 12, 26], None, lw=7); p.rect([m - 9, 24, m + 9, h * 0.78], g, lw=4)
    for s in (-1, 1):
        p.line([(m, h * 0.78), (m + s * w * 0.26, h * 0.93), (m + s * w * 0.42, h * 0.74), (m + s * w * 0.42, h * 0.56)], INK, 18); p.line([(m, h * 0.78), (m + s * w * 0.26, h * 0.93), (m + s * w * 0.42, h * 0.74), (m + s * w * 0.42, h * 0.57)], g, 10)
    p.line([(m, h * 0.7), (m, h * 0.97)], INK, 18); p.line([(m, h * 0.7), (m, h * 0.96)], g, 10); return p.img()


@functools.lru_cache(maxsize=4)
def anchor(h=260, col=(84, 92, 108)):
    w = int(h * 0.86); p = Pen(w, h); m = w / 2
    p.ell([m - h * .08, 3, m + h * .08, h * .16 + 3], None, lw=h * .035); p.rect([m - h * .035, h * .16, m + h * .035, h * .86], col, lw=4); p.rect([m - h * .2, h * .22, m + h * .2, h * .28], col, lw=4, r=5)
    p.arc([w * .06, h * .18, w * .94, h * .94], 18, 162, INK, h * .085); p.arc([w * .075, h * .195, w * .925, h * .925], 18, 162, col, h * .055)
    for s in (-1, 1): p.poly([(m + s * w * .47, h * .50), (m + s * w * .27, h * .70), (m + s * w * .48, h * .74)], col, lw=4)
    return p.img()


@functools.lru_cache(maxsize=4)
def trawler(w=360):
    """A small fishing boat, bow on the right. Waterline at 0.88 of its height."""
    h = int(w * .72); p = Pen(w, h); u = w / 360
    p.line([(120 * u, 160 * u), (120 * u, 10 * u)], INK, 6); p.line([(120 * u, 24 * u), (26 * u, 130 * u)], INK, 5); p.rect([160 * u, 78 * u, 250 * u, 166 * u], (250, 244, 226), lw=4); p.rect([150 * u, 66 * u, 262 * u, 84 * u], (46, 124, 84), lw=4)
    p.rect([176 * u, 98 * u, 206 * u, 126 * u], (130, 186, 212), lw=3); p.rect([214 * u, 98 * u, 240 * u, 126 * u], (130, 186, 212), lw=3)
    p.poly([(10 * u, 160 * u), (300 * u, 160 * u), (350 * u, 132 * u), (304 * u, 246 * u), (48 * u, 246 * u)], (200, 84, 48), lw=5); p.poly([(18 * u, 176 * u), (336 * u, 176 * u), (332 * u, 190 * u), (22 * u, 190 * u)], (250, 244, 226), lw=3); return p.img()


@functools.lru_cache(maxsize=4)
def cable_cutaway(w=820, h=150):
    """An undersea cable opened in steps: black sheath, steel wires, copper tube, coloured glass fibres. A simplified drawing."""
    p = Pen(w, h + 8); m = h / 2 + 4
    for x, hh, col in ((w * .80, h * .20, (250, 248, 240)), (w * .66, h * .40, (212, 124, 66)), (w * .50, h * .72, (176, 184, 196)), (w * .34, h, (44, 44, 52))):
        pass
    cols = [(64, 160, 240), (250, 190, 60), (90, 200, 120), (240, 90, 90)]
    for k, cc in enumerate(cols): y = m - h * .075 + k * h * .05; p.line([(w * .6, y), (w * .86, y), (w * .99, y + (k - 1.5) * h * .16)], cc, 6)
    p.rect([w * .5, m - h * .2, w * .80, m + h * .2], (212, 124, 66), lw=4, r=8)
    p.rect([w * .3, m - h * .36, w * .64, m + h * .36], (176, 184, 196), lw=4, r=8)
    for k in range(1, 5): y = m - h * .36 + k * h * .144; p.line([(w * .31, y), (w * .635, y)], (120, 128, 142), 4)
    p.rect([-12, m - h / 2, w * .46, m + h / 2], (44, 44, 52), ol=(16, 16, 20), lw=5, r=10); p.rect([0, m - h * .36, w * .44, m - h * .22], (92, 92, 104), ol=None, r=8); return p.img()


@functools.lru_cache(maxsize=4)
def garden_hose(w=820, h=150):
    """A straight length of green garden hose with a brass nozzle, drawn at the same thickness as cable_cutaway()."""
    p = Pen(w, h + 8); m = h / 2 + 4; p.rect([-12, m - h / 2, w * .74, m + h / 2], (70, 168, 92), ol=(30, 84, 50), lw=5, r=10)
    for f in (-.28, .02, .3): p.rect([0, m + h * f - 5, w * .73, m + h * f + 5], (240, 214, 80), ol=None)
    p.rect([w * .72, m - h * .42, w * .82, m + h * .42], (214, 160, 60), lw=5, r=8); p.poly([(w * .82, m - h * .3), (w * .97, m - h * .14), (w * .97, m + h * .14), (w * .82, m + h * .3)], (214, 160, 60), lw=5); return p.img()


def spark(c, x, y, t, r=46):
    """A flickering electric-style burst: marks where a cable has snapped."""
    k = int(t * 12) % 3; pts = []
    for i in range(16):
        a = i / 16 * 2 * math.pi + k * 0.2; q = r * ((1.0 if i % 2 == 0 else 0.45) + 0.12 * ((i * 7 + k * 5) % 3 - 1)); pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    overlay(c, lambda d, lay: (d.ellipse([x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5], fill=(255, 90, 60, 70)), d.polygon(pts, fill=(255, 226, 90, 255), outline=(214, 60, 44, 255)), d.line(pts + [pts[0]], fill=(214, 60, 44, 255), width=6)))


def sea_board(width=W):
    """A plain sea-blue board with a soft grid, for route sketches that are not maps to scale."""
    return _sea_board(width)


@functools.lru_cache(maxsize=2)
def _sea_board(width):
    c = Image.new('RGBA', (width, H), (176, 212, 226, 255)); p = Pen(width, H)
    for k in range(0, H, 120): p.line([(0, k), (width, k)], (160, 200, 216), 3)
    for k in range(0, width, 120): p.line([(k, 0), (k, H)], (160, 200, 216), 3)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=16)
def land_blob(name, w=300, h=170, col=(236, 220, 178), seed=1, size=44):
    """A rounded patch of land with a place name on it, for sea_board() sketches."""
    r = _rng(seed); p = Pen(w, h); pts = [(w / 2 + (w / 2 - 8) * math.cos(a) * r.uniform(.84, 1), h / 2 + (h / 2 - 8) * math.sin(a) * r.uniform(.84, 1)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    p.poly(pts, col, lw=5); p.text(name, w / 2, h / 2, size, INK); return p.img()


def curve(pts, n=60):
    """Smooth path through points (Catmull-Rom), for cable routes and light_pulses()."""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c_, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in np.linspace(0, 1, max(4, n // (len(pts) - 1)), endpoint=False):
            out.append(tuple(0.5 * (2 * b[j] + (c_[j] - a[j]) * s + (2 * a[j] - 5 * b[j] + 4 * c_[j] - d[j]) * s * s + (3 * b[j] - a[j] - 3 * c_[j] + d[j]) * s ** 3) for j in (0, 1)))
    return out + [tuple(pts[-1])]


# ---------------------------------------------------------------- more props (18 Dec 2026, Rohit's 400 sixes reel)
def white_ball(w=90):
    """The white ball used in one-day cricket."""
    return cricket_ball(w, (248, 246, 238), (60, 110, 80))


@functools.lru_cache(maxsize=128)
def six_grid(shown, total=400, cols=25, w=900, split=None, low=(120, 160, 214), high=GOLD, title='', glow=0):
    """A wall of small balls, one per six: `shown` are filled, the rest up to `total` are empty slots.
    split=n colours the first n balls `low` and the others `high`; glow=1 lights the empty slots. Dark card."""
    rows_ = -(-total // cols); step = (w - 60) / cols; d_ = step * 0.82
    top = 84 if title else 30; h = int(top + rows_ * step + 30); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (20, 22, 32, 236), ol=GOLD, lw=4, r=26)
    if title: p.text(title, w / 2, 48, 36, (240, 236, 224))
    for i in range(total):
        x = 30 + (i % cols) * step + step / 2; y = top + (i // cols) * step + step / 2; b = [x - d_ / 2, y - d_ / 2, x + d_ / 2, y + d_ / 2]
        if i < shown:
            col = (248, 246, 238) if split is None else (low if i < split else high)
            p.ell(b, col, ol=(12, 12, 16), lw=1.5)
            if d_ > 18: p.arc([x - d_ * .1, y - d_ * .5, x + d_ * .7, y + d_ * .5], 130, 230, (90, 120, 96) if split is None else (12, 12, 16), 1.5)
        elif glow: p.ell([b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3], (255, 214, 90, 90), ol=GOLD, lw=4)
        else: p.ell([b[0] + 2, b[1] + 2, b[2] - 2, b[3] - 2], (44, 48, 64), ol=(84, 90, 110), lw=1.5)
    return p.img()


ORDER_ROW = 66
@functools.lru_cache(maxsize=32)
def order_card(names=(), w=460, title='BATTING ORDER', hot=(), hot_label=''):
    """A batting order, 1 to 11. names = ((slot, text), ...) printed in those slots; hot = slots drawn gold.
    Slide a player's token over it with order_y(slot): the card is pasted centred at (cx, cy)."""
    h = 90 + 11 * ORDER_ROW + 16; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    p.text(title, w / 2, 48, 36, INK); nm = dict(names)
    for k in range(11):
        y = 90 + k * ORDER_ROW
        p.rect([18, y + 4, w - 18, y + ORDER_ROW - 4], (250, 222, 140) if k + 1 in hot else (238, 232, 220), ol=(196, 186, 170), lw=2, r=12)
        p.text(str(k + 1), 50, y + ORDER_ROW / 2, 30, (120, 108, 96))
        if k + 1 in nm: p.text(nm[k + 1], w / 2 + 20, y + ORDER_ROW / 2, 32, INK)
        elif k + 1 in hot and hot_label: p.text(hot_label, w / 2 + 20, y + ORDER_ROW / 2, 30, (150, 110, 30))
    return p.img()


def order_y(slot, cy):
    """Screen y of a slot (may be fractional, to slide a token) on an order_card pasted centred at cy."""
    h = 90 + 11 * ORDER_ROW + 16
    return cy - h / 2 + 90 + (slot - 0.5) * ORDER_ROW


# fielders seen from above: (inside x, y), (deep x, y) around the pitch; the first two are always deep
_FIELD = (((-250, -270), (-250, -270)), ((318, -170), (318, -170)), ((-46, -168), (-372, 70)), ((-150, -70), (-150, -70)),
          ((-160, 70), (-160, 70)), ((-80, 170), (-160, 344)), ((80, 170), (170, 340)), ((160, 70), (160, 70)), ((150, -80), (150, -80)))
@functools.lru_cache(maxsize=2)
def _field_bg(r=430):
    p = Pen(2 * r + 20, 2 * r + 20); c0 = r + 10
    p.ell([10, 10, 2 * r + 10, 2 * r + 10], (98, 172, 86), ol=(250, 248, 240), lw=8)
    rx, ry = 200, 250; pts = []
    for k in range(0, 181, 6): pts.append((c0 - rx * math.cos(math.radians(k)), c0 - (ry - rx) - rx * math.sin(math.radians(k))))
    for k in range(0, 181, 6): pts.append((c0 + rx * math.cos(math.radians(k)), c0 + (ry - rx) + rx * math.sin(math.radians(k))))
    pts.append(pts[0])
    p.poly(pts, (112, 186, 98), ol=None)
    for k in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        if abs(ay - by) > 60:      # the straight sides, dashed to match
            for m in range(0, 5, 2): p.line([(ax, ay + (by - ay) * (m + .5) / 5), (ax, ay + (by - ay) * (m + 1.5) / 5)], (255, 255, 255), 6)
        elif k % 2 == 0: p.line([pts[k], pts[k + 1]], (255, 255, 255), 6)
    p.rect([c0 - 22, c0 - 92, c0 + 22, c0 + 92], (222, 200, 150), ol=(170, 146, 104), lw=3)
    for yy in (-80, 80): p.line([(c0 - 18, c0 + yy), (c0 + 18, c0 + yy)], (255, 255, 255), 4)
    return p.img()


@functools.lru_cache(maxsize=8)
def _dot(col, d_=40):
    p = Pen(d_ + 6, d_ + 6); p.ell([3, 3, d_ + 3, d_ + 3], col, ol=(20, 24, 36), lw=4); return p.img()


def field_top(c, cx, cy, spread=0.0, t=0.0, scale=1.0):
    """A cricket ground from above with the 30-yard circle, a batter, bowler, keeper and nine fielders.
    spread=0: overs 1-10 (two outside the circle); spread=1: the last ten overs (five outside). Outside = red."""
    paste(c, _field_bg(), cx, cy, scale=scale)
    for x, y in ((0, -140), (0, 120)): paste(c, _dot((40, 90, 170)), cx + x * scale, cy + y * scale, scale=scale)
    paste(c, _dot(GOLD, 46), cx, cy - 66 * scale, scale=scale)
    for k, (a, b) in enumerate(_FIELD):
        q = eio(spread); x = a[0] + (b[0] - a[0]) * q; y = a[1] + (b[1] - a[1]) * q
        out = k < 2 or (a != b and q > 0.6)
        paste(c, _dot((214, 64, 52) if out else (40, 90, 170)), cx + x * scale, cy + y * scale, scale=scale * ((1.15 + 0.1 * math.sin(t * 6)) if out else 1))


def lofted(c, x0, y0, x1, y1, q, size=70, trail=8):
    """A ball hit high from (x0, y0) to (x1, y1): it swells in mid-air, with a shadow and a dotted trail (q 0-1)."""
    if q <= 0: return
    q = min(1, q)
    for k in range(int(q * trail * 2)):
        u = k / (trail * 2); paste(c, _dot((255, 255, 255), 12), x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, alpha=0.75)
    x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q; up = math.sin(q * math.pi)
    paste(c, _dot((30, 60, 30), 30), x + 26 * up, y + 34 * up, alpha=0.35)
    paste(c, white_ball(size), x, y, scale=0.55 + 0.75 * up, rot=-q * 400)


@functools.lru_cache(maxsize=64)
def overs_bar(name, a, b, w=820, col=GOLD, total=50):
    """A 50-over innings as cells; cells a..b are filled (the overs someone gets to bat)."""
    h = 130; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (20, 22, 32, 240), ol=GOLD, lw=4, r=22)
    im_ = ptext(name, 36 * S, (240, 236, 224)); p.im.alpha_composite(im_, (28 * S, 14 * S))
    st = (w - 56) / total
    for k in range(total): p.rect([28 + k * st + 1, 74, 28 + (k + 1) * st - 1, 108], col if a <= k < b else (58, 62, 80), ol=None, r=3)
    return p.img()


@functools.lru_cache(maxsize=32)
def _plate(s, size, col):
    im = text_img(s, 'anton', size, col); w, h = im.width + 56, im.height + 26; p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (252, 250, 246), ol=col, lw=9, r=14); out = p.img(); out.alpha_composite(im, (28, 11)); return out


def fstamp(c, s, cx, cy, t, t0, size=110, col=RED, rot=-6, dur=0.3):
    """reel.stamp() on a solid cream plate: use it over busy scenes (a crowd), where the see-through stamp can't be read."""
    q = clamp((t - t0) / dur)
    if q > 0: paste(c, _plate(s, size, col), cx, cy, scale=2.2 - 1.2 * eo(q), alpha=eo(q * 1.5), rot=rot)


# ---------------------------------------------------------------- sugar and fuel (18 Dec 2026 strategy session, for the sugar-import reel)
@functools.lru_cache(maxsize=16)
def sugarcane(h=620, n=5, dry=False, seed=151):
    """A clump of sugarcane, base at the bottom edge. dry=True = a thirsty, yellowed crop (poor rain)."""
    w = int(h * 0.62); p = Pen(w, h); r = _rng(seed)
    stalk, joint, leaf = ((186, 160, 84), (128, 100, 48), (176, 158, 84)) if dry else ((146, 168, 74), (92, 112, 44), (74, 142, 70))
    for i in range(n):
        bx = w * (0.24 + 0.52 * i / max(1, n - 1)); tx = bx + (i - (n - 1) / 2) * w * 0.045; top = h * r.uniform(0.22, 0.32); sw = h * 0.034
        for k in range(5):                                                                     # long leaves from the top, drooping more when dry
            side = -1 if k % 2 else 1; L = h * r.uniform(0.20, 0.30); drop = L * (0.75 if dry else 0.28) * (0.6 + 0.2 * k)
            x1, y1 = tx + side * L * 0.55, top - L * (0.28 if dry else 0.62); x2, y2 = tx + side * L, y1 + drop
            p.poly([(tx - 4, top + 8), (x1, y1 - 6), (x2, y2), (x1 - side * 4, y1 + 14), (tx + 4, top + 22)], leaf, lw=3)
        p.poly([(bx - sw, h - 4), (bx + sw, h - 4), (tx + sw * .85, top), (tx - sw * .85, top)], stalk, lw=4)
        for k in range(1, 8):
            f = k / 8; y = h - 4 - (h - 4 - top) * f; x = bx + (tx - bx) * f; p.line([(x - sw, y), (x + sw, y)], joint, 5)
    return p.img()


@functools.lru_cache(maxsize=32)
def sugar_sack(label='SUGAR', w=300, sub='', col=(244, 236, 218), mark=(196, 84, 52)):
    """A stitched sack with any label (a generic sack, no brand); sub = a small second line, e.g. '50 kg'."""
    h = int(w * 1.22); p = Pen(w, h); k = w / 300
    p.poly([(24 * k, 46 * k), (276 * k, 46 * k), (292 * k, 150 * k), (284 * k, h - 26 * k), (262 * k, h - 5), (38 * k, h - 5), (16 * k, h - 26 * k), (8 * k, 150 * k)], col, lw=5)
    p.poly([(24 * k, 46 * k), (12 * k, 8 * k), (60 * k, 24 * k), (240 * k, 24 * k), (288 * k, 8 * k), (276 * k, 46 * k)], col, lw=5)
    for x in range(34, 270, 20): p.line([(x * k, 42 * k), ((x + 10) * k, 54 * k)], mark, 4 * k)
    p.rect([34 * k, 118 * k, 266 * k, 262 * k], None, mark, 5 * k, r=10 * k)
    t = text_img(label, 'anton', int(88 * k * S), mark); m = 204 * k * S
    if t.width > m: t = t.resize((int(m), int(t.height * m / t.width)), Image.LANCZOS)
    cy = (172 if sub else 190) * k; p.im.alpha_composite(t, (int(w / 2 * S - t.width / 2), int(cy * S - t.height / 2)))
    if sub: p.text(sub, w / 2, 234 * k, int(30 * k), INK)
    return p.img()


@functools.lru_cache(maxsize=32)
def sugar_jar(level=1.0, h=420, tag=''):
    """A steel-lidded glass jar of sugar, from a kitchen shelf. level 0-1 = how full; tag = a price on a round label."""
    w = int(h * 0.72); p = Pen(w, h); k = h / 420; l, r_, top, bot = 18 * k, w - 18 * k, 74 * k, h - 8
    p.rect([l, top, r_, bot], (222, 236, 242, 150), lw=5, r=34 * k)
    if level > 0.02:
        y = bot - 12 * k - (bot - top - 46 * k) * clamp(level); rr = _rng(152)
        p.rect([l + 12 * k, y + 14 * k, r_ - 12 * k, bot - 10 * k], (252, 250, 244), ol=None, r=24 * k); p.ell([l + 12 * k, y, r_ - 12 * k, y + 34 * k], (255, 255, 252), ol=(206, 204, 196), lw=3)
        for _ in range(int(110 * level)):
            x0, y0 = rr.uniform(l + 24 * k, r_ - 24 * k), rr.uniform(y + 30 * k, bot - 24 * k); p.rect([x0, y0, x0 + 5 * k, y0 + 5 * k], (214, 216, 216), ol=None)
    p.line([(l + 26 * k, top + 40 * k), (l + 26 * k, bot - 60 * k)], (255, 255, 255, 190), 9 * k)
    p.rect([l - 6 * k, 22 * k, r_ + 6 * k, top + 10 * k], (186, 192, 198), lw=5, r=12 * k); p.ell([w / 2 - 22 * k, 3, w / 2 + 22 * k, 34 * k], (166, 172, 180), lw=4)
    if tag:
        cy = (top + bot) / 2 + 14 * k; q = 78 * k; p.ell([w / 2 - q, cy - q, w / 2 + q, cy + q], (255, 226, 130), lw=4)
        t = text_img(tag, 'anton', int(70 * k * S), INK); m = q * 1.6 * S
        if t.width > m: t = t.resize((int(m), int(t.height * m / t.width)), Image.LANCZOS)
        p.im.alpha_composite(t, (int(w / 2 * S - t.width / 2), int(cy * S - t.height / 2)))
    return p.img()


@functools.lru_cache(maxsize=16)
def fuel_pump(h=560, screen='E20', col=(214, 84, 52)):
    """A generic petrol pump (no oil company's colours or logo) with any text on its screen; base at the bottom edge."""
    w = int(h * 0.66); p = Pen(w, h); k = h / 560
    p.rect([10 * k, h - 30 * k, 270 * k, h - 4], (120, 116, 118), lw=5, r=6); p.rect([26 * k, 14 * k, 254 * k, h - 30 * k], col, lw=6, r=26 * k)
    p.rect([50 * k, 46 * k, 230 * k, 178 * k], (30, 40, 44), lw=5, r=12 * k)
    t = text_img(screen, 'anton', int(84 * k * S), (150, 240, 160)); m = 156 * k * S
    if t.width > m: t = t.resize((int(m), int(t.height * m / t.width)), Image.LANCZOS)
    p.im.alpha_composite(t, (int(140 * k * S - t.width / 2), int(112 * k * S - t.height / 2)))
    p.rect([50 * k, 214 * k, 230 * k, h - 64 * k], (250, 240, 222), lw=5, r=14 * k); p.poly([(140 * k, 262 * k), (178 * k, 336 * k), (166 * k, 378 * k), (140 * k, 390 * k), (114 * k, 378 * k), (102 * k, 336 * k)], col, lw=4)
    hose = [(254 * k, 330 * k), (306 * k, 352 * k), (330 * k, 420 * k), (348 * k, 380 * k), (346 * k, 250 * k), (330 * k, 196 * k)]
    p.line(hose, INK, 17 * k); p.line(hose, (74, 70, 76), 10 * k)
    p.poly([(300 * k, 120 * k), (344 * k, 120 * k), (350 * k, 200 * k), (310 * k, 200 * k)], (70, 74, 84), lw=4); p.line([(304 * k, 126 * k), (270 * k, 118 * k), (262 * k, 150 * k)], (70, 74, 84), 13 * k)
    return p.img()


# ---------------------------------------------------------------- cinemas and ticket money (19 Dec 2026, the 450-cinema fight)
TERRA = (190, 92, 58)


def _palm(p, x, base, hgt, lean=0.08, L=170):
    top = (x + lean * hgt, base - hgt)
    p.poly([(x - 15, base), (x + 15, base), (top[0] + 9, top[1]), (top[0] - 9, top[1])], (146, 108, 72), lw=3)
    for a in range(9):
        ang = math.pi * (0.98 + a * 0.13); m = (top[0] + L * 0.62 * math.cos(ang), top[1] + L * 0.42 * math.sin(ang) - 22)
        p.poly([top, m, (top[0] + L * math.cos(ang), top[1] + L * 0.5 * math.sin(ang) + 58), (m[0], m[1] + 34)], (52, 138, 78) if a % 2 else (72, 160, 88), lw=3)
    for dx in (-16, 4, 20): p.ell([top[0] + dx - 12, top[1] + 2, top[0] + dx + 12, top[1] + 26], (120, 150, 60), lw=2)


@functools.lru_cache(maxsize=4)
def houseboat(w=340):
    """A Kerala houseboat (kettuvallam): long dark hull, woven barrel roof, two windows."""
    h = int(w * 0.46); p = Pen(w, h)
    p.poly([(w * .16, h * .66), (w * .20, h * .26), (w * .34, h * .08), (w * .70, h * .08), (w * .82, h * .28), (w * .84, h * .66)], (214, 172, 104), lw=4)
    for k in range(6): x = w * (.24 + k * .105); p.line([(x, h * .12), (x - 6, h * .64)], (170, 126, 70), 3)
    for x in (.34, .56): p.rect([w * x, h * .34, w * (x + .12), h * .58], (250, 236, 200), lw=3, r=5)
    p.poly([(w * .01, h * .48), (w * .12, h * .68), (w * .88, h * .68), (w * .99, h * .46), (w * .90, h * .96), (w * .12, h * .96)], (92, 60, 44), lw=4)
    return p.img()


@functools.lru_cache(maxsize=6)
def kerala_world(width=1500, sign='SINGLE SCREEN', lines=('AVENGERS', 'COMING SOON'), seed=161, night=False):
    """A stand-alone cinema in Kerala: coconut palms, backwater with a houseboat on the left, a red-tiled roof and a marquee.
    The doorway is x 480-1020, y 1040-1360 (centre 750): put shutter() over it. People stand at GROUND."""
    c = (sky(width, H, (40, 44, 96), (236, 150, 110)) if night else sky(width, H, (126, 196, 226), (248, 236, 206))).copy()
    for i in range(4): c.alpha_composite(cloud(230, i + seed), (int(40 + i * 380), int(290 + (i % 2) * 90)))
    p = Pen(width, H)
    p.poly([(-10, 1010)] + [(x, 900 + 60 * math.sin(x / 170) - 40 * math.sin(x / 61)) for x in range(-10, width + 30, 30)] + [(width + 10, 1010)], (110, 170, 112), ol=None)
    p.rect([-10, 1000, width + 10, 1230], (74, 158, 176), ol=None)
    for k in range(16): x = (k * 211) % width; y = 1024 + (k * 37) % 190; p.line([(x, y), (x + 110, y)], (150, 212, 220), 3)
    p.rect([-10, 1225, width + 10, H + 10], (198, 126, 84), ol=None); p.poly([(-10, 1212), (width + 10, 1212), (width + 10, 1240), (-10, 1240)], (96, 158, 84), ol=None)
    for x, hh, ln in ((60, 640, .10), (330, 700, -.10), (1210, 720, .06), (1420, 620, -.09)): _palm(p, x, 1262 + x % 5 * 4, hh, ln)
    cx = width / 2
    p.rect([cx - 370, 780, cx + 370, GROUND], (246, 232, 204), lw=5)
    p.poly([(cx - 425, 800), (cx - 290, 600), (cx + 290, 600), (cx + 425, 800)], TERRA, lw=5)
    for r_ in range(1, 5):
        y = 600 + r_ * 40; m = 290 + (y - 600) * 0.675; p.line([(cx - m, y), (cx + m, y)], (150, 66, 42), 3)
    p.rect([cx - 230, 650, cx + 230, 740], (46, 124, 84), lw=5, r=12); p.text(sign, cx, 695, 44, (255, 244, 214))
    p.rect([cx - 340, 822, cx + 340, 1012], (252, 248, 236), lw=6, r=10)
    for i in range(18):
        for y in (822, 1012): p.ell([cx - 340 + i * 40 - 8, y - 8, cx - 340 + i * 40 + 8, y + 8], (255, 206, 90), lw=2)
    for i, ln in enumerate(lines[:2]):
        t = text_img(ln, 'anton', 72 * S, INK if i == 0 else RED)
        if t.width > 620 * S: t = t.resize((620 * S, int(t.height * 620 * S / t.width)), Image.LANCZOS)
        p.im.alpha_composite(t, (int(cx * S - t.width / 2), int((872 + i * 86) * S - t.height / 2)))
    p.rect([cx - 270, 1040, cx + 270, GROUND], (255, 222, 150), lw=5)
    for k in (-90, 90): p.line([(cx + k, 1040), (cx + k, GROUND)], INK, 5)
    p.rect([-10, GROUND, width + 10, GROUND + 52], PAVE, lw=4); p.rect([-10, GROUND + 52, width + 10, H], ROAD, ol=None)
    c.alpha_composite(p.img()); c.alpha_composite(houseboat(340), (70, 1050)); return c


@functools.lru_cache(maxsize=64)
def shutter(down=1.0, w=540, h=320):
    """A rolling shop shutter; down 1 = closed, 0 = rolled up. Paste its TOP edge at the doorway's top (anchor with y + h/2)."""
    p = Pen(w, h); d = h * clamp(down); p.rect([2, 2, w - 2, 26], (110, 114, 124), lw=4)
    if d > 30:
        p.rect([2, 22, w - 2, d - 2], (172, 178, 188), lw=4)
        for y in range(40, int(d) - 6, 18): p.line([(6, y), (w - 6, y)], (128, 134, 146), 3)
    return p.img()


@functools.lru_cache(maxsize=160)
def share_bar(film=50, title='WEEK 1', w=920, h=330, l1='FILM SIDE', l2='CINEMA', c1=(58, 78, 160), c2=(236, 150, 56), nums=True):
    """One ticket's money as a bar cut in two: `film` percent on the left, the rest on the right. Step `film` to slide the cut."""
    p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); p.text(title, w / 2, 48, 44, INK)
    x0, x1 = 34, w - 34; xm = x0 + (x1 - x0) * film / 100
    p.rect([x0, 92, xm, 222], c1, lw=4, r=10); p.rect([xm, 92, x1, 222], c2, lw=4, r=10)
    f = lambda v: f'{v:g}%'
    for s_, x, fg in ((f(film), (x0 + xm) / 2, WHITE), (f(round(100 - film, 1)), (xm + x1) / 2, INK)):
        t = text_img(s_ if nums else '?', 'anton', 84 * S, fg); p.im.alpha_composite(t, (int(x * S - t.width / 2), int(157 * S - t.height / 2)))
    p.text(l1, (x0 + xm) / 2, 268, 34, INK); p.text(l2, (xm + x1) / 2, 268, 34, INK); return p.img()


@functools.lru_cache(maxsize=24)
def film_reel(w=200, ang=0, col=(86, 90, 104)):
    """A film reel; step `ang` (degrees) to roll it."""
    p = Pen(w, w); c_ = w / 2; p.ell([4, 4, w - 4, w - 4], col, lw=5); p.ell([w * .06, w * .06, w * .94, w * .94], None, (170, 174, 186), 3)
    for k in range(5):
        a = math.radians(ang + k * 72); x, y = c_ + w * .27 * math.cos(a), c_ + w * .27 * math.sin(a); r_ = w * .115; p.ell([x - r_, y - r_, x + r_, y + r_], (236, 232, 222), lw=3)
    p.ell([c_ - w * .07, c_ - w * .07, c_ + w * .07, c_ + w * .07], (236, 232, 222), lw=3); return p.img()


@functools.lru_cache(maxsize=40)
def stairs(vals=(50, 42.5, 37.5, 30), shown=4, w=920, h=620, title='', col=(58, 78, 160), word='WEEK', card=True):
    """A staircase going down, one step per value (drawn to scale from 0); `shown` steps are lit. step_xy() gives each step's top."""
    p = Pen(w, h); n = len(vals); sw = (w - 60) / n
    if card: p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    if title: p.text(title, w / 2, 44, 38, INK)
    for i, v in enumerate(vals):
        x, y = 30 + i * sw, h - 70 - (h - 230) * v / max(vals); on = i < shown
        p.rect([x, y, x + sw, h - 70], col if on else (206, 202, 196), lw=4)
        if on: t = text_img(f'{v:g}%', 'anton', 68 * S, WHITE); p.im.alpha_composite(t, (int((x + sw / 2) * S - t.width / 2), int((y + 62) * S - t.height / 2)))
        p.text(f'{word} {i + 1}', x + sw / 2, h - 34, 34, INK)
    return p.img()


def step_xy(i, cx, cy, vals=(50, 42.5, 37.5, 30), w=920, h=620):
    """Top centre of step i for stairs() pasted at (cx, cy)."""
    sw = (w - 60) / len(vals); return cx - w / 2 + 30 + (i + .5) * sw, cy - h / 2 + h - 70 - (h - 230) * vals[i] / max(vals)


@functools.lru_cache(maxsize=72)
def seat_rows(n=60, w=960, cols=12, rows=5, seed=163):
    """A block of cinema seats seen from behind; `n` of them have someone in them. Step `n` down to empty the hall."""
    r = _rng(seed); order = list(r.permutation(cols * rows)); taken = set(order[:int(n)]); cw = w / cols; ch = cw * 1.12; p = Pen(w, int(ch * rows + 30))
    for j in range(rows):
        for i in range(cols):
            k = j * cols + i; x = (i + .5) * cw; y = 34 + j * ch; h_ = tuple(int(v) for v in _rng(seed + k).integers(30, 80, 3))
            if k in taken: p.ell([x - cw * .23, y - cw * .28, x + cw * .23, y + cw * .20], h_, ol=(250, 232, 190), lw=2)
            p.rect([x - cw * .41, y + cw * .10, x + cw * .41, y + cw * .86], (190, 56, 70) if k in taken else (92, 46, 62), ol=(50, 16, 26), lw=3, r=int(cw * .18))
    return p.img()


@functools.lru_cache(maxsize=4)
def box_office_world(width=1500, sign='BOX OFFICE', seed=167):
    """Inside a cinema foyer: a lit BOX OFFICE sign, poster frames, a ticket counter. Space for a card at y 420-980; people at GROUND."""
    p = Pen(width, H); p.rect([-10, -10, width + 10, GROUND], (244, 222, 188), ol=None)
    for k in range(16): p.rect([k * 100, -10, k * 100 + 50, GROUND], (238, 212, 174), ol=None)
    cx = width / 2; p.rect([cx - 250, 262, cx + 250, 366], (196, 62, 52), lw=6, r=20); p.text(sign, cx, 314, 58, (255, 238, 190))
    for i in range(13):
        for y in (262, 366): p.ell([cx - 246 + i * 41 - 8, y - 8, cx - 246 + i * 41 + 8, y + 8], (255, 214, 96), lw=2)
    for k, x in enumerate((120, 1380)): p.rect([x - 90, 470, x + 90, 760], (58, 46, 60), lw=6, r=6); p.rect([x - 72, 490, x + 72, 740], ((74, 58, 120), (222, 150, 84))[k], lw=3)
    p.rect([-10, 1140, width + 10, GROUND], (150, 92, 62), lw=5); p.rect([-10, 1116, width + 10, 1156], (196, 138, 92), lw=5)
    for k in range(10): p.rect([k * 160 + 20, 1186, k * 160 + 140, GROUND - 26], (168, 106, 72), lw=3, r=8)
    p.rect([-10, GROUND, width + 10, H], (104, 60, 66), lw=5); return p.img()


@functools.lru_cache(maxsize=8)
def torn_parts(title='AVENGERS', price='₹250', sub='1 TICKET', w=760, col=(196, 208, 250), a=0.632, b=0.708, hot=(255, 204, 70)):
    """A movie ticket cut into (left, slice, right) images the size of the whole ticket; the slice is tinted `hot`."""
    im = movie_ticket(title, price, sub, w, col); W_, H_ = im.size; sl = H_ * 0.10; out = []
    for k, (x0, x1) in enumerate(((-1, a), (a, b), (b, 2))):
        if k == 1:
            p = Pen(W_, H_); p.poly([(x0 * W_ + sl, 5), (x1 * W_ + sl, 5), (x1 * W_ - sl, H_ - 5), (x0 * W_ - sl, H_ - 5)], hot, lw=5); out.append(p.img()); continue
        m = Image.new('L', (W_ * 2, H_ * 2), 0); ImageDraw.Draw(m).polygon([((x0 * W_ + sl) * 2, 0), ((x1 * W_ + sl) * 2, 0), ((x1 * W_ - sl) * 2, H_ * 2), ((x0 * W_ - sl) * 2, H_ * 2)], fill=255)
        m = m.resize((W_, H_), Image.LANCZOS)
        o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.paste(im, (0, 0), Image.fromarray((np.asarray(m).astype(np.uint16) * np.asarray(im.getchannel('A')) // 255).astype(np.uint8))); out.append(o)
    return out


def torn_ticket(c, x, y, out=0.0, gap=18, rot=0, scale=1.0, lift=150, **kw):
    """Paste a ticket whose slice pulls up and away as `out` goes 0 -> 1. Returns the slice's centre."""
    l, s_, r = torn_parts(**kw); g = gap * clamp(out); w = l.width; sx = x + (kw.get('a', .632) + kw.get('b', .708) - 1) / 2 * w * scale
    for im, dx in ((l, -g), (r, g)): paste(c, im, x + dx, y, rot=rot, scale=scale)
    paste(c, s_, x, y - lift * clamp(out), rot=rot, scale=scale); return sx, y - lift * clamp(out)


@functools.lru_cache(maxsize=96)
def number_line(mark=None, lo=50, hi=55, w=920, l1='OWNERS', l2='DISTRIBUTOR', title='WEEK 2: THE FILM SIDE\'S SHARE'):
    """A line from `lo` to `hi` with a marker at `mark`: where two sides of a deal met."""
    h = 420; p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24); p.text(title, w / 2, 48, 36, INK); x0, x1, y = 130, w - 130, 262
    p.line([(x0, y), (x1, y)], INK, 8)
    for k in range(11): x = x0 + (x1 - x0) * k / 10; p.line([(x, y - 14), (x, y + 14)], INK, 4)
    for x, v, lb, cl in ((x0, lo, l1, (236, 150, 56)), (x1, hi, l2, (58, 78, 160))): p.ell([x - 24, y - 24, x + 24, y + 24], cl, lw=4); p.text(f'{v:g}%', x, y + 62, 48, INK); p.text(lb, x, y + 112, 30, INK)
    if mark is not None:
        x = x0 + (x1 - x0) * (mark - lo) / (hi - lo); p.poly([(x - 26, y - 62), (x + 26, y - 62), (x, y - 18)], RED, lw=4)
        t = text_img(f'{mark:g}%', 'anton', 78 * S, RED); p.im.alpha_composite(t, (int(x * S - t.width / 2), int((y - 118) * S - t.height / 2)))
    return p.img()


# ---------------------------------------------------------------- kitchen, cane fields, petrol pump forecourt (19 Dec 2026, the sugar reel)
@functools.lru_cache(maxsize=4)
def kitchen_world(width=1500, night=False):
    """An Indian kitchen: tiled wall, a shelf of steel dabbas, a window, a stone counter. Props stand on the counter at y 1320."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    wall = (250, 234, 204) if not night else (112, 104, 124); p.rect([-10, 200, width + 10, 1300], wall, ol=None)
    for y in range(900, 1300, 100):
        for x in range(-10, width, 100): p.rect([x, y, x + 100, y + 100], (206, 230, 224) if (x // 100 + y // 100) % 2 else (232, 244, 238), ol=(176, 206, 200), lw=2)
    p.rect([-10, 888, width + 10, 906], (120, 164, 158), lw=3)
    for sy, n0 in ((800, 0),):                                                                     # shelf with dabbas
        p.rect([-10, sy, width + 10, sy + 26], (160, 108, 70), lw=4)
        for i in range(11):
            x = 24 + i * 138; h = (150, 118, 170, 130)[i % 4]; w_ = (96, 104, 88, 100)[i % 4]; col = ((204, 210, 216), (222, 160, 60), (204, 210, 216), (196, 84, 62))[i % 4]
            p.rect([x, sy - h, x + w_, sy - 2], col, lw=4, r=10); p.rect([x - 5, sy - h - 16, x + w_ + 5, sy - h + 14], tuple(max(0, v - 34) for v in col), lw=4, r=8); p.ell([x + w_ / 2 - 12, sy - h - 34, x + w_ / 2 + 12, sy - h - 12], tuple(max(0, v - 50) for v in col), lw=3)
            p.line([(x + 16, sy - h + 28), (x + 16, sy - 22)], (255, 255, 255), 5)
    p.rect([-10, 1296, width + 10, 1372], (92, 96, 108), lw=4); p.line([(-10, 1312), (width + 10, 1312)], (132, 138, 150), 6)
    p.rect([-10, 1372, width + 10, H + 10], (178, 112, 72), lw=4)
    for x in range(40, width, 290): p.rect([x, 1410, x + 250, H + 10], (196, 130, 86), lw=4, r=8); p.ell([x + 206, 1560, x + 230, 1584], GOLD, lw=3)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=8)
def chai_glass(h=260, level=0.82):
    """A ribbed cutting-chai glass."""
    w = int(h * 0.72); p = Pen(w, h); k = h / 260; a, b = 8 * k, 34 * k; top, bot = 8 * k, h - 8 * k
    xl = lambda y: a + (b - a) * (y - top) / (bot - top); y = bot - 22 * k - (bot - top - 40 * k) * level
    p.poly([(a, top), (w - a, top), (w - b, bot), (b, bot)], (232, 242, 244, 150), lw=5)
    p.poly([(xl(y) + 7 * k, y), (w - xl(y) - 7 * k, y), (w - b - 6 * k, bot - 18 * k), (b + 6 * k, bot - 18 * k)], (190, 122, 66), ol=None)
    p.ell([xl(y) + 6 * k, y - 11 * k, w - xl(y) - 6 * k, y + 11 * k], (214, 150, 92), ol=(150, 92, 50), lw=3)
    for f in (0.28, 0.5, 0.72): p.line([(a + (w - 2 * a) * f, top + 74 * k), (b + (w - 2 * b) * f, bot - 22 * k)], (255, 255, 255, 110), 6 * k)
    return p.img()


def steam(c, x, y, t, n=3, gap=34, h=150, col=(255, 255, 255)):
    """Wavy steam rising from (x, y)."""
    def fn(d, lay):
        for i in range(n):
            x0 = x + (i - (n - 1) / 2) * gap; pts = []
            for k in range(16): f = k / 15; pts.append((x0 + 13 * math.sin(f * 7 - t * 3.4 + i), y - h * f))
            for k in range(15): d.line([pts[k], pts[k + 1]], fill=col + (int(170 * (1 - k / 15)),), width=10)
    overlay(c, fn)


@functools.lru_cache(maxsize=8)
def spoon(w=150, sugar=True, hot=False):
    """A steel spoon seen from the side, heaped with sugar (hot=True: gold sugar, for the one that goes elsewhere)."""
    h = int(w * 0.46); p = Pen(w, h); k = w / 150
    p.line([(70 * k, 44 * k), (146 * k, 22 * k)], INK, 13 * k); p.line([(70 * k, 44 * k), (144 * k, 22.5 * k)], (190, 196, 204), 7 * k)
    if sugar: p.poly([(10 * k, 42 * k), (24 * k, 20 * k), (42 * k, 8 * k), (60 * k, 20 * k), (76 * k, 42 * k)], (255, 214, 90) if hot else (255, 255, 252), lw=4 * k)
    p.d.pieslice([4 * k * S, 16 * k * S, 82 * k * S, 66 * k * S], 0, 180, fill=_c((196, 202, 210)), outline=_c(INK), width=int(4 * k * S))
    return p.img()


@functools.lru_cache(maxsize=4)
def cane_world(mood='ok', width=1500, seed=171):
    """A sugarcane field seen from its edge. mood: ok | dry (cracked earth, hard sun) | flood (grey sky, standing water; add rain() on top)."""
    tops = {'ok': ((146, 202, 232), (248, 238, 206)), 'dry': ((244, 196, 120), (252, 232, 178)), 'flood': ((104, 118, 140), (176, 188, 198))}[mood]
    c = sky(width, H, *tops).copy(); p = Pen(width, H); r = _rng(seed)
    if mood == 'dry': p.ell([width * .5 - 110, 330, width * .5 + 110, 550], (255, 222, 110), ol=(240, 170, 60), lw=8)
    else:
        for i in range(5): c.alpha_composite(cloud(260 if mood == 'ok' else 380, i + seed), (int(i * 320 - 60), int(300 + (i % 2) * 90)))
    hill = {'ok': (132, 172, 96), 'dry': (206, 176, 104), 'flood': (92, 124, 100)}[mood]
    p.poly([(-10, 1000)] + [(x, 960 + 26 * math.sin(x / 170)) for x in range(0, width + 60, 60)] + [(width + 10, 1500), (-10, 1500)], hill, ol=None)
    c.alpha_composite(p.img())
    for row, (y, h, n) in enumerate(((1150, 430, 12), (1290, 560, 9))):
        for i in range(n):
            im = sugarcane(h, 5, dry=mood == 'dry', seed=151 + (i * 3 + row) % 5); x = int(-120 + i * (width + 200) / n + r.integers(-18, 18)); c.alpha_composite(im, (max(0, x), y - h))
    p = Pen(width, H); g = {'ok': (150, 108, 70), 'dry': (206, 160, 100), 'flood': (88, 128, 150)}[mood]
    p.rect([-10, 1270, width + 10, H + 10], g, ol=None)
    if mood == 'dry':
        for i in range(46):
            x, y = r.integers(0, width), r.integers(1300, 1800); p.line([(x, y), (x + r.integers(-60, 60), y + r.integers(14, 50)), (x + r.integers(-90, 90), y + r.integers(40, 90))], (146, 102, 60), 5)
    elif mood == 'flood':
        for i in range(40): x, y = r.integers(0, width), r.integers(1290, 1840); p.line([(x, y), (x + 100, y)], (140, 176, 194), 5)
    else:
        for k in range(8): p.line([(-10, 1310 + k * 58), (width + 10, 1310 + k * 58)], (124, 86, 54), 6)
    c.alpha_composite(p.img()); return c


def rain(c, t, x0=0, x1=W, y0=240, y1=1420, n=60, seed=9):
    r = _rng(seed)
    def fn(d, lay):
        for i in range(n):
            x = x0 + r.random() * (x1 - x0); y = y0 + ((r.random() + t * 1.9) % 1) * (y1 - y0 - 60); d.line([(x, y), (x - 12, y + 54)], fill=(224, 236, 248, 190), width=5)
    overlay(c, fn)


@functools.lru_cache(maxsize=8)
def cane_cut(w=880, sick=0.0):
    """One cane stalk split open lengthwise: healthy pale flesh, or red rot spreading as `sick` goes 0 to 1."""
    h = int(w * 0.26); p = Pen(w, h); k = w / 880; r = _rng(173)
    p.rect([4, 10 * k, w - 4, h - 10 * k], (134, 158, 70), lw=6, r=30 * k); p.rect([22 * k, 42 * k, w - 22 * k, h - 42 * k], (246, 240, 204), lw=3, r=14 * k)
    for i in range(int(70 * sick)):
        x = 60 * k + (w - 120 * k) * ((i * 0.618) % 1); y = r.uniform(62 * k, h - 62 * k); q = r.uniform(14, 34) * k; p.ell([x - q * 1.7, y - q * .6, x + q * 1.7, y + q * .6], ((190, 44, 40), (160, 32, 36), (214, 84, 62))[i % 3], ol=None)
    for i in range(1, 5): x = w * i / 5; p.rect([x - 8 * k, 6 * k, x + 8 * k, h - 6 * k], (98, 118, 48), lw=4, r=4 * k)
    return p.img()


@functools.lru_cache(maxsize=4)
def petrol_world(width=1500, sign='PETROL', night=False):
    """A generic petrol pump forecourt: canopy, pillars, a small shop. Stand fuel_pump()s at GROUND."""
    c = (sky(width, H, (30, 38, 84), (110, 92, 130)) if night else sky(width, H, (150, 204, 232), (250, 236, 208))).copy(); c.alpha_composite(buildings_back(width, 420), (0, 700)); p = Pen(width, H)
    p.rect([980, 980, 1420, GROUND], (244, 230, 206), lw=5); p.rect([980, 940, 1420, 1000], (46, 124, 84), lw=5); p.text('SHOP', 1200, 970, 40)
    p.rect([1010, 1040, 1180, 1250], (170, 208, 226), lw=4); p.rect([1230, 1040, 1380, GROUND], (150, 190, 206), lw=4)
    for x in (150, 1290): p.rect([x, 640, x + 54, GROUND], (236, 232, 224), lw=5)
    p.poly([(20, 470), (width - 40, 470), (width - 80, 640), (60, 640)], (214, 84, 52), lw=6); p.rect([20, 452, width - 40, 486], (252, 246, 232), lw=5)
    t = text_img(sign, 'anton', 120 * S, WHITE); p.im.alpha_composite(t, (int(width / 2 * S - t.width / 2), int(556 * S - t.height / 2)))
    p.rect([60, 640, width - 80, 660], (255, 244, 200), lw=3)
    p.rect([-10, GROUND - 10, width + 10, H + 10], (150, 148, 152), ol=None); p.rect([250, GROUND - 30, 1240, GROUND + 24], (206, 200, 190), lw=4, r=10)
    for k in range(8): p.line([(k * 200 - 20, GROUND + 110), (k * 200 + 90, GROUND + 110)], (232, 190, 70), 9)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=2)
def godown_world(width=1500):
    """Inside a warehouse: brick walls, roof trusses, windows throwing light, a concrete floor at GROUND."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H); p.rect([-10, 200, width + 10, GROUND], (196, 150, 116), ol=None)
    for j in range(22):
        y = 560 + j * 37; p.line([(-10, y), (width + 10, y)], (178, 132, 100), 3)
        for i in range(20): x = i * 80 + (40 if j % 2 else 0); p.line([(x, y), (x, y + 37)], (178, 132, 100), 3)
    p.rect([-10, 200, width + 10, 560], (88, 92, 104), ol=None)
    for i in range(6): x = i * 280 - 60; p.line([(x, 552), (x + 140, 300), (x + 280, 552)], (54, 58, 68), 13); p.line([(x + 140, 300), (x + 140, 552)], (54, 58, 68), 9)
    p.line([(-10, 556), (width + 10, 556)], (54, 58, 68), 16)
    for i in range(4): x = 110 + i * 380; p.rect([x, 640, x + 170, 800], (252, 240, 196), lw=5); p.line([(x + 85, 640), (x + 85, 800)], INK, 5); p.line([(x, 720), (x + 170, 720)], INK, 5)
    p.rect([-10, GROUND - 10, width + 10, H + 10], (166, 158, 150), ol=None); p.line([(-10, GROUND - 10), (width + 10, GROUND - 10)], INK, 4)
    c.alpha_composite(p.img())
    overlay(c, lambda d, lay: [d.polygon([(110 + i * 380, 800), (280 + i * 380, 800), (420 + i * 380, GROUND + 60), (160 + i * 380, GROUND + 60)], fill=(255, 246, 206, 46)) for i in range(4)]) if width == W else None
    return c


@functools.lru_cache(maxsize=4)
def lectern(w=360, label='GOVERNMENT OF INDIA'):
    """A speaker's lectern with two news mics; a person stands behind it."""
    h = int(w * 1.05); p = Pen(w, h); k = w / 360
    for x, a in ((130, -14), (230, 14)): p.line([((x + a) * k, 78 * k), (x * k, 22 * k)], INK, 9 * k); p.ell([(x - 17) * k, 2, (x + 17) * k, 44 * k], (60, 64, 76), lw=4)
    p.poly([(14 * k, 74 * k), (346 * k, 74 * k), (322 * k, 122 * k), (38 * k, 122 * k)], (176, 116, 72), lw=5); p.poly([(44 * k, 122 * k), (316 * k, 122 * k), (300 * k, h - 4), (60 * k, h - 4)], (150, 94, 58), lw=5)
    if label: p.rect([66 * k, 176 * k, 294 * k, 236 * k], CREAM, lw=4, r=8); p.text(label, 180 * k, 206 * k, int(20 * k), INK)
    return p.img()


@functools.lru_cache(maxsize=4)
def diya(w=150):
    """A clay lamp with a flame."""
    h = int(w * 0.92); p = Pen(w, h); k = w / 150
    p.ell([44 * k, 2, 106 * k, 84 * k], (255, 214, 110, 110), ol=None); p.poly([(75 * k, 8 * k), (92 * k, 48 * k), (75 * k, 72 * k), (58 * k, 48 * k)], (255, 170, 50), lw=3); p.poly([(75 * k, 30 * k), (83 * k, 52 * k), (75 * k, 66 * k), (67 * k, 52 * k)], (255, 240, 170), ol=None)
    p.d.pieslice([8 * k * S, 14 * k * S, 142 * k * S, 132 * k * S], 0, 180, fill=_c((196, 92, 52)), outline=_c(INK), width=int(5 * k * S)); p.ell([8 * k, 62 * k, 142 * k, 86 * k], (226, 130, 78), lw=4)
    return p.img()


MONTHS = ('OCT', 'NOV', 'DEC', 'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP')
@functools.lru_cache(maxsize=64)
def month_strip(shown=12, busy=7, hot=-1, w=940, title='THE SUGAR YEAR'):
    """Twelve month tiles, October to September, 6 a row: `busy` gold ones (mills running), the rest grey; `hot` is ringed red."""
    h = int(w * 0.46); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=18); p.text(title, w / 2, h * 0.11, int(h * 0.085), INK); tw = (w - 60) / 6
    for i, m in enumerate(MONTHS[:shown]):
        x, y = 30 + (i % 6) * tw, h * 0.22 + (i // 6) * h * 0.37; on = i < busy
        p.rect([x + 6, y, x + tw - 6, y + h * 0.32], GOLD if on else (212, 210, 206), ol=RED if i == hot else INK, lw=10 if i == hot else 4, r=12); p.text(m, x + tw / 2, y + h * 0.16, int(h * 0.1), INK if on else (120, 118, 116))
    return p.img()


# ---------------------------------------------------------------- paper and plastic money (19 Dec 2026 strategy session, for the plastic ₹10 note reel)
def _note_art(p, w, h, value, col, ink, wheel=True):
    """Shared face of an invented note: frame, guilloche waves, a spoked wheel, the value twice. Not a copy of any real note."""
    k = w / 520; p.rect([3, 3, w - 3, h - 3], col, lw=5, r=10 * k); lt = tuple(min(255, v + 26) for v in col[:3]); p.rect([18 * k, 18 * k, w - 18 * k, h - 18 * k], lt, ol=ink, lw=3, r=8 * k)
    for j in range(5):
        p.line([(x, h * (0.30 + 0.10 * j) + math.sin(x / (26 * k) + j) * 7 * k) for x in range(int(30 * k), int(w - 30 * k), 6)], tuple(int(v + (u - v) * 0.28) for v, u in zip(lt, ink)), 2)
    if wheel == 'star':                                                                          # foreign notes: a star in a ring instead of the wheel
        cx, cy, q = w * 0.27, h * 0.5, 62 * k; p.ell([cx - q, cy - q, cx + q, cy + q], lt, ol=ink, lw=5 * k); p.poly([(cx + (q * .78 if a % 2 == 0 else q * .34) * math.sin(math.radians(36 * a)), cy - (q * .78 if a % 2 == 0 else q * .34) * math.cos(math.radians(36 * a))) for a in range(10)], ink, ol=None)
    elif wheel:
        cx, cy, q = w * 0.27, h * 0.5, 62 * k; p.ell([cx - q, cy - q, cx + q, cy + q], lt, ol=ink, lw=5 * k); p.ell([cx - 13 * k, cy - 13 * k, cx + 13 * k, cy + 13 * k], ink, ol=None)
        for a in range(0, 360, 30): p.line([(cx, cy), (cx + q * math.cos(math.radians(a)), cy + q * math.sin(math.radians(a)))], ink, 4 * k)
    t = text_img(value, 'anton', int(112 * k * S), ink); p.im.alpha_composite(t, (int(w * 0.53 * S - t.width / 2), int(h * 0.5 * S - t.height / 2)))
    t = text_img(value, 'anton', int(38 * k * S), ink); p.im.alpha_composite(t, (int(34 * k * S), int(26 * k * S)))


@functools.lru_cache(maxsize=96)
def polymer_note(value='₹10', w=620, col=(206, 150, 96), ink=(112, 62, 34), shine=0.35, wheel=True):
    """A plastic note: a see-through window on the right (you can see the scene through it) and a glossy streak; shine 0-1 slides the streak across."""
    h = int(w * 0.47); p = Pen(w, h); k = w / 520; _note_art(p, w, h, value, col, ink, wheel)
    box = [w * 0.755, h * 0.20, w * 0.915, h * 0.80]; hole = Image.new('L', p.im.size, 0); ImageDraw.Draw(hole).rounded_rectangle([v * S for v in box], radius=int(34 * k * S), fill=255)
    p.im.paste((214, 236, 246, 70), (0, 0), hole); p.rect(box, None, ink, 5 * k, r=34 * k)
    for j in range(3): p.line([(box[0] + (16 + 14 * j) * k, box[3] - 22 * k), (box[2] - (44 - 14 * j) * k, box[1] + 22 * k)], (255, 255, 255, 150), 4 * k)
    g = Image.new('RGBA', p.im.size, (0, 0, 0, 0)); x = (-0.15 + 1.2 * clamp(shine)) * w; q = 46 * k
    ImageDraw.Draw(g).polygon([(v * S, y * S) for v, y in ((x, 0), (x + q, 0), (x + q - 60 * k, h), (x - 60 * k, h))], fill=(255, 255, 255, 105))
    m = Image.new('L', p.im.size, 0); ImageDraw.Draw(m).rounded_rectangle([6 * S, 6 * S, (w - 6) * S, (h - 6) * S], radius=int(10 * k * S), fill=255)
    g.putalpha(Image.fromarray(np.minimum(np.array(g.getchannel('A')), np.array(m)))); p.im.alpha_composite(g); return p.img()


@functools.lru_cache(maxsize=16)
def worn_note(value='₹10', w=620, wear=1.0, col=(196, 158, 118), ink=(112, 76, 50), seed=161, wheel=True):
    """The same note in paper, after a hard life. wear 0 = crisp; 0.5 = creased and stained; 1 = torn corner, frayed edge, sticky tape."""
    h = int(w * 0.47); p = Pen(w, h); k = w / 520; r = _rng(seed); wear = clamp(wear); fade = tuple(int(v + (214 - v) * 0.35 * wear) for v in col); _note_art(p, w, h, value, fade, tuple(int(v + (150 - v) * 0.35 * wear) for v in ink), wheel)
    ov = Image.new('RGBA', p.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for _ in range(int(9 * wear)):
        x, y, q = r.uniform(0.08, 0.92) * w, r.uniform(0.12, 0.88) * h, r.uniform(16, 52) * k; d.ellipse([(x - q) * S, (y - q * .7) * S, (x + q) * S, (y + q * .7) * S], fill=(104, 74, 46, 46))
    if wear > 0.2:
        for f in (0.33, 0.665): d.line([(w * f * S, 6 * S), ((w * f + 6 * k) * S, (h - 6) * S)], fill=(92, 66, 46, 150), width=int(4 * k * S)); d.line([((w * f + 5 * k) * S, 6 * S), ((w * f + 11 * k) * S, (h - 6) * S)], fill=(255, 250, 236, 130), width=int(3 * k * S))
        d.line([(6 * S, h * .5 * S), ((w - 6) * S, (h * .5 + 5 * k) * S)], fill=(92, 66, 46, 130), width=int(4 * k * S))
    base = np.array(p.im.getchannel('A')); ov.putalpha(Image.fromarray(np.minimum(np.array(ov.getchannel('A')), base))); p.im.alpha_composite(ov)
    if wear > 0.6:                                                                               # tear the corner and the edge, then a strip of tape
        cut = Image.new('L', p.im.size, 0); c_ = ImageDraw.Draw(cut); z = [(w, 0), (w * 0.80, 0), (w * 0.825, h * 0.08), (w * 0.86, h * 0.10), (w * 0.875, h * 0.20), (w * 0.93, h * 0.23), (w * 0.945, h * 0.33), (w, h * 0.37)]
        c_.polygon([(x * S, y * S) for x, y in z], fill=255)
        for x in range(int(w * 0.08), int(w * 0.72), int(58 * k)): j = r.uniform(5, 20) * k; c_.polygon([(x * S, h * S), ((x + 12 * k) * S, (h - j) * S), ((x + 26 * k) * S, h * S)], fill=255)
        a = np.array(p.im.getchannel('A')); a[np.array(cut) > 0] = 0; p.im.putalpha(Image.fromarray(a)); p.line([(x, y) for x, y in z[1:]], INK, 4)
        tp = Image.new('RGBA', p.im.size, (0, 0, 0, 0)); ImageDraw.Draw(tp).polygon([(x * w * S, y * h * S) for x, y in ((0.40, 0.04), (0.50, 0.02), (0.60, 0.97), (0.50, 0.985))], fill=(250, 244, 206, 130), outline=(190, 176, 120, 200)); p.im.alpha_composite(tp)
    return p.img()


@functools.lru_cache(maxsize=8)
def shred_heap(w=620, n=520, seed=162, cols=((196, 150, 104), (150, 170, 120), (170, 150, 190), (214, 190, 130))):
    """A heap of shredded old notes (what happens to soiled ones); base at the bottom edge."""
    h = int(w * 0.5); p = Pen(w, h); r = _rng(seed); p.poly([(8, h - 4), (w * .20, h * .52), (w * .40, h * .20), (w * .52, h * .12), (w * .66, h * .26), (w * .84, h * .58), (w - 8, h - 4)], (150, 126, 92), lw=5)
    for _ in range(n):
        x = r.uniform(0.04, 0.96); top = np.interp(x, (0, .2, .4, .52, .66, .84, 1), (1, .5, .18, .09, .24, .56, 1)); y = r.uniform(top, 0.97); a = r.uniform(0, math.pi); L = r.uniform(12, 26) * w / 620
        dx, dy = math.cos(a) * L, math.sin(a) * L * .6; p.line([(x * w - dx, y * h - dy), (x * w, y * h + r.uniform(-4, 4)), (x * w + dx, y * h + dy)], cols[int(r.integers(len(cols)))], 6 * w / 620)
    return p.img()


# ---------------------------------------------------------------- air drops and splashdowns (20 Dec 2026 1:30 PM, Gaganyaan parachute reel)
@functools.lru_cache(maxsize=3)
def farmland_air(width=1500, seed=181, horizon=960):
    """Farmland seen from a plane: sky, haze on the horizon, winter fields shrinking into the distance and a river."""
    im = sky(width, H, (92, 152, 208), (226, 238, 242)).copy(); r = _rng(seed); p = Pen(width, H)
    cols = [(150, 176, 92), (186, 168, 98), (206, 188, 110), (122, 156, 84), (170, 140, 92), (222, 196, 84), (140, 168, 104)]
    ys = [horizon]; step = 16
    while ys[-1] < H: ys.append(ys[-1] + step); step *= 1.42
    vx = width * 0.5
    for a, b in zip(ys, ys[1:]):
        ka, kb = (a - horizon + 30) / 300, (b - horizon + 30) / 300; n = 26; edges = [(i - n / 2) * 190 + r.integers(-40, 40) for i in range(n + 1)]
        for e0, e1 in zip(edges, edges[1:]):
            q = [(vx + e0 * ka, a), (vx + e1 * ka, a), (vx + e1 * kb, b), (vx + e0 * kb, b)]
            if max(x for x, _ in q) < -50 or min(x for x, _ in q) > width + 50: continue
            f = min(1, (a - horizon) / 260); c0 = cols[int(r.integers(0, len(cols)))]; c1 = tuple(int(v * f + w_ * (1 - f)) for v, w_ in zip(c0, (206, 220, 214)))
            p.poly(q, c1, ol=tuple(int(v * 0.86) for v in c1), lw=2)
    riv = [(vx + 180 + 60 * math.sin(i / 3.2) * (1 + i / 5), horizon + 4 + (i / 24) ** 1.8 * (H - horizon)) for i in range(25)]
    L = [(x - 3 - i * 2.4, y) for i, (x, y) in enumerate(riv)]; R_ = [(x + 3 + i * 2.4, y) for i, (x, y) in enumerate(riv)]
    p.poly(L + R_[::-1], (126, 178, 204), ol=None); p.rect([0, horizon - 4, width, horizon + 12], (222, 234, 236, 180), ol=None)
    im.alpha_composite(p.img()); return im


@functools.lru_cache(maxsize=3)
def sea_air(width=1500, seed=183, horizon=1080, top=(84, 146, 206), bottom=(228, 240, 244)):
    """Open sky over open sea: the place a capsule comes down."""
    im = sky(width, H, top, bottom).copy(); g = sky(width, H - horizon, (70, 140, 178), (28, 84, 130)); im.paste(g, (0, horizon)); r = _rng(seed); p = Pen(width, H)
    p.rect([0, horizon - 3, width, horizon + 3], (236, 246, 248), ol=None)
    for _ in range(150):
        y = horizon + 10 + (r.random() ** 1.6) * (H - horizon - 20); k = (y - horizon) / (H - horizon); x = r.random() * width; w = 14 + 90 * k
        p.line([(x, y), (x + w / 2, y - 4 * k - 1), (x + w, y)], (150, 204, 224) if r.random() < .6 else (214, 238, 244), 1.5 + 3 * k)
    im.alpha_composite(p.img()); return im


def rising_clouds(c, t, speed=260, n=6, seed=3, alpha=0.9, y0=230, y1=1440):
    """Clouds streaming upwards past the camera, so whatever hangs in the middle looks like it's falling."""
    r = _rng(seed); span = y1 - y0 + 500
    for k in range(n):
        x = 60 + r.random() * 960; w = int(180 + 40 * int(r.integers(0, 5))); ph = r.random(); sp = 0.7 + 0.6 * r.random()
        y = y1 + 250 - ((t * speed * sp + ph * span) % span); paste(c, cloud(w, seed=k), x, y, alpha=alpha)


@functools.lru_cache(maxsize=4)
def airlifter(w=720, mark='india'):
    """A generic heavy military transport, flying right: high wing, four jets, T-tail, cargo ramp open at the back. Cargo leaves at about (0.17 w, 0.60 h)."""
    h = int(w * 0.46); p = Pen(w, h); B, D_, K = (206, 212, 218), (168, 176, 186), (120, 128, 140)
    p.poly([(w * .05, h * .42), (w * .02, h * .06), (w * .12, h * .06), (w * .27, h * .40)], B, lw=4)                       # fin
    p.poly([(w * .00, h * .03), (w * .16, h * .03), (w * .18, h * .085), (w * .01, h * .085)], D_, lw=4)                    # T-tail
    p.poly([(w * .06, h * .40), (w * .30, h * .36), (w * .84, h * .36), (w * .95, h * .46), (w * .985, h * .55), (w * .95, h * .64), (w * .84, h * .70), (w * .34, h * .70), (w * .20, h * .56)], B, lw=4)
    p.poly([(w * .20, h * .56), (w * .34, h * .70), (w * .25, h * .80), (w * .12, h * .66)], K, lw=4)                        # ramp
    p.poly([(w * .22, h * .555), (w * .335, h * .67), (w * .33, h * .55)], (60, 58, 62), ol=None)
    p.poly([(w * .86, h * .42), (w * .925, h * .46), (w * .93, h * .51), (w * .86, h * .50)], (60, 84, 116), lw=3)          # cockpit
    for k in range(3): p.ell([w * (.44 + .1 * k), h * .46, w * (.465 + .1 * k), h * .515], (110, 150, 186), lw=2)
    p.poly([(w * .50, h * .36), (w * .66, h * .36), (w * .50, h * .56), (w * .36, h * .56)], D_, lw=4)                      # wing
    for x in (.40, .50): p.rect([w * x, h * .56, w * (x + .13), h * .655], (236, 238, 242), lw=4, r=int(h * .045)); p.ell([w * (x + .105), h * .56, w * (x + .145), h * .655], (90, 96, 108), lw=3)
    im = p.img()
    if mark: f = flag(mark, int(w * .062)); im.alpha_composite(f, (int(w * .062), int(h * .16)))
    return im


@functools.lru_cache(maxsize=6)
def drop_pallet(w=220, label='5.25 T', col=(214, 128, 52)):
    """A dummy weight on a metal platform, the thing a parachute test drops."""
    h = int(w * .72); p = Pen(w, h)
    p.rect([w * .14, h * .10, w * .86, h * .74], col, lw=5, r=10); p.rect([w * .03, h * .72, w * .97, h * .94], (150, 156, 168), lw=5, r=8)
    for k in range(5): p.ell([w * (.12 + .17 * k), h * .79, w * (.17 + .17 * k), h * .87], (90, 96, 108), ol=None)
    for x in (.22, .78): p.line([(w * x, h * .12), (w * .5, 3)], (90, 86, 84), 4)
    p.text(label, w / 2, h * .43, int(w * .17), (255, 250, 240)); return p.img()


def pallet_under(opens=(1.0, 1.0, 1.0), w=240, box=170, lean=40, sway=0.0, label='5.25 T'):
    """drop_pallet() hanging under one to three parachutes (the same geometry as capsule_under)."""
    n = len(opens); ch_ = [parachute(w, round(o, 2)) for o in opens]; ch = ch_[0].height; W_ = int(w * (1.0 if n == 1 else 2.5) + 60)
    b = drop_pallet(box, label); cx = W_ / 2; jy = ch + 26; im = Image.new('RGBA', (W_, int(jy + b.height + 10)), (0, 0, 0, 0))
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        th = -(i - (n - 1) / 2) * lean + sway; a = math.radians(th); d = ch / 2 - 4; r = ch_[i].rotate(th, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(r, (max(0, int(cx - d * math.sin(a) - r.width / 2)), max(0, int(jy - 4 - d * math.cos(a) - r.height / 2))))
    im.alpha_composite(b, (int(cx - b.width / 2), int(jy))); return im


@functools.lru_cache(maxsize=6)
def rocket(h=620, mark='india', flame=1):
    """A generic crewed launcher: tall core, two strap-on boosters, an escape tower. flame 0-2 flickers the exhaust."""
    w = int(h * .40); p = Pen(w, h); cx = w / 2; u = h / 620
    for s in (-1, 1):
        x = cx + s * 58 * u; p.poly([(x - 17 * u, 250 * u), (x, 205 * u), (x + 17 * u, 250 * u)], (226, 120, 52), lw=4); p.rect([x - 17 * u, 250 * u, x + 17 * u, 500 * u], (244, 244, 246), lw=4)
        p.poly([(x - 14 * u, 502 * u), (x + 14 * u, 502 * u), (x, (560 + 22 * flame) * u)], (255, 190, 60), (236, 120, 44), 4)
    p.rect([cx - 5 * u, 8 * u, cx + 5 * u, 90 * u], (206, 66, 56), lw=3); p.poly([(cx - 26 * u, 150 * u), (cx - 12 * u, 84 * u), (cx + 12 * u, 84 * u), (cx + 26 * u, 150 * u)], (238, 240, 244), lw=4)
    p.rect([cx - 34 * u, 150 * u, cx + 34 * u, 520 * u], (250, 250, 250), lw=4); p.rect([cx - 34 * u, 330 * u, cx + 34 * u, 350 * u], (226, 120, 52), lw=3)
    p.poly([(cx - 24 * u, 522 * u), (cx + 24 * u, 522 * u), (cx, (580 + 18 * flame) * u)], (255, 214, 90), (236, 120, 44), 4); im = p.img()
    f = flag(mark, int(52 * u)); im.alpha_composite(f, (int(cx - f.width / 2), int(210 * u))); return im


@functools.lru_cache(maxsize=4)
def recovery_ship(w=720):
    """A grey flat-topped helicopter ship, facing right, with one helicopter on deck. Waterline at 0.88 of its height."""
    h = int(w * .42); p = Pen(w, h); u = w / 720; G1, G2 = (150, 160, 172), (186, 194, 202)
    p.rect([330 * u, 60 * u, 470 * u, 150 * u], G2, lw=4); p.rect([360 * u, 22 * u, 430 * u, 62 * u], G2, lw=4); p.line([(395 * u, 22 * u), (395 * u, 2 * u)], INK, 5)
    for k in range(4): p.rect([(346 + 30 * k) * u, 84 * u, (364 + 30 * k) * u, 102 * u], (110, 150, 176), ol=None)
    p.ell([110 * u, 92 * u, 200 * u, 140 * u], (96, 122, 92), lw=4); p.poly([(190 * u, 108 * u), (262 * u, 100 * u), (262 * u, 110 * u), (192 * u, 124 * u)], (96, 122, 92), lw=3)
    p.line([(80 * u, 84 * u), (232 * u, 84 * u)], INK, 5); p.line([(156 * u, 84 * u), (156 * u, 94 * u)], INK, 5)
    p.poly([(8 * u, 148 * u), (712 * u, 148 * u), (650 * u, 282 * u), (60 * u, 282 * u)], G1, lw=5); p.poly([(44 * u, 248 * u), (666 * u, 248 * u), (650 * u, 282 * u), (60 * u, 282 * u)], (150, 62, 54), lw=4)
    return p.img()


@functools.lru_cache(maxsize=4)
def moon_disc(size=380):
    """The Moon, grey with craters."""
    p = Pen(size, size); R = size / 2 - 6; c = size / 2; p.ell([c - R, c - R, c + R, c + R], (214, 212, 204), (120, 116, 110), 5)
    for dx, dy, r_ in ((-.4, -.3, .2), (.3, -.42, .13), (.1, .1, .25), (-.35, .4, .15), (.5, .3, .12), (-.05, -.65, .09), (.2, .62, .13)):
        p.ell([c + (dx - r_) * R, c + (dy - r_) * R, c + (dx + r_) * R, c + (dy + r_) * R], (190, 188, 180), (164, 160, 152), 3)
    return p.img()


def alt_tape(c, m, x=950, y0=420, y1=1240, top=3200, alpha=1.0):
    """A height ruler on the right edge with a red pointer at `m` metres (top = the metres at the upper end)."""
    def fn(d, lay):
        d.rounded_rectangle([x - 18, y0 - 24, x + 18, y1 + 24], radius=18, fill=(20, 24, 38, 190))
        for k in range(0, int(top // 200) + 1):
            y = y1 - (y1 - y0) * k * 200 / top; d.line([(x - (12 if k % 5 == 0 else 7), y), (x + (12 if k % 5 == 0 else 7), y)], fill=(255, 255, 255, 230), width=3)
    overlay(c, fn, alpha); y = y1 - (y1 - y0) * clamp(m / top); s = f'{int(round(m / 10.0) * 10):,} m'; paste(c, pill(s, 'red', 38), x - 26, y, alpha=alpha, anchor='r')


def push_arrows(c, cx, y, power=0.5, n=5, spread=150, t=0.0, col=(52, 120, 214)):
    """Air pushing back: blue arrows under a falling thing, longer and thicker as `power` goes 0 to 1."""
    def fn(d, lay):
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * spread; L = 60 + 230 * power; w = 12 + 20 * power; b = y + 18 * math.sin(t * 9 + k)
            d.line([(x, b + L), (x, b + w * 1.5)], fill=col + (235,), width=int(w)); d.polygon([(x - w * 1.6, b + w * 1.9), (x + w * 1.6, b + w * 1.9), (x, b - w * .6)], fill=col + (235,))
    overlay(c, fn)


# ---------------------------------------------------------------- plastic money (20 Dec 2026 7 PM, plastic ₹10 note reel)
@functools.lru_cache(maxsize=48)
def faded_note(value='N10', w=620, fade=0.0, col=(126, 186, 140), ink=(24, 84, 52), shine=0.35):
    """A plastic note whose ink is washing out: fade 0 = fresh, 1 = almost blank. The plastic itself stays whole."""
    f = round(clamp(fade) * 20) / 20; lt = tuple(min(255, v + 26) for v in col)
    return polymer_note(value, w, tuple(int(v + (232 - v) * 0.55 * f) for v in col), tuple(int(a + (b + (236 - b) * 0.5 - a) * 0.93 * f) for a, b in zip(ink, lt)), shine, 'star')


@functools.lru_cache(maxsize=16)
def atm(w=520, screen='WELCOME', bad=False, col=(58, 98, 158)):
    """A cash machine: hood, screen with any text (red when bad), keypad, card slot, and a cash slot at y = 0.80 h."""
    h = int(w * 1.45); p = Pen(w, h); k = w / 520
    p.rect([6, 60 * k, w - 6, h - 6], (206, 212, 220), lw=6, r=26 * k); p.rect([6, 6, w - 6, 120 * k], col, lw=6, r=26 * k); p.text('ATM', w / 2, 62 * k, int(64 * k))
    p.rect([46 * k, 150 * k, w - 46 * k, 410 * k], (40, 44, 58), lw=5, r=18 * k); p.rect([62 * k, 166 * k, w - 62 * k, 394 * k], (176, 44, 44) if bad else (74, 140, 190), ol=None, r=8 * k)
    ls = screen.split('|'); fs = int(50 * k)
    while max(pfont(fs * S).getlength(l) / S for l in ls) > w - 150 * k: fs -= 1
    for i, l in enumerate(ls): p.text(l, w / 2, 280 * k + (i - (len(ls) - 1) / 2) * fs * 1.25, fs)
    for r_ in range(3):
        for q in range(3): p.rect([(70 + q * 62) * k, (438 + r_ * 44) * k, (120 + q * 62) * k, (472 + r_ * 44) * k], (244, 244, 240), lw=3, r=6)
    p.rect([300 * k, 450 * k, 466 * k, 480 * k], (40, 44, 58), lw=4, r=8); p.text('CARD', 383 * k, 506 * k, int(24 * k), INK)
    p.rect([60 * k, h * 0.80 - 20 * k, w - 60 * k, h * 0.80 + 20 * k], (30, 32, 42), lw=5, r=14 * k)
    return p.img()


@functools.lru_cache(maxsize=16)
def weather_tile(kind='sun', city='JAIPUR', w=290, word=''):
    """A picture tile of a place's weather: 'snow' | 'rain' | 'sun' | 'storm' | 'cloud', with the city's name."""
    h = int(w * 1.3); p = Pen(w, h); k = w / 290
    sky_ = {'snow': (188, 208, 226), 'rain': (126, 148, 170), 'sun': (252, 206, 120), 'storm': (96, 108, 134), 'cloud': (190, 214, 226)}[kind]
    p.rect([4, 4, w - 4, h - 4], sky_, lw=6, r=28 * k); cx = w / 2
    if kind == 'snow':
        p.poly([(22 * k, 250 * k), (110 * k, 90 * k), (160 * k, 170 * k), (200 * k, 120 * k), (268 * k, 250 * k)], (146, 164, 186), lw=4); p.poly([(110 * k, 90 * k), (138 * k, 136 * k), (112 * k, 128 * k), (84 * k, 138 * k)], (255, 255, 255), lw=3); p.poly([(200 * k, 120 * k), (222 * k, 156 * k), (198 * k, 150 * k), (180 * k, 154 * k)], (255, 255, 255), lw=3)
        for x, y in ((50, 60), (200, 50), (250, 110), (40, 150), (160, 40), (236, 200), (80, 210), (150, 220)): p.ell([(x - 7) * k, (y - 7) * k, (x + 7) * k, (y + 7) * k], (255, 255, 255), ol=None)
    if kind in ('rain', 'storm', 'cloud'):
        for x, y, q in ((95, 120, 44), (145, 95, 56), (198, 120, 44)): p.ell([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], (240, 244, 248), lw=4)
        for x, y, q in ((95, 120, 40), (145, 95, 52), (198, 120, 40)): p.ell([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], (240, 244, 248), ol=None)
        p.rect([90 * k, 110 * k, 205 * k, 160 * k], (240, 244, 248), ol=None)
        if kind != 'cloud':
            for i in range(5): x = (80 + i * 34) * k; p.line([(x, (190 + 12 * (i % 2)) * k), (x - 12 * k, (232 + 12 * (i % 2)) * k)], (52, 120, 214) if kind == 'rain' else (150, 196, 246), 8 * k)
    if kind == 'sun':
        for a in range(0, 360, 30): p.line([(cx + 74 * k * math.cos(math.radians(a)), 150 * k + 74 * k * math.sin(math.radians(a))), (cx + 104 * k * math.cos(math.radians(a)), 150 * k + 104 * k * math.sin(math.radians(a)))], (222, 108, 30), 10 * k)
        p.ell([cx - 58 * k, 92 * k, cx + 58 * k, 208 * k], (255, 238, 140), (222, 108, 30), 6 * k)
    p.rect([14 * k, 284 * k, w - 14 * k, h - 16 * k], (252, 250, 246), lw=4, r=18 * k); fs = int(38 * k)
    while pfont(fs * S).getlength(city) / S > w - 56 * k: fs -= 1
    p.text(city, cx, 322 * k, fs, INK)
    return p.img()


@functools.lru_cache(maxsize=24)
def thermometer(h=620, level=0.5, lo='', hi=''):
    """A glass thermometer; level 0-1 is the red column."""
    w = int(h * 0.30); p = Pen(w, h); k = h / 620; cx = w / 2; top, bulb = 24 * k, h - 76 * k
    p.rect([cx - 36 * k, top, cx + 36 * k, bulb + 20 * k], (252, 250, 246), lw=6 * k, r=36 * k); p.ell([cx - 66 * k, bulb - 60 * k, cx + 66 * k, bulb + 70 * k], (252, 250, 246), lw=6 * k)
    y = bulb - 20 * k - (bulb - top - 70 * k) * clamp(level); p.rect([cx - 17 * k, y, cx + 17 * k, bulb + 10 * k], (214, 52, 44), ol=None, r=17 * k); p.ell([cx - 46 * k, bulb - 41 * k, cx + 46 * k, bulb + 51 * k], (214, 52, 44), ol=None)
    for i in range(9): yy = top + 46 * k + i * (bulb - top - 130 * k) / 8; p.line([(cx + 14 * k, yy), (cx + 32 * k, yy)], INK, 4 * k)
    return p.img()


@functools.lru_cache(maxsize=4)
def jeans_pocket(w=760, col=(66, 98, 150)):
    """The front of a denim back pocket (top edge at y = 0): paste a note first, then this over it, so the note sits inside."""
    h = int(w * 1.02); p = Pen(w, h); d_ = tuple(int(v * 0.8) for v in col); st = (236, 176, 84)
    p.poly([(6, 6), (w - 6, 6), (w - 20, h * 0.72), (w / 2, h - 8), (20, h * 0.72)], col, lw=7); p.rect([6, 6, w - 6, w * 0.12], tuple(min(255, v + 14) for v in col), lw=6)
    for y in (w * 0.03, w * 0.09):
        for x in range(26, int(w) - 40, 30): p.line([(x, y), (x + 18, y)], st, 5)
    for m in (22, 38):
        pts = [(m + 4, w * 0.15), (m + 16, h * 0.70), (w / 2, h - 12 - m * 1.1), (w - m - 16, h * 0.70), (w - m - 4, w * 0.15)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(math.hypot(x1 - x0, y1 - y0) // 30)
            for i in range(n): a, b = i / n, (i + .6) / n; p.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], st, 4)
    for x in (22, w - 22): p.ell([x - 11, 20, x + 11, 42], (206, 150, 70), lw=3)
    return p.img()


@functools.lru_cache(maxsize=4)
def shredder(w=760, label='WORN-OUT NOTES'):
    """A big note shredder: feed slot on top (y = 0.12 h), a sign, and strips hanging out at the bottom."""
    h = int(w * 0.62); p = Pen(w, h); r = _rng(5)
    for i in range(44):
        x = w * .14 + i * w * .72 / 43; L = r.uniform(.06, .17) * h; p.line([(x, h * .80), (x + r.uniform(-6, 6), h * .82 + L)], ((196, 150, 104), (150, 170, 120), (170, 150, 190), (214, 190, 130))[i % 4], 8)
    p.rect([8, h * .10, w - 8, h * .82], (96, 104, 120), lw=7, r=28); p.rect([w * .10, h * .05, w * .90, h * .17], (40, 44, 58), lw=6, r=16); p.rect([w * .16, h * .34, w * .84, h * .56], (250, 244, 226), lw=5, r=12); p.text(label, w / 2, h * .45, int(w * .062), INK)
    for x in (.13, .87): p.ell([w * x - 13, h * .68 - 13, w * x + 13, h * .68 + 13], (46, 160, 90) if x < .5 else (214, 52, 44), lw=3)
    p.rect([w * .10, h * .76, w * .90, h * .82], (40, 44, 58), lw=5, r=8)
    return p.img()


def sun_rays(c, x, y, r0=230, r1=1500, t=0.0, n=16, col=(255, 236, 150), a=70):
    """Slowly turning rays behind a blazing sun."""
    def fn(d, lay):
        for k in range(n):
            q = math.radians(360 / n * k + t * 9); u = math.radians(360 / n * .25); d.polygon([(x + r0 * math.cos(q - u), y + r0 * math.sin(q - u)), (x + r1 * math.cos(q - u), y + r1 * math.sin(q - u)), (x + r1 * math.cos(q + u), y + r1 * math.sin(q + u)), (x + r0 * math.cos(q + u), y + r0 * math.sin(q + u))], fill=col + (a,))
    overlay(c, fn)


_flag1 = flag
@functools.lru_cache(maxsize=32)
def flag(country='india', w=150):
    """All the earlier flags, and from 20 Dec 2026 'nigeria'."""
    if country != 'nigeria': return _flag1(country, w)
    h = int(w * 0.5); p = Pen(w, h); p.rect([2, 2, w - 2, h - 2], (255, 255, 255), ol=None)
    for a in (0, 2): p.rect([2 + a * (w - 4) / 3, 2, 2 + (a + 1) * (w - 4) / 3, h - 2], (0, 135, 81), ol=None)
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


# ---- 20 Dec 2026 strategy session: a light tank, high mountains, and a village being counted at night ----
@functools.lru_cache(maxsize=8)
def light_tank(w=620, col=(150, 152, 96), heavy=False, label=''):
    """A generic tank from the side (tracks at the bottom edge); heavy=True is the bigger, darker kind, for a size comparison.
    No real tank is copied. `label` goes on a plate on the hull ('25 tonnes')."""
    h = int(w * (0.50 if heavy else 0.44)); p = Pen(w, h); k = w / 620; d_ = tuple(int(v * .78) for v in col); dk = (62, 60, 58)
    if heavy: col = tuple(int(v * .82) for v in col); d_ = tuple(int(v * .78) for v in col)
    top, hull = h * (.10 if heavy else .16), h * .46
    p.rect([w * .60, top + h * .13, w * .985, top + h * .19], d_, lw=3.5, r=4 * k); p.rect([w * .93, top + h * .115, w * .99, top + h * .205], dk, lw=3, r=4 * k)
    p.poly([(w * .24, hull), (w * .28, top + h * .02), (w * .56, top + h * .02), (w * .67, hull)], col, lw=5); p.rect([w * .33, top - h * .05, w * .43, top + h * .03], d_, lw=3.5, r=5 * k)
    p.line([(w * .29, top + h * .02), (w * .25, top - h * .08)], dk, 4)
    p.poly([(w * .05, hull), (w * .86, hull), (w * .95, h * .62), (w * .90, h * .72), (w * .06, h * .72), (w * .02, h * .60)], col, lw=5)
    p.rect([w * .03, h * .64, w * .94, h * .97], dk, lw=5, r=h * .16); n = 7 if heavy else 6; r = h * .105
    for i in range(n): x = w * .115 + i * w * .745 / (n - 1); p.ell([x - r, h * .805 - r, x + r, h * .805 + r], (168, 164, 150), lw=4); p.ell([x - r * .32, h * .805 - r * .32, x + r * .32, h * .805 + r * .32], dk, lw=2)
    if label: p.rect([w * .12, hull + h * .025, w * .64, h * .625], (250, 246, 232), lw=3, r=6 * k); p.text(label, w * .38, hull + h * .09, int(h * .105), INK)
    return p.img()


@functools.lru_cache(maxsize=4)
def ladakh_world(width=1500, seed=131, night=False):
    """A high cold desert: bare brown and violet ridges with snow on the tops, a gravel plain. Vehicles stand at y 1300."""
    c = (sky(width, H, (24, 32, 62), (70, 84, 124)) if night else sky(width, H, (92, 156, 214), (214, 232, 242))).copy(); p = Pen(width, H); r = _rng(seed)
    for (col, base, amp, step, snow) in (((150, 132, 150), 900, 330, 250, .42), ((168, 136, 112), 1060, 260, 210, .22), ((190, 158, 122), 1190, 150, 260, 0)):
        if night: col = tuple(int(v * .5) for v in col)
        xs = list(range(-step, width + 2 * step, step)); ys = [base - amp * (r.uniform(.55, 1) if i % 2 else r.uniform(.12, .4)) for i in range(len(xs))]
        p.poly([(-step, 1500)] + list(zip(xs, ys)) + [(width + 2 * step, 1500)], col, ol=tuple(int(v * .72) for v in col), lw=4)
        for i in range(1, len(xs) - 1):
            if snow and ys[i] < ys[i - 1] and ys[i] < ys[i + 1]:
                a, b = snow, snow * .9; L = (xs[i] + (xs[i - 1] - xs[i]) * a, ys[i] + (ys[i - 1] - ys[i]) * a); R = (xs[i] + (xs[i + 1] - xs[i]) * b, ys[i] + (ys[i + 1] - ys[i]) * b)
                my = max(L[1], R[1]); p.poly([(xs[i], ys[i]), R, (xs[i] + (R[0] - xs[i]) * .35, my - 34), (xs[i], my + 4), (xs[i] + (L[0] - xs[i]) * .45, my - 30), L], (206, 216, 236) if night else (250, 252, 255), ol=None)
    g = (92, 82, 84) if night else (206, 180, 142); p.rect([-10, 1190, width + 10, H], g, ol=None)
    for _ in range(90): x, y, q, m = r.uniform(0, width), r.uniform(1210, 1440), r.uniform(5, 17), r.uniform(.74, .92); p.ell([x, y, x + q * 1.7, y + q], tuple(int(v * m) for v in g), ol=None)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=8)
def count_house(w=300, lit=True, num='', wall=(206, 164, 120)):
    """A thatched mud house at night with a lamp in the doorway; lit=False is dark (not counted yet). `num` is chalked on the wall once it's counted."""
    h = int(w * .92); p = Pen(w, h); k = w / 300; wl = wall if lit else tuple(int(v * .42) for v in wall); th = (186, 146, 84) if lit else (84, 70, 56)
    p.rect([w * .12, h * .42, w * .88, h * .98], wl, lw=5); p.poly([(w * .01, h * .48), (w * .24, h * .06), (w * .76, h * .06), (w * .99, h * .48)], th, lw=5)
    for i in range(9): x = w * (.12 + i * .095); p.line([(w * .5 + (x - w * .5) * .62, h * .10), (x, h * .45)], tuple(int(v * .8) for v in th), 3)
    p.rect([w * .40, h * .56, w * .62, h * .98], (255, 214, 120) if lit else (34, 30, 36), lw=4.5)
    if lit: p.poly([(w * .455, h * .90), (w * .565, h * .90), (w * .54, h * .955), (w * .48, h * .955)], (176, 92, 54), lw=3); p.ell([w * .487, h * .80, w * .533, h * .905], (255, 140, 40), (214, 92, 30), 2)
    if num: p.text(num, w * .255, h * .72, int(50 * k), (255, 255, 255))
    return p.img()


# ---- 21 Dec 2026 (India-EU trade deal): the EU flag and a treaty that signs itself
_flag_pre_eu = flag
def _star(p, cx, cy, r, col):
    pts = [(cx + (r if k % 2 == 0 else r * 0.4) * math.cos(math.radians(-90 + 36 * k)), cy + (r if k % 2 == 0 else r * 0.4) * math.sin(math.radians(-90 + 36 * k))) for k in range(10)]
    p.poly(pts, col, ol=None)
@functools.lru_cache(maxsize=32)
def flag(country='india', w=150):
    """All the earlier countries, plus 'eu' (from 21 Dec 2026): blue with a ring of 12 gold stars."""
    if country != 'eu': return _flag_pre_eu(country, w)
    h = int(w * 0.66); p = Pen(w, h); p.rect([2, 2, w - 2, h - 2], (0, 51, 153), ol=None); R = h * 0.32
    for k in range(12): a = math.radians(-90 + 30 * k); _star(p, w / 2 + R * math.cos(a), h / 2 + R * math.sin(a), h * 0.055, (255, 204, 0))
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


@functools.lru_cache(maxsize=64)
def treaty_doc(w=520, title='FREE TRADE AGREEMENT', left='INDIA', right='EUROPE', signed=(1.0, 1.0), seal=False):
    """A two-party agreement on cream paper, with two signature lines; `signed` = how far each squiggle has been drawn (0..1)."""
    h = int(w * 1.18); p = Pen(w, h); k = w / 520
    p.rect([6, 6, w - 6, h - 6], (252, 248, 236), lw=5, r=10)
    p.text(title, w / 2, 70 * k, int(34 * k), INK); p.line([(60 * k, 104 * k), (w - 60 * k, 104 * k)], (160, 140, 100), 3)
    for i in range(9): y = (150 + 34 * i) * k; p.line([(60 * k, y), (w - (60 + (40 if i % 3 == 2 else 0)) * k, y)], (196, 190, 176), 5)
    for j, (lab, sp) in enumerate(((left, signed[0]), (right, signed[1]))):
        x0 = (50 + j * 240) * k; x1 = x0 + 200 * k; y = h - 110 * k
        p.line([(x0, y), (x1, y)], INK, 3); p.text(lab, (x0 + x1) / 2, y + 34 * k, int(26 * k), (90, 86, 80))
        if sp > 0:
            n = max(2, int(40 * sp)); pts = [(x0 + 10 * k + 180 * k * i / 40, y - 22 * k - 18 * k * math.sin(i * 0.9 + j) * (1 - i / 60)) for i in range(n)]
            p.line(pts, (30, 50, 120), 5)
    if seal: r = 46 * k; p.ell([w / 2 - r, h - 200 * k - r, w / 2 + r, h - 200 * k + r], (196, 52, 44), (150, 30, 30), 4); p.text('SEAL', w / 2, h - 200 * k, int(22 * k), (255, 240, 220))
    return p.img()


@functools.lru_cache(maxsize=8)
def fountain_pen(w=300):
    """A fountain pen lying at an angle, nib at the bottom left (paste it at the nib point + (w*0.42, -w*0.3))."""
    h = int(w * 0.75); p = Pen(w, h)
    p.poly([(w * 0.08, h * 0.92), (w * 0.2, h * 0.7), (w * 0.28, h * 0.78)], (220, 196, 120), lw=3)
    p.poly([(w * 0.2, h * 0.7), (w * 0.86, h * 0.06), (w * 0.96, h * 0.16), (w * 0.28, h * 0.78)], (24, 30, 46), lw=4)
    p.line([(w * 0.5, h * 0.46), (w * 0.62, h * 0.34)], (232, 184, 64), 6)
    return p.img()


# ---- 22 Dec 2026 (census reel): a census form on a phone, a village at night, a list with a ceiling
@functools.lru_cache(maxsize=64)
def census_phone(w=420, title='CENSUS 2027', rows=('Name', 'Age', 'Mobile (if any)', 'Bank accounts: how many?'), ticks=0):
    """A generic phone showing a form: a header and question rows; the first `ticks` rows get a green tick. No real app or logo."""
    h = int(w * 1.95); p = Pen(w, h); k = w / 420
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (246, 243, 236), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.15], (40, 64, 120), ol=None, r=int(w * 0.07)); p.rect([w * 0.06, h * 0.11, w * 0.94, h * 0.15], (40, 64, 120), ol=None)
    p.text(title, w / 2, h * 0.10, int(34 * k), (255, 255, 255))
    y = h * 0.19; rh = h * 0.115
    for i, l in enumerate(rows):
        p.rect([w * 0.10, y, w * 0.90, y + rh * 0.82], (255, 255, 255), ol=(196, 190, 178), lw=2, r=int(10 * k))
        f = pfont(int(24 * k) * S); s = l
        while f.getlength(s) / S > w * 0.56 and len(s) > 4: s = s[:-2]
        if s != l: s = s.rstrip() + '…'
        p.d.text(((w * 0.14) * S, (y + rh * 0.41) * S), s, font=f, fill=_c(INK), anchor='lm')
        bx = w * 0.76; by = y + rh * 0.18; bs = rh * 0.46
        p.rect([bx, by, bx + bs, by + bs], (226, 244, 230) if i < ticks else (255, 255, 255), ol=(46, 124, 84) if i < ticks else (170, 164, 150), lw=3, r=int(6 * k))
        if i < ticks: p.line([(bx + bs * .2, by + bs * .52), (bx + bs * .42, by + bs * .76), (bx + bs * .82, by + bs * .24)], (46, 124, 84), int(6 * k))
        y += rh
    return p.img()


@functools.lru_cache(maxsize=4)
def village_night(width=1500, seed=11, ground=1250):
    """A village at night: starry sky, a dark tree line and an earth ground from y `ground`. Stand count_house() on it."""
    c = night_sky(width, H, seed=seed, n=160, top=(14, 18, 40), bottom=(52, 54, 92)).copy(); p = Pen(width, H); r = _rng(seed)
    pts = [(-20, ground - 60)] + [(x, ground - 90 - r.uniform(0, 120) * (0.4 + 0.6 * ((x // 70) % 2))) for x in range(0, width + 80, 70)] + [(width + 20, ground - 60), (width + 20, ground + 5), (-20, ground + 5)]
    p.poly(pts, (26, 34, 40), ol=None)
    p.rect([-10, ground, width + 10, H], (92, 70, 54), ol=None)
    for _ in range(70): x, y, q = r.uniform(0, width), r.uniform(ground + 20, H - 300), r.uniform(6, 16); p.ell([x, y, x + q * 1.8, y + q], (78, 60, 46), ol=None)
    p.ell([width * 0.78, 330, width * 0.78 + 120, 450], (244, 238, 210), (200, 196, 170), 3)
    c.alpha_composite(p.img()); return c


@functools.lru_cache(maxsize=64)
def cap_bar(w=900, filled=0.0, cap_label='LIMIT', fill_label='', title='', col=(46, 124, 84)):
    """A white card with a horizontal bar that fills up to `filled` (0..1) and a red limit line at the right end."""
    h = 300 if title else 230; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], (252, 250, 246), lw=4, r=24)
    y0 = 70 if title else 30
    if title: p.text(title, w / 2, 40, 38, INK)
    x0, x1, by, bh = 40, w - 70, y0 + 30, 70
    p.rect([x0, by, x1, by + bh], (232, 228, 218), lw=3, r=14)
    if filled > 0: p.rect([x0, by, x0 + (x1 - x0) * min(1, filled), by + bh], col, lw=3, r=14)
    p.line([(x1 + 10, by - 24), (x1 + 10, by + bh + 24)], (196, 52, 44), 8)
    if fill_label: p.text(fill_label, x0 + (x1 - x0) * min(1, max(filled, .3)) / 2 + 10, by + bh / 2, 34, (255, 255, 255))
    p.text(cap_label, x1 - 150, by + bh + 52, 32, (196, 52, 44))
    return p.img()


# ---- 22 Dec 2026 (Zorawar reel): falling snow and a bolt-on armour plate ----
def snow(c, t, n=70, seed=3, speed=120, a=220):
    """Snowflakes drifting down over the whole frame (y 230-1430); more n and speed for a blizzard."""
    import random as _r
    r = _r.Random(seed); pts = [(r.uniform(0, W), r.uniform(0, 1400), r.uniform(3, 8), r.uniform(.6, 1.4)) for _ in range(n)]
    def fn(d, lay):
        for x, y0, s_, sp in pts:
            y = 230 + (y0 + t * speed * sp) % 1200; xx = x + math.sin(t * 1.5 + y0) * 20
            d.ellipse([xx - s_, y - s_, xx + s_, y + s_], fill=(255, 255, 255, a))
    overlay(c, fn)


@functools.lru_cache(maxsize=8)
def armour_plate(w=120, h=70):
    """A grey bolted plate; drop a few onto light_tank() to show armour being added."""
    p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (120, 124, 132), lw=4, r=6)
    for x in (.2, .8):
        for y in (.3, .7): p.ell([w * x - 5, h * y - 5, w * x + 5, h * y + 5], (80, 84, 92), ol=None)
    return p.img()


# ------------------------------------------------------------------ rivers and barrages (23 Dec 2026, Ganga water treaty reel)
# river_map() sketch of a river crossing a border and splitting at a barrage (not a map) + flow() moving water along FULL/CAN,
# barrage_mark()/border_mark() on it; barrage_scene(c, t, mood='day'|'dusk', open_) a front view of a barrage whose gates lift;
# dry_world() a dried riverbed; timeline() a year line; lectern_pair() Dhaka/New Delhi lecterns; press_room(); letter_fly().
import bisect as _bisect, random as _random
from reel import envelope, prog
WATER = (84, 150, 204); WATER_D = (44, 78, 120); FOAM = (236, 246, 255); SAND = (226, 204, 150)
RIV = [(-60, 430), (120, 470), (300, 560), (470, 700)]
MAIN = [(470, 700), (620, 800), (800, 880), (980, 940), (1140, 975)]
CANAL = [(470, 700), (440, 860), (410, 1030), (390, 1190)]
BX, BY = 470, 700


def _path(pts):
    P = curve(pts, 90); L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    return P, L
def path_at(path, s):
    P, L = path; d = max(0.0, min(1.0, s)) * L[-1]; i = min(max(_bisect.bisect(L, d) - 1, 0), len(P) - 2)
    f = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); return P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f
FULL = _path(RIV + MAIN[1:]); CAN = _path(CANAL)


def flow(c, path, t, n=14, speed=0.06, r=7, col=FOAM, a=230, upto=1.0, seed=0):
    """Water moving along a drawn river: short dashes travelling along `path` (from _path)."""
    def fn(d, lay):
        for i in range(n):
            s = (i / n + t * speed + seed * 0.37) % 1
            if s > upto: continue
            x, y = path_at(path, s); d.ellipse([x - r * 1.7, y - r * 0.8, x + r * 1.7, y + r * 0.8], fill=col + (a,))
    overlay(c, fn)


@functools.lru_cache(maxsize=4)
def river_map(canal=True):
    """A sketch of a river crossing a border and splitting at a barrage (not a map): fields, the river, a feeder canal."""
    im = Image.new('RGBA', (W, H), (226, 232, 196, 255)); p = Pen(W, H); r = _random.Random(4)
    for i in range(46):
        x, y, s = r.uniform(-60, W), r.uniform(240, 1440), r.uniform(70, 170)
        col = (212, 224, 172) if i % 3 == 0 else ((236, 230, 192) if i % 3 == 1 else (222, 230, 182))
        p.rect([x, y, x + s * 1.6, y + s], col, ol=col, lw=1, r=18)
    for i in range(26):
        x, y = r.uniform(0, W), r.uniform(260, 1420)
        if min(math.dist((x, y), q) for q in FULL[0] + CAN[0]) < 90: continue
        p.ell([x - 16, y - 16, x + 16, y + 16], (120, 160, 96), lw=3); p.line([(x, y + 16), (x, y + 30)], (110, 84, 60), 5)
    P = FULL[0]; p.line(P, WATER_D, 94); p.line(P, WATER, 78); p.line(P, (120, 178, 222), 26)
    if canal:
        Q = CAN[0]; p.line(Q, WATER_D, 46); p.line(Q, WATER, 34)
    im.alpha_composite(p.img()); return im


def barrage_mark(c, x=BX, y=BY, s=1.0, alpha=1.0):
    """The barrage as a bar across the river on river_map()."""
    u = (0.8, 0.6); v = (-0.6, 0.8); L, Tk = 74 * s, 16 * s
    pts = [(x + v[0] * L * sx + u[0] * Tk * sy, y + v[1] * L * sx + u[1] * Tk * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def fn(d, lay):
        d.polygon(pts, fill=(196, 192, 182, int(255 * alpha)), outline=INK + (int(255 * alpha),), width=5)
        for k in range(-3, 4):
            cx, cy = x + v[0] * L * k / 4, y + v[1] * L * k / 4; d.line([(cx - u[0] * Tk, cy - u[1] * Tk), (cx + u[0] * Tk, cy + u[1] * Tk)], fill=INK + (int(255 * alpha),), width=3)
    overlay(c, fn)


def border_mark(c, s_at=0.66, p=1.0):
    """A short dashed line across the river only, where it crosses the border."""
    x, y = path_at(FULL, s_at); v = (-0.45, 0.89)
    def fn(d, lay):
        for k in range(-7, 7):
            if k % 2: continue
            a, b = k * 14 * p, (k + 1) * 14 * p
            d.line([(x + v[0] * a, y + v[1] * a), (x + v[0] * b, y + v[1] * b)], fill=(196, 52, 44, 255), width=8)
    overlay(c, fn)


@functools.lru_cache(maxsize=6)
def barrage_back(mood='day'):
    top, bot = {'day': ((112, 170, 220), (234, 240, 236)), 'dusk': ((46, 44, 86), (232, 150, 104))}[mood]
    im = sky(W, H, top, bot).copy(); p = Pen(W, H); r = _random.Random(9)
    tree = (110, 144, 86) if mood == 'day' else (60, 70, 62)
    p.rect([-10, 560, W + 10, 640], tree, ol=tree, lw=1)
    for i in range(30):
        x = r.uniform(-20, W + 20); s = r.uniform(30, 60); p.ell([x - s, 560 - s * 0.8, x + s, 560 + s * 0.6], tree, ol=tuple(v - 25 for v in tree), lw=3)
    up = (70, 128, 182) if mood == 'day' else (54, 70, 110)
    dn = WATER if mood == 'day' else (70, 92, 132)
    p.rect([-10, 640, W + 10, 1000], up, ol=up, lw=1)
    p.rect([-10, 1000, W + 10, H], dn, ol=dn, lw=1)
    im.alpha_composite(p.img()); return im


@functools.lru_cache(maxsize=4)
def barrage_front(mood='day', sign='FARAKKA BARRAGE'):
    p = Pen(W, H); con = (204, 198, 186) if mood == 'day' else (150, 146, 150)
    for x in range(-20, W + 60, 124):
        p.rect([x, 640, x + 38, 1010], con, lw=4)
        p.poly([(x - 6, 1010), (x + 44, 1010), (x + 30, 1040), (x + 8, 1040)], tuple(v - 20 for v in con), lw=3)
    p.rect([-10, 588, W + 10, 652], con, lw=5)
    for x in range(0, W, 46): p.line([(x, 560), (x, 588)], INK, 5)
    p.line([(-10, 560), (W + 10, 560)], INK, 6)
    for x in (120, 540, 960):
        p.line([(x, 560), (x, 470)], (70, 74, 84), 7); p.ell([x - 16, 456, x + 16, 480], (255, 236, 170) if mood == 'dusk' else (236, 236, 230), lw=3)
    if sign:
        p.rect([W / 2 - 220, 596, W / 2 + 220, 644], (40, 66, 110), lw=3, r=8); p.text(sign, W / 2, 620, 30, (255, 255, 255))
    return p.img()


def barrage_scene(c, t, mood='day', open_=1.0, sign='FARAKKA BARRAGE', zoom=1.0, dy=140):
    """Front view of a river barrage: gates lift by `open_` (0..1) and water rushes out under them; `dy` lowers it."""
    base = barrage_back(mood).copy()
    def fn(d, lay):
        for i, x in enumerate(range(-20, W + 60, 124)):
            x0, x1 = x + 38, x + 124
            gb = 930 - 250 * open_
            d.rectangle([x0, 640, x1, 1000], fill=(54, 96, 146, 255) if mood == 'day' else (40, 54, 90, 255))
            d.rectangle([x0 + 2, gb - 300, x1 - 2, gb], fill=(118, 132, 150, 255), outline=INK + (255,), width=4)
            for k in range(1, 4): d.line([(x0 + 2, gb - 75 * k), (x1 - 2, gb - 75 * k)], fill=(90, 102, 118, 255), width=3)
            if open_ > 0.02:
                d.rectangle([x0, gb, x1, 1010], fill=(150, 200, 236, 255))
                hh = 1010 - gb
                for j in range(5):
                    yy = gb + ((t * 260 + j * hh / 5 + i * 17) % max(1, hh))
                    d.line([(x0 + 8 + j * 13, yy), (x0 + 8 + j * 13, min(1010, yy + 26))], fill=FOAM + (255,), width=5)
        r = _random.Random(3)
        for k in range(26):
            x = r.uniform(0, W); sp = r.uniform(50, 110) * (0.4 + open_)
            yy = 1020 + ((t * sp + k * 37) % 420); w_ = 30 + (yy - 1020) * 0.18
            d.arc([x - w_, yy - 8, x + w_, yy + 8], 200, 340, fill=FOAM + (200,), width=4)
    overlay(base, fn)
    base.alpha_composite(barrage_front(mood, sign))
    if dy:
        top = base.getpixel((W // 2, 2)); sh = Image.new('RGBA', (W, H), top); sh.alpha_composite(base.crop((0, 0, W, H - dy)), (0, dy)); base = sh
    if zoom != 1.0: base = view(base, x=0, y=0, zoom=zoom)
    c.alpha_composite(base)


@functools.lru_cache(maxsize=2)
def dry_world():
    """A river in a dry summer: a wide bed of cracked sand with a thin channel left, a country boat on the sand."""
    im = sky(W, H, (226, 182, 118), (250, 236, 200)).copy(); p = Pen(W, H); r = _random.Random(12)
    p.rect([-10, 600, W + 10, 680], (168, 156, 96), ol=(168, 156, 96), lw=1)
    for i in range(14):
        x = r.uniform(0, W); s = r.uniform(24, 46); p.line([(x, 640), (x, 600 - s)], (110, 84, 60), 5); p.ell([x - s, 600 - s * 1.8, x + s, 600 - s * 0.6], (150, 150, 80), lw=3)
    p.rect([-10, 660, W + 10, H], SAND, ol=SAND, lw=1)
    ch = [(600, 660), (560, 820), (640, 980), (520, 1180), (470, 1440)]
    cp = curve(ch, 60); p.line(cp, (150, 130, 92), 40); p.line(cp, (110, 164, 206), 26)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(700, 1430)
        if min(math.dist((x, y), q) for q in cp) < 60: continue
        pts = [(x, y)]
        for k in range(3): pts.append((pts[-1][0] + r.uniform(-34, 34), pts[-1][1] + r.uniform(-18, 18)))
        p.line(pts, (186, 156, 104), 4)
    bx, by = 820, 1140
    p.poly([(bx - 170, by - 30), (bx + 170, by - 46), (bx + 120, by + 30), (bx - 130, by + 34)], (150, 96, 60), lw=5)
    p.line([(bx - 150, by - 26), (bx + 150, by - 40)], (196, 140, 90), 6); p.line([(bx + 40, by - 40), (bx + 120, by - 210)], (110, 80, 52), 7)
    im.alpha_composite(p.img()); return im


def timeline(c, t, t0, items, y=900, x0=120, x1=960, upto=99):
    """A year line: items = [(year, label, style, start_offset)], each pops in at its time."""
    overlay(c, lambda d, lay: d.line([(x0, y), (x1, y)], fill=INK + (255,), width=8))
    n = len(items)
    for i, (yr, lab, sty, dt) in enumerate(items[:upto]):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        q = prog(t, t0 + dt, 0.35)
        if q <= 0: continue
        overlay(c, lambda d, lay, x=x: d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=GOLD + (255,), outline=INK + (255,), width=5))
        paste(c, text_img(yr, 'anton', 74, INK), x, y - 90, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))
        paste(c, pill(lab, sty, 30), x, y + 80 + (i % 2) * 70, scale=0.6 + 0.4 * back(q), alpha=eo(q * 1.5))


def lectern_pair(c, t, hot=None):
    """Two lecterns, Dhaka on the left and New Delhi on the right, a speaker behind each; `hot` lifts one."""
    for x, lab, ctry, shirt in ((290, 'DHAKA', 'bangladesh', (60, 110, 90)), (790, 'NEW DELHI', 'india', (90, 110, 160))):
        on = hot is None or hot == ctry; a = 1.0 if on else 0.45
        paste(c, person('office', shirt, 1 if ctry == 'india' else 2, 380), x, 880, alpha=a)
        paste(c, lectern(330, lab), x, 1150, alpha=a)
        paste(c, flag(ctry, 120), x + 175 * (1 if x > 540 else -1), 760, alpha=a)


@functools.lru_cache(maxsize=1)
def press_room():
    im = Image.new('RGBA', (W, H), (232, 222, 202, 255)); p = Pen(W, H)
    for x in range(0, W, 90): p.line([(x, 230), (x, 1300)], (222, 210, 188), 4)
    p.rect([-10, 1300, W + 10, H], (150, 116, 86), ol=(150, 116, 86), lw=1)
    p.rect([W / 2 - 4, 300, W / 2 + 4, 1300], (210, 196, 172), ol=(210, 196, 172), lw=1)
    im.alpha_composite(p.img()); return im


def letter_fly(c, t, t0, a=(860, 1080), b=(250, 420), dur=1.6):
    q = eio(prog(t, t0, dur))
    if q <= 0: return
    x = a[0] + (b[0] - a[0]) * q; y = a[1] + (b[1] - a[1]) * q - 220 * math.sin(q * math.pi)
    def fn(d, lay): envelope(d, x, y, 170, 112, col=GOLD, fill=(252, 248, 236, 255), open_=0.0, lw=6)
    overlay(c, fn)




# ---------------------------------------------------------------- from 24 Dec 2026 (bank SMS reel)
@functools.lru_cache(maxsize=256)
def sms_phone(w=460, msgs=(), title='BANK ALERTS', silent=False):
    """A generic phone with an SMS inbox: msgs = ((text, alpha 0..1, style), ...); style 'ok' | 'red' | 'ghost'.
    silent=True draws a crossed bell on an empty screen."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (240, 238, 232), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.13], (40, 56, 110), ol=None, r=int(w * 0.07)); p.rect([w * 0.06, h * 0.10, w * 0.94, h * 0.13], (40, 56, 110), ol=None)
    p.text(title, w / 2, h * 0.093, int(w * 0.065), (255, 255, 255))
    im = p.img(); y = h * 0.17
    for txt, a, sty in msgs:
        if a <= 0.01: y += w * 0.21; continue
        b = Pen(int(w * 0.84), int(w * 0.17)); fill = {'ok': (255, 255, 255), 'red': (255, 228, 222), 'ghost': (240, 238, 232)}[sty]
        ol = {'ok': (196, 192, 184), 'red': (196, 52, 44), 'ghost': (150, 146, 140)}[sty]
        b.rect([2, 2, w * 0.84 - 2, w * 0.17 - 2], fill, ol=ol, lw=3, r=int(w * 0.04))
        b.text(txt, w * 0.42, w * 0.085, int(w * 0.06), INK if sty != 'ghost' else (130, 126, 120))
        bi = b.img()
        if a < 1: bi.putalpha(bi.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(bi, (int(w * 0.08), int(y))); y += w * 0.21
    if silent:
        q = Pen(int(w * 0.5), int(w * 0.5)); s = w * 0.5
        q.poly([(s * 0.25, s * 0.68), (s * 0.3, s * 0.35), (s * 0.5, s * 0.2), (s * 0.7, s * 0.35), (s * 0.75, s * 0.68)], (200, 196, 188), lw=4)
        q.ell([s * 0.43, s * 0.68, s * 0.57, s * 0.8], (200, 196, 188), lw=4); q.line([(s * 0.18, s * 0.82), (s * 0.82, s * 0.18)], (196, 52, 44), 9)
        im.alpha_composite(q.img(), (int(w * 0.25), int(h * 0.42)))
    return im

@functools.lru_cache(maxsize=8)
def bank_card(w=300, col=(58, 78, 160)):
    h = int(w * 0.63); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], col, lw=4, r=int(w * 0.07))
    p.rect([w * 0.1, h * 0.3, w * 0.28, h * 0.52], (231, 184, 74), lw=3, r=6); p.rect([w * 0.1, h * 0.68, w * 0.9, h * 0.76], (220, 224, 240), ol=None, r=4)
    p.text('CARD', w * 0.76, h * 0.2, int(w * 0.09), (255, 255, 255)); return p.img()

@functools.lru_cache(maxsize=16)
def mail_card(line, w=640):
    h = int(w * 0.36); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 244), lw=4, r=24)
    p.rect([w * 0.05, h * 0.2, w * 0.27, h * 0.8], GOLD, lw=4, r=10); p.line([(w * 0.05 + 6, h * 0.22), (w * 0.16, h * 0.52), (w * 0.27 - 6, h * 0.22)], INK, 4)
    p.text('EMAIL ALERT', w * 0.62, h * 0.33, int(w * 0.06), (120, 110, 100)); p.text(line, w * 0.62, h * 0.63, int(w * 0.068), INK); return p.img()

@functools.lru_cache(maxsize=32)
def day_strip(lit, n=5, w=880, hot=False):
    """n day tiles (DAY 1..n); the first `lit` are filled."""
    tw = (w - (n - 1) * 18) / n; p = Pen(w, int(tw * 1.1))
    for i in range(n):
        x = i * (tw + 18); on = i < lit
        p.rect([x + 2, 2, x + tw - 2, tw * 1.1 - 2], (GOLD if not hot else (240, 120, 100)) if on else (60, 62, 74), lw=4, r=16)
        p.text('DAY', x + tw / 2, tw * 0.32, int(tw * 0.2), INK if on else (170, 170, 180)); p.text(str(i + 1), x + tw / 2, tw * 0.72, int(tw * 0.42), INK if on else (170, 170, 180))
    return p.img()



# ---------------------------------------------------------------- from 24 Dec 2026 7 PM (Christmas cake reel)
CAKE_B = (124, 70, 40)
def _bits(p, r, n, x0, x1, y0, y1, s=1.0):
    for _ in range(n):
        x = x0 + (x1 - x0) * r.random(); y = y0 + (y1 - y0) * r.random(); k = r.integers(0, 3)
        col, rx, ry = (((198, 36, 48), 9, 9), ((58, 30, 30), 8, 6), ((238, 212, 160), 11, 6))[k]
        p.ell([x - rx * s, y - ry * s, x + rx * s, y + ry * s], col, ol=None)


@functools.lru_cache(maxsize=16)
def plum_cake(w=420, plate=True, col=CAKE_B):
    """A round, dark fruit cake from the side on a plate, studded with cherries, raisins and cashews (no icing)."""
    h = int(w * 0.66); p = Pen(w, h); r = np.random.default_rng(83); s = w / 420
    if plate: p.ell([w * 0.02, h * 0.74, w * 0.98, h * 0.98], (240, 236, 226), lw=4)
    x0, x1, ty, by, ry = w * 0.1, w * 0.9, h * 0.3, h * 0.78, h * 0.12
    top = tuple(max(0, v - 26) for v in col)
    p.ell([x0, by - ry, x1, by + ry], col, lw=4); p.rect([x0, ty, x1, by], col, ol=None)
    p.line([(x0, ty), (x0, by)]); p.line([(x1, ty), (x1, by)])
    _bits(p, r, 22, x0 + 14 * s, x1 - 14 * s, ty + ry + 6 * s, by + ry * 0.4, s)
    p.ell([x0, ty - ry, x1, ty + ry], top, lw=4); _bits(p, r, 9, x0 + 40 * s, x1 - 40 * s, ty - ry * 0.5, ty + ry * 0.5, s)
    p.arc([x0 + 20 * s, ty - ry + 6 * s, x1 - 20 * s, ty + ry - 6 * s], 200, 300, (150, 96, 60), 4 * s)
    return p.img()


@functools.lru_cache(maxsize=4)
def plum(w=150):
    """A purple plum with a stem and a leaf."""
    p = Pen(w, w * 1.1); h = w * 1.1
    p.ell([w * 0.08, h * 0.2, w * 0.92, h * 0.98], (112, 46, 120), lw=4)
    p.arc([w * 0.3, h * 0.24, w * 0.7, h * 0.94], 250, 290, (150, 90, 160), 4)
    p.ell([w * 0.22, h * 0.36, w * 0.38, h * 0.5], (176, 120, 186), ol=None)
    p.line([(w * 0.5, h * 0.24), (w * 0.56, h * 0.04)], (96, 70, 40), 6)
    p.poly([(w * 0.56, h * 0.1), (w * 0.86, h * 0.02), (w * 0.74, h * 0.18)], (90, 160, 80), lw=3)
    return p.img()


@functools.lru_cache(maxsize=8)
def fruit_bowl(kind='raisins', w=260):
    """A cream bowl heaped with dried fruit: raisins | currants | dates."""
    h = int(w * 0.72); p = Pen(w, h); r = np.random.default_rng({'raisins': 1, 'currants': 2, 'dates': 3}[kind])
    col, rx, ry, n = {'raisins': ((110, 56, 60), 13, 10, 40), 'currants': ((46, 30, 40), 8, 8, 70), 'dates': ((132, 70, 34), 24, 11, 20)}[kind]
    s = w / 260
    for _ in range(n):
        a = r.random() * math.pi; rr = r.random() ** 0.6
        x = w / 2 + math.cos(a) * rr * w * 0.38; y = h * 0.5 - math.sin(a) * rr * h * 0.36
        p.ell([x - rx * s, y - ry * s, x + rx * s, y + ry * s], tuple(int(v + r.integers(-12, 12)) for v in col), lw=2)
    p.poly([(w * 0.04, h * 0.48), (w * 0.96, h * 0.48), (w * 0.8, h * 0.94), (w * 0.2, h * 0.94)], (246, 240, 226), lw=4)
    p.line([(w * 0.08, h * 0.58), (w * 0.92, h * 0.58)], (96, 140, 180), 5)
    return p.img()


@functools.lru_cache(maxsize=8)
def clay_pot(w=260, label=''):
    """A terracotta pot (a home brew) with an optional paper label."""
    h = int(w * 1.15); p = Pen(w, h)
    p.ell([w * 0.06, h * 0.3, w * 0.94, h * 0.98], (192, 98, 58), lw=4)
    p.rect([w * 0.3, h * 0.12, w * 0.7, h * 0.36], (180, 90, 52), lw=4)
    p.rect([w * 0.24, h * 0.06, w * 0.76, h * 0.16], (204, 112, 70), lw=4, r=8)
    p.arc([w * 0.16, h * 0.4, w * 0.84, h * 0.9], 200, 250, (226, 150, 110), 6)
    if label:
        p.rect([w * 0.2, h * 0.56, w * 0.8, h * 0.74], (246, 236, 206), lw=3, r=6); p.text(label, w / 2, h * 0.65, int(w * 0.09), INK)
    return p.img()


GRAPE_COL = {'green': ((150, 196, 84), (196, 226, 132)), 'purple': ((104, 52, 116), (164, 112, 176))}


def _grape(p, cx, cy, r, col):
    base, hi = GRAPE_COL[col]
    p.ell([cx - r, cy - r, cx + r, cy + r], base, lw=3)
    p.ell([cx - r * 0.55, cy - r * 0.6, cx - r * 0.1, cy - r * 0.15], hi, ol=None)


@functools.lru_cache(maxsize=8)
def grapes(w=240, col='green', leaf=True):
    """A bunch of grapes hanging from a stem (col 'green' | 'purple'): rows of berries narrowing to a point.
    Added 29 Dec 2026 (strategy session) for the twelve-grapes New Year's Eve reel."""
    h = int(w * 1.3); p = Pen(w, h); r = w * 0.085; rows = [5, 4, 4, 3, 2, 1]
    if leaf:
        p.poly([(w * 0.52, h * 0.08), (w * 0.9, h * 0.0), (w * 0.98, h * 0.14), (w * 0.72, h * 0.2)], (86, 156, 74), lw=3)
        p.line([(w * 0.55, h * 0.09), (w * 0.9, h * 0.07)], (60, 120, 54), 3)
    p.line([(w * 0.5, h * 0.16), (w * 0.47, h * 0.02)], (110, 80, 44), 7)
    y = h * 0.16 + r
    for i, n in enumerate(rows):
        off = (i % 2) * r * 0.3
        for k in range(n):
            cx = w / 2 + (k - (n - 1) / 2) * r * 1.85 + off; _grape(p, cx, y, r, col)
        y += r * 1.62
    return p.img()


@functools.lru_cache(maxsize=16)
def grape_dozen(eaten=0, w=960, col='green'):
    """Twelve single grapes in two rows of six, one per midnight chime; the first `eaten` are dashed ghosts.
    Animate eaten 0 -> 12 with the chimes (12 grapes, 12 chimes)."""
    h = int(w * 0.36); p = Pen(w, h); r = w * 0.055
    for i in range(12):
        cx = w * (0.12 + 0.152 * (i % 6)); cy = h * (0.27 if i < 6 else 0.73)
        if i < eaten:
            for a in range(0, 360, 30): p.arc([cx - r, cy - r, cx + r, cy + r], a, a + 16, (150, 150, 150), 3)
        else:
            _grape(p, cx, cy, r, col)
        p.text(str(i + 1), cx, cy + r + 18, int(w * 0.022), INK)
    return p.img()


@functools.lru_cache(maxsize=4)
def cashew_apple(w=180):
    """A cashew apple (red-yellow fruit) with its kidney-shaped nut hanging below."""
    h = int(w * 1.25); p = Pen(w, h)
    p.poly([(w * 0.2, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.28, h * 0.72), (w * 0.1, h * 0.5)], (232, 92, 48), lw=4)
    p.poly([(w * 0.5, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.5, h * 0.72)], (246, 176, 54), ol=None)
    p.line([(w * 0.5, h * 0.12), (w * 0.8, h * 0.12), (w * 0.9, h * 0.5), (w * 0.72, h * 0.72), (w * 0.5, h * 0.72)], INK, 4)
    p.ell([w * 0.3, h * 0.7, w * 0.7, h * 0.98], (150, 136, 104), lw=4); p.arc([w * 0.4, h * 0.8, w * 0.6, h * 1.02], 200, 340, INK, 3)
    p.line([(w * 0.5, h * 0.12), (w * 0.5, h * 0.0)], (96, 70, 40), 6)
    return p.img()


@functools.lru_cache(maxsize=4)
def small_banana(w=200):
    """A small yellow banana."""
    h = int(w * 0.6); p = Pen(w, h); pts = []
    for k in range(13): a = math.pi * (0.15 + 0.7 * k / 12); pts.append((w / 2 - math.cos(a) * w * 0.44, h * 0.05 + math.sin(a) * h * 0.7))
    inner = [(x, y - h * 0.26 * math.sin(math.pi * i / 12)) for i, (x, y) in enumerate(pts)]
    p.poly(pts + inner[::-1], (246, 208, 64), lw=4); p.line([pts[0], (pts[0][0] - 10, pts[0][1] - 8)], (90, 70, 40), 8)
    return p.img()


@functools.lru_cache(maxsize=8)
def spice(kind='cinnamon', w=150):
    """One spice: cinnamon (two rolled sticks) | nutmeg | cloves."""
    p = Pen(w, w)
    if kind == 'cinnamon':
        for k, dy in enumerate((0.36, 0.58)):
            p.rect([w * 0.08, w * (dy - 0.09), w * 0.92, w * (dy + 0.09)], (168, 96, 52), lw=3, r=8)
            p.ell([w * 0.82, w * (dy - 0.09), w * 0.98, w * (dy + 0.09)], (200, 130, 80), lw=3); p.arc([w * 0.85, w * (dy - 0.05), w * 0.95, w * (dy + 0.05)], 0, 300, (120, 66, 34), 3)
    elif kind == 'nutmeg':
        p.ell([w * 0.14, w * 0.16, w * 0.86, w * 0.86], (150, 92, 52), lw=4)
        for k in range(4): p.arc([w * (0.2 + k * 0.05), w * 0.2, w * (0.8 - k * 0.05), w * 0.82], 120, 330, (110, 62, 32), 3)
    else:
        for k in range(3):
            x = w * (0.28 + 0.22 * k); p.line([(x, w * 0.34), (x + 6, w * 0.86)], (100, 58, 34), 9)
            for a in range(4): p.ell([x - 16 + (a % 2) * 16, w * 0.18 + (a // 2) * 14, x + (a % 2) * 16, w * 0.32 + (a // 2) * 14], (120, 70, 40), lw=2)
    return p.img()


@functools.lru_cache(maxsize=4)
def cake_tin(w=300):
    """A round tin cake mould from the side."""
    h = int(w * 0.5); p = Pen(w, h)
    p.ell([w * 0.04, h * 0.56, w * 0.96, h * 0.96], (150, 156, 164), lw=4); p.rect([w * 0.04, h * 0.24, w * 0.96, h * 0.76], (176, 182, 190), ol=None)
    p.line([(w * 0.04, h * 0.24), (w * 0.04, h * 0.76)]); p.line([(w * 0.96, h * 0.24), (w * 0.96, h * 0.76)])
    p.ell([w * 0.04, h * 0.04, w * 0.96, h * 0.44], (120, 126, 134), lw=4); p.line([(w * 0.2, h * 0.5), (w * 0.2, h * 0.78)], (230, 234, 240), 8)
    return p.img()


@functools.lru_cache(maxsize=2)
def hammer(w=200):
    p = Pen(w, w); p.rect([w * 0.44, w * 0.2, w * 0.56, w * 0.98], (150, 100, 60), lw=4, r=6); p.rect([w * 0.14, w * 0.04, w * 0.86, w * 0.26], (110, 114, 122), lw=4, r=6)
    return p.img()


@functools.lru_cache(maxsize=4)
def sail_ship(w=420):
    """A three-masted sailing ship from the side (sits on the waterline at its bottom)."""
    h = int(w * 0.9); p = Pen(w, h)
    p.poly([(w * 0.02, h * 0.72), (w * 0.98, h * 0.72), (w * 0.84, h * 0.96), (w * 0.14, h * 0.96)], (120, 70, 40), lw=4)
    p.line([(w * 0.06, h * 0.8), (w * 0.94, h * 0.8)], (236, 200, 120), 5)
    for k, x in enumerate((0.28, 0.5, 0.72)):
        mh = (0.12, 0.04, 0.14)[k]; p.line([(w * x, h * 0.72), (w * x, h * mh)], (90, 56, 30), 7)
        for j, (y0, y1, sw) in enumerate(((mh + 0.06, mh + 0.28, 0.1), (mh + 0.32, 0.66, 0.13))):
            p.poly([(w * (x - sw), h * y0), (w * (x + sw), h * y0), (w * (x + sw * 1.1), h * y1), (w * (x - sw * 1.1), h * y1)], (246, 240, 222), lw=3)
    p.poly([(w * 0.72, h * 0.04), (w * 0.84, h * 0.08), (w * 0.72, h * 0.12)], (190, 60, 60), lw=2)
    return p.img()


@functools.lru_cache(maxsize=2)
def bakery_world(width=1500):
    """An old bakery inside: a brick oven on the left with a fire, shelves of glass biscuit jars, a wooden counter whose top
    is at y 1300 (stand props on it at y ~1300). People stand behind the counter, feet hidden."""
    c = Image.new('RGBA', (width, H), (0, 0, 0, 255)); p = Pen(width, H)
    p.rect([-10, 180, width + 10, 1300], (238, 214, 172), ol=None)
    for x in range(-10, width, 60): p.line([(x, 180), (x, 1300)], (226, 200, 158), 3)
    for sy in (640, 900):
        p.rect([520, sy, width + 10, sy + 24], (150, 98, 60), lw=4)
        for i in range(8):
            x = 560 + i * 120; jh = 150 if (i + sy // 100) % 2 else 120
            p.rect([x, sy - jh, x + 92, sy - 2], (214, 232, 236), lw=4, r=12); p.rect([x - 4, sy - jh - 20, x + 96, sy - jh + 6], (176, 120, 70), lw=3, r=6)
            for k in range(3): p.ell([x + 14 + k * 22, sy - 44 - (k % 2) * 30, x + 40 + k * 22, sy - 18 - (k % 2) * 30], (222, 170, 96), ol=(170, 120, 60), lw=2)
    p.rect([20, 520, 480, 1300], (176, 82, 56), lw=5)
    for y in range(540, 1300, 44):
        for x in range(20 + (22 if (y // 44) % 2 else 0), 480, 88): p.rect([x, y, x + 86, y + 42], (190, 94, 64), ol=(150, 66, 44), lw=2)
    p.ell([110, 820, 390, 1140], (40, 24, 20), lw=5); p.rect([110, 980, 390, 1240], (40, 24, 20), ol=None); p.line([(110, 980), (110, 1240)], INK, 5); p.line([(390, 980), (390, 1240)], INK, 5)
    p.rect([-10, 1290, width + 10, 1330], (128, 82, 48), lw=4); p.rect([-10, 1330, width + 10, H + 10], (150, 98, 60), lw=4)
    for x in range(30, width, 250): p.rect([x, 1370, x + 220, H + 10], (166, 112, 72), lw=4, r=8)
    c.alpha_composite(p.img()); return c


def fire(c, x, y, t, w=200):
    for k in range(5):
        ph = t * 7 + k * 1.3; fh = w * (0.6 + 0.25 * math.sin(ph)); fx = x + (k - 2) * w * 0.17
        col = ((255, 196, 60), (246, 120, 40), (255, 220, 120))[k % 3]
        overlay(c, lambda d, lay, fx=fx, fh=fh, col=col: d.polygon([(fx - w * 0.12, y), (fx + w * 0.12, y), (fx + 6 * math.sin(ph), y - fh)], fill=col + (230,)))




# ---- 25 Dec 2026, 1:30 PM (HTT-40 reel): a small two-seat propeller trainer
@functools.lru_cache(maxsize=24)
def trainer_plane(w=560, body=(246, 246, 248), stripe=(226, 104, 44), crew=True, old=False, ang=0, gear=True, mark='india', grey=False):
    """Side view of a generic two-seat turboprop trainer facing right (no real roundels or marks): slim fuselage, low wing,
    a bubble canopy with two seats one behind the other (old=True: a boxier piston trainer with side-by-side seats under a
    short canopy), a nose propeller (`ang` turns the blades; draw it every frame for a spinning prop), tricycle wheels.
    mark puts a small flag on the fin ('' for none). Wheels touch the bottom edge (on_ground works)."""
    h = int(w * 0.46); p = Pen(w, h)
    if grey: body, stripe = (206, 204, 198), (150, 146, 140)
    glass, dark = (150, 196, 226), (60, 66, 80)
    p.poly([(w * .05, h * .46), (w * .02, h * .10), (w * .10, h * .10), (w * .22, h * .42)], body, lw=3)             # fin
    p.poly([(w * .02, h * .10), (w * .10, h * .10), (w * .115, h * .20), (w * .03, h * .20)], stripe, lw=3)           # fin tip
    if old:
        p.poly([(w * .04, h * .44), (w * .36, h * .36), (w * .80, h * .36), (w * .87, h * .42), (w * .87, h * .62), (w * .80, h * .66), (w * .40, h * .68), (w * .06, h * .54)], body, lw=3)
        p.poly([(w * .48, h * .37), (w * .54, h * .20), (w * .70, h * .20), (w * .76, h * .37)], glass, lw=3)         # short canopy
        heads = ((.585, .27), (.655, .27))
    else:
        p.poly([(w * .04, h * .44), (w * .34, h * .38), (w * .80, h * .40), (w * .88, h * .45), (w * .88, h * .58), (w * .80, h * .63), (w * .40, h * .66), (w * .06, h * .54)], body, lw=3)
        p.poly([(w * .40, h * .39), (w * .46, h * .25), (w * .55, h * .19), (w * .70, h * .19), (w * .77, h * .30), (w * .80, h * .40)], glass, lw=3)  # long tandem canopy
        p.line([(w * .60, h * .19), (w * .60, h * .40)], INK, 3)
        heads = ((.53, .28), (.68, .28))
    if crew:
        for hx, hy in heads:
            p.ell([w * hx - w * .026, h * hy - w * .018, w * hx + w * .026, h * hy + w * .034], (70, 84, 112), lw=2)      # helmet
            p.ell([w * hx - w * .014, h * hy - w * .010, w * hx + w * .002, h * hy + w * .002], (150, 170, 200), ol=None)  # shine
    p.rect([w * .08, h * .505, w * .84, h * .545], stripe, ol=None)                                                     # side stripe
    p.poly([(w * .00, h * .44), (w * .17, h * .43), (w * .17, h * .48), (w * .01, h * .49)], body, lw=3)               # tailplane
    p.poly([(w * .36, h * .58), (w * .64, h * .57), (w * .62, h * .64), (w * .34, h * .66)], (220, 222, 228) if not grey else (180, 178, 172), lw=3)  # wing
    p.ell([w * .855, h * .42, w * .935, h * .61], stripe, lw=3)                                                         # spinner
    if gear:
        for x, l in ((.48, .66), (.80, .62)):
            p.line([(w * x, h * l), (w * x, h * .80)], INK, 4); p.ell([w * x - w * .026, h * .76, w * x + w * .026, h * .90], (40, 40, 44), lw=2)
    im = p.img()
    if mark:
        f = flag(mark, int(w * .06)); im.alpha_composite(f, (int(w * .05), int(h * .24)))
    q = Pen(w, h); cx, cy = w * .92, h * .515; a = math.radians(ang); L = h * .34
    q.ell([cx - w * .012, cy - L, cx + w * .012, cy + L], (120, 120, 126, 60), ol=None)                                   # prop blur
    for s in (1, -1):
        dy = math.cos(a) * L * s; dx = math.sin(a) * w * .015 * s
        q.poly([(cx - 4, cy), (cx + dx - 5, cy + dy), (cx + dx + 5, cy + dy), (cx + 4, cy)], (52, 52, 58), ol=None)
    im.alpha_composite(q.img()); return im.crop((0, 0, w, int(h * .91)))


# ---- from 25 Dec 2026, 7 PM (Ben Stokes, KKR captain reel)
@functools.lru_cache(maxsize=8)
def cbadge(w=150):
    """A captain's armband badge: a gold disc with a C (no team marks)."""
    p = Pen(w, w); p.ell([4, 4, w - 4, w - 4], (231, 184, 74), ol=(30, 24, 14), lw=6); p.ell([w * .14, w * .14, w * .86, w * .86], None, ol=(120, 86, 24), lw=3)
    im = p.img(); t = text_img('C', 'anton', int(w * 0.62), (30, 24, 14)); im.alpha_composite(t, (int(w / 2 - t.width / 2), int(w / 2 - t.height / 2)))
    return im


@functools.lru_cache(maxsize=64)
def year_tile(year, style='grey', sub='', w=176, ring=(78, 46, 138)):
    """One season or year as a tile: grey (plain), gold (highlighted), red (flagged), or 'kkr' (grey with a thick coloured
    ring, `ring`). `sub` is a small line under the year (a name). Lay 19 of them in rows of 5 for 2008-2026."""
    bg = {'grey': (236, 232, 224), 'gold': (231, 184, 74), 'red': (214, 64, 52), 'kkr': (236, 232, 224)}[style]
    fg = {'grey': (110, 104, 98), 'gold': (30, 24, 14), 'red': (255, 255, 255), 'kkr': ring}[style]
    h = 120; p = Pen(w, h); p.rect([4, 4, w - 4, h - 4], bg, ol=ring if style == 'kkr' else (60, 52, 46), lw=9 if style == 'kkr' else 4, r=16)
    p.text(year, w / 2, 48, 46, fg)
    if sub: p.text(sub, w / 2, 92, 24, fg)
    return p.img()


# ---- 26 Dec 2026 (Humpy reel): flag2() adds China and Turkey; standings() a tournament table; podium(); baby_bundle()
@functools.lru_cache(maxsize=16)
def flag2(country='china', w=150):
    """'china' (red, one big and four small gold stars) and 'turkey' (red, white crescent and star); else scene.flag()."""
    if country not in ('china', 'turkey'): return flag(country, w)
    h = int(w * 0.66); p = Pen(w, h); p.rect([2, 2, w - 2, h - 2], (222, 41, 16) if country == 'china' else (227, 10, 23), ol=None)
    if country == 'china':
        _star(p, w * 0.17, h * 0.27, h * 0.15, (255, 222, 0))
        for (x, y) in ((0.33, 0.1), (0.4, 0.2), (0.4, 0.35), (0.33, 0.45)): _star(p, w * x, h * y, h * 0.05, (255, 222, 0))
    else:
        r = h * 0.25; cx = w * 0.4; cy = h / 2
        p.ell([cx - r, cy - r, cx + r, cy + r], (255, 255, 255), ol=None)
        r2 = r * 0.8; p.ell([cx - r2 + r * 0.25, cy - r2, cx + r2 + r * 0.25, cy + r2], (227, 10, 23), ol=None)
        _star(p, w * 0.6, cy, h * 0.11, (255, 255, 255))
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


@functools.lru_cache(maxsize=32)
def standings(title, rows, hot=-1, w=820, hot_col=(196, 52, 44), pts_title='PTS'):
    """A tournament table card: rows = ((rank, name, points), ...); row `hot` is highlighted in hot_col.
    A name of '' draws a grey bar (another player, not named)."""
    rh = 74; h = 120 + rh * len(rows) + 24; p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=24)
    p.rect([3, 3, w - 3, 100], (30, 34, 52), ol=None, r=24); p.rect([3, 60, w - 3, 100], (30, 34, 52), ol=None)
    p.text(title, w / 2 - 50, 52, 40, WHITE); p.text(pts_title, w - 90, 52, 30, GOLD)
    for i, (rk, nm, pt) in enumerate(rows):
        y = 112 + i * rh
        if i == hot: p.rect([16, y, w - 16, y + rh - 8], hot_col, ol=None, r=14)
        col = WHITE if i == hot else INK
        p.text(str(rk), 60, y + rh / 2 - 4, 34, col)
        if nm: p.text(nm, w / 2 - 40, y + rh / 2 - 4, 36, col)
        else: p.rect([150, y + 24, w - 230, y + rh - 32], (214, 210, 200), ol=None, r=10)
        p.text(str(pt), w - 90, y + rh / 2 - 4, 36, col)
    return p.img()


@functools.lru_cache(maxsize=8)
def podium(w=560, hot=3, col=(232, 184, 64)):
    """A three-step podium (2-1-3 from left); step `hot` glows gold, the others grey."""
    h = int(w * 0.62); p = Pen(w, h); sw = w / 3
    for k, (place, hh) in enumerate(((2, 0.62), (1, 0.85), (3, 0.45))):
        x0 = k * sw + 6; y0 = h * (1 - hh)
        p.rect([x0, y0, x0 + sw - 12, h - 4], col if place == hot else (196, 192, 184), lw=4, r=10)
        p.text(str(place), x0 + sw / 2 - 6, y0 + 60 * w / 560, int(70 * w / 560), WHITE if place == hot else (120, 116, 110))
    return p.img()


@functools.lru_cache(maxsize=4)
def baby_bundle(w=150):
    """A baby wrapped in a pink blanket, seen from the side (generic)."""
    h = int(w * 0.7); p = Pen(w, h)
    p.ell([4, h * 0.25, w * 0.8, h - 4], (246, 186, 196), lw=4)
    p.ell([w * 0.58, h * 0.08, w - 4, h * 0.72], SKIN[1], lw=4)
    p.arc([w * 0.66, h * 0.3, w * 0.86, h * 0.5], 20, 160, INK, 3)
    p.d.chord([(w * 0.58) * S, (h * 0.06) * S, (w - 4) * S, (h * 0.5) * S], 180, 360, fill=_c((246, 186, 196)))
    return p.img()


# ---------------------------------------------------------------- dawn and sundials (26 Dec 2026 7 PM, the late-sunrise reel)
def dawn_layers(width=1500, seed=5, light=0.0):
    """A city rooftop at dawn, in two layers so a sun can rise between them: (sky, fg). light 0 = deep blue pre-dawn,
    1 = a warm sunrise. fg has the skyline, water tank, clothesline, parapet and terrace (people stand at y 1360)."""
    top = tuple(int(a + (b - a) * light) for a, b in zip((22, 28, 70), (70, 96, 168)))
    bot = tuple(int(a + (b - a) * light) for a, b in zip((120, 86, 120), (252, 178, 112)))
    sk = sky(width, H, top, bot).copy()
    p = Pen(width, H); r = _rng(seed)
    x = -20
    bcol = tuple(int(a + (b - a) * light) for a, b in zip((30, 30, 52), (76, 62, 84)))
    while x < width:
        bw = int(r.integers(80, 170)); bh = int(r.integers(120, 330)); tp = 1120 - bh
        p.rect([x, tp, x + bw, 1200], bcol, ol=(18, 16, 30), lw=2)
        for wy in range(tp + 16, 1180, 34):
            for wx in range(x + 12, x + bw - 18, 28):
                if r.random() < 0.22 * (1 - light * 0.6): p.rect([wx, wy, wx + 12, wy + 16], (255, 214, 120, 200), ol=None)
        x += bw + int(r.integers(4, 24))
    tx = int(width * 0.78)
    p.rect([tx - 70, 1010, tx + 70, 1170], (84, 86, 104), lw=4, r=10)
    for k in range(3): p.line([(tx - 70, 1050 + k * 40), (tx + 70, 1050 + k * 40)], (64, 66, 84), 3)
    for lx in (tx - 60, tx + 60): p.line([(lx, 1170), (lx, 1240)], (64, 66, 84), 6)
    p.line([(width * 0.08, 1060), (width * 0.08, 1250)], (100, 92, 86), 6); p.line([(width * 0.46, 1050), (width * 0.46, 1250)], (100, 92, 86), 6)
    p.line([(width * 0.08, 1066), (width * 0.27, 1082), (width * 0.46, 1056)], (160, 160, 160), 3)
    for cx_, col in ((width * 0.15, (200, 90, 80)), (width * 0.22, (90, 140, 200)), (width * 0.36, (220, 190, 90))):
        p.rect([cx_ - 34, 1078, cx_ + 34, 1150], col + (230,), (30, 30, 40), 2, r=4)
    p.rect([-10, 1180, width + 10, 1250], (168, 146, 128), (60, 50, 46), 3)
    for k in range(0, width, 120): p.line([(k, 1180), (k, 1250)], (136, 116, 104), 2)
    p.rect([-10, 1250, width + 10, H + 10], (126, 112, 104), ol=None)
    for k in range(0, width + 200, 160): p.line([(k, 1250), (k - 160, H)], (110, 98, 94), 2)
    px = int(width * 0.6)
    p.rect([px - 40, 1290, px + 40, 1360], (176, 90, 60), lw=3, r=6)
    for k in range(7):
        a = -1.2 + k * 0.4
        p.ell([px + math.sin(a) * 34 - 16, 1250 - math.cos(a) * 20 - 14, px + math.sin(a) * 34 + 16, 1250 - math.cos(a) * 20 + 14], (70, 140, 76), lw=2)
    return sk, p.img()


def samrat_yantra(w=900):
    """A giant stone sundial seen from the side, Jaipur-style: a triangular gnomon wall with a staircase up its slope
    (the slope at Jaipur's latitude, 27 degrees), a small pavilion on top and a curved hour scale at its foot. Generic."""
    h = int(w * 0.78); p = Pen(w, h); st, sh, ln = (224, 172, 120), (196, 142, 98), (150, 104, 70)
    bx0, bx1, by = w * 0.04, w * 0.86, h * 0.92; ty = by - (bx1 - bx0) * math.tan(math.radians(27))
    p.poly([(bx0, by), (bx1, by), (bx1, ty)], st, lw=5)
    n = 16
    for k in range(1, n):
        q = k / n; x = bx0 + (bx1 - bx0) * q; y = by - (by - ty) * q
        p.line([(x, y), (x, y + h * 0.03)], ln, 3); p.line([(x, y + h * 0.03), (x + (bx1 - bx0) / n, y + h * 0.03)], ln, 3)
    p.rect([bx1 - w * 0.09, ty - h * 0.14, bx1 + w * 0.05, ty], (236, 196, 150), lw=4)       # pavilion
    p.poly([(bx1 - w * 0.11, ty - h * 0.14), (bx1 - w * 0.02, ty - h * 0.24), (bx1 + w * 0.07, ty - h * 0.14)], (210, 150, 104), lw=4)
    for k in range(3): p.rect([bx1 - w * 0.075 + k * w * 0.04, ty - h * 0.11, bx1 - w * 0.055 + k * w * 0.04, ty - h * 0.01], sh, lw=2)
    p.rect([bx0 - w * 0.03, by, bx1 + w * 0.1, h - 4], sh, lw=4)                                 # plinth
    return p.img()


def quadrant(w=820, shadow=0.5):
    """The curved hour scale of a big sundial, seen from the front, with hour marks and a shadow band at `shadow` (0-1)."""
    h = int(w * 0.5); p = Pen(w, h); cx, cy, R = w / 2, -h * 0.55, w * 0.62
    p.rect([2, 2, w - 2, h - 2], (230, 186, 140), lw=5, r=14)
    for k in range(0, 61):
        a = math.radians(-60 + k * 2); x0, y0 = cx + R * math.sin(a), cy + R * math.cos(a)
        L = 46 if k % 5 == 0 else 22
        x1, y1 = cx + (R + L) * math.sin(a), cy + (R + L) * math.cos(a)
        p.line([(x0, y0), (x1, y1)], (120, 80, 54), 4 if k % 5 == 0 else 2)
    a = math.radians(-60 + 120 * shadow); x0, y0 = cx + (R - 30) * math.sin(a), cy + (R - 30) * math.cos(a)
    x1, y1 = cx + (R + 80) * math.sin(a), cy + (R + 80) * math.cos(a)
    p.line([(x0, y0), (x1, y1)], (60, 40, 30, 200), 22)
    return p.img()


def time_card(rows, hot=-1, w=840, title='DELHI SUNRISE'):
    """A white card of (label, time) rows; the `hot` row is gold."""
    rh = 104; h = 120 + rh * len(rows); p = Pen(w, h); p.rect([3, 3, w - 3, h - 3], (252, 250, 246), lw=4, r=26)
    im = p.img(); tt = text_img(title, 'anton', 52, INK); im.alpha_composite(tt, (int(w / 2 - tt.width / 2), 28))
    for k, (lab, tm) in enumerate(rows):
        y = 110 + k * rh
        if k == hot: ImageDraw.Draw(im).rounded_rectangle([24, y, w - 24, y + rh - 14], radius=18, fill=GOLD + (255,))
        a = ptext(lab, 40, INK); b = text_img(tm, 'anton', 70, RED if k == hot else INK)
        im.alpha_composite(a, (50, int(y + (rh - 14) / 2 - a.height / 2))); im.alpha_composite(b, (int(w - 50 - b.width), int(y + (rh - 14) / 2 - b.height / 2)))
    return im


# ---------------------------------------------------------------- 27 Dec 2026, fake-discount reel
SALE_RED = (214, 58, 52)

@functools.lru_cache(maxsize=8)
def pressure_cooker(w=300):
    """A generic steel pressure cooker from the side: body, lid, long black handle, whistle on top."""
    h = int(w * 0.8); p = Pen(w, h); st, dk = (198, 202, 210), (150, 156, 166)
    p.rect([w * 0.08, h * 0.34, w * 0.62, h * 0.96], st, lw=4, r=int(w * 0.05))
    p.line([(w * 0.12, h * 0.55), (w * 0.58, h * 0.55)], (236, 238, 242), 6)
    p.rect([w * 0.04, h * 0.26, w * 0.66, h * 0.38], dk, lw=4, r=int(w * 0.03))
    p.rect([w * 0.6, h * 0.27, w * 0.98, h * 0.35], (40, 38, 44), lw=3, r=int(w * 0.03))
    p.rect([w * 0.3, h * 0.14, w * 0.4, h * 0.27], (60, 58, 64), lw=3, r=4)
    p.rect([w * 0.27, h * 0.06, w * 0.43, h * 0.15], (40, 38, 44), lw=3, r=6)
    p.rect([w * 0.0, h * 0.62, w * 0.1, h * 0.7], (40, 38, 44), lw=3, r=4)
    return p.img()


def sticker(s='50% OFF', w=230, col=SALE_RED, fg=(255, 255, 255)):
    """A round starburst sale sticker."""
    return _sticker(s, w, col, fg)


@functools.lru_cache(maxsize=16)
def _sticker(s, w, col, fg):
    p = Pen(w, w); cx = cy = w / 2; pts = []
    for k in range(32):
        r = w * (0.48 if k % 2 == 0 else 0.40); a = math.pi * 2 * k / 32
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    p.poly(pts, col, lw=4)
    im = p.img(); words = s.split(' ')
    ims = [text_img(x, 'anton', int(w * 0.27), fg) for x in words]; hh = sum(i.height for i in ims) * 0.86; y = cy - hh / 2
    for t_ in ims: im.alpha_composite(t_, (int(cx - t_.width / 2), int(y))); y += t_.height * 0.86
    return im


@functools.lru_cache(maxsize=32)
def shop_phone(w=440, was='₹2,000', now='₹1,000', strike=1.0, prior=None, title='Pressure cooker, 5 litre', head='BIG SALE'):
    """A phone on a generic shopping app's product page: picture, name, a struck 'was' price, the price now, and
    (prior=...) the prior-price line the 2027 rules ask for. No real app's look or logo."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (250, 248, 244), ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.13], SALE_RED, ol=None, r=int(w * 0.07))
    p.rect([w * 0.06, h * 0.10, w * 0.94, h * 0.13], SALE_RED, ol=None)
    p.text(head, w / 2, h * 0.093, int(w * 0.075), (255, 255, 255))
    p.rect([w * 0.12, h * 0.16, w * 0.88, h * 0.47], (236, 232, 226), ol=(210, 204, 196), lw=2, r=int(w * 0.04))
    p.text(title, w / 2, h * 0.51, int(w * 0.058), INK)
    if prior is None:
        p.rect([w * 0.18, h * 0.83, w * 0.82, h * 0.895], (240, 150, 50), lw=3, r=int(w * 0.04))
        p.text('ADD TO CART', w / 2, h * 0.862, int(w * 0.06), (255, 255, 255))
    im = p.img()
    ck = pressure_cooker(int(w * 0.6)); im.alpha_composite(ck, (int(w / 2 - ck.width / 2), int(h * 0.315 - ck.height / 2)))
    if was:
        wt = text_img(was, 'anton', int(w * 0.13), (150, 144, 138)); wx, wy = int(w / 2 - wt.width / 2), int(h * 0.555)
        im.alpha_composite(wt, (wx, wy))
    if was and strike > 0:
        d = ImageDraw.Draw(im); y0 = wy + wt.height * 0.55
        d.line([(wx - 8, y0), (wx - 8 + (wt.width + 16) * strike, y0)], fill=SALE_RED + (255,), width=max(4, int(w * 0.014)))
    nt = text_img(now, 'anton', int(w * 0.23), INK); im.alpha_composite(nt, (int(w / 2 - nt.width / 2), int(h * 0.62)))
    if prior is not None:
        d = ImageDraw.Draw(im); y0, y1 = int(h * 0.80), int(h * 0.92)
        d.rounded_rectangle([int(w * 0.1), y0, int(w * 0.9), y1], radius=int(w * 0.04), fill=GOLD + (255,), outline=INK + (255,), width=3)
        a = ptext(f'Prior price: {prior}', int(w * 0.08), INK); b = ptext('lowest in the last 30 days', int(w * 0.056), INK)
        im.alpha_composite(a, (int(w / 2 - a.width / 2), int(y0 + (y1 - y0) * 0.12)))
        im.alpha_composite(b, (int(w / 2 - b.width / 2), int(y0 + (y1 - y0) * 0.58)))
    return im


@functools.lru_cache(maxsize=8)
def brochure(w=640, small=True):
    """A supermarket's weekly offers page: one big banana tile (struck €1.69, now €1.29, 'price highlight') with the
    small print 'Lowest price in the last 30 days: €1.29', and three greyed tiles. Generic, no logo."""
    h = int(w * 1.3); p = Pen(w, h)
    p.rect([3, 3, w - 3, h - 3], (254, 250, 238), lw=4, r=14)
    p.rect([3, 3, w - 3, h * 0.12], (30, 70, 150), lw=4, r=14)
    p.text('WEEKLY OFFERS', w / 2, h * 0.062, int(w * 0.075), (255, 255, 255))
    p.rect([w * 0.06, h * 0.15, w * 0.94, h * 0.70], (255, 255, 255), lw=4, r=12)
    for i in range(3):
        x0 = w * (0.06 + i * 0.30); p.rect([x0, h * 0.74, x0 + w * 0.28, h * 0.96], (232, 228, 220), (190, 184, 176), 3, r=10)
    im = p.img()
    for k in range(4):
        b = small_banana(int(w * 0.36)); im.alpha_composite(b.rotate(-18 + k * 12, expand=True, resample=Image.BICUBIC), (int(w * 0.10 + k * w * 0.035), int(h * 0.20 + k * h * 0.02)))
    rib = pill('PRICE HIGHLIGHT', 'red', int(w * 0.045)); im.alpha_composite(rib, (int(w * 0.92 - rib.width), int(h * 0.17)))
    wt = text_img('€1.69', 'anton', int(w * 0.10), (150, 144, 138)); wx, wy = int(w * 0.66 - wt.width / 2), int(h * 0.27)
    im.alpha_composite(wt, (wx, wy)); d = ImageDraw.Draw(im)
    d.line([(wx - 6, wy + wt.height * 0.75), (wx + wt.width + 6, wy + wt.height * 0.3)], fill=SALE_RED + (255,), width=6)
    nt = text_img('€1.29', 'anton', int(w * 0.20), SALE_RED); im.alpha_composite(nt, (int(w * 0.66 - nt.width / 2), int(h * 0.36)))
    if small:
        st = ptext('Lowest price in the last 30 days: €1.29', int(w * 0.03), (90, 84, 78)); im.alpha_composite(st, (int(w / 2 - st.width / 2), int(h * 0.645)))
    return im


@functools.lru_cache(maxsize=4)
def supermarket_world(width=1500, seed=31):
    """A supermarket aisle: shelves of coloured packs, a FRUIT & VEG sign, fruit crates on the floor (front at GROUND)."""
    p = Pen(width, H); r = _rng(seed)
    p.rect([-10, 200, width + 10, 1250], (240, 234, 220), ol=None); p.rect([-10, 1250, width + 10, H + 10], (206, 206, 200), ol=None)
    for k in range(14): p.line([(k * 120, 1250), (k * 120 - 180, H)], (186, 186, 180), 2)
    p.line([(0, 1250), (width, 1250)], INK, 4)
    for y in (480, 700, 920):
        p.rect([30, y + 150, width - 30, y + 170], (150, 140, 130), lw=3)
        x = 40
        while x < width - 90:
            bw = int(r.integers(50, 90)); bh = int(r.integers(90, 145))
            col = [(214, 80, 60), (58, 98, 158), (240, 196, 70), (46, 124, 84), (230, 130, 50), (160, 90, 160), (250, 248, 240)][int(r.integers(0, 7))]
            p.rect([x, y + 150 - bh, x + bw, y + 150], col, lw=3, r=4); x += bw + int(r.integers(4, 14))
    for i in range(5):
        x = 60 + i * 290; p.rect([x, 1110, x + 250, 1330], (176, 124, 76), lw=4, r=6)
        for k in range(3): p.line([(x, 1160 + k * 55), (x + 250, 1160 + k * 55)], (140, 96, 58), 3)
    im = p.img()
    for i in range(5):
        x = 60 + i * 290
        for k in range(7):
            if i % 2 == 0:
                b = small_banana(120); im.alpha_composite(b.rotate(int(r.integers(-30, 30)), expand=True, resample=Image.BICUBIC), (x + 10 + (k % 4) * 52, 1050 + (k // 4) * 34))
            else:
                q = Pen(70, 70); q.ell([4, 4, 66, 66], [(210, 50, 50), (240, 150, 40), (120, 180, 60)][i % 3], lw=3); im.alpha_composite(q.img(), (x + 10 + (k % 4) * 56, 1060 + (k // 4) * 40))
    return im


# ---- 27 Dec 2026 7 PM (December reel): rome_world() an ancient square with a columned temple, month_tile() a month as a
# numbered tile (plain, gold, red, grey, ghost), old_street() shopfronts with no poles, wires or cars (for 1700s scenes)
@functools.lru_cache(maxsize=4)
def rome_world(width=1500, seed=31, label='SENATVS'):
    """An ancient city square: sky, clouds, low hills, a big columned temple front with any label, and a stone-paved
    square (people stand at GROUND). No modern towers, wires or cars."""
    c = sky(width, H, (178, 200, 220), (240, 230, 206)).copy(); r = _rng(seed)
    for i in range(3): c.alpha_composite(cloud(int(r.integers(220, 300)), i + seed), (int(i * width / 3 + r.integers(0, 120)), int(r.integers(300, 460))))
    p = Pen(width, H)
    p.poly([(0, 1080), (width * 0.2, 960), (width * 0.45, 1050), (width * 0.7, 940), (width, 1040), (width, GROUND), (0, GROUND)], (170, 178, 140), lw=3)
    for k in range(9):
        x = 60 + k * 180 + int(r.integers(-30, 30)); p.rect([x - 6, 960, x + 6, 1060], (110, 90, 60), lw=0)
        p.ell([x - 26, 900, x + 26, 990], (96, 120, 80), lw=2)
    c.alpha_composite(p.img())
    b = bank(label, 900, (236, 228, 208)); c.alpha_composite(b, (int(width / 2 - 450), GROUND - b.height + 6))
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (210, 196, 170), (90, 78, 60), 3)
    for k in range(-200, width + 200, 140): q.line([(k, GROUND), (k - 220, H)], (186, 170, 146), 3)
    for y in (GROUND + 120, GROUND + 300, GROUND + 480): q.line([(0, y), (width, y)], (186, 170, 146), 3)
    c.alpha_composite(q.img())
    return c


def month_tile(name, num, style='plain', w=150):
    """One month as a tile: a big number with a short name under it. style plain | gold | red | ghost (dashed, empty)."""
    h = int(w * 1.05); p = Pen(w, h)
    if style == 'ghost':
        for k in range(0, int(2 * (w + h)), 26):
            pass
        p.rect([4, 4, w - 4, h - 4], (255, 255, 255, 60), ol=(255, 255, 255), lw=3, r=16)
    else:
        bg = {'plain': (252, 250, 246), 'gold': GOLD, 'red': (214, 64, 52), 'grey': (210, 206, 200)}[style]
        p.rect([4, 4, w - 4, h - 4], bg, ol=INK, lw=4, r=16)
    fg = (255, 255, 255) if style in ('red', 'ghost') else ((30, 24, 14) if style == 'gold' else INK)
    if num: p.text(str(num), w / 2, h * 0.4, int(w * 0.42), fg)
    if name: p.text(name, w / 2, h * 0.8, int(w * 0.15 if len(name) < 8 else w * 0.12), fg)
    return p.img()


@functools.lru_cache(maxsize=2)
def old_street(labels=('PRINTER', 'TAILOR', 'BAKER', 'INN', 'CHANDLER'), width=1500, seed=3):
    """A street of old shopfronts with hills behind and a paved street: no poles, wires, cars or road markings."""
    c = sky(width, H, (186, 200, 210), (238, 230, 212)).copy(); r = _rng(seed)
    for i in range(4):
        cw = int(r.integers(200, 300)); c.alpha_composite(cloud(cw, i + seed), (int(i * width / 4 + r.integers(0, 120)), int(r.integers(280, 460))))
    c.alpha_composite(hills(width, 520, seed + 2), (0, GROUND - SHOP_H - 470))
    x = -30; i = 0
    while x < width:
        c.alpha_composite(shop(labels[i % len(labels)], 300, SHOP_H, wall=i + seed, sign=i * 2 + seed, seed=i + seed), (x, GROUND - SHOP_H))
        x += 296; i += 1
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (200, 190, 172), (90, 78, 60), 3)
    for k in range(-200, width + 200, 120): q.line([(k, GROUND), (k - 200, H)], (178, 166, 148), 3)
    for y in (GROUND + 100, GROUND + 240, GROUND + 420): q.line([(0, y), (width, y)], (178, 166, 148), 3)
    c.alpha_composite(q.img())
    return c


# ---------------------------------------------------------------- used-car props (28 Dec 2026 1:30 PM, the used-vehicle ownership reel)
@functools.lru_cache(maxsize=32)
def hatchback(col=(196, 62, 52), w=380, reverse=False):
    """A generic small boxy hatchback (an old 800cc city car), facing right; `reverse` lights the white reversing lamp."""
    h = int(w * 0.56); p = Pen(w, h); s = w / 380
    body = [(14, 172), (10, 124), (24, 54), (62, 40), (228, 38), (290, 98), (360, 108), (372, 146), (366, 172)]
    p.poly([(x * s, y * s) for x, y in body], col, lw=4)
    p.poly([(x * s, y * s) for x, y in [(36, 62), (112, 56), (112, 102), (30, 106)]], (170, 200, 214), lw=3)
    p.poly([(x * s, y * s) for x, y in [(124, 56), (222, 52), (272, 100), (124, 102)]], (170, 200, 214), lw=3)
    p.line([(118 * s, 54 * s), (118 * s, 166 * s)], tuple(max(0, v - 40) for v in col), 3)
    p.rect([150 * s, 116 * s, 176 * s, 124 * s], (60, 60, 66), ol=None, r=3)
    p.rect([352 * s, 116 * s, 370 * s, 132 * s], (250, 232, 150), lw=2)
    p.rect([10 * s, 114 * s, 22 * s, 136 * s], (255, 255, 240) if reverse else (210, 60, 50), lw=2)
    p.line([(18 * s, 150 * s), (364 * s, 150 * s)], (60, 58, 60), 5)
    for wx in (84, 298): wheel(p, wx * s, 176 * s, 32 * s)
    return p.img()


@functools.lru_cache(maxsize=32)
def rc_owner(name='YOU', w=720, hot=True, sub='REGISTERED OWNER'):
    """A generic vehicle registration card whose big row is the owner's name (no real numbers or emblems)."""
    h = int(w * 0.62); p = Pen(w, h); s = w / 720
    p.rect([4, 4, w - 4, h - 4], (232, 240, 226), lw=5, r=24); p.rect([4, 4, w - 4, 84 * s], (58, 98, 158), lw=5, r=24); p.rect([8, 50 * s, w - 8, 84 * s], (58, 98, 158), ol=None)
    p.text('VEHICLE REGISTRATION', w / 2, 44 * s, int(38 * s))
    p.rect([36 * s, 120 * s, 190 * s, 262 * s], (206, 218, 206), lw=3, r=10); im = hatchback((150, 150, 156), int(140 * s)); p.im.alpha_composite(im.resize((im.width * S, im.height * S)), (int(43 * s * S), int(160 * s * S)))
    for i, b in enumerate((0.7, 0.45, 0.55)):
        y = (140 + i * 48) * s; p.rect([222 * s, y - 10 * s, (222 + 420 * b) * s, y + 10 * s], (186, 196, 184), ol=None, r=8)
    p.rect([36 * s, 296 * s, w - 36 * s, h - 30 * s], (255, 236, 170) if hot else (218, 228, 214), lw=4, r=14)
    t = ptext(sub, int(24 * s) * S, (90, 86, 80)); p.im.alpha_composite(t, (int(60 * s * S), int(316 * s * S)))
    t = text_img(name, 'anton', int(74 * s) * S, RED if hot else INK); p.im.alpha_composite(t, (int((w / 2) * S - t.width / 2), int(376 * s * S - t.height / 2)))
    return p.img()


# ---------------------------------------------------------------- railways (28 Dec 2026 strategy session, for the fog-train reel)
RAIL_Y = 1300   # rail top in rail_world(); stand loco()/coach() on it with on_ground(c, im, x, ground=RAIL_Y)


@functools.lru_cache(maxsize=4)
def rail_world(width=1500, night=False, wires=True, seed=131):
    """A main line across north Indian farmland, from the side: tree line, mustard and wheat fields, a ballast
    embankment with sleepers, one track (rail top y 1300) and overhead-wire masts (contact wire y ~922).
    Made for fog: stack drift_fog() banks in front of and behind the train."""
    c = (night_sky(width, H, 11, 120) if night else sky(width, H, (178, 190, 200), (226, 228, 224))).copy(); p = Pen(width, H); r = _rng(seed)
    tree = (40, 54, 52) if night else (132, 156, 128); fld = (52, 64, 50) if night else (196, 196, 112)
    x = -30
    while x < width:   # distant tree line
        tw = int(r.integers(60, 130)); th = int(r.integers(50, 120))
        p.ell([x, 1150 - th, x + tw, 1170], tree, ol=None); x += int(tw * 0.7)
    p.rect([-10, 1160, width + 10, H], fld, ol=None)
    for k in range(5):   # field strips: mustard yellow and wheat green
        y0 = 1166 + k * 16; col = ((60, 70, 52) if night else ((214, 198, 70) if k % 2 else (150, 176, 104)))
        p.rect([-10, y0, width + 10, y0 + 10], col, ol=None)
    bal, bal_dk = ((70, 66, 62), (52, 48, 46)) if night else ((150, 140, 128), (122, 112, 102))
    p.poly([(-10, 1360), (width + 10, 1360), (width + 10, 1470), (-10, 1470)], bal_dk, ol=None)        # embankment face
    p.rect([-10, 1300, width + 10, 1362], bal, ol=None)                                                  # ballast top
    for xs in range(-10, width + 10, 34): p.rect([xs, 1318, xs + 22, 1330], (96, 84, 72) if not night else (60, 54, 50), ol=None)  # sleeper ends
    p.rect([-10, 1292, width + 10, 1302], (92, 92, 100), ol=None); p.rect([-10, 1292, width + 10, 1295], (206, 208, 214), ol=None)   # rail, shiny top
    p.rect([-10, 1470, width + 10, H], (64, 76, 58) if night else (128, 150, 104), ol=None)
    if wires:
        for mx in range(120, width, 360):
            p.rect([mx - 7, 880, mx + 7, 1300], (120, 124, 130), ol=(70, 72, 78), lw=2)
            p.line([(mx, 900), (mx + 120, 916)], (90, 92, 98), 5); p.line([(mx + 100, 908), (mx + 100, 924)], (90, 92, 98), 3)
        p.line([(-10, 924), (width + 10, 924)], (60, 60, 66), 3); p.line([(-10, 898), (width + 10, 898)], (80, 80, 86), 2)
    c.alpha_composite(p.img()); return c


def _bogie(p, cx, base, s, wheels=3):
    gap = 46 * s; x0 = cx - gap * (wheels - 1) / 2
    p.rect([x0 - 30 * s, base - 64 * s, x0 + gap * (wheels - 1) + 30 * s, base - 40 * s], (44, 44, 50), lw=3, r=6)
    for k in range(wheels):
        wx = x0 + gap * k; p.ell([wx - 20 * s, base - 40 * s, wx + 20 * s, base], (60, 60, 66), lw=3); p.ell([wx - 6 * s, base - 26 * s, wx + 6 * s, base - 14 * s], (170, 170, 176), ol=None)


@functools.lru_cache(maxsize=16)
def loco(w=640, col=(178, 48, 42), band=(244, 220, 150), lit=True, pan=True):
    """A generic Indian electric locomotive facing right (no real logo or number): sloped cab nose, cab window,
    side grilles, a cream band, two three-wheel bogies, roof gear and a raised pantograph that meets rail_world's
    wire when the loco stands on RAIL_Y. lit=True turns the headlight on (add beam() for the light in fog)."""
    s = w / 640; h = int(380 * s); p = Pen(w, h); base = h; top = 140 * s; dk = tuple(max(0, v - 40) for v in col)
    p.rect([14 * s, base - 76 * s, w - 14 * s, base - 58 * s], (52, 52, 58), lw=3)                                   # underframe
    p.poly([(16 * s, top), (548 * s, top), (612 * s, top + 52 * s), (630 * s, base - 80 * s), (16 * s, base - 80 * s)], col, lw=5)
    p.rect([18 * s, top + 96 * s, 626 * s, top + 122 * s], band, ol=None)                                            # cream band
    p.line([(18 * s, top + 96 * s), (624 * s, top + 96 * s)], INK, 3); p.line([(18 * s, top + 122 * s), (628 * s, top + 122 * s)], INK, 3)
    p.poly([(552 * s, top + 10 * s), (600 * s, top + 54 * s), (600 * s, top + 84 * s), (552 * s, top + 84 * s)], (176, 206, 222), lw=4)  # cab window
    p.rect([524 * s, top + 22 * s, 544 * s, base - 90 * s], dk, lw=3, r=3)                                           # cab door
    for k in range(5): p.rect([(110 + k * 78) * s, top + 20 * s, (168 + k * 78) * s, top + 80 * s], dk, lw=3, r=4)      # grilles
    for k in range(5):
        for j in range(4): p.line([((116 + k * 78) * s, top + (32 + j * 13) * s), ((162 + k * 78) * s, top + (32 + j * 13) * s)], (min(255, col[0] + 30), col[1], col[2]), 2)
    p.ell([612 * s, top + 128 * s, 634 * s, top + 150 * s], (255, 246, 196) if lit else (150, 150, 140), lw=3)      # headlight
    p.rect([60 * s, top - 18 * s, 520 * s, top + 2 * s], (130, 132, 138), lw=3, r=4)                                 # roof gear
    if pan:
        for px in (150 * s, 430 * s):
            p.line([(px - 40 * s, top - 18 * s), (px + 10 * s, top - 74 * s), (px - 30 * s, top - 130 * s)], (70, 72, 78), 4)
            p.line([(px - 70 * s, top - 132 * s), (px + 10 * s, top - 132 * s)], (70, 72, 78), 6)
    _bogie(p, 150 * s, base, s); _bogie(p, 490 * s, base, s)
    return p.img()


@functools.lru_cache(maxsize=16)
def coach(w=560, col=(58, 98, 158), band=(240, 236, 226), lit=False, ac=False):
    """A generic passenger coach (sleeper or AC; no number or logo): a row of windows, a door at each end, two
    two-wheel bogies. lit=True for warm lit windows at night. Bottom = wheel bottom; stand it on RAIL_Y."""
    s = w / 560; h = int(250 * s); p = Pen(w, h); base = h; top = 18 * s
    p.rect([8 * s, base - 76 * s, w - 8 * s, base - 60 * s], (52, 52, 58), lw=3)
    p.rect([6 * s, top, w - 6 * s, base - 80 * s], col, lw=5, r=10)
    p.rect([8 * s, top + 104 * s, w - 8 * s, top + 120 * s], band, ol=None)
    win = (255, 216, 130) if lit else (180, 208, 222)
    for x0 in (14 * s, w - 58 * s): p.rect([x0, top + 16 * s, x0 + 44 * s, base - 86 * s], tuple(max(0, v - 30) for v in col), lw=3, r=4)   # doors
    n = 6 if ac else 8; span = w - 150 * s
    for k in range(n):
        x0 = 75 * s + span * k / n; ww = span / n - 14 * s
        p.rect([x0, top + 22 * s, x0 + ww, top + 82 * s], win, lw=3, r=4)
        if not ac:
            for j in range(1, 4): p.line([(x0 + ww * j / 4, top + 22 * s), (x0 + ww * j / 4, top + 82 * s)], INK, 2)
    _bogie(p, 120 * s, base, s, 2); _bogie(p, w - 120 * s, base, s, 2)
    return p.img()


def beam(c, x, y, length=720, spread=150, alpha=0.55, col=(255, 244, 200)):
    """A headlight cone from (x, y) to the right, fading out: in fog, draw it after the far fog banks and before the near ones."""
    def fn(d, lay):
        for k in range(10, 0, -1):
            f = k / 10; L = length * f; sp = spread * f
            d.polygon([(x, y - 8), (x + L, y - sp), (x + L, y + sp), (x, y + 8)], fill=tuple(col) + (int(30 * (1.1 - f)),))
    overlay(c, fn, alpha)


@functools.lru_cache(maxsize=16)
def rail_signal(aspect='red', h=520, plate='S-14'):
    """A generic colour-light signal on a post: three lamps (green, yellow, red from the top) under hoods, one lit with
    a glow ('green', 'yellow', 'red' or 'off'), a number plate, black-and-white bands at the foot. Bottom = post foot."""
    w = 180; p = Pen(w, h); cx = w / 2; head_h = 280
    p.rect([cx - 9, head_h - 6, cx + 9, h], (150, 152, 158), lw=3)
    for k in range(4): p.rect([cx - 11, h - 90 + k * 22, cx + 11, h - 68 + k * 22], (30, 30, 34) if k % 2 == 0 else (240, 240, 236), lw=2)
    p.rect([cx - 46, 40, cx + 46, head_h], (28, 28, 32), lw=4, r=18)
    cols = {'green': (70, 230, 120), 'yellow': (255, 206, 60), 'red': (240, 52, 44)}
    for i, name in enumerate(('green', 'yellow', 'red')):
        cy = 80 + i * 76; on = aspect == name
        p.ell([cx - 26, cy - 26, cx + 26, cy + 26], cols[name] if on else (58, 58, 62), lw=3)
        p.arc([cx - 36, cy - 38, cx + 36, cy + 30], 200, 340, (14, 14, 16), 7)
    p.rect([cx - 40, head_h + 16, cx + 40, head_h + 52], (248, 246, 240), lw=3, r=4); p.text(plate, cx, head_h + 34, 20, INK)
    if aspect in cols:   # soft glow composited over the head (drawn on its own layer so it blends)
        from PIL import ImageFilter
        cy = 80 + ('green', 'yellow', 'red').index(aspect) * 76; g = Image.new('RGBA', p.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([(cx - 52) * S, (cy - 52) * S, (cx + 52) * S, (cy + 52) * S], fill=cols[aspect] + (120,))
        p.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14 * S)))
        p.ell([cx - 22, cy - 22, cx + 22, cy + 22], tuple(min(255, v + 50) for v in cols[aspect]), ol=None)
    return p.img()


@functools.lru_cache(maxsize=4)
def sighting_board(h=300):
    """The board a driver passes before a signal: yellow and black stripes on a post (painted luminous for fog)."""
    w = 110; p = Pen(w, h)
    p.rect([w / 2 - 7, 120, w / 2 + 7, h], (150, 152, 158), lw=3)
    p.rect([10, 10, w - 10, 130], (250, 214, 40), lw=4)
    for k in range(4): p.poly([(10, 34 + k * 30), (w - 10, 4 + k * 30), (w - 10, 18 + k * 30), (10, 48 + k * 30)], (30, 30, 34), ol=None)
    p.rect([10, 10, w - 10, 130], None, lw=4)
    return p.img()


@functools.lru_cache(maxsize=16)
def detonator_rail(w=520, bang=0.0, seed=4):
    """Close-up of a rail with a fog detonator strapped to its head (a small red disc with two lead clips).
    bang 0-1: the wheel's hit, a yellow burst and smoke puffs growing with bang. Bottom = rail foot."""
    h = 300; p = Pen(w, h); r = _rng(seed); base = h - 10
    p.rect([0, base - 20, w, base], (92, 92, 100), lw=3)                       # foot
    p.rect([w * 0.5 - w, base - 92, w * 1.5, base - 20], (104, 104, 112), ol=None); p.rect([0, base - 92, w, base - 20], (104, 104, 112), lw=3)
    p.rect([0, base - 130, w, base - 92], (128, 128, 136), lw=3); p.rect([0, base - 130, w, base - 122], (214, 216, 222), ol=None)   # head, shiny top
    cx = w / 2
    if bang < 0.5:
        p.rect([cx - 64, base - 120, cx - 44, base - 70], (150, 150, 156), lw=3); p.rect([cx + 44, base - 120, cx + 64, base - 70], (150, 150, 156), lw=3)   # lead clips
        p.ell([cx - 56, base - 160, cx + 56, base - 124], (204, 46, 40), lw=4); p.ell([cx - 30, base - 154, cx + 30, base - 136], (232, 92, 70), ol=None)
    if bang > 0:
        R = 40 + 150 * bang; n = 14
        pts = [(cx + (R if k % 2 == 0 else R * 0.45) * math.cos(k * math.pi / (n / 2)), base - 150 + (R if k % 2 == 0 else R * 0.45) * math.sin(k * math.pi / (n / 2)) * 0.8) for k in range(n)]
        p.poly([(min(w, max(0, x)), max(0, y)) for x, y in pts], (255, 214, 60, int(255 * min(1, 1.6 - bang))), ol=(220, 120, 30), lw=4)
        for k in range(5):
            a = r.random() * math.pi; rr = 20 + 30 * r.random(); d_ = R * (0.6 + 0.5 * r.random())
            px, py = cx + d_ * math.cos(a) * (1 if k % 2 else -1), base - 150 - d_ * 0.5 * math.sin(a)
            p.ell([px - rr, py - rr, px + rr, py + rr], (226, 226, 226, int(200 * bang)), ol=None)
    return p.img()


@functools.lru_cache(maxsize=32)
def fog_pass(w=320, rows=(('SIGNAL', '500 m'), ('LEVEL CROSSING', '1.3 km'), ('SIGNAL', '2.1 km')), hot=0, speaking=False):
    """A generic GPS fog device in the cab: dark case, a screen listing the next three landmarks with distances (the
    top one glows when `hot`), a speaker grille, a stub antenna. speaking=True adds sound arcs for the voice warning."""
    s = w / 320; h = int(460 * s); p = Pen(w, h)
    p.rect([28 * s, 6 * s, 44 * s, 70 * s], (60, 60, 66), lw=3, r=6)
    p.rect([10 * s, 54 * s, w - 10 * s, h - 10 * s], (44, 48, 56), lw=5, r=26)
    p.rect([32 * s, 84 * s, w - 32 * s, 318 * s], (18, 30, 36), lw=3, r=10)
    for i, (name, dist) in enumerate(rows[:3]):
        y = 100 * s + i * 72 * s; on = i == 0 and hot
        p.rect([42 * s, y, w - 42 * s, y + 60 * s], (255, 206, 60) if on else (34, 60, 64), ol=None, r=8)
        fg = INK if on else (170, 236, 210); fs = int(22 * s)
        while fs > 10 and (ptext(name, fs * S).width + ptext(dist, fs * S).width) / S > w - 128 * s: fs -= 1   # shrink long names to fit
        t = ptext(name, fs * S, fg); p.im.alpha_composite(t, (int(54 * s * S), int(y * S + 30 * s * S - t.height / 2)))
        t = ptext(dist, fs * S, fg); p.im.alpha_composite(t, (int((w - 54 * s) * S - t.width), int(y * S + 30 * s * S - t.height / 2)))
    for k in range(4): p.line([(80 * s, (352 + k * 18) * s), (w - 80 * s, (352 + k * 18) * s)], (90, 96, 106), 4)
    if speaking:
        for k in range(3): p.arc([(w - 70 - k * 0) * s - (30 + k * 22) * s, (370 - 30 - k * 22) * s, (w - 70) * s + (30 + k * 22) * s, (370 + 30 + k * 22) * s], -50, 50, (255, 206, 60), 4)
    return p.img()


@functools.lru_cache(maxsize=16)
def speed_tile(s, w=380, strike=False):
    """A round speed-limit sign (red ring, number, KM/H); strike=True crosses it out (an old limit). Added 29 Dec 2026, fog trains reel."""
    p = Pen(w, w); r = w / 2
    p.ell([6, 6, w - 6, w - 6], (250, 248, 242), ol=(200, 40, 36), lw=w * 0.09)
    t = text_img(s, 'anton', int(w * 0.42) * 2, INK); p.im.alpha_composite(t, (int(w - t.width / 2), int(w * 0.92 - t.height / 2)))
    p.text('KM/H', r, w * 0.72, int(w * 0.1), INK)
    if strike: p.line([(w * 0.18, w * 0.82), (w * 0.82, w * 0.18)], (200, 40, 36), w * 0.06)
    return p.img()


# ---------------------------------------------------------------- seeds and results (29 Dec 2026 7 PM, the Pranav World Rapid reel)
@functools.lru_cache(maxsize=8)
def seed_grid(n=45, cols=9, hot=None, col=(255, 153, 51)):
    """A field of n seeds as small grey circles in rows of `cols`; seed `hot` (default the last) is bigger, in `col`,
    with its number on it. "44 players started above him" = seed_grid(45)."""
    hot = n if hot is None else hot; rows = -(-n // cols); w = 120 + (cols - 1) * 97; h = 100 + (rows - 1) * 110
    p = Pen(w, h)
    for i in range(n):
        r, k = divmod(i, cols); x = 60 + k * 97; y = 50 + r * 110
        if i + 1 == hot: p.ell([x - 40, y - 40, x + 40, y + 40], col, lw=5)
        else: p.ell([x - 30, y - 30, x + 30, y + 30], (196, 192, 184), lw=3)
    im = p.img(); r, k = divmod(hot - 1, cols)
    t = text_img(str(hot), 'anton', 44, WHITE); im.alpha_composite(t, (int(60 + k * 97 - t.width / 2), int(50 + r * 110 - t.height / 2)))
    return im


def result_cards(wins, draws, losses, w=270):
    """Three count cards side by side, WINS (gold), DRAWS (white), DEFEATS (red), as one image; pop it in as a unit."""
    h = int(w * 1.22); out = Image.new('RGBA', (w * 3 + 60, h), (0, 0, 0, 0))
    for i, (n, lab, ol, fg) in enumerate(((wins, 'WINS', GOLD, GOLD), (draws, 'DRAWS', (150, 150, 158), WHITE), (losses, 'DEFEATS', RED, RED))):
        card = Pen(w, h); card.rect([3, 3, w - 3, h - 3], (20, 22, 32, 240), ol=ol, lw=5, r=26); im = card.img()
        b = text_img(str(n), 'anton', int(w * 0.63), fg); im.alpha_composite(b, (int(w / 2 - b.width / 2), int(h * 0.09)))
        s = ptext(lab, int(w * 0.14), WHITE); im.alpha_composite(s, (int(w / 2 - s.width / 2), int(h * 0.79)))
        out.alpha_composite(im, (i * (w + 30), 0))
    return out


# 30 Dec 2026 (Avengers dubs reel): a generic long-necked dinosaur, facing right; mouth=1 for a smile.
@functools.lru_cache(maxsize=16)
def dino(w=520, col=(98, 168, 96), mouth=0):
    """A generic friendly long-necked dinosaur, facing right (no film's design)."""
    h = int(w * 0.95); p = Pen(w, h); s = w / 520
    def P(pts): return [(x * s, y * s) for x, y in pts]
    for lx in (150, 330):   # back legs
        p.rect(P([(lx - 10, 330), (lx + 40, 470)])[0] + P([(lx + 40, 470)])[0], tuple(int(v * 0.8) for v in col), lw=4, r=14)
    p.poly(P([(40, 330), (0, 300), (60, 300), (130, 250)]), col, lw=4)   # tail
    p.ell(P([(90, 210), (420, 400)])[0] + P([(420, 400)])[0], col, lw=4)   # body
    for lx in (190, 370): p.rect(P([(lx - 12, 340), (lx + 38, 480)])[0] + P([(lx + 38, 480)])[0], col, lw=4, r=14)
    p.poly(P([(330, 250), (390, 60), (430, 50), (420, 110), (395, 280)]), col, lw=4)   # neck
    p.ell(P([(380, 20), (500, 90)])[0] + P([(500, 90)])[0], col, lw=4)   # head
    p.ell(P([(452, 36), (472, 56)])[0] + P([(472, 56)])[0], (255, 255, 255), lw=3); p.ell(P([(460, 42), (470, 52)])[0] + P([(470, 52)])[0], INK, ol=None)
    if mouth: p.arc(P([(440, 50), (498, 84)])[0] + P([(498, 84)])[0], 20, 160, INK, 4)
    for k in range(5): x = 170 + k * 50; p.ell(P([(x, 250 + k * 4), (x + 30, 270 + k * 4)])[0] + P([(x + 30, 270 + k * 4)])[0], tuple(min(255, int(v * 1.15)) for v in col), ol=None)
    return p.img()


# ---------------------------------------------------------------- 31 Dec 2026, twelve-grapes reel
@functools.lru_cache(maxsize=4)
def spain_flag(w=150):
    """Spain's flag simplified: red, a double-height yellow band, red (no coat of arms)."""
    h = int(w * 0.66); p = Pen(w, h)
    p.rect([2, 2, w - 2, h - 2], (198, 11, 30), ol=None); p.rect([2, h * 0.25, w - 2, h * 0.75], (255, 196, 0), ol=None)
    p.rect([2, 2, w - 2, h - 2], None, lw=3); return p.img()


def w2s(wx, wy, x, zoom, width=1500):
    """Screen position of world point (wx, wy) under view(world, x=x, zoom=zoom)."""
    x = int(clamp(x, 0, width - W))
    if zoom <= 1.001: return wx - x, wy
    cw, ch = W / zoom, H / zoom; cx, cy = x + W / 2, H * 0.45
    return (wx - (cx - cw / 2)) * zoom, (wy - (cy - ch * 0.45)) * zoom


@functools.lru_cache(maxsize=4)
def sol_world(width=1500, night=True, seed=12):
    """A city square at night in the style of Madrid's Puerta del Sol: a long three-storey old building with a small clock
    tower on top (clock face centre at (width/2, 520), radius 70), street lamps and a paved square; people stand at GROUND."""
    c = (night_sky(width, H, seed, 160) if night else sky(width, H, (176, 196, 214), (236, 230, 214))).copy()
    p = Pen(width, H); cx = width / 2
    wall = (214, 150, 112) if night else (226, 170, 128)
    p.rect([cx - 640, 760, cx + 640, GROUND], wall, lw=4)
    p.rect([cx - 660, 740, cx + 660, 770], (236, 226, 206), lw=4)
    for row, y in enumerate((800, 960, 1120)):
        for k in range(-6, 7):
            if k == 0 and row == 2: continue
            x = cx + k * 96
            lit = (night and (k + row) % 3 != 0)
            p.rect([x - 28, y, x + 28, y + 110], (255, 214, 120) if lit else (90, 84, 96), lw=3)
            p.rect([x - 36, y + 108, x + 36, y + 120], (236, 226, 206), lw=2)
    p.rect([cx - 70, 1190, cx + 70, GROUND], (96, 64, 46), lw=4, r=0)
    p.poly([(cx - 70, 1190), (cx, 1130), (cx + 70, 1190)], (236, 226, 206), lw=3)
    # clock tower
    p.rect([cx - 110, 560, cx + 110, 760], (236, 226, 206), lw=4)
    p.rect([cx - 90, 420, cx + 90, 600], (236, 226, 206), lw=4)
    p.poly([(cx - 100, 420), (cx, 330), (cx + 100, 420)], (120, 120, 132), lw=4)
    p.line([(cx, 330), (cx, 268)], INK, 5); p.ell([cx - 22, 250, cx + 22, 292], (200, 200, 210), lw=3)
    for x in (cx - 560, cx - 280, cx + 280, cx + 560):
        p.line([(x, GROUND), (x, GROUND - 240)], (40, 40, 48), 8)
        p.ell([x - 22, GROUND - 270, x + 22, GROUND - 226], (255, 226, 150) if night else (236, 236, 236), lw=3)
    c.alpha_composite(p.img())
    q = Pen(width, H)
    q.rect([-10, GROUND, width + 10, H + 10], (150, 140, 132) if night else (196, 186, 170), (60, 54, 50), 3)
    for k in range(-200, width + 200, 140): q.line([(k, GROUND), (k - 220, H)], (128, 120, 112) if night else (176, 166, 150), 3)
    for y in (GROUND + 120, GROUND + 300, GROUND + 480): q.line([(0, y), (width, y)], (128, 120, 112) if night else (176, 166, 150), 3)
    c.alpha_composite(q.img())
    return c


@functools.lru_cache(maxsize=2)
def vineyard_world(width=1500, seed=4):
    """Rows of grape vines on wires across low hills, grape bunches hanging, a dirt track at GROUND."""
    c = sky(width, H, (170, 196, 220), (246, 234, 206)).copy(); r = _rng(seed)
    for i in range(3): c.alpha_composite(cloud(int(r.integers(220, 300)), i + seed), (int(i * width / 3 + r.integers(0, 120)), int(r.integers(300, 440))))
    c.alpha_composite(hills(width, 520, seed + 2), (0, 640))
    p = Pen(width, H)
    p.rect([-10, 1000, width + 10, GROUND], (196, 170, 110), ol=None)
    for row, (y, sc) in enumerate(((1040, 0.55), (1130, 0.75), (1240, 1.0))):
        p.line([(0, y - 60 * sc), (width, y - 60 * sc)], (110, 96, 80), 2)
        for k in range(0, width + 100, int(130 * sc)):
            p.line([(k, y), (k, y - 90 * sc)], (110, 80, 50), 5 * sc)
            p.ell([k - 60 * sc, y - 130 * sc, k + 60 * sc, y - 50 * sc], (92, 150, 70), lw=2)
            for j in range(3):
                gx = k - 30 * sc + j * 30 * sc; gy = y - 52 * sc
                for m in range(3): _grape(p, gx + (m - 1) * 7 * sc, gy + m * 9 * sc, 7 * sc, 'purple' if (k // 130 + j) % 2 else 'green')
    p.rect([-10, GROUND - 20, width + 10, H + 10], (176, 146, 98), (110, 90, 60), 3)
    c.alpha_composite(p.img())
    return c


@functools.lru_cache(maxsize=4)
def grape_crate(w=200, col='green'):
    """A wooden crate heaped with grapes."""
    h = int(w * 0.75); p = Pen(w, h)
    for k in range(9): _grape(p, w * (0.14 + 0.09 * k), h * 0.26 + (k % 2) * 8, w * 0.07, col)
    for k in range(7): _grape(p, w * (0.2 + 0.1 * k), h * 0.14, w * 0.07, col)
    p.rect([4, h * 0.32, w - 4, h - 4], (196, 140, 80), lw=4)
    for y in (0.53, 0.75): p.line([(4, h * y), (w - 4, h * y)], (150, 100, 56), 3)
    return p.img()


@functools.lru_cache(maxsize=4)
def champagne_flute(w=60, fill='champagne'):
    """A champagne flute."""
    h = int(w * 2.6); p = Pen(w, h)
    p.poly([(w * 0.18, 4), (w * 0.82, 4), (w * 0.66, h * 0.55), (w * 0.34, h * 0.55)], (246, 226, 150), (90, 80, 60), 3)
    p.line([(w * 0.5, h * 0.55), (w * 0.5, h * 0.9)], (120, 120, 130), 4); p.line([(w * 0.2, h * 0.92), (w * 0.8, h * 0.92)], (120, 120, 130), 5)
    return p.img()


# ---- 1 Jan 2027 (TRAI outage reel): a phone's signal state, mobile cells, a 24-hour day track, an operator's name card


_SIG_GREEN = (36, 130, 80)


@functools.lru_cache(maxsize=64)
def sig_phone(w=420, bars=0, big='NO SERVICE', sub='', col=(190, 60, 60)):
    """A generic phone: status bar with signal bars (0 = crossed), a big status word on the screen."""
    h = int(w * 1.95); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], (34, 34, 40), lw=5, r=int(w * 0.12))
    p.rect([w * 0.06, h * 0.05, w * 0.94, h * 0.95], (238, 236, 230), ol=None, r=int(w * 0.07))
    bx, by = w * 0.66, h * 0.085
    for k in range(4):
        x = bx + k * w * 0.055; top = by - w * 0.02 * (k + 1)
        p.rect([x, top, x + w * 0.035, by + w * 0.02], (40, 40, 48) if k < bars else (190, 188, 182), ol=None, r=2)
    if bars == 0: p.line([(bx - w * 0.02, by + w * 0.03), (bx + w * 0.22, by - w * 0.1)], RED, int(w * 0.018))
    # big tower-with-cross icon
    cx, cy, s = w / 2, h * 0.36, w * 0.5
    p.line([(cx, cy - s * 0.35), (cx - s * 0.22, cy + s * 0.4)], (60, 60, 70), int(w * 0.02)); p.line([(cx, cy - s * 0.35), (cx + s * 0.22, cy + s * 0.4)], (60, 60, 70), int(w * 0.02))
    p.line([(cx - s * 0.12, cy + s * 0.05), (cx + s * 0.12, cy + s * 0.05)], (60, 60, 70), int(w * 0.015)); p.ell([cx - s * 0.06, cy - s * 0.42, cx + s * 0.06, cy - s * 0.3], (60, 60, 70), ol=None)
    if bars == 0:
        p.line([(cx - s * 0.42, cy - s * 0.42), (cx + s * 0.42, cy + s * 0.42)], RED, int(w * 0.03))
    else:
        for r_ in (0.2, 0.32):
            p.d.arc([(cx - s * r_) * S, (cy - s * 0.36 - s * r_) * S, (cx + s * r_) * S, (cy - s * 0.36 + s * r_) * S], 220, 320, fill=_SIG_GREEN + (255,), width=int(w * 0.015 * S))
    p.text(big, w / 2, h * 0.64, int(w * 0.1), col)
    if sub: p.text(sub, w / 2, h * 0.73, int(w * 0.062), (90, 90, 96))
    return p.img()


@functools.lru_cache(maxsize=8)
def op_card(name, w=420, col=(58, 78, 160)):
    """A plain operator name on a card (no logos)."""
    p = Pen(w, 150); p.rect([4, 4, w - 4, 146], (252, 250, 244), ol=INK, lw=4, r=26); p.rect([4, 4, 40, 146], col, ol=None, r=12)
    p.text(name, w / 2 + 16, 75, 54 if len(name) < 10 else 44, INK); return p.img()


HEX_R = 44
def hex_pts(cx, cy, r): return [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
HEX_CELLS = [(col, row) for row in range(7) for col in range(10)]
DEAD7 = (12, 27, 35, 44, 51, 58, 66)   # 7 of 70 = 10%


@functools.lru_cache(maxsize=64)
def hex_grid(dead=(), all_dead=False, w=960):
    """70 mobile cells as hexagons (10 x 7); `dead` indices go dark red."""
    r = HEX_R; dx = r * math.sqrt(3); dy = r * 1.5; gw = int(dx * 10.5 + 20); gh = int(dy * 6 + 2 * r + 20); p = Pen(gw, gh)
    for i, (cx_, cy_) in enumerate(HEX_CELLS):
        x = 10 + dx / 2 + cx_ * dx + (dx / 2 if cy_ % 2 else 0); y = 10 + r + cy_ * dy
        off = all_dead or i in dead
        p.poly(hex_pts(x, y, r * 0.94), (60, 24, 28) if off else (120, 196, 140), ol=(20, 20, 26), lw=3)
        if not off: p.ell([x - 6, y - 6, x + 6, y + 6], (30, 90, 50), ol=None)
        else: p.line([(x - 12, y - 12), (x + 12, y + 12)], RED, 5); p.line([(x - 12, y + 12), (x + 12, y - 12)], RED, 5)
    return p.img()


@functools.lru_cache(maxsize=64)
def day_bar(label, hours, fill, w=900, start=0, note=''):
    """A 24-hour track for one day; `fill` 0..1 of `hours` drawn from `start`; a line at 12 hours."""
    h = 150; p = Pen(w, h); x0, x1 = 170, w - 20; tw = x1 - x0
    p.text(label, 80, 60, 50, WHITE)
    p.rect([x0, 30, x1, 100], (44, 46, 60), ol=(200, 200, 210), lw=3, r=14)
    if fill > 0:
        a = x0 + tw * start / 24; b = x0 + tw * (start + hours * fill) / 24
        p.rect([a, 30, max(a + 8, b), 100], (230, 80, 70), ol=None, r=12)
    mx = x0 + tw / 2; p.line([(mx, 18), (mx, 112)], GOLD, 5)
    if note: p.text(note, x0 + tw / 2, 132, 30, GOLD)
    return p.img()


# ---------------------------------------------------------------- gym (2 Jan 2027, 1:30 PM: the gym-membership reel)
@functools.lru_cache(maxsize=16)
def treadmill(w=520, phase=0.0, col=(70, 74, 86), screen=(120, 200, 230)):
    """A generic treadmill from the side, facing left: deck with a moving belt (animate `phase` 0-1), an upright, handrail and
    a small console screen. Stand it on the floor with on_ground(); nobody on it means an empty treadmill."""
    h = int(w * 0.92); p = Pen(w, h); base = h - 14
    p.rect([w * 0.04, base - w * 0.11, w * 0.98, base], col, lw=4, r=int(w * 0.03))
    p.rect([w * 0.10, base - w * 0.125, w * 0.96, base - w * 0.095], (40, 42, 50), lw=3, r=6)
    for k in range(9):
        x = w * 0.12 + ((k / 9 + phase) % 1.0) * w * 0.82; p.line([(x, base - w * 0.122), (x + 8, base - w * 0.098)], (110, 112, 122), 3)
    p.ell([w * 0.06, base - w * 0.10, w * 0.14, base - w * 0.02], (150, 154, 166), lw=3); p.ell([w * 0.88, base - w * 0.10, w * 0.96, base - w * 0.02], (150, 154, 166), lw=3)
    p.poly([(w * 0.10, base - w * 0.11), (w * 0.16, base - w * 0.11), (w * 0.26, h * 0.16), (w * 0.19, h * 0.14)], col, lw=4)
    p.line([(w * 0.24, h * 0.30), (w * 0.62, h * 0.36)], (150, 154, 166), 12); p.line([(w * 0.24, h * 0.30), (w * 0.62, h * 0.36)], INK, 3)
    p.rect([w * 0.10, h * 0.04, w * 0.36, h * 0.20], (50, 52, 60), lw=4, r=10); p.rect([w * 0.13, h * 0.065, w * 0.33, h * 0.175], screen, lw=2, r=6)
    return p.img()


@functools.lru_cache(maxsize=8)
def dumbbell(w=200, col=(60, 62, 72)):
    h = int(w * 0.36); p = Pen(w, h)
    p.rect([w * 0.18, h * 0.40, w * 0.82, h * 0.60], (170, 174, 184), lw=3, r=6)
    for x0 in (0.02, 0.80): p.rect([w * x0, h * 0.05, w * (x0 + 0.18), h * 0.95], col, lw=4, r=int(h * 0.12))
    return p.img()


@functools.lru_cache(maxsize=16)
def member_card(w=560, title='GYM MEMBER', sub='MONTHLY PLAN', col=(196, 62, 52), tick=False):
    """A generic gym membership card (no brand): a coloured band, a dumbbell mark, a photo box and a plan line."""
    h = int(w * 0.62); p = Pen(w, h); s = w / 560
    p.rect([4, 4, w - 4, h - 4], (252, 248, 236), lw=5, r=int(26 * s)); p.rect([4, 4, w - 4, 96 * s], col, lw=5, r=int(26 * s)); p.rect([8, 56 * s, w - 8, 96 * s], col, ol=None)
    p.text(title, w / 2, 50 * s, int(44 * s))
    p.rect([30 * s, 124 * s, 170 * s, 300 * s], (214, 222, 230), lw=3, r=10); p.ell([66 * s, 146 * s, 134 * s, 214 * s], (224, 172, 130), lw=3)
    p.d.chord([48 * s * S, 214 * s * S, 152 * s * S, 320 * s * S], 180, 360, fill=(90, 130, 190, 255)); p.rect([32 * s, 290 * s, 168 * s, 298 * s], (214, 222, 230), ol=None)
    for i, b in enumerate((0.9, 0.55)): p.rect([200 * s, (136 + i * 44) * s, (200 + 320 * b) * s, (156 + i * 44) * s], (190, 196, 200), ol=None, r=8)
    p.rect([190 * s, 240 * s, w - 26 * s, 310 * s], (255, 236, 170), lw=4, r=14)
    t_ = text_img(sub, 'anton', int(46 * s) * S, INK); p.im.alpha_composite(t_, (int((190 * s + (w - 26 * s)) / 2 * S - t_.width / 2), int(275 * s * S - t_.height / 2)))
    return p.img()


@functools.lru_cache(maxsize=32)
def price_board(head, big, sub='', w=440, hot=False, col=(36, 40, 54)):
    """A wall price board: a small head line, one big price and a small line under it; hot=True rings it gold."""
    h = int(w * 0.78); p = Pen(w, h)
    p.rect([4, 4, w - 4, h - 4], col, ol=GOLD if hot else INK, lw=8 if hot else 4, r=22)
    p.text(head, w / 2, h * 0.16, int(w * 0.075), GOLD if hot else (210, 214, 224))
    tb = text_img(big, 'anton', int(w * 0.25) * S, (255, 255, 255))
    if tb.width > (w - 40) * S: tb = tb.resize((int((w - 40) * S), int(tb.height * (w - 40) * S / tb.width)), Image.LANCZOS)
    p.im.alpha_composite(tb, (int(w / 2 * S - tb.width / 2), int(h * 0.50 * S - tb.height / 2)))
    if sub: p.text(sub, w / 2, h * 0.84, int(w * 0.062), (230, 232, 238))
    return p.img()


@functools.lru_cache(maxsize=8)
def gym_world(width=1500, seed=141, sign='FITNESS', night=False, sepia_=False):
    """A gym hall: mirror wall with shine, a window strip with a skyline, a dumbbell rack along the wall, rubber floor from
    y 1250 (stand treadmills and people at GROUND with on_ground()). `sign` is a plain wall sign (no brand)."""
    wall = (58, 64, 84) if night else (226, 230, 236)
    c = Image.new('RGBA', (width, H), wall + (255,)); p = Pen(width, H)
    p.rect([-10, 330, width + 10, 660], (120, 170, 210) if not night else (30, 40, 80), ol=INK, lw=4)
    r = _rng(seed)
    for i in range(14):
        bw = 60 + int(r.integers(0, 70)); bh = 90 + int(r.integers(0, 200)); x = i * 112 - 20
        p.rect([x, 660 - bh, x + bw, 660], (170, 186, 204) if not night else (50, 60, 100), ol=None)
        for k in range(bh // 40): p.rect([x + 12, 660 - bh + 14 + k * 40, x + 24, 660 - bh + 28 + k * 40], (236, 240, 244) if not night else (250, 220, 140), ol=None)
    for x in range(0, width, 250): p.line([(x, 330), (x, 660)], INK, 5)
    p.rect([-10, 700, width + 10, 1250], (190, 212, 228), ol=INK, lw=4)
    for x in range(0, width, 300):
        p.line([(x, 700), (x, 1250)], (150, 170, 190), 4); p.poly([(x + 60, 700), (x + 110, 700), (x + 20, 1250), (x - 30, 1250)], (214, 230, 240), ol=None)
    p.rect([-10, 1120, width + 10, 1140], (110, 114, 124), lw=3)
    p.rect([-10, 1250, width + 10, H + 10], (62, 64, 72), ol=None); p.line([(0, 1250), (width, 1250)], INK, 4)
    for k in range(10): p.line([(k * 180, 1250), (k * 180 - 240, H)], (74, 76, 86), 3)
    c.alpha_composite(p.img())
    for i in range(12): db = dumbbell(96); c.alpha_composite(db, (30 + i * 122, 1120 - db.height + 4))
    if sign: b = pill(sign, 'dark', 56); c.alpha_composite(b, (width // 2 - b.width // 2, 240))
    if sepia_: c = sepia(c, 0.8)
    return c


# ---- 2 Jan 2027 7 PM (silver reel): silver versions of gold_bar()/gold_stack(), and a silver coin
def silver_bar(w=200, label='', shine=0.0, tarnish=0.0):
    """A silver bar; `tarnish` 0..1 greys it down (for a value that's draining away)."""
    h = int(w * 0.5); p = Pen(w, h); k = 1 - 0.35 * clamp(tarnish)
    c = lambda r, g, b: (int(r * k), int(g * k), int(b * k))
    p.poly([(w * 0.03, h * 0.60), (w * 0.97, h * 0.60), (w * 0.97, h * 0.95), (w * 0.03, h * 0.95)], c(150, 156, 168), lw=3.5)
    p.poly([(w * 0.17, h * 0.06), (w * 0.83, h * 0.06), (w * 0.97, h * 0.60), (w * 0.03, h * 0.60)], c(206, 212, 222), lw=3.5)
    p.poly([(w * 0.24, h * 0.16), (w * 0.76, h * 0.16), (w * 0.84, h * 0.50), (w * 0.16, h * 0.50)], c(232, 236, 242), ol=None)
    if label: p.text(label, w / 2, h * 0.33, int(h * 0.19), (96, 100, 112))
    if shine > 0:
        x = w * (-0.2 + 1.4 * shine)
        p.poly([(x, h * 0.08), (x + w * 0.10, h * 0.08), (x - w * 0.04, h * 0.92), (x - w * 0.14, h * 0.92)], (255, 255, 255, 130), ol=None)
    return p.img()


@functools.lru_cache(maxsize=32)
def silver_stack(rows=(3, 2, 1), bw=150, label='', shine=0.0, tarnish=0.0):
    """A pyramid of silver bars, `rows` from the bottom up."""
    bar = silver_bar(bw, label, shine, tarnish); step = int(bar.height * 0.56); sp = int(bw * 0.9)
    w = sp * (rows[0] - 1) + bw + 4; h = bar.height + step * (len(rows) - 1) + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for k, n in enumerate(rows):
        x0 = (w - (sp * (n - 1) + bw)) / 2; y = h - bar.height - k * step - 2
        for i in range(n): im.alpha_composite(bar, (int(x0 + i * sp), int(y)))
    return im


@functools.lru_cache(maxsize=16)
def silver_coin(w=160, mark='₹'):
    """A plain silver coin face (no real coin's design), with any mark in the middle."""
    p = Pen(w, w); p.ell([4, 4, w - 4, w - 4], (196, 202, 212), lw=4); p.ell([w * 0.14, w * 0.14, w * 0.86, w * 0.86], (222, 226, 234), lw=3)
    if mark: p.text(mark, w / 2, w / 2, int(w * 0.42), (110, 116, 128))
    return p.img()
