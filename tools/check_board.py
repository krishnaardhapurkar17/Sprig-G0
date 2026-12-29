"""Independent connector map and local STEP coverage check (sexpdata 1.0.2)."""

from pathlib import Path
import csv, zipfile, json, re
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
    actual = {
        p[1]: nets[0][-1]
        for p in children(refs[ref], "pad")
        if (nets := children(p, "net"))
    }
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

# Verify plane topology on the saved, refilled board and CAM file identities.
messages = []
planes = {"In1.Cu": "/GND", "In2.Cu": "/VDD"}
stack = children(children(board, "setup")[0], "stackup")[0]
materials = children(stack, "layer")
assert [a[1] for a in materials if field(a, "type") == "copper"] == [
    "F.Cu",
    *planes,
    "B.Cu",
]
assert [
    field(a, "thickness")
    for a in materials
    if field(a, "type") in ("copper", "prepreg", "core")
] == [0.035, 0.2104, 0.0152, 1.065, 0.0152, 0.2104, 0.035]
for track in children(board, "segment") + children(board, "arc"):
    assert field(track, "layer") in ("F.Cu", "B.Cu")
for layer, rail in planes.items():
    (zone,) = [a for a in children(board, "zone") if field(a, "layer") == layer]
    assert field(zone, "net") == rail
    (polygon,) = children(zone, "filled_polygon")
    xy = [a[1:] for a in children(children(polygon, "pts")[0], "xy")]
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(xy, xy[1:] + xy[:1]))) / 2
    # Exclude the specified 0.50 mm copper setback along each edge.
    for coords, extent in zip(zip(*xy), (72, 31)):
        assert abs(max(coords) - min(coords) - extent) < 0.01
    assert area > 0.90 * 72 * 31
    messages.append(
        f"PASS {layer} {rail}: one contiguous fill, {area:.1f} mm^2 polygon, zero signal tracks"
    )
vias = children(board, "via")
assert all(children(x, "layers")[0][1:] == ["F.Cu", "B.Cu"] for x in vias)
for n in planes.values():
    count = sum(field(x, "net") == n for x in vias)
    assert count >= 3
    messages.append(f"PASS {n} has {count} through vias")
assert (
    float(
        next(
            row["Rot"]
            for row in csv.DictReader(open("fab/placement.csv"))
            if row["Ref"] == "D4"
        )
    )
    % 360
    == 180
)
check("U2", "VBUS GND VBUS - VDD")
check("U3", "VBUS GND ENABLE - EPD")
check("C5", "VDD GND")
with zipfile.ZipFile("fab/Sprig-C.zip") as z:
    assert z.testzip() is None
    job = json.loads(z.read("Sprig-job.gbrjob"))
    assert job["GeneralSpecs"]["LayerNumber"] == 4
    assert job["GeneralSpecs"]["ProjectId"]["Revision"] == "C"
    for suffix, tag in [
        ("F_Cu.gtl", "L1,Top"),
        ("In1_Cu.g1", "L2,Inr"),
        ("In2_Cu.g2", "L3,Inr"),
        ("B_Cu.gbl", "L4,Bot"),
    ]:
        data = z.read("Sprig-" + suffix).decode()
        assert "TF.FileFunction,Copper," + tag in data and "G36*" in data
        if tag.startswith("L2"):
            assert "TO.N,/GND*" in data
        if tag.startswith("L3"):
            assert "TO.N,/VDD*" in data
    for ext in ("gts", "gbs", "gbo", "gto", "gtp", "gm1"):
        assert any(f.endswith("." + ext) for f in z.namelist())
    drill = z.read("Sprig.drl").decode()
    assert drill.count("M15") == 4 and "MixedPlating,1,4" in drill
    assert sum(line.startswith("X") for line in drill.splitlines()) == len(vias) + 9
    messages.append(
        f"PASS four copper layers in physical order, {len(vias)} via drills, nine header drills and four plated slots"
    )
messages.append(
    "PASS 39 placements and local STEP references, D4 orientation, 25 flex contacts and bias net map"
)
print(*messages, sep=chr(10))
Path("reports/board.txt").write_text(chr(10).join(messages) + chr(10))
