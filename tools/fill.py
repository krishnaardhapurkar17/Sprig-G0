"""Refill and save the board from the repository root using KiCad 10."""
import os
import subprocess

subprocess.run([
    os.getenv("KICAD_CLI", "kicad-cli"), "pcb", "drc", "--refill-zones",
    "--save-board", "--exit-code-violations", "-o", "reports/jlc.txt",
    "hardware/Sprig.kicad_pcb",
], check=True)
