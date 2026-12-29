# Sprig G0 revision C fabrication

Upload [Sprig-C.zip](Sprig-C.zip) for a 73 x 32 mm rectangular board. Select four layers, [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), 1.6 mm FR-4, 1 oz outer and 0.5 oz inner copper, green mask, white silkscreen, ENIG and tented vias. No impedance service is specified.

Check the CAM preview against the [layer PDF](../docs/copper.pdf). The order is GTL top, G1 ground, G2 always-on 3.3 V and GBL bottom. Both inner files use positive copper. Confirm the GM1 profile and Excellon file with 97 via holes, nine header holes and four plated USB slots. The bottom legend is empty.

For assembly use the [BOM](../BOM.csv) and [placement file](placement.csv) separately. Check J1 and J3 alignment, diode polarity and machine rotations in the preview. D4 changed orientation since revision B. Never mix revisions. Confirm the display flex and electrical compatibility before ordering. Vendor CAM review and physical testing are pending.
