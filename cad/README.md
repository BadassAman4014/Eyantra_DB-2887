# Self-Balancing Delivery Bike — CAD & 3D Design Package

Parametric CAD assembly, manufacturing exports, 24-sheet engineering drawings, GLB 3D model, and render images for the **eYRC 2021 Self-Balancing Delivery Bike** (`Eyantra_DB-2887`).

- **Units**: `mm` for CAD, drawings, STEP, STL, and DXF (`delivery_bike.glb` is exported in **metres**, Y-up, with 80 named parts).

<div align="center">
  <img src="renders/turntable.gif" alt="360° CAD Turntable" width="75%" />
</div>

## Directory Structure

| Path | Description |
| :--- | :--- |
| [delivery_bike_assembly.step](delivery_bike_assembly.step) | Full colored STEP assembly |
| [model/delivery_bike.glb](model/delivery_bike.glb) | Corrected GLB 3D model (metres, 80 named nodes) |
| [drawings/delivery_bike_drawings.pdf](drawings/delivery_bike_drawings.pdf) | 24-sheet A3 PDF: general arrangement, exploded view, parts list, and 21 part drawings |
| [step_parts/](step_parts/) | Individual STEP files (`SBB-01` – `SBB-21`) |
| [stl_print/](stl_print/) | 3D-printable STL meshes (`PLA` parts; click any `.stl` on GitHub for its built-in 3D preview) |
| [dxf_decks/](dxf_decks/) | 2D DXF profiles for the 3 decks (`SBB-01` – `SBB-03`) |
| [renders/](renders/) | CAD renders (orthographic, isometric, exploded, and subsystem views) |
| [source/](source/) | CadQuery & Python scripts (`bike_cad.py`, `drawings.py`, `export_glb.py`, `render.py`, `spoke.json`) |

## Renders

<div align="center">
  <img src="renders/01_hero_rear_right.png" alt="Hero View — Rear Right" width="48%" />
  <img src="renders/02_front_left.png" alt="Front Left Isometric" width="48%" />
</div>

<div align="center">
  <img src="renders/08_exploded.png" alt="Exploded Assembly View" width="48%" />
  <img src="renders/09_reaction_wheel.png" alt="Reaction Wheel Assembly" width="48%" />
</div>

<div align="center">
  <img src="renders/10_dispenser.png" alt="Cube Dispenser Mechanism" width="60%" />
</div>

<details>
<summary>Orthographic Views (Side, Front, Rear, Top)</summary>

| Right Side | Left Side |
| :---: | :---: |
| ![Right Side](renders/03_side_right.png) | ![Left Side](renders/04_side_left.png) |

| Front | Rear | Top |
| :---: | :---: | :---: |
| ![Front](renders/05_front.png) | ![Rear](renders/06_rear.png) | ![Top](renders/07_top.png) |

</details>

## Custom Parts (`SBB-01` – `SBB-21`)

| Item | Part No. | Name | Qty | Material / Process |
| :--- | :--- | :--- | :---: | :--- |
| 1 | `SBB-01` | Bottom deck | 1 | 3 mm PLA / acrylic |
| 2 | `SBB-02` | Middle deck | 1 | 3 mm PLA / acrylic |
| 3 | `SBB-03` | Top deck | 1 | 3 mm PLA / acrylic |
| 4 | `SBB-04` | Lower standoff | 4 | dia 6 rod |
| 5 | `SBB-05` | Upper standoff | 4 | dia 6 rod |
| 6 | `SBB-06` | Front column and steering arm | 1 | PLA, 3D printed |
| 7 | `SBB-07` | Front fork | 1 | PLA, 3D printed |
| 8 | `SBB-08` | Rear stays and bridge | 1 | PLA, 3D printed |
| 9 | `SBB-09` | Reaction-motor mount | 1 | PLA, 3D printed |
| 10 | `SBB-10` | Reaction wheel | 1 | PLA (red), 100% infill |
| 11 | `SBB-11` | Dispense-servo bracket and cartridge collar | 1 | PLA, 3D printed |
| 12 | `SBB-12` | Sweeper arm | 1 | PLA (red) |
| 13 | `SBB-13` | Rear cube guide | 1 | PLA, 3D printed |
| 14 | `SBB-14` | Delivery slide | 1 | PLA, 3D printed |
| 15 | `SBB-15` | Cube cartridge | 1 | Clear acrylic, 2 mm |
| 16 | `SBB-16` | Line-sensor bracket | 1 | PLA, 3D printed |
| 17 | `SBB-17` | Balance stop rod | 1 | Steel dia 3 |
| 18 | `SBB-18` | Front axle | 1 | Steel |
| 19 | `SBB-19` | Rear axle | 1 | Steel |
| 20 | `SBB-20` | Reaction-wheel shaft | 1 | Steel (or motor's own shaft) |
| 21 | `SBB-21` | Payload cube | 4 | PLA, 3D printed |

## Check Before Making

- **Controller board clearance**: Controller board corners overlap the 4 upper standoffs — notch the corners or verify against your real board dimensions.
- **Bought-out envelopes**: Bought parts are simple envelope shapes with assumed sizes — measure your actual hardware and update [`source/bike_cad.py`](source/bike_cad.py) before fabrication.
- **Motor mounting holes**: Motors do not have fixing holes yet — add them from the motor datasheets.
- **Sweeper servo range**: Sweeper servo must stay within `0°` to `140°` (turning further hits the bracket).
- **Fit vs. structural validation**: Mechanical fit was checked; strength and balancing performance were not simulated in CAD.
- **Model revisions**: Changes from the original model are documented on sheet 3 of [`drawings/delivery_bike_drawings.pdf`](drawings/delivery_bike_drawings.pdf).

## Regenerating from Source

```bash
cd cad/source
python bike_cad.py
python drawings.py ../out
python export_glb.py ../model/delivery_bike.glb
python render.py ../renders
```
