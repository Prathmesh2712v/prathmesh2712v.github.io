"""Nine small product photos for the dairy till: everything modelled here, no labels or brands."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import common
milk = lambda: mat('milk', (.86, .84, .78), .25, sss=.25, sss_r=(.02, .016, .01), sss_scale=.05, coat=.2); clear = lambda: glass('jar', rough=.01)
def bottle(x, y, h=.21, r=.036, fill=None, cap=(.10, .22, .50)):
    e = empty('bottle', (x, y, 0)); prof = [(0, 0), (r * .9, 0), (r, .006), (r, h * .55), (r * .88, h * .66), (r * .48, h * .82), (r * .46, h * .92), (r * .54, h * .93), (r * .54, h * .96), (r * .46, h * .965)]
    lathe('b_glass', prof + [(r * .40, h * .965), (r * .40, h * .82), (r * .82, h * .655), (r * .93, h * .55), (r * .93, .010), (0, .010)], clear(), 64, parent=e, smooth=1); lathe('b_milk', [(0, .011), (r * .92, .011), (r * .92, h * .55), (r * .80, h * .655), (r * .43, h * .78), (0, h * .78)], fill or milk(), 48, parent=e, smooth=1)
    lathe('b_cap', [(0, h * .985), (r * .5, h * .985), (r * .58, h * .975), (r * .58, h * .925), (r * .5, h * .925)], mat('cap', cap, .35), 40, parent=e); return e
def tumbler(x, y, h, r, fill, top=.86, foam=None):
    e = empty('tumbler', (x, y, 0)); lathe('t_glass', [(0, 0), (r * .80, 0), (r * .84, .004), (r, h), (r * .94, h), (r * .79, .010), (0, .010)], clear(), 64, parent=e); lathe('t_fill', [(0, .011), (r * .785, .011), (r * (.79 + .15 * top) - .0004, h * top), (0, h * top)], fill, 48, parent=e)
    if foam: lathe('t_foam', [(r * (.79 + .15 * top) - .0006, h * top), (r * (.80 + .15 * top), h * (top + .03)), (r * .6, h * (top + .055)), (0, h * (top + .05))], foam, 48, parent=e, smooth=1)
    return e
def plate(x=0, y=0, r=.10, col=(.72, .70, .66)): return lathe('plate', [(0, .003), (r * .62, .003), (r * .95, .014), (r, .016), (r * .97, .019), (r * .62, .008), (0, .008)], mat('china', col, .18, coat=.4), 72, (x, y, 0), smooth=1)
def lumpy(o, a=.002, s=60, seed=1):
    import mathutils.noise as N
    for v in o.data.vertices: v.co += v.normal * a * N.noise(v.co * s + Vector((seed, 0, 0)))
    return o
def cube(x, y, z, s, m, rot=0, dims=(1, 1, 1)):
    o = rbox('cube', (s * dims[0], s * dims[1], s * dims[2]), s * .10, s * .07, m, (x, y, z), (0, 0, rot), seg=4, bseg=3); sb = o.modifiers.new('s', 'SUBSURF'); sb.subdivision_type = 'SIMPLE'; sb.levels = sb.render_levels = 3; d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('c', 'CLOUDS'); t.noise_scale = .012; d.texture = t; d.strength = .0022; return o
def bits(cx, cy, z, r, n, cols, size=(.004, .0016, .001)):
    ms = [mat(f'bit{i}', c, .7) for i, c in enumerate(cols)]
    for i in range(n): a, d = random.uniform(0, 6.28), r * random.random() ** .5; rbox('bit', tuple(v * random.uniform(.6, 1.3) for v in size), .0003, .0002, ms[i % len(ms)], (cx + d * math.cos(a), cy + d * math.sin(a), z), (random.uniform(-.4, .4), random.uniform(-.4, .4), random.uniform(0, 6)))
def swirl(cx, cy, z, r, h, m, turns=2.6):
    pts = [(cx + r * (1 - t) * math.cos(t * turns * 6.283), cy + r * (1 - t) * math.sin(t * turns * 6.283), z + h * t) for t in [i / 60 for i in range(61)]]; c = tube('swirl', pts, .0115, m); c.data.splines[0].order_u = 4; return c
def items(n):
    if n == 'milk': bottle(-.045, .02); bottle(.045, -.01, cap=(.10, .22, .50)); return .105, .108, .50
    if n == 'milk2': asset('metal_jug', None, (-.055, .05, 0), (0, 0, .6), .80); tumbler(.075, -.03, .115, .034, milk(), .88); return .095, .098, .46
    if n == 'paneer':
        m = mat('paneer', (.84, .80, .68), .55, sss=.2, sss_r=(.02, .015, .008), sss_scale=.04); plate(r=.115)
        for x, y, z, r in ((-.042, .02, 0, .1), (.012, .03, 0, -.2), (.055, .0, 0, .5), (-.02, -.032, 0, .35), (.028, -.040, 0, -.1), (-.012, .005, 1, .7), (.026, .0, 1, .1)): cube(x, y, .009 + z * .036, .036, m, r)
        return .03, .035, .27
    if n == 'dahi':
        clay = mat('clay', (.36, .13, .055), .85, bump=.5, bump_scale=240, bump_dist=.0008, worn=(.44, .19, .10)); lathe('pot', [(0, 0), (.050, 0), (.078, .020), (.090, .052), (.078, .084), (.068, .092), (.076, .104), (.071, .106), (.062, .094), (.071, .080), (0, .070)], clay, 72, smooth=1, sharp=0); lumpy(lathe('curd', [(0, .092), (.03, .0925), (.052, .091), (.067, .087)], milk(), 72, sharp=0, smooth=1), .003, 45); bits(.01, 0, .0945, .02, 6, [(.10, .25, .05)]); return .055, .054, .30
    if n == 'ghee':
        gold = mat('ghee', (.80, .42, .05), .22, sss=.4, sss_r=(.03, .018, .004), sss_scale=.05); e = empty('g', (-.02, .01, 0)); r, h = .055, .115; lathe('jar', [(0, 0), (r * .93, 0), (r, .007), (r, h * .84), (r * .86, h * .95), (r * .86, h), (r * .80, h), (r * .80, h * .94), (r * .93, h * .82), (r * .93, .010), (0, .010)], clear(), 72, parent=e, smooth=1); lathe('fill', [(0, .011), (r * .925, .011), (r * .925, h * .80), (0, h * .80)], gold, 64, parent=e)
        lathe('lid', [(0, h + .016), (r * .86, h + .016), (r * .93, h + .011), (r * .93, h - .006), (r * .88, h - .006)], mat('lid', (.55, .38, .12), .3, 1), 64, parent=e); e2 = empty('b', (.085, -.035, 0)); lathe('bowl', [(0, .004), (.018, .004), (.036, .022), (.034, .022), (.017, .007), (0, .007)], mat('brass', (.65, .42, .14), .25, 1), 56, parent=e2, smooth=1); lathe('bowl_fill', [(0, .0175), (.030, .0175)], gold, 48, parent=e2); return .058, .064, .33
    if n == 'butter':
        m = mat('butter', (.86, .62, .20), .42, sss=.3, sss_r=(.03, .02, .006), sss_scale=.04); plate(r=.115); cube(-.018, .012, .009, .058, m, .25, (1.75, 1, .85)); cube(.064, -.016, .009, .050, m, .32, (.18, 1, .85)); cube(.080, -.030, .009, .050, m, .55, (.16, 1, .55)); return .03, .032, .27
    if n == 'lassi': tumbler(-.03, .01, .135, .036, milk(), .84, mat('foam', (.88, .86, .80), .6, bump=1, bump_scale=300, bump_dist=.002)); bits(-.03, .01, .1215, .022, 22, [(.16, .28, .06), (.50, .20, .03), (.24, .33, .08)]); tumbler(.055, -.03, .115, .032, milk(), .84, mat('foam', (.88, .86, .80), .6, bump=1, bump_scale=300, bump_dist=.002)); bits(.055, -.03, .1035, .019, 16, [(.16, .28, .06), (.50, .20, .03)]); return .066, .070, .36
    if n == 'shrikhand':
        m = mat('shri', (.88, .66, .26), .45, sss=.25, sss_r=(.02, .014, .005), sss_scale=.05); lathe('bowl', [(0, 0), (.032, 0), (.036, .006), (.070, .044), (.074, .056), (.070, .056), (.064, .044), (.03, .012), (0, .010)], mat('white', (.70, .69, .66), .2, coat=.4), 72, smooth=1); lathe('cream', [(0, .046), (.064, .046)], m, 64); swirl(0, 0, .050, .046, .034, m); bits(0, 0, .072, .036, 26, [(.18, .30, .06), (.62, .12, .01), (.22, .34, .08)]); return .04, .047, .25
    if n == 'chaas':
        w = mat('chaas', (.80, .80, .72), .3, sss=.2, sss_r=(.02, .016, .01), sss_scale=.05); tumbler(0, .02, .125, .036, w, .86); bits(0, .02, .1085, .026, 24, [(.05, .20, .03), (.08, .26, .05)], (.006, .003, .0008)); asset('metal_jug', None, (-.115, .075, 0), (0, 0, 2), .62)
        for i in range(9): rbox('leaf', (.014, .009, .0006), .004, .0002, mat('leaf', (.05, .19, .03), .5), (.07 + random.uniform(-.02, .02), -.03 + random.uniform(-.016, .016), .001 + i * .0008), (random.uniform(-.3, .3), random.uniform(-.3, .3), i)); 
        return .062, .068, .35
if __name__ == '__main__':
  ALL = 'milk milk2 paneer dahi ghee butter lassi shrikhand chaas'.split(); args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
  for n in [a for a in args if a in ALL] or ALL:
      start(); common._seen.clear(); world('studio_small_08', .55, 30); bg = mat('paper', (.50, .47, .42), .8); plane('table', 3, 3, bg); plane('back', 3, 2, bg, (0, .7, 0), (rad(90), 0, 0)); z, tz, span = items(n)
      area((-.45, -.25, .55), (0, 0, z), .35, 4.2, 5200); area((.6, .1, .35), (0, 0, z), .25, 1.4, 4300); d = span / .5; camera((.05, -d * .93, z + d * .36), (.012, 0, tz * .92), 68, 7); render(f'item_{n}', (440, 210), 40, scale=100, noise=.04)
