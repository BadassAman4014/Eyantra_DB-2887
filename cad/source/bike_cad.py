"""Self-balancing delivery bike: parametric CAD (CadQuery).
Units mm. X = rearwards (front axle at x=0), Y = up (ground y=0), Z = lateral.
Dimensions are taken from delivery_bike.glb. FIX=True applies the fit corrections in CHANGES;
FIX=False reproduces the source geometry. Run:  python bike_cad.py
"""
import cadquery as cq, math, json, os, sys

SPOKE = [[x, y] for x, y in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spoke.json")))]
WB, AXLE_Y, HUB_Y = 220, 35, 142          # wheelbase, axle height, reaction-wheel axis height

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl(axis, c, d, lo, hi):
    """cylinder along axis from lo to hi; c = the other two coords in x,y,z order"""
    p = {"x": (lo, c[0], c[1]), "y": (c[0], lo, c[1]), "z": (c[0], c[1], lo)}[axis]
    v = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, hi-lo, cq.Vector(*p), cq.Vector(*v)))

def build(FIX=True):
    P = {}
    rod_xz = [(x, z) for x in (88, 176) for z in (-28, 28)]
    # ---- decks and standoffs
    for n, y in (("deck_bottom", 14), ("deck_middle", 44), ("deck_top", 83)):
        d = box(70, 182, y, y+3, -32, 32)
        if FIX:
            for x, z in rod_xz: d = d.cut(cyl("y", (x, z), 3.2, y, y+3))
        P[n] = d
    P["deck_top"] = P["deck_top"].cut(box(147.5, 172.5, 83, 86, -32, -14))
    for i, (x, z) in enumerate(rod_xz):
        for n, a, b in (("standoff_lower", 17, 44), ("standoff_upper", 47, 83)):
            r = cyl("y", (x, z), 6, a, b)
            if FIX: r = r.cut(cyl("y", (x, z), 2.5, a, b))
            P[f"{n}_{i+1}"] = r
    # ---- front column + steering arm
    col = box(62, 74, 14, 116, -20, 20).union(box(-14, 62, 93, 116, -10, 10))
    pocket = (-6.2, 17.2, 6.2) if FIX else (-12, 12, 6.5)
    col = col.cut(box(pocket[0], pocket[1], 93, 105, -pocket[2], pocket[2]))
    if FIX:
        for y in (14, 44, 83): col = col.cut(box(70, 74, y, y+3, -20, 20))       # deck grooves
        col = col.cut(cyl("x", (HUB_Y, 0), 86.5, 66, 74))                        # wheel-pin relief
        col = col.cut(cyl("z", (68, 13), 3.2, -20, 20))                          # balance-rod seat
        for x in (-8.25, 19.25):                                                 # servo-ear bosses
            col = col.union(box(x-2.25, x+2.25, 91.5, 93, -6, 6)).cut(cyl("y", (x, 0), 1.6, 91.5, 99))
    P["front_column_arm"] = col
    # ---- front fork
    fk = box(-7, 7, 71, 76, -13, 13)
    for a, b in ((7, 12), (-12, -7)):
        fk = fk.union(box(-5, 5, 29, 71, a, b))
    P["front_fork"] = fk.cut(cyl("z", (0, AXLE_Y), 5.4, -13, 13))
    # ---- wheels
    def rim(cx):
        r = cyl("z", (cx, AXLE_Y), 61, -4, 4).cut(cyl("z", (cx, AXLE_Y), 52, -4, 4))
        r = r.union(cyl("z", (cx, AXLE_Y), 14, -5, 5))
        sp = cq.Workplane("XY").polyline([(x*k_, y*k_) for x, y in SPOKE for k_ in [1 + 0.05*(1-16/math.hypot(x, y))]]).close().extrude(5).translate((0, 0, -2.5))
        for k in range(6):
            r = r.union(sp.rotate((0, 0, 0), (0, 0, 1), 60*k).translate((cx, AXLE_Y, 0)))
        return r.cut(cyl("z", (cx, AXLE_Y), 5.4, -5, 5))
    def tyre(cx): return cyl("z", (cx, AXLE_Y), 70, -5, 5).cut(cyl("z", (cx, AXLE_Y), 61, -5, 5))
    P["front_rim"], P["rear_rim"] = rim(0), rim(WB)
    P["front_tyre"], P["rear_tyre"] = tyre(0), tyre(WB)
    P["front_axle"] = cyl("z", (0, AXLE_Y), 5.2, -13, 13)
    P["rear_axle"] = cyl("z", (WB, AXLE_Y), 5.2, -11 if FIX else -6, 8)
    # ---- rear stays
    rs = box(178, 183, 14, 47, -11, 30)
    for a, b in ((-11, -6), (25, 30)):
        rs = rs.union(box(183, 228, 23, 44, a, b))
    rs = rs.cut(cyl("z", (WB, AXLE_Y), 6, -11, 30))
    if FIX:
        rs = rs.cut(cyl("x", (AXLE_Y, 15.5), 20.4, 178, 183))                    # TT-motor bore
        rs = rs.cut(cyl("y", (176, 28), 6.2, 14, 47))                            # standoff flute
        for n in ("deck_bottom", "deck_middle"):
            y = 14 if n == "deck_bottom" else 44
            P[n] = P[n].cut(box(178, 182, y, y+3, -11, 30))
        P["deck_middle"] = P["deck_middle"].cut(cyl("x", (AXLE_Y, 15.5), 20.4, 159.8, 178))
    P["rear_stays"] = rs
    # ---- reaction-wheel mount, wheel, ballast
    mm = box(85, 105, 86, 90, -18, 18).union(box(86, 100, 90, 120, -13, 13)).union(cyl("x", (HUB_Y, 0), 54, 86, 100))
    mm = mm.cut(cyl("x", (HUB_Y, 0), 6, 85, 105))
    if FIX:
        ring = cyl("x", (HUB_Y, 0), 84, 86, 88.2).cut(cyl("x", (HUB_Y, 0), 62, 86, 88.2))
        mm = mm.cut(ring)
        for x in (89, 101):
            for z in (-15.5, 15.5):
                mm = mm.cut(cyl("y", (x, z), 2.5, 86, 90))
                P["deck_top"] = P["deck_top"].cut(cyl("y", (x, z), 3.2, 83, 86)).cut(
                    cq.Workplane().add(cq.Solid.makeCone(3.1, 1.6, 1.6, cq.Vector(x, 83, z), cq.Vector(0, 1, 0))))
    P["motor_mount"] = mm
    w = cyl("x", (HUB_Y, 0), 86, 76, 84)
    window = cyl("x", (HUB_Y, 0), 60, 76, 84).cut(cyl("x", (HUB_Y, 0), 16, 76, 84))
    for a in range(0, 360, 45):
        spoke = box(76, 84, HUB_Y, HUB_Y+31, -2, 2).rotate((0, HUB_Y, 0), (1, HUB_Y, 0), a)
        window = window.cut(spoke)
    w = w.cut(window).cut(cyl("x", (HUB_Y, 0), 5, 76, 84))
    for k in range(16):
        a = math.radians(22.5*k); y, z = HUB_Y+36.5*math.cos(a), 36.5*math.sin(a)
        w = w.cut(cyl("x", (y, z), 6.2, 76, 84))
        P[f"wheel_pin_{k+1}"] = cyl("x", (y, z), 6, 67, 87)
        if k % 2 == 0:
            nut = cq.Workplane("YZ").polygon(6, 11.5).extrude(5).rotate((0, 0, 0), (1, 0, 0), 30)
            P[f"wheel_nut_{k//2+1}"] = nut.translate((71, y, z)).cut(cyl("x", (y, z), 6, 71, 76))
    P["reaction_wheel"] = w
    P["motor_shaft"] = cyl("x", (HUB_Y, 0), 5, 74, 100)
    # ---- dispenser: bracket, sweeper, guide, slide, cartridge, cubes
    br = (box(110, 133, 86, 91, -10, 10).union(box(128, 133, 86, 136, -10, 10))
          .union(box(128, 147.35 if FIX else 148, 133, 136, -10, 10)))
    br = br.cut(box(128, 133, 91, 133, -6.2, 6.2))
    if FIX:
        collar = box(145.5, 174.5, 133, 141, -14.5, 14.5).cut(box(147.35, 172.65, 133, 141, -12.65, 12.65))
        br = br.union(collar)
        for x in (115, 123):
            br = br.cut(cyl("y", (x, 0), 3.2, 86, 91))
            P["deck_top"] = P["deck_top"].cut(cyl("y", (x, 0), 2.5, 83, 86))
    P["servo_bracket"] = br
    arm = cyl("y", (141, 0), 8, 87, 106).union(box(139, 143, 87, 103, 3.4, 30))
    P["sweeper_arm"] = arm.cut(cyl("y", (141, 0), 4.8, 103 if FIX else 106, 106)) if FIX else arm
    P["cube_guide"] = box(172, 174, 86, 104, -13, 13)
    t = math.radians(33)
    def slide_solid(h0, h1, x0, x1, ext=0):
        # inclined prism: h = height above the outer floor face, measured normal to the floor
        a = (-12.91, 84.32)
        u = (-math.cos(t), -math.sin(t)); n = (-math.sin(t), math.cos(t))      # (z, y)
        pts = [(a[0]+u[0]*s+n[0]*h, a[1]+u[1]*s+n[1]*h) for s, h in ((-ext, h0), (62+ext, h0), (62+ext, h1), (-ext, h1))]
        return cq.Workplane("YZ").polyline([(y, z) for z, y in pts]).close().extrude(x1-x0).translate((x0, 0, 0))
    slide = slide_solid(0, 11, 147.5, 172.5).cut(slide_solid(2, 12, 149.2, 170.8, 1))
    P["delivery_slide"] = slide
    if FIX: P["deck_top"] = P["deck_top"].cut(slide)
    P["cartridge"] = box(147.5, 172.5, 109, 193, -12.5, 12.5).cut(box(149.5, 170.5, 109, 193, -10.5, 10.5))
    for i in range(4):
        P[f"cube_{i+1}"] = box(150, 170, 86+20*i + (3 if i else 0), 106+20*i + (3 if i else 0), -10, 10)
    if not FIX:
        for i in range(1, 4): P[f"cube_{i+1}"] = box(150, 170, 89+20*i, 109+20*i, -10, 10)
    # ---- sensors, balance stop
    P["sensor_bracket"] = box(46, 62, 15.6, 18, -8, 8)
    P["balance_stop_rod"] = cyl("z", (68, 13), 3, -60, 60)
    P["line_sensor_pcb"] = box(42, 58, 14, 15.6, -30, 30)
    for i, z in enumerate((-24, -12, 0, 12, 24)):
        P[f"line_sensor_{i+1}"] = box(46.5, 53.5, 10, 14, z-2.5, z+2.5)
    # ---- bought-out parts (envelope models)
    s = box(-6, 17, 80, 104.5, -6, 6).union(box(-10.5, 21.5, 89, 91.5, -6, 6)).union(cyl("y", (0, 0), 11, 78, 80))
    if FIX:
        for x in (-8.25, 19.25): s = s.cut(cyl("y", (x, 0), 2.2, 89, 91.5))
    P["steering_servo"] = s
    P["steering_horn"] = box(-4, 4, 76, 78, -11, 11).cut(cyl("y", (0, 0), 6, 76, 78))
    P["steering_shaft"] = cyl("y", (0, 0), 6, 76, 80).cut(box(-6, 6, 78, 80, -6, 6)) if FIX else cyl("y", (0, 0), 6, 76, 80)
    if FIX: P["steering_servo"] = P["steering_servo"].cut(P["steering_shaft"])
    d = box(123.5, 146.5, 110, 133, -6, 6).union(cyl("y", (141, 0), 11, 108, 110))
    if not FIX: d = d.union(box(119, 151, 130.5, 133, -6, 6))
    P["dispense_servo"] = d
    P["servo_shaft"] = cyl("y", (141, 0), 4.8, 103 if FIX else 106, 108)
    m = cyl("x", (HUB_Y, 0), 45, 100, 123)
    P["reaction_motor"] = m.cut(P["motor_shaft"])
    P["tt_motor"] = cyl("x", (AXLE_Y, 15.5), 20, 160, 192)
    if FIX: P["tt_motor"] = P["tt_motor"].intersect(box(160, 192, 25, 45, 6, 25))     # can flats
    P["tt_gearbox"] = box(192, 230, 24, 46, 6, 25).cut(cyl("z", (WB, AXLE_Y), 5.2, 6, 8))
    P["battery"] = box(78, 142, 17, 42, -21, 13)
    P["driver_board"] = box(150, 178, 17, 19, -22, 22)
    P["imu_board"] = box(60.4, 62, 55, 73, -10.5, 10.5)
    eb = box(80, 174, 55, 57, -27, 27)
    for i, (x, z) in enumerate([(x, z) for x in (84, 170) for z in (-23, 23)]):
        P[f"pcb_spacer_{i+1}"] = cyl("y", (x, z), 4, 47, 55)
    for x0, x1, h, z0, z1 in ((108, 122, 1.5, -7, 7), (142, 167, 3, -9, 9), (78, 86, 3, -4, 4),
                              (92, 166, 9, -24.5, -22), (92, 166, 9, -19.5, -17), (92, 166, 9, 17.5, 20), (92, 166, 9, 22.5, 25)):
        eb = eb.union(box(x0, x1, 57, 57+h, z0, z1))
    P["controller_board"] = eb.union(cyl("y", (95, -9), 8, 57, 66))
    return P

CHANGES = [
 "Front column: 8 mm circular relief (dia 86.5) behind the reaction wheel. Source: wheel pins passed through the column.",
 "Motor mount: 2.2 mm ring relief (dia 62-84) on the wheel face, so pin ends clear it.",
 "Front column: servo pocket moved/resized to the servo body (x -6.2..17.2), plus 2 ear bosses with 1.6 pilots.",
 "Front column: three 4 x 3 grooves for the decks and a dia 3.2 seat for the balance rod (source parts overlapped).",
 "Rear stays: dia 20.4 bore for the TT motor and a standoff flute. Bottom and middle decks notched to suit.",
 "Dispense servo: both mounting ears removed (they hit the motor and the cartridge). Body sits in the bracket slot; glue it.",
 "Servo bracket: square collar added to hold the cartridge (source had only 0.5 mm of contact).",
 "Sweeper arm: blind bore for the servo shaft. Rear axle lengthened to reach both stays.",
 "Added fastener holes: decks/standoffs (M3), motor mount (M3 countersunk from below), servo bracket (M3).",
]

def clashes(P, tol=1.0):
    names = list(P); S = {n: P[n].val() for n in names}; B = {n: S[n].BoundingBox() for n in names}; out = []
    for i, a in enumerate(names):
        for b in names[i+1:]:
            A, C = B[a], B[b]
            if A.xmax <= C.xmin or C.xmax <= A.xmin or A.ymax <= C.ymin or C.ymax <= A.ymin or A.zmax <= C.zmin or C.zmax <= A.zmin:
                continue
            v = sum(s.Volume() for s in P[a].intersect(P[b]).solids().vals())
            if v > tol: out.append((a, b, round(v, 1)))
    return out

if __name__ == "__main__":
    for flag in (False, True):
        P = build(flag)
        bad = [n for n in P if len(P[n].solids().vals()) != 1 or not P[n].val().isValid()]
        print("FIX", flag, "parts", len(P), "non-single/invalid:", bad)
        for c in sorted(clashes(P), key=lambda c: -c[2]): print("   ", c)
