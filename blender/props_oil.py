# Props for the Oil Change explainer: service booklet, dipstick, oil drop, odometer, calendar, vials,
# condition plinths, interval towers, oil bottle, oil filter, covered car. All generic / unbranded.
import bpy, math, random
from mathutils import Vector
import lib, props, car

NAVY, GOLD, CREAM, INK, RED = '#1d2a44', '#d9b45a', '#f3eee2', '#1b1c1f', '#d7262e'
ORANGE = '#ff8a3d'

def _parent(objs, root):
    for o in objs:
        o.parent = root
    return objs

def txt(body, loc, size, m, font='Montserrat-ExtraBold.ttf', align='CENTER', extrude=0.004, rot=(math.pi / 2, 0, 0)):
    return props.text3d(body, loc, size=size, font=font, extrude=extrude, m=m, rot=rot, align=align, bevel=0.0015)

# ------------------------------------------------------------------ oil materials
def oil_mat(name, color='#c98a1c', trans=0.85):
    m = lib.mat(name, color, rough=0.03, trans=trans, ior=1.47, coat=0.6)
    return m

# ------------------------------------------------------------------ service booklet
def booklet(name, loc, rot_z=0.0, mode='closed', open_deg=18, scale=1.0):
    """mode: closed (front cover) | normal (schedule page) | severe (severe-conditions page). Stands upright facing -Y."""
    root = lib.empty(name, loc); root.rotation_euler = (0, 0, rot_z); root.scale = (scale,) * 3
    navy = lib.mat(name + '_navy', NAVY, rough=0.45, coat=0.3)
    gold = lib.mat(name + '_gold', GOLD, metal=1, rough=0.25)
    cream = lib.mat(name + '_cream', CREAM, rough=0.7)
    ink = lib.mat(name + '_ink', INK, rough=0.6)
    grey = lib.mat(name + '_grey', '#9a968d', rough=0.7)
    red = lib.mat(name + '_red', RED, rough=0.5)
    org = lib.mat(name + '_org', ORANGE, rough=0.5)
    W, H = 1.5, 2.0
    if mode == 'closed':
        objs = [props.rbox(name + '_cover', (W + 0.06, 0.2, H + 0.06), (0, 0, H / 2), navy, bevel=0.03, seg=3),
                props.rbox(name + '_pages', (W - 0.02, 0.17, H - 0.04), (0.06, 0.01, H / 2), cream, bevel=0.01, seg=2)]
        objs[1].location.x = 0.05
        y = -0.104
        objs += [txt('SERVICE', (0, y, H * 0.62), 0.24, gold), txt('BOOKLET', (0, y, H * 0.62 - 0.3), 0.24, gold),
                 props.rbox(name + '_line', (0.9, 0.01, 0.025), (0, y, H * 0.36), gold, bevel=0.005, seg=1),
                 txt("OWNER'S MAINTENANCE GUIDE", (0, y, H * 0.29), 0.075, gold, font='Montserrat-Bold.ttf')]
        _parent(objs, root)
        return root
    a = math.radians(open_deg)
    for side in (-1, 1):   # -1 = left page, +1 = right page
        hinge = lib.empty(f'{name}_hinge{side}', (0, 0, 0)); hinge.parent = root
        hinge.rotation_euler = (0, 0, -side * a)
        cx = side * W / 2
        board = props.rbox(f'{name}_board{side}', (W + 0.05, 0.04, H + 0.06), (cx, 0.05, H / 2), navy, bevel=0.015, seg=2)
        page = props.rbox(f'{name}_page{side}', (W - 0.02, 0.07, H - 0.02), (cx, 0.0, H / 2), cream, bevel=0.01, seg=2)
        _parent([board, page], hinge)
        y = -0.04
        items = []
        if side == -1:     # left page: schedule grid (ruled lines + small text blocks)
            items.append(txt('SCHEDULE' if mode == 'normal' else 'NOTES', (cx, y, H - 0.22), 0.09, grey, font='Montserrat-Bold.ttf'))
            for k in range(10):
                items.append(props.rbox(f'{name}_rule{k}', (W - 0.3, 0.005, 0.008), (cx, y, H - 0.42 - k * 0.15), grey, bevel=0.002, seg=1))
                items.append(props.rbox(f'{name}_blk{k}', (random.uniform(0.25, 0.7), 0.005, 0.035), (cx - 0.35, y, H - 0.36 - k * 0.15), grey, bevel=0.002, seg=1))
        elif mode == 'normal':
            items += [txt('MAINTENANCE SCHEDULE', (cx, y, H - 0.2), 0.085, grey, font='Montserrat-Bold.ttf'),
                      txt('ENGINE OIL', (cx, y, H - 0.5), 0.15, ink),
                      props.rbox(f'{name}_hl', (W - 0.16, 0.006, 0.46), (cx, y + 0.008, H * 0.5), org, bevel=0.03, seg=3),
                      txt('10,000 km', (cx, y - 0.004, H * 0.5), 0.27, ink, font='Montserrat-ExtraBold.ttf'),
                      txt('or 12 months', (cx, y, H * 0.5 - 0.42), 0.15, ink, font='Montserrat-Bold.ttf'),
                      txt('whichever comes first', (cx, y, H * 0.5 - 0.66), 0.085, grey, font='Montserrat-Bold.ttf')]
        else:   # severe page with red tab
            items += [props.rbox(f'{name}_tab', (0.12, 0.08, 0.5), (cx + W / 2 + 0.02, 0.0, H * 0.72), red, bevel=0.02, seg=2),
                      props.rbox(f'{name}_band', (W - 0.1, 0.006, 0.34), (cx, y + 0.008, H - 0.3), red, bevel=0.02, seg=2),
                      txt('SEVERE CONDITIONS', (cx, y - 0.004, H - 0.3), 0.105, lib.mat(name + '_w', '#ffffff', rough=0.5))]
            for k, line in enumerate(('Stop-go traffic', 'Short trips', 'Dusty roads', 'Hot climate')):
                z = H - 0.66 - k * 0.2
                items += [props.rbox(f'{name}_bul{k}', (0.06, 0.006, 0.06), (cx - 0.55, y, z), red, bevel=0.01, seg=1),
                          txt(line, (cx - 0.45, y, z), 0.1, ink, font='Montserrat-Bold.ttf', align='LEFT')]
            items += [txt('Engine oil:', (cx, y, 0.62), 0.1, ink, font='Montserrat-Bold.ttf'),
                      txt('HALF interval', (cx, y, 0.38), 0.17, lib.mat(name + '_red2', RED, rough=0.5))]
        _parent(items, hinge)
    # spine
    sp = props.rbox(name + '_spine', (0.12, 0.12, H + 0.06), (0, 0.1, H / 2), navy, bevel=0.03, seg=3); sp.parent = root
    return root

# ------------------------------------------------------------------ dipstick
def dipstick(name, loc, rot=(0, 0, 0), coat=0.55, oil='#0d0a07', oil_trans=0.0, drip=True, scale=1.0):
    """Vertical dipstick: yellow loop handle on top, blade with MIN/MAX marks at the bottom (z=0)."""
    root = lib.empty(name, loc); root.rotation_euler = rot; root.scale = (scale,) * 3
    steel = lib.mat(name + '_steel', '#cfd3d8', metal=1, rough=0.18)
    yellow = lib.mat(name + '_yel', '#f5c400', rough=0.35, coat=0.5)
    dark = lib.mat(name + '_mark', '#3a3d42', metal=1, rough=0.3)
    om = lib.mat(name + '_oil', oil, rough=0.02, coat=1.0, trans=oil_trans, ior=1.47)
    objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=2.0, location=(0, 0, 1.6), vertices=24)
    o = bpy.context.object; o.data.materials.append(steel); lib.smooth(o); objs.append(o)
    objs.append(props.rbox(name + '_blade', (0.11, 0.022, 0.75), (0, 0, 0.375), steel, bevel=0.01, seg=2))
    for z, w in ((0.18, 0.13), (0.5, 0.13)):      # MIN / MAX notches
        objs.append(props.rbox(f'{name}_n{z}', (w, 0.03, 0.025), (0, 0, z), dark, bevel=0.004, seg=1))
    for z in (0.26, 0.34, 0.42):                  # hatch between marks
        objs.append(props.rbox(f'{name}_h{z}', (0.07, 0.028, 0.012), (0, 0, z), dark, bevel=0.003, seg=1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.22, location=(0, 0, 2.66), vertices=48)
    c = bpy.context.object; c.data.materials.append(yellow); lib.smooth(c); objs.append(c)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.045, location=(0, 0, 2.95), rotation=(math.pi / 2, 0, 0), major_segments=64)
    t = bpy.context.object; t.data.materials.append(yellow); lib.smooth(t); objs.append(t)
    if coat > 0:      # oil film on the blade (slightly thicker box, glossy) + drips
        objs.append(props.rbox(name + '_film', (0.116, 0.026 if oil_trans > 0 else 0.032, coat), (0, 0, coat / 2), om, bevel=0.01, seg=3))
        if drip:
            for k, (z, s) in enumerate(((-0.08, 1.0), (-0.42, 0.7))):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03 * s, location=(0, 0, z), segments=32, ring_count=16)
                d = bpy.context.object; d.scale = (1, 1, 1.6); d.data.materials.append(om); lib.smooth(d); objs.append(d)
            bpy.ops.mesh.primitive_cone_add(radius1=0.03, radius2=0.004, depth=0.07, location=(0, 0, -0.02), rotation=(math.pi, 0, 0), vertices=32)
            nk = bpy.context.object; nk.data.materials.append(om); lib.smooth(nk); objs.append(nk)
    _parent(objs, root)
    return root

# ------------------------------------------------------------------ oil drop macro
def oil_drop(name, loc, r=1.1, color='#d08f1e', trans=0.9, soot_in=60, soot_out=26, seed=4):
    random.seed(seed)
    root = lib.empty(name, loc)
    om = lib.mat(name + '_m', color, rough=0.02, trans=trans, ior=1.47, coat=1.0)
    soot = lib.mat(name + '_soot', '#0b0b0c', rough=0.9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=96, ring_count=48)
    d = bpy.context.object; d.name = name + '_drop'; d.scale = (1, 1, 1.12); d.data.materials.append(om); lib.smooth(d); d.parent = root
    for i in range(soot_in):    # captured particles, suspended inside
        v = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        if v.length > 1: v.normalize()
        p = v * r * random.uniform(0.2, 0.82)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.018, 0.045), location=p, subdivisions=2)
        s = bpy.context.object; s.data.materials.append(soot); s.parent = root
    trail = lib.mat(name + '_trail', '#5a5a5e', emit='#8a8a90', emit_str=0.6)
    for i in range(soot_out):   # incoming particles with short motion trails
        a, b = random.uniform(0, 2 * math.pi), random.uniform(-0.6, 0.6)
        dirv = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b) * 0.4 - 0.2, math.sin(b)))
        dirv.normalize(); dist = random.uniform(1.4, 2.6) * r
        p = dirv * dist
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.025, 0.05), location=p, subdivisions=2)
        s = bpy.context.object; s.data.materials.append(soot); s.parent = root
        lib.tube_along(f'{name}_tr{i}', [p + dirv * 0.05, p + dirv * random.uniform(0.35, 0.7)], 0.006, trail).parent = root
    return root

# ------------------------------------------------------------------ odometer, calendar, vials
def odometer(name, loc, value='10,000', unit='km', scale=1.0):
    root = lib.empty(name, loc); root.scale = (scale,) * 3
    bezel = lib.mat(name + '_bez', '#c9ccd0', metal=1, rough=0.15)
    face = lib.mat(name + '_face', '#08090a', rough=0.25, coat=1.0)
    dig = lib.mat(name + '_dig', '#ffffff', emit='#eaf4ff', emit_str=5)
    org = lib.mat(name + '_org', ORANGE, emit=ORANGE, emit_str=5)
    lab = lib.mat(name + '_lab', '#8d939b', emit='#8d939b', emit_str=1.2)
    objs = [props.rbox(name + '_bz', (2.7, 0.24, 1.0), (0, 0.04, 0), bezel, bevel=0.12, seg=6),
            props.rbox(name + '_fc', (2.5, 0.26, 0.82), (0, 0.0, 0), face, bevel=0.1, seg=6),
            txt('ODO', (-0.95, -0.14, 0.24), 0.12, lab, font='Montserrat-Bold.ttf'),
            txt(value, (-0.12, -0.14, -0.05), 0.46, dig, font='Montserrat-Bold.ttf'),
            txt(unit, (0.98, -0.14, -0.1), 0.2, org, font='Montserrat-Bold.ttf')]
    _parent(objs, root)
    return root

def calendar(name, loc, big='12', head='MAHINE', scale=1.0, rot_z=0.0):
    root = lib.empty(name, loc); root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rot_z)
    white = lib.mat(name + '_w', '#f5f5f3', rough=0.6)
    red = lib.mat(name + '_r', RED, rough=0.45, coat=0.3)
    ink = lib.mat(name + '_ink', INK, rough=0.6)
    wt = lib.mat(name + '_wt', '#ffffff', rough=0.5)
    ring = lib.mat(name + '_ring', '#c9ccd0', metal=1, rough=0.2)
    objs = [props.rbox(name + '_body', (1.4, 0.22, 1.5), (0, 0, 0.75), white, bevel=0.05, seg=4),
            props.rbox(name + '_head', (1.42, 0.24, 0.42), (0, 0, 1.36), red, bevel=0.05, seg=4),
            txt(head, (0, -0.125, 1.33), 0.17, wt),
            txt(big, (0, -0.115, 0.62), 0.62, ink, font='Anton-Regular.ttf')]
    for x in (-0.4, 0.4):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.022, location=(x, 0, 1.6), rotation=(0, math.pi / 2, 0))
        t = bpy.context.object; t.data.materials.append(ring); objs.append(t)
    for k in range(4):   # page edges below
        objs.append(props.rbox(f'{name}_pg{k}', (1.38, 0.2, 0.012), (0, 0.01, 0.012 + k * 0.014), lib.mat(f'{name}_pgm{k}', '#e3e1dc', rough=0.8), bevel=0.003, seg=1))
    _parent(objs, root)
    return root

def vials(name, loc, colors=('#e7b445', '#c98a1c', '#7a4a14', '#2a1a0c', '#0b0907'), spacing=0.38):
    root = lib.empty(name, loc)
    glass = lib.mat(name + '_glass', '#ffffff', rough=0.02, trans=1.0, ior=1.5)
    for i, c in enumerate(colors):
        x = (i - (len(colors) - 1) / 2) * spacing
        bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.7, location=(x, 0, 0.35), vertices=48)
        g = bpy.context.object; g.data.materials.append(glass); lib.smooth(g); g.parent = root
        bpy.ops.mesh.primitive_cylinder_add(radius=0.115, depth=0.5, location=(x, 0, 0.27), vertices=48)
        o = bpy.context.object; o.data.materials.append(lib.mat(f'{name}_o{i}', c, rough=0.05, trans=0.6 if i < 2 else 0.0, ior=1.47)); lib.smooth(o); o.parent = root
    return root

# ------------------------------------------------------------------ condition plinths (traffic / short trips / dust / heat)
def mini_car(name, loc, paint, rot_z=0.0, s=0.24):
    r = car.build(name, paint=paint, loc=loc, rot_z=rot_z); r.scale = (s, s, s); return r

def condition_plinth(kind, loc, r=0.95):
    x, y, z = loc
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.16, location=(x, y, z + 0.08), vertices=96)
    p = bpy.context.object; p.name = 'Cond_' + kind; lib.smooth(p)
    p.data.materials.append(lib.mat('cond_top', '#1d1f23', rough=0.3, coat=0.5))
    bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.01, minor_radius=0.012, location=(x, y, z + 0.162))
    lib_ring = bpy.context.object; lib_ring.data.materials.append(lib.mat('cond_ring_' + kind, ORANGE, emit=ORANGE, emit_str=4))
    top = z + 0.16
    if kind == 'traffic':
        for k, c in enumerate(('#e8e9eb', '#3a3d42', '#9aa3ad')):
            mini_car(f'tr{k}', (x - 0.55 + k * 0.52, y - 0.1 + k * 0.1, top), c, rot_z=math.radians(8), s=0.2)
    elif kind == 'short':
        house = lib.mat('house', '#eceef0', rough=0.6)
        props.rbox('home', (0.32, 0.32, 0.3), (x - 0.55, y + 0.25, top + 0.15), house, bevel=0.02, seg=2)
        props.rbox('shop', (0.36, 0.3, 0.24), (x + 0.55, y + 0.25, top + 0.12), house, bevel=0.02, seg=2)
        dash = lib.mat('trip_dash', ORANGE, emit=ORANGE, emit_str=3)
        pts = [Vector((x - 0.55 + 1.1 * t, y - 0.15 - 0.35 * math.sin(math.pi * t), top + 0.02)) for t in [i / 12 for i in range(13)]]
        lib.tube_along('trip', pts, 0.018, dash)
        mini_car('tripcar', (x, y - 0.45, top), '#e8e9eb', rot_z=0, s=0.16)
    elif kind == 'dust':
        mini_car('dustcar', (x + 0.1, y, top), '#c9b28a', rot_z=math.radians(-10), s=0.22)
        random.seed(11)
        dm = lib.mat('dust', '#c8ab7a', rough=0.95, alpha=1.0)
        for i in range(70):
            a = random.uniform(0, 2 * math.pi); d = random.uniform(0.2, 0.85)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.02, 0.07),
                                                  location=(x - 0.45 + d * math.cos(a) * 0.6, y + d * math.sin(a) * 0.5, top + random.uniform(0.03, 0.45)), subdivisions=2)
            s = bpy.context.object; s.data.materials.append(dm)
    elif kind == 'heat':
        mini_car('heatcar', (x, y + 0.1, top), '#e8e9eb', rot_z=math.radians(-10), s=0.2)
        sun = lib.mat('sun', '#ffb43a', emit='#ffa21f', emit_str=14)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x + 0.3, y, top + 0.95), segments=48, ring_count=24)
        bpy.context.object.data.materials.append(sun)
        for k in range(12):
            a = 2 * math.pi * k / 12
            p0 = Vector((x + 0.3 + 0.28 * math.cos(a), y - 0.02, top + 0.95 + 0.28 * math.sin(a)))
            p1 = Vector((x + 0.3 + 0.42 * math.cos(a), y - 0.02, top + 0.95 + 0.42 * math.sin(a)))
            lib.tube_along(f'ray{k}', [p0, p1], 0.018, sun)
    return p

# ------------------------------------------------------------------ interval towers
def towers(loc=(0, 0, 0), full=3.0):
    x, y, z = loc
    white = lib.mat('tw_white', '#f2f3f5', rough=0.2, coat=0.8)
    org = lib.mat('tw_org', ORANGE, rough=0.3, coat=0.6)
    band = lib.mat('tw_band', '#ffc27a', emit='#ff9a3d', emit_str=1.5, rough=0.3)
    ghost = lib.mat('tw_ghost', '#ffffff', rough=0.1, trans=1.0, ior=1.2)
    wtxt = lib.mat('tw_txt', '#ffffff', emit='#ffffff', emit_str=2.5)
    otxt = lib.mat('tw_otxt', ORANGE, emit=ORANGE, emit_str=3)
    out = {}
    out['Booklet'] = props.rbox('TowerBooklet', (0.75, 0.75, full), (x - 0.75, y, z + full / 2), white, bevel=0.05)
    props.rbox('TowerCity', (0.75, 0.75, full * 0.5), (x + 0.75, y, z + full * 0.25), org, bevel=0.05)
    props.rbox('TowerBand', (0.77, 0.77, full * 0.25), (x + 0.75, y, z + full * 0.625), band, bevel=0.03)
    props.rbox('TowerGhost', (0.76, 0.76, full * 0.25), (x + 0.75, y, z + full * 0.875), ghost, bevel=0.03)
    txt('10,000', (x - 0.75, y - 0.1, z + full + 0.3), 0.3, wtxt, font='Montserrat-ExtraBold.ttf')
    txt('5,000', (x + 1.45, y - 0.4, z + full * 0.5), 0.2, otxt, font='Montserrat-ExtraBold.ttf', align='LEFT')
    txt('7,500', (x + 1.45, y - 0.4, z + full * 0.75), 0.2, otxt, font='Montserrat-ExtraBold.ttf', align='LEFT')
    return out

# ------------------------------------------------------------------ oil bottle + filter
def oil_bottle(name, loc, rot_z=0.0, scale=1.0):
    root = lib.empty(name, loc); root.rotation_euler = (0, 0, rot_z); root.scale = (scale,) * 3
    body = lib.mat(name + '_b', '#1e1f22', rough=0.35, coat=0.4)
    cap = lib.mat(name + '_cap', '#e0262c', rough=0.4)
    lab = lib.mat(name + '_lab', '#e9b23a', rough=0.45)
    ink = lib.mat(name + '_ink', INK, rough=0.5)
    objs = [props.rbox(name + '_body', (1.0, 0.5, 1.4), (0, 0, 0.7), body, bevel=0.14, seg=6),
            props.rbox(name + '_shoulder', (0.7, 0.42, 0.25), (-0.12, 0, 1.45), body, bevel=0.1, seg=4)]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.22, location=(-0.2, 0, 1.62), vertices=48)
    c = bpy.context.object; c.data.materials.append(cap); lib.smooth(c); objs.append(c)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.06, location=(0.28, 0, 1.42), rotation=(math.pi / 2, 0, 0))
    h = bpy.context.object; h.data.materials.append(body); objs.append(h)
    objs += [props.rbox(name + '_label', (0.8, 0.02, 0.8), (0, -0.255, 0.68), lab, bevel=0.03, seg=2),
             txt('ENGINE', (0, -0.27, 0.86), 0.15, ink), txt('OIL', (0, -0.27, 0.66), 0.2, ink),
             txt('4 L', (0, -0.27, 0.44), 0.11, ink, font='Montserrat-Bold.ttf')]
    _parent(objs, root)
    return root

def oil_filter(name, loc, scale=1.0):
    root = lib.empty(name, loc); root.scale = (scale,) * 3
    can = lib.mat(name + '_can', '#1f4fa8', metal=0.4, rough=0.3, coat=0.8)
    plate = lib.mat(name + '_plate', '#c9ccd0', metal=1, rough=0.25)
    rub = lib.mat(name + '_rub', '#111112', rough=0.7)
    wt = lib.mat(name + '_wt', '#ffffff', rough=0.5)
    objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.85, location=(0, 0, 0.47), vertices=96)
    c = bpy.context.object; c.data.materials.append(can); lib.smooth(c); objs.append(c)
    b = c.modifiers.new('bev', 'BEVEL'); b.width = 0.04; b.segments = 4; b.limit_method = 'ANGLE'
    for k in range(18):   # wrench flutes near the top
        a = 2 * math.pi * k / 18
        objs.append(props.rbox(f'{name}_fl{k}', (0.05, 0.05, 0.14), (0.425 * math.cos(a), 0.425 * math.sin(a), 0.83), can, bevel=0.015, seg=2, rot=(0, 0, a)))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=0.04, location=(0, 0, 0.03), vertices=96)
    p = bpy.context.object; p.data.materials.append(plate); objs.append(p)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.025, location=(0, 0, 0.01))
    t = bpy.context.object; t.data.materials.append(rub); objs.append(t)
    objs += [props.rbox(name + '_band', (0.6, 0.02, 0.2), (0, -0.42, 0.45), wt, bevel=0.02, seg=2),
             txt('OIL FILTER', (0, -0.435, 0.45), 0.08, lib.mat(name + '_ink', INK, rough=0.5), font='Montserrat-Bold.ttf')]
    _parent(objs, root)
    return root

# ------------------------------------------------------------------ covered car
def covered_car(name, loc, rot_z=0.0):
    r = car.build(name, paint='#3a3d42', loc=loc, rot_z=rot_z)
    bpy.context.view_layer.update()
    parts = [o for o in r.children if o.name.startswith(name + '_Body') or o.name.startswith(name + '_Glass')]
    bpy.ops.object.select_all(action='DESELECT')
    dup = []
    for o in parts:
        d = o.copy(); d.data = o.data.copy(); d.parent = None; d.matrix_world = o.matrix_world.copy(); lib.link(d); dup.append(d)
    for d in dup: d.select_set(True)
    bpy.context.view_layer.objects.active = dup[0]
    bpy.ops.object.join(); cov = bpy.context.object; cov.name = name + '_Cover'
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    cov.scale = (1.035, 1.06, 1.05)
    m = cov.modifiers.new('rm', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.05
    tex = bpy.data.textures.new('wrinkle', 'CLOUDS'); tex.noise_scale = 0.35
    dp = cov.modifiers.new('dp', 'DISPLACE'); dp.texture = tex; dp.strength = 0.05
    sm = cov.modifiers.new('sm', 'SMOOTH'); sm.iterations = 6; sm.factor = 0.8
    cov.data.materials.clear()
    cov.data.materials.append(lib.noisy_metal('cover_cloth', '#9aa0a6', rough=0.9, bump=0.5, scale=250, metal=0.0))
    for p in cov.data.polygons: p.use_smooth = True
    for o in parts: o.hide_render = True
    return r
