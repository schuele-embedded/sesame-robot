## How to test the motors

The motors are tested with the shell of the [firmware](../firmware/README.md); there is no separate test firmware. Build it for the board as described in [hardware/pcb](../hardware/pcb/README.md#firmware).

> [!TIP]
> The shell is on UART0 of the ESP32-S2 mini: **GPIO16 (TX)** and **GPIO17 (RX)**, 115200 baud. Connect a USB-UART adapter and open a serial terminal. The USB-C port of the board is for flashing only.

### Step 1: Basic Motor Testing

> [!CAUTION]
> Don't attach the hips while testing. All servos should be free to move without anything blocking them.

1. Plug motor 0 into the correct port. On the Quadruped Power board motor 0 goes to header S1, motor 1 to S2, and so on up to motor 7 on S8.
2. In the terminal, type `sesame servo 0 90` (short form: `0 90`).
3. If the motor moves to centre and holds, unplug it and change to the next motor.
4. Repeat this for all remaining servos with `sesame servo <number> 90`.

Type `sesame stop` to stop a running movement.

---

### Step 2: Hip and Leg Joint Calibration

Once all individual motors are tested and working, follow these steps to align the legs properly.

1. **Remove the hip joints** from the servo splines.
2. **Command rest** with `sesame do rest`.
   * All four hip servos will now move to 90°.
3. While the motors are holding at 90°, **fit each hip joint** so it sits **PARALLEL** to the side/body of the robot.
4. **Do not screw them down yet.**
5. **Command stand** with `sesame do stand`.
   * **R1** moves 45° one way.
   * **R2** moves 45° the other way.
   * **L1** moves 45° the other way.
   * **L2** moves 45° one way.
   * *The legs should now form an "X" shape.*
6. **Check the stance** to ensure the four legs form the intended mirrored "X" shape.
7. **Go back to rest**.
   * All four legs should return to being perpendicular to the body.
8. **Secure the joints** by installing the centre screws only after verifying the alignment is correct.

Small offsets can be corrected per servo with `sesame set subtrim <0-7> <degrees>`; the value is kept across restarts.
