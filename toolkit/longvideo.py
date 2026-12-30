#!/usr/bin/env python3
"""Join finished reels into one long YouTube video with chapters (the weekly long video, PLAYBOOK -> Experiments).

Usage:
  python3 toolkit/longvideo.py OUT.mp4 "reels/2026-12-29-pranav-world-rapid.mp4::Pranav Venkatesh, World Rapid champion" \
      "reels/2026-12-30-gold-worst-year-v2.mp4::Gold's worst year since 2013" ... [--links DIR] [--card-s 1.6]

Each argument is MP4::chapter title. Before every reel after the first it puts a bridge card:
the brand header, "NEXT" and the chapter title, over a dark background.
  - With --links DIR, the card lasts as long as DIR/link_<n>.wav (n = 2, 3, ... = the reel it leads into)
    and plays it: make those with vo.py, one short spoken line each ("Next: how a 45th seed beat Carlsen.").
  - Without a wav, the card is silent and lasts --card-s seconds.
Writes OUT.mp4 (1080x1920, 30 fps, H.264 + AAC 48 kHz, two-pass loudnorm to -14 LUFS) and OUT_chapters.txt
("0:00 Title" lines, ready for the description; YouTube needs the first at 0:00, at least 3 chapters, each >= 10 s).
Re-encodes everything (reels from different runs can differ in tiny ways that break a stream copy).
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
DMS = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'
GOLD, W, H = (232, 182, 60), 1080, 1920


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd[:6])} ...\n{r.stderr[-2000:]}")
    return r


def dur(path):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).stdout.strip())


def font(p, s):
    try:
        return ImageFont.truetype(p, s)
    except OSError:
        return ImageFont.load_default()


def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def card(title, out):
    im = Image.new('RGB', (W, H), (16, 16, 20))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(8, 8, 10))
    d.text((60, 42), 'B', font=font(ANTON, 64), fill='white')
    d.text((60 + d.textlength('B', font=font(ANTON, 64)), 42), '.', font=font(ANTON, 64), fill=GOLD)
    d.text((140, 58), 'THE BACKSTORY DAILY', font=font(ANTON, 44), fill='white')
    f = font(ANTON, 110)
    lines = wrap(d, title.upper(), f, W - 160)
    y = 900 - len(lines) * 62
    d.text((80, y - 130), 'NEXT', font=font(ANTON, 72), fill=GOLD)
    for ln in lines:
        d.text((80, y), ln, font=f, fill='white'); y += 124
    d.rectangle([80, y + 30, 380, y + 40], fill=GOLD)
    im.save(out)


def ts(s):
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def main(a):
    out, items, links, card_s = a[0], [], None, 1.6
    i = 1
    while i < len(a):
        if a[i] == '--links':
            links = a[i + 1]; i += 2; continue
        if a[i] == '--card-s':
            card_s = float(a[i + 1]); i += 2; continue
        p, _, t = a[i].partition('::')
        items.append((p, t or os.path.basename(p))); i += 1
    if len(items) < 2:
        sys.exit('need at least two reels')
    tmp = tempfile.mkdtemp(prefix='longvideo_')
    norm = ['-vf', f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
    parts, chapters, t = [], [], 0.0
    for n, (p, title) in enumerate(items, 1):
        if n > 1:
            png, mp4 = f'{tmp}/card{n}.png', f'{tmp}/card{n}.mp4'
            card(title, png)
            wav = os.path.join(links, f'link_{n}.wav') if links else None
            if wav and os.path.exists(wav):
                src = ['-loop', '1', '-i', png, '-i', wav, '-t', f'{dur(wav) + 0.25:.2f}']
            else:
                src = ['-loop', '1', '-i', png, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{card_s:.2f}']
            run(['ffmpeg', '-y', '-loglevel', 'error', *src, *norm, '-shortest', mp4])
            parts.append(mp4); t += dur(mp4)
        chapters.append((t, title))
        mp4 = f'{tmp}/reel{n}.mp4'
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, *norm, mp4])
        parts.append(mp4); t += dur(mp4)
    with open(f'{tmp}/list.txt', 'w') as f:
        f.writelines(f"file '{x}'\n" for x in parts)
    joined = f'{tmp}/joined.mp4'
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', joined])
    # two-pass loudnorm (PLAYBOOK, build step 5: measure with -hide_banner, not -loglevel error)
    m = run(['ffmpeg', '-hide_banner', '-i', joined, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', joined, '-c:v', 'copy', '-af', af, '-ar', '48000',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    chap = os.path.splitext(out)[0] + '_chapters.txt'
    with open(chap, 'w') as f:
        f.writelines(f"{ts(s)} {title}\n" for s, title in chapters)
    print(f"{out}: {ts(dur(out))} ({len(items)} reels)\n" + open(chap).read(), end='')
    short = [c for c, nx in zip(chapters, chapters[1:] + [(dur(out), '')]) if nx[0] - c[0] < 10]
    if len(chapters) < 3 or short:
        print('WARNING: YouTube shows chapters only with 3+ chapters of 10 s or more each')


if __name__ == '__main__':
    main(sys.argv[1:])
