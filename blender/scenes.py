# One function per storyboard scene; each builds the scene at its style-frame moment.
import bpy, math
from mathutils import Vector
import lib, turbo_rig

def studio(samples, pct, hdri='studio_small_09', cyc='#2b2d31', hdri_str=0.7, rot=0):
    lib.reset(samples=samples, pct=pct)
    lib.world_hdri(hdri, strength=hdri_str, rot_deg=rot)
    lib.cyclorama(color=cyc)

def S03(samples, pct):
    """Hero: cutaway turbo, hot exhaust spinning the turbine."""
    studio(samples, pct)
    rig = turbo_rig.build(cut=False, glass=True, flows=True, spin_deg=10, intake_on=0.35)
    rig.location = (0, 0, 1.45); rig.rotation_euler = (0, 0, math.radians(-30))
    lib.area('key', (-4.5, -5.5, 6.5), (0, 0, 1.4), 4, 1100)
    lib.area('rim', (4.0, 3.5, 4.0), (0, 0, 1.4), 3, 900, '#e8f0ff')
    lib.area('top', (0, 0, 8), (0, 0, 1.4), 6, 350)
    f = lib.empty('focus', (0, 0, 1.45))
    lib.camera((-0.6, -11.0, 5.0), (0.0, 0, 1.45), lens=40, dof_obj=f, fstop=8)

def S04(samples, pct):
    """Compressor side: cool air rammed into the engine."""
    studio(samples, pct)
    rig = turbo_rig.build(cut=False, glass=True, flows=True, spin_deg=25, exhaust_on=0.3)
    rig.location = (0, 0, 1.45); rig.rotation_euler = (0, 0, math.radians(215))
    lib.area('key', (-4.5, -5.5, 6.5), (0, 0, 1.4), 4, 1100)
    lib.area('rim', (4.0, 3.5, 4.0), (0, 0, 1.4), 3, 900, '#e8f0ff')
    lib.area('top', (0, 0, 8), (0, 0, 1.4), 6, 350)
    f = lib.empty('focus', (0.5, 0, 1.45))
    lib.camera((1.2, -8.0, 4.0), (0.3, 0, 1.4), lens=45, dof_obj=f, fstop=6)

import engine

def plinth(loc, r=1.5, h=0.18, name='Plinth'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(loc[0], loc[1], h / 2), vertices=128)
    o = bpy.context.object; o.name = name; lib.smooth(o)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = 0.03; b.segments = 3; b.limit_method = 'ANGLE'
    o.data.materials.append(lib.mat('plinth', '#1d1f22', rough=0.25, coat=0.4))
    # thin light ring
    bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.02, minor_radius=0.012, location=(loc[0], loc[1], h + 0.002))
    t = bpy.context.object; t.data.materials.append(lib.mat('ring', '#ffffff', emit='#ffffff', emit_str=3))
    return o

def lights_engine(target=(0, 0, 0.9), k=1.0):
    lib.area('key', (-4.5, -6.0, 6.5), target, 5, 1600 * k)
    lib.area('rim', (4.5, 4.0, 4.5), target, 4, 1300 * k, '#eef3ff')
    lib.area('top', (0, 0, 8.5), target, 7, 500 * k)

def S02(samples, pct):
    """Turbo engine (left) vs NA engine (right) on plinths."""
    studio(samples, pct)
    # portrait frame: turbo engine front-left (lower), NA engine back-right (higher in frame)
    for (x, y), turbo, nm, rz in (((-0.7, -1.0), True, 'TurboEng', 150), ((0.8, 1.7), False, 'NAEng', 32)):
        plinth((x, y), r=1.3)
        root, _ = engine.build(turbo=turbo, name=nm)
        root.scale = (0.64, 0.64, 0.64); root.location = (x, y, 0.29); root.rotation_euler = (0, 0, math.radians(rz))
    lights_engine((0, 0.3, 0.8))
    f = lib.empty('focus', (0, 0.3, 0.8))
    lib.camera((0, -10.5, 4.2), (0.05, 0.3, 1.05), lens=32, dof_obj=f, fstop=11)

def S11(samples, pct):
    """Exploded turbo kit: turbo, intercooler, piping lift off the engine."""
    studio(samples, pct)
    root, kit = engine.build(turbo=True, explode=1.0, name='TurboEng')
    root.scale = (0.9, 0.9, 0.9); root.location = (0.0, 0.4, 0.18); root.rotation_euler = (0, 0, math.radians(155))
    lights_engine((0, 0.4, 1.1))
    f = lib.empty('focus', (0, 0.4, 1.0))
    lib.camera((-0.3, -11.5, 4.6), (0.0, 0.4, 2.2), lens=30, dof_obj=f, fstop=11)

def S12(samples, pct):
    """NA engine alone: simple, long-term reliable."""
    studio(samples, pct)
    plinth((0, 0.3), r=1.45)
    root, _ = engine.build(turbo=False, name='NAEng')
    root.scale = (0.95, 0.95, 0.95); root.location = (0, 0.3, 0.33); root.rotation_euler = (0, 0, math.radians(-32))
    lights_engine((0, 0.3, 0.9))
    f = lib.empty('focus', (0, 0.3, 0.9))
    lib.camera((0, -8.6, 3.6), (0, 0.3, 1.05), lens=38, dof_obj=f, fstop=9)

import car

def S01(samples, pct):
    """Hook: two generic cars in the studio (avatar is composited in 2D in front)."""
    studio(samples, pct)
    car.build('CarTurbo', paint='#e8e9eb', loc=(-1.15, 1.2, 0), rot_z=math.radians(-62))
    car.build('CarNA', paint='#3a3d42', loc=(1.25, 2.6, 0), rot_z=math.radians(-118))
    lib.area('key', (-5, -6, 7), (0, 1.8, 0.8), 6, 2200)
    lib.area('rim', (5, 6, 5), (0, 1.8, 0.8), 5, 1500, '#eef3ff')
    lib.area('top', (0, 1.8, 9), (0, 1.8, 0.8), 8, 700)
    f = lib.empty('focus', (0, 1.8, 0.8))
    lib.camera((0, -9.5, 2.6), (0, 1.8, 1.3), lens=32, dof_obj=f, fstop=11)

import props

def S05(samples, pct):
    """Small engine, big output: power + torque bars."""
    studio(samples, pct)
    root, _ = engine.build(turbo=True, name='TurboEng')
    root.scale = (0.55, 0.55, 0.55); root.location = (-0.75, 0.6, 0.1); root.rotation_euler = (0, 0, math.radians(150))
    props.bars(base=(1.1, 0.9, 0), heights=(1.7, 2.35), spacing=0.72, w=0.48)
    lights_engine((0, 0.6, 1.0))
    f = lib.empty('focus', (0.2, 0.7, 1.0))
    lib.camera((0.1, -9.0, 3.1), (0.15, 0.7, 1.3), lens=36, dof_obj=f, fstop=10)

def S06(samples, pct):
    """Highway overtake: white turbo car passes the grey car effortlessly."""
    studio(samples, pct, cyc='#202226')
    props.road(length=80, width=7.5, loc=(0, 1.0, 0.003))
    car.build('CarTurbo', paint='#e8e9eb', loc=(0.4, -0.75, 0), rot_z=0)
    car.build('CarSlow', paint='#55595f', loc=(-1.9, 2.55, 0), rot_z=0)
    props.speed_lines(n=30, x0=-9, x1=2, y=(-2.4, -0.2), z=(0.25, 1.6))
    lib.area('key', (2, -6, 7), (0, 1, 0.8), 8, 2400)
    lib.area('rim', (-6, 6, 5), (0, 1, 0.8), 6, 1600, '#eef3ff')
    f = lib.empty('focus', (0.4, -0.75, 0.8))
    lib.camera((8.5, -10.5, 2.9), (-1.2, 1.0, 0.8), lens=30, dof_obj=f, fstop=6)

def S07(samples, pct):
    """Power delivery graph: NA linear (white) vs turbo surge (orange)."""
    studio(samples, pct)
    props.graph(origin=(0, 0.5, 0.75), w=3.0, h=2.6)
    lib.area('key', (-4, -6, 6), (0, 0.5, 1.8), 6, 1400)
    lib.area('rim', (4, 4, 4), (0, 0.5, 1.8), 5, 900, '#eef3ff')
    f = lib.empty('focus', (0, 0.4, 1.9))
    lib.camera((0.7, -10.5, 2.6), (0, 0.5, 2.05), lens=34, dof_obj=f, fstop=8)

def S08(samples, pct):
    """City: white maquette blocks, car gliding through."""
    studio(samples, pct, cyc='#d9dbde', hdri_str=1.0)
    props.road(length=60, width=4.5, loc=(0, 0, 0.003))
    props.city()
    car.build('CarNA', paint='#3a3d42', loc=(0.5, -0.9, 0), rot_z=0)
    lib.area('sun', (-6, -8, 12), (0, 0, 0), 6, 3500)
    f = lib.empty('focus', (0.5, -0.9, 0.6))
    lib.camera((2.5, -8.5, 17.0), (0.4, -0.3, 0.0), lens=30, dof_obj=f, fstop=11)

def S09(samples, pct):
    """Myth card: 'TURBO = BETTER MILEAGE?' with a MYTH stamp."""
    studio(samples, pct)
    card = props.rbox('Card', (3.0, 0.12, 3.4), (0, 0.4, 1.9), lib.mat('cardm', '#f4f4f5', rough=0.35, coat=0.3), bevel=0.1, rot=(0, 0, 0))
    ink = lib.mat('ink', '#141518', rough=0.4)
    props.text3d('TURBO =', (0, 0.32, 2.85), size=0.55, m=ink, extrude=0.01)
    props.text3d('BETTER', (0, 0.32, 2.2), size=0.62, m=ink, extrude=0.01)
    props.text3d('MILEAGE?', (0, 0.32, 1.55), size=0.62, m=ink, extrude=0.01)
    stamp = lib.mat('stamp', '#e0262c', rough=0.5, emit='#e0262c', emit_str=0.4)
    t = props.text3d('MYTH', (0.25, 0.1, 1.2), size=0.8, m=stamp, extrude=0.03, rot=(math.pi / 2, math.radians(-14), 0))
    lib.area('key', (-4, -6, 6), (0, 0.4, 1.9), 6, 1400)
    lib.area('rim', (4, 4, 4), (0, 0.4, 1.9), 5, 800, '#eef3ff')
    f = lib.empty('focus', (0, 0.3, 1.9))
    lib.camera((0.0, -9.6, 2.4), (0, 0.4, 2.0), lens=36, dof_obj=f, fstop=8)

def S10(samples, pct):
    """Fuel gauge dropping while the pedal is floored."""
    studio(samples, pct)
    props.gauge(loc=(0, 0.6, 2.75), r=1.0, needle_deg=128)
    p = props.pedal(loc=(0.0, -1.2, 0.0), press=0.45); p.scale = (1.35, 1.35, 1.35)
    lib.area('key', (-4, -6, 6), (0, 0.3, 1.6), 6, 1300)
    lib.area('rim', (4, 4, 4), (0, 0.3, 1.6), 5, 900, '#eef3ff')
    f = lib.empty('focus', (0, 0.3, 2.0))
    lib.camera((0.4, -9.4, 3.4), (0, 0.0, 1.55), lens=34, dof_obj=f, fstop=9)

def S13(samples, pct):
    """Both engines + question mark (also the backdrop for the verdict)."""
    S02(samples, pct)
    props.text3d('?', (0.1, 0.3, 3.0), size=1.6, m=lib.mat('q', '#ffffff', emit='#ffffff', emit_str=3), extrude=0.12)

S11_LABELS = {'TURBOCHARGER': 'TurboRig', 'INTERCOOLER': 'Intercooler', 'CHARGE PIPES': 'PipeHot'}
S05_LABELS = {'POWER': 'Bar0', 'TORQUE': 'Bar1'}
S02_LABELS = {'TURBO': 'TurboEng', 'NA': 'NAEng'}
S13_LABELS = {'TURBO': 'TurboEng', 'NA': 'NAEng'}
