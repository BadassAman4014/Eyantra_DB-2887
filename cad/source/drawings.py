"""Generate drawing sheets (PDF), STEP, STL and DXF from bike_cad.py."""
import math, os, sys, csv
import cadquery as cq
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from bike_cad import build, CHANGES, box

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
P = build(True)

def unit(v):
    l = math.sqrt(sum(a*a for a in v)); return tuple(a/l for a in v)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
VIEWS = {"front": ((0, 0, 1), (1, 0, 0)), "top": ((0, 1, 0), (1, 0, 0)), "right": ((1, 0, 0), (0, 0, -1)),
         "iso": (unit((1, .8, -1)), unit((-1, 0, -1)))}
def proj(view, p):
    N, X = VIEWS[view]; Y = cross(N, X)
    return (sum(a*b for a, b in zip(p, X)), sum(a*b for a, b in zip(p, Y)))

def hlr(shape, view):
    N, X = VIEWS[view]
    algo = HLRBRep_Algo(); algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*N), gp_Dir(*X))))
    algo.Update(); algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    def lines(*comps):
        out = []
        for c in comps:
            if c is None or c.IsNull(): continue
            BRepLib.BuildCurves3d_s(c)
            for e in cq.Shape.cast(c).Edges():
                n = 1 if e.geomType() == "LINE" else 48
                out.append([(q.x, q.y) for q in (e.positionAt(i/n) for i in range(n+1))])
        return out
    return lines(h.VCompound(), h.OutLineVCompound()), lines(h.HCompound(), h.OutLineHCompound())

c = canvas.Canvas(os.path.join(OUT, "drawings.pdf"), pagesize=landscape(A3))
def line(a, b, w=.18): c.setLineWidth(w*mm); c.line(a[0]*mm, a[1]*mm, b[0]*mm, b[1]*mm)
def text(x, y, s, size=8, align="l", bold=False, ang=0):
    c.saveState(); c.translate(x*mm, y*mm); c.rotate(ang); c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](0, 0, s); c.restoreState()
def arrow(tip, frm):
    a = math.atan2(tip[1]-frm[1], tip[0]-frm[0]); p = c.beginPath(); p.moveTo(tip[0]*mm, tip[1]*mm)
    for d in (.3, -.3):
        p.lineTo((tip[0]-2.4*math.cos(a+d*.7))*mm, (tip[1]-2.4*math.sin(a+d*.7))*mm)
    p.close(); c.drawPath(p, fill=1, stroke=0)

def draw_lines(vis, hid, place, hidden=True):
    for group, w, dash in ((hid if hidden else [], .13, [1.6*mm, .9*mm]), (vis, .35, [])):
        c.setDash(dash); c.setLineWidth(w*mm)
        for pl in group:
            p = c.beginPath(); p.moveTo(*(v*mm for v in place(pl[0])))
            for q in pl[1:]: p.lineTo(*(v*mm for v in place(q)))
            c.drawPath(p)
    c.setDash([])

def frame(no, total, title, part, qty, mat, scale):
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(.5*mm); c.rect(10*mm, 10*mm, 400*mm, 277*mm)
    c.rect(255*mm, 10*mm, 155*mm, 40*mm)
    for y in (22, 36): line((255, y), (410, y), .25)
    for x in (300, 345, 378): line((x, 10), (x, 22), .25)
    text(258, 43, title, 13, bold=True); text(258, 38.5, "Self-balancing delivery bike", 8)
    text(258, 31, "Material: " + mat, 8.5); text(258, 25, "Units mm  |  General tolerance +/-0.2  |  Third-angle projection", 8)
    for x, k, v in ((257, "PART NO.", part), (302, "QTY", str(qty)), (347, "SCALE", scale), (380, "SHEET", f"{no}/{total}")):
        text(x, 18.5, k, 6); text(x, 13, v, 10, bold=True)

# ---------------- dimensions ----------------
def H(v, a, b, off, t=None): return ("h", v, a, b, off, t)
def Vd(v, a, b, off, t=None): return ("v", v, a, b, off, t)
def AL(v, a, b, off, t=None): return ("a", v, a, b, off, t)
def NOTE(v, p, t, dx, dy): return ("n", v, p, (dx, dy), 0, t)

def draw_dim(d, places, extents):
    kind, v, a, b, off, label = d
    place = places[v]; A = place(proj(v, a))
    if kind == "n":
        E = (A[0]+b[0], A[1]+b[1]); line(A, E); arrow(A, E)
        s = 1 if b[0] >= 0 else -1; line(E, (E[0]+3*s, E[1]))
        for i, row in enumerate(label.split("\n")):
            text(E[0]+4*s, E[1]-1-i*3.6, row, 8, "l" if s > 0 else "r")
        return
    B = place(proj(v, b)); (x0, y0), (x1, y1) = extents[v]
    true = math.dist(proj(v, a), proj(v, b))
    if kind == "h":
        y = (y1+off) if off > 0 else (y0+off); p, q = (A[0], y), (B[0], y); true = abs(proj(v, a)[0]-proj(v, b)[0])
    elif kind == "v":
        x = (x1+off) if off > 0 else (x0+off); p, q = (x, A[1]), (x, B[1]); true = abs(proj(v, a)[1]-proj(v, b)[1])
    else:
        dx, dy = B[0]-A[0], B[1]-A[1]; l = math.hypot(dx, dy); n = (-dy/l*off, dx/l*off)
        p, q = (A[0]+n[0], A[1]+n[1]), (B[0]+n[0], B[1]+n[1])
    for s, e in ((A, p), (B, q)):
        if math.dist(s, e) > 1.5:
            u = ((e[0]-s[0])/math.dist(s, e), (e[1]-s[1])/math.dist(s, e))
            line((s[0]+u[0], s[1]+u[1]), (e[0]+u[0]*1.5, e[1]+u[1]*1.5), .13)
    line(p, q, .13)
    label = label or f"{round(true, 2):g}"
    L = math.dist(p, q); ang = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
    if ang > 90 or ang <= -90: ang += 180
    m = ((p[0]+q[0])/2, (p[1]+q[1])/2); r = math.radians(ang)
    if L > 8: arrow(p, q); arrow(q, p)
    else:
        u = ((q[0]-p[0])/L, (q[1]-p[1])/L)
        for tip, s in ((p, -1), (q, 1)):
            tail = (tip[0]+s*u[0]*4, tip[1]+s*u[1]*4); line(tip, tail, .13); arrow(tip, tail)
    text(m[0]-math.sin(r)*1.1, m[1]+math.cos(r)*1.1, label, 8, "c", ang=ang)

def part_sheet(no, total, key, title, qty, mat, dims, note=()):
    s_ = P[key].val(); bb = s_.BoundingBox(); w = (bb.xlen, bb.ylen, bb.zlen)
    for scale in (10, 5, 2.5, 2, 1, .5):
        if (w[0]+w[2])*scale <= 190 and (w[1]+(0 if key == "reaction_wheel" else w[2]))*scale <= (180 if key == "reaction_wheel" else 149): break
    V = {v: hlr(s_, v) for v in VIEWS}
    def ext(v):
        pts = [q for g in V[v] for pl in g for q in pl]; xs, ys = zip(*pts); return min(xs), min(ys), max(xs), max(ys)
    E = {v: ext(v) for v in VIEWS}
    fw, fh = (E["front"][2]-E["front"][0])*scale, (E["front"][3]-E["front"][1])*scale
    th = (E["top"][3]-E["top"][1])*scale; rw = (E["right"][2]-E["right"][0])*scale
    left = 45 + max(0, (200-fw-rw)/2); bottom = 75 + max(0, (170-fh-th)/2)
    origin = {"front": (left, bottom), "top": (left, bottom+fh+50), "right": (left+fw+45, bottom)}
    if key == "reaction_wheel": del origin["top"]
    places, extents = {}, {}
    for v, (ox, oy) in origin.items():
        x0, y0, x1, y1 = E[v]
        places[v] = lambda q, ox=ox, oy=oy, x0=x0, y0=y0: (ox+(q[0]-x0)*scale, oy+(q[1]-y0)*scale)
        extents[v] = ((ox, oy), (ox+(x1-x0)*scale, oy+(y1-y0)*scale))
        draw_lines(*V[v], places[v])
        text(ox, oy-22 if v != "top" else oy-22, {"front": "FRONT (side of bike)", "top": "TOP", "right": "END (from rear)"}[v], 7, bold=True)
    x0, y0, x1, y1 = E["iso"]; k = min(90/(x1-x0), 80/(y1-y0))
    draw_lines(*V["iso"], lambda q: (355-(x1-x0)*k/2+(q[0]-x0)*k, 232-(y1-y0)*k/2+(q[1]-y0)*k), hidden=False)
    text(355, 185, "ISOMETRIC (not to scale)", 7, "c", True)
    for d in dims: draw_dim(d, places, extents)
    for i, n in enumerate(note): text(258, 54+(len(note)-1-i)*4.5, n, 8)
    frame(no, total, title, f"SBB-{no-3:02d}", qty, mat, f"{scale:g}:1" if scale >= 1 else "1:2")
    c.showPage()

# ---------------- part definitions ----------------
PLA = "PLA, 3D printed"
def deck(y):
    return [H("top", (70, y, 32), (182, y, 32), 16), Vd("top", (182, y, 32), (182, y, -32), 16),
            H("top", (70, y, 32), (88, y, 28), -7), H("top", (70, y, 32), (176, y, 28), -13),
            Vd("top", (88, y, 28), (88, y, -28), -9, "56"), Vd("front", (70, y, 0), (70, y+3, 0), -9)]
def rod(a, b):
    return [Vd("front", (85, a, -28), (85, b, -28), -10), H("top", (85, b, -28), (91, b, -28), 10, "dia 6"),
            NOTE("top", (88, b, -28), "dia 2.5 through (tap M3)", 18, -12)]
def plain_cyl(x, y, z0, z1, d, along="z"):
    if along == "z":
        return [H("right", (x, y, z0), (x, y, z1), 10), NOTE("front", (x+d/2*.7, y+d/2*.7, z1), f"dia {d:g}", 16, 12)]
PARTS = [
 ("deck_bottom", "Bottom deck", 1, "3 mm PLA / acrylic", deck(14)+[
    NOTE("top", (176, 17, -28), "4 x dia 3.2 thru", 18, 14), H("top", (178, 14, -11), (182, 14, -11), 9),
    Vd("top", (182, 14, 30), (182, 14, -11), 8, "41")], ["Rear notch 4 x 41 for rear-stay bridge."]),
 ("deck_middle", "Middle deck", 1, "3 mm PLA / acrylic", deck(44)+[
    NOTE("top", (176, 47, -28), "4 x dia 3.2 thru", 18, 14), H("top", (178, 44, -11), (182, 44, -11), 9),
    Vd("top", (182, 44, 30), (182, 44, -11), 8, "41"), NOTE("top", (165, 47, 15.5), "TT-motor clearance slot\nR10.2, 1.2 deep", -30, -40)], []),
 ("deck_top", "Top deck", 1, "3 mm PLA / acrylic", deck(83)+[
    H("top", (70, 86, -32), (147.5, 86, -32), 7), H("top", (147.5, 86, -32), (172.5, 86, -32), 7),
    Vd("top", (172.5, 86, -32), (172.5, 86, -14), 8),
    H("top", (70, 86, 15.5), (89, 86, 15.5), -19), H("top", (70, 86, 15.5), (101, 86, 15.5), -25),
    Vd("top", (89, 86, 15.5), (89, 86, -15.5), 7, "31"),
    NOTE("top", (101, 86, -15.5), "4 x dia 3.2 thru, c'sink\nfrom underside", 14, 22),
    NOTE("top", (123, 86, 0), "2 x dia 2.5 at X45, X53\n(on centreline)", 12, -20)],
    ["X positions measured from front edge. Slide seat (33 deg) cut at notch edge."]),
 ("standoff_lower_1", "Lower standoff", 4, "dia 6 rod", rod(17, 44), []),
 ("standoff_upper_1", "Upper standoff", 4, "dia 6 rod", rod(47, 83), []),
 ("front_column_arm", "Front column and steering arm", 1, PLA, [
    H("front", (-14, 116, 0), (74, 14, 0), -12), Vd("front", (74, 14, 0), (62, 116, 0), 14, "102"),
    H("front", (62, 116, 0), (74, 116, 0), 8), Vd("front", (-14, 93, 0), (-14, 116, 0), -8),
    H("front", (-14, 93, 0), (-6.2, 93, 0), 8), H("front", (-6.2, 93, 0), (17.2, 93, 0), 8),
    Vd("front", (17.2, 93, 0), (17.2, 105, 0), -18, "12"),
    Vd("front", (74, 14, 0), (74, 44, 0), 6), Vd("front", (74, 44, 0), (74, 83, 0), 6),
    H("right", (74, 14, 20), (74, 14, -20), -8), H("right", (-14, 116, 10), (-14, 116, -10), 8),
    NOTE("front", (71, 85, 0), "3 x grooves 3 wide x 4 deep", -17, -23),
    NOTE("front", (68, 100, 0), "Wheel relief R43.25 about axis\n28 above part top, 8 deep", -14, -52),
    NOTE("front", (19.25, 93, 0), "2 x ear boss 1.5 high, dia 1.6 pilot\nat 27.5 centres", -1.25, -19),
    NOTE("front", (68, 14, 0), "dia 3.2 rod seat", -14, 8)],
    ["Servo pocket 23.4 x 12.4 x 12 deep."]),
 ("front_fork", "Front fork", 1, PLA, [
    H("front", (-5, 29, 0), (5, 29, 0), -8), H("front", (-7, 76, 0), (7, 76, 0), 8),
    Vd("front", (-5, 29, 0), (-7, 76, 0), -12, "47"), Vd("front", (5, 29, 0), (0, 35, 0), 9),
    H("right", (0, 76, 13), (0, 76, -13), 8), H("right", (0, 29, 12), (0, 29, 7), -8), H("right", (0, 29, 7), (0, 29, -7), -8),
    Vd("right", (0, 71, -13), (0, 76, -13), 8), NOTE("front", (2, 37, 0), "dia 5.4 through both legs", 18, 16)], []),
 ("rear_stays", "Rear stays and bridge", 1, PLA, [
    H("front", (178, 14, 0), (228, 23, 0), -13), H("front", (178, 47, 0), (183, 47, 0), 8),
    H("front", (178, 14, 0), (220, 35, 0), -6), Vd("front", (178, 14, 0), (178, 47, 0), -10),
    Vd("front", (228, 23, 0), (228, 44, 0), 8), Vd("front", (228, 14, 0), (220, 35, 0), 15),
    H("right", (228, 47, 30), (228, 47, -11), 8), H("right", (228, 23, -6), (228, 23, 25), -8, "31"),
    H("right", (228, 44, 30), (228, 44, 25), 4), H("right", (183, 14, 15.5), (183, 14, -11), -16, "26.5 (bore CL)"),
    NOTE("front", (222, 36.5, 0), "dia 6 both stays", 12, 24),
    NOTE("right", (183, 45, 15.5), "dia 20.4 motor bore", -38, 22)], ["Standoff flute R3.1 on front face, Z28."]),
 ("motor_mount", "Reaction-motor mount", 1, PLA, [
    Vd("right", (86, 86, 18), (86, 142, 0), -10), Vd("right", (86, 86, -18), (86, 169, 0), 9),
    H("right", (86, 120, 13), (86, 120, -13), -20, "26"), H("right", (85, 86, 18), (85, 86, -18), -9),
    NOTE("right", (86, 169, 0), "R27 head", 22, 7), NOTE("right", (86, 142, -3), "dia 6 shaft bore", 34, -18),
    NOTE("right", (86, 142+36, -21), "ring relief dia 62-84, 2.2 deep\n(wheel side)", 20, 16),
    H("front", (86, 169, 0), (100, 169, 0), 8), H("front", (85, 86, 0), (105, 86, 0), -8),
    Vd("front", (85, 86, 0), (85, 90, 0), -8), NOTE("top", (101, 90, -15.5), "4 x dia 2.5 (M3)\n12 x 31 pattern", 18, 8)], []),
 ("reaction_wheel", "Reaction wheel", 1, "PLA (red), 100% infill", [
    Vd("right", (76, 185, 0), (76, 99, 0), -12, "dia 86"), H("front", (76, 185, 0), (84, 185, 0), 8),
    NOTE("right", (76, 168, -25.8), "16 x dia 6.2 on PCD 73\n(22.5 deg pitch)", 22, 14),
    NOTE("right", (76, 142, -30), "8 windows: OD 60, ID 16", 26, -8),
    NOTE("right", (76, 142-20, -2), "8 x spoke 4 wide", 40, -26),
    NOTE("right", (76, 140, 1.5), "dia 5 bore (press fit)", -46, -52)], []),
 ("servo_bracket", "Dispense-servo bracket and cartridge collar", 1, PLA, [
    H("front", (110, 86, 0), (133, 86, 0), -16), Vd("front", (110, 86, 0), (110, 91, 0), -8),
    Vd("front", (174.5, 86, 0), (174.5, 141, 0), 9), Vd("front", (174.5, 133, 0), (174.5, 141, 0), 18),
    H("front", (128, 141, 0), (133, 141, 0), 8), H("front", (145.5, 141, 0), (174.5, 141, 0), 8),
    H("front", (110, 86, 0), (115, 86, 0), -8), H("front", (115, 86, 0), (123, 86, 0), -8),
    H("right", (133, 91, 6.2), (133, 91, -6.2), -12, "12.4 slot"), H("right", (110, 86, 10), (110, 86, -10), -8),
    Vd("right", (133, 91, -6.2), (133, 133, -6.2), 12),
    Vd("top", (174.5, 141, 14.5), (174.5, 141, -14.5), 8),
    NOTE("top", (172, 141, -12.65), "collar inside 25.3 x 25.3", -25, 12),
    NOTE("top", (115, 91, 0), "2 x dia 3.2", -10, 15)], []),
 ("sweeper_arm", "Sweeper arm", 1, "PLA (red)", [
    Vd("front", (137, 87, 0), (137, 106, 0), -10), Vd("front", (143, 87, 0), (143, 103, 0), 9),
    H("front", (139, 87, 0), (143, 87, 0), -8), Vd("top", (143, 103, 30), (141, 103, 0), 16, "30"),
    NOTE("top", (143.8, 106, -2.8), "dia 8 hub", 16, 12), NOTE("front", (141, 105, 0), "dia 4.8 x 3 deep bore", 22, 14)], []),
 ("cube_guide", "Rear cube guide", 1, PLA, [
    H("front", (172, 86, 0), (174, 86, 0), -9), Vd("front", (172, 86, 0), (172, 104, 0), -9),
    H("right", (174, 86, 13), (174, 86, -13), -9)], ["Glue to top deck."]),
 ("delivery_slide", "Delivery slide", 1, PLA, [
    AL("right", (147.5, 84.32, -12.91), (147.5, 50.555, -64.91), 12, "62"),
    AL("right", (147.5, 84.32, -12.91), (147.5, 93.545, -18.9), -9, "11"),
    NOTE("right", (147.5, 61, -49), "floor 2 thick, 33 deg from horizontal", 14, -18),
    H("front", (147.5, 93.5, 0), (172.5, 93.5, 0), 8), H("front", (149.2, 50.5, 0), (170.8, 50.5, 0), -9, "21.6 inside")],
    ["U-channel, side walls 1.7."]),
 ("cartridge", "Cube cartridge", 1, "Clear acrylic, 2 mm", [
    H("front", (147.5, 193, 0), (172.5, 193, 0), 8), Vd("front", (147.5, 109, 0), (147.5, 193, 0), -10),
    Vd("top", (172.5, 193, 12.5), (172.5, 193, -12.5), 9), H("top", (149.5, 193, 10.5), (170.5, 193, 10.5), -9, "21 inside")],
    ["Open both ends."]),
 ("sensor_bracket", "Line-sensor bracket", 1, PLA, [
    H("front", (46, 15.6, 0), (62, 15.6, 0), -9), Vd("front", (46, 15.6, 0), (46, 18, 0), -9),
    Vd("top", (62, 18, 8), (62, 18, -8), 9)], ["Glue to column face and sensor PCB."]),
 ("balance_stop_rod", "Balance stop rod", 1, "Steel dia 3", plain_cyl(68, 13, -60, 60, 3), []),
 ("front_axle", "Front axle", 1, "Steel", plain_cyl(0, 35, -13, 13, 5.2), []),
 ("rear_axle", "Rear axle", 1, "Steel", plain_cyl(220, 35, -11, 8, 5.2), []),
 ("motor_shaft", "Reaction-wheel shaft", 1, "Steel (or motor's own shaft)", [
    H("front", (74, 142, 0), (100, 142, 0), 9), NOTE("right", (100, 143.8, -1.8), "dia 5", 16, 12)], []),
 ("cube_1", "Payload cube", 4, PLA, [H("front", (150, 86, 0), (170, 86, 0), -9),
    Vd("front", (150, 86, 0), (150, 106, 0), -9), Vd("top", (170, 106, 10), (170, 106, -10), 9)], []),
]

BOUGHT = [("BO wheel 70 dia x 10 (rim + tyre)", 2), ("TT gear motor", 1), ("Nidec 24H motor, dia 45", 1),
    ("Steering servo, 23 x 12 body", 1), ("Servo horn 8 x 22", 1), ("Dispense micro servo, 23 x 12 body", 1),
    ("eYFi-Mega controller board 94 x 54", 1), ("Driver board 28 x 44", 1), ("IMU board 21 x 18", 1),
    ("Line sensor board 60 x 16, 5 sensors", 1), ("Battery pack 64 x 25 x 34", 1), ("Board spacer dia 4 x 8", 4),
    ("M6 x 20 set screw (wheel ballast)", 16), ("M6 nut", 8), ("M3 x 8 screw (decks)", 8),
    ("M3 x 10 stud (middle deck)", 4), ("M3 x 6 countersunk (motor mount)", 4), ("M3 x 8 screw (bracket)", 2),
    ("M2 self-tapping screw (steering servo)", 2)]

# ---------------- sheet 1: general arrangement ----------------
total = len(PARTS)+3
def compound(shapes): return cq.Compound.makeCompound(shapes)
asm = compound([P[n].val() for n in P])
made_no = {p[0]: f"{i+1}" for i, p in enumerate(PARTS)}
def assembly_view(shape, view, scale, cx, cy):
    vis, hid = hlr(shape, view); pts = [q for pl in vis for q in pl]; xs, ys = zip(*pts)
    ox, oy = cx-(max(xs)-min(xs))*scale/2, cy-(max(ys)-min(ys))*scale/2
    place = lambda q, ox=ox, oy=oy, x0=min(xs), y0=min(ys): (ox+(q[0]-x0)*scale, oy+(q[1]-y0)*scale)
    draw_lines(vis, hid, place, hidden=False)
    return place
fp = assembly_view(asm, "front", 1, 190, 168)
ex = {"front": (fp(proj("front", (-35, 0, 0))), fp(proj("front", (255, 193, 0))))}
for d in (H("front", (0, 35, 0), (220, 35, 0), -14, "220 wheelbase"), H("front", (-35, 35, 0), (255, 35, 0), -21),
          Vd("front", (255, 0, 0), (172, 193, 0), 16), Vd("front", (-35, 0, 0), (0, 70, 0), -8, "dia 70")):
    draw_dim(d, {"front": fp}, ex)
balloons = [("front_column_arm", (10, 105), (5, 150)), ("front_fork", (0, 55), (-30, 105)), ("motor_mount", (93, 165), (48, 188)),
    ("reaction_wheel", (80, 180), (78, 199)), ("servo_bracket", (120, 89), (125, 208)), ("cartridge", (160, 185), (205, 195)),
    ("sweeper_arm", (141, 100), (215, 160)), ("cube_guide", (173, 100), (240, 130)), ("deck_top", (105, 84.5), (40, 135)),
    ("deck_middle", (100, 45.5), (38, 70)), ("deck_bottom", (125, 15.5), (130, -7)), ("standoff_upper_1", (88, 70), (32, 118)),
    ("standoff_lower_1", (88, 30), (60, -7)), ("rear_stays", (200, 40), (275, 85)), ("sensor_bracket", (50, 17), (22, -7)),
    ("delivery_slide", (165, 75), (265, 160)), ("balance_stop_rod", (68, 13), (42, -7)), ("front_axle", (0, 35), (-27, -6)),
    ("rear_axle", (220, 35), (275, 40)), ("motor_shaft", (92, 142), (30, 172)), ("cube_1", (160, 96), (250, 112))]
for key, p, q in balloons:
    a, b = fp(p), fp(q); line(a, b, .13); c.circle(a[0]*mm, a[1]*mm, .5*mm, fill=1)
    c.setFillColorRGB(1, 1, 1); c.circle(b[0]*mm, b[1]*mm, 4*mm, fill=1); c.setFillColorRGB(0, 0, 0)
    text(b[0], b[1]-1.2, made_no[key], 9, "c", True)
text(20, 278, "GENERAL ARRANGEMENT, SIDE ELEVATION  (balloon = item number on parts list)", 11, bold=True)
frame(1, total, "General arrangement", "SBB-GA", 1, "see parts list", "1:1"); c.showPage()

def shift(n):
    if n.startswith(("front_rim", "front_tyre", "front_axle", "front_fork", "steering")):
        return (-55, {"steering_horn": 30, "steering_shaft": 45, "steering_servo": 60}.get(n, 0), 0)
    if n.startswith(("reaction_wheel", "wheel_")): return (-45, 75, 0)
    if n.startswith(("motor_", "reaction_motor")): return (20 if n == "reaction_motor" else 0, 75, 0)
    if n.startswith(("rear_rim", "rear_tyre", "rear_axle", "rear_stays", "tt_")): return (60, 0, 0)
    if n == "delivery_slide": return (0, 20, -55)
    if n.startswith(("cartridge", "cube_")) and n != "cube_guide": return (40, 100, 0)
    if n.startswith(("servo_", "dispense", "sweeper", "cube_guide")): return (30, 55, 0)
    if n == "deck_top": return (0, 30, 0)
    if n.startswith(("standoff_upper", "controller", "pcb_", "imu")): return (0, 10, 0)
    if n == "deck_middle": return (0, -10, 0)
    if n.startswith(("standoff_lower", "battery", "driver")): return (0, -30, 0)
    if n == "deck_bottom": return (0, -55, 0)
    if n.startswith(("line_", "sensor", "balance")): return (-10, -70, 0)
    return (0, 0, 0)
exploded = compound([P[n].val().translate(cq.Vector(*shift(n))) for n in P])
assembly_view(exploded, "iso", .62, 280, 158)
assembly_view(asm, "iso", .42, 72, 215)
text(20, 278, "ISOMETRIC AND EXPLODED VIEW", 11, bold=True)
frame(2, total, "Exploded view", "SBB-EX", 1, "see parts list", "NTS"); c.showPage()

# ---------------- sheet 2: parts list and notes ----------------
def table(x, y, head, rows, widths):
    for r, row in enumerate([head]+rows):
        xx = x
        for cell, w in zip(row, widths):
            text(xx+1.5, y-r*5.6, str(cell), 8, bold=r == 0); xx += w
        line((x, y-r*5.6-1.6), (x+sum(widths), y-r*5.6-1.6), .13)
made = [[i+1, f"SBB-{i+1:02d}", p[1], p[2], p[3]] for i, p in enumerate(PARTS)]
text(20, 278, "PARTS TO MAKE", 11, bold=True); table(20, 270, ["Item", "Part no.", "Name", "Qty", "Material"], made, [12, 20, 70, 10, 48])
text(195, 278, "BOUGHT-OUT PARTS", 11, bold=True)
table(195, 270, ["Name", "Qty"], [list(b) for b in BOUGHT], [75, 10])
text(20, 138, "CHANGES FROM THE SOURCE MODEL", 11, bold=True)
for i, s in enumerate(CHANGES): text(20, 130-i*5.2, f"{i+1}. {s}", 8.5)
text(20, 78, "CHECK BEFORE MAKING", 11, bold=True)
for i, s in enumerate(["Controller board corners still overlap the upper standoffs: notch the corners or check the real board size.",
    "Bought parts are envelope models with assumed sizes. Measure yours and edit bike_cad.py.",
    "Motors have no fixing holes in the source model; add them from the motor datasheets.",
    "Sweeper servo must stay within 0 to 140 deg; turning the other way hits the bracket."]):
    text(20, 70-i*5.2, "- "+s, 8.5)
frame(3, total, "Parts list and notes", "SBB-BOM", 1, "-", "-"); c.showPage()

for i, p in enumerate(PARTS):
    part_sheet(i+4, total, *p)
c.save()

# ---------------- CAD exports ----------------
for d in ("step_parts", "stl_print", "dxf_decks"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
for i, p in enumerate(PARTS):
    key, name = p[0], f"SBB-{i+1:02d}_" + p[0].removesuffix("_1")
    cq.exporters.export(P[key], f"{OUT}/step_parts/{name}.step")
    if "PLA" in p[3]: cq.exporters.export(P[key], f"{OUT}/stl_print/{name}.stl", tolerance=.02, angularTolerance=.1)
    if key.startswith("deck"):
        y = P[key].val().BoundingBox().ymax
        face = P[key].faces(">Y").val()
        flat = cq.Workplane().add(face.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90))
        cq.exporters.export(flat, f"{OUT}/dxf_decks/{name}.dxf")
col = {"tyre": (.05, .05, .05), "rim": (.95, .7, .05), "reaction_wheel": (.75, .05, .05), "sweeper": (.75, .05, .05),
       "cartridge": (.7, .85, 1), "board": (.05, .35, .15), "battery": (.95, .4, .05), "servo": (.1, .2, .7), "motor": (.2, .2, .2),
       "pin": (.6, .6, .65), "nut": (.6, .6, .65), "axle": (.6, .6, .65), "shaft": (.6, .6, .65), "rod": (.6, .6, .65), "cube_": (.2, .5, .8)}
A = cq.Assembly(name="delivery_bike")
for n in P:
    rgb = next((v for k, v in col.items() if k in n and n != "cube_guide"), (.9, .9, .88))
    A.add(P[n], name=n, color=cq.Color(*rgb))
A.export(f"{OUT}/delivery_bike_assembly.step")
