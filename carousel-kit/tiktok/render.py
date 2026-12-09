# Story-first TikTok carousel renderer (1080x1350), modeled on the well carousel.
# Usage: python3 render.py spec.json outdir
# spec: {"slides":[{"label","head","body","art":{"src","y0","y1"},"dark":bool,"footer":bool}]}
# *text* = highlighted span. "\n" in body = paragraph break.
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
def font(n, s): return ImageFont.truetype(os.path.join(F, n), s)
HEAD = lambda s: font('fraunces-latin-800-normal.ttf', s)
BODY = lambda s: font('fraunces-latin-600-normal.ttf', s)
LAB = font('inter-latin-700-normal.ttf', 25)
W, H, M = 1080, 1350, 120
INK, CREAM, OR, GOLD = (42, 33, 27), (246, 239, 226), (200, 99, 58), (217, 162, 58)

def tokens(text):
    out, hi = [], False
    for part in re.split(r'(\*)', text):
        if part == '*': hi = not hi; continue
        for w in re.split(r'(\s+)', part):
            if w and not w.isspace(): out.append((w, hi))
    return out

def layout(text, f, maxw):
    lines, cur, cw = [], [], 0
    sp = f.getlength(' ')
    for para in text.split('\n'):
        for w, hi in tokens(para):
            ww = f.getlength(w)
            if cur and cw + sp + ww > maxw:
                lines.append(cur); cur, cw = [], 0
            cur.append((w, hi)); cw += (sp if len(cur) > 1 else 0) + ww
        lines.append(cur); cur, cw = [], 0
        lines.append('PARA')
    return lines[:-1]

def draw_text(d, x, y, text, f, lh, col, hicol, maxw):
    sp = f.getlength(' ')
    for ln in layout(text, f, maxw):
        if ln == 'PARA': y += int(lh * 0.45); continue
        cx = x
        for w, hi in ln:
            d.text((cx, y), w, font=f, fill=hicol if hi else col)
            cx += f.getlength(w) + sp
        y += lh
    return y

def text_height(text, f, lh, maxw):
    return sum(int(lh * 0.45) if l == 'PARA' else lh for l in layout(text, f, maxw))

def render(slide, n, total, out):
    dark = slide.get('dark', False)
    art = slide.get('art')
    src = Image.open(art['src']).convert('RGB') if art else None
    bg = src.getpixel((60, 60)) if src else ((34, 52, 58) if dark else (241, 232, 216))
    im = Image.new('RGB', (W, H), bg)
    if src:
        y0, y1 = art['y0'], art['y1']
        crop = src.crop((0, y0, 1080, y1))
        top = H - crop.height
        mask = Image.new('L', crop.size, 255)
        md = ImageDraw.Draw(mask)
        for i in range(170):
            md.line([(0, i), (1080, i)], fill=int(255 * i / 170))
        im.paste(crop, (0, top), mask)
    d = ImageDraw.Draw(im)
    col, hicol = (CREAM, GOLD) if dark else (INK, OR)
    maxw = W - 2 * M
    y = 92
    if slide.get('label'):
        d.text((M, y), slide['label'].upper(), font=LAB, fill=OR if not dark else GOLD); y += 54
    hs = slide.get('hsize', 72)
    hf = HEAD(hs)
    while text_height(slide['head'], hf, int(hs * 1.13), maxw) > 360 and hs > 52:
        hs -= 2; hf = HEAD(hs)
    y = draw_text(d, M, y, slide['head'], hf, int(hs * 1.13), col, hicol, maxw) + 22
    if slide.get('body'):
        bs = slide.get('bsize', 42)
        y = draw_text(d, M, y, slide['body'], BODY(bs), int(bs * 1.36), col, hicol, maxw)
    if slide.get('footer'):
        d.text((M, y + 40), 'SABBATH MEDITATION', font=LAB, fill=GOLD if dark else OR)
    # page dots
    dx = W / 2 - (total - 1) * 11
    for i in range(total):
        c = (OR if not dark else GOLD) if i == n else ((120, 110, 100) if not dark else (150, 150, 150))
        r = 6 if i == n else 4
        d.ellipse([dx + i * 22 - r, H - 34 - r, dx + i * 22 + r, H - 34 + r], fill=c)
    im.save(out, quality=92)
    return y

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    name = spec['name']; S = spec['slides']
    for i, s in enumerate(S):
        yb = render(s, i, len(S), f'{od}/{name}_{i+1}.jpg')
        top = H - (s['art']['y1'] - s['art']['y0']) if s.get('art') else H
        print(i + 1, 'text bottom', yb, 'art top', top, 'OVERLAP' if yb > top + 60 else '')
