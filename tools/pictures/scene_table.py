import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from people import *
from devices import *
import scene_cafe as C
# The laptop stands on the cafe counter; the guests' tables are behind it, out of focus.
start(); world('comfy_cafe', .30, 40); FL = -1.0
metric_uv(rbox('floor', (12, 12, .05), .001, 0, pbr('floor', 'terrazzo_tiles', 2.2, rough=.8, sat=.7, bright=.8), (0, 4, FL - .05))); wal = mat('wall', (.33, .27, .22), .9, bump=.2, bump_scale=200, bump_dist=.0008); rbox('wall_n', (12, .1, 3.1), .001, 0, wal, (0, 6.4, FL)); rbox('wall_r', (.1, 12, 3.1), .001, 0, wal, (3.9, 2, FL))
wood = pbr('bench_wood', 'black_walnut_veneer_01', 1.0, rough=.9); metric_uv(rbox('bench', (5.6, .5, .05), .01, .004, wood, (0, 6.05, FL + .42))); rbox('bench_back', (5.6, .09, .46), .03, .02, mat('leather', (.16, .055, .028), .5, bump=.4, bump_scale=300, bump_dist=.0006), (0, 6.28, FL + .52))
window((-1.95, 6.36, .55), (1.9, 1.7), 120, 6200, 3.4, panes=(3, 2)); asset('standing_chalkboard_01', None, (2.95, 5.3, FL), (0, 0, rad(-25))) if False else None
def tbl(x, y, seats, guests=()):
    asset('round_wooden_table_02', None, (x, y, FL), (0, 0, x), 1.05)
    for g in seats: cx, cy, f = C.around(x, y, g, .64); asset('dining_chair_02', None, (cx, cy, FL), (0, 0, rad(f)))
    for who, g, pose, fr in guests: C.sit(who, x, y, g, .60, pose, fr, FL)
tbl(-.95, 3.2, (95, 270), (('Female_Adult_05', 270, 'f_sit_table_breathe_01', 30), ('Male_Adult_11', 95, 'm_sit_table_breathe_01', 20))); tbl(.95, 3.0, (90, 268, 180)); tbl(1.75, 4.8, (85, 275), (('Male_Adult_17', 85, 'm_sit_table_breathe_01', 50), ('Female_Adult_11', 275, 'f_sit_table_breathe_01', 60))); tbl(-2.2, 4.9, (90, 270))
Z = FL + .785
for x, y in ((-.95, 3.2), (1.75, 4.8)): C.cup((x + .14, y - .08, Z)); C.cup((x - .16, y + .06, Z)); C.plate((x, y + .1, Z), .10, 'croissant', 1)
C.plate((.95, 3.0, Z), .10, 'cake', 1); C.cup((1.12, 2.92, Z))
for x, y in ((-.95, 3.2), (.95, 3.0), (1.75, 4.8), (-2.2, 4.9)): asset('hanging_industrial_lamp', None, (x, y, FL + 3.05), (0, 0, x), .9); bulb((x, y, FL + 1.86), 30, 2700, .05); lathe('globe', [(0, -.035), (.028, -.02), (.035, 0), (.028, .02), (0, .035)], mat('globe', (1, 1, 1), .5, emit=(1, .70, .38), estr=26), 24, (x, y, FL + 1.86), smooth=1)
for x in (-3.0, -1.55, -.15, 1.25, 2.65, 3.6): lathe('sconce', [(0, -.075), (.05, -.055), (.075, 0), (.05, .055), (0, .075)], mat('sconce', (1, 1, 1), .5, emit=(1, .66, .33), estr=11), 28, (x, 6.22, .47), smooth=1); bulb((x, 6.12, .47), 7, 2700, .07)
metric_uv(rbox('counter', (3.2, .72, .045), .010, .004, pbr('cw', 'american_walnut_veneer', 1.5, rough=.9, coat=.25, coat_rough=.2, bright=1.1), (0, .13, -.045)))
laptop('screen_table.png', 103, 'silver', 1.5, loc=(-.03, .02, 0), rot=5)

C.cup((.232, .055, 0), True, (.74, .72, .68)); lathe('foam', [(0, .0605), (.022, .0605), (.0315, .0585)], mat('foam', (.62, .40, .22), .5), 48, (.232, .055, 0)); C.plate((.300, .24, 0), .085, 'croissant', .5); asset('potted_plant_04', None, (-.40, .36, 0), (0, 0, 1), .9)
area((-1.3, -.5, .9), (0, .15, .05), (.9, 1.0), 20, 5600, 'window_left'); area((1.1, .1, .95), (.25, .1, .0), .3, 6, 3000, 'lamp_right')
camera((-.115, -.625, .222), (.018, .12, .112), 53, 5.6, focus=(-.02, .12, .12))
render('table', (1600, 1040), 60, noise=.03)
