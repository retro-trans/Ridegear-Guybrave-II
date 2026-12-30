"""Execute the patched PS1 renderer and compare every tile with a reference."""

import struct
from pathlib import Path
from PIL import Image
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32
from unicorn.mips_const import (
    UC_MIPS_REG_A0,
    UC_MIPS_REG_A1,
    UC_MIPS_REG_SP,
    UC_MIPS_REG_RA,
)
import vwf


def simulate():
    exe = vwf.patch(Path("work/source/1/SLPS_016.43").read_bytes())
    vm = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32)
    vm.mem_map(0, 0x200000)
    vm.mem_write(0xF800, bytes(exe))
    pal = struct.unpack_from("<16H", exe, 0x85654 - 0xF800)
    colors = [tuple(((v >> k) & 31) * 255 // 31 for k in (0, 5, 10)) for v in pal]
    # Run the normal dialogue tint setup, including both branch delay
    # slots. The selected and disabled paths have separate lighting.
    from unicorn.mips_const import UC_MIPS_REG_T4, UC_MIPS_REG_T8

    vm.reg_write(UC_MIPS_REG_SP, 0x80120000)
    vm.reg_write(UC_MIPS_REG_T4, 128)
    vm.reg_write(UC_MIPS_REG_T8, 0)
    for entry in (0x8003EE5C, 0x8003EEAC):
        vm.mem_write(0x120010, bytes(12))
        vm.emu_start(entry, 0x8003EED0, count=32)
        assert vm.mem_read(0x120010, 3) == bytes([128] * 3)
        assert vm.mem_read(0x120018, 3) == bytes([128] * 3)
    rows = [
        "Main Weapon   Machine Gun",
        "Select a memory card slot.",
        "MWATVXY % @ mwww   0123456789",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "abcdefghijklmnopqrstuvwxyz",
        "!\"#$%&'()*+,-./:;<=>?@[\\]^_~`{|}",
        "Brave!  Gear Bay    Dr. Kemoo",
        "They're searching the area.",
    ]
    rows += [c * 32 for c in map(chr, range(32, 127))]
    # Each printable ASCII pair begins on a cell boundary once.
    pairs = "".join(chr(a) + chr(b) for a in range(32, 127) for b in range(32, 127))
    rows.extend(pairs[i : i + 32] for i in range(0, len(pairs), 32))
    import build, re

    lines = {
        line
        for data, _ in build.translations().values()
        for line in re.findall(
            rb"[\x82-\xff]+",
            re.sub(rb"T....|G.|D.", b" ", data.split(b"e\n", 1)[0], flags=re.S),
        )
        if any(130 <= x < 160 for x in line)
    }
    print(len(lines), "unique packed rows")
    rows.extend(sorted(lines))
    sheet = Image.new("RGB", (256, 9 * 18), (39, 65, 120))
    for n, line in enumerate(rows):
        data = line if isinstance(line, bytes) else vwf.encode(line)
        assert len(data) <= 32 and len(data) % 2 == 0, data
        vm.mem_write(0x110000, data)
        vm.mem_write(0x120000, b"\xaa" * 2080)
        expected = bytearray(128 * (len(data) // 2))
        x = 0
        for i in range(0, len(data), 2):
            for c in vwf.expand(data[i : i + 2]):
                off = (c - 160) * 16
                for y, mask in enumerate(vwf.F[off + 1 : off + 16]):
                    for j in range(7):
                        if not mask & (1 << j):
                            continue
                        for shift, ink in [
                            (1, 4),
                            (0, 1),
                        ]:
                            tile, u = divmod(x + j + shift, 15)
                            assert tile <= i // 2 and y + shift < 16
                            addr = tile * 128 + (y + shift) * 8 + u // 2
                            bit = 4 * (u % 2)
                            expected[addr] = (expected[addr] & ~(15 << bit)) | (
                                ink << bit
                            )
                            if n < 8:
                                sheet.putpixel(
                                    (8 + x + j + shift, 6 + n * 18 + y + shift),
                                    colors[ink],
                                )
                x += vwf.F[off]
            vm.reg_write(UC_MIPS_REG_A0, 0x80110000 + i)
            vm.reg_write(UC_MIPS_REG_A1, 0x80120010 + 64 * i)
            vm.reg_write(UC_MIPS_REG_SP, 0x80120000)
            vm.reg_write(UC_MIPS_REG_RA, 0x80010000)
            vm.emu_start(0x8003D634, 0x80010000, count=100000)
        diffs = [
            (k, a, b)
            for k, (a, b) in enumerate(
                zip(vm.mem_read(0x120010, len(expected)), expected)
            )
            if a != b
        ]
        if diffs:
            print(diffs[:20])
        assert vm.mem_read(0x120000, 2080) == b"\xaa" * 16 + expected + b"\xaa" * (
            2064 - len(expected)
        ), line
    sheet.resize((768, 486), Image.Resampling.NEAREST).save(
        "work/ui/fusion-simulation.png"
    )
    print(len(rows), "rows matched with guard bytes intact")


if __name__ == "__main__":
    simulate()
