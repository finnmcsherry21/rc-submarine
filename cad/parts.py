"""Native SolidCraft part definitions for the ROV submarine (every solid is a feature in the .sc timeline).
Vessel frame: X forward, Y port, Z up, origin on the pressure tube axis at mid length. mm.
Parts are modelled in vessel position, so an assembly insert is the identity (or a 180 deg turn)."""
import math
R_TUBE = 88.9/2; EPDM = 1.0; R_IN = R_TUBE+EPDM; R_OUT = R_IN+6.0
RX = 103.0; RW = 18.0           # clamp ring station and width
Y_AX = 102.9                    # thruster axis |y|
C3, C4 = 3.4, 4.5               # screw clearance
I3, I4, I2 = 4.0, 5.8, 3.0      # INCLY insert holes (owned kit)
H3, H4 = 6.5, 8.0               # head pockets

class Part:
    def __init__(s, name, color, desc=''):
        s.name, s.color, s.desc, s.steps, s.first = name, color, desc, [], True
        s.print_rot = None; s.kind = 'printed'
    def _op(s, op):
        if s.first:
            s.first = False; return {'operation': 'new', 'body_name': s.name}
        return {'operation': op, 'targets': [s.name]}
    def box(s, a, b, op='join'):
        lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]
        s.steps.append(('solid.box', dict(corner=lo, length=hi[0]-lo[0], width=hi[1]-lo[1], height=hi[2]-lo[2], **s._op(op)))); return s
    def cyl(s, d, h, base, axis='Z', op='join'):
        s.steps.append(('solid.cylinder', dict(diameter=d, height=h, base=list(base), axis=axis, **s._op(op)))); return s
    def poly(s, origin, xd, yd, pts, h, op='join'):
        s.steps += [('sketch.create', {'plane': {'origin': list(origin), 'x_dir': list(xd), 'y_dir': list(yd)}}),
                    ('sketch.line', {'points': [list(p) for p in pts], 'closed': True}), ('sketch.finish', {}),
                    ('solid.extrude', dict(distance=h, **s._op(op)))]; return s
    def loft(s, rects, op='join'):
        names = []
        for i, (o, pts) in enumerate(rects):
            n = 'L%d_%d' % (len(s.steps), i); names.append(n)
            s.steps += [('sketch.create', {'plane': {'origin': list(o), 'x_dir': [1, 0, 0], 'y_dir': [0, 1, 0]}, 'name': n}),
                        ('sketch.line', {'points': [list(p) for p in pts], 'closed': True}), ('sketch.finish', {})]
        s.steps.append(('solid.loft', dict(sections=[{'sketch': n} for n in names], **s._op(op)))); return s
    def cut(s, *a, **k): return s.box(*a, op='cut', **k)
    def hole(s, d, h, base, axis='Z'): return s.cyl(d, h, base, axis, 'cut')
    def chamfer(s, pts, d=0.6):
        s.steps.append(('solid.chamfer', {'edges': [list(p) for p in pts], 'distance': d, 'body': s.name})); return s

def rect(x, y): return [(-x, -y), (x, -y), (x, y), (-x, y)]

def ring(upper):
    s = 1 if upper else -1; x0 = -RW/2
    p = Part('CLAMP_RING_UPPER' if upper else 'CLAMP_RING_LOWER', '#f2b705', 'Half clamp, printed with the tube axis vertical')
    p.cyl(2*R_OUT, RW, (x0, 0, 0), 'X')
    p.box((x0, -50, 0), (-x0, 50, 9*s)); p.box((x0, -56, 0), (-x0, 56, 9*s))   # ears, full width so nothing overhangs
    for y in (1, -1): p.box((x0, y*36, 21*s), (-x0, y*48, 39*s))         # side-plate pads
    yb = 26 if upper else 30; zb = 52 if upper else 56
    p.box((x0, -yb, 36*s), (-x0, yb, zb*s))                              # deck / keel boss
    p.cyl(2*R_IN, RW+2, (x0-1, 0, 0), 'X', 'cut')
    p.box((x0-1, -70, -1*s), (-x0+1, 70, -80*s), 'cut'); p.box((x0-1, -70, 1*s), (-x0+1, 70, -2*s), 'cut')
    for y in (51, -51):
        if upper: p.hole(C4, 12, (0, y, 0)); p.hole(H4+.4, 12, (0, y, 9))
        else: p.hole(I4, 12, (0, y, -10.5))
    for y in (1, -1): p.hole(I4, 8, (0, y*41 if y > 0 else -49, 31*s), 'Y')  # M4x6 insert, 7 deep
    ys = 18 if upper else 22
    for y in (ys, -ys): p.hole(I3, 9.5, (0, y, zb-8.5 if upper else -zb-1))       # M3x6 insert, 7 deep
    return p

def ring_pad(upper):
    s = 1 if upper else -1; x0 = -RW/2
    p = Part('EPDM_PAD_UPPER' if upper else 'EPDM_PAD_LOWER', '#222222', '1 mm EPDM strip'); p.kind = 'cut'
    p.cyl(2*R_IN, RW, (x0, 0, 0), 'X'); p.cyl(2*R_TUBE, RW+2, (x0-1, 0, 0), 'X', 'cut')
    p.box((x0-1, -70, 1*s), (-x0+1, 70, -80*s), 'cut'); return p

def side_plate():
    p = Part('SIDE_PLATE', '#f2b705', 'Both sides identical, printed inner face down')
    half = [(-120, -39), (-82, -39), (-67, -24), (67, -24), (82, -39), (120, -39)]
    pts = half + [(-x, -z) for x, z in half]
    p.poly((0, 48, 0), (0, 0, 1), (1, 0, 0), [(z, x) for x, z in pts], 8)     # +Y normal
    p.box((-92, 55, -20), (-52, 62, 20)); p.box((-3, 55, -23), (33, 62, 23))   # thruster pads
    for x in (1, -1):
        p.cut((x*93, 47, -20.5), (x*113, 57, 20.5)); p.cut((x*112, 47, -5.5), (x*121, 57, 5.5))
        for z in (31, -31): p.hole(C4, 10, (x*RX, 47, z), 'Y')
    p.cut((-42, 47, -13), (-12, 57, 13)); p.cut((44, 47, -13), (82, 57, 13))
    for x, z in ((-57, 7.5), (-57, -7.5), (-87, 7.5), (-87, -7.5), (7.5, 15), (7.5, -15), (22.5, 15), (22.5, -15)):
        p.hole(C3, 16, (x, 47, z), 'Y'); p.hole(H3, 3.8, (x, 47, z), 'Y')     # head pocket 2.8 deep
    p.chamfer([(0, 48, -24), (0, 48, 24), (101, 48, -39), (101, 48, 39), (-101, 48, -39), (-101, 48, 39)])
    return p

def deck_casing():
    p = Part('DECK_CASING', '#f2b705', 'Holds foam. Printed upside down, no supports')
    w = 1.8; k = w*math.sqrt(2)
    p.loft([((0, 0, 52), rect(118, 44)), ((0, 0, 78), rect(92, 18))])
    # inner cavity: offset 45 deg faces by the wall, 1.8 roof
    zt = 78-w; p.loft([((0, 0, 51), rect(118+1-k, 44+1-k)), ((0, 0, zt), rect(118-(zt-52)-k, 44-(zt-52)-k))], 'cut')
    cols = [(x, y) for x in (RX, -RX) for y in (18, -18)]
    for x, y in cols:                       # boss columns, trimmed by the sloping wall below
        p.cyl(12, 26, (x, y, 52))
    p.loft([((0, 0, 52), rect(118, 44)), ((0, 0, 78), rect(92, 18))], 'intersect')
    for x, y in cols:
        p.hole(C3, 40, (x, y, 51)); p.hole(H3, 40, (x, y, 56))
    for x in (-80, -50): p.cyl(9, 11, (x, 0, 66)); p.hole(I3, 14, (x, 0, 68))  # tether clamp inserts (M3x8), through
    for x in (-5, 38): p.cyl(9, 4.5, (x, 0, 73.5)); p.hole(C3, 10, (x, 0, 70))   # sail screws from below
    for x in (-60, -20, 20, 60):
        for y in (1, -1): p.hole(5, 30, (x, y*31 if y > 0 else -51, 65), 'Y')   # flood and vent
    for x in (-88, -30, 15, 70): p.hole(5, 10, (x, 11, 70))
    return p

def foam_deck():
    p = Part('FOAM_DECK', '#7fc4e8', 'XPS, cut and sanded'); p.kind = 'cut'
    g = 2.6+0.8; p.loft([((0, 0, 52.2), rect(118-g-0.2, 44-g-0.2)), ((0, 0, 75.6), rect(92-g+2.4, 18-g+2.4))])
    for x in (RX, -RX): p.cut((x-9, -27, 50), (x+9 if x > 0 else x-20, 27, 80)); p.cut((x-9 if x > 0 else x-20, -27, 50), (x+20 if x > 0 else x+9, 27, 80))
    for x in (-80, -50): p.hole(11, 40, (x, 0, 50))
    for x in (-5, 38): p.hole(11, 40, (x, 0, 50))
    return p

SADDLE_FRONT = 92.5             # cut shorter to trim net buoyancy and pitch, see analysis/hydrostatics.py
def foam_saddle():
    p = Part('FOAM_SADDLE', '#7fc4e8', 'XPS, sits on the tube between the rings'); p.kind = 'cut'
    p.box((-92.5, -44, 14), (SADDLE_FRONT, 44, 51.8)); p.cyl(2*(R_TUBE+0.8), 200, (-100, 0, 0), 'X', 'cut')
    return p

def teardrop(x0, x1, w, n=26, off=0.0):
    L = x1-x0; up = []
    for i in range(n+1):
        t = 0.5*(1-math.cos(math.pi*i/n)); y = w/0.2*0.5*(0.2969*math.sqrt(t)-0.1260*t-0.3516*t*t+0.2843*t**3-0.1036*t**4)
        up.append((x1-L*t, y*2))
    pts = up + [(x, -y) for x, y in up[-2:0:-1]]
    if off:                                     # inward offset
        out = []; m = len(pts)
        for i, (x, y) in enumerate(pts):
            a, b = pts[i-1], pts[(i+1) % m]; dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy)
            q = (x-dy/l*off, y+dx/l*off); out.append(q)
        # drop points where the thin tail folds over
        pts = [q for q in out if x0+L*0.13 < q[0]]
    return pts

def sail():
    p = Part('SAIL', '#f2b705', 'Foam filled, printed roof down')
    O = (0, 0, 78); X, Y = (1, 0, 0), (0, 1, 0)
    p.poly(O, X, Y, teardrop(-22, 58, 24), 34)
    p.poly((0, 0, 77), X, Y, teardrop(-22, 58, 24, off=1.8), 33.2, 'cut')
    for x in (-5, 38): p.cyl(9, 33, (x, 0, 78)); p.hole(I3, 9, (x, 0, 77))      # M3x6 insert, 7 deep
    for x in (12, 26): p.hole(5, 40, (x, -20, 84), 'Y')
    p.hole(5, 10, (18, 0, 105))
    return p

def tether_clamp(cap):
    p = Part('TETHER_CLAMP_CAP' if cap else 'TETHER_CLAMP_BASE', '#d9480f', 'Two pass capstan clamp, 4.0 mm Cat6')
    z0, z1 = (86.4, 93) if cap else (78, 85.6)
    p.box((-86, -21, z0), (-44, 21, z1))
    for y in (16, -16): p.cyl(4.0, 60, (-95, y, 86), 'X', 'cut')
    for x in (-80, -50):
        p.hole(C3, 30, (x, 0, 70))
        if cap: p.hole(H3, 10, (x, 0, 90))
    if not cap: p.chamfer([(-65, -21, 78), (-65, 21, 78)], 0.6)
    return p

def keel_tray():
    p = Part('KEEL_TRAY', '#f2b705', 'Ballast slides fore and aft for trim. Printed as shown')
    p.box((-114, -30, -71), (114, 30, -56)); p.cut((-93, -27.3, -68.3), (93, 27.3, -50))
    for x in (RX, -RX):
        for y in (22, -22): p.hole(C3, 20, (x, y, -72)); p.hole(H3, 10, (x, y, -72))   # head seat z=-62
    for x in (-80, -40, 0, 40, 80):
        for y in (-18, 18): p.cut((x-1.75, y-4, -72), (x+1.75, y+4, -66))        # drain and zip-tie slots
    for x in (-60, -20, 20, 60): p.hole(6, 10, (x, 0, -73))
    p.chamfer([(0, -30, -71), (0, 30, -71), (114, 0, -71), (-114, 0, -71)], 0.8)
    return p

ZD = 1.5
def sled_deck():
    p = Part('SLED_DECK', '#e9ecef', 'Board posts are part of the deck. Printed bottom face down')
    p.box((-96.6, -37.2, -ZD), (100, 37.2, ZD))
    pi = [(x, y) for x in (-88.5, -30.5) for y in (7.5, 30.5)]; esp = [(x, y) for x in (-88.7, -41.3) for y in (-30.9, -7.1)]
    lm = [(-15.2, 27), (15.2, 11)]; br = [(x, y) for x in (30, 77) for y in (33, -33)]
    for x, y in pi: p.cyl(6, 3.0, (x, y, ZD))
    for x, y in esp: p.cyl(5, 9.4, (x, y, ZD))
    for x, y in lm: p.cyl(7, 5, (x, y, ZD))
    for x, y in br: p.box((x-5, y-3.6 if y > 0 else y-3.4, ZD), (x+5, y+3.4 if y > 0 else y+3.6, ZD+3.1))
    p.cut((22.5, -29, -10), (92.5, 29, 10))                                    # battery window
    p.cut((-26, -12, -5), (-11, 8, 5))                                         # main cable slot (signals, BAT-, leak probe)
    p.cut((-15.5, -31, -5), (-5.5, -19.5, 5))                                  # fused feed to the POS bus
    for x, y in ((-34.4, -31), (-18, -31)): p.cyl(6, 3, (x, y, ZD)); p.hole(I2, 5.7, (x, y, -0.7))   # GY-521
    for x in (-70, -35):
        for y in (-21.5, 19.0): p.cut((x-2, y, -5), (x+2, y+2.5, 5))           # ESC strap slots
    for x, y in pi: p.hole(I2, 5, (x, y, -0.3))                                 # M2x4 insert, blind
    for x, y in esp: p.hole(I2, 7, (x, y, 4.9))
    for x, y in lm: p.hole(I3, 10, (x, y, -2))                                 # M3x4 insert, through
    for x, y in br: p.hole(I3, 10, (x, y, -2))
    for y in (33, -33): p.hole(C3, 10, (-93.8, y, -5))                         # to bulkhead
    for x in (19.5, 96.25):
        for y in (31, -31): p.hole(C3, 10, (x, y, -5))                         # to cradle
    return p

def bulkhead():
    p = Part('SLED_BULKHEAD', '#e9ecef', 'Bolts to the aft flange, carries the sled')
    p.cyl(74.6, 4, (-100.6, 0, 0), 'X')
    for y in (1, -1): p.box((-97, y*28, -8.5), (-88.5, y*37.3, -ZD))
    p.steps.append(('solid.cylinder', dict(diameter=74.6, height=30, base=[-110, 0, 0], axis='X', operation='intersect', targets=[p.name])))
    p.cyl(55, 8, (-103, 0, 0), 'X', 'cut')
    p.cut((-96.6, -40, -ZD), (-80, 40, 12))
    for y, z in ((0, 34.3), (0, -34.3)): p.hole(C3, 10, (-103, y, z), 'X')
    for y in (33, -33): p.hole(I3, 5.5, (-93.8, y, -7.0))
    return p

def cradle():
    p = Part('BATTERY_CRADLE', '#e9ecef', 'Printed floor down. Check pack size first')
    p.box((15.5, -36.5, -24), (100, 36.5, -ZD))
    p.steps.append(('solid.cylinder', dict(diameter=74.6, height=100, base=[10, 0, 0], axis='X', operation='intersect', targets=[p.name])))
    p.cut((23.2, -50, -22.2), (92.6, 50, 5))
    for x in (19.5, 96.25):
        for y in (31, -31): p.hole(I3, 6, (x, y, -6.5))
    for y in (20, -20): p.hole(I3, 6, (95, y, -14), 'X')                       # camera mast inserts, 5 deep
    for y in (-12, 12): p.cut((40, y-2, -25), (76, y+2, -20))                  # strap and weight relief
    return p

def eth_bridge():
    p = Part('ETHERNET_BRIDGE', '#e9ecef', 'Carries the W5500 above the pack, printed plate down')
    p.box((24, -31.8, 17), (83, 31.8, 19.4))
    for y in (1, -1):
        p.box((24, y*29.4, ZD), (83, y*31.8, 18)); p.cut((23, y*29.3, 1), (35.6, y*31.9, 4.8)); p.cut((71.4, y*29.3, 1), (84, y*31.9, 4.8))
        for x in (30, 77): p.box((x-5, y*29.4, 4.6), (x+5, y*36.4, 7.4))
    for y in (11.55, -11.55): p.hole(2.7, 10, (30.4, y, 15))
    for x in (30, 77):
        for y in (33, -33): p.hole(C3, 8, (x, y, 0)); p.hole(H3, 20, (x, y, 7.4))
    p.cut((40, -24, 15), (70, 24, 21)) ; p.box((39, -3, 17), (71, 3, 19.4))
    for y in (1, -1): p.cut((42, y*28, 5), (65, y*33, 13))
    return p

def w5500_shim():
    p = Part('W5500_SHIM', '#e9ecef', '2 mm frame, lifts the solder side off the bridge. Printed flat')
    p.box((26.9, -14.2, 19.4), (83, 14.2, 21.4)); p.cut((35, -11.8, 19), (75, 11.8, 22)); p.cut((74, 2.4, 19), (82, 13, 22))
    for y in (11.55, -11.55): p.hole(2.7, 4, (30.4, y, 18.5))
    return p

def camera_mast():
    p = Part('CAMERA_MAST', '#e9ecef', 'Printed flat, posts up')
    p.box((100, -25, -19), (103, 25, 12))
    cs = [(y, z) for y in (-10.5, 10.5) for z in (-12.4, 0.1)]
    for y, z in cs: p.cyl(5, 18.9, (103, y, z), 'X')
    for y, z in cs: p.hole(I2, 8, (116, y, z), 'X')
    for y in (20, -20): p.hole(C3, 6, (99, y, -14), 'X')
    p.cut((99, -6, -9), (104, 6, 20))
    return p

def coupon():
    p = Part('FIT_COUPON', '#adb5bd', 'Insert, clearance and tether channel gauge')
    p.box((0, 0, 0), (96, 30, 9))
    for i, d in enumerate((3.9, 4.0, 4.1, 4.2)): p.hole(d, 8, (8+i*11, 8, 2))
    for i, d in enumerate((5.7, 5.8, 5.9, 6.0)): p.hole(d, 8, (52+i*12, 9, 2))
    for i, d in enumerate((2.9, 3.0, 3.1)): p.hole(d, 8, (8+i*9, 21, 2))
    for i, d in enumerate((3.3, 3.4, 3.5)): p.hole(d, 12, (36+i*9, 21, -1))
    for i, d in enumerate((3.8, 4.0, 4.2)): p.cyl(d, 40, (66+i*10, 14+3, 9), 'Y', 'cut')
    p.chamfer([(48, 0, 0), (48, 30, 0)], 0.5)
    return p

def tail(): return []
def all_parts():
    return [ring(True), ring(False), ring_pad(True), ring_pad(False), side_plate(), deck_casing(), foam_deck(), foam_saddle(), sail(),
            tether_clamp(False), tether_clamp(True), keel_tray(), sled_deck(),  bulkhead(), cradle(), eth_bridge(), w5500_shim(), camera_mast(), coupon()]
