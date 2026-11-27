# Wiring Guide

Wiring for the robot with the **Quadruped Power v1.0** board. The board carries the ESP32-S2 mini, the servo headers and the small parts; the battery, BMS, charger, switch and UBEC are wired to it.

The schematic (two sheets) is in the [power concept](../../hardware/pcb/power-v1/Quadruped_Stromversorgung_Konzept.pdf) (German), the board is described in [hardware/pcb](../../hardware/pcb/README.md).

<img src="../../hardware/pcb/power-v1/Quadruped_Power_v1_Vorschau.png" alt="Quadruped Power v1.0 board" width="70%">

---

## Power Path

```
USB-C ─▶ IP2326 charger ─▶ BMS P+/P− ◀─▶ 2S battery (B+, BM, B−)
                              │
                           Switch S1
                              │
                        J10 AKKU ─▶ J11 UBEC IN ─▶ UBEC ─▶ J12 UBEC OUT ─▶ servos, ESP, OLED
```

| From | To | Wire |
| --- | --- | --- |
| Cells | BMS `B+`, `BM`, `B−` | 0.5 mm² (AWG 20) |
| IP2326 `OUT+` / `OUT−` | BMS `P+` / `P−` | 0.5 mm² |
| BMS `P+` | Switch S1 | 0.5 mm² |
| Switch S1 | J10 AKKU `+` | 0.5 mm² |
| BMS `P−` | J10 AKKU `−` | 0.5 mm² |
| J11 UBEC IN `+` / `−` | UBEC input | 0.5 mm² |
| UBEC output | J12 UBEC OUT `+` / `−` | 0.5 mm² |

> [!CAUTION]
> System ground is `P−` of the BMS. Connect `B−` only to the cell, never to ground, otherwise the protection of the BMS is bypassed.

- The charger sits directly on the BMS, in front of the switch. Charge with S1 **off** and a supply of at least 5 V / 2 A.
- Set the UBEC to 5 V with its jumper and measure the output before anything is connected to it.
- If the IP2326 module does not charge with a C-to-C cable, it lacks the 5.1 kΩ CC resistors: use an A-to-C cable.
- Keep the wires in the power path short. Signal wires may be thin.

## Board Assembly

1. Solder R1 (100 kΩ), R2 (33 kΩ) and C1 (100 nF).
2. Solder D1 with the ring (cathode) towards the VBUS pin of the ESP.
3. Solder the servo headers J2–J9 and the connectors J10–J13.
4. Solder C2 (1000 µF) and check its polarity; the `+` mark is on the board.
5. Mount the ESP32-S2 mini with its antenna over the cutout and the USB-C port towards the board edge.

## Servos

Plug the servos into S1–S8. The pin order on the board is `−` / `+` / `S`:

| MG90S wire | Pin |
| --- | --- |
| Brown | `−` (GND) |
| Red | `+` (+5 V) |
| Orange | `S` (signal) |

| Header | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Motor | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| Joint | R1 | R2 | L1 | L2 | R4 | R3 | L3 | L4 |
| GPIO | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |

The motor numbers and joint names are those of the angle guide in the [build guide](../build-guide/README.md).

<img src="../build-guide/assets/sesame-angle-guide.png" alt="angle-guide" width="100%">

## OLED

Connect the display to J13:

| J13 | OLED |
| --- | --- |
| `GND` | GND |
| `VCC` | VCC (3.3 V from the ESP) |
| `SCL` | SCL (GPIO35) |
| `SDA` | SDA (GPIO33) |

> [!TIP]
> To make fishing out the wires for the OLED display easier, you can temporarily twist them together into a group and then guide them through the opening in the top cover.

## Bring-Up

Follow this order the first time; each step is checked before the next part is connected.

1. Measure the cells one by one: same type, less than 0.1 V difference.
2. Connect the BMS in the order given by the seller (usually `B−`, `BM`, `B+`). The battery voltage should be present between `P+` and `P−`. If it reads 0 V, plug in the USB charger briefly; that activates many BMS boards.
3. Connect the charger to `P+` / `P−`, plug in USB-C and check that the charge LED is on and the voltage rises.
4. Switch S1 on and measure the UBEC output without load: 5.0 V ± 0.1 V.
5. Plug in the ESP without servos: about 4.6–4.7 V at VBUS, the ESP starts.
6. Connect the OLED. Flash the firmware for this board, see [hardware/pcb](../../hardware/pcb/README.md#firmware). Type `sesame status` in the shell and compare the battery voltage it shows with a multimeter; correct a difference with `CONFIG_SESAME_BATTERY_CAL_PERMILLE`.
7. Plug in the servos one at a time and move them to centre before mounting the legs, see [motor testing](../../motor-testing/README.md).
8. Run all servos for a few minutes, then touch the UBEC and the BMS: warm to the touch is fine.

## Safety

> [!CAUTION]
> Do not solder and de-solder connections with power connected!

- Never short Li-Ion or LiPo cells. Cover every bare solder joint with heat-shrink tubing.
- Do not charge unattended or on a flammable surface.
- Do not use swollen, damaged or deeply discharged cells.
- Do not solder directly to 18650 cells: use a holder or cells with spot-welded tabs.
- Optionally add a 5 A fuse directly after `P+`.
- Do not wrap the UBEC and the BMS completely; they get warm under continuous load.

## Without the PCB

The same circuit can be built on a perfboard of about 5 × 7 cm. Build the servo header block with a common +5 V and ground rail as shown below, place C2 directly at this block and wire the signals according to the pin table above.

<img src="assets/proto-headers.png" alt="proto-headers" width="70%">

<img src="assets/proto-power-rails.png" alt="proto-power-rails" width="70%">

<img src="assets/proto-datalines.png" alt="proto-data-lines" width="70%">

## Packing Electronics

1. Group wires with similar destinations.
2. Use zip ties and heat-shrink tubing to make them as compact as possible.
3. Connect the power switch after most other wiring is finished, since it is attached to the top cover.

<img src="assets/wire-managment.png" alt="wire-managment" width="70%">
