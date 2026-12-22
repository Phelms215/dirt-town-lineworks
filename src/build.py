"""Builds the Lineworks bucket truck: python3 src/build.py  ->  dist/lineworks/"""
import math, os, shutil
from meshkit import Part, write_mesh
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'dist', 'lineworks'); os.makedirs(OUT, exist_ok=True)

WHITE, GREY, DARK, BLACK = (232, 234, 232), (150, 156, 158), (52, 57, 62), (26, 28, 31)
ORANGE, YELLOW, RED, STEEL = (236, 112, 26), (246, 196, 40), (186, 32, 26), (178, 184, 188)
GLASSFIB, LAMP, SEAT = (238, 226, 176), (255, 245, 214), (40, 44, 52)

# ---- figures shared by the model, the bodies and the script
AX_F, AX_R, HUB, TRACK_F, TRACK_R = 2.55, -2.45, 0.50, 2.02, 1.84
TUR = (0.0, 1.45, -0.65)                 # slew ring
PIV = (0.0, 2.55, -0.65)                 # lower boom pin
ELB = (0.0, 2.55, -4.45)                 # elbow pin
UX = 0.36                                # the upper boom lies beside the lower one
TIP_Z = -0.30                            # upper boom's end, stowed
LEV = (0.62, 2.55, -0.30)                # bucket levelling pin
BX, BFLOOR, BTOP = 0.95, 1.87, 2.95      # bucket's middle, floor and rim
LEG = {'fl': (1, 0.42), 'fr': (-1, 0.42), 'rl': (1, -3.72), 'rr': (-1, -3.72)}
LX, LY, SLOPE = 0.98, 0.42, 0.35         # a foot's place stowed, and how far a leg leans out
LDIR = (SLOPE, -math.sqrt(1 - SLOPE ** 2))

parts = []
def part(*a, **k): p = Part(*a, **k); parts.append(p); return p

b = part('body')
for s in (1, -1):
    b.box((s * .42, .80, -.35), (.06, .13, 3.95), BLACK)                       # frame rails
    b.box((s * .92, .52, .98), (.24, .22, .42), DARK)                          # tanks
    b.box((s * .98, .82, 1.42), (.20, .03, .22), DARK)                         # cab step
    b.box((s * .90, 1.08, 4.00), (.20, .12, .03), LAMP)                        # headlights
    b.box((s * 1.02, .98, -4.33), (.10, .10, .03), RED)
    b.box((s * .80, .98, -4.33), (.08, .10, .03), LAMP)
    # side lockers, split round the rear wheel
    b.box((s * 1.03, 1.10, -.95), (.20, .40, .62), WHITE); b.box((s * 1.03, 1.10, -3.72), (.20, .40, .50), WHITE)
    b.box((s * 1.03, 1.32, -2.40), (.20, .18, .82), WHITE)
    for z, h, y in ((-1.26, .29, 1.10), (-.64, .29, 1.10), (-2.80, .37, 1.33), (-2.00, .37, 1.33), (-3.72, .44, 1.10)):
        hh = .34 if y < 1.2 else .13
        b.box((s * 1.235, y, z), (.008, hh, h), GREY); b.box((s * 1.248, y, z + h * .6), (.010, .03, .06), BLACK)
    b.box((s * 1.236, .73, -.95), (.006, .025, .60), ORANGE); b.box((s * 1.236, .73, -3.72), (.006, .025, .48), ORANGE)
    b.box((s * .92, .80, -2.45), (.31, .03, .02), BLACK)
    for z in (LEG['fl'][1], LEG['rl'][1]): b.box((s * .80, .80, z), (.13, .32, .11), DARK)   # leg sleeves
b.tube((-.9, HUB, AX_F), (.9, HUB, AX_F), .07, BLACK); b.tube((-.8, HUB, AX_R), (.8, HUB, AX_R), .10, BLACK)
b.tube((0, .62, 1.8), (0, .52, AX_R), .05, DARK)
b.box((0, 1.18, -2.10), (.83, .04, 2.12), DARK)                                 # deck
b.box((0, 1.00, -4.27), (1.23, .16, .05), WHITE); b.box((0, .72, -4.32), (1.20, .07, .10), YELLOW)
for i in range(-5, 6, 2): b.box((i * .2, .72, -4.424), (.08, .068, .005), BLACK)
b.box((0, 1.30, -.65), (.42, .12, .42), DARK); b.tube((0, 1.36, -.65), (0, 1.45, -.65), .40, STEEL, 28)
b.box((0, 1.72, -4.12), (.05, .52, .05), DARK); b.box((0, 2.26, -4.12), (.24, .03, .10), DARK)   # boom rest
for s in (1, -1): b.box((s * .22, 2.33, -4.12), (.02, .06, .10), DARK)
b.tube((-.55, 1.42, -2.0), (-.55, 1.42, -3.0), .20, ORANGE, 20)                 # wire reel, cones
for z in (-3.35, -3.70):
    b.box((.55, 1.235, z), (.15, .015, .15), ORANGE); b.tube((.55, 1.25, z), (.55, 1.72, z), .11, ORANGE, 14, .03)
    b.tube((.55, 1.44, z), (.55, 1.54, z), .082, LAMP, 14, .066)
# cab: open windows, so nothing blocks the driver's view
for s in (1, -1):
    b.box((s * 1.08, 1.33, 1.68), (.04, .43, .70), WHITE); b.box((s * 1.122, 1.50, 1.42), (.006, .02, .08), BLACK)
    b.box((s * 1.08, 2.18, 1.03), (.04, .42, .06), WHITE)
    b.prism([(2.30, 1.76), (2.38, 1.76), (2.12, 2.60), (2.04, 2.60)], s * 1.08 - .04, s * 1.08 + .04, WHITE)
    b.prism([(1.98, 1.02), (3.05, 1.02), (3.05, 1.60), (1.98, 1.72)], s * 1.08 - .04, s * 1.08 + .04, WHITE)
    b.box((s * 1.10, 1.12, AX_F), (.12, .05, .62), DARK)                        # wing
    b.box((s * 1.26, 2.05, 2.36), (.09, .20, .04), BLACK); b.box((s * 1.16, 2.05, 2.36), (.05, .02, .02), BLACK)
    b.box((s * .55, 1.42, 1.38), (.26, .07, .26), SEAT); b.box((s * .55, 1.82, 1.14), (.26, .36, .06), SEAT)
b.box((0, 2.63, 1.55), (1.12, .04, .60), WHITE); b.box((0, 1.33, 1.03), (1.06, .43, .05), WHITE)
b.box((0, 2.55, 1.02), (1.06, .06, .05), WHITE); b.box((0, .93, 1.70), (1.06, .03, .68), DARK)
b.prism([(2.30, 1.10), (3.98, 1.10), (3.98, 1.46), (3.80, 1.56), (2.36, 1.76), (2.30, 1.76)], -.98, .98, WHITE)   # bonnet
b.box((0, 1.27, 3.99), (.62, .15, .02), BLACK)
for i in range(4): b.box((0, 1.16 + i * .07, 4.012), (.60, .010, .006), STEEL)
b.box((0, .80, 4.02), (1.14, .13, .09), DARK)
b.prism([(2.06, 1.40), (2.30, 1.40), (2.30, 1.74), (2.14, 1.74)], -1.03, 1.03, BLACK)                              # dash
b.tube((.55, 1.70, 1.96), (.55, 1.72, 1.985), .20, DARK, 20)
b.box((0, 2.71, 1.75), (.62, .035, .12), DARK)
for x in (-.48, .48): b.tube((x, 2.74, 1.75), (x, 2.86, 1.75), .09, YELLOW, 16)
for s in (1, -1):                                                              # hazard stripe down the bonnet's side
    b.box((s * 1.125, 1.30, 1.70), (.004, .035, .68), ORANGE)

def wheel(name, x, z, dual):
    p = part(name, (x, HUB, z)); s = 1 if x > 0 else -1
    for off in ((-.155, .155) if dual else (0,)):
        c = x + off
        p.tube((c - .12, HUB, z), (c + .12, HUB, z), .47, BLACK, 32); p.tube((c - .135, HUB, z), (c + .135, HUB, z), .43, BLACK, 32)
        for k in range(24):
            t = k * math.pi / 12; p.tube((c - .11, HUB + .475 * math.sin(t), z + .475 * math.cos(t)), (c + .11, HUB + .475 * math.sin(t), z + .475 * math.cos(t)), .024, DARK, 6)
    f = x + s * ((.155 if dual else 0) + .137)
    p.tube((f - s * .05, HUB, z), (f, HUB, z), .27, STEEL, 24); p.tube((f, HUB, z), (f + s * .05, HUB, z), .10, DARK, 14)
    for k in range(8):
        t = k * math.pi / 4; y, zz = HUB + .18 * math.sin(t), z + .18 * math.cos(t); p.tube((f, y, zz), (f + s * .02, y, zz), .022, DARK, 6)
wheel('wheel_fr', -TRACK_F / 2, AX_F, False); wheel('wheel_fl', TRACK_F / 2, AX_F, False)
wheel('wheel_rr', -TRACK_R / 2, AX_R, True); wheel('wheel_rl', TRACK_R / 2, AX_R, True)

for k, (s, z) in LEG.items():
    p = part('leg_' + k, (s * LX, LY, z), 'body')
    up = .80; top = (s * (LX - LDIR[0] * up), LY + .06 - LDIR[1] * up, z)
    p.tube((s * LX, LY + .06, z), top, .055, STEEL, 14)
    p.box((s * LX, LY + .025, z), (.20, .025, .18), YELLOW); p.box((s * LX, LY + .07, z), (.07, .03, .07), DARK)

t = part('turret', TUR, 'body')
t.tube((0, 1.45, -.65), (0, 1.53, -.65), .38, WHITE, 28)
for s in (1, -1): t.prism([(-.98, 1.53), (-.32, 1.53), (-.50, 2.70), (-.80, 2.70)], s * .20 - .03, s * .20 + .03, WHITE)
t.box((0, 1.75, -.42), (.17, .20, .06), DARK); t.tube((-.25, 2.55, -.65), (.25, 2.55, -.65), .06, STEEL)
t.tube((-.22, 1.72, -.86), (.22, 1.72, -.86), .04, STEEL)

l = part('lower', PIV, 'turret')
l.box((0, 2.55, -1.55), (.14, .16, 1.00), WHITE); l.box((0, 2.55, -2.95), (.115, .135, .42), GLASSFIB)   # insulated insert
l.box((0, 2.55, -3.88), (.14, .16, .52), WHITE); l.box((0, 2.32, -2.35), (.05, .08, .10), DARK)
l.tube((-.18, 2.55, -4.45), (.22, 2.55, -4.45), .19, DARK, 24); l.tube((-.14, 2.55, -.65), (.14, 2.55, -.65), .15, DARK, 20)
u = part('upper', ELB, 'lower')
u.tube((.23, 2.55, -4.45), (.48, 2.55, -4.45), .18, DARK, 24); u.box((UX, 2.55, -3.60), (.105, .125, .75), WHITE)
u.box((UX, 2.55, -1.75), (.095, .115, 1.12), GLASSFIB)
u.box((UX, 2.55, -.70), (.115, .135, .10), ORANGE)
e = part('tip', (UX, 2.55, TIP_Z), 'upper')
e.box((UX, 2.55, -1.85), (.072, .092, 1.42), GLASSFIB); e.box((UX, 2.55, -.36), (.10, .12, .10), DARK)
e.tube((UX, 2.55, TIP_Z), (.63, 2.55, TIP_Z), .055, STEEL); e.box((UX, 2.37, -.36), (.03, .08, .05), YELLOW)

k = part('basket', LEV, 'tip'); z0 = -.30; W, D = .30, .30
k.box((.635, 2.45, z0), (.02, .22, .14), DARK); k.box((BX, BFLOOR - .02, z0), (W, .02, D), GLASSFIB)
for s in (1, -1):
    k.box((BX + s * (W - .015), (BFLOOR + BTOP) / 2, z0), (.015, (BTOP - BFLOOR) / 2, D), WHITE)
    k.box((BX, (BFLOOR + BTOP) / 2, z0 + s * (D - .015)), (W, (BTOP - BFLOOR) / 2, .015), WHITE)
    k.box((BX + s * W, BTOP, z0), (.022, .025, D + .02), ORANGE); k.box((BX, BTOP, z0 + s * D), (W + .02, .025, .022), ORANGE)
    k.box((BX, 2.42, z0 + s * (D + .003)), (W, .035, .003), ORANGE)
k.box((.72, 3.02, z0 + .16), (.07, .07, .09), DARK)
for i in range(3): k.tube((.70 + i * .03, 3.08, z0 + .16), (.70 + i * .03, 3.17, z0 + .17), .009, RED, 8)

RB, RR = (0, 1.72, -.86), (0, 2.27, -2.35)
p = part('lift_barrel', RB, 'turret'); p.tube(RB, (0, 1.72, -.86 + 1.30), .075, DARK, 18)
p = part('lift_rod', RR, 'lower'); p.tube(RR, (0, 2.27, -2.35 + 1.30), .042, STEEL, 14)

tris = write_mesh(os.path.join(OUT, 'bucket_truck.mesh'), parts)

# ---- the item files
def box(h, at, extra=''): return '{ box = [%s], at = [%s]%s }' % (', '.join('%.4g' % v for v in h), ', '.join('%.4g' % v for v in at), extra)
def vec(v): return '[' + ', '.join('%.5g' % x for x in v) + ']'
def body(name, mass, shapes, origin=None, extra=''):
    o = '[[body]]\nname = "%s"\npart = "%s"\n' % (name, 'body' if name == 'chassis' else name)
    if origin: o += 'origin = %s\n' % vec(origin)
    if origin and 'bears' not in extra:   # the game fixes a bearing body's sleep, damping, friction and solver steps itself
        o += 'drawn = "joint"\ninertia = "shapes"\nsleeps = false\nsolver = { velocity_steps = 40, position_steps = 8 }\n'
    return o + 'mass = %g\n%sshape = [\n  %s,\n]\n\n' % (mass, extra, ',\n  '.join(shapes))
def joint(name, kind, parent, child, at, axis, lo, hi):
    d = '_deg' if kind == 'hinge' else ''
    return '[[joint]]\nname = "%s"\nkind = "%s"\nparent = "%s"\nchild = "%s"\nat = %s\naxis = %s\nmin%s = %g\nmax%s = %g\n\n' % (name, kind, parent, child, vec(at), vec(axis), d, lo, d, hi)
def ram(name, rate, relief, inertia=None, deg=True):
    return '[[ram]]\nname = "%s_ram"\njoint = "%s"\npump = "pump"\n%s = %g\nrelief = %g\n%s\n' % (name, name, 'rate_deg' if deg else 'rate', rate, relief, 'inertia = %g\n' % inertia if inertia else '')
def control(name, label, kind, key, ends=None, extra=''):
    return '[[control]]\nname = "%s"\nlabel = "%s"\nkind = "%s"\n%skey = "%s"\n%s\n' % (name, label, kind, 'ends = ["%s", "%s"]\n' % ends if ends else '', key, extra)

M = ''
M += body('chassis', 8200, [
    box((.48, .17, 3.95), (0, .82, -.35)), box((1.12, .84, .68), (0, 1.80, 1.66)), box((.98, .32, .85), (0, 1.42, 3.15)), box((1.14, .13, .09), (0, .80, 4.02)),
    box((.20, .40, .62), (1.03, 1.10, -.95)), box((.20, .40, .62), (-1.03, 1.10, -.95)), box((.20, .40, .50), (1.03, 1.10, -3.72)), box((.20, .40, .50), (-1.03, 1.10, -3.72)),
    box((.20, .18, .82), (1.03, 1.32, -2.40)), box((.20, .18, .82), (-1.03, 1.32, -2.40)), box((.83, .05, 2.12), (0, 1.17, -2.10)), box((1.20, .20, .10), (0, .90, -4.30))],
    extra='center_of_mass = [0.0, 0.92, -0.20]\ninertia_box = [1.15, 0.80, 3.60]\ndamping = { linear = 0.0, angular = 0.2 }\nhull = true\ngrains = true\nsolver = { velocity_steps = 40, position_steps = 8 }\n')
for n, (s, z) in LEG.items():
    M += body('leg_' + n, 90, [box((.20, .025, .18), (s * LX, LY + .025, z)), box((.055, .30, .055), (s * (LX - .12), LY + .42, z))], (s * LX, LY, z), 'bears = true\n')
M += body('turret', 650, [box((.36, .05, .36), (0, 1.50, -.65)), box((.23, .55, .22), (0, 2.08, -.62))], TUR)
M += body('lower', 420, [box((.14, .16, 1.90), (0, 2.55, -2.55))], PIV)
M += body('upper', 210, [box((.105, .125, 1.92), (UX, 2.55, -2.53))], ELB)
M += body('tip', 90, [box((.072, .092, 1.42), (UX, 2.55, -1.85)), box((.10, .12, .10), (UX, 2.55, -.36))], (UX, 2.55, TIP_Z))
h, m = (BTOP - BFLOOR) / 2, (BTOP + BFLOOR) / 2
M += body('basket', 180, [box((W, .025, D), (BX, BFLOOR - .025, z0))] + [box((.02, h, D), (BX + s * (W - .02), m, z0)) for s in (1, -1)] + [box((W, h, .02), (BX, m, z0 + s * (D - .02))) for s in (1, -1)], LEV)
for n, (s, z) in LEG.items(): M += joint('leg_' + n, 'slider', 'chassis', 'leg_' + n, (s * LX, LY, z), (s * LDIR[0], LDIR[1], 0), 0, .75)
M += joint('slew', 'hinge', 'chassis', 'turret', TUR, (0, 1, 0), -175, 175) + joint('lower', 'hinge', 'turret', 'lower', PIV, (1, 0, 0), 0, 85)
M += joint('upper', 'hinge', 'lower', 'upper', ELB, (-1, 0, 0), 0, 170) + joint('reach', 'slider', 'upper', 'tip', (UX, 2.55, TIP_Z), (0, 0, 1), 0, 2.4)
M += joint('level', 'hinge', 'tip', 'basket', LEV, (1, 0, 0), -110, 178)
M += '[[pump]]\nname = "pump"\nengine = "engine"\n\n'
for n in LEG: M += ram('leg_' + n, .14, 220000, deg=False)
M += ram('slew', 14, 70000, 30000) + ram('lower', 10, 190000, 40000) + ram('upper', 14, 100000, 15000) + ram('reach', .35, 25000, deg=False) + ram('level', 45, 9000, 80)

M += '''[wheels]
radius = 0.5
width = 0.34
mass = 95
suspension_min = 0.0
suspension_max = 0.18
suspension_freq = 1.9
suspension_damping = 0.7
tyre_freq = 3.0
tyre_damping = 0.6
rim_radius = 0.27
friction = 1.0
wear = 4
tyre_pressure = 450
shear_gain = 2
color = [0.1, 0.1, 0.11]
rolling_resistance = 0.02
compact_depth = 0.3

[[axle]]
name = "front"
body = "chassis"
z = %g
y = 0.60
track = %g

[[axle]]
name = "rear"
body = "chassis"
z = %g
y = 0.60
track = %g

[[engine]]
name = "engine"
seat = "operator"
start_s = 0.9
idle_rpm = 700
rated_rpm = 2600

[[road_drive]]
name = "drive"
engine = "engine"
axles = ["front", "rear"]
throttle = "throttle.value"
park = "handbrake.value"
steer = "steer.value"
engine_torque = 1100
gear_ratios = [6.5, 4.2, 2.8, 1.9, 1.35, 1.0]
reverse_ratios = [-6.0]
differential_ratio = 4.6
four_wheel_drive = true
limited_slip = 1.3
steer_max_deg = 40
steer_rate = 1.2
brake_torque = 14000
max_speed = 26
torque_curve = [0.85, 1.0, 0.8]
torque_peak_at = 0.5
shift_up_frac = 0.9
shift_down_idle = 1.5
engine_inertia = 1.3

''' % (AX_F, TRACK_F, AX_R, TRACK_R)

M += control('throttle', 'Drive', 'axis', 'W / S', ('reverse', 'forward'), 'pad = "RT / LT"\nstick = ["-left y", "pedals x / pedals y"]\n')
M += control('steer', 'Steer', 'axis', 'A / D', ('right', 'left'), 'pad = "-LS x"\nstick = ["-left x", "-wheel x"]\n')
M += control('handbrake', 'Brake / handbrake', 'hold', 'Space', extra='pad = "d-pad left"\n')
M += control('legs', 'Outriggers', 'axis', 'End / Home', ('up', 'down'))
M += control('slew', 'Turn boom', 'axis', 'J / L', ('right', 'left'), 'pad = "LB + -RS x"\n')
M += control('lower', 'Lower boom', 'axis', 'I / K', ('down', 'up'), 'pad = "LB + RS y"\n')
M += control('upper', 'Upper boom', 'axis', 'Up / Down', ('fold', 'raise'), 'pad = "RB + RS y"\n')
M += control('reach', 'Boom length', 'axis', 'Right / Left', ('in', 'out'), 'pad = "d-pad up / d-pad down"\n')
M += control('fine', 'Fine movements', 'press', 'M') + control('stow', 'Stow booms', 'press', 'P')

M += ''.join('[[recovery]]\nbody = "%s"\nside = "%s"\nat = %s\nthrough = [1.0, 0.0, 0.0]\n%s\n' % r for r in [
    ('chassis', 'front', '[0.55, 0.72, 4.11]', ''), ('chassis', 'front', '[-0.55, 0.72, 4.11]', ''),
    ('chassis', 'rear', '[0.55, 0.72, -4.42]', ''), ('chassis', 'rear', '[-0.55, 0.72, -4.42]', ''),
    ('tip', 'front', '[0.36, 2.30, -0.36]', 'drawn = false\nname = "material hook"\n')])
for kind, x, y, z, aim in [('', .9, 1.08, 4.04, '[0.0, -0.12, 1.0]'), ('tail', 1.02, .98, -4.37, '[0.0, -0.15, -1.0]'), ('backup', .8, .98, -4.37, '[0.0, -0.3, -1.0]')]:
    for s in (1, -1): M += '[[lamp]]\n%spart = "body"\nat = %s\naim = %s\n\n' % ('kind = "%s"\n' % kind if kind else '', vec((s * x, y, z)), aim)
M += '''[warning_light]
part = "body"
at = [0.48, 2.87, 1.75]

[[engine_voice]]
engine = "engine"
name = "diesel"
gain = 0.2
load_lift = 0.5
cylinders = 6
strokes = 4
ignition = "compression"
firing_order = [1, 5, 3, 6, 2, 4]
runners_m = [0.7, 0.52, 0.34, 0.32, 0.5, 0.68]
pipe_m = 1.4
muffler_m = 0.7
muffler_area = 6.0
stack_m = 1.0
packing_hz = 1200
outlet_hz = 1200
knock = 0.9
block_modes_hz = [600, 1050, 1700, 2600, 3900]
valves = 1.0
turbo = 1.0
spool_s = 0.8
fan = 1.0
wander = 0.012

[[drive_voice]]
rolling_gain = 0.9
driveline_whine = 0.02
driveline_hiss = 0.04
driveline_hz = 800
driveline_speed = 7.0

[[pump_voice]]
pump = "pump"
whine = true

'''
HEAD = '''# Lineworks bucket truck. Written by src/build.py: change it there. +x left, +y up, +z forward, ground at y = 0.
name = "%s"

[scripts]
step = "bucket_truck.luau"

[model]
file = "bucket_truck.mesh"
rig = "bucket_truck_rig.toml"
frames = [{ body = "chassis" }, { body = "turret" }]
color = [0.91, 0.92, 0.91]
trim = [0.2, 0.22, 0.24]

'''
SEAT_ROW = '''[[seat]]
name = "operator"
body = "%s"
eye = %s
spring = { hz = 1.6, damping = 0.45, travel = 0.02 }
fov_deg = 82
chase_focus = { body = "chassis", at = [0.0, 2.6, -0.6] }
chase_set = "drive"
chase_speed_full = 20
chase_distance_scale = 1.7

'''
for f, name, seat, eye in [('bucket_truck', 'Bucket Truck', 'chassis', (.55, 2.26, 1.42)), ('bucket_truck_aloft', 'Bucket Truck (ride in the bucket)', 'basket', (BX, 3.42, z0))]:
    rider = '[[passenger_seat]]\nbody = "chassis"\nat = [-0.55, 1.66, 1.45]\n\n'
    open(os.path.join(OUT, f + '.toml'), 'w').write(HEAD % name + M + SEAT_ROW % (seat, vec(eye)) + rider)
rig = ''.join('[[road_wheel]]\npart = "%s"\nwheel = %d\n\n' % (n, i) for i, n in enumerate(['wheel_fr', 'wheel_fl', 'wheel_rr', 'wheel_rl']))
open(os.path.join(OUT, 'bucket_truck_rig.toml'), 'w').write(rig + '[[pinned_ram]]\nbarrel = "lift_barrel"\nrod = "lift_rod"\nframe = 1\nup = "x"\n')
open(os.path.join(OUT, 'mod.toml'), 'w').write('format = 2\nid = "lineworks"\nname = "Lineworks - High Voltage"\nversion = 1\n\n[[item]]\nid = "lw_bucket_truck"\nfile = "bucket_truck.toml"\n\n[[item]]\nid = "lw_bucket_truck_aloft"\nfile = "bucket_truck_aloft.toml"\n')
shutil.copy(os.path.join(HERE, 'bucket_truck.luau'), OUT)
print('built', tris, 'triangles,', len(parts), 'parts')
