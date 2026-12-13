"""Copy the tag frames in after the narration and check nothing is missing. usage: PROJ=... python3 assemble.py"""
import os, json, math, shutil
PROJ = os.environ["PROJ"]; KIT = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(PROJ, 'timeline.json'))); FR = os.path.join(PROJ, 'frames')
f0 = round(tl['tag_at'] * 24); f1 = math.ceil(tl['end'] * 24)
tags = sorted(os.listdir(os.path.join(KIT, 'tag', 'frames')))
for f in range(f0, f1):
    shutil.copy(os.path.join(KIT, 'tag', 'frames', tags[min(f - f0, len(tags) - 1)]), os.path.join(FR, f'{f:06d}.jpg'))
for f in range(f1, f1 + 500):
    p = os.path.join(FR, f'{f:06d}.jpg')
    if os.path.exists(p): os.remove(p)
miss = [f for f in range(f1) if not os.path.exists(os.path.join(FR, f'{f:06d}.jpg'))]
print('frames', f1, 'missing', len(miss), miss[:5])
