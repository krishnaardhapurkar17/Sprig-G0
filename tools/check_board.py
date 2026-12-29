"""Independent connector map and local STEP coverage check (sexpdata 1.0.2)."""

from pathlib import Path
import csv, zipfile
import sexpdata as sex


def children(node, name):
    return [x for x in node if isinstance(x, list) and str(x[0]) == name]


def field(node, name):
    return children(node, name)[0][1]


root = Path("hardware")
board = sex.loads((root / "Sprig.kicad_pcb").read_text())
footprints = children(board, "footprint")
refs = {children(f, "property")[0][2]: f for f in footprints}
positions = {row["Ref"] for row in csv.DictReader(open("fab/placement.csv"))}
assert set(refs) == positions and len(refs) == 39
for f in footprints:
    model = field(f, "model")
    assert model.startswith("${KIPRJMOD}/models/")
    assert (root / "models" / Path(model).name).read_bytes().startswith(b"ISO-10303-21")
    local = sex.loads(
        (root / "Sprig.pretty" / (f[1].split(":")[1] + ".kicad_mod")).read_text()
    )
    assert field(local, "model") == model


def check(ref, names):
    actual = {p[1]: children(p, "net")[0][2] for p in children(refs[ref], "pad")}
    for i, n in enumerate(names.split(), 1):
        net = actual[str(i)]
        assert net.startswith("unconnected-") if n == "-" else net == "/" + n, (
            ref,
            i,
            n,
            net,
        )


check(
    "J3",
    "- GDR RESE VGL VGH - - GND BUSY RST DC CS CLK MOSI EPD EPD GND CORE VPP VSH PREVGH VSL PREVGL VCOM -",
)
check("Q1", "GDR RESE SW")
check("R7", "RESE GND")
check("L1", "EPD SW")
check("C8", "SW FLY")
check("D2", "FLY PREVGL")
check("D3", "GND FLY")
check("D4", "PREVGH SW")
for i, n in enumerate("EPD PREVGH VGL VGH EPD CORE VPP VSH VSL PREVGL VCOM".split(), 9):
    check("C" + str(i), n + " GND")
with zipfile.ZipFile("fab/Sprig-B.zip") as z:
    assert z.testzip() is None
    drill = z.read("Sprig.drl")
    assert drill.count(b"M15") == 4
print(
    "PASS 39 placements with local STEP + footprint files, 25 flex contacts, converter net map and fabrication ZIP with four slots"
)
