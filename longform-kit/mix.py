"""Long-form audio: one narration take played straight through (no cuts), music bed ducked under it,
then the Sabbath Meditation tag (audio + frames lifted from a finished video in kit/tag).
usage: PROJ=... MUSIC=Mother python3 mix.py"""
import json, os, re, subprocess, numpy as np
SR = 48000; PROJ = os.environ["PROJ"]; KIT = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.environ.get("MUSIC", "Mother"); PRE, GAP = 1.0, 1.6
VOICE_FX = "highpass=f=70,afftdn=nr=8:nf=-55:tn=1,deesser=i=0.3,treble=g=-2:f=6500"
def load(path, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def db(x): return 10 ** (x / 20)
def fade(x, fi=0.0, fo=0.0):
    x = x.copy(); n = len(x)
    if fi: k = min(n, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)
    if fo: k = min(n, int(fo * SR)); x[-k:] *= np.linspace(1, 0, k)
    return x
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) + 1e-9)

narr = load(os.path.join(PROJ, 'narr.mp3'), VOICE_FX)
W = json.load(open(os.path.join(PROJ, 'words_t0.json')))
TAG_AT = PRE + len(narr) / SR + GAP
L = int(TAG_AT * SR); voice = np.zeros(L, np.float32)
voice[int(PRE * SR):int(PRE * SR) + len(narr)] = narr
words = [{'w': w['text'], 's': round(PRE + w['start'], 3), 'e': round(PRE + w['end'], 3)} for w in W]

m = load(f'/home/claude/music/{MUSIC}.mp3')
src = m.copy()
while len(m) < L:   # loop back into the track at 60 s if it runs short
    k = 4 * SR; r = np.linspace(0, 1, k)
    m = np.concatenate([m[:-k], m[-k:] * (1 - r) + src[60*SR:60*SR + k] * r, src[60*SR + k:]])
m = fade(m[:L], 2.0, 2.5)
narr_level = rms_db(voice)
fl = int(.02 * SR); nfr = L // fl
va = np.sqrt((voice[:nfr * fl].reshape(nfr, fl) ** 2).mean(1))
act = (20 * np.log10(va + 1e-9) > narr_level - 22).astype(float)
env = np.zeros(nfr); g = 0
for i in range(nfr):
    tgt = act[max(0, i - 5):i + 8].max(); g += (tgt - g) * (0.13 if tgt > g else 0.033); env[i] = g
gain = np.repeat(db(-11 - 6 * env), fl); gain = np.concatenate([gain, np.full(L - len(gain), gain[-1])])
m = m * db(narr_level - rms_db(m)) * gain
fx = np.zeros(L, np.float32)
if os.path.exists(os.path.join(PROJ, 'sfx.py')):          # sound effects, added only after picture lock
    exec(open(os.path.join(PROJ, 'sfx.py')).read())
main = voice + m + fx
pk = np.abs(main).max(); main = main / pk * db(-1.5) if pk > db(-1.5) else main
main.astype(np.float32).tofile('/tmp/main.f32')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '/tmp/main.f32',
                '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), '-f', 'f32le', '/tmp/main_n.f32'], check=True)
main = np.fromfile('/tmp/main_n.f32', np.float32)[:L]
tag = load(os.path.join(KIT, 'tag', 'tag_audio.wav'))
out = np.concatenate([main, fade(tag, 0.3, 0.5)])
out.astype(np.float32).tofile('/tmp/out.f32')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '/tmp/out.f32',
                '-c:a', 'pcm_s16le', os.path.join(PROJ, 'final_audio.wav')], check=True)
END = TAG_AT + len(tag) / SR
json.dump(words, open(os.path.join(PROJ, 'words_mix.json'), 'w'))
json.dump({'tag_at': TAG_AT, 'end': END}, open(os.path.join(PROJ, 'timeline.json'), 'w'), indent=1)
print('tag at', round(TAG_AT, 2), 'length', round(END, 2))
