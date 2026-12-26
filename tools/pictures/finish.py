"""Finished renders to website pictures: a soft vignette, light sharpening, three widths. usage: python3 finish.py <render folder> <target folder> name…"""
import sys, os
from PIL import Image, ImageChops, ImageFilter
src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3:]
def vignette(im, amount=.16):
    w, h = im.size; m = Image.radial_gradient('L').resize((w, h), Image.BICUBIC).point(lambda v: int(255 - 255 * amount * (max(0, v - 90) / 165) ** 2)); return ImageChops.multiply(im, Image.merge('RGB', (m, m, m)))
for n in names:
    im = vignette(Image.open(f'{src}/{n}.png').convert('RGB')); sizes = []
    for w, sharp, q, limit in ((1600, 40, 87, 240), (1280, 60, 88, 180), (640, 75, 86, 70)):     # limit in KB: soil and leaves need more bytes than a desk
        a = im if im.width == w else im.resize((w, round(w * 13 / 20)), Image.LANCZOS); a = a.filter(ImageFilter.UnsharpMask(.8, sharp, 2)); f = f'{dst}/{n}-{w}.webp'; a.save(f, 'WEBP', quality=q, method=6)
        while os.path.getsize(f) > limit * 1024 and q > 74: q -= 3; a.save(f, 'WEBP', quality=q, method=6)
        sizes.append(f'{w}: {os.path.getsize(f) / 1024:.0f} KB (quality {q})')
    print(n, ', '.join(sizes))
