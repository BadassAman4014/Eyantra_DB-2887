# Eyantra_DB-2887

[![Balancing Test](https://img.shields.io/badge/YouTube-Balancing_Test-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=YrE1gXuL1KM)
[![Final Demo Video](https://img.shields.io/badge/YouTube-Final_Demo_Video-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/rL16adhfV5o)

![Self Balancing Bike](assets/DB.png)

### Theme Introduction:
In this theme, the team will develop a Self-Balancing Bike, which will deliver various items throughout the cityscape. The delivery order will be decided by the priority of the package, thus posing a challenge in path planning. While development, you will learn the basics of the Control System and LQR controller design. The main challenges faced in this theme will be:

- Balancing of 2-wheeled Delivery Bike.
- Autonomous Navigation of Delivery Bike.
- Pickup and delivery in the arena.


<div style="display: flex; justify-content: space-around; align-items: center;">
    <img src="assets/PS.png" alt="PS Image" style="width: 45%; height: auto;" />
    <img src="assets/priority.png" alt="Priority Image" style="width: 45%; height: auto;" />
</div>


## Arena
![Arena](assets/arena.png)


## CAD & 3D Design
Complete parametric CAD design, manufacturing files, 24-sheet engineering drawings, and 3D model files are organized in [`cad/`](cad/README.md):

<div align="center">
  <img src="cad/renders/turntable.gif" alt="360° CAD Turntable — Self-Balancing Delivery Bike" width="75%" />
</div>

- **3D Model (`.glb`)**: [`cad/model/delivery_bike.glb`](cad/model/delivery_bike.glb) *(80 named parts, metres, Y-up)*
- **Assembly (`.step`)**: [`cad/delivery_bike_assembly.step`](cad/delivery_bike_assembly.step) & individual [`cad/step_parts/`](cad/step_parts/)
- **3D Printing (`.stl`)**: [`cad/stl_print/`](cad/stl_print/) *(click any `.stl` file on GitHub to inspect in GitHub's 3D viewer)*
- **Laser Cutting (`.dxf`)**: [`cad/dxf_decks/`](cad/dxf_decks/)
- **Engineering Drawings**: [`cad/drawings/delivery_bike_drawings.pdf`](cad/drawings/delivery_bike_drawings.pdf) *(24-sheet A3 PDF with BOM & dimensions)*
- **Parametric Source**: [`cad/source/`](cad/source/) *(CadQuery & Python scripts)*

<div align="center">
  <img src="cad/renders/01_hero_rear_right.png" alt="CAD Render — Rear Right" width="48%" />
  <img src="cad/renders/02_front_left.png" alt="CAD Render — Front Left" width="48%" />
</div>

<div align="center">
  <img src="cad/renders/08_exploded.png" alt="CAD Render — Exploded View" width="48%" />
  <img src="cad/renders/09_reaction_wheel.png" alt="CAD Render — Reaction Wheel" width="48%" />
</div>

<div align="center">
  <img src="cad/renders/10_dispenser.png" alt="CAD Render — Cube Dispenser" width="60%" />
</div>

<details>
<summary>More CAD Views (Side, Front, Rear, Top)</summary>

| Right Side | Left Side |
| :---: | :---: |
| ![Right Side](cad/renders/03_side_right.png) | ![Left Side](cad/renders/04_side_left.png) |

| Front | Rear | Top |
| :---: | :---: | :---: |
| ![Front](cad/renders/05_front.png) | ![Rear](cad/renders/06_rear.png) | ![Top](cad/renders/07_top.png) |

</details>


**Concepts used**:  
Self-Balancing Robot, State-Space Modelling, Euler-Lagrange Mechanics, Linear Quadratic Regulator, Lua Language, Octave Programming, Coppelia Sim, Fusion 360.

For sharing resources of the Delivery Bike project in eYRC 2021.

## References
1. The official documentation for GNU Octave 5.2.0 is [here](https://octave.org/doc/v5.2.0/).
2. For task 1.1: The syntax for [solve](https://octave.sourceforge.io/symbolic/function/@sym/solve.html), [jacobian](https://octave.sourceforge.io/symbolic/function/@sym/jacobian.html), [subs](https://octave.sourceforge.io/symbolic/function/@sym/subs.html), and [eig](https://octave.sourceforge.io/octave/function/eigs.html) functions were taken from octave.sourceforge.io website.
3. [Research paper on LQR](https://www.kybernetika.cz/content/2015/1/173/paper.pdf)
4. [Coppeliasim User Manual](https://www.coppeliarobotics.com/helpFiles/)
5. [Control Systems Playlist](https://youtube.com/playlist?list=PLMrJAkhIeNNR20Mz-VpzgfQs5zrYi085m)

**Note**: This repo was made public after the competition ended, and final scripts were uploaded for future reference purposes.
