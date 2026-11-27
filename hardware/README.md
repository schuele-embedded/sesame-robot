# Hardware

All mechanical and electrical source files for the Sesame Robot live here. The electronics are built around a Lolin S2 Mini on the **Quadruped Power v1.0** board, powered by a 2S Li-Ion battery that charges over USB-C. The same circuit can be built on a perfboard.

## Directory Guide

| Folder | What you will find |
| --- | --- |
| [bom](bom/README.md) | Full bill of materials, plus power notes and links back to the build tutorial. Start here to gather every component before printing or soldering. |
| [cad](cad/README.md) | Parametric STEP and Fusion 360 source models for every printed part. Great for remixing joint geometry or adapting the shell—just note the caution about features that may not translate across CAD packages. |
| [pcb](pcb/README.md) | Power concept and the Quadruped Power v1.0 board: concept document with schematic, KiCad files, Gerber files and a 1:1 print template. |
| [printing](printing/README.md) | Practical PLA print settings, support callouts, and image references for joint orientation and the top cover’s manual supports. |

## Getting Started

1. **Read the power concept.** [pcb/README.md](pcb/README.md) explains the battery, charging and 5 V supply, and how to order the board.
2. **Print the shell and joints.** Follow the presets in [printing/README.md](printing/README.md) to prep the 3D files from `hardware/printing/stl`.
3. **Source electronics.** Use the line-by-line list in [bom/README.md](bom/README.md) and check the notes on the battery, BMS and UBEC.
4. **Assemble electronics.** Follow [docs/wiring-guide/README.md](../docs/wiring-guide/README.md), including the bring-up order.

> [!TIP]
> Keep photos of your wiring progress. They are invaluable for troubleshooting later and help when sharing build notes with the community.

## Supporting Documents

- [docs/build-guide/README.md](../docs/build-guide/README.md) for end-to-end assembly sequencing.
- [docs/wiring-guide/README.md](../docs/wiring-guide/README.md) for wiring diagrams, safety notes, and packing tips.

Improvements, remixes, and test reports are welcome, file issues or PRs with any updates you discover while building. <3
