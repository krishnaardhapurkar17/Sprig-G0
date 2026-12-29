# Assembly and first power

Use the [BOM](../BOM.csv), [schematic](schematic.pdf) and [bare board view](board.png) together. Record board serial, panel revision, firmware commit, instrument settings and readings in the table below. All values are targets.

## Assemble in stages

1. Before ordering, print the copper and outline at 1:1. Check J1 stake length and board edge, U1 pitch, U2/U3 pin 1 and header orientation against the purchased parts. The populated face points up with J1 at the bottom. J3 is a cable port.
2. Inspect the bare board under magnification. Verify both VBUS contacts are common, shield stakes go to ground and the two CC contacts are independent. Check for shorts between VBUS, VDD, EPD and ground.
3. For manual assembly, fit J1, R1/R2, U2, U3, R3 and C1–C4 first. Tack the shell after aligning all six contacts. Flux and solder the contacts, then finish all four shell slots. Check U2 and U3 by the pin-1 dots. With power off, each CC contact should read about 5.1 kΩ to ground. Check the rails as below before fitting U1.
4. Remove power. Fit U1 with pin 1 beside its dot, tack opposite corners, flux and drag-solder the leads. Wick any bridges. Fit C5–C7, R4/R5 and D1 with its cathode on K. Fit J2–J4 last. Use adequate heat on plane-connected ground pins. Inspect each joint and continuity from the MCU leads to the headers.
5. For reflow, stencil the top paste layer, place SMD devices, use the paste supplier's temperature profile within component limits and inspect under magnification. Finish J1 shell stakes and through-hole headers by hand. Never reflow the external display or insert its flex while powered.

## Current-limited power

Use a 5 V current-limited source via a USB-C source fixture. Keep the display, probe and external GPIO disconnected. Start at 50 mA. A brief capacitor charging pulse is expected. Switch off if current stays limited, a part heats up or VDD exceeds 3.5 V. Do not drive J2.2 or J4.4 externally.

| Probe relative to J2.3 | Acceptance target | Measured |
|---|---|---|
| C1.1 / C3.1 | 4.75–5.25 V with bench source, both plug directions | — |
| J2.2 / J4.4 / C5.1 | 3.20–3.40 V | — |
| U3.3 with reset held low | Near 0 V from R3 | — |
| J3.8 before enabling | Near 0 V after discharge | — |
| J2.1 after reset release | Rises toward VDD | — |
| J3.8 while enabled | 3.20–3.40 V | — |
| C5.1 during refresh | Scope for droop, aim for less than 100 mV deviation | — |

Use a short ground spring and a 10× probe. Trigger on U3.3 rising at boot. Probe the low-voltage header, keeping the scope ground on board GND. The adapter generates bipolar panel voltages. Avoid the exposed flex and boost nodes.

## Program and verify

1. With power off, connect the probe to J2 by function. NRST, VTref, GND, SWDIO, SWCLK are pins 1 through 5. Use a 3.3 V compatible ST-LINK. Pin 2 is the target reference. Avoid a probe power output. Apply USB power.
2. In STM32CubeProgrammer select SWD at 400 kHz, read the device ID, then program the ELF and verify. For the binary use 0x08000000. Equivalent CLI command from the repo root follows.

```sh
STM32_Programmer_CLI -c port=SWD freq=400 mode=UR reset=HWrst -w firmware/sprig.bin 0x08000000 -v -rst
```

3. Power-cycle after first programming. D1 lights immediately. With the adapter absent, BUSY may float. For a deterministic negative test, with the display disconnected pull J3.6 low through 10 kΩ. Expect timeout after roughly ten seconds, U3 disabled and a 4 Hz LED. Power down and remove the resistor.
4. Seat the correct 25-contact ribbon in DESPI-C31 using its latch orientation. Connect the eight leads from [the wiring table](engineering.md). Check J3.7 and J3.8 again. Raise the initial current limit to 100 mA, monitor for limiting and start at room temperature.
5. Capture CLK, DI, CS, DC, RT and BY. Decode SPI mode 0 MSB first. Expect a low reset pulse, panel setting 00 with 1F 0D, previous white frame 10, current frame 13, interval 50 with 97, power-on 04, refresh 12, power-off 02 and sleep 07 with A5. BUSY must go low on refresh and return high. The success path releases GPIOs before disabling U3. Confirm a retained leaf, SPRIG text and checker strip against [the captured frame](frame.png). D1 should blink at 1 Hz. Avoid repetitive resets during a refresh.
6. Repeat the rail checks under load. Save the logic trace, rail capture, current and a photograph. A normal blink only indicates that firmware observed the expected handshake.

## Fault isolation

| Symptom | Check in order |
|---|---|
| Only one plug orientation works | CC1/CC2 resistance, J1 solder joints and VBUS continuity |
| 5 V present, VDD missing | U2 orientation, pin 3 enable, C2 short, load disconnected |
| Probe fails to attach | Common ground and VTref, swap check IO/CK, connect under hardware reset at 100 kHz, check PA14 boot options |
| LED dark | PA0 voltage, R4 continuity, cathode direction, reset level, vector words at flash base |
| Fast blink | U3 enable, EPD rail, ground, BUSY polarity, reset and CS, adapter identity and ribbon seating |
| Blank panel despite normal blink | Verify DC and byte counts, exact controller revision, vendor initialization, panel adapter power and flex direction |
| MCU restarts on refresh | Capture VBUS and VDD simultaneously, check current limit, cable drop, MLCC value and ground joints |
| Residual EPD voltage | Check for external drive on header lines, GPIO mode during sleep and U3 enable |
