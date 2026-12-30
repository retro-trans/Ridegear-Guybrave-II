from disc import *
from capstone import *

base = 0x8000F800
b = next(Path("work/source/1").glob("SLPS*")).read_bytes()


def dis(a, n):
    for i in Cs(CS_ARCH_MIPS, CS_MODE_MIPS32).disasm(b[a - base : a - base + 4 * n], a):
        print("%05x" % (i.address & 0xFFFFF), i.mnemonic, i.op_str)


def refs(a):
    import re

    print(
        [
            hex(m.start() + base)
            for m in re.finditer(
                re.escape(struct.pack("<I", 0xC000000 | ((a >> 2) & 0x3FFFFFF))), b
            )
        ]
    )


if __name__ == "__main__":
    dis(int(sys.argv[1], 16), int(sys.argv[2]))
