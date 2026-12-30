from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import struct
from keystone import *


# Encode two Latin bytes per engine cell. 0xff is a zero-width pad.
def fusion(size=12):
    return ImageFont.truetype(
        f"tools/font/fusion{size}/fusion-pixel-{size}px-proportional-latin.otf", size
    )


def font():
    f = fusion()
    out = bytearray()
    for i in range(32, 128):
        if i in (32, 127):
            out += bytes([4 if i == 32 else 0]) + bytes(15)
            continue
        im = Image.new("L", (24, 18))
        ImageDraw.Draw(im).text((1, -2), chr(i), fill=255, font=f)
        im = im.point(lambda p: 255 if p >= 128 else 0)
        x, top, z, bottom = im.getbbox()
        assert bottom <= 15
        # Preserve the center stem when condensing odd-width capitals.
        # Each pair including interletter spaces must fit 15 columns.
        # Compact variants for the dense diagonals where dropping a
        # single column loses part of the original stroke.
        compact = {
            "W": [17, 17, 17, 17, 21, 21, 21, 21, 10],
            "M": [17, 17, 27, 27, 21, 21, 17, 17, 17],
            "w": [17, 17, 21, 21, 21, 10],
            "m": [11, 21, 21, 21, 21, 21],
            "%": [18, 21, 10, 8, 4, 2, 10, 21, 9],
            "@": [14, 17, 29, 21, 21, 21, 13, 1, 14],
        }
        if chr(i) in compact:
            rows = compact[chr(i)]
            out += bytes([6]) + bytes(top) + bytes(rows) + bytes(15 - top - len(rows))
            continue
        if z - x > 6:
            mapping = (0, 0, 1, 2, 3, 4, 4)
            assert len(mapping) == z - x
            small = Image.new("L", (max(mapping) + 1, 15))
            for j, dest in enumerate(mapping):
                for y in range(15):
                    if im.getpixel((x + j, y)):
                        small.putpixel((dest, y), 255)
            im = small
        else:
            im = im.crop((x, 0, z, 15))
        w = im.width
        bits = bytes(
            sum(bool(im.getpixel((j, y))) << j for j in range(w)) for y in range(15)
        )
        assert any(bits), chr(i)
        out += bytes([w + 1]) + bits
    return out


F = font()


def encode(s):
    b = bytes(ord(c) + 128 for c in s)
    assert all(160 <= c <= 254 for c in b)
    return b + b"\xff" * (len(b) % 2)


def width(b):
    return sum(F[(c - 160) * 16] for c in b)


def preview(lines, path):
    im = Image.new("RGB", (320, 240), (18, 20, 39))
    for row, s in enumerate(lines):
        x = 46
        y = 177 + row * 18
        for c in encode(s):
            i = (c - 160) * 16
            for k, b in enumerate(F[i + 1 : i + 16]):
                for j in range(8):
                    if b >> j & 1:
                        im.putpixel((x + j + 1, y + k + 1), (8, 0, 0))
                        im.putpixel(
                            (x + j, y + k),
                            (255,) * 3,
                        )
            x += F[i]
        print(s, x - 46)
    im.save(path)


# 0x81 stays reserved for native blanks and separators. A pair is
# expanded at draw time. Never write beyond the current 15-pixel cell.
PAIRS = (
    "e ",
    " t",
    "t ",
    "th",
    "s ",
    " a",
    "he",
    "in",
    "ou",
    " s",
    "d ",
    "er",
    "re",
    "ar",
    "an",
    "r ",
    "n ",
    "o ",
    " w",
    "on",
    "ng",
    ", ",
    "at",
    "or",
    "y ",
    "to",
    " o",
    "pr",
    "ly",
    ". ",
)
CODES = {s: 130 + i for i, s in enumerate(PAIRS)}


def expand(data):
    return b"".join(
        encode(PAIRS[b - 130]) if 130 <= b < 160 else bytes([b]) for b in data
    )


def pack(line):
    # At each byte count keep the furthest safe prefix. Always allow
    # single letters, including a pad at the end of the line.
    data = b""
    pos = 0
    x = 0
    while pos < len(line):
        limit = (len(data) // 2 + 1) * 15
        choices = []
        for a in (1, 2):
            for b in (1, 2):
                left = line[pos : pos + a]
                right = line[pos + a : pos + a + b]
                if (
                    len(left) != a
                    or (a == 2 and left not in CODES)
                    or (b == 2 and right not in CODES)
                ):
                    continue
                length = width(encode(left + right))
                if x + length <= limit:
                    choices.append((len(left + right), length, left, right))
        if not choices:
            return None
        count, length, left, right = max(choices)
        data += bytes(
            CODES[t] if len(t) == 2 else ord(t) + 128 if t else 255
            for t in (left, right)
        )
        x += length
        pos += count
    if len(data) > 32:
        return None
    assert expand(data).rstrip(b"\xff") == encode(line).rstrip(b"\xff")
    return data


def dialogue(text):
    lines = []
    parts = []
    for word in text.split():
        trial = (lines[-1] + " " + word) if lines else word
        packed = pack(trial) if len(trial) > 32 else encode(trial)
        if packed is None:
            lines.append(word)
            parts.append(encode(word))
        elif lines:
            lines[-1], parts[-1] = trial, packed
        else:
            lines.append(trial)
            parts.append(packed)
    assert len(lines) <= 3 and all(len(b) <= 32 for b in parts), text
    return lines, parts


def patch(exe):
    out = bytearray(exe)

    def put(a, b):
        i = a - 0x8000F800
        assert not any(out[i : i + len(b)])
        out[i : i + len(b)] = b

    # Normal GT4 text vertices. Equal RGB at each end, leaving the
    # separate highlighted and disabled paths untouched.
    def replace_word(addr, before, after):
        offset = addr - 0xF800
        assert struct.unpack_from("<I", out, offset)[0] == before
        struct.pack_into("<I", out, offset, after)

    for addr in (0x3EE64, 0x3EE78, 0x3EEAC):
        replace_word(addr, 0x24020060, 0x24020080)
    replace_word(0x3EEB4, 0x24020050, 0x24020080)
    put(0x80088400, F[:1024])
    put(0x800870C0, F[1024:])
    put(0x80088800, encode("".join(PAIRS)))
    # All three callers supply 128-byte tiles in sp+16. Clear this tile,
    # then append proportional text only within this caller's tile prefix.
    asm = """
 .set noreorder
 lbu $t0,0($a0)
 nop
 sltiu $t1,$t0,130
 bnez $t1,original
 subu $t2,$a1,$sp
 addiu $t2,$t2,-16
 sltiu $t3,$t2,2048
 beqz $t3,original
 andi $t3,$t2,127
 bnez $t3,original
 move $t4,$a1
 addiu $t5,$a1,128
 clear:
 sw $zero,0($t4)
 addiu $t4,$t4,4
 bne $t4,$t5,clear
 nop
 srl $t2,$t2,7
 move $t3,$a0
 back:
 beqz $t2,begin
 nop
 lbu $t4,-2($t3)
 nop
 sltiu $t4,$t4,130
 bnez $t4,begin
 nop
 addiu $t3,$t3,-2
 b back
 addiu $t2,$t2,-1
 begin:
 sll $t7,$t2,4
 subu $t2,$t7,$t2
 addiu $a2,$a0,2
 next:
 lbu $t0,0($t3)
 move $a1,$zero
 sltiu $t1,$t0,160
 beqz $t1,glyph
 addiu $t1,$t0,-130
 sll $t1,$t1,1
 lui $t0,0x8009
 addu $t1,$t1,$t0
 lbu $t0,-0x7800($t1)
 lbu $a1,-0x77ff($t1)
 glyph:
 lui $t1,0x8009
 addiu $t0,$t0,-160
 sltiu $t4,$t0,96
 beqz $t4,done
 sltiu $t4,$t0,64
 beqz $t4,upper
 sll $t0,$t0,4
 b lookup
 addiu $t1,$t1,-0x7c00
 upper:
 lui $t1,0x8008
 addiu $t1,$t1,0x6cc0
 lookup:
 addu $t1,$t1,$t0
 lbu $t9,0($t1)
 sltu $t4,$t3,$a0
 bnez $t4,advance
 move $t4,$zero
 row:
 lbu $t5,1($t1)
 move $t6,$t2
 beqz $t5,endrow
 nop
 pixel:
 andi $t7,$t5,1
 beqz $t7,skip
 # Each pixel has a lower-right shadow. Map each through the
 # 15-column tile boundary separately and replace any shadow under ink.
 addiu $a3,$zero,1
 paint:
 addu $v1,$t6,$a3
 sll $v0,$v1,7
 sll $t8,$v1,3
 addu $v0,$v0,$t8
 addu $v0,$v0,$v1
 srl $v0,$v0,11
 addu $v1,$v1,$v0
 srl $v0,$v1,4
 sll $v0,$v0,7
 addu $v0,$v0,$sp
 addu $v0,$v0,$t4
 sll $t8,$a3,3
 addu $v0,$v0,$t8
 andi $t7,$v1,15
 srl $t8,$t7,1
 addu $v0,$v0,$t8
 andi $t7,$t7,1
 sll $t7,$t7,2
 bnez $a3,putpixel
 ori $t8,$zero,4
 ori $t8,$zero,1
 putpixel:
 lbu $v1,16($v0)
 sllv $t8,$t8,$t7
 beqz $t7,high
 andi $t7,$v1,240
 andi $t7,$v1,15
 high:
 or $v1,$t7,$t8
 sb $v1,16($v0)
 bnez $a3,paint
 move $a3,$zero
 skip:
 srl $t5,$t5,1
 bnez $t5,pixel
 addiu $t6,$t6,1
 endrow:
 addiu $t4,$t4,8
 sltiu $t5,$t4,120
 bnez $t5,row
 addiu $t1,$t1,1
 advance:
 addu $t2,$t2,$t9
 beqz $a1,single
 move $t0,$a1
 b glyph
 move $a1,$zero
 single:
 addiu $t3,$t3,1
 bne $t3,$a2,next
 nop
 done:
 jr $ra
 nop
 original:
 addiu $sp,$sp,-40
 j 0x8003d63c
 sw $s1,20($sp)
 """
    start = 0x80087BA0
    code = bytes(
        Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 + KS_MODE_LITTLE_ENDIAN).asm(asm, start)[0]
    )
    assert len(code) < 800
    put(start, code)
    struct.pack_into(
        "<II", out, 0x3D634 - 0xF800, 0x08000000 | ((start >> 2) & 0x3FFFFFF), 0
    )
    return bytes(out)


if __name__ == "__main__":
    patch(Path("work/source/1/SLPS_016.43").read_bytes())
    preview(
        ["Select a memory card slot.", "Do not remove either card.", "Save complete."],
        "work/ui/preview.png",
    )
