import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
# The mirror hangs on the wall y = 0 and faces -Y. Its centre is at height 0; the floor is 1.52 m below.
start(); world('small_empty_room_3', .10, 60); FL = -1.52
wall = pbr('wall', 'beige_wall_001', 2.0, rough=1, tint=(.62, .60, .58), nor=.8); metric_uv(rbox('wall', (7, .1, 2.75), .001, 0, wall, (0, .05, FL)))
room = mat('room', (.36, .345, .32), .92, bump=.2, bump_scale=200, bump_dist=.0008); rbox('wall_l', (.1, 6, 2.75), .001, 0, room, (-2.3, -2.5, FL)); rbox('wall_r', (.1, 6, 2.75), .001, 0, room, (2.6, -2.5, FL)); rbox('ceiling', (7, 7, .05), .001, 0, mat('ceil', (.20, .20, .19), .95), (0, -2.5, FL + 2.75)); metric_uv(rbox('floor', (7, 7, .05), .001, 0, pbr('fl', 'laminate_floor_02', 2.0), (0, -2.5, FL - .05)))
# far side of the room, seen only in the mirror
back = -4.9; rbox('back', (7, .1, 2.75), .001, 0, room, (0, back - .05, FL))
asset('steel_frame_shelves_03', None, (1.95, back + .30, FL), (0, 0, rad(180)))
import rooms; rooms.books(0, 20, (1.02, back + .32, FL + 1.23)); rooms.books(24, 44, (1.75, back + .32, FL + 1.00)); rooms.books(48, 62, (1.45, back + .32, FL + 1.62)); rooms.table_lamp((2.30, back + .32, FL + 1.62), 9, .8, glow=2.2)
asset('mid_century_lounge_chair', None, (1.55, -3.55, FL), (0, 0, rad(150))); asset('pachira_aquatica_01', lambda n: n.endswith('_b'), (.62, -4.40, FL + .02), (0, 0, 1), 1.7)
# the mirror: dark walnut frame, half-silvered glass, picture shining through, soft light behind it
W, H, B, D = .63, .90, .026, .036; m = empty('mirror', (0, 0, 0)); wood = pbr('frame_wood', 'black_walnut_veneer_01', .5, rough=.85, bright=1.3)
for x in (-1, 1): metric_uv(rbox('stile', (B, D, H + 2 * B), .003, .0016, wood, (x * (W / 2 + B / 2), -D / 2 - .022, -H / 2 - B), parent=m))
for z in (-H / 2 - B, H / 2): metric_uv(rbox('rail', (W + .001, D, B), .003, .0016, wood, (0, -D / 2 - .022, z), parent=m))
g = mat('mirror_glass', (.50, .52, .53), 0, 1); nt = g.node_tree; b = nt.nodes['Principled BSDF']; t = node(nt, 'ShaderNodeTexImage', image=img('screen_mirror.png'), extension='EXTEND', interpolation='Cubic'); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.3
plane('screen_mirror', W, H, g, (0, -.022 - D + .008, 0), (rad(90), 0, 0), m); rbox('backbox', (W - .1, .022, H - .1), .004, 0, mat('dark', (.02, .02, .02), .8), (0, -.011, -H / 2 + .05), parent=m)
for x, z, sx, sz in ((-W / 2 + .03, 0, .02, H - .1), (W / 2 - .03, 0, .02, H - .1), (0, H / 2 - .03, W - .1, .02), (0, -H / 2 + .03, W - .1, .02)): rbox('strip', (sx, .006, sz), .002, 0, mat('strip', (1, 1, 1), 1, emit=(1, .70, .42), estr=55), (x, -.012, z - sz / 2), parent=m)
# person in front of it, right hand up, palm to the glass
r, a = person('Male_Adult_07', 'm_idle_neutral_01', 10, (.30, -1.02, FL), 188)
aim(a, 'Bip01 R UpperArm', 'Bip01 R Forearm', (.10, .55, -.62)); aim(a, 'Bip01 R Forearm', 'Bip01 R Hand', (-.34, .42, .84)); aim(a, 'Bip01 R Hand', 'Bip01 R Finger2', (-.10, .10, 1), float(os.environ.get('ROLL', 0)))
print('NOTE hand', [round(v, 2) for v in bone_at(a, 'Bip01 R Hand')], 'head', [round(v, 2) for v in bone_at(a, 'Bip01 Head')])
lights = [area((2.5, -1.5, .25), (.2, -.9, -.1), (1.2, 1.4), 85, 6000, 'window'), area((-.25, -.10, .35), (.30, -1.02, .05), (.9, .5), 5.5, 4400, 'mirror_glow'), area((1.2, -3.4, 1.05), (1.2, -4.6, -.4), (1.6, .8), 36, 3300, 'room_back'), area((-1.6, -1.9, .9), (-.4, 0, 0), .8, 24, 4300, 'wall_wash')]
for l in lights: l.visible_glossy = False
camera((-.80, -2.20, .06), (.105, 0, .01), 50, 3.2, focus=(0, -.05, 0))
render('mirror', (1600, 1040), 64, noise=.03)
