"""The small audit photo that the attendance terminal shows after a punch: an invented 3D worker."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
start(); world('machine_shop_02', .5, 200)
r, a = person('Construction_Male_03', 'm_idle_neutral_01', 10); h = bone_at(a, 'Bip01 Head')
rbox('wall', (8, .1, 4), .001, 0, mat('w', (.20, .25, .27), .9), (0, 3.2, 0)); rbox('stripe', (8, .02, .5), .001, 0, mat('s', (.42, .40, .34), .8), (0, 3.14, 1.75)); asset('steel_frame_shelves_01', None, (.9, 2.6, 0))
area((-.9, -1.3, 2.1), h, .9, 34, 5600); area((1.2, -.8, 1.7), h, .5, 9, 4300); area((.7, 1.4, 2.4), h, .4, 26, 4200)
camera((h.x + .02, h.y - 1.12, h.z + .05), (h.x, h.y, h.z + .045), 74, 2.8, focus=(h.x, h.y - .09, h.z)); render('worker', (520, 520), 56, noise=.04)
