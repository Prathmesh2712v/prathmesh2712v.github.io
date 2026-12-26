import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from devices import *
start(); world('brown_photostudio_02', .14, 150)
shell(back=.80, wall=mat('wall', (.115, .150, .150), .9, bump=.3, bump_scale=240, bump_dist=.0008)); desk(pbr('wood', 'oak_veneer_01', 1.4, rough=.95, coat=.08, coat_rough=.3, bright=.88), (2.0, .92), (0, .18))
laptop('screen_vision.png', 103, 'silver', 1.55, loc=(-.050, .02, 0), rot=-4)
b = pi((.196, -.002, 0), -24); blk = mat('cable', (.012, .012, .013), .5); grey = mat('cable_g', (.30, .31, .32), .5)
plug(b, -31.6, -40, 6.0, blk); tube('usb_c', [(-31.6 * MM, -50 * MM, 8.6 * MM), (-31.6 * MM, -66 * MM, 8 * MM), (-26 * MM, -92 * MM, 3 * MM), (20 * MM, -104 * MM, 2.2 * MM), (90 * MM, -96 * MM, 2.2 * MM), (190 * MM, -60 * MM, 2.2 * MM), (330 * MM, 20 * MM, 2.2 * MM)], 2.0 * MM, blk, b)
plug(b, 57, -22.8, 8.6, grey, 24, 11.5, 7.6, 90); tube('lan', [(69 * MM, -22.8 * MM, 12 * MM), (90 * MM, -22 * MM, 11 * MM), (118 * MM, 0, 4 * MM), (128 * MM, 70 * MM, 3 * MM), (100 * MM, 190 * MM, 3 * MM), (60 * MM, 330 * MM, 3 * MM), (20 * MM, 420 * MM, 3 * MM)], 2.7 * MM, grey, b)
c = asset('security_camera_01', None, (.262, .555, .098), (0, 0, rad(-20)), .80); tube('cam_cable', [(.330, .775, .115), (.345, .745, .085), (.352, .765, .04), (.350, .768, .010), (.372, .745, .004), (.43, .70, .004), (.58, .66, .004), (.80, .68, .004), (1.1, .70, .004)], .0028, blk)
rbox('plate', (.10, .014, .12), .006, .002, mat('pl', (.52, .52, .50), .5), (.335, .793, .062)); asset('potted_plant_04', None, (-.40, .40, 0), (0, 0, .6), .95); mug((-.315, .10, 0), 200, (.055, .075, .085)); notebook(loc=(-.345, -.115, 0), rot=20, col=(.035, .06, .065))
area((-1.5, -.4, 1.0), (0, .15, .05), (1.0, 1.2), 26, 6200, 'window_left'); area((1.1, .1, .95), (.25, .3, .1), .35, 6, 3300, 'lamp_right'); area((.05, .2, 1.4), (.05, .8, .35), (1.2, .2), 5, 4300, 'wall_wash')
camera((.105, -.635, .225), (.030, .12, .110), 53, 8, focus=(-.02, .12, .12))
render('vision', (1600, 1040), 60, noise=.03)
