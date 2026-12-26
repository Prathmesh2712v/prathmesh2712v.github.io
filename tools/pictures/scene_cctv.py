"""Six small shots of three simulated security cameras: a person holding a coffee."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
def paper_cup(arm, side='R'):
    b = lambda n, tail=False: bone_at(arm, f'Bip01 {side} {n}', tail); c = (b('Finger1', True) + b('Finger2', True) + b('Finger0', True) + b('Finger21') * .5) / 3.5; r = empty('cup', c - Vector((0, 0, .058)))
    lathe('paper', [(0, 0), (.029, 0), (.041, .108), (.0385, .108), (0, .10)], mat('paper', (.80, .79, .76), .6), 32, parent=r); lathe('sleeve', [(.0325, .028), (.0385, .080), (.0378, .080), (.0318, .028)], mat('sleeve', (.62, .10, .03), .7), 32, parent=r); lathe('lid', [(.0425, .106), (.0425, .113), (.036, .121), (0, .121)], mat('lid', (.03, .028, .026), .4), 32, parent=r)
def door(x, y, rot, m, w=.92, h=2.1):
    r = empty('door', (x, y, 0), (0, 0, rad(rot))); rbox('door_leaf', (w, .045, h), .002, .001, m, parent=r); fr = mat('door_frame', (.10, .10, .105), .5)
    for s in (-1, 1): rbox('jamb', (.06, .09, h + .06), .002, .001, fr, (s * (w / 2 + .03), 0, 0), parent=r)
    rbox('head', (w + .12, .09, .06), .002, .001, fr, (0, 0, h), parent=r); cyl('knob', .011, .12, mat('steel', (.6, .6, .6), .3, 1), .002, parent=r, loc=(w / 2 - .1, -.05, 1.02), rot=(0, rad(-90), 0)); return r
def room(kind):
    if kind == 1:    # coffee corner
        metric_uv(rbox('floor', (9, 9, .05), .001, 0, pbr('fl', 'laminate_floor_02', 2.0), (0, 0, -.05))); metric_uv(rbox('wall', (9, .1, 3), .001, 0, pbr('tiles', 'long_white_tiles', 1.6, bright=.75), (0, 1.55, 0))); rbox('wall2', (.1, 9, 3), .001, 0, mat('w2', (.40, .36, .31), .9), (-2.5, 0, 0)); rbox('wall3', (.1, 9, 3), .001, 0, mat('w3', (.40, .36, .31), .9), (3.3, 0, 0))
        asset('CoffeeCart_01', None, (.35, 1.0, 0), (0, 0, 0)); asset('potted_plant_01', None, (-1.75, 1.0, 0), (0, 0, 0), 1.0); asset('round_wooden_table_02', None, (2.0, -.55, 0), (0, 0, 0)); asset('dining_chair_02', None, (2.55, -.3, 0), (0, 0, rad(70)))
        area((0, -.6, 2.95), (0, 0, 0), (3, .5), 95, 3900); bulb((1.4, .9, 2.2), 14, 2800, .08); return (-1.5, -2.45, 2.62), (.16, .40, 1.16), 44
    if kind == 2:    # entrance with a glass door
        metric_uv(rbox('floor', (12, 12, .05), .001, 0, pbr('fl', 'terrazzo_tiles', 2.4, rough=.6), (0, 0, -.05))); w = mat('w', (.52, .50, .47), .9)
        for x, l in ((-3.2, 3.6), (3.35, 3.9)): rbox('wall', (l, .12, 3), .001, 0, w, (x, 2.4, 0))
        rbox('wall_top', (3, .12, .8), .001, 0, w, (0, 2.4, 2.3)); fr = mat('alu', (.06, .06, .065), .4, .7)
        for x in (-1.4, 0, 1.4): rbox('post', (.07, .08, 2.3), .002, .001, fr, (x, 2.4, 0))
        for x in (-.72, .72): rbox('pane', (1.36, .012, 2.24), .001, 0, glass('pane', rough=.02), (x, 2.4, .02)); cyl('pull', .014, 1.0, mat('steel', (.6, .6, .6), .3, 1), .002, loc=(x * .22, 2.33, .6))
        rbox('side', (.12, 12, 3), .001, 0, w, (-3.9, 0, 0)); plane('outside', 9, 5, mat('day', (0, 0, 0), 1, emit=(.75, .88, 1), estr=2.6), (0, 6, 1.6), (rad(90), 0, 0)); metric_uv(rbox('mat', (1.9, 1.1, .012), .01, .003, mat('carpet', (.05, .05, .055), .95, bump=1, bump_scale=900, bump_dist=.002), (0, 1.65, 0))); asset('mid_century_lounge_chair', None, (2.15, 1.35, 0), (0, 0, rad(-28))); asset('potted_plant_02', None, (-1.95, 1.85, 0), (0, 0, 0), 1.25); asset('potted_plant_01', None, (3.1, 1.9, 0), (0, 0, 0), 1.0)
        area((0, 2.2, 1.3), (0, 0, .4), (2.6, 2.1), 120, 6600); area((0, -.6, 2.95), (0, .3, 0), (4, .6), 80, 4300); return (2.0, -2.35, 2.62), (.02, .92, 1.14), 44
    metric_uv(rbox('floor', (4, 16, .05), .001, 0, pbr('fl', 'smooth_concrete_floor', 2.4, rough=.55, bright=1.2), (0, 3, -.05))); w = mat('w', (.50, .51, .50), .9)   # corridor
    for s in (-1, 1): rbox('wall', (.1, 16, 2.8), .001, 0, w, (s * 1.35, 3, 0)); rbox('stripe', (.012, 16, .11), .001, 0, mat('stripe', (.55, .16, .05), .5), (s * 1.295, 3, 1.0)); rbox('skirt', (.014, 16, .1), .001, 0, mat('skirt', (.06, .06, .065), .5), (s * 1.293, 3, 0))
    rbox('end', (3, .1, 2.8), .001, 0, w, (0, 8.4, 0)); rbox('ceiling', (3, 16, .05), .001, 0, mat('c', (.7, .7, .7), .95), (0, 3, 2.8)); dm = mat('dm', (.20, .115, .06), .5, bump=.2, bump_scale=60)
    for x, y, r in ((-1.29, 1.6, 90), (-1.29, 4.6, 90), (1.29, 2.7, -90), (1.29, 6.0, -90)): door(x, y, r, dm)
    door(0, 8.32, 0, mat('dg', (.12, .16, .19), .5)); asset('fire_alarm', None, (1.29, 1.35, 1.45), (0, 0, rad(-90)), 1.6)
    for y in (.2, 2.6, 5.0, 7.4): rbox('tube', (.16, 1.25, .035), .01, .004, mat('tube', (1, 1, 1), .5, emit=(1, .98, .93), estr=7), (0, y, 2.755)); area((0, y, 2.74), (0, y, 0), (.2, 1.2), 26, 4400)
    return (1.0, -2.1, 2.45), (-.05, 1.10, 1.16), 40
SHOTS = [(2, 'Female_Adult_05', 'f_drink_idle', 40, (.05, .85), 8), (1, 'Male_Adult_07', 'm_drink_idle', 30, (.30, .32), -18), (3, 'Male_Adult_17', 'm_drink_idle', 60, (-.12, 1.15), 4), (2, 'Male_Adult_08', 'm_drink_idle', 80, (.35, 1.0), 24), (1, 'Female_Adult_11', 'f_drink_idle', 20, (.10, .20), -30), (3, 'Male_Adult_11', 'm_drink_idle', 15, (.15, .9), 14)]
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; only = [int(a) for a in args if a.isdigit()] or range(6)
for i in only:
    kind, who, pose, frame, (x, y), rot = SHOTS[i]; start(); import common; common._seen.clear(); import people; people._pose.clear(); world(None, .25, colour=(.5, .52, .56)); loc, tgt, lens = room(kind); r, a = person(who, pose, frame, (x, y, 0), rot); paper_cup(a)
    camera(loc, (x + tgt[0] * .5, y + .1, tgt[2]), lens, 0); render(f'cam{i}', (680, 370), 48, scale=None if 'preview' not in args else 70, noise=.04, look='AgX - Base Contrast')
