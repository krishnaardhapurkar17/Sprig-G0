# Sprig G0 · Revision B

A 73 × 32 mm STM32G030 development board with USB-C power, SWD, two spare GPIOs and an independently regulated e-paper port. At boot the firmware draws the leaf test card once, removes display power and blinks the red LED.

![KiCad populated PCB render](docs/board.png)

**Release status.** KiCad 9.0.6 ERC, PCB DRC, schematic parity and a local JLCPCB rule check pass. The compiled image was exercised with simulated peripherals. No boards were fabricated, flashed or measured. The render uses local STEP models for all 39 placements. The separate glass and ribbon are outside the model.

**Exact size unresolved.** The design brief requires a 3.2-inch E-ink panel. I could not establish a verifiable part number, mechanical drawing and drive specification for that size. Revision B is a prototype for the documented **3.1-inch Good Display GDEY031T10**. It cannot be signed off as a 3.2-inch design. The firmware profile derives from the related GDEQ031T10 and requires bench validation with the actual glass revision.

**Direct display connection.** J3 accepts a 25-contact, 0.30 mm flex. U3, Q1, L1, D2–D4, R6–R7 and C8–C19 implement the switched supply, positive and negative bias network and reservoir capacitors on this PCB. No adapter is used. Check contact face, pin 1 and flex thickness against the ordered panel and J3 before release. Never plug the former SPI harness into this revision.

**3D inspection.** Extract the entire folder. Open the board in KiCad and press Alt+3. Keep [the STEP library](hardware/models) in place. The [assembled STEP export](docs/Sprig-B.step) is also available for mechanical review.

## Inspect the design

1. Clone the repository and open [Sprig.kicad_pro](hardware/Sprig.kicad_pro) with KiCad 9. Keep the local library tables and Sprig.pretty beside it. The [schematic PDF](docs/schematic.pdf) works without KiCad.
2. In PCB Editor, highlight VBUS, VDD and EPD in turn. Use B to refill both ground zones before DRC if editing. Compare J3 against the [signal map](docs/engineering.md).
3. Use the [BOM](BOM.csv), [assembly guide](docs/bring-up.md) and [fabrication archive](fab/Sprig-B.zip). The [placement export](fab/placement.csv) uses KiCad footprint origins. Check rotation and origin conventions before machine placement.
4. Review [ERC](reports/erc.txt), [base DRC](reports/drc.txt), [JLCPCB rules](reports/jlc.txt) and [firmware tests](reports/sim.txt). These are local checks. Vendor CAM review and bench qualification are pending.

## Build and check

Run from the repository root with Python 3.11+ and Zig 0.13.0 on PATH. ZIG and KICAD_CLI may also point to the executables. The firmware has no HAL or runtime dependency.

```sh
python firmware/build.py
python -m pip install unicorn==2.1.4 Pillow sexpdata==1.0.2
python tools/sim.py
python tools/release.py
python tools/check_board.py
```

The build emits [ELF](firmware/sprig.elf) and [binary](firmware/sprig.bin). The emulator runs the binary and samples MOSI on SCLK rising edges. The image below is reconstructed from the transmitted bytes. Its clock and BUSY responses are synthetic. The test cannot check physical timing, waveforms, glass orientation or regulator behavior.

![Captured display data](docs/frame.png)

The release script requires KiCad 9 CLI. It runs ERC, checks a temporary copy without the custom rule file, checks the original with the additional rules, then regenerates the schematic PDF, plot archive and placement CSV.

The editable KiCad files are the release source. For a clean rebuild of the original layout use Python with NumPy to run `tools/design.py`, then run `tools/fill.py` from the repo root using KiCad 9's pcbnew Python environment before release. These two scripts overwrite manual CAD edits. Work on a branch and review any differences. Each local footprint references a model under ${KIPRJMOD}/models. See [model provenance](hardware/models/README.md).

See [engineering notes](docs/engineering.md) for reference design attribution and [bring-up](docs/bring-up.md) for wiring, programming and fault isolation.

