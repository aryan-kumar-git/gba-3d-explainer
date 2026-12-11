# Shared Blender helpers for the Turbo vs NA explainer: studio, camera, materials, procedural parts.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
HDRI = os.environ.get('GBA_HDRI', os.path.join(HERE, '..', 'assets', 'hdri'))

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def reset(samples=96, engine='CYCLES', res=(1080, 1920), pct=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = engine
    if engine == 'CYCLES':
        p = bpy.context.preferences.addons['cycles'].preferences
        try:
            p.compute_device_type = 'METAL'; p.get_devices()
            for d in p.devices: d.use = True
            sc.cycles.device = 'GPU'
        except Exception as e:
            print('GPU setup failed', e)
        sc.cycles.samples = samples; sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.render.fps = 30
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.image_settings.file_format = 'PNG'
    return sc

def world_hdri(name='studio_small_09', strength=0.9, rot_deg=0, bg_strength=None):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value[2] = math.radians(rot_deg)
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(HDRI, name + '.hdr'))
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return w

def mat(name, color='#808080', metal=0.0, rough=0.4, coat=0.0, emit=None, emit_str=0.0, alpha=1.0, trans=0.0, ior=1.45, aniso=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(color) if isinstance(color, str) else color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    if coat: p.inputs['Coat Weight'].default_value = coat
    if trans: p.inputs['Transmission Weight'].default_value = trans; p.inputs['IOR'].default_value = ior
    if aniso: p.inputs['Anisotropic'].default_value = aniso
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit); p.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    return m

def noisy_metal(name, color, rough=0.4, bump=0.15, scale=60.0, metal=1.0):
    """Cast/brushed metal with a little surface noise, so studio reflections don't look CG-perfect."""
    m = mat(name, color, metal=metal, rough=rough)
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.002
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.75; mr.inputs['To Max'].default_value = rough * 1.25
    nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m

def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o

def smooth(o, ang=35):
    for p in o.data.polygons: p.use_smooth = True
    try:
        mod = o.modifiers.new('ws', 'WEIGHTED_NORMAL'); mod.keep_sharp = True
    except Exception: pass
    return o

def cyclorama(color='#3a3c40', rough=0.55, width=60, depth=40, height=30, radius=6, y_back=8):
    """Seamless studio backdrop: floor that curves up into a back wall."""
    me = bpy.data.meshes.new('cyc'); bm = bmesh.new()
    prof = [(-depth, 0.0), (y_back - radius, 0.0)]
    for i in range(1, 16):
        a = math.pi / 2 * i / 16
        prof.append((y_back - radius + radius * math.sin(a), radius - radius * math.cos(a)))
    prof += [(y_back, radius), (y_back, height)]
    vs_l = [bm.verts.new((-width / 2, y, z)) for y, z in prof]
    vs_r = [bm.verts.new((width / 2, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((vs_l[i], vs_r[i], vs_r[i + 1], vs_l[i + 1]))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('Cyclorama', me)); smooth(o)
    o.data.materials.append(mat('cyc', color, rough=rough))
    return o

def area(name, loc, target, size, power, color='#ffffff', shape='RECTANGLE', size_y=None):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = power; d.color = lin(color)[:3]
    d.shape = shape
    if size_y: d.size_y = size_y
    o = link(bpy.data.objects.new(name, d)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def camera(loc, target, lens=50, dof_obj=None, fstop=4.0, name='Cam'):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
    c = link(bpy.data.objects.new(name, cd)); c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = c
    if dof_obj is not None:
        cd.dof.use_dof = True; cd.dof.focus_object = dof_obj; cd.dof.aperture_fstop = fstop
    return c

def empty(name, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None)); e.location = loc; return e

# ---------------------------------------------------------------- procedural turbo parts
def blade_wheel(name, r_in=0.16, r_out=0.62, length=0.55, n=11, sweep=55, thick=0.018, hub_r=(0.12, 0.30),
                splitters=False, inducer_twist=35, m=None):
    """Radial-flow wheel along +X: hub cone + n curved blades (and optional half-height splitter blades)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    # hub: cone of revolution, radius grows from hub_r[0] at x=0 to hub_r[1] at x=length, then a back disc
    seg = 64; rings = 12; prof = []
    for i in range(rings + 1):
        t = i / rings; prof.append((t * length, hub_r[0] + (hub_r[1] - hub_r[0]) * (t ** 1.6)))
    prof.append((length, r_out * 0.98)); prof.append((length + 0.05, r_out * 0.98)); prof.append((length + 0.06, 0.05))
    ring_vs = []
    for x, r in prof:
        ring_vs.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for a, b in zip(ring_vs[:-1], ring_vs[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    def blade(phase, frac=1.0):
        ns, nr = 14, 6; grid = []
        s0 = 0 if frac == 1.0 else 1 - frac
        for i in range(ns + 1):
            t = s0 + (1 - s0) * i / ns            # axial position 0..1
            x = t * length
            hub = hub_r[0] + (hub_r[1] - hub_r[0]) * (t ** 1.6)
            tip = r_in + (r_out - r_in) * (t ** 1.3) + 0.12 * (1 - t)
            row = []
            for j in range(nr + 1):
                u = j / nr; r = hub + (tip - hub) * u
                ang = phase + math.radians(sweep) * (t ** 2) + math.radians(inducer_twist) * (1 - t) ** 2 * u
                row.append(bm.verts.new((x, r * math.cos(ang), r * math.sin(ang))))
            grid.append(row)
        for i in range(ns):
            for j in range(nr):
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    for k in range(n):
        blade(2 * math.pi * k / n)
        if splitters: blade(2 * math.pi * (k + 0.5) / n, frac=0.55)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
    smooth(o)
    if m: o.data.materials.append(m)
    return o

def volute(name, r0=0.72, r_growth=0.22, t0=0.10, t_growth=0.20, turns=1.0, outlet_len=1.1, m=None, flip=False):
    """Snail housing: a tube spiralling around the X axis whose radius and cross-section grow, plus a tangent outlet."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nu, nv = 120, 32; rings = []
    def frame(theta):
        s = theta / (2 * math.pi * turns)
        R = r0 + r_growth * s; tr = t0 + t_growth * s
        c = Vector((0, R * math.cos(theta), R * math.sin(theta)))
        radial = Vector((0, math.cos(theta), math.sin(theta)))
        return c, radial, tr
    for i in range(nu + 1):
        th = 2 * math.pi * turns * i / nu
        c, radial, tr = frame(th)
        rings.append([bm.verts.new(c + tr * (math.cos(2 * math.pi * j / nv) * radial + math.sin(2 * math.pi * j / nv) * Vector((1, 0, 0)))) for j in range(nv)])
    # outlet: straight tube continuing tangentially from the end
    th = 2 * math.pi * turns; c, radial, tr = frame(th)
    tang = Vector((0, -math.sin(th), math.cos(th)))
    for i in range(1, 9):
        cc = c + tang * outlet_len * i / 8
        rings.append([bm.verts.new(cc + tr * (math.cos(2 * math.pi * j / nv) * radial + math.sin(2 * math.pi * j / nv) * Vector((1, 0, 0)))) for j in range(nv)])
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(nv):
            bm.faces.new((a[j], a[(j + 1) % nv], b[(j + 1) % nv], b[j]))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); smooth(o)
    so = o.modifiers.new('wall', 'SOLIDIFY'); so.thickness = 0.03
    if m: o.data.materials.append(m)
    if flip: o.scale.x = -1
    return o

def tube_along(name, pts, radius, m, bevel_res=6, taper=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    try: cu.use_uv_as_generated = True
    except Exception: pass
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m)
    return o

def flow_material(name, color, strength=6.0, speed_offset=0.0, dash=14.0):
    """Emissive streak material with moving dashes along the curve (uses the curve's generated U coordinate)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(color); em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; add.inputs[1].default_value = speed_offset; add.name = 'phase'
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = dash
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0, 0, 0, 1); e[1].position = 0.55; e[1].color = (1, 1, 1, 1)
    e3 = ramp.color_ramp.elements.new(0.7); e3.color = (0, 0, 0, 1)
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    nt.links.new(sep.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[0])
    nt.links.new(add.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('WROTE', path)
