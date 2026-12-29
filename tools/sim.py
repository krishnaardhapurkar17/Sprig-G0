"""Exercise the real Thumb image. SysTick and the BUSY line are test doubles."""

from pathlib import Path
import struct
from unicorn import (
    Uc,
    UC_ARCH_ARM,
    UC_MODE_THUMB,
    UC_MODE_MCLASS,
    UC_HOOK_MEM_READ,
    UC_HOOK_MEM_WRITE,
)
from unicorn.arm_const import UC_ARM_REG_SP
import hashlib

image = Path("firmware/sprig.bin").read_bytes()
sp, pc = struct.unpack_from("<II", image)
assert pc == struct.unpack_from("<I", Path("firmware/sprig.elf").read_bytes(), 24)[0]


def test(stuck):
    m = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    for a, n in [
        (0x8000000, 32768),
        (0x20000000, 8192),
        (0x40021000, 4096),
        (0x50000000, 4096),
        (0xE000E000, 4096),
    ]:
        m.mem_map(a, n)
    m.mem_write(0x8000000, image)
    m.reg_write(UC_ARM_REG_SP, sp)
    m.mem_write(0x50000000, struct.pack("<I", 0xEBFFFFFF))
    out = ticks = word = bits = busy = 0
    tx = []
    led = []
    en = []

    def write(m, access, addr, size, v, user):
        nonlocal out, ticks, word, bits, busy
        old = out
        out = (out | v & 65535) & ~(v >> 16)
        if (old ^ out) & 2:
            en.append(out & 2)
            if not out & 2:
                mode = int.from_bytes(m.mem_read(0x50000000, 4), "little")
                assert all(mode >> (i * 2) & 3 == 3 for i in (4, 5, 6, 7, 11, 12))
        if (old ^ out) & 1:
            led.append(ticks)
            if len(led) == 5:
                m.emu_stop()
        if out & 4096 and not old & 4096:
            assert out & 2 and not out & 128 and out & 32
            word = 2 * word + ((out >> 11) & 1)
            bits += 1
            if bits == 8:
                if out & 64:
                    tx[-1][1].append(word)
                else:
                    tx.append((word, bytearray()))
                    if word == 18:
                        busy = 4
                word = bits = 0

    def read(m, access, addr, size, v, user):
        nonlocal ticks, busy
        if addr == 0xE000E010:
            ticks += 1
            m.mem_write(addr, struct.pack("<I", 0x10005))
        else:
            m.mem_write(addr, struct.pack("<I", 0 if stuck or busy else 16))
            busy = max(0, busy - 1)

    m.hook_add(UC_HOOK_MEM_WRITE, write, begin=0x50000018, end=0x50000018)
    for a in (0xE000E010, 0x50000010):
        m.hook_add(UC_HOOK_MEM_READ, read, begin=a, end=a)
    m.emu_start(pc, 0, count=30000000)
    assert en == [2, 0] and len(led) == 5 and bits == 0, (en, led, bits)
    assert led[-1] - led[-2] == (126 if stuck else 501)
    if stuck:
        assert tx == [] and ticks >= 10000
        print("PASS busy held low, timeout, rail off, fast LED")
        return
    assert [c for c, d in tx] == [0, 16, 19, 80, 4, 18, 2, 7]
    assert tx[0][1] == bytes([31, 13]) and tx[-1][1] == bytes([165])
    assert tx[1][1] == bytes([255]) * 9600
    raw = tx[2][1]
    assert len(raw) == 9600 and 0 < raw.count(0) < 9600
    print("PASS full update, 2 x 9600 bytes, analog bus release, rail off, normal LED")
    print("SPI image SHA256", hashlib.sha256(raw).hexdigest())
    from PIL import Image

    Image.frombytes("1", (240, 320), bytes(raw)).save("docs/frame.png")


test(True)
test(False)
