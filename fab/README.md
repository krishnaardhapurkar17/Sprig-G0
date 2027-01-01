# Sprig G0 D · Fabrication and assembly

Submit [Sprig-D.zip](Sprig-D.zip) for an 87 × 32 mm, 1.6 mm FR-4 board. Choose [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), 1 oz outer and 0.5 oz inner copper, ENIG, green mask, white legend and tented vias. No impedance service is specified.

Verify the [plots](../docs/copper.pdf) against CAM. GTL is top, G1 continuous ground, G2 always-on 3.3 V and GBL bottom. Both inner layers are positive. The GM1 profile contains the perimeter and four 2.7 mm routed mounting holes for M2.5 hardware. Their centers measured from the upper left, positive down, are (4,3.5), (4,28.5), (55,4) and (55,27) mm. Use insulating hardware and check head clearance. Confirm 110 plated 0.30 mm via holes, nine 1 mm header holes and four plated 0.6 × 1.2 mm USB slots in the Excellon data.

Use the [assembly BOM](assembly-bom.csv) with [CPL](cpl.csv) for 45 top-side components including J1 with hand-finished shell stakes. The [raw placement export](placement.csv) also includes J2 and J4, installed manually. The [full BOM](../BOM.csv) includes the external display. Fourteen test pads and three exposed fiducials require no components or paste.

Coordinates use the KiCad origin with negative Y. The CPL applies a minus 90 degree correction for vertical passive footprints. Before ordering, map manufacturer parts to available stock, check feeder rotations and offsets against the [assembly drawing](../docs/assembly.pdf), particularly USB-C, FPC, Q1 and D1 through D4. D4 has its cathode on the right. Check the flex mating side, latch access, thickness and pad orientation with a sample. Confirm the routed holes and fiducials in the vendor viewer. This release has no vendor CAM or first-article sign-off.
