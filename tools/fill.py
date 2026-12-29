import pcbnew as pcb

path = "hardware/Sprig.kicad_pcb"
b = pcb.LoadBoard(path)
pcb.ZONE_FILLER(b).Fill(b.Zones())
pcb.SaveBoard(path, b)
