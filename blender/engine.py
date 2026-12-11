# Procedural inline-4 petrol engine (studio-real), with optional turbo kit: turbo + intercooler + charge piping.
import bpy, math
from mathutils import Vector
import lib, turbo_rig

def _box(name, size, loc, m, bevel=0.03, seg=3, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    o.data.materials.append(m); lib.smooth(o)
    if parent: o.parent = parent
    return o

def _cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=64, bevel=0.01, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); lib.smooth(o)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if parent: o.parent = parent
    return o

def build(turbo=True, explode=0.0, name='Engine', kit_alpha=1.0):
    """Engine along X (crank axis). Front (pulleys) at -X. Intake on -Y side, exhaust (and turbo) on +Y side.
    explode 0..1 lifts the turbo kit parts away from the engine (for the 'more parts' scene)."""
    root = lib.empty(name)
    block_m = lib.noisy_metal(name + '_block', '#8c8f93', rough=0.5, bump=0.3, scale=120)
    head_m = lib.noisy_metal(name + '_head', '#a7abaf', rough=0.42, bump=0.2, scale=140)
    cover_m = lib.mat(name + '_cover', '#16181b', rough=0.35, coat=0.6)          # black valve cover
    plastic = lib.mat(name + '_plastic', '#1e2024', rough=0.55)
    steel = lib.mat(name + '_steel', '#c9ccd0', metal=1, rough=0.25)
    manifold = lib.noisy_metal(name + '_exh', '#5a5551', rough=0.5, bump=0.3)
    rubber = lib.mat(name + '_rubber', '#0e0e0f', rough=0.7)
    alu = lib.mat(name + '_alu', '#d5d8dc', metal=1, rough=0.3)
    # block, head, cover, oil pan
    _box('Block', (1.9, 1.0, 0.95), (0, 0, 0.6), block_m, 0.04, parent=root)
    for i in range(5):   # cast ribs on both block sides
        for side in (-1, 1):
            _box(f'Rib{i}{side}', (0.06, 0.05, 0.8), (-0.8 + i * 0.4, side * 0.52, 0.6), block_m, 0.015, parent=root)
    _box('Deck', (1.98, 1.06, 0.06), (0, 0, 1.08), block_m, 0.015, parent=root)
    _box('OilPan', (1.8, 0.86, 0.32), (0, 0, 0.0), block_m, 0.08, parent=root)
    _box('Head', (1.95, 0.95, 0.32), (0, 0, 1.24), head_m, 0.03, parent=root)
    _box('ValveCover', (1.85, 0.78, 0.26), (0, -0.04, 1.5), cover_m, 0.09, seg=5, parent=root)
    _box('CoverSpine', (1.7, 0.3, 0.06), (0, -0.04, 1.64), cover_m, 0.03, seg=4, parent=root)
    for i in range(7):   # cover bolts along both edges
        for side in (-1, 1):
            _cyl(f'Bolt{i}{side}', 0.022, 0.03, (-0.84 + i * 0.28, -0.04 + side * 0.36, 1.62), steel, verts=6, bevel=0.004, parent=root)
    _cyl('OilCap', 0.07, 0.05, (0.6, 0.2, 1.65), lib.mat(name + '_cap', '#2a2c30', rough=0.4), parent=root)
    dip = _cyl('Dipstick', 0.015, 0.5, (0.75, -0.62, 1.05), steel, rot=(math.radians(-20), 0, 0), parent=root)
    _box('DipHandle', (0.06, 0.03, 0.1), (0.75, -0.7, 1.33), lib.mat(name + '_yellow', '#f2c300', rough=0.35), 0.01, parent=root)
    _cyl('OilFilter', 0.13, 0.28, (0.35, -0.62, 0.45), lib.mat(name + '_filter', '#202226', rough=0.4, coat=0.5), rot=(math.pi / 2, 0, 0), parent=root)
    alt = _cyl('Alternator', 0.2, 0.3, (-0.85, -0.55, 0.95), lib.noisy_metal(name + '_alt', '#b8bbbf', rough=0.4), rot=(0, math.pi / 2, 0), parent=root)
    for side in (-1, 1):   # engine mounts
        _box(f'Mount{side}', (0.25, 0.2, 0.18), (0.3, side * 0.62, 0.35), rubber, 0.03, parent=root)
    for i in range(4):   # coil packs on the cover
        x = -0.69 + i * 0.46
        _box(f'Coil{i}', (0.13, 0.2, 0.12), (x, -0.04, 1.68), plastic, 0.03, parent=root)
        _cyl(f'CoilTop{i}', 0.035, 0.06, (x, -0.04, 1.76), plastic, parent=root)
    _box('CoverBadge', (0.6, 0.2, 0.01), (0, -0.04, 1.635), lib.mat(name + '_badge', '#2b2e33', metal=1, rough=0.3), 0.01, parent=root)
    # timing cover + pulleys + belt at the front
    _box('TimingCover', (0.12, 0.9, 1.2), (-1.0, 0, 0.85), plastic, 0.05, parent=root)
    pul = ((0.25, 0.0, 0.22), (1.15, -0.2, 0.16), (1.15, 0.2, 0.16), (0.95, -0.55, 0.11), (0.7, 0.42, 0.1))
    for (z, y, r) in pul:
        _cyl('Pulley', r, 0.08, (-1.1, y, z), steel, rot=(0, math.pi / 2, 0), parent=root)
    belt_pts = [Vector((-1.1, 0.0, 0.03)), Vector((-1.1, 0.25, 0.2)), Vector((-1.1, 0.52, 0.7)), Vector((-1.1, 0.36, 1.3)),
                Vector((-1.1, 0.0, 1.31)), Vector((-1.1, -0.36, 1.3)), Vector((-1.1, -0.66, 0.95)), Vector((-1.1, -0.25, 0.2)), Vector((-1.1, 0.0, 0.03))]
    bt = lib.tube_along('Belt', belt_pts, 0.025, rubber); bt.parent = root
    # intake manifold (-Y side): plenum + 4 curved runners + throttle body
    plenum = _cyl('Plenum', 0.16, 1.7, (0, -0.95, 1.05), alu, rot=(0, math.pi / 2, 0), parent=root)
    for i in range(4):
        x = -0.69 + i * 0.46
        pts = [Vector((x, -0.5, 1.22)), Vector((x, -0.72, 1.3)), Vector((x, -0.92, 1.18)), Vector((x, -0.95, 1.05))]
        r = lib.tube_along(f'Runner{i}', pts, 0.075, alu); r.parent = root
    tb = _cyl('ThrottleBody', 0.13, 0.22, (-0.95, -0.95, 1.05), steel, rot=(0, math.pi / 2, 0), parent=root)
    # exhaust manifold (+Y side): 4 primaries merging to a collector
    coll_pt = Vector((0.15, 0.95, 0.85))
    for i in range(4):
        x = -0.69 + i * 0.46
        pts = [Vector((x, 0.5, 1.2)), Vector((x, 0.75, 1.15)), Vector(((x + coll_pt.x) / 2, 0.92, 0.98)), coll_pt]
        h = lib.tube_along(f'Header{i}', pts, 0.06, manifold); h.parent = root
    kit = []
    if turbo:
        # turbo on the collector
        t = turbo_rig.build(cut=False, glass=False, flows=False)
        t.scale = (0.38, 0.38, 0.38); t.location = (0.25, 1.25, 0.72); t.rotation_euler = (0, 0, math.radians(90)); t.parent = root
        kit.append(t)
        # front-mount intercooler: finned core + end tanks
        ic = lib.empty('Intercooler', (-1.65, 0.0, 0.25)); ic.parent = root
        core = _box('ICcore', (0.14, 1.6, 0.55), (0, 0, 0), lib.mat(name + '_fins', '#3a3d41', metal=1, rough=0.45), 0.01, parent=ic)
        fins = core.modifiers.new('fins', 'ARRAY')  # visual hint of fins via a thin wire array on the face
        _box('ICtankL', (0.18, 0.16, 0.62), (0, -0.88, 0), alu, 0.04, parent=ic)
        _box('ICtankR', (0.18, 0.16, 0.62), (0, 0.88, 0), alu, 0.04, parent=ic)
        core.modifiers.remove(fins)
        for k in range(18):   # fin lines
            _box(f'Fin{k}', (0.005, 1.58, 0.012), (-0.072, 0, -0.25 + k * 0.03), steel, 0, parent=ic)
        kit.append(ic)
        # charge piping: turbo compressor → intercooler → throttle body
        p1 = [Vector((0.45, 1.25, 0.95)), Vector((0.1, 1.5, 1.2)), Vector((-1.3, 1.2, 0.9)), Vector((-1.65, 0.95, 0.3))]
        p2 = [Vector((-1.65, -0.95, 0.3)), Vector((-1.5, -1.25, 0.7)), Vector((-1.3, -1.1, 1.0)), Vector((-1.06, -0.95, 1.05))]
        for nm, pts in (('PipeHot', p1), ('PipeCold', p2)):
            o = lib.tube_along(nm, pts, 0.07, alu); o.parent = root; kit.append(o)
    # explode: lift the turbo kit away (turbo up/right, intercooler forward/down, pipes up)
    offs = {'TurboRig': Vector((0.0, 1.9, 1.7)), 'Intercooler': Vector((1.1, 0.4, 2.7)), 'PipeHot': Vector((-0.4, 0.6, 3.4)), 'PipeCold': Vector((0.9, 0.2, 2.0))}
    for o in kit:
        key = 'TurboRig' if o.name.startswith('TurboRig') else o.name
        if key in offs:
            o.location = o.location + offs[key] * explode
    return root, kit
