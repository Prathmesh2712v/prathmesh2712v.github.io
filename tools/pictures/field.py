"""Tilled field with crop rows and weeds. Rows run along Y, one row every ROW metres."""
from common import *
import mathutils.noise as N
ROW, HILL = .62, .055
def height(x, y): return HILL * (.5 + .5 * math.cos(2 * math.pi * x / ROW)) ** .8 + .016 * N.noise(Vector((x * 3.1, y * 2.3, 0))) + .009 * N.noise(Vector((x * 11, y * 11, 4)))
def soil_mat(size=1.7, wet=0): m = pbr('soil', 'farm_soil', size, rough=1.0, nor=1.3, bright=.80 - wet, sat=.95); return m
def ground(x0, x1, y0, y1, step, m, name='ground', disp=.045, size=1.7):
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; vs = []; uv = []
    for j in range(ny):
        for i in range(nx): x, y = x0 + i * step, y0 + j * step; vs.append((x, y, height(x, y))); uv.append((x, y))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); u = me.uv_layers.new(name='UVMap'); u2 = me.uv_layers.new(name='disp')
    for l in me.loops: p = uv[l.vertex_index]; u.data[l.index].uv = p; u2.data[l.index].uv = (p[0] / size, p[1] / size)
    o = obj(name, me, m, sharp=0); me.shade_smooth()
    if disp:
        t = bpy.data.textures.new('soil_h', 'IMAGE'); f = next(f'{A}/farm_soil/disp.{e}' for e in ('png', 'jpg') if os.path.exists(f'{A}/farm_soil/disp.{e}')); t.image = img(f, True); t.extension = 'REPEAT'; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.texture_coords = 'UV'; d.uv_layer = 'disp'; d.strength = disp; d.mid_level = .5
    return o
def leaf_mat(name='leaf', tint=(1, 1, 1), bright=1.0):
    m = mat(name, rough=.42); nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = nt.nodes['Material Output']; t = node(nt, 'ShaderNodeTexImage', image=img('leaf.png')); rnd = node(nt, 'ShaderNodeObjectInfo').outputs['Random']
    hs = node(nt, 'ShaderNodeHueSaturation', {'Color': t.outputs[0], 'Saturation': 1.0}); nt.links.new(node(nt, 'ShaderNodeMapRange', {'Value': rnd, 'To Min': .82 * bright, 'To Max': 1.18 * bright}).outputs[0], hs.inputs['Value']); nt.links.new(node(nt, 'ShaderNodeMapRange', {'Value': rnd, 'To Min': .485, 'To Max': .512}).outputs[0], hs.inputs['Hue'])
    c = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); c.inputs[0].default_value = 1; nt.links.new(hs.outputs[0], c.inputs[6]); c.inputs[7].default_value = (*tint, 1); col = c.outputs[2]; nt.links.new(col, b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = .45
    nt.links.new(node(nt, 'ShaderNodeBump', {'Height': node(nt, 'ShaderNodeTexImage', image=img('leaf_bump.png', True)).outputs[0], 'Strength': .5, 'Distance': .004}).outputs[0], b.inputs['Normal'])
    tr = node(nt, 'ShaderNodeBsdfTranslucent'); g = node(nt, 'ShaderNodeHueSaturation', {'Color': col, 'Hue': .47, 'Saturation': 1.15, 'Value': 1.7}); nt.links.new(g.outputs[0], tr.inputs[0]); x = node(nt, 'ShaderNodeMixShader', {0: .34}); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(tr.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0]); return m
def add_leaf(vs, fs, uvs, base, yaw, L, W, a0, a1, fold, wave, r, stalk=.3, n=16, k=8):
    """One leaf: a stalk that rises from `base`, then a blade that bends over."""
    cy, sy = math.cos(yaw), math.sin(yaw); d, z, a = 0, 0, a0; ph = r.uniform(0, 6); T = L * (1 + stalk); st = len(vs); rows = []
    for i in range(n + 1):
        t = i / n; s = (t - stalk / (1 + stalk)) * (1 + stalk); wd = .0035 if s <= 0 else W * max(.03, math.sin(math.pi * min(1, s) ** .72) ** .75) if s < .995 else .001; a = a0 + (a1 - a0) * t ** 1.5; rows.append((d, z, a, max(.0028, wd), max(0, s))); d += math.cos(a) * T / n; z += math.sin(a) * T / n
    for d, z, a, wd, s in rows:
        for j in range(k + 1):
            v = j / k * 2 - 1; q = v * wd; up = abs(v) ** 1.3 * wd * fold + (wave * math.sin(s * 17 + ph + (0 if v > 0 else 1.7)) * v * v * wd if s > 0 else 0); x, y0, zz = d - math.sin(a) * up, q, z + math.cos(a) * up; vs.append((base[0] + x * cy - y0 * sy, base[1] + x * sy + y0 * cy, base[2] + zz)); uvs.append((s * .97 + .01, v * .48 + .5))
    for i in range(n):
        for j in range(k): p = st + i * (k + 1) + j; fs.append((p, p + 1, p + k + 2, p + k + 1))
def plant_mesh(seed, m, size=1.0):
    r = random.Random(seed); vs, fs, uvs = [], [], []; n = r.randrange(9, 12); yaw = r.uniform(0, 6)
    for i in range(n):
        t = i / (n - 1); yaw += 2.39996 + r.uniform(-.25, .25); L = (.150 - .085 * t) * r.uniform(.88, 1.12) * size; add_leaf(vs, fs, uvs, (0, 0, .004 + .018 * t), yaw, L, L * r.uniform(.33, .40), rad(24 + 46 * t + r.uniform(-7, 7)), rad(-34 + 62 * t + r.uniform(-10, 10)), r.uniform(.10, .34), r.uniform(.08, .20), r)
    me = bpy.data.meshes.new(f'crop{seed}'); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name='UVMap')
    for l in me.loops: u.data[l.index].uv = uvs[l.vertex_index]
    me.shade_smooth(); me.materials.append(m); return me
def _stage():
    """Thousands of objects are collected outside the scene first; adding them one by one is very slow."""
    return bpy.data.collections.get('stage') or bpy.data.collections.new('stage')
def show(): bpy.context.scene.collection.children.link(_stage())
def put(me, loc, rot=(0, 0, 0), s=1.0, name='crop'):
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; o.scale = (s,) * 3; _stage().objects.link(o); return o
WEEDS = [('weed_plant_02', 'weed_plant_02_a_LOD0', 1.35), ('weed_plant_02', 'weed_plant_02_b_LOD0', 1.35), ('weed_plant_02', 'weed_plant_02_c_LOD0', 1.35), ('dandelion_01', 'dandelion_01_a_LOD0', .85), ('dandelion_01', 'dandelion_01_e_LOD0', .85), ('nettle_plant', 'nettle_plant_tall_a_LOD0', .75), ('dandelion_01', 'dandelion_01_d_LOD0', 1.0), ('weed_plant_02', 'weed_plant_02_d_LOD0', 1.4)]
_w = {}
def weed(i, loc, rot=0, s=1.0):
    slug, part, k = WEEDS[i % len(WEEDS)]
    if part not in _w:
        a = asset(slug, [part], (0, 0, -9)); o = a.children[0].children[0]; o.hide_render = True; _w[part] = o
    o = _w[part].copy(); _stage().objects.link(o); o.parent = None; o.matrix_parent_inverse = Matrix(); o.hide_render = False; o.name = 'weed'; o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (k * s,) * 3; return o
def clods(n, x0, x1, y0, y1, m, r0=.004, r1=.022, seed=3):
    """Loose lumps of earth."""
    r = random.Random(seed); kinds = []
    for q in range(5):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1); s = Vector((q * 7, 0, 0))
        for v in b.verts: v.co *= 1 + .38 * N.noise(v.co * 1.3 + s) + .18 * N.noise(v.co * 3.4 + s)
        me = bpy.data.meshes.new(f'clod{q}'); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); u = me.uv_layers.new(name='UVMap')
        for l in me.loops: c = me.vertices[l.vertex_index].co; u.data[l.index].uv = (c.x * .03 + q * .2, c.y * .03 + c.z * .02)
        kinds.append(me)
    for _ in range(n): x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r0 + (r1 - r0) * r.random() ** 3.2; o = put(r.choice(kinds), (x, y, height(x, y) + s * .25), tuple(r.uniform(0, 6) for _ in range(3)), s, 'clod'); o.scale = (s * r.uniform(.8, 1.3), s, s * r.uniform(.6, .95))
