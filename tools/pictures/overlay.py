"""Turns the plant map into the coloured overlay: a tint on every plant and a bright line around it."""
import sys; from PIL import Image, ImageFilter, ImageChops
src, dst = sys.argv[1:3]; i = Image.open(src).convert('L'); out = Image.new('RGBA', i.size, (0, 0, 0, 0))
for lo, hi, c in ((90, 165, (62, 207, 142)), (200, 255, (255, 90, 69))):
    m = i.point(lambda v: 255 if lo <= v <= hi else 0).filter(ImageFilter.MedianFilter(5)); e = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(5)), m.filter(ImageFilter.MinFilter(3))).filter(ImageFilter.GaussianBlur(.7))
    out.paste(Image.new('RGBA', i.size, c + (255,)), (0, 0), ImageChops.lighter(m.point(lambda v: int(v * (.26 if c[0] < 100 else .40))), e.point(lambda v: int(v * .95))))
out.save(dst)
