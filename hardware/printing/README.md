# 3D Printing Guide

Sesame is designed to be printed in **PLA**. Most parts print without supports, but the top cover needs supports in targeted areas. Below is a quick reference for each component:

Note: There are 3 different top cover styles currently available. **Enclosed v91 is recommended** as it's the most modern design with magnetic hat mounts, covered display wires, and multicolor detail support. See [Top Covers](stl/top-covers/) for details on all styles.

> [!IMPORTANT]
> **Body for the Quadruped Power board:** The board does not fit the body of the original Sesame robot. Print the three wider body parts from [`stl/quadruped-power-v1/`](stl/quadruped-power-v1/) instead of the original internal frame, bottom cover and top cover, see [Wide body](#wide-body-for-the-quadruped-power-board). The hip and leg joints are the original ones.

## Wide body for the Quadruped Power board

<img src="assets/wide-body-assembled.png" alt="The robot with the wide body, put together" width="100%">

The servos, the display and the electronics modules are not shown; the board is drawn as a plain plate. The parts to print:

<img src="assets/wide-body-parts.png" alt="The printed parts of the robot with the wide body" width="80%">

The pictures are made by [`tools/render_parts.py`](tools/render_parts.py).

| Print | Instead of |
| --- | --- |
| `stl/quadruped-power-v1/Internal-Frame-wide.stl` | `Internal-Frame-v121.stl` |
| `stl/quadruped-power-v1/Bottom-Cover-wide.stl` | `Bottom-Cover-v121.stl` |
| `stl/quadruped-power-v1/Top-Cover-Enclosed-wide.stl` | `top-covers/Top-Cover-Enclosed-v117.stl` |

The body is 18 mm wider: 79.2 × 86.1 mm instead of 79.2 × 68.1 mm. Length and height are unchanged. The two rows of hip servos and the side walls of the cover moved apart; the display, the switch and the screws of the bottom cover stayed in the middle. Print settings and supports are those of the original parts below.

What is different from the original parts:

- **Frame:** four posts, 5 mm high, for the mounting holes of the board. Fasten the board with M3 × 6 screws; they cut their own thread into the 2.5 mm holes.
- **Top cover:** an opening in one side wall for the USB-C port of the ESP32-S2 mini (flashing). The opening at the rear, which was for the USB port of the original controller, is still there, at deck level under the rear edge of the board.
- **Battery cavity:** about 50 × 43 mm. It is 10 mm high at its long edges and 16 mm in a strip of 16 mm along the middle. Check the size of the 2S LiPo before you buy it.

How the board goes in:

- The end with the servo headers points to the front (display), the end with the battery and OLED connectors to the rear. The USB-C port of the ESP then faces the side wall with the opening.
- Above the board there are at least 12 mm of room everywhere, about 25 mm in the middle. Mount the capacitor C2 lying down.
- The rocker switch sits above the rear end of the board. Keep everything low there: solder the OLED wires to the board instead of using a pin header.
- The servo cables come in through the side openings and run under the board (5 mm) to the headers at the front.
- The BMS, the charger module and the UBEC have no fixed place. There is room under the board and above its rear half.

> [!WARNING]
> These parts are generated from the original STL files by [`tools/make_wide_body.py`](tools/make_wide_body.py) and checked on the computer only: the parts do not overlap each other or the board, and the screw holes line up. They have not been printed yet. Print the frame and the cover first and check the fit before you solder everything together.

Known limits:

- The magnetic hats do not fit: the two mounts on the roof are wider and further apart.
- Only the enclosed top cover exists in the wide version.
- The stance is 18 mm wider, the movements of the firmware are not tuned for that.

To change the width or the position of the board, edit the values at the top of the script and run it again (needs Python with `numpy` and `manifold3d`):

```sh
pip install numpy manifold3d
python hardware/printing/tools/make_wide_body.py --check
```

## Recommended Settings

* **Material:** PLA / PLA+
* **Infill:** 8-10%
* **Wall Loops:** 2
* **Infill Pattern:** Honeycomb

## 3D Printed Components Support Guide

| Component      | Supports Required | STL Link                                            |
| -------------- | ----------------- | --------------------------------------------------- |
| Joint R1       | No                | [R1-v117.stl](stl/R1-v117.stl)                         |
| Joint R2       | No                | [R2-v117.stl](stl/R2-v117.stl)                         |
| Joint R3       | No                | [R3-v117.stl](stl/R3-v117.stl)                         |
| Joint R4       | No                | [R4-v117.stl](stl/R4-v117.stl)                         |
| Joint L1       | No                | [L1-v117.stl](stl/L1-v117.stl)                         |
| Joint L2       | No                | [L2-v117.stl](stl/L2-v117.stl)                         |
| Joint L3       | No                | [L3-v117.stl](stl/L3-v117.stl)                         |
| Joint L4       | No                | [L4-v117.stl](stl/L4-v117.stl)                         |
| Internal Frame | No                | [Internal-Frame-v121.stl](stl/Internal-Frame-v121.stl) |
| Bottom Cover   | No                | [Bottom-Cover-v121.stl](stl/Bottom-Cover-v121.stl)     |
| Top Cover      | Yes               | [Top Covers](stl/top-covers/)                          |

### Top Cover Settings (Original Style)

Brim: Outer brim only
Support type: Normal (Manual)

Manual support locations:

<img src="assets/topcover-supports2.png" alt="topcover-supports2" width="70%">

This is what the part should look like sliced:

<img src="assets/sliced-topcover.png" alt="sliced-topcover" width="70%">

### Recommended Print Orientation for Joints:

Using the auto orientate tool will place these the correct way.

<img src="assets/joints-orientation.png" alt="sliced-topcover" width="70%">
