# The Sesame Robot Project 
___
![License](https://img.shields.io/badge/License-APACHE2.0-yellow)
![Microcontroller](https://img.shields.io/badge/Microcontroller-ESP32-blue)
![Firmware](https://img.shields.io/badge/Firmware-Zephyr-7929D2?logo=zephyr&logoColor=white)
![GitHub stars](https://img.shields.io/github/stars/dorianborian/sesame-robot?style=social)
![GitHub forks](https://img.shields.io/github/forks/dorianborian/sesame-robot?style=social)

<img width="100%" alt="sesame-cover" src="docs/images/sesame-cover.gif" />

<p align="center">
  <a href="https://www.youtube.com/watch?v=NIgoQVQF_Ng">
    <img src="https://github.com/user-attachments/assets/1663e022-0680-4053-97b4-53e669a6f07d" width="49%" alt="tutorial-button">
  </a>
  <a href="https://discord.gg/XDXkhQd8bC">
    <img src="https://github.com/user-attachments/assets/378fcb48-5b12-4b46-9dcb-452432d49913" width="49%" alt="discord-button">
  </a>
</p>

___

**Greetings, from your new best friend.**

> [!NOTE]
> This repository is a variant of the [Sesame Robot](https://github.com/dorianborian/sesame-robot) by Dorian Todd with two changes:
> - **Power and PCB:** a 2S battery with USB-C charging and the *Quadruped Power v1.0* board replace the Sesame Distro Boards, see [hardware/pcb](hardware/pcb/README.md).
> - **Firmware:** the Arduino firmware is replaced by the Zephyr port [sesame-zephyr](https://github.com/schuele-embedded/sesame-zephyr), included as the submodule [`firmware`](firmware).
>
> Clone with `git clone --recurse-submodules`, or run `git submodule update --init` in an existing clone.

Sesame is an accessible Open-Source robotics project based on the ESP32 microcontroller system, with an emphasis on expression and movement. 
This project is designed for makers and engineers of all skill levels! Sesame offers a dynamic platform designed to start working with walking robots. 
To build a sesame robot, you will need basic soldering skills, $50-60 in hardware components, access to a 3D printer, and a working Zephyr build environment for the firmware.

This repository contains the CAD design files, STL files, build and wiring guides, and, as a submodule, the firmware for the ESP32-based controller.

## Features

*   **Quadruped Design:** Uses 8 servo motors (2 per leg) to achieve roughly 8 total degrees of freedom.
*   **Emotive Display:** Features a 128x64 OLED screen acting as a reactive face that syncs with movement.
*   **Fully Printable:** Designed entirely for 3D printing in PLA with minimal supports.
*   **Network Connectivity:** Connect to your WiFi network for remote control and API access.
*   **JSON API:** RESTful API for programmatic control from Python, JavaScript, and more.
*   **Conversational Faces:** Expressive emotion library with talk variants for voice assistant projects.
*   **Sesame Studio:** New animation composer software to easily create custom movements.
*   **Sesame Companion App:** Python application for voice control and advanced interactions.
*   **Serial CLI:** Control the robot and trigger animations via a Serial Command Line Interface or the web UI.
*   **Pre-programmed Emotes:** Includes animations for Walking, Waving, Dancing, Pointing, Resting, and more.


## Watch the launch video on YouTube

<a href="https://www.youtube.com/watch?v=1UDsWkcQZhc"><img src="https://github.com/user-attachments/assets/710cb5a6-163e-47e7-a294-5e2d2ab07627" width="70%" alt="thumb-youtube"></a>

___

## Getting Started

Follow these steps to build your own Sesame Robot:

### 1. Gather Parts 
Check the **[Bill of Materials (BOM)](hardware/bom/README.md)** for a complete list of required electronics and hardware.
*   Microcontroller: Lolin S2 Mini on the [Quadruped Power v1.0 board](hardware/pcb/README.md)
*   Actuators: 8x 180 Degree MG90 Servos
*   Power: 2S Li-Ion battery with BMS, USB-C charger module (IP2326) and a 5 V / 5 A UBEC

### 2. Print Parts 
Download the STLs and follow the **[Printing Guide](hardware/printing/README.md)**.
*   Designed for PLA
*   Minimal supports required

### 3. Build & Wire 
Follow the **[Build Guide](docs/build-guide/README.md)** and **[Wiring Guide](docs/wiring-guide/README.md)** to assemble the frame and connect the electronics.

### 4. Flash Firmware 
Build and flash the code from the **[Firmware Directory](firmware/README.md)** (submodule).
*   Requires Zephyr and the Zephyr SDK (`west build`, `west flash`)
*   Build with the overlay for the board, see [hardware/pcb](hardware/pcb/README.md#firmware)
*   Configure WiFi AP settings

### 5. Create Animations 
Use **[Sesame Studio](https://github.com/dorianborian/sesame-studio)** to visually design poses and sequences for your robot.

<img width="100%" alt="sesame-animations-gif" src="docs/images/sesame-animations.gif" />

---

## Software & Firmware

### Sesame Studio
Sesame Studio is a desktop application for designing animations, sequencing poses, and creating OLED expressions. It is maintained in its own dedicated repository at [dorianborian/sesame-studio](https://github.com/dorianborian/sesame-studio). It allows you to:
*   Visually pose the robot in a 3D viewport using the actual printed STL geometry.
*   Sequence frames into complex animations with custom transitions and delays.
*   Design 128x64 OLED face bitmaps or directly open, edit, and save Arduino `face-bitmaps.h` files.
*   Generate C++ code for servo angles and bitmaps ready to paste into firmware.

<img width="80%" alt="sesame-studio-preview" src="docs/images/preview-sesame-studio.png" />

[**> Go to Sesame Studio Repository**](https://github.com/dorianborian/sesame-studio)


### Sesame Simulator
The Sesame Simulator, created by Jay Li, is a Rust-based 3D simulation environment for testing Sesame's movements and kinematics in a virtual space. It features:
*   **Physics-based Simulation:** Test walking and balance without hardware.
*   **Web-based Interface:** Run the simulator directly in your browser.
*   **URDF Integration:** Accurate modeling of Sesame's physical properties.

<img width="80%" alt="sesame-simulator-preview" src="docs/images/preview-sesame-simulator.png" />

[**> Go to Sesame Simulator**](https://one-for-all.github.io/sesame-robot-sim/)

### Sesame ML Tools
ML tools Created by Luke Hollis for Sesame, world model for online planning, policy eval, and RL finetuning.
*   **Robot description:** Self-contained printable STLs, CAD-derived MJCF, validated URDF, camera/IMU/foot frames, primitive contact geometry, masses and actuator limits
*   **Tasks:** Stand, challenged recovery, commanded locomotion, and goal/obstacle navigation
*   **Policy evaluation:** Multi-seed JSON/CSV reports, strict task success, domain parameters, tracking/fall/collision/energy/latency metrics, MP4/GIF and onboard/split views

<img width="80%" alt="sesame-ml-preview" src="docs/images/preview-sesame-ml.gif" />

[**> Go to Sesame ML Repo**](https://github.com/lukehollis/sesame-ml)

### Sesame Companion App
The Sesame Companion App is a Python-based application that enables advanced control and interaction with your robot over your local network. It leverages the new JSON API and network mode features to provide:
*   **Voice Assistant Integration:** Control Sesame with voice commands and see real-time emotional expressions.
*   **Remote Control:** Command your robot from anywhere on your local network.
*   **Face Control:** Change expressions dynamically based on conversation or context.
*   **API Examples:** Reference implementation for building your own integrations.

The Companion App works with robots running the latest firmware with network mode enabled.

<img width="80%" alt="sesame-companion-preview" src="docs/images/preview-companion-app.png" />

[**> Go to Sesame Companion App Repository**](https://github.com/dorianborian/sesame-companion-app)

### Firmware
The firmware is [sesame-zephyr](https://github.com/schuele-embedded/sesame-zephyr), a port of the original Arduino firmware to Zephyr. It handles the movement sequences, face display, and WiFi control interface, and keeps the web page, HTTP interface and serial commands of the original.
*   **Web UI:** Control the robot from your phone via the built-in Access Point.
*   **Shell:** Control and calibrate the robot over a serial shell.
*   **Battery monitor:** Warns on the display when the battery is low and sits the robot down before it is empty.
*   **Runs on the PC:** Build for `native_sim` to try the firmware without a robot.

<img width="80%" alt="sesame-firmware-preview" src="docs/images/preview-firmware.png" />

[**> Go to Firmware Docs**](firmware/README.md)


---

## Contributing

This robot is a platform for building new features, cosmetics, tools, and ideas. Since the current firmware is a basic implementation, pull requests are very welcome for:
*   Kinematics improvements
*   New animations
*   Improved Web UI/UX
*   Sensor integration (Ultrasonic, Gyro, etc.)

I would also love to see forks of this project with new hardware, software, faces, etc. Be sure to send me a message if you end up building one, and I might feature you on my website or channel!

<img width="100%" alt="sesame-squad-gif" src="docs/images/sesame-squad.gif" />
  
---

*Created by [Dorian Todd](https://www.doriantodd.com/). Need help with your Sesame Robot? Send me a message on Discord, my username is "starphee"*
