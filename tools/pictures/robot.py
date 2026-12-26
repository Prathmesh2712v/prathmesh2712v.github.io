"""The weeding robot: steel frame on four driven wheels, electronics case, solar panel, camera and laser head (own model)."""
from common import *
def wheel(parent, loc, side, R=.205, W=.098):
    r = empty('wheel', loc, (0, rad(90 * side), 0), parent)      # local Z = axle, pointing outwards
    rub = mat('tyre', (.016, .015, .014), .82, bump=.5, bump_scale=160, bump_dist=.0015, worn=(.20, .115, .062), worn_scale=7); h = W / 2
    lathe('tyre', [(.118, -h * .80), (.150, -h), (R - .030, -h * .98), (R - .014, -h * .72), (R - .010, 0), (R - .014, h * .72), (R - .030, h * .98), (.150, h), (.118, h * .80)], rub, 96, parent=r)
    n = 17; bm = bmesh.new()
    for i in range(n):
        for s in (-1, 1):
            q = bmesh.new(); add_box(q, .021, W * .60, .030, .003, .004, 2, 2); me = bpy.data.meshes.new('l'); a = 2 * math.pi * (i + (.5 if s > 0 else 0)) / n
            M = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((R - .026, 0, s * W * .235)) @ Matrix.Rotation(rad(90), 4, 'Y') @ Matrix.Rotation(rad(90), 4, 'Z') @ Matrix.Rotation(rad(34 * s), 4, 'Z'); q.transform(M); q.to_mesh(me); q.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('lugs'); bm.to_mesh(me); bm.free(); obj('lugs', me, rub, parent=r)
    rim = mat('rim', (.72, .20, .035), .42, .1, coat=.25, coat_rough=.2, worn=(.30, .17, .09), worn_scale=5); lathe('rim', [(0, .012), (.040, .012), (.052, .004), (.092, -.004), (.104, .010), (.119, h * .84), (.124, h * .84), (.121, h * .6), (.112, 0), (.112, -h * .8), (0, -h * .8)], rim, 72, parent=r)
    st = mat('steel', (.42, .42, .43), .35, 1, smudge=.15); cyl('hub', .034, .030, mat('hub', (.03, .03, .032), .45, .4), .004, parent=r, loc=(0, 0, .010)); cyl('cap', .017, .008, st, .002, parent=r, loc=(0, 0, .040))
    for i in range(5): a = 2 * math.pi * i / 5; cyl('nut', .0065, .010, st, .001, 6, parent=r, loc=(.047 * math.cos(a), .047 * math.sin(a), .006)); cyl('hole', .0125, .004, mat('hole', (.004, .004, .004), 1), 0, 32, parent=r, loc=(.078 * math.cos(a + .6), .078 * math.sin(a + .6), -.0035))
    return r
def robot(loc=(0, 0, 0), rot=0, aim_at=(.05, -.70, .03), wheel_z=lambda x, y: 0):
    R = empty('robot', loc, (0, 0, rad(rot))); gr = mat('graphite', (.030, .032, .036), .42, .3, bump=.4, bump_scale=700, bump_dist=.0005, smudge=.14, smudge_scale=10, worn=(.075, .055, .040), worn_scale=6)
    wh = mat('white_paint', (.62, .62, .59), .32, coat=.35, coat_rough=.12, smudge=.12, smudge_scale=7, worn=(.44, .38, .31), worn_scale=4); org = mat('orange_paint', (.78, .19, .025), .34, coat=.35, coat_rough=.12, smudge=.1, smudge_scale=7); st = mat('steel2', (.45, .45, .46), .32, 1, smudge=.15); blk = mat('blk', (.012, .012, .013), .5, bump=.3, bump_scale=900, bump_dist=.0003); Z, TX, TY = .655, .62, .43
    tubez = lambda x, y, z, w, d, h, m=gr: rbox('tube', (w, d, h), .006, .003, m, (x, y, z), parent=R)
    for s in (-1, 1): tubez(s * .50, 0, Z, .045, 1.16, .045); tubez(s * .255, 0, Z + .001, .03, .92, .03)
    for y in (-TY, 0, TY): tubez(0, y, Z + .002, .98, .042, .042)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * TX, sy * TY; dz = wheel_z(x, y); wheel(R, (x, y, .200 + dz), sx); ix = sx * (TX - .098)
            rbox('leg', (.040, .070, Z - .16 - dz), .007, .003, gr, (ix, y, .165 + dz), parent=R); cyl('gear', .052, .055, blk, .006, parent=R, loc=(ix - sx * .075, y, .200 + dz), rot=(0, rad(90 * sx), 0)); cyl('motor', .040, .085, mat('motor', (.05, .05, .055), .4, .5), .004, parent=R, loc=(ix - sx * .150, y, .200 + dz), rot=(0, rad(90 * sx), 0)); cyl('axle', .015, .12, st, .001, parent=R, loc=(ix - sx * .01, y, .200 + dz), rot=(0, rad(90 * sx), 0))
            rbox('plate', (.012, .13, .10), .008, .002, st, (ix + sx * .024, y, Z - .06), parent=R)
            for a, b in ((-.045, -.03), (.045, -.03), (-.045, .025), (.045, .025)): cyl('bolt', .0075, .007, st, .0015, 6, parent=R, loc=(ix + sx * .030, y + a, Z - .012 + b), rot=(0, rad(90 * sx), 0))
            cyl('steer', .048, .115, blk, .006, parent=R, loc=(ix - sx * .022, y, Z + .045)); cyl('steer_cap', .040, .012, org, .004, parent=R, loc=(ix - sx * .022, y, Z + .160))
            tube('hose', [(ix - sx * .200, y, .232 + dz), (ix - sx * .215, y * .97, .285 + dz), (ix - sx * .16, y * .80, .45), (ix - sx * .20, y * .62, Z + .02), (sx * .24, y * .5, Z + .06)], .0085, blk, R)
    # electronics case
    B = empty('case', (0, .03, Z + .048), parent=R); rbox('case_low', (.60, .80, .135), .035, .010, wh, parent=B, seg=8, bseg=4); rbox('case_gap', (.585, .785, .02), .03, .002, blk, (0, 0, .130), parent=B); rbox('case_lid', (.61, .81, .050), .038, .014, org, (0, 0, .144), parent=B, seg=8, bseg=4)
    plane('print_a', .27, .0675, picture('dec', 'trunna.png', .4, alpha=True), (0, -.4008, .066), (rad(90), 0, 0), B); plane('print_b', .32, .08, bpy.data.materials['dec'], (-.3008, .0, .068), (rad(90), 0, rad(-90)), B); plane('print_c', .32, .08, bpy.data.materials['dec'], (.3008, .0, .068), (rad(90), 0, rad(90)), B)
    for s in (-1, 1):
        for i in range(7): rbox('vent', (.004, .034, .006), .002, 0, blk, (s * .300, .235 + i * .0, .030 + i * .013), parent=B)
        for y in (-.30, .30): rbox('latch', (.012, .035, .045), .003, .002, st, (s * .306, y, .118), parent=B)
    cyl('stop_base', .030, .020, mat('yel', (.85, .55, .02), .4), .003, parent=B, loc=(.215, -.335, .193)); cyl('stop', .021, .022, mat('red', (.62, .02, .015), .3, coat=.4), .008, parent=B, loc=(.215, -.335, .213))
    # solar panel on four posts
    P = empty('panel', (0, .06, Z + .345), (rad(5), 0, 0), R)
    for x in (-.26, .26):
        for y in (-.30, .30): rbox('post', (.024, .024, .13), .003, .001, gr, (x, .05 + y, Z + .235), parent=R)
    rbox('pan_frame', (.90, .98, .032), .004, .002, mat('alu', (.56, .57, .58), .36, 1, smudge=.12), parent=P); plane('pan_cells', .872, .952, picture('solar', 'solar.png', .10, coat=1, coat_rough=.03, smudge=.08, smudge_scale=6), (0, 0, .0325), parent=P)
    cyl('gnss_pole', .010, .17, gr, .001, parent=R, loc=(.36, .56, Z + .30)); lathe('gnss', [(0, 0), (.060, 0), (.064, .010), (.060, .030), (.035, .050), (0, .056)], mat('dome', (.66, .66, .64), .35, coat=.3), 56, (.36, .56, Z + .47), parent=R, smooth=1); cyl('whip', .0028, .30, blk, .0005, parent=R, loc=(-.38, .56, Z + .30)); cyl('beacon', .020, .045, mat('beacon', (.05, .7, .2), .3, emit=(.08, 1, .3), estr=2.2), .006, parent=R, loc=(-.30, .52, Z + .385))
    # camera and lights on the front beam, laser head under it
    F = empty('front', (0, -.600, Z), parent=R); rbox('beam', (.62, .040, .040), .005, .002, gr, parent=F)
    for s in (-1, 1): rbox('arm', (.030, .20, .030), .004, .002, gr, (s * .255, .10, .005), parent=F); L = empty('lamp', (s * .215, -.030, -.030), (rad(28), 0, 0), F); rbox('lamp_box', (.135, .040, .034), .006, .003, blk, parent=L); rbox('lamp_led', (.118, .024, .003), .004, 0, mat('ledbar', (1, 1, 1), .4, emit=(1, .97, .9), estr=7), (0, 0, -.003), parent=L)
    rbox('cam_box', (.066, .058, .090), .008, .003, mat('cam_body', (.10, .10, .105), .35, .7), (0, -.052, -.040), parent=F, seg=6); cyl('cam_lens', .023, .044, blk, .003, parent=F, loc=(0, -.052, -.084)); cyl('cam_glass', .017, .002, mat('lensg', (.004, .004, .02), .02, coat=1, coat_rough=.02), .0005, parent=F, loc=(0, -.052, -.0855)); tube('cam_cable', [(0, -.030, .045), (0, -.01, .085), (.05, .10, .075), (.10, .20, .085)], .0045, blk, F)
    H = empty('laser', (0, -.455, Z - .175), parent=R); body = mat('anod', (.022, .023, .026), .36, .75, bump=.2, bump_scale=900, bump_dist=.0002); rbox('l_body', (.135, .150, .125), .008, .003, body, parent=H, seg=6)
    for i in range(9): rbox('fin', (.150, .0035, .085), .001, .0005, body, (0, -.058 + i * .0145, .022), parent=H)
    rbox('l_mount', (.09, .09, .06), .004, .002, gr, (0, 0, .120), parent=H); plane('print_l', .060, .056, picture('ll', 'laser_label.png', .45), (0, -.0765, .066), (rad(90), 0, 0), H)
    a = Vector(aim_at) - Vector((0, -.455, Z - .200)); T = empty('turret', (0, 0, -.025), parent=H); T.rotation_euler = a.to_track_quat('-Z', 'Y').to_euler(); cyl('t_ring', .046, .028, body, .004, parent=H, loc=(0, 0, -.026)); cyl('t_head', .030, .060, body, .004, parent=T, loc=(0, 0, -.056)); cyl('t_glow', .0085, .002, mat('glow', (1, .05, .03), .4, emit=(1, .06, .03), estr=22), 0, parent=T, loc=(0, 0, -.0575))
    tube('l_cable', [(.045, .06, .12), (.09, .12, .15), (.12, .22, .22), (.10, .30, .24)], .006, blk, H); R['muzzle'] = tuple(Vector((0, -.455, Z - .200)) + a.normalized() * .058); return R
def beam(start_, end, r=.0016):
    """Thin line of red light with a soft glow around it, and the bright spot where it meets the stem."""
    s, e = Vector(start_), Vector(end); d = e - s
    for name, rad_, col, power, share in (('beam', r * .8, (1, .008, .005, 1), 1.9, .95), ('beam_glow', r * 2.4, (1, .003, .001, 1), 1.1, .36)):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); em = node(nt, 'ShaderNodeEmission', {'Color': col, 'Strength': power}); x = node(nt, 'ShaderNodeMixShader', {0: share})
        nt.links.new(node(nt, 'ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); nt.links.new(em.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); b = cyl(name, rad_, d.length, m, 0, 16, loc=s); b.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); b.visible_shadow = b.visible_diffuse = False
    lathe('spot', [(0, -.004), (.003, -.0028), (.004, 0), (.003, .0028), (0, .004)], mat('spot', (1, .1, .05), .5, emit=(1, .05, .03), estr=5), 16, e, smooth=1); l = bulb(e + Vector((0, -.01, .022)), .55, 2000, .006, 'spot_light'); l.data.use_temperature = False; l.data.color = (1, .10, .05); return b