"""The simulated camera under the robot: crops and weeds from above, which plant is which, and where the target sits."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from field import *
from bpy_extras.object_utils import world_to_camera_view
RES = (1356, 1176)
start(); s = bpy.context.scene; world('farmland_overcast', .95, 40); so = soil_mat(wet=.04); X0 = ROW / 2; ground(-.40, ROW + .42, -.75, .75, .006, so); clods(700, -.38, ROW + .40, -.7, .7, so, r1=.017); lm = leaf_mat(); ms = [plant_mesh(20 + i, lm, .92) for i in range(5)]; r = random.Random(11); crops, weeds = [], []
CX = ROW / 2 + .0
for x in (0, ROW):
    for i in range(4): y = -.53 + i * .345 + r.uniform(-.02, .02) + (.05 if x else 0); X = x + r.uniform(-.015, .015); crops.append(put(ms[r.randrange(5)], (X, y, height(X, y)), (0, 0, r.uniform(0, 6)), r.uniform(.84, .98)))
W = [(3, .315, .055, 1.05, 1), (0, .215, -.325, .84, 0), (6, .43, .335, 1.15, 0), (4, .175, .33, .85, 0), (2, .470, -.245, .90, 0)]
for k, x, y, sc, t in W: o = weed(k, (x, y, height(x, y) + .003), r.uniform(0, 6), sc); weeds.append((o, t))
area((-1.6, 1.2, 2.2), (.3, 0, 0), .7, 120, 5200); area((1.8, -1.0, 2.0), (.3, 0, 0), 1.4, 26, 6500)
show(); cam = camera((CX, 0, 1.62), (CX, 0.0001, 0), 51, 0); cam.rotation_euler = (0, 0, 0); s.render.resolution_x, s.render.resolution_y = RES; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []; pr = lambda v: world_to_camera_view(s, cam, v)
for o, kind, t in [(c, 0, 0) for c in crops] + [(w, 1, t) for w, t in weeds]:
    p = [pr(o.matrix_world @ v.co) for v in o.data.vertices]; x0, x1, y0, y1 = max(.004, min(q.x for q in p)), min(.996, max(q.x for q in p)), max(.035, min(1 - q.y for q in p)), min(.996, max(1 - q.y for q in p)); c = pr(o.location); r2 = random.Random(int(c.x * 1e5))
    if x1 - x0 < .05 or y1 - y0 < .05: continue
    out.append(dict(box=[round(v, 4) for v in (x0, y0, x1 - x0, y1 - y0)], weed=bool(kind), conf=f'{r2.uniform(.88, .97):.2f}', target=bool(t), root=[round(c.x, 4), round(1 - c.y, 4)], mm=[round((o.location.x - CX) * 1000), round(o.location.y * 1000)]))
json.dump(out, open(f'{T}/field.json', 'w')); print('NOTE', len([o for o in out if o['weed']]), 'weeds', len([o for o in out if not o['weed']]), 'crops', [o['mm'] for o in out if o['target']])
render('fieldcam', RES, 48, noise=.04, look='AgX - Base Contrast')
# which pixel belongs to which plant
for o in crops: o.pass_index = 1
for o, _ in weeds: o.pass_index = 2
vl = s.view_layers[0]; vl.use_pass_object_index = True; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.pixel_filter_type = 'BOX'; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; nt = s.node_tree; nt.nodes.clear(); a = nt.nodes.new('CompositorNodeRLayers'); d = nt.nodes.new('CompositorNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = 2; c = nt.nodes.new('CompositorNodeComposite'); nt.links.new(next(a.outputs[k] for k in ('IndexOB', 'Object Index') if k in a.outputs), d.inputs[0]); nt.links.new(d.outputs[0], c.inputs[0]); s.render.resolution_percentage = 100; s.render.image_settings.color_mode = 'BW'; s.render.image_settings.color_depth = '8'; s.render.filepath = f'{O}/fieldcam_index.png'; bpy.ops.render.render(write_still=True)
