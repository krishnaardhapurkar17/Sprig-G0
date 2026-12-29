# Engineering notes · Sprig G0 A

## Architecture

```
USB-C J1 ─── 5 V ──┬─ U2 always on ── VDD 3.3 V ── U1 STM32G030 ── J2 SWD
                   │                                  ├── PA0 → R4 → D1
                   │                                  ├── PA2/3 ↔ J4
                   │                                  └── GPIO SPI → J3
                   └─ U3 enabled by PA1 ── EPD 3.3 V ───────────────→ J3
                                                                      ↓
                                               DESPI-C31 → GDEY031T10
```

The STM32G030F6P6 provides 32 KiB flash, 8 KiB SRAM and SWD in a 0.65 mm pitch TSSOP20. The reset clock is sufficient for GPIO-driven SPI and avoids a crystal and its load network. This design only takes power over USB. The MCU has no USB peripheral and there is no USB boot path on J1. Board size and easy hand inspection drove the package choice.

Use [ST DS12991, figure 4](https://www.st.com/resource/en/datasheet/stm32g030f6.pdf) for the bonded pin groups. Leave the other GPIOs sharing a physical pin in analog mode. In particular retain PA11/12 without PA9/10 remap and keep PA14 in SWD mode. Preserve factory main flash boot options. [ST AN5096](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-mcus-hardware-development-stmicroelectronics.pdf) informs the supply bypassing, reset filter, internal clock and SWD access. [RM0454](https://www.st.com/resource/en/reference_manual/rm0454-stm32g0b0-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and the [ST device header](https://github.com/STMicroelectronics/cmsis-device-g0/blob/master/Include/stm32g030xx.h) provide register and boot details. The [NUCLEO-G031K8 family reference](https://www.st.com/en/evaluation-tools/nucleo-g031k8.html) illustrates SWD integration. Sprig uses an external probe.

## Connector and probe map

Viewed from the top with USB at the bottom. Square pads mark pin 1. All logic is 3.3 V. J2 and J4 count left to right. J3 counts from top to bottom. Use individually wired leads to the adapter, matching signal names.

| Header | Pins in order | Use |
|---|---|---|
| J2 | 1 NRST · 2 VDD · 3 GND · 4 SWDIO PA13 · 5 SWCLK PA14 | ST-LINK, VDD sense only |
| J4 | 1 PA2 · 2 PA3 · 3 GND · 4 VDD | Spare GPIO, VDD output |
| J3.1 CK | PA12, U1.17 | SCLK, idle low |
| J3.2 DI | PA11, U1.16 | SDI / DIN, MSB first |
| J3.3 CS | PA7, U1.14 | Active low, R5 to switched EPD |
| J3.4 DC | PA6, U1.13 | Low for commands |
| J3.5 RT | PA5, U1.12 | Panel reset, active low |
| J3.6 BY | PA4, U1.11 | BUSY input, active low |
| J3.7 G | Ground | Common return |
| J3.8 V | U3.5 | Switched display power only |

## Power and layout

- [GCT USB4125](https://gct.co/files/drawings/usb4125.pdf) exposes power and CC. R1 and R2 present independent 5.1 kΩ sink terminations. VBUS contacts are joined, shell stakes bonded to ground. Use a regulated 5 V source. No PD negotiation, battery path, external fuse or discrete surge suppression is provided. Treat this as a bench board.
- The two [AP2112K](https://www.diodes.com/datasheet/download/AP2112.pdf) regulators share VBUS. C1 and C3 give 4.4 µF nominal direct input capacitance. C2 and C4 bypass the two outputs. Verify effective capacitance under DC bias when substituting ceramics. U2 EN is strapped high. A separate U3 avoids drawing panel pulses through U2 and allows independent shutdown at the cost of another regulator. Both still share upstream cable impedance.
- C5 supplies the shortest high-frequency path at U1.4/5 and C6 adds 4.7 µF locally. C7 with the internal NRST pull-up filters reset. R3 holds U3 off during reset. R5 follows the switched rail, avoiding a pull-up to a live supply when the panel sleeps. The firmware releases the bus before dropping PA1.
- For a 2 V LED drop, (3.3 − 2)/1000 gives approximately 1.3 mA. Budget 20 mA for core, LED and margin, 60 mA for the display branch and 10 mA for expansion during initial tests. These are design allowances. At 5.25 V and 60 mA, U3 dissipates about 117 mW. Measure transient current and sag. The regulator headline current is unsuitable as a continuous board rating without thermal validation.
- Route signals primarily on top with ground pours on both sides and nearby ground vias. Short bottom crossings interrupt the return plane locally. CLK and MOSI use direct top runs. Use short leads, slow GPIO slew and a shared ground. The bit-banged bus trades CPU time for flexible pin placement. One binary frame would consume 9,600 bytes, so the renderer calculates each outgoing byte without a framebuffer.

## Manufacturing profile

Order **44 × 32 mm**, rectangular routed profile, standard JLCPCB two-layer FR-4, nominal 1.6 mm, 1 oz outer copper, green mask, white legend, ENIG, tented vias, no impedance service. KiCad models 10 µm mask / 35 µm copper / 1.51 mm core / 35 µm copper / 10 µm mask. This is a nominal model. JLCPCB controls actual dielectric and plating within its standard build.

[Published capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/) and [thickness guide](https://jlcpcb.com/blog/standard-pcb-thickness) inform the project settings and [custom rules](../hardware/Sprig.kicad_dru). Dimensions below are project limits in mm, with margin where practical.

| Feature | Limit or selection |
|---|---|
| Track / different-net gap | 0.20 / 0.20 minimum |
| Signal / VDD / VBUS and EPD tracks | 0.22 / 0.38 / 0.45 |
| Copper to profile | 0.50 minimum |
| Drill to copper / hole to hole | 0.25 / 0.25 minimum |
| Via diameter / drill | 0.70 / 0.30 |
| Annular width | 0.15 minimum |
| Mask expansion | 0, LDI 1:1 |
| Legend height / stroke / pad clearance | 0.80 / 0.15 / 0.15 minimum |

Load the ZIP into Gerber Viewer. Check for two copper layers, masks, legend, paste, one closed outline and the Excellon file. Confirm 17 header holes at 1 mm and four plated USB slots 0.6 × 1.2 mm overall. Bottom legend is intentionally empty. The ZIP targets bare-board fabrication. The placement file contains top-side positions in mm with negative Y. Vertical chip lands have their orientation built into the footprint. Reconcile library rotations, polarity and connector offsets with the assembler before ordering. The local check covers geometric rules, not all vendor CAM processing.

## Reference boundaries

The original work here comprises the circuit integration, project-local symbols and land patterns, placement, routing, build and test scripts, startup code and streamed artwork. J1 pad geometry follows the [KiCad USB4125 library drawing](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/master/Connector_USB.pretty/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.kicad_mod) and GCT land data.

[Paperd.ink hardware](https://docs.paperd.ink/docs/hardware/hardware/) informed the switched display domain and CS, DC, BUSY and RESET controls. Its MOSFET enable is active low. Sprig drives an active-high LDO. The [GDEY031T10](https://www.good-display.com/product/426.html) and [DESPI-C31](https://www.good-display.com/product/514.html) supply the panel and adapter design. Compare the [vendor sample](https://www.good-display.com/companyfile/2005.html) for the actual panel revision before sign-off. The UC8253 normal-temperature command sequence is informed by [GxEPD2's GDEQ031T10 driver](https://github.com/ZinggJM/GxEPD2/blob/master/src/gdeq/GxEPD2_310_GDEQ031T10.cpp). No GxEPD2 library code is linked. A change of panel requires checking its power, connector, controller, BUSY polarity, image dimensions and waveform requirements.
