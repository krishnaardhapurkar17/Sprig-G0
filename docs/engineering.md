# Engineering notes · Sprig G0 D

## Architecture

```
J1 USB5 -- F1 -- VBUS --+-- R8 -- VIN_M -- U2 -- VDD -- STM32G030
                        |                              |-- J2 SWD
                        |                              |-- J4 USART2
                        |                              |-- D1 / USER / RESET
                        |                              +-- SPI1 --> J3
                        +-- R9 -- VIN_E -- U3 -- EPD --+-- J3 and L1
                                          ^ PA1            GDEY031T10
```

The STM32G030F6P6 provides 32 KiB flash, 8 KiB SRAM and SWD in a 0.65 mm pitch TSSOP20. The reset clock is sufficient for 1 MHz hardware SPI and avoids a crystal and its load network. This design only takes power over USB. The MCU has no USB peripheral and there is no USB boot path on J1. Board size and easy hand inspection drove the package choice.

Use [ST DS12991, figure 4](https://www.st.com/resource/en/datasheet/stm32g030f6.pdf) for the bonded pin groups. Leave the other GPIOs sharing a physical pin in analog mode. In particular retain PA11/12 without PA9/10 remap and keep PA14 in SWD mode. Preserve factory main flash boot options. [ST AN5096](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-mcus-hardware-development-stmicroelectronics.pdf) informs the supply bypassing, reset filter, internal clock and SWD access. [RM0454](https://www.st.com/resource/en/reference_manual/rm0454-stm32g0b0-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and the [ST device header](https://github.com/STMicroelectronics/cmsis-device-g0/blob/master/Include/stm32g030xx.h) provide register and boot details. The [NUCLEO-G031K8 family reference](https://www.st.com/en/evaluation-tools/nucleo-g031k8.html) illustrates SWD integration. Sprig uses an external probe.

## Connector and probe map

Viewed from the top with USB at the bottom. Square pads mark pin 1. All logic is 3.3 V. J2 and J4 count left to right. J3 pin 1 is marked at the lower end of the right-hand connector. Contacts alternate between the two rows of solder tails. Do not count PCB pads down one row.

| Header | Pins in order | Use |
|---|---|---|
| J2 | 1 NRST · 2 VDD · 3 GND · 4 SWDIO PA13 · 5 SWCLK PA14 | ST-LINK, VDD sense only |
| J4 | 1 PA2 · 2 PA3 · 3 GND · 4 VDD | USART2 TX, RX, return, VDD output |
| J3.1, 6, 7, 25 | Open | NC and unused external temperature bus |
| J3.2, 3 | GDR, RESE | Q1 gate and current feedback |
| J3.4, 5 | VGL, VGH | C11, C12 per reference connector naming |
| J3.8, 17 | GND | Four-wire selection and return |
| J3.9 | PA4, U1.11 | BUSY, active low |
| J3.10 | PA12, U1.17 | Panel reset, active low |
| J3.11 | PA6, U1.13 | Command / data |
| J3.12 | PA11, U1.16 | CS, active low |
| J3.13 | PA5, U1.12 | SCLK |
| J3.14 | PA7, U1.14 | SDI, MSB first |
| J3.15, 16 | EPD | VDDIO and VCI from U3 |
| J3.18, 19, 20 | CORE, VPP, VSH | C14, C15, C16 |
| J3.21, 22, 23, 24 | PREVGH, VSL, PREVGL, VCOM | C10, C17, C18, C19 |

SW1 pulls NRST low. SW2 grounds PC15, configured with an internal pull-up. J4 carries 3.3 V logic only. Zero-ohm R8 and R9 separate the two regulator inputs for measurement. The schematic represents the downstream side of each power link as a power source for KiCad ERC. The links are passive parts.

## Onboard bias converter

The circuit follows [Good Display's DESPI-C31 schematic](https://www.laskakit.cz/user/related_files/despi-c31-sch.pdf). The connector labels follow that drawing. Verify the supplier's pin functions by number because controller documents can use different rail names. No external converter board is required.

1. U3 supplies the panel logic through C13 and the input of L1 through C9. The controller on the glass generates GDR. R6 holds Q1 off before startup. R7 converts its source current into the RESE feedback voltage, 0.47 volts per ampere.
2. During Q1 conduction, the switched rail energizes L1. At turn-off D4 conducts into C10 and pin 21. C8 couples the switching node to FLY. D3 clamps positive excursions to ground and D2 charges C18 negative on the falling transition. Pin 23 receives this negative bias.
3. The glass controls the remaining rails. C11, C12 and C14–C19 stabilize them. All C8–C19 are specified at 50 V. Account for DC bias when qualifying substitutions. R5 pulls CS up to the switched rail. J3.8 is permanently grounded.
4. The main board implements the entire external power network. Generating the gate waveform still requires attached, initialized glass. Do not drive GDR from a bench source. Inspect switch-node ringing, peak current, sense noise and voltage limits before any production run.

Changes from the reference include direct BS grounding, a dedicated enable-controlled LDO, a Bourns 10 µH inductor and Hirose FH26 lands. The [Si1308EDL](https://www.vishay.com/docs/63399/si1308edl.pdf) and rectifiers have limited voltage headroom. Check the actual peaks against the 30 V ratings. The [inductor datasheet](https://www.bourns.com/docs/product-datasheets/srn4018.pdf) defines the current and saturation constraints.

### Converter design review

Q1, R7 and L1 moved toward J3. The SW trace total fell from 13.1 to 10.0 mm. GDR uses front copper without vias. A separate sense path leaves the R7 pad on the opposite side from Q1 source current and returns to J3.3 on the back. Keep the small probe branch unloaded during normal use. Check waveform integrity at the pad and connector. See [TI boost layout guidance](https://www.ti.com/lit/an/snva731/snva731.pdf).

| Check | Calculation or acceptance test |
|---|---|
| Inductor | [SRN4018-100M](https://www.arrow.com/en/products/srn4018-100m/bourns.html) is 10 uH nominal, 1.3 A RMS, 1.4 A saturation. At 3.3 V the initial ideal slope is 0.33 A/us or 0.413 A/us at 8 uH. A 1 us pulse starting at zero stores about 0.54 uJ nominal. Measure actual pulse width and residual current. |
| Sense resistor | I = V(RESE) / 0.47 ohm. A 235 mV pulse implies 0.50 A. At 0.50 A RMS, dissipation is 118 mW. Check RMS and pulse ratings against the fitted 1206 resistor. |
| Q1 and D2 through D4 | Q1 has a 30 V drain rating. The [MBR0530](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf) has a 30 V reverse rating and 0.5 A average rating under specified conditions. Use 24 V as the initial 80 percent review threshold including spikes. Check reverse differential across each diode, MOSFET gate drive, temperature and peak current. |
| Reservoirs | For 50 V ceramics, 40 V is the analogous review threshold. For an illustrative 10 mA pulse over 10 us, a 1 uF capacitor droops 0.10 V, or 0.20 V at half effective capacitance. Check actual Murata bias curves at measured rail voltages. |
| Validation | Use actual controller pulse sequences, panel limits and hot/cold captures before approving ratings. These calculations are engineering checks, not predicted panel waveforms. |

## Power and layout

- [GCT USB4125](https://gct.co/files/drawings/usb4125.pdf) exposes power and CC. R1 and R2 present independent 5.1 kΩ sink terminations. VBUS contacts are joined, shell stakes bonded to ground. Use a regulated 5 V source. F1 is a [250 mA resettable fuse](https://www.littelfuse.com/~/media/files/littelfuse_polyfuse_pptcs.pdf). D5, D6 and D7 are [bidirectional transient suppressors](https://www.nexperia.com/product/pesd5v0s1ba) on USB5, CC1 and CC2. The fuse hold rating depends on temperature. It does not set a precise current limit. Use a regulated 5.0 V bench input within the working voltage of D5. Review D5 leakage or select a higher standoff part before qualifying upper USB supply tolerances. There is no PD negotiation, reverse blocking or sustained overvoltage cutoff.
- The two [AP2112K](https://www.diodes.com/datasheet/download/AP2112.pdf) regulators share VBUS. C1 and C3 give 4.4 µF nominal direct input capacitance. C2 and C4 bypass the two outputs. Verify effective capacitance under DC bias when substituting ceramics. U2 EN is strapped high. A separate U3 avoids drawing panel pulses through U2 and allows independent shutdown at the cost of another regulator. Both still share upstream cable impedance.
- C5 supplies the shortest high-frequency path at U1.4/5 and C6 adds 4.7 µF locally. C7 with the internal NRST pull-up filters reset. R3 holds U3 off during reset. R5 follows the switched rail, avoiding a pull-up to a live supply when the panel sleeps. The firmware releases the bus before dropping PA1.
- For a 2 V LED drop, (3.3 − 2)/1000 gives approximately 1.3 mA. Budget 20 mA for core, LED and margin, 60 mA for the display branch and 10 mA for expansion during initial tests. These are design allowances. For a hypothetical 5.25 V regulator input and 60 mA, U3 dissipates about 117 mW. Measure transient current and sag. The regulator headline current is unsuitable as a continuous board rating without thermal validation.
- The main display bus runs on top over uninterrupted L2 ground. Short bottom escapes reference L3 VDD. Return currents changing reference between ground and VDD rely on local bypass capacitors. Keep the GPIO slew low and check overshoot at J3 during bring-up. SPI1 shifts each byte and firmware waits for the transmitter to finish before changing CS. One binary frame would consume 9,600 bytes, so the renderer calculates each outgoing byte without a framebuffer.

## Manufacturing profile

Order **87 x 32 mm** using [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), nominal 1.6 mm FR-4. See the [order settings](../fab/README.md) and [layer plots](copper.pdf).

| Layer or dielectric | Thickness in mm | Function |
|---|---:|---|
| F.Cu | 0.035 | Components, main bus, local rails and ground pour |
| 7628 prepreg | 0.2104 | Top to ground |
| In1.Cu | 0.0152 | Continuous GND |
| FR-4 core | 1.065 | Plane separation |
| In2.Cu | 0.0152 | Continuous VDD from U2 |
| 7628 prepreg | 0.2104 | Power to bottom |
| B.Cu | 0.035 | Escapes, local distribution and ground pour |

KiCad allows 0.0069 mm per mask to model nominal total thickness. The dielectric constant is an estimate. Fabrication tolerances apply and no controlled impedance is specified.

U2 feeds the 3.3 V plane through short connections. Three VDD vias and plated header pads connect to that plane. C5 and C6 provide local charge at U1. The two outer ground pours and 67 GND vias tie into L2. Both planes are single copper regions with clearance around unrelated holes. No traces run on either inner layer. VBUS and the switched EPD output of U3 stay on the outer layers to keep the planes intact and the display supply independent. D4 is rotated 180 degrees from revision B to shorten the switch path toward C10.

[Published capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/) and [thickness guide](https://jlcpcb.com/blog/standard-pcb-thickness) inform the project settings and [custom rules](../hardware/Sprig.kicad_dru). Dimensions below are project limits in mm, with margin where practical.

| Feature | Limit or selection |
|---|---|
| Track / different-net gap | 0.20 / 0.20 minimum |
| VBUS / EPD trunk / SW | 0.50 / 0.46 / 0.50 |
| Copper to profile | 0.50 minimum |
| Drill to copper / hole to hole | 0.25 / 0.25 minimum |
| Via diameter / drill | 0.60 / 0.30 |
| Annular width | 0.15 minimum |
| Mask expansion | 0, LDI 1:1 |
| Legend height / stroke / pad clearance | 0.80 / 0.15 / 0.15 minimum |

Load the ZIP into Gerber Viewer. Check for four copper layers in the order above, masks, legend, paste, one closed perimeter with four internal routed circles and the Excellon file. Confirm 110 through vias at 0.30 mm, 9 header holes at 1 mm and four plated USB slots 0.6 × 1.2 mm overall. Bottom legend is intentionally empty. The ZIP targets bare-board fabrication. The placement file contains top-side positions in mm with negative Y. Vertical chip lands have their orientation built into the footprint. Reconcile library rotations, polarity and connector offsets with the assembler before ordering. The local check covers geometric rules, not all vendor CAM processing.

## Reference boundaries

The original work here comprises the circuit integration, project-local symbols and land patterns, placement, routing, build and test scripts, startup code and streamed artwork. J1 pad geometry follows the [KiCad USB4125 library drawing](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/master/Connector_USB.pretty/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.kicad_mod) and GCT land data.

[Paperd.ink hardware](https://docs.paperd.ink/docs/hardware/hardware/) informed the switched display domain and CS, DC, BUSY and RESET controls. Its MOSFET enable is active low. Sprig drives an active-high LDO. The [GDEY031T10](https://www.good-display.com/product/426.html) is the target panel. [DESPI-C31](https://www.good-display.com/product/514.html) supplies the electrical reference only. Compare the [vendor sample](https://www.good-display.com/companyfile/2005.html) for the actual panel revision before sign-off. The UC8253 normal-temperature command sequence is informed by [GxEPD2's GDEQ031T10 driver](https://github.com/ZinggJM/GxEPD2/blob/master/src/gdeq/GxEPD2_310_GDEQ031T10.cpp). No GxEPD2 library code is linked. A change of panel requires checking its power, connector, controller, BUSY polarity, image dimensions and waveform requirements.
