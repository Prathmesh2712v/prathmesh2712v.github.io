"""Draws the small pictures the 3D objects carry: key letters, speaker holes. usage: python3 make_tex.py <folder>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import keys
OUT = sys.argv[1]; F = '/usr/share/fonts/truetype/'; REG, SYM = F + 'noto/NotoSans-Regular.ttf', F + 'dejavu/DejaVuSans.ttf'
REG = REG if os.path.exists(REG) else SYM
def legends(layout, size, path, px=200):
    im = Image.new('L', (int(size[0] * px), int(size[1] * px)), 0); d = ImageDraw.Draw(im); f = lambda s, sym=False: ImageFont.truetype(SYM if sym else REG, s)
    for x, y, w, h, a, b in layout:
        x0, y0, cx, cy = x * px, y * px, (x + w / 2) * px, (y + h / 2) * px
        if not a: continue
        if a in '\u25c0\u25b2\u25bc\u25b6': d.text((cx, cy), a, font=f(34, True), fill=225, anchor='mm')
        elif b: d.text((cx, cy - 34), b, font=f(56), fill=225, anchor='mm'); d.text((cx, cy + 36), a, font=f(56), fill=225, anchor='mm')
        elif len(a) == 1: d.text((cx, cy), a, font=f(80), fill=232, anchor='mm')
        elif a[0] == 'F' or len(a) <= 3 and y == 0: d.text((cx, cy), a, font=f(42), fill=205, anchor='mm')
        else:
            right = x + w > 14.5 and w > 1.2; d.text((x0 + (w * px - 34 if right else 34), y0 + h * px - 38), a, font=f(42), fill=205, anchor='rs' if right else 'ls')
    im.save(path)
legends(keys.LAPTOP, keys.LAPTOP_SIZE, OUT + '/keys_laptop.png'); legends(keys.DESKTOP, keys.DESKTOP_SIZE, OUT + '/keys_desktop.png', 170)
h = Image.new('RGBA', (210, 1980), (0, 0, 0, 0)); d = ImageDraw.Draw(h)
for j in range(0, 1980, 24):
    for i in range(0, 210, 24): x = i + (12 if j // 24 % 2 else 0) + 9; y = j + 9; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(4, 4, 4, 255))
h.save(OUT + '/holes.png')
# ---------- printed labels ----------
import math
HEAD = next(p for p in (F + 'noto/NotoSans-Bold.ttf', F + 'dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)); font = lambda s, b=True: ImageFont.truetype(HEAD if b else REG, s)
def pad():
    im = Image.new('RGBA', (1500, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (214, 219, 224, 255)
    d.rounded_rectangle((330, 62, 545, 198), 20, outline=c, width=11); d.line((330, 106, 545, 106), fill=c, width=11)
    for r in (48, 86, 124): d.arc((585 - r, 130 - r, 585 + r, 130 + r), -46, 46, fill=c, width=11)
    d.text((770, 130), 'Tap card here', font=font(88), fill=c, anchor='lm'); im.save(OUT + '/pad.png')
def sign():
    im = Image.new('RGB', (860, 1145), (236, 234, 226)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 860, 235), fill=(196, 74, 24)); d.text((430, 116), 'PUNCH IN HERE', font=font(92), fill=(255, 255, 255), anchor='mm')
    for i, (a, b) in enumerate((('1', 'Tap your card'), ('2', 'Look at the camera'), ('3', 'Wait for the green tick'))):
        y = 400 + i * 215; d.ellipse((60, y - 62, 184, y + 62), fill=(28, 32, 38)); d.text((122, y - 2), a, font=font(76), fill=(255, 255, 255), anchor='mm'); d.text((222, y), b, font=font(55 if i < 2 else 51), fill=(28, 32, 38), anchor='lm')
    d.rectangle((60, 1010, 800, 1014), fill=(160, 158, 150)); d.text((430, 1072), 'Lost your card? Ask at the office', font=font(40, False), fill=(70, 74, 80), anchor='mm'); im.save(OUT + '/sign.png')
pad(); sign()
def card():
    im = Image.new('RGB', (980, 600), (214, 84, 34)); d = ImageDraw.Draw(im); d.ellipse((610, -170, 1210, 430), fill=(226, 104, 48)); d.ellipse((730, 190, 1290, 750), fill=(198, 70, 26))
    d.text((64, 96), 'Demo Dairy', font=font(92), fill=(255, 255, 255), anchor='lm'); d.text((64, 186), 'Customer card', font=font(52, False), fill=(255, 226, 210), anchor='lm'); d.text((64, 510), 'No. 0217', font=font(62), fill=(255, 255, 255), anchor='lm'); im.save(OUT + '/card.png')
card()
def pcb(name, w, h, base, seed, holes=()):
    """Circuit board: copper tracks under the green lacquer, plated holes, white part outlines (no brand, no text)."""
    import random; r = random.Random(seed); im = Image.new('RGB', (w, h), base); d = ImageDraw.Draw(im); lit = tuple(min(255, int(c * 1.45) + 8) for c in base); dk = tuple(int(c * .72) for c in base)
    for _ in range(900):
        x, y = r.randrange(w), r.randrange(h); L = r.choice((-1, 1)) * r.randrange(30, 260); k = r.randrange(14, 90) * r.choice((-1, 1)); c = r.choice((lit, lit, dk)); t = r.choice((3, 3, 4, 7)); p = [(x, y), (x + L, y), (x + L + abs(k) * (1 if L > 0 else -1), y + k)] if r.random() < .5 else [(x, y), (x, y + L), (x + k, y + L + abs(k) * (1 if L > 0 else -1))]
        d.line(p, fill=c, width=t); [d.ellipse((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6), fill=(150, 128, 70)) for q in (p[0], p[-1])]
    for _ in range(170):
        x, y = r.randrange(40, w - 80), r.randrange(40, h - 60); a, b = r.choice(((36, 20), (20, 36), (54, 30), (30, 54))); d.rectangle((x, y, x + a, y + b), outline=(205, 212, 205), width=3)
    for x, y in holes: d.ellipse((x - 58, y - 58, x + 58, y + 58), fill=(196, 160, 84)); d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=(8, 8, 8))
    im.save(OUT + f'/{name}.png')
S = 20      # pixels per millimetre
pcb('pcb_main', 85 * S, 56 * S, (14, 74, 44), 3, [(int(3.5 * S), int(3.5 * S)), (int(61.5 * S), int(3.5 * S)), (int(3.5 * S), int(52.5 * S)), (int(61.5 * S), int(52.5 * S))]); pcb('pcb_hat', 65 * S, 56 * S, (12, 60, 40), 8, [(int(3.5 * S), int(3.5 * S)), (int(61.5 * S), int(3.5 * S)), (int(3.5 * S), int(52.5 * S)), (int(61.5 * S), int(52.5 * S))])
def leaf_tex():
    """A broad green leaf: pale midrib, side veins, uneven green. u runs from the stalk to the tip."""
    import random; r = random.Random(5); w, h = 1024, 1024; im = Image.new('RGB', (w, h), (74, 116, 38)); d = ImageDraw.Draw(im)
    for _ in range(2600): x, y, a = r.randrange(w), r.randrange(h), r.randrange(10, 70); g = r.uniform(.86, 1.14); d.ellipse((x - a, y - a * .7, x + a, y + a * .7), fill=(int(70 * g), int(112 * g), int(36 * g)))
    from PIL import ImageFilter; im = im.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(im); v = (138, 164, 88); b = Image.new('L', (w, h), 128); e = ImageDraw.Draw(b)
    for i in range(11):
        x0 = 40 + i * 88
        for s in (-1, 1):
            p = [(x0 + t * 150 + (t * 9) ** 1.6, h / 2 + s * t * 500) for t in [k / 14 for k in range(15)]]
            for k in range(14): t = max(1, int(8 * (1 - k / 14))); d.line((p[k], p[k + 1]), fill=v, width=t); e.line((p[k], p[k + 1]), fill=40, width=t + 6)
            for k in range(2, 13, 2):
                q = p[k]; z = (q[0] + r.randrange(34, 66), q[1] + s * r.randrange(-6, 26)); d.line((q, z), fill=(108, 142, 62), width=2); e.line((q, z), fill=92, width=5)
    d.polygon(((0, h / 2 - 15), (w, h / 2 - 2), (w, h / 2 + 2), (0, h / 2 + 15)), fill=(158, 178, 112)); e.polygon(((0, h / 2 - 22), (w, h / 2 - 3), (w, h / 2 + 3), (0, h / 2 + 22)), fill=20)
    im.filter(ImageFilter.GaussianBlur(1.6)).save(OUT + '/leaf.png'); b.filter(ImageFilter.GaussianBlur(7)).save(OUT + '/leaf_bump.png')
leaf_tex()
def decals():
    im = Image.new('RGBA', (1200, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((600, 150), 'TRUUNA', font=font(230), fill=(24, 26, 30, 255), anchor='mm'); im.save(OUT + '/truuna.png')
    im = Image.new('RGB', (600, 560), (240, 178, 12)); d = ImageDraw.Draw(im); k = (18, 18, 18); d.polygon(((300, 40), (560, 480), (40, 480)), outline=k, width=30); d.ellipse((262, 288, 338, 364), fill=k)
    for i in range(16):
        a = i * math.pi / 8; r = 118 if i % 2 == 0 else 84; d.line((300 + 48 * math.cos(a), 326 + 48 * math.sin(a), 300 + r * math.cos(a), 326 + r * math.sin(a)), fill=k, width=9)
    im.save(OUT + '/laser_label.png')
    w, h, n, m = 1500, 1620, 6, 6; im = Image.new('RGB', (w, h), (206, 208, 212)); d = ImageDraw.Draw(im); c, r = w / n, h / m
    for i in range(n):
        for j in range(m):
            x, y = i * c + 7, j * r + 7; e = 26; d.polygon(((x + e, y), (x + c - 14 - e, y), (x + c - 14, y + e), (x + c - 14, y + r - 14 - e), (x + c - 14 - e, y + r - 14), (x + e, y + r - 14), (x, y + r - 14 - e), (x, y + e)), fill=(12, 20, 44) if (i * 7 + j * 3) % 4 else (15, 25, 52))
            for q in range(1, 22): d.line((x, y + q * (r - 14) / 22, x + c - 14, y + q * (r - 14) / 22), fill=(38, 48, 78), width=1)
            for q in (1, 2, 3): d.line((x + q * (c - 14) / 4, y, x + q * (c - 14) / 4, y + r - 14), fill=(168, 172, 180), width=4)
    im.save(OUT + '/solar.png')
decals()
