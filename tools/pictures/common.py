"""Building blocks for the project pictures: materials, objects in real sizes, light, camera, render settings (Blender 4.5)."""
import bpy, bmesh, math, os, random, sys
from mathutils import Euler, Matrix, Vector
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get('WORK') or os.path.dirname(SRC); A, T, O = ROOT + '/assets', ROOT + '/tex', ROOT + '/out'
sys.path.insert(0, SRC)
import keys
rad = math.radians

def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7); return bpy.context.scene
def link(o, parent=None):
    if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.rotation_euler = rot; e.empty_display_size = .02; return link(e, parent)

# ---------- materials ----------
def img(path, data=False):
    i = bpy.data.images.load(path if path.startswith('/') else f'{T}/{path}', check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i
def node(nt, kind, inputs=None, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def mat(name, color=(.8, .8, .8), rough=.5, metal=0, **k):
    """Plain material with optional fine bump, smudged reflections and worn colour."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*color, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    for key, sock in dict(coat='Coat Weight', coat_rough='Coat Roughness', spec='Specular IOR Level', ior='IOR', trans='Transmission Weight', sss='Subsurface Weight', sss_scale='Subsurface Scale', sheen='Sheen Weight', alpha='Alpha', aniso='Anisotropic', estr='Emission Strength').items():
        if key in k: I[sock].default_value = k[key]
    if 'sss_r' in k: I['Subsurface Radius'].default_value = k['sss_r']
    if 'emit' in k: I['Emission Color'].default_value = (*k['emit'], 1); I['Emission Strength'].default_value = k.get('estr', 1)
    if k.get('bump') or k.get('smudge') or k.get('worn'):
        co = node(nt, 'ShaderNodeTexCoord').outputs['Object']
        if k.get('bump'):
            n = node(nt, 'ShaderNodeTexNoise', {'Vector': co, 'Scale': k.get('bump_scale', 900), 'Detail': 3}); nt.links.new(node(nt, 'ShaderNodeBump', {'Height': n.outputs[0], 'Strength': k['bump'], 'Distance': k.get('bump_dist', .0002)}).outputs[0], I['Normal'])
        if k.get('smudge'):
            n = node(nt, 'ShaderNodeTexNoise', {'Vector': co, 'Scale': k.get('smudge_scale', 22), 'Detail': 7, 'Roughness': .65, 'Distortion': .6})
            nt.links.new(node(nt, 'ShaderNodeMapRange', {'Value': n.outputs[0], 'From Min': .3, 'From Max': .7, 'To Min': max(.02, rough - k['smudge'] / 2), 'To Max': rough + k['smudge'] / 2}).outputs[0], I['Roughness'])
        if k.get('worn'):
            n = node(nt, 'ShaderNodeTexNoise', {'Vector': co, 'Scale': k.get('worn_scale', 9), 'Detail': 8, 'Roughness': .7}); r = node(nt, 'ShaderNodeMapRange', {'Value': n.outputs[0], 'From Min': .35, 'From Max': .75, 'To Min': 0, 'To Max': 1})
            x = node(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*color, 1); x.inputs[7].default_value = (*k['worn'], 1); nt.links.new(x.outputs[2], I['Base Color'])
    return m
def pbr(name, slug, size=1.0, tint=(1, 1, 1), rough=1.0, nor=1.0, rot=0, coat=0, coat_rough=.2, spec=.5, sat=1, bright=1, contrast=0):
    """Scanned public-domain material. `size` = metres covered by one repeat; needs a UV map in metres."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; f = lambda n: next(f'{A}/{slug}/{n}.{e}' for e in ('jpg', 'png') if os.path.exists(f'{A}/{slug}/{n}.{e}'))
    mp = node(nt, 'ShaderNodeMapping', {'Vector': node(nt, 'ShaderNodeTexCoord').outputs['UV'], 'Scale': (1 / size,) * 3, 'Rotation': (0, 0, rot)}).outputs[0]
    tex = lambda n, d: node(nt, 'ShaderNodeTexImage', {'Vector': mp}, image=img(f(n), d)).outputs[0]
    c = node(nt, 'ShaderNodeHueSaturation', {'Color': tex('diff', False), 'Saturation': sat, 'Value': bright}).outputs[0]
    if contrast: c = node(nt, 'ShaderNodeBrightContrast', {'Color': c, 'Contrast': contrast}).outputs[0]
    x = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = 1; nt.links.new(c, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    nt.links.new(node(nt, 'ShaderNodeMath', {0: tex('rough', True), 1: rough}, operation='MULTIPLY', use_clamp=True).outputs[0], b.inputs['Roughness'])
    nt.links.new(node(nt, 'ShaderNodeNormalMap', {'Color': tex('nor', True), 'Strength': nor}).outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coat_rough; b.inputs['Specular IOR Level'].default_value = spec
    return m
def picture(name, path, rough=.5, emit=0, alpha=False, **k):
    """A flat picture on an object: a screen (emit > 0), a print or a label."""
    m = mat(name, rough=rough, **k); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = node(nt, 'ShaderNodeTexImage', image=img(path), extension='EXTEND', interpolation='Cubic')
    if emit:
        b.inputs['Base Color'].default_value = (.004, .004, .005, 1); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
        # an LCD gets darker when seen from the side
        g = node(nt, 'ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; nt.links.new(node(nt, 'ShaderNodeMapRange', {'Value': g, 'From Min': 0, 'From Max': .9, 'To Min': emit, 'To Max': emit * .55}).outputs[0], b.inputs['Emission Strength'])
    else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    return m
def glass(name='glass', tint=(1, 1, 1), rough=0, ior=1.45):
    """Clear glass that lets light through to what stands behind it."""
    m = mat(name, tint, rough, trans=1, ior=ior); nt = m.node_tree; b, out = nt.nodes['Principled BSDF'], nt.nodes['Material Output']; lp = node(nt, 'ShaderNodeLightPath'); f = node(nt, 'ShaderNodeMath', {0: lp.outputs['Is Shadow Ray'], 1: lp.outputs['Is Diffuse Ray']}, operation='MAXIMUM')
    x = node(nt, 'ShaderNodeMixShader', {0: f.outputs[0]}); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(node(nt, 'ShaderNodeBsdfTransparent', {'Color': tuple(.94 * c for c in tint) + (1,)}).outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0]); return m

# ---------- shapes ----------
def obj(name, me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, sharp=35):
    if sharp: me.shade_smooth(); me.set_sharp_from_angle(angle=rad(sharp))
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if m: me.materials.append(m)
    return link(o, parent)
def outline(w, d, r, seg=6):
    r = min(r, w / 2 - 1e-6, d / 2 - 1e-6); p = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        p += [(cx + r * math.cos(rad(a0 + 90 * i / seg)), cy + r * math.sin(rad(a0 + 90 * i / seg))) for i in range(seg + 1)]
    return p
def add_box(bm, w, d, h, r, bev, seg=6, bseg=3, at=(0, 0, 0), low=True):
    """Rounded box standing on `at`; `bev` softens the top (and bottom) rim."""
    x0, y0, z0 = at; vs = [bm.verts.new((x0 + x, y0 + y, z0)) for x, y in outline(w, d, r, seg)]; bot = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[bot])
    top = [v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]
    for v in top: v.co.z += h
    if bev:
        ts, bs = set(top), set(vs); rim = [e for e in bm.edges if (e.verts[0] in ts and e.verts[1] in ts) or (low and e.verts[0] in bs and e.verts[1] in bs)]
        bmesh.ops.bevel(bm, geom=rim, offset=bev, segments=bseg, profile=.5, affect='EDGES', clamp_overlap=True)
def rbox(name, size, r=.005, bev=.001, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=6, bseg=3, low=True, sharp=35):
    bm = bmesh.new(); add_box(bm, *size, r, bev, seg, bseg, low=low); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, m, loc, rot, parent, sharp); w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; return o
def plane(name, w, h, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, cuts=0):
    """Flat rectangle in XY, facing +Z, with the picture filling it."""
    n = cuts + 1; me = bpy.data.meshes.new(name); vs = [((i / n - .5) * w, (j / n - .5) * h, 0) for j in range(n + 1) for i in range(n + 1)]
    me.from_pydata(vs, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); u = me.uv_layers.new(name='UVMap')
    for l in me.loops: x, y, _ = vs[l.vertex_index]; u.data[l.index].uv = (x / w + .5, y / h + .5)
    return obj(name, me, m, loc, rot, parent, 0 if not cuts else 60)
def metric_uv(o, off=(0, 0)):
    """UV map in metres, seen along each face's main direction."""
    me = o.data; u = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = [abs(c) for c in p.normal]; ax = n.index(max(n))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; u.data[li].uv = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y)); u.data[li].uv.x += off[0]; u.data[li].uv.y += off[1]
    return o
def lathe(name, prof, m=None, seg=64, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, sharp=40, smooth=0):
    """Turned shape from (radius, height) points."""
    me = bpy.data.meshes.new(name); vs, fs = [], []; n = len(prof)
    for i in range(seg): a = 2 * math.pi * i / seg; vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg; fs += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me.from_pydata(vs, [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = obj(name, me, m, loc, rot, parent, sharp)
    if smooth: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = smooth
    return o
def cyl(name, r, h, m=None, bev=0, seg=48, **k):
    b = min(bev, r * .9, h * .45); return lathe(name, [(0, 0), (r - b, 0), (r - b * .3, b * .3), (r, b), (r, h - b), (r - b * .3, h - b * .3), (r - b, h), (0, h)] if b else [(0, 0), (r, 0), (r, h), (0, h)], m, seg, **k)
def tube(name, pts, r, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, closed=False):
    """Cable or bent bar through points."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; c.resolution_u = 16
    if smooth:
        s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = min(4, len(pts))
        for q, p in zip(s.points, pts): q.co = (*p, 1)
    else:
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
        for q, p in zip(s.points, pts): q.co = (*p, 1)
    s.use_cyclic_u = closed; o = bpy.data.objects.new(name, c); o.location = loc; o.rotation_euler = rot
    if m: c.materials.append(m)
    return link(o, parent)
def cut(o, *cutters):
    for c in cutters:
        b = o.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = c; c.hide_render = True; c.display_type = 'WIRE'
        while o.modifiers.find(b.name) > 0 and o.modifiers[o.modifiers.find(b.name) - 1].type == 'WEIGHTED_NORMAL': o.modifiers.move(o.modifiers.find(b.name), o.modifiers.find(b.name) - 1)
    return o

# ---------- downloaded models ----------
_seen = {}
def asset(slug, names=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None, centre=True, skip=('wdg_',)):
    """Places a downloaded model (or some of its parts). `names`: part names, or a test function."""
    base = f'{A}/{slug}'
    if slug not in _seen:
        have = set(bpy.data.images)
        with bpy.data.libraries.load(f'{base}/{slug}.blend') as (s, d): d.objects = list(s.objects)
        for i in set(bpy.data.images) - have:
            p = f'{base}/textures/' + os.path.basename(i.filepath.replace('\\', '/'))
            if i.source == 'FILE' and os.path.exists(p): i.filepath = p; i.reload()
        _seen[slug] = [o for o in d.objects if o]
    pick = [o for o in _seen[slug] if o.type in ('MESH', 'CURVE', 'ARMATURE', 'EMPTY') and not o.name.startswith(skip) and (names is None or (names(o.name) if callable(names) else o.name.split('.')[0] in names))]
    root = empty('at_' + slug, loc, rot, parent); root.scale = (scale,) * 3; new = {o: o.copy() for o in pick}; hold = empty('hold_' + slug, parent=root)
    for o, c in new.items():
        link(c); c.hide_render = o.type in ('ARMATURE', 'EMPTY'); c.hide_viewport = False
        if o.parent in new: c.parent = new[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse
        else: c.parent = hold
        for md in c.modifiers:
            if getattr(md, 'object', None) in new: md.object = new[md.object]
        for cn in c.constraints:
            if getattr(cn, 'target', None) in new: cn.target = new[cn.target]
    if centre and names is not None and len(pick) == 1: hold.location = -Vector((pick[0].location.x, pick[0].location.y, 0))
    return root

# ---------- objects ----------
def keyboard_keys(name, layout, size, pitch, gap, height, taper, legends, m_side=(.012, .012, .013), rough=.42, parent=None, loc=(0, 0, 0), backlight=0, dish=False):
    """All key caps as one mesh; the printed letters come from one picture laid over the whole keyboard."""
    bm = bmesh.new(); W, H = size[0] * pitch, size[1] * pitch
    for x, y, w, h, *_ in layout:
        add_box(bm, w * pitch - gap, h * pitch - gap, height, .0016, taper, 4, 3, ((x + w / 2) * pitch - W / 2, H / 2 - (y + h / 2) * pitch, 0), low=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); u = me.uv_layers.new(name='UVMap')
    for l in me.loops: c = me.vertices[l.vertex_index].co; u.data[l.index].uv = (c.x / W + .5, c.y / H + .5)
    m = mat(name, m_side, rough, bump=.25, bump_scale=2600, bump_dist=.00012, smudge=.22, smudge_scale=60); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = node(nt, 'ShaderNodeTexImage', image=img(legends, True), interpolation='Cubic')
    x = node(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(t.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*m_side, 1); x.inputs[7].default_value = (.62, .62, .62, 1); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    if backlight: b.inputs['Emission Color'].default_value = (1, .93, .85, 1); nt.links.new(node(nt, 'ShaderNodeMath', {0: t.outputs[0], 1: backlight}, operation='MULTIPLY').outputs[0], b.inputs['Emission Strength'])
    return obj(name, me, m, loc, (0, 0, 0), parent)
FINISH = {'silver': ((.68, .69, .70), .33), 'grey': ((.27, .275, .285), .36), 'dark': ((.035, .036, .04), .42)}
def laptop(screen, open_deg=108, finish='grey', emit=2.2, backlight=0, loc=(0, 0, 0), rot=0, name='laptop'):
    W, D, H = .3125, .2215, .0112; root = empty(name, (loc[0], loc[1], loc[2] + .0014), (0, 0, rad(rot))); col, ro = FINISH[finish]
    al = mat('aluminium', col, ro, 1 if finish != 'dark' else .55, bump=.18, bump_scale=5200, bump_dist=.00006, smudge=.10, smudge_scale=14); blk = mat('black_plastic', (.010, .010, .011), .45, bump=.2, bump_scale=2000); rub = mat('rubber', (.012, .012, .012), .8)
    body = rbox('base', (W, D, H), .0125, .0016, al, parent=root, seg=10, bseg=4); P = .01813; KW, KH = 15 * P, 6 * P * .985; ky = .0425
    well = rbox('c_well', (KW + .0024, KH + .0024, .01), .004, 0, parent=root, loc=(0, ky, H - .0013), sharp=0); pad = rbox('c_pad', (.1312, .0812, .01), .0052, 0, parent=root, loc=(0, -.0605, H - .0006), sharp=0); lip = rbox('c_lip', (.052, .012, .01), .0055, 0, parent=root, loc=(0, -D / 2 - .0035, H - .0016), sharp=0)
    ports = [rbox(f'c_port{i}', (.02, l, .0031), .0015, 0, parent=root, loc=(s * (W / 2 + .006), y, .0045), rot=(0, 0, 0), sharp=0) for i, (s, y, l) in enumerate(((-1, .078, .0125), (-1, .058, .0094), (-1, .042, .0094), (1, .078, .0150), (1, .054, .0094)))]
    cut(body, well, pad, lip, *ports)
    rbox('well_floor', (KW + .003, KH + .003, .0004), .004, 0, blk, parent=root, loc=(0, ky, H - .00145)); rbox('port_dark', (W - .012, .06, .0036), .001, 0, blk, parent=root, loc=(0, .062, .0042))
    keyboard_keys('keys', keys.LAPTOP, keys.LAPTOP_SIZE, P, .0026, .0015, .00035, 'keys_laptop.png', parent=root, loc=(0, ky, H - .00125), backlight=backlight).scale = (1, .985, 1)
    rbox('trackpad', (.1304, .0804, .0005), .0050, .00012, mat('pad', tuple(c * .96 for c in col), ro + .02, 1 if finish != 'dark' else .4, smudge=.16, smudge_scale=26), parent=root, loc=(0, -.0605, H - .00055))
    if finish != 'dark':
        for s in (-1, 1): plane('speaker', .0105, KH * .92, picture('holes', 'holes.png', .6, alpha=True), (s * (W / 2 - .0098), ky, H + .00004), parent=root)
    for x in (-1, 1):
        for y in (-1, 1): cyl('foot', .007, .0016, rub, .0004, parent=root, loc=(x * (W / 2 - .025), y * (D / 2 - .022), -.0014))
    hinge = empty('hinge', (0, D / 2 - .0045, H - .0002), (rad(open_deg - 90), 0, 0), root)   # lid stands along local Z, its picture side faces -Y
    cyl('hinge_bar', .0044, .214, blk, .0004, parent=hinge, loc=(-.107, 0, 0), rot=(0, rad(90), 0)); LH = .2175; t = .0046
    rbox('lid', (W, LH, t), .0125, .0012, al, parent=hinge, loc=(0, t, LH / 2 + .0035), rot=(rad(90), 0, 0), seg=10)
    rbox('seal', (W - .0014, LH - .0014, .0005), .0118, .0002, rub, parent=hinge, loc=(0, .0002, LH / 2 + .0035), rot=(rad(90), 0, 0), seg=10)
    rbox('bezel', (W - .0044, LH - .0044, .0004), .0102, .0001, mat('bezel', (.004, .004, .0045), .09, smudge=.10, smudge_scale=18), parent=hinge, loc=(0, -.0002, LH / 2 + .0035), rot=(rad(90), 0, 0), seg=10)
    s = plane('screen', .3015, .1885, picture('screen', screen, .10, emit, smudge=.12, smudge_scale=16), (0, -.00068, LH / 2 + .0055), (rad(90), 0, 0), hinge)
    cyl('webcam', .0013, .00012, mat('lens', (.002, .002, .004), .03), parent=hinge, loc=(0, -.00065, LH + .0009), rot=(rad(90), 0, 0)); root['screen'] = s.name; return root
def monitor(screen, w=.597, h=.336, emit=2.2, loc=(0, 0, 0), rot=0, tilt=4, height=.10, touch=False):
    root = empty('monitor', loc, (0, 0, rad(rot))); blk = mat('mon_plastic', (.014, .014, .015), .48, bump=.3, bump_scale=1500, bump_dist=.0002, smudge=.12); met = mat('mon_metal', (.045, .046, .05), .38, .8, smudge=.12); b = .0055; chin = .014 if not touch else .0055
    head = empty('head', (0, 0, height + h / 2 + chin), (rad(-tilt), 0, 0), root)
    rbox('shell', (w + 2 * b, h + b + chin, .012), .006, .0014, blk, parent=head, loc=(0, .0125, (b - chin) / 2), rot=(rad(90), 0, 0)); rbox('back', (w * .62, h * .6, .03), .03, .008, blk, parent=head, loc=(0, .042, -.03), rot=(rad(90), 0, 0))
    s = plane('screen', w, h, picture('screen', screen, .32, emit, smudge=.1, smudge_scale=9), (0, .0002, 0), (rad(90), 0, 0), head); rbox('led', (.006, .0014, .0004), .0006, 0, mat('led', (.1, .1, .1), emit=(.9, .95, 1), estr=.9), parent=head, loc=(w / 2 - .02, .0002, -h / 2 - chin * .55), rot=(rad(90), 0, 0))
    rbox('neck', (.055, .016, height + .13), .006, .002, met, parent=root, loc=(0, .050, .004)); rbox('foot', (.25, .19, .008), .02, .002, met, parent=root, loc=(0, .025, 0)); root['screen'] = s.name; return root
def desk_keyboard(loc=(0, 0, 0), rot=0, backlight=0):
    root = empty('keyboard', loc, (rad(3.2), 0, rad(rot))); P = .0190; w, h = keys.DESKTOP_SIZE; blk = mat('kb_case', (.018, .018, .02), .5, bump=.3, bump_scale=1400, bump_dist=.0002)
    c = rbox('case', (w * P + .014, h * P + .014, .014), .007, .002, blk, parent=root, seg=8); cut(c, rbox('c_kb', (w * P + .002, h * P + .002, .02), .003, 0, parent=root, loc=(0, 0, .0095), sharp=0))
    keyboard_keys('kb_keys', keys.DESKTOP, keys.DESKTOP_SIZE, P, .0030, .0072, .0016, 'keys_desktop.png', parent=root, loc=(0, 0, .0102), backlight=backlight); return root
def mouse(loc=(0, 0, 0), rot=0, col=(.016, .016, .018)):
    root = empty('mouse', loc, (0, 0, rad(rot))); n, k = 48, 28; vs, fs = [], []
    for j in range(k + 1):
        v = j / k * math.pi / 2
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); e = .84; x = .0305 * math.copysign(abs(c) ** e, c); y = .0575 * math.copysign(abs(s) ** e, s); f = math.cos(v) ** .55; x *= f * (1 - .08 * math.cos(a * 2)); y *= f; z = .037 * math.sin(v) ** .85 * (1 - .32 * ((y / .0575) - .05) ** 2 * 1.2); vs.append((x, y, z))
    for j in range(k):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new('mouse'); me.from_pydata(vs, [], fs); o = obj('mouse_body', me, mat('mouse', col, .42, bump=.25, bump_scale=2200, bump_dist=.00012, smudge=.15), parent=root, sharp=60)
    cut(o, rbox('c_seam', (.0007, .058, .05), .0003, 0, parent=root, loc=(0, .034, .012), sharp=0), rbox('c_wheel', (.0085, .022, .03), .004, 0, parent=root, loc=(0, .030, .022), sharp=0))
    cyl('wheel', .0105, .0062, mat('wheel', (.02, .02, .02), .75), .0012, parent=root, loc=(-.0031, .030, .0262), rot=(0, rad(90), 0)); return root
def mug(loc=(0, 0, 0), rot=0, col=(.72, .70, .67), r=.040, h=.092, coffee=True, inner=None):
    root = empty('mug', loc, (0, 0, rad(rot))); gl = mat('ceramic', col, .22, coat=.5, coat_rough=.06, bump=.12, bump_scale=60, bump_dist=.0006); t = .0036
    lathe('mug_body', [(0, .003), (r * .80, .003), (r * .84, 0), (r * .92, .0015), (r * .985, .008), (r, .02), (r, h - .002), (r - t * .35, h), (r - t * .75, h - .0004), (r - t, h - .003), (r - t, .012), (r - t - .006, .0065), (0, .006)], gl, 96, parent=root, smooth=1, sharp=0)
    pts = [(r - .002, 0, h * .80), (r + .012, 0, h * .84), (r + .030, 0, h * .74), (r + .031, 0, h * .46), (r + .016, 0, h * .24), (r - .002, 0, h * .22)]; c = tube('mug_handle', pts, .0052, gl, root)
    if coffee: lathe('coffee', [(0, h * .80), (r - t - .0012, h * .80), (r - t, h * .806)], mat('coffee', (.030, .011, .004), .06, sss=.0), 64, parent=root, sharp=0)
    return root
def notebook(size=(.148, .21, .014), col=(.030, .032, .038), loc=(0, 0, 0), rot=0, band=True, m=None):
    root = empty('notebook', loc, (0, 0, rad(rot))); w, d, h = size; cv = m or mat('cover', col, .55, bump=.5, bump_scale=700, bump_dist=.0004, smudge=.14); pg = mat('pages', (.70, .66, .57), .8, bump=.5, bump_scale=3000, bump_dist=.0003)
    rbox('cover_a', (w, d, .0016), .006, .0005, cv, parent=root); rbox('pages', (w - .005, d - .005, h - .0032), .005, .0002, pg, parent=root, loc=(.0008, 0, .0016)); rbox('cover_b', (w, d, .0016), .006, .0005, cv, parent=root, loc=(0, 0, h - .0016)); rbox('spine', (.0035, d, h), .0016, .0008, cv, parent=root, loc=(-w / 2 + .0012, 0, 0))
    if band: rbox('band', (.0055, d + .0008, h + .0008), .0004, .0002, mat('band', (.012, .012, .013), .8), parent=root, loc=(w / 2 - .018, 0, -.0004))
    return root

# ---------- light, camera, render ----------
def area(loc, target, size, power, temp=5500, name='area', spread=180, col=None, vis=False):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size if isinstance(size, tuple) else (size, size); l.energy = power; l.spread = rad(spread); l.use_temperature = True; l.temperature = temp
    if col: l.use_temperature = False; l.color = col
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = vis; return link(o)
def bulb(loc, power, temp=2900, r=.03, name='bulb', parent=None):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.shadow_soft_size = r; l.use_temperature = True; l.temperature = temp; o = bpy.data.objects.new(name, l); o.location = loc; o.visible_camera = False; return link(o, parent)
def world(hdri=None, strength=1.0, rot=0, colour=(.02, .022, .03), seen=False):
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = strength
    if hdri:
        mp = node(nt, 'ShaderNodeMapping', {'Vector': node(nt, 'ShaderNodeTexCoord').outputs['Generated'], 'Rotation': (0, 0, rad(rot))}); e = node(nt, 'ShaderNodeTexEnvironment', {'Vector': mp.outputs[0]}, image=img(f'{A}/{hdri}/{hdri}.hdr')); nt.links.new(e.outputs[0], bg.inputs[0])
    else: bg.inputs[0].default_value = (*colour, 1)
    w.cycles_visibility.camera = seen; return w
def camera(loc, target, lens=55, fstop=4, focus=None, roll=0, shift=(0, 0), blades=9):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36; c.clip_start = .02; c.clip_end = 400; c.shift_x, c.shift_y = shift; o = link(bpy.data.objects.new('cam', c)); o.location = loc; d = Vector(target) - Vector(loc); q = d.to_track_quat('-Z', 'Y'); o.rotation_euler = (q @ Euler((0, 0, rad(roll))).to_quaternion()).to_euler()
    if fstop: f = Vector(focus or target) - Vector(loc); c.dof.use_dof = True; c.dof.focus_distance = f.dot(d.normalized()); c.dof.aperture_fstop = fstop; c.dof.aperture_blades = blades; c.dof.aperture_rotation = .3
    bpy.context.scene.camera = o; return o
def render(name, res=(1600, 1040), samples=128, scale=None, exposure=0, look='AgX - Medium High Contrast', noise=.02, bounces=8, clamp=6, bloom=.0, view='AgX'):
    """Preview with `-- preview`, else full size. Writes out/<name>.png."""
    s = bpy.context.scene; args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; quick = 'preview' in args; r = s.render; r.engine = 'CYCLES'; cy = s.cycles; cy.device = 'CPU'; cy.samples = 24 if quick else min(samples, 28); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .12 if quick else noise; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 5 if quick else min(bounces, 6); cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.transparent_max_bounces = 12; cy.sample_clamp_indirect = clamp; cy.caustics_reflective = cy.caustics_refractive = False; cy.blur_glossy = .5; cy.use_light_tree = True
    r.resolution_x, r.resolution_y = res; r.resolution_percentage = scale or (round(72000 / res[0]) if quick else 100); r.threads_mode = 'FIXED'; r.threads = 4; r.use_persistent_data = False; s.view_settings.view_transform = view; s.view_settings.look = look if view == 'AgX' else 'None'; s.view_settings.exposure = exposure; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGB'
    # The clean-up filter softens small letters, so screens are taken from the unfiltered picture.
    vl = s.view_layers[0]; vl.cycles.denoising_store_passes = True; vl.use_pass_cryptomatte_object = True; vl.pass_cryptomatte_depth = 4; s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
    vl.use_pass_emit = vl.use_pass_glossy_direct = vl.use_pass_glossy_indirect = vl.use_pass_glossy_color = True
    a = nt.nodes.new('CompositorNodeRLayers'); c = nt.nodes.new('CompositorNodeComposite'); last = a.outputs['Image']; out = lambda *n: next(a.outputs[k] for k in n if k in a.outputs)
    def mix(kind, x, y, fac=1.0):
        n = nt.nodes.new('CompositorNodeMixRGB'); n.blend_type = kind; n.inputs[0].default_value = 1
        if not isinstance(fac, float): nt.links.new(fac, n.inputs[0])
        nt.links.new(x, n.inputs[1]); nt.links.new(y, n.inputs[2]); return n.outputs[0]
    def matte(start):
        names = [o.name for o in s.objects if o.name.startswith(start)]
        if not names: return None
        y = nt.nodes.new('CompositorNodeCryptomatteV2'); y.source = 'RENDER'; y.scene = s; y.layer_name = vl.name + '.CryptoObject'; y.matte_id = ','.join(names); return y.outputs['Matte']
    screens, prints = matte('screen'), matte('print')
    if screens:    # the glowing picture itself has no noise; only the reflections on the glass are cleaned up
        d = nt.nodes.new('CompositorNodeDenoise'); nt.links.new(mix('MULTIPLY', mix('ADD', out('GlossDir', 'Glossy Direct'), out('GlossInd', 'Glossy Indirect')), out('GlossCol', 'Glossy Color')), d.inputs[0]); last = mix('MIX', last, mix('ADD', out('Emit', 'Emission'), d.outputs[0]), screens)
    if prints: last = mix('MIX', last, a.outputs['Noisy Image'], prints)
    if bloom:
        g = nt.nodes.new('CompositorNodeGlare'); g.glare_type = 'BLOOM'; g.quality = 'HIGH'
        for k, v in {'Threshold': 1.2, 'Strength': bloom, 'Size': .55}.items():
            if k in g.inputs: g.inputs[k].default_value = v
        nt.links.new(last, g.inputs[0]); last = g.outputs[0]
    nt.links.new(last, c.inputs[0])
    r.use_simplify = True; cy.texture_limit_render = '1024' if quick else '2048'     # keeps memory use low
    r.filepath = f'{O}/{name}{"_preview" if quick else ""}.png'; bpy.ops.render.render(write_still=True); print('RENDERED', r.filepath)
