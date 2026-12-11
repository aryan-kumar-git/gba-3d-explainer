# Style-frame renderer.  blender -b -P frame.py -- <scene_id> <out.png> [samples] [pct]
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, importlib
argv = sys.argv[sys.argv.index('--') + 1:]
SID, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
PCT = int(argv[3]) if len(argv) > 3 else 100
scenes = importlib.import_module(os.environ.get('SCENES', 'oil_scenes'))
getattr(scenes, SID)(SAMPLES, PCT)
# optional: screen positions (1080x1920 px) of labelled objects, for 2D labels in compositing
labels = getattr(scenes, SID + '_LABELS', None)
if labels:
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; bpy.context.view_layer.update(); pos = {}
    for text, objname in labels.items():
        o = bpy.data.objects.get(objname)
        if not o: continue
        pts = [o.matrix_world.translation]
        for c in o.children_recursive:
            if c.type in ('MESH', 'CURVE'): pts += [c.matrix_world @ __import__('mathutils').Vector(b) for b in c.bound_box]
        cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts); cz = sum(p.z for p in pts) / len(pts)
        if o.type in ('MESH', 'CURVE'):
            bb = [o.matrix_world @ __import__('mathutils').Vector(b) for b in o.bound_box]
            cx = sum(p.x for p in bb) / 8; cy = sum(p.y for p in bb) / 8; cz = sum(p.z for p in bb) / 8
        v = world_to_camera_view(sc, sc.camera, __import__('mathutils').Vector((cx, cy, cz)))
        pos[text] = [round(v.x * 1080), round((1 - v.y) * 1920)]
    json.dump(pos, open(os.path.splitext(OUT)[0] + '_labels.json', 'w'), indent=1)
lib.render(OUT)
