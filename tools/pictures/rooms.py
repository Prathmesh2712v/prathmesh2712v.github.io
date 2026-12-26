"""Rooms around the desks. The desk top is at height 0, the floor 74 cm below."""
from common import *
FLOOR = -.74
BOOKS = lambda lo, hi: (lambda n: (lambda i: i is not None and lo <= i < hi)(int(n.rsplit('cover', 1)[1].split('.')[0]) if 'cover' in n else None))
def books(lo, hi, loc, rot=0, scale=1):
    """A run of upright books, starting at `loc`."""
    a = asset('decorative_book_set_01', BOOKS(lo, hi), (0, 0, 0), (0, 0, 0), scale, centre=False); xs = [o.location.x for o in a.children[0].children]; a.children[0].location.x = -min(xs); a.location = loc; a.rotation_euler = (0, 0, rad(rot)); return a
def shell(back=2.5, left=-2.1, right=2.6, wall=None, floor=None, height=2.9, front=-2.6):
    w = wall or mat('wall', (.46, .43, .40), .92, bump=.25, bump_scale=260, bump_dist=.0008); f = floor or pbr('floor', 'laminate_floor_02', 2.0, rough=1)
    metric_uv(rbox('wall_back', (right - left + .4, .1, height), .001, 0, w, (( left + right) / 2, back + .05, FLOOR))); metric_uv(rbox('floor', (right - left + .4, back - front, .05), .001, 0, f, ((left + right) / 2, (back + front) / 2, FLOOR - .05)))
    rbox('skirting', (right - left, .015, .09), .002, .001, mat('trim', (.62, .60, .57), .5), ((left + right) / 2, back - .008, FLOOR)); return w
def desk(m, size=(1.7, .8), loc=(0, .1), thick=.032): return metric_uv(rbox('desk', (*size, thick), .012, .0035, m, (loc[0], loc[1], -thick)))
def shelf(loc=(.9, 2.05), rot=0, plants=True):
    r = asset('steel_frame_shelves_03', None, (loc[0], loc[1], FLOOR), (0, 0, rad(rot))); z = lambda h: FLOOR + h; x, y = loc
    for h, lo, hi, dx in ((1.23, 0, 24, -1.0), (1.00, 24, 48, .12), (1.62, 48, 70, .15), (.42, 70, 90, .2)): books(lo, hi, (x + dx, y - .05, z(h)))
    return r
def window(loc, size=(1.1, 1.5), power=60, temp=6000, glow=5, sky=(.62, .78, 1.0), rot=0, panes=(2, 2), wall=.09):
    """Window in the back wall: bright sky, frame, and the light that comes in."""
    w, h = size; r = empty('window', loc, (0, 0, rad(rot))); fr = mat('frame', (.66, .64, .60), .45); g = mat('sky', (0, 0, 0), 1, emit=sky, estr=glow)
    plane('sky', w, h, g, (0, .03, 0), (rad(90), 0, 0), r)
    for x in range(panes[0] + 1): rbox('bar', (.045, .06, h + .05), .003, .001, fr, ((x / panes[0] - .5) * w, 0, -h / 2 - .025), parent=r)
    for z in range(panes[1] + 1): rbox('bar', (w + .05, .06, .045), .003, .001, fr, (0, 0, (z / panes[1] - .5) * h - .0225), parent=r)
    rbox('sill', (w + .18, .18, .03), .004, .002, fr, (0, -.05, -h / 2 - .05), parent=r)
    l = area((0, 0, 0), (0, -1, -.25), (w * .95, h * .95), power, temp, 'window_light', 170); l.parent = r; l.location = (0, -.07, 0); return r
def table_lamp(loc, power=6, scale=1, temp=2700, glow=3.2, shade=(1, .72, .42)):
    r = empty('lamp', loc); r.scale = (scale,) * 3; cer = mat('lamp_base', (.10, .095, .09), .35, coat=.3); lathe('lamp_body', [(0, 0), (.052, 0), (.055, .006), (.03, .02), (.05, .07), (.062, .12), (.045, .18), (.012, .205), (.008, .27), (0, .27)], cer, 48, parent=r, smooth=1)
    sh = mat('shade', (.8, .7, .55), .9, emit=shade, estr=glow); lathe('lamp_shade', [(.125, .245), (.085, .43), (.083, .43), (.123, .245)], sh, 64, parent=r); bulb((0, 0, .34), power, temp, .05, parent=r); return r
def cabinet(loc=(.55, 2.2), rot=0): return asset('modern_wooden_cabinet', None, (loc[0], loc[1], FLOOR), (0, 0, rad(rot)))
TOP = FLOOR + .68     # top of that cabinet
