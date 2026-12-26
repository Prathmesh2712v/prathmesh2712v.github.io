"""Small computer board with an AI add-on board, and a little camera module (own models, no brand marks)."""
from common import *
MM = .001
def _m():
    g = bpy.data.materials
    return dict(tin=g.get('tin') or mat('tin', (.62, .62, .63), .30, 1, bump=.12, bump_scale=900, bump_dist=.0002, smudge=.1), blk=g.get('chip') or mat('chip', (.012, .012, .013), .48, bump=.25, bump_scale=3000, bump_dist=.00008), gold=g.get('gold') or mat('gold', (.78, .55, .20), .25, 1), plastic=g.get('plastic') or mat('plastic', (.010, .010, .011), .38), white=g.get('wplastic') or mat('wplastic', (.62, .62, .58), .45), blue=g.get('usb3') or mat('usb3', (.01, .07, .38), .4))
def box(p, x, y, z, w, d, h, m, r=.2, b=.08): return rbox('part', (w * MM, d * MM, h * MM), r * MM, b * MM, m, (x * MM, y * MM, z * MM), parent=p, seg=3, bseg=2)
def board(p, name, w, d, tex, z, side=(.02, .10, .05)):
    m = picture(tex, tex + '.png', .32, coat=.35, coat_rough=.15); s = mat(tex + '_edge', side, .5); o = rbox(name, (w * MM, d * MM, 1.4 * MM), 3 * MM, .1 * MM, s, (0, 0, z * MM), parent=p); plane(name + '_top', (w - .3) * MM, (d - .3) * MM, m, (0, 0, (z + 1.42) * MM), parent=p); return o
def smd(p, n, area_, z, seed, avoid=()):
    """Tiny resistors and capacitors, all in three meshes."""
    r = random.Random(seed); M = _m(); kinds = [(M['blk'], bmesh.new()), (mat('cap', (.30, .17, .08), .5), bmesh.new()), (M['tin'], bmesh.new())]; x0, y0, x1, y1 = area_
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if any(a <= x <= c and b <= y <= d for a, b, c, d in avoid): continue
        k = r.choice((0, 0, 1, 1, 1)); L, W, H = r.choice(((1.0, .5, .4), (1.6, .8, .6), (2.0, 1.2, .8), (.6, .3, .3))); t = r.random() < .5; w, d = (L, W) if t else (W, L); add_box(kinds[k][1], w * MM, d * MM, H * MM, .02 * MM, 0, 1, 1, (x * MM, y * MM, z * MM))
        for s in (-1, 1): add_box(kinds[2][1], (w * .24 if t else w) * MM * 1.03, (d if t else d * .24) * MM * 1.03, H * MM * 1.03, .01 * MM, 0, 1, 1, ((x + (s * w * .38 if t else 0)) * MM, (y + (0 if t else s * d * .38)) * MM, z * MM))
    for m, b in kinds: bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('smd'); b.to_mesh(me); b.free(); obj('smd', me, m, parent=p, sharp=0)
def pins(p, x, y, z, nx, ny, h, m, pitch=2.54, t=.64):
    b = bmesh.new()
    for i in range(nx):
        for j in range(ny): add_box(b, t * MM, t * MM, h * MM, .05 * MM, .15 * MM, 1, 1, ((x + (i - (nx - 1) / 2) * pitch) * MM, (y + (j - (ny - 1) / 2) * pitch) * MM, z * MM))
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('pins'); b.to_mesh(me); b.free(); return obj('pins', me, m, parent=p, sharp=0)
def pi(loc=(0, 0, 0), rot=0, hat=True, scale=1.0):
    """Main board 85 x 56 mm; connectors on the +X end, add-on board with an AI module on top."""
    M = _m(); p = empty('pi', loc, (0, 0, rad(rot))); p.scale = (scale,) * 3; z0 = 5.0; board(p, 'pcb', 85, 56, 'pcb_main', z0); t = z0 + 1.42
    for y, h, blue in ((-9.5, 15.6, True), (8.5, 15.6, False)):     # stacked USB sockets
        box(p, 36.4, y, t, 17.4, 14.6, h, M['tin'], .5, .3)
        for k in (0, 1): box(p, 45.0, y, t + 1.6 + k * 7.0, .5, 12.0, 4.9, M['plastic'], .2, .05); box(p, 45.1, y, t + 3.4 + k * 7.0, .5, 10.6, 1.5, M['blue'] if blue else M['white'], .1, .02)
    box(p, 35.2, 25.6 - 8.0 + 1.2, t, 0.1, 0.1, .1, M['tin'])
    box(p, 34.8, -24.0 + 1.2, t, 21.0, 9.6, 13.4, M['tin'], .5, .3); box(p, 45.2, -22.8, t + 2.0, .4, 8.4, 9.4, M['plastic'], .2, .05)
    box(p, -31.6, -26.4, t, 9.0, 7.4, 3.2, M['tin'], 1.2, .3)                                   # power socket
    for x in (-17.4, -4.0): box(p, x, -26.0, t, 6.6, 7.4, 3.2, M['tin'], .5, .3)                 # small display sockets
    box(p, -8.0, 24.6, t, 51.0, 5.0, 2.5, M['plastic'], .2, .1); pins(p, -8.0, 24.6, t, 20, 2, 9.0, M['gold'])
    box(p, -13.0, 1.0, t, 15.0, 15.0, 1.5, M['tin'], .4, .15); box(p, 5.5, 2.0, t, 14.0, 12.0, 1.1, M['blk']); box(p, -30.0, 4.0, t, 9.0, 9.0, .9, M['blk']); box(p, 18.0, -6.0, t, 8.0, 8.0, .9, M['blk']); smd(p, 420, (-40, -20, 26, 21), t, 4, [(-21, -7, -5, 9), (-2, -4, 13, 8), (-35, -1, -25, 9), (13.5, -10.5, 22.5, -1.5)])
    if hat:
        zh = t + 12.6; h = empty('hat', (-10 * MM, 0, zh * MM), parent=p); board(h, 'hat_pcb', 65, 56, 'pcb_hat', 0, (.015, .08, .045)); u = 1.42
        for x in (-29, 29):
            for y in (-24.5, 24.5): cyl('spacer', 2.6 * MM, 12.6 * MM, M['gold'], .2 * MM, 6, parent=h, loc=(x * MM, y * MM, -12.6 * MM)); cyl('screw', 2.7 * MM, 1.6 * MM, M['tin'], .5 * MM, 24, parent=h, loc=(x * MM, y * MM, u * MM)); box(h, x, y, u + 1.45, 3.4, .7, .3, M['blk'], .05, 0)
        box(h, 2.0, 24.6, u, 51.0, 5.0, 8.4, M['plastic'], .2, .1); pins(h, 2.0, 24.6, u + 7.6, 20, 2, 1.0, mat('sock', (.004, .004, .004), .9), t=1.1)
        box(h, -20.6, -3.0, u, 4.4, 22.0, 4.0, M['plastic'], .2, .1); q = empty('ai', (2.0 * MM, -3.0 * MM, (u + 2.2) * MM), parent=h)      # AI module in its socket
        rbox('ai_pcb', (42 * MM, 22 * MM, .9 * MM), .4 * MM, .05 * MM, mat('ai_pcb', (.008, .022, .055), .35, coat=.3), (0, 0, 0), parent=q); box(q, 1.5, 0, .9, 17.0, 17.0, 1.2, M['blk'], .3, .1); box(q, 1.5, 0, 2.1, 12.6, 12.6, .5, M['tin'], .4, .12); smd(q, 90, (-18, -9.5, 19, 9.5), .9, 9, [(-8, -9.5, 11, 9.5)]); cyl('ai_screw', 2.7 * MM, 1.2 * MM, M['tin'], .4 * MM, 24, parent=q, loc=(20.6 * MM, 0, .9 * MM))
        for c, x in (((.1, 1, .25), 24.0), ((1, .28, .05), 27.4)): box(h, x, -20.5 + 0, u, 1.6, .8, .6, mat('hled', c, .4, emit=c, estr=9), .1, .05)
        smd(h, 130, (-27, -21, 29, 18), u, 12, [(-24, -15.5, 24, 9.5)])
    for x in (-39, 18.5):
        for y in (-24.5, 24.5): cyl('foot', 2.8 * MM, z0 * MM, M['plastic'], .2 * MM, 6, parent=p, loc=(x * MM, y * MM, 0))
    return p
def plug(p, x, y, z, m, L=22, W=9.5, H=5.5, rot=0): return rbox('plug', (W * MM, L * MM, H * MM), 2.2 * MM, 1.0 * MM, m, (x * MM, y * MM, z * MM), (0, 0, rad(rot)), p, seg=5)
def camera_module(loc=(0, 0, 0), rot=(0, 0, 0)):
    """25 mm camera board with a lens, facing local +Z."""
    M = _m(); p = empty('cammod', loc, rot); rbox('cm_pcb', (25 * MM, 24 * MM, 1.1 * MM), 2 * MM, .05 * MM, mat('cm_pcb', (.012, .07, .035), .35, coat=.3), parent=p); box(p, 0, 2, 1.1, 11, 11, 4.6, M['blk'], .6, .3); cyl('cm_lens', 3.9 * MM, 2.2 * MM, M['blk'], .4 * MM, 40, parent=p, loc=(0, 2 * MM, 5.6 * MM)); cyl('cm_glass', 2.7 * MM, .5 * MM, mat('cmg', (.003, .003, .012), .02, coat=1, coat_rough=.02), .2 * MM, 40, parent=p, loc=(0, 2 * MM, 7.5 * MM)); smd(p, 60, (-11, -11, 11, 11), 1.1, 5, [(-6, -4, 6, 8)]); return p
