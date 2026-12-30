"""Render the existing 256px scroll pages in their original indexed palette."""

import json, struct
from pathlib import Path
from PIL import ImageDraw, Image
from vwf import fusion


def page(paragraphs, limit):
    for size in (12, 10):
        font = fusion(size)
        lines = []
        for text in paragraphs:
            if lines:
                lines.append("")
            line = ""
            for word in text.split():
                test = (line + " " + word).strip()
                if font.getlength(test) > 247:
                    lines.append(line)
                    line = word
                else:
                    line = test
            lines.append(line)
        h = sum(size + 2 if s else 9 for s in lines)
        if h <= limit:
            break
    assert h <= limit, (h, limit)
    im = Image.new("L", (256, 256))
    draw = ImageDraw.Draw(im)
    y = 0
    for line in lines:
        if line:
            draw.text((128, y), line, anchor="mt", font=font, fill=255)
            y += size + 2
        else:
            y += 9
    assert im.getbbox()[3] <= limit
    return im


def scrolls(d, preview=False):
    sheet = Image.new("L", (1024, 768))
    index = 0
    for name, blocks in json.loads(
        Path("work/translation/en/scrolls.en.json").read_text()
    ).items():
        path = f"/SELECT/OTHERS/SC_{name}.DAT"
        data = bytearray(Path(f"work/source/{d}" + path).read_bytes())
        assert struct.unpack_from("<I", data)[0] == len(blocks)
        for i, block in enumerate(blocks):
            start = struct.unpack_from("<I", data, 4 + 4 * i)[0]
            assert struct.unpack_from("<II", data, start) == (16, 9)
            pal = struct.unpack_from("<256H", data, start + 20)
            pos = start + 544
            old = data[pos : pos + 65536]
            limit = max(j // 256 for j, p in enumerate(old) if pal[p]) + 1
            im = page(block, min(256, limit + 2))
            sheet.paste(im, (index % 4 * 256, index // 4 * 256))
            index += 1
            lut = [pal.index(0)] + list(range(1, 16)) + [pal.index(65535)]
            data[pos : pos + 65536] = im.point(
                [lut[round(c * 16 / 255)] for c in range(256)]
            ).tobytes()
        yield path, bytes(data)
    if preview:
        sheet.save("work/ui/scrolls-en.png")


if __name__ == "__main__":
    list(scrolls(1, True))
