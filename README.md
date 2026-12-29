# Sprig G0 · Revision A

A 44 × 32 mm STM32G030 development board with USB-C power, SWD, two spare GPIOs and an independently regulated e-paper port. At boot the firmware draws the leaf test card once, removes display power and blinks the red LED.

![KiCad bare board render](docs/board.png)

**Release status.** KiCad 9.0.6 ERC, PCB DRC, schematic parity and a local JLCPCB rule check pass. The compiled image was exercised with simulated peripherals. No boards were fabricated, flashed or measured. The render shows the bare PCB.

**Display deviation.** The brief calls for 3.2 inches. I could verify a matched **3.1-inch GDEY031T10 + DESPI-C31** combination. This release targets that combination. U3 and its input, output and enable network are on Sprig. The high-voltage conversion components and 25-contact flex socket are on the adapter. Exact 3.2-inch compatibility and a bare-panel boost stage on the main PCB remain open. The UC8253 command profile is based on a related GDEQ panel and needs confirmation on GDEY hardware. Do not order against an exact 3.2-inch acceptance criterion without resolving these points.

## Inspect the design

1. Clone the repository and open [Sprig.kicad_pro](hardware/Sprig.kicad_pro) with KiCad 9. Keep the local library tables and Sprig.pretty beside it. The [schematic PDF](docs/schematic.pdf) works without KiCad.
2. In PCB Editor, highlight VBUS, VDD and EPD in turn. Use B to refill both ground zones before DRC if editing. Compare J3 against the [signal map](docs/engineering.md).
3. Use the [BOM](BOM.csv), [assembly guide](docs/bring-up.md) and [fabrication archive](fab/Sprig-A.zip). The [placement export](fab/placement.csv) uses KiCad footprint origins. Check rotation and origin conventions before machine placement.
4. Review [ERC](reports/erc.txt), [base DRC](reports/drc.txt), [JLCPCB rules](reports/jlc.txt) and [firmware tests](reports/sim.txt). These are local checks. Vendor CAM review and bench qualification are pending.

## Build and check

Run from the repository root with Python 3.11+ and Zig 0.13.0 on PATH. ZIG and KICAD_CLI may also point to the executables. The firmware has no HAL or runtime dependency.

```sh
python firmware/build.py
python -m pip install unicorn==2.1.4 Pillow
python tools/sim.py
python tools/release.py
```

The build emits [ELF](firmware/sprig.elf) and [binary](firmware/sprig.bin). The emulator runs the binary and samples MOSI on SCLK rising edges. The image below is reconstructed from the transmitted bytes. Its clock and BUSY responses are synthetic. The test cannot check physical timing, waveforms, glass orientation or regulator behavior.

![Captured display data](docs/frame.png)

The release script requires KiCad 9 CLI. It runs ERC, checks a temporary copy without the custom rule file, checks the original with the additional rules, then regenerates the schematic PDF, plot archive and placement CSV.

The editable KiCad files are the release source. For a clean rebuild of the original layout use Python with NumPy to run `tools/design.py`, then run `tools/fill.py` from the repo root using KiCad 9's pcbnew Python environment before release. These two scripts overwrite manual CAD edits. Work on a branch and review any differences. The library models are project-local 2D lands with courtyards. No component STEP files are bundled.

See [engineering notes](docs/engineering.md) for reference design attribution and [bring-up](docs/bring-up.md) for wiring, programming and fault isolation.
