# Oil Change explainer: one function per storyboard scene, posed at its style-frame (hero) moment.
import bpy, math
from mathutils import Vector
import lib, props, car, engine
import props_oil as po
from scenes import studio, plinth, lights_engine

# id: (start, end, hero) on the final 74.81 s voice timeline (vo_v3_75s_clean.wav)
TIMES = {
    'O01': (0.00, 5.45, 4.7),   'O02': (5.45, 11.00, 9.0),  'O03': (11.00, 13.45, 13.1), 'O04': (13.45, 19.50, 16.5),
    'O05': (19.50, 22.80, 22.0), 'O06': (22.80, 31.10, 27.0), 'O07': (31.10, 32.15, 31.4), 'O08': (32.15, 35.20, 34.5),
    'O09': (35.20, 40.55, 39.5), 'O10': (40.55, 45.35, 44.0), 'O11': (45.35, 50.05, 47.8), 'O12': (50.05, 55.95, 53.0),
    'O13': (55.95, 57.85, 57.2), 'O14': (57.85, 62.55, 60.0), 'O15': (62.55, 65.05, 64.0), 'O16': (65.05, 68.45, 67.0),
    'O17': (68.45, 74.81, 70.0),
}

def glow(name, color, s=3.0):
    return lib.mat(name, color, emit=color, emit_str=s)

def O01(samples, pct):
    """Versus: Papa (2D, left) 5,000 vs Service Booklet (3D, right) 10,000."""
    studio(samples, pct)
    car.build('BgCar', paint='#3a3d42', loc=(0.2, 5.2, 0), rot_z=math.radians(-150))
    plinth((0.8, 0.7), r=0.85, name='BookPlinth')
    po.booklet('Booklet', (0.8, 0.7, 0.18), rot_z=math.radians(-12), mode='closed', scale=0.78)
    props.text3d('5,000', (-0.92, 0.3, 3.55), size=0.44, font='Montserrat-ExtraBold.ttf', m=glow('n5', '#ffffff', 2.5), extrude=0.05)
    props.text3d('10,000', (0.92, 0.3, 3.55), size=0.44, font='Montserrat-ExtraBold.ttf', m=glow('n10', '#ffffff', 2.5), extrude=0.05)
    props.text3d('KM', (-0.92, 0.3, 3.12), size=0.26, font='Montserrat-Bold.ttf', m=glow('k5', '#ff8a3d', 3), extrude=0.03)
    props.text3d('KM', (0.92, 0.3, 3.12), size=0.26, font='Montserrat-Bold.ttf', m=glow('k10', '#ff8a3d', 3), extrude=0.03)
    lights_engine((0, 0.8, 1.4), k=1.1)
    f = lib.empty('focus', (0.6, 0.5, 1.6))
    lib.camera((0, -9.4, 2.2), (0, 0.8, 2.05), lens=34, dof_obj=f, fstop=8)

def O02(samples, pct):
    """Presenter intro: engine bay hero behind the 2D avatar (soft focus)."""
    studio(samples, pct)
    plinth((0, 1.6), r=1.5)
    root, _ = engine.build(turbo=False, name='Eng')
    root.scale = (0.85,) * 3; root.location = (0, 1.6, 0.3); root.rotation_euler = (0, 0, math.radians(-28))
    po.dipstick('Dip', (0.35, 1.25, 1.2), coat=0, scale=0.42)
    lights_engine((0, 1.6, 1.0))
    f = lib.empty('focus', (0, -2.5, 1.5))
    lib.camera((0, -9.0, 3.6), (0, 1.6, 1.75), lens=36, dof_obj=f, fstop=3.5)

def O03(samples, pct):
    """Myth: dipstick pulled out, black oil dripping."""
    studio(samples, pct, cyc='#1f2125')
    root, _ = engine.build(turbo=False, name='Eng')
    root.scale = (0.9,) * 3; root.location = (0.9, 4.8, 0.0); root.rotation_euler = (0, 0, math.radians(-25))
    po.dipstick('Dip', (0, 0, 1.25), rot=(0, math.radians(-8), 0), coat=0.62, oil='#0a0806', drip=True, scale=1.0)
    lib.area('key', (-3.5, -5, 5.5), (0, 0, 1.8), 3, 900)
    lib.area('rim', (3.5, 3, 4), (0, 0, 1.6), 3, 1300, '#eef3ff')
    lib.area('rim2', (-3, 3, 2), (0, 0, 1.4), 2, 700, '#ffd9a8')
    f = lib.empty('focus', (0, 0, 1.9))
    lib.camera((0.3, -7.6, 2.5), (0.1, 0, 2.9), lens=42, dof_obj=f, fstop=2.4)

def O04(samples, pct):
    """Oil's job: a macro oil drop catching soot particles."""
    studio(samples, pct, cyc='#121315', hdri_str=0.12, rot=120)
    po.oil_drop('Drop', (0, 0.6, 2.2), r=1.0)
    lib.area('back', (0.0, 4.0, 5.5), (0, 0.6, 2.2), 5, 2200, '#ffcf8a')
    lib.area('key', (-5.5, -2.0, 7.5), (0, 0.6, 2.2), 8, 900)
    lib.area('rim', (4.5, 1.5, 1.2), (0, 0.6, 2.2), 1.5, 500, '#eef3ff')
    f = lib.empty('focus', (0, 0.0, 2.2))
    lib.camera((0, -8.0, 2.4), (0, 0.6, 2.25), lens=42, dof_obj=f, fstop=4)

def O05(samples, pct):
    """Not colour: kilometres + time. Odometer (top), oil vials dark->light (left), calendar (right)."""
    studio(samples, pct)
    po.odometer('Odo', (0, 0.6, 3.35), value='10,000', scale=0.78)
    po.vials('Vials', (-0.72, -0.3, 0), spacing=0.27)
    po.calendar('Cal', (0.85, 0.2, 0), big='12', head='MAHINE', scale=0.75, rot_z=math.radians(-12))
    lights_engine((0, 0.4, 1.6))
    f = lib.empty('focus', (0, 0.2, 1.8))
    lib.camera((0, -9.4, 2.3), (0, 0.4, 1.9), lens=35, dof_obj=f, fstop=9)

def _book_scene(samples, pct, mode):
    studio(samples, pct)
    plinth((0, 0.3), r=1.6)
    po.booklet('Booklet', (0, 0.3, 0.18), mode=mode, open_deg=20)
    lights_engine((0.5, 0, 1.3), k=0.9)
    f = lib.empty('focus', (0.7, 0.0, 1.2))
    lib.camera((1.05, -7.4, 2.1), (0.55, 0.1, 1.2), lens=40, dof_obj=f, fstop=5)

def O06(samples, pct):
    """Service booklet: 10,000 km or 12 months, whichever first."""
    _book_scene(samples, pct, 'normal')

def O07(samples, pct):
    """'But……' beat: booklet in the dark (the 2D card dominates)."""
    _book_scene(samples, pct, 'normal')
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.15

def O08(samples, pct):
    """Same booklet, the 'severe conditions' page."""
    _book_scene(samples, pct, 'severe')

def O09(samples, pct):
    """Severe = normal city driving: traffic, short trips, dust, heat."""
    studio(samples, pct)
    for kind, loc in (('traffic', (-1.05, -0.4, 0)), ('short', (1.05, -0.4, 0)), ('dust', (-1.05, 1.9, 0)), ('heat', (1.05, 1.9, 0))):
        po.condition_plinth(kind, loc)
    lights_engine((0, 0.8, 0.5), k=1.0)
    lib.area('top2', (0, 0.8, 9), (0, 0.8, 0), 6, 900)
    f = lib.empty('focus', (0, 0.7, 0.3))
    lib.camera((0, -8.0, 7.4), (0, 0.75, 0.55), lens=36, dof_obj=f, fstop=11)

def O10(samples, pct):
    """Interval halves: booklet 10,000 tower vs city 5,000–7,500 tower."""
    studio(samples, pct)
    plinth((0, 0.5), r=1.8)
    po.towers((0, 0.5, 0.18), full=3.0)
    lights_engine((0, 0.5, 1.6))
    f = lib.empty('focus', (0, 0.3, 1.7))
    lib.camera((0.9, -9.6, 2.6), (0.25, 0.5, 2.0), lens=34, dof_obj=f, fstop=10)

def O11(samples, pct):
    """Papa was right (in the city): versus plate again."""
    O01(samples, pct)

def O12(samples, pct):
    """Car hardly driven: under a cover, 12 months on the calendar."""
    studio(samples, pct)
    po.covered_car('Parked', (-0.2, 1.8, 0), rot_z=math.radians(-28))
    po.calendar('Cal', (0.95, -0.9, 0), big='12', head='MAHINE', scale=0.72, rot_z=math.radians(-10))
    lights_engine((0, 1.0, 0.9), k=1.1)
    f = lib.empty('focus', (0.2, 0.4, 0.9))
    lib.camera((-0.6, -9.2, 3.0), (0, 0.8, 1.55), lens=32, dof_obj=f, fstop=9)

def O13(samples, pct):
    """Oil + filter, always together."""
    studio(samples, pct)
    plinth((0, 0.3), r=1.75)
    po.oil_bottle('Bottle', (-0.78, 0.3, 0.18), rot_z=math.radians(12), scale=0.85)
    po.oil_filter('Filter', (0.85, 0.2, 0.18), scale=1.0)
    props.text3d('+', (0.08, -0.4, 1.0), size=0.7, font='Montserrat-ExtraBold.ttf', m=glow('plus', '#ff8a3d', 5), extrude=0.06)
    lights_engine((0, 0.3, 0.9))
    f = lib.empty('focus', (0, 0.2, 0.9))
    lib.camera((0, -7.6, 2.3), (0, 0.3, 1.45), lens=36, dof_obj=f, fstop=9)

def O14(samples, pct):
    """Highway driving: booklet number."""
    studio(samples, pct, cyc='#202226')
    props.road(length=80, width=7.5, loc=(0, 1.0, 0.003))
    car.build('Hwy', paint='#e8e9eb', loc=(0.4, 0.2, 0), rot_z=0)
    props.speed_lines(n=30, x0=-9, x1=2, y=(-1.6, 2.0), z=(0.25, 1.6))
    lib.area('key', (2, -6, 7), (0, 1, 0.8), 8, 2400)
    lib.area('rim', (-6, 6, 5), (0, 1, 0.8), 6, 1600, '#eef3ff')
    f = lib.empty('focus', (0.4, 0.2, 0.8))
    lib.camera((7.0, -9.5, 3.0), (-0.6, 1.0, 1.4), lens=30, dof_obj=f, fstop=6)

def O15(samples, pct):
    """City traffic: half the interval."""
    studio(samples, pct, cyc='#d9dbde', hdri_str=1.0)
    props.road(length=60, width=4.5, loc=(0, 0, 0.003))
    props.city()
    for k, c in enumerate(('#3a3d42', '#e8e9eb', '#9aa3ad', '#c94a3a', '#e8e9eb')):
        car.build(f'Q{k}', paint=c, loc=(-6.0 + k * 4.4, -0.95 if k % 2 == 0 else 0.95, 0), rot_z=0 if k % 2 == 0 else math.pi)
    lib.area('sun', (-6, -8, 12), (0, 0, 0), 6, 3500)
    f = lib.empty('focus', (0, 0, 0.6))
    lib.camera((2.5, -9.0, 17.0), (0.2, -0.2, 0.0), lens=30, dof_obj=f, fstop=11)

def O16(samples, pct):
    """Monthly dipstick check: clean amber oil between MIN and MAX."""
    studio(samples, pct, cyc='#1f2125')
    po.dipstick('Dip', (0.25, 0, 0.55), rot=(0, math.radians(-28), 0), coat=0.4, oil='#d89a2a', oil_trans=0.85, drip=False, scale=1.7)
    lib.area('key', (-3, -5, 5), (0, 0, 1.3), 3, 800)
    lib.area('rim', (3.5, 3, 4), (0, 0, 1.2), 3, 1200, '#eef3ff')
    lib.area('warm', (-2, 3, 1.5), (0, 0, 1.1), 2, 900, '#ffd9a8')
    f = lib.empty('focus', (0.0, 0, 1.05))
    lib.camera((0.1, -5.6, 1.6), (-0.1, 0, 1.45), lens=46, dof_obj=f, fstop=4.5)

def O17(samples, pct):
    """Outro: hero car behind the presenter, end card."""
    studio(samples, pct)
    car.build('Hero', paint='#e8e9eb', loc=(0, 2.4, 0), rot_z=math.radians(-35))
    lib.area('key', (-5, -6, 7), (0, 2.4, 0.8), 6, 2200)
    lib.area('rim', (5, 6, 5), (0, 2.4, 0.8), 5, 1500, '#eef3ff')
    lib.area('top', (0, 2.4, 9), (0, 2.4, 0.8), 8, 700)
    f = lib.empty('focus', (0, 2.4, 0.8))
    lib.camera((0, -8.5, 1.4), (0, 2.4, -0.35), lens=30, dof_obj=f, fstop=8)

O09_LABELS = {'TRAFFIC JAM': 'Cond_traffic', 'CHHOTE TRIPS': 'Cond_short', 'DHOOL': 'Cond_dust', 'GARMI': 'Cond_heat'}
O10_LABELS = {'BOOKLET': 'TowerBooklet', 'CITY': 'TowerCity'}
O05_LABELS = {'RANG': 'Vials', 'KM': 'Odo', 'TIME': 'Cal'}
O16_LABELS = {'MAX': 'Dip_n0.5', 'MIN': 'Dip_n0.18'}
O04_LABELS = {'GANDAGI': 'Drop_drop'}
