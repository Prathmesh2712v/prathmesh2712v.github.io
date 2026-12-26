"""Invented 3D people (Microsoft Rocketbox, MIT licence) in sitting, standing and drinking poses."""
from common import *
PEOPLE = ROOT + '/people/rb'; _pose = {}
def _import(path):
    bpy.ops.preferences.addon_enable(module='io_scene_fbx'); old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_anim=True, ignore_leaf_bones=False, automatic_bone_orientation=False); return [o for o in bpy.data.objects if o not in old]
def person(name, pose=None, frame=10, loc=(0, 0, 0), rot=0, scale=1.0, tweak=None, helmet=(1, .52, .03)):
    """`rot` 0 looks towards -Y. `tweak`: {bone name: (x, y, z) degrees} on top of the pose."""
    new = _import(f'{PEOPLE}/{name}/{name}.fbx'); arm = next(o for o in new if o.type == 'ARMATURE'); mesh = [o for o in new if o.type == 'MESH']
    for o in mesh:
        for s in o.material_slots:
            m = s.material; key = m.name.lower(); part = next((k for k in ('head', 'opacity', 'helmet', 'tools') if k in key), 'body'); files = os.listdir(f'{PEOPLE}/{name}'); f = lambda k: next((f'{PEOPLE}/{name}/{x}' for x in files if part in x and k in x), None)
            m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = .52 if part == 'head' else .8; b.inputs['Specular IOR Level'].default_value = .35 if part == 'head' else .2
            c = node(nt, 'ShaderNodeTexImage', image=img(f('color'))); col = c.outputs[0]
            if part == 'helmet': x = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = 1; nt.links.new(col, x.inputs[6]); x.inputs[7].default_value = (*helmet, 1); col = x.outputs[2]; b.inputs['Roughness'].default_value = .28; b.inputs['Specular IOR Level'].default_value = .5
            nt.links.new(col, b.inputs['Base Color'])
            if part == 'opacity': nt.links.new(c.outputs[1], b.inputs['Alpha'])
            if part == 'head': b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.012, .004, .002)
            if f('normal') and part != 'opacity': nt.links.new(node(nt, 'ShaderNodeNormalMap', {'Color': node(nt, 'ShaderNodeTexImage', image=img(f('normal'), True)).outputs[0], 'Strength': .8}).outputs[0], b.inputs['Normal'])
    if pose:
        # Turn every bone as in the pose file; bone lengths stay those of this person, only the hips move.
        if pose not in _pose:
            x = _import(f'{PEOPLE}/poses/{pose}.fbx'); _pose[pose] = next(o for o in x if o.type == 'ARMATURE')
            for o in x: o.hide_render = True; o.location = (0, 0, -50)
        src = _pose[pose]; bpy.context.scene.frame_set(frame); bpy.context.view_layer.update(); arm.animation_data_clear(); done = {}
        for b in arm.pose.bones:   # parents come before children
            q = b.parent; base = done[q.name] @ q.bone.matrix_local.inverted() @ b.bone.matrix_local if q else b.bone.matrix_local.copy(); basis = Matrix()
            if b.name in src.pose.bones:
                want = src.pose.bones[b.name].matrix; r = (base.to_3x3().normalized().inverted() @ want.to_3x3().normalized()).to_4x4(); basis = r
                if not q: basis = Matrix.Translation(base.inverted() @ want.translation) @ r
            b.matrix_basis = basis; done[b.name] = base @ basis
    for bone, r in (tweak or {}).items(): b = arm.pose.bones[bone]; b.matrix_basis = b.matrix_basis @ Euler([rad(v) for v in r]).to_matrix().to_4x4()
    root = empty('person_' + name, loc, (0, 0, rad(rot))); root.scale = (scale,) * 3
    for o in new:
        if o.parent is None: m = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_basis = m
    bpy.context.view_layer.update(); return root, arm
def bone_at(arm, bone, tail=False): b = arm.pose.bones[bone]; return arm.matrix_world @ (b.tail if tail else b.head)
def aim(arm, bone, child, direction, roll=0):
    """Turns a bone so that it points along a world direction, then rolls it around that direction (degrees)."""
    bpy.context.view_layer.update(); b, c = arm.pose.bones[bone], arm.pose.bones[child]; W = arm.matrix_world.to_3x3().normalized(); v = (c.head - b.head).normalized(); t = (W.inverted() @ Vector(direction)).normalized()
    q = Matrix.Rotation(rad(roll), 3, t) @ v.rotation_difference(t).to_matrix(); h = b.head.copy(); b.matrix = Matrix.Translation(h) @ q.to_4x4() @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
