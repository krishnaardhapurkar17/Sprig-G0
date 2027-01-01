"""Run from the repo root. Fails before plotting on any ERC or DRC finding."""

from pathlib import Path
import csv, sys, os, subprocess, zipfile, tempfile, shutil


def run(*args):
    subprocess.run([os.getenv("KICAD_CLI", "kicad-cli"), *args], check=True)


sch = "hardware/Sprig.kicad_sch"
pcb = "hardware/Sprig.kicad_pcb"
run(
    "pcb",
    "drc",
    "--refill-zones",
    "--save-board",
    "--all-track-errors",
    "--schematic-parity",
    "--exit-code-violations",
    "-o",
    "reports/jlc.txt",
    pcb,
)
run("sch", "erc", "--exit-code-violations", "-o", "reports/erc.txt", sch)
with tempfile.TemporaryDirectory() as td:
    for f in Path("hardware").iterdir():
        if (
            f.suffix
            in (".kicad_pcb", ".kicad_pro", ".kicad_sch", ".kicad_sym", ".pretty")
            or f.name == "models"
            or "lib-table" in f.name
        ):
            (shutil.copytree if f.is_dir() else shutil.copy)(f, Path(td) / f.name)
    for path, name in [(str(Path(td) / "Sprig.kicad_pcb"), "drc"), (pcb, "jlc")]:
        run(
            "pcb",
            "drc",
            "--exit-code-violations",
            "--all-track-errors",
            "--schematic-parity",
            "-o",
            f"reports/{name}.txt",
            path,
        )
run("sch", "export", "pdf", "-o", "docs/schematic.pdf", sch)
with tempfile.TemporaryDirectory() as td:
    run(
        "pcb",
        "export",
        "gerbers",
        "--layers",
        "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts",
        "-o",
        td + os.sep,
        pcb,
    )
    run(
        "pcb",
        "export",
        "drill",
        "--excellon-units",
        "mm",
        "--excellon-oval-format",
        "route",
        "-o",
        td + os.sep,
        pcb,
    )
    files = sorted(Path(td).iterdir())
    assert len(files) >= 12
    with zipfile.ZipFile("fab/Sprig-D.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
run(
    "pcb",
    "export",
    "pos",
    "--format",
    "csv",
    "--units",
    "mm",
    "--side",
    "front",
    "-o",
    "fab/placement.csv",
    pcb,
)

run(
    "pcb",
    "export",
    "pdf",
    "--mode-multipage",
    "--scale",
    "0",
    "--layers",
    "F.Cu,In1.Cu,In2.Cu,B.Cu",
    "--common-layers",
    "Edge.Cuts",
    "-o",
    "docs/copper.pdf",
    pcb,
)
run(
    "pcb",
    "export",
    "pdf",
    "--layers",
    "F.Silkscreen,F.Mask,F.Courtyard,Edge.Cuts",
    "--black-and-white",
    "--scale",
    "0",
    "-o",
    "docs/assembly.pdf",
    pcb,
)
with open("fab/placement.csv") as f:
    placed = {r["Ref"]: r for r in csv.DictReader(f)}
with open("BOM.csv") as f, open("fab/assembly-bom.csv", "w", newline="") as out, open(
    "fab/cpl.csv", "w", newline=""
) as cpl:
    b = csv.writer(out)
    c = csv.writer(cpl)
    b.writerow(["Comment", "Designator", "Footprint", "Manufacturer part", "Quantity"])
    c.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    fitted = set()
    for row in list(csv.reader(f))[1:]:
        refs, qty, val, part, pkg = row
        if pkg == "external":
            continue
        assert int(qty) == len(refs.split())
        fitted.update(refs.split())
        if pkg.startswith("Header"):
            continue
        b.writerow([val, ",".join(refs.split()), pkg, part, qty])
        for ref in refs.split():
            r = placed[ref]
            angle = float(r["Rot"]) - (90 if r["Package"].endswith("V") else 0)
            c.writerow([ref, r["PosX"] + "mm", r["PosY"] + "mm", "Top", angle % 360])
    assert fitted == set(placed)
run("pcb", "export", "step", "--force", "-o", "docs/Sprig-D.step", pcb)
run(
    "pcb",
    "render",
    "--quality",
    "high",
    "--width",
    "1550",
    "--height",
    "850",
    "--zoom",
    "1.52",
    "--rotate",
    "30,0,-8",
    "--perspective",
    "--background",
    "opaque",
    "-o",
    "docs/board.png",
    pcb,
)

subprocess.run([sys.executable, "tools/check_board.py"], check=True)
