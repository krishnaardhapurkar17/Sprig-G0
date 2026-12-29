"""Run from the repo root. Fails before plotting on any ERC or DRC finding."""

from pathlib import Path
import os, subprocess, zipfile, tempfile, shutil


def run(*args):
    subprocess.run([os.getenv("KICAD_CLI", "kicad-cli"), *args], check=True)


sch = "hardware/Sprig.kicad_sch"
pcb = "hardware/Sprig.kicad_pcb"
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
        "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts",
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
    assert len(files) >= 9
    with zipfile.ZipFile("fab/Sprig-B.zip", "w", zipfile.ZIP_DEFLATED) as z:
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
