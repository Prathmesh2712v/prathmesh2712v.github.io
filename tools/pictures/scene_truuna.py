import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from field import *
from robot import robot, beam
import time; _t = time.time(); lap = lambda n: print('NOTE', n, round(time.time() - _t, 1), 's', flush=True)
start(); s = bpy.context.scene; CX = ROW / 2      # the robot drives over two crop rows; the weeds stand in the furrow between them
# clear evening sky, computed (not a photo)
w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; nt = w.node_tree; sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; sk.sun_disc = False; sk.sun_elevation = rad(11); sk.sun_rotation = rad(-100); sk.dust_density = 2.2; sk.air_density = 1.2; sk.altitude = 550; nt.links.new(sk.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .15
sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = 5.2; sd.angle = rad(1.4); sd.use_temperature = True; sd.temperature = 4100; so_ = link(bpy.data.objects.new('sun', sd)); az, el = rad(float(os.environ.get('AZ', -98))), rad(17); so_.rotation_euler = (-Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))).to_track_quat('-Z', 'Y').to_euler()
so = soil_mat(); far = soil_mat(2.6); quick = 'preview' in sys.argv; ground(-1.75, 2.45, -2.15, 1.7, .016 if quick else .011, so); ground(-1.75 - 9, -1.75 + .02, -2.6, 2.2, .05, far, 'g_left', .03); ground(2.45 - .02, 2.45 + 9, -2.6, 2.2, .05, far, 'g_right', .03); ground(-11, 12, 1.68, 34, .085, far, 'g_far', 0)
lap('ground'); clods(2600, -1.6, 2.3, -2.1, 1.6, so); lm = leaf_mat(bright=1.05); ms = [plant_mesh(40 + i, lm) for i in range(7)]; r = random.Random(4); TX_, TY_ = CX + .055, -.735
for k in range(-16, 19):
    x = k * ROW; y = -2.0 if abs(x - CX) < 2.4 else -1.2
    while y < 31:
        X, Y = x + r.uniform(-.025, .025), y + r.uniform(-.035, .035); y += .30 if y < 9 else .34
        if r.random() < .045: continue
        put(ms[r.randrange(7)], (X, Y, height(X, Y) - .002), (r.uniform(-.12, .12), r.uniform(-.12, .12), r.uniform(0, 6)), r.uniform(.78, 1.10))
lap('crops'); main = weed(3, (TX_, TY_, height(TX_, TY_) + .012), .6, 1.6)
for i in range(46):
    x, y = CX + ROW * r.choice((-2, -1, 0, 0, 0, 1, 2)) + r.uniform(-.11, .11), r.uniform(-1.9, 5)
    if abs(x - TX_) < .20 and abs(y - TY_) < .22: continue
    if abs(abs(x - CX) - .62) < .12 and abs(y) < .75: continue
    weed(r.randrange(8), (x, y, height(x, y) + .006), r.uniform(0, 6), r.uniform(.55, .95))
lap('weeds'); R = robot((CX, 0, 0), 0, (.055, TY_, height(TX_, TY_) + .045), wheel_z=lambda x, y: height(CX + x, y) - .006); mz = R['muzzle']; beam((CX + mz[0], mz[1], mz[2]), (TX_, TY_, height(TX_, TY_) + .045), .0019)
show(); lap('robot')
# hedge and trees along the far edge of the field, and a soft line of hills
for i in range(64): q, d = rad(-12 + i * 1.22 + r.uniform(-.5, .5)), r.uniform(35, 41); asset('searsia_lucida', [f'searsia_lucida_{"abcdefg"[i % 7]}_LOD2'], (CX + d * math.sin(q), -2.5 + d * math.cos(q), -.1), (0, 0, r.uniform(0, 6)), r.uniform(2.2, 5.0))
hill = mat('hill', (.050, .060, .070), 1); n = 220; vs = []
for i in range(n + 1): q = rad(-75 + 200 * i / n); X, Y = CX + 300 * math.sin(q), 300 * math.cos(q); vs += [(X, Y, -4), (X, Y, 13 + 11 * N.noise(Vector((i * .05, 2, 0))) + 3 * N.noise(Vector((i * .23, 5, 0))))]
me = bpy.data.meshes.new('hills'); me.from_pydata(vs, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]); obj('hills', me, hill); plane('horizon', 700, 700, mat('plain', (.10, .085, .05), 1, worn=(.17, .155, .075), worn_scale=.12), (0, 100, -.6))
lap('far')
area((CX - 3.2, -4.4, 2.7), (CX, 0, .4), (3, 2), 150, 6200, 'soft_front')
camera((CX - 1.72, -2.52, 1.17), (CX + .015, -.06, .475), 42, 4.5, focus=(CX - .05, -.50, .45))
if 'dry' in sys.argv: sys.exit()
render('truuna', (1600, 1040), 60, noise=.03, exposure=float(os.environ.get('EXPO', .28)))
