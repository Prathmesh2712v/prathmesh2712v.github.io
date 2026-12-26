import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
def city(seed=5):
    """Buildings with lit windows far behind the glass; the camera blurs them into soft lights."""
    rnd = random.Random(seed); dark = mat('building', (.012, .015, .024), .9); warm = [mat(f'lit{i}', (0, 0, 0), 1, emit=c, estr=e) for i, (c, e) in enumerate((((1, .52, .18), 26), ((1, .70, .38), 20), ((.62, .80, 1), 14), ((1, .42, .12), 34)))]
    lit = [bmesh.new() for _ in warm]
    for k in range(26):
        x, y = -30 + k * 2.5 + rnd.uniform(-1, 1), rnd.uniform(24, 52); w, h = rnd.uniform(3, 6), (rnd.uniform(-2, 7) if y > 38 else rnd.uniform(-9, 1.5)); z0 = -14; rbox('building', (w, 2, h + 14), .01, 0, dark, (x, y, z0))
        for i in range(int(w / .5)):
            for j in range(max(0, int((h + 9) / .7))):
                if rnd.random() < .30: b = lit[rnd.choice((0, 0, 1, 1, 2))]; px, pz = x - w / 2 + .35 + i * .5, z0 + 4.6 + j * .7; b.faces.new([b.verts.new((px + a, y - 1.03, pz + c)) for a, c in ((0, 0), (.13, 0), (.13, .17), (0, .17))])
    for k in range(46): b = lit[3]; px, py, pz = rnd.uniform(-26, 26), rnd.uniform(14, 26), rnd.uniform(-7.5, -5.2); b.faces.new([b.verts.new((px + a, py, pz + c)) for a, c in ((0, 0), (.16, 0), (.16, .16), (0, .16))])
    for b, m in zip(lit, warm): me = bpy.data.meshes.new('lights'); b.to_mesh(me); b.free(); obj('city_lights', me, m, sharp=0)
    s = mat('dusk', (0, 0, 0), 1); nt = s.node_tree; g = node(nt, 'ShaderNodeValToRGB', {'Fac': node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['UV']}).outputs[1]}); e = g.color_ramp.elements; e[0].position, e[0].color = .37, (.26, .105, .055, 1); e[1].position, e[1].color = .52, (.012, .026, .075, 1); x = e.new(.42); x.color = (.085, .060, .10, 1); nt.links.new(g.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2
    plane('sky', 130, 60, s, (0, 60, 6), (rad(90), 0, 0))
if __name__ == '__main__':
    start(); world(None, .35, colour=(.05, .075, .14)); city(); back = 1.35
    wl = mat('wall', (.12, .13, .15), .92, bump=.3, bump_scale=240, bump_dist=.0008); fr = mat('frame', (.022, .022, .024), .45, .3); lo, hi = -.10, 1.55
    for x, w, z, h in ((0, 6, FLOOR, lo - FLOOR), (0, 6, hi, 1), (-2.35, 1.3, lo, hi - lo), (2.35, 1.3, lo, hi - lo)): rbox('wall', (w, .12, h), .001, 0, wl, (x, back, z))
    for x in (-1.68, -.62, .55, 1.68): rbox('mullion', (.045, .07, hi - lo), .003, .001, fr, (x, back - .02, lo))
    for z in (lo, hi - .045): rbox('rail', (3.4, .07, .045), .003, .001, fr, (0, back - .02, z))
    rbox('pane', (3.3, .006, hi - lo), .001, 0, glass('pane'), (0, back, lo)); metric_uv(rbox('sill', (3.6, .22, .035), .005, .002, mat('sill', (.10, .10, .105), .5), (0, back - .10, lo - .035)))
    desk(pbr('wood', 'wood_table_worn', 1.0, rough=.9, coat=.2, coat_rough=.25, bright=.95), (1.9, .85), (0, .16)); laptop('screen_llm.png', 104, 'dark', 1.75, backlight=1.8, rot=-3)
    books(24, 34, (-.62, .36, 0), 6); mug((-.235, .20, 0), 200, (.30, .055, .02)); notebook(loc=(.33, -.03, 0), rot=-11); asset('round_spectacles', None, (.335, -.03, .0365), (0, 0, rad(150)), .92); asset('potted_plant_04', None, (.44, .38, 0), (0, 0, 2.6), .95)
    area((.95, .50, .62), (.1, .1, 0), .16, 6, 2700, 'lamp'); r = area((0, -.75, .9), (0, .1, 0), (1.4, .7), 9, 4600, 'room'); r.visible_glossy = r.visible_transmission = False; w = area((0, back - .35, .75), (0, 0, .2), (2.8, .8), 5, 9000, 'dusk_light'); w.visible_transmission = w.visible_glossy = False
    camera((-.115, -.62, .212), (.004, .12, .110), 55, 5.6, focus=(0, .13, .12))
    render('llm', (1600, 1040), 60, noise=.03, bloom=.12)
