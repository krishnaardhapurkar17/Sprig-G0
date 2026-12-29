import os, subprocess, struct
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
zig = os.environ.get("ZIG", "zig")
subprocess.run(
    [
        zig,
        "cc",
        "-target",
        "thumb-freestanding-eabi",
        "-mcpu=cortex_m0plus",
        "-Oz",
        "-nostdlib",
        "-ffreestanding",
        "-Wall",
        "-Werror",
        "-Tmemory.ld",
        "main.c",
        "-o",
        "sprig.elf",
    ],
    check=True,
)
subprocess.run([zig, "objcopy", "-O", "binary", "sprig.elf", "sprig.bin"], check=True)
image = Path("sprig.bin").read_bytes()
sp, pc = struct.unpack_from("<II", image)
assert (
    sp == 0x20002000
    and pc & 1
    and 0x080000C0 <= pc < 0x08000000 + len(image) <= 0x08008000
)
print(f"{len(image)} bytes, MSP {sp:#x}, reset {pc:#x}")
