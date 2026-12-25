"""Export the corrected CAD to delivery_bike.glb (metres, Y up, one named node per part)."""
import sys, numpy as np, trimesh, cadquery as cq
from bike_cad import build

def colour(n):
    if "tyre" in n: return (22,22,22), 0, .85
    if "rim" in n: return (240,180,15), 0, .4
    if n in ("reaction_wheel","sweeper_arm"): return (190,25,25), 0, .5
    if n == "cartridge": return (190,220,245,70), 0, .08
    if n.startswith("cube_") and n != "cube_guide": return [(35,150,75),(30,70,185),(235,120,20),(130,50,165)][int(n[-1])-1], 0, .5
    if n in ("controller_board","driver_board"): return (20,105,60), 0, .4
    if n in ("imu_board","line_sensor_pcb") or "servo" in n and n not in ("servo_bracket","servo_shaft"): return (25,60,170), 0, .35
    if n == "battery": return (235,100,15), 0, .35
    if n == "tt_gearbox": return (240,180,15), 0, .4
    if n.startswith(("reaction_motor","tt_motor","line_sensor_")): return (35,35,38), .2, .45
    if n.startswith(("wheel_","balance","front_axle","rear_axle","motor_shaft","servo_shaft")): return (170,172,178), 1, .35
    return (232,230,222), 0, .6

def meshes(P):
    for n, w in P.items():
        v, f = w.val().tessellate(.03, .12)
        m = trimesh.Trimesh(np.array([p.toTuple() for p in v]), np.array(f), process=True)
        yield n, trimesh.graph.smooth_shade(m, angle=np.radians(35)), colour(n)

if __name__ == "__main__":
    S = trimesh.Scene()
    for n, m, (rgb, metal, rough) in meshes(build(True)):
        m.apply_scale(.001)
        rgba = list(rgb) + ([255] if len(rgb) == 3 else [])
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=n, baseColorFactor=rgba, metallicFactor=metal, roughnessFactor=rough,
            alphaMode="BLEND" if rgba[3] < 255 else "OPAQUE"))
        S.add_geometry(m, node_name=n, geom_name=n)
    S.export(sys.argv[1] if len(sys.argv) > 1 else "delivery_bike.glb", include_normals=True)
