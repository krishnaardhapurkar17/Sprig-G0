"""Run the linked binary with synthetic peripheral status and Sleep wakeups."""

from pathlib import Path
import struct, hashlib
from unicorn import (
    Uc,
    UC_ARCH_ARM,
    UC_MODE_THUMB,
    UC_MODE_MCLASS,
    UC_HOOK_MEM_READ,
    UC_HOOK_MEM_WRITE,
)
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_PC
from PIL import Image

image = Path("firmware/sprig.bin").read_bytes()
sp, pc = struct.unpack_from("<II", image)
assert pc == struct.unpack_from("<I", Path("firmware/sprig.elf").read_bytes(), 24)[0]
assert struct.unpack_from("<I", image, 60)[0] & 1
lines = []


def test(case):
    m = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    for a, n in [
        (0x8000000, 32768),
        (0x20000000, 8192),
        (0x40000000, 0x22000),
        (0x50000000, 4096),
        (0xE000E000, 4096),
    ]:
        m.mem_map(a, n)
    m.mem_write(0x8000000, image)
    m.reg_write(UC_ARM_REG_SP, sp)

    def set32(addr, v):
        m.mem_write(addr, struct.pack("<I", v))

    def get(addr):
        return int.from_bytes(m.mem_read(addr, 4), "little")

    set32(0x50000000, 0xEBFFFFFF)
    set32(0x50000800, 0xFFFFFFFF)
    set32(0x40021060, (case == "watchdog") << 29)
    set32(0x4000441C, 128)
    set32(0x40013008, 2)
    out = busy = ticks = idle = 0
    tx = []
    led = []
    en = []
    wd = []
    log = bytearray()

    def write(m, access, addr, size, v, user):
        nonlocal out, busy
        if addr == 0x40003000:
            wd.append(v)
            return
        if addr == 0x40004428:
            log.append(v)
            return
        if addr == 0x4001300C:
            assert size == 1 and out & 2 and not out & 2048 and out & 4096
            assert get(0x40013000) == 0xC35C and get(0x40013004) == 0x700
            if out & 64:
                tx[-1][1].append(v)
            else:
                tx.append((v, bytearray()))
                if v == 18 and case != "high":
                    busy = 4
            return
        old = out
        out = (out | v & 65535) & ~(v >> 16)
        if (old ^ out) & 2:
            en.append(out & 2)
            if not out & 2:
                assert not get(0x40013000)
                assert all(
                    get(0x50000000) >> (2 * i) & 3 == 3 for i in (4, 5, 6, 7, 11, 12)
                )
        if (old ^ out) & 1:
            led.append(idle)

    def read(m, access, addr, size, v, user):
        nonlocal ticks, busy
        if addr == 0xE000E010:
            ticks += 1
            set32(addr, 0x10005)
        else:
            set32(addr, 0 if case == "low" or busy else 16)
            if case != "refresh_timeout":
                busy = max(0, busy - 1)

    for a in (0x40003000, 0x40004428, 0x4001300C, 0x50000018):
        m.hook_add(UC_HOOK_MEM_WRITE, write, begin=a, end=a)
    for a in (0xE000E010, 0x50000010):
        m.hook_add(UC_HOOK_MEM_READ, read, begin=a, end=a)
    # Unicorn returns after WFI. Resume at the following instruction on each synthetic tick.
    start = pc
    for idle in range(152 if case == "button" else 46):
        set32(
            0x50000810,
            0 if case == "button" and (idle == 123 or idle >= 129) else 32768,
        )
        m.emu_start(start, 0, count=30000000)
        resume = m.reg_read(UC_ARM_REG_PC)
        assert bytes(m.mem_read(resume - 2, 2)) == b"\x30\xbf", hex(resume)
        start = resume | 1
    assert get(0xE000E014) == 399999 and get(0xE000E010) == 7
    assert get(0x50000020) == 0x1100 and get(0x4000440C) == 139
    assert wd[:2] == [0xCCCC, 0x5555] and wd.count(0xAAAA) > idle
    assert not out & 2
    assert led[2] - led[1] == (20 if case in ("button", "ok") else 5)
    if case == "watchdog":
        assert b"Watchdog reset" in log and not en and not tx
    elif case in ("low", "high", "refresh_timeout"):
        assert b"BUSY timeout" in log and en == [2, 0]
        assert not tx if case == "low" else tx[-1][0] == 18
        if case != "high":
            assert ticks >= 10000
    else:
        count = 2 if case == "button" else 1
        assert en == [2, 0] * count and log.count(b"BUSY cycle OK") == count
        assert [v for v, d in tx] == [0, 16, 19, 80, 4, 18, 2, 7] * count
        assert tx[0][1] == bytes([31, 13]) and tx[-1][1] == bytes([165])
        assert tx[1][1] == bytes([255]) * 9600
        raw = bytes(tx[2][1])
        assert (
            hashlib.sha256(raw).hexdigest()
            == "7c4a2603348424d28c0f7aea62d3bde2c000df33c2a61fce61d0d17b931d71c9"
        )
        Image.frombytes("1", (240, 320), raw).save("docs/frame.png")
    lines.append(
        f"PASS {case} | SPI1 writes {sum(len(d)+1 for _,d in tx)} | UART {log.decode().splitlines()} | EPD off | WFI"
    )
    print(lines[-1])


for case in ("low", "ok", "high", "refresh_timeout", "button", "watchdog"):
    test(case)
Path("reports/sim.txt").write_text("\n".join(lines) + "\n")
