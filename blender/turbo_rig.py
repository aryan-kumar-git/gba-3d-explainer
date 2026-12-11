# Procedural cutaway turbocharger: turbine (hot, -X) + shaft + compressor (cold, +X), with exhaust/intake flow streaks.
import bpy, math, random
from mathutils import Vector
import lib

def build(cut=False, flows=True, glass=True, spin_deg=0.0, flow_phase=0.0, exhaust_on=1.0, intake_on=1.0):
    alu = lib.noisy_metal('cast_alu', '#c4c7cb', rough=0.42, bump=0.25, scale=90)
    iron = lib.noisy_metal('cast_iron', '#4a4643', rough=0.52, bump=0.35, scale=70)
    wheel_c = lib.mat('comp_wheel', '#dfe1e4', metal=1, rough=0.16)
    wheel_t = lib.mat('turb_wheel', '#9c958d', metal=1, rough=0.28)
    centre = lib.noisy_metal('centre', '#8f9398', rough=0.36, bump=0.1)
    shaft_m = lib.mat('shaft', '#e8e8e8', metal=1, rough=0.12)
    cutface = lib.mat('cutface', '#e9e9ea', metal=1, rough=0.22)
    if glass:   # x-ray look: frosted glass housings, metal internals visible
        alu = lib.mat('glass_cold', '#eef4fa', rough=0.12, trans=1.0, ior=1.45)
        iron = lib.mat('glass_hot', '#f6ece4', rough=0.14, trans=1.0, ior=1.45)

    rig = lib.empty('TurboRig')
    parts = []
    L = 0.5
    # wheels
    tw = lib.blade_wheel('TurbineWheel', r_in=0.18, r_out=0.55, length=L, n=11, sweep=40, hub_r=(0.10, 0.26), m=wheel_t)
    tw.location = (-0.42 - L, 0, 0)
    cw = lib.blade_wheel('CompressorWheel', r_in=0.20, r_out=0.58, length=L, n=7, sweep=60, splitters=True, hub_r=(0.09, 0.27), m=wheel_c)
    cw.location = (0.42 + L, 0, 0); cw.rotation_euler = (0, 0, math.pi)
    for w in (tw, cw):
        w.rotation_euler.x = math.radians(spin_deg)
    parts += [tw, cw]
    # shaft + centre housing
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=2.3, location=(0, 0, 0), rotation=(0, math.pi / 2, 0), vertices=48)
    sh = bpy.context.object; sh.name = 'Shaft'; sh.data.materials.append(shaft_m); lib.smooth(sh); parts.append(sh)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.62, location=(0, 0, 0), rotation=(0, math.pi / 2, 0), vertices=96)
    ch = bpy.context.object; ch.name = 'CentreHousing'; ch.data.materials.append(centre); lib.smooth(ch)
    bv = ch.modifiers.new('bev', 'BEVEL'); bv.width = 0.04; bv.segments = 4; parts.append(ch)
    for x in (-0.28, 0.28):   # flanges
        bpy.ops.mesh.primitive_cylinder_add(radius=0.46, depth=0.06, location=(x, 0, 0), rotation=(0, math.pi / 2, 0), vertices=96)
        f = bpy.context.object; f.data.materials.append(centre); lib.smooth(f); parts.append(f)
    # housings (volutes) around each wheel's large end
    tv = lib.volute('TurbineVolute', r0=0.78, r_growth=0.30, t0=0.16, t_growth=0.26, outlet_len=0.45, m=iron)
    tv.location = (-0.62, 0, 0)
    cv = lib.volute('CompressorVolute', r0=0.80, r_growth=0.32, t0=0.16, t_growth=0.28, outlet_len=0.5, m=alu)
    cv.location = (0.62, 0, 0)
    # shrouds (the cone that wraps each wheel) and the axial inlet/outlet pipes
    def shroud(name, x0, x1, r0, r1, m, cap_r=None):
        bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=r0, radius2=r1, depth=abs(x1 - x0), end_fill_type='NOTHING',
                                        location=((x0 + x1) / 2, 0, 0), rotation=(0, math.pi / 2 if x1 > x0 else -math.pi / 2, 0))
        o = bpy.context.object; o.name = name; o.data.materials.append(m); lib.smooth(o)
        so = o.modifiers.new('wall', 'SOLIDIFY'); so.thickness = 0.04
        return o
    parts += [tv, cv,
              shroud('TurbShroud', -0.45, -1.02, 0.66, 0.30, iron), shroud('TurbOutlet', -1.0, -1.75, 0.32, 0.36, iron),
              shroud('CompShroud', 0.45, 1.02, 0.68, 0.30, alu), shroud('CompInlet', 1.0, 1.85, 0.32, 0.40, alu)]
    for p in parts:
        p.parent = rig
    # cutaway: remove the camera-facing upper quarter of every housing so the wheels show
    if cut:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1.6, 1.12))
        box = bpy.context.object; box.name = 'Cutter'; box.scale = (6, 3.2, 2.4)
        box.data.materials.append(cutface); box.display_type = 'WIRE'
        for a in ('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(box, a, False)
        for p in parts:
            if p.name.startswith(('TurbineVolute', 'CompressorVolute', 'TurbShroud', 'TurbOutlet', 'CompShroud', 'CompInlet', 'CentreHousing')) or p.name.startswith('Cylinder'):
                if p.name in ('Shaft',): continue
                b = p.modifiers.new('cut', 'BOOLEAN'); b.object = box; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
                b.use_self = True; b.use_hole_tolerant = True
                try: b.material_mode = 'TRANSFER'
                except Exception: pass
        box.parent = rig
    # flow streaks
    if flows:
        random.seed(4)
        hot = [lib.flow_material(f'exh{i}', '#ff5a14', strength=3.2 * exhaust_on, speed_offset=random.random() + flow_phase, dash=7) for i in range(6)]
        cold = [lib.flow_material(f'int{i}', '#2f9bff', strength=2.6 * intake_on, speed_offset=random.random() - flow_phase, dash=7) for i in range(6)]
        for i in range(6):
            # exhaust: enters through the turbine volute outlet, spirals inward, exits axially out of -X
            off = (i - 2.5) * 0.035; pts = []
            for k in range(0, 13):
                th = 2 * math.pi * (1 - k / 12)
                R = 0.78 + 0.30 * (1 - k / 12) - 0.25 * (k / 12) ** 3
                pts.append(Vector((-0.62 + off, R * math.cos(th), R * math.sin(th))))
            pts.insert(0, pts[0] + Vector((0, -0.0, 0.9)))   # from the outlet direction
            for k in range(1, 9):
                a = 0.28 * k + i; r = 0.16 + 0.02 * i
                pts.append(Vector((-0.9 - 0.13 * k, r * math.cos(a), r * math.sin(a))))
            if exhaust_on > 0:
                o = lib.tube_along(f'ExhFlow{i}', pts, 0.014, hot[i]); o.parent = rig
            # intake: comes in axially from +X, compressed outward, spirals out through the compressor volute
            pts = []
            for k in range(8, 0, -1):
                a = -0.25 * k + i; r = 0.14 + 0.022 * i
                pts.append(Vector((1.0 + 0.13 * k, r * math.cos(a), r * math.sin(a))))
            for k in range(0, 13):
                th = 2 * math.pi * k / 12
                R = 0.55 + 0.25 * min(1, k / 3) + 0.30 * k / 12
                pts.append(Vector((0.62 + off, R * math.cos(th), R * math.sin(th))))
            pts.append(pts[-1] + Vector((0, 0, 0.55)))
            if intake_on > 0:
                o = lib.tube_along(f'IntFlow{i}', pts, 0.013, cold[i]); o.parent = rig
    # soft coloured glow inside each side (hot turbine, cool compressor)
    for nm, loc, col, pw in (('glow_hot', (-0.95, 0, 0.1), '#ff5a14', 25 * exhaust_on), ('glow_cold', (0.95, 0, 0.1), '#2f9bff', 18 * intake_on)):
        d = bpy.data.lights.new(nm, 'POINT'); d.energy = pw; d.color = lib.lin(col)[:3]; d.shadow_soft_size = 0.2
        o = lib.link(bpy.data.objects.new(nm, d)); o.location = loc; o.parent = rig
    return rig
