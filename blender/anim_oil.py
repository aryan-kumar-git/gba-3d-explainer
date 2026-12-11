# Animated scene renderer for the Oil Change explainer.
#   blender -b -P anim_oil.py -- <SID> <outdir> [samples] [pct] [first last]
# Builds the scene (oil_scenes.py, posed at its approved style frame), keys the motion on the voice's word
# timings, writes per-frame label anchors (labels.json) and renders a PNG sequence. Existing frames are skipped,
# so a stopped render resumes where it left off.
import bpy, sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import lib, importlib
scenes = importlib.import_module('oil_scenes')

argv = sys.argv[sys.argv.index('--') + 1:]
SID, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 32
PCT = int(argv[3]) if len(argv) > 3 else 100
FPS = 30
T0, T1, TH = scenes.TIMES[SID]
N = round((T1 - T0) * FPS)
fr = lambda t: 1 + (t - T0) * FPS
tm = lambda f: T0 + (f - 1) / FPS

def key(owner, path, pts, index=-1, interp='BEZIER'):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    for t, v in pts:
        if index >= 0: getattr(owner, path)[index] = v
        else: setattr(owner, path, v)
        owner.keyframe_insert(path, index=index, frame=fr(t))

def per_frame(owner, path, fn, index=-1):
    key(owner, path, [(tm(f), fn(tm(f))) for f in range(1, N + 1)], index, 'LINEAR')

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b):
    return smooth((t - a) / (b - a)) if b > a else float(t >= a)
def back(x, s=1.7):
    x = max(0.0, min(1.0, x)) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

O = lambda n: bpy.data.objects.get(n)
getattr(scenes, SID)(SAMPLES, PCT)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = FPS
sc.render.use_persistent_data = True
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass

def texts(body):
    return [o for o in bpy.data.objects if o.type == 'FONT' and o.data.body == body]

def pop(obj, t, dur=0.3):
    """Scale-in with overshoot at time t (object hidden before)."""
    s1 = obj.scale.copy()
    for i in range(3):
        per_frame(obj, 'scale', lambda tt, i=i: max(0.0001, s1[i] * back((tt - t) / dur)) if tt >= t else 0.0001, index=i)

def show_between(obj, t_on, t_off=None):
    obj.hide_render = True; obj.keyframe_insert('hide_render', frame=1)
    if t_on <= T0: obj.hide_render = False; obj.keyframe_insert('hide_render', frame=1)
    else: obj.hide_render = False; obj.keyframe_insert('hide_render', frame=max(1, math.floor(fr(t_on))))
    if t_off is not None and t_off < T1:
        obj.hide_render = True; obj.keyframe_insert('hide_render', frame=math.floor(fr(t_off)))
    if obj.animation_data and obj.animation_data.action:
        for fc in getattr(obj.animation_data.action, 'fcurves', []):
            if fc.data_path == 'hide_render':
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def set_origin(obj, point):
    """Move the object's origin to a world point without moving its geometry."""
    mw = obj.matrix_world.copy(); local = mw.inverted() @ Vector(point)
    obj.data.transform(Matrix.Translation(-local))
    obj.matrix_world = mw @ Matrix.Translation(local)

def group_near(center_xy, radius, name):
    """Parent all scene meshes/curves whose world bbox centre lies within radius (xy) of a point to a new empty."""
    cx, cy = center_xy
    e = lib.empty(name, (cx, cy, 0.0))
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type not in ('MESH', 'CURVE', 'FONT', 'EMPTY') or o.name in ('Cyclorama', name, 'focus', 'CamTarget') or o.parent: continue
        if o.type == 'EMPTY' and not o.children: continue
        pts = [o.matrix_world @ Vector(b) for b in o.bound_box] if o.type != 'EMPTY' else [o.matrix_world.translation]
        c = sum(pts, Vector()) / len(pts)
        if (Vector((c.x, c.y)) - Vector((cx, cy))).length < radius and c.z < 3.0:
            mw = o.matrix_world.copy(); o.parent = e; o.matrix_world = mw
    return e

# ------------------------------------------------------------------ camera: slow orbit + push through the approved framing at the hero moment
bpy.context.view_layer.update()
cam = sc.camera; focus = O('focus')
fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
dist = (focus.location - cam.location).length if focus else 8.0
tgt = lib.empty('CamTarget', cam.location + fwd * dist)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
ORBIT = {'O01': 6, 'O03': 8, 'O04': 10, 'O05': 4, 'O06': 6, 'O07': 0, 'O08': 4, 'O09': 6, 'O10': 7, 'O12': 8,
         'O13': 6, 'O14': 3, 'O15': 4, 'O16': 6, 'O02': 3, 'O17': 4}
PUSH = {'O06': 0.14, 'O12': 0.14, 'O04': 0.12}.get(SID, 0.08)
cam0, tgt0 = cam.location.copy(), tgt.location.copy()
def cam_at(t):
    u = (t - TH) / max(0.5, T1 - T0)
    rel = Matrix.Rotation(math.radians(ORBIT.get(SID, 4)) * u, 3, 'Z') @ (cam0 - tgt0)
    return tgt0 + rel * (1 - PUSH * u)
for i in range(3):
    per_frame(cam, 'location', lambda t, i=i: cam_at(t)[i], index=i)

def turntable(obj, deg_total):
    z0 = obj.rotation_euler.z
    per_frame(obj, 'rotation_euler', lambda t: z0 + math.radians(deg_total) * (t - TH) / (T1 - T0), index=2)

def clone_text(o, body):
    o2 = o.copy(); o2.data = o.data.copy(); o2.data.body = body
    for col in o.users_collection: col.objects.link(o2)
    return o2

def flip_sequence(o, values, a, b):
    """Show a sequence of text values (odometer roll / calendar flip) between times a..b, ending on o's own text."""
    objs = [clone_text(o, v) for v in values[:-1]] + [o]
    n = len(objs)
    for k, ob in enumerate(objs):
        on = T0 if k == 0 else a + (b - a) * k / (n - 1)
        off = None if k == n - 1 else a + (b - a) * (k + 1) / (n - 1)
        show_between(ob, on, off)

# ------------------------------------------------------------------ per-scene motion
if SID in ('O01', 'O11'):
    turntable(O('BgCar'), 6); turntable(O('Booklet'), 5)
    n5, n10 = texts('5,000')[0], texts('10,000')[0]
    k5, k10 = sorted(texts('KM'), key=lambda o: o.location.x)
    pop(n5, 1.0); pop(k5, 1.15); pop(n10, 3.6); pop(k10, 3.75)
    bk = O('Booklet'); z0 = bk.location.z
    per_frame(bk, 'location', lambda t: z0 + 0.4 * (1 - back((t - 2.85) / 0.4)) if t < 3.25 else z0, index=2)

elif SID == 'O03':   # dipstick pulled out of the engine, drips fall
    d = O('Dip'); z1 = d.location.z
    per_frame(d, 'location', lambda t: z1 - 1.2 * (1 - smooth((t - 11.0) / 0.75)), index=2)
    drops = sorted([o for o in d.children if o.name.startswith('Sphere')], key=lambda o: -o.location.z)
    if drops:
        top = drops[0]; z0 = top.location.z
        def fall(t, z0=z0):   # forms, falls at 12.0 (g in local units), re-forms
            ph = (t - 11.9) % 1.1
            return z0 - (0.5 * 9.0 * ph * ph if ph < 0.55 else 0) if t >= 11.9 else z0
        per_frame(top, 'location', fall, index=2)
        s1 = top.scale.copy()
        per_frame(top, 'scale', lambda t: s1[2] * (0.3 + 0.7 * min(1, ((t - 11.9) % 1.1) / 0.45)) if t >= 11.9 else s1[2], index=2)
    turntable(O('Eng'), -4)

elif SID == 'O04':   # soot streams into the drop; on "DIESEL" the oil turns black
    root = O('Drop'); r = 1.0
    turntable(root, 18)
    outer = sorted([o for o in root.children if o.name.startswith('Icosphere') and o.location.length > r * 1.05], key=lambda o: o.name)
    trails = sorted([o for o in root.children if o.name.startswith('Drop_tr')], key=lambda o: int(o.name.split('tr')[1].split('.')[0]))
    random.seed(3)
    for sp, tr in zip(outer, trails):
        p0 = sp.location.copy(); dirv = p0.normalized(); ph = random.uniform(0, 1.6); v = random.uniform(0.8, 1.3)
        def off(t, ph=ph, v=v): return ((t - T0) * v + ph) % 1.6 - 0.8
        for i in range(3):
            per_frame(sp, 'location', lambda t, i=i, p0=p0, dirv=dirv, off=off: p0[i] - dirv[i] * off(t), index=i)
            per_frame(tr, 'location', lambda t, i=i, dirv=dirv, off=off: -dirv[i] * off(t), index=i)
    m = bpy.data.materials.get('Drop_m'); p = m.node_tree.nodes['Principled BSDF']
    amber, black = lib.lin('#d08f1e'), lib.lin('#140d07')
    for i in range(3):
        key(p.inputs['Base Color'], 'default_value', [(tm(f), amber[i] + (black[i] - amber[i]) * ramp(tm(f), 17.75, 18.9)) for f in range(1, N + 1)], index=i, interp='LINEAR')
    key(p.inputs['Transmission Weight'], 'default_value', [(tm(f), 0.9 - 0.75 * ramp(tm(f), 17.75, 18.9)) for f in range(1, N + 1)], interp='LINEAR')

elif SID == 'O05':   # vials, then odometer rolls on "KILOMETRE", calendar flips on "TIME"
    pop(O('Vials'), 19.55); pop(O('Odo'), 20.55); pop(O('Cal'), 21.25)
    od = texts('10,000')[0]
    flip_sequence(od, ['0', '1,250', '2,500', '3,750', '5,000', '6,250', '7,500', '8,750', '9,400', '10,000'], 20.75, 21.6)
    cal = [o for o in texts('12') if o.parent and o.parent.name == 'Cal'][0]
    flip_sequence(cal, [str(k) for k in range(1, 13)], 21.5, 22.4)

elif SID in ('O06', 'O07'):   # booklet opens on "SERVICE BOOKLET", highlight + lines appear on the words
    a = math.radians(20)
    hl = O('Booklet_hinge-1')
    if SID == 'O06':
        per_frame(hl, 'rotation_euler', lambda t: a + (math.pi - 2 * a - 0.05) * (1 - smooth((t - 24.3) / 0.9)), index=2)
        show_between(O('Booklet_hl'), 26.6)
        for body, t_on in (('10,000 km', 26.6), ('or 12 months', 27.2), ('whichever comes first', 27.93)):
            for o in texts(body): pop(o, t_on, 0.25)
    else:
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                e0 = o.data.energy
                per_frame(o.data, 'energy', lambda t, e0=e0: e0 * (1 - 0.85 * smooth((t - T0) / 0.15)))

elif SID == 'O08':   # red tab slides out, SEVERE CONDITIONS band + lines appear
    tab = O('Booklet_tab'); x0 = tab.location.x
    per_frame(tab, 'location', lambda t: x0 - 0.25 * (1 - smooth((t - 32.4) / 0.4)), index=0)
    show_between(O('Booklet_band'), 34.0)
    pop(texts('SEVERE CONDITIONS')[0], 34.0, 0.25)
    for k, body in enumerate(('Stop-go traffic', 'Short trips', 'Dusty roads', 'Hot climate')):
        for o in texts(body): show_between(o, 34.35 + 0.12 * k)
        b = O(f'Booklet_bul{k}')
        if b: show_between(b, 34.35 + 0.12 * k)
    for body in ('Engine oil:', 'HALF interval'):
        for o in texts(body): show_between(o, 34.9)

elif SID == 'O09':   # plinths pop on "TRAFFIC", "CHHOTE TRIPS", "DHOOL", "GARMI"
    for kind, loc, t_on in (('traffic', (-1.05, -0.4), 35.55), ('short', (1.05, -0.4), 36.4), ('dust', (-1.05, 1.9), 37.3), ('heat', (1.05, 1.9), 37.95)):
        g = group_near(loc, 1.0, 'Grp_' + kind)
        pop(g, t_on, 0.35)
    for k in range(3):
        o = O(f'tr{k}')
        if o: x0 = o.location.x; per_frame(o, 'location', lambda t, x0=x0, k=k: x0 + 0.05 * math.sin(t * 2.2 + k), index=0)
    sunobjs = [o for o in bpy.data.objects if o.name.startswith('ray')]
    for o in sunobjs: o.rotation_euler = (0, 0, 0)

elif SID == 'O10':   # booklet tower stands, city tower grows to half on "AADHA", band glows on "5,000 SE 7,500"
    for nm in ('TowerBooklet', 'TowerCity', 'TowerBand', 'TowerGhost'):
        o = O(nm); bpy.context.view_layer.update()
        bb = [o.matrix_world @ Vector(b) for b in o.bound_box]
        set_origin(o, (sum(p.x for p in bb) / 8, sum(p.y for p in bb) / 8, min(p.z for p in bb)))
    per_frame(O('TowerBooklet'), 'scale', lambda t: max(0.001, back((t - 40.6) / 0.5)), index=2)
    per_frame(O('TowerCity'), 'scale', lambda t: max(0.001, back((t - 41.5) / 0.55)), index=2)
    per_frame(O('TowerBand'), 'scale', lambda t: max(0.001, back((t - 43.3) / 0.4)), index=2)
    per_frame(O('TowerGhost'), 'scale', lambda t: max(0.001, back((t - 41.5) / 0.55)), index=2)
    for nm, t_on in (('TowerBooklet', 40.6), ('TowerCity', 41.5), ('TowerBand', 43.3), ('TowerGhost', 41.5)): show_between(O(nm), t_on)
    pop(texts('10,000')[0], 40.9); pop(texts('5,000')[0], 43.4); pop(texts('7,500')[0], 44.05)
    bm = bpy.data.materials.get('tw_band'); em = bm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    key(em, 'default_value', [(tm(f), 0.3 + 2.5 * ramp(tm(f), 43.3, 43.8) * (0.8 + 0.2 * math.sin(tm(f) * 8))) for f in range(1, N + 1)], interp='LINEAR')

elif SID == 'O12':   # calendar flips to 12 on "SAAL MEIN EK BAAR"
    cal = [o for o in texts('12') if o.parent and o.parent.name == 'Cal'][0]
    flip_sequence(cal, [str(k) for k in range(1, 13)], 51.5, 52.9)

elif SID == 'O13':   # oil can drops in on "OIL", "+" pops, filter drops in on "FILTER"
    for nm, t_on in (('Bottle', 56.15), ('Filter', 57.0)):
        o = O(nm); z0 = o.location.z
        per_frame(o, 'location', lambda t, z0=z0, t_on=t_on: z0 + (7.0 * (1 - smooth((t - t_on) / 0.3)) if t < t_on + 0.3 else 0.04 * math.sin((t - t_on - 0.3) * 14) * math.exp(-(t - t_on - 0.3) * 6)), index=2)
        turntable(o, 10)
    pop(texts('+')[0], 56.6)

elif SID == 'O14':   # road and speed lines stream past the cruising car
    V = 14.0
    for o in bpy.data.objects:
        if o.name.startswith('Plane') and abs(o.scale.x - 1.1) < 1e-3:
            x0 = o.location.x; key(o, 'location', [(T0, x0 + V * (TH - T0)), (T1, x0 - V * (T1 - TH))], index=0, interp='LINEAR')
    random.seed(11)
    for o in bpy.data.objects:
        if o.name.startswith('speed'):
            ph = random.uniform(0, 16)
            per_frame(o, 'location', lambda t, ph=ph: -((V * 1.6 * t + ph) % 16.0) + 6.0, index=0)
    car_o = O('Hwy'); z0 = car_o.location.z
    per_frame(car_o, 'location', lambda t: z0 + 0.008 * math.sin(t * 23), index=2)

elif SID == 'O15':   # city traffic crawls
    for k in range(5):
        o = O(f'Q{k}'); x0 = o.location.x; d = 1 if k % 2 == 0 else -1
        per_frame(o, 'location', lambda t, x0=x0, d=d: x0 + d * 0.9 * (t - TH), index=0)

elif SID == 'O16':   # dipstick slides into view
    d = O('Dip'); x0, z0 = d.location.x, d.location.z
    per_frame(d, 'location', lambda t: z0 - 1.6 * (1 - smooth((t - T0) / 0.6)), index=2)
    per_frame(d, 'location', lambda t: x0 + 0.85 * (1 - smooth((t - T0) / 0.6)), index=0)

# ------------------------------------------------------------------ per-frame 2D label anchors
labels = getattr(scenes, SID + '_LABELS', None)
if labels:
    from bpy_extras.object_utils import world_to_camera_view
    seq = []
    for f in range(1, N + 1):
        sc.frame_set(f); pos = {}
        for text, objname in labels.items():
            o = O(objname)
            if not o: continue
            pts = [o.matrix_world.translation]
            for ch in o.children_recursive:
                if ch.type in ('MESH', 'CURVE'): pts += [ch.matrix_world @ Vector(b) for b in ch.bound_box]
            if o.type in ('MESH', 'CURVE'): pts = [o.matrix_world @ Vector(b) for b in o.bound_box]
            cen = sum(pts, Vector()) / len(pts)
            v = world_to_camera_view(sc, sc.camera, cen)
            pos[text] = [round(v.x * 1080), round((1 - v.y) * 1920)]
        seq.append(pos)
    os.makedirs(OUT, exist_ok=True)
    json.dump(seq, open(os.path.join(OUT, 'labels.json'), 'w'))

# ------------------------------------------------------------------ render (resumable)
if len(argv) > 5:
    sc.frame_start, sc.frame_end = int(argv[4]), int(argv[5])
sc.frame_step = int(os.environ.get('STEP', '1'))
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = os.path.join(OUT, '')
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.render.image_settings.file_format = 'PNG'
print('RENDER', SID, 'frames', sc.frame_start, '-', sc.frame_end, 'of', N, flush=True)
if os.environ.get('NORENDER'): pass
else: bpy.ops.render.render(animation=True)
print('DONE', SID, flush=True)
