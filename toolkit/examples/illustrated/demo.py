"""Illustrated-style demo (9 Dec 2026): four short scenes showing how lib/scene.py props animate.
Usage:  python3 demo.py still 1.5 4.5 7.5 10.5     -> chk/f_<t>.jpg
        python3 demo.py clip                        -> demo.mp4 (silent, ~12 s)
Copy these patterns into the auction template's structure (Timeline, captions, audio drop, kicker)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib')); sys.path.insert(0, '/home/claude/lib')
from reel import *
from scene import *

OUT = os.environ.get('DEMO_OUT', HERE)
SEG = 3.0; TOTAL = SEG * 4
WORLD = street_world(('KIRANA STORE', 'SWEETS', 'DAIRY', 'BANSAL CLOTH', 'DHABA', 'TAILOR'), width=1600)


def s_history(t):
    """1977, sepia: camera pans along the street, a truck drives in, people react."""
    c = view(WORLD, x=60 + 140 * eio(t / SEG))
    paste(c, cloud(260, 9), 880 - 20 * t, 360)
    on_ground(c, person('elder', skin=1), 830, dy=24 + walk_y(t))
    on_ground(c, person('woman', (180, 70, 90), skin=0), 940, dy=24)
    tx = 1300 - 760 * eo(t / 1.6)
    on_ground(c, truck(label='NEW IN TOWN'), tx, dy=88 + math.sin(t * 18) * 1.5)
    c = scene_frame(c, t, TOTAL, year='1977', sepia_amt=1.0)
    caption(c, '1977. A new truck rolls into a street like yours.')
    return c


def s_today(t):
    """Today, full colour: a bottle drops in, a donut card fills, a label pill pops."""
    c = view(WORLD, x=380, zoom=1.0 + 0.04 * t / SEG)
    on_ground(c, car(), 300 + 160 * t, dy=92)
    q = eo(prog(t, 0.2, 0.5)); on_ground(c, bottle(label='COLA', h=520), 290, dy=30 - 260 * (1 - q), alpha=q)
    paste(c, donut_card(60, 'of shops in the area', prog(t, 0.6, 1.0), w=400), 770, 900, scale=0.6 + 0.4 * back(prog(t, 0.5, 0.4)))
    paste(c, pill('The fight is on', 'dark', 40), W / 2, 330, scale=0.6 + 0.4 * back(prog(t, 1.2, 0.4)), alpha=eo(prog(t, 1.2, 0.3)))
    c = scene_frame(c, SEG + t, TOTAL)
    caption(c, 'Today, six in ten shops nearby stock it.')
    return c


def s_pyramid(t):
    """A pyramid of recruits grows row by row; money flows up to the top."""
    c = sky(W, H, (236, 232, 222), (214, 222, 228)).copy()
    paste(c, road(W, H - GROUND), W / 2, GROUND + (H - GROUND) / 2)
    pyramid(c, W / 2, 470, 5, prog(t, 0.1, 2.0))
    if t > 1.2: coin_flow(c, [(222, 1090), (215, 900), (300, 700), (W / 2 - 70, 470)], t, n=4, speed=0.6)
    paste(c, pill('Each new member pays the ones above', 'red', 34), W / 2 + 110, 1010, alpha=eo(prog(t, 1.6, 0.3)))
    on_ground(c, person('man', (46, 124, 84), skin=1, wave=1), 150, dy=24, alpha=eo(prog(t, 0.4, 0.4)))
    c = scene_frame(c, 2 * SEG + t, TOTAL)
    caption(c, 'Every level needs twice as many new people.')
    return c


def s_bank(t):
    """2008: a bank cracks while a bar chart drops; sepia for history."""
    c = sky(W, H, (196, 210, 222), (232, 236, 236)).copy()
    paste(c, buildings_back(W, 420, 7), W / 2, GROUND - 330)
    paste(c, road(W, H - GROUND), W / 2, GROUND + (H - GROUND) / 2)
    shake = math.sin(t * 40) * 3 * prog(t, 1.0, 0.3) * (1 - prog(t, 1.6, 0.4))
    on_ground(c, bank('BANK', w=640), W / 2 + 60 + shake, dy=6)
    overlay(c, lambda d, lay: crack(d, W / 2 + 110, 930, 360, prog(t, 1.0, 0.8), lw=8, seed=4))
    paste(c, bars_card((100, 74, 41), ('2006', '2007', '2008'), prog(t, 0.2, 1.2), w=460, cols=((46, 124, 84), (190, 140, 30), (196, 62, 52))), 760, 560)
    on_ground(c, person('office', (90, 130, 190), skin=2, h=340), 170, dy=40)
    c = scene_frame(c, 3 * SEG + t, TOTAL, year='2008', sepia_amt=0.85)
    caption(c, '2008. Then the people at the bottom stopped paying.')
    return c


SC = [s_history, s_today, s_pyramid, s_bank]


def draw(gt):
    i = min(int(gt // SEG), 3); return SC[i](gt - i * SEG)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(f'{OUT}/chk', exist_ok=True)
    if mode == 'still':
        for g in sys.argv[2:]: draw(float(g)).convert('RGB').save(f'{OUT}/chk/f_{g}.jpg', quality=88)
    elif mode == 'clip':
        rc = render_scene(f'{OUT}/demo.mp4', int(TOTAL * FPS), lambda j: draw(j / FPS)); print('clip', rc)
