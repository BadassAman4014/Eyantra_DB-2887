"""Render photos of the corrected CAD with VTK. Usage: python render.py OUTDIR"""
import sys, os, numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image
from bike_cad import build
from export_glb import meshes
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
M = list(meshes(build(True)))

def poly(m):
    p = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.asarray(m.vertices, float), deep=1)); p.SetPoints(pts)
    c = vtk.vtkCellArray(); f = np.asarray(m.faces)
    c.SetCells(len(f), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64).ravel(), deep=1)); p.SetPolys(c)
    p.GetPointData().SetNormals(numpy_to_vtk(np.array(m.vertex_normals, float), deep=1)); return p

def shot(name, direction, shift=lambda n: (0, 0, 0), zoom=1.0, up=(0, 1, 0), floor=True, parts=None, size=(1920, 1440), gain=1.0):
    r = vtk.vtkRenderer(); r.SetBackground(.80, .82, .85); r.SetBackground2(.96, .97, .98); r.GradientBackgroundOn()
    for n, m, (rgb, metal, rough) in M:
        if parts and not parts(n): continue
        mp = vtk.vtkPolyDataMapper(); mp.SetInputData(poly(m)); a = vtk.vtkActor(); a.SetMapper(mp); a.SetPosition(*shift(n))
        pr = a.GetProperty(); pr.SetColor(*[v/255 for v in rgb[:3]]); pr.SetAmbient(.34*gain); pr.SetDiffuse(.74)
        pr.SetSpecular(.6 if metal else .18); pr.SetSpecularPower(45 if metal else 20)
        if len(rgb) == 4: pr.SetOpacity(.28)
        r.AddActor(a)
    b = np.array(r.ComputeVisiblePropBounds()); c = (b[::2]+b[1::2])/2
    if floor:
        g = vtk.vtkPlaneSource(); g.SetOrigin(-1500, -.3, -1500); g.SetPoint1(-1500, -.3, 1500); g.SetPoint2(1800, -.3, -1500)
        gm = vtk.vtkPolyDataMapper(); gm.SetInputConnection(g.GetOutputPort()); ga = vtk.vtkActor(); ga.SetMapper(gm)
        ga.GetProperty().SetColor(.84, .85, .87); ga.GetProperty().SetAmbient(.45); ga.GetProperty().SetDiffuse(.55); r.AddActor(ga)
    r.RemoveAllLights(); d0 = np.array(direction, float)/np.linalg.norm(direction)
    for pos, k in (((.3, 1, -.55), .6), ((-.8, .45, -.3), .34), ((.45, .35, 1), .42), ((d0[0], d0[1]+.3, d0[2]), .25)):
        l = vtk.vtkLight(); l.SetLightTypeToSceneLight(); l.SetPosition(*(c+np.array(pos)*900)); l.SetFocalPoint(*c)
        l.SetIntensity(k*gain); l.SetPositional(False); r.AddLight(l)
    cam = r.GetActiveCamera(); d = np.array(direction, float); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c+d*1100)); cam.SetViewUp(*up); cam.SetViewAngle(18)
    # fit the parts (not the floor) to the frame
    x = np.cross(-d, up); x /= np.linalg.norm(x); y = np.cross(x, -d)
    corners = np.array([[i, j, k] for i in b[:2] for j in b[2:4] for k in b[4:]]) - c
    t = np.tan(np.radians(9)); asp = size[0]/size[1]
    dist = max(max(abs(q@y)/t, abs(q@x)/(t*asp)) + q@d for q in corners)*1.08/zoom
    cam.SetPosition(*(c+d*dist)); r.ResetCameraClippingRange(); cam.SetClippingRange(10, 8000)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(0); w.AddRenderer(r); w.SetSize(size[0]*2, size[1]*2)
    r.SetUseDepthPeeling(1); r.SetMaximumNumberOfPeels(8); w.SetAlphaBitPlanes(1)
    w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(f"{OUT}/{name}.png"); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    Image.open(f"{OUT}/{name}.png").convert("RGB").resize(size, Image.LANCZOS).save(f"{OUT}/{name}.png")

def exploded(n):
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

shot("01_hero_rear_right", (1, .55, -.9), zoom=1.12)
shot("02_front_left", (-1, .45, .8), zoom=1.12)
shot("03_side_right", (0, .08, -1), floor=False)
shot("04_side_left", (0, .08, 1), floor=False)
shot("05_front", (-1, .12, 0), floor=False)
shot("06_rear", (1, .12, 0), floor=False)
shot("07_top", (0, 1, 0), up=(0, 0, 1), floor=False, gain=.62)
shot("08_exploded", (.55, .38, -1), shift=exploded, floor=False, zoom=1.1)
shot("09_reaction_wheel", (-1, .25, -.55), parts=lambda n: n.startswith(("wheel_", "reaction_", "motor_")), floor=False)
shot("10_dispenser", (.8, .75, -1), parts=lambda n: n.startswith(("cartridge", "cube_", "servo_", "dispense", "sweeper", "delivery", "deck_top")), floor=False)
