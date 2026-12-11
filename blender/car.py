# Procedural generic compact SUV (unbranded): lofted superellipse body + blacked-out glasshouse + wheels + light strips.
import bpy, bmesh, math
from mathutils import Vector
import lib

def _interp(table, x):
    for (x0, v0), (x1, v1) in zip(table[:-1], table[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1] if x > table[-1][0] else table[0][1]

def _loft(name, xs, bottom, top, halfw, n=40, exp=3.2):
    """Closed loft along X; each section is a superellipse between z=bottom(x)..top(x), |y|<=halfw(x)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for x in xs:
        zb, zt, hw = _interp(bottom, x), _interp(top, x), _interp(halfw, x)
        zc, hz = (zb + zt) / 2, (zt - zb) / 2; ring = []
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a)
            y = hw * math.copysign(abs(c) ** (2 / exp), c); z = zc + hz * math.copysign(abs(s) ** (2 / exp), s)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = lib.link(bpy.data.objects.new(name, me))
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    lib.smooth(o)
    return o

def build(name='Car', paint='#e9eaec', loc=(0, 0, 0), rot_z=0.0, glow_badge=False):
    root = lib.empty(name, loc); root.rotation_euler = (0, 0, rot_z)
    L = 4.0; xs = [-L / 2 + L * i / 30 for i in range(31)]          # +X = front
    body_m = lib.mat(name + '_paint', paint, metal=0.55, rough=0.28, coat=1.0)
    glass_m = lib.mat(name + '_glass', '#0b0d10', metal=0.2, rough=0.05, coat=1.0)
    trim_m = lib.mat(name + '_trim', '#16171a', rough=0.5)
    tyre_m = lib.mat(name + '_tyre', '#141416', rough=0.75)
    rim_m = lib.mat(name + '_rim', '#c2c5c9', metal=1, rough=0.22)
    head_m = lib.mat(name + '_head', '#ffffff', emit='#f4f8ff', emit_str=12)
    tail_m = lib.mat(name + '_tail', '#ff2a2a', emit='#ff1a1a', emit_str=6)
    # lower body
    bottom = [(-2.0, 0.38), (-1.9, 0.30), (1.9, 0.30), (2.0, 0.36)]
    top = [(-2.0, 0.86), (-1.88, 1.0), (1.0, 1.04), (1.8, 0.95), (2.0, 0.84)]
    hw = [(-2.0, 0.78), (-1.8, 0.88), (1.6, 0.88), (2.0, 0.76)]
    body = _loft(name + '_Body', xs, bottom, top, hw, exp=6.0); body.data.materials.append(body_m); body.parent = root
    # glasshouse (blacked-out pillars, modern look)
    xs2 = [-1.72 + 2.72 * i / 24 for i in range(25)]
    bottom2 = [(-1.72, 0.98), (1.0, 0.98)]
    top2 = [(-1.72, 1.2), (-1.62, 1.56), (0.15, 1.6), (0.98, 1.06), (1.02, 1.02)]
    hw2 = [(-1.72, 0.7), (-1.5, 0.76), (0.6, 0.76), (1.0, 0.74)]
    gh = _loft(name + '_Glass', xs2, bottom2, top2, hw2, exp=5.0); gh.data.materials.append(glass_m); gh.parent = root
    # wheel arches (dark cladding rings) + wheels
    for x in (-1.32, 1.3):
        for side in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.43, minor_radius=0.07, location=(x, side * 0.86, 0.36), rotation=(math.pi / 2, 0, 0))
            arch = bpy.context.object; arch.data.materials.append(trim_m); arch.scale = (1, 1, 0.6); arch.parent = root
            bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.105, location=(x, side * 0.83, 0.37), rotation=(math.pi / 2, 0, 0),
                                             major_segments=64, minor_segments=24)
            t = bpy.context.object; t.data.materials.append(tyre_m); lib.smooth(t); t.parent = root
            bpy.ops.mesh.primitive_cylinder_add(radius=0.23, depth=0.05, location=(x, side * 0.9, 0.37), rotation=(math.pi / 2, 0, 0), vertices=64)
            rim = bpy.context.object; rim.data.materials.append(rim_m); lib.smooth(rim); rim.parent = root
            for k in range(5):   # spokes
                a = 2 * math.pi * k / 5
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 0.1 * math.cos(a), side * 0.93, 0.37 + 0.1 * math.sin(a)), rotation=(0, -a, 0))
                sp = bpy.context.object; sp.scale = (0.2, 0.02, 0.045); sp.data.materials.append(trim_m); sp.parent = root
    # lower cladding strip + light strips
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, side * 0.87, 0.36)); c = bpy.context.object
        c.scale = (1.7, 0.03, 0.12); c.data.materials.append(trim_m); c.parent = root
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.93, 0, 0.86)); h = bpy.context.object
    h.scale = (0.03, 1.4, 0.022); h.data.materials.append(head_m); h.parent = root
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.97, 0, 0.9)); tl = bpy.context.object
    tl.scale = (0.03, 1.4, 0.04); tl.data.materials.append(tail_m); tl.parent = root
    return root
