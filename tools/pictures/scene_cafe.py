"""The simulated ceiling camera of the table-monitoring project: six cafe tables, plus the frame of each table for the labels."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
from bpy_extras.object_utils import world_to_camera_view
RES = (1308, 1176)
def cup(loc, saucer=True, col=(.75, .73, .70), empty_cup=False):
    if saucer: lathe('saucer', [(0, .002), (.045, .002), (.072, .010), (.074, .012), (.046, .006), (0, .006)], mat('china', col, .2, coat=.4), 40, loc)
    r = mug((loc[0], loc[1], loc[2] + .005), random.uniform(0, 360), col, .036, .066, coffee=not empty_cup); return r
def plate(loc, r=.10, food=None, rot=0):
    lathe('plate', [(0, .003), (r * .62, .003), (r * .95, .014), (r, .016), (r * .97, .019), (r * .62, .008), (0, .008)], mat('china', (.76, .75, .72), .18, coat=.4), 48, loc)
    if food == 'croissant': asset('croissant', None, (loc[0], loc[1], loc[2] + .008), (0, 0, rot), .8)
    if food == 'cake': asset('carrot_cake', None, (loc[0], loc[1], loc[2] + .008), (0, 0, rot), .55)
def crumbs(loc, n=26, r=.09):
    m = mat('crumb', (.42, .24, .10), .9); bm = bmesh.new()
    for _ in range(n): a, d = random.uniform(0, 6.28), r * random.random() ** .6; bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(.0012, .0036), matrix=Matrix.Translation((d * math.cos(a), d * math.sin(a), .002)))
    me = bpy.data.meshes.new('crumbs'); bm.to_mesh(me); bm.free(); obj('crumbs', me, m, loc)
def napkin(loc, rot=0, used=True):
    o = plane('napkin', .15, .15, mat('napkin', (.80, .78, .74), .95), loc, (0, 0, rad(rot)), cuts=14); h = random.random() * 9
    for v in o.data.vertices: v.co.z = (.006 + .008 * math.sin(v.co.x * 60 + h) * math.cos(v.co.y * 48 + h * 2)) if used else .002
    return o
def glass_of_water(loc): lathe('glass', [(0, .004), (.026, .004), (.032, .11), (.030, .11), (.0245, .008), (0, .008)], glass('tumbler', rough=.02), 40, loc)
SEAT = .455
def chair(x, y, face, slug='dining_chair_02'): return asset(slug, None, (x, y, 0), (0, 0, rad(face)))      # face: where the sitter looks; 0 = -Y
def around(cx, cy, deg, d): a = rad(deg); return cx + d * math.sin(a), cy + d * math.cos(a), -deg
def sit(name, cx, cy, deg, d=.60, pose='m_sit_table_breathe_01', frame=10, dz=0):
    x, y, f = around(cx, cy, deg, d); r, a = person(name, pose, frame, (x, y, dz), f); return r
if __name__ == '__main__':
    start(); world('comfy_cafe', .55, 40); H = 3.1
    fl = pbr('floor', 'terrazzo_tiles', 2.2, rough=.8, sat=.7, bright=.8); metric_uv(rbox('floor', (12, 12, .05), .001, 0, fl, (0, 0, -.05)))
    wal = mat('wall', (.33, .27, .22), .9, bump=.2, bump_scale=200, bump_dist=.0008); rbox('wall_n', (12, .1, H), .001, 0, wal, (0, 3.35, 0)); rbox('wall_w', (.1, 12, H), .001, 0, wal, (-3.5, 0, 0))
    wood = pbr('bench_wood', 'black_walnut_veneer_01', 1.0, rough=.9); metric_uv(rbox('bench', (5.6, .5, .05), .01, .004, wood, (0, 3.02, .42))); metric_uv(rbox('bench_base', (5.5, .42, .42), .01, .004, wood, (0, 3.05, 0))); rbox('bench_back', (5.6, .09, .46), .03, .02, mat('leather', (.16, .055, .028), .5, bump=.4, bump_scale=300, bump_dist=.0006), (0, 3.24, .52))
    T1 = [(-1.62, 1.72), (.30, 1.86), (2.18, 1.66), (-1.75, -.32), (.22, -.36), (2.12, -.42)]; Z = .748; tables = []
    for i, (x, y) in enumerate(T1): tables.append(asset('round_wooden_table_02', None, (x, y, 0), (0, 0, i * 1.1), 1.05))
    Z = .748 * 1.05
    ch = {0: (185, 280, 80), 1: (180, 90, 268), 2: (180, 275, 95), 3: (0, 178, 90), 4: (0, 180, 272), 5: (5, 178, 88)}
    for i, degs in ch.items():
        for g in degs:
            taken = {0: (185, 280, 80), 2: (180, 275), 3: (0, 178)}.get(i, ()); d = .62 if g in taken else random.uniform(.52, .72); x, y, f = around(*T1[i], g + (0 if g in taken else random.uniform(-9, 9)), d + .04); chair(x, y, f)
    # T1 three guests, T3 two guests waiting, T4 two guests
    dz = SEAT - .0
    sit('Male_Adult_07', *T1[0], 185, .60); sit('Female_Adult_05', *T1[0], 280, .60, 'f_sit_table_breathe_01', 30); sit('Female_Adult_11', *T1[0], 80, .60, 'f_sit_table_breathe_01', 60)
    sit('Male_Adult_17', *T1[2], 180, .60, 'm_sit_table_breathe_01', 40); sit('Female_Adult_09', *T1[2], 275, .60, 'f_sit_table_breathe_01', 50)
    sit('Male_Adult_11', *T1[3], 0, .60, 'm_sit_table_breathe_01', 25); sit('Male_Adult_08', *T1[3], 178, .60, 'm_sit_table_breathe_01', 70)
    P = lambda i, dx, dy: (T1[i][0] + dx, T1[i][1] + dy, Z)
    cup(P(0, .02, -.24)); cup(P(0, -.23, .05)); cup(P(0, .24, .04)); plate(P(0, 0, .10), .10, 'croissant', .6); glass_of_water(P(0, -.12, -.18))
    cup(P(3, .05, .24)); cup(P(3, -.03, -.25)); plate(P(3, .20, .0), .09, 'cake', .4)
    plate(P(4, -.13, .08), .11); crumbs(P(4, -.13, .08), 34, .09); cup(P(4, .16, .17), empty_cup=True); cup(P(4, .05, -.20), empty_cup=True); napkin(P(4, .20, -.07), 25); napkin(P(4, -.20, -.14), 60); crumbs(P(4, .05, 0), 40, .25); plate(P(4, .02, .02), .08); 
    for i in (1, 5): lathe('vase', [(0, 0), (.03, 0), (.036, .05), (.018, .10), (.022, .12), (.019, .12), (.015, .10), (0, .09)], mat('vase', (.10, .13, .13), .25), 40, P(i, 0, 0), smooth=1); asset('dandelion_01', lambda n: n.startswith('dandelion_01_d_LOD0'), P(i, 0, 0)[:2] + (Z + .10,), (0, 0, i), .7)
    asset('potted_plant_01', None, (-3.0, -1.6, 0), (0, 0, 0), .9); asset('potted_plant_02', None, (3.25, .55, 0), (0, 0, 1), .9)
    for x, y in ((-1.7, .7), (.3, .8), (2.1, .6)): bulb((x, y, 2.55), 38, 2900, .12)
    area((4.2, -3.5, 2.6), (0, .5, .6), (2.4, 1.6), 190, 5600); area((0, .6, 3.05), (0, .6, 0), (5, 4), 95, 4200)
    cam = camera((.24, -2.75, 3.35), (.24, .62, .52), 27, 0)
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = RES; bpy.context.view_layer.update(); out = []
    for i, (x, y) in enumerate(T1):
        big = i in (0, 2, 3); pts = [Vector((x + dx, y + dy, z)) for dx in (-.72, .72) for dy in (-.72, .72) for z in (.1, 1.18 if big else .82)]; q = [world_to_camera_view(s, cam, p) for p in pts]; x0, x1, y0, y1 = min(p.x for p in q), max(p.x for p in q), min(1 - p.y for p in q), max(1 - p.y for p in q); x0, y0, x1, y1 = max(.012, x0), max(.05, y0), min(.988, x1), min(.985, y1); out.append(dict(box=[round(v, 4) for v in (x0, y0, x1 - x0, y1 - y0)]))
    json.dump(out, open(f'{T}/cafe.json', 'w')); print('BOXES', out)
    render('cafe', RES, 56, noise=.04, look='AgX - Base Contrast')
