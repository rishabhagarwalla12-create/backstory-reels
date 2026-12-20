import json, sys, os, re
import soundfile as sf, numpy as np
from kokoro_onnx import Kokoro

# usage: python3 vo.py lines.json outdir [only_keys]
# lines.json: list of [key, text] or [key, text, speed_mult] or [key, text, speed_mult, pause_after_s]
#   speed_mult < 1 slows a line down (hooks, reveals); pause_after_s adds silence after it
#   (a beat before the twist). See STORY VOICE in PLAYBOOK.md.
# Narrator settings live here and in PLAYBOOK.md; change both together.
VOICE = 'am_fenrir'       # owner's pick, 25 Nov 2026. A Kokoro voice name, or a blend like 'am_michael+am_onyx:0.55'
LANG = 'en-us'
SPEED = 1.05              # story pace (was 1.2 before 25 Nov 2026)
# Hindi twins (YouTube only, test 21-27 Dec 2026): VO_LANG=hi python3 vo.py <slug>_hi.json outdir
# Write lines in Devanagari, acronyms and digits spelled the way they're said (आर बी आई, दो हज़ार नौ). hm_psi is the other male voice.
if os.environ.get('VO_LANG') == 'hi': LANG, VOICE = 'hi', 'hm_omega'
VOICE = os.environ.get('VO_VOICE', VOICE)

# Spoken-text fixes applied to EVERY line before phonemizing (added 12 Dec 2026 after a viewer
# wrote "Broo It's 'I P L' not epel" on the 6-7 reel: espeak reads "IPL" before a full stop or
# comma as the word "ipple"; it also reads ED as "Ed", LIC as "lick", AQI as "acky", vs as "V S").
# 1) SAY: words Indian viewers say a set way. 2) Any other ALL-CAPS token of 2-5 letters is spelled
# out letter by letter (IPL -> I-P-L, RBI -> R-B-I) unless it's in KEEP (said as a word).
SAY = {'SEBI': 'Say-bee', 'vs': 'versus', 'vs.': 'versus', 'lakh': 'laakh', 'lakhs': 'laakhs',
       'Lakh': 'Laakh', 'Lakhs': 'Laakhs'}
KEEP = {'ISRO', 'NASA', 'OPEC', 'FIFA', 'NATO', 'BRICS', 'UNESCO', 'UNICEF', 'COVID', 'NEET',
        'SAARC', 'ASEAN', 'AIIMS', 'GRAP', 'JAXA', 'IRAS', 'IMAX'}

def say(text):
    for a, b in SAY.items():
        text = re.sub(r'(?<![\w-])' + re.escape(a) + r'(?![\w-])', b, text)
    # letter A is spelled "Eigh": a bare "A" inside D-G-C-A is read as the article ("uh")
    spell = lambda w: '-'.join('Eigh' if c == 'A' else c for c in w)
    return re.sub(r"\b([A-Z]{2,5})(?=\b)", lambda m: m.group(1) if m.group(1) in KEEP else spell(m.group(1)), text)

k = Kokoro('/home/claude/tts/kokoro-v1.0.onnx', '/home/claude/tts/voices-v1.0.bin')
if '+' in VOICE:
    pair, w = (VOICE.split(':') + ['0.5'])[:2]; a, b = pair.split('+'); w = float(w)
    STYLE = (k.get_voice_style(a) * w + k.get_voice_style(b) * (1 - w)).astype(np.float32)
else:
    STYLE = VOICE

lines = json.load(open(sys.argv[1]))
outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
fixp = sys.argv[1].replace('.json', '_fix.json')
FIX = json.load(open(fixp)) if os.path.exists(fixp) else []
dp = f'{outdir}/durs.json'
out = json.load(open(dp)) if os.path.exists(dp) else {}
for row in lines:
    key, text = row[0], row[1]
    mult = row[2] if len(row) > 2 else 1.0
    pause = row[3] if len(row) > 3 else 0.0
    if ONLY and key not in ONLY: continue
    spoken = say(text)
    if spoken != text: print('  said as:', spoken)
    ph = k.tokenizer.phonemize(spoken.replace('।', '.'), LANG)
    if LANG == 'hi':                                     # espeak writes ड़/ढ़ as "r."/"r.h"; Kokoro knows ɽ, and "r." reads as a full stop
        ph = re.sub(r'\((?:en|hi)[a-z-]*\)', '', ph).replace('r.h', 'ɽʰ'); ph = re.sub(r'r\.(?=\S)|r\.(?=\s*[^\s])', 'ɽ', ph)
    for a, b in FIX: ph = ph.replace(a, b)
    s, sr = k.create(ph, voice=STYLE, speed=SPEED * mult, lang=LANG, is_phonemes=True)
    a = np.abs(s); idx = np.where(a > 0.01)[0]
    s = s[max(0, idx[0] - int(.03 * sr)):min(len(s), idx[-1] + int(.08 * sr))]
    if pause: s = np.concatenate([s, np.zeros(int(pause * sr), np.float32)])
    sf.write(f'{outdir}/{key}.wav', s, sr); out[key] = round(len(s) / sr, 3)
    print(key, out[key], ph, flush=True)
json.dump(out, open(dp, 'w'), indent=1)
print('TOTAL', round(sum(out.values()), 2))
