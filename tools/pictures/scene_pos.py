import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
import scene_items as SI
def clone(root, loc, rot=0):
    """Another copy of an object made of several parts, sharing their shapes."""
    c = empty(root.name, loc, (0, 0, rot)); c.scale = root.scale
    for o in root.children: n = o.copy(); link(n); n.parent = c; n.matrix_parent_inverse = o.matrix_parent_inverse
    return c
def printer(loc, rot=0):
    r = empty('printer', loc, (0, 0, rad(rot))); blk = mat('pr', (.020, .020, .022), .45, bump=.35, bump_scale=1500, bump_dist=.0002, smudge=.12); W, D, H = .130, .165, .098
    b = rbox('pr_body', (W, D, H), .012, .005, blk, parent=r, seg=8); s = rbox('c_slot', (.086, .010, .05), .001, 0, parent=r, loc=(0, -.018, H - .03), sharp=0); g = rbox('c_seam', (W + .02, .0016, .05), .0002, 0, parent=r, loc=(0, -.030, H - .034), sharp=0); cut(b, s, g)
    rbox('pr_button', (.016, .010, .002), .003, .0008, mat('btn', (.05, .05, .055), .4), (.042, -.055, H), parent=r); cyl('pr_led', .0018, .001, mat('pl', (.1, .3, 1), .3, emit=(.15, .45, 1), estr=6), parent=r, loc=(-.045, -.055, H)); rbox('pr_feet', (W - .02, D - .02, .003), .01, 0, mat('ft', (.01, .01, .01), .8), (0, 0, -.002), parent=r)
    # the paper leaves the slot, rises and bends towards the front
    n, L, w = 60, .116, .0745; vs, fs = [], []; y, z, a = -.018, H - .006, math.pi / 2 - .10; pts = [(y, z)]
    for i in range(n): a += .0015 + .040 * (i / n) ** 3; y += math.cos(a) * L / n; z += math.sin(a) * L / n; pts.append((y, z))
    for i, (y, z) in enumerate(pts):
        for k in range(9): u = k / 8 - .5; vs.append((u * w, y - .0035 * (1 - (2 * u) ** 2) * (i / n), z))
    for i in range(n):
        for k in range(8): fs.append((i * 9 + k, i * 9 + k + 1, (i + 1) * 9 + k + 1, (i + 1) * 9 + k))
    me = bpy.data.meshes.new('receipt'); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name='UVMap')
    for l in me.loops: i, k = divmod(l.vertex_index, 9); u.data[l.index].uv = (k / 8, i / n)
    m = picture('receipt', 'screen_receipt.png', .75); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .2; obj('receipt', me, m, parent=r, sharp=0); return r
def card_pad(loc, rot=0):
    r = empty('cardpad', loc, (0, 0, rad(rot))); blk = mat('cp', (.018, .019, .021), .42, bump=.35, bump_scale=1500, bump_dist=.0002, smudge=.1); rbox('cp_body', (.112, .078, .013), .012, .0035, blk, parent=r, seg=8)
    c = empty('card', (-.012, .012, .0136), (0, 0, rad(11)), r); rbox('card', (.0856, .054, .0009), .0032, .0002, mat('cardw', (.72, .20, .055), .28, coat=.5, coat_rough=.1), parent=c); plane('card_face', .0856 - .004, .054 - .004, picture('cardp', 'card.png', .28, coat=.5, coat_rough=.1), (0, 0, .00095), parent=c); return r
def fridge(loc, w=.95, h=1.95, d=.6):
    r = empty('fridge', loc); f = mat('fr', (.035, .037, .042), .4, .3); inn = mat('fi', (.62, .64, .66), .5)
    rbox('f_back', (w, .03, h), .004, 0, inn, (0, d / 2, 0), parent=r); rbox('f_top', (w, d, .22), .01, .003, f, (0, 0, h - .1), parent=r); rbox('f_low', (w, d, .22), .01, .003, f, (0, 0, 0), parent=r)
    for s in (-1, 1): rbox('f_side', (.045, d, h), .006, .002, f, (s * w / 2, 0, 0), parent=r)
    strip = mat('fl', (1, 1, 1), 1, emit=(.86, .94, 1), estr=9)
    for s in (-1, 1): rbox('f_light', (.012, .02, h - .5), .002, 0, strip, (s * (w / 2 - .04), -d / 2 + .06, .24), parent=r)
    b0 = SI.bottle(0, 0, .235, .038); b1 = SI.bottle(0, 0, .235, .038, cap=(.55, .05, .03)); [setattr(o, 'hide_render', True) for b in (b0, b1) for o in b.children]
    for k in range(5):
        z = .26 + k * .31; rbox('f_shelf', (w - .08, d - .1, .008), .002, 0, mat('fs', (.5, .52, .54), .3, .8), (0, .02, z), parent=r)
        for i in range(9):
            if random.random() < .06: continue
            c = clone(b0 if k % 2 == 0 else b1, (-w / 2 + .11 + i * .091, -.10 + random.uniform(-.01, .01), z + .008), random.uniform(0, 6)); c.parent = r
            for o in c.children: o.hide_render = False
    rbox('f_door', (w - .06, .012, h - .46), .002, 0, glass('door', (.95, .98, 1), .01), (0, -d / 2, .23), parent=r); area((loc[0], loc[1] - d / 2 - .1, loc[2] + 1.0), (loc[0], loc[1] - 2, loc[2] + .7), (w, 1.4), 9, 6800, 'fridge_glow'); return r
start(); world('comfy_cafe', .22, 60); FL = -.92
metric_uv(rbox('wall', (7, .1, 3), .001, 0, pbr('tiles', 'long_white_tiles', 1.3, bright=.62, rough=.8), (0, 2.35, FL))); metric_uv(rbox('floor', (7, 6, .05), .001, 0, pbr('fl', 'terrazzo_tiles', 2.4, bright=.7), (0, .4, FL - .05)))
fridge((-.72, 1.98, FL)); asset('wooden_display_shelves_01', None, (.78, 2.12, FL), (0, 0, 0), 1.18)
gold = mat('ghee2', (.80, .42, .05), .3)
white, lid = mat('w', (.7, .69, .64), .3), mat('jl', (.5, .33, .1), .3, 1)
for row, z in enumerate((.488, .932, 1.375)):     # tops of the three boards
    for part in (-1, 0, 1):
        for i in range(3):
            big = (row + part) % 2; r, h = (.052, .150) if big else (.045, .120); x, y = .78 + part * .40 + (i - 1) * (.122 if big else .108), 2.06 + .012 * ((i * 7 + row) % 3); m = white if (i + row + part) % 3 == 0 else gold
            cyl('jar', r, h, m, .006, loc=(x, y, FL + z)); cyl('jl', r - .001, .022, lid, .003, loc=(x, y, FL + z + h))
asset('metal_jug', None, (1.02, 2.10, FL + 1.85), (0, 0, 1), 1.1); asset('brass_pot_01', None, (.52, 2.10, FL + 1.85), (0, 0, 0), .9)
metric_uv(rbox('counter', (2.6, .86, .04), .006, .003, pbr('granite', 'terrazzo_tiles', .9, bright=.34, rough=.55, coat=.6, coat_rough=.08), (0, .12, -.04))); rbox('counter_front', (2.6, .8, .85), .004, 0, mat('cf', (.10, .06, .035), .6), (0, .14, -.90))
monitor('screen_pos.png', .372, .2325, 1.18, (-.045, .10, 0), -7, 11, .055, touch=True); printer((.262, .075, .002), -16); card_pad((.150, -.085, 0), -14)
asset('metal_jug', None, (-.385, .335, 0), (0, 0, .8), .95); asset('plastic_crate_02', None, (.52, .42, 0), (0, 0, .25), .62)
b = SI.bottle(0, 0, .215, .036); [setattr(o, 'hide_render', True) for o in b.children]
for i in range(3):
    for j in range(2):
        c = clone(b, (.44 + i * .082 + j * .02, .375 + j * .085, .012)); [setattr(o, 'hide_render', False) for o in c.children]
for x in (-.35, .55): asset('hanging_industrial_lamp', None, (x, 1.25, FL + 2.78), (0, 0, x), .8); bulb((x, 1.25, FL + 1.80), 14, 2800, .06)
area((-1.3, -.7, 1.1), (0, .1, .1), (.9, 1.0), 30, 5400, 'key'); f = area((.35, -1.2, .75), (.1, .05, .1), (.9, .5), 9, 4600, 'fill'); f.visible_glossy = False; area((1.2, .2, .9), (.2, .1, .1), .4, 5, 3200, 'side'); area((0, 1.0, 1.7), (0, 2.2, .4), (2.4, .6), 22, 3900, 'back')
camera((.125, -.775, .300), (.044, .03, .139), 50, 7.5, focus=(0, .07, .16))
render('pos', (1600, 1040), 60, noise=.03)
