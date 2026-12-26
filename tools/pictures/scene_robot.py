import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from devices import *
import field as Fi
import mathutils.noise as N
# Test bench: the detection screen on a laptop, next to it a seed tray under the small camera and the aiming light.
start(); world('unfinished_office', .16, 100)
shell(back=1.6, wall=pbr('wall', 'grey_plaster', 2.2, bright=.42, rough=1)); desk(pbr('wood', 'wood_table_001', 1.3, rough=.9, coat=.1, coat_rough=.3, bright=.85), (2.0, .92), (0, .18))
asset('steel_frame_shelves_01', None, (.62, 1.32, FLOOR), (0, 0, 0), .95); asset('metal_tool_chest', None, (.42, 1.30, FLOOR + .98), (0, 0, .12), .8); asset('cardboard_box_01', None, (.92, 1.32, FLOOR + .98), (0, 0, .2), .62); asset('potted_plant_02', None, (-.62, 1.28, FLOOR + .55), (0, 0, 1), .8); asset('plastic_crate_01', None, (.80, 1.30, FLOOR + 1.42), (0, 0, 1.4), .8)
laptop('screen_robot.png', 103, 'grey', 1.5, loc=(.070, .02, 0), rot=5)
# seed tray
TX, TY, TR = -.272, .165, rad(9); t = empty('tray', (TX, TY, 0), (0, 0, TR)); W, D, H, th = .235, .285, .062, .011; pine = pbr('pine', 'oak_veneer_01', .8, rough=1, bright=.95)
for x in (-1, 1): metric_uv(rbox('side', (th, D, H), .002, .001, pine, (x * (W - th) / 2, 0, 0), parent=t))
for y in (-1, 1): metric_uv(rbox('end', (W - 2 * th, th, H - .004), .002, .001, pine, (0, y * (D - th) / 2, 0), parent=t))
so = pbr('soil', 'farm_soil', .42, rough=1, nor=1.2, bright=.72); hz = lambda x, y: .046 + .006 * N.noise(Vector((x * 16, y * 16, 1))) + .0035 * N.noise(Vector((x * 60, y * 60, 3))); n = 110; w, d = W - 2 * th + .001, D - 2 * th + .001
o = plane('soil', w, d, so, (0, 0, 0), parent=t, cuts=n - 1); metric_uv(o)
for v in o.data.vertices: v.co.z = hz(v.co.x, v.co.y)
o.data.shade_smooth(); r = random.Random(8); Fi.HILL = 0
kinds = []; lm = Fi.leaf_mat(bright=1.05)
for q in range(4):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); [setattr(v, 'co', v.co * (1 + .4 * N.noise(v.co * 1.4 + Vector((q * 5, 0, 0))))) for v in b.verts]; me = bpy.data.meshes.new('crumb'); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(so); kinds.append(me)
for i in range(420): x, y = r.uniform(-w / 2, w / 2) * .97, r.uniform(-d / 2, d / 2) * .97; s = .0011 + .0042 * r.random() ** 3; c = bpy.data.objects.new('crumb', r.choice(kinds)); c.location = (x, y, hz(x, y) + s * .3); c.scale = (s, s * r.uniform(.7, 1.2), s * .8); c.rotation_euler = [r.uniform(0, 6) for _ in range(3)]; c.parent = t; link(c)
for i, (x, y, s) in enumerate(((-.052, -.085, .46), (.050, -.012, .50), (-.050, .070, .48))): c = bpy.data.objects.new('crop', Fi.plant_mesh(60 + i, lm)); c.location = (x, y, hz(x, y) - .001); c.rotation_euler = (0, 0, i * 2.1); c.scale = (s,) * 3; c.parent = t; link(c)
WX, WY = .052, -.092
for k, x, y, s in ((3, WX, WY, .50), (6, -.012, .018, .42), (0, .048, .086, .36)): c = Fi.weed(k, (x, y, hz(x, y)), k * 1.3, s); c.parent = t
Fi.show()
# stand with the camera and a small aiming light over the tray
blk = mat('stand', (.018, .018, .02), .4, .4); S = empty('stand', (-.382, .325, 0)); cyl('base', .048, .012, blk, .003, parent=S); tube('pole', [(0, 0, .01), (0, 0, .12), (0, 0, .205), (.012, -.012, .236), (.045, -.050, .246), (.096, -.122, .243)], .0052, blk, S)
camp = Vector((-.282, .195, .232)); camera_module(camp, (rad(180), 0, rad(35))); rbox('cam_clip', (.034, .030, .006), .003, .001, blk, (camp.x, camp.y, camp.z + .0035), (0, 0, rad(35)))
wt = Matrix.Translation(t.location) @ Matrix.Rotation(TR, 4, 'Z') @ Vector((WX, WY, hz(WX, WY) + .018)); lp = Vector((-.246, .152, .226)); dr = (wt - lp); L = empty('aimer', lp, dr.to_track_quat('-Z', 'Y').to_euler()); cyl('aim_tube', .0062, .030, mat('brass', (.62, .42, .16), .3, 1), .001, parent=L, loc=(0, 0, -.012)); cyl('aim_eye', .0022, .0006, mat('eye', (1, .1, .05), .4, emit=(1, .010, .006), estr=1.6), parent=L, loc=(0, 0, -.0126))
lathe('spot', [(0, -.0016), (.0014, -.001), (.0018, 0), (.0014, .001), (0, .0016)], mat('spotm', (1, .1, .05), .5, emit=(1, .010, .006), estr=1.6), 16, wt, smooth=1); b = bulb(wt + Vector((0, 0, .008)), .012, 2000, .003, 'spot_light'); b.data.use_temperature = False; b.data.color = (1, .10, .05)
p = pi((-.205, -.085, 0), 14); tube('ribbon', [(camp.x, camp.y + .01, camp.z + .008), (camp.x + .03, camp.y + .04, camp.z + .016), (-.180, .225, .20), (-.116, .17, .11), (-.104, .07, .030), (-.110, .012, .002), (-.146, -.020, .002), (-.188, -.036, .003), (-.206, -.056, .012)], .0021, mat('ribbon', (.55, .55, .52), .5)); blkc = mat('cable', (.012, .012, .013), .5); plug(p, -31.6, -40, 6.0, blkc); tube('usb_c', [(-31.6 * MM, -50 * MM, 8.6 * MM), (-32 * MM, -68 * MM, 7 * MM), (-60 * MM, -92 * MM, 2.4 * MM), (-160 * MM, -60 * MM, 2.2 * MM), (-300 * MM, 60 * MM, 2.2 * MM)], 2.0 * MM, blkc, p)
area((1.4, -.35, 1.0), (0, .15, .05), (.9, 1.2), 25, 5900, 'window_right'); area((-1.0, .5, .9), (-.25, .1, .05), .35, 12, 4300, 'back_left'); area((.2, .7, 1.7), (.3, 1.4, .2), (1.6, .3), 14, 4000, 'back_wall')
camera((-.110, -.640, .235), (-.052, .12, .108), 48, 8, focus=(.03, .12, .12))
render('robot', (1600, 1040), 60, noise=.03)
