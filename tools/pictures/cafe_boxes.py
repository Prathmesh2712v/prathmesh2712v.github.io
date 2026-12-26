"""Frames around the six tables as the simulated cafe camera sees them (seated guests included). Writes tex/cafe.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from bpy_extras.object_utils import world_to_camera_view
T1 = [(-1.62, 1.72), (.30, 1.86), (2.18, 1.66), (-1.75, -.32), (.22, -.36), (2.12, -.42)]
start(); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 1308, 1176; cam = camera((.24, -2.75, 3.35), (.24, .62, .52), 27, 0); bpy.context.view_layer.update(); out = []
for i, (x, y) in enumerate(T1):
    hi = 1.40 if i in (0, 2, 3) else .84; q = [world_to_camera_view(s, cam, Vector((x + dx, y + dy, z))) for dx in (-.70, .70) for dy in (-.62, .62) for z in (.12, hi)]
    x0, x1, y0, y1 = max(.010, min(p.x for p in q)), min(.990, max(p.x for p in q)), max(.055, min(1 - p.y for p in q)), min(.985, max(1 - p.y for p in q)); out.append(dict(box=[round(v, 4) for v in (x0, y0, x1 - x0, y1 - y0)]))
json.dump(out, open(f'{T}/cafe.json', 'w')); print('BOXES', out)
