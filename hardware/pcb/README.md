# Power Concept and PCB

Power supply concept and carrier board for the robot: **Quadruped Power v1.0**.

It replaces the Sesame Distro Boards (V1, V2, V3.1) of the original project. Those files are no longer in this repository; they are available in [dorianborian/sesame-robot](https://github.com/dorianborian/sesame-robot).

<img src="power-v1/Quadruped_Power_v1_Vorschau.png" alt="Quadruped Power v1.0 board preview" width="70%">

## Concept

A 2S Li-Ion pack is charged over USB-C without an external charger and feeds a 5 V rail that is strong enough for eight servos.

```
USB-C 5 V / 2 A ──▶ IP2326 charger (8.4 V) ──▶ 2S BMS (protection, balancing) ◀──▶ 2S battery 6.0–8.4 V
                                                    │
                                               Switch S1 (≥ 5 A)
                                                    │ VBAT_SW
                          ┌─────────────────────────┤
                 Divider 100k / 33k            UBEC 5 V / 5 A
                          │ BAT_ADC                 │ +5V ──▶ 8× MG90S (buffer: 1000 µF)
                          ▼                    Schottky D1
                   ESP32-S2 mini GPIO3              │ 5V_ESP
                                                    ▼
                                         ESP32-S2 mini VBUS ──3V3──▶ OLED SSD1315
```

| Property | Design |
| --- | --- |
| Battery | 2S Li-Ion (2× 18650) or 2S LiPo, 7.4 V nominal, 6.0–8.4 V |
| Charging | USB-C, 5 V supply ≥ 2 A, IP2326 charger module, about 1–1.5 A charge current |
| Protection | 2S BMS with balancing (over-/under-voltage, overcurrent, short circuit), common port type |
| Servo supply | UBEC 5 V / 5 A, 1000 µF buffer capacitor at the servo header |
| Logic | ESP32-S2 mini on VBUS through a Schottky diode, OLED on the 3V3 pin of the ESP |
| Monitoring | Divider 100 kΩ / 33 kΩ on GPIO3, warning at 7.0 V, shutdown at 6.6 V |

Why it is built this way:

- **2S instead of 1S:** all eight servos draw holding current while standing and 1.5–3 A while walking. A 1S pack with a step-up module is at its limit there; the voltage drops and the ESP resets.
- **Switch between BMS and UBEC:** the charger sits directly on the BMS, so the pack charges with the robot switched off and the load does not disturb end-of-charge detection.
- **Diode in front of the ESP:** the USB-C port of the ESP stays usable for flashing. The diode keeps USB 5 V and the servo rail from feeding each other. About 4.6–4.7 V arrive at VBUS.
- **Software monitoring in addition to the BMS:** the BMS cuts off hard on deep discharge and the robot simply drops. The firmware warns earlier and sits the robot down first, see [Firmware](#firmware).

The full concept with schematic, current budget, runtime estimates, BOM, bring-up procedure and safety notes is in [`power-v1/Quadruped_Stromversorgung_Konzept.pdf`](power-v1/Quadruped_Stromversorgung_Konzept.pdf) (German).

## Board

Two-layer board, 66.1 × 46.1 mm, 1.6 mm, through-hole parts only. Four mounting holes, with a cutout under the antenna of the ESP32-S2 mini.

On the board:

| Ref | Part | Notes |
| --- | --- | --- |
| U4 | ESP32-S2 mini (Lolin) | Plugs onto the board, USB-C stays accessible |
| J2–J9 | 8× servo header, 3-pin | Marked S1–S8, pin order `−` / `+` / `S` |
| J10 | AKKU | Switched battery voltage (`VBAT_SW`) and ground |
| J11 | UBEC IN | To the input of the UBEC |
| J12 | UBEC OUT | 5 V from the UBEC |
| J13 | OLED | `GND` / `VCC` / `SCL` / `SDA` |
| R1, R2, C1 | 100 kΩ, 33 kΩ, 100 nF | Battery voltage divider and filter |
| C2 | 1000 µF, 16 V | Buffer for the servo rail |
| D1 | 1N5819 (or SS14) | Decouples the servo rail from the VBUS pin of the ESP |

Wired off-board: battery, BMS, IP2326 charger module, switch S1 and the UBEC.

### Pins

| Pin | Function | Net |
| --- | --- | --- |
| VBUS | 5 V input | `5V_ESP`, from the UBEC rail through D1 |
| 3V3 | 3.3 V output | Supplies the OLED |
| GPIO3 | ADC1_CH2 | `BAT_ADC`, battery voltage × 33/133 (8.4 V gives 2.08 V) |
| GPIO4 … GPIO11 | PWM | `SIG1` … `SIG8`, servo headers S1 … S8 |
| GPIO33 / GPIO35 | I²C SDA / SCL | OLED |
| GPIO16 / GPIO17 | UART TX / RX | Shell of the firmware, on the header pins of the ESP |

The servo headers follow the motor numbers of the Sesame robot, so S1 is motor 0 of the [angle guide](../../docs/build-guide/assets/sesame-angle-guide.png) and motor 1 of the web page:

| Header | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Motor | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| Joint | R1 | R2 | L1 | L2 | R4 | R3 | L3 | L4 |
| GPIO | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |

The concept document suggests a different order (hip and knee of each leg next to each other). The order above is what the firmware uses; it is defined in one place, `boards/quadruped_power_v1.overlay`.

## Firmware

The [firmware](../../firmware) supports the board with an overlay on top of the S2 Mini. The servo pins differ from the original S2 Mini wiring, so the overlay is required:

```sh
cd firmware
west build -b esp32s2_lolin_mini -d build-qp -- \
    -DEXTRA_DTC_OVERLAY_FILE=boards/quadruped_power_v1.overlay
west flash -d build-qp
```

With this overlay the firmware also monitors the battery through the divider on GPIO3:

| Battery voltage | What the robot does |
| --- | --- |
| below 7.0 V | "Battery low" scrolls over the face |
| below 6.6 V for 3 seconds | Sits down, switches the servos off and does not move again until it is restarted |
| below 3.0 V | No battery: powered over USB with the switch off, nothing happens |

`sesame status` in the shell shows the measured voltage. Compare it once with a multimeter and correct the difference with `CONFIG_SESAME_BATTERY_CAL_PERMILLE`.

> [!NOTE]
> The overlay and the battery monitor are built and tested on the PC, but not yet run on the board.

## Fit in the printed parts

The board is 66.1 × 46.1 mm and does not fit the body of the original Sesame robot, whose top cover is 37.4 mm wide on the outside. Print the body parts from [`hardware/printing/stl/quadruped-power-v1`](../printing/README.md#wide-body-for-the-quadruped-power-board) instead: they are 18 mm wider, the frame has four posts for the M3 mounting holes of the board and the cover has an opening for the USB-C port of the ESP.

> [!WARNING]
> The wide body is made for a **2S LiPo**, not for 18650 cells: the battery cavity is about 50 × 43 mm and 10 to 16 mm high, and 18650 cells are 65 mm long. The parts are checked on the computer but not printed yet.

## Files

All files are in [`power-v1/`](power-v1/):

| File | Content |
| --- | --- |
| `Quadruped_Stromversorgung_Konzept.pdf` | Concept, schematic (2 sheets), pin assignment, BOM, bring-up, safety |
| `Quadruped_Power_v1_Vorschau.png` | Board preview |
| `Quadruped_Power_v1_Gerber.zip` | Gerber and drill files for fabrication |
| `Quadruped_Power_v1_Druckvorlage_1zu1.pdf` | Copper layer at 1:1 scale, for etching the board yourself |
| `kicad/Quadruped_Power_v1.kicad_pcb`, `.kicad_pro` | KiCad 7 board and project |

## How to Order

Upload `power-v1/Quadruped_Power_v1_Gerber.zip` to a PCB manufacturer and order a standard two-layer board, 1.6 mm. No assembly service is needed; every part is through-hole and soldered by hand.

The parts are listed in the [BOM](../bom/README.md), the connections in the [wiring guide](../../docs/wiring-guide/README.md).
