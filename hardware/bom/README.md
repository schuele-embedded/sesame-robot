# Bill of Materials

Every part required to assemble Sesame is cataloged here. Gather the parts, then follow the build flow in [docs/build-guide/README.md](../../docs/build-guide/README.md).

> [!NOTE]
> Amazon links below point to representative search results so you can choose local suppliers or equivalent listings. Pricing and availability change frequently. If you don't mind waiting shipping times you can also order direct from manufacturer for much lower rates.


## Core Electronics

| Item | Qty | Notes | Source |
| --- | --- | --- | --- |
| 180 degree MG90S all-metal micro servos | 8 (buy 10 for spares) | Primary hip/leg actuators; includes servo horns but keep extras | [Amazon](https://www.amazon.com/s?k=mg90s+metal+gear+servo+pack+of+8+180+degrees) |
| 0.96" SSD1315 / SSD1306 I2C OLED | 1 | 128x64 display that slides into the top cover slot | [Amazon](https://www.amazon.com/s?k=0.96%22+I2C+OLED+SSD1306) |
| USB-C data/power cable | 1 | For charging (5 V / 2 A or more) and for flashing | [Amazon](https://www.amazon.com/s?k=usb+c+cable+60w) |
| Rocker power switch (KCD1, panel mount) | 1 | S1, at least 5 A. Snaps into the top cover cutout | [Amazon](https://www.amazon.com/s?k=KCD1+mini+rocker+switch+2+pin) |
| 22AWG silicone wire kit | 1 | Power/ground bus lines | [Amazon](https://www.amazon.com/s?k=22awg+silicone+wire+kit) |
| 30AWG silicone wire kit | 1 | Signal leads and dense harnessing | [Amazon](https://www.amazon.com/s?k=30awg+silicone+wire) |
| Heat-shrink assortment | 1 | Insulate OLED, switch, and battery joints | [Amazon](https://www.amazon.com/s?k=heat+shrink+tubing+kit) |
| Small zip ties | 1 pack | Bundling wires inside the frame | [Amazon](https://www.amazon.com/s?k=mini+zip+ties) |

> [!CAUTION]
> You have to specifically buy the "180 degree" MG90S Otherwise your build will not work

## Controller and Power (Quadruped Power v1.0)

References are those of the schematic in the [power concept](../pcb/power-v1/Quadruped_Stromversorgung_Konzept.pdf). The board itself is described in [hardware/pcb](../pcb/README.md).

| Ref | Item | Qty | Notes |
| --- | --- | --- | --- |
| U4 | Lolin/WeMos ESP32-S2 Mini | 1 | Plugs onto the board |
| – | Quadruped Power v1.0 PCB | 1 | Order with `Quadruped_Power_v1_Gerber.zip`, or use a perfboard of about 5 × 7 cm |
| BT1, BT2 | 18650 Li-Ion cell | 2 | 2500–3000 mAh, ≥ 10 A continuous (e.g. Samsung 25R, Molicel P28A), same type and state of charge |
| – | Battery holder 2× 18650 in series | 1 | Or cells with spot-welded tabs |
| – | *Alternative to BT1/BT2:* 2S LiPo 1000 mAh | 1 | ≥ 20C, with JST-XH balance connector |
| U1 | USB-C charger module IP2326 | 1 | 5 V → 8.4 V (2S), up to 1.5 A, set to 2S |
| U2 | BMS 2S | 1 | 7.4 V, ≥ 5 A, common port, with balancing |
| U3 | UBEC 5 V / 5 A | 1 | Input 2–6S (alternative: Mini560 Pro 5 V / 5 A) |
| C2 | Electrolytic capacitor 1000 µF, 16 V | 1 | Low ESR |
| D1 | Schottky diode 1N5819 or SS14 | 1 | 1 A / 40 V; the PCB footprint is through-hole (1N5819) |
| R1 | Resistor 100 kΩ, 1 % | 1 | |
| R2 | Resistor 33 kΩ, 1 % | 1 | |
| C1 | Ceramic capacitor 100 nF | 1 | |
| J2–J9 | 3-pin male header, 2.54 mm | 8 | Servo connectors |
| – | Wire 0.5 mm² (AWG 20), red/black | – | Power path |
| – | XT30 connector pair | 1 | Optional, makes the battery removable |

The rocker switch from the core list is S1; it must be rated for at least 5 A.

## Fasteners & Mechanical Hardware

| Item | Qty | Usage | Amazon |
| --- | --- | --- | --- |
| M2 × 5 mm self-threading screws | ~40 | All plastic joints, OLED retention, motor mounts, and covers (Can just get a variety pack) | [Amazon](https://www.amazon.com/s?k=m2+self+tapping+screws+kit) |
| M2.5 × 5mm machine screws | 10 | Servo horn attachment to servo shafts only. Included servo horn screws are usually too short. | [Amazon](https://www.amazon.com/s?k=m2+machine+screw+kit) |

## 3D Printed Parts

Print the 11-part part set outlined in [printing/README.md](../printing/README.md). STL and CAD sources live under `hardware/printing/`.

## Consumables & Tools Checklist

| Item | Notes | Source |
| --- | --- | --- |
| Leaded solder (0.6–0.8 mm) | Easier flow for dense perfboard work | [Amazon](https://www.amazon.com/s?k=63%2F37+solder+0.8mm) |
| Flux pen | Protects pads on the perfboard and PCB | [Amazon](https://www.amazon.com/s?k=flux+pen) |
| Solder wick / pump | For rework on the OLED pins | [Amazon](https://www.amazon.com/s?k=solder+wick) |
| Small flush cutters | Trim servo leads, perfboard traces, or supports | [Amazon](https://www.amazon.com/s?k=flush+cutters) |
| Precision screwdriver set | Needed for self-tapping M2 hardware | [Amazon](https://www.amazon.com/s?k=precision+screwdriver+set) |

## Power & Safety Notes

- The servos draw 1.5–3 A while walking and about 4 A at peak; the UBEC supplies the 5 V rail with up to 5 A.
- The battery goes through the BMS and the rocker switch before it reaches the board. The charger connects to the BMS in front of the switch, see [docs/wiring-guide/README.md](../../docs/wiring-guide/README.md).
- System ground is `P−` of the BMS. Never connect `B−` to ground.
- Charge with the switch off and a supply of at least 5 V / 2 A. Do not charge unattended.
- Do not solder directly to 18650 cells: use a holder or cells with spot-welded tabs.
- **Always apply heat shrink tubing to connectors** and bare solder joints.
