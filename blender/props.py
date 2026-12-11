# Props: 3D text, bars, graph, road, city, gauge, pedal, myth card.
import bpy, math, os
from mathutils import Vector
import lib
FONTS = os.environ.get('GBA_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts'))

def text3d(body, loc, size=0.5, font='Anton-Regular.ttf', extrude=0.04, m=None, rot=(math.pi / 2, 0, 0), align='CENTER', bevel=0.006):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.bevel_depth = bevel; cu.align_x = align; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    o = lib.link(bpy.data.objects.new('T_' + body[:10], cu)); o.location = loc; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    return o

def rbox(name, size, loc, m, bevel=0.06, seg=6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg
    o.data.materials.append(m); lib.smooth(o); return o

def bars(base=(0, 0, 0), heights=(1.4, 1.9), spacing=0.75, w=0.5):
    white = lib.mat('bar', '#f2f3f5', rough=0.2, coat=0.8)
    glow = lib.mat('barcap', '#ffb27a', emit='#ff7a2e', emit_str=6)
    out = []
    for i, h in enumerate(heights):
        x = base[0] + (i - (len(heights) - 1) / 2) * spacing
        out.append(rbox(f'Bar{i}', (w, w, h), (x, base[1], base[2] + h / 2), white, bevel=0.05))
        rbox(f'BarCap{i}', (w * 1.02, w * 1.02, 0.04), (x, base[1], base[2] + h + 0.02), glow, bevel=0.015)
    return out

def road(length=80, width=7.5, loc=(0, 0, 0.002)):
    asphalt = lib.noisy_metal('asphalt', '#1c1d20', rough=0.75, bump=0.6, scale=300, metal=0.0)
    paint = lib.mat('paint', '#e9e9e9', rough=0.5)
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); r = bpy.context.object; r.scale = (length, width, 1); r.data.materials.append(asphalt)
    for k in range(-40, 41):   # centre dashes
        bpy.ops.mesh.primitive_plane_add(size=1, location=(k * 2.2, loc[1], loc[2] + 0.002)); d = bpy.context.object
        d.scale = (1.1, 0.1, 1); d.data.materials.append(paint)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, loc[1] + side * (width / 2 - 0.25), loc[2] + 0.002)); e = bpy.context.object
        e.scale = (length, 0.1, 1); e.data.materials.append(paint)
    return r

def speed_lines(n=26, x0=-6, x1=6, y=(-3, 3), z=(0.2, 1.8), seed=3):
    import random; random.seed(seed)
    m = lib.mat('speed', '#ffffff', emit='#ffffff', emit_str=2.5)
    for i in range(n):
        yy, zz = random.uniform(*y), random.uniform(*z); ln = random.uniform(1.2, 3.5); xx = random.uniform(x0, x1)
        lib.tube_along(f'speed{i}', [Vector((xx, yy, zz)), Vector((xx + ln, yy, zz))], 0.006, m)

def graph(origin=(0, 0, 0.6), w=3.2, h=2.4):
    panel = lib.mat('panel', '#121417', rough=0.18, coat=1.0)
    axis = lib.mat('axis', '#9aa0a8', emit='#9aa0a8', emit_str=0.6)
    na_m = lib.mat('na_line', '#ffffff', emit='#ffffff', emit_str=5)
    tb_m = lib.mat('tb_line', '#ff7a2e', emit='#ff6a1f', emit_str=6)
    ox, oy, oz = origin
    rbox('Panel', (w + 0.6, 0.08, h + 0.6), (ox, oy + 0.06, oz + h / 2), panel, bevel=0.08)
    lib.tube_along('AxisX', [Vector((ox - w / 2, oy - 0.02, oz)), Vector((ox + w / 2, oy - 0.02, oz))], 0.012, axis)
    lib.tube_along('AxisY', [Vector((ox - w / 2, oy - 0.02, oz)), Vector((ox - w / 2, oy - 0.02, oz + h))], 0.012, axis)
    na = [Vector((ox - w / 2 + w * t, oy - 0.05, oz + h * (0.08 + 0.78 * t))) for t in (0, 0.33, 0.66, 1.0)]
    tb = []
    for i in range(13):   # turbo: lazy start, boost surge in the mid range, then flat
        t = i / 12; boost = 1 / (1 + math.exp(-14 * (t - 0.35)))
        tb.append(Vector((ox - w / 2 + w * t, oy - 0.07, oz + h * (0.06 + 0.22 * t + 0.62 * boost))))
    lib.tube_along('NALine', na, 0.035, na_m); lib.tube_along('TurboLine', tb, 0.035, tb_m)

def city(seed=5, n=7, spacing=3.2):
    import random; random.seed(seed)
    wm = lib.mat('block', '#eceef0', rough=0.55)
    for i in range(-n, n + 1):
        for j in range(1, 6):
            for side in (-1, 1):
                if random.random() < 0.15: continue
                h = random.uniform(0.5, 2.0)
                rbox(f'B{i}{j}{side}', (2.0, 2.0, h), (i * spacing, side * (3.5 + (j - 1) * spacing), h / 2), wm, bevel=0.04, seg=2)

def gauge(loc=(0, 0, 1.4), r=1.0, needle_deg=0.0):
    """Fuel gauge facing -Y. needle_deg: 0 = F (right), 180 = E (left)."""
    chrome = lib.mat('chrome', '#e6e8ea', metal=1, rough=0.08)
    face = lib.mat('face', '#0c0d0f', rough=0.35, coat=0.6)
    tick = lib.mat('tick', '#f4f4f4', emit='#ffffff', emit_str=2.0)
    red = lib.mat('redzone', '#ff3b30', emit='#ff3b30', emit_str=3.0)
    ndl = lib.mat('needle', '#ff6a1f', emit='#ff6a1f', emit_str=8)
    x, y, z = loc
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.07, location=loc, rotation=(math.pi / 2, 0, 0), major_segments=128)
    b = bpy.context.object; b.data.materials.append(chrome); lib.smooth(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.06, location=(x, y + 0.03, z), rotation=(math.pi / 2, 0, 0), vertices=128)
    f = bpy.context.object; f.data.materials.append(face)
    for k in range(9):   # ticks over the upper 180 deg
        a = math.radians(180 - 22.5 * k); ln = 0.16 if k % 2 == 0 else 0.09
        p0 = Vector((x + (r - 0.12) * math.cos(a), y - 0.01, z + (r - 0.12) * math.sin(a)))
        p1 = Vector((x + (r - 0.12 - ln) * math.cos(a), y - 0.01, z + (r - 0.12 - ln) * math.sin(a)))
        lib.tube_along(f'tick{k}', [p0, p1], 0.012, red if k == 0 else tick)
    text3d('E', (x - r * 0.62, y - 0.02, z + 0.22), size=0.26, m=tick, extrude=0.005)
    text3d('F', (x + r * 0.62, y - 0.02, z + 0.22), size=0.26, m=tick, extrude=0.005)
    # pump icon-ish dot
    a = math.radians(needle_deg)
    lib.tube_along('Needle', [Vector((x, y - 0.03, z)), Vector((x + (r - 0.2) * math.cos(a), y - 0.03, z + (r - 0.2) * math.sin(a)))], 0.022, ndl)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.05, location=(x, y - 0.05, z), rotation=(math.pi / 2, 0, 0), vertices=48)
    c = bpy.context.object; c.data.materials.append(chrome)

def pedal(loc=(0, 0, 0), press=0.0):
    """Floor-hinged accelerator on a carpet mat. press 0 = released (40 deg), 1 = floored (12 deg)."""
    rubber = lib.mat('pedal_rubber', '#1a1b1e', rough=0.8)
    alu = lib.mat('pedal_alu', '#cfd2d6', metal=1, rough=0.25)
    carpet = lib.noisy_metal('carpet', '#121314', rough=0.95, bump=0.8, scale=400, metal=0.0)
    x, y, z = loc
    rbox('Mat', (1.6, 1.8, 0.06), (x, y, z + 0.03), carpet, bevel=0.03)
    rbox('Hinge', (0.5, 0.14, 0.1), (x, y + 0.55, z + 0.1), alu, bevel=0.02)
    root = lib.empty('PedalPivot', (x, y + 0.55, z + 0.12))
    ang = -math.radians(40 - 28 * press); root.rotation_euler = (ang, 0, 0)
    pad = rbox('PedalPad', (0.5, 1.15, 0.07), (0, -0.58, 0.03), rubber, bevel=0.03); pad.parent = root
    for k in range(6):
        st = rbox(f'PedalRib{k}', (0.44, 0.04, 0.02), (0, -0.1 - k * 0.18, 0.075), alu, bevel=0.008); st.parent = root
    return root
