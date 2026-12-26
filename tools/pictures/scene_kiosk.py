import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
# The wall stands along the X axis and faces -Y; the hall opens up on the right, behind the camera's view past the wall end.
start(); world('machine_shop_02', .22, 200); FL = -1.32      # terminal centre is at height 0
def hall():
    metric_uv(rbox('hall_floor', (16, 22, .05), .001, 0, pbr('fl', 'concrete_floor_worn_001', 2.6, rough=.8), (5, 8, FL - .05))); far = pbr('far', 'plastered_wall', 2.4, bright=.8); metric_uv(rbox('far_wall', (16, .2, 6), .001, 0, far, (5, 13, FL)))
    rbox('band', (16, .02, 1.3), .001, 0, mat('band', (.05, .13, .16), .6), (5, 12.88, FL))
    for i, (x, y) in enumerate(((1.7, 6.6), (3.4, 9.4), (4.9, 7.2))): asset(('drill_press_01', 'tool_cart', 'industrial_storage_cart')[i], None, (x, y, FL + (.0 if i else .75)), (0, 0, i * .7 - .4)); 
    metric_uv(rbox('bench', (1.7, .75, .06), .004, .002, pbr('bw', 'wood_table_001', 1.2), (1.9, 6.6, FL + .69)))
    for x in (1.15, 2.65):
        for y in (6.3, 6.9): rbox('leg', (.06, .06, .69), .002, .001, mat('leg', (.06, .09, .10), .5, .3), (x, y, FL))
    asset('steel_frame_shelves_01', None, (3.0, 11.6, FL), (0, 0, 0), 1.1); asset('steel_frame_shelves_01', None, (4.4, 11.6, FL), (0, 0, 0), 1.1); asset('hand_truck', None, (1.0, 9.8, FL), (0, 0, .5)); asset('metal_tool_chest', None, (2.35, 6.65, FL + .75), (0, 0, .2))
    for k, (x, z) in enumerate(((2.75, .3), (3.2, .3), (4.1, .3), (4.6, 1.0), (2.9, 1.0))): asset('cardboard_box_01', None, (x, 11.6, FL + z), (0, 0, k), .8)
    for y in (4.5, 7.5, 10.5):
        for x in (1.2, 3.8): rbox('lampbox', (.28, 1.5, .06), .02, .004, mat('tube', (1, 1, 1), .5, emit=(.92, .97, 1), estr=9), (x, y, FL + 4.3)); area((x, y, FL + 4.25), (x, y, 0), (.3, 1.5), 120, 5600)
hall(); r, a = person('Construction_Male_05', 'm_walk_neutral', 14, (.86, 4.7, FL), 62)
wall = mat('paint', (.50, .52, .50), .55, bump=.35, bump_scale=130, bump_dist=.0012, smudge=.12, smudge_scale=6); low = mat('paint_low', (.035, .105, .125), .42, bump=.35, bump_scale=130, bump_dist=.0012, smudge=.14, smudge_scale=7); E = .236      # right end of the wall
rbox('wall_up', (4, .22, 2.4), .004, .002, wall, (E - 2, .11, -.135)); rbox('wall_low', (4, .222, 1.2), .004, .002, low, (E - 2, .11, -.135 - 1.2)); rbox('line', (4, .2235, .022), .001, 0, mat('line', (.42, .16, .03), .5), (E - 2, .11, -.141))
# terminal: folded steel case with a 16 inch style front glass and a card field under the screen
case = mat('case', (.028, .030, .034), .46, .2, bump=.55, bump_scale=1500, bump_dist=.00025, smudge=.12, smudge_scale=8); W, H, D = .386, .302, .050; k = empty('kiosk', (0, 0, 0))
rbox('box', (W, H, D), .016, .004, case, (0, 0, 0), (rad(90), 0, 0), k, seg=10, bseg=4); rbox('glass_front', (W - .016, H - .016, .0022), .011, .0008, mat('front', (.004, .004, .005), .07, smudge=.09, smudge_scale=9), (0, -D, 0), (rad(90), 0, 0), k, seg=10)
SW, SH = .3466, .2166; SZ = .0125; plane('screen', SW, SH, picture('screen', 'screen_kiosk.png', .1, 1.35, smudge=.12, smudge_scale=12), (0, -D - .00235, SZ), (rad(90), 0, 0), k); TOPZ = .1325
cyl('cam_ring', .0085, .0020, mat('ring', (.03, .03, .032), .3, .8), .0006, parent=k, loc=(0, -D - .0016, TOPZ), rot=(rad(90), 0, 0)); cyl('cam_lens', .0056, .0012, mat('lens', (.003, .003, .012), .02, coat=1, coat_rough=.02), .0005, parent=k, loc=(0, -D - .0034, TOPZ), rot=(rad(90), 0, 0))
cyl('led', .0026, .001, mat('led', (.02, .3, .15), .3, emit=(.05, 1, .30), estr=2.6), .0004, parent=k, loc=(.026, -D - .002, TOPZ), rot=(rad(90), 0, 0))
plane('print_pad', .222, .0385, picture('pad_print', 'pad.png', .3, alpha=True), (0, -D - .00245, -.1195), (rad(90), 0, 0), k)
for x in (-W / 2 + .035, W / 2 - .035):
    for i in range(6): rbox('vent', (.0024, .02, .004), .0012, 0, mat('dark', (.001, .001, .001), 1), (x + (i - 2.5) * .006, -.02, H / 2 - .003), parent=k)
# conduit, junction box and a printed notice
gal = mat('conduit', (.42, .43, .44), .42, .85, bump=.3, bump_scale=300, bump_dist=.0004, smudge=.15, smudge_scale=14); cyl('conduit', .0105, 1.4, gal, 0, loc=(.110, -.014, .172)); cyl('gland', .0165, .026, mat('gland', (.02, .02, .022), .5), .003, loc=(.110, -.022, .150))
for z in (.215, .62): rbox('clip', (.052, .018, .003), .002, .0005, gal, (.110, -.0045, z), (rad(0), 0, 0)); tube('clip_u', [(.099, 0, z), (.099, -.026, z), (.121, -.026, z), (.121, 0, z)], .0022, gal, smooth=False)
s = empty('sign', (-.318, -.0035, .055)); rbox('sign_board', (.178, .235, .003), .004, .0006, mat('board', (.66, .65, .61), .5), (0, .0008, 0), (rad(90), 0, 0), s); plane('sign_print', .172, .229, picture('sign', 'sign.png', .45), (0, -.0024, 0), (rad(90), 0, 0), s)
for x in (-.079, .079):
    for z in (-.107, .107): cyl('screw', .0034, .0014, mat('zinc', (.5, .5, .5), .35, 1), .0005, parent=s, loc=(x, -.0024, z), rot=(rad(90), 0, 0))
area((-.9, -1.5, 1.25), (0, 0, 0), (.7, .9), 20, 5200, 'key'); area((.9, -.9, .6), (.1, 0, -.1), .25, 3, 3600, 'side'); area((.0, -.35, 1.5), (0, 0, 0), (1.3, .15), 8, 5000, 'top')
camera((.20, -.99, .045), (.028, .0, .004), 50, 5, focus=(0, -.052, .01))
render('kiosk', (1600, 1040), 60, noise=.03)
