"""Builds the Lineworks bucket truck: python3 src/build.py  ->  dist/lineworks/"""
import math, os, shutil
import numpy as np
from meshkit import Part, write_mesh
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'dist', 'lineworks'); os.makedirs(OUT, exist_ok=True)

WHITE, GREY, DARK, BLACK = (232, 234, 232), (150, 156, 158), (52, 57, 62), (26, 28, 31)
ORANGE, YELLOW, RED, STEEL = (236, 112, 26), (246, 196, 40), (186, 32, 26), (178, 184, 188)
GLASSFIB, LAMP, SEAT = (238, 226, 176), (255, 245, 214), (62, 68, 78)
OFFWHITE, WOOD, TREAD, BLUE = (214, 217, 216), (166, 124, 78), (38, 40, 43), (28, 84, 150)

CHROME = (206, 212, 216)

# ---- figures shared by the model, the bodies and the script
AX_F, AX_R, HUB, TRACK_F, TRACK_R = 3.75, -3.05, 0.62, 2.60, 2.36
TUR = (0.0, 1.80, -0.70)                 # slew ring
PIV = (0.0, 3.15, -0.70)                 # lower boom pin
ELB = (0.0, 3.15, -5.40)                 # elbow pin
UX = 0.50                                # the upper boom lies beside the lower one
TIP_Z = -0.60                            # upper boom's end, stowed
LEV = (0.84, 3.15, -0.60)                # bucket levelling pin
BX, BW, BD = 1.24, 0.37, 0.60            # bucket's middle and half sizes
BFLOOR, BTOP = 2.17, 3.27
LEG = {'fl': (1, 0.70), 'fr': (-1, 0.70), 'rl': (1, -4.75), 'rr': (-1, -4.75)}
LX, LY, SLOPE = 1.28, 0.50, 0.35         # a foot's place stowed, and how far a leg leans out
LDIR = (SLOPE, -math.sqrt(1 - SLOPE ** 2))
CAB = (0.62, 1.93, 2.12)                 # the operator's seat, the figure's eye 1.016 over it
ALOFT = (BX, BFLOOR + 0.60, LEV[2])         # and where it goes in the bucket
EYE = 1.016
STAND = .52                               # the figure stands: its feet are this far under the seat's place, on the bucket's floor

parts = []
def part(*a, **k): p = Part(*a, **k); parts.append(p); return p

b = part('body')
for s in (1, -1):
    b.box((s * .45, 1.02, -.35), (.06, .15, 5.15), BLACK)                       # frame rails
    b.tube((s * 1.12, .82, .95), (s * 1.12, .82, 1.75), .27, STEEL, 24)         # fuel tanks
    b.box((s * 1.12, .82, 1.15), (.275, .275, .02), DARK); b.box((s * 1.12, .82, 1.55), (.275, .275, .02), DARK)
    b.cbox((s * 1.22, .62, 2.25), (.22, .03, .32), DARK, .02, 2); b.cbox((s * 1.27, 1.02, 2.25), (.17, .03, .32), DARK, .02, 2)   # steps
    # side lockers, split round the rear wheels
    for z, h, y, hh in ((-1.05, 1.02, 1.42, .53), (-4.83, .72, 1.42, .53), (-3.09, 1.02, 1.72, .23)):
        b.cbox((s * 1.36, y, z), (.24, hh, h), WHITE, .035, 2)
    for z, h, y, hh in ((-1.55, .47, 1.42, .47), (-.55, .47, 1.42, .47), (-3.59, .47, 1.72, .17), (-2.59, .47, 1.72, .17), (-4.83, .66, 1.42, .47)):
        b.box((s * 1.602, y, z), (.008, hh, h), OFFWHITE); b.box((s * 1.612, y + hh * .55, z), (.012, .035, .09), BLACK)
    for z, h in ((-1.05, 1.0), (-4.83, .70)): b.box((s * 1.605, .96, z), (.008, .035, h), ORANGE)
    b.box((s * 1.18, 1.05, AX_R - .80), (.38, .32, .015), BLACK)                # mud flaps
    for z in (LEG['fl'][1], LEG['rl'][1]): b.cbox((s * 1.10, 1.05, z), (.15, .42, .13), DARK, .03, 1)       # leg sleeves
    b.cbox((s * .82, 1.02, LEG['fl'][1]), (.36, .10, .11), DARK, .02, 0); b.cbox((s * .82, 1.02, LEG['rl'][1]), (.36, .10, .11), DARK, .02, 0)
    b.box((s * 1.36, 1.12, -5.565), (.09, .13, .02), RED); b.box((s * 1.16, 1.12, -5.565), (.07, .13, .02), LAMP)
b.tube((-1.1, HUB, AX_F), (1.1, HUB, AX_F), .09, BLACK, 14); b.tube((-1.0, HUB, AX_R), (1.0, HUB, AX_R), .12, BLACK, 14); b.tube((0, HUB, AX_R - .24), (0, HUB, AX_R + .24), .24, BLACK, 18)
b.tube((0, .85, 2.4), (0, .66, AX_R), .055, DARK, 12)
b.box((0, 1.40, -2.70), (1.12, .04, 2.83), DARK)                                 # deck
for i in range(12): b.box((0, 1.445, -5.2 + i * .33), (1.10, .006, .02), BLACK)
b.cbox((0, 1.22, -5.50), (1.60, .24, .06), WHITE, .02, 0); b.cbox((0, .80, -5.62), (1.50, .10, .12), YELLOW, .02, 0)
for i in range(-6, 7, 2): b.box((i * .22, .80, -5.744), (.11, .095, .005), BLACK)
b.cbox((0, 1.58, -.70), (.58, .15, .58), DARK, .06, 1); b.tube((0, 1.70, -.70), (0, 1.80, -.70), .54, STEEL, 32)
b.cbox((0, 2.10, -4.95), (.08, .68, .08), DARK, .02, 1); b.box((0, 2.80, -4.95), (.32, .04, .13), DARK)       # boom rest
for s in (1, -1): b.box((s * .29, 2.90, -4.95), (.025, .08, .13), DARK)
b.tube((-.62, 1.90, -2.35), (-.62, 1.90, -3.45), .30, ORANGE, 24)               # wire reel, cones
for z in (-2.33, -3.47): b.tube((-.62, 1.90, z - .03), (-.62, 1.90, z + .03), .45, WOOD, 28)
for z in (-4.20, -4.62):
    b.box((.70, 1.46, z), (.18, .018, .18), ORANGE); b.tube((.70, 1.48, z), (.70, 2.12, z), .14, ORANGE, 16, .035)
    b.tube((.70, 1.72, z), (.70, 1.86, z), .106, LAMP, 16, .083)
# ---- cab: a floor, doors, pillars and a roof, the windows open so nothing blocks the view
for s in (1, -1):
    b.cbox((s * 1.34, 1.92, 2.33), (.06, .60, .78), WHITE, .03, 2)               # door
    b.box((s * 1.403, 2.22, 1.80), (.012, .025, .10), BLACK); b.box((s * 1.402, 1.92, 1.62), (.004, .56, .006), DARK); b.box((s * 1.402, 1.92, 2.98), (.004, .56, .006), DARK)
    b.box((s * 1.408, 1.62, 2.33), (.006, .05, .76), ORANGE)
    b.cbox((s * 1.33, 2.925, 1.60), (.06, .435, .07), WHITE, .02, 1)               # rear pillar
    b.prism([(3.02, 2.50), (3.14, 2.50), (2.90, 3.36), (2.78, 3.36)], s * 1.33 - .06, s * 1.33 + .06, WHITE)          # windscreen pillar
    b.cbox((s * 1.33, 2.51, 2.30), (.055, .03, .76), BLACK, .01, 2)
    b.cbox((s * 1.66, 2.80, 3.05), (.13, .27, .05), BLACK, .03, 1); b.box((s * 1.66, 2.80, 2.996), (.11, .24, .006), STEEL)                         # mirrors
    b.tube((s * 1.36, 3.00, 3.0), (s * 1.62, 3.00, 3.05), .02, BLACK, 8); b.tube((s * 1.36, 2.60, 3.0), (s * 1.62, 2.60, 3.05), .02, BLACK, 8)
    # the seats: the driver's is drawn here and stays when the operator goes aloft
    b.cbox((s * CAB[0], 2.30, 2.12), (.27, .10, .27), SEAT, .05, 0); b.cbox((s * CAB[0], 2.72, 1.80), (.26, .40, .08), SEAT, .05, 1); b.cbox((s * CAB[0], 3.17, 1.79), (.14, .09, .05), SEAT, .03, 0)
    b.box((s * CAB[0], 2.14, 2.08), (.20, .07, .20), BLACK)
b.cbox((0, 3.42, 2.20), (1.36, .08, .72), WHITE, .06, 0); b.cbox((0, 1.92, 1.58), (1.30, .60, .06), WHITE, .03, 0)
b.box((0, 3.33, 1.60), (1.30, .06, .06), WHITE); b.box((0, 2.05, 2.30), (1.28, .03, .72), BLACK)
b.prism([(2.72, 3.34), (2.92, 3.34), (3.16, 3.24), (3.14, 3.20)], -1.30, 1.30, BLACK)                               # sun visor
b.prism([(2.74, 2.30), (3.12, 2.30), (3.12, 2.52), (2.84, 2.52)], -1.28, 1.28, DARK)                                # dash
b.box((CAB[0], 2.49, 2.765), (.24, .07, .012), BLACK)
WH = (CAB[0], CAB[1] + .687, CAB[2] + .332); WA = np.array([0, -.39, .92]); WA = WA / np.linalg.norm(WA); WU = np.array([0, .92, .39]) / np.linalg.norm([.92, .39])
ringp = [np.array(WH) + .19 * (math.cos(t) * np.array([1, 0, 0]) + math.sin(t) * WU) for t in np.linspace(0, 2 * math.pi, 25)]
for a, c in zip(ringp, ringp[1:]): b.tube(a, c, .016, BLACK, 8)
for t in (90, 210, 330): b.tube(np.array(WH) + .02 * WA, np.array(WH) + .19 * (math.cos(math.radians(t)) * np.array([1, 0, 0]) + math.sin(math.radians(t)) * WU), .014, DARK, 6)
b.tube(WH, np.array(WH) + .34 * WA, .035, BLACK, 12)
# ---- bonnet, grille and wings
b.convex([[(-1.02, 1.35, 3.12), (1.02, 1.35, 3.12), (1.02, 2.30, 3.12), (.86, 2.50, 3.12), (-.86, 2.50, 3.12), (-1.02, 2.30, 3.12)],
          [(-.92, 1.35, 4.95), (.92, 1.35, 4.95), (.92, 1.98, 4.95), (.76, 2.16, 4.95), (-.76, 2.16, 4.95), (-.92, 1.98, 4.95)],
          *[[p, q, r2, t] for p, q, r2, t in [((-1.02, 1.35, 3.12), (1.02, 1.35, 3.12), (.92, 1.35, 4.95), (-.92, 1.35, 4.95)), ((1.02, 1.35, 3.12), (1.02, 2.30, 3.12), (.92, 1.98, 4.95), (.92, 1.35, 4.95)),
           ((1.02, 2.30, 3.12), (.86, 2.50, 3.12), (.76, 2.16, 4.95), (.92, 1.98, 4.95)), ((.86, 2.50, 3.12), (-.86, 2.50, 3.12), (-.76, 2.16, 4.95), (.76, 2.16, 4.95)),
           ((-.86, 2.50, 3.12), (-1.02, 2.30, 3.12), (-.92, 1.98, 4.95), (-.76, 2.16, 4.95)), ((-1.02, 2.30, 3.12), (-1.02, 1.35, 3.12), (-.92, 1.35, 4.95), (-.92, 1.98, 4.95))]]], WHITE)
b.cbox((0, 1.70, 4.97), (.66, .34, .03), BLACK, .05, 2)
for i in range(6): b.box((0, 1.45 + i * .10, 5.005), (.62, .016, .01), STEEL)
b.cbox((0, 1.08, 5.10), (1.58, .19, .13), CHROME, .05, 0); b.box((0, 1.08, 5.235), (.34, .08, .006), LAMP)
for s in (1, -1):
    for k in range(6):                                                          # the wing, over the wheel
        t0, t1 = math.radians(10 + k * 27), math.radians(10 + (k + 1) * 27)
        q = [(AX_F + rr * math.cos(t), HUB + .08 + rr * math.sin(t)) for t, rr in ((t0, .74), (t1, .74), (t1, .82), (t0, .82))]
        b.prism(q, s * 1.28 - .30, s * 1.28 + .30, WHITE)
    b.cbox((s * 1.20, 1.50, 4.72), (.32, .20, .22), WHITE, .06, 0); b.cbox((s * 1.22, 1.52, 4.95), (.22, .12, .02), LAMP, .03, 2); b.box((s * 1.47, 1.52, 4.945), (.04, .11, .011), ORANGE)
b.cbox((0, 3.55, 2.35), (.80, .05, .15), DARK, .03, 0)
for x in (-.62, .62): b.tube((x, 3.58, 2.35), (x, 3.74, 2.35), .11, YELLOW, 18)
b.tube((-1.18, 1.0, 1.42), (-1.18, 3.55, 1.42), .07, CHROME, 16)                 # exhaust stack
b.tube((-1.18, 1.7, 1.42), (-1.18, 2.7, 1.42), .11, DARK, 16)

b.cbox((0, 3.56, 3.02), (.95, .045, .05), BLACK, .015, 0)                    # LED bar and corner lights
for i in range(12): b.box((-.86 + i * .1564, 3.56, 3.074), (.062, .03, .005), LAMP)
for s in (1, -1):
    for x in (.45, .60): b.tube((s * x, 1.08, 5.22), (s * x, 1.08, 5.27), .06, LAMP, 16)
    b.tube((s * 1.45, 1.96, -5.40), (s * 1.45, 2.32, -5.40), .022, CHROME, 10); b.tube((s * 1.45, 1.96, -3.75), (s * 1.45, 2.32, -3.75), .022, CHROME, 10)     # handrails
    b.tube((s * 1.45, 2.32, -5.42), (s * 1.45, 2.32, -3.73), .022, CHROME, 10); b.tube((s * 1.42, 2.0, 1.50), (s * 1.42, 3.0, 1.50), .02, CHROME, 10)
    b.box((s * 1.604, 1.88, -1.05), (.007, .028, 1.0), BLUE); b.box((s * 1.604, 1.88, -4.83), (.007, .028, .70), BLUE); b.box((s * 1.405, 2.40, 2.33), (.006, .04, .76), BLUE)
    for z in (-1.9, -.2, -5.4): b.tube((s * 1.600, 1.0, z), (s * 1.618, 1.0, z), .035, YELLOW, 12)
    b.tube((s * .98, 2.0, 4.93), (s * .98, 2.0, 4.99), .03, CHROME, 12)
for i in range(-7, 8): b.convex([[(i * .2 - .07, 1.0, -5.565), (i * .2 + .01, 1.0, -5.565), (i * .2 + .07, 1.20, -5.565), (i * .2 - .01, 1.20, -5.565)],
                                 [(i * .2 - .07, 1.0, -5.558), (i * .2 + .01, 1.0, -5.558), (i * .2 + .07, 1.20, -5.558), (i * .2 - .01, 1.20, -5.558)]], ORANGE if i % 2 else YELLOW) if abs(i) < 5 else None
b.cbox((0, 1.70, 5.012), (.70, .035, .012), CHROME, .01, 0); b.cbox((0, 2.08, 4.985), (.70, .03, .03), CHROME, .01, 0)

def wheel(name, x, z, dual):
    p = part(name, (x, HUB, z)); s = 1 if x > 0 else -1
    for off in ((-.19, .19) if dual else (0,)):
        c = x + off
        p.tube((c - .13, HUB, z), (c + .13, HUB, z), .60, BLACK, 36)
        for e in (1, -1): p.tube((c + e * .13, HUB, z), (c + e * .165, HUB, z), .60, BLACK, 36, .53)
        for k in range(30):
            t = k * math.pi / 15; y, zz = HUB + .60 * math.sin(t), z + .60 * math.cos(t); p.tube((c - .14, y, zz), (c + .14, y, zz), .026, TREAD, 6)
    f = x + s * ((.19 if dual else 0) + .166)
    p.tube((f - s * .035, HUB, z), (f, HUB, z), .35, STEEL, 28); p.tube((f, HUB, z), (f + s * .012, HUB, z), .26, GREY, 24); p.tube((f - s * .02, HUB, z), (f + s * .10, HUB, z), .12, DARK, 18)
    for k in range(10):
        t = k * math.pi / 5; y, zz = HUB + .20 * math.sin(t), z + .20 * math.cos(t); p.tube((f - s * .01, y, zz), (f + s * .035, y, zz), .022, DARK, 6)
wheel('wheel_fr', -TRACK_F / 2, AX_F, False); wheel('wheel_fl', TRACK_F / 2, AX_F, False)
wheel('wheel_rr', -TRACK_R / 2, AX_R, True); wheel('wheel_rl', TRACK_R / 2, AX_R, True)

for k, (s, z) in LEG.items():
    p = part('leg_' + k, (s * LX, LY, z), 'body')
    up = 1.0; p.tube((s * LX, LY + .08, z), (s * (LX - LDIR[0] * up), LY + .08 - LDIR[1] * up, z), .07, STEEL, 16)
    p.cbox((s * LX, LY + .03, z), (.27, .03, .24), YELLOW, .02, 0); p.box((s * LX, LY + .09, z), (.09, .04, .09), DARK)

T = part('turret', TUR, 'body')
T.tube((0, 1.80, -.70), (0, 1.90, -.70), .50, WHITE, 32)
for s in (1, -1): T.prism([(-1.15, 1.90), (-.24, 1.90), (-.48, 3.36), (-.92, 3.36)], s * .27 - .035, s * .27 + .035, WHITE)
T.cbox((0, 2.20, -.40), (.23, .28, .09), DARK, .03, 0); T.tube((-.34, 3.15, -.70), (.34, 3.15, -.70), .08, STEEL, 18)
T.tube((-.30, 2.10, -1.00), (.30, 2.10, -1.00), .05, STEEL, 14)

l = part('lower', PIV, 'turret')
l.cbox((0, 3.15, -1.80), (.18, .21, 1.22), WHITE, .04, 2); l.cbox((0, 3.15, -3.55), (.15, .18, .55), GLASSFIB, .04, 2)       # insulated insert
l.cbox((0, 3.15, -4.70), (.18, .21, .62), WHITE, .04, 2); l.box((0, 2.86, -2.80), (.06, .10, .12), DARK); l.box((.183, 3.15, -1.80), (.004, .05, 1.0), ORANGE); l.box((-.183, 3.15, -1.80), (.004, .05, 1.0), ORANGE)
l.tube((-.24, 3.15, -5.40), (.30, 3.15, -5.40), .25, DARK, 28); l.tube((-.19, 3.15, -.70), (.19, 3.15, -.70), .20, DARK, 24)
u = part('upper', ELB, 'lower')
u.tube((.32, 3.15, -5.40), (.66, 3.15, -5.40), .24, DARK, 28); u.cbox((UX, 3.15, -4.35), (.14, .165, .95), WHITE, .035, 2)
u.cbox((UX, 3.15, -2.25), (.125, .15, 1.18), GLASSFIB, .035, 2); u.cbox((UX, 3.15, -1.03), (.15, .175, .07), ORANGE, .03, 2)
e = part('tip', (UX, 3.15, TIP_Z), 'upper')
e.cbox((UX, 3.15, -2.40), (.095, .12, 1.75), GLASSFIB, .025, 2); e.cbox((UX, 3.15, -.70), (.13, .155, .13), DARK, .03, 2)
e.tube((UX, 3.15, TIP_Z), (.86, 3.15, TIP_Z), .07, STEEL, 16); e.box((UX, 2.93, -.70), (.035, .09, .06), YELLOW)

k = part('basket', LEV, 'tip'); z0 = LEV[2]; BM, BH = (BTOP + BFLOOR) / 2, (BTOP - BFLOOR) / 2
k.cbox((.855, 3.0, z0), (.02, .26, .17), DARK, .01, 0); k.box((BX, BFLOOR - .02, z0), (BW, .02, BD), GLASSFIB)
for s in (1, -1):
    k.box((BX + s * (BW - .015), BM, z0), (.015, BH, BD), WHITE); k.box((BX, BM, z0 + s * (BD - .015)), (BW, BH, .015), WHITE)
    k.cbox((BX + s * BW, BTOP, z0), (.038, .03, BD + .038), ORANGE, .012, 2); k.cbox((BX, BTOP, z0 + s * BD), (BW + .038, .03, .038), ORANGE, .012, 0)
    k.box((BX, 2.70, z0 + s * (BD + .003)), (BW, .05, .003), ORANGE); k.box((BX + s * (BW + .003), 2.70, z0), (.003, .05, BD), ORANGE)
# tool hooks, inside on both long walls and outside on the front
def hook(at, way, k=k):
    a, w = np.array(at, float), np.array(way, float)
    k.tube(a, a + .075 * w, .009, STEEL, 8); k.tube(a + .07 * w, a + .085 * w + (0, .045, 0), .009, STEEL, 8); k.box(a + .004 * w, (.006 + .02 * abs(w[2]), .035, .006 + .02 * abs(w[0])), DARK)
HOOK_Y, HOOK_X = 3.13, BW - .03
for z in (-.18, -.42):                                                          # inside, only ahead of him
    for s in (1, -1): hook((BX + s * HOOK_X, HOOK_Y, z), (-s, 0, 0))
for z in (-.18, -.42, -.80, -1.04): hook((BX + BW, 3.10, z), (1, 0, 0))              # outside, on the side away from the boom
for z in (-.52, -1.05, -1.58, -2.07, -3.09, -4.60, -5.05):                       # and along the truck's sides, over the lockers
    for s in (1, -1): hook((s * 1.609, 1.80, z), (s, 0, 0), b)
for x in (-.2, .2): hook((BX + x, 3.10, z0 + BD), (0, 0, 1)); hook((BX + x, 3.10, z0 - BD), (0, 0, -1))

# The operator rides a pod: the seat, wheel and pedals below are marks for the figure's feet and hands, too small to see.
def speck(name, at, parent): p = part(name, at, parent); p.box(at, (.00001, .00001, .00001), BLACK); return p
O = np.array(CAB)
speck('operator', O, None); speck('cab_seat', O - (0, STAND, 0), 'operator'); speck('cab_wheel', O + (0, .687, .332), 'operator')
for n, d in (('axis', (0, -.045, .107)), ('grip_l', (.177, .097, .041)), ('grip_r', (-.177, .097, .041))): speck('cab_wheel_' + n, O + (0, .687, .332) + np.array(d), 'cab_wheel')

# ---- the tools. Each is drawn twice, on its hook and in the hand, and the script shows one of the two. A part can only be turned, so
# one out of sight is turned half round a point far under it, which puts it below the ground.
AWAY = 12
def drill(p, g, bit=None):
    x, y, z = g; bit = bit or p
    p.cbox((x, y - .005, z), (.018, .065, .023), DARK, .008, 1); p.cbox((x, y - .09, z + .005), (.034, .026, .050), BLACK, .008, 1)
    p.cbox((x, y + .088, z + .01), (.032, .036, .095), YELLOW, .014, 2); p.tube((x, y + .088, z + .10), (x, y + .088, z + .15), .022, DARK, 14)
    p.box((x, y + .035, z + .030), (.008, .014, .008), RED)
    bit.tube((x, y + .088, z + .15), (x, y + .088, z + .20), .010, STEEL, 6); bit.box((x, y + .088, z + .235), (.012, .003, .038), STEEL)
def cutters(p, g, jaw=None):
    x, y, z = g; jaw = jaw or p
    p.tube((x, y - .11, z), (x, y + .08, z), .012, RED, 10); p.box((x, y + .115, z - .012), (.006, .038, .012), STEEL)
    jaw.tube((x, y - .10, z + .075), (x, y + .08, z + .004), .012, RED, 10); jaw.box((x + .003, y + .115, z + .028), (.007, .038, .012), STEEL)
    jaw.tube((x - .013, y + .082, z), (x + .015, y + .082, z), .015, DARK, 12)
def remote(p, g):
    x, y, z = g
    p.cbox((x, y + .01, z), (.036, .085, .018), YELLOW, .01, 1); p.box((x, y + .03, z - .021), (.026, .045, .004), BLACK); p.tube((x + .022, y + .09, z), (x + .022, y + .17, z), .004, BLACK, 6)
    for dx in (-.013, .013): p.tube((x + dx, y + .045, z - .024), (x + dx, y + .045, z - .045), .006, DARK, 8)
    p.box((x, y + .008, z - .027), (.008, .006, .003), RED)
def bag(p, g):
    x, y, z = g
    p.convex([[(x - .05, y - .27, z - .07), (x + .05, y - .27, z - .07), (x + .05, y - .27, z + .07), (x - .05, y - .27, z + .07)], [(x - .06, y - .09, z - .09), (x + .06, y - .09, z - .09), (x + .06, y - .09, z + .09), (x - .06, y - .09, z + .09)],
              *[[(x + a * .05, y - .27, z + b * .07), (x + c * .05, y - .27, z + d * .07), (x + c * .06, y - .09, z + d * .09), (x + a * .06, y - .09, z + b * .09)] for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]], CANVAS)
    p.box((x, y - .095, z), (.064, .012, .094), WOOD)
    for e in (1, -1): p.tube((x, y - .09, z + e * .08), (x, y, z + e * .015), .007, WOOD, 6)
    p.tube((x, y, z - .02), (x, y, z + .02), .008, WOOD, 6)
    for dx, dz, h in ((-.025, -.04, .03), (.02, -.01, .04), (-.01, .035, .025), (.03, .05, .035)): p.tube((x + dx, y - .085, z + dz), (x + dx, y - .085 + h, z + dz), .007, STEEL, 6); p.tube((x + dx, y - .085 + h, z + dz), (x + dx, y - .078 + h, z + dz), .012, STEEL, 6)
CANVAS = (150, 128, 86)
def lean(p, g):
    """Tips what is drawn upright at g to the way the hand holds it, along the wheel's rim."""
    c, s_ = WU[1], WU[2]; Q = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]]); g = np.array(g); f = lambda v: Q @ (np.array(v, float) - g) + g
    p.tris = [(f(t[0]), f(t[1]), f(t[2]), t[3], *[[Q @ np.array(n, float) for n in m] for m in t[4:]]) for t in p.tris]
def turned(name, at, parent, axis=(1, 0, 0)):
    q = part(name, at, parent); speck(name + '_axis', np.array(at, float) + .1 * np.array(axis, float), name); return q
GRIP = {'r': O + (-.177, .784, .373), 'l': O + (.177, .784, .373)}
RIGHT, LEFT = -1, 1                                                             # the truck's left is +x
for name, draw, hand, side, z, drop in (('remote', remote, 'r', LEFT, -.18, .09), ('drill', drill, 'r', RIGHT, -.18, .03), ('cutters', cutters, 'r', RIGHT, -.42, .05), ('bag', bag, 'l', LEFT, -.42, -.012)):
    g = np.array((BX + side * (HOOK_X - (.066 if name == 'bag' else .045)), HOOK_Y - drop, z)); draw(turned('hung_' + name, g - (0, AWAY, 0), 'basket'), g)
    h = GRIP[hand]; q = turned('held_' + name, h - (0, AWAY, 0), 'operator'); up, fwd = np.array([0, WU[1], WU[2]]), np.array([0, -WU[2], WU[1]])
    if name == 'drill': m = turned('held_drill_bit', h + .088 * up + .15 * fwd, 'held_drill', fwd); draw(q, h, m); lean(m, h)
    elif name == 'cutters': m = turned('held_cutters_jaw', h + .082 * up, 'held_cutters'); draw(q, h, m); lean(m, h)
    else: draw(q, h)
    lean(q, h)

# ---- the glow round what he faces: the same shapes a little fatter and turned inside out, so only their far walls show, as a rim.
class Glow:
    COL, FAT = (255, 214, 40), .007
    def __init__(self, p): self.p = p
    def add(self, draw):
        q = type(self.p)('x'); draw(q); self.p.tris += [(t[0], t[2], t[1], self.COL) for t in q.tris]
    def convex(self, faces, col):
        mid = np.mean([v for f in faces for v in f], axis=0)
        self.add(lambda q: q.convex([[np.array(v, float) + self.FAT * np.sign(np.round(np.array(v, float) - mid, 6)) for v in f] for f in faces], col))
    def box(self, at, half, col): self.add(lambda q: q.box(at, [h + self.FAT for h in half], col))
    def cbox(self, at, half, col, c=.04, axis=0): self.add(lambda q: q.cbox(at, [h + self.FAT for h in half], col, c, axis))
    def tube(self, a, b, r, col, n=16, r2=None):
        a, b = np.array(a, float), np.array(b, float); w = (b - a) / np.linalg.norm(b - a) * self.FAT
        self.add(lambda q: q.tube(a - w, b + w, r + self.FAT, col, n, None if r2 is None else r2 + self.FAT))
SPOTS = []                                                                      # where each hangs, from the middle of the bucket
for name, draw, side, z, drop in (('remote', remote, LEFT, -.18, .09), ('drill', drill, RIGHT, -.18, .03), ('cutters', cutters, RIGHT, -.42, .05), ('bag', bag, LEFT, -.42, -.012)):
    g = np.array((BX + side * (HOOK_X - (.066 if name == 'bag' else .045)), HOOK_Y - drop, z)); at = np.array((BX + side * HOOK_X, HOOK_Y, z))
    draw(Glow(turned('glow_' + name, g - (0, AWAY, 0), 'basket')), g)
    hook(at, (-side, 0, 0), Glow(turned('mark_' + name, at - (0, AWAY, 0), 'basket')))
    SPOTS.append((g[0] - BX, 0, g[2] - LEV[2]))

RB, RR = (0, 2.10, -1.00), (0, 2.78, -2.80)
p = part('lift_barrel', RB, 'turret'); p.tube(RB, (0, 2.10, 0.62), .10, DARK, 20)
p = part('lift_rod', RR, 'lower'); p.tube(RR, (0, 2.78, -1.16), .055, STEEL, 16)

# A body without a part is drawn by the game as a little white block, so the sliders and dials get one too small to see.
DIAL = (0, 1.2, .5)
for n in ('pod_x', 'pod_y', 'pod_z', 'pod_w'): speck(n, O, None)
for n in ('hand_r', 'hand_l'): speck(n, DIAL, None)

tris = write_mesh(os.path.join(OUT, 'bucket_truck.mesh'), parts)

# ---- the item files
def box(h, at, extra=''): return '{ box = [%s], at = [%s]%s }' % (', '.join('%.4g' % v for v in h), ', '.join('%.4g' % v for v in at), extra)
def vec(v): return '[' + ', '.join('%.5g' % x for x in v) + ']'
def body(name, mass, shapes, origin=None, extra=''):
    o = '[[body]]\nname = "%s"\npart = "%s"\n' % (name, 'body' if name == 'chassis' else name)
    if origin: o += 'origin = %s\n' % vec(origin)
    if origin and 'bears' not in extra:   # the game fixes a bearing body's sleep, damping, friction and solver steps itself
        o += 'drawn = "joint"\ninertia = "shapes"\nsleeps = false\nsolver = { velocity_steps = 40, position_steps = 8 }\n'
        if name in ('turret', 'lower', 'upper', 'tip', 'basket'): o += 'damping = { linear = 0.0, angular = 0.85 }\n'      # calms the boom's sway
    return o + 'mass = %g\n%sshape = [\n  %s,\n]\n\n' % (mass, extra, ',\n  '.join(shapes))
def joint(name, kind, parent, child, at, axis, lo, hi):
    d = '_deg' if kind == 'hinge' else ''
    return '[[joint]]\nname = "%s"\nkind = "%s"\nparent = "%s"\nchild = "%s"\nat = %s\naxis = %s\nmin%s = %g\nmax%s = %g\n\n' % (name, kind, parent, child, vec(at), vec(axis), d, lo, d, hi)
def ram(name, rate, relief, inertia=None, deg=True):
    return '[[ram]]\nname = "%s_ram"\njoint = "%s"\npump = "pump"\n%s = %g\nrelief = %g\n%s\n' % (name, name, 'rate_deg' if deg else 'rate', rate, relief, 'inertia = %g\n' % inertia if inertia else '')
def control(name, label, kind, key, ends=None, extra=''):
    return '[[control]]\nname = "%s"\nlabel = "%s"\nkind = "%s"\n%skey = "%s"\n%s\n' % (name, label, kind, 'ends = ["%s", "%s"]\n' % ends if ends else '', key, extra)

M = ''
FIRM = 'solver = { velocity_steps = 40, position_steps = 8 }\n'
M += body('chassis', 12500, [
    box((.52, .20, 5.15), (0, 1.02, -.35)), box((1.36, 1.05, .80), (0, 2.42, 2.36)), box((1.00, .55, .92), (0, 1.85, 4.05)), box((1.58, .19, .13), (0, 1.08, 5.10)),
    *[box((.24, .53, h), (s * 1.36, 1.42, z)) for s in (1, -1) for z, h in ((-1.05, 1.02), (-4.83, .72))], *[box((.24, .23, 1.02), (s * 1.36, 1.72, -3.09)) for s in (1, -1)],
    box((1.12, .05, 2.83), (0, 1.39, -2.70)), box((1.58, .26, .12), (0, 1.12, -5.54))],
    extra='center_of_mass = [0.0, 1.10, -0.10]\ninertia_box = [1.45, 0.95, 4.70]\ndamping = { linear = 0.0, angular = 0.2 }\nhull = true\ngrains = true\n' + FIRM)
for n, (s, z) in LEG.items():
    M += body('leg_' + n, 140, [box((.27, .03, .24), (s * LX, LY + .03, z)), box((.07, .38, .07), (s * (LX - .15), LY + .52, z))], (s * LX, LY, z), 'bears = true\n')
M += body('turret', 1100, [box((.48, .05, .48), (0, 1.86, -.70)), box((.30, .70, .30), (0, 2.62, -.70))], TUR)
M += body('lower', 650, [box((.18, .21, 2.35), (0, 3.15, -3.05))], PIV)
M += body('upper', 320, [box((.14, .165, 2.35), (UX, 3.15, -3.10))], ELB)
M += body('tip', 130, [box((.095, .12, 1.75), (UX, 3.15, -2.40)), box((.13, .155, .13), (UX, 3.15, -.70))], (UX, 3.15, TIP_Z))
M += body('basket', 260, [box((BW, .025, BD), (BX, BFLOOR - .025, z0))] + [box((.02, BH, BD), (BX + s * (BW - .02), BM, z0)) for s in (1, -1)] + [box((BW, BH, .02), (BX, BM, z0 + s * (BD - .02))) for s in (1, -1)], LEV)
# The operator's pod: three sliders and a turn that carry the seat between the cab and the bucket. A machine's own bodies pass
# through one another, and it meets no ground.
for n in ('pod_x', 'pod_y', 'pod_z', 'pod_w', 'operator'):
    M += '[[body]]\nname = "%s"\n%sorigin = %s\nmass = 5\ninertia = [0.6, 0.6, 0.6]\nsleeps = false\n%sshape = [{ box = [0.04, 0.04, 0.04], at = %s, ground = false }]\n\n' % (n, 'part = "%s"\n' % n, vec(CAB), FIRM, vec(CAB))
for n, (s, z) in LEG.items(): M += joint('leg_' + n, 'slider', 'chassis', 'leg_' + n, (s * LX, LY, z), (s * LDIR[0], LDIR[1], 0), 0, .90)
M += joint('slew', 'hinge', 'chassis', 'turret', TUR, (0, 1, 0), -175, 175) + joint('lower', 'hinge', 'turret', 'lower', PIV, (1, 0, 0), 0, 85)
M += joint('upper', 'hinge', 'lower', 'upper', ELB, (-1, 0, 0), 0, 170) + joint('reach', 'slider', 'upper', 'tip', (UX, 3.15, TIP_Z), (0, 0, 1), 0, 3.0)
M += joint('level', 'hinge', 'tip', 'basket', LEV, (1, 0, 0), -110, 175)
# Two small dials say what is in each hand, so that every player's game shows the same.
for n in ('hand_r', 'hand_l'):
    M += '[[body]]\nname = "%s"\npart = "%s"\norigin = %s\nmass = 5\ninertia = [0.12, 0.12, 0.12]\nshape = [{ box = [0.04, 0.04, 0.04], at = %s, ground = false }]\n\n' % (n, n, vec(DIAL), vec(DIAL))
M += joint('hand_r', 'hinge', 'chassis', 'hand_r', DIAL, (0, 1, 0), -5, 150) + joint('hand_l', 'hinge', 'chassis', 'hand_l', DIAL, (0, 1, 0), -5, 150)
M += joint('pod_x', 'slider', 'chassis', 'pod_x', CAB, (1, 0, 0), -15, 15) + joint('pod_y', 'slider', 'pod_x', 'pod_y', CAB, (0, 1, 0), -3, 16)
M += joint('pod_z', 'slider', 'pod_y', 'pod_z', CAB, (0, 0, 1), -18, 14) + joint('pod_w', 'slider', 'pod_z', 'pod_w', CAB, (0, 0, 1), -18, 14) + joint('pod_turn', 'hinge', 'pod_w', 'operator', CAB, (0, 1, 0), -175, 175)
M += '[[pump]]\nname = "pump"\nengine = "engine"\n\n'
R = dict(leg=.26, slew=22, lower=15, upper=22, reach=.65, level=70, pod=10, pod_turn=120)      # the game takes no slider faster than 10 m/s, so fore and aft has two, one on the other
for n in LEG: M += ram('leg_' + n, R['leg'], 320000, deg=False)
M += ram('slew', R['slew'], 180000, 70000) + ram('lower', R['lower'], 340000, 80000) + ram('upper', R['upper'], 180000, 28000) + ram('reach', R['reach'], 42000, deg=False) + ram('level', R['level'], 22000, 220)
for n in 'xyzw': M += ram('pod_' + n, R['pod'], 15000, deg=False)
M += ram('hand_r', 180, 40, .12) + ram('hand_l', 180, 40, .12)
M += ram('pod_turn', R['pod_turn'], 1500, 10)

M += '''[wheels]
radius = 0.62
width = 0.40
mass = 170
suspension_min = 0.0
suspension_max = 0.18
suspension_freq = 1.9
suspension_damping = 0.7
tyre_freq = 3.0
tyre_damping = 0.6
rim_radius = 0.35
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
y = 0.73
track = %g

[[axle]]
name = "rear"
body = "chassis"
z = %g
y = 0.73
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
throttle = "drive_c.right"
park = "parked.left"
steer = "turn_c.right"
engine_torque = 2600
gear_ratios = [7.5, 5.0, 3.4, 2.4, 1.7, 1.25, 0.95]
reverse_ratios = [-7.0]
differential_ratio = 4.6
four_wheel_drive = true
limited_slip = 1.3
steer_max_deg = 40
steer_rate = 1.2
brake_torque = 24000
max_speed = 32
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
M += control('fine', 'Fine movements', 'press', 'M') + control('stow', 'Stow booms', 'press', 'P') + control('aloft', 'Go to bucket / cab', 'toggle', 'U') + control('aloft_too', 'Hands off the wheel up there', 'toggle', 'U') + control('face', 'Turn around in the bucket', 'axis', 'RMB + -mouse x', ('right', 'left')) + control('grab', 'Take / hang up what glows', 'press', 'LMB') + control('tool', 'Next tool', 'press', 'T') + control('bag', 'Fastener bag', 'press', 'Y') + control('use', 'Use tool', 'hold', 'G')
# In the bucket A and D turn the operator and W and S slide him along it, so they must not drive the truck. A filter's left is its two inputs added and its right the
# second taken from the first, both held within -1..1: adding the switch twice and taking it off once leaves the lever, or 0 when it is on.
def mix(name, a, b): return '[[filter]]\nname = "%s"\nthrottle = "%s"\nsteer = "%s"\n\n' % (name, a, b)
# Two switches share the key, and either one being on keeps the truck still: a script can only turn a switch off, so with a single one a
# press it refuses would hand him the wheel up there. With one on and one off, a press just swaps them.
M += mix('hands_off', 'aloft.value', 'aloft_too.value')
for n, lever in (('drive', 'throttle'), ('turn', 'steer')):
    M += mix(n + '_a', lever + '.value', 'hands_off.left') + mix(n + '_b', n + '_a.left', 'hands_off.left') + mix(n + '_c', n + '_b.left', 'hands_off.left')
M += mix('parked', 'handbrake.value', 'hands_off.left')

M += ''.join('[[recovery]]\nbody = "%s"\nside = "%s"\nat = %s\nthrough = [1.0, 0.0, 0.0]\n%s\n' % r for r in [
    ('chassis', 'front', '[0.55, 1.0, 5.24]', ''), ('chassis', 'front', '[-0.55, 1.0, 5.24]', ''),
    ('chassis', 'rear', '[0.55, 0.80, -5.75]', ''), ('chassis', 'rear', '[-0.55, 0.80, -5.75]', ''),
    ('tip', 'front', '[0.50, 2.84, -0.70]', 'drawn = false\nname = "material hook"\n')])
for kind, x, y, z, aim in [('', 1.22, 1.52, 4.98, '[0.0, -0.12, 1.0]'), ('tail', 1.36, 1.12, -5.60, '[0.0, -0.15, -1.0]'), ('backup', 1.16, 1.12, -5.60, '[0.0, -0.3, -1.0]')]:
    for s in (1, -1): M += '[[lamp]]\n%spart = "body"\nat = %s\naim = %s\n\n' % ('kind = "%s"\n' % kind if kind else '', vec((s * x, y, z)), aim)
REVS = (700, 1200, 1800, 2500)
M += '''[warning_light]
part = "body"
at = [0.62, 3.76, 2.35]

[[engine_voice]]
engine = "engine"
name = "diesel"
gain = 0.014
load_lift = 0.2
cylinders = 6
strokes = 4
ignition = "compression"
firing_order = [1, 5, 3, 6, 2, 4]
runners_m = [0.7, 0.6, 0.5, 0.5, 0.6, 0.7]
pipe_m = 1.9
muffler_m = 0.95
muffler_area = 7.0
stack_m = 1.6
packing_hz = 720
outlet_hz = 1000
knock = 0.2
block_modes_hz = [300, 520, 860, 1300, 1900]
valves = 0.2
turbo = 0.065
spool_s = 0.8
fan = 0.2
wander = 0.010
samples = [%s]
sample_gain = 0.55
sample_load_db = 3.0
start = { file = "lw_start.wav", gain = 0.5, fade_s = 0.4 }

[[jolt_voice]]
bodies = ["chassis"]
jolt_klonks = ["lw_thud_1.wav", "lw_thud_2.wav"]
jolt_gain = 0.35
jolt_from = 0.4
jolt_hard = 1.2
crash_from = 1.6
crash_hard = 3.5
crash_gain = 0.25
land_from = 0.6
land_hard = 2.0
land_rattle_s = 0.05

[[drive_voice]]
driveline_whine = 0.006
driveline_hiss = 0.038
driveline_hz = 725
driveline_speed = 8.0

[[pump_voice]]
pump = "pump"
whine = false

''' % ', '.join('{ file = "lw_diesel_%d.wav", rpm = %d }' % (r, r) for r in REVS)
HEAD = '''# Lineworks bucket truck. Written by src/build.py: change it there. +x left, +y up, +z forward, ground at y = 0.
name = "%s"

[scripts]
step = "bucket_truck.luau"
render = "bucket_truck_render.luau"

[model]
file = "bucket_truck.mesh"
rig = "bucket_truck_rig.toml"
frames = [{ body = "chassis" }, { body = "turret" }]
color = [0.91, 0.92, 0.91]
trim = [0.2, 0.22, 0.24]
lit = ["glow_", "mark_"]

'''
SEAT_ROW = '''[[seat]]
name = "operator"
body = "%s"
part = "cab_seat"
eye = %s
spring = { hz = 2.0, damping = 0.72, travel = 0.003 }
fov_deg = 82
chase_focus = { body = "chassis", at = [0.0, 3.0, -0.6] }
chase_set = "drive"
chase_speed_full = 20
chase_distance_scale = 2.0

'''
DRIVER = '''[[driver]]
seat = "operator"
clip = "Idle_11"
on = "cab_seat"
hands = [{ part = "cab_wheel", mark = "grip_l" }, { part = "cab_wheel", mark = "grip_r" }]
feet = [{}, {}]
[driver.rim]
wheel_ratio = 7.8
wheel_rate_deg = 430

'''
eye = (CAB[0], CAB[1] + EYE, CAB[2])
rider = '[[passenger_seat]]\nbody = "chassis"\nat = %s\n\n' % vec((-CAB[0], eye[1] - .72, CAB[2]))
open(os.path.join(OUT, 'bucket_truck.toml'), 'w').write(HEAD % 'Bucket Truck' + M + SEAT_ROW % ('operator', vec(eye)) + DRIVER + rider)
rig = ''.join('[[road_wheel]]\npart = "%s"\nwheel = %d\n\n' % (n, i) for i, n in enumerate(['wheel_fr', 'wheel_fl', 'wheel_rr', 'wheel_rl']))
open(os.path.join(OUT, 'bucket_truck_rig.toml'), 'w').write(rig + '[[pinned_ram]]\nbarrel = "lift_barrel"\nrod = "lift_rod"\nframe = 1\nup = "x"\n')
open(os.path.join(OUT, 'mod.toml'), 'w').write('format = 2\nid = "lineworks"\nname = "Lineworks - High Voltage"\nversion = 16\n\n[[item]]\nid = "lw_bucket_truck"\nfile = "bucket_truck.toml"\n')
# The script takes its figures from here, so the two cannot drift apart.
def lua(v): return 'vector.create(%s)' % ', '.join('%.5g' % x for x in v)
fig = ''.join('local %s = %s\n' % (n, lua(v)) for n, v in dict(TUR=TUR, PIV=PIV, ELB=ELB, LEV=LEV, CAB=CAB, ALOFT=ALOFT).items())
spots = 'local SPOTS = { %s }\n' % ', '.join(lua(v) for v in SPOTS)
fig += spots + 'local LOWER_RATE, UPPER_RATE, LEVEL_RATE, SLEW_RATE = %g, %g, %g, %g\nlocal REACH_RATE, POD_RATE, POD_TURN = %g, %g, %g\n' % tuple(R[n] for n in ('lower', 'upper', 'level', 'slew', 'reach', 'pod', 'pod_turn'))
src = open(os.path.join(HERE, 'bucket_truck.luau')).read(); assert src.count('--@FIGURES\n') == 1
open(os.path.join(OUT, 'bucket_truck.luau'), 'w').write(src.replace('--@FIGURES\n', fig))

# A soft diesel of our own, looped over whole engine cycles: six firings every two turns, rolled off above a few hundred hertz.
import wave
for rpm in REVS:
    cyc = 120 / rpm; n = round(48000 * cyc * round(2.0 / cyc)); N = round(2.0 / cyc); rng = np.random.default_rng(rpm)
    spec = np.zeros(n // 2 + 1, complex); f = np.arange(n // 2 + 1) * 48000 / n
    roll = 1 / (1 + (f / 190) ** 2) * (f / 45) ** 2 / (1 + (f / 45) ** 2)
    for h in range(1, 120):
        if h * N < len(spec): spec[h * N] = (1.0 if h % 6 == 0 else .22 if h % 3 == 0 else .10) * np.exp(1j * rng.uniform(0, 6.283))
    spec += (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * .035 * np.sqrt(N / 30)
    x = np.fft.irfft(spec * roll, n); x *= .085 / x.std(); x = np.tanh(x * 1.5) / 1.5
    with wave.open(os.path.join(OUT, 'lw_diesel_%d.wav' % rpm), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((x * 32767).astype('<i2').tobytes())
# A soft starter and two dull thuds: without them the game plays its own, far louder.
def save(name, x):
    with wave.open(os.path.join(OUT, name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((x * 32767).astype('<i2').tobytes())
def soften(x, hz):
    f = np.fft.rfftfreq(len(x), 1 / 48000); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 2), len(x))
rng = np.random.default_rng(1); t = np.arange(int(48000 * 1.3)) / 48000
turn = .55 + .45 * np.sin(2 * np.pi * 7.5 * t) ** 2                             # the engine's strokes loading the starter
x = soften((np.sin(2 * np.pi * (150 * t + 12 * t ** 2)) + .4 * np.sin(2 * np.pi * (300 * t + 24 * t ** 2)) + rng.normal(size=len(t)) * .8) * turn, 260)
x *= np.clip(t / .12, 0, 1) * np.clip((1.3 - t) / .45, 0, 1); save('lw_start.wav', x * .06 / x.std())
for i, hz in enumerate((62, 74), 1):
    t = np.arange(int(48000 * .35)) / 48000
    x = np.sin(2 * np.pi * hz * t) * np.exp(-t * 16) + soften(rng.normal(size=len(t)), 220) * np.exp(-t * 30) * .5
    save('lw_thud_%d.wav' % i, x * np.clip(t / .006, 0, 1) * np.clip((.35 - t) / .05, 0, 1) * .3 / abs(x).max())
src = open(os.path.join(HERE, 'bucket_truck_render.luau')).read(); assert src.count('--@FIGURES\n') == 1
open(os.path.join(OUT, 'bucket_truck_render.luau'), 'w').write(src.replace('--@FIGURES\n', fig))
import tomllib
T = tomllib.load(open(os.path.join(OUT, 'bucket_truck.toml'), 'rb'))
for r in T['ram']: assert .001 <= r.get('rate', 1) <= 10, r      # limits the game has refused the truck over
for q in T['body']: assert 5 <= q.get('mass', 5) <= 100000, q
print('built', tris, 'triangles,', len(parts), 'parts')
