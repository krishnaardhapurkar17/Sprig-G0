# Sprig G0 · Revision D

An 87 × 32 mm four-layer STM32G030F6P6 development board with a direct [3.1-inch GDEY031T10](https://www.good-display.com/product/426.html) connection, onboard display power, USB-C power input, SWD and UART.

![Revision D populated PCB](docs/board.png)

**Prototype release.** Local KiCad 10.0.6 ERC, both DRC configurations, parity and the six firmware simulations pass. No physical board or panel has been tested. The UC8253 initialization is derived from a related GDEQ031T10 profile. Confirm it against the [supplier sample](https://www.good-display.com/companyfile/2005.html) and the purchased flex and glass revision. Verify the bias rails and review vendor CAM before production.

## Inspect

1. Clone or extract the entire project. Open [Sprig.kicad_pro](hardware/Sprig.kicad_pro) in KiCad 10. Keep local library tables, footprints and models alongside it. Press Alt+3 in PCB Editor or open the [assembly STEP](docs/Sprig-D.step). The external glass and ribbon are outside this model.
2. Inspect the [schematic](docs/schematic.pdf), [four copper layers](docs/copper.pdf), [assembly drawing](docs/assembly.pdf) and [design calculations](docs/engineering.md). L2 carries GND and L3 carries always-on VDD. USB5 and EPD use the outer layers.
3. Review the [BOM](BOM.csv), [fabrication instructions](fab/README.md), [Gerbers and drill](fab/Sprig-D.zip) and [bench procedure](docs/bring-up.md). Use only Revision D firmware with this pin map.
4. See [ERC](reports/erc.txt), [base DRC](reports/drc.txt), [custom JLCPCB rules](reports/jlc.txt), [board checks](reports/board.txt) and [simulation results](reports/sim.txt).

## Operate

Power J1 with regulated 5 V. Program via J2 SWD. J4 provides USART2 at 115200 8N1. The MCU writes a 240 × 320 monochrome image using SPI1 at 1 MHz, releases the bus, removes display power and enters interrupt-driven Sleep between 25 ms ticks. The LED blinks at 1 Hz after a completed BUSY cycle or 4 Hz on error. Press SW2 after the three-second cooldown to refresh. SW1 resets the MCU.

An independent watchdog uses LSI divided by 64 and a reload of 999 for roughly two seconds at 32 kHz. A watchdog reboot leaves the display off until USER is pressed. Timed waits service the watchdog. A stalled SPI or UART transfer does not. Sleep reduces CPU activity while retaining the heartbeat. Measure system power on R8 and R9 before estimating energy use.

![Image reconstructed from SPI1 data writes](docs/frame.png)

## Reproduce

Use Python 3.11 or 3.12, Zig 0.13.0 and KiCad CLI 10.0.6. Set ZIG and KICAD_CLI to full paths if needed. Run in the repository root.

```sh
python -m pip install unicorn==2.1.4 Pillow sexpdata==1.0.2
python firmware/build.py
python tools/sim.py
python tools/release.py
```

The [ELF](firmware/sprig.elf) and [binary](firmware/sprig.bin) are included. Unicorn runs the linked code using simulated status registers, GPIO inputs and wakeups. The tests verify byte order, image hash, power shutdown, LED cadence, button behavior and watchdog reset handling. They cannot establish actual peripheral timing, current or optical performance.

The editable CAD files are authoritative. The release script refills and saves copper, checks ERC and DRC, plots fabrication and assembly files, creates the render and STEP, and verifies the results. The separate NumPy layout generator in tools/design.py overwrites manual CAD edits. Use it only in a disposable checkout followed by the release script. See [model credits](hardware/models/README.md).

[GitHub Actions](.github/workflows/verify.yml) checks pushes to main and pull requests. A rev-* tag also publishes a prototype release after successful checks. Regenerate the outputs locally and review them before tagging.

